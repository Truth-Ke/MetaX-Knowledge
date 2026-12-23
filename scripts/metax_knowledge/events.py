"""Declarative flow event subscription, artifact collection, and SQLite async queue."""

from __future__ import annotations

import datetime as _dt
import fnmatch
import glob
import hashlib
import json
import math
import re
import sqlite3
import uuid
from pathlib import Path

from .loader import KnowledgeError, canonical_json, load_yaml_file, resolve_knowledge_root, validate_schema
from .online import (
    CONTRIBUTION_KINDS,
    connect_online_db,
    open_online_db_readonly,
    resolve_knowledge_home,
)
from .trace import KEY_NAME_RE, sanitize_text, utcnow

_NAT_RE = re.compile(r"(\d+)")
SOURCE_NAMESPACE = "metax-knowledge"
INSTANCE_KEYS = ("round", "node", "call_id", "attempt", "trial_id", "trial")
SUBSCRIPTION_SCHEMA_VERSION = "metax.subscription.v1"
EVENT_SCHEMA_VERSION = "metax.contribution_event.v1"
_ALLOWED_FORMATS = {"json", "jsonl", "markdown", "text"}
_ALLOWED_PROFILES = {"ops", "model", "general"}
_PATH_SEGMENT_RE = re.compile(r"^[A-Za-z0-9_.*?\[\]-]+$")
_PATH_KEY_RE = re.compile(r"^[A-Za-z0-9_-]+$")
_SUBSCRIPTION_SCHEMA_PATH = Path(__file__).resolve().parents[2] / "governance" / "schemas" / "subscription.schema.json"
_SUBSCRIPTION_SCHEMA: dict | None = None


def _natural_sort_key(path: Path, base_dir: Path | None = None):
    label = path.relative_to(base_dir).as_posix() if base_dir is not None else path.name
    return [int(tok) if tok.isdigit() else tok.casefold() for tok in _NAT_RE.split(label)]


def _subscription_schema() -> dict:
    global _SUBSCRIPTION_SCHEMA
    if _SUBSCRIPTION_SCHEMA is None:
        _SUBSCRIPTION_SCHEMA = json.loads(_SUBSCRIPTION_SCHEMA_PATH.read_text(encoding="utf-8"))
    return _SUBSCRIPTION_SCHEMA


def _sanitize_payload(value, *, depth: int = 0, max_depth: int = 10):
    """Recursively sanitize nested dicts/lists without truncating correctness lists."""
    if depth > max_depth:
        return "<TRUNCATED>", 0
    count = 0
    if isinstance(value, dict):
        out = {}
        for key in sorted(value, key=str):
            ck, n = sanitize_text(key)
            count += n
            key_plain = str(ck).strip().strip("\"'")
            if KEY_NAME_RE.match(key_plain):
                out[ck[:80]] = "<REDACTED>"
                count += 1
            else:
                cv, m = _sanitize_payload(value[key], depth=depth + 1, max_depth=max_depth)
                out[ck[:80]] = cv
                count += m
        return out, count
    if isinstance(value, list):
        items = []
        for item in value:
            cv, m = _sanitize_payload(item, depth=depth + 1, max_depth=max_depth)
            items.append(cv)
            count += m
        return items, count
    if isinstance(value, (bool, int, float)) or value is None:
        return value, 0
    return sanitize_text(value)


def _sha256_obj(obj) -> str:
    return hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()


def _extract_path(root: dict, expr):
    """Resolve dot paths; empty string is missing, while False/0 are valid values."""
    paths = [expr] if isinstance(expr, str) else (expr if isinstance(expr, list) else [])
    for dotted in paths:
        if not isinstance(dotted, str) or not dotted.strip():
            continue
        cur = root
        found = True
        for part in dotted.strip().split("."):
            if isinstance(cur, dict) and part in cur:
                cur = cur[part]
            elif isinstance(cur, list) and part.isdigit() and int(part) < len(cur):
                cur = cur[int(part)]
            else:
                found = False
                break
        if found and cur is not None and cur != "" and not (isinstance(cur, dict) and not cur):
            return cur
    return None


def _reject_non_finite(token: str):
    raise ValueError(f"non-finite JSON number not allowed: {token}")


def _assert_finite_json(value) -> None:
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f"non-finite JSON number not allowed: {value!r}")
    elif isinstance(value, dict):
        for item in value.values():
            _assert_finite_json(item)
    elif isinstance(value, list):
        for item in value:
            _assert_finite_json(item)


def _parse_artifact_bytes(raw: bytes, fmt: str):
    text = raw.decode("utf-8", errors="replace")
    if fmt == "json":
        try:
            parsed = json.loads(text, parse_constant=_reject_non_finite)
            _assert_finite_json(parsed)
            return parsed
        except (json.JSONDecodeError, ValueError) as exc:
            raise KnowledgeError("collect.invalid_json", f"invalid json artifact: {exc}", exit_code=3) from exc
    if fmt == "jsonl":
        try:
            rows = [json.loads(line, parse_constant=_reject_non_finite) for line in text.splitlines() if line.strip()]
            _assert_finite_json(rows)
            return rows
        except (json.JSONDecodeError, ValueError) as exc:
            raise KnowledgeError("collect.invalid_json", f"invalid jsonl artifact: {exc}", exit_code=3) from exc
    return text[:8000]


