"""Auditable Online & Offline curation: archive before write, soft-invalidate, deprecate, rollback."""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import re
import uuid
from pathlib import Path

import yaml

from .events import enqueue_curation
from .loader import (
    KnowledgeError,
    canonical_json,
    load_repo,
    resolve_knowledge_root,
    split_frontmatter,
)
from .online import (
    connect_online_db,
    get_entry,
    list_offline_exclusions,
    open_online_db_readonly,
    resolve_knowledge_home,
    _row_to_exclusion,
)
from .trace import utcnow


def _archive_dir(knowledge_home: Path | str | None = None) -> Path:
    d = resolve_knowledge_home(knowledge_home) / "curation_archive"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _write_json_atomic(path: Path, payload: dict) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    tmp.replace(path)


def _snapshot_revision(snapshot) -> int | None:
    if isinstance(snapshot, dict):
        value = snapshot.get("revision")
        if isinstance(value, int) and not isinstance(value, bool):
            return value
        if isinstance(value, str) and value.strip().isdigit():
            return int(value.strip())
    return None


def _normalize_card_id(card_id: str) -> str:
    cid = str(card_id or "").strip()
    if cid.startswith("knowledge/"):
        cid = cid[len("knowledge/") :]
    if cid.endswith(".md"):
        cid = cid[:-3]
    return cid.strip("/")


def _card_file(root: Path, card_id: str) -> Path:
    cid = _normalize_card_id(card_id)
    if not cid or cid.startswith("/") or "\\" in cid or ".." in cid.split("/"):
        raise KnowledgeError("curation.card_id", f"invalid card id: {card_id}", exit_code=2)
    return root / "knowledge" / f"{cid}.md"


def _card_sha_for(root: Path | None, card_id: str | None) -> str | None:
    if not root or not card_id:
        return None
    try:
        p = _card_file(root, card_id)
    except KnowledgeError:
        return None
    if p.is_file():
        return hashlib.sha256(p.read_bytes()).hexdigest()
    return None


def record_audit(
    target_layer: str,
    target_id: str,
    action: str,
    actor: str,
    rationale: str,
    *,
    before_snapshot: dict | str | None = None,
    after_snapshot: dict | str | None = None,
    trigger_event_ids: list[str] | None = None,
    git_branch: str | None = None,
    knowledge_home: Path | str | None = None,
    connection=None,
    before_revision: int | None = None,
    after_revision: int | None = None,
) -> dict:
    """Write immutable audit archive file + SQLite curation_audit row before/during curation."""
    now = utcnow()
    seed = f"{target_layer}|{target_id}|{action}|{now}|{rationale}"
    audit_id = "aud-" + hashlib.sha256(seed.encode("utf-8")).hexdigest()[:12]
    archive_path = _archive_dir(knowledge_home) / f"{audit_id}.json"
    if before_revision is None:
        before_revision = _snapshot_revision(before_snapshot)
    if after_revision is None:
        after_revision = _snapshot_revision(after_snapshot)

    record = {
        "schema_version": "metax-knowledge.curation-audit.v1",
        "audit_id": audit_id,
        "target_layer": target_layer,
        "target_id": target_id,
        "action": action,
        "actor": actor,
        "trigger_event_ids": list(trigger_event_ids or []),
        "rationale": rationale,
        "before_snapshot": before_snapshot,
        "after_snapshot": after_snapshot,
        "before_revision": before_revision,
        "after_revision": after_revision,
        "git_branch": git_branch,
        "created_at": now,
    }
    _write_json_atomic(archive_path, record)

    own = connection is None
    con = connection or connect_online_db(knowledge_home)
    try:
        con.execute(
            """
            INSERT INTO curation_audit (
                audit_id, target_layer, target_id, action, actor,
                trigger_event_ids, rationale, before_snapshot, after_snapshot,
                before_revision, after_revision, archive_file, git_branch, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                audit_id,
                target_layer,
                target_id,
                action,
                actor,
                json.dumps(record["trigger_event_ids"], ensure_ascii=False),
                rationale,
                json.dumps(before_snapshot, ensure_ascii=False, sort_keys=True) if before_snapshot is not None else None,
                json.dumps(after_snapshot, ensure_ascii=False, sort_keys=True) if after_snapshot is not None else None,
                before_revision,
                after_revision,
                archive_path.name,
                git_branch,
                now,
            ),
        )
        if own:
            con.commit()
    except Exception:
        if own:
            con.rollback()
        raise
    finally:
        if own:
            con.close()
    record["archive_file"] = str(archive_path)
    return record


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
    knowledge_home: Path | str | None = None,
    connection=None,
) -> dict:
    """Archive current Online Knowledge entry, then apply a maintainer/curation action.

    Every state-changing action bumps the row ``revision`` so audit rollback can
    reject stale snapshots instead of clobbering later corrections.
    """
    if action == "revise":
        action = "update"
    if action not in ("supersede", "reject", "promote", "update", "approve", "withdraw"):
        raise KnowledgeError("curation.invalid_action", f"unsupported online action: {action}", exit_code=2)
    own = connection is None
    con = connection or connect_online_db(knowledge_home)
    try:
        row = con.execute(
            "SELECT * FROM online_entries WHERE entry_id = ?", (entry_id,)
        ).fetchone()
        if row is None:
            raise KnowledgeError("curation.not_found", f"online entry not found: {entry_id}", exit_code=4)
        from .online import _row_to_entry

        before = _row_to_entry(row)
        now = utcnow()
        if action == "supersede":
            con.execute(
                """
                UPDATE online_entries
                SET status = 'superseded', superseded_by = ?, invalidated_reason = ?,
                    superseded_at = ?, updated_at = ?, revision = COALESCE(revision, 1) + 1
                WHERE entry_id = ?
                """,
                (superseded_by or "", rationale, now, now, entry_id),
            )
        elif action == "reject":
            con.execute(
                """
                UPDATE online_entries
                SET status = 'rejected', invalidated_reason = ?, superseded_at = ?,
                    updated_at = ?, revision = COALESCE(revision, 1) + 1
                WHERE entry_id = ?
                """,
                (rationale, now, now, entry_id),
            )
        elif action == "withdraw":
            con.execute(
                """
                UPDATE online_entries
                SET status = 'withdrawn', invalidated_reason = ?, superseded_at = ?,
                    updated_at = ?, revision = COALESCE(revision, 1) + 1
                WHERE entry_id = ?
                """,
                (rationale, now, now, entry_id),
            )
        elif action == "approve":
            con.execute(
                """
                UPDATE online_entries
                SET status = 'active', review_status = 'verified',
                    invalidated_reason = NULL, superseded_by = NULL, superseded_at = NULL,
                    updated_at = ?, revision = COALESCE(revision, 1) + 1
                WHERE entry_id = ?
                """,
                (now, entry_id),
            )
        elif action == "promote":
            con.execute(
                """
                UPDATE online_entries
                SET status = 'promoted', promoted_card_id = ?, updated_at = ?,
                    revision = COALESCE(revision, 1) + 1
                WHERE entry_id = ?
                """,
                (promoted_card_id or "", now, entry_id),
            )
        elif action == "update":
            patch = updates if isinstance(updates, dict) else {}
            metrics = patch.get("metrics", before.get("metrics"))
            conditions = patch.get("conditions", before.get("conditions"))
            counterexamples = patch.get("counterexamples", before.get("counterexamples"))
            evidence_refs = patch.get("evidence_refs", before.get("evidence_refs"))
            con.execute(
                """
                UPDATE online_entries
                SET title = COALESCE(?, title),
                    observed_fact = COALESCE(?, observed_fact),
                    hypothesis = COALESCE(?, hypothesis),
                    metrics_json = ?, conditions_json = ?, counterexamples_json = ?,
                    evidence_json = ?, updated_at = ?,
                    revision = COALESCE(revision, 1) + 1
                WHERE entry_id = ?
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
                ),
            )
        after_row = con.execute(
            "SELECT * FROM online_entries WHERE entry_id = ?", (entry_id,)
        ).fetchone()
        after = _row_to_entry(after_row)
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
    """Restore an Online Knowledge entry only when the archived after_revision still matches."""
    archive_path = _archive_dir(knowledge_home) / f"{audit_id}.json"
    if not archive_path.is_file():
        raise KnowledgeError("curation.audit_missing", f"audit archive not found: {audit_id}", exit_code=4)
    archived = json.loads(archive_path.read_text(encoding="utf-8"))
    if archived.get("target_layer") != "online" or not isinstance(archived.get("before_snapshot"), dict):
        raise KnowledgeError("curation.rollback_unsupported", f"audit {audit_id} cannot be auto-rolled back", exit_code=2)

    snap = archived["before_snapshot"]
    eid = snap["entry_id"]
    current = get_entry(eid, knowledge_home=knowledge_home)
    if current is None:
        raise KnowledgeError("curation.not_found", f"online entry not found: {eid}", exit_code=4)
    expected_after = archived.get("after_revision")
    if expected_after is None:
        expected_after = _snapshot_revision(archived.get("after_snapshot"))
    if expected_after is None:
        raise KnowledgeError(
            "curation.rollback_unverifiable",
            f"audit {audit_id} has no after_revision; refusing unverifiable rollback",
            exit_code=2,
        )
    current_rev = current.get("revision")
    if int(current_rev) != int(expected_after):
        raise KnowledgeError(
            "curation.rollback_conflict",
            f"stale rollback rejected: online entry {eid} is at revision {current_rev}, "
            f"audit {audit_id} expects after_revision {expected_after}",
            hint="重新检查当前条目并针对最新修订生成新的审计/回退",
            exit_code=6,
        )

    def pick(key: str, default=None):
        return snap[key] if key in snap else current.get(key, default)

    now = utcnow()
    con = connect_online_db(knowledge_home)
    try:
        con.execute(
            """
            UPDATE online_entries
            SET status = ?, title = ?, observed_fact = ?, hypothesis = ?,
                comparison_id = ?, domain = ?, technology = ?, contribution_kind = ?,
                platform = ?, sdk = ?, framework = ?, branch = ?, strategy = ?,
                metrics_json = ?, conditions_json = ?, counterexamples_json = ?,
                evidence_json = ?, source_event_ids = ?, review_status = ?,
                superseded_by = ?, invalidated_reason = ?, promoted_card_id = ?,
                superseded_at = ?, revision = ?, updated_at = ?
            WHERE entry_id = ?
            """,
            (
                pick("status", "active"),
                pick("title", ""),
                pick("observed_fact", ""),
                pick("hypothesis", ""),
                pick("comparison_id", ""),
                pick("domain", "inference"),
                pick("technology", "unknown"),
                pick("contribution_kind", "observation"),
                pick("platform"),
                pick("sdk"),
                pick("framework"),
                pick("branch"),
                pick("strategy"),
                json.dumps(pick("metrics", {}) or {}, ensure_ascii=False, sort_keys=True),
                json.dumps(pick("conditions", {}) or {}, ensure_ascii=False, sort_keys=True),
                json.dumps(list(pick("counterexamples", []) or []), ensure_ascii=False, sort_keys=True),
                json.dumps(list(pick("evidence_refs", []) or []), ensure_ascii=False, sort_keys=True),
                json.dumps(list(pick("source_event_ids", []) or []), ensure_ascii=False, sort_keys=True),
                pick("review_status", "verified"),
                pick("superseded_by"),
                pick("invalidated_reason"),
                pick("promoted_card_id"),
                pick("superseded_at"),
                int(pick("revision", 1) or 1),
                now,
                eid,
            ),
        )
        con.commit()
    finally:
        con.close()

    restored = get_entry(eid, knowledge_home=knowledge_home)
    rb_audit = record_audit(
        "online",
        eid,
        "rollback",
        actor,
        f"{rationale} (from {audit_id})",
        before_snapshot=current,
        after_snapshot=restored,
        trigger_event_ids=[audit_id],
        knowledge_home=knowledge_home,
        before_revision=current.get("revision"),
        after_revision=restored.get("revision"),
    )
    return {"entry": restored, "audit": rb_audit}


