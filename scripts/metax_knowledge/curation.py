"""Auditable Online curation, rollback, and backward-compatible curation exports."""

from __future__ import annotations

import json
from pathlib import Path

from .curation_common import (
    archive_dir,
    deprecate_offline_card,
    record_audit,
    safe_archive_id,
    snapshot_revision,
)
from .exclusions import clear_offline_exclusion, confirm_offline_error
from .loader import KnowledgeError
from .online import (
    _row_to_entry,
    connect_online_db,
    list_offline_exclusions,
    open_online_db_readonly,
)
from .promotion import finalize_online_promotion, promote_online_to_offline_draft
from .proposals import (
    PROPOSAL_ACTIONS,
    apply_curation_proposal,
    create_curation_proposal,
    dismiss_curation_proposal,
    get_proposal,
    list_proposals,
)
from .signals import (
    enqueue_from_issue,
    enqueue_from_refutation,
    enqueue_from_version_scan,
)
from .trace import utcnow

_ROLLBACK_REQUIRED_KEYS = (
    "entry_id",
    "status",
    "title",
    "observed_fact",
    "hypothesis",
    "knowledge_key",
    "comparison_id",
    "domain",
    "technology",
    "contribution_kind",
    "platform",
    "sdk",
    "framework",
    "branch",
    "strategy",
    "metrics",
    "conditions",
    "counterexamples",
    "evidence_refs",
    "source_event_ids",
    "review_status",
    "superseded_by",
    "invalidated_reason",
    "promoted_card_id",
    "superseded_at",
    "revision",
)


def _ensure_no_active_sibling(con, entry_id: str, *, verb: str) -> None:
    base_id = (
        entry_id.rsplit("-v", 1)[0]
        if "-v" in entry_id and entry_id.rsplit("-v", 1)[1].isdigit()
        else entry_id
    )
    active_sibling = con.execute(
        """
        SELECT entry_id FROM online_entries
        WHERE (entry_id = ? OR entry_id LIKE ?) AND entry_id != ? AND status = 'active'
        LIMIT 1
        """,
        (base_id, f"{base_id}-v%", entry_id),
    ).fetchone()
    if active_sibling is not None:
        raise KnowledgeError(
            "curation.active_sibling_exists",
            f"cannot {verb} {entry_id} while sibling {active_sibling['entry_id']} is active",
            hint="先 supersede 或 withdraw 当前 active 版本后再恢复旧条目",
            exit_code=6,
        )