def _instance_identity(instance: dict | None, extra_metadata: dict | None) -> dict[str, str]:
    values: dict[str, str] = {}
    if isinstance(extra_metadata, dict):
        nested = extra_metadata.get("instance")
        if isinstance(nested, dict):
            for key in INSTANCE_KEYS:
                if nested.get(key) not in (None, ""):
                    values[key] = sanitize_text(str(nested[key]))[0]
        for key in INSTANCE_KEYS:
            if extra_metadata.get(key) not in (None, ""):
                values[key] = sanitize_text(str(extra_metadata[key]))[0]
    if isinstance(instance, dict):
        for key in INSTANCE_KEYS:
            if instance.get(key) not in (None, ""):
                values[key] = sanitize_text(str(instance[key]))[0]
    return values


def _invalid(source: str, message: str):
    raise KnowledgeError("subscription.invalid", f"{source}: {message}", exit_code=2)


def _validate_artifact_path(path, source: str, label: str, *, allow_glob: bool = True) -> str:
    if not isinstance(path, str) or not path.strip() or "\x00" in path or "\\" in path:
        _invalid(source, f"{label}: invalid artifact path")
    if path.startswith("/") or re.match(r"^[A-Za-z]:", path):
        _invalid(source, f"{label}: absolute artifact path is forbidden: {path}")
    for part in path.split("/"):
        if not part or part in (".", ".."):
            _invalid(source, f"{label}: escaping artifact path is forbidden: {path}")
        if not allow_glob and any(ch in part for ch in "*?[]"):
            _invalid(source, f"{label}: glob is not allowed in a concrete artifact path: {path}")
        if not _PATH_SEGMENT_RE.fullmatch(part):
            _invalid(source, f"{label}: unsupported artifact path segment: {path}")
    return path


def _validate_mapping_path(value, source: str, label: str, artifact_names: set[str]) -> str:
    if not isinstance(value, str) or not value.strip():
        _invalid(source, f"{label}: mapping path must be a nonempty string")
    if "\\" in value or "\x00" in value:
        _invalid(source, f"{label}: invalid mapping path: {value!r}")
    parts = value.strip().split(".")
    for part in parts:
        if not part or part in (".", "..") or not _PATH_KEY_RE.fullmatch(part):
            _invalid(source, f"{label}: invalid mapping path segment in {value!r}")
    root_name = parts[0]
    if root_name not in artifact_names and root_name not in {"context", "metadata"}:
        _invalid(
            source,
            f"{label}: mapping root {root_name!r} is not a declared artifact or context/metadata",
        )
    return value


def _normalize_mapping_value(value, source: str, label: str, *, artifact_names: set[str], allow_list_of_lists: bool):
    if isinstance(value, str):
        path = _validate_mapping_path(value, source, label, artifact_names)
        return [path] if allow_list_of_lists else path
    if not isinstance(value, list) or not value:
        _invalid(source, f"{label}: mapping must be a path string or nonempty path list")
    out = []
    for item in value:
        if isinstance(item, list):
            if not allow_list_of_lists or not item:
                _invalid(source, f"{label}: nested path list is not allowed here")
            out.append([_validate_mapping_path(nested, source, label, artifact_names) for nested in item])
        else:
            out.append(_validate_mapping_path(item, source, label, artifact_names))
    return out


def validate_subscription(spec: dict, source: str = "<subscription>") -> dict:
    """Validate via loader.validate_schema plus semantic subscription checks; return normalized copy."""
    if not isinstance(spec, dict):
        raise KnowledgeError("subscription.invalid", f"{source}: must be a YAML mapping", exit_code=2)
    for index, stage in enumerate(spec.get("stages") or []):
        if isinstance(stage, dict) and stage.get("trigger") == "scheduled":
            raise KnowledgeError(
                "subscription.trigger_unsupported",
                f"{source}: stages[{index}]: trigger 'scheduled' is unsupported until a real scheduler exists",
                exit_code=2,
            )
    errs = validate_schema(spec, _subscription_schema(), source)
    if errs:
        first = errs[0]
        _invalid(source, f"{first['field'] or 'root'}: {first['message']}")
    flow_id = spec.get("flow_id")
    if any(x in flow_id for x in ("/", "\\", "..")):
        _invalid(source, "flow_id must be a safe nonempty identifier")

    normalized = dict(spec)
    normalized_stages = []
    seen_stage_ids: set[str] = set()
    for index, stage in enumerate(spec["stages"]):
        label = f"stages[{index}]"
        stage = dict(stage)
        stage_id = stage.get("id")
        if not isinstance(stage_id, str) or not stage_id.strip():
            _invalid(source, f"{label}: id must be a nonempty string")
        if stage_id in seen_stage_ids:
            _invalid(source, f"{label}: duplicate stage id {stage_id!r}")
        seen_stage_ids.add(stage_id)
        artifact_names: set[str] = set()
        for j, artifact in enumerate(stage["artifacts"]):
            alabel = f"{label}.artifacts[{j}]"
            aname = artifact.get("name")
            if not isinstance(aname, str) or not aname.strip():
                _invalid(source, f"{alabel}: name must be a nonempty string")
            if aname in artifact_names:
                _invalid(source, f"{alabel}: duplicate artifact name {aname!r}")
            artifact_names.add(aname)
            _validate_artifact_path(artifact.get("path"), source, f"{alabel}.path")
        extract = stage.get("extract")
        if extract is not None:
            mapping = extract.get("mapping")
            if mapping is not None:
                new_mapping = {}
                for key, value in mapping.items():
                    if not isinstance(key, str) or not _PATH_KEY_RE.fullmatch(key):
                        _invalid(source, f"{label}.extract.mapping: invalid alias {key!r}")
                    special = key in ("comparison_group", "knowledge_key_fields")
                    new_mapping[key] = _normalize_mapping_value(
                        value,
                        source,
                        f"{label}.extract.mapping.{key}",
                        artifact_names=artifact_names,
                        allow_list_of_lists=special,
                    )
                extract = dict(extract)
                extract["mapping"] = new_mapping
                stage["extract"] = extract
        contribute = stage.get("contribute")
        if contribute is not None:
            seen_kinds: set[str] = set()
            for kind in contribute:
                if kind in seen_kinds:
                    _invalid(source, f"{label}.contribute: duplicate kind {kind!r}")
                seen_kinds.add(kind)
        normalized_stages.append(stage)
    normalized["stages"] = normalized_stages
    return normalized


