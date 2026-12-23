"""Shared helpers for the cannbot-knowledge-compatible Skill CLIs.

These entrypoints expose the common cannbot-knowledge public CLI surface
(discover/search, index build/verify, lint, ingest) on top of a
MetaX-Knowledge repository.  MetaX-Knowledge keeps its own CLI under
``scripts/`` unchanged.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import sqlite3
import subprocess
import sys
from collections import Counter
from html import escape
from pathlib import Path
from typing import Any
from urllib.parse import quote

ENV_KEY = "CANNBOT_KNOWLEDGE_ROOT"
PLATFORM_ENV_KEY = "CANNBOT_KNOWLEDGE_PLATFORM"
METAX_ENV_KEY = "METAX_KNOWLEDGE_ROOT"
TOKEN_RE_SOURCE = r"[a-zA-Z0-9_+./:-]+|[\u4e00-\u9fff]{2,}"
LOCAL_ONLY_WARNING = (
    "local_only: source license/access metadata flagged as restricted or unknown "
    "(local_only 标记：来源许可/访问元数据受限或未知)"
)


def find_repo_root(script_file: str | Path | None = None) -> Path:
    start = Path(script_file or __file__).resolve()
    candidates = [start, *start.parents]
    argv = list(sys.argv[1:])
    for index, value in enumerate(argv):
        if value == "--knowledge-root" and index + 1 < len(argv):
            candidates.append(Path(argv[index + 1]).expanduser().resolve())
        elif value.startswith("--knowledge-root="):
            candidates.append(Path(value.split("=", 1)[1]).expanduser().resolve())
    for key in (ENV_KEY, METAX_ENV_KEY):
        configured = (os.environ.get(key) or "").strip()
        if configured:
            candidates.append(Path(configured).expanduser().resolve())
    for candidate in candidates:
        if (
            (candidate / "scripts" / "metax_knowledge").is_dir()
            and (candidate / "governance" / "registries").is_dir()
        ):
            return candidate
    for candidate in candidates:
        if (candidate / "scripts" / "metax_knowledge").is_dir():
            return candidate
    raise ValueError(f"cannot locate MetaX-Knowledge repository from {start}")


REPO_ROOT = find_repo_root(__file__)
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))


def extract_knowledge_root(argv) -> tuple[list[str], str | None]:
    """Remove a global --knowledge-root option accepted anywhere in argv."""
    values = list(argv)
    cleaned: list[str] = []
    roots: list[str] = []
    index = 0
    while index < len(values):
        value = values[index]
        if value == "--knowledge-root":
            if index + 1 >= len(values):
                raise ValueError("--knowledge-root requires a path")
            roots.append(values[index + 1])
            index += 2
            continue
        if value.startswith("--knowledge-root="):
            roots.append(value.split("=", 1)[1])
            index += 1
            continue
        cleaned.append(value)
        index += 1
    if any(not value.strip() for value in roots):
        raise ValueError("--knowledge-root must not be empty")
    if len(set(roots)) > 1:
        raise ValueError("conflicting --knowledge-root values")
    return cleaned, roots[0] if roots else None


def _split_env_line(line: str) -> list[str]:
    return shlex.split(line, comments=True, posix=True)


def read_project_env_key(path: Path, key: str) -> str | None:
    try:
        text = path.read_bytes().decode("utf-8", "surrogateescape")
    except OSError as exc:
        raise ValueError(f"cannot read knowledge-root config {path}: {exc}") from exc
    for raw in text.split("\n"):
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        try:
            tokens = _split_env_line(stripped)
        except ValueError as exc:
            raise ValueError(f"invalid shell syntax in {path}: {exc}") from exc
        if tokens and tokens[0] == "export":
            tokens = tokens[1:]
        for token in tokens:
            if token.startswith(f"{key}="):
                return token.split("=", 1)[1]
    return None


def _project_env_file(start: Path | None = None) -> Path | None:
    cur = Path(start or Path.cwd()).resolve()
    for parent in (cur, *cur.parents):
        env_file = parent / ".cannbot" / "knowledge.env"
        if env_file.is_file():
            return env_file
    return None


def _metax_config_file(start: Path | None = None) -> Path | None:
    cur = Path(start or Path.cwd()).resolve()
    for parent in (cur, *cur.parents):
        cfg = parent / ".metax-knowledge" / "config.json"
        if cfg.is_file():
            return cfg
    return None


def _validated_root(source: str, candidate: Path) -> Path:
    root = candidate.expanduser().resolve()
    if (
        (root / "knowledge").is_dir()
        and (root / "governance" / "registries" / "values.yaml").is_file()
        and (root / "governance" / "profiles" / "cards.yaml").is_file()
    ):
        return root
    raise ValueError(f"invalid knowledge root from {source}: {root}")


def resolve_compat_root(explicit: str | None, script_file: str | Path) -> Path:
    """Resolve root like cannbot-knowledge Query, plus MetaX project config."""
    if explicit:
        return _validated_root("--knowledge-root", Path(explicit))
    configured_env = (os.environ.get(ENV_KEY) or "").strip()
    if configured_env:
        return _validated_root(ENV_KEY, Path(configured_env))
    env_file = _project_env_file()
    if env_file is not None:
        value = (read_project_env_key(env_file, ENV_KEY) or "").strip()
        if value:
            candidate = Path(value)
            if not candidate.is_absolute():
                candidate = env_file.parent / candidate
            return _validated_root(str(env_file), candidate)
    metax_cfg = _metax_config_file()
    if metax_cfg is not None:
        try:
            data = json.loads(metax_cfg.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"invalid project config {metax_cfg}: {exc}") from exc
        raw = data.get("knowledge_root") if isinstance(data, dict) else None
        if isinstance(raw, str) and raw.strip():
            return _validated_root(str(metax_cfg), Path(raw))
    metax_env = (os.environ.get(METAX_ENV_KEY) or "").strip()
    if metax_env:
        return _validated_root(METAX_ENV_KEY, Path(metax_env))
    return _validated_root("skill location", find_repo_root(script_file))


def configured_platform() -> str | None:
    configured = (os.environ.get(PLATFORM_ENV_KEY) or "").strip()
    if configured:
        return configured
    env_file = _project_env_file()
    if env_file is not None:
        value = (read_project_env_key(env_file, PLATFORM_ENV_KEY) or "").strip()
        if value:
            return value
    metax_cfg = _metax_config_file()
    if metax_cfg is not None:
        try:
            data = json.loads(metax_cfg.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            data = None
        if isinstance(data, dict):
            value = data.get("default_platform")
            if isinstance(value, str) and value.strip():
                return value.strip()
    return None


def canonical_json_sha256(value: Any) -> str:
    encoded = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def local_markdown_link(title: str, path: str | Path) -> str:
    label = escape(" ".join(str(title).splitlines()), quote=False)
    label = label.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")
    return f"[{label}](<{quote(str(path), safe='/ ')}>)"


def atomic_create_json(target: str | Path, payload: dict[str, Any]) -> None:
    path = Path(target).expanduser()
    path = path.parent.resolve() / path.name
    if path.is_symlink() or path.exists():
        raise ValueError(f"refusing to overwrite receipt: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"
    temporary = path.with_name(f".{path.name}.tmp.{os.getpid()}.{os.urandom(6).hex()}")
    try:
        descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(encoded)
                stream.flush()
                os.fsync(stream.fileno())
        except Exception:
            raise
        try:
            os.link(temporary, path)
        except FileExistsError as exc:
            raise ValueError(f"refusing to overwrite receipt: {path}") from exc
    finally:
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass


def repository_state(root: Path) -> dict[str, Any]:
    from metax_knowledge.loader import clean_git_env

    env = clean_git_env(os.environ)
    commit = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"],
        check=False, capture_output=True, text=True, env=env,
    )
    status = subprocess.run(
        ["git", "-C", str(root), "status", "--porcelain"],
        check=False, capture_output=True, text=True, env=env,
    )
    return {
        "commit": commit.stdout.strip() if commit.returncode == 0 else None,
        "dirty": bool(status.stdout) if status.returncode == 0 else None,
    }


_TOKEN_RE = re.compile(TOKEN_RE_SOURCE)
_CJK_LONG_TOKEN_RE = re.compile(r"^[\u4e00-\u9fff]{3,}$")


def token_counts_v3(value: str) -> Counter[str]:
    result: Counter[str] = Counter()
    for token in _TOKEN_RE.findall(value.lower()):
        result[token] += 1
        if _CJK_LONG_TOKEN_RE.match(token):
            for offset in range(len(token) - 1):
                result[token[offset : offset + 2]] += 1
    return result


def _posting_count(repo) -> int:
    total = 0
    for card in repo.cards:
        fm = card["fm"]
        fields = " ".join(
            str(x)
            for x in (
                fm.get("title", ""),
                fm.get("description", ""),
                " ".join(str(v) for v in (fm.get("tags") or [])),
                " ".join(str(v) for v in (fm.get("aliases") or [])),
                card["body"].strip(),
            )
        )
        total += len(set(token_counts_v3(fields)))
    return total


def compat_index_metadata(root: Path, meta: dict[str, Any], repo=None) -> dict[str, Any]:
    components = meta.get("components_parsed") or {}
    cards = getattr(repo, "cards", None) if repo is not None else None
    try:
        card_count = int(meta.get("card_count") or (len(cards) if cards is not None else 0))
    except (TypeError, ValueError):
        card_count = len(cards) if cards is not None else 0
    posting = meta.get("posting_count")
    if posting in (None, ""):
        posting = _posting_count(repo) if repo is not None else 0
    return {
        "schema_version": str(meta.get("schema_version") or "metax-knowledge-index.v1"),
        "index_version": int(meta.get("index_format_version") or 1),
        "tokenizer": str(meta.get("tokenizer") or "metax-token-v1"),
        "content_fingerprint": meta.get("fingerprint"),
        "governance_fingerprint": components.get("governance"),
        "card_count": card_count,
        "posting_count": int(posting),
        "repository_state": repository_state(root),
    }


def index_provenance(
    root: Path, meta: dict[str, Any], repo=None, *, include_current_repository: bool = False
) -> dict[str, Any]:
    metadata = compat_index_metadata(root, meta, repo)
    result = {
        "schema_version": metadata["schema_version"],
        "index_version": metadata["index_version"],
        "content_fingerprint": metadata["content_fingerprint"],
        "governance_fingerprint": metadata["governance_fingerprint"],
        "card_count": metadata["card_count"],
        "posting_count": metadata["posting_count"],
        "built_repository_state": metadata["repository_state"],
    }
    if include_current_repository:
        result["query_repository_state"] = repository_state(root)
    return result


def _fast_components(root: Path) -> dict[str, str]:
    from metax_knowledge import index as index_module

    knowledge = root / "knowledge"
    card_rels = sorted(
        path.relative_to(root).as_posix()
        for path in knowledge.rglob("*.md")
        if path.name != "index.md"
    )
    source_rels = []
    for sub in ("registry", "snapshots", "observations"):
        directory = root / "sources" / sub
        if directory.exists():
            source_rels += [
                path.relative_to(root).as_posix()
                for path in sorted(directory.glob("*.yaml"))
            ]
    gov_rels = []
    governance = root / "governance"
    if governance.exists():
        gov_rels = [
            path.relative_to(root).as_posix()
            for path in sorted(governance.rglob("*"))
            if path.is_file()
        ]
    rules = index_module.sha256_text(
        index_module.canonical_json(
            {
                "tokenizer": index_module.TOKENIZER_VERSION,
                "format": index_module.INDEX_FORMAT_VERSION,
                "schema": index_module.SCHEMA_VERSION,
            }
        )
    )
    return {
        "cards": index_module._file_hashes(root, card_rels),
        "sources": index_module._file_hashes(root, source_rels),
        "governance": index_module._file_hashes(root, gov_rels),
        "rules": rules,
    }


def load_index_meta(root: Path) -> tuple[dict[str, Any], Path]:
    from metax_knowledge import index as index_module
    from metax_knowledge.loader import KnowledgeError

    path = index_module.index_path(root)
    if not path.exists():
        raise ValueError(
            f"knowledge index is missing: {path}; run knowledge_index.py build"
        )
    try:
        meta = index_module.read_metadata(path)
    except KnowledgeError as exc:
        raise ValueError(f"knowledge index is corrupt: {exc.message}") from exc
    components = meta.get("components_parsed") or {}
    current = _fast_components(root)
    changed = sorted(key for key, value in current.items() if components.get(key) != value)
    if not meta.get("fingerprint") or changed:
        raise ValueError(
            "knowledge index is stale; changed components: "
            + (", ".join(changed) if changed else "metadata")
        )
    return meta, path


def load_index_cards(root: Path) -> tuple[dict[str, Any], list[dict]]:
    meta, path = load_index_meta(root)
    try:
        connection = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        connection.row_factory = sqlite3.Row
        try:
            rows = connection.execute(
                "SELECT id, path, type, profile, domain, technology, status, "
                "sha256, fm_json, body FROM cards ORDER BY id"
            ).fetchall()
        finally:
            connection.close()
    except sqlite3.Error as exc:
        raise ValueError(f"knowledge index is corrupt: {exc}") from exc
    cards = []
    for row in rows:
        try:
            metadata = json.loads(row["fm_json"])
        except (TypeError, json.JSONDecodeError) as exc:
            raise ValueError(f"knowledge index card metadata is corrupt: {exc}") from exc
        cards.append(
            {
                "id": row["id"],
                "rel_path": row["path"],
                "type": row["type"],
                "profile": row["profile"],
                "domain": row["domain"],
                "technology": row["technology"],
                "body": row["body"],
                "sha256": row["sha256"],
                "fm": metadata,
            }
        )
    return meta, cards


def error_payload(exc: BaseException) -> dict[str, Any]:
    if exc.__class__.__name__ == "KnowledgeError":
        exc_type = "ValueError"
        message = getattr(exc, "message", str(exc))
        hint = getattr(exc, "hint", "")
        if hint:
            message = f"{message} ({hint})"
    else:
        exc_type = exc.__class__.__name__
        message = str(exc)
    return {"error": {"type": exc_type, "message": message}}