def curate_online_entry(
    entry_id: str,
    action: str,
    *,
    actor: str,
    rationale: str,
    trigger_event_ids: list[str] | None = None,
    superseded_by: str | None = None,
    promoted_card_id: str | None = None,
    updates: dict | None = None,
    expected_revision: int | None = None,
    append_counterexamples: bool = False,
    knowledge_home: Path | str | None = None,
    connection=None,
) -> dict:
    """Archive current Online Knowledge entry, then apply a maintainer/curation action."""
    if action == "revise":
        action = "update"
    if action not in ("supersede", "reject", "promote", "update", "approve", "withdraw"):
        raise KnowledgeError("curation.invalid_action", f"unsupported online action: {action}", exit_code=2)
    own = connection is None
    con = connection or connect_online_db(knowledge_home)
    try:
        if own:
            con.execute("BEGIN IMMEDIATE")
        row = con.execute(
            "SELECT * FROM online_entries WHERE entry_id = ?", (entry_id,)
        ).fetchone()
        if row is None:
            raise KnowledgeError("curation.not_found", f"online entry not found: {entry_id}", exit_code=4)
        before = _row_to_entry(row)
        before_rev = int(before.get("revision") or 1)
        if expected_revision is not None and before_rev != int(expected_revision):
            raise KnowledgeError(
                "curation.revision_conflict",
                f"online entry {entry_id} is at revision {before_rev}, expected {expected_revision}",
                exit_code=6,
            )
        now = utcnow()
        if action == "approve":
            if before.get("status") != "pending_review":
                raise KnowledgeError(
                    "curation.invalid_transition",
                    f"approve requires pending_review status, got {before.get('status')}",
                    exit_code=6,
                )
            _ensure_no_active_sibling(con, entry_id, verb="approve")
            cur = con.execute(
                """
                UPDATE online_entries
                SET status = 'active', review_status = 'verified',
                    invalidated_reason = NULL, superseded_by = NULL, superseded_at = NULL,
                    updated_at = ?, revision = COALESCE(revision, 1) + 1
                WHERE entry_id = ? AND COALESCE(revision, 1) = ?
                """,
                (now, entry_id, before_rev),
            )
        elif action == "supersede":
            cur = con.execute(
                """
                UPDATE online_entries
                SET status = 'superseded', superseded_by = ?, invalidated_reason = ?,
                    superseded_at = ?, updated_at = ?, revision = COALESCE(revision, 1) + 1
                WHERE entry_id = ? AND COALESCE(revision, 1) = ?
                """,
                (superseded_by or "", rationale, now, now, entry_id, before_rev),
            )
        elif action == "reject":
            cur = con.execute(
                """
                UPDATE online_entries
                SET status = 'rejected', invalidated_reason = ?, superseded_at = ?,
                    updated_at = ?, revision = COALESCE(revision, 1) + 1
                WHERE entry_id = ? AND COALESCE(revision, 1) = ?
                """,
                (rationale, now, now, entry_id, before_rev),
            )
        elif action == "withdraw":
            cur = con.execute(
                """
                UPDATE online_entries
                SET status = 'withdrawn', invalidated_reason = ?, superseded_at = ?,
                    updated_at = ?, revision = COALESCE(revision, 1) + 1
                WHERE entry_id = ? AND COALESCE(revision, 1) = ?
                """,
                (rationale, now, now, entry_id, before_rev),
            )
        elif action == "promote":
            if before.get("status") != "active":
                raise KnowledgeError(
                    "curation.invalid_transition",
                    f"promote requires active status, got {before.get('status')}",
                    exit_code=6,
                )
            target_card = str(promoted_card_id or "").strip()
            if not target_card:
                raise KnowledgeError(
                    "curation.promoted_card_missing",
                    "promote requires a non-empty promoted_card_id",
                    exit_code=2,
                )
            cur = con.execute(
                """
                UPDATE online_entries
                SET status = 'promoted', promoted_card_id = ?, updated_at = ?,
                    revision = COALESCE(revision, 1) + 1
                WHERE entry_id = ? AND COALESCE(revision, 1) = ?
                """,
                (target_card, now, entry_id, before_rev),
            )
        else:
            patch = updates if isinstance(updates, dict) else {}
            metrics = patch.get("metrics", before.get("metrics"))
            conditions = patch.get("conditions", before.get("conditions"))
            counterexamples = patch.get("counterexamples", before.get("counterexamples"))
            evidence_refs = patch.get("evidence_refs", before.get("evidence_refs"))
            if metrics is not None and not isinstance(metrics, dict):
                raise KnowledgeError("curation.invalid_updates", "updates.metrics must be an object", exit_code=2)
            if conditions is not None and not isinstance(conditions, dict):
                raise KnowledgeError("curation.invalid_updates", "updates.conditions must be an object", exit_code=2)
            if counterexamples is not None and not isinstance(counterexamples, list):
                raise KnowledgeError("curation.invalid_updates", "updates.counterexamples must be a list", exit_code=2)
            if append_counterexamples and "counterexamples" in patch:
                existing_ce = list(before.get("counterexamples") or [])
                seen_ce = {json.dumps(x, ensure_ascii=False, sort_keys=True) for x in existing_ce}
                merged_ce = list(existing_ce)
                for item in counterexamples or []:
                    key = json.dumps(item, ensure_ascii=False, sort_keys=True)
                    if key not in seen_ce:
                        merged_ce.append(item)
                        seen_ce.add(key)
                counterexamples = merged_ce
            if evidence_refs is not None and not isinstance(evidence_refs, list):
                raise KnowledgeError("curation.invalid_updates", "updates.evidence_refs must be a list", exit_code=2)
            cur = con.execute(
                """
                UPDATE online_entries
                SET title = COALESCE(?, title),
                    observed_fact = COALESCE(?, observed_fact),
                    hypothesis = COALESCE(?, hypothesis),
                    metrics_json = ?, conditions_json = ?, counterexamples_json = ?,
                    evidence_json = ?, updated_at = ?,
                    revision = COALESCE(revision, 1) + 1
                WHERE entry_id = ? AND COALESCE(revision, 1) = ?
                """,
                (
                    patch.get("title"),
                    patch.get("observed_fact"),
                    patch.get("hypothesis"),
                    json.dumps(metrics or {}, ensure_ascii=False, sort_keys=True),
                    json.dumps(conditions or {}, ensure_ascii=False, sort_keys=True),
                    json.dumps(list(counterexamples or []), ensure_ascii=False, sort_keys=True),
                    json.dumps(list(evidence_refs or []), ensure_ascii=False, sort_keys=True),
                    now,
                    entry_id,
                    before_rev,
                ),
            )
        if cur.rowcount != 1:
            raise KnowledgeError(
                "curation.revision_conflict",
                f"concurrent modification detected for online entry {entry_id} at revision {before_rev}",
                exit_code=6,
            )
        after = _row_to_entry(
            con.execute("SELECT * FROM online_entries WHERE entry_id = ?", (entry_id,)).fetchone()
        )
        audit = record_audit(
            "online",
            entry_id,
            action,
            actor,
            rationale,
            before_snapshot=before,
            after_snapshot=after,
            trigger_event_ids=trigger_event_ids,
            knowledge_home=knowledge_home,
            connection=con,
            before_revision=before.get("revision"),
            after_revision=after.get("revision"),
        )
        if own:
            con.commit()
        return {"entry": after, "audit": audit}
    except Exception:
        if own:
            con.rollback()
        raise
    finally:
        if own:
            con.close()


