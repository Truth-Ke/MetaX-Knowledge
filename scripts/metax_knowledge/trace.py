"""Lean local trace ingest: sanitize, cluster, evidence pack, review queue/receipt, publish guard."""

from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import os
import re
import sys
from pathlib import Path

import yaml

from .loader import REPO_ROOT, KnowledgeError, canonical_json, clean_git_env, resolve_knowledge_root

STORE_SCHEMA = "metax-knowledge.trace-store.v1"
EVIDENCE_SCHEMA = "metax-knowledge.trace-evidence.v1"
RECEIPT_SCHEMA = "metax-knowledge.trace-review-receipt.v1"
PROFILES = ("ops", "model")
COMMON_FIELDS = (
    "symptom", "trigger", "exclusions", "root_cause", "root_cause_evidence",
    "fix", "verification", "boundaries", "speculation", "environment",
)
OPS_FIELDS = ("operator", "api", "framework", "branch", "platform", "sdk", "layer", "kernel")
MODEL_FIELDS = (
    "model", "model_revision", "framework", "branch", "platform", "quantization",
    "parallel", "kv_cache", "workload", "baseline", "metrics",
)
RAW_KEYS = ("raw", "raw_trace", "messages", "transcript", "conversation", "log", "events", "text")

_PATH_RE = re.compile(
    r"(?<![A-Za-z0-9])(?:/(?:home|Users|mnt\d*|tmp|var|opt|root)/[^\s,;:\"'\)\]]+"
    r"|[A-Za-z]:\\Users\\[^\s,;:\"']+)"
)
_SENSITIVE_KEY = (
    r"(?:x[_-]?api[_-]?key|api[_-]?key|apikey|access[_-]?token|auth[_-]?token|"
    r"refresh[_-]?token|id[_-]?token|session[_-]?token|bearer[_-]?token|token|"
    r"client[_-]?secret|secret[_-]?key|secret|password|passwd|pwd|authorization|"
    r"private[_-]?key|access[_-]?key|credentials?)"
)
KEY_NAME_RE = re.compile(r"(?i)^" + _SENSITIVE_KEY + r"$")
_QUOTED_SENSITIVE_RE = re.compile(
    r"""(?i)(["'](?:""" + _SENSITIVE_KEY + r""")["']\s*:\s*)(?:"([^"\n]*)"|'([^'\n]*)'|[^\s,}\]]+)"""
)
_UNQUOTED_SENSITIVE_RE = re.compile(
    r"""(?i)\b""" + _SENSITIVE_KEY + r"""(?![A-Za-z0-9_])\s*[:=]\s*(?:"[^"\n]*"|'[^'\n]*'|[^\s,;]+)"""
)
_SECRET_RES = (
    re.compile(r"(?i)\b(?:sk|pk)-[A-Za-z0-9_-]{6,}"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]{6,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S),
)


def _redact_quoted(match: re.Match) -> str:
    prefix = match.group(1)
    if match.group(2) is not None:
        return prefix + '"<REDACTED>"'
    if match.group(3) is not None:
        return prefix + "'<REDACTED>'"
    return prefix + "<REDACTED>"
_SYMPTOM_RE = re.compile(r"(?i)error|fail|exception|traceback|wrong|mismatch|crash|错误|失败|异常|报错|不一致|崩溃|超时")
_FIX_RE = re.compile(r"(?i)\bfix(?:ed)?\b|resolv|workaround|修复|解决|改为|切换|回退|绕过")
_VERIFY_RE = re.compile(r"(?i)verif|pass(?:ed)?|confirm|验证|通过|复测|确认")
_SPEC_RE = re.compile(r"(?i)maybe|probably|likely|suspect|assuming|guess|推测|猜测|可能|怀疑|未证实")


def utcnow() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _digest(obj) -> str:
    return sha256_text(canonical_json(obj))


def sanitize_text(value) -> tuple[str, int]:
    text = re.sub(r"\s+", " ", str(value or "")).strip()
    if not text:
        return "", 0
    count = 0
    text, n = _QUOTED_SENSITIVE_RE.subn(_redact_quoted, text)
    count += n
    text, n = _UNQUOTED_SENSITIVE_RE.subn("<REDACTED>", text)
    count += n
    for rx in _SECRET_RES:
        text, n = rx.subn("<REDACTED>", text)
        count += n
    text, n = _PATH_RE.subn("<PATH>", text)
    count += n
    return text[:800], count


