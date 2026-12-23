"""Shared helpers for opt-in retrieval receipts/state/outcome."""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import re
from pathlib import Path

from metax_knowledge.loader import KnowledgeError

PATH_RE = re.compile(r"(?:/(?:home|mnt|tmp|Users|var|opt)/[^\s,;\"']+)")
SECRET_RE = re.compile(r"(?i)(?:sk-[A-Za-z0-9_-]{6,}|pk-[A-Za-z0-9_-]{6,}|(?:api[_-]?key|token|secret|password)[=:\s]+[A-Za-z0-9._-]{6,}|Bearer\s+[A-Za-z0-9._-]{8,})")


def canonical(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(obj) -> str:
    return hashlib.sha256(canonical(obj).encode("utf-8")).hexdigest()


def file_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def redact(value):
    if isinstance(value, dict):
        return {redact(k): redact(v) for k, v in value.items()}
    if isinstance(value, list):
        return [redact(v) for v in value]
    if isinstance(value, str):
        s = PATH_RE.sub("<PATH>", value)
        return SECRET_RE.sub("<REDACTED>", s)
    return value


def utcnow() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def exclusive_write(path: Path, data: dict) -> None:
    p = Path(path)
    if p.is_symlink() or p.exists():
        raise KnowledgeError("audit.exists", f"audit target already exists or is a symlink: {p}", hint="使用新的回执路径；禁止覆盖已有文件或符号链接", exit_code=6)
    p.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    tmp = p.with_name(f".{p.name}.tmp.{os.getpid()}.{os.urandom(6).hex()}")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(fd, text.encode("utf-8"))
        os.fsync(fd)
    finally:
        os.close(fd)
    try:
        os.link(tmp, p)
    except FileExistsError as exc:
        raise KnowledgeError("audit.exists", f"audit target already exists: {p}", hint="并发写入或已有回执；禁止覆盖", exit_code=6) from exc
    finally:
        try:
            tmp.unlink()
        except FileNotFoundError:
            pass


def load_json(path: Path) -> dict:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except OSError as exc:
        raise KnowledgeError("audit.unreadable", f"cannot read audit file {path}: {exc}", exit_code=4) from exc
    except json.JSONDecodeError as exc:
        raise KnowledgeError("audit.invalid_json", f"invalid audit JSON {path}: {exc}", exit_code=6) from exc
    if not isinstance(data, dict):
        raise KnowledgeError("audit.invalid_json", f"audit file must contain a JSON object: {path}", exit_code=6)
    return data
