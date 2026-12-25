"""Online Knowledge storage (SQLite WAL) and unified Offline+Online search."""

from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
from pathlib import Path

from .loader import REPO_ROOT, KnowledgeError, canonical_json, load_governance, resolve_knowledge_root
from .query import DRAFT_HINT_LIMIT, QueryBatch
from .scope import SCOPE_FIELDS, canonical_scope_value, query_scope_match, scope_applies
from .textmatch import QueryPlan, score_fields
from .trace import utcnow
from .vendors import (
    ALL_VENDORS_SENTINEL,
    HARDWARE_BINDINGS,
    all_allowed_vendor_filters,
    load_vendor_registry,
    resolve_effective_vendor,
    vendor_for_platform,
    vendor_matches,
)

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
    instance_json   TEXT NOT NULL DEFAULT '{}',
    artifact_digest TEXT,
    supersedes_event_id TEXT,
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
    rolled_back_audit_id TEXT,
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
_SCHEMA_VERSION = 4
_COLUMN_MIGRATIONS = (
    ("event_queue", "result_json", "TEXT"),
    ("event_queue", "lease_token", "TEXT"),
    ("event_queue", "max_attempts", "INTEGER NOT NULL DEFAULT 3"),
    ("event_queue", "instance_json", "TEXT NOT NULL DEFAULT '{}'"),
    ("event_queue", "artifact_digest", "TEXT"),
    ("event_queue", "supersedes_event_id", "TEXT"),
    ("online_entries", "revision", "INTEGER NOT NULL DEFAULT 1"),
    ("online_entries", "strategy", "TEXT"),
    ("online_entries", "review_status", "TEXT NOT NULL DEFAULT 'verified'"),
    ("online_entries", "conditions_json", "TEXT NOT NULL DEFAULT '{}'"),
    ("online_entries", "counterexamples_json", "TEXT NOT NULL DEFAULT '[]'"),
    ("curation_audit", "before_revision", "INTEGER"),
    ("curation_audit", "after_revision", "INTEGER"),
    ("curation_audit", "rolled_back_audit_id", "TEXT"),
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
    if not (
        isinstance(events, list)
        and any(isinstance(item, str) and item.strip() for item in events)
        and isinstance(evidence, list)
    ):
        return False

    def solid(item) -> bool:
        if not isinstance(item, dict):
            return False
        sha = item.get("sha256") or item.get("artifact_sha256")
        if isinstance(sha, str) and re.fullmatch(r"[0-9a-fA-F]{64}", sha):
            return True
        rel = item.get("rel_path")
        return isinstance(rel, str) and bool(rel.strip()) and not rel.startswith("/")

    return any(solid(item) for item in evidence)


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
    if con.execute("PRAGMA user_version").fetchone()[0] == _SCHEMA_VERSION:
        return
    con.execute("BEGIN IMMEDIATE")
    try:
        if con.execute("PRAGMA user_version").fetchone()[0] == _SCHEMA_VERSION:
            con.rollback()
            return
        for stmt in _SCHEMA_SQL.split(";"):
            stmt = stmt.strip()
            if stmt:
                con.execute(stmt)
        tables = (
            "event_queue",
            "online_entries",
            "curation_audit",
            "curation_proposals",
            "offline_exclusions",
        )
        existing_cols = {
            table: {row[1] for row in con.execute(f"PRAGMA table_info({table})")}
            for table in tables
        }
        legacy_online = not set(_LEGACY_REVIEW_COLUMNS).issubset(existing_cols["online_entries"])
        for table, column, ddl in _COLUMN_MIGRATIONS:
            if column not in existing_cols[table]:
                con.execute(f"ALTER TABLE {table} ADD COLUMN {column} {ddl}")
                existing_cols[table].add(column)
        if legacy_online:
            _mark_legacy_entries(con)
        con.execute(f"PRAGMA user_version = {_SCHEMA_VERSION}")
        con.commit()
    except Exception:
        con.rollback()
        raise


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
                canon = canonical_scope_value(field, val)
                if canon:
                    scope_sig[field] = canon
    for field, val in (
        ("platform", platform),
        ("sdk", sdk),
        ("framework", framework),
        ("branch", branch),
    ):
        if val not in (None, ""):
            canon = canonical_scope_value(field, val)
            if canon:
                scope_sig[field] = canon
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


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _family_rows(con: sqlite3.Connection, eid: str) -> list[sqlite3.Row]:
    rows = con.execute(
        "SELECT * FROM online_entries WHERE entry_id = ? OR entry_id LIKE ? ESCAPE '\\' "
        "ORDER BY updated_at DESC, entry_id DESC",
        (eid, f"{_escape_like(eid)}-v%"),
    ).fetchall()
    return [
        row for row in rows
        if row["entry_id"] == eid or re.fullmatch(rf"{re.escape(eid)}-v\d+", row["entry_id"])
    ]


def _events_of(row) -> set[str]:
    try:
        raw = json.loads(row["source_event_ids"] or "[]") if hasattr(row, "__getitem__") else []
    except (TypeError, ValueError, IndexError):
        return set()
    if not isinstance(raw, list):
        return set()
    return {str(item).strip() for item in raw if str(item).strip()}


def _json_equal(left, right) -> bool:
    return canonical_json(left) == canonical_json(right)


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
    normalized_key = str(knowledge_key or "").strip().lower()
    platform_c = canonical_scope_value("platform", platform) or None if platform not in (None, "") else None
    sdk_c = canonical_scope_value("sdk", sdk) or None if sdk not in (None, "") else None
    framework_c = canonical_scope_value("framework", framework) or None if framework not in (None, "") else None
    branch_c = canonical_scope_value("branch", branch) or None if branch not in (None, "") else None
    eid = entry_id or make_entry_id(
        normalized_key,
        kind,
        strategy=strategy,
        direction=direction,
        platform=platform_c,
        sdk=sdk_c,
        framework=framework_c,
        branch=branch_c,
    )
    now = utcnow()
    own = connection is None
    con = connection or connect_online_db(knowledge_home)
    try:
        if own:
            con.execute("BEGIN IMMEDIATE")
        family = _family_rows(con, eid)
        base_row = next((row for row in family if row["entry_id"] == eid), None)
        incoming_events = {
            str(item).strip() for item in (source_event_ids or []) if str(item).strip()
        }
        archived_rows = [row for row in family if row["status"] in ("rejected", "withdrawn")]
        archived_events: set[str] = set()
        for row in archived_rows:
            archived_events.update(_events_of(row))

        stripped_events: set[str] = set()
        effective_events = set(incoming_events)
        if archived_rows:
            overlap = incoming_events & archived_events
            if overlap:
                stripped_events = set(overlap)
                effective_events = incoming_events - archived_events
                if not effective_events:
                    blocked_row = next(
                        (row for row in archived_rows if overlap & _events_of(row)),
                        archived_rows[0],
                    )
                    blocked = _row_to_entry(blocked_row)
                    blocked["resurrect_blocked"] = True
                    blocked["blocked_source_event_ids"] = sorted(incoming_events)
                    return blocked
            elif not incoming_events and base_row is not None and base_row["status"] in (
                "rejected",
                "withdrawn",
            ):
                blocked = _row_to_entry(base_row)
                blocked["resurrect_blocked"] = True
                blocked["blocked_source_event_ids"] = []
                return blocked

        active_versions = [
            row for row in family
            if row["entry_id"] != eid
            and row["entry_id"].startswith(eid + "-v")
            and row["status"] == "active"
        ]
        active_versions.sort(key=lambda row: (str(row["updated_at"] or ""), row["entry_id"]), reverse=True)
        target_row = None
        new_entry_id = eid
        if base_row is not None:
            if base_row["status"] == "active":
                target_row = base_row
            elif active_versions:
                target_row = active_versions[0]
                new_entry_id = target_row["entry_id"]
            else:
                used_ids = {row["entry_id"] for row in family}
                ver = 2
                while f"{eid}-v{ver}" in used_ids:
                    ver += 1
                new_entry_id = f"{eid}-v{ver}"
        elif active_versions:
            target_row = active_versions[0]
            new_entry_id = target_row["entry_id"]

        if target_row is not None:
            existing_evidence = json.loads(target_row["evidence_json"] or "[]")
            seen_ev = {canonical_json(x) for x in existing_evidence}
            merged_evidence = list(existing_evidence)
            for ev in evidence_refs or []:
                key = canonical_json(ev)
                if key not in seen_ev:
                    merged_evidence.append(ev)
                    seen_ev.add(key)
            existing_conditions = json.loads(target_row["conditions_json"] or "{}")
            existing_counter = json.loads(target_row["counterexamples_json"] or "[]")
            existing_metrics = json.loads(target_row["metrics_json"] or "{}")
            merged_metrics = metrics if metrics is not None else existing_metrics
            merged_conditions = existing_conditions if conditions is None else {
                **existing_conditions,
                **conditions,
            }
            prior_cmp = target_row["comparison_id"] or ""
            prior_base = existing_metrics.get("baseline") if isinstance(existing_metrics, dict) else None
            new_base = merged_metrics.get("baseline") if isinstance(merged_metrics, dict) else None
            if (
                metrics is not None
                and (
                    (prior_cmp and comparison_id and prior_cmp != comparison_id)
                    or (prior_base is not None and new_base is not None and not _json_equal(prior_base, new_base))
                )
            ):
                prior_obs = list(existing_conditions.get("observations") or [])
                prev_record = {
                    "comparison_id": prior_cmp,
                    "baseline": prior_base,
                    "speedup": (existing_metrics.get("verification") or {}).get("speedup")
                    if isinstance(existing_metrics.get("verification"), dict)
                    else None,
                    "source_event_ids": sorted(_events_of(target_row)),
                }
                new_record = {
                    "comparison_id": comparison_id,
                    "baseline": new_base,
                    "speedup": (merged_metrics.get("verification") or {}).get("speedup")
                    if isinstance(merged_metrics.get("verification"), dict)
                    else None,
                    "source_event_ids": sorted(effective_events),
                }
                seen_obs = {canonical_json(o) for o in prior_obs}
                for obs in (prev_record, new_record):
                    obs_key = canonical_json(obs)
                    if obs_key not in seen_obs:
                        prior_obs.append(obs)
                        seen_obs.add(obs_key)
                merged_conditions = dict(merged_conditions)
                merged_conditions["observations"] = prior_obs[-10:]
            if counterexamples is None:
                merged_counter = list(existing_counter)
            else:
                seen_ce = {canonical_json(x) for x in existing_counter}
                merged_counter = list(existing_counter)
                for ce in counterexamples:
                    ce_key = canonical_json(ce)
                    if ce_key not in seen_ce:
                        merged_counter.append(ce)
                        seen_ce.add(ce_key)
            existing_strategy = target_row["strategy"]
            strategy_value = strategy if strategy is not None else (
                direction if direction is not None else existing_strategy
            )
            merged_events = sorted((_events_of(target_row) | effective_events) - archived_events)
            prospective_scope = {
                "platform": platform_c if platform is not None else target_row["platform"],
                "sdk": sdk_c if sdk is not None else target_row["sdk"],
                "framework": framework_c if framework is not None else target_row["framework"],
                "branch": branch_c if branch is not None else target_row["branch"],
            }
            title_v = str(title).strip()
            fact_v = str(observed_fact).strip()
            hypothesis_v = str(hypothesis or target_row["hypothesis"] or "").strip()
            existing_events_sorted = sorted(_events_of(target_row))
            unchanged = (
                target_row["status"] == "active"
                and target_row["review_status"] == "verified"
                and target_row["invalidated_reason"] is None
                and target_row["knowledge_key"] == normalized_key
                and target_row["comparison_id"] == comparison_id
                and target_row["title"] == title_v
                and target_row["observed_fact"] == fact_v
                and target_row["hypothesis"] == hypothesis_v
                and _json_equal(existing_metrics, merged_metrics)
                and _json_equal(existing_conditions, merged_conditions)
                and _json_equal(existing_counter, merged_counter)
                and _json_equal(json.loads(target_row["evidence_json"] or "[]"), merged_evidence)
                and existing_events_sorted == merged_events
                and target_row["platform"] == prospective_scope["platform"]
                and target_row["sdk"] == prospective_scope["sdk"]
                and target_row["framework"] == prospective_scope["framework"]
                and target_row["branch"] == prospective_scope["branch"]
                and target_row["strategy"] == strategy_value
            )
            if unchanged:
                if own:
                    con.commit()
                row = con.execute(
                    "SELECT * FROM online_entries WHERE entry_id = ?", (new_entry_id,)
                ).fetchone()
                return _row_to_entry(row)
            con.execute(
                """
                UPDATE online_entries
                SET knowledge_key = ?, comparison_id = ?, title = ?, observed_fact = ?, hypothesis = ?,
                    metrics_json = ?, evidence_json = ?, source_event_ids = ?,
                    platform = ?, sdk = ?, framework = ?, branch = ?,
                    strategy = ?, conditions_json = ?, counterexamples_json = ?,
                    status = 'active', review_status = 'verified', invalidated_reason = NULL,
                    revision = COALESCE(revision, 1) + 1, updated_at = ?
                WHERE entry_id = ?
                """,
                (
                    normalized_key,
                    comparison_id,
                    title_v,
                    fact_v,
                    hypothesis_v,
                    json.dumps(merged_metrics, ensure_ascii=False, sort_keys=True),
                    json.dumps(merged_evidence, ensure_ascii=False, sort_keys=True),
                    json.dumps(merged_events, ensure_ascii=False),
                    prospective_scope["platform"],
                    prospective_scope["sdk"],
                    prospective_scope["framework"],
                    prospective_scope["branch"],
                    strategy_value,
                    json.dumps(merged_conditions, ensure_ascii=False, sort_keys=True),
                    json.dumps(list(merged_counter), ensure_ascii=False, sort_keys=True),
                    now,
                    new_entry_id,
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
                    new_entry_id,
                    normalized_key,
                    comparison_id,
                    domain or "inference",
                    technology or "unknown",
                    kind,
                    platform_c,
                    sdk_c,
                    framework_c,
                    branch_c,
                    strategy if strategy is not None else direction,
                    str(title).strip(),
                    str(observed_fact).strip(),
                    str(hypothesis or "").strip(),
                    json.dumps(metrics or {}, ensure_ascii=False, sort_keys=True),
                    json.dumps(conditions or {}, ensure_ascii=False, sort_keys=True),
                    json.dumps(list(counterexamples or []), ensure_ascii=False, sort_keys=True),
                    json.dumps(evidence_refs or [], ensure_ascii=False, sort_keys=True),
                    json.dumps(sorted(effective_events), ensure_ascii=False),
                    now,
                    now,
                    now,
                ),
            )
        if own:
            con.commit()
        row = con.execute("SELECT * FROM online_entries WHERE entry_id = ?", (new_entry_id,)).fetchone()
        result = _row_to_entry(row)
        if stripped_events:
            result["stripped_source_event_ids"] = sorted(stripped_events)
        return result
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
        params.append(domain.strip().lower())
    if knowledge_key:
        clauses.append("LOWER(COALESCE(knowledge_key, '')) = ?")
        params.append(str(knowledge_key).strip().lower())
    if technology:
        placeholders = ", ".join("?" for _ in ("", "unknown", "all"))
        clauses.append(
            "(LOWER(COALESCE(technology, '')) = ? OR LOWER(COALESCE(technology, '')) IN "
            f"({placeholders}))"
        )
        params.append(technology.strip().lower())
        params.extend(("", "unknown", "all"))
    query_scope = {
        "platform": platform,
        "sdk": sdk,
        "framework": framework,
        "branch": branch,
    }
    has_scope_filter = any(value not in (None, "") for value in query_scope.values())
    where = ("WHERE " + " AND ".join(f"({c})" for c in clauses)) if clauses else ""
    sql = f"SELECT * FROM online_entries {where} ORDER BY updated_at DESC, entry_id DESC"
    sql_params = list(params)
    if limit is not None and not has_scope_filter:
        sql += " LIMIT ?"
        sql_params.append(max(1, int(limit)))
    try:
        rows = con.execute(sql, sql_params).fetchall()
    except sqlite3.OperationalError:
        return []
    if has_scope_filter:
        filtered = []
        for row in rows:
            item = dict(row)
            source_scope = {field: item.get(field) for field in SCOPE_FIELDS}
            matched, _, _, _, _ = query_scope_match(
                source_scope,
                query_scope,
                contribution_kind=item.get("contribution_kind"),
                allow_approximate=allow_approximate,
            )
            if matched:
                filtered.append(row)
        rows = filtered
        if limit is not None:
            rows = rows[: max(1, int(limit))]
    return rows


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


_DEFAULT_ONLINE_GOV: dict | None = None


def _default_online_gov() -> dict:
    global _DEFAULT_ONLINE_GOV
    if _DEFAULT_ONLINE_GOV is None:
        try:
            _DEFAULT_ONLINE_GOV = load_governance(REPO_ROOT)
        except Exception:
            _DEFAULT_ONLINE_GOV = {}
    return _DEFAULT_ONLINE_GOV


def _online_vendor_matches(item: dict, filters: dict, gov: dict) -> bool:
    """Apply vendor isolation to an Online entry using its platform inference."""
    hardware_binding = filters.get("hardware_binding")
    vendor_only = bool(filters.get("vendor_only"))
    effective_binding = hardware_binding or ("vendor_specific" if vendor_only else None)
    requested_vendor = resolve_effective_vendor(
        vendor=filters.get("vendor"),
        platform=filters.get("platform"),
        domain=filters.get("domain"),
        technology=filters.get("technology"),
        hardware_binding=effective_binding,
        gov=gov,
        default_to_primary=True,
    )
    if not requested_vendor and not effective_binding and not vendor_only:
        return True
    shared_vendor = load_vendor_registry(gov)["shared_vendor"]
    entry_platform = item.get("platform")
    owner = vendor_for_platform(entry_platform, gov) if entry_platform else None
    entry_vendor = owner or shared_vendor
    entry_binding = "vendor_specific" if owner else "hardware_agnostic"
    return vendor_matches(
        entry_vendor,
        entry_binding,
        requested_vendor=requested_vendor,
        hardware_binding_filter=effective_binding,
        include_shared=not vendor_only,
        shared_vendor=shared_vendor,
    )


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
    vendor: str | None = None,
    hardware_binding: str | None = None,
    vendor_only: bool = False,
    gov: dict | None = None,
) -> list[dict]:
    """Search active Online Knowledge entries using scope/kind filtering + textmatch scoring."""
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
            platform=None,
            sdk=None,
            framework=None,
            branch=None,
            allow_approximate=allow_approximate,
            limit=None,
        )
        candidates = [_row_to_entry(r) for r in rows]
    finally:
        con.close()

    query_scope = {
        "platform": platform,
        "sdk": sdk,
        "framework": framework,
        "branch": branch,
    }
    plan = QueryPlan(query, texts=None) if (query and query.strip()) else None
    resolved_gov = gov if gov is not None else _default_online_gov()
    vendor_filters = {
        "vendor": str(vendor).strip().lower() if vendor else None,
        "platform": platform,
        "domain": domain,
        "technology": technology,
        "hardware_binding": str(hardware_binding).strip().lower() if hardware_binding else None,
        "vendor_only": bool(vendor_only),
    }
    scored: list[tuple[float, str, str, dict]] = []
    for item in candidates:
        if not _online_vendor_matches(item, vendor_filters, resolved_gov):
            continue
        matched, scope_match, difference, missing, exact_hits = query_scope_match(
            {field: item.get(field) for field in SCOPE_FIELDS},
            query_scope,
            contribution_kind=item.get("contribution_kind"),
            allow_approximate=allow_approximate,
        )
        if not matched:
            continue
        scope_checks = sum(1 for value in query_scope.values() if value not in (None, ""))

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


