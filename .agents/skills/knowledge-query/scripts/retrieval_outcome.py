#!/usr/bin/env python3
"""Bind a task result/citations to a retrieval state; independent of knowledge review."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from metax_knowledge.loader import KnowledgeError  # noqa: E402
import _audit_common as A  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description="Opt-in retrieval outcome audit")
    ap.add_argument("--state", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--result", required=True, choices=["verified", "rejected", "inconclusive", "not_run"])
    ap.add_argument("--cite", action="append", default=[])
    ap.add_argument("--receipt", default=None)
    ap.add_argument("--note", default="")
    ap.add_argument("--knowledge-root", default=None, help="accepted for CLI consistency; state/receipt are self-contained")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        state_path = Path(args.state)
        state = A.load_json(state_path)
        if state.get("schema_version") != "metax-knowledge.retrieval-state.v1":
            raise KnowledgeError("audit.state_schema", "unsupported state schema", exit_code=6)
        stored = state.get("state_sha256")
        body = {k: v for k, v in state.items() if k != "state_sha256"}
        if not stored or stored != A.digest(body):
            raise KnowledgeError("audit.state_tampered", "state content no longer matches state_sha256", hint="不要修改 state 文件；重新生成", exit_code=6)
        receipt_path = Path(args.receipt).resolve() if args.receipt else Path(str(state.get("receipt_path") or ""))
        if not receipt_path.is_file():
            raise KnowledgeError("audit.receipt_missing", f"receipt missing: {receipt_path}", exit_code=6)
        if A.file_sha(receipt_path) != state.get("receipt_sha256"):
            raise KnowledgeError("audit.receipt_tampered", "receipt file no longer matches state receipt_sha256", hint="不要修改 receipt；重新创建 state", exit_code=6)
        receipt = A.load_json(receipt_path)
        if receipt.get("schema_version") != "metax-knowledge.retrieval-receipt.v1":
            raise KnowledgeError("audit.receipt_schema", "unsupported receipt schema", exit_code=6)
        missing_groups = state.get("missing_required_groups") or []
        if missing_groups:
            raise KnowledgeError("audit.missing_required_groups", "required evidence groups were not read: " + ", ".join(missing_groups), hint="先读取缺失必读组并重新创建 state", exit_code=6, details={"missing_required_groups": missing_groups})
        read_cards = state.get("read_cards") or {}
        cites = []
        for cid in args.cite or []:
            if cid not in cites:
                cites.append(cid)
        unread = [cid for cid in cites if cid not in read_cards]
        if unread:
            raise KnowledgeError("audit.unread_citation", "cited cards were not recorded as read in state: " + ", ".join(unread), hint="读取卡片并重建 state 后再写 outcome", exit_code=6, details={"unread": unread})
        if args.result == "verified" and not cites:
            raise KnowledgeError("audit.citations_required", "verified outcome requires at least one read citation", exit_code=6)
        payload = {
            "schema_version": "metax-knowledge.retrieval-outcome.v1",
            "created_at": A.utcnow(),
            "state_sha256": stored,
            "receipt_sha256": state.get("receipt_sha256"),
            "result": args.result,
            "citations": cites,
            "cited_cards": {cid: read_cards[cid] for cid in cites},
            "knowledge_card_writes": False,
            "note": A.redact(args.note or "Task result only; not a knowledge review or card verified projection."),
        }
        out = Path(args.out)
        A.exclusive_write(out, payload)
        print(json.dumps({"ok": True, "outcome": str(out), "result": args.result, "citations": len(cites), "state_sha256": stored}, ensure_ascii=False, sort_keys=True) if args.json else f"outcome {args.result} citations={len(cites)} out={out}")
        return 0
    except KnowledgeError as exc:
        print(json.dumps({"ok": False, "error": exc.as_dict()}, ensure_ascii=False, sort_keys=True) if getattr(args, "json", False) else f"ERROR {exc.code}: {exc.message}", file=sys.stdout if getattr(args, "json", False) else sys.stderr)
        return exc.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
