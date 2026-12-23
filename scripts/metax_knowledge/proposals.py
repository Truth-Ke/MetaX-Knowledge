"""Persistent Offline curation proposals and safe patch application."""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import re
import uuid
from pathlib import Path

import yaml

from .curation_common import (
    append_daily_log,
    archive_dir,
    card_file,
    card_sha_for,
    normalize_card_id,
    record_audit,
    safe_archive_id,
    write_json_atomic,
    write_text_atomic,
)
from .loader import KnowledgeError, canonical_json, resolve_knowledge_root, split_frontmatter
from .online import connect_online_db, open_online_db_readonly
from .scope import parse_scope_arg
from .trace import utcnow

PROPOSAL_ACTIONS = ("revise", "narrow_scope", "add_version", "deprecate")
_ACTION_ALIASES = {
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
_FORBIDDEN_PATCH_KEYS = ("verified", "verification_status", "evidence_verified")


def _normalize_proposal_action(value) -> str | None:
    raw = str(value or "").strip().lower().replace("-", "_").replace(" ", "_")
    return _ACTION_ALIASES.get(raw)


def _normalize_evidence(evidence) -> list:
    if evidence is None:
        return []
    if isinstance(evidence, list):
        return list(evidence)
    if isinstance(evidence, (str, dict)):
        return [evidence]
    return [str(evidence)]


def _merge_evidence(existing: list, incoming: list) -> list:
    out: list = []
    seen: set[str] = set()
    for item in [*existing, *incoming]:
        key = canonical_json(item)
        if key not in seen:
            seen.add(key)
            out.append(item)
    return out


def _row_to_proposal(row, knowledge_home: Path | str | None = None) -> dict:
    item = dict(row)
    for field, default in (("scope", {}), ("evidence", []), ("source_task_ids", [])):
        try:
            item[field] = json.loads(item.pop(f"{field}_json", None) or json.dumps(default))
        except (TypeError, ValueError):
            item[field] = default
    if item.get("archive_file"):
        af = Path(str(item["archive_file"]))
        if not af.is_absolute():
            item["archive_file"] = str(archive_dir(knowledge_home) / af.name)
    item["target_card_id"] = item.get("card_id")
    item["version"] = item.get("card_version") or (
        str(item.get("card_sha256"))[:12] if item.get("card_sha256") else None
    )
    return item


def _proposal_archive_payload(proposal: dict) -> dict:
    payload = {k: v for k, v in proposal.items() if k not in ("archive_path",)}
    payload["schema_version"] = "metax-knowledge.curation-proposal.v1"
    return payload


def _refresh_proposal_archive(proposal: dict, knowledge_home: Path | str | None) -> None:
    archive_file = proposal.get("archive_file")
    if archive_file:
        af = Path(str(archive_file))
        path = af if af.is_absolute() else archive_dir(knowledge_home) / af.name
    else:
        path = archive_dir(knowledge_home) / f"{proposal['proposal_id']}.json"
    write_json_atomic(path, _proposal_archive_payload(proposal), overwrite=True)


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
    """Persist a structured Offline proposal; deduplicate pending (card, sha, action) tuples."""
    cid = normalize_card_id(card_id or target_card_id or "")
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
    sha = card_sha256 or card_sha_for(root, cid)
    version = card_version or (sha[:12] if sha else None)
    normalized_scope = parse_scope_arg(scope, strict=False) if scope is not None else {}
    normalized_evidence = _normalize_evidence(evidence)
    task_ids = list(dict.fromkeys(str(x) for x in (source_task_ids or []) if str(x).strip()))
    if isinstance(suggested_patch, (dict, list)):
        patch_value = json.dumps(suggested_patch, ensure_ascii=False, sort_keys=True)
    elif suggested_patch is None:
        patch_value = None
    else:
        patch_value = str(suggested_patch)
    if proposal_id is not None:
        proposal_id = safe_archive_id(proposal_id, code="curation.proposal_id", label="proposal_id", exit_code=2)
    now = utcnow()
    own = connection is None
    con = connection or connect_online_db(knowledge_home)
    try:
        if own:
            con.execute("BEGIN IMMEDIATE")
        if proposal_id:
            existing = con.execute(
                "SELECT * FROM curation_proposals WHERE proposal_id = ?", (proposal_id,)
            ).fetchone()
            if existing is not None:
                return _row_to_proposal(existing, knowledge_home)
        pending = con.execute(
            """
            SELECT * FROM curation_proposals
            WHERE status = 'pending' AND card_id = ? AND suggested_action = ?
              AND (card_sha256 = ? OR (card_sha256 IS NULL AND ? IS NULL))
            ORDER BY created_at ASC, proposal_id ASC LIMIT 1
            """,
            (cid, action, sha, sha),
        ).fetchone()
        if pending is not None:
            pid = pending["proposal_id"]
            prev = _row_to_proposal(pending, knowledge_home)
            merged_tasks = list(dict.fromkeys([*(prev.get("source_task_ids") or []), *task_ids]))
            merged_evidence = _merge_evidence(prev.get("evidence") or [], normalized_evidence)
            merged_scope = normalized_scope or (prev.get("scope") or {})
            merged_rationale = rationale or prev.get("rationale") or ""
            merged_replaced_by = replaced_by or prev.get("replaced_by")
            merged_patch = patch_value if patch_value is not None else prev.get("suggested_patch")
            con.execute(
                """
                UPDATE curation_proposals
                SET card_sha256 = ?, card_version = ?, rationale = ?, scope_json = ?,
                    evidence_json = ?, replaced_by = ?, suggested_patch = ?,
                    source_task_ids = ?, source_signal_type = COALESCE(?, source_signal_type),
                    source_event_id = COALESCE(?, source_event_id),
                    actor = ?, updated_at = ?
                WHERE proposal_id = ? AND status = 'pending'
                """,
                (
                    sha,
                    version,
                    merged_rationale,
                    json.dumps(merged_scope, ensure_ascii=False, sort_keys=True),
                    json.dumps(merged_evidence, ensure_ascii=False, sort_keys=True),
                    merged_replaced_by,
                    merged_patch,
                    json.dumps(merged_tasks, ensure_ascii=False),
                    source_signal_type,
                    source_event_id,
                    actor,
                    now,
                    pid,
                ),
            )
            if own:
                con.commit()
            updated = _row_to_proposal(
                con.execute("SELECT * FROM curation_proposals WHERE proposal_id = ?", (pid,)).fetchone(),
                knowledge_home,
            )
            if own:
                _refresh_proposal_archive(updated, knowledge_home)
            return updated
        seed = canonical_json([cid, sha, rationale, normalized_scope, normalized_evidence, action, replaced_by, patch_value, task_ids, source_signal_type, uuid.uuid4().hex])
        pid = proposal_id or ("prop-" + hashlib.sha256(seed.encode("utf-8")).hexdigest()[:12])
        archive_path = archive_dir(knowledge_home) / f"{pid}.json"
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
        wrote_archive = False
        try:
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
                    archive_path.name,
                    now,
                    now,
                ),
            )
            write_json_atomic(archive_path, record)
            wrote_archive = True
            if own:
                con.commit()
        except Exception:
            if wrote_archive:
                try:
                    archive_path.unlink()
                except OSError:
                    pass
            raise
        row = con.execute("SELECT * FROM curation_proposals WHERE proposal_id = ?", (pid,)).fetchone()
        return _row_to_proposal(row, knowledge_home)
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
        return _row_to_proposal(row, knowledge_home) if row is not None else None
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
            params.append(normalize_card_id(card_id))
        where = ("WHERE " + " AND ".join(clauses)) if clauses else ""
        try:
            rows = con.execute(
                f"SELECT * FROM curation_proposals {where} ORDER BY created_at DESC, proposal_id DESC LIMIT ?",
                [*params, max(1, int(limit))],
            ).fetchall()
        except Exception:
            return []
        return [_row_to_proposal(r, knowledge_home) for r in rows]
    finally:
        con.close()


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
        if own:
            con.execute("BEGIN IMMEDIATE")
        row = con.execute(
            "SELECT * FROM curation_proposals WHERE proposal_id = ?", (proposal_id,)
        ).fetchone()
        if row is None:
            raise KnowledgeError("curation.proposal_not_found", f"proposal not found: {proposal_id}", exit_code=4)
        before = _row_to_proposal(row, knowledge_home)
        if before["status"] != "pending":
            raise KnowledgeError(
                "curation.proposal_not_pending",
                f"proposal {proposal_id} is {before['status']}, not pending",
                exit_code=6,
            )
        now = utcnow()
        cur = con.execute(
            """
            UPDATE curation_proposals
            SET status = 'dismissed', dismissed_at = ?, dismissal_reason = ?,
                updated_at = ?, actor = COALESCE(actor, ?)
            WHERE proposal_id = ? AND status = 'pending'
            """,
            (now, reason, now, actor, proposal_id),
        )
        if cur.rowcount != 1:
            raise KnowledgeError(
                "curation.proposal_not_pending",
                f"proposal {proposal_id} was concurrently modified",
                exit_code=6,
            )
        if own:
            con.commit()
        updated = _row_to_proposal(
            con.execute("SELECT * FROM curation_proposals WHERE proposal_id = ?", (proposal_id,)).fetchone(),
            knowledge_home,
        )
    except Exception:
        if own:
            con.rollback()
        raise
    finally:
        if own:
            con.close()
    if own:
        _refresh_proposal_archive(updated, knowledge_home)
    return {"proposal": updated, "proposal_id": proposal_id, "status": "dismissed"}