def append_daily_log(knowledge_root: Path, summary_line: str) -> Path:
    """Append a dated curation line to logs/YYYY-MM-DD.md per ADR 0005."""
    today = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d")
    log_path = knowledge_root / "logs" / f"{today}.md"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    if not log_path.exists():
        log_path.write_text(f"# {today} 变更日志\n\n", encoding="utf-8")
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(f"- {summary_line}\n")
    return log_path


def deprecate_offline_card(
    knowledge_root: Path | str,
    card_id: str,
    *,
    reason: str,
    replaced_by: str | None = None,
    actor: str = "agent:curate",
    trigger_event_ids: list[str] | None = None,
    git_branch: str | None = None,
    knowledge_home: Path | str | None = None,
    connection=None,
) -> dict:
    """Archive an Offline Knowledge card, mark status: deprecated (ADR 0005), and log to logs/YYYY-MM-DD.md."""
    root, _ = resolve_knowledge_root(str(knowledge_root))
    cid = _normalize_card_id(card_id)
    card_path = _card_file(root, cid)
    if not card_path.is_file():
        raise KnowledgeError("curation.card_missing", f"offline card not found: {cid}", exit_code=4)

    before_text = card_path.read_text(encoding="utf-8")
    fm, body = split_frontmatter(before_text, str(card_path))
    today = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d")
    fm["status"] = "deprecated"
    fm["deprecated_reason"] = reason
    fm["updated_at"] = today
    if replaced_by:
        fm["replaced_by"] = replaced_by

    fm_yaml = yaml.safe_dump(fm, allow_unicode=True, sort_keys=False).strip()
    after_text = f"---\n{fm_yaml}\n---\n{body.lstrip()}"
    card_path.write_text(after_text, encoding="utf-8")

    log_path = append_daily_log(
        root,
        f"[curation:{actor}] deprecate `{cid}`: {reason}"
        + (f" (replaced_by: `{replaced_by}`)" if replaced_by else ""),
    )
    audit = record_audit(
        "offline",
        cid,
        "deprecate",
        actor,
        reason,
        before_snapshot=before_text,
        after_snapshot=after_text,
        trigger_event_ids=trigger_event_ids,
        git_branch=git_branch,
        knowledge_home=knowledge_home,
        connection=connection,
    )
    return {"card_id": cid, "card_path": str(card_path), "daily_log": str(log_path), "audit": audit}