_MAX_ONLINE_FIELD_CHARS = 1200


def _compact_nested_value(value, max_chars: int = _MAX_ONLINE_FIELD_CHARS):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True)
    if len(raw) <= max_chars:
        return value
    if isinstance(value, dict):
        compact: dict = {}
        for key, item in value.items():
            if isinstance(item, (str, int, float, bool)) or item is None:
                compact[key] = item if not isinstance(item, str) or len(item) <= 240 else item[:237] + "..."
            elif isinstance(item, dict):
                sub = {
                    sk: sv
                    for sk, sv in item.items()
                    if (isinstance(sv, (str, int, float, bool)) or sv is None)
                    and (not isinstance(sv, str) or len(sv) <= 160)
                }
                if sub:
                    compact[key] = sub
        compact["_truncated"] = True
        if len(json.dumps(compact, ensure_ascii=False, sort_keys=True)) <= max_chars:
            return compact
        return {"_truncated": True, "_original_chars": len(raw)}
    if isinstance(value, list):
        return {"_truncated": True, "_count": len(value), "_original_chars": len(raw)}
    if isinstance(value, str):
        return value[: max(0, max_chars - 3)] + "..."
    return value


def _compact_online_hit(item: dict) -> dict:
    """Keep unified retrieval online hits compact so large raw metrics never drop hits from budget."""
    compacted = dict(item)
    for field in ("metrics", "conditions"):
        if field in compacted and compacted[field] is not None:
            compacted[field] = _compact_nested_value(compacted[field], _MAX_ONLINE_FIELD_CHARS)
    for field in ("observed_fact", "hypothesis"):
        if isinstance(compacted.get(field), str) and len(compacted[field]) > _MAX_ONLINE_FIELD_CHARS:
            compacted[field] = compacted[field][: _MAX_ONLINE_FIELD_CHARS - 3] + "..."
    return compacted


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
    merged: list[tuple[str, dict]] = []
    off_i = on_i = 0
    while off_i < len(offline_hits) or on_i < len(online_hits):
        if off_i < len(offline_hits):
            merged.append(("offline", offline_hits[off_i]))
            off_i += 1
        if on_i < len(online_hits):
            merged.append(("online", online_hits[on_i]))
            on_i += 1
    for layer, candidate in merged:
        if len(selected_offline) + len(selected_online) >= item_limit:
            truncated = True
            break
        cost = _item_char_cost(candidate)
        if char_limit is not None and used_chars + cost > char_limit:
            truncated = True
            continue
        if layer == "offline":
            selected_offline.append(candidate)
        else:
            selected_online.append(candidate)
        used_chars += cost
    return selected_offline, selected_online, {
        "limit": item_limit,
        "max_total_chars": char_limit,
        "used_chars": used_chars,
        "truncated": truncated,
    }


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
            cid = str(card_id).strip()
            if cid.startswith("knowledge/"):
                cid = cid[len("knowledge/") :]
            if cid.endswith(".md"):
                cid = cid[:-3]
            clauses.append("card_id = ?")
            params.append(cid.strip("/"))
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
            and scope_applies(ex.get("scope") or {}, query_scope)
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