def _render_patch_text(card_path: Path, patch_value) -> tuple[str, str]:
    before_text = card_path.read_text(encoding="utf-8")
    fm, body = split_frontmatter(before_text, str(card_path))
    if patch_value is None or (isinstance(patch_value, str) and not patch_value.strip()):
        raise KnowledgeError("curation.patch_missing", "proposal has no usable suggested_patch", exit_code=2)
    explicit_status_stable = False
    explicit_verified = False

    def check_explicit_keys(value) -> None:
        nonlocal explicit_status_stable, explicit_verified
        if isinstance(value, dict):
            for key, item in value.items():
                kl = str(key).strip().lower()
                if kl == "status" and str(item).strip().lower() == "stable":
                    explicit_status_stable = True
                if kl in _FORBIDDEN_PATCH_KEYS and bool(item):
                    explicit_verified = True
                if isinstance(item, (dict, list)):
                    check_explicit_keys(item)
        elif isinstance(value, list):
            for item in value:
                check_explicit_keys(item)

    if isinstance(patch_value, dict):
        patch = patch_value
        if not patch:
            raise KnowledgeError("curation.patch_noop", "suggested_patch is an empty mapping", exit_code=2)
        check_explicit_keys(patch)
        new_fm, new_body = dict(fm), body
        for key, value in patch.items():
            if key in ("body", "markdown"):
                new_body = str(value)
            elif key == "frontmatter" and isinstance(value, dict):
                new_fm.update(value)
            else:
                new_fm[key] = value
        if new_fm == fm and new_body == body:
            raise KnowledgeError("curation.patch_noop", "suggested_patch does not change the card", exit_code=2)
        if explicit_status_stable:
            raise KnowledgeError("curation.patch_forbidden", "agent patch may not set status: stable", exit_code=2)
        if explicit_verified:
            raise KnowledgeError("curation.patch_forbidden", "agent patch may not inject fake verified fields", exit_code=2)
        for key in _FORBIDDEN_PATCH_KEYS:
            if key in new_fm and key not in fm:
                raise KnowledgeError("curation.patch_forbidden", f"agent patch may not inject {key}", exit_code=2)
        today = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d")
        new_fm["updated_at"] = today
        after_text = (
            "---\n"
            + yaml.safe_dump(new_fm, allow_unicode=True, sort_keys=False).strip()
            + "\n---\n"
            + new_body.lstrip()
        )
        if after_text == before_text:
            raise KnowledgeError("curation.patch_noop", "suggested_patch does not change the card", exit_code=2)
        return before_text, after_text
    if isinstance(patch_value, str):
        raw = patch_value.strip()
        if not raw:
            raise KnowledgeError("curation.patch_missing", "proposal has no usable suggested_patch", exit_code=2)
        if raw.startswith("---"):
            parsed_fm, _parsed_body = split_frontmatter(raw, f"{card_path} (patch)")
            after_text = raw if raw.endswith("\n") else raw + "\n"
            if after_text == before_text:
                raise KnowledgeError("curation.patch_noop", "suggested_patch does not change the card", exit_code=2)
            if parsed_fm.get("status") == "stable" and fm.get("status") != "stable":
                raise KnowledgeError("curation.patch_forbidden", "agent patch may not set status: stable", exit_code=2)
            for key in _FORBIDDEN_PATCH_KEYS:
                if key in parsed_fm and (key not in fm or parsed_fm.get(key) != fm.get(key)):
                    raise KnowledgeError("curation.patch_forbidden", f"agent patch may not inject {key}", exit_code=2)
            return before_text, after_text
        try:
            decoded = json.loads(raw)
        except (TypeError, ValueError):
            decoded = None
        if isinstance(decoded, dict):
            return _render_patch_text(card_path, decoded)
        if isinstance(decoded, (int, float, bool, list)):
            raise KnowledgeError("curation.patch_invalid", "suggested_patch JSON must be an object", exit_code=2)
        if raw.startswith("#"):
            if raw == body.strip():
                raise KnowledgeError("curation.patch_noop", "suggested_patch does not change the card", exit_code=2)
            today = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d")
            new_fm = dict(fm)
            new_fm["updated_at"] = today
            after_text = (
                "---\n"
                + yaml.safe_dump(new_fm, allow_unicode=True, sort_keys=False).strip()
                + "\n---\n"
                + raw
                + ("\n" if not raw.endswith("\n") else "")
            )
            if after_text == before_text:
                raise KnowledgeError("curation.patch_noop", "suggested_patch does not change the card", exit_code=2)
            return before_text, after_text
        try:
            decoded = yaml.safe_load(raw)
        except yaml.YAMLError:
            decoded = None
        if isinstance(decoded, dict):
            return _render_patch_text(card_path, decoded)
        raise KnowledgeError(
            "curation.patch_invalid",
            "suggested_patch is plain prose, not structured JSON/YAML/frontmatter/markdown",
            exit_code=2,
        )
    raise KnowledgeError("curation.patch_invalid", f"unsupported suggested_patch type: {type(patch_value).__name__}", exit_code=2)


