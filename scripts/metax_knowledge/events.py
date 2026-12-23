"""Declarative flow event subscription, artifact collection, and SQLite async queue."""

from __future__ import annotations

import datetime as _dt
import fnmatch
import glob
import hashlib
import json
import re
import sqlite3
import uuid
from pathlib import Path

import yaml

from .loader import REPO_ROOT, KnowledgeError, canonical_json, load_yaml_file, resolve_knowledge_root
from .online import (
    CONTRIBUTION_KINDS,
    connect_online_db,
    open_online_db_readonly,
    resolve_knowledge_home,
)
from .trace import KEY_NAME_RE, sanitize_text, utcnow

_NAT_RE = re.compile(r"(\d+)")
SOURCE_NAMESPACE = "metax-knowledge"
INSTANCE_KEYS = ("round", "node", "call_id", "attempt")
SUBSCRIPTION_SCHEMA_VERSION = "metax.subscription.v1"
EVENT_SCHEMA_VERSION = "metax.contribution_event.v1"

_ALLOWED_TOP_FIELDS = {
    "schema_version",
    "flow_id",
    "domain",
    "technology",
    "description",
    "stages",
}
_ALLOWED_DOMAINS = {"inference", "kernel", "metax", "runtime"}
_ALLOWED_TRIGGERS = {"stage_completed", "candidate_verified", "task_completed"}
_ALLOWED_FORMATS = {"json", "jsonl", "markdown", "text"}
_ALLOWED_PROFILES = {"ops", "model", "general"}
_ALLOWED_STAGE_FIELDS = {"id", "trigger", "artifacts", "extract", "contribute"}
_ALLOWED_ARTIFACT_FIELDS = {"name", "path", "format", "required"}
_PATH_SEGMENT_RE = re.compile(r"^[A-Za-z0-9_.*?\[\]-]+$")
_PATH_KEY_RE = re.compile(r"^[A-Za-z0-9_-]+$")


def _natural_sort_key(path: Path):
    return [int(tok) if tok.isdigit() else tok.casefold() for tok in _NAT_RE.split(path.name)]


def _sanitize_payload(value, *, depth: int = 0, max_depth: int = 8):
    """Recursively sanitize nested dicts/lists without truncating deep metrics/config trees."""
    if depth > max_depth:
        return "<TRUNCATED>", 0
    count = 0
    if isinstance(value, dict):
        out = {}
        for key in sorted(value, key=str)[:64]:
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
        for item in value[:50]:
            cv, m = _sanitize_payload(item, depth=depth + 1, max_depth=max_depth)
            items.append(cv)
            count += m
        return items, count
    if isinstance(value, (bool, int, float)) or value is None:
        return value, 0
    return sanitize_text(value)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _sha256_obj(obj) -> str:
    return hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()


def _extract_path(root: dict, expr):
    """Resolve a dot-path string or fallback list of paths; False/0 are valid values."""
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
        if found and cur is not None and not (isinstance(cur, dict) and not cur):
            return cur
    return None


def _parse_artifact_bytes(raw: bytes, fmt: str):
    text = raw.decode("utf-8", errors="replace")
    if fmt == "json":
        return json.loads(text)
    if fmt == "jsonl":
        return [json.loads(line) for line in text.splitlines() if line.strip()]
    return text[:8000]


def _read_artifact(path: Path, fmt: str):
    return _parse_artifact_bytes(path.read_bytes(), fmt)


def _instance_identity(instance: dict | None, extra_metadata: dict | None) -> dict[str, str]:
    values: dict[str, str] = {}
    if isinstance(extra_metadata, dict):
        nested = extra_metadata.get("instance")
        if isinstance(nested, dict):
            for key in INSTANCE_KEYS:
                if nested.get(key) not in (None, ""):
                    values[key] = str(nested[key])
        for key in INSTANCE_KEYS:
            if extra_metadata.get(key) not in (None, ""):
                values[key] = str(extra_metadata[key])
    if isinstance(instance, dict):
        for key in INSTANCE_KEYS:
            if instance.get(key) not in (None, ""):
                values[key] = str(instance[key])
    return values


def _invalid(source: str, message: str):
    raise KnowledgeError("subscription.invalid", f"{source}: {message}", exit_code=2)


