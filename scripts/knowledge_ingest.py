#!/usr/bin/env python3
"""Ingest plan/apply and navigation sync CLI."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from metax_knowledge.ingest import apply_plan, plan_manifest, sync_indexes, three_way  # noqa: E402
from metax_knowledge.loader import REPO_ROOT, KnowledgeError, resolve_knowledge_root  # noqa: E402


def main(argv=None):
    parser = argparse.ArgumentParser(description="MetaX-Knowledge ingest")
    parser.add_argument("--knowledge-root", default=None)
    sub = parser.add_subparsers(dest="command", required=True)
    pp = sub.add_parser("plan")
    pp.add_argument("--input", required=True)
    pp.add_argument("--out", required=True)
    pp.add_argument("--json", action="store_true")
    pp.add_argument("--knowledge-root", default=argparse.SUPPRESS)
    pa = sub.add_parser("apply")
    pa.add_argument("--plan", required=True)
    pa.add_argument("--json", action="store_true")
    pa.add_argument("--knowledge-root", default=argparse.SUPPRESS)
    ps = sub.add_parser("sync-indexes")
    ps.add_argument("--check", action="store_true")
    ps.add_argument("--json", action="store_true")
    ps.add_argument("--knowledge-root", default=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    try:
        root, _root_source = resolve_knowledge_root(getattr(args, "knowledge_root", None))
        if args.command == "plan":
            data = plan_manifest(args.input, args.out, root)
            if args.json:
                print(json.dumps(data, ensure_ascii=False, sort_keys=True))
            else:
                print(f"plan {data['manifest']} counts={data['counts']} pending={len(data['pending'])} lint_errors={len(data['lint_errors'])}")
            return 0 if not data.get("lint_errors") else 1
        if args.command == "apply":
            data = apply_plan(args.plan, root)
            if args.json:
                print(json.dumps(data, ensure_ascii=False, sort_keys=True))
            else:
                print(f"applied={len(data['applied'])} skipped={len(data['skipped'])}")
            return 0
        data = sync_indexes(root, check=args.check)
        if args.json:
            print(json.dumps(data, ensure_ascii=False, sort_keys=True))
        else:
            print(f"sync-indexes ok={data['ok']} changed={len(data['changed'])} missing={len(data['missing'])} errors={len(data['errors'])}")
        return 0 if (data["ok"] or not args.check) else 1
    except KnowledgeError as exc:
        if getattr(args, "json", False):
            print(json.dumps({"ok": False, "error": exc.as_dict()}, ensure_ascii=False, sort_keys=True))
        else:
            print(f"ERROR {exc.code}: {exc.message}" + (f" ({exc.hint})" if exc.hint else ""), file=sys.stderr)
        return exc.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
