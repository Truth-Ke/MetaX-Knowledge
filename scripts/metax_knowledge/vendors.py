"""Declarative multi-vendor registry, isolation rules, and dynamic scope anchors.

All chip-vendor metadata (platform ownership, exclusive domains/technologies,
anchor tokens) is loaded from ``governance/registries/vendors.yaml``.  Core
indexing, query, governance, and scope-gate logic only talks to this module, so
a new chip vendor can be registered declaratively without code changes.
"""

from __future__ import annotations

import re
from typing import Any, Protocol, runtime_checkable

DEFAULT_SHARED_VENDOR = "shared"
ALL_VENDORS_SENTINEL = "all"
HARDWARE_BINDINGS = ("vendor_specific", "hardware_agnostic")
VENDORS_SCHEMA_VERSION = "metax-knowledge.vendors.v1"


def _never_match() -> re.Pattern[str]:
    return re.compile(r"(?!x)x")


def _compile_anchor_regex(tokens) -> re.Pattern[str]:
    """Compile vendor anchor tokens; non-ASCII tokens match inside CJK prose."""
    parts: list[str] = []
    seen: set[str] = set()
    for raw in tokens or []:
        tok = str(raw).strip()
        if not tok or tok.lower() in seen:
            continue
        seen.add(tok.lower())
        escaped = re.escape(tok)
        if tok.isascii():
            parts.append(rf"(?<![A-Za-z0-9_]){escaped}(?![A-Za-z0-9_])")
        else:
            parts.append(escaped)
    if not parts:
        return _never_match()
    return re.compile("|".join(parts), re.I)


def _norm_id(value: Any) -> str:
    return str(value).strip().lower() if value is not None else ""


def _norm_tokens(value: Any) -> tuple[str, ...]:
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, (list, tuple, set)):
        return ()
    return tuple(str(v).strip() for v in value if str(v).strip())


def default_vendor_registry(values: dict | None = None) -> dict:
    """Synthesize a minimal registry from values.yaml for isolated fixtures."""
    values = values if isinstance(values, dict) else {}
    configured = [_norm_id(v) for v in (values.get("vendors") or []) if _norm_id(v)]
    shared_vendor = DEFAULT_SHARED_VENDOR
    concrete = [v for v in configured if v != shared_vendor]
    default_vendor = _norm_id(values.get("default_vendor"))
    if not default_vendor or default_vendor == shared_vendor:
        default_vendor = concrete[0] if concrete else "metax"
    vendors: dict[str, dict] = {}
    for vid in concrete or [default_vendor]:
        is_default = vid == default_vendor
        vendors[vid] = {
            "display_name": vid,
            "platforms": list(values.get("platforms") or []) if is_default else [],
            "exclusive_domains": [vid] if is_default else [],
            "exclusive_technologies": (
                list(values.get("exclusive_technologies") or []) if is_default else []
            ),
            "sdks": list(values.get("sdks") or []) if is_default else [],
            "anchor_tokens": [],
        }
    bindings = list(values.get("hardware_bindings") or HARDWARE_BINDINGS)
    return {
        "schema_version": VENDORS_SCHEMA_VERSION,
        "default_vendor": default_vendor,
        "shared_vendor": shared_vendor,
        "hardware_bindings": bindings,
        "vendors": vendors,
    }


def _normalize_registry(raw: dict) -> dict:
    vendors_raw = raw.get("vendors") if isinstance(raw.get("vendors"), dict) else {}
    shared_vendor = _norm_id(raw.get("shared_vendor")) or DEFAULT_SHARED_VENDOR
    bindings = [str(b).strip() for b in (raw.get("hardware_bindings") or HARDWARE_BINDINGS) if str(b).strip()]
    vendors: dict[str, dict] = {}
    for vid, spec in vendors_raw.items():
        key = _norm_id(vid)
        if not key or key == shared_vendor or not isinstance(spec, dict):
            continue
        vendors[key] = spec
    default_vendor = _norm_id(raw.get("default_vendor"))
    if default_vendor not in vendors:
        default_vendor = next(iter(vendors), "metax")
    return {
        "schema_version": str(raw.get("schema_version") or VENDORS_SCHEMA_VERSION),
        "default_vendor": default_vendor,
        "shared_vendor": shared_vendor,
        "hardware_bindings": bindings or list(HARDWARE_BINDINGS),
        "vendors": vendors,
    }


def load_vendor_registry(gov: dict | None = None) -> dict:
    """Return the normalized vendor registry carried by a governance mapping."""
    if isinstance(gov, dict):
        raw = gov.get("vendors")
        if isinstance(raw, dict) and isinstance(raw.get("vendors"), dict):
            return _normalize_registry(raw)
        values = gov.get("values") if isinstance(gov.get("values"), dict) else {}
        return _normalize_registry(default_vendor_registry(values))
    return _normalize_registry(default_vendor_registry({}))