def _sensitive_hits(text: str) -> int:
    text = text or ""
    n = len(_QUOTED_SENSITIVE_RE.findall(text)) + len(_UNQUOTED_SENSITIVE_RE.findall(text))
    for rx in _SECRET_RES:
        n += len(rx.findall(text))
    n += len(_PATH_RE.findall(text))
    return n


def _clean_value(value, *, depth: int = 0):
    count = 0
    if isinstance(value, dict):
        out = {}
        for key in sorted(value, key=str)[:20]:
            if depth > 2:
                continue
            ck, n = sanitize_text(key)
            count += n
            key_plain = str(ck).strip().strip("\"'")
            if KEY_NAME_RE.match(key_plain):
                out[ck[:80]] = "<REDACTED>"
                count += 1
                continue
            cv, n2 = _clean_value(value[key], depth=depth + 1)
            count += n2
            if ck and cv not in ("", [], {}):
                out[ck[:80]] = cv
        return out, count
    if isinstance(value, (list, tuple)):
        items = []
        for item in value[:30]:
            cv, n = _clean_value(item, depth=depth + 1)
            count += n
            if cv not in ("", [], {}):
                items.append(cv)
        return items, count
    if isinstance(value, bool) or value is None:
        return value, 0
    if isinstance(value, (int, float)):
        return value, 0
    text, n = sanitize_text(value)
    return text, n


def _raw_text_from_record(data) -> str:
    if isinstance(data, str):
        return data
    if not isinstance(data, dict):
        return ""
    parts = []
    for key in RAW_KEYS:
        value = data.get(key)
        if isinstance(value, str):
            parts.append(value)
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, str):
                    parts.append(item)
                elif isinstance(item, dict):
                    parts.append(str(item.get("content") or item.get("message") or item.get("text") or ""))
    return "\n".join(p for p in parts if p)


def _derive_from_raw(raw: str) -> dict:
    if not raw.strip():
        return {}
    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    out: dict = {}
    symptom = next((ln for ln in lines if _SYMPTOM_RE.search(ln)), lines[0] if lines else "")
    fix = next((ln for ln in lines if _FIX_RE.search(ln)), "")
    verify = [ln for ln in lines if _VERIFY_RE.search(ln)][:5]
    spec = [ln for ln in lines if _SPEC_RE.search(ln)][:5]
    env_lines = [ln for ln in lines if re.search(r"(?i)c500|c550|c600u|maca|sdk|torch|mxcc|model|revision|version", ln)][:8]
    if symptom:
        out["symptom"] = symptom[:300]
    if fix:
        out["fix"] = fix[:300]
    if verify:
        out["verification"] = verify
    if spec:
        out["speculation"] = spec
    if env_lines:
        out["environment"] = " | ".join(env_lines)
    return out


def _load_input(path: Path):
    raw_bytes = Path(path).read_bytes()
    input_sha = hashlib.sha256(raw_bytes).hexdigest()
    text = raw_bytes.decode("utf-8", "replace")
    data = None
    if Path(path).suffix.lower() in (".yaml", ".yml"):
        try:
            data = yaml.safe_load(text)
        except yaml.YAMLError:
            data = None
    else:
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            data = None
    return input_sha, data if data is not None else text


