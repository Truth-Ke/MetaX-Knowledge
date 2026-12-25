#!/usr/bin/env python3
"""Domain Scope Gate CLI for MetaX-Knowledge cards.

Checks that cards strictly belong to MetaX chip/hardware/runtime,
operators/kernels, or inference/serving frameworks (rejecting agent
orchestrators, generic report/CI harnesses, AI4S, and non-MetaX filler).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from metax_knowledge.loader import KnowledgeError, resolve_knowledge_root, split_frontmatter  # noqa: E402
from metax_knowledge.scope_gate import evaluate_card_scope, scan_repo_scope  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Check MetaX-Knowledge cards against the Domain Scope Gate.")
    ap.add_argument("--knowledge-root", default=None, help="Knowledge repository root")
    ap.add_argument("--card", default=None, help="Specific card ID or relative path under knowledge/")
    ap.add_argument("--file", default=None, help="Check a standalone Markdown draft file before ingest")
    ap.add_argument("--json", action="store_true", help="Emit JSON report")
    args = ap.parse_args(argv)

    try:
        if args.file:
            p = Path(args.file).expanduser().resolve()
            if not p.is_file():
                raise KnowledgeError("scope_gate.file_missing", f"file not found: {args.file}", exit_code=2)
            fm, body = split_frontmatter(p.read_text(encoding="utf-8"), str(p))
            res = evaluate_card_scope(fm, body, p.name)
            payload = {
                "checked": 1,
                "passed": 1 if res["ok"] else 0,
                "failed_count": 0 if res["ok"] else 1,
                "ok": res["ok"],
                "failures": [] if res["ok"] else [res],
            }
        else:
            root, _ = resolve_knowledge_root(args.knowledge_root)
            payload = scan_repo_scope(root, card_ref=args.card)
    except KnowledgeError as exc:
        print(json.dumps({"ok": False, "error": {"code": exc.code, "message": exc.message}}, ensure_ascii=False))
        return exc.exit_code or 2

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2))
    else:
        print(f"scope_gate: checked={payload['checked']} passed={payload['passed']} failed={payload['failed_count']}")
        for item in payload["failures"]:
            cid = item.get("card_id") or item.get("rel_path")
            for v in item["violations"]:
                print(f"  FAIL {cid}: [{v['rule']}] {v['message']}")
    return 0 if payload["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