def _validate_artifact_path(path, source: str, label: str, *, allow_glob: bool = True) -> str:
    if not isinstance(path, str) or not path.strip() or "\x00" in path or "\\" in path:
        _invalid(source, f"{label}: invalid artifact path")
    if path.startswith("/") or re.match(r"^[A-Za-z]:", path):
        _invalid(source, f"{label}: absolute artifact path is forbidden: {path}")
    parts = path.split("/")
    for part in parts:
        if not part or part in (".", ".."):
            _invalid(source, f"{label}: escaping artifact path is forbidden: {path}")
        if not allow_glob and any(ch in part for ch in "*?[]"):
            _invalid(source, f"{label}: glob is not allowed in a concrete artifact path: {path}")
        if not _PATH_SEGMENT_RE.fullmatch(part):
            _invalid(source, f"{label}: unsupported artifact path segment: {path}")
    return path


def _validate_mapping_path(value, source: str, label: str) -> None:
    if not isinstance(value, str) or not value.strip():
        _invalid(source, f"{label}: mapping path must be a nonempty string")
    if "\\" in value or "\x00" in value:
        _invalid(source, f"{label}: invalid mapping path: {value!r}")
    for part in value.strip().split("."):
        if not part or part in (".", "..") or not _PATH_KEY_RE.fullmatch(part):
            _invalid(source, f"{label}: invalid mapping path segment in {value!r}")


def _validate_mapping_value(value, source: str, label: str, *, allow_list_of_lists: bool) -> None:
    if isinstance(value, str):
        _validate_mapping_path(value, source, label)
        return
    if not isinstance(value, list) or not value:
        _invalid(source, f"{label}: mapping must be a path string or nonempty path list")
    for item in value:
        if isinstance(item, list):
            if not allow_list_of_lists or not item:
                _invalid(source, f"{label}: nested path list is not allowed here")
            for nested in item:
                _validate_mapping_path(nested, source, label)
        else:
            _validate_mapping_path(item, source, label)


