#!/usr/bin/env python3
"""Governance/evidence/review/navigation/link lint CLI."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from metax_knowledge.lint import lint_repo  # noqa: E402
from metax_knowledge.loader import KnowledgeError, resolve_knowledge_root  # noqa: E402


def main(argv=None):
    parser = argparse.ArgumentParser(description="MetaX-Knowledge lint")
    parser.add_argument("--knowledge-root", default=None)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--path", action="append", default=[], help="limit findings to a path/prefix (single-card check)")
    args = parser.parse_args(argv)
    try:
        root, _root_source = resolve_knowledge_root(getattr(args, "knowledge_root", None))
    except KnowledgeError as exc:
        if args.json:
            print(json.dumps({"ok": False, "count": 1, "errors": [exc.as_dict()]}, ensure_ascii=False, sort_keys=True))
        else:
            print(f"{exc.code}\t{exc.message} [{exc.hint}]")
        return exc.exit_code
    errs = lint_repo(root)
    if args.path:
        for p in args.path:
            if not (root / p).exists():
                errs.append({"code": "lint.path_missing", "path": p, "field": "", "message": "path does not exist", "hint": "检查 --path"})
        errs = [e for e in errs if any(e["path"] == p or e["path"].startswith(p.rstrip("/") + "/") for p in args.path)]
        errs.sort(key=lambda e: (e["path"], e["field"], e["code"], e["message"]))
    if args.json:
        print(json.dumps({"ok": not errs, "count": len(errs), "errors": errs}, ensure_ascii=False, sort_keys=True))
    else:
        for e in errs:
            print(f"{e['code']}\t{e['path']}\t{e['field']}\t{e['message']} [{e['hint']}]")
        print(f"lint: {len(errs)} error(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    raise SystemExit(main())