def registered_vendors(gov: dict | None = None) -> set[str]:
    """Concrete chip vendor IDs registered in vendors.yaml (shared excluded)."""
    return set(load_vendor_registry(gov)["vendors"])


def all_allowed_vendors(gov: dict | None = None) -> set[str]:
    registry = load_vendor_registry(gov)
    return set(registry["vendors"]) | {registry["shared_vendor"]}


def all_allowed_vendor_filters(gov: dict | None = None) -> set[str]:
    """Allowed values for query --vendor filter (includes 'all' cross-vendor sentinel)."""
    return all_allowed_vendors(gov) | {ALL_VENDORS_SENTINEL}


@runtime_checkable
class VendorKnowledgePlugin(Protocol):
    """Minimal vendor capability interface used by query/index/lint/scope gate."""

    vendor_id: str
    display_name: str
    platforms: tuple[str, ...]
    exclusive_domains: frozenset[str]
    exclusive_technologies: frozenset[str]

    def owns_platform(self, platform: str) -> bool: ...

    def anchor_regex(self) -> re.Pattern[str]: ...

    def matches_scope(
        self,
        card_vendor: str,
        card_binding: str,
        requested_vendor: str | None,
        *,
        include_shared: bool = True,
    ) -> bool: ...


class RegistryVendorPlugin:
    """Concrete plugin backed by one entry of governance/registries/vendors.yaml."""

    def __init__(self, vendor_id: str, spec: dict, *, shared_vendor: str = DEFAULT_SHARED_VENDOR):
        self.vendor_id = _norm_id(vendor_id)
        self.display_name = str(spec.get("display_name") or self.vendor_id)
        self.platforms = tuple(sorted({_norm_id(p) for p in (spec.get("platforms") or []) if _norm_id(p)}))
        self.exclusive_domains = frozenset(
            _norm_id(d) for d in (spec.get("exclusive_domains") or []) if _norm_id(d)
        )
        self.exclusive_technologies = frozenset(
            _norm_id(t) for t in (spec.get("exclusive_technologies") or []) if _norm_id(t)
        )
        self.sdks = _norm_tokens(spec.get("sdks"))
        self.anchor_tokens = _norm_tokens(spec.get("anchor_tokens"))
        self.shared_vendor = _norm_id(shared_vendor) or DEFAULT_SHARED_VENDOR
        tokens = list(self.anchor_tokens)
        tokens += list(self.platforms) + sorted(self.exclusive_domains) + sorted(self.exclusive_technologies)
        self._anchor_re = _compile_anchor_regex(tokens)

    def owns_platform(self, platform: str) -> bool:
        return _norm_id(platform) in self.platforms

    def anchor_regex(self) -> re.Pattern[str]:
        return self._anchor_re

    def matches_scope(
        self,
        card_vendor: str,
        card_binding: str,
        requested_vendor: str | None,
        *,
        include_shared: bool = True,
    ) -> bool:
        return vendor_matches(
            card_vendor,
            card_binding,
            requested_vendor=requested_vendor,
            include_shared=include_shared,
            shared_vendor=self.shared_vendor,
        )


def load_vendor_plugins(gov: dict | None = None) -> dict[str, RegistryVendorPlugin]:
    registry = load_vendor_registry(gov)
    shared = registry["shared_vendor"]
    return {
        vid: RegistryVendorPlugin(vid, spec, shared_vendor=shared)
        for vid, spec in registry["vendors"].items()
    }


def vendor_for_platform(platform: str | None, gov: dict | None = None) -> str | None:
    """Map a concrete platform to its owning vendor; any/unknown returns None."""
    if isinstance(platform, (list, tuple, set)):
        for item in platform:
            owner = vendor_for_platform(item, gov)
            if owner:
                return owner
        return None
    plat = _norm_id(platform)
    if not plat or plat in {"unknown", "any", "all", "none"}:
        return None
    for vid, plugin in load_vendor_plugins(gov).items():
        if plugin.owns_platform(plat):
            return vid
    return None


def exclusive_vendor_for_route(domain: str, technology: str, gov: dict | None = None) -> str | None:
    """Return the vendor owning an exclusive domain/technology route, if any."""
    dom, tech = _norm_id(domain), _norm_id(technology)
    plugins = load_vendor_plugins(gov)
    if dom:
        for vid, plugin in plugins.items():
            if dom in plugin.exclusive_domains:
                return vid
    if tech:
        for vid, plugin in plugins.items():
            if tech in plugin.exclusive_technologies:
                return vid
    return None