def validate_subscription(spec: dict, source: str = "<subscription>") -> dict:
    """Validate the full subscription contract before any artifact path is opened."""
    if not isinstance(spec, dict):
        raise KnowledgeError("subscription.invalid", f"{source}: must be a YAML mapping", exit_code=2)
    unknown = set(spec) - _ALLOWED_TOP_FIELDS
    if unknown:
        _invalid(source, f"unsupported top-level fields: {', '.join(sorted(unknown))}")
    if spec.get("schema_version") != SUBSCRIPTION_SCHEMA_VERSION:
        raise KnowledgeError(
            "subscription.invalid",
            f"{source}: schema_version must be {SUBSCRIPTION_SCHEMA_VERSION}",
            exit_code=2,
        )
    for req in ("flow_id", "domain", "stages"):
        if not spec.get(req):
            raise KnowledgeError("subscription.invalid", f"{source}: missing required field '{req}'", exit_code=2)
    if not isinstance(spec["flow_id"], str):
        _invalid(source, "flow_id must be a string")
    if spec.get("domain") not in _ALLOWED_DOMAINS:
        _invalid(source, f"unknown domain: {spec.get('domain')!r}")
    if "technology" in spec and not isinstance(spec["technology"], str):
        _invalid(source, "technology must be a string")
    if "description" in spec and not isinstance(spec["description"], str):
        _invalid(source, "description must be a string")
    if not isinstance(spec["stages"], list) or not spec["stages"]:
        _invalid(source, "stages must be a nonempty list")

    seen_stage_ids: set[str] = set()
    seen_stage_pairs: set[tuple[str, str]] = set()
    for index, stage in enumerate(spec["stages"]):
        label = f"stages[{index}]"
        if not isinstance(stage, dict):
            _invalid(source, f"{label}: must be a mapping")
        extra = set(stage) - _ALLOWED_STAGE_FIELDS
        if extra:
            _invalid(source, f"{label}: unsupported fields {', '.join(sorted(extra))}")
        stage_id = stage.get("id")
        if not isinstance(stage_id, str) or not stage_id.strip():
            _invalid(source, f"{label}: id must be a nonempty string")
        trigger = stage.get("trigger", "stage_completed")
        if not isinstance(trigger, str) or not trigger.strip():
            _invalid(source, f"{label}: trigger must be a nonempty string")
        if trigger == "scheduled":
            raise KnowledgeError(
                "subscription.trigger_unsupported",
                f"{source}: {label}: trigger 'scheduled' is unsupported until a real scheduler exists",
                exit_code=2,
            )
        if trigger not in _ALLOWED_TRIGGERS:
            _invalid(source, f"{label}: unsupported trigger {trigger!r}")
        pair = (stage_id, trigger)
        if stage_id in seen_stage_ids:
            _invalid(source, f"{label}: duplicate stage id {stage_id!r}")
        if pair in seen_stage_pairs:
            _invalid(source, f"{label}: duplicate stage (id, trigger) {pair!r}")
        seen_stage_ids.add(stage_id)
        seen_stage_pairs.add(pair)

        artifacts = stage.get("artifacts")
        if not isinstance(artifacts, list) or not artifacts:
            _invalid(source, f"{label}.artifacts: must be a nonempty list")
        artifact_names: set[str] = set()
        for j, artifact in enumerate(artifacts):
            alabel = f"{label}.artifacts[{j}]"
            if not isinstance(artifact, dict):
                _invalid(source, f"{alabel}: must be a mapping")
            aextra = set(artifact) - _ALLOWED_ARTIFACT_FIELDS
            if aextra:
                _invalid(source, f"{alabel}: unsupported fields {', '.join(sorted(aextra))}")
            aname = artifact.get("name")
            if not isinstance(aname, str) or not aname.strip():
                _invalid(source, f"{alabel}: name must be a nonempty string")
            if aname in artifact_names:
                _invalid(source, f"{alabel}: duplicate artifact name {aname!r}")
            artifact_names.add(aname)
            _validate_artifact_path(artifact.get("path"), source, f"{alabel}.path")
            fmt = artifact.get("format", "json")
            if fmt not in _ALLOWED_FORMATS:
                _invalid(source, f"{alabel}: unsupported format {fmt!r}")
            if "required" in artifact and not isinstance(artifact["required"], bool):
                _invalid(source, f"{alabel}: required must be a boolean")

        extract = stage.get("extract")
        if extract is not None:
            if not isinstance(extract, dict):
                _invalid(source, f"{label}.extract: must be a mapping")
            eextra = set(extract) - {"profile", "mapping"}
            if eextra:
                _invalid(source, f"{label}.extract: unsupported fields {', '.join(sorted(eextra))}")
            profile = extract.get("profile", "general")
            if profile not in _ALLOWED_PROFILES:
                _invalid(source, f"{label}.extract.profile: unsupported profile {profile!r}")
            mapping = extract.get("mapping")
            if mapping is not None:
                if not isinstance(mapping, dict):
                    _invalid(source, f"{label}.extract.mapping: must be a mapping")
                for key, value in mapping.items():
                    if not isinstance(key, str) or not _PATH_KEY_RE.fullmatch(key):
                        _invalid(source, f"{label}.extract.mapping: invalid alias {key!r}")
                    if key in ("comparison_group", "knowledge_key_fields"):
                        _validate_mapping_value(
                            value, source, f"{label}.extract.mapping.{key}", allow_list_of_lists=True
                        )
                    else:
                        _validate_mapping_value(
                            value, source, f"{label}.extract.mapping.{key}", allow_list_of_lists=False
                        )

        contribute = stage.get("contribute")
        if contribute is not None:
            if not isinstance(contribute, list):
                _invalid(source, f"{label}.contribute: must be a list")
            seen_kinds: set[str] = set()
            for kind in contribute:
                if not isinstance(kind, str) or kind not in CONTRIBUTION_KINDS:
                    _invalid(source, f"{label}.contribute: unsupported kind {kind!r}")
                if kind in seen_kinds:
                    _invalid(source, f"{label}.contribute: duplicate kind {kind!r}")
                seen_kinds.add(kind)
    return spec


def load_subscription(
    flow_id: str,
    *,
    knowledge_root: Path | str | None = None,
    subscription_path: Path | str | None = None,
) -> dict:
    """Load a subscription YAML by explicit path or from governance/subscriptions/."""
    if subscription_path:
        p = Path(subscription_path).expanduser().resolve()
        return validate_subscription(load_yaml_file(p), str(p))

    root, _ = resolve_knowledge_root(str(knowledge_root) if knowledge_root else None)
    sub_dir = root / "governance" / "subscriptions"
    direct = sub_dir / f"{flow_id}.yaml"
    if direct.is_file():
        return validate_subscription(load_yaml_file(direct), str(direct))
    if sub_dir.is_dir():
        for p in sorted(sub_dir.glob("*.yaml")):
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
    sub_dir = root / "governance" / "subscriptions"
    if not sub_dir.is_dir():
        return []
    return [validate_subscription(load_yaml_file(p), str(p)) for p in sorted(sub_dir.glob("*.yaml"))]


