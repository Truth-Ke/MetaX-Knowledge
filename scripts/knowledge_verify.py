#!/usr/bin/env python3
"""Independent verification CLI for MetaX-Knowledge cards (cross-check & on-device tests)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from metax_knowledge.loader import KnowledgeError, resolve_knowledge_root  # noqa: E402
from metax_knowledge.verify import verify_card  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Independently verify a MetaX-Knowledge card against an external evidence dossier or on-device run."
    )
    ap.add_argument("--knowledge-root", default=None, help="Knowledge repository root")
    ap.add_argument("--card", required=True, help="Card ID or relative path under knowledge/")
    ap.add_argument(
        "--evidence",
        action="extend",
        nargs="+",
        default=[],
        help="External complete evidence document(s) or directory (repeatable)",
    )
    ap.add_argument(
        "--run-cmd",
        default=None,
        help="Optional on-device test/ablation command whose output is captured into the evidence dossier",
    )
    ap.add_argument(
        "--mode",
        choices=("auto", "cross_check", "hardware_test", "ablation"),
        default="auto",
        help="Verification mode (default: auto-inferred from card type/profile)",
    )
    ap.add_argument(
        "--agent",
        choices=("claude", "codex"),
        default="claude",
        help="Independent verifier agent CLI (default: claude)",
    )
    ap.add_argument("--model", default=None, help="Optional verifier model override")
    ap.add_argument("--cmd-timeout", type=int, default=300, help="Timeout seconds for --run-cmd")
    ap.add_argument("--agent-timeout", type=int, default=180, help="Timeout seconds for verifier agent")
    ap.add_argument(
        "--apply",
        action="store_true",
        help="Apply resulting verify.* tag and verification metadata to the card (never changes status)",
    )
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    args = ap.parse_args(argv)

    try:
        root, _ = resolve_knowledge_root(args.knowledge_root)
        result = verify_card(
            root,
            args.card,
            args.evidence,
            mode=args.mode,
            agent=args.agent,
            model=args.model,
            run_cmd=args.run_cmd,
            cmd_timeout=args.cmd_timeout,
            agent_timeout=args.agent_timeout,
            apply=args.apply,
        )
    except KnowledgeError as exc:
        payload = {"ok": False, "error": {"code": exc.code, "message": exc.message, "hint": exc.hint}}
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return exc.exit_code or 2

    if args.json:
        print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    else:
        v = result["verdict"]
        print(f"card={result['card_id']} mode={result['mode']} verdict={v.get('overall_verdict')}")
        print(f"summary: {v.get('summary')}")
        if v.get("gate_notes"):
            print("gate_notes:", "; ".join(v["gate_notes"]))
        if result.get("applied"):
            print(f"applied: tag={result['applied']['tag']} level={result['applied']['level']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
