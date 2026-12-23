#!/usr/bin/env python3
"""Opt-in retrieval receipt and read-state creation (redacted, exclusive writes)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from metax_knowledge.index import open_valid_index  # noqa: E402
from metax_knowledge.loader import KnowledgeError, resolve_knowledge_root  # noqa: E402
import _audit_common as A  # noqa: E402


def _open_cards(root: Path):
    con, meta, repo = open_valid_index(root)
    return con, meta, repo


def cmd_receipt(args) -> dict:
    root, _ = resolve_knowledge_root(args.knowledge_root)
    con, meta, repo = _open_cards(root)
    candidates = []
    seen = set()
    for cid in args.candidate or []:
        if cid in seen:
            continue
        seen.add(cid)
        row = con.execute("SELECT id, sha256 FROM cards WHERE id=?", (cid,)).fetchone()
        if not row:
            raise KnowledgeError("audit.unknown_candidate", f"candidate card not found in index: {cid}", exit_code=4)
        candidates.append({"id": row["id"], "card_sha256": row["sha256"]})
    filters = {}
    for item in args.filter or []:
        if "=" not in item:
            raise KnowledgeError("audit.filter_format", f"filter must be key=value: {item}", exit_code=2)
        k, v = item.split("=", 1)
        filters[k.strip()] = v.strip()
    data = {
        "schema_version": "metax-knowledge.retrieval-receipt.v1",
        "created_at": A.utcnow(),
        "index_fingerprint": meta.get("fingerprint"),
        "query": A.redact(args.query or ""),
        "filters": A.redact(filters),
        "candidates": candidates,
    }
    out = Path(args.out)
    A.exclusive_write(out, data)
    return {"ok": True, "receipt": str(out), "candidates": len(candidates), "index_fingerprint": data["index_fingerprint"]}


def _parse_groups(raw_groups):
    groups = []
    seen = set()
    for spec in raw_groups or []:
        if "=" not in spec:
            raise KnowledgeError("audit.group_format", f"required group must be id=card1,card2: {spec}", exit_code=2)
        gid, cards = spec.split("=", 1)
        gid = gid.strip()
        if not gid or gid in seen:
            raise KnowledgeError("audit.group_format", f"invalid or duplicate required group id: {gid!r}", exit_code=2)
        seen.add(gid)
        items = [c.strip() for c in cards.split(",") if c.strip()]
        if not items:
            raise KnowledgeError("audit.group_format", f"required group {gid!r} has no card ids", exit_code=2)
        groups.append((gid, items))
    return groups


def cmd_state(args) -> dict:
    root, _ = resolve_knowledge_root(args.knowledge_root)
    receipt_path = Path(args.receipt).resolve()
    receipt_sha = A.file_sha(receipt_path)
    receipt = A.load_json(receipt_path)
    if receipt.get("schema_version") != "metax-knowledge.retrieval-receipt.v1":
        raise KnowledgeError("audit.receipt_schema", "unsupported receipt schema", exit_code=6)
    con, meta, repo = _open_cards(root)
    if receipt.get("index_fingerprint") != meta.get("fingerprint"):
        raise KnowledgeError("audit.index_changed", "index fingerprint differs from receipt; search again before creating state", hint="重新 search 并创建 receipt/state", exit_code=6)
    read_cards = {}
    for cid in args.read or []:
        row = con.execute("SELECT id, sha256 FROM cards WHERE id=?", (cid,)).fetchone()
        if not row:
            raise KnowledgeError("audit.unknown_card", f"read card not found in index: {cid}", exit_code=4)
        read_cards[row["id"]] = row["sha256"]
    groups_out = []
    missing_groups = []
    for gid, cards in _parse_groups(args.required_group):
        missing = [cid for cid in cards if cid not in read_cards]
        groups_out.append({"id": gid, "cards": cards, "missing_cards": missing, "status": "missing" if missing else "covered"})
        if missing:
            missing_groups.append(gid)
    payload = {
        "schema_version": "metax-knowledge.retrieval-state.v1",
        "created_at": A.utcnow(),
        "receipt_path": str(receipt_path),
        "receipt_sha256": receipt_sha,
        "index_fingerprint": meta.get("fingerprint"),
        "read_cards": dict(sorted(read_cards.items())),
        "required_groups": groups_out,
        "missing_required_groups": missing_groups,
    }
    payload["state_sha256"] = A.digest(payload)
    out = Path(args.out)
    A.exclusive_write(out, payload)
    return {"ok": True, "state": str(out), "read_cards": len(read_cards), "missing_required_groups": missing_groups, "state_sha256": payload["state_sha256"]}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Opt-in retrieval receipt/state audit")
    ap.add_argument("--knowledge-root", default=None)
    sub = ap.add_subparsers(dest="command", required=True)
    pr = sub.add_parser("receipt")
    pr.add_argument("--out", required=True)
    pr.add_argument("--query", default="")
    pr.add_argument("--filter", action="append", default=[])
    pr.add_argument("--candidate", action="append", default=[])
    pr.add_argument("--json", action="store_true")
    ps = sub.add_parser("state")
    ps.add_argument("--receipt", required=True)
    ps.add_argument("--out", required=True)
    ps.add_argument("--read", action="append", default=[])
    ps.add_argument("--required-group", action="append", default=[])
    ps.add_argument("--json", action="store_true")
    for p in (pr, ps):
        p.add_argument("--knowledge-root", default=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    try:
        data = cmd_receipt(args) if args.command == "receipt" else cmd_state(args)
        print(json.dumps(data, ensure_ascii=False, sort_keys=True) if getattr(args, "json", False) else data)
        return 0
    except KnowledgeError as exc:
        print(json.dumps({"ok": False, "error": exc.as_dict()}, ensure_ascii=False, sort_keys=True) if getattr(args, "json", False) else f"ERROR {exc.code}: {exc.message}", file=sys.stdout if getattr(args, "json", False) else sys.stderr)
        return exc.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
