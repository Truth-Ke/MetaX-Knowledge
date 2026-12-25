"""Canonical scope parsing/normalization shared by events, evidence, online and curation."""

from __future__ import annotations

import json
import re

from .loader import REPO_ROOT, KnowledgeError, load_governance, normalize_branch
from .vendors import load_vendor_registry, vendor_for_platform

SCOPE_FIELDS = ("platform", "sdk", "framework", "branch")
QUERY_SCOPE_DIMS = ("platform", "sdk", "framework", "branch", "commit", "vendor")
ALLOWED_SCOPE_DIMS = ("platform", "sdk", "framework", "branch", "workload", "commit", "vendor")
GENERIC_SCOPE_VALUES = ("", "unknown", "any", "all", "none")
WILDCARD_SCOPE_DIMS = frozenset({"platform", "framework", "sdk"})
STRICT_SCOPE_KINDS = frozenset({"optimization", "hardware_fact"})
STRICT_SCOPE_FIELDS = frozenset({"framework", "branch"})
_QUERY_KEY_ALIASES = {
    "platform": ("platform", "platforms", "chip", "chips"),
    "sdk": ("sdk", "sdks"),
    "framework": ("framework", "frameworks"),
    "branch": ("branch", "branches"),
    "commit": ("commit", "commits"),
    "vendor": ("vendor", "vendors"),
}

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
    "vendor": "vendor",
    "vendors": "vendor",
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


def _evaluate_vendor_isolation(
    source: dict[str, list[str]],
    query_norm: dict[str, list[str]],
    *,
    gov: dict | None = None,
) -> dict | None:
    """Detect conflicting vendor ownership; absence of vendor metadata is not a conflict."""
    explicit = bool(query_norm.get("vendor"))
    requested_vendors: list[str] = []
    if explicit:
        requested_vendors = list(query_norm["vendor"])
    elif query_norm.get("platform"):
        mapped = sorted({
            v for v in (vendor_for_platform(p, gov) for p in query_norm["platform"]) if v
        })
        if len(mapped) == 1:
            requested_vendors = mapped
    if not requested_vendors:
        return None
    requested = requested_vendors[0]
    shared_vendor = load_vendor_registry(gov)["shared_vendor"]
    source_vendors = [
        v for v in (source.get("vendor") or []) if v and v not in GENERIC_SCOPE_VALUES
    ]
    source_platforms = [
        p for p in (source.get("platform") or []) if p and p not in GENERIC_SCOPE_VALUES
    ]
    platform_vendors = sorted({
        v for v in (vendor_for_platform(p, gov) for p in source_platforms) if v
    })
    conflict_source = None
    if source_vendors:
        sv = source_vendors[0]
        if requested == shared_vendor:
            if sv != shared_vendor:
                conflict_source = sv
        elif sv != shared_vendor and sv != requested:
            conflict_source = sv
    if conflict_source is None:
        for pv in platform_vendors:
            if requested == shared_vendor or pv != requested:
                conflict_source = pv
                break
    return {
        "explicit": explicit,
        "requested": requested,
        "source_vendor": conflict_source,
        "source": ",".join(source_vendors + platform_vendors) or "unknown",
    }


