#!/usr/bin/env python3
"""Build or verify the MetaX-Knowledge index with the cannbot CLI contract."""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
from pathlib import Path

import yaml

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import compat  # noqa: E402
from metax_knowledge.index import (  # noqa: E402
    build_index,
    index_path,
    read_metadata,
)
from metax_knowledge.loader import KnowledgeError  # noqa: E402

sys.dont_write_bytecode = True


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(
        prog="knowledge_index",
        allow_abbrev=False,
        description=__doc__,
        epilog="Global root option accepted anywhere: --knowledge-root PATH.",
    )
    result.add_argument("--knowledge-root", help=argparse.SUPPRESS)
    commands = result.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build", allow_abbrev=False)
    build.add_argument("--json", action="store_true")
    build.add_argument(
        "--tokenizer",
        choices=["v3", "subword"],
        default="v3",
        help="v3 keeps the MetaX-Knowledge tokenizer; subword is not supported here",
    )
    verify = commands.add_parser("verify", allow_abbrev=False)
    verify.add_argument("--level", choices=["quick", "full"], default="quick")
    verify.add_argument("--json", action="store_true")
    return result


def _compat_metadata(root: Path, meta: dict | None = None):
    if meta is None:
        meta = read_metadata(index_path(root))
    return compat.compat_index_metadata(root, meta)


def _verify(root: Path, level: str) -> None:
    meta, path = compat.load_index_meta(root)
    if level == "full":
        knowledge = root / "knowledge"
        expected = []
        for file_path in sorted(knowledge.rglob("*.md")):
            if file_path.name == "index.md":
                continue
            rel = file_path.relative_to(root).as_posix()
            expected.append(
                (
                    rel[len("knowledge/"):].removesuffix(".md")
                    if rel.startswith("knowledge/") else rel[:-3],
                    rel,
                    hashlib.sha256(file_path.read_bytes()).hexdigest(),
                )
            )
        expected.sort()
        connection = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        try:
            check = connection.execute("PRAGMA integrity_check").fetchone()
            if not check or check[0] != "ok":
                raise ValueError(f"knowledge index integrity check failed: {path}")
            rows = connection.execute(
                "SELECT id, path, sha256 FROM cards ORDER BY id"
            ).fetchall()
            actual = sorted((row[0], row[1], row[2]) for row in rows)
            if actual != expected:
                raise ValueError(
                    f"knowledge index card rows do not match current cards: {path}"
                )
            fulltext_count = connection.execute(
                "SELECT COUNT(*) FROM fulltext"
            ).fetchone()[0]
            if int(fulltext_count) != len(expected):
                raise ValueError(
                    f"knowledge index fulltext rows do not match cards: {path}"
                )
        except sqlite3.Error as exc:
            raise ValueError(f"cannot verify knowledge index {path}: {exc}") from exc
        finally:
            connection.close()


def main(argv: list[str] | None = None) -> int:
    try:
        cleaned, explicit = compat.extract_knowledge_root(
            sys.argv[1:] if argv is None else argv
        )
        args = parser().parse_args(cleaned)
        root = compat.resolve_compat_root(explicit, __file__)
        if args.command == "build":
            if args.tokenizer == "subword":
                raise ValueError(
                    "subword tokenizer is not supported by the MetaX-Knowledge compatibility index; use v3"
                )
            build_index(root)
            metadata = _compat_metadata(root)
        else:
            _verify(root, args.level)
            metadata = _compat_metadata(root)
        payload = {
            "ok": True,
            "command": args.command,
            "level": getattr(args, "level", None),
            "index_path": str(index_path(root)),
            "index": metadata,
        }
        if args.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print(
                f"{args.command}: ok cards={metadata['card_count']} "
                f"index={index_path(root)}"
            )
        return 0
    except (OSError, ValueError, yaml.YAMLError, KnowledgeError) as exc:
        print(json.dumps(compat.error_payload(exc), ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