def normalize_record(data, profile: str) -> tuple[dict, int]:
    if profile not in PROFILES:
        raise KnowledgeError("trace.kind", f"unknown trace kind: {profile}", hint="使用 ops 或 model", exit_code=2)
    raw = _raw_text_from_record(data)
    source = data if isinstance(data, dict) else {}
    derived = _derive_from_raw(raw)
    fields = COMMON_FIELDS + (OPS_FIELDS if profile == "ops" else MODEL_FIELDS)
    normalized: dict = {"kind": profile}
    redactions = 0
    for field in fields:
        value = source.get(field)
        if value in (None, "", []):
            value = derived.get(field)
        if value in (None, "", [], {}):
            continue
        cv, n = _clean_value(value)
        redactions += n
        if cv not in ("", [], {}):
            normalized[field] = cv
    if not normalized.get("symptom"):
        raise KnowledgeError("trace.missing_fields", "trace record has no symptom/error evidence", hint="提供 symptom 或包含错误行的本地文本", exit_code=2)
    if not (normalized.get("fix") or normalized.get("root_cause") or normalized.get("speculation")):
        raise KnowledgeError("trace.missing_fields", "trace record has no fix/root_cause/speculation", hint="至少提供失败修复、根因或明确标注的推测", exit_code=2)
    # Count sensitive patterns in ignored raw content too (never persisted), so audit reflects sanitization.
    redactions += _sensitive_hits(raw)
    # Speculation inferred from raw log lines is kept as speculation; never promoted to root cause.
    normalized["speculation_present"] = bool(normalized.get("speculation"))
    normalized["requires_experiment"] = bool(normalized.get("speculation")) or not bool(normalized.get("verification"))
    normalized["raw_trace_copied"] = False
    return normalized, redactions


def _cluster_key(profile: str, norm: dict) -> str:
    primary_fields = OPS_FIELDS if profile == "ops" else MODEL_FIELDS
    parts = [profile]
    for field in primary_fields:
        val = norm.get(field)
        if isinstance(val, (str, int, float)):
            parts.append(f"{field}={str(val).casefold()}")
    sym = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", " ", str(norm.get("symptom", "")).casefold()).strip()
    parts.append("symptom=" + sym[:120])
    return "|".join(parts)


def _store_path(store_dir: Path) -> Path:
    return Path(store_dir) / "store.json"


def _safe_out(store_dir: Path, root: Path | None) -> Path:
    out = Path(store_dir).resolve()
    if root is not None:
        for forbidden in ((root / "knowledge").resolve(), (root / "logs" / "reviews").resolve()):
            if out == forbidden or out.is_relative_to(forbidden):
                raise KnowledgeError("trace.unsafe_out", f"trace store must stay outside knowledge cards and review logs: {out}", hint="使用 artifacts/、仓外或调用者临时目录", exit_code=6)
    return out


def _exclusive_write(path: Path, payload: dict) -> Path:
    p = Path(path)
    if p.is_symlink() or p.exists():
        raise KnowledgeError("trace.exists", f"target already exists or is a symlink: {p}", hint="使用新的回执路径；禁止覆盖", exit_code=6)
    p.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    tmp = p.with_name(f".{p.name}.tmp.{os.getpid()}.{os.urandom(4).hex()}")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(fd, text.encode("utf-8"))
        os.fsync(fd)
    finally:
        os.close(fd)
    try:
        os.link(tmp, p)
    except FileExistsError as exc:
        raise KnowledgeError("trace.exists", f"target already exists: {p}", exit_code=6) from exc
    finally:
        try:
            tmp.unlink()
        except FileNotFoundError:
            pass
    return p


def _atomic_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp.{os.getpid()}.{os.urandom(4).hex()}")
    tmp.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def load_store(store_dir: Path, profile: str | None = None) -> dict | None:
    p = _store_path(store_dir)
    if not p.exists():
        return None
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise KnowledgeError("trace.store_invalid", f"invalid trace store {p}: {exc}", exit_code=6) from exc
    if data.get("schema_version") != STORE_SCHEMA:
        raise KnowledgeError("trace.store_schema", "unsupported trace store schema", exit_code=6)
    if profile and data.get("kind") != profile:
        raise KnowledgeError("trace.kind_mismatch", f"store kind is {data.get('kind')}, expected {profile}", exit_code=6)
    return data


def _evidence_digest(payload: dict) -> str:
    body = {k: v for k, v in payload.items() if k != "evidence_sha256"}
    return _digest(body)


def _receipt_digest(payload: dict) -> str:
    body = {k: v for k, v in payload.items() if k != "receipt_sha256"}
    return _digest(body)


