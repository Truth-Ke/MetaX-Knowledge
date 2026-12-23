"""Offline local version/SDK change scanner producing pending review tasks (no card writes)."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import yaml

from .loader import REPO_ROOT, KnowledgeError, load_repo, resolve_knowledge_root

SCHEMA_VERSION = "metax-knowledge.version-scan.v1"
QUEUE_SCHEMA = "metax-knowledge.review-queue.v1"


def _canonical_hash(value: str | None) -> str | None:
    v = str(value or "").strip()
    if len(v) == 64 and all(c in "0123456789abcdef" for c in v.lower()):
        return v.lower()
    if len(v) == 40 and all(c in "0123456789abcdef" for c in v.lower()):
        return v.lower()
    return None


def _from_data(data, label: str) -> dict:
    meta = {"label": label, "source_id": None, "revision": None, "ref": None, "retrieval_status": "local_manifest"}
    files: dict[str, dict] = {}
    entries = None
    if isinstance(data, dict):
        meta["source_id"] = data.get("source_id")
        meta["revision"] = data.get("revision")
        meta["ref"] = data.get("ref")
        meta["retrieval_status"] = data.get("retrieval_status") or "local_manifest"
        if isinstance(data.get("files"), list):
            entries = data["files"]
        elif all(isinstance(k, str) for k in data.keys()) and data and all(not isinstance(v, (dict, list)) for v in data.values()):
            entries = [{"path": k, "sha256": v} for k, v in data.items()]
    elif isinstance(data, list):
        entries = data
    if entries is None:
        raise KnowledgeError("scan.manifest", f"unsupported manifest format: {label}", hint="使用 snapshot YAML、files 列表或 path->sha256 映射", exit_code=2)
    for entry in entries:
        if not isinstance(entry, dict) or not entry.get("path"):
            continue
        p = str(entry["path"]).lstrip("/")
        sha_v = _canonical_hash(entry.get("sha256")) or _canonical_hash(entry.get("content_sha256"))
        blob_v = _canonical_hash(entry.get("blob"))
        digest = sha_v or blob_v
        digest_type = "sha256" if sha_v else ("blob" if blob_v else None)
        files[p] = {"path": p, "digest": digest, "digest_type": digest_type, "sha256": entry.get("sha256"), "blob": entry.get("blob")}
    return {"meta": meta, "files": files}


def load_manifest(value: str, root: Path) -> dict:
    v = str(value)
    snap = root / "sources" / "snapshots" / f"{v}.yaml"
    path = None
    if snap.is_file():
        path = snap
        data = yaml.safe_load(snap.read_text(encoding="utf-8"))
        label = v
    else:
        p = Path(v)
        if not p.is_absolute():
            candidates = [root / p, root / "artifacts" / p, Path.cwd() / p]
            p = next((c for c in candidates if c.is_file()), p)
        if not p.is_file():
            raise KnowledgeError(
                "scan.input_missing", f"manifest or snapshot not found: {v}",
                hint="传入本地 YAML/JSON manifest 或已登记 snapshot id", exit_code=3,
            )
        path = p
        label = str(p)
        raw = p.read_text(encoding="utf-8")
        if p.suffix.lower() in (".yaml", ".yml"):
            data = yaml.safe_load(raw)
        else:
            data = json.loads(raw)
    out = _from_data(data, label)
    out["meta"]["path"] = str(path)
    # Preserve only stable/public metadata; no absolute local path in report.
    return out


def _source_matches_file(src: dict, path: str) -> bool:
    locator = str(src.get("locator") or "")
    resource = str(src.get("resource") or "").split("?", 1)[0]
    if locator:
        base = locator.split("#", 1)[0].rsplit(":", 1)[0] if locator.rsplit(":", 1)[-1].replace("-", "").isdigit() else locator.split("#", 1)[0]
        if base == path or locator == path or locator.startswith(path + "#") or locator.startswith(path + ":"):
            return True
    if resource:
        if resource.endswith("/" + path) or resource.endswith(path) and ("/" + path) in resource:
            return True
        if ("/" + path + "#") in resource or ("/" + path + ":") in resource:
            return True
    return False


def _safe_queue_path(out: Path, root: Path) -> Path:
    p = Path(out).resolve()
    for forbidden in ((root / "knowledge").resolve(), (root / "logs" / "reviews").resolve()):
        if p == forbidden or p.is_relative_to(forbidden):
            raise KnowledgeError("scan.unsafe_out", "review queue must stay outside knowledge cards and card review logs", exit_code=6)
    return p


def scan(old_ref: str, new_ref: str, *, root: Path, queue_path: str | None = None) -> dict:
    root = Path(root).resolve()
    old = load_manifest(old_ref, root)
    new = load_manifest(new_ref, root)
    old_pin = {k: old["meta"].get(k) for k in ("source_id", "revision", "ref", "retrieval_status", "label")}
    new_pin = {k: new["meta"].get(k) for k in ("source_id", "revision", "ref", "retrieval_status", "label")}
    old_pin["file_count"] = len(old["files"])
    new_pin["file_count"] = len(new["files"])
    incomparable = []
    network_required = False
    blocked_reason = None
    old_status = old["meta"].get("retrieval_status")
    new_status = new["meta"].get("retrieval_status")
    if not old["files"] and old_status in ("blocked", "pending", "verified_remote"):
        network_required = True
        blocked_reason = f"old snapshot {old_ref} has no local files (status={old_status}); network/remote check is not performed and this is not evidence of no change"
        incomparable.append({"scope": "manifest", "side": "old", "reason": blocked_reason})
    if not new["files"] and new_status in ("blocked", "pending", "verified_remote"):
        network_required = True
        reason = f"new snapshot {new_ref} has no local files (status={new_status}); network/remote check is not performed"
        blocked_reason = blocked_reason or reason
        incomparable.append({"scope": "manifest", "side": "new", "reason": reason})
    comparable = not blocked_reason and bool(old["files"]) and bool(new["files"])
    changes = []
    unchanged = 0
    if comparable:
        paths = sorted(set(old["files"]) | set(new["files"]))
        for path in paths:
            of = old["files"].get(path)
            nf = new["files"].get(path)
            if of and not nf:
                changes.append({"path": path, "change": "removed", "old": of["digest"], "new": None})
            elif nf and not of:
                changes.append({"path": path, "change": "added", "old": None, "new": nf["digest"]})
            elif of and nf:
                if of["digest"] is None or nf["digest"] is None:
                    incomparable.append({"scope": "file", "path": path, "reason": "missing digest on one side"})
                elif of.get("digest_type") != nf.get("digest_type"):
                    incomparable.append({"scope": "file", "path": path, "reason": "digest types differ (sha256 vs blob); cannot compare directly"})
                elif of["digest"] != nf["digest"]:
                    changes.append({"path": path, "change": "changed", "old": of["digest"], "new": nf["digest"]})
                else:
                    unchanged += 1
    else:
        # List manifests as incomparable instead of pretending an empty diff means no changes.
        if old["files"] and not new["files"] and not blocked_reason:
            incomparable.append({"scope": "manifest", "side": "new", "reason": "new manifest has no files"})
        if new["files"] and not old["files"] and not blocked_reason:
            incomparable.append({"scope": "manifest", "side": "old", "reason": "old manifest has no files"})
    changed_paths = [c["path"] for c in changes]
    repo = load_repo(root)
    cards_by_id = repo.cards_by_id
    direct_hits = []
    mapped_files = {}
    for card in repo.cards:
        matched = []
        for src in card["fm"].get("sources") or []:
            for path in changed_paths:
                if _source_matches_file(src, path):
                    matched.append((path, src.get("key")))
        if matched:
            files = sorted({p for p, _ in matched})
            keys = sorted({k for _, k in matched if k})
            direct_hits.append({
                "card_id": card["id"], "title": card["fm"].get("title"),
                "status": card["fm"].get("status"), "workflow_stage": card["workflow_stage"],
                "files": files, "source_keys": keys, "action": "review_card_draft",
            })
            for f in files:
                mapped_files.setdefault(f, []).append(card["id"])
    unmapped = [p for p in changed_paths if p not in mapped_files]
    direct_ids = {d["card_id"] for d in direct_hits}
    adjacency: dict[str, set[str]] = {cid: set() for cid in direct_ids}
    for card in repo.cards:
        for link in card["links"]:
            tid = link.get("target_id")
            if not tid or tid not in cards_by_id:
                continue
            if card["id"] in direct_ids and tid not in direct_ids:
                adjacency.setdefault(card["id"], set()).add(tid)
            if tid in direct_ids and card["id"] not in direct_ids:
                adjacency.setdefault(tid, set()).add(card["id"])
    potential = []
    seen_pairs = set()
    for direct_id in sorted(adjacency):
        for nid in sorted(adjacency[direct_id]):
            if (direct_id, nid) in seen_pairs:
                continue
            seen_pairs.add((direct_id, nid))
            nc = cards_by_id.get(nid)
            if not nc:
                continue
            potential.append({"card_id": nid, "title": nc["fm"].get("title"), "linked_from": direct_id, "requires_review": False, "reason": "linked neighbor; check only if conclusion depends on changed file"})
    review_tasks = []
    for hit in direct_hits:
        task_id = "scan-" + hashlib.sha256((hit["card_id"] + "|" + ",".join(hit["files"])).encode()).hexdigest()[:12]
        review_tasks.append({
            "task_id": task_id, "kind": "version_scan", "card_id": hit["card_id"],
            "files": hit["files"], "reason": "changed fixed source file referenced by card",
            "status": "pending_review", "required_action": "review card draft/source impact",
            "auto_approve": False, "writes_cards": False,
        })
    if unmapped and comparable:
        review_tasks.append({
            "task_id": "scan-unmapped-" + hashlib.sha256(",".join(unmapped).encode()).hexdigest()[:10],
            "kind": "version_scan", "card_id": None, "files": unmapped,
            "reason": "changed file has no direct card mapping; inspect potential impact manually",
            "status": "pending_review", "required_action": "locate affected cards manually",
            "auto_approve": False, "writes_cards": False,
        })
    if (blocked_reason or incomparable) and not review_tasks:
        reason = blocked_reason or "; ".join(str(i.get("reason")) for i in incomparable)
        review_tasks.append({
            "task_id": "scan-incomparable-" + hashlib.sha256(reason.encode()).hexdigest()[:10],
            "kind": "version_scan", "card_id": None, "files": [],
            "reason": reason,
            "status": "pending_review", "required_action": "obtain comparable local manifest or explicit remote check; do not treat as no change",
            "auto_approve": False, "writes_cards": False,
        })
    if blocked_reason:
        status = "blocked" if old_status in ("blocked", "pending") or new_status in ("blocked", "pending") else "incomparable"
    elif incomparable:
        status = "incomparable"
    elif changes:
        status = "review_required"
    else:
        status = "no_changes_detected"
    result = {
        "schema_version": SCHEMA_VERSION,
        "old_pin": old_pin,
        "new_pin": new_pin,
        "comparable": comparable,
        "status": status,
        "network_used": False,
        "network_required": network_required,
        "published": False,
        "writes_cards": False,
        "summary": {
            "changed": sum(1 for c in changes if c["change"] == "changed"),
            "added": sum(1 for c in changes if c["change"] == "added"),
            "removed": sum(1 for c in changes if c["change"] == "removed"),
            "unchanged": unchanged,
            "incomparable": len(incomparable),
            "direct_hit_cards": len(direct_hits),
            "potential_impacts": len(potential),
            "review_tasks": len(review_tasks),
            "unmapped_changed_files": len(unmapped),
            "old_files": len(old["files"]),
            "new_files": len(new["files"]),
        },
        "changed_files": changes,
        "incomparable": incomparable,
        "direct_hits": direct_hits,
        "potential_impacts": potential,
        "unmapped_changed_files": unmapped,
        "review_tasks": review_tasks,
        "note": "Scanner only; no cards or review logs are written. Network is never used; empty remote snapshots are incomparable, not no-change.",
    }
    if blocked_reason:
        result["blocked_reason"] = blocked_reason
    if queue_path:
        qp = _safe_queue_path(Path(queue_path), root)
        if qp.exists() or qp.is_symlink():
            raise KnowledgeError("scan.queue_exists", f"review queue already exists: {qp}", hint="使用新的队列路径", exit_code=6)
        qp.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "schema_version": QUEUE_SCHEMA,
            "source": "version_scan",
            "status": "pending_review",
            "auto_approve": False,
            "old_pin": old_pin,
            "new_pin": new_pin,
            "tasks": review_tasks,
            "published": False,
            "writes_cards": False,
        }
        tmp = qp.with_name(f".{qp.name}.tmp.{os.getpid()}")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, qp)
        result["queue_path"] = str(qp)
    return result


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Offline version/SDK change scanner (candidate review tasks only)")
    ap.add_argument("--old", default=None, help="old snapshot id or manifest path")
    ap.add_argument("--new", default=None, help="new snapshot id or manifest path")
    ap.add_argument("--old-snapshot", default=None)
    ap.add_argument("--new-snapshot", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--queue", default=None)
    ap.add_argument("--knowledge-root", default=None)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        try:
            root, _ = resolve_knowledge_root(args.knowledge_root)
        except KnowledgeError:
            root = REPO_ROOT
        old_ref = args.old or args.old_snapshot
        new_ref = args.new or args.new_snapshot
        if not old_ref or not new_ref:
            raise KnowledgeError("scan.args", "--old and --new (snapshot ids or local manifests) are required", exit_code=2)
        data = scan(old_ref, new_ref, root=root, queue_path=args.queue)
        if args.out:
            out = Path(args.out)
            if not out.is_absolute():
                out = root / out
            out.parent.mkdir(parents=True, exist_ok=True)
            tmp = out.with_name(f".{out.name}.tmp.{os.getpid()}")
            tmp.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
            os.replace(tmp, out)
            data = {**data, "out": str(out)}
        print(json.dumps(data, ensure_ascii=False, sort_keys=True) if args.json else json.dumps(data.get("summary"), ensure_ascii=False, sort_keys=True))
        return 0
    except KnowledgeError as exc:
        if args.json:
            print(json.dumps({"ok": False, "error": exc.as_dict()}, ensure_ascii=False, sort_keys=True))
        else:
            print(f"ERROR {exc.code}: {exc.message}", file=sys.stderr)
        return exc.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