def _safe_flow_id(flow_id: str) -> str:
    if not isinstance(flow_id, str) or not flow_id or any(x in flow_id for x in ("/", "\\", "..")):
        raise KnowledgeError(
            "subscription.invalid",
            f"unsafe flow_id: {flow_id!r}",
            exit_code=2,
        )
    return flow_id


def load_subscription(
    flow_id: str,
    *,
    knowledge_root: Path | str | None = None,
    subscription_path: Path | str | None = None,
) -> dict:
    """Load a subscription YAML by explicit path or from governance/subscriptions/."""
    flow_id = _safe_flow_id(flow_id)
    if subscription_path:
        p = Path(subscription_path).expanduser().resolve()
        data = load_yaml_file(p)
        if isinstance(data, dict) and data.get("flow_id") != flow_id:
            raise KnowledgeError(
                "subscription.invalid",
                f"{p}: flow_id {data.get('flow_id')!r} does not match requested {flow_id!r}",
                exit_code=2,
            )
        return validate_subscription(data, str(p))
    root, _ = resolve_knowledge_root(str(knowledge_root) if knowledge_root else None)
    sub_dir = (root / "governance" / "subscriptions").resolve()
    direct = sub_dir / f"{flow_id}.yaml"
    resolved = direct.resolve()
    if not resolved.is_relative_to(sub_dir):
        raise KnowledgeError("subscription.invalid", f"flow_id escapes subscriptions directory: {flow_id!r}", exit_code=2)
    if direct.is_file():
        data = load_yaml_file(direct)
        if not isinstance(data, dict) or data.get("flow_id") != flow_id:
            raise KnowledgeError(
                "subscription.invalid",
                f"{direct}: flow_id does not match requested {flow_id!r}",
                exit_code=2,
            )
        return validate_subscription(data, str(direct))
    if sub_dir.is_dir():
        for p in sorted(sub_dir.glob("*.yaml")):
            rp = p.resolve()
            if not rp.is_relative_to(sub_dir):
                continue
            data = load_yaml_file(p)
            if isinstance(data, dict) and data.get("flow_id") == flow_id:
                return validate_subscription(data, str(p))
    raise KnowledgeError(
        "subscription.not_found",
        f"no subscription found for flow_id={flow_id} under {sub_dir}",
        exit_code=4,
    )


def list_subscriptions(knowledge_root: Path | str | None = None) -> list[dict]:
    root, _ = resolve_knowledge_root(str(knowledge_root) if knowledge_root else None)
    sub_dir = (root / "governance" / "subscriptions").resolve()
    if not sub_dir.is_dir():
        return []
    out = []
    for p in sorted(sub_dir.glob("*.yaml")):
        if not p.resolve().is_relative_to(sub_dir):
            continue
        out.append(validate_subscription(load_yaml_file(p), str(p)))
    return out


