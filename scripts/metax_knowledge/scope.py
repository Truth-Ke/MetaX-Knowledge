"""Canonical scope parsing/normalization shared by events, evidence, online and curation."""

from __future__ import annotations

import json
import re

from .loader import REPO_ROOT, KnowledgeError, load_governance, normalize_branch

SCOPE_FIELDS = ("platform", "sdk", "framework", "branch")
ALLOWED_SCOPE_DIMS = ("platform", "sdk", "framework", "branch", "workload", "commit")
GENERIC_SCOPE_VALUES = ("", "unknown", "any", "all", "none")
STRICT_SCOPE_KINDS = frozenset({"optimization", "hardware_fact"})
STRICT_SCOPE_FIELDS = frozenset({"framework", "branch"})

_KEY_ALIASES = {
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
_NESTED_KEYS = ("environment", "context", "scope")
_DEFAULT_GOV: dict | None = None


def _gov(gov: dict | None = None) -> dict:
    global _DEFAULT_GOV
    if gov is not None:
        return gov
    if _DEFAULT_GOV is None:
        try:
            _DEFAULT_GOV = load_governance(REPO_ROOT)
        except Exception:
            _DEFAULT_GOV = {"values": {"branches": {}}}
    return _DEFAULT_GOV


def canonical_scope_value(dim: str, value, *, gov: dict | None = None) -> str:
    text = str(value).strip()
    if not text:
        return ""
    if dim == "branch":
        gov_map = _gov(gov)
        try:
            return normalize_branch(text, gov_map).strip().lower()
        except KnowledgeError:
            try:
                return normalize_branch(text.lower(), gov_map).strip().lower()
            except KnowledgeError:
                return text.lower()
    return text.lower()


def _coerce_scope(scope, *, strict: bool) -> dict:
    if scope is None:
        return {}
    if isinstance(scope, str):
        raw = scope.strip()
        if not raw:
            return {}
        try:
            parsed = json.loads(raw)
        except (TypeError, ValueError) as exc:
            if strict:
                raise KnowledgeError("scope.invalid", f"scope must be JSON object: {scope!r}", exit_code=2) from exc
            return {}
        if not isinstance(parsed, dict):
            if strict:
                raise KnowledgeError("scope.invalid", "scope JSON must be an object", exit_code=2)
            return {}
        return parsed
    if not isinstance(scope, dict):
        if strict:
            raise KnowledgeError("scope.invalid", "scope must be a mapping", exit_code=2)
        return {}
    return dict(scope)


def normalize_scope(
    scope,
    *,
    gov: dict | None = None,
    strict: bool = False,
    dims: tuple[str, ...] | None = None,
) -> dict[str, str | list[str]]:
    """Flatten and canonicalize known scope keys; preserve scalar/list shape.

    With strict=True unknown keys and malformed values raise KnowledgeError.
    """
    raw = _coerce_scope(scope, strict=strict)
    flat: dict = {}
    for nested_key in _NESTED_KEYS:
        nested = raw.get(nested_key)
        if isinstance(nested, dict):
            for key, value in nested.items():
                flat.setdefault(key, value)
    merged: dict = dict(flat)
    for key, value in raw.items():
        if key in _NESTED_KEYS and isinstance(value, dict):
            continue
        merged[key] = value
    allowed = set(dims or ALLOWED_SCOPE_DIMS)
    out: dict[str, str | list[str]] = {}
    for key, value in merged.items():
        dim = _KEY_ALIASES.get(str(key).strip().lower())
        if dim is None or dim not in allowed:
            if strict:
                raise KnowledgeError(
                    "scope.invalid",
                    f"unrecognized scope key: {key!r}",
                    hint=f"allowed keys: {', '.join(ALLOWED_SCOPE_DIMS)}",
                    exit_code=2,
                )
            continue
        if isinstance(value, dict):
            if strict:
                raise KnowledgeError("scope.invalid", f"scope field {key!r} cannot be an object", exit_code=2)
            continue
        if isinstance(value, (list, tuple, set)):
            vals = [canonical_scope_value(dim, item, gov=gov) for item in value]
            vals = list(dict.fromkeys(v for v in vals if v))
            if vals:
                out[dim] = vals
        elif value is not None:
            val = canonical_scope_value(dim, value, gov=gov)
            if val:
                out[dim] = val
    return out


def scope_values(
    scope,
    *,
    gov: dict | None = None,
    strict: bool = False,
    dims: tuple[str, ...] | None = None,
) -> dict[str, list[str]]:
    normalized = normalize_scope(scope, gov=gov, strict=strict, dims=dims)
    out: dict[str, list[str]] = {}
    for dim, value in normalized.items():
        vals = value if isinstance(value, list) else [value]
        out[dim] = sorted({str(v).strip().lower() for v in vals if str(v).strip()})
    return out


def scope_applies(
    exclusion_scope,
    query_scope: dict,
    *,
    gov: dict | None = None,
) -> bool:
    """Whether an exclusion scope applies to a query scope (missing query dim = broad)."""
    dims = scope_values(exclusion_scope, gov=gov)
    if not dims:
        return True
    for dim, allowed in dims.items():
        if not allowed or any(v in {"any", "all", "*"} for v in allowed):
            continue
        requested = query_scope.get(dim)
        if requested in (None, ""):
            continue
        target = canonical_scope_value(dim, requested, gov=gov)
        if target not in allowed:
            return False
    return True


def query_scope_match(
    source_scope,
    query_scope: dict,
    *,
    contribution_kind: str | None = None,
    allow_approximate: bool = False,
    gov: dict | None = None,
) -> tuple[bool, str, dict[str, dict], list[str], int]:
    """Evaluate one entry's scope against explicit query filters.

    Returns (matched, scope_match, difference, missing, exact_hits).
    Strict kinds and framework/branch queries reject NULL/unknown scopes.
    """
    source = scope_values(source_scope, gov=gov)
    strict_kind = str(contribution_kind or "").strip().lower() in STRICT_SCOPE_KINDS
    exact_hits = 0
    checks = 0
    difference: dict[str, dict] = {}
    missing: list[str] = []
    for field in SCOPE_FIELDS:
        raw_target = query_scope.get(field)
        if raw_target in (None, ""):
            continue
        checks += 1
        target = canonical_scope_value(field, raw_target, gov=gov)
        vals = source.get(field, [])
        if not vals or all(v in GENERIC_SCOPE_VALUES for v in vals):
            missing.append(field)
            if not allow_approximate and (strict_kind or field in STRICT_SCOPE_FIELDS):
                return False, "generic", {}, missing, exact_hits
            continue
        if target in vals or "any" in vals:
            exact_hits += 1
        else:
            difference[field] = {"requested": str(raw_target), "source": ",".join(vals)}
    if difference and not allow_approximate:
        return False, "cross_scope", difference, missing, exact_hits
    if checks == 0:
        label = "unscoped"
    elif difference:
        label = "cross_scope"
    elif exact_hits == checks:
        label = "exact"
    elif exact_hits > 0:
        label = "partial"
    else:
        label = "generic"
    return True, label, difference, missing, exact_hits

def parse_scope_arg(
    scope,
    *,
    strict: bool = True,
    gov: dict | None = None,
    error_code: str = "scope.invalid",
) -> dict:
    """Parse dict / JSON-object / key=value scope syntax and normalize it canonically."""
    if scope is None:
        return {}
    if isinstance(scope, str):
        raw = scope.strip()
        if not raw:
            return {}
        try:
            parsed = json.loads(raw)
        except (TypeError, ValueError):
            parsed = {}
            current_key = None
            for part in re.split(r"[;,]", raw):
                piece = part.strip()
                if not piece:
                    continue
                if "=" not in piece:
                    if current_key and parsed.get(current_key) not in (None, ""):
                        existing = parsed[current_key]
                        values = list(existing) if isinstance(existing, list) else [existing]
                        values.append(piece)
                        parsed[current_key] = values
                        continue
                    if strict:
                        raise KnowledgeError(error_code, f"invalid scope syntax: {scope!r}", exit_code=2)
                    return {}
                key, value = piece.split("=", 1)
                key, value = key.strip(), value.strip()
                if not key:
                    if strict:
                        raise KnowledgeError(error_code, f"invalid scope syntax: {scope!r}", exit_code=2)
                    return {}
                parsed[key] = value
                current_key = key
            if not parsed and strict:
                raise KnowledgeError(error_code, f"invalid scope syntax: {scope!r}", exit_code=2)
        if not isinstance(parsed, dict):
            if strict:
                raise KnowledgeError(error_code, "scope must be a mapping or JSON object", exit_code=2)
            return {}
        scope = parsed
    elif not isinstance(scope, dict):
        if strict:
            raise KnowledgeError(error_code, "scope must be a mapping or JSON object", exit_code=2)
        return {}
    try:
        return normalize_scope(scope, gov=gov, strict=strict)
    except KnowledgeError as exc:
        if error_code != "scope.invalid" and exc.code == "scope.invalid":
            raise KnowledgeError(error_code, exc.message, hint=exc.hint, exit_code=exc.exit_code) from exc
        raise
