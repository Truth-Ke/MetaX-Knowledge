"""Lightweight independent verification for Offline Knowledge cards.

Supports two practical verification paths without approval-event bureaucracy:
1. cross_check: an external complete evidence document/dossier is checked by an
   independent verifier agent (Claude/Codex) for claim entailment and scope tightness
   (hardware architecture, static specs, APIs, concepts).
2. hardware_test / ablation: on-device execution or ablation evidence (optional
   --run-cmd capture + external evidence dossier) checked by an independent agent
   for same-round baseline, correctness gate, and scope boundaries (operators,
   kernel pipelines, framework serving tuning).

New or unverified cards carry explicit `verify.unverified` tags so downstream
queries and agents never confuse unverified notes with verified conclusions.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import yaml

from .loader import KnowledgeError, load_repo, split_frontmatter
from .scope_gate import evaluate_card_scope

VERIFY_SCHEMA_VERSION = "metax-knowledge.verify.v1"
VERIFY_TAGS = ("verify.unverified", "verify.cross_checked", "verify.hardware_tested")
VERIFY_TAG_TO_LEVEL = {
    "verify.unverified": "unverified",
    "verify.cross_checked": "cross_checked",
    "verify.hardware_tested": "hardware_tested",
}
LEVEL_TO_VERIFY_TAG = {v: k for k, v in VERIFY_TAG_TO_LEVEL.items()}
UNVERIFIED_WARNING = (
    "unverified: card carries verify.unverified and has not completed independent cross-check or hardware test "
    "(未验证标签：新知识/历史参考尚未完成独立交叉验证或上机实测)"
)
VERIFICATION_SCORE_MULT = {
    "hardware_tested": 1.06,
    "cross_checked": 1.0,
    "unverified": 0.90,
}
_HOST_PATH_RE = re.compile(r"(?:/(?:home|mnt\d*|Users)/[^\s'\"`<>|;,)]+)")
_MAX_EVIDENCE_FILE_BYTES = 2 * 1024 * 1024


def _sanitize_host_paths(text: str) -> str:
    return _HOST_PATH_RE.sub("<redacted-local-path>", text)

VERIFY_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "claim_verdicts",
        "scope_audit",
        "hardware_ablation_check",
        "overall_verdict",
        "summary",
    ],
    "properties": {
        "claim_verdicts": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["claim_id", "verdict", "reason"],
                "properties": {
                    "claim_id": {"type": "string"},
                    "verdict": {
                        "type": "string",
                        "enum": ["supported", "partially_supported", "unsupported", "contradicted"],
                    },
                    "reason": {"type": "string"},
                    "evidence_quote": {"type": "string"},
                },
            },
        },
        "scope_audit": {
            "type": "object",
            "additionalProperties": False,
            "required": ["tight", "overclaimed_dimensions", "note"],
            "properties": {
                "tight": {"type": "boolean"},
                "overclaimed_dimensions": {"type": "array", "items": {"type": "string"}},
                "note": {"type": "string"},
            },
        },
        "hardware_ablation_check": {
            "type": "object",
            "additionalProperties": False,
            "required": [
                "required",
                "present",
                "has_same_round_baseline",
                "has_correctness_gate",
                "has_ablation_or_noise_check",
                "missing",
            ],
            "properties": {
                "required": {"type": "boolean"},
                "present": {"type": "boolean"},
                "has_same_round_baseline": {"type": "boolean"},
                "has_correctness_gate": {"type": "boolean"},
                "has_ablation_or_noise_check": {"type": "boolean"},
                "missing": {"type": "array", "items": {"type": "string"}},
            },
        },
        "overall_verdict": {
            "type": "string",
            "enum": ["hardware_tested", "cross_checked", "needs_hardware_test", "unverified", "rejected"],
        },
        "summary": {"type": "string"},
    },
}


def card_verification_level(fm: dict[str, Any], claims: list[dict[str, Any]] | None = None) -> str:
    """Return canonical verification level: hardware_tested | cross_checked | unverified."""
    if not isinstance(fm, dict):
        return "unverified"
    ver = fm.get("verification")
    if isinstance(ver, dict) and ver.get("level") in ("hardware_tested", "cross_checked", "unverified"):
        return str(ver["level"])
    tags = [str(t) for t in (fm.get("tags") or [])]
    if "verify.hardware_tested" in tags:
        return "hardware_tested"
    if "verify.cross_checked" in tags:
        return "cross_checked"
    if "verify.unverified" in tags:
        return "unverified"
    # Backwards-compatible derivation for existing cards without explicit verify.* metadata.
    claim_list = claims if claims is not None else (fm.get("claims") or [])
    sources = fm.get("sources") or []
    has_obs = any(isinstance(s, dict) and s.get("observation") for s in sources)
    if has_obs and any(isinstance(c, dict) and c.get("kind") == "experiment" for c in claim_list):
        return "hardware_tested"
    if fm.get("status") == "stable" and claim_list:
        return "cross_checked"
    return "unverified"


def infer_verification_mode(fm: dict[str, Any], rel_path: str) -> str:
    """Route knowledge card to cross_check vs hardware_test vs ablation."""
    profile_path = rel_path.replace("\\", "/").lower()
    card_type = str(fm.get("type") or "").lower()
    tags = {str(t).lower() for t in (fm.get("tags") or [])}
    claims = [c for c in (fm.get("claims") or []) if isinstance(c, dict)]
    text = f"{fm.get('title', '')} {fm.get('description', '')}".lower()

    if any(c.get("kind") == "experiment" for c in claims) or "/observations/" in profile_path:
        return "hardware_test"
    perf_signals = (
        card_type in ("optimization", "recipe")
        or "/optimizations/" in profile_path
        or "/recipes/" in profile_path
        or ("task.optimization" in tags and "topic.performance" in tags)
        or any(k in text for k in ("调优", "配方", "加速", "吞吐", "speedup", "tuning", "fusion", "融合"))
    )
    if perf_signals and not any(k in text for k in ("方向目录", "方法学", "protocol", "协议")):
        return "ablation"
    if card_type == "operator" or "/operators/" in profile_path or "build-probes" in profile_path:
        return "hardware_test"
    return "cross_check"


def collect_evidence_dossier(
    evidence_paths: list[str | Path],
    *,
    run_cmd: str | None = None,
    cmd_timeout: int = 300,
    max_chars: int = 48000,
) -> dict[str, Any]:
    """Read external evidence files/dirs and optional on-device command output."""
    files: list[dict[str, Any]] = []
    chunks: list[str] = []
    hasher = hashlib.sha256()

    def _add_file(path: Path) -> None:
        file_hasher = hashlib.sha256()
        head_chunks: list[bytes] = []
        head_bytes = 0
        total_bytes = 0
        with path.open("rb") as fh:
            while True:
                buf = fh.read(65536)
                if not buf:
                    break
                total_bytes += len(buf)
                file_hasher.update(buf)
                if head_bytes < _MAX_EVIDENCE_FILE_BYTES:
                    take = buf[: _MAX_EVIDENCE_FILE_BYTES - head_bytes]
                    head_chunks.append(take)
                    head_bytes += len(take)
        sha = file_hasher.hexdigest()
        raw_head = b"".join(head_chunks)
        hasher.update(path.name.encode("utf-8"))
        hasher.update(sha.encode("ascii"))
        try:
            content = raw_head.decode("utf-8")
        except UnicodeDecodeError:
            content = raw_head.decode("utf-8", errors="replace")
        if total_bytes > _MAX_EVIDENCE_FILE_BYTES:
            content += "\n...[file truncated at 2 MiB]..."
        is_obs_yaml = path.suffix.lower() in (".yaml", ".yml") and (
            path.name.lower().startswith("obs-")
            or "verification_status:" in content[:4000]
            or "measurements:" in content[:4000]
        )
        files.append({
            "name": path.name,
            "sha256": sha,
            "bytes": total_bytes,
            "is_observation_yaml": is_obs_yaml,
        })
        chunks.append(f"=== EVIDENCE FILE: {path.name} (sha256={sha[:12]}) ===\n{content}")

    _ext_priority = {
        ".txt": 0, ".log": 0, ".json": 0, ".md": 1, ".yaml": 1, ".yml": 1, ".tsv": 1, ".csv": 1,
        ".py": 2, ".cu": 2, ".cpp": 2, ".h": 2,
    }
    for item in evidence_paths:
        p = Path(item).expanduser().resolve()
        if not p.exists():
            raise KnowledgeError("verify.evidence_missing", f"evidence path not found: {item}")
        if p.is_file():
            _add_file(p)
        elif p.is_dir():
            candidates = [
                child for child in p.rglob("*")
                if child.is_file() and child.suffix.lower() in _ext_priority
            ]
            candidates.sort(key=lambda c: (_ext_priority.get(c.suffix.lower(), 9), c.as_posix()))
            for child in candidates:
                _add_file(child)

    cmd_record = None
    if run_cmd:
        proc = subprocess.run(
            run_cmd,
            shell=True,
            text=True,
            capture_output=True,
            timeout=max(10, int(cmd_timeout)),
        )
        safe_cmd = _sanitize_host_paths(run_cmd)
        out_blob = f"CMD: {safe_cmd}\nEXIT_CODE: {proc.returncode}\n--- STDOUT ---\n{_sanitize_host_paths(proc.stdout)}\n--- STDERR ---\n{_sanitize_host_paths(proc.stderr)}\n"
        sha = hashlib.sha256(out_blob.encode("utf-8")).hexdigest()
        hasher.update(b"run_cmd")
        hasher.update(out_blob.encode("utf-8"))
        cmd_record = {
            "returncode": proc.returncode,
            "sha256": sha,
            "stdout_bytes": len(proc.stdout.encode("utf-8")),
            "stderr_bytes": len(proc.stderr.encode("utf-8")),
        }
        chunks.insert(0, f"=== ON-DEVICE RUN OUTPUT (rc={proc.returncode}, sha256={sha[:12]}) ===\n{out_blob}")

    if not chunks:
        raise KnowledgeError("verify.no_evidence", "provide at least one --evidence path or --run-cmd")

    combined = "\n\n".join(chunks)
    truncated = len(combined) > max_chars
    if truncated:
        combined = combined[:max_chars] + "\n...[truncated]..."
    return {
        "files": files,
        "run_cmd": cmd_record,
        "dossier_sha256": hasher.hexdigest(),
        "text": combined,
        "truncated": truncated,
    }


def _extract_json_object(raw: str) -> dict[str, Any]:
    text = raw.strip()
    if not text:
        raise KnowledgeError("verify.empty_agent_output", "verifier agent returned empty output")
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            if isinstance(parsed.get("structured_output"), dict):
                return parsed["structured_output"]
            if isinstance(parsed.get("result"), str):
                return _extract_json_object(parsed["result"])
            return parsed
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{.*\}", text, re.S)
    if not match:
        raise KnowledgeError("verify.invalid_json", f"cannot parse JSON verdict from agent output: {text[:240]}")
    return json.loads(match.group(0))


def invoke_verifier_agent(
    prompt: str,
    *,
    agent: str = "claude",
    model: str | None = None,
    timeout: int = 180,
) -> dict[str, Any]:
    """Invoke an independent CLI agent (claude or codex) to return structured JSON verdict."""
    env = os.environ.copy()
    if agent == "claude":
        cmd = [
            "claude", "-p", prompt,
            "--output-format", "json",
            "--json-schema", json.dumps(VERIFY_OUTPUT_SCHEMA, ensure_ascii=False),
            "--no-session-persistence",
        ]
        if model:
            cmd.extend(["--model", model])
    elif agent == "codex":
        cmd = ["codex", "exec", prompt]
        if model:
            cmd.extend(["-m", model])
    else:
        raise KnowledgeError("verify.unsupported_agent", f"unsupported verifier agent: {agent!r}")

    proc = subprocess.run(cmd, text=True, capture_output=True, timeout=max(30, int(timeout)), env=env)
    if proc.returncode != 0:
        raise KnowledgeError(
            "verify.agent_failed",
            f"verifier agent {agent} exited with {proc.returncode}: {(proc.stderr or proc.stdout)[:300]}",
        )
    return _extract_json_object(proc.stdout)


def _has_execution_artifact(dossier_files: list[dict[str, Any]], cmd_rc: int | None) -> bool:
    """True if --run-cmd succeeded or dossier includes a raw log/metric/observation artifact."""
    if cmd_rc == 0:
        return True
    raw_exts = (".txt", ".log", ".json", ".csv", ".tsv")
    for item in dossier_files:
        name = str(item.get("name") or "").lower()
        if name.endswith(raw_exts):
            return True
        if item.get("is_observation_yaml"):
            return True
    return False


def _enforce_verdict_gate(
    verdict: dict[str, Any],
    *,
    mode: str,
    cmd_rc: int | None,
    has_exec_artifact: bool = True,
) -> dict[str, Any]:
    """Deterministic post-check so verifier agents never rubber-stamp missing hardware proof."""
    out = dict(verdict)
    claims = [c for c in (out.get("claim_verdicts") or []) if isinstance(c, dict)]
    scope_audit = out.get("scope_audit") if isinstance(out.get("scope_audit"), dict) else {"tight": False}
    hw = out.get("hardware_ablation_check") if isinstance(out.get("hardware_ablation_check"), dict) else {}
    gate_notes: list[str] = []

    if cmd_rc is not None and cmd_rc != 0:
        gate_notes.append(f"on-device command failed with exit code {cmd_rc}")
        out["overall_verdict"] = "rejected"
        out["gate_notes"] = gate_notes
        return out

    if any(c.get("verdict") == "contradicted" for c in claims):
        gate_notes.append("at least one claim contradicted by evidence")
        out["overall_verdict"] = "rejected"
    elif any(c.get("verdict") == "unsupported" for c in claims):
        gate_notes.append("at least one claim unsupported by evidence")
        out["overall_verdict"] = "unverified"
    elif mode in ("hardware_test", "ablation"):
        missing_items = [str(m).strip() for m in (hw.get("missing") or []) if str(m).strip()]
        if not has_exec_artifact:
            gate_notes.append(f"mode={mode} requires --run-cmd or raw execution/measurement artifacts (markdown prose alone is insufficient)")
            out["overall_verdict"] = "needs_hardware_test"
        elif not hw.get("present") or not hw.get("has_correctness_gate"):
            gate_notes.append(f"mode={mode} requires on-device execution and correctness gate evidence")
            out["overall_verdict"] = "needs_hardware_test"
        elif mode == "ablation" and not hw.get("has_same_round_baseline"):
            gate_notes.append("mode=ablation requires same-round baseline comparison")
            out["overall_verdict"] = "needs_hardware_test"
        elif missing_items:
            gate_notes.append(f"mode={mode} reported missing hardware/ablation evidence: {missing_items[0]}")
            out["overall_verdict"] = "needs_hardware_test"
        elif not scope_audit.get("tight"):
            gate_notes.append("scope_audit reported overclaimed dimensions")
            out["overall_verdict"] = "unverified"
        else:
            out["overall_verdict"] = "hardware_tested"
    else:
        if not scope_audit.get("tight"):
            gate_notes.append("scope_audit reported overclaimed dimensions")
            out["overall_verdict"] = "unverified"
        elif out.get("overall_verdict") not in ("cross_checked", "hardware_tested"):
            out["overall_verdict"] = "cross_checked" if claims and all(c.get("verdict") == "supported" for c in claims) else "unverified"

    out["gate_notes"] = gate_notes
    return out


def _apply_verification_to_card(
    card_path: Path,
    *,
    verdict: dict[str, Any],
    mode: str,
    agent: str,
    dossier_label: str | None,
    dossier_sha256: str,
) -> dict[str, Any]:
    """Update verify.* tag and verification metadata on a card without altering status."""
    raw = card_path.read_text(encoding="utf-8")
    fm, body = split_frontmatter(raw, str(card_path))
    overall = str(verdict.get("overall_verdict") or "unverified")
    level = overall if overall in ("hardware_tested", "cross_checked") else "unverified"
    new_tag = LEVEL_TO_VERIFY_TAG[level]
    tags = [t for t in (fm.get("tags") or []) if t not in VERIFY_TAGS]
    tags.append(new_tag)
    fm["tags"] = tags

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    today = now[:10]
    if str(fm.get("updated_at") or "") < today:
        fm["updated_at"] = today
    method = mode if level != "unverified" else "none"
    ver_obj: dict[str, Any] = {
        "level": level,
        "method": method,
        "verifier": f"process:{agent}-verifier",
        "verified_at": now,
        "evidence_sha256": dossier_sha256,
        "scope_checked": bool((verdict.get("scope_audit") or {}).get("tight")),
        "summary": _sanitize_host_paths(str(verdict.get("summary") or ""))[:400],
    }
    if dossier_label:
        ver_obj["evidence_dossier"] = _sanitize_host_paths(dossier_label)
    fm["verification"] = ver_obj
    rendered = "---\n" + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False).strip() + "\n---\n\n" + body.lstrip("\n")
    tmp_path = card_path.with_name(f".{card_path.name}.verify.tmp")
    tmp_path.write_text(rendered, encoding="utf-8")
    os.replace(tmp_path, card_path)
    return {"level": level, "tag": new_tag, "verification": ver_obj}


def verify_card(
    root: Path | str,
    card_ref: str,
    evidence_paths: list[str | Path],
    *,
    mode: str = "auto",
    agent: str = "claude",
    model: str | None = None,
    run_cmd: str | None = None,
    cmd_timeout: int = 300,
    agent_timeout: int = 180,
    apply: bool = False,
    agent_runner: Callable[..., dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Run independent verification on a card against an external evidence dossier."""
    root = Path(root).resolve()
    repo = load_repo(root)
    card = next((c for c in repo.cards if c["id"] == card_ref or c["rel_path"] == card_ref), None)
    if card is None:
        raise KnowledgeError("verify.card_not_found", f"card not found: {card_ref}")

    fm = card["fm"]
    scope_res = evaluate_card_scope(fm, card["body"], card["rel_path"], gov=repo.gov)
    if not scope_res["ok"]:
        reasons = [f"scope_gate.{v['rule']}: {v['message']}" for v in scope_res["violations"]]
        gated = {
            "claim_verdicts": [],
            "scope_audit": {
                "tight": False,
                "overclaimed_dimensions": ["domain_scope"],
                "note": "; ".join(reasons),
            },
            "hardware_ablation_check": {
                "required": False,
                "present": False,
                "has_same_round_baseline": False,
                "has_correctness_gate": False,
                "has_ablation_or_noise_check": False,
                "missing": [],
            },
            "overall_verdict": "rejected",
            "summary": f"Rejected by Domain Scope Gate before verification: {'; '.join(reasons)}",
            "gate_notes": reasons,
        }
        return {
            "schema_version": VERIFY_SCHEMA_VERSION,
            "card_id": card["id"],
            "rel_path": card["rel_path"],
            "mode": infer_verification_mode(fm, card["rel_path"]) if mode == "auto" else mode,
            "agent": agent,
            "scope_gate": scope_res,
            "dossier": None,
            "verdict": gated,
            "applied": None,
        }

    effective_mode = infer_verification_mode(fm, card["rel_path"]) if mode == "auto" else mode
    if effective_mode not in ("cross_check", "hardware_test", "ablation"):
        raise KnowledgeError("verify.invalid_mode", f"invalid mode: {effective_mode!r}")

    dossier = collect_evidence_dossier(evidence_paths, run_cmd=run_cmd, cmd_timeout=cmd_timeout)
    claims_brief = [
        {"id": c.get("id"), "kind": c.get("kind"), "section": c.get("section"), "scope": c.get("scope"), "note": c.get("note", "")}
        for c in (fm.get("claims") or [])
        if isinstance(c, dict)
    ]
    prompt = (
        "You are an independent technical knowledge verifier for MetaX-Knowledge.\n"
        f"Verification mode: {effective_mode}.\n"
        "Judge strictly from the supplied external evidence dossier whether each claim in the card is proven, "
        "whether the declared scope (platform/framework/sdk/branch/workload) is tight and not over-generalized, "
        "and—for hardware_test/ablation modes—whether real on-device execution, correctness gate, same-round baseline, "
        "and ablation/noise checks are actually present in the evidence.\n"
        "NEVER rubber-stamp unverified historical prose as hardware_tested.\n\n"
        f"CARD ID: {card['id']}\n"
        f"TITLE: {fm.get('title')}\n"
        f"DESCRIPTION: {fm.get('description')}\n"
        f"PLATFORMS: {fm.get('platforms')}\n"
        f"CLAIMS JSON:\n{json.dumps(claims_brief, ensure_ascii=False, indent=2)}\n\n"
        f"CARD BODY (truncated to 6000 chars):\n{card['body'][:6000]}\n\n"
        f"EXTERNAL EVIDENCE DOSSIER:\n{dossier['text']}\n\n"
        "Return ONLY valid JSON matching the required schema."
    )
    runner = agent_runner or invoke_verifier_agent
    raw_verdict = runner(prompt, agent=agent, model=model, timeout=agent_timeout)
    cmd_rc = dossier["run_cmd"]["returncode"] if dossier.get("run_cmd") else None
    has_exec_artifact = _has_execution_artifact(dossier["files"], cmd_rc)
    gated = _enforce_verdict_gate(
        raw_verdict,
        mode=effective_mode,
        cmd_rc=cmd_rc,
        has_exec_artifact=has_exec_artifact,
    )

    dossier_label = None
    if evidence_paths:
        labels: list[str] = []
        for item in evidence_paths[:3]:
            resolved = Path(item).expanduser().resolve()
            try:
                labels.append(resolved.relative_to(root).as_posix())
            except ValueError:
                labels.append(resolved.name)
        dossier_label = ", ".join(labels)
        if len(evidence_paths) > 3:
            dossier_label += f" (+{len(evidence_paths) - 3} more)"

    applied = None
    if apply:
        applied = _apply_verification_to_card(
            card["path"],
            verdict=gated,
            mode=effective_mode,
            agent=agent,
            dossier_label=dossier_label,
            dossier_sha256=dossier["dossier_sha256"],
        )

    return {
        "schema_version": VERIFY_SCHEMA_VERSION,
        "card_id": card["id"],
        "rel_path": card["rel_path"],
        "mode": effective_mode,
        "agent": agent,
        "dossier": {
            "files": dossier["files"],
            "run_cmd": dossier["run_cmd"],
            "dossier_sha256": dossier["dossier_sha256"],
            "truncated": dossier["truncated"],
        },
        "verdict": gated,
        "applied": applied,
    }
