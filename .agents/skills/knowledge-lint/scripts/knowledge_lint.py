#!/usr/bin/env python3
"""Run MetaX-Knowledge lint using the cannbot knowledge-lint CLI contract."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import yaml

SCRIPT_FILE = Path(__file__).resolve()


def _load_compat() -> Path:
    for parent in (SCRIPT_FILE, *SCRIPT_FILE.parents):
        compat_dir = parent / ".agents" / "skills" / "knowledge-query" / "scripts"
        if (compat_dir / "compat.py").is_file():
            if str(compat_dir) not in sys.path:
                sys.path.insert(0, str(compat_dir))
            return parent
    raise ValueError(f"cannot locate MetaX-Knowledge repository from {SCRIPT_FILE}")


REPO_ROOT = _load_compat()
import compat  # noqa: E402
from metax_knowledge.lint import lint_repo  # noqa: E402
from metax_knowledge.loader import KnowledgeError  # noqa: E402

sys.dont_write_bytecode = True


def build_parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(
        description=__doc__, allow_abbrev=False
    )
    result.add_argument("--knowledge-root")
    result.add_argument("--card", action="append", default=[])
    result.add_argument("--strict-navigation", action="store_true")
    result.add_argument("--sample", type=int)
    result.add_argument("--json", action="store_true")
    return result


def _selected_cards(root: Path, args: argparse.Namespace) -> tuple[list[Path], bool]:
    if args.card:
        cards = []
        for value in args.card:
            card = (root / value).resolve()
            if not card.is_file() or (root / "knowledge") not in card.parents:
                raise ValueError(f"invalid --card path: {card}")
            cards.append(card)
        return cards, False
    if args.sample is not None:
        all_cards = sorted(
            path
            for path in (root / "knowledge").rglob("*.md")
            if path.name != "index.md"
        )
        cards = sorted(
            all_cards,
            key=lambda path: hashlib.sha256(
                path.relative_to(root).as_posix().encode()
            ).hexdigest(),
        )[: args.sample]
        return cards, False
    return sorted((root / "knowledge").rglob("*.md")), True


def main(argv: list[str] | None = None) -> int:
    try:
        cleaned, explicit = compat.extract_knowledge_root(
            sys.argv[1:] if argv is None else argv
        )
        args = build_parser().parse_args(cleaned)
        root = compat.resolve_compat_root(explicit, __file__)
        if args.card and args.sample is not None:
            raise ValueError("--card and --sample cannot be combined")
        if args.sample is not None and args.sample < 1:
            raise ValueError("--sample must be greater than zero")
        cards, full_tree = _selected_cards(root, args)
        errors = lint_repo(root)
        if not full_tree:
            selected = {card.relative_to(root).as_posix() for card in cards}
            errors = [error for error in errors if error.get("path") in selected]
        findings = []
        for error in errors:
            details = None
            if error.get("field") or error.get("hint"):
                details = {
                    key: value
                    for key, value in (
                        ("field", error.get("field")),
                        ("hint", error.get("hint")),
                    )
                    if value
                }
            findings.append(
                {
                    "check": "metax",
                    "tier": "P0",
                    "path": error.get("path", ""),
                    "line": None,
                    "code": error.get("code", ""),
                    "message": error.get("message", ""),
                    "details": details,
                }
            )
        result = {"root": str(root), "checked": len(cards), "findings": findings}
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            for finding in findings:
                location = finding["path"]
                if finding["line"] is not None:
                    location = f"{location}:{finding['line']}"
                details = (
                    f" — {finding['details']}"
                    if finding["details"] is not None
                    else ""
                )
                print(
                    f"{finding['tier']} {finding['check']}/{finding['code']} "
                    f"{location}: {finding['message']}{details}"
                )
            counts = {
                tier: sum(finding["tier"] == tier for finding in findings)
                for tier in ("P0", "P1", "P2")
            }
            print(
                f"checked={len(cards)} "
                f"P0={counts['P0']} P1={counts['P1']} P2={counts['P2']}"
            )
        return 1 if any(finding["tier"] == "P0" for finding in findings) else 0
    except (OSError, ValueError, yaml.YAMLError, KnowledgeError) as exc:
        if isinstance(exc, KnowledgeError):
            message = exc.message + (f" ({exc.hint})" if exc.hint else "")
        else:
            message = str(exc)
        print(f"error: {message}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
