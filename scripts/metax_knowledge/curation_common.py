"""Shared audit/archive/card helpers for curation and promotion."""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import time
import uuid
from pathlib import Path

import yaml

from .loader import KnowledgeError, resolve_knowledge_root, split_frontmatter
from .online import connect_online_db, resolve_knowledge_home
from .trace import utcnow


def archive_dir(knowledge_home: Path | str | None = None) -> Path:
    d = resolve_knowledge_home(knowledge_home) / "curation_archive"
    d.mkdir(parents=True, exist_ok=True)
    return d


def safe_archive_id(raw_id: str, *, code: str = "curation.id_invalid", label: str = "id", exit_code: int = 2) -> str:
    val = str(raw_id or "").strip()
    if not val or "/" in val or "\\" in val or ".." in val:
        raise KnowledgeError(code, f"invalid {label}: {raw_id!r}", exit_code=exit_code)
    return val


def write_text_atomic(path: Path, text: str) -> None:
    """Atomically replace a UTF-8 text file via temp file + fsync + os.replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    try:
        with tmp.open("w", encoding="utf-8") as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except Exception:
        try:
            if tmp.exists():
                tmp.unlink()
        except OSError:
            pass
        raise


def write_json_atomic(path: Path, payload: dict, *, overwrite: bool = False) -> None:
    """Write JSON atomically; by default refuse to overwrite an existing file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    tmp = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    fd = os.open(str(tmp), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(body)
            fh.flush()
            os.fsync(fh.fileno())
        if overwrite:
            os.replace(tmp, path)
        else:
            try:
                os.link(tmp, path)
                tmp.unlink()
            except FileExistsError as exc:
                mexc = KnowledgeError(
                    "curation.archive_exists",
                    f"refusing to overwrite existing archive file: {path}",
                    exit_code=6,
                )
                raise mexc from exc
    except Exception:
        try:
            if tmp.exists():
                tmp.unlink()
        except OSError:
            pass
        raise


def snapshot_revision(snapshot) -> int | None:
    if isinstance(snapshot, dict):
        value = snapshot.get("revision")
        if isinstance(value, int) and not isinstance(value, bool):
            return value
        if isinstance(value, str) and value.strip().isdigit():
            return int(value.strip())
    return None


def normalize_card_id(card_id: str) -> str:
    cid = str(card_id or "").strip()
    if cid.startswith("knowledge/"):
        cid = cid[len("knowledge/") :]
    if cid.endswith(".md"):
        cid = cid[:-3]
    return cid.strip("/")


def card_file(root: Path, card_id: str) -> Path:
    cid = normalize_card_id(card_id)
    if not cid or cid.startswith("/") or "\\" in cid or ".." in cid.split("/"):
        raise KnowledgeError("curation.card_id", f"invalid card id: {card_id}", exit_code=2)
    knowledge_dir = (root / "knowledge").resolve()
    rel = Path(f"{cid}.md")
    cur = knowledge_dir
    for part in rel.parts:
        cur = cur / part
        if cur.is_symlink():
            raise KnowledgeError(
                "curation.card_symlink",
                f"card path contains a symlink: {card_id}",
                exit_code=2,
            )
    resolved = cur.resolve()
    if not resolved.is_relative_to(knowledge_dir):
        raise KnowledgeError(
            "curation.card_id",
            f"card path escapes knowledge/: {card_id}",
            exit_code=2,
        )
    return cur


def card_sha_for(root: Path | None, card_id: str | None) -> str | None:
    if not root or not card_id:
        return None
    try:
        p = card_file(root, card_id)
    except KnowledgeError:
        return None
    if p.is_file():
        return hashlib.sha256(p.read_bytes()).hexdigest()
    return None


def append_daily_log(knowledge_root: Path, summary_line: str) -> Path:
    today = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d")
    log_path = knowledge_root / "logs" / f"{today}.md"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    if not log_path.exists():
        log_path.write_text(f"# {today} 变更日志\n\n", encoding="utf-8")
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(f"- {summary_line}\n")
    return log_path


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
    rolled_back_audit_id: str | None = None,
) -> dict:
    """Write an immutable audit archive file and curation_audit row."""
    now = utcnow()
    seed = "|".join(
        [
            target_layer,
            target_id,
            action,
            now,
            str(time.time_ns()),
            uuid.uuid4().hex,
            rationale,
        ]
    )
    audit_id = "aud-" + hashlib.sha256(seed.encode("utf-8")).hexdigest()[:16]
    archive_path = archive_dir(knowledge_home) / f"{audit_id}.json"
    if before_revision is None:
        before_revision = snapshot_revision(before_snapshot)
    if after_revision is None:
        after_revision = snapshot_revision(after_snapshot)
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
        "rolled_back_audit_id": rolled_back_audit_id,
        "git_branch": git_branch,
        "created_at": now,
    }
    own = connection is None
    con = connection or connect_online_db(knowledge_home)
    wrote_archive = False
    try:
        con.execute(
            """
            INSERT INTO curation_audit (
                audit_id, target_layer, target_id, action, actor,
                trigger_event_ids, rationale, before_snapshot, after_snapshot,
                before_revision, after_revision, archive_file, git_branch,
                rolled_back_audit_id, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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
                rolled_back_audit_id,
                now,
            ),
        )
        write_json_atomic(archive_path, record)
        wrote_archive = True
        if own:
            con.commit()
    except Exception:
        if own:
            con.rollback()
        if wrote_archive:
            try:
                archive_path.unlink()
            except OSError:
                pass
        raise
    finally:
        if own:
            con.close()
    record["archive_file"] = str(archive_path)
    return record


def deprecate_offline_card(
    knowledge_root: Path | str | None,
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
    """Archive an Offline card, mark status: deprecated, and append the daily log."""
    root, _ = resolve_knowledge_root(str(knowledge_root) if knowledge_root else None)
    cid = normalize_card_id(card_id)
    card_path = card_file(root, cid)
    if not card_path.is_file():
        raise KnowledgeError("curation.card_missing", f"offline card not found: {cid}", exit_code=4)
    before_text = card_path.read_text(encoding="utf-8")
    fm, body = split_frontmatter(before_text, str(card_path))
    today = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d")
    fm["status"] = "deprecated"
    fm["deprecated_reason"] = reason
    fm["updated_at"] = today
    if replaced_by:
        replaced_by = normalize_card_id(replaced_by)
        fm["replaced_by"] = replaced_by
    fm_yaml = yaml.safe_dump(fm, allow_unicode=True, sort_keys=False).strip()
    after_text = f"---\n{fm_yaml}\n---\n{body.lstrip()}"
    write_text_atomic(card_path, after_text)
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