def rollback_online_audit(
    audit_id: str,
    *,
    actor: str = "human",
    rationale: str = "rollback curation",
    knowledge_home: Path | str | None = None,
) -> dict:
    """Restore an Online entry once, bumping revision monotonically with exact-revision guard."""
    aid = safe_archive_id(audit_id, code="curation.audit_missing", label="audit_id", exit_code=4)
    archive_path = archive_dir(knowledge_home) / f"{aid}.json"
    if not archive_path.is_file():
        raise KnowledgeError("curation.audit_missing", f"audit archive not found: {aid}", exit_code=4)
    try:
        archived = json.loads(archive_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise KnowledgeError("curation.audit_invalid", f"invalid audit archive {aid}: {exc}", exit_code=2) from exc
    if archived.get("target_layer") != "online" or not isinstance(archived.get("before_snapshot"), dict):
        raise KnowledgeError("curation.rollback_unsupported", f"audit {aid} cannot be auto-rolled back", exit_code=2)
    snap = archived["before_snapshot"]
    missing = [key for key in _ROLLBACK_REQUIRED_KEYS if key not in snap]
    if missing:
        raise KnowledgeError(
            "curation.rollback_incomplete_snapshot",
            f"audit {aid} before_snapshot is incomplete (missing: {', '.join(missing[:8])})",
            exit_code=2,
        )
    eid = snap.get("entry_id")
    if not isinstance(eid, str) or not eid or eid != archived.get("target_id"):
        raise KnowledgeError(
            "curation.rollback_incomplete_snapshot",
            f"audit {aid} snapshot entry_id does not match target_id",
            exit_code=2,
        )
    expected_after = snapshot_revision({"revision": archived.get("after_revision")})
    if expected_after is None:
        expected_after = snapshot_revision(archived.get("after_snapshot"))
    if expected_after is None:
        raise KnowledgeError(
            "curation.rollback_unverifiable",
            f"audit {aid} has no valid after_revision; refusing unverifiable rollback",
            exit_code=2,
        )
    con = connect_online_db(knowledge_home)
    try:
        con.execute("BEGIN IMMEDIATE")
        already = con.execute(
            "SELECT audit_id FROM curation_audit WHERE action = 'rollback' AND rolled_back_audit_id = ? LIMIT 1",
            (aid,),
        ).fetchone()
        if already is not None:
            raise KnowledgeError(
                "curation.rollback_conflict",
                f"audit {aid} was already rolled back by {already['audit_id']}",
                exit_code=6,
            )
        row = con.execute("SELECT * FROM online_entries WHERE entry_id = ?", (eid,)).fetchone()
        if row is None:
            raise KnowledgeError("curation.not_found", f"online entry not found: {eid}", exit_code=4)
        current = _row_to_entry(row)
        current_rev = int(current.get("revision") or 1)
        if current_rev != expected_after:
            raise KnowledgeError(
                "curation.rollback_conflict",
                f"stale rollback rejected: online entry {eid} is at revision {current_rev}, "
                f"audit {aid} expects after_revision {expected_after}",
                hint="重新检查当前条目并针对最新修订生成新的审计/回退",
                exit_code=6,
            )
        if snap.get("status") == "active":
            _ensure_no_active_sibling(con, eid, verb="rollback")
        new_rev = current_rev + 1
        now = utcnow()
        cur = con.execute(
            """
            UPDATE online_entries
            SET status = ?, title = ?, observed_fact = ?, hypothesis = ?,
                knowledge_key = ?, comparison_id = ?, domain = ?, technology = ?,
                contribution_kind = ?, platform = ?, sdk = ?, framework = ?, branch = ?,
                strategy = ?, metrics_json = ?, conditions_json = ?,
                counterexamples_json = ?, evidence_json = ?, source_event_ids = ?,
                review_status = ?, superseded_by = ?, invalidated_reason = ?,
                promoted_card_id = ?, superseded_at = ?, revision = ?, updated_at = ?
            WHERE entry_id = ? AND revision = ?
            """,
            (
                snap["status"],
                snap["title"],
                snap["observed_fact"],
                snap["hypothesis"],
                snap["knowledge_key"],
                snap["comparison_id"],
                snap["domain"],
                snap["technology"],
                snap["contribution_kind"],
                snap["platform"],
                snap["sdk"],
                snap["framework"],
                snap["branch"],
                snap["strategy"],
                json.dumps(snap["metrics"] or {}, ensure_ascii=False, sort_keys=True),
                json.dumps(snap["conditions"] or {}, ensure_ascii=False, sort_keys=True),
                json.dumps(list(snap["counterexamples"] or []), ensure_ascii=False, sort_keys=True),
                json.dumps(list(snap["evidence_refs"] or []), ensure_ascii=False, sort_keys=True),
                json.dumps(list(snap["source_event_ids"] or []), ensure_ascii=False, sort_keys=True),
                snap["review_status"],
                snap["superseded_by"],
                snap["invalidated_reason"],
                snap["promoted_card_id"],
                snap["superseded_at"],
                new_rev,
                now,
                eid,
                current_rev,
            ),
        )
        if cur.rowcount != 1:
            raise KnowledgeError(
                "curation.rollback_conflict",
                f"concurrent modification rejected for online entry {eid}",
                exit_code=6,
            )
        restored = _row_to_entry(
            con.execute("SELECT * FROM online_entries WHERE entry_id = ?", (eid,)).fetchone()
        )
        rb_audit = record_audit(
            "online",
            eid,
            "rollback",
            actor,
            f"{rationale} (from {aid})",
            before_snapshot=current,
            after_snapshot=restored,
            trigger_event_ids=[aid],
            knowledge_home=knowledge_home,
            connection=con,
            before_revision=current_rev,
            after_revision=new_rev,
            rolled_back_audit_id=aid,
        )
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()
    return {"entry": restored, "audit": rb_audit}


def list_audits(*, target_id: str | None = None, limit: int = 30, knowledge_home: Path | str | None = None) -> list[dict]:
    safe_limit = max(1, int(limit))
    con = open_online_db_readonly(knowledge_home)
    if con is None:
        return []
    try:
        try:
            if target_id:
                rows = con.execute(
                    "SELECT * FROM curation_audit WHERE target_id = ? ORDER BY created_at DESC LIMIT ?",
                    (target_id, safe_limit),
                ).fetchall()
            else:
                rows = con.execute(
                    "SELECT * FROM curation_audit ORDER BY created_at DESC LIMIT ?", (safe_limit,)
                ).fetchall()
        except Exception:
            return []
        out = []
        for r in rows:
            item = dict(r)
            item["trigger_event_ids"] = json.loads(item["trigger_event_ids"] or "[]")
            out.append(item)
        return out
    finally:
        con.close()


__all__ = [
    "apply_curation_proposal",
    "clear_offline_exclusion",
    "confirm_offline_error",
    "create_curation_proposal",
    "curate_online_entry",
    "deprecate_offline_card",
    "dismiss_curation_proposal",
    "enqueue_from_issue",
    "enqueue_from_refutation",
    "enqueue_from_version_scan",
    "finalize_online_promotion",
    "get_proposal",
    "list_audits",
    "list_offline_exclusions",
    "list_proposals",
    "promote_online_to_offline_draft",
    "PROPOSAL_ACTIONS",
    "record_audit",
    "rollback_online_audit",
]
