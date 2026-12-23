#!/usr/bin/env python3
"""CLI for declarative event emission and async queue status."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from metax_knowledge.events import (  # noqa: E402
    emit_stage,
    list_subscriptions,
    queue_status,
    retry_task,
    task_state,
)
from metax_knowledge.loader import KnowledgeError  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="MetaX-Knowledge Event Collector & Queue CLI")
    p.add_argument("--knowledge-root", default=None)
    p.add_argument("--knowledge-home", default=None)
    sub = p.add_subparsers(dest="command", required=True)

    em = sub.add_parser("emit", help="Collect stage artifacts and enqueue a contribution event")
    em.add_argument("--flow", required=True)
    em.add_argument("--stage", required=True)
    em.add_argument("--workdir", required=True)
    em.add_argument("--run-id", required=True)
    em.add_argument("--trigger", default=None)
    em.add_argument("--subscription", default=None)
    em.add_argument("--instance-json", default=None, help="JSON object with instance identity fields")
    em.add_argument("--context-json", default=None, help="JSON object with extraction context")
    em.add_argument("--strict", action="store_true", help="Fail with non-zero exit on error")
    em.add_argument("--json", action="store_true")

    st = sub.add_parser("status", help="Show async queue and online knowledge counts")
    st.add_argument("--run-id", default=None)
    st.add_argument("--json", action="store_true")

    ls = sub.add_parser("subscriptions", help="List registered declarative flow subscriptions")
    ls.add_argument("--json", action="store_true")

    tk = sub.add_parser("task", help="Show one queued task by event_id")
    tk.add_argument("--event-id", required=True)
    tk.add_argument("--json", action="store_true")

    rt = sub.add_parser("retry", help="Requeue a finally-failed task by event_id")
    rt.add_argument("--event-id", required=True)
    rt.add_argument("--json", action="store_true")
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "emit":
            instance = None
            if args.instance_json is not None:
                try:
                    instance = json.loads(args.instance_json)
                except json.JSONDecodeError as exc:
                    raise KnowledgeError("collect.invalid_json", f"invalid --instance-json: {exc}", exit_code=2) from exc
                if not isinstance(instance, dict):
                    raise KnowledgeError("collect.invalid_json", "--instance-json must be a JSON object", exit_code=2)
            context = None
            if args.context_json is not None:
                try:
                    context = json.loads(args.context_json)
                except json.JSONDecodeError as exc:
                    raise KnowledgeError("collect.invalid_json", f"invalid --context-json: {exc}", exit_code=2) from exc
                if not isinstance(context, dict):
                    raise KnowledgeError("collect.invalid_json", "--context-json must be a JSON object", exit_code=2)
            res = emit_stage(
                args.flow,
                args.stage,
                args.workdir,
                run_id=args.run_id,
                trigger=args.trigger,
                knowledge_root=args.knowledge_root,
                knowledge_home=args.knowledge_home,
                subscription_path=args.subscription,
                instance=instance,
                context=context,
                best_effort=not args.strict,
            )
            print(json.dumps(res, ensure_ascii=False, indent=None if args.json else 2))
            return 0 if res.get("status") != "error" or not args.strict else 1
        if args.command == "status":
            res = queue_status(run_id=args.run_id, knowledge_home=args.knowledge_home)
            print(json.dumps(res, ensure_ascii=False, indent=None if args.json else 2))
            return 0
        if args.command == "subscriptions":
            subs = [
                {"flow_id": s["flow_id"], "domain": s["domain"], "stages": [st["id"] for st in s["stages"]]}
                for s in list_subscriptions(args.knowledge_root)
            ]
            print(json.dumps({"subscriptions": subs}, ensure_ascii=False, indent=None if args.json else 2))
            return 0
        if args.command == "task":
            state = task_state(args.event_id, knowledge_home=args.knowledge_home)
            if state is None:
                payload = {"event_id": args.event_id, "status": "not_found"}
                print(json.dumps(payload, ensure_ascii=False, indent=None if args.json else 2))
                return 4
            print(json.dumps(state, ensure_ascii=False, indent=None if args.json else 2))
            return 0
        if args.command == "retry":
            res = retry_task(args.event_id, knowledge_home=args.knowledge_home)
            print(json.dumps(res, ensure_ascii=False, indent=None if args.json else 2))
            return 0 if res.get("status") == "requeued" else 1
    except KnowledgeError as exc:
        print(json.dumps({"error": exc.as_dict()}, ensure_ascii=False), file=sys.stderr)
        return exc.exit_code
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
