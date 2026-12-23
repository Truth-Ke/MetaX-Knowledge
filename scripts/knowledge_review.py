#!/usr/bin/env python3
"""Read-only legacy review history; write commands now point to the PR flow.

Per-card submit/approve/reject/retire events are retired.  `history` remains
read-only for inspecting existing logs/reviews entries.  No command writes
cards, events, or indexes.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from metax_knowledge.loader import (  # noqa: E402
    KnowledgeError,
    card_digest,
    load_repo,
    resolve_knowledge_root,
)

SCHEMA_VERSION = "metax-knowledge.review.v1"
WRITE_COMMANDS = ("submit", "approve", "reject", "retire")
PR_FLOW_ERROR = KnowledgeError(
    "review.pr_flow_required",
    "旧逐卡审核写操作已退役；请在 PR 中编辑卡片 status/verified 与正文，由维护者复核差异后合并，不再写 logs/reviews 事件",
    hint="PR 流程：修改知识卡 → knowledge_lint.py + knowledge_index.py build → 提交 PR 复核；history 仅保留只读兼容",
    exit_code=6,
)


def _read_events(root: Path) -> list[dict]:
    rdir = root / "logs" / "reviews"
    events = []
    if not rdir.exists():
        return events
    for p in sorted(rdir.glob("*.yaml")):
        try:
            data = yaml.safe_load(p.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError):
            continue
        if isinstance(data, dict):
            events.append(dict(data, _path=p.relative_to(root).as_posix()))
    return sorted(events, key=lambda e: (str(e.get("at", "")), str(e.get("event_id", "")), e.get("_path", "")))


def _cmd_history(root: Path, card_id: str | None) -> dict:
    repo = load_repo(root)
    if card_id and card_id not in repo.cards_by_id:
        raise KnowledgeError("review.unknown_card", f"unknown card: {card_id}", exit_code=4)
    events = _read_events(root)
    if card_id:
        events = [e for e in events if e.get("card_id") == card_id]
    card_ids = {e.get("card_id") for e in events if e.get("card_id") in repo.cards_by_id}
    if card_id:
        card_ids.add(card_id)
    digests = {cid: card_digest(repo, repo.cards_by_id[cid]) for cid in card_ids}
    out_events = []
    for e in events:
        row = {k: v for k, v in e.items() if not k.startswith("_")}
        row["path"] = e.get("_path")
        row["current_digest_matches"] = (digests.get(e.get("card_id")) == e.get("digest"))
        out_events.append(row)
    data = {
        "schema_version": SCHEMA_VERSION,
        "command": "history",
        "ok": True,
        "root": str(root),
        "card_id": card_id,
        "count": len(out_events),
        "events": out_events,
        "history": out_events,
    }
    if card_id:
        card = repo.cards_by_id[card_id]
        data["digest"] = digests[card_id]
        data["status"] = card["fm"].get("status")
        data["workflow_stage"] = card["workflow_stage"]
    return data


def _print_history(args, data: dict) -> None:
    if getattr(args, "json", False):
        print(json.dumps(data, ensure_ascii=False, sort_keys=True))
        return
    for e in data.get("events", []):
        print(f"{e.get('at')}\t{e.get('action')}\t{e.get('card_id')}\t{e.get('actor')}\t{e.get('reason', '')}")
    print(f"history: {data.get('count', 0)} event(s)")


def main(argv=None) -> int:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--knowledge-root", default=argparse.SUPPRESS)
    common.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
    parser = argparse.ArgumentParser(description="MetaX-Knowledge legacy review history (read-only)")
    parser.add_argument("--knowledge-root", default=None)
    parser.add_argument("--json", action="store_true", default=False)
    sub = parser.add_subparsers(dest="command", required=True)
    for action in WRITE_COMMANDS:
        p = sub.add_parser(action, parents=[common])
        p.add_argument("cards", nargs="*")
        p.add_argument("--card", action="append", default=[])
        p.add_argument("--actor", default="")
        p.add_argument("--reason", default="")
        p.add_argument("--at", default=None)
        p.add_argument("--digest", default=None)
        p.add_argument("--event-id", default=None)
        if action == "retire":
            p.add_argument("--replaced-by", default=None)
    ph = sub.add_parser("history", parents=[common])
    ph.add_argument("card", nargs="?")
    ph.add_argument("--card", dest="card_opt", default=None)
    args = parser.parse_args(argv)
    try:
        if args.command in WRITE_COMMANDS:
            raise PR_FLOW_ERROR
        root, _source = resolve_knowledge_root(getattr(args, "knowledge_root", None))
        data = _cmd_history(root, getattr(args, "card", None) or getattr(args, "card_opt", None))
        _print_history(args, data)
        return 0
    except KnowledgeError as exc:
        if getattr(args, "json", False):
            print(json.dumps({"schema_version": SCHEMA_VERSION, "command": getattr(args, "command", None),
                              "ok": False, "error": exc.as_dict()}, ensure_ascii=False, sort_keys=True))
        else:
            print(f"ERROR {exc.code}: {exc.message}" + (f" ({exc.hint})" if exc.hint else ""), file=sys.stderr)
        return exc.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
