#!/usr/bin/env python3
"""CLI for Offline/Online curation task enqueueing, audit inspection, proposals, and promotion."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from metax_knowledge.curation import (  # noqa: E402
    apply_curation_proposal,
    clear_offline_exclusion,
    confirm_offline_error,
    curate_online_entry,
    deprecate_offline_card,
    dismiss_curation_proposal,
    enqueue_from_issue,
    enqueue_from_refutation,
    enqueue_from_version_scan,
    finalize_online_promotion,
    get_proposal,
    list_audits,
    list_offline_exclusions,
    list_proposals,
    promote_online_to_offline_draft,
    rollback_online_audit,
)
from metax_knowledge.loader import KnowledgeError, resolve_knowledge_root  # noqa: E402
from metax_knowledge.online import list_entries  # noqa: E402
from metax_knowledge.scope import parse_scope_arg  # noqa: E402


def _add_common(sub: argparse.ArgumentParser) -> None:
    sub.add_argument("--knowledge-root", dest="sub_knowledge_root", default=None)
    sub.add_argument("--knowledge-home", dest="sub_knowledge_home", default=None)
    sub.add_argument("--json", dest="sub_json", action="store_true", default=False)


def _root(args) -> str | None:
    return getattr(args, "sub_knowledge_root", None) or args.knowledge_root


def _home(args) -> str | None:
    return getattr(args, "sub_knowledge_home", None) or args.knowledge_home


def _load_json_value(raw: str | None, default=None):
    if raw is None:
        return default
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise KnowledgeError("curation.invalid_json", f"invalid JSON value {raw!r}: {exc}", exit_code=2) from exc


def _parse_scope_value(raw: str | None, *, flag: str = "--scope"):
    if raw is None:
        return None
    if not raw.strip():
        raise KnowledgeError("curation.scope_invalid", f"{flag} must not be empty", exit_code=2)
    return parse_scope_arg(raw, strict=True, error_code="curation.scope_invalid")


def _parse_json_object(raw: str | None, *, flag: str):
    if raw is None:
        return None
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise KnowledgeError("curation.invalid_json", f"{flag} must be valid JSON: {exc}", exit_code=2) from exc
    if not isinstance(parsed, dict):
        raise KnowledgeError("curation.invalid_json", f"{flag} must be a JSON object", exit_code=2)
    return parsed


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="MetaX-Knowledge Auditable Curation CLI")
    p.add_argument("--knowledge-root", default=None)
    p.add_argument("--knowledge-home", default=None)
    p.add_argument("--json", action="store_true", default=False)
    sub = p.add_subparsers(dest="command", required=True)

    sc = sub.add_parser("from-scan", help="Enqueue curation task from a version_scan JSON report")
    sc.add_argument("--input", required=True)
    _add_common(sc)

    is_p = sub.add_parser("from-issue", help="Enqueue curation task from an issue_triage JSON report")
    is_p.add_argument("--input", required=True)
    _add_common(is_p)

    rf = sub.add_parser("refute", help="Enqueue curation task when live results refute existing cards/entries")
    rf.add_argument("--event-id", required=True)
    rf.add_argument("--card", action="append", default=[])
    rf.add_argument("--claim-id", action="append", default=[])
    rf.add_argument("--entry-id", default=None)
    rf.add_argument("--entry-revision", type=int, default=None)
    rf.add_argument("--verification-artifact", default=None)
    rf.add_argument("--comparison-scope", default=None)
    rf.add_argument("--refuted-scope", default=None)
    rf.add_argument("--observed-scope", default=None)
    rf.add_argument("--scope-json", default=None)
    rf.add_argument("--summary", default=None)
    rf.add_argument("--evidence-ref", action="append", default=[])
    _add_common(rf)

    dp = sub.add_parser("deprecate", help="Archive and deprecate an offline card (ADR 0005)")
    dp.add_argument("--card", required=True)
    dp.add_argument("--reason", required=True)
    dp.add_argument("--replaced-by", default=None)
    dp.add_argument("--actor", default="human")
    dp.add_argument("--git-branch", default=None)
    _add_common(dp)

    au = sub.add_parser("audits", help="List curation audit records")
    au.add_argument("--target-id", default=None)
    au.add_argument("--limit", type=int, default=20)
    _add_common(au)

    rb = sub.add_parser("rollback", help="Rollback an Online Knowledge curation by audit_id")
    rb.add_argument("--audit-id", required=True)
    rb.add_argument("--reason", default="manual rollback")
    rb.add_argument("--actor", default="human")
    _add_common(rb)

    pr = sub.add_parser("proposals", aliases=["list-proposals"], help="List or inspect persistent Offline curation proposals")
    pr.add_argument("--status", default=None)
    pr.add_argument("--card-id", default=None)
    pr.add_argument("--proposal-id", default=None)
    pr.add_argument("--limit", type=int, default=50)
    _add_common(pr)

    ap = sub.add_parser("apply-proposal", aliases=["apply"], help="Apply a pending Offline curation proposal")
    ap.add_argument("proposal_arg", nargs="?")
    ap.add_argument("--proposal-id", default=None)
    ap.add_argument("--actor", default="human")
    ap.add_argument("--reason", default=None)
    _add_common(ap)

    dis = sub.add_parser("dismiss-proposal", aliases=["dismiss"], help="Dismiss a pending Offline curation proposal")
    dis.add_argument("proposal_arg", nargs="?")
    dis.add_argument("--proposal-id", default=None)
    dis.add_argument("--reason", default="")
    dis.add_argument("--actor", default="human")
    _add_common(dis)

    cf = sub.add_parser("confirm-offline-error", help="Record confirmed Offline card error for temporary exclusion")
    cf.add_argument("--card", "--card-id", dest="card", required=True)
    cf.add_argument("--reason", "--rationale", dest="reason", required=True)
    cf.add_argument("--scope", "--scope-json", dest="scope", default=None)
    cf.add_argument("--card-sha256", default=None)
    cf.add_argument("--actor", default="human")
    _add_common(cf)

    clr = sub.add_parser("clear-offline-exclusion", help="Clear confirmed Offline error exclusion(s)")
    clr.add_argument("--exclusion-id", default=None)
    clr.add_argument("--card", "--card-id", dest="card", default=None)
    clr.add_argument("--card-sha256", default=None)
    clr.add_argument("--all", dest="clear_all", action="store_true", help="Explicitly clear all active exclusions")
    clr.add_argument("--reason", "--rationale", dest="reason", default="exclusion cleared")
    clr.add_argument("--actor", default="human")
    _add_common(clr)

    exl = sub.add_parser("exclusions", help="List Offline exclusions")
    exl.add_argument("--status", default="active")
    exl.add_argument("--card-id", default=None)
    exl.add_argument("--limit", type=int, default=100)
    _add_common(exl)

    pend = sub.add_parser("pending", help="List Online entries pending human review")
    pend.add_argument("--limit", type=int, default=50)
    _add_common(pend)

    for name, help_text in (
        ("approve", "Approve a pending Online entry"),
        ("reject", "Reject an Online entry permanently (old events cannot resurrect it)"),
        ("withdraw", "Withdraw an Online entry permanently (old events cannot resurrect it)"),
    ):
        cp = sub.add_parser(name, help=help_text)
        cp.add_argument("--entry-id", "--id", dest="entry_id", required=True)
        cp.add_argument("--reason", "--rationale", dest="reason", default=f"manual {name}")
        cp.add_argument("--actor", default="human")
        _add_common(cp)

    rv = sub.add_parser("revise", help="Revise an Online entry (revision-bumping audited update)")
    rv.add_argument("--entry-id", "--id", dest="entry_id", required=True)
    rv.add_argument("--title", default=None)
    rv.add_argument("--observed-fact", default=None)
    rv.add_argument("--hypothesis", default=None)
    rv.add_argument("--updates", default=None, help="JSON object with patch fields")
    rv.add_argument("--reason", "--rationale", dest="reason", default="manual revise")
    rv.add_argument("--actor", default="human")
    _add_common(rv)

    pd = sub.add_parser("promote-draft", help="Promote verified Online entry to a valid Offline draft card")
    pd.add_argument("--entry-id", required=True)
    pd.add_argument("--card-id", "--card", dest="card_id", required=True)
    pd.add_argument("--source-id", required=True)
    pd.add_argument("--evidence-path", "--evidence", dest="evidence_path", required=True)
    pd.add_argument("--actor", default="human")
    pd.add_argument("--reason", default=None)
    _add_common(pd)

    fp = sub.add_parser("finalize-promotion", help="Link promoted_card_id after Offline stable card is indexed")
    fp.add_argument("--entry-id", required=True)
    fp.add_argument("--card-id", "--card", dest="card_id", required=True)
    fp.add_argument("--actor", default="human")
    fp.add_argument("--reason", default=None)
    _add_common(fp)
    return p


_OFFLINE_ROOT_COMMANDS = frozenset(
    {
        "deprecate",
        "apply-proposal",
        "apply",
        "confirm-offline-error",
        "promote-draft",
        "finalize-promotion",
    }
)


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    home = _home(args)
    try:
        root = _root(args)
        if root is None and args.command in _OFFLINE_ROOT_COMMANDS:
            root, _ = resolve_knowledge_root(None)
        elif root is None and args.command == "refute" and args.card:
            try:
                root, _ = resolve_knowledge_root(None)
            except KnowledgeError:
                root = None
        if args.command == "from-scan":
            report = json.loads(Path(args.input).read_text(encoding="utf-8"))
            res = enqueue_from_version_scan(report, knowledge_home=home)
        elif args.command == "from-issue":
            report = json.loads(Path(args.input).read_text(encoding="utf-8"))
            res = enqueue_from_issue(report, knowledge_home=home)
        elif args.command == "refute":
            scope = _parse_scope_value(args.scope_json, flag="--scope-json") if args.scope_json is not None else None
            comparison = (
                _parse_scope_value(args.comparison_scope, flag="--comparison-scope")
                if args.comparison_scope is not None
                else None
            )
            refuted = (
                _parse_scope_value(args.refuted_scope, flag="--refuted-scope")
                if args.refuted_scope is not None
                else None
            )
            observed = (
                _parse_scope_value(args.observed_scope, flag="--observed-scope")
                if args.observed_scope is not None
                else None
            )
            evidence_refs = []
            for item in args.evidence_ref or []:
                text = item.strip()
                if text.startswith("{") or text.startswith("["):
                    evidence_refs.append(_load_json_value(item, item))
                else:
                    evidence_refs.append({"kind": "evidence", "path": text})
            res = enqueue_from_refutation(
                args.event_id,
                args.card,
                args.summary,
                claim_ids=args.claim_id or None,
                entry_id=args.entry_id,
                entry_revision=args.entry_revision,
                verification_artifact=args.verification_artifact,
                comparison_scope=comparison,
                refuted_scope=refuted,
                observed_scope=observed,
                scope=scope,
                evidence_refs=evidence_refs or None,
                knowledge_root=root,
                knowledge_home=home,
            )
        elif args.command == "deprecate":
            res = deprecate_offline_card(
                root,
                args.card,
                reason=args.reason,
                replaced_by=args.replaced_by,
                actor=args.actor,
                git_branch=args.git_branch,
                knowledge_home=home,
            )
        elif args.command == "audits":
            res = {"audits": list_audits(target_id=args.target_id, limit=args.limit, knowledge_home=home)}
        elif args.command == "rollback":
            res = rollback_online_audit(
                args.audit_id,
                rationale=args.reason,
                actor=args.actor,
                knowledge_home=home,
            )
        elif args.command in ("proposals", "list-proposals"):
            if args.proposal_id:
                prop = get_proposal(args.proposal_id, knowledge_home=home)
                if prop is None:
                    raise KnowledgeError("curation.proposal_not_found", f"proposal not found: {args.proposal_id}", exit_code=4)
                res = {"proposal": prop}
            else:
                res = {
                    "proposals": list_proposals(
                        status=args.status,
                        card_id=args.card_id,
                        limit=args.limit,
                        knowledge_home=home,
                    )
                }
        elif args.command in ("apply-proposal", "apply"):
            pid = args.proposal_id or args.proposal_arg
            if not pid:
                raise KnowledgeError("curation.proposal_id", "--proposal-id is required", exit_code=2)
            res = apply_curation_proposal(
                pid,
                knowledge_root=root,
                actor=args.actor,
                rationale=args.reason,
                knowledge_home=home,
            )
        elif args.command in ("dismiss-proposal", "dismiss"):
            pid = args.proposal_id or args.proposal_arg
            if not pid:
                raise KnowledgeError("curation.proposal_id", "--proposal-id is required", exit_code=2)
            res = dismiss_curation_proposal(
                pid,
                reason=args.reason,
                actor=args.actor,
                knowledge_home=home,
            )
        elif args.command == "confirm-offline-error":
            scope_value = _parse_scope_value(args.scope, flag="--scope") if args.scope is not None else None
            res = confirm_offline_error(
                root,
                args.card,
                rationale=args.reason,
                scope=scope_value,
                card_sha256=args.card_sha256,
                actor=args.actor,
                knowledge_home=home,
            )
        elif args.command == "clear-offline-exclusion":
            res = clear_offline_exclusion(
                args.exclusion_id,
                card_id=args.card,
                card_sha256=args.card_sha256,
                all=args.clear_all,
                rationale=args.reason,
                actor=args.actor,
                knowledge_home=home,
            )
        elif args.command == "exclusions":
            res = {
                "exclusions": list_offline_exclusions(
                    status=args.status,
                    card_id=args.card_id,
                    limit=args.limit,
                    knowledge_home=home,
                )
            }
        elif args.command == "pending":
            entries = list_entries(status="pending_review", limit=args.limit, knowledge_home=home)
            res = {"entries": entries, "pending": entries, "count": len(entries)}
        elif args.command in ("approve", "reject", "withdraw"):
            action = {"approve": "approve", "reject": "reject", "withdraw": "withdraw"}[args.command]
            res = curate_online_entry(
                args.entry_id,
                action,
                actor=args.actor,
                rationale=args.reason,
                knowledge_home=home,
            )
        elif args.command == "revise":
            updates = _parse_json_object(args.updates, flag="--updates") if args.updates else {}
            for key, value in (
                ("title", args.title),
                ("observed_fact", args.observed_fact),
                ("hypothesis", args.hypothesis),
            ):
                if value is not None:
                    updates[key] = value
            res = curate_online_entry(
                args.entry_id,
                "update",
                actor=args.actor,
                rationale=args.reason,
                updates=updates,
                knowledge_home=home,
            )
        elif args.command == "promote-draft":
            res = promote_online_to_offline_draft(
                root,
                args.entry_id,
                card_id=args.card_id,
                source_id=args.source_id,
                evidence_path=args.evidence_path,
                actor=args.actor,
                rationale=args.reason,
                knowledge_home=home,
            )
        elif args.command == "finalize-promotion":
            res = finalize_online_promotion(
                root,
                args.entry_id,
                args.card_id,
                actor=args.actor,
                rationale=args.reason,
                knowledge_home=home,
            )
        else:
            return 1
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    except KnowledgeError as exc:
        print(json.dumps({"error": exc.as_dict()}, ensure_ascii=False), file=sys.stderr)
        return exc.exit_code
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"error": {"code": "curation.input_error", "message": str(exc)}}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