def _find_evidence(evidence_file: Path, digest: str) -> dict:
    if not evidence_file.is_file():
        raise KnowledgeError("trace.evidence_missing", f"evidence pack missing: {evidence_file}", exit_code=4)
    try:
        data = json.loads(evidence_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise KnowledgeError("trace.evidence_invalid", f"invalid evidence pack: {exc}", exit_code=6) from exc
    if data.get("schema_version") != EVIDENCE_SCHEMA:
        raise KnowledgeError("trace.evidence_schema", "unsupported evidence schema", exit_code=6)
    if data.get("evidence_sha256") != digest or _evidence_digest(data) != digest:
        raise KnowledgeError("trace.evidence_tampered", "evidence pack no longer matches queue digest", hint="重新 ingest；不要修改 evidence 文件", exit_code=6)
    return data


def ingest(input_path: Path | str, store_dir: Path | str, profile: str, root: Path | None = None) -> dict:
    store_dir = _safe_out(Path(store_dir), root)
    input_path = Path(input_path)
    if not input_path.is_file():
        raise KnowledgeError("trace.input_missing", f"trace input not found: {input_path}", exit_code=3)
    store = load_store(store_dir, profile)
    input_sha, data = _load_input(input_path)
    if store:
        for cluster in (store.get("clusters") or {}).values():
            for occ in cluster.get("occurrences") or []:
                if occ.get("input_sha256") == input_sha:
                    return _ingest_result(store, cluster["cluster_id"], store["queue"][cluster["item_id"]], duplicate=True, redactions=0, normalized=None)
    normalized, redactions = normalize_record(data, profile)
    normalized_digest = _digest(normalized)
    if store:
        for cluster in (store.get("clusters") or {}).values():
            for occ in cluster.get("occurrences") or []:
                if occ.get("normalized_digest") == normalized_digest:
                    return _ingest_result(store, cluster["cluster_id"], store["queue"][cluster["item_id"]], duplicate=True, redactions=redactions, normalized=normalized)
    key = _cluster_key(profile, normalized)
    cluster_id = f"{profile}-{sha256_text(key)[:12]}"
    item_id = f"trace-{cluster_id}"
    if store is None:
        store = {"schema_version": STORE_SCHEMA, "kind": profile, "clusters": {}, "queue": {}, "receipts": {}}
    clusters = store.setdefault("clusters", {})
    queue = store.setdefault("queue", {})
    cluster = clusters.get(cluster_id)
    occurrences = list(cluster.get("occurrences") or []) if cluster else []
    occurrences.append({"input_sha256": input_sha, "normalized_digest": normalized_digest, "redactions": redactions})
    evidence_payload = {
        "schema_version": EVIDENCE_SCHEMA,
        "kind": profile,
        "cluster_id": cluster_id,
        "normalized": normalized,
        "redactions": sum(int(o.get("redactions", 0)) for o in occurrences),
        "speculation_present": bool(normalized.get("speculation_present")),
        "requires_experiment": bool(normalized.get("requires_experiment")),
        "raw_trace_copied": False,
        "knowledge_status": "draft",
        "published": False,
        "review_required": True,
        "occurrences": occurrences,
    }
    evidence_sha = _evidence_digest(evidence_payload)
    evidence_payload["evidence_sha256"] = evidence_sha
    evidence_rel = f"evidence/{cluster_id}.json"
    evidence_path = store_dir / evidence_rel
    _atomic_json(evidence_path, evidence_payload)
    clusters[cluster_id] = {
        "cluster_id": cluster_id,
        "kind": profile,
        "occurrences": occurrences,
        "evidence": evidence_rel,
        "evidence_sha256": evidence_sha,
        "item_id": item_id,
    }
    queue[item_id] = {
        "item_id": item_id,
        "cluster_id": cluster_id,
        "kind": profile,
        "status": "pending_review",
        "evidence": evidence_rel,
        "evidence_sha256": evidence_sha,
        "candidate_profile": "Runbook" if profile == "ops" else "Optimization",
        "review": None,
        "publish_allowed": False,
    }
    _atomic_json(_store_path(store_dir), store)
    return _ingest_result(store, cluster_id, queue[item_id], duplicate=False, redactions=redactions, normalized=normalized)


def _ingest_result(store: dict, cluster_id: str, item: dict, *, duplicate: bool, redactions: int, normalized: dict | None) -> dict:
    store_dir = Path(store.get("_dir", ""))  # not stored; path omitted in store
    out = {
        "ok": True,
        "duplicate": duplicate,
        "cluster_id": cluster_id,
        "item_id": item["item_id"],
        "kind": item["kind"],
        "status": item["status"],
        "evidence": item["evidence"],
        "evidence_sha256": item["evidence_sha256"],
        "redactions": redactions,
        "raw_trace_copied": False,
        "knowledge_status": "draft",
        "publish_allowed": False,
        "cluster_count": len(store.get("clusters") or {}),
        "pending_items": sum(1 for it in (store.get("queue") or {}).values() if it.get("status") == "pending_review"),
    }
    if normalized is not None:
        out["speculation_present"] = bool(normalized.get("speculation_present"))
        out["requires_experiment"] = bool(normalized.get("requires_experiment"))
    elif item.get("kind"):
        out["speculation_present"] = None
    return out


def review(store_dir: Path | str, item_id: str, actor: str, decision: str, note: str = "", *, profile: str | None = None, receipt_path: Path | str | None = None, root: Path | None = None) -> dict:
    store_dir = _safe_out(Path(store_dir), root)
    if decision not in ("draft_ready", "needs_changes"):
        raise KnowledgeError("trace.decision", f"unknown review decision: {decision}", hint="使用 draft_ready 或 needs_changes", exit_code=2)
    actor_text, _ = sanitize_text(actor)
    if not actor_text:
        raise KnowledgeError("trace.actor", "review actor is required", exit_code=2)
    store = load_store(store_dir, profile)
    if not store:
        raise KnowledgeError("trace.store_missing", f"trace store not found: {store_dir}", exit_code=4)
    item = (store.get("queue") or {}).get(item_id)
    if not item:
        raise KnowledgeError("trace.item_not_found", f"queue item not found: {item_id}", exit_code=4)
    evidence_file = store_dir / item["evidence"]
    _find_evidence(evidence_file, item["evidence_sha256"])
    rpath = Path(receipt_path) if receipt_path else store_dir / "receipts" / f"{item_id}.json"
    if root is not None:
        rp = rpath.resolve()
        for forbidden in ((root / "knowledge").resolve(), (root / "logs" / "reviews").resolve()):
            if rp == forbidden or rp.is_relative_to(forbidden):
                raise KnowledgeError("trace.unsafe_out", "review receipt must stay outside knowledge cards and card review logs", exit_code=6)
    if rpath.is_symlink() or rpath.exists():
        raise KnowledgeError("trace.receipt_exists", f"review receipt already exists: {rpath}", hint="使用新的回执路径；禁止覆盖", exit_code=6)
    note_text, _ = sanitize_text(note)
    reviewed_at = utcnow()
    payload = {
        "schema_version": RECEIPT_SCHEMA,
        "receipt_id": "trace-review-" + sha256_text(item_id + "|" + item["evidence_sha256"] + "|" + decision)[:12],
        "item_id": item_id,
        "cluster_id": item["cluster_id"],
        "kind": item["kind"],
        "evidence_sha256": item["evidence_sha256"],
        "decision": decision,
        "actor": actor_text,
        "reviewed_at": reviewed_at,
        "note": note_text,
        "scope": "trace evidence review only; not knowledge card approval, stable publication, or hardware verification",
        "publish_allowed": False,
        "knowledge_card_writes": False,
    }
    payload["receipt_sha256"] = _receipt_digest(payload)
    _exclusive_write(rpath, payload)
    try:
        receipt_rel = rpath.resolve().relative_to(store_dir).as_posix()
    except ValueError:
        receipt_rel = str(rpath.resolve())
    item["status"] = "draft_ready" if decision == "draft_ready" else "needs_changes"
    item["review"] = {
        "decision": decision,
        "actor": actor_text,
        "reviewed_at": reviewed_at,
        "receipt": receipt_rel,
        "receipt_sha256": payload["receipt_sha256"],
    }
    store.setdefault("receipts", {})[item_id] = {"receipt": receipt_rel, "receipt_sha256": payload["receipt_sha256"], "decision": decision}
    _atomic_json(_store_path(store_dir), store)
    return {
        "ok": True,
        "item_id": item_id,
        "status": item["status"],
        "receipt": str(rpath),
        "receipt_sha256": payload["receipt_sha256"],
        "decision": decision,
        "publish_allowed": False,
        "knowledge_card_writes": False,
    }


def _load_receipt(store_dir: Path, item: dict) -> tuple[dict, str]:
    rv = item.get("review") or {}
    rpath_raw = rv.get("receipt")
    if not rpath_raw:
        raise KnowledgeError("trace.review_required", "item has no review receipt", hint="先运行 review --decision draft_ready", exit_code=6)
    rpath = Path(rpath_raw)
    if not rpath.is_absolute():
        rpath = store_dir / rpath
    if not rpath.is_file():
        raise KnowledgeError("trace.receipt_missing", f"review receipt missing: {rpath}", exit_code=6)
    try:
        receipt = json.loads(rpath.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise KnowledgeError("trace.receipt_invalid", f"invalid review receipt: {exc}", exit_code=6) from exc
    if receipt.get("schema_version") != RECEIPT_SCHEMA:
        raise KnowledgeError("trace.receipt_schema", "unsupported review receipt schema", exit_code=6)
    stored = receipt.get("receipt_sha256")
    if not stored or stored != _receipt_digest(receipt) or stored != rv.get("receipt_sha256"):
        raise KnowledgeError("trace.receipt_tampered", "review receipt no longer matches its digest", hint="不要修改回执；重新 review 生成新回执", exit_code=6)
    if receipt.get("item_id") != item["item_id"] or receipt.get("evidence_sha256") != item["evidence_sha256"]:
        raise KnowledgeError("trace.receipt_mismatch", "review receipt does not match current queue item/evidence", exit_code=6)
    return receipt, str(rpath)


def guard(store_dir: Path | str, item_id: str, action: str, *, profile: str | None = None, root: Path | None = None) -> dict:
    store_dir = _safe_out(Path(store_dir), root)
    if action in ("publish", "promote-stable", "promote_stable", "release"):
        raise KnowledgeError(
            "trace.publish_blocked",
            "trace-derived knowledge is draft-only; automatic publish/stable promotion is blocked",
            hint="仅可生成 draft 候选；stable 需要维护者在 PR 中独立复核，不由本工具执行",
            exit_code=6,
            details={"action": action, "item_id": item_id, "publish_allowed": False},
        )
    if action != "draft":
        raise KnowledgeError("trace.action", f"unknown guard action: {action}", hint="使用 draft、publish 或 promote-stable", exit_code=2)
    store = load_store(store_dir, profile)
    if not store:
        raise KnowledgeError("trace.store_missing", f"trace store not found: {store_dir}", exit_code=4)
    item = (store.get("queue") or {}).get(item_id)
    if not item:
        raise KnowledgeError("trace.item_not_found", f"queue item not found: {item_id}", exit_code=4)
    evidence = _find_evidence(store_dir / item["evidence"], item["evidence_sha256"])
    receipt, receipt_file = _load_receipt(store_dir, item)
    if receipt.get("decision") != "draft_ready" or item.get("status") != "draft_ready":
        raise KnowledgeError("trace.review_not_ready", "review decision is not draft_ready", hint="修改后重新 review", exit_code=6)
    # Defense in depth: refuse if a sanitizer regression leaked credentials or local paths into stored evidence.
    packed = json.dumps(evidence.get("normalized") or {}, ensure_ascii=False)
    if any(rx.search(packed) for rx in _SECRET_RES) or _PATH_RE.search(packed):
        raise KnowledgeError("trace.unsanitized", "stored evidence still matches a secret/path pattern", exit_code=6)
    return {
        "ok": True,
        "action": "draft",
        "item_id": item_id,
        "cluster_id": item["cluster_id"],
        "allowed": True,
        "target_status": "draft",
        "writes_cards": False,
        "publish_allowed": False,
        "evidence_sha256": item["evidence_sha256"],
        "receipt": receipt_file,
        "receipt_sha256": receipt["receipt_sha256"],
        "speculation_present": bool(evidence.get("speculation_present")),
        "requires_experiment": bool(evidence.get("requires_experiment")),
    }


def status(store_dir: Path | str, *, profile: str | None = None) -> dict:
    store_dir = Path(store_dir)
    store = load_store(store_dir, profile)
    if not store:
        raise KnowledgeError("trace.store_missing", f"trace store not found: {store_dir}", exit_code=4)
    items = store.get("queue") or {}
    return {
        "ok": True,
        "kind": store.get("kind"),
        "clusters": len(store.get("clusters") or {}),
        "items": len(items),
        "pending": sum(1 for it in items.values() if it.get("status") == "pending_review"),
        "draft_ready": sum(1 for it in items.values() if it.get("status") == "draft_ready"),
        "needs_changes": sum(1 for it in items.values() if it.get("status") == "needs_changes"),
        "queue": [
            {"item_id": it["item_id"], "cluster_id": it["cluster_id"], "status": it["status"], "evidence": it["evidence"], "evidence_sha256": it["evidence_sha256"]}
            for it in sorted(items.values(), key=lambda x: x["item_id"])
        ],
    }


def cli_main(default_kind: str | None = None, argv=None) -> int:
    ap = argparse.ArgumentParser(description="Local trace ingest / review / publish guard (draft only)")
    ap.add_argument("--knowledge-root", default=None)
    ap.add_argument("--kind", choices=PROFILES, default=None)
    sub = ap.add_subparsers(dest="command", required=True)
    pi = sub.add_parser("ingest")
    pi.add_argument("--input", required=True)
    pi.add_argument("--store", "--out", dest="store", required=True)
    pi.add_argument("--kind", choices=PROFILES, default=argparse.SUPPRESS)
    pi.add_argument("--knowledge-root", default=argparse.SUPPRESS)
    pi.add_argument("--json", action="store_true")
    pr = sub.add_parser("review")
    pr.add_argument("--store", required=True)
    pr.add_argument("--item", required=True)
    pr.add_argument("--actor", required=True)
    pr.add_argument("--decision", required=True)
    pr.add_argument("--note", default="")
    pr.add_argument("--receipt-out", "--out", dest="receipt_out", default=None)
    pr.add_argument("--kind", choices=PROFILES, default=argparse.SUPPRESS)
    pr.add_argument("--knowledge-root", default=argparse.SUPPRESS)
    pr.add_argument("--json", action="store_true")
    pg = sub.add_parser("guard")
    pg.add_argument("--store", required=True)
    pg.add_argument("--item", required=True)
    pg.add_argument("--action", choices=["draft", "publish", "promote-stable"], required=True)
    pg.add_argument("--kind", choices=PROFILES, default=argparse.SUPPRESS)
    pg.add_argument("--knowledge-root", default=argparse.SUPPRESS)
    pg.add_argument("--json", action="store_true")
    ps = sub.add_parser("status")
    ps.add_argument("--store", required=True)
    ps.add_argument("--kind", choices=PROFILES, default=argparse.SUPPRESS)
    ps.add_argument("--knowledge-root", default=argparse.SUPPRESS)
    ps.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    kind = getattr(args, "kind", None) or default_kind
    as_json = getattr(args, "json", False)
    try:
        if not kind:
            raise KnowledgeError("trace.kind", "trace kind is required", hint="传 --kind ops 或 --kind model", exit_code=2)
        if kind not in PROFILES:
            raise KnowledgeError("trace.kind", f"unknown trace kind: {kind}", exit_code=2)
        try:
            root, _ = resolve_knowledge_root(getattr(args, "knowledge_root", None))
        except KnowledgeError:
            root = REPO_ROOT
        if args.command == "ingest":
            data = ingest(args.input, args.store, kind, root=root)
        elif args.command == "review":
            data = review(args.store, args.item, args.actor, args.decision, args.note, profile=kind, receipt_path=args.receipt_out, root=root)
        elif args.command == "guard":
            data = guard(args.store, args.item, args.action, profile=kind, root=root)
        else:
            data = status(args.store, profile=kind)
        print(json.dumps(data, ensure_ascii=False, sort_keys=True) if as_json else data)
        return 0
    except KnowledgeError as exc:
        if as_json:
            print(json.dumps({"ok": False, "error": exc.as_dict()}, ensure_ascii=False, sort_keys=True))
        else:
            print(f"ERROR {exc.code}: {exc.message}", file=sys.stderr)
        return exc.exit_code


def main(argv=None) -> int:
    return cli_main(None, argv)


if __name__ == "__main__":
    raise SystemExit(main())