def _log_emit_error(knowledge_home: Path, record: dict) -> None:
    try:
        log_dir = knowledge_home / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        with (log_dir / "emit_errors.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
    except OSError:
        return


def _normalize_explicit_artifacts(artifacts) -> list[dict] | None:
    if artifacts is None:
        return None
    if isinstance(artifacts, dict):
        items = []
        for name, spec in artifacts.items():
            if isinstance(spec, dict):
                item = {"name": name, **spec}
            else:
                item = {"name": name, "content": spec}
            items.append(item)
        return items
    if isinstance(artifacts, (list, tuple)):
        items = []
        for item in artifacts:
            if not isinstance(item, dict):
                raise KnowledgeError("collect.invalid_artifacts", "explicit artifacts must be mappings", exit_code=2)
            items.append(dict(item))
        return items
    raise KnowledgeError("collect.invalid_artifacts", "artifacts must be a mapping or list", exit_code=2)


def _match_explicit_artifact(declared: dict, explicit: list[dict]) -> dict | None:
    name = declared["name"]
    path = str(declared["path"])
    for item in explicit:
        if item.get("name") == name:
            return item
    for item in explicit:
        item_path = item.get("path")
        if not isinstance(item_path, str) or not item_path:
            continue
        if item_path == path or fnmatch.fnmatch(item_path, path):
            return item
    return None


def _collect_explicit_artifact(
    declared: dict,
    item: dict,
    *,
    base_dir: Path | None,
    source: str,
) -> tuple[object, dict]:
    name = declared["name"]
    declared_fmt = declared.get("format", "json")
    fmt = item.get("format") or declared_fmt
    if fmt not in _ALLOWED_FORMATS:
        raise KnowledgeError("collect.invalid_format", f"artifact '{name}' has unsupported format {fmt!r}", exit_code=2)
    if item.get("format") is not None and item["format"] != declared_fmt:
        raise KnowledgeError(
            "collect.invalid_format",
            f"artifact '{name}' format {fmt!r} differs from subscription format {declared_fmt!r}",
            exit_code=2,
        )
    if item.get("path") is not None:
        rel_path = item["path"]
        _validate_artifact_path(rel_path, source, f"artifact {name!r} path", allow_glob=False)
    else:
        rel_path = declared["path"]
    if "bytes" in item and item["bytes"] is not None:
        value = item["bytes"]
        raw = bytes(value) if isinstance(value, (bytes, bytearray)) else str(value).encode("utf-8")
    elif "content" in item and item["content"] is not None:
        content = item["content"]
        if isinstance(content, (bytes, bytearray)):
            raw = bytes(content)
        elif isinstance(content, str):
            raw = content.encode("utf-8")
        else:
            raw = json.dumps(content, ensure_ascii=False, sort_keys=True).encode("utf-8")
    else:
        if base_dir is None:
            raise KnowledgeError(
                "collect.artifact_missing",
                f"explicit artifact '{name}' has no content/bytes and no workdir is available",
                exit_code=3,
            )
        if any(ch in str(rel_path) for ch in "*?[]"):
            raise KnowledgeError(
                "collect.artifact_missing",
                f"explicit artifact '{name}' path must be concrete: {rel_path}",
                exit_code=3,
            )
        target_path = base_dir / str(rel_path)
        if target_path.is_symlink():
            raise KnowledgeError("collect.artifact_symlink", f"artifact '{name}' path is a symlink: {rel_path}", exit_code=3)
        target = target_path.resolve()
        if not target.is_relative_to(base_dir) or not target.is_file():
            raise KnowledgeError(
                "collect.artifact_missing",
                f"required artifact '{name}' not found at {rel_path}",
                exit_code=3,
            )
        raw = target.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    expected_checks = [
        item[key]
        for key in ("sha256", "artifact_sha256", "digest")
        if item.get(key) is not None
    ]
    if not expected_checks and isinstance(item.get("sha256_digest"), str):
        expected_checks = [item["sha256_digest"]]
    for expected in expected_checks:
        if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", expected):
            raise KnowledgeError("collect.invalid_digest", f"artifact '{name}' sha256 must be 64 hex chars", exit_code=2)
        if expected.lower() != sha:
            raise KnowledgeError(
                "collect.digest_mismatch",
                f"artifact '{name}' sha256 differs from collected bytes",
                exit_code=3,
            )
    value = _parse_artifact_bytes(raw, fmt)
    return value, {
        "name": name,
        "rel_path": str(rel_path).replace("\\", "/"),
        "sha256": sha,
        "format": fmt,
    }


def _field_text(value) -> str:
    if value is None:
        return "unknown"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (dict, list)):
        return canonical_json(value)
    text = str(value).strip()
    return text if text else "unknown"


def _missing_comparison_part(value) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        text = value.strip()
        return not text or text.lower() == "unknown"
    if isinstance(value, (list, tuple, dict)):
        return not value
    return False


def _collect_glob_artifact(base_dir: Path, art: dict) -> tuple[Path, bytes, str]:
    name = art["name"]
    pattern = str(Path(glob.escape(str(base_dir))) / art["path"])
    matches: list[Path] = []
    for match in glob.glob(pattern):
        candidate = Path(match)
        if candidate.is_symlink():
            raise KnowledgeError(
                "collect.artifact_symlink",
                f"artifact '{name}' matched symlink: {candidate}",
                exit_code=3,
            )
        resolved = candidate.resolve()
        if not resolved.is_relative_to(base_dir):
            raise KnowledgeError(
                "collect.artifact_escape",
                f"artifact '{name}' escapes workdir: {candidate}",
                exit_code=3,
            )
        if resolved.is_file():
            matches.append(candidate)
    matches.sort(key=lambda p: _natural_sort_key(p, base_dir))
    if not matches:
        if art.get("required", True):
            raise KnowledgeError(
                "collect.artifact_missing",
                f"required artifact '{name}' not found at {art['path']}",
                exit_code=3,
            )
        return None, None, ""
    chosen = matches[-1]
    if chosen.is_symlink() or not chosen.resolve().is_relative_to(base_dir):
        raise KnowledgeError("collect.artifact_escape", f"artifact '{name}' path is unsafe: {chosen}", exit_code=3)
    raw = chosen.read_bytes()
    return chosen, raw, chosen.relative_to(base_dir).as_posix()


