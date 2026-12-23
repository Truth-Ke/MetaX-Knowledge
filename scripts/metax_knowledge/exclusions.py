"""Confirmed Offline error bindings and explicit exclusion clearing."""

from __future__ import annotations

import hashlib
import json
import uuid
from pathlib import Path

from .curation_common import card_file, normalize_card_id, record_audit
from .loader import KnowledgeError, canonical_json, resolve_knowledge_root
from .online import _row_to_exclusion, connect_online_db
from .scope import parse_scope_arg
from .trace import utcnow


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
    """Record an explicitly confirmed Offline error bound to exact card version+canonical scope."""
    if not card_id:
        raise KnowledgeError("curation.card_missing", "card_id is required", exit_code=2)
    cid = normalize_card_id(card_id)
    normalized_scope = parse_scope_arg(scope, strict=True) if scope is not None else {}
    root, _ = resolve_knowledge_root(str(knowledge_root) if knowledge_root else None)
    card_path = card_file(root, cid)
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
    all: bool = False,
    rationale: str = "exclusion cleared",
    reason: str | None = None,
    actor: str = "human",
    knowledge_home: Path | str | None = None,
    connection=None,
) -> dict:
    """Clear active exclusions only with an explicit filter and always write an audit row."""
    if not exclusion_id and not card_id and not all:
        raise KnowledgeError(
            "curation.exclusion_filter_required",
            "clear_offline_exclusion requires exclusion_id, card_id, or all=True",
            exit_code=2,
        )
    text_reason = reason or rationale
    own = connection is None
    con = connection or connect_online_db(knowledge_home)
    try:
        clauses = ["status = 'active'"]
        params: list = []
        if exclusion_id:
            clauses.append("exclusion_id = ?")
            params.append(str(exclusion_id))
        if card_id:
            clauses.append("card_id = ?")
            params.append(normalize_card_id(card_id))
        if card_sha256:
            clauses.append("card_sha256 = ?")
            params.append(card_sha256)
        rows = con.execute(
            f"SELECT * FROM offline_exclusions WHERE {' AND '.join(clauses)} ORDER BY created_at DESC",
            params,
        ).fetchall()
        if exclusion_id and not rows:
            raise KnowledgeError(
                "curation.exclusion_not_found",
                f"active offline exclusion not found: {exclusion_id}",
                exit_code=4,
            )
        before_rows = [_row_to_exclusion(r) for r in rows]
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
        target_id = (
            before_rows[0]["card_id"]
            if len(before_rows) == 1
            else (normalize_card_id(card_id) if card_id else (exclusion_id or "all"))
        )
        audit = record_audit(
            "offline",
            target_id,
            "clear_offline_exclusion",
            actor,
            text_reason,
            before_snapshot={"exclusions": before_rows},
            after_snapshot={"exclusions": updated_rows},
            trigger_event_ids=sorted({eid for row in before_rows for eid in (row.get("trigger_event_ids") or [])}),
            knowledge_home=knowledge_home,
            connection=con,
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
    out = {
        "cleared": len(ids),
        "exclusion_ids": ids,
        "exclusions": updated_rows,
        "actor": actor,
        "audit": audit,
        "audit_id": audit["audit_id"],
    }
    if len(updated_rows) == 1:
        out["exclusion"] = updated_rows[0]
    return out
