#!/usr/bin/env python3
"""Query a MetaX-Knowledge root with the cannbot-knowledge Query CLI contract.

Supports discover and search with the common public flags. Search defaults to
stable cards; draft cards require an explicit --status draft opt-in.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import yaml

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import compat  # noqa: E402
from metax_knowledge.loader import KnowledgeError, normalize_branch  # noqa: E402
from metax_knowledge.textmatch import QueryPlan, score_fields  # noqa: E402

SEARCH_SCHEMA = "knowledge-search.v5"
BILINGUAL_SEARCH_SCHEMA = "knowledge-search.v6"
RECEIPT_SCHEMA = "cannbot-knowledge-search.v3"
FILTER_FIELDS = (
    "domain",
    "technology",
    "profile",
    "task",
    "tags",
    "platforms",
    "include_unlocated",
    "include_shared",
    "source_technology",
    "target_technology",
    "status",
)

sys.dont_write_bytecode = True


class QueryArgumentParser(argparse.ArgumentParser):
    """Route CLI syntax errors through the query error contract."""

    def error(self, message: str) -> None:
        raise ValueError(message)


def load_governance(root: Path) -> tuple[dict[str, Any], list[dict], set[str]]:
    values = yaml.safe_load(
        (root / "governance/registries/values.yaml").read_text(encoding="utf-8")
    )
    routes_doc = yaml.safe_load(
        (root / "governance/registries/routes.yaml").read_text(encoding="utf-8")
    )
    profiles_doc = yaml.safe_load(
        (root / "governance/profiles/cards.yaml").read_text(encoding="utf-8")
    )
    if not isinstance(values, dict) or not isinstance(routes_doc, dict) or not isinstance(profiles_doc, dict):
        raise ValueError("governance registries and profiles must be mappings")
    routes = routes_doc.get("routes")
    profiles = profiles_doc.get("profiles")
    if not isinstance(routes, list) or not isinstance(profiles, dict):
        raise ValueError("routes.yaml must define routes and cards.yaml profiles")
    return values, routes, set(profiles)


def verification_events(metadata: dict[str, Any]) -> list[dict[str, Any]]:
    value = metadata.get("verified")
    if isinstance(value, dict):
        return [value]
    if isinstance(value, list):
        return [event for event in value if isinstance(event, dict)]
    return []


def trust_tier(metadata: dict[str, Any]) -> str:
    events = verification_events(metadata)
    if any(str(event.get("by", "")).startswith("human:") for event in events):
        return "human-reviewed"
    if events:
        return "machine-confirmed"
    return "unverified"


def task_tag(value: str | None) -> str | None:
    if not value:
        return None
    if not str(value).strip():
        raise ValueError("task must not be empty")
    return value if value.startswith("task.") else f"task.{value}"


def apply_default_platform(args: argparse.Namespace) -> None:
    if (
        args.command != "search"
        or args.platform
        or args.include_unlocated
        or args.technology == "platforms"
    ):
        return
    configured = compat.configured_platform()
    if configured:
        args.platform = [configured]


def validate_filters(
    values: dict[str, Any],
    routes: list[dict],
    profiles: set[str],
    args: argparse.Namespace,
    *,
    scope_has_platforms: bool = False,
) -> None:
    domains = {str(r.get("domain")) for r in routes if isinstance(r, dict)}
    technologies = {str(r.get("technology")) for r in routes if isinstance(r, dict)}
    if args.domain and args.domain not in domains:
        raise ValueError(f"unknown domain: {args.domain}")
    route_keys = technologies | {"platforms"}
    if args.technology and args.technology not in route_keys:
        raise ValueError(f"unknown technology or scope: {args.technology}")
    if args.include_shared and args.technology not in technologies:
        raise ValueError("--include-shared requires a concrete technology")
    if args.source_technology and args.source_technology not in technologies:
        raise ValueError(f"unknown source technology: {args.source_technology}")
    if args.target_technology and args.target_technology not in technologies:
        raise ValueError(f"unknown target technology: {args.target_technology}")
    if args.card_type and args.card_type not in profiles:
        raise ValueError(f"unknown knowledge type: {args.card_type}")
    platforms = {str(value).lower() for value in (values.get("platforms") or [])}
    allowed_platforms = platforms | {"agnostic"}
    unknown_platforms = sorted(set(args.platform) - allowed_platforms)
    if unknown_platforms:
        valid_ids = ", ".join(sorted(platforms))
        raise ValueError(
            f"unknown platforms: {', '.join(unknown_platforms)} "
            f"(valid IDs: {valid_ids}; omit --platform to use "
            "CANNBOT_KNOWLEDGE_PLATFORM when configured)"
        )
    if args.include_unlocated and args.platform:
        raise ValueError("--include-unlocated cannot be combined with --platform")
    if args.include_unlocated and args.status not in {"draft", "all"}:
        raise ValueError("--include-unlocated requires --status draft or all")
    all_platforms = getattr(args, "all_platforms", False)
    if all_platforms and args.domain != "runtime":
        raise ValueError("--all-platforms requires --domain runtime")
    if all_platforms and args.platform:
        raise ValueError("--all-platforms cannot override an explicit or project default platform")
    if all_platforms and args.include_unlocated:
        raise ValueError("--all-platforms cannot be combined with --include-unlocated")
    platform_identification = args.technology == "platforms"
    if (
        not args.platform
        and not args.include_unlocated
        and not platform_identification
        and not all_platforms
        and not scope_has_platforms
    ):
        raise ValueError(
            "platform is required; determine a target platform, use the platforms scope "
            "for identification, or explicitly request draft --include-unlocated cards"
        )


SUPPORTED_SCOPE_KEYS = {"platform", "platforms", "framework", "frame", "branch", "sdk", "commit"}


def _normalize_value_list(value, field: str) -> list[str]:
    if isinstance(value, str):
        value = value.strip()
        if not value:
            raise ValueError(f"{field} must not be empty")
        return [value]
    if isinstance(value, list):
        out = []
        for item in value:
            if not isinstance(item, str) or not item.strip():
                raise ValueError(f"{field} must contain non-empty strings")
            out.append(item.strip())
        if not out:
            raise ValueError(f"{field} must not be empty")
        return out
    raise ValueError(f"{field} must be a string or list of strings")


def _collect_scope_keys(value: Any) -> set[str]:
    keys: set[str] = set()
    if isinstance(value, dict):
        for key, item in value.items():
            keys.add(str(key))
            keys.update(_collect_scope_keys(item))
    elif isinstance(value, list):
        for item in value:
            keys.update(_collect_scope_keys(item))
    return keys


def normalize_scope(
    raw: Any, values: dict[str, Any], *, source: str = "scope"
) -> tuple[dict[str, Any], dict[str, Any]]:
    if not isinstance(raw, dict):
        raise ValueError(f"{source} must contain a mapping object")
    unsupported = sorted(_collect_scope_keys(raw) - SUPPORTED_SCOPE_KEYS)
    if unsupported:
        raise ValueError(
            "unsupported scope dimension(s): "
            + ", ".join(unsupported)
            + "; supported MetaX dimensions: branch, commit, framework, platforms, sdk"
        )
    normalized: dict[str, Any] = {}
    constraints: dict[str, Any] = {}
    platforms: list[str] = []
    if "platform" in raw and "platforms" in raw:
        raise ValueError("scope must use only one of platform/platforms")
    if "platforms" in raw:
        platforms = _normalize_value_list(raw["platforms"], "scope.platforms")
    elif "platform" in raw:
        platforms = _normalize_value_list(raw["platform"], "scope.platform")
    if platforms:
        allowed = {str(value).lower() for value in (values.get("platforms") or [])} | {"agnostic"}
        normalized_platforms = []
        for value in platforms:
            lowered = value.lower()
            if lowered not in allowed:
                valid_ids = ", ".join(sorted(allowed - {"agnostic"}))
                raise ValueError(f"unknown platform: {value} (valid IDs: {valid_ids})")
            if lowered not in normalized_platforms:
                normalized_platforms.append(lowered)
        normalized["platforms"] = normalized_platforms
        constraints["platforms"] = set(normalized_platforms)
    if "framework" in raw and "frame" in raw:
        raise ValueError("scope must use only one of framework/frame")
    framework_value = raw.get("framework", raw.get("frame"))
    if framework_value is not None:
        if not isinstance(framework_value, str) or not framework_value.strip():
            raise ValueError("scope.framework must be a non-empty string")
        framework = framework_value.strip().lower()
        allowed_frameworks = {
            str(value).lower()
            for value in (values.get("frameworks") or [])
            if str(value) != "none"
        }
        if framework not in allowed_frameworks:
            raise ValueError(
                f"unknown framework: {framework_value} (valid IDs: {', '.join(sorted(allowed_frameworks))})"
            )
        normalized["framework"] = framework
        constraints["framework"] = framework
    if "branch" in raw:
        branch_value = raw["branch"]
        if not isinstance(branch_value, str) or not branch_value.strip():
            raise ValueError("scope.branch must be a non-empty string")
        try:
            branch = normalize_branch(branch_value.strip(), {"values": values})
        except KnowledgeError as exc:
            raise ValueError(f"unknown branch: {branch_value}") from exc
        normalized["branch"] = branch
        constraints["branch"] = branch
    if "sdk" in raw:
        sdk_value = raw["sdk"]
        sdks = _normalize_value_list(sdk_value, "scope.sdk")
        allowed_sdks = {str(value).lower() for value in (values.get("sdks") or [])}
        for value in sdks:
            if value.lower() not in allowed_sdks:
                raise ValueError(
                    f"unknown sdk: {value} (valid IDs: {', '.join(sorted(values.get('sdks') or []))})"
                )
        lowered = [value.lower() for value in sdks]
        normalized["sdk"] = lowered if isinstance(sdk_value, list) else lowered[0]
        constraints["sdks"] = lowered
    if "commit" in raw:
        commit_value = raw["commit"]
        if not isinstance(commit_value, str) or not re.match(r"^[0-9a-fA-F]{7,40}$", commit_value.strip()):
            raise ValueError(f"invalid commit filter: {commit_value}")
        commit = commit_value.strip().lower()
        normalized["commit"] = commit
        constraints["commit"] = commit
    if not normalized:
        raise ValueError(
            "scope must define at least one supported MetaX dimension: "
            "branch, commit, framework, platforms, sdk"
        )
    return normalized, constraints


def load_scope_args(args: argparse.Namespace, values: dict[str, Any]):
    raw_json = getattr(args, "scope_json", None)
    scope_file = getattr(args, "scope_file", None)
    if raw_json is None and scope_file is None:
        return None, None
    if raw_json is not None:
        try:
            raw = yaml.safe_load(raw_json)
        except yaml.YAMLError as exc:
            raise ValueError(f"invalid --scope-json: {exc}") from exc
        return normalize_scope(raw, values, source="--scope-json")
    try:
        text = Path(scope_file).read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"cannot read --scope-file {scope_file}: {exc}") from exc
    try:
        raw = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise ValueError(f"invalid --scope-file {scope_file}: {exc}") from exc
    return normalize_scope(raw, values, source=f"--scope-file {scope_file}")


def _claim_platform_values(value) -> set[str]:
    if value is None:
        return set()
    if isinstance(value, list):
        values = {str(item).strip().lower() for item in value if str(item).strip()}
    else:
        values = {str(value).strip().lower()} if str(value).strip() else set()
    return values


def _claim_platforms_match(claim_platforms: set[str], required: set[str]) -> bool:
    if "unknown" in claim_platforms or not claim_platforms:
        return False
    if "any" in claim_platforms or "agnostic" in claim_platforms:
        return True
    return set(required).issubset(claim_platforms)


def claim_scope_matches(
    scope: dict,
    constraints: dict[str, Any],
    values: dict[str, Any],
    *,
    include_platform: bool = True,
) -> bool:
    if include_platform and constraints.get("platforms"):
        if not _claim_platforms_match(
            _claim_platform_values(scope.get("platforms")), constraints["platforms"]
        ):
            return False
    if constraints.get("framework"):
        framework = scope.get("framework")
        if not framework or str(framework).strip().lower() == "unknown":
            return False
        framework_lower = str(framework).strip().lower()
        if framework_lower != "any" and framework_lower != constraints["framework"]:
            return False
    if constraints.get("branch"):
        branch = scope.get("branch")
        if not branch or str(branch).strip().lower() in ("unknown", "any"):
            return False
        try:
            normalized = normalize_branch(str(branch).strip(), {"values": values})
        except KnowledgeError:
            return False
        if normalized != constraints["branch"]:
            return False
    if constraints.get("sdks"):
        sdk = scope.get("sdk")
        if not sdk:
            return False
        sdk_values = {
            str(value).strip().lower()
            for value in (sdk if isinstance(sdk, list) else [sdk])
            if str(value).strip()
        }
        if "any" not in sdk_values and not all(
            required in sdk_values for required in constraints["sdks"]
        ):
            return False
    if constraints.get("commit"):
        commit = str(scope.get("commit") or "").strip().lower()
        if not commit:
            return False
        required = constraints["commit"]
        if not (commit.startswith(required) or required.startswith(commit)):
            return False
    return True


def _card_scopes(card: dict) -> list[tuple[str | None, dict]]:
    metadata = card["fm"]
    claims = metadata.get("claims") or []
    if claims:
        scopes = []
        for claim in claims:
            if not isinstance(claim, dict):
                continue
            scope = claim.get("scope")
            scopes.append((claim.get("id"), scope if isinstance(scope, dict) else {}))
        return scopes
    pseudo: dict[str, Any] = {}
    top_scope = metadata.get("scope")
    if isinstance(top_scope, dict):
        pseudo.update(top_scope)
    if "platforms" not in pseudo and "platforms" in metadata:
        pseudo["platforms"] = metadata.get("platforms")
    for key in ("framework", "branch", "sdk", "commit"):
        if key in metadata and key not in pseudo:
            pseudo[key] = metadata[key]
    return [(None, pseudo)]


def card_claim_matches(
    card: dict,
    constraints: dict[str, Any],
    values: dict[str, Any],
    *,
    include_platform: bool,
) -> bool:
    return any(
        claim_scope_matches(scope, constraints, values, include_platform=include_platform)
        for _, scope in _card_scopes(card)
    )


def card_matching_claim_ids(
    card: dict,
    constraints: dict[str, Any],
    values: dict[str, Any],
    *,
    include_platform: bool,
) -> list[str]:
    return sorted(
        str(claim_id)
        for claim_id, scope in _card_scopes(card)
        if claim_id is not None
        and claim_scope_matches(scope, constraints, values, include_platform=include_platform)
    )


def _card_located(card: dict) -> bool:
    for _, scope in _card_scopes(card):
        claim_platforms = _claim_platform_values(scope.get("platforms"))
        if claim_platforms and "unknown" not in claim_platforms:
            return True
    return False


def base_matches(
    card: dict,
    args: argparse.Namespace,
    mapped_task: str | None,
    selected_route_domains: set[str],
) -> bool:
    metadata = card["fm"]
    if args.status != "all" and metadata.get("status") != args.status:
        return False
    if args.domain and card["domain"] != args.domain:
        return False
    if args.technology:
        route_matches = card["technology"] == args.technology
        shared_matches = (
            args.include_shared
            and card["technology"] == "shared"
            and card["domain"] in selected_route_domains
            and (
                card["profile"] != "interoperability"
                or args.technology
                in {
                    metadata.get("source_technology"),
                    metadata.get("target_technology"),
                }
            )
        )
        if not route_matches and not shared_matches:
            return False
    if args.card_type and card["profile"] != args.card_type:
        return False
    card_tags = set(metadata.get("tags") or [])
    required_tags = set(args.tag or [])
    if mapped_task:
        required_tags.add(mapped_task)
    if not required_tags.issubset(card_tags):
        return False
    if args.source_technology and metadata.get("source_technology") != args.source_technology:
        return False
    if args.target_technology and metadata.get("target_technology") != args.target_technology:
        return False
    return True


def platform_eligible(card: dict, args: argparse.Namespace, values: dict[str, Any]) -> bool:
    if args.include_unlocated:
        if card["profile"] == "glossaries":
            return False
        return not _card_located(card)
    if args.platform and card["profile"] != "glossaries":
        return card_claim_matches(
            card,
            {"platforms": set(args.platform)},
            values,
            include_platform=True,
        )
    if getattr(args, "all_platforms", False) and card["profile"] != "glossaries":
        return _card_located(card)
    return True


class CardText:
    __slots__ = (
        "title", "description", "tags", "aliases", "body", "search_text",
        "stats_text", "view", "_fields",
    )

    def __init__(self, card: dict):
        metadata = card["fm"]
        self.title = str(metadata.get("title", ""))
        self.description = str(metadata.get("description", ""))
        tag_values = [str(value) for value in (metadata.get("tags") or [])]
        alias_values = [str(value) for value in (metadata.get("aliases") or [])]
        constraint_values = [str(value) for value in (metadata.get("constraints") or [])]
        symbols = [str(value) for value in (metadata.get("public_api") or [])]
        for contract in metadata.get("contracts") or []:
            if isinstance(contract, dict) and contract.get("operator"):
                symbols.append(str(contract["operator"]))
        for variant in metadata.get("variants") or []:
            if isinstance(variant, dict):
                symbol = variant.get("id") or variant.get("variant_id")
                if symbol:
                    symbols.append(str(symbol))
        for claim in metadata.get("claims") or []:
            if isinstance(claim, dict) and claim.get("id"):
                symbols.append(str(claim["id"]))
        self.tags = " ".join(tag_values)
        self.aliases = " ".join(alias_values)
        self.body = card["body"].strip()
        self.search_text = "\n".join(
            (self.title, self.description, self.tags, self.aliases, self.body)
        ).lower()
        self.view = {
            "symbol": "\n".join(value.lower() for value in symbols),
            "alias_exact": "\n".join(value.lower() for value in alias_values),
            "alias": self.aliases.lower(),
            "title": self.title.lower(),
            "description": self.description.lower(),
            "tags": self.tags.lower(),
            "constraints": " ".join(constraint_values).lower(),
            "body": self.body.lower(),
            "id": str(card["id"]).lower(),
        }
        self.stats_text = "\n".join(
            value for value in (self.search_text, *self.view.values()) if value
        )
        self._fields = None

    @property
    def fields(self):
        if self._fields is None:
            self._fields = (
                compat.token_counts_v3(self.title),
                compat.token_counts_v3(self.description),
                compat.token_counts_v3(self.tags),
                compat.token_counts_v3(self.aliases),
                compat.token_counts_v3(self.body),
            )
        return self._fields


def score_text(card: dict, text: CardText, normalized_query: str) -> float:
    plan = QueryPlan(normalized_query, [text.stats_text])
    score, _ = score_fields(plan, text.view)
    return score


def score_literal(card: dict, text: CardText, normalized_query: str) -> float:
    if not normalized_query or normalized_query not in text.search_text:
        return 0.0
    title = text.title.lower()
    if title == normalized_query:
        return 12.0
    if normalized_query in title:
        return 8.0
    if normalized_query in text.description.lower():
        return 4.0
    if normalized_query in text.body.lower():
        return 1.0
    return 0.5


def rank_cards(
    eligible: dict[str, dict],
    text_cache: dict[str, CardText],
    normalized_query: str,
    args: argparse.Namespace,
    *,
    raw_query: str | None = None,
) -> list[tuple[float, dict]]:
    plan = None
    if args.match != "literal":
        corpus_texts = [text_cache[cid].stats_text for cid in eligible]
        plan = QueryPlan(raw_query if raw_query is not None else normalized_query, corpus_texts)
    ranked: list[tuple[float, dict]] = []
    for cid, card in eligible.items():
        text = text_cache[cid]
        if args.match == "literal":
            score = score_literal(card, text, normalized_query)
        else:
            score, _ = score_fields(plan, text.view)
        if score <= 0:
            continue
        tier = trust_tier(card["fm"])
        if tier == "unverified":
            score *= 0.8
        elif tier == "machine-confirmed":
            score *= 0.9
        ranked.append((score, card))
    ranked.sort(key=lambda item: (-item[0], item[1]["id"]))
    return ranked


def bilingual_rank_fusion(
    ranked_original: list[tuple[float, dict]],
    ranked_alt: list[tuple[float, dict]],
) -> list[dict[str, Any]]:
    details: dict[str, dict[str, Any]] = {}
    for leg, ranked in (("original", ranked_original), ("alt", ranked_alt)):
        for position, (score, card) in enumerate(ranked, start=1):
            entry = details.setdefault(
                card["id"], {"card": card, "ranks": {}, "scores": {}}
            )
            entry["ranks"][leg] = position
            entry["scores"][leg] = score
    ordered: list[dict[str, Any]] = []
    included: set[str] = set()
    for position in range(max(len(ranked_original), len(ranked_alt))):
        for ranked in (ranked_original, ranked_alt):
            if position >= len(ranked):
                continue
            card = ranked[position][1]
            if card["id"] in included:
                continue
            included.add(card["id"])
            ordered.append(details[card["id"]])
    return ordered


def result_entry(
    rank: int,
    score: float,
    card: dict,
    root: Path,
    args: argparse.Namespace,
) -> dict[str, Any]:
    metadata = card["fm"]
    local_path = root / card["rel_path"]
    try:
        card_lines = len(local_path.read_text(encoding="utf-8").splitlines())
    except OSError:
        card_lines = len(card["body"].splitlines()) + 2
    result = {
        "rank": rank,
        "score": round(score, 3),
        "match_basis": args.match,
        "path": card["id"],
        "local_path": str(local_path),
        "card_lines": card_lines,
        "card_sha256": card["sha256"],
        "title": metadata.get("title"),
        "description": metadata.get("description"),
        "domain": card["domain"],
        "technology": card["technology"],
        "type": metadata.get("type"),
        "profile": card["profile"],
        "status": metadata.get("status"),
        "local_only": metadata.get("local_only") is True,
        "distribution_scope": (
            "local_only" if metadata.get("local_only") is True else "normal"
        ),
        "trust_tier": trust_tier(metadata),
        "platforms": metadata.get("platforms"),
        "tags": metadata.get("tags"),
        "sources": list(metadata.get("sources") or [])[:2],
        "created_at": metadata.get("created_at"),
        "updated_at": metadata.get("updated_at"),
    }
    for field in (
        "cann_versions",
        "aliases",
        "verified",
        "source_technology",
        "target_technology",
        "replaced_by",
        "scope",
    ):
        if field in metadata:
            result[field] = metadata[field]
    if getattr(args, "_scope_enabled", False):
        result["scope_match"] = {
            "state": "match",
            "query_scope": args.scope,
            "matched_claim_ids": getattr(args, "_scope_claim_map", {}).get(card["id"], []),
        }
    return result


def request_payload(args: argparse.Namespace, mapped_task: str | None) -> dict[str, Any]:
    filters = {
        "domain": args.domain,
        "technology": args.technology,
        "profile": args.card_type,
        "task": mapped_task,
        "tags": args.tag,
        "platforms": args.platform,
        "include_unlocated": args.include_unlocated,
        "include_shared": args.include_shared,
        "source_technology": args.source_technology,
        "target_technology": args.target_technology,
        "status": args.status,
    }
    if getattr(args, "all_platforms", False):
        filters["all_platforms"] = True
    if getattr(args, "scope", None) is not None:
        filters["scope"] = args.scope
    payload = {
        "query": args.query,
        "decision": args.decision,
        "match": args.match,
        **filters,
        "filters": filters,
        "limit": args.limit,
    }
    alt_query = getattr(args, "alt_query", None)
    if alt_query is not None:
        payload["alt_query"] = alt_query
    return payload


def search_payload(
    root: Path,
    cards: list[dict],
    meta: dict[str, Any],
    args: argparse.Namespace,
) -> dict[str, Any]:
    args.platform = [platform.lower() for platform in args.platform]
    values, routes, profiles = load_governance(root)
    scope, scope_constraints = load_scope_args(args, values)
    validate_filters(
        values,
        routes,
        profiles,
        args,
        scope_has_platforms=bool((scope_constraints or {}).get("platforms")),
    )
    args.scope = scope
    args._scope_enabled = scope is not None
    mapped_task = task_tag(args.task)
    selected_route_domains = {
        str(route.get("domain"))
        for route in routes
        if isinstance(route, dict) and route.get("technology") == args.technology
    }
    full_scope_constraints = None
    full_include_platform = False
    if scope is not None:
        full_scope_constraints = dict(scope_constraints or {})
        if args.include_unlocated:
            full_scope_constraints["platforms"] = set()
        else:
            full_scope_constraints["platforms"] = set(args.platform) | set(
                (scope_constraints or {}).get("platforms") or []
            )
        full_include_platform = bool(full_scope_constraints.get("platforms"))
    eligible: dict[str, dict] = {}
    excluded_scope: list[dict[str, Any]] = []
    scope_claim_map: dict[str, list[str]] = {}
    for card in cards:
        if not base_matches(card, args, mapped_task, selected_route_domains):
            continue
        if not platform_eligible(card, args, values):
            continue
        if full_scope_constraints is not None:
            if not card_claim_matches(
                card,
                full_scope_constraints,
                values,
                include_platform=full_include_platform,
            ):
                excluded_scope.append(
                    {"path": card["id"], "reason": "no claim satisfies scope constraints"}
                )
                continue
            scope_claim_map[card["id"]] = card_matching_claim_ids(
                card,
                full_scope_constraints,
                values,
                include_platform=full_include_platform,
            )
        eligible[card["id"]] = card
    args._scope_claim_map = scope_claim_map
    excluded_scope.sort(key=lambda item: item["path"])
    normalized_query = args.query.lower().strip()
    if not normalized_query:
        raise ValueError("--query must not be empty")
    alt_query = getattr(args, "alt_query", None)
    bilingual = alt_query is not None
    if bilingual:
        normalized_alt = alt_query.lower().strip()
        if args.match != "text":
            raise ValueError(
                "--alt-query requires --match text; literal queries must not be rewritten"
            )
        if not normalized_alt:
            raise ValueError("--alt-query must not be empty")
        if normalized_alt == normalized_query:
            raise ValueError("--alt-query must differ from --query")
    text_cache = {cid: CardText(card) for cid, card in eligible.items()}
    results = []
    if bilingual:
        ranked_original = rank_cards(eligible, text_cache, normalized_query, args, raw_query=args.query)
        ranked_alt = rank_cards(eligible, text_cache, normalized_alt, args, raw_query=alt_query)
        fused = bilingual_rank_fusion(ranked_original, ranked_alt)[: args.limit]
        for rank, entry in enumerate(fused, start=1):
            card = entry["card"]
            best_leg = min(entry["ranks"], key=lambda leg: entry["ranks"][leg])
            result = result_entry(rank, entry["scores"][best_leg], card, root, args)
            result["bilingual"] = {
                "original_rank": entry["ranks"].get("original"),
                "alt_rank": entry["ranks"].get("alt"),
                "score_leg": best_leg,
                "original_score": (
                    round(entry["scores"]["original"], 3)
                    if "original" in entry["scores"] else None
                ),
                "alt_score": (
                    round(entry["scores"]["alt"], 3)
                    if "alt" in entry["scores"] else None
                ),
            }
            results.append(result)
    else:
        ranked = rank_cards(eligible, text_cache, normalized_query, args, raw_query=args.query)[: args.limit]
        for rank, (score, card) in enumerate(ranked, start=1):
            results.append(result_entry(rank, score, card, root, args))
    request = request_payload(args, mapped_task)
    provenance = compat.index_provenance(
        root, meta, include_current_repository=bool(args.receipt),
    )
    local_only_hit_ids = sorted(
        result["path"] for result in results if result.get("local_only")
    )
    warnings = (
        [f"{compat.LOCAL_ONLY_WARNING}: {', '.join(local_only_hit_ids)}"]
        if local_only_hit_ids else []
    )
    payload = {
        "schema_version": BILINGUAL_SEARCH_SCHEMA if bilingual else SEARCH_SCHEMA,
        "request_sha256": compat.canonical_json_sha256(request),
        "request": request,
        "query": args.query,
        "match": args.match,
        "filters": request["filters"],
        "limit": args.limit,
        "count": len(results),
        "index": provenance,
        "results": results,
        "hits": results,
        "local_only_hit_ids": local_only_hit_ids,
        "warnings": warnings,
    }
    if bilingual:
        payload["alt_query"] = alt_query
        payload["fusion"] = {
            "method": "rank-interleave",
            "order": ["original", "alt"],
            "original_hits": len(ranked_original),
            "alt_hits": len(ranked_alt),
        }
    if scope is not None:
        payload["scope_filter"] = {
            "enabled": True,
            "query_scope": scope,
            "excluded_count": len(excluded_scope),
            "excluded": excluded_scope,
        }
    return payload


def discover_payload(root: Path, cards: list[dict], meta: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema_version": "knowledge-discovery.v1",
        "root": str(root),
        "cards": len(cards),
        "domains": dict(sorted(Counter(card["domain"] for card in cards).items())),
        "technologies": dict(
            sorted(Counter(card["technology"] or "none" for card in cards).items())
        ),
        "types": dict(
            sorted(Counter(str(card["fm"].get("type")) for card in cards).items())
        ),
        "profiles": dict(sorted(Counter(card["profile"] for card in cards).items())),
        "statuses": dict(
            sorted(Counter(str(card["fm"].get("status")) for card in cards).items())
        ),
        "local_only_cards": sum(1 for card in cards if card["fm"].get("local_only") is True),
        "index": compat.index_provenance(root, meta),
    }


def discover(root: Path, cards: list[dict], meta: dict[str, Any], args) -> int:
    result = discover_payload(root, cards, meta)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"root: {result['root']}")
        print(f"cards: {result['cards']}")
        for key in ("domains", "technologies", "types", "profiles", "statuses"):
            print(
                f"{key}: "
                + ", ".join(f"{name}={count}" for name, count in result[key].items())
            )
        print(f"local_only_cards: {result['local_only_cards']}")
    return 0


def search(root: Path, cards: list[dict], meta: dict[str, Any], args) -> int:
    payload = search_payload(root, cards, meta, args)
    if args.receipt:
        provenance = payload["index"]
        repo_state = provenance["query_repository_state"]
        receipt = {
            "schema_version": RECEIPT_SCHEMA,
            "knowledge_root": str(root),
            "knowledge_commit": repo_state["commit"],
            "knowledge_dirty": repo_state["dirty"],
            "request": payload["request"],
            "request_sha256": payload["request_sha256"],
            "index": provenance,
            "result": payload,
        }
        compat.atomic_create_json(Path(args.receipt), receipt)
    results = payload["results"]
    if args.text:
        for hit in results:
            print(f"[{hit['rank']}] {compat.local_markdown_link(hit['title'], hit['local_path'])}")
            print(f"  path: {hit['path']}")
            print(f"  local_path: {hit['local_path']} ({hit['card_lines']} lines)")
            print(f"  description: {hit['description']}")
            if hit.get("local_only"):
                print("  local_only: true (source license/access metadata flagged as restricted or unknown)")
            if "bilingual" in hit:
                print(
                    "  bilingual: "
                    f"original rank {hit['bilingual']['original_rank']}, "
                    f"alt rank {hit['bilingual']['alt_rank']}"
                )
        if not results:
            print("no matches")
        for warning in payload["warnings"]:
            print(f"WARNING: {warning}", file=sys.stderr)
    else:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    result = QueryArgumentParser(
        prog="knowledge_query",
        allow_abbrev=False,
        description=__doc__,
        epilog="Global root option accepted anywhere: --knowledge-root PATH.",
    )
    result.add_argument("--knowledge-root", help=argparse.SUPPRESS)
    commands = result.add_subparsers(
        dest="command", required=True, parser_class=QueryArgumentParser
    )
    discover_cmd = commands.add_parser("discover", allow_abbrev=False)
    discover_cmd.add_argument("--json", action="store_true")
    search_cmd = commands.add_parser("search", allow_abbrev=False)
    search_cmd.add_argument("--query", required=True)
    search_cmd.add_argument("--decision")
    search_cmd.add_argument("--domain")
    search_cmd.add_argument("--technology")
    search_cmd.add_argument("--type", dest="card_type")
    search_cmd.add_argument("--task")
    search_cmd.add_argument("--tag", action="append", default=[])
    search_cmd.add_argument("--platform", action="append", default=[])
    search_cmd.add_argument("--all-platforms", action="store_true")
    search_cmd.add_argument("--include-unlocated", action="store_true")
    search_cmd.add_argument("--include-shared", action="store_true")
    search_cmd.add_argument("--source-technology")
    search_cmd.add_argument("--target-technology")
    scope_input = search_cmd.add_mutually_exclusive_group()
    scope_input.add_argument("--scope-json")
    scope_input.add_argument("--scope-file")
    search_cmd.add_argument(
        "--status",
        choices=["stable", "draft", "deprecated", "all"],
        default="stable",
    )
    search_cmd.add_argument("--match", choices=["text", "literal"], default="text")
    search_cmd.add_argument("--alt-query")
    search_cmd.add_argument("-k", "--k", "--limit", dest="limit", type=int, default=10)
    output = search_cmd.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true")
    output.add_argument("--text", action="store_true")
    search_cmd.add_argument("--receipt")
    return result


def main(argv: list[str] | None = None) -> int:
    try:
        cleaned, explicit = compat.extract_knowledge_root(
            sys.argv[1:] if argv is None else argv
        )
        args = build_parser().parse_args(cleaned)
        if getattr(args, "limit", 1) < 1:
            raise ValueError("--limit must be greater than zero")
        apply_default_platform(args)
        root = compat.resolve_compat_root(explicit, __file__)
        meta, cards = compat.load_index_cards(root)
        if args.command == "discover":
            return discover(root, cards, meta, args)
        return search(root, cards, meta, args)
    except (OSError, ValueError, yaml.YAMLError, KnowledgeError) as exc:
        error = json.dumps(compat.error_payload(exc), ensure_ascii=False)
        print(error)
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