def _infer_vendor_from_card(fm: dict, domain: str, technology: str, gov: dict | None) -> str | None:
    route_vendor = exclusive_vendor_for_route(domain, technology, gov)
    if route_vendor:
        return route_vendor
    for platforms in (
        fm.get("platforms"),
        *((claim.get("scope") or {}).get("platforms") for claim in (fm.get("claims") or []) if isinstance(claim, dict)),
    ):
        if platforms is None:
            continue
        values = platforms if isinstance(platforms, (list, tuple, set)) else [platforms]
        for p in values:
            owner = vendor_for_platform(str(p), gov)
            if owner:
                return owner
    return None


def resolve_card_vendor(
    fm: dict,
    *,
    domain: str = "",
    technology: str = "",
    gov: dict | None = None,
) -> dict:
    """Resolve a card's ``vendor`` and ``hardware_binding`` with explicit priority."""
    registry = load_vendor_registry(gov)
    shared = registry["shared_vendor"]
    fm = fm if isinstance(fm, dict) else {}
    vendor = _norm_id(fm.get("vendor")) or None
    binding = _norm_id(fm.get("hardware_binding")) or None
    if vendor and binding:
        return {"vendor": vendor, "hardware_binding": binding}
    if vendor:
        return {
            "vendor": vendor,
            "hardware_binding": "hardware_agnostic" if vendor == shared else "vendor_specific",
        }
    inferred = _infer_vendor_from_card(fm, domain, technology, gov)
    if binding:
        if binding == "hardware_agnostic":
            return {"vendor": shared, "hardware_binding": binding}
        return {"vendor": inferred or registry["default_vendor"], "hardware_binding": binding}
    if inferred:
        return {"vendor": inferred, "hardware_binding": "vendor_specific"}
    return {"vendor": shared, "hardware_binding": "hardware_agnostic"}


def vendor_matches(
    card_vendor: str,
    card_binding: str,
    *,
    requested_vendor: str | None = None,
    hardware_binding_filter: str | None = None,
    include_shared: bool = True,
    shared_vendor: str = DEFAULT_SHARED_VENDOR,
) -> bool:
    """Strict vendor isolation: another vendor's vendor_specific card never matches."""
    shared = _norm_id(shared_vendor) or DEFAULT_SHARED_VENDOR
    cv = _norm_id(card_vendor)
    cb = _norm_id(card_binding)
    if hardware_binding_filter:
        if cb != _norm_id(hardware_binding_filter):
            return False
    if requested_vendor is None:
        return True
    rv = _norm_id(requested_vendor)
    if rv == shared:
        return cv == shared
    if cv == rv:
        return True
    if cv == shared and cb == "hardware_agnostic" and include_shared:
        return True
    return False


def resolve_effective_vendor(
    *,
    vendor: str | None = None,
    platform: str | list[str] | tuple[str, ...] | set[str] | None = None,
    domain: str | None = None,
    technology: str | None = None,
    hardware_binding: str | None = None,
    gov: dict | None = None,
    default_to_primary: bool = True,
) -> str | None:
    """Resolve the active vendor scope for queries (defaulting to primary vendor 'metax').

    Priority:
      1. Explicit ``vendor``: ``'all'`` returns ``None`` (cross-vendor view);
         any concrete vendor or ``'shared'`` is returned normalized.
      2. Explicit ``platform`` (single or sequence): if all concrete platforms
         belong to one registered vendor, returns that vendor; if mixed vendors,
         returns ``None`` so platform filtering resolves the intersection.
      3. Exclusive ``domain`` / ``technology`` route (e.g. ``--domain ascend``):
         returns the route-owning vendor.
      4. Default fallback when ``default_to_primary=True``: returns
         ``default_vendor`` (``'metax'``) unless ``hardware_binding`` is
         ``'hardware_agnostic'`` (which already restricts to shared cards).
    """
    v_norm = _norm_id(vendor)
    if v_norm:
        return None if v_norm == ALL_VENDORS_SENTINEL else v_norm
    if platform is not None:
        items = list(platform) if isinstance(platform, (list, tuple, set)) else [platform]
        owners = sorted({
            owner
            for item in items
            if (owner := vendor_for_platform(str(item), gov)) is not None
        })
        if len(owners) == 1:
            return owners[0]
        if len(owners) > 1:
            return None
    if domain or technology:
        route_owner = exclusive_vendor_for_route(str(domain or ""), str(technology or ""), gov)
        if route_owner:
            return route_owner
    if not default_to_primary:
        return None
    if _norm_id(hardware_binding) == "hardware_agnostic":
        return None
    return load_vendor_registry(gov)["default_vendor"]


def dynamic_vendor_anchor_regex(gov: dict | None = None) -> re.Pattern[str]:
    """Combined anchor regex for every registered vendor's configured tokens."""
    patterns = []
    for plugin in load_vendor_plugins(gov).values():
        pattern = plugin.anchor_regex().pattern
        if pattern != _never_match().pattern:
            patterns.append(pattern)
    if not patterns:
        return _never_match()
    return re.compile("|".join(f"(?:{p})" for p in patterns), re.I)
