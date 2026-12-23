#!/usr/bin/env python3
"""Build/verify/status the derived SQLite knowledge index."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from metax_knowledge.index import build_index, read_metadata, status_info  # noqa: E402
from metax_knowledge.loader import REPO_ROOT, KnowledgeError, resolve_knowledge_root  # noqa: E402


def main(argv=None):
    parser = argparse.ArgumentParser(description="MetaX-Knowledge index")
    parser.add_argument("--knowledge-root", default=None)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("build", "verify", "status"):
        p = sub.add_parser(name)
        p.add_argument("--json", action="store_true")
        p.add_argument("--knowledge-root", default=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    try:
        root, _root_source = resolve_knowledge_root(getattr(args, "knowledge_root", None))
        if args.command == "build":
            data = build_index(root)
            print(json.dumps(data, ensure_ascii=False, sort_keys=True) if args.json else f"built {data['path']} cards={data['card_count']} fingerprint={data['fingerprint']}")
            return 0
        if args.command == "status":
            data = status_info(root)
            print(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) if args.json else json.dumps(data, ensure_ascii=False))
            return 0
        info = status_info(root)
        if info.get("corrupt") or info.get("stale") or not info.get("index_exists"):
            raise KnowledgeError("index_invalid", "index missing, stale, or corrupt", hint=info.get("rebuild_command", ""), exit_code=3, details=info)
        meta = read_metadata(Path(info["index_path"]))
        out = {"ok": True, "fingerprint": meta.get("fingerprint"), "card_count": meta.get("card_count"), "path": info["index_path"]}
        print(json.dumps(out, ensure_ascii=False, sort_keys=True) if args.json else f"index verify PASS {out['fingerprint']} cards={out['card_count']}")
        return 0
    except KnowledgeError as exc:
        if getattr(args, "json", False):
            print(json.dumps({"ok": False, "error": exc.as_dict()}, ensure_ascii=False, sort_keys=True))
        else:
            print(f"ERROR {exc.code}: {exc.message}" + (f" ({exc.hint})" if exc.hint else ""), file=sys.stderr)
        return exc.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