def _enrich_offline_hit(hit: dict, offline_batch: QueryBatch) -> dict:
    """Attach description, merged claim scope, and concise section snippet for downstream consumers."""
    item = dict(hit)
    item["layer"] = "offline"
    item["trust"] = "reference_only"
    cid = item.get("id")
    row = offline_batch._rows_by_id.get(cid) if cid else None
    bundle = offline_batch._bundles.get(cid) if cid else None
    if not bundle:
        return item
    fm = bundle.get("fm") if isinstance(bundle.get("fm"), dict) else {}
    desc = str(fm.get("description") or "").strip()
    if desc:
        item["description"] = desc
    matched_ids = set(item.get("matched_claims") or [])
    claim_rows = bundle.get("claims") or []
    selected = [cl for cl in claim_rows if not matched_ids or cl["claim_id"] in matched_ids] or claim_rows
    scope_acc: dict[str, list[str]] = {}
    sections: list[str] = []
    for cl in selected:
        sec = str(cl["section"] or "").strip()
        if sec and sec not in sections:
            sections.append(sec)
        try:
            sc = json.loads(cl["scope_json"] or "{}")
        except (TypeError, ValueError):
            sc = {}
        if isinstance(sc, dict):
            for dim, aliases in (
                ("platform", ("platforms", "platform")),
                ("sdk", ("sdk",)),
                ("framework", ("framework",)),
                ("branch", ("branch",)),
            ):
                for key in aliases:
                    raw_val = sc.get(key)
                    if raw_val in (None, "", "unknown"):
                        continue
                    vals = raw_val if isinstance(raw_val, list) else [raw_val]
                    for v in vals:
                        sv = str(v).strip()
                        if sv and sv.lower() != "unknown" and sv not in scope_acc.setdefault(dim, []):
                            scope_acc[dim].append(sv)
    if scope_acc:
        item["scope"] = {k: (v[0] if len(v) == 1 else v) for k, v in scope_acc.items()}
    body = str(row["body"] if row else "").strip()
    snippet = ""
    if body:
        for sec in sections:
            match = re.search(rf"(?m)^#+\s*{re.escape(sec)}\s*$", body)
            if match:
                tail = body[match.end() :].strip()
                nxt = re.search(r"(?m)^#+\s+", tail)
                chunk = tail[: nxt.start()].strip() if nxt else tail
                snippet = re.sub(r"\s+", " ", chunk)[:280]
                break
        if not snippet:
            plain = re.sub(r"(?m)^#+\s+.*$", "", body)
            snippet = re.sub(r"\s+", " ", plain).strip()[:280]
    if snippet:
        item["snippet"] = snippet
    if "verification_level" in hit:
        item["verification_level"] = hit["verification_level"]
        item["unverified"] = bool(hit.get("unverified"))
    return item


