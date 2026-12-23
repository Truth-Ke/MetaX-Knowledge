"""Online Knowledge storage (SQLite WAL) and unified Offline+Online search."""

from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
from pathlib import Path

from .loader import KnowledgeError, canonical_json, resolve_knowledge_root
from .query import cmd_search, normalize_filters, open_valid_index
from .textmatch import QueryPlan, score_fields
from .trace import utcnow

UNIFIED_SCHEMA = "metax-knowledge.unified-query.v1"
ONLINE_STATUSES = (
    "active",
    "promoted",
    "superseded",
    "rejected",
    "withdrawn",
    "pending_review",
)
CONTRIBUTION_KINDS = (
    "optimization",
    "failure",
    "constraint",
    "observation",
    "api_behavior",
    "hardware_fact",
    "env_behavior",
    "hypothesis_refuted",
)
SCOPE_FIELDS = ("platform", "sdk", "framework", "branch")
GENERIC_SCOPE_VALUES = ("", "unknown", "any", "all", "none")

_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS event_queue (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    task_kind       TEXT NOT NULL,
    event_id        TEXT NOT NULL UNIQUE,
    flow_id         TEXT NOT NULL,
    run_id          TEXT NOT NULL,
    stage_id        TEXT NOT NULL,
    comparison_id   TEXT NOT NULL,
    knowledge_key   TEXT NOT NULL,
    profile         TEXT NOT NULL,
    status          TEXT NOT NULL DEFAULT 'queued',
    payload_json    TEXT NOT NULL,
    evidence_json   TEXT NOT NULL,
    attempts        INTEGER NOT NULL DEFAULT 0,
    lease_until     TEXT,
    lease_token     TEXT,
    max_attempts    INTEGER NOT NULL DEFAULT 3,
    error_message   TEXT,
    result_json     TEXT,
    created_at      TEXT NOT NULL,
    updated_at      TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_queue_claim
    ON event_queue(task_kind, status, lease_until, created_at);
CREATE INDEX IF NOT EXISTS idx_queue_run
    ON event_queue(run_id, status);
CREATE INDEX IF NOT EXISTS idx_queue_cmp
    ON event_queue(comparison_id, status);

CREATE TABLE IF NOT EXISTS online_entries (
    entry_id           TEXT PRIMARY KEY,
    knowledge_key      TEXT NOT NULL,
    comparison_id      TEXT NOT NULL,
    domain             TEXT NOT NULL,
    technology         TEXT NOT NULL,
    contribution_kind  TEXT NOT NULL,
    status             TEXT NOT NULL DEFAULT 'active',
    platform           TEXT,
    sdk                TEXT,
    framework          TEXT,
    branch             TEXT,
    revision           INTEGER NOT NULL DEFAULT 1,
    strategy           TEXT,
    review_status      TEXT NOT NULL DEFAULT 'verified',
    title              TEXT NOT NULL,
    observed_fact      TEXT NOT NULL,
    hypothesis         TEXT,
    metrics_json       TEXT NOT NULL DEFAULT '{}',
    conditions_json    TEXT NOT NULL DEFAULT '{}',
    counterexamples_json TEXT NOT NULL DEFAULT '[]',
    evidence_json      TEXT NOT NULL DEFAULT '[]',
    source_event_ids   TEXT NOT NULL DEFAULT '[]',
    promoted_card_id   TEXT,
    superseded_by      TEXT,
    invalidated_reason TEXT,
    valid_from         TEXT NOT NULL,
    superseded_at      TEXT,
    created_at         TEXT NOT NULL,
    updated_at         TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_online_lookup
    ON online_entries(status, domain, platform, framework, knowledge_key);
CREATE INDEX IF NOT EXISTS idx_online_scope
    ON online_entries(status, platform, sdk, framework, branch);

CREATE TABLE IF NOT EXISTS curation_audit (
    audit_id          TEXT PRIMARY KEY,
    target_layer      TEXT NOT NULL,
    target_id         TEXT NOT NULL,
    action            TEXT NOT NULL,
    actor             TEXT NOT NULL,
    trigger_event_ids TEXT NOT NULL,
    rationale         TEXT NOT NULL,
    before_snapshot   TEXT,
    after_snapshot    TEXT,
    before_revision   INTEGER,
    after_revision    INTEGER,
    archive_file      TEXT NOT NULL,
    git_branch        TEXT,
    created_at        TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_audit_target
    ON curation_audit(target_layer, target_id, created_at);

CREATE TABLE IF NOT EXISTS curation_proposals (
    proposal_id       TEXT PRIMARY KEY,
    card_id           TEXT NOT NULL,
    card_sha256       TEXT,
    card_version      TEXT,
    rationale         TEXT NOT NULL,
    scope_json        TEXT NOT NULL DEFAULT '{}',
    evidence_json     TEXT NOT NULL DEFAULT '[]',
    suggested_action  TEXT NOT NULL,
    replaced_by       TEXT,
    suggested_patch   TEXT,
    status            TEXT NOT NULL DEFAULT 'pending',
    source_task_ids   TEXT NOT NULL DEFAULT '[]',
    source_signal_type TEXT,
    source_event_id   TEXT,
    actor             TEXT,
    archive_file      TEXT,
    created_at        TEXT NOT NULL,
    updated_at        TEXT NOT NULL,
    applied_at        TEXT,
    applied_audit_id  TEXT,
    dismissed_at      TEXT,
    dismissal_reason  TEXT
);
CREATE INDEX IF NOT EXISTS idx_proposal_status
    ON curation_proposals(status, card_id, created_at);

CREATE TABLE IF NOT EXISTS offline_exclusions (
    exclusion_id      TEXT PRIMARY KEY,
    card_id           TEXT NOT NULL,
    card_sha256       TEXT NOT NULL,
    scope_json        TEXT NOT NULL DEFAULT '{}',
    rationale         TEXT NOT NULL,
    audit_id          TEXT,
    status            TEXT NOT NULL DEFAULT 'active',
    actor             TEXT,
    trigger_event_ids TEXT NOT NULL DEFAULT '[]',
    created_at        TEXT NOT NULL,
    cleared_at        TEXT,
    cleared_reason    TEXT
);
CREATE INDEX IF NOT EXISTS idx_exclusion_lookup
    ON offline_exclusions(status, card_id, card_sha256);
"""

# Additive migrations for databases created by earlier revisions.
_COLUMN_MIGRATIONS = (
    ("event_queue", "result_json", "TEXT"),
    ("event_queue", "lease_token", "TEXT"),
    ("event_queue", "max_attempts", "INTEGER NOT NULL DEFAULT 3"),
    ("online_entries", "revision", "INTEGER NOT NULL DEFAULT 1"),
    ("online_entries", "strategy", "TEXT"),
    ("online_entries", "review_status", "TEXT NOT NULL DEFAULT 'verified'"),
    ("online_entries", "conditions_json", "TEXT NOT NULL DEFAULT '{}'"),
    ("online_entries", "counterexamples_json", "TEXT NOT NULL DEFAULT '[]'"),
    ("curation_audit", "before_revision", "INTEGER"),
    ("curation_audit", "after_revision", "INTEGER"),
)
_LEGACY_REVIEW_COLUMNS = ("revision", "strategy", "conditions_json", "counterexamples_json", "review_status")


def _resolve_home_path(explicit: Path | str | None = None) -> Path:
    if explicit:
        return Path(explicit).expanduser().resolve()
    env_val = (os.environ.get("METAX_KNOWLEDGE_HOME") or "").strip()
    return Path(env_val).expanduser().resolve() if env_val else (Path.home() / ".metax-knowledge-home")


def resolve_knowledge_home(explicit: Path | str | None = None, *, create: bool = True) -> Path:
    """Resolve the local shared runtime directory outside the Git repository."""
    home = _resolve_home_path(explicit)
    if create:
        home.mkdir(parents=True, exist_ok=True)
    return home


def online_db_path(knowledge_home: Path | str | None = None) -> Path:
    return _resolve_home_path(knowledge_home) / "online.sqlite3"


def _has_verifiable_evidence(row: dict) -> bool:
    try:
        evidence = json.loads(row.get("evidence_json") or "[]")
        events = json.loads(row.get("source_event_ids") or "[]")
    except (TypeError, ValueError):
        return False
    return bool(
        isinstance(evidence, list)
        and any(isinstance(item, dict) and item for item in evidence)
        and isinstance(events, list)
        and any(isinstance(item, str) and item.strip() for item in events)
    )


def _mark_legacy_entries(con: sqlite3.Connection) -> None:
    rows = con.execute(
        "SELECT entry_id, status, metrics_json, evidence_json, source_event_ids FROM online_entries"
    ).fetchall()
    for row in rows:
        item = dict(row)
        if item.get("status") == "pending_review":
            continue
        if item.get("status") == "active" and not _has_verifiable_evidence(item):
            con.execute(
                """
                UPDATE online_entries
                SET status = 'pending_review', review_status = 'needs_review',
                    invalidated_reason = COALESCE(NULLIF(invalidated_reason, ''), 'legacy_entry_needs_review')
                WHERE entry_id = ?
                """,
                (item["entry_id"],),
            )
        else:
            con.execute(
                "UPDATE online_entries SET review_status = 'legacy_reviewed' WHERE entry_id = ?",
                (item["entry_id"],),
            )


def _ensure_schema(con: sqlite3.Connection) -> None:
    con.executescript(_SCHEMA_SQL)
    existing_cols = {
        table: {row[1] for row in con.execute(f"PRAGMA table_info({table})")}
        for table in (
            "event_queue",
            "online_entries",
            "curation_audit",
            "curation_proposals",
            "offline_exclusions",
        )
    }
    legacy_online = not set(_LEGACY_REVIEW_COLUMNS).issubset(existing_cols["online_entries"])
    for table, column, ddl in _COLUMN_MIGRATIONS:
        cols = {row[1] for row in con.execute(f"PRAGMA table_info({table})")}
        if column not in cols:
            con.execute(f"ALTER TABLE {table} ADD COLUMN {column} {ddl}")
    if legacy_online:
        _mark_legacy_entries(con)
    con.commit()


def connect_online_db(knowledge_home: Path | str | None = None) -> sqlite3.Connection:
    """Open the WAL SQLite store for event_queue, online_entries, and curation_audit."""
    home = resolve_knowledge_home(knowledge_home)
    db_path = home / "online.sqlite3"
    con = sqlite3.connect(str(db_path), timeout=10.0)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA busy_timeout=5000")
    _ensure_schema(con)
    return con


def open_online_db_readonly(
    knowledge_home: Path | str | None = None,
) -> sqlite3.Connection | None:
    """Open an existing Online DB read-only. Never creates the home directory or schema."""
    db_path = online_db_path(knowledge_home)
    if not db_path.is_file():
        return None
    con = sqlite3.connect(f"{db_path.as_uri()}?mode=ro", uri=True, timeout=10.0)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA query_only=ON")
    con.execute("PRAGMA busy_timeout=5000")
    return con


def _row_to_entry(row: sqlite3.Row) -> dict:
    item = dict(row)
    item["revision"] = int(item.get("revision") or 1)
    item["metrics"] = json.loads(item.pop("metrics_json", None) or "{}")
    item["conditions"] = json.loads(item.pop("conditions_json", None) or "{}")
    item["counterexamples"] = json.loads(item.pop("counterexamples_json", None) or "[]")
    item["evidence_refs"] = json.loads(item.pop("evidence_json", None) or "[]")
    item["source_event_ids"] = json.loads(item.pop("source_event_ids", None) or "[]")
    item["scope"] = {field: item.get(field) for field in SCOPE_FIELDS}
    item["layer"] = "online"
    item["trust"] = "reference_only"
    return item


def make_entry_id(
    knowledge_key: str,
    contribution_kind: str,
    *,
    scope: dict | None = None,
    strategy: str | None = None,
    direction: str | None = None,
    platform: str | None = None,
    sdk: str | None = None,
    framework: str | None = None,
    branch: str | None = None,
) -> str:
    """Stable identity from key, scope, kind and strategy/direction; display title is mutable."""
    scope_sig: dict[str, str] = {}
    if isinstance(scope, dict):
        for field in SCOPE_FIELDS:
            val = scope.get(field)
            if val not in (None, ""):
                scope_sig[field] = str(val).strip().lower()
    elif isinstance(scope, (list, tuple)):
        scope_sig["scope"] = "|".join(str(item).strip().lower() for item in scope)
    elif scope not in (None, ""):
        scope_sig["scope"] = str(scope).strip().lower()
    for field, val in (
        ("platform", platform),
        ("sdk", sdk),
        ("framework", framework),
        ("branch", branch),
    ):
        if val not in (None, ""):
            scope_sig[field] = str(val).strip().lower()
    strategy_val = strategy if strategy is not None else direction
    raw = canonical_json(
        [
            str(knowledge_key or "").strip().lower(),
            scope_sig,
            str(contribution_kind or "").strip().lower(),
            str(strategy_val or "").strip().casefold(),
        ]
    )
    return "onl-" + hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12]


def upsert_entry(
    *,
    knowledge_key: str,
    comparison_id: str,
    domain: str,
    technology: str,
    contribution_kind: str,
    title: str,
    observed_fact: str,
    hypothesis: str = "",
    platform: str | None = None,
    sdk: str | None = None,
    framework: str | None = None,
    branch: str | None = None,
    strategy: str | None = None,
    direction: str | None = None,
    metrics: dict | None = None,
    conditions: dict | None = None,
    counterexamples: list | None = None,
    evidence_refs: list | None = None,
    source_event_ids: list[str] | None = None,
    entry_id: str | None = None,
    knowledge_home: Path | str | None = None,
    connection: sqlite3.Connection | None = None,
) -> dict:
    """Insert or incrementally update a published Online Knowledge entry.

    When ``connection`` is supplied the caller owns the transaction: SQL runs on that
    connection and no commit/rollback/close is performed.
    """
    if not observed_fact or not str(observed_fact).strip():
        raise KnowledgeError("online.invalid_entry", "observed_fact is required", exit_code=2)
    kind = contribution_kind if contribution_kind in CONTRIBUTION_KINDS else "observation"
    eid = entry_id or make_entry_id(
        knowledge_key,
        kind,
        strategy=strategy,
        direction=direction,
        platform=platform,
        sdk=sdk,
        framework=framework,
        branch=branch,
    )
    now = utcnow()
    own = connection is None
    con = connection or connect_online_db(knowledge_home)
    try:
        existing = con.execute(
            "SELECT * FROM online_entries WHERE entry_id = ?", (eid,)
        ).fetchone()
        incoming_events = {
            str(item).strip() for item in (source_event_ids or []) if str(item).strip()
        }
        archived_rows = con.execute(
            """
            SELECT * FROM online_entries
            WHERE (entry_id = ? OR entry_id LIKE ?)
              AND status IN ('rejected', 'withdrawn')
            ORDER BY updated_at DESC, entry_id DESC
            """,
            (eid, f"{eid}-v%"),
        ).fetchall()
        if archived_rows:
            archived_events: set[str] = set()
            for row in archived_rows:
                try:
                    archived_events.update(
                        str(item)
                        for item in json.loads(row["source_event_ids"] or "[]")
                        if str(item).strip()
                    )
                except (TypeError, ValueError):
                    continue
            if not incoming_events or incoming_events.issubset(archived_events):
                blocked_row = None
                if incoming_events:
                    for row in archived_rows:
                        try:
                            row_events = set(json.loads(row["source_event_ids"] or "[]"))
                        except (TypeError, ValueError):
                            row_events = set()
                        if incoming_events & row_events:
                            blocked_row = row
                            break
                blocked = _row_to_entry(blocked_row or archived_rows[0])
                blocked["resurrect_blocked"] = True
                blocked["blocked_source_event_ids"] = sorted(incoming_events)
                return blocked
        if incoming_events:
            all_archived = con.execute(
                "SELECT * FROM online_entries WHERE status IN ('rejected', 'withdrawn') ORDER BY updated_at DESC"
            ).fetchall()
            global_events: set[str] = set()
            for row in all_archived:
                try:
                    global_events.update(
                        str(item)
                        for item in json.loads(row["source_event_ids"] or "[]")
                        if str(item).strip()
                    )
                except (TypeError, ValueError):
                    continue
            if all_archived and incoming_events.issubset(global_events):
                blocked_row = None
                for row in all_archived:
                    try:
                        row_events = set(json.loads(row["source_event_ids"] or "[]"))
                    except (TypeError, ValueError):
                        row_events = set()
                    if incoming_events & row_events:
                        blocked_row = row
                        break
                blocked = _row_to_entry(blocked_row or all_archived[0])
                blocked["resurrect_blocked"] = True
                blocked["blocked_source_event_ids"] = sorted(incoming_events)
                return blocked
        # Preserve history when a previous entry with the same identity was archived:
        # mint a versioned active entry_id instead of mutating an archived row invisibly.
        if existing is not None and existing["status"] in (
            "superseded",
            "rejected",
            "withdrawn",
            "pending_review",
            "promoted",
        ):
            ver = 2
            while con.execute(
                "SELECT 1 FROM online_entries WHERE entry_id = ?", (f"{eid}-v{ver}",)
            ).fetchone() is not None:
                ver += 1
            eid = f"{eid}-v{ver}"
            existing = None
        if existing is not None:
            merged_events = sorted(
                set(json.loads(existing["source_event_ids"] or "[]"))
                | set(source_event_ids or [])
            )
            merged_evidence = json.loads(existing["evidence_json"] or "[]")
            seen_ev = {json.dumps(x, sort_keys=True) for x in merged_evidence}
            for ev in evidence_refs or []:
                key = json.dumps(ev, sort_keys=True)
                if key not in seen_ev:
                    merged_evidence.append(ev)
                    seen_ev.add(key)
            existing_conditions = json.loads(existing["conditions_json"] or "{}") if "conditions_json" in existing.keys() else {}
            existing_counter = json.loads(existing["counterexamples_json"] or "[]") if "counterexamples_json" in existing.keys() else []
            merged_conditions = existing_conditions if conditions is None else {
                **existing_conditions,
                **conditions,
            }
            merged_counter = existing_counter if counterexamples is None else list(counterexamples)
            existing_strategy = existing["strategy"] if "strategy" in existing.keys() else None
            strategy_value = strategy if strategy is not None else (direction if direction is not None else existing_strategy)
            con.execute(
                """
                UPDATE online_entries
                SET comparison_id = ?, title = ?, observed_fact = ?, hypothesis = ?,
                    metrics_json = ?, evidence_json = ?, source_event_ids = ?,
                    platform = COALESCE(?, platform), sdk = COALESCE(?, sdk),
                    framework = COALESCE(?, framework), branch = COALESCE(?, branch),
                    strategy = ?, conditions_json = ?, counterexamples_json = ?,
                    status = 'active', review_status = 'verified', invalidated_reason = NULL,
                    revision = COALESCE(revision, 1) + 1, updated_at = ?
                WHERE entry_id = ?
                """,
                (
                    comparison_id,
                    str(title).strip(),
                    str(observed_fact).strip(),
                    str(hypothesis or existing["hypothesis"] or "").strip(),
                    json.dumps(metrics if metrics is not None else json.loads(existing["metrics_json"] or "{}"), ensure_ascii=False, sort_keys=True),
                    json.dumps(merged_evidence, ensure_ascii=False, sort_keys=True),
                    json.dumps(merged_events, ensure_ascii=False),
                    platform,
                    sdk,
                    framework,
                    branch,
                    strategy_value,
                    json.dumps(merged_conditions, ensure_ascii=False, sort_keys=True),
                    json.dumps(list(merged_counter), ensure_ascii=False, sort_keys=True),
                    now,
                    eid,
                ),
            )
        else:
            con.execute(
                """
                INSERT INTO online_entries (
                    entry_id, knowledge_key, comparison_id, domain, technology,
                    contribution_kind, status, platform, sdk, framework, branch,
                    revision, strategy, title, observed_fact, hypothesis, metrics_json,
                    conditions_json, counterexamples_json, evidence_json,
                    source_event_ids, valid_from, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, 'active', ?, ?, ?, ?, 1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    eid,
                    knowledge_key,
                    comparison_id,
                    domain or "inference",
                    technology or "unknown",
                    kind,
                    platform,
                    sdk,
                    framework,
                    branch,
                    strategy if strategy is not None else direction,
                    str(title).strip(),
                    str(observed_fact).strip(),
                    str(hypothesis or "").strip(),
                    json.dumps(metrics or {}, ensure_ascii=False, sort_keys=True),
                    json.dumps(conditions or {}, ensure_ascii=False, sort_keys=True),
                    json.dumps(list(counterexamples or []), ensure_ascii=False, sort_keys=True),
                    json.dumps(evidence_refs or [], ensure_ascii=False, sort_keys=True),
                    json.dumps(sorted(set(source_event_ids or [])), ensure_ascii=False),
                    now,
                    now,
                    now,
                ),
            )
        if own:
            con.commit()
        row = con.execute("SELECT * FROM online_entries WHERE entry_id = ?", (eid,)).fetchone()
        return _row_to_entry(row)
    except Exception:
        if own:
            con.rollback()
        raise
    finally:
        if own:
            con.close()


def get_entry(entry_id: str, *, knowledge_home: Path | str | None = None) -> dict | None:
    con = open_online_db_readonly(knowledge_home)
    if con is None:
        return None
    try:
        try:
            row = con.execute(
                "SELECT * FROM online_entries WHERE entry_id = ?", (entry_id,)
            ).fetchone()
        except sqlite3.OperationalError:
            return None
        return _row_to_entry(row) if row is not None else None
    finally:
        con.close()


def _scope_sql(
    field: str,
    value: str | None,
    *,
    allow_approximate: bool,
    clauses: list[str],
    params: list,
) -> None:
    if not value or allow_approximate:
        return
    target = str(value).strip().lower()
    placeholders = ", ".join("?" for _ in GENERIC_SCOPE_VALUES)
    clauses.append(
        f"(LOWER(COALESCE({field}, '')) = ? OR LOWER(COALESCE({field}, '')) IN ({placeholders}))"
    )
    params.append(target)
    params.extend(GENERIC_SCOPE_VALUES)


def _select_entries(
    con: sqlite3.Connection,
    *,
    status: str | None,
    domain: str | None,
    technology: str | None,
    knowledge_key: str | None,
    platform: str | None,
    sdk: str | None,
    framework: str | None,
    branch: str | None,
    allow_approximate: bool,
    limit: int | None,
) -> list[sqlite3.Row]:
    clauses: list[str] = []
    params: list = []
    if status and status != "all":
        clauses.append("status = ?")
        params.append(status)
    if domain:
        clauses.append("LOWER(COALESCE(domain, '')) = ?")
        params.append(domain.lower())
    if knowledge_key:
        clauses.append("knowledge_key = ?")
        params.append(knowledge_key)
    if technology:
        placeholders = ", ".join("?" for _ in ("", "unknown", "all"))
        clauses.append(
            "LOWER(COALESCE(technology, '')) = ? OR LOWER(COALESCE(technology, '')) IN "
            f"({placeholders})"
        )
        params.append(technology.lower())
        params.extend(("", "unknown", "all"))
    _scope_sql("platform", platform, allow_approximate=allow_approximate, clauses=clauses, params=params)
    _scope_sql("sdk", sdk, allow_approximate=allow_approximate, clauses=clauses, params=params)
    _scope_sql("framework", framework, allow_approximate=allow_approximate, clauses=clauses, params=params)
    _scope_sql("branch", branch, allow_approximate=allow_approximate, clauses=clauses, params=params)
    where = ("WHERE " + " AND ".join(f"({c})" for c in clauses)) if clauses else ""
    sql = f"SELECT * FROM online_entries {where} ORDER BY updated_at DESC, entry_id DESC"
    if limit is not None:
        sql += " LIMIT ?"
        params.append(max(1, int(limit)))
    try:
        return con.execute(sql, params).fetchall()
    except sqlite3.OperationalError:
        return []


def list_entries(
    *,
    status: str | None = "active",
    domain: str | None = None,
    technology: str | None = None,
    platform: str | None = None,
    sdk: str | None = None,
    framework: str | None = None,
    branch: str | None = None,
    knowledge_key: str | None = None,
    allow_approximate: bool = False,
    limit: int = 50,
    knowledge_home: Path | str | None = None,
) -> list[dict]:
    con = open_online_db_readonly(knowledge_home)
    if con is None:
        return []
    try:
        rows = _select_entries(
            con,
            status=status,
            domain=domain,
            technology=technology,
            knowledge_key=knowledge_key,
            platform=platform,
            sdk=sdk,
            framework=framework,
            branch=branch,
            allow_approximate=allow_approximate,
            limit=limit,
        )
        return [_row_to_entry(r) for r in rows]
    finally:
        con.close()


def search_online(
    query: str | None = None,
    *,
    domain: str | None = None,
    technology: str | None = None,
    platform: str | None = None,
    sdk: str | None = None,
    framework: str | None = None,
    branch: str | None = None,
    knowledge_key: str | None = None,
    status: str = "active",
    allow_approximate: bool = False,
    limit: int = 8,
    knowledge_home: Path | str | None = None,
) -> list[dict]:
    """Search active Online Knowledge entries using SQL scope filtering + textmatch scoring."""
    con = open_online_db_readonly(knowledge_home)
    if con is None:
        return []
    try:
        rows = _select_entries(
            con,
            status=status,
            domain=domain,
            technology=technology,
            knowledge_key=knowledge_key,
            platform=platform,
            sdk=sdk,
            framework=framework,
            branch=branch,
            allow_approximate=allow_approximate,
            limit=None,
        )
        candidates = [_row_to_entry(r) for r in rows]
    finally:
        con.close()

    plan = QueryPlan(query, texts=None) if (query and query.strip()) else None
    scored: list[tuple[float, str, str, dict]] = []
    for item in candidates:
        exact_hits = 0
        scope_checks = 0
        missing: list[str] = []
        difference: dict[str, dict] = {}
        for field, target in (
            ("platform", platform),
            ("sdk", sdk),
            ("framework", framework),
            ("branch", branch),
        ):
            if not target:
                continue
            scope_checks += 1
            source_val = item.get(field)
            val = str(source_val or "").strip().lower()
            target_l = str(target).strip().lower()
            if val == target_l:
                exact_hits += 1
            elif val in GENERIC_SCOPE_VALUES:
                missing.append(field)
            else:
                difference[field] = {"requested": str(target), "source": source_val}
        if difference and not allow_approximate:
            continue
        if scope_checks == 0:
            scope_match = "unscoped"
        elif difference:
            scope_match = "cross_scope"
        elif exact_hits == scope_checks:
            scope_match = "exact"
        elif exact_hits > 0:
            scope_match = "partial"
        else:
            scope_match = "generic"

        text_score = 0.0
        if plan is not None:
            fields = {
                "title": str(item.get("title", "")).casefold(),
                "description": str(item.get("observed_fact", "")).casefold(),
                "body": f"{item.get('hypothesis', '')} {item.get('knowledge_key', '')} {item.get('contribution_kind', '')}".casefold(),
                "id": str(item.get("entry_id", "")).casefold(),
            }
            raw_score, _ = score_fields(plan, fields)
            text_score = float(raw_score)
            if text_score <= 0.0 and not knowledge_key:
                continue

        scope_bonus = 2.0 * exact_hits if exact_hits else (0.0 if scope_checks == 0 else -0.5)
        if difference:
            scope_bonus = -1.0
        enriched = dict(item)
        enriched["scope_match"] = scope_match
        enriched["scope_difference"] = difference
        enriched["approximate_scope"] = bool(difference)
        enriched["scope_missing_fields"] = missing
        enriched["score"] = round(text_score + scope_bonus, 4)
        scored.append(
            (
                enriched["score"],
                str(enriched.get("updated_at") or ""),
                str(enriched.get("entry_id") or ""),
                enriched,
            )
        )

    scored.sort(key=lambda entry: (entry[0], entry[1], entry[2]), reverse=True)
    return [item for _, _, _, item in scored[: max(1, int(limit))]]


DEFAULT_MAX_TOTAL_CHARS = 12000


def _item_char_cost(item: dict) -> int:
    return len(json.dumps(item, ensure_ascii=False, sort_keys=True))


def _fallback_terms(query: str) -> list[str]:
    """Split a failed query into individual terms plus common alias spellings."""
    terms: list[str] = []
    seen: set[str] = set()

    def add(value: str) -> None:
        value = value.strip()
        if len(value) < 2:
            return
        key = value.casefold()
        if key in seen:
            return
        seen.add(key)
        terms.append(value)

    raw_tokens = [tok for tok in re.findall(r"[A-Za-z0-9_+./:-]+|[\u4e00-\u9fff]+", query)]
    for token in raw_tokens:
        add(token)
        for part in re.split(r"[/_.:-]+", token):
            add(part)
        if any(sep in token for sep in "_-/:"):
            add(re.sub(r"[-_/:]+", " ", token))
            add(token.replace("_", "-").replace(":", "-").replace("/", "-"))
        if token.isascii():
            add(token.casefold())
    return terms[:16]


def _apply_result_budget(
    offline_hits: list[dict],
    online_hits: list[dict],
    *,
    limit: int,
    max_total_chars: int | None,
) -> tuple[list[dict], list[dict], dict]:
    item_limit = max(0, int(limit))
    char_limit = None if max_total_chars is None else max(0, int(max_total_chars))
    selected_offline: list[dict] = []
    selected_online: list[dict] = []
    used_chars = 0
    truncated = False
    offline_index = online_index = 0
    while len(selected_offline) + len(selected_online) < item_limit:
        progressed = False
        for source, index, target in (
            (offline_hits, offline_index, selected_offline),
            (online_hits, online_index, selected_online),
        ):
            if len(selected_offline) + len(selected_online) >= item_limit:
                break
            if index >= len(source):
                continue
            candidate = source[index]
            if source is offline_hits:
                offline_index += 1
            else:
                online_index += 1
            cost = _item_char_cost(candidate)
            if char_limit is not None and used_chars + cost > char_limit:
                truncated = True
                continue
            target.append(candidate)
            used_chars += cost
            progressed = True
        if not progressed:
            if offline_index >= len(offline_hits) and online_index >= len(online_hits):
                break
            # Items remain but none fit the character budget.
            truncate_left = any(
                index < len(source)
                for source, index in ((offline_hits, offline_index), (online_hits, online_index))
            )
            if truncate_left:
                truncated = True
                break
    if (offline_index < len(offline_hits) or online_index < len(online_hits)):
        truncated = True
    return selected_offline, selected_online, {
        "limit": item_limit,
        "max_total_chars": char_limit,
        "used_chars": used_chars,
        "truncated": truncated,
    }


_EXCLUSION_SCOPE_KEYS = {
    "platform": ("platform", "platforms", "chip", "chips"),
    "sdk": ("sdk", "sdks"),
    "framework": ("framework", "frameworks"),
    "branch": ("branch", "branches"),
    "workload": ("workload", "workloads", "workload_id", "workload_ids"),
    "commit": ("commit", "commits"),
}
_GENERIC_EXCLUSION_VALUES = {"", "unknown", "any", "all", "*", "none"}


def _normalise_exclusion_scope(scope) -> dict[str, set[str]]:
    if isinstance(scope, str):
        try:
            scope = json.loads(scope)
        except (TypeError, ValueError):
            scope = {}
    if not isinstance(scope, dict):
        return {}
    flat = dict(scope)
    for nested_key in ("environment", "context", "scope"):
        nested = flat.get(nested_key)
        if isinstance(nested, dict):
            for key, value in nested.items():
                flat.setdefault(key, value)
    out: dict[str, set[str]] = {}
    for dim, keys in _EXCLUSION_SCOPE_KEYS.items():
        values: list[str] = []
        for key in keys:
            raw = flat.get(key)
            if raw in (None, ""):
                continue
            if isinstance(raw, (list, tuple, set)):
                values.extend(str(v) for v in raw if v not in (None, ""))
            else:
                values.append(str(raw))
        cleaned = {v.strip().lower() for v in values if v.strip()}
        if cleaned:
            out[dim] = cleaned
    return out


def _exclusion_applies(exclusion: dict, query_scope: dict) -> bool:
    dims = _normalise_exclusion_scope(exclusion.get("scope") or {})
    if not dims:
        return True
    for dim, allowed in dims.items():
        if not allowed or allowed & {"any", "all", "*"}:
            continue
        requested = query_scope.get(dim)
        if requested in (None, ""):
            # Unscoped query: an active exclusion is still a confirmed error and must
            # not leak while a scoped query can prove it belongs to a different scope.
            continue
        target = str(requested).strip().lower()
        if target not in allowed:
            return False
    return True


def _row_to_exclusion(row: sqlite3.Row | dict) -> dict:
    item = dict(row)
    try:
        item["scope"] = json.loads(item.pop("scope_json", None) or "{}")
    except (TypeError, ValueError):
        item["scope"] = {}
    try:
        item["trigger_event_ids"] = json.loads(item.pop("trigger_event_ids", None) or "[]")
    except (TypeError, ValueError):
        item["trigger_event_ids"] = []
    return item


def list_offline_exclusions(
    *,
    status: str | None = "active",
    card_id: str | None = None,
    card_sha256: str | None = None,
    limit: int = 100,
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
            params.append(card_id)
        if card_sha256:
            clauses.append("card_sha256 = ?")
            params.append(card_sha256)
        where = ("WHERE " + " AND ".join(clauses)) if clauses else ""
        try:
            rows = con.execute(
                f"SELECT * FROM offline_exclusions {where} ORDER BY created_at DESC, exclusion_id DESC LIMIT ?",
                [*params, max(1, int(limit))],
            ).fetchall()
        except sqlite3.OperationalError:
            return []
        return [_row_to_exclusion(row) for row in rows]
    finally:
        con.close()


def _load_active_exclusions(knowledge_home: Path | str | None) -> list[dict]:
    con = open_online_db_readonly(knowledge_home)
    if con is None:
        return []
    try:
        try:
            rows = con.execute(
                "SELECT * FROM offline_exclusions WHERE status = 'active' ORDER BY created_at DESC, exclusion_id DESC"
            ).fetchall()
        except sqlite3.OperationalError:
            return []
        return [_row_to_exclusion(row) for row in rows]
    finally:
        con.close()


def _filter_offline_exclusions(
    hits: list[dict],
    exclusions: list[dict],
    query_scope: dict,
    warnings: list[str],
    excluded_out: list[dict],
) -> list[dict]:
    if not exclusions or not hits:
        return hits
    kept: list[dict] = []
    for hit in hits:
        card_id = hit.get("id") or hit.get("card_id")
        card_sha = hit.get("card_sha256") or hit.get("sha256")
        matched = [
            ex
            for ex in exclusions
            if card_id
            and card_sha
            and ex.get("card_id") == card_id
            and ex.get("card_sha256") == card_sha
            and _exclusion_applies(ex, query_scope)
        ]
        if not matched:
            kept.append(hit)
            continue
        for ex in matched:
            metadata = {
                "card_id": card_id,
                "card_sha256": card_sha,
                "exclusion_id": ex.get("exclusion_id"),
                "scope": ex.get("scope") or {},
                "rationale": ex.get("rationale"),
                "audit_id": ex.get("audit_id"),
                "status": "excluded",
            }
            if metadata not in excluded_out:
                excluded_out.append(metadata)
            warning = f"offline_excluded:{card_id}:{str(card_sha)[:12]}:{ex.get('exclusion_id')}"
            if warning not in warnings:
                warnings.append(warning)
    return kept


def _search_layers_once(
    knowledge_root: Path | str | None,
    query: str | None,
    *,
    domain: str | None,
    technology: str | None,
    profile: str | None,
    platform: str | None,
    sdk: str | None,
    framework: str | None,
    branch: str | None,
    knowledge_key: str | None,
    allow_approximate: bool,
    include_offline: bool,
    include_online: bool,
    limit: int,
    knowledge_home: Path | str | None,
    warnings: list[str],
) -> tuple[list[dict], list[dict]]:
    offline_hits: list[dict] = []
    online_hits: list[dict] = []
    if include_offline:
        try:
            root, _ = resolve_knowledge_root(str(knowledge_root) if knowledge_root else None)
            _, _, repo = open_valid_index(root)
            raw_filters = {
                k: v
                for k, v in {
                    "query": query,
                    "domain": domain,
                    "technology": technology,
                    "profile": profile,
                    "platform": platform,
                    "sdk": sdk,
                    "framework": framework,
                    "branch": branch,
                    "status": "stable",
                }.items()
                if v
            }
            if raw_filters and (len(raw_filters) > 1 or query):
                norm = normalize_filters(raw_filters, repo, allow_empty=True)
                result = cmd_search(root, norm, limit=limit)
                for hit in result.get("hits", []):
                    item = dict(hit)
                    item["layer"] = "offline"
                    item["trust"] = "reference_only"
                    offline_hits.append(item)
        except KnowledgeError as exc:
            warning = f"offline_unavailable:{exc.code}:{exc.message}"
            if warning not in warnings:
                warnings.append(warning)
        except OSError as exc:
            warning = f"offline_unavailable:{exc}"
            if warning not in warnings:
                warnings.append(warning)

    if include_online:
        if not online_db_path(knowledge_home).is_file():
            warning = "online_unavailable:database_missing"
            if warning not in warnings:
                warnings.append(warning)
        try:
            online_hits = search_online(
                query=query,
                domain=domain,
                technology=technology,
                platform=platform,
                sdk=sdk,
                framework=framework,
                branch=branch,
                knowledge_key=knowledge_key,
                status="active",
                allow_approximate=allow_approximate,
                limit=limit,
                knowledge_home=knowledge_home,
            )
        except (OSError, sqlite3.Error) as exc:
            warning = f"online_unavailable:{exc}"
            if warning not in warnings:
                warnings.append(warning)
    return offline_hits, online_hits


def unified_search(
    knowledge_root: Path | str | None = None,
    query: str | None = None,
    *,
    domain: str | None = None,
    technology: str | None = None,
    profile: str | None = None,
    platform: str | None = None,
    sdk: str | None = None,
    framework: str | None = None,
    branch: str | None = None,
    knowledge_key: str | None = None,
    allow_approximate: bool = False,
    include_offline: bool = True,
    include_online: bool = True,
    limit: int = 8,
    max_total_chars: int | None = DEFAULT_MAX_TOTAL_CHARS,
    knowledge_home: Path | str | None = None,
) -> dict:
    """Unified read-only retrieval across Offline (stable) and Online Knowledge."""
    warnings: list[str] = []
    offline_hits, online_hits = _search_layers_once(
        knowledge_root,
        query,
        domain=domain,
        technology=technology,
        profile=profile,
        platform=platform,
        sdk=sdk,
        framework=framework,
        branch=branch,
        knowledge_key=knowledge_key,
        allow_approximate=allow_approximate,
        include_offline=include_offline,
        include_online=include_online,
        limit=limit,
        knowledge_home=knowledge_home,
        warnings=warnings,
    )
    fallback_queries: list[str] = []
    if query and query.strip() and not offline_hits and not online_hits:
        seen_ids: set[tuple[str, str]] = set()
        for term in _fallback_terms(query):
            term_offline, term_online = _search_layers_once(
                knowledge_root,
                term,
                domain=domain,
                technology=technology,
                profile=profile,
                platform=platform,
                sdk=sdk,
                framework=framework,
                branch=branch,
                knowledge_key=knowledge_key,
                allow_approximate=allow_approximate,
                include_offline=include_offline,
                include_online=include_online,
                limit=limit,
                knowledge_home=knowledge_home,
                warnings=warnings,
            )
            added = False
            for source, target in (
                (term_offline, offline_hits),
                (term_online, online_hits),
            ):
                for item in source:
                    key = (str(item.get("layer")), str(item.get("id") or item.get("entry_id")))
                    if key in seen_ids:
                        continue
                    seen_ids.add(key)
                    enriched = dict(item)
                    enriched["fallback_query"] = term
                    target.append(enriched)
                    added = True
            if added:
                fallback_queries.append(term)
            if len(offline_hits) + len(online_hits) >= max(1, int(limit)):
                break

    exclusions = _load_active_exclusions(knowledge_home) if include_offline else []
    excluded_offline: list[dict] = []
    if exclusions:
        query_scope = {
            "platform": platform,
            "sdk": sdk,
            "framework": framework,
            "branch": branch,
        }
        offline_hits = _filter_offline_exclusions(
            offline_hits, exclusions, query_scope, warnings, excluded_offline
        )
    offline_hits, online_hits, budget = _apply_result_budget(
        offline_hits,
        online_hits,
        limit=limit,
        max_total_chars=max_total_chars,
    )
    return {
        "schema_version": UNIFIED_SCHEMA,
        "offline": offline_hits,
        "online": online_hits,
        "counts": {"offline": len(offline_hits), "online": len(online_hits)},
        "budget": budget,
        "fallback_queries": fallback_queries,
        "warnings": warnings,
        "excluded_offline": excluded_offline,
    }