def _lint_card_errors(errors: list[dict], rel_card: str) -> list[dict]:
    return [
        err for err in errors
        if not err.get("path") or err.get("path") == rel_card or err.get("path") == f"{rel_card}#root"
    ]


def apply_curation_proposal(
    proposal_id: str,
    *,
    knowledge_root: Path | str | None = None,
    actor: str = "human",
    rationale: str | None = None,
    knowledge_home: Path | str | None = None,
    connection=None,
) -> dict:
    """Apply a pending Offline proposal with sha/lint/forbidden-patch guards and sync errors surfaced."""
    own = connection is None
    con = connection or connect_online_db(knowledge_home)
    root = None
    try:
        if own:
            con.execute("BEGIN IMMEDIATE")
        row = con.execute(
            "SELECT * FROM curation_proposals WHERE proposal_id = ?", (proposal_id,)
        ).fetchone()
        if row is None:
            raise KnowledgeError("curation.proposal_not_found", f"proposal not found: {proposal_id}", exit_code=4)
        proposal = _row_to_proposal(row, knowledge_home)
        if proposal["status"] != "pending":
            raise KnowledgeError(
                "curation.proposal_not_pending",
                f"proposal {proposal_id} is {proposal['status']}, not pending",
                exit_code=6,
            )
        card_id = proposal["card_id"]
        root, _ = resolve_knowledge_root(str(knowledge_root) if knowledge_root else None)
        card_path_obj = card_file(root, card_id)
        if not card_path_obj.is_file():
            raise KnowledgeError("curation.card_missing", f"offline card not found: {card_id}", exit_code=4)
        current_sha = hashlib.sha256(card_path_obj.read_bytes()).hexdigest()
        expected_sha = proposal.get("card_sha256")
        if expected_sha and str(expected_sha) != current_sha:
            raise KnowledgeError(
                "curation.card_version_mismatch",
                f"card {card_id} sha256 is {current_sha}, proposal expects {expected_sha}",
                exit_code=6,
            )
        reason = rationale or proposal.get("rationale") or f"apply proposal {proposal_id}"
        action = proposal["suggested_action"]
        rel_card = f"knowledge/{card_id}.md"
        before_text = card_path_obj.read_text(encoding="utf-8")
        from .ingest import sync_indexes
        from .lint import lint_repo

        replaced_by = normalize_card_id(proposal["replaced_by"]) if proposal.get("replaced_by") else None
        if action == "deprecate":
            fm, body = split_frontmatter(before_text, str(card_path_obj))
            today = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d")
            fm["status"] = "deprecated"
            fm["deprecated_reason"] = reason
            fm["updated_at"] = today
            if replaced_by:
                fm["replaced_by"] = replaced_by
            after_text = (
                "---\n"
                + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False).strip()
                + "\n---\n"
                + body.lstrip()
            )
            audit_action = "deprecate"
            log_line = (
                f"[curation:{actor}] deprecate `{card_id}`: {reason}"
                + (f" (replaced_by: `{replaced_by}`)" if replaced_by else "")
            )
            lint_label = "deprecated"
        else:
            before_text, after_text = _render_patch_text(card_path_obj, proposal.get("suggested_patch"))
            audit_action = "apply_proposal"
            log_line = f"[curation:{actor}] {action} `{card_id}` from proposal `{proposal_id}`"
            lint_label = "patched"

        write_text_atomic(card_path_obj, after_text)
        audit = None
        try:
            errors = _lint_card_errors(lint_repo(root), rel_card)
            if errors:
                raise KnowledgeError(
                    "curation.lint_failed",
                    f"{lint_label} card failed lint: {errors[0].get('code')}: {errors[0].get('message')}",
                    exit_code=6,
                )
            sync_res = sync_indexes(root, check=False)
            if isinstance(sync_res, dict) and sync_res.get("ok") is False:
                raise KnowledgeError(
                    "curation.sync_failed",
                    f"sync_indexes failed after updating {card_id}",
                    exit_code=6,
                )
            audit = record_audit(
                "offline",
                card_id,
                audit_action,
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
            cur = con.execute(
                """
                UPDATE curation_proposals
                SET status = 'applied', applied_at = ?, applied_audit_id = ?, updated_at = ?
                WHERE proposal_id = ? AND status = 'pending'
                """,
                (now, audit["audit_id"], now, proposal_id),
            )
            if cur.rowcount != 1:
                raise KnowledgeError(
                    "curation.proposal_not_pending",
                    f"proposal {proposal_id} was concurrently modified",
                    exit_code=6,
                )
            if own:
                con.commit()
        except Exception:
            write_text_atomic(card_path_obj, before_text)
            try:
                sync_indexes(root, check=False)
            except Exception:
                pass
            if audit and audit.get("archive_file"):
                try:
                    arc = Path(audit["archive_file"])
                    if arc.exists():
                        arc.unlink()
                except OSError:
                    pass
            raise
        warnings: list[str] = []
        try:
            append_daily_log(root, log_line)
        except OSError as exc:
            warnings.append(f"daily_log_write_failed:{exc}")
        updated = _row_to_proposal(
            con.execute("SELECT * FROM curation_proposals WHERE proposal_id = ?", (proposal_id,)).fetchone(),
            knowledge_home,
        )
    except Exception:
        if own:
            con.rollback()
        raise
    finally:
        if own:
            con.close()
    if own:
        try:
            _refresh_proposal_archive(updated, knowledge_home)
        except OSError as exc:
            warnings.append(f"proposal_archive_refresh_failed:{exc}")
    result_out = {
        "proposal": updated,
        "proposal_id": proposal_id,
        "status": "applied",
        "card_id": card_id,
        "card_path": card_path,
        "card_sha256": card_sha_for(root, card_id),
        "audit": audit,
        "audit_id": audit["audit_id"] if audit else None,
    }
    if warnings:
        result_out["warnings"] = warnings
    return result_out