def evaluate_scope_states(
    source_scope,
    query_scope: dict,
    *,
    gov: dict | None = None,
    dims: tuple[str, ...] | None = None,
    allow_approximate: bool = False,
    contribution_kind: str | None = None,
) -> dict:
    """Evaluate one source scope against explicit query filters as match/conflict/unknown.

    Supports ``platform``, ``sdk``, ``framework``, ``branch`` and ``commit``
    identically.  A dimension is:

    * ``match`` when the source explicitly covers the requested value (or carries
      a wildcard ``any``/``agnostic`` for platform/framework/sdk, or a commit
      prefix overlap);
    * ``conflict`` when the source declares concrete values that exclude the
      request;
    * ``unknown`` when the source is missing, ``unknown`` or only generic
      (``all``/``none``, plus ``any`` for non-wildcard dimensions).

    The overall state is ``conflict`` if any dimension conflicts, else
    ``unknown`` if any requested dimension is unknown, else ``match``.
    """
    allowed_dims = tuple(dims or QUERY_SCOPE_DIMS)
    source = scope_values(source_scope, gov=gov, dims=allowed_dims)
    query_norm = scope_values(query_scope, gov=gov, dims=allowed_dims)
    dimensions: dict[str, dict] = {}
    difference: dict[str, dict] = {}
    missing: list[str] = []
    exact_hits = 0
    checks = 0
    for dim in allowed_dims:
        if dim == "vendor" or dim not in query_norm:
            continue
        checks += 1
        raw_requested = None
        for key in _QUERY_KEY_ALIASES.get(dim, (dim,)):
            if key in query_scope:
                raw_requested = query_scope.get(key)
                break
        if raw_requested is None:
            raw_requested = ",".join(query_norm[dim])
        target_vals = query_norm[dim]
        source_vals = source.get(dim, [])
        text_vals = [v for v in source_vals if v]
        state = "match"
        wildcard = False
        if not text_vals or any(v == "unknown" for v in text_vals):
            state = "unknown"
        elif all(v in {"", "unknown", "all", "none"} for v in text_vals):
            state = "unknown"
        elif dim in WILDCARD_SCOPE_DIMS and any(v in {"any", "agnostic"} for v in text_vals):
            wildcard = True
        elif dim not in WILDCARD_SCOPE_DIMS and any(v == "any" for v in text_vals):
            state = "unknown"
        elif dim == "commit":
            if not any(
                str(s) and (str(s).startswith(str(t)) or str(t).startswith(str(s)))
                for s in text_vals
                for t in target_vals
            ):
                state = "conflict"
        else:
            if not any(t in text_vals for t in target_vals):
                state = "conflict"
        if state == "unknown":
            missing.append(dim)
        elif state == "conflict":
            difference[dim] = {
                "requested": str(raw_requested),
                "source": ",".join(sorted(set(text_vals))),
            }
        else:
            exact_hits += 1
        dimensions[dim] = {
            "state": state,
            "requested": str(raw_requested),
            "source": text_vals,
            "exact": state == "match" and not wildcard,
            "wildcard": wildcard,
        }
    if "vendor" in allowed_dims:
        vendor_eval = _evaluate_vendor_isolation(source, query_norm, gov=gov)
        if vendor_eval is not None:
            conflict = vendor_eval["source_vendor"] is not None
            if vendor_eval["explicit"]:
                checks += 1
            state = "conflict" if conflict else "match"
            dimensions["vendor"] = {
                "state": state,
                "requested": vendor_eval["requested"],
                "source": [vendor_eval["source"]] if conflict else list(source.get("vendor") or []),
                "exact": state == "match" and vendor_eval["explicit"],
                "wildcard": False,
            }
            if conflict:
                difference["vendor"] = {
                    "requested": vendor_eval["requested"],
                    "source": vendor_eval["source"],
                }
            elif vendor_eval["explicit"]:
                exact_hits += 1
    if difference:
        overall = "conflict"
    elif missing:
        overall = "unknown"
    else:
        overall = "match"
    return {
        "state": overall,
        "dimensions": dimensions,
        "difference": difference,
        "missing": missing,
        "exact_hits": exact_hits,
        "checks": checks,
        "matched": overall == "match",
        "allow_approximate": bool(allow_approximate),
        "contribution_kind": contribution_kind,
    }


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
    strict_kind = str(contribution_kind or "").strip().lower() in STRICT_SCOPE_KINDS
    states = evaluate_scope_states(
        source_scope,
        query_scope,
        gov=gov,
        dims=QUERY_SCOPE_DIMS,
        allow_approximate=allow_approximate,
        contribution_kind=contribution_kind,
    )
    missing: list[str] = []
    exact_hits = 0
    for dim in QUERY_SCOPE_DIMS:
        detail = states["dimensions"].get(dim)
        if not detail:
            continue
        if detail["state"] == "unknown":
            missing.append(dim)
            if not allow_approximate and (strict_kind or dim in STRICT_SCOPE_FIELDS):
                return False, "generic", {}, missing, exact_hits
            continue
        if detail["state"] == "match":
            exact_hits += 1
    difference = states["difference"]
    if difference and not allow_approximate:
        return False, "cross_scope", difference, missing, exact_hits
    checks = states["checks"]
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
