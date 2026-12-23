"""Planning/apply for draft ingestion, navigation sync, and three-way compare."""

from __future__ import annotations

import difflib
import hashlib
import json
import shutil
import tempfile
from collections import defaultdict
from pathlib import Path

from .adapter import canonical_snapshot_id, convert_entry, read_legacy_text
from .lint import lint_repo
from .loader import (
    KnowledgeError,
    expected_index_text,
    index_dirs,
    load_governance,
    load_repo,
    load_yaml_file,
    route_for_rel,
    split_frontmatter,
    validate_schema,
)

PLAN_SCHEMA = "metax-knowledge.ingest-plan.v1"


def sync_indexes(root: Path | str, *, check: bool = False) -> dict:
    root = Path(root).resolve()
    repo = load_repo(root)
    dirs = index_dirs(repo)
    changed, missing, errors = [], [], []
    for rel_dir in dirs:
        idx = root / rel_dir / "index.md"
        try:
            expected = expected_index_text(repo, rel_dir)
        except KnowledgeError as exc:
            errors.append({"code": exc.code, "path": f"{rel_dir}/index.md", "message": exc.message, "hint": exc.hint})
            continue
        actual = idx.read_text(encoding="utf-8") if idx.exists() else None
        if actual is None:
            missing.append(f"{rel_dir}/index.md")
            if not check:
                expected_index_text(repo, rel_dir)  # raises on bad markers
                idx.write_text(expected, encoding="utf-8")
        elif actual != expected:
            changed.append(f"{rel_dir}/index.md")
            if not check:
                idx.write_text(expected, encoding="utf-8")
    ok = not errors and not (missing or changed if check else False)
    return {"ok": ok, "changed": changed, "missing": missing, "errors": errors, "check": check}


def three_way(base: str, new: str, local: str) -> dict:
    """Three-way comparison for incremental draft updates."""
    base = base.replace("\r\n", "\n")
    new = new.replace("\r\n", "\n")
    local = local.replace("\r\n", "\n")
    if local == base:
        action = "skip" if new == base else "apply_new"
    elif new == base:
        action = "keep_local"
    elif local == new:
        action = "skip"
    else:
        action = "review"
    diff = []
    if action == "review":
        diff = list(difflib.unified_diff(local.splitlines(), new.splitlines(), fromfile="local", tofile="new", lineterm=""))
    return {"action": action, "diff": diff}


def _write_patch(out_dir: Path, entry_id: str, text: str) -> str:
    safe = "".join(c if c.isalnum() or c in "-_." else "_" for c in entry_id)
    rel = f"patches/{safe}.md"
    p = out_dir / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return rel


def _overlay_lint(root: Path, candidates: list[dict]) -> list[dict]:
    (root / "artifacts").mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".ingest_overlay_", dir=root / "artifacts") as td:
        tmp = Path(td)
        for d in ("governance", "sources", "logs"):
            if (root / d).exists():
                shutil.copytree(root / d, tmp / d)
        if (root / "knowledge").exists():
            shutil.copytree(root / "knowledge", tmp / "knowledge")
        (tmp / "artifacts").mkdir(exist_ok=True)
        for c in candidates:
            if c["action"] in ("create", "update", "split"):
                p = tmp / c["target_path"]
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text((root / c["_out_dir"] / c["patch_file"]).read_text(encoding="utf-8"), encoding="utf-8")
        try:
            sync_indexes(tmp, check=False)
        except KnowledgeError as exc:
            return [{"code": exc.code, "path": exc.path if hasattr(exc, "path") else "", "field": "", "message": exc.message, "hint": exc.hint}]
        return lint_repo(tmp)


def _normalize_entry_snapshots(entry):
    if not isinstance(entry, dict):
        return entry
    normalized = dict(entry)
    if normalized.get("snapshot_id") is not None:
        normalized["snapshot_id"] = canonical_snapshot_id(normalized["snapshot_id"])
    sources = normalized.get("sources")
    if isinstance(sources, list):
        out_sources = []
        for src in sources:
            if isinstance(src, dict):
                src = dict(src)
                if src.get("snapshot") is not None:
                    src["snapshot"] = canonical_snapshot_id(src["snapshot"])
            out_sources.append(src)
        normalized["sources"] = out_sources
    return normalized