def emit_stage(
    flow_id: str,
    stage_id: str,
    workdir: Path | str | None = None,
    *,
    run_id: str,
    trigger: str | None = None,
    knowledge_root: Path | str | None = None,
    knowledge_home: Path | str | None = None,
    subscription_path: Path | str | None = None,
    extra_metadata: dict | None = None,
    instance: dict | None = None,
    context: dict | None = None,
    artifacts: list[dict] | dict | None = None,
    best_effort: bool = True,
) -> dict:
    """Collect declared stage artifacts, sanitize, compute 3 keys, and enqueue asynchronously."""
    home: Path | None = None
    try:
        try:
            spec = load_subscription(
                flow_id,
                knowledge_root=knowledge_root,
                subscription_path=subscription_path,
            )
        except KnowledgeError as exc:
            if exc.code == "subscription.not_found":
                return {
                    "status": "skipped_unsubscribed",
                    "flow_id": flow_id,
                    "stage_id": stage_id,
                    "trigger": trigger,
                    "reason": "flow_unsubscribed",
                }
            raise
        by_id = [s for s in spec["stages"] if s.get("id") == stage_id]
        if not by_id:
            return {
                "status": "skipped_unsubscribed",
                "flow_id": flow_id,
                "stage_id": stage_id,
                "trigger": trigger,
                "reason": "stage_unsubscribed",
            }
        if trigger is None:
            matching_stages = by_id
        else:
            matching_stages = [
                s for s in by_id
                if str(s.get("trigger") or "stage_completed") == str(trigger)
            ]
        if not matching_stages:
            return {
                "status": "skipped_unsubscribed",
                "flow_id": flow_id,
                "stage_id": stage_id,
                "trigger": trigger,
                "reason": "trigger_unsubscribed",
            }
        if len(matching_stages) != 1:
            raise KnowledgeError(
                "subscription.ambiguous_stage",
                f"multiple stages match flow_id={flow_id!r} stage_id={stage_id!r}",
                exit_code=2,
            )
        stage = matching_stages[0]
        stage_trigger = str(stage.get("trigger") or "stage_completed")

        source_label = str(subscription_path or f"governance/subscriptions/{flow_id}.yaml")
        explicit = _normalize_explicit_artifacts(artifacts)
        base_dir = Path(workdir).expanduser().resolve() if workdir is not None else None
        artifacts_data: dict = {}
        evidence_refs: list[dict] = []
        for art in stage.get("artifacts", []):
            name = art["name"]
            fmt = art.get("format", "json")
            if explicit is not None:
                matched = _match_explicit_artifact(art, explicit)
                if matched is None:
                    if art.get("required", True):
                        raise KnowledgeError(
                            "collect.artifact_missing",
                            f"required artifact '{name}' missing from explicit artifacts",
                            exit_code=3,
                        )
                    continue
                value, ref = _collect_explicit_artifact(art, matched, base_dir=base_dir, source=source_label)
                artifacts_data[name] = value
                evidence_refs.append(ref)
                continue
            if base_dir is None:
                raise KnowledgeError(
                    "collect.artifact_missing",
                    f"workdir is required to collect artifact '{name}'",
                    exit_code=3,
                )
            chosen, raw, rel_label = _collect_glob_artifact(base_dir, art)
            if chosen is None:
                continue
            sha = hashlib.sha256(raw).hexdigest()
            artifacts_data[name] = _parse_artifact_bytes(raw, fmt)
            evidence_refs.append({"name": name, "rel_path": rel_label, "sha256": sha, "format": fmt})

        clean_artifacts, art_redacted = _sanitize_payload(artifacts_data)
        clean_context, context_redacted = _sanitize_payload(context or {})
        clean_extra, extra_redacted = _sanitize_payload(extra_metadata or {})
        redacted_count = art_redacted + context_redacted + extra_redacted
        extract_root = dict(clean_artifacts) if isinstance(clean_artifacts, dict) else {}
        extract_root["context"] = clean_context
        extract_root["metadata"] = clean_extra

        extract = stage.get("extract") or {}
        mapping = extract.get("mapping") or {}
        profile = str(extract.get("profile") or "general")
        mapped: dict = {}
        for key, expr in mapping.items():
            if key in ("comparison_group", "knowledge_key_fields"):
                continue
            if isinstance(expr, (str, list)) and expr:
                val = _extract_path(extract_root, expr)
                if val is not None:
                    mapped[key] = val

        cmp_exprs = mapping.get("comparison_group") or []
        if isinstance(cmp_exprs, str):
            cmp_exprs = [cmp_exprs]
        cmp_values: list[str] = []
        cmp_missing = False
        for expr in cmp_exprs:
            val = _extract_path(extract_root, expr)
            if _missing_comparison_part(val):
                cmp_missing = True
                break
            cmp_values.append(_field_text(val))
        key_exprs = mapping.get("knowledge_key_fields") or []
        if isinstance(key_exprs, str):
            key_exprs = [key_exprs]
        key_parts = [_field_text(_extract_path(extract_root, expr)) for expr in key_exprs]

        artifact_digest = _sha256_obj(evidence_refs)
        instance_identity = _instance_identity(instance, extra_metadata)
        instance_json = canonical_json(instance_identity)
        event_id = "evt-" + _sha256_obj(
            [SOURCE_NAMESPACE, flow_id, str(run_id), stage_id, instance_identity, artifact_digest]
        )[:16]
        if cmp_exprs and not cmp_missing:
            comparison_id = "cmp-" + _sha256_obj([spec["domain"], *cmp_values])[:12]
        else:
            comparison_id = "cmp-isolated-" + event_id
        knowledge_key = ":".join(
            part.strip().lower().replace(" ", "_")
            for part in ([spec["domain"], *key_parts] if key_parts else [spec["domain"], flow_id])
        )

        raw_failure = mapped.get("failure_class")
        failure_class = str(raw_failure).strip().lower() if raw_failure not in (None, "") else ""
        if failure_class == "env_anomaly":
            return {
                "status": "skipped_env_anomaly",
                "event_id": event_id,
                "comparison_id": comparison_id,
                "knowledge_key": knowledge_key,
                "evidence_refs": evidence_refs,
            }

        stage_contribute = (
            list(stage["contribute"]) if stage.get("contribute") is not None else ["observation"]
        )
        home = resolve_knowledge_home(knowledge_home)
        now = utcnow()
        con = connect_online_db(home)
        try:
            con.execute("BEGIN IMMEDIATE")
            prior_rows = con.execute(
                """
                SELECT event_id, artifact_digest FROM event_queue
                WHERE flow_id = ? AND run_id = ? AND stage_id = ?
                  AND instance_json = ? AND event_id <> ?
                ORDER BY id DESC
                """,
                (flow_id, str(run_id), stage_id, instance_json, event_id),
            ).fetchall()
            supersedes_event_id = next(
                (
                    row["event_id"]
                    for row in prior_rows
                    if (row["artifact_digest"] or "") != artifact_digest
                ),
                None,
            )
            event = {
                "schema_version": EVENT_SCHEMA_VERSION,
                "source_namespace": SOURCE_NAMESPACE,
                "event_id": event_id,
                "flow_id": flow_id,
                "run_id": str(run_id),
                "stage_id": stage_id,
                "trigger": stage_trigger,
                "instance": instance_identity,
                "domain": str(spec["domain"]),
                "technology": str(spec.get("technology") or "unknown"),
                "profile": profile,
                "comparison_id": comparison_id,
                "knowledge_key": knowledge_key,
                "contribute": stage_contribute,
                "failure_class": failure_class or None,
                "data": mapped,
                "metadata": clean_extra,
                "context": clean_context,
                "evidence_refs": evidence_refs,
                "redacted_count": redacted_count,
                "supersedes_event_id": supersedes_event_id,
                "emitted_at": now,
            }
            cur = con.execute(
                """
                INSERT OR IGNORE INTO event_queue (
                    task_kind, event_id, flow_id, run_id, stage_id,
                    comparison_id, knowledge_key, profile, status,
                    payload_json, evidence_json, instance_json, artifact_digest,
                    supersedes_event_id, created_at, updated_at
                ) VALUES ('distill', ?, ?, ?, ?, ?, ?, ?, 'queued', ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event_id,
                    flow_id,
                    str(run_id),
                    stage_id,
                    comparison_id,
                    knowledge_key,
                    profile,
                    json.dumps(event, ensure_ascii=False, sort_keys=True),
                    json.dumps(evidence_refs, ensure_ascii=False, sort_keys=True),
                    instance_json,
                    artifact_digest,
                    supersedes_event_id,
                    now,
                    now,
                ),
            )
            if cur.rowcount == 1 and supersedes_event_id:
                superseded_result = json.dumps(
                    {"outcome": "superseded", "superseded_by": event_id},
                    ensure_ascii=False,
                    sort_keys=True,
                )
                con.execute(
                    """
                    UPDATE event_queue
                    SET status = 'done', error_message = NULL, result_json = ?,
                        lease_until = NULL, lease_token = NULL, updated_at = ?
                    WHERE flow_id = ? AND run_id = ? AND stage_id = ?
                      AND instance_json = ? AND event_id <> ? AND status = 'queued'
                    """,
                    (superseded_result, now, flow_id, str(run_id), stage_id, instance_json, event_id),
                )
                active_rows = con.execute(
                    "SELECT entry_id, source_event_ids FROM online_entries WHERE status = 'active' AND source_event_ids LIKE ?",
                    (f"%{supersedes_event_id}%",),
                ).fetchall()
                for entry in active_rows:
                    try:
                        entry_events = json.loads(entry["source_event_ids"] or "[]")
                    except (TypeError, ValueError):
                        continue
                    if supersedes_event_id in set(entry_events):
                        con.execute(
                            """
                            UPDATE online_entries
                            SET status = 'pending_review', review_status = 'needs_review',
                                invalidated_reason = 'same_instance_content_changed',
                                revision = COALESCE(revision, 1) + 1, updated_at = ?
                            WHERE entry_id = ?
                            """,
                            (now, entry["entry_id"]),
                        )
            con.commit()
            status = "enqueued" if cur.rowcount == 1 else "duplicate"
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

        return {
            "status": status,
            "event_id": event_id,
            "comparison_id": comparison_id,
            "knowledge_key": knowledge_key,
            "instance": instance_identity,
            "evidence_refs": evidence_refs,
            "supersedes_event_id": supersedes_event_id,
        }
    except Exception as exc:
        err_msg, _ = sanitize_text(str(exc))
        record = {
            "at": utcnow(),
            "flow_id": flow_id,
            "stage_id": stage_id,
            "run_id": str(run_id),
            "error": err_msg,
        }
        try:
            _log_emit_error(home or resolve_knowledge_home(knowledge_home), record)
        except OSError:
            pass
        if not best_effort:
            raise
        return {"status": "error", "error": err_msg, "flow_id": flow_id, "stage_id": stage_id}


def enqueue_curation(
    signal_type: str,
    *,
    summary: str,
    target_ids: list[str] | None = None,
    payload: dict | None = None,
    evidence_refs: list[dict] | None = None,
    run_id: str = "offline-curation",
    knowledge_home: Path | str | None = None,
    connection: sqlite3.Connection | None = None,
    event_id: str | None = None,
) -> dict:
    """Enqueue an offline/online curation task (stale, error, refutation) for Agent processing."""
    home = None if connection is not None else resolve_knowledge_home(knowledge_home)
    clean_payload, _ = _sanitize_payload(payload or {})
    body = {
        "schema_version": "metax.curation_task.v1",
        "signal_type": signal_type,
        "summary": sanitize_text(summary)[0],
        "target_ids": list(target_ids or []),
        "payload": clean_payload,
        "evidence_refs": list(evidence_refs or []),
        "created_at": utcnow(),
    }
    if event_id is None:
        event_id = "cur-" + _sha256_obj([signal_type, body["target_ids"], body["summary"], clean_payload])[:16]
    else:
        event_id = str(event_id)
    body["event_id"] = event_id
    now = utcnow()
    own = connection is None
    con = connection or connect_online_db(home)
    try:
        cur = con.execute(
            """
            INSERT OR IGNORE INTO event_queue (
                task_kind, event_id, flow_id, run_id, stage_id,
                comparison_id, knowledge_key, profile, status,
                payload_json, evidence_json, created_at, updated_at
            ) VALUES ('curate', ?, 'curation', ?, ?, 'curation', ?, 'general', 'queued', ?, ?, ?, ?)
            """,
            (
                event_id,
                run_id,
                signal_type,
                f"curation:{signal_type}",
                json.dumps(body, ensure_ascii=False, sort_keys=True),
                json.dumps(evidence_refs or [], ensure_ascii=False, sort_keys=True),
                now,
                now,
            ),
        )
        if own:
            con.commit()
        return {"status": "enqueued" if cur.rowcount == 1 else "duplicate", "event_id": event_id}
    except Exception:
        if own:
            con.rollback()
        raise
    finally:
        if own:
            con.close()


def claim_batch(
    *,
    task_kind: str | None = None,
    run_id: str | None = None,
    event_id: str | None = None,
    limit: int = 10,
    lease_seconds: int = 600,
    max_attempts: int | None = None,
    knowledge_home: Path | str | None = None,
) -> list[dict]:
    """Atomically claim runnable tasks; exhausted expired leases and corrupt rows are failed."""
    now_dt = _dt.datetime.now(_dt.timezone.utc)
    now = now_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    lease_until = (now_dt + _dt.timedelta(seconds=lease_seconds)).strftime("%Y-%m-%dT%H:%M:%SZ")
    attempt_limit_sql = "?" if max_attempts is not None else "COALESCE(max_attempts, 3)"
    attempt_limit_params = [max(1, int(max_attempts))] if max_attempts is not None else []
    con = connect_online_db(knowledge_home)
    try:
        con.execute("BEGIN IMMEDIATE")
        filter_clauses = []
        filter_params: list = []
        if task_kind and task_kind != "all":
            filter_clauses.append("task_kind = ?")
            filter_params.append(task_kind)
        if run_id:
            filter_clauses.append("run_id = ?")
            filter_params.append(run_id)
        if event_id:
            filter_clauses.append("event_id = ?")
            filter_params.append(event_id)
        extra = (" AND " + " AND ".join(filter_clauses)) if filter_clauses else ""
        con.execute(
            f"""
            UPDATE event_queue
            SET status = 'failed', error_message = 'max_attempts_exhausted',
                lease_until = NULL, lease_token = NULL, updated_at = ?
            WHERE status = 'processing' AND lease_until < ?
              AND attempts >= {attempt_limit_sql} {extra}
            """,
            [now, now, *attempt_limit_params, *filter_params],
        )
        clauses = [
            f"(status = 'queued' OR (status = 'processing' AND lease_until < ? "
            f"AND attempts < {attempt_limit_sql}))"
        ]
        params_base: list = [now, *attempt_limit_params, *filter_params]
        where_sql = " AND ".join(clauses)
        if filter_clauses:
            where_sql += " AND " + " AND ".join(filter_clauses)
        sql = f"""
            SELECT * FROM event_queue
            WHERE {where_sql}
            ORDER BY id ASC
            LIMIT ?
        """
        target = max(1, int(limit))
        claimed: list[dict] = []
        while len(claimed) < target:
            rows = con.execute(sql, [*params_base, target - len(claimed)]).fetchall()
            if not rows:
                break
            for row in rows:
                if len(claimed) >= target:
                    break
                try:
                    payload = json.loads(row["payload_json"])
                    evidence_refs = json.loads(row["evidence_json"])
                    if not isinstance(payload, dict) or not isinstance(evidence_refs, list):
                        raise ValueError("payload/evidence must be object/list")
                except (TypeError, ValueError, json.JSONDecodeError):
                    con.execute(
                        """
                        UPDATE event_queue
                        SET status = 'failed', error_message = 'corrupt_json_payload',
                            lease_until = NULL, lease_token = NULL, updated_at = ?
                        WHERE id = ?
                        """,
                        (now, row["id"]),
                    )
                    continue
                token = "lease-" + uuid.uuid4().hex
                con.execute(
                    """
                    UPDATE event_queue
                    SET status = 'processing', attempts = attempts + 1,
                        lease_until = ?, lease_token = ?, updated_at = ?
                    WHERE id = ?
                    """,
                    (lease_until, token, now, row["id"]),
                )
                item = dict(row)
                item["payload"] = payload
                item["evidence_refs"] = evidence_refs
                item["status"] = "processing"
                item["attempts"] = int(row["attempts"]) + 1
                item["lease_token"] = token
                claimed.append(item)
        con.commit()
        return claimed
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()


def finish_task(
    event_id: str,
    *,
    status: str = "done",
    error: str | None = None,
    result: dict | None = None,
    lease_token: str | None = None,
    knowledge_home: Path | str | None = None,
    connection: sqlite3.Connection | None = None,
) -> bool:
    if status not in ("done", "failed", "queued"):
        raise KnowledgeError("queue.invalid_status", f"unsupported task status: {status}", exit_code=2)
    if not isinstance(lease_token, str) or not lease_token.strip():
        return False
    own = connection is None
    con = connection or connect_online_db(knowledge_home)
    try:
        now = utcnow()
        where = "event_id = ? AND lease_token = ? AND status = 'processing'"
        where_params = [event_id, lease_token]
        if result is None:
            cur = con.execute(
                f"""
                UPDATE event_queue
                SET status = ?, error_message = ?, lease_until = NULL, lease_token = NULL,
                    updated_at = ?
                WHERE {where}
                """,
                (status, error, now, *where_params),
            )
        else:
            cur = con.execute(
                f"""
                UPDATE event_queue
                SET status = ?, error_message = ?, result_json = ?, lease_until = NULL,
                    lease_token = NULL, updated_at = ?
                WHERE {where}
                """,
                (
                    status,
                    error,
                    json.dumps(result, ensure_ascii=False, sort_keys=True),
                    now,
                    *where_params,
                ),
            )
        if own:
            con.commit()
        return bool(cur.rowcount)
    except Exception:
        if own:
            con.rollback()
        raise
    finally:
        if own:
            con.close()


def retry_task(event_id: str, *, knowledge_home: Path | str | None = None) -> dict:
    """Explicitly requeue a finally-failed event by id, resetting its attempt budget."""
    con = connect_online_db(knowledge_home)
    try:
        con.execute("BEGIN IMMEDIATE")
        row = con.execute(
            "SELECT status FROM event_queue WHERE event_id = ?", (event_id,)
        ).fetchone()
        if row is None:
            con.rollback()
            return {"status": "not_found", "event_id": event_id}
        if row["status"] != "failed":
            con.rollback()
            return {
                "status": "not_retryable",
                "event_id": event_id,
                "current_status": row["status"],
            }
        cur = con.execute(
            """
            UPDATE event_queue
            SET status = 'queued', error_message = NULL, result_json = NULL,
                lease_until = NULL, lease_token = NULL, attempts = 0, updated_at = ?
            WHERE event_id = ? AND status = 'failed'
            """,
            (utcnow(), event_id),
        )
        con.commit()
        if cur.rowcount != 1:
            latest = con.execute("SELECT status FROM event_queue WHERE event_id = ?", (event_id,)).fetchone()
            return {
                "status": "not_retryable",
                "event_id": event_id,
                "current_status": latest["status"] if latest else None,
            }
        return {"status": "requeued", "event_id": event_id}
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()


def task_state(
    event_id: str,
    *,
    knowledge_home: Path | str | None = None,
) -> dict | None:
    """Read one queued task's state without creating the Knowledge Home or database."""
    con = open_online_db_readonly(knowledge_home)
    if con is None:
        return None
    try:
        try:
            row = con.execute(
                "SELECT * FROM event_queue WHERE event_id = ?", (event_id,)
            ).fetchone()
        except sqlite3.OperationalError:
            return None
        if row is None:
            return None
        item = dict(row)
        result_raw = item.pop("result_json", None)
        try:
            item["result"] = json.loads(result_raw) if result_raw else None
        except (TypeError, ValueError):
            item["result"] = None
        try:
            item["payload"] = json.loads(item.pop("payload_json") or "{}")
        except (TypeError, ValueError):
            item["payload"] = {}
        try:
            item["evidence_refs"] = json.loads(item.pop("evidence_json") or "[]")
        except (TypeError, ValueError):
            item["evidence_refs"] = []
        return item
    finally:
        con.close()


def queue_status(*, run_id: str | None = None, knowledge_home: Path | str | None = None) -> dict:
    con = open_online_db_readonly(knowledge_home)
    if con is None:
        return {"queue": {}, "online_entries": {}, "curation_audits": 0}
    try:
        where = "WHERE run_id = ?" if run_id else ""
        params = (run_id,) if run_id else ()
        try:
            rows = con.execute(
                f"SELECT task_kind, status, COUNT(*) AS cnt FROM event_queue {where} GROUP BY task_kind, status",
                params,
            ).fetchall()
        except sqlite3.OperationalError:
            rows = []
        counts: dict[str, dict[str, int]] = {}
        for row in rows:
            counts.setdefault(row["task_kind"], {})[row["status"]] = int(row["cnt"])
        try:
            online_rows = con.execute(
                "SELECT status, COUNT(*) AS cnt FROM online_entries GROUP BY status"
            ).fetchall()
        except sqlite3.OperationalError:
            online_rows = []
        online_counts = {r["status"]: int(r["cnt"]) for r in online_rows}
        try:
            audit_count = con.execute("SELECT COUNT(*) FROM curation_audit").fetchone()[0]
        except sqlite3.OperationalError:
            audit_count = 0
        return {
            "queue": counts,
            "online_entries": online_counts,
            "curation_audits": int(audit_count),
        }
    finally:
        con.close()