def list_audits(*, target_id: str | None = None, limit: int = 30, knowledge_home: Path | str | None = None) -> list[dict]:
    con = connect_online_db(knowledge_home)
    try:
        if target_id:
            rows = con.execute(
                "SELECT * FROM curation_audit WHERE target_id = ? ORDER BY created_at DESC LIMIT ?",
                (target_id, limit),
            ).fetchall()
        else:
            rows = con.execute(
                "SELECT * FROM curation_audit ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
        out = []
        for r in rows:
            item = dict(r)
            item["trigger_event_ids"] = json.loads(item["trigger_event_ids"] or "[]")
            out.append(item)
        return out
    finally:
        con.close()


# ---------------------------------------------------------------------------
# Offline curation proposals (persistent work queue when direct writes are off)


PROPOSAL_ACTIONS = ("revise", "narrow_scope", "add_version", "deprecate")


def _normalize_proposal_action(value) -> str | None:
    raw = str(value or "").strip().lower().replace("-", "_").replace(" ", "_")
    aliases = {
        "revise": "revise",
        "update": "revise",
        "fix": "revise",
        "edit": "revise",
        "narrow_scope": "narrow_scope",
        "narrow": "narrow_scope",
        "narrowscope": "narrow_scope",
        "add_version": "add_version",
        "addversion": "add_version",
        "version": "add_version",
        "deprecate": "deprecate",
        "deprecated": "deprecate",
    }
    return aliases.get(raw)


def _normalize_scope(scope) -> dict:
    if scope is None:
        return {}
    if isinstance(scope, dict):
        return dict(scope)
    if isinstance(scope, str):
        raw = scope.strip()
        if not raw:
            return {}
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                return parsed
        except (TypeError, ValueError):
            pass
        pairs = {}
        for part in re.split(r"[,;]", raw):
            if "=" in part:
                key, value = part.split("=", 1)
                key = key.strip()
                value = value.strip()
                if key:
                    if "," in value:
                        pairs[key] = [v.strip() for v in value.split(",") if v.strip()]
                    else:
                        pairs[key] = value
        if pairs:
            return pairs
        return {"raw": raw}
    if isinstance(scope, (list, tuple)):
        return {"items": list(scope)}
    return {"raw": str(scope)}


def _normalize_evidence(evidence) -> list:
    if evidence is None:
        return []
    if isinstance(evidence, list):
        return list(evidence)
    if isinstance(evidence, (str, dict)):
        return [evidence]
    return [str(evidence)]


def _row_to_proposal(row) -> dict:
    item = dict(row)
    try:
        item["scope"] = json.loads(item.pop("scope_json", None) or "{}")
    except (TypeError, ValueError):
        item["scope"] = {}
    try:
        item["evidence"] = json.loads(item.pop("evidence_json", None) or "[]")
    except (TypeError, ValueError):
        item["evidence"] = []
    try:
        item["source_task_ids"] = json.loads(item.pop("source_task_ids", None) or "[]")
    except (TypeError, ValueError):
        item["source_task_ids"] = []
    item["target_card_id"] = item.get("card_id")
    item["version"] = item.get("card_version") or (
        str(item.get("card_sha256"))[:12] if item.get("card_sha256") else None
    )
    return item


def _proposal_archive_payload(proposal: dict) -> dict:
    payload = {k: v for k, v in proposal.items() if k not in ("archive_path",)}
    payload["schema_version"] = "metax-knowledge.curation-proposal.v1"
    return payload


def create_curation_proposal(
    target_card_id: str | None = None,
    *,
    card_id: str | None = None,
    knowledge_root: Path | str | None = None,
    rationale: str = "",
    scope=None,
    evidence=None,
    suggested_action: str = "revise",
    replaced_by: str | None = None,
    suggested_patch=None,
    status: str = "pending",
    source_task_ids: list[str] | None = None,
    source_signal_type: str | None = None,
    source_event_id: str | None = None,
    actor: str = "agent:curate",
    card_sha256: str | None = None,
    card_version: str | None = None,
    knowledge_home: Path | str | None = None,
    connection=None,
    proposal_id: str | None = None,
) -> dict:
    """Persist a structured Offline curation proposal (SQLite row + archive JSON)."""
    cid = _normalize_card_id(card_id or target_card_id or "")
    if not cid:
        raise KnowledgeError("curation.proposal_card_missing", "proposal requires card_id", exit_code=2)
    action = _normalize_proposal_action(suggested_action)
    if action is None:
        raise KnowledgeError(
            "curation.proposal_action",
            f"unsupported proposal suggested_action: {suggested_action}",
            hint=f"allowed: {', '.join(PROPOSAL_ACTIONS)}",
            exit_code=2,
        )
    if status not in ("pending", "applied", "dismissed"):
        raise KnowledgeError("curation.proposal_status", f"unsupported proposal status: {status}", exit_code=2)
    root = Path(knowledge_root).resolve() if knowledge_root else None
    sha = card_sha256 or _card_sha_for(root, cid)
    version = card_version or (sha[:12] if sha else None)
    normalized_scope = _normalize_scope(scope)
    normalized_evidence = _normalize_evidence(evidence)
    task_ids = list(dict.fromkeys(str(x) for x in (source_task_ids or []) if str(x).strip()))
    if isinstance(suggested_patch, (dict, list)):
        patch_value = json.dumps(suggested_patch, ensure_ascii=False, sort_keys=True)
    elif suggested_patch is None:
        patch_value = None
    else:
        patch_value = str(suggested_patch)
    seed = canonical_json(
        [
            cid,
            sha,
            rationale,
            normalized_scope,
            normalized_evidence,
            action,
            replaced_by,
            patch_value,
            task_ids,
            source_signal_type,
        ]
    )
    pid = proposal_id or ("prop-" + hashlib.sha256(seed.encode("utf-8")).hexdigest()[:12])
    now = utcnow()
    own = connection is None
    con = connection or connect_online_db(knowledge_home)
    try:
        existing = con.execute(
            "SELECT * FROM curation_proposals WHERE proposal_id = ?", (pid,)
        ).fetchone()
        if existing is not None:
            return _row_to_proposal(existing)
        archive_path = _archive_dir(knowledge_home) / f"{pid}.json"
        record = {
            "schema_version": "metax-knowledge.curation-proposal.v1",
            "proposal_id": pid,
            "card_id": cid,
            "target_card_id": cid,
            "card_sha256": sha,
            "card_version": version,
            "version": version,
            "rationale": rationale,
            "scope": normalized_scope,
            "evidence": normalized_evidence,
            "suggested_action": action,
            "replaced_by": replaced_by,
            "suggested_patch": patch_value,
            "status": status,
            "source_task_ids": task_ids,
            "source_signal_type": source_signal_type,
            "source_event_id": source_event_id,
            "actor": actor,
            "created_at": now,
            "updated_at": now,
            "applied_at": None,
            "applied_audit_id": None,
            "dismissed_at": None,
            "dismissal_reason": None,
        }
        _write_json_atomic(archive_path, record)
        con.execute(
            """
            INSERT INTO curation_proposals (
                proposal_id, card_id, card_sha256, card_version, rationale,
                scope_json, evidence_json, suggested_action, replaced_by,
                suggested_patch, status, source_task_ids, source_signal_type,
                source_event_id, actor, archive_file, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pid,
                cid,
                sha,
                version,
                rationale,
                json.dumps(normalized_scope, ensure_ascii=False, sort_keys=True),
                json.dumps(normalized_evidence, ensure_ascii=False, sort_keys=True),
                action,
                replaced_by,
                patch_value,
                status,
                json.dumps(task_ids, ensure_ascii=False),
                source_signal_type,
                source_event_id,
                actor,
                str(archive_path),
                now,
                now,
            ),
        )
        if own:
            con.commit()
        row = con.execute(
            "SELECT * FROM curation_proposals WHERE proposal_id = ?", (pid,)
        ).fetchone()
        return _row_to_proposal(row)
    except Exception:
        if own:
            con.rollback()
        raise
    finally:
        if own:
            con.close()


def get_proposal(proposal_id: str, *, knowledge_home: Path | str | None = None) -> dict | None:
    con = open_online_db_readonly(knowledge_home)
    if con is None:
        return None
    try:
        try:
            row = con.execute(
                "SELECT * FROM curation_proposals WHERE proposal_id = ?", (proposal_id,)
            ).fetchone()
        except Exception:
            return None
        return _row_to_proposal(row) if row is not None else None
    finally:
        con.close()


def list_proposals(
    *,
    status: str | None = None,
    card_id: str | None = None,
    limit: int = 50,
    knowledge_home: Path | str | None = None,
) -> list[dict]:
    con = open_online_db_readonly(knowledge_home)
    if con is None:
        return []
    try:
        clauses: list[str] = []
        params: list = []
        if status and status != "all":
            clauses.append("status = ?")
            params.append(status)
        if card_id:
            clauses.append("card_id = ?")
            params.append(_normalize_card_id(card_id))
        where = ("WHERE " + " AND ".join(clauses)) if clauses else ""
        try:
            rows = con.execute(
                f"SELECT * FROM curation_proposals {where} ORDER BY created_at DESC, proposal_id DESC LIMIT ?",
                [*params, max(1, int(limit))],
            ).fetchall()
        except Exception:
            return []
        return [_row_to_proposal(r) for r in rows]
    finally:
        con.close()


def _refresh_proposal_archive(proposal: dict, knowledge_home: Path | str | None) -> None:
    archive_file = proposal.get("archive_file")
    path = Path(archive_file) if archive_file else _archive_dir(knowledge_home) / f"{proposal['proposal_id']}.json"
    try:
        _write_json_atomic(path, _proposal_archive_payload(proposal))
    except OSError:
        pass


def dismiss_curation_proposal(
    proposal_id: str,
    *,
    reason: str = "",
    actor: str = "human",
    knowledge_home: Path | str | None = None,
    connection=None,
) -> dict:
    own = connection is None
    con = connection or connect_online_db(knowledge_home)
    try:
        row = con.execute(
            "SELECT * FROM curation_proposals WHERE proposal_id = ?", (proposal_id,)
        ).fetchone()
        if row is None:
            raise KnowledgeError("curation.proposal_not_found", f"proposal not found: {proposal_id}", exit_code=4)
        before = _row_to_proposal(row)
        if before["status"] != "pending":
            raise KnowledgeError(
                "curation.proposal_not_pending",
                f"proposal {proposal_id} is {before['status']}, not pending",
                exit_code=6,
            )
        now = utcnow()
        con.execute(
            """
            UPDATE curation_proposals
            SET status = 'dismissed', dismissed_at = ?, dismissal_reason = ?,
                updated_at = ?, actor = COALESCE(actor, ?)
            WHERE proposal_id = ?
            """,
            (now, reason, now, actor, proposal_id),
        )
        if own:
            con.commit()
        updated = _row_to_proposal(
            con.execute(
                "SELECT * FROM curation_proposals WHERE proposal_id = ?", (proposal_id,)
            ).fetchone()
        )
    except Exception:
        if own:
            con.rollback()
        raise
    finally:
        if own:
            con.close()
    _refresh_proposal_archive(updated, knowledge_home)
    return {"proposal": updated, "proposal_id": proposal_id, "status": "dismissed"}


dismiss_proposal = dismiss_curation_proposal


def _apply_patch_text(card_path: Path, patch_value) -> tuple[str, str]:
    before_text = card_path.read_text(encoding="utf-8")
    fm, body = split_frontmatter(before_text, str(card_path))
    patch = patch_value
    if isinstance(patch, str):
        raw = patch.strip()
        if raw and (raw.startswith("---") or ("\n---" in raw and raw.startswith("---"))):
            parsed_fm, parsed_body = split_frontmatter(raw, f"{card_path} (patch)")
            after_text = raw if raw.endswith("\n") else raw + "\n"
            card_path.write_text(after_text, encoding="utf-8")
            return before_text, after_text
        try:
            decoded = json.loads(raw)
        except (TypeError, ValueError):
            decoded = None
        if isinstance(decoded, dict):
            patch = decoded
        elif raw.startswith("#"):
            today = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d")
            fm["updated_at"] = today
            after_text = (
                "---\n"
                + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False).strip()
                + "\n---\n"
                + raw
                + ("\n" if not raw.endswith("\n") else "")
            )
            card_path.write_text(after_text, encoding="utf-8")
            return before_text, after_text
        else:
            try:
                decoded = yaml.safe_load(raw)
            except yaml.YAMLError:
                decoded = None
            if isinstance(decoded, dict):
                patch = decoded
            else:
                return before_text, before_text
    if isinstance(patch, dict):
        new_fm = dict(fm)
        new_body = body
        for key, value in patch.items():
            if key in ("body", "markdown"):
                new_body = str(value)
            elif key == "frontmatter" and isinstance(value, dict):
                new_fm.update(value)
            else:
                new_fm[key] = value
        today = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d")
        new_fm["updated_at"] = today
        after_text = (
            "---\n"
            + yaml.safe_dump(new_fm, allow_unicode=True, sort_keys=False).strip()
            + "\n---\n"
            + new_body.lstrip()
        )
        card_path.write_text(after_text, encoding="utf-8")
        return before_text, after_text
    return before_text, before_text


def apply_curation_proposal(
    proposal_id: str,
    *,
    knowledge_root: Path | str | None = None,
    actor: str = "human",
    rationale: str | None = None,
    knowledge_home: Path | str | None = None,
    connection=None,
) -> dict:
    """Apply a pending Offline proposal; deprecations use the audited card deprecation path."""
    own = connection is None
    con = connection or connect_online_db(knowledge_home)
    audit = None
    card_id = None
    card_path = None
    try:
        row = con.execute(
            "SELECT * FROM curation_proposals WHERE proposal_id = ?", (proposal_id,)
        ).fetchone()
        if row is None:
            raise KnowledgeError("curation.proposal_not_found", f"proposal not found: {proposal_id}", exit_code=4)
        proposal = _row_to_proposal(row)
        if proposal["status"] != "pending":
            raise KnowledgeError(
                "curation.proposal_not_pending",
                f"proposal {proposal_id} is {proposal['status']}, not pending",
                exit_code=6,
            )
        card_id = proposal["card_id"]
        if not knowledge_root:
            raise KnowledgeError("curation.knowledge_root", "--knowledge-root is required to apply an offline proposal", exit_code=2)
        root, _ = resolve_knowledge_root(str(knowledge_root))
        card_path_obj = _card_file(root, card_id)
        if not card_path_obj.is_file():
            raise KnowledgeError("curation.card_missing", f"offline card not found: {card_id}", exit_code=4)
        reason = rationale or proposal.get("rationale") or f"apply proposal {proposal_id}"
        action = proposal["suggested_action"]
        if action == "deprecate":
            dep = deprecate_offline_card(
                root,
                card_id,
                reason=reason,
                replaced_by=proposal.get("replaced_by"),
                actor=actor,
                trigger_event_ids=proposal.get("source_task_ids") or [],
                knowledge_home=knowledge_home,
                connection=con,
            )
            audit = dep["audit"]
            card_path = dep["card_path"]
            from .ingest import sync_indexes

            try:
                sync_indexes(root, check=False)
            except Exception:
                pass
        else:
            before_text = card_path_obj.read_text(encoding="utf-8")
            patch = proposal.get("suggested_patch")
            if patch:
                before_text, after_text = _apply_patch_text(card_path_obj, patch)
            else:
                after_text = before_text
            if after_text != before_text:
                from .ingest import sync_indexes

                try:
                    sync_indexes(root, check=False)
                except Exception:
                    pass
                append_daily_log(
                    root,
                    f"[curation:{actor}] {action} `{card_id}` from proposal `{proposal_id}`",
                )
            audit = record_audit(
                "offline",
                card_id,
                "apply_proposal",
                actor,
                reason,
                before_snapshot=before_text,
                after_snapshot=after_text,
                trigger_event_ids=proposal.get("source_task_ids") or [],
                knowledge_home=knowledge_home,
                connection=con,
            )
            card_path = str(card_path_obj)
        now = utcnow()
        con.execute(
            """
            UPDATE curation_proposals
            SET status = 'applied', applied_at = ?, applied_audit_id = ?, updated_at = ?
            WHERE proposal_id = ?
            """,
            (now, audit["audit_id"], now, proposal_id),
        )
        if own:
            con.commit()
        updated = _row_to_proposal(
            con.execute(
                "SELECT * FROM curation_proposals WHERE proposal_id = ?", (proposal_id,)
            ).fetchone()
        )
    except Exception:
        if own:
            con.rollback()
        raise
    finally:
        if own:
            con.close()
    _refresh_proposal_archive(updated, knowledge_home)
    return {
        "proposal": updated,
        "proposal_id": proposal_id,
        "status": "applied",
        "card_id": card_id,
        "card_path": card_path,
        "card_sha256": _card_sha_for(Path(knowledge_root).resolve() if knowledge_root else None, card_id),
        "audit": audit,
        "audit_id": audit["audit_id"] if audit else None,
    }


apply_proposal = apply_curation_proposal


# ---------------------------------------------------------------------------
# Confirmed-offline-error temporary exclusion


def confirm_offline_error(
    knowledge_root: Path | str | None = None,
    card_id: str | None = None,
    *,
    rationale: str | None = None,
    reason: str | None = None,
    scope=None,
    card_sha256: str | None = None,
    actor: str = "human",
    trigger_event_ids: list[str] | None = None,
    knowledge_home: Path | str | None = None,
    connection=None,
) -> dict:
    """Record an explicitly confirmed Offline error bound to exact card version+scope."""
    if not card_id:
        raise KnowledgeError("curation.card_missing", "card_id is required", exit_code=2)
    cid = _normalize_card_id(card_id)
    root = Path(knowledge_root).resolve() if knowledge_root else None
    card_path = _card_file(root, cid) if root is not None else None
    current_sha = None
    if card_path is not None and card_path.is_file():
        current_sha = hashlib.sha256(card_path.read_bytes()).hexdigest()
    if card_sha256:
        if current_sha is not None and str(card_sha256) != current_sha:
            raise KnowledgeError(
                "curation.card_version_mismatch",
                f"card {cid} sha256 is {current_sha}, not requested {card_sha256}",
                hint="排除记录必须绑定 Git 中当前的确切卡版本",
                exit_code=6,
            )
        sha = str(card_sha256)
    else:
        if root is None or card_path is None or not card_path.is_file():
            raise KnowledgeError("curation.card_missing", f"offline card not found: {cid}", exit_code=4)
        sha = current_sha or hashlib.sha256(card_path.read_bytes()).hexdigest()
    text_reason = rationale or reason or "confirmed offline knowledge error"
    normalized_scope = _normalize_scope(scope)
    task_ids = list(dict.fromkeys(str(x) for x in (trigger_event_ids or []) if str(x).strip()))
    now = utcnow()
    seed = canonical_json([cid, sha, normalized_scope, text_reason, now, uuid.uuid4().hex])
    exclusion_id = "exc-" + hashlib.sha256(seed.encode("utf-8")).hexdigest()[:12]
    own = connection is None
    con = connection or connect_online_db(knowledge_home)
    try:
        before_text = card_path.read_text(encoding="utf-8") if card_path is not None and card_path.is_file() else {"card_id": cid, "card_sha256": sha}
        audit = record_audit(
            "offline",
            cid,
            "confirm_offline_error",
            actor,
            text_reason,
            before_snapshot=before_text,
            after_snapshot={
                "card_id": cid,
                "card_sha256": sha,
                "scope": normalized_scope,
                "exclusion_id": exclusion_id,
                "rationale": text_reason,
            },
            trigger_event_ids=task_ids,
            knowledge_home=knowledge_home,
            connection=con,
        )
        con.execute(
            """
            INSERT INTO offline_exclusions (
                exclusion_id, card_id, card_sha256, scope_json, rationale,
                audit_id, status, actor, trigger_event_ids, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, 'active', ?, ?, ?)
            """,
            (
                exclusion_id,
                cid,
                sha,
                json.dumps(normalized_scope, ensure_ascii=False, sort_keys=True),
                text_reason,
                audit["audit_id"],
                actor,
                json.dumps(task_ids, ensure_ascii=False),
                now,
            ),
        )
        if own:
            con.commit()
        row = con.execute(
            "SELECT * FROM offline_exclusions WHERE exclusion_id = ?", (exclusion_id,)
        ).fetchone()
        exclusion = _row_to_exclusion(row)
    except Exception:
        if own:
            con.rollback()
        raise
    finally:
        if own:
            con.close()
    return {
        **exclusion,
        "exclusion": exclusion,
        "audit": audit,
        "audit_id": audit["audit_id"],
    }


def clear_offline_exclusion(
    exclusion_id: str | None = None,
    *,
    card_id: str | None = None,
    card_sha256: str | None = None,
    rationale: str = "exclusion cleared",
    reason: str | None = None,
    actor: str = "human",
    knowledge_home: Path | str | None = None,
    connection=None,
) -> dict:
    """Clear one or more confirmed-error exclusions (manual lift or after verification)."""
    text_reason = reason or rationale
    own = connection is None
    con = connection or connect_online_db(knowledge_home)
    try:
        clauses = ["status = 'active'"]
        params: list = []
        if exclusion_id:
            clauses.append("(exclusion_id = ? OR card_id = ?)")
            params.extend([exclusion_id, _normalize_card_id(exclusion_id)])
        if card_id:
            clauses.append("card_id = ?")
            params.append(_normalize_card_id(card_id))
        if card_sha256:
            clauses.append("card_sha256 = ?")
            params.append(card_sha256)
        where = " AND ".join(clauses)
        rows = con.execute(
            f"SELECT * FROM offline_exclusions WHERE {where} ORDER BY created_at DESC", params
        ).fetchall()
        if exclusion_id and not rows:
            raise KnowledgeError(
                "curation.exclusion_not_found",
                f"active offline exclusion not found: {exclusion_id}",
                exit_code=4,
            )
        ids = [r["exclusion_id"] for r in rows]
        now = utcnow()
        if ids:
            placeholders = ", ".join("?" for _ in ids)
            con.execute(
                f"""
                UPDATE offline_exclusions
                SET status = 'cleared', cleared_at = ?, cleared_reason = ?
                WHERE exclusion_id IN ({placeholders})
                """,
                [now, text_reason, *ids],
            )
        if own:
            con.commit()
        updated_rows = []
        if ids:
            placeholders = ", ".join("?" for _ in ids)
            updated_rows = [
                _row_to_exclusion(r)
                for r in con.execute(
                    f"SELECT * FROM offline_exclusions WHERE exclusion_id IN ({placeholders}) ORDER BY created_at DESC",
                    ids,
                ).fetchall()
            ]
    except Exception:
        if own:
            con.rollback()
        raise
    finally:
        if own:
            con.close()
    out = {
        "cleared": len(ids),
        "exclusion_ids": ids,
        "exclusions": updated_rows,
        "actor": actor,
    }
    if len(updated_rows) == 1:
        out["exclusion"] = updated_rows[0]
    return out


# ---------------------------------------------------------------------------
# Signal mapping: version scan, issue triage, refutation binding


def _dedup_strings(values) -> list[str]:
    out: list[str] = []
    for value in values:
        if value is None:
            continue
        item = str(value).strip()
        if item and item not in out:
            out.append(item)
    return out


def enqueue_from_version_scan(scan_report: dict, *, knowledge_home: Path | str | None = None) -> dict:
    """Turn a real scan.py version-scan report into a grounded curation task."""
    direct_hits = list(scan_report.get("direct_hits") or [])
    potential = list(scan_report.get("potential_impacts") or [])
    targets: list[str] = []
    for hit in direct_hits:
        if not isinstance(hit, dict):
            continue
        card_id = hit.get("card_id") or hit.get("id")
        if card_id and str(card_id) not in targets:
            targets.append(str(card_id))
    potential_ids = _dedup_strings(
        p.get("card_id") or p.get("id") for p in potential if isinstance(p, dict)
    )
    changed_files = scan_report.get("changed_files")
    if changed_files is None:
        changed_files = scan_report.get("changed_paths", [])
    comparable = scan_report.get("comparable")
    incomparable = list(scan_report.get("incomparable") or [])
    status = scan_report.get("status")
    needs_evidence = (
        comparable is False
        or status in ("blocked", "incomparable")
        or bool(incomparable)
        or bool(scan_report.get("blocked_reason"))
    )
    summary = (
        f"version_scan diff: {len(targets)} direct hits, "
        f"{len(potential)} potential impacts"
    )
    payload = {
        "old_pin": scan_report.get("old_pin"),
        "new_pin": scan_report.get("new_pin"),
        "comparable": comparable,
        "needs_evidence": needs_evidence,
        "requires_evidence": needs_evidence,
        "new_version_requires_evidence": needs_evidence,
        "old_version_conclusions_retained": True,
        "old_version_still_valid": True,
        "retain_old_pin": scan_report.get("old_pin"),
        "changed_files": list(changed_files or []),
        "direct_hits": direct_hits,
        "direct_hit_card_ids": targets,
        "potential_impacts": potential,
        "potential_impact_ids": potential_ids,
        "adjacent_clues": potential,
        "incomparable": incomparable,
        "unmapped_changed_files": list(scan_report.get("unmapped_changed_files") or []),
        "review_tasks": list(scan_report.get("review_tasks") or []),
        "status": status,
        "blocked_reason": scan_report.get("blocked_reason"),
        "summary": scan_report.get("summary"),
    }
    res = enqueue_curation(
        "version_scan",
        summary=summary,
        target_ids=targets,
        payload=payload,
        knowledge_home=knowledge_home,
    )
    return {
        **res,
        "target_ids": targets,
        "potential_impact_ids": potential_ids,
        "comparable": comparable,
        "needs_evidence": needs_evidence,
        "requires_evidence": needs_evidence,
    }


def enqueue_from_issue(triage_report: dict, *, knowledge_home: Path | str | None = None) -> dict:
    """Turn a real issue.py triage report into a curation task; dedup + needs-evidence aware."""
    materials = triage_report.get("materials") if isinstance(triage_report.get("materials"), dict) else {}
    related_raw = [c for c in (triage_report.get("related_cards") or []) if isinstance(c, dict)]
    related_ids = _dedup_strings(c.get("id") for c in related_raw)
    primary = materials.get("card_id") or triage_report.get("card_id") or (related_ids[0] if related_ids else None)
    targets = _dedup_strings([primary, *related_ids]) if primary else list(related_ids)
    classification = triage_report.get("classification") or "unknown"
    status = triage_report.get("status") or ("needs-info" if triage_report.get("needs_info") else "draft-ready")
    missing = [str(x) for x in (triage_report.get("missing") or [])]
    needs_info = bool(triage_report.get("needs_info")) or status == "needs-info" or bool(missing)
    needs_evidence = needs_info or (classification in ("knowledge_gap", "unknown") and not targets)
    suggested_action = str(triage_report.get("suggested_action") or "").strip()
    dedup_related = []
    seen_related: set[str] = set()
    for card in related_raw:
        cid = card.get("id")
        if not cid or cid in seen_related:
            continue
        seen_related.add(cid)
        dedup_related.append(card)
    sanitized_triage = {
        k: v
        for k, v in triage_report.items()
        if k not in ("created_at",)
    }
    payload = {
        "issue_id": triage_report.get("issue_id"),
        "signature": triage_report.get("signature"),
        "classification": classification,
        "status": status,
        "needs_info": needs_info,
        "needs_evidence": needs_evidence,
        "requires_evidence": needs_evidence,
        "missing": missing,
        "duplicate_of": triage_report.get("duplicate_of"),
        "materials": dict(materials),
        "card_id": primary,
        "target_card_id": primary,
        "target_card_ids": targets,
        "related_cards": dedup_related,
        "related_card_ids": related_ids,
        "alias_candidates": list(triage_report.get("alias_candidates") or []),
        "source_gaps": list(triage_report.get("source_gaps") or []),
        "lint_findings": list(triage_report.get("lint_findings") or []),
        "suggested_action": suggested_action,
        "reply_draft": triage_report.get("reply_draft"),
        "triage": sanitized_triage,
    }
    summary = (
        f"issue {triage_report.get('issue_id') or 'unknown'} {classification} "
        f"status={status}" + (f": {suggested_action[:160]}" if suggested_action else "")
    )
    res = enqueue_curation(
        f"issue_{classification}",
        summary=summary,
        target_ids=targets,
        payload=payload,
        knowledge_home=knowledge_home,
    )
    return {
        **res,
        "target_ids": targets,
        "target_card_id": primary,
        "classification": classification,
        "suggested_action": suggested_action,
        "needs_evidence": needs_evidence,
        "requires_evidence": needs_evidence,
    }


_SCOPE_KEY_ALIASES = {
    "platform": "platform",
    "platforms": "platform",
    "chip": "platform",
    "chips": "platform",
    "sdk": "sdk",
    "sdks": "sdk",
    "framework": "framework",
    "frameworks": "framework",
    "branch": "branch",
    "branches": "branch",
    "workload": "workload",
    "workloads": "workload",
    "workload_id": "workload",
    "workload_ids": "workload",
    "commit": "commit",
    "commits": "commit",
}


def _scope_dimensions(scope) -> dict[str, list[str]]:
    if isinstance(scope, str):
        try:
            scope = json.loads(scope)
        except (TypeError, ValueError):
            return {}
    if not isinstance(scope, dict):
        return {}
    flat = dict(scope)
    for nested_key in ("environment", "context", "scope"):
        nested = flat.get(nested_key)
        if isinstance(nested, dict):
            for key, value in nested.items():
                flat.setdefault(key, value)
    out: dict[str, list[str]] = {}
    for key, value in flat.items():
        dim = _SCOPE_KEY_ALIASES.get(str(key).strip().lower())
        if not dim or value in (None, ""):
            continue
        values = value if isinstance(value, (list, tuple, set)) else [value]
        cleaned = sorted(
            {
                str(v).strip().lower()
                for v in values
                if str(v).strip().lower() not in ("", "unknown", "any", "all", "none")
            }
        )
        if cleaned:
            out.setdefault(dim, [])
            for item in cleaned:
                if item not in out[dim]:
                    out[dim].append(item)
            out[dim].sort()
    return out


def _extract_scope_pair(
    comparison_scope,
    *,
    refuted_scope=None,
    observed_scope=None,
    old_scope=None,
    new_scope=None,
    scope=None,
) -> tuple[dict, dict, bool | None]:
    raw = comparison_scope if isinstance(comparison_scope, dict) else {}
    if isinstance(comparison_scope, str):
        try:
            parsed = json.loads(comparison_scope)
            raw = parsed if isinstance(parsed, dict) else {}
        except (TypeError, ValueError):
            raw = {}
    explicit_same = None
    for key in ("same_scope", "same", "scope_match"):
        if key in raw:
            value = raw[key]
            if isinstance(value, bool):
                explicit_same = value
            elif isinstance(value, str):
                lv = value.strip().lower()
                if lv in ("same", "equal", "true", "matched", "same_scope", "same_scope_contradiction"):
                    explicit_same = True
                elif lv in ("different", "changed", "false", "split", "scope_split"):
                    explicit_same = False
    relation = raw.get("relation") or raw.get("scope_relation")
    if isinstance(relation, str) and explicit_same is None:
        lv = relation.strip().lower()
        if lv in ("same", "same_scope", "same_scope_contradiction", "contradiction"):
            explicit_same = True
        elif lv in ("split", "scope_split", "different_scope", "scope_changed"):
            explicit_same = False

    old = refuted_scope or old_scope or raw.get("refuted_scope") or raw.get("old_scope")
    new = observed_scope or new_scope or raw.get("observed_scope") or raw.get("new_scope")
    if old is None:
        for key in ("refuted", "old", "previous", "original", "existing", "target_scope", "knowledge_scope"):
            if isinstance(raw.get(key), dict):
                old = raw[key]
                break
    if new is None:
        for key in ("observed", "new", "current", "live", "result", "actual", "event_scope"):
            if isinstance(raw.get(key), dict):
                new = raw[key]
                break
    # Per-dimension old/new pairs, e.g. {"sdk": {"old": "3.8", "new": "3.10"}}
    if old is None and new is None:
        dim_old, dim_new = {}, {}
        for key, value in raw.items():
            if isinstance(value, dict) and (("old" in value and "new" in value) or ("refuted" in value and "observed" in value)):
                dim_old[key] = value.get("old", value.get("refuted"))
                dim_new[key] = value.get("new", value.get("observed"))
        if dim_old or dim_new:
            old, new = dim_old, dim_new
    if old is None and new is None:
        old_fields, new_fields = {}, {}
        for key, value in raw.items():
            kl = str(key).lower()
            if kl.startswith(("old_", "refuted_", "previous_", "existing_")):
                old_fields[kl.split("_", 1)[1]] = value
            elif kl.startswith(("new_", "observed_", "current_", "live_")):
                new_fields[kl.split("_", 1)[1]] = value
        if old_fields or new_fields:
            old, new = old_fields, new_fields
    if old is None and new is None and raw:
        scope_like = {
            str(k).strip().lower()
            for k in raw
            if str(k).strip().lower() in _SCOPE_KEY_ALIASES
            or str(k).strip().lower() in ("environment", "context", "scope")
        }
        if scope_like:
            new = raw
    if isinstance(old, str):
        old = {"raw": old}
    if isinstance(new, str):
        new = {"raw": new}
    if new is None and isinstance(scope, dict):
        new = scope
    return dict(old or {}), dict(new or {}), explicit_same


def _resolve_card_claim_scope(knowledge_root, card_id, claim_id=None) -> dict:
    if not knowledge_root or not card_id:
        return {}
    try:
        root, _ = resolve_knowledge_root(str(knowledge_root))
        repo = load_repo(root)
        card = repo.cards_by_id.get(_normalize_card_id(card_id))
        if not card:
            return {}
        claims = card["fm"].get("claims") or []
        if claim_id:
            for claim in claims:
                if isinstance(claim, dict) and claim.get("id") == claim_id:
                    return dict(claim.get("scope") or {})
        if claims and isinstance(claims[0], dict):
            return dict(claims[0].get("scope") or {})
    except (KnowledgeError, OSError):
        return {}
    return {}


def enqueue_from_refutation(
    event_id: str | None = None,
    card_ids: list[str] | None = None,
    summary: str | None = None,
    *,
    card_id: str | None = None,
    claim_id: str | None = None,
    claim_ids: list[str] | None = None,
    entry_id: str | None = None,
    entry_revision: int | None = None,
    revision: int | None = None,
    refuting_event_id: str | None = None,
    verification_artifact=None,
    verification_artifacts: list | None = None,
    comparison_scope=None,
    refuted_scope=None,
    observed_scope=None,
    old_scope=None,
    new_scope=None,
    scope=None,
    cited=None,
    targets: list[dict] | None = None,
    evidence_refs: list[dict] | None = None,
    knowledge_root: Path | str | None = None,
    knowledge_home: Path | str | None = None,
    **extra,
) -> dict:
    """Enqueue a refutation with exact target binding, artifact, and same-scope/scope-split verdict."""
    if verification_artifact is None:
        verification_artifact = extra.pop("artifact", extra.pop("verification", None))
    if verification_artifacts is None and extra.get("artifacts") is not None:
        verification_artifacts = extra.pop("artifacts")
    if comparison_scope is None:
        comparison_scope = extra.pop("scope_comparison", extra.pop("comparison", None))
    if card_id is None:
        card_id = extra.pop("target_card_id", extra.pop("cited_card_id", None))
    if claim_id is None:
        claim_id = extra.pop("target_claim_id", extra.pop("cited_claim_id", None))
    if entry_id is None:
        entry_id = extra.pop("target_entry_id", None)
    # Support flat old_*/new_* keyword pairs (e.g. old_sdk=..., new_sdk=...).
    paired_old = {
        k: extra.pop(k)
        for k in list(extra)
        if str(k).lower().startswith(("old_", "refuted_", "previous_", "existing_"))
    }
    paired_new = {
        k: extra.pop(k)
        for k in list(extra)
        if str(k).lower().startswith(("new_", "observed_", "current_", "live_"))
    }
    if paired_old and old_scope is None and refuted_scope is None:
        old_scope = {str(k).split("_", 1)[1]: v for k, v in paired_old.items()}
    if paired_new and new_scope is None and observed_scope is None:
        new_scope = {str(k).split("_", 1)[1]: v for k, v in paired_new.items()}
    refuting = event_id or refuting_event_id or extra.pop("refuting_event_id", None)
    if not refuting:
        raise KnowledgeError("curation.refutation_event_missing", "refuting event_id is required", exit_code=2)
    if isinstance(card_ids, str):
        card_ids = [card_ids]
    if isinstance(claim_ids, str):
        claim_ids = [claim_ids]
    target_card_ids = _dedup_strings(
        [
            *(card_ids or []),
            card_id,
            *[t.get("card_id") for t in (targets or []) if isinstance(t, dict)],
            *[t.get("card_id") for t in (cited or []) if isinstance(t, dict)],
        ]
    )
    primary_card = card_id or (target_card_ids[0] if target_card_ids else None)
    claim_list = _dedup_strings(
        [
            claim_id,
            *(claim_ids or []),
            *[t.get("claim_id") for t in (targets or []) if isinstance(t, dict)],
            *[t.get("claim_id") for t in (cited or []) if isinstance(t, dict)],
        ]
    )
    primary_claim = claim_id or (claim_list[0] if claim_list else None)
    resolved_revision = revision if revision is not None else entry_revision
    entry_record = None
    if entry_id and knowledge_home:
        entry_record = get_entry(entry_id, knowledge_home=knowledge_home)
        if resolved_revision is None and entry_record is not None:
            resolved_revision = entry_record.get("revision")
    root = Path(knowledge_root).resolve() if knowledge_root else None
    card_scope = _resolve_card_claim_scope(root, primary_card, primary_claim) if root else {}
    old_scope, new_scope, explicit_same = _extract_scope_pair(
        comparison_scope,
        refuted_scope=refuted_scope,
        observed_scope=observed_scope,
        old_scope=old_scope,
        new_scope=new_scope,
        scope=scope,
    )
    if not old_scope and card_scope:
        old_scope = dict(card_scope)
    if not old_scope and entry_record is not None and entry_record.get("scope"):
        old_scope = {
            key: value
            for key, value in (entry_record["scope"] or {}).items()
            if value not in (None, "")
        }
    old_norm = _scope_dimensions(old_scope)
    new_norm = _scope_dimensions(new_scope)
    if explicit_same is not None:
        same_scope = bool(explicit_same)
        different_fields = []
        if not same_scope:
            for dim in sorted(set(old_norm) | set(new_norm)):
                if old_norm.get(dim) != new_norm.get(dim):
                    different_fields.append(dim)
            if not different_fields:
                different_fields = ["declared_scope"]
    elif old_norm and new_norm:
        different_fields = [
            dim for dim in sorted(set(old_norm) | set(new_norm)) if old_norm.get(dim) != new_norm.get(dim)
        ]
        same_scope = not different_fields
    else:
        # A single-side scope (target only or observation only) is not evidence
        # of a different scope; treat it as same-scope rather than splitting blindly.
        same_scope = True
        different_fields = []
    relation = "same_scope_contradiction" if same_scope else "scope_split"
    raw_comparison = comparison_scope if isinstance(comparison_scope, dict) else {}
    comparison_out = dict(raw_comparison)
    comparison_out.update(
        {
            "same_scope": same_scope,
            "scope_match": "same" if same_scope else "different",
            "relation": relation,
            "scope_relation": relation,
            "different_fields": different_fields,
            "refuted_scope": old_norm or old_scope,
            "observed_scope": new_norm or new_scope,
            "normalized": {"refuted": old_norm, "observed": new_norm},
            "invalidate_existing": same_scope,
            "requires_scope_split": not same_scope,
            "scope_split": not same_scope,
        }
    )
    if old_scope:
        comparison_out.setdefault("refuted", old_scope)
        comparison_out.setdefault("old", old_scope)
    if new_scope:
        comparison_out.setdefault("observed", new_scope)
        comparison_out.setdefault("new", new_scope)

    artifact_list = list(verification_artifacts or [])
    if verification_artifact is not None:
        if isinstance(verification_artifact, list):
            artifact_list = [*artifact_list, *verification_artifact]
        else:
            artifact_list.insert(0, verification_artifact)
    artifact_value = verification_artifact if verification_artifact is not None else (
        artifact_list[0] if len(artifact_list) == 1 else (artifact_list or None)
    )
    bindings: list[dict] = []
    for cid in target_card_ids:
        binding = {
            "kind": "offline_card",
            "target_layer": "offline",
            "card_id": cid,
        }
        sha = _card_sha_for(root, cid)
        if sha:
            binding["card_sha256"] = sha
        if primary_claim and cid == primary_card:
            binding["claim_id"] = primary_claim
        bindings.append(binding)
    if primary_claim:
        bindings.append(
            {
                "kind": "offline_claim",
                "target_layer": "offline",
                "card_id": primary_card,
                "claim_id": primary_claim,
            }
        )
    if entry_id:
        entry_binding = {
            "kind": "online_entry",
            "target_layer": "online",
            "entry_id": entry_id,
            "revision": resolved_revision,
        }
        if entry_record is not None:
            entry_binding["status"] = entry_record.get("status")
        bindings.append(entry_binding)
    payload = {
        "refuting_event_id": refuting,
        "event_id": refuting,
        "card_id": primary_card,
        "cited_card_id": primary_card,
        "card_ids": target_card_ids,
        "claim_id": primary_claim,
        "cited_claim_id": primary_claim,
        "claim_ids": claim_list,
        "entry_id": entry_id,
        "cited_entry_id": entry_id,
        "entry_revision": resolved_revision,
        "cited_revision": resolved_revision,
        "revision": resolved_revision,
        "targets": bindings,
        "cited": {
            "card_id": primary_card,
            "claim_id": primary_claim,
            "entry_id": entry_id,
            "revision": resolved_revision,
        },
        "verification_artifact": artifact_value,
        "verification_artifacts": artifact_list,
        "comparison_scope": comparison_out,
        "scope_relation": relation,
        "same_scope": same_scope,
        "scope_split": not same_scope,
        "requires_scope_split": not same_scope,
        "invalidate_existing": same_scope,
        "old_scope": old_norm or old_scope,
        "new_scope": new_norm or new_scope,
        "different_fields": different_fields,
    }
    if summary is None:
        target_label = primary_card or entry_id or "knowledge"
        summary = f"refutation {relation}: {target_label} refuted by {refuting}"
    refs = evidence_refs
    if refs is None and artifact_list:
        refs = []
        for artifact in artifact_list:
            if isinstance(artifact, dict):
                refs.append(artifact)
            else:
                refs.append({"kind": "verification_artifact", "path": str(artifact)})
    enqueue_target_ids = target_card_ids or ([entry_id] if entry_id else [])
    res = enqueue_curation(
        "refutation",
        summary=summary,
        target_ids=enqueue_target_ids,
        payload=payload,
        evidence_refs=refs,
        knowledge_home=knowledge_home,
    )
    return {
        **res,
        "target_ids": enqueue_target_ids,
        "scope_relation": relation,
        "same_scope": same_scope,
        "scope_split": not same_scope,
        "entry_id": entry_id,
        "entry_revision": resolved_revision,
    }


# ---------------------------------------------------------------------------
# Online -> Offline long-term promotion (draft first, finalize after stable+indexed)


def _promotion_plain_text(value) -> str:
    text = str(value or "").replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return text.strip()


def _promotion_evidence_path(root: Path, evidence_path) -> str:
    if not evidence_path:
        raise KnowledgeError(
            "promotion.evidence_missing",
            "promotion requires an independently accessible evidence path",
            hint="传入 knowledge_root 内真实存在且可独立访问的证据文件路径",
            exit_code=2,
        )
    raw = Path(str(evidence_path)).expanduser()
    if raw.is_absolute():
        try:
            resolved = raw.resolve()
        except OSError as exc:
            raise KnowledgeError("promotion.evidence_missing", f"invalid evidence path: {exc}", exit_code=4) from exc
        if not resolved.is_relative_to(root.resolve()):
            raise KnowledgeError(
                "promotion.evidence_outside_root",
                f"evidence path must be an independently accessible file inside knowledge_root: {evidence_path}",
                exit_code=2,
            )
        rel = resolved.relative_to(root.resolve()).as_posix()
    else:
        normalized = Path(str(evidence_path).replace("\\", "/"))
        if normalized.is_absolute() or ".." in normalized.parts:
            raise KnowledgeError("promotion.evidence_outside_root", f"unsafe evidence path: {evidence_path}", exit_code=2)
        rel = normalized.as_posix()
        if rel.startswith("./"):
            rel = rel[2:]
        if not rel:
            raise KnowledgeError("promotion.evidence_missing", "evidence path is empty", exit_code=2)
        resolved = (root / rel).resolve()
    if not resolved.exists():
        raise KnowledgeError(
            "promotion.evidence_missing",
            f"independently accessible evidence path not found: {rel}",
            exit_code=4,
        )
    if resolved.name in ("online.sqlite3", "online.sqlite3-wal", "online.sqlite3-shm"):
        raise KnowledgeError(
            "promotion.evidence_not_independent",
            "local Online SQLite rows are not acceptable as independent Offline evidence",
            exit_code=2,
        )
    return rel


def _promotion_source_registry(root: Path, source_id: str) -> dict:
    if not source_id or not str(source_id).strip():
        raise KnowledgeError("promotion.source_id_missing", "promotion requires a registered source_id", exit_code=2)
    sid = str(source_id).strip()
    if "/" in sid or "\\" in sid or ".." in sid:
        raise KnowledgeError("promotion.source_id_invalid", f"invalid source_id: {source_id}", exit_code=2)
    path = root / "sources" / "registry" / f"{sid}.yaml"
    if not path.is_file():
        raise KnowledgeError(
            "promotion.source_registry_missing",
            f"source registry entry not found: {sid}",
            hint="先在 sources/registry 登记固定来源/访问/许可元数据",
            exit_code=4,
        )
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError) as exc:
        raise KnowledgeError("promotion.source_registry_invalid", f"invalid source registry {sid}: {exc}", exit_code=2) from exc
    return data if isinstance(data, dict) else {}


def _promotion_claim_scope(entry: dict, gov: dict) -> dict:
    values = gov.get("values") or {}
    scope: dict = {}
    platform = str(entry.get("platform") or "").strip()
    platforms_allowed = set(values.get("platforms") or [])
    if platform and platform in platforms_allowed:
        scope["platforms"] = [platform]
    else:
        scope["platforms"] = "unknown"
    framework = str(entry.get("framework") or "").strip()
    if framework and framework in [f for f in (values.get("frameworks") or []) if f != "none"]:
        scope["framework"] = framework
    sdk = str(entry.get("sdk") or "").strip()
    if sdk and sdk in (values.get("sdks") or []):
        scope["sdk"] = sdk
    branch = str(entry.get("branch") or "").strip()
    if branch:
        branches = values.get("branches") or {}
        if branch in branches:
            scope["branch"] = branch
        else:
            for canonical, aliases in branches.items():
                if branch in (aliases or []):
                    scope["branch"] = canonical
                    break
    return scope


def _promotion_tags(kind: str) -> list[str]:
    mapping = {
        "optimization": ["task.optimization", "topic.performance"],
        "failure": ["task.debugging", "topic.debugging"],
        "constraint": ["task.validation", "topic.hardware"],
        "observation": ["task.validation", "topic.performance"],
        "api_behavior": ["task.lookup", "topic.architecture"],
        "hardware_fact": ["task.lookup", "topic.hardware"],
        "env_behavior": ["task.validation", "topic.runtime"],
        "hypothesis_refuted": ["task.debugging", "topic.debugging"],
    }
    return mapping.get(kind, ["task.validation", "topic.performance"])


def promote_online_to_offline_draft(
    knowledge_root: Path | str,
    entry_id: str,
    *,
    card_id: str,
    source_id: str,
    evidence_path=None,
    actor: str = "human",
    rationale: str | None = None,
    knowledge_home: Path | str | None = None,
) -> dict:
    """Create a valid ADR 0005 Offline draft card from an active verified Online entry.

    The Online entry stays active/visible; promoted_card_id is NOT linked here.
    """
    root, _ = resolve_knowledge_root(str(knowledge_root))
    entry = get_entry(entry_id, knowledge_home=knowledge_home)
    if entry is None:
        raise KnowledgeError("promotion.entry_missing", f"online entry not found: {entry_id}", exit_code=4)
    if entry.get("status") != "active":
        raise KnowledgeError(
            "promotion.entry_not_active",
            f"online entry {entry_id} is {entry.get('status')}, not active",
            exit_code=6,
        )
    if entry.get("review_status") == "needs_review":
        raise KnowledgeError(
            "promotion.entry_unverified",
            f"online entry {entry_id} requires review before promotion",
            exit_code=6,
        )
    registry = _promotion_source_registry(root, source_id)
    rel_evidence = _promotion_evidence_path(root, evidence_path)
    cid = _normalize_card_id(card_id)
    rel_card = f"knowledge/{cid}.md"
    card_path = root / rel_card
    if card_path.exists():
        raise KnowledgeError(
            "promotion.card_exists",
            f"offline card already exists: {cid}",
            hint="使用新的 draft 卡 ID，或走现有卡补丁流程",
            exit_code=6,
        )
    from .loader import load_governance, route_for_rel

    gov = load_governance(root)
    route = route_for_rel(rel_card, gov)
    if route is None:
        raise KnowledgeError("promotion.card_id_route", f"invalid card path: {rel_card}", exit_code=2)
    today = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d")
    title = _promotion_plain_text(entry.get("title")) or f"Promoted Online entry {entry_id}"
    observed_fact = _promotion_plain_text(entry.get("observed_fact")) or title
    hypothesis = _promotion_plain_text(entry.get("hypothesis"))
    description = observed_fact.splitlines()[0][:240] if observed_fact.splitlines() else title
    description = description or title
    conditions = entry.get("conditions") or {}
    metrics = entry.get("metrics") or {}
    counterexamples = entry.get("counterexamples") or []
    failure_class = conditions.get("failure_class") or metrics.get("failure_class") or ""
    claim_scope = _promotion_claim_scope(entry, gov)
    access = str(registry.get("access") or "").strip().lower()
    license_v = str(registry.get("license") or "").strip().lower()
    local_only = access in ("restricted", "unknown") or license_v in ("", "unknown")

    counter_lines: list[str] = []
    if isinstance(counterexamples, list):
        for item in counterexamples:
            text = _promotion_plain_text(item)
            if text:
                counter_lines.append(f"- {text}")
    if not counter_lines:
        counter_lines.append("- 暂无已记录反例；继续保留失败边界与未验证条件。")

    condition_lines = [
        f"- Online entry: `{entry_id}` revision `{entry.get('revision')}`",
        f"- contribution_kind: `{entry.get('contribution_kind')}`",
        f"- scope: platform={entry.get('platform') or 'unknown'}, sdk={entry.get('sdk') or 'unknown'}, "
        f"framework={entry.get('framework') or 'unknown'}, branch={entry.get('branch') or 'unknown'}",
    ]
    source_event_ids = entry.get("source_event_ids") or []
    if source_event_ids:
        condition_lines.append(
            "- source_event_ids: `" + json.dumps(list(source_event_ids), ensure_ascii=False) + "`"
        )
    if failure_class:
        condition_lines.append(f"- failure_class: `{failure_class}`")
    if hypothesis:
        condition_lines.append(f"- hypothesis / boundary: {hypothesis}")
    if conditions:
        condition_lines.append(
            "- conditions: `" + json.dumps(conditions, ensure_ascii=False, sort_keys=True) + "`"
        )
    if metrics:
        condition_lines.append(
            "- metrics: `" + json.dumps(metrics, ensure_ascii=False, sort_keys=True) + "`"
        )
    body = (
        "\n## 结论与适用范围\n\n"
        + observed_fact
        + "\n\n## 适用条件与失败边界\n\n"
        + "\n".join(condition_lines)
        + "\n\n## 反例与未决条件\n\n"
        + "\n".join(counter_lines)
        + "\n"
    )
    fm = {
        "type": route["okf_type"],
        "title": title,
        "description": description,
        "tags": _promotion_tags(str(entry.get("contribution_kind") or "")),
        "status": "draft",
        "created_at": today,
        "updated_at": today,
        "sources": [
            {
                "key": "online-evidence",
                "resource": rel_evidence,
                "locator": f"online-entry:{entry_id}@r{entry.get('revision')}",
                "role": "evidence",
            }
        ],
        "claims": [
            {
                "id": "c1",
                "kind": "declaration",
                "section": "结论与适用范围",
                "scope": claim_scope,
                "evidence": ["online-evidence"],
                "note": f"Promoted from verified Online entry {entry_id} revision {entry.get('revision')} (source_id={source_id}).",
            }
        ],
        "source_paths": [rel_evidence],
    }
    profile_def = gov.get("profiles", {}).get(route["profile"], {})
    required_fields = [str(f) for f in (profile_def.get("required") or []) if str(f) not in fm]
    default_profile_values = {
        "symptoms": [description],
        "steps": ["复核固定来源、适用范围、失败边界与反例", "合并后刷新导航与索引并执行 lint"],
        "exit_criteria": ["对应 stable 卡已合入且可查询"],
        "rollback": "如发现错误，使用 deprecate 并填写 replaced_by；旧证据保留原版本",
        "source_technology": str(entry.get("technology") or "unknown"),
        "target_technology": str(entry.get("technology") or "unknown"),
        "support_status": "unknown",
        "public_api": [],
        "constraints": [],
        "contracts": [],
        "variants": [],
    }
    for field in required_fields:
        fm[field] = default_profile_values.get(field, "")
    if local_only:
        fm["local_only"] = True
    card_path.parent.mkdir(parents=True, exist_ok=True)
    card_text = (
        "---\n"
        + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False, width=1000).strip()
        + "\n---\n"
        + body
    )
    before_exists = card_path.exists()
    card_path.write_text(card_text, encoding="utf-8")
    try:
        from .ingest import sync_indexes

        sync_indexes(root, check=False)
    except Exception:
        if not before_exists:
            try:
                card_path.unlink()
            except OSError:
                pass
        raise
    text_reason = rationale or f"promote verified online entry {entry_id} revision {entry.get('revision')} to draft"
    log_path = append_daily_log(
        root,
        f"[curation:{actor}] promote-draft `{cid}` from online `{entry_id}` r{entry.get('revision')}",
    )
    audit = record_audit(
        "offline",
        cid,
        "promote_draft",
        actor,
        text_reason,
        before_snapshot=None,
        after_snapshot=card_text,
        knowledge_home=knowledge_home,
    )
    sha = hashlib.sha256(card_path.read_bytes()).hexdigest()
    return {
        "card_id": cid,
        "card_path": str(card_path),
        "rel_path": rel_card,
        "status": "draft",
        "card_sha256": sha,
        "card_version": sha[:12],
        "source_id": source_id,
        "evidence_path": rel_evidence,
        "entry_id": entry_id,
        "entry_revision": entry.get("revision"),
        "daily_log": str(log_path),
        "audit": audit,
        "audit_id": audit["audit_id"],
    }


def finalize_online_promotion(
    knowledge_root: Path | str,
    entry_id: str,
    card_id: str,
    *,
    actor: str = "human",
    rationale: str | None = None,
    knowledge_home: Path | str | None = None,
) -> dict:
    """Link promoted_card_id only after the target Offline card is stable and queryable."""
    root, _ = resolve_knowledge_root(str(knowledge_root))
    cid = _normalize_card_id(card_id)
    entry = get_entry(entry_id, knowledge_home=knowledge_home)
    if entry is None:
        raise KnowledgeError("promotion.entry_missing", f"online entry not found: {entry_id}", exit_code=4)
    if entry.get("status") != "active":
        raise KnowledgeError(
            "promotion.entry_not_active",
            f"online entry {entry_id} is {entry.get('status')}, not active",
            exit_code=6,
        )
    card_path = _card_file(root, cid)
    if not card_path.is_file():
        raise KnowledgeError("promotion.card_missing", f"offline card not found: {cid}", exit_code=4)
    fm, _body = split_frontmatter(card_path.read_text(encoding="utf-8"), str(card_path))
    if fm.get("status") != "stable":
        raise KnowledgeError(
            "promotion.card_not_stable",
            f"offline card {cid} is {fm.get('status')}, not stable; keep Online entry active",
            exit_code=6,
        )
    from .query import open_valid_index

    try:
        con, _meta, repo = open_valid_index(root)
        try:
            row = con.execute("SELECT id, status, workflow_stage FROM cards WHERE id = ?", (cid,)).fetchone()
        finally:
            con.close()
    except KnowledgeError as exc:
        raise KnowledgeError(
            "promotion.index_not_ready",
            f"offline index is not valid/current for promotion: {exc.message}",
            hint="运行 knowledge_index.py build 后再 finalize-promotion",
            exit_code=3,
        ) from exc
    if row is None or row["status"] != "stable" or row["workflow_stage"] != "stable":
        raise KnowledgeError(
            "promotion.card_not_indexed",
            f"offline card {cid} is not queryable as stable in the valid Offline index",
            exit_code=6,
        )
    text_reason = rationale or f"finalize promotion of online entry {entry_id} to stable card {cid}"
    res = curate_online_entry(
        entry_id,
        "promote",
        actor=actor,
        rationale=text_reason,
        promoted_card_id=cid,
        knowledge_home=knowledge_home,
    )
    return {
        "entry": res["entry"],
        "audit": res["audit"],
        "audit_id": res["audit"]["audit_id"],
        "card_id": cid,
        "card_status": "stable",
        "indexed": True,
        "promoted_card_id": cid,
    }


# Common API aliases used by maintainers/tests.
list_curation_proposals = list_proposals
get_curation_proposal = get_proposal
dismiss_proposal = dismiss_curation_proposal
apply_proposal = apply_curation_proposal
add_offline_exclusion = confirm_offline_error
remove_offline_exclusion = clear_offline_exclusion


# Keep the exclusion listing name available from curation callers as well.
__all__ = [
    "apply_curation_proposal",
    "apply_proposal",
    "clear_offline_exclusion",
    "confirm_offline_error",
    "create_curation_proposal",
    "curate_online_entry",
    "deprecate_offline_card",
    "dismiss_curation_proposal",
    "dismiss_proposal",
    "enqueue_from_issue",
    "enqueue_from_refutation",
    "enqueue_from_version_scan",
    "finalize_online_promotion",
    "get_proposal",
    "list_audits",
    "list_offline_exclusions",
    "list_proposals",
    "promote_online_to_offline_draft",
    "record_audit",
    "rollback_online_audit",
]