def plan_manifest(manifest_path: Path | str, out_dir: Path | str, root: Path | str) -> dict:
    root = Path(root).resolve()
    manifest_path = Path(manifest_path)
    if not manifest_path.is_absolute():
        manifest_path = (root / manifest_path).resolve()
    out_dir = Path(out_dir)
    if not out_dir.is_absolute():
        out_dir = (root / out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = load_yaml_file(manifest_path)
    if not isinstance(manifest, dict) or not isinstance(manifest.get("entries"), list):
        raise KnowledgeError("ingest.manifest", "manifest must contain entries list", hint="manifest 需包含 entries 列表")
    gov = load_governance(root)
    entries = [_normalize_entry_snapshots(entry) for entry in manifest["entries"]]
    old_counts = defaultdict(int)
    for e in entries:
        old_counts[(e.get("input_type"), e.get("old_path") or e.get("fixture_path"), e.get("old_id"))] += 1
    target_counts = defaultdict(int)
    for e in entries:
        target_counts[e.get("path")] += 1
    items, pending, records = [], [], []
    candidates = []
    source_cache = {}
    for entry in entries:
        eid = entry.get("entry_id") or entry.get("path")
        old_key = (entry.get("input_type"), entry.get("old_path") or entry.get("fixture_path"), entry.get("old_id"))
        item = {
            "entry_id": eid,
            "source_id": entry.get("source_id"),
            "snapshot_id": entry.get("snapshot_id"),
            "input_type": entry.get("input_type"),
            "old_id": entry.get("old_id"),
            "old_path": entry.get("old_path") or entry.get("fixture_path"),
            "target_path": entry.get("path"),
            "new_id": None,
            "action": "conflict",
            "base_sha256": None,
            "card_sha256": None,
            "patch_file": None,
            "old_sha256": None,
            "reason": "",
            "pending": [],
        }
        if entry.get("preserve_existing"):
            target = root / str(entry.get("path") or "")
            old_sha = None
            try:
                _old_text, old_sha = read_legacy_text(root, entry)
            except KnowledgeError:
                old_sha = entry.get("old_sha256")
            try:
                route = route_for_rel(str(entry.get("path") or ""), gov)
                new_id = route["id"] if route else None
            except KnowledgeError:
                new_id = None
            exists = target.is_file()
            item.update({
                "new_id": new_id,
                "old_sha256": old_sha,
                "base_sha256": hashlib.sha256(target.read_bytes()).hexdigest() if exists else None,
                "action": "skip" if exists else "conflict",
                "reason": "protected reviewed draft; existing content preserved" if exists else "protected reviewed draft target missing",
            })
            items.append(item)
            records.append({
                "old_id": entry.get("old_id"),
                "old_path": entry.get("old_path"),
                "old_sha256": old_sha,
                "source_id": entry.get("source_id"),
                "snapshot_id": entry.get("snapshot_id"),
                "new_id": new_id,
                "target_path": entry.get("path"),
                "action": item["action"],
                "reason": item["reason"],
            })
            continue
        # license / snapshot validation
        sid = entry.get("source_id")
        reg_path = root / "sources" / "registry" / f"{sid}.yaml"
        if not reg_path.exists():
            item["reason"] = f"source not registered: {sid}"
            items.append(item); continue
        if sid not in source_cache:
            source_cache[sid] = load_yaml_file(reg_path)
        reg = source_cache[sid]
        if not isinstance(reg, dict) or reg.get("access") != "public" or str(reg.get("license", "")).lower() in ("", "unknown"):
            if entry.get("local_only") is True and isinstance(reg, dict):
                msg = f"source {sid} permission/license not cleared ({reg.get('access')}/{reg.get('license')}); local-only draft"
                item["pending"].append(msg)
                pending.append({"entry_id": eid, "reason": msg})
            else:
                item["reason"] = f"source license/access not cleared for ingest: {sid}"
                items.append(item); continue
        snap_id = entry.get("snapshot_id")
        if snap_id:
            snap_path = root / "sources" / "snapshots" / f"{snap_id}.yaml"
            if not snap_path.exists():
                item["reason"] = f"snapshot not registered: {snap_id}"
                items.append(item); continue
            snap = load_yaml_file(snap_path)
            if snap.get("source_id") != sid:
                item["reason"] = f"snapshot {snap_id} belongs to {snap.get('source_id')}, not {sid}"
                items.append(item); continue
            if snap.get("retrieval_status") in ("blocked", "pending"):
                msg = f"snapshot {snap_id} is {snap.get('retrieval_status')}; primary locators unverified"
                item["pending"].append(msg)
                pending.append({"entry_id": eid, "reason": msg})
        if target_counts[entry.get("path")] > 1:
            item["reason"] = "multiple manifest entries target the same path"
            items.append(item); continue
        try:
            conv = convert_entry(root, entry, gov)
        except KnowledgeError as exc:
            item["reason"] = f"{exc.code}: {exc.message}"
            items.append(item); continue
        target = root / conv["target_path"]
        old_sha = target.read_bytes() if target.exists() else b""
        base_sha = hashlib.sha256(old_sha).hexdigest() if target.exists() else None
        item.update({
            "new_id": conv["new_id"],
            "old_sha256": conv["old_sha256"],
            "base_sha256": base_sha,
            "card_sha256": conv["card_sha256"],
        })
        candidate_bytes = conv["card_text"].encode("utf-8")
        if not target.exists():
            action, reason = "create", "new draft card"
        elif old_sha == candidate_bytes:
            action, reason = "skip", "target content already identical"
        elif entry.get("base_sha256") and base_sha == entry.get("base_sha256"):
            action, reason = "update", "base matches manifest; update candidate differs"
        else:
            action, reason = "conflict", "target exists with different content; manual edits preserved"
        if old_counts[old_key] > 1 and action in ("create", "update"):
            action = "split"
            reason = f"old object split into {old_counts[old_key]} target cards; {reason}"
        if action in ("create", "update", "split"):
            # validate candidate frontmatter strictly before writing patch
            fm, _body = split_frontmatter(conv["card_text"], conv["target_path"])
            errs = validate_schema(fm, gov["schemas"]["card"], conv["target_path"])
            if errs:
                item["action"] = "conflict"
                item["reason"] = f"candidate schema error: {errs[0]['code']} {errs[0]['message']}"
                items.append(item); continue
            item["patch_file"] = _write_patch(out_dir, eid, conv["card_text"])
        item["action"] = action
        item["reason"] = reason
        items.append(item)
        records.append({
            "old_id": conv["old_id"],
            "old_path": conv["old_path"],
            "old_sha256": conv["old_sha256"],
            "source_id": sid,
            "snapshot_id": snap_id,
            "new_id": conv["new_id"],
            "target_path": conv["target_path"],
            "action": action,
            "reason": reason,
        })
        if action in ("create", "update", "split"):
            c = dict(item)
            c["_out_dir"] = str(out_dir)
            candidates.append(c)
    for c in candidates:
        c.pop("_out_dir", None)
    lint_errors = _overlay_lint(root, [{**c, "_out_dir": str(out_dir)} for c in candidates]) if candidates else []
    counts = defaultdict(int)
    for it in items:
        counts[it["action"]] += 1
    plan = {
        "schema_version": PLAN_SCHEMA,
        "manifest": str(manifest_path.relative_to(root)) if manifest_path.is_relative_to(root) else str(manifest_path),
        "items": items,
        "pending": pending,
        "lint_errors": lint_errors,
        "counts": dict(sorted(counts.items())),
        "records": records,
    }
    (out_dir / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    with (out_dir / "records.jsonl").open("w", encoding="utf-8") as fh:
        for r in records:
            fh.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")
    return plan


def apply_plan(plan_dir: Path | str, root: Path | str) -> dict:
    root = Path(root).resolve()
    plan_dir = Path(plan_dir)
    if not plan_dir.is_absolute():
        plan_dir = (root / plan_dir).resolve()
    plan = json.loads((plan_dir / "plan.json").read_text(encoding="utf-8"))
    items = plan.get("items") or []
    conflicts = [i for i in items if i["action"] == "conflict"]
    if conflicts:
        raise KnowledgeError("ingest.conflict", f"plan contains {len(conflicts)} conflict item(s); apply stopped", hint="解决冲突后重新 plan", exit_code=6, details={"items": conflicts})
    gov = load_governance(root)
    to_apply, skipped = [], []
    for it in items:
        if it["action"] in ("skip", "conflict", "merge"):
            skipped.append(it["entry_id"]); continue
        patch_path = plan_dir / it["patch_file"]
        if not patch_path.exists():
            raise KnowledgeError("ingest.patch_missing", f"missing patch file for {it['entry_id']}", exit_code=6)
        text = patch_path.read_text(encoding="utf-8")
        if hashlib.sha256(text.encode("utf-8")).hexdigest() != it["card_sha256"]:
            raise KnowledgeError("ingest.patch_tampered", f"patch hash mismatch for {it['entry_id']}", exit_code=6)
        fm, body = split_frontmatter(text, it["target_path"])
        if fm.get("status") != "draft" or fm.get("verified"):
            raise KnowledgeError("ingest.status_forbidden", f"{it['entry_id']}: only draft cards without verified may be applied", exit_code=6)
        errs = validate_schema(fm, gov["schemas"]["card"], it["target_path"])
        if errs:
            raise KnowledgeError("ingest.schema", f"{it['entry_id']}: {errs[0]['message']}", hint=errs[0]["hint"], exit_code=6)
        target = root / it["target_path"]
        cur_sha = hashlib.sha256(target.read_bytes()).hexdigest() if target.exists() else None
        if cur_sha == it["card_sha256"]:
            skipped.append(it["entry_id"]); continue
        if cur_sha is None:
            if it["base_sha256"] is not None:
                raise KnowledgeError("ingest.base_changed", f"{it['entry_id']}: target missing but plan expected base", exit_code=6)
        elif cur_sha != it["base_sha256"]:
            raise KnowledgeError("ingest.base_changed", f"{it['entry_id']}: target changed since plan; manual edits preserved", exit_code=6)
        to_apply.append((it, text))
    backups = {}
    for it, _ in to_apply:
        target = root / it["target_path"]
        backups[str(target)] = target.read_bytes() if target.exists() else None
    idx_backups = {}
    for p in sorted((root / "knowledge").rglob("index.md")) if (root / "knowledge").exists() else []:
        idx_backups[str(p)] = p.read_bytes()
    applied = []
    try:
        for it, text in to_apply:
            target = root / it["target_path"]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
            applied.append(it["entry_id"])
        sync_indexes(root, check=False)
        errs = lint_repo(root)
        if errs:
            raise KnowledgeError("ingest.lint_failed", f"lint failed after apply ({len(errs)} errors); changes rolled back", hint="修复候选后重新 plan", exit_code=6, details={"errors": errs[:20]})
    except Exception:
        for path, data in backups.items():
            p = Path(path)
            if data is None:
                if p.exists():
                    p.unlink()
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data)
        # restore index files
        for p in list((root / "knowledge").rglob("index.md")) if (root / "knowledge").exists() else []:
            if str(p) not in idx_backups:
                p.unlink()
        for path, data in idx_backups.items():
            Path(path).write_bytes(data)
        raise
    # write ingest record sidecar under artifacts/
    manifest_stem = Path(plan.get("manifest", "manifest")).stem
    rec_dir = root / "artifacts" / "records"
    rec_dir.mkdir(parents=True, exist_ok=True)
    rec_path = rec_dir / f"{manifest_stem}.jsonl"
    with rec_path.open("w", encoding="utf-8") as fh:
        for r in plan.get("records") or []:
            fh.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")
    return {"applied": applied, "skipped": skipped, "lint_errors": []}