def _merge_draft_hints(target: list[dict], hints) -> None:
    """Append deduplicated draft hints, preserving order and the shared cap."""
    seen = {str(h.get("id")) for h in target if isinstance(h, dict) and h.get("id")}
    for hint in hints or []:
        if not isinstance(hint, dict) or not hint.get("id"):
            continue
        if len(target) >= DRAFT_HINT_LIMIT:
            break
        hid = str(hint["id"])
        if hid in seen:
            continue
        seen.add(hid)
        target.append(dict(hint))


def _search_layers_once(
    offline_batch: QueryBatch | None,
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
    offline_limit: int | None,
    knowledge_home: Path | str | None,
    warnings: list[str],
    tags: list[str] | None = None,
    draft_hints: list[dict] | None = None,
    vendor: str | None = None,
    hardware_binding: str | None = None,
    vendor_only: bool = False,
    gov: dict | None = None,
) -> tuple[list[dict], list[dict], bool, bool]:
    offline_hits: list[dict] = []
    online_hits: list[dict] = []
    offline_available = False
    online_available = False
    if include_offline and offline_batch is not None:
        try:
            raw_filters = {
                k: v
                for k, v in {
                    "query": query,
                    "domain": domain.lower() if domain else None,
                    "technology": technology.lower() if technology else None,
                    "profile": profile.lower() if profile else None,
                    "platform": platform.lower() if platform else None,
                    "sdk": sdk.lower() if sdk else None,
                    "framework": framework.lower() if framework else None,
                    "branch": branch,
                    "tags": list(tags) if tags else None,
                    "status": "stable",
                    "vendor": vendor,
                    "hardware_binding": hardware_binding,
                    "vendor_only": True if vendor_only else None,
                }.items()
                if v
            }
            if raw_filters and (len(raw_filters) > 1 or query):
                fetch_limit = offline_limit if offline_limit is not None else limit
                result = offline_batch.search(raw_filters, limit=fetch_limit, allow_empty=True)
                offline_available = True
                if draft_hints is not None:
                    _merge_draft_hints(draft_hints, result.get("draft_hints"))
                for hit in result.get("hits", []):
                    offline_hits.append(_enrich_offline_hit(hit, offline_batch))
        except KnowledgeError as exc:
            warning = f"offline_unavailable:{exc.code}:{exc.message}"
            if warning not in warnings:
                warnings.append(warning)
        except (OSError, sqlite3.Error) as exc:
            warning = f"offline_unavailable:{exc}"
            if warning not in warnings:
                warnings.append(warning)

    if include_online:
        if not online_db_path(knowledge_home).is_file():
            warning = "online_unavailable:database_missing"
            if warning not in warnings:
                warnings.append(warning)
        else:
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
                    vendor=vendor,
                    hardware_binding=hardware_binding,
                    vendor_only=vendor_only,
                    gov=gov,
                )
                online_available = True
            except (OSError, sqlite3.Error) as exc:
                warning = f"online_unavailable:{exc}"
                if warning not in warnings:
                    warnings.append(warning)
    return offline_hits, online_hits, offline_available, online_available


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
    apply_exclusions: bool | None = None,
    tags: list[str] | None = None,
    vendor: str | None = None,
    hardware_binding: str | None = None,
    vendor_only: bool = False,
) -> dict:
    """Unified read-only retrieval across Offline (stable) and Online Knowledge."""
    warnings: list[str] = []
    vendor = str(vendor).strip().lower() if vendor is not None else None
    hardware_binding = (
        str(hardware_binding).strip().lower() if hardware_binding is not None else None
    )
    vendor_only = bool(vendor_only)
    if hardware_binding is not None and hardware_binding not in HARDWARE_BINDINGS:
        raise KnowledgeError(
            "arg.unknown_hardware_binding",
            f"unknown hardware_binding: {hardware_binding}",
            hint=f"可用：{', '.join(HARDWARE_BINDINGS)}",
            exit_code=2,
        )
    resolved_gov: dict | None = None
    try:
        candidate_root, _ = resolve_knowledge_root(str(knowledge_root) if knowledge_root else None)
        resolved_gov = load_governance(candidate_root)
    except Exception:
        resolved_gov = _default_online_gov()
    if vendor is not None and vendor not in all_allowed_vendor_filters(resolved_gov):
        raise KnowledgeError(
            "arg.unknown_vendor",
            f"unknown vendor: {vendor}",
            hint=f"已登记厂商：{', '.join(sorted(all_allowed_vendor_filters(resolved_gov)))}",
            exit_code=2,
        )
    query_scope = {
        "platform": platform,
        "sdk": sdk,
        "framework": framework,
        "branch": branch,
    }
    apply_ex = include_online if apply_exclusions is None else bool(apply_exclusions)
    exclusions: list[dict] = []
    if include_offline and apply_ex:
        try:
            exclusions = list_offline_exclusions(status="active", limit=1000, knowledge_home=knowledge_home)
        except sqlite3.Error as exc:
            warning = f"online_exclusions_unavailable:{exc}"
            if warning not in warnings:
                warnings.append(warning)
    excluded_offline: list[dict] = []
    offline_fetch_limit = max(0, int(limit)) + len(exclusions) if exclusions else limit

    offline_batch: QueryBatch | None = None
    if include_offline:
        try:
            root, _ = resolve_knowledge_root(str(knowledge_root) if knowledge_root else None)
            # Exclusions are applied and reported by unified_search itself.
            offline_batch = QueryBatch(root, apply_exclusions=False)
        except KnowledgeError as exc:
            warning = f"offline_unavailable:{exc.code}:{exc.message}"
            if warning not in warnings:
                warnings.append(warning)
        except (OSError, sqlite3.Error) as exc:
            warning = f"offline_unavailable:{exc}"
            if warning not in warnings:
                warnings.append(warning)

    draft_hints: list[dict] = []
    try:
        offline_hits, online_hits, off_avail, on_avail = _search_layers_once(
            offline_batch,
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
            offline_limit=offline_fetch_limit,
            knowledge_home=knowledge_home,
            warnings=warnings,
            tags=tags,
            draft_hints=draft_hints,
            vendor=vendor,
            hardware_binding=hardware_binding,
            vendor_only=vendor_only,
            gov=resolved_gov,
        )
        if include_offline and exclusions:
            offline_hits = _filter_offline_exclusions(
                offline_hits, exclusions, query_scope, warnings, excluded_offline
            )

        fallback_queries: list[str] = []
        if (
            query
            and query.strip()
            and not offline_hits
            and not online_hits
            and (off_avail or on_avail)
        ):
            seen_ids: set[tuple[str, str]] = set()
            for term in _fallback_terms(query):
                term_offline, term_online, term_off_avail, term_on_avail = _search_layers_once(
                    offline_batch,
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
                    offline_limit=offline_fetch_limit,
                    knowledge_home=knowledge_home,
                    warnings=warnings,
                    tags=tags,
                    draft_hints=draft_hints,
                    vendor=vendor,
                    hardware_binding=hardware_binding,
                    vendor_only=vendor_only,
                    gov=resolved_gov,
                )
                if include_offline and exclusions:
                    term_offline = _filter_offline_exclusions(
                        term_offline, exclusions, query_scope, warnings, excluded_offline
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
                if not term_off_avail and not term_on_avail:
                    break
    finally:
        if offline_batch is not None:
            offline_batch.close()

    if include_offline and include_online and offline_hits and online_hits:
        offline_ids = {
            str(hit.get("id") or hit.get("card_id"))
            for hit in offline_hits
            if hit.get("id") or hit.get("card_id")
        }
        online_hits = [
            hit for hit in online_hits
            if not (
                hit.get("promoted_card_id")
                and str(hit.get("promoted_card_id")) in offline_ids
            )
        ]

    online_hits = [_compact_online_hit(hit) for hit in online_hits]
    offline_hits, online_hits, budget = _apply_result_budget(
        offline_hits,
        online_hits,
        limit=limit,
        max_total_chars=max_total_chars,
    )
    unverified_offline_ids = sorted(
        str(hit.get("id") or hit.get("card_id"))
        for hit in offline_hits
        if hit.get("unverified") and (hit.get("id") or hit.get("card_id"))
    )
    effective_vendor = (
        resolve_effective_vendor(
            vendor=vendor,
            platform=platform,
            domain=domain,
            technology=technology,
            hardware_binding=hardware_binding or ("vendor_specific" if vendor_only else None),
            gov=resolved_gov,
            default_to_primary=True,
        )
        or ALL_VENDORS_SENTINEL
    )
    return {
        "schema_version": UNIFIED_SCHEMA,
        "effective_vendor": effective_vendor,
        "offline": offline_hits,
        "online": online_hits,
        "counts": {"offline": len(offline_hits), "online": len(online_hits)},
        "unverified_offline_ids": unverified_offline_ids,
        "budget": budget,
        "fallback_queries": fallback_queries,
        "draft_hints": draft_hints,
        "warnings": warnings,
        "excluded_offline": excluded_offline,
    }
