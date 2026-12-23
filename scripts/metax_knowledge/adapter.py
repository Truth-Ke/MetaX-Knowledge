"""Reusable migration adapter from pinned legacy wiki cards to new draft cards.

Reads legacy cards from pinned Git objects (read-only `git cat-file`) or from
fixture files, preserves contracts/variants/constraints/public_api/tests/
performance, and always emits draft cards.  Manifest-specific sources, claims,
gaps, and body sections can be supplied per target; split/merge is handled by
ingest.py.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

import yaml

from .loader import REPO_ROOT, KnowledgeError, clean_git_env, route_for_rel, load_governance, load_yaml_text

BASELINE_DATE = "2026-12-17"
REPO_DIRS = {"MetaX-KernelWiki": "MetaX-KernelWiki", "metax-sglang-wiki": "metax-sglang-wiki"}
RETIRED_SNAPSHOT_IDS = {
    "kernelwiki-738a1268": "kernel-kernelwiki-738a1268",
    "mcoplib-39511c53": "kernel-mcoplib-39511c53",
}


def canonical_snapshot_id(snapshot_id):
    return RETIRED_SNAPSHOT_IDS.get(snapshot_id, snapshot_id)


def _repo_dir(root: Path, repo_id: str) -> Path:
    env_key = "METAX_KERNELWIKI_REPO" if repo_id == "MetaX-KernelWiki" else "METAX_SGLANG_WIKI_REPO"
    if os.environ.get(env_key):
        return Path(os.environ[env_key]).resolve()
    return (root.parent / REPO_DIRS[repo_id]).resolve()


def _pinned_shas(root: Path) -> dict:
    return {
        "MetaX-KernelWiki": "738a12684143734c19ebe749b4ee0990f82470ff",
        "metax-sglang-wiki": "1a77feb1a959160f8504f8edd8885dd5ab0541fd",
    }


def read_legacy_text(root: Path, entry: dict) -> tuple[str, str]:
    if entry.get("fixture_path"):
        p = root / entry["fixture_path"]
        if not p.exists():
            raise KnowledgeError("adapter.fixture_missing", f"fixture not found: {entry['fixture_path']}", hint="检查 manifest fixture_path")
        return p.read_text(encoding="utf-8"), hashlib.sha256(p.read_bytes()).hexdigest()
    input_type = entry.get("input_type")
    if input_type not in ("kernelwiki_card", "sglang_card"):
        raise KnowledgeError("adapter.input_type", f"unsupported input_type: {input_type}", hint="kernelwiki_card 或 sglang_card")
    repo_id = "MetaX-KernelWiki" if input_type == "kernelwiki_card" else "metax-sglang-wiki"
    sha = _pinned_shas(root).get(repo_id)
    old_path = entry.get("old_path")
    if not sha or not old_path:
        raise KnowledgeError("adapter.manifest", "old_path and pinned SHA are required", hint="检查 manifest 的 old_path 与输入类型")
    repo_dir = _repo_dir(root, repo_id)
    proc = subprocess.run(
        ["git", "-C", str(repo_dir), "cat-file", "-p", f"{sha}:{old_path}"],
        capture_output=True,
        env=clean_git_env(),
    )
    if proc.returncode != 0:
        raise KnowledgeError("adapter.source_unavailable", f"cannot read {repo_id}@{sha}:{old_path}", hint="本地旧 wiki 固定对象不可用", exit_code=3)
    data = proc.stdout
    return data.decode("utf-8", "replace"), hashlib.sha256(data).hexdigest()


def parse_legacy(text: str, old_path: str) -> tuple[dict, str]:
    if old_path.endswith((".yaml", ".yml")):
        meta = yaml.safe_load(text) or {}
        return (meta if isinstance(meta, dict) else {}), ""
    m = re.match(r"^---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", text, re.S)
    if not m:
        return {}, text
    meta = yaml.safe_load(m.group(1)) or {}
    return (meta if isinstance(meta, dict) else {}), text[m.end() :]


def _platforms_from_old(old_meta: dict, fallback=None) -> list[str] | str:
    chips = old_meta.get("chips")
    if isinstance(chips, list) and chips:
        vals = [c for c in chips if c != "unknown"]
        return vals if vals else "unknown"
    return fallback or "unknown"


def _sglang_support_status(old_status) -> str:
    mapping = {
        "supported": "supported",
        "partially_supported": "partially_supported",
        "internal_only": "internal_only",
        "recommended": "supported",
        "open": "unknown",
    }
    return mapping.get(old_status, "unknown")


def _auto_kw_claims(old_meta: dict, entry: dict, source_keys: list[str]) -> list[dict]:
    evidence = entry.get("evidence_key") or ("wiki" if "wiki" in source_keys else (source_keys[0] if source_keys else ""))
    default_plats = _platforms_from_old(old_meta, entry.get("default_platforms"))
    claims = []
    contracts = old_meta.get("contracts") or []
    variants = old_meta.get("variants") or []
    if contracts:
        for c in contracts:
            if not isinstance(c, dict) or not c.get("contract_id"):
                continue
            claims.append({
                "id": f"contract-{c['contract_id']}",
                "kind": "code",
                "section": entry.get("contract_section", "契约"),
                "scope": {"platforms": default_plats},
                "evidence": [evidence] if evidence else [],
                "note": f"契约 operator={c.get('operator')} pending={c.get('pending')}",
            })
    if variants:
        for v in variants:
            if not isinstance(v, dict) or not v.get("variant_id"):
                continue
            app = v.get("applicability") if isinstance(v.get("applicability"), dict) else {}
            plats = _platforms_from_old({"chips": app.get("chips") or old_meta.get("chips")}, default_plats)
            claims.append({
                "id": f"variant-{v['variant_id']}",
                "kind": "code",
                "section": entry.get("variant_section", "实现变体"),
                "scope": {"platforms": plats},
                "evidence": [evidence] if evidence else [],
                "note": f"repository={v.get('repository')} correctness={(v.get('correctness') or {}).get('status')} performance={(v.get('performance') or {}).get('status')}",
            })
    if not contracts and not variants:
        for i, cons in enumerate(old_meta.get("constraints") or []):
            if not isinstance(cons, str):
                continue
            claims.append({
                "id": f"constraint-{i+1}",
                "kind": "doc",
                "section": entry.get("constraint_section", "接口约束"),
                "scope": {"platforms": default_plats},
                "evidence": [evidence] if evidence else [],
                "note": cons[:240],
            })
        if not old_meta.get("constraints"):
            for i, cons in enumerate(old_meta.get("constraints") or []):
                pass
    return claims


def _auto_sg_claims(old_meta: dict, entry: dict, source_keys: list[str]) -> list[dict]:
    scope = entry.get("default_scope") or {"platforms": _platforms_from_old(old_meta)}
    evidence = entry.get("evidence_key") or (source_keys[0] if source_keys else "")
    claims = []
    for i, cons in enumerate(old_meta.get("constraints") or []):
        if not isinstance(cons, str):
            continue
        claims.append({
            "id": f"constraint-{i+1}",
            "kind": "doc",
            "section": entry.get("claim_section", "约束"),
            "scope": dict(scope),
            "evidence": [evidence] if evidence else [],
            "note": cons[:240],
        })
    return claims


def _render_kw_body(card: dict, old_meta: dict, entry: dict) -> str:
    lines = ["## 概览", "", card["description"], ""]
    if entry.get("links"):
        lines.append("相关卡：")
        for lk in entry["links"]:
            lines.append(f"- [{lk['text']}]({lk['href']})")
        lines.append("")
    contracts = card.get("contracts") or []
    if contracts:
        lines += ["## " + entry.get("contract_section", "契约"), ""]
        for c in contracts:
            lines.append(f"- `{c['id']}` operator=`{c.get('operator')}` match=`{json.dumps(c.get('match') or {}, ensure_ascii=False, sort_keys=True)}` pending=`{c.get('pending')}`")
            if c.get("boundary"):
                lines.append(f"  - boundary: {c['boundary']}")
        lines.append("")
    constraints = card.get("constraints") or []
    if constraints and not contracts:
        lines += ["## " + entry.get("constraint_section", "接口约束"), ""]
        for c in constraints:
            lines.append(f"- {c}")
        lines.append("")
    variants = card.get("variants") or []
    if variants:
        lines += ["## " + entry.get("variant_section", "实现变体"), "", "| variant | contract | repo | commit | correctness | performance | selection |", "|---|---|---|---|---|---|---|"]
        for v in variants:
            lines.append(
                f"| `{v['id']}` | `{v.get('contract')}` | {v.get('repository') or ''} | `{str(v.get('source_commit') or '')[:12]}` | "
                f"{(v.get('correctness') or {}).get('status', '')} | {(v.get('performance') or {}).get('status', '')} | {(v.get('selection') or {}).get('status', '')} |"
            )
        lines.append("")
    lines += ["## 证据边界", ""]
    for g in card.get("gaps") or []:
        lines.append(f"- {g}")
    if not card.get("gaps"):
        lines.append("- 迁移草稿；等待复核固定源码与证据。")
    lines.append("")
    return "\n".join(lines)


def _render_sections_body(card: dict, entry: dict) -> str:
    lines = []
    for sec in entry.get("body_sections") or []:
        lines += [f"## {sec['heading']}", "", str(sec.get("text", "")).strip(), ""]
    for lk in entry.get("links") or []:
        lines.append(f"- [{lk['text']}]({lk['href']})")
    if not lines:
        return ""
    return "\n".join(lines).rstrip() + "\n"


def convert_entry(root: Path, entry: dict, gov: dict) -> dict:
    """Convert one manifest entry into a draft card text and metadata."""
    if entry.get("status") not in (None, "draft"):
        raise KnowledgeError("ingest.status_forbidden", f"{entry.get('entry_id')}: ingest may only write draft cards", hint="移除 stable/verified；审核发布走独立事件")
    target = entry.get("path")
    route = route_for_rel(target, gov)
    if route is None:
        raise KnowledgeError("ingest.invalid_target", f"target path is not a card path: {target}", hint="使用 knowledge/<domain>/<technology>/<profile>/...md")
    text, old_sha = read_legacy_text(root, entry)
    old_meta, old_body = parse_legacy(text, entry.get("old_path") or entry.get("fixture_path") or "")
    old_id = entry.get("old_id") or old_meta.get("id")
    if not old_id:
        raise KnowledgeError("ingest.missing_old_id", f"{entry.get('entry_id')}: old card has no id", hint="在 manifest 提供 old_id")
    if entry.get("bulk"):
        raise KnowledgeError("adapter.input_type", "旧 Wiki 批量迁移已退役", hint="请使用当前知识卡或普通 manifest")
    sources = entry.get("sources")
    if sources:
        sources = [dict(s) for s in sources]
    if not sources:
        if entry.get("input_type") == "kernelwiki_card":
            snap = canonical_snapshot_id(entry.get("snapshot_id", "kernel-kernelwiki-738a1268"))
            sources = [{
                "key": "wiki",
                "snapshot": snap,
                "resource": f"https://github.com/Truth-Ke/MetaX-KernelWiki/blob/{_pinned_shas(root)['MetaX-KernelWiki']}/{entry['old_path']}",
            }]
        else:
            raise KnowledgeError("ingest.missing_sources", f"{entry.get('entry_id')}: explicit sources required", hint="为新来源填写 snapshot/resource")
    source_keys = [s["key"] for s in sources]
    for s in sources:
        if s.get("snapshot") in RETIRED_SNAPSHOT_IDS:
            s["snapshot"] = RETIRED_SNAPSHOT_IDS[s["snapshot"]]
        if "locator" not in s and "resource" in s and "#L" in s["resource"]:
            s["locator"] = s["resource"].split("#", 1)[1]
    aliases = []
    for a in [old_id] + list(old_meta.get("aliases") or []) + list(entry.get("aliases") or []):
        if a and a not in aliases:
            aliases.append(a)
    description = entry.get("description") or old_meta.get("description") or old_meta.get("summary")
    if not description:
        description = f"迁移自旧卡 {old_id} 的 draft 候选，技术结论待复核固定版本证据。"
    card = {
        "type": route["okf_type"],
        "title": entry.get("title") or str(old_meta.get("title") or old_id),
        "description": str(description).strip(),
        "tags": entry.get("tags") or ["migrated", old_id],
        "status": "draft",
        "created_at": entry.get("created_at") or BASELINE_DATE,
        "updated_at": entry.get("updated_at") or BASELINE_DATE,
        "sources": sources,
        "aliases": aliases,
    }
    input_type = entry.get("input_type")
    if input_type == "kernelwiki_card":
        chips = old_meta.get("chips")
        if chips:
            card["platforms"] = [c for c in chips if c != "unknown"] or ["unknown"]
        if old_meta.get("contracts"):
            contracts = []
            for c in old_meta["contracts"]:
                if not isinstance(c, dict):
                    continue
                out = {
                    "id": c.get("contract_id"),
                    "operator": c.get("operator") or "",
                    "match": c.get("match") or {},
                    "pending": list(c.get("pending") or []),
                }
                for k in ("boundary", "semantics", "fields"):
                    if c.get(k) is not None:
                        out[k] = c[k]
                if c.get("variants") is not None:
                    out["variants"] = list(c.get("variants") or [])
                if "wiki" in source_keys:
                    out["evidence"] = ["wiki"]
                contracts.append(out)
            card["contracts"] = contracts
        if old_meta.get("variants"):
            contract_of = {}
            for c in old_meta.get("contracts") or []:
                for vid in (c.get("variants") or [] if isinstance(c, dict) else []):
                    contract_of.setdefault(vid, c.get("contract_id"))
            variants = []
            for v in old_meta["variants"]:
                if not isinstance(v, dict):
                    continue
                vid = v.get("variant_id")
                out = {"id": vid, "contract": contract_of.get(vid)}
                for k in ("repository", "source_commit", "code_path", "code_sha256", "backend", "language", "applicability", "correctness", "performance", "selection"):
                    if v.get(k) is not None:
                        out[k] = v[k]
                if "wiki" in source_keys:
                    out["evidence"] = ["wiki"]
                variants.append(out)
            card["variants"] = variants
        if old_meta.get("constraints"):
            card["constraints"] = list(old_meta["constraints"])
        if old_meta.get("public_api"):
            card["public_api"] = list(old_meta["public_api"])
        if old_meta.get("symptoms"):
            card["symptoms"] = list(old_meta["symptoms"])
        if entry.get("claims") is not None:
            card["claims"] = entry["claims"]
        else:
            card["claims"] = _auto_kw_claims(old_meta, entry, source_keys) + list(entry.get("extra_claims") or [])
    elif input_type == "sglang_card":
        if old_meta.get("public_api"):
            card["public_api"] = list(old_meta["public_api"])
        if old_meta.get("constraints"):
            card["constraints"] = list(old_meta["constraints"])
        for k in ("internal_implementation", "model_support", "hardware_support", "performance"):
            if old_meta.get(k) is not None:
                card[k] = old_meta[k]
        if old_meta.get("tests"):
            card["tests"] = list(old_meta["tests"])
        if old_meta.get("source_paths"):
            card["source_paths"] = list(old_meta["source_paths"])
        card["support_status"] = entry.get("support_status") or _sglang_support_status(old_meta.get("status"))
        if "platforms" in entry:
            card["platforms"] = entry["platforms"]
        elif old_meta.get("hardware_support"):
            found = [p for p in ("c500", "c550", "c600u") if p.lower() in str(old_meta["hardware_support"]).lower()]
            if found:
                card["platforms"] = found
        if entry.get("claims") is not None:
            card["claims"] = entry["claims"]
        else:
            card["claims"] = _auto_sg_claims(old_meta, entry, source_keys) + list(entry.get("extra_claims") or [])
    else:
        if entry.get("claims") is not None:
            card["claims"] = entry["claims"]
        else:
            card["claims"] = []
    if entry.get("support_status") and input_type != "sglang_card":
        card["support_status"] = entry["support_status"]
    if entry.get("public_api") is not None:
        card["public_api"] = entry["public_api"]
    if entry.get("constraints") is not None:
        card["constraints"] = entry["constraints"]
    gaps = list(entry.get("gaps") or [])
    for src in sources:
        snap_id = src.get("snapshot")
        snap_path = root / "sources" / "snapshots" / f"{snap_id}.yaml"
        if snap_id and snap_path.exists():
            snap = load_yaml_text(snap_path.read_text(encoding="utf-8"))
            if isinstance(snap, dict) and snap.get("retrieval_status") in ("blocked", "pending"):
                msg = f"source {src['key']} snapshot {snap_id} is {snap['retrieval_status']}"
                if msg not in gaps:
                    gaps.append(msg)
            elif isinstance(snap, dict) and snap.get("retrieval_status") == "verified_remote":
                msg = f"source snapshot {snap_id} is verified_remote; local snapshot missing; remote source checked, not maintainer approval or hardware verification"
                if msg not in gaps:
                    gaps.append(msg)
        obs_id = src.get("observation")
        obs_path = root / "sources" / "observations" / f"{obs_id}.yaml"
        if obs_id and obs_path.exists():
            obs = load_yaml_text(obs_path.read_text(encoding="utf-8"))
            if isinstance(obs, dict) and obs.get("gaps"):
                for g in obs["gaps"]:
                    if g not in gaps:
                        gaps.append(f"observation {obs_id}: {g}")
    if gaps:
        card["gaps"] = gaps
    if entry.get("body_sections"):
        body = _render_sections_body(card, entry)
    elif input_type == "kernelwiki_card":
        body = _render_kw_body(card, old_meta, entry)
    else:
        body = _render_sections_body(card, entry) or f"## 约束\n\n" + "\n".join(f"- {c}" for c in card.get("constraints") or ["迁移草稿。"]) + "\n"
    card = {k: v for k, v in card.items() if v is not None}
    fm_text = yaml.safe_dump(card, allow_unicode=True, sort_keys=False, width=1000)
    card_text = f"---\n{fm_text}---\n{body}"
    return {
        "entry_id": entry.get("entry_id") or route["id"],
        "old_id": old_id,
        "old_path": entry.get("old_path") or entry.get("fixture_path"),
        "old_sha256": old_sha,
        "target_path": target,
        "new_id": route["id"],
        "profile": route["profile"],
        "card": card,
        "card_text": card_text,
        "card_sha256": hashlib.sha256(card_text.encode("utf-8")).hexdigest(),
    }