def _log_emit_error(knowledge_home: Path, record: dict) -> None:
    log_dir = knowledge_home / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    with (log_dir / "emit_errors.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")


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
        if item_path == path or fnmatch.fnmatch(item_path, path) or fnmatch.fnmatch(
            Path(item_path).name, Path(path).name
        ):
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
    if "format" in item and item["format"] != declared_fmt:
        raise KnowledgeError(
            "collect.invalid_format",
            f"artifact '{name}' format {fmt!r} differs from subscription format {declared_fmt!r}",
            exit_code=2,
        )
    if item.get("path") is not None:
        rel_path = item["path"]
        _validate_artifact_path(
            rel_path, source, f"artifact {name!r} path", allow_glob=False
        )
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
        target = (base_dir / str(rel_path)).resolve()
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
        stage = next((s for s in spec["stages"] if s.get("id") == stage_id), None)
        if stage is None:
            return {
                "status": "skipped_unsubscribed",
                "flow_id": flow_id,
                "stage_id": stage_id,
                "trigger": trigger,
                "reason": "stage_unsubscribed",
            }
        stage_trigger = str(stage.get("trigger") or "stage_completed")
        if trigger is not None and str(trigger) != stage_trigger:
            return {
                "status": "skipped_unsubscribed",
                "flow_id": flow_id,
                "stage_id": stage_id,
                "trigger": trigger,
                "reason": "trigger_unsubscribed",
            }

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
                value, ref = _collect_explicit_artifact(
                    art, matched, base_dir=base_dir, source=source_label
                )
                artifacts_data[name] = value
                evidence_refs.append(ref)
                continue
            if base_dir is None:
                raise KnowledgeError(
                    "collect.artifact_missing",
                    f"workdir is required to collect artifact '{name}'",
                    exit_code=3,
                )
            pattern = str(base_dir / art["path"])
            matches = sorted(
                (Path(m) for m in glob.glob(pattern) if Path(m).is_file()),
                key=_natural_sort_key,
            )
            if not matches:
                if art.get("required", True):
                    raise KnowledgeError(
                        "collect.artifact_missing",
                        f"required artifact '{name}' not found at {art['path']}",
                        exit_code=3,
                    )
                continue
            chosen = matches[-1]
            raw = chosen.read_bytes()
            sha = hashlib.sha256(raw).hexdigest()
            artifacts_data[name] = _parse_artifact_bytes(raw, fmt)
            rel_label = str(chosen.relative_to(base_dir)) if chosen.is_relative_to(base_dir) else chosen.name
            evidence_refs.append({"name": name, "rel_path": rel_label, "sha256": sha, "format": fmt})

        extract_root = dict(artifacts_data)
        extract_root["context"] = context if isinstance(context, dict) else {}
        extract_root["metadata"] = extra_metadata if isinstance(extra_metadata, dict) else {}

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
        cmp_values: list[str] = []
        cmp_missing = False
        for expr in cmp_exprs:
            val = _extract_path(extract_root, expr)
            if _missing_comparison_part(val):
                cmp_missing = True
                break
            cmp_values.append(_field_text(val))
        key_parts = [
            _field_text(_extract_path(extract_root, expr))
            for expr in (mapping.get("knowledge_key_fields") or [])
        ]

        artifact_digest = _sha256_obj(evidence_refs)
        instance_identity = _instance_identity(instance, extra_metadata)
        event_id = "evt-" + _sha256_obj(
            [
                SOURCE_NAMESPACE,
                flow_id,
                str(run_id),
                stage_id,
                instance_identity,
                artifact_digest,
            ]
        )[:16]
        if cmp_exprs and not cmp_missing:
            comparison_id = "cmp-" + _sha256_obj([spec["domain"], *cmp_values])[:12]
        else:
            comparison_id = "cmp-isolated-" + event_id
        knowledge_key = ":".join(
            part.strip().lower().replace(" ", "_")
            for part in ([spec["domain"], *key_parts] if key_parts else [spec["domain"], flow_id])
        )

        clean_mapped, redacted_count = _sanitize_payload(mapped)
        clean_extra, extra_redacted = _sanitize_payload(extra_metadata or {})
        clean_context, context_redacted = _sanitize_payload(context or {})
        raw_failure = clean_mapped.get("failure_class")
        failure_class = str(raw_failure).strip().lower() if raw_failure not in (None, "") else ""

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
            "contribute": list(stage.get("contribute") or ["observation"]),
            "failure_class": failure_class or None,
            "data": clean_mapped,
            "metadata": clean_extra,
            "context": clean_context,
            "evidence_refs": evidence_refs,
            "redacted_count": redacted_count + extra_redacted + context_redacted,
            "emitted_at": utcnow(),
        }

        if failure_class == "env_anomaly":
            return {
                "status": "skipped_env_anomaly",
                "event_id": event_id,
                "comparison_id": comparison_id,
                "knowledge_key": knowledge_key,
                "evidence_refs": evidence_refs,
            }

        home = resolve_knowledge_home(knowledge_home)
        now = utcnow()
        con = connect_online_db(home)
        try:
            cur = con.execute(
                """
                INSERT OR IGNORE INTO event_queue (
                    task_kind, event_id, flow_id, run_id, stage_id,
                    comparison_id, knowledge_key, profile, status,
                    payload_json, evidence_json, created_at, updated_at
                ) VALUES ('distill', ?, ?, ?, ?, ?, ?, ?, 'queued', ?, ?, ?, ?)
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
                    now,
                    now,
                ),
            )
            con.commit()
            status = "enqueued" if cur.rowcount == 1 else "duplicate"
        finally:
            con.close()

        return {
            "status": status,
            "event_id": event_id,
            "comparison_id": comparison_id,
            "knowledge_key": knowledge_key,
            "instance": instance_identity,
            "evidence_refs": evidence_refs,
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
        _log_emit_error(home or resolve_knowledge_home(knowledge_home), record)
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
    event_id = "cur-" + _sha256_obj([signal_type, body["target_ids"], body["summary"], clean_payload])[:16]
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
    knowledge_home: Path | str | None = None,
) -> list[dict]:
    """Atomically claim queued (or lease-expired) tasks; each claim mints a new lease_token."""
    now_dt = _dt.datetime.now(_dt.timezone.utc)
    now = now_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    lease_until = (now_dt + _dt.timedelta(seconds=lease_seconds)).strftime("%Y-%m-%dT%H:%M:%SZ")
    con = connect_online_db(knowledge_home)
    try:
        con.execute("BEGIN IMMEDIATE")
        clauses = ["(status = 'queued' OR (status = 'processing' AND lease_until < ?))"]
        params: list = [now]
        if task_kind and task_kind != "all":
            clauses.append("task_kind = ?")
            params.append(task_kind)
        if run_id:
            clauses.append("run_id = ?")
            params.append(run_id)
        if event_id:
            clauses.append("event_id = ?")
            params.append(event_id)
        sql = f"""
            SELECT * FROM event_queue
            WHERE {' AND '.join(clauses)}
            ORDER BY id ASC
            LIMIT ?
        """
        params.append(max(1, int(limit)))
        rows = con.execute(sql, params).fetchall()
        claimed: list[dict] = []
        for row in rows:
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
            item["payload"] = json.loads(item.pop("payload_json"))
            item["evidence_refs"] = json.loads(item.pop("evidence_json"))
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
        row = con.execute(
            "SELECT status FROM event_queue WHERE event_id = ?", (event_id,)
        ).fetchone()
        if row is None:
            return {"status": "not_found", "event_id": event_id}
        if row["status"] != "failed":
            return {
                "status": "not_retryable",
                "event_id": event_id,
                "current_status": row["status"],
            }
        con.execute(
            """
            UPDATE event_queue
            SET status = 'queued', error_message = NULL, result_json = NULL,
                lease_until = NULL, lease_token = NULL, attempts = 0, updated_at = ?
            WHERE event_id = ? AND status = 'failed'
            """,
            (utcnow(), event_id),
        )
        con.commit()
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
        item["result"] = json.loads(result_raw) if result_raw else None
        item["payload"] = json.loads(item.pop("payload_json") or "{}")
        item["evidence_refs"] = json.loads(item.pop("evidence_json") or "[]")
        return item
    finally:
        con.close()


def queue_status(*, run_id: str | None = None, knowledge_home: Path | str | None = None) -> dict:
    con = connect_online_db(knowledge_home)
    try:
        where = "WHERE run_id = ?" if run_id else ""
        params = (run_id,) if run_id else ()
        rows = con.execute(
            f"SELECT task_kind, status, COUNT(*) AS cnt FROM event_queue {where} GROUP BY task_kind, status",
            params,
        ).fetchall()
        counts: dict[str, dict[str, int]] = {}
        for row in rows:
            counts.setdefault(row["task_kind"], {})[row["status"]] = int(row["cnt"])
        online_rows = con.execute(
            "SELECT status, COUNT(*) AS cnt FROM online_entries GROUP BY status"
        ).fetchall()
        online_counts = {r["status"]: int(r["cnt"]) for r in online_rows}
        audit_count = con.execute("SELECT COUNT(*) FROM curation_audit").fetchone()[0]
        return {
            "queue": counts,
            "online_entries": online_counts,
            "curation_audits": int(audit_count),
        }
    finally:
        con.close()
