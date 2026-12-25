"""Query v1 semantics over the SQLite index (search/read/related/sources/matrix/discover/status)."""

from __future__ import annotations

import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

from . import textmatch as _textmatch
from .index import open_valid_index, status_info
from .loader import (
    KnowledgeError,
    normalize_branch,
    normalize_status,
    platform_values,
)
from .scope import evaluate_scope_states, scope_applies
from .textmatch import (
    ASCII_TOKEN_RE,
    FIELD_ORDER,
    LEGACY_EXACT_SCORE,
    TEXT_TOKEN_RE,
    QueryPlan,
    alias_cardinality,
    cjk_ignored_token as _cjk_ignored_token,
    compose_normalized_score,
    exact_match_kind,
    expand_code_subtokens,
    field_token_length,
    prune_ranked_scores,
    score_fields_detailed,
)
from .verify import UNVERIFIED_WARNING, VERIFICATION_SCORE_MULT, card_verification_level
from .vendors import (
    ALL_VENDORS_SENTINEL,
    HARDWARE_BINDINGS,
    all_allowed_vendor_filters,
    load_vendor_registry,
    resolve_card_vendor,
    resolve_effective_vendor,
    vendor_matches,
)

SCHEMA_VERSION = "metax-knowledge.cli.v1"
LOCAL_ONLY_WARNING = (
    "local_only: source license/access metadata flagged as restricted or unknown "
    "(local_only 标记：来源许可/访问元数据受限或未知)"
)
SHA_PREFIX_RE = re.compile(r"^[0-9a-f]{7,40}$")
LEVEL_RANK = {
    "alias": 0, "symbol": 0, "exact": 0, "title": 1, "tag": 2, "filter": 2,
    "description": 3, "candidate": 3, "constraints": 4, "id": 4,
    "operator_usage": 5, "body": 5, None: 6,
}
SCOPE_FILTER_KEYS = ("platform", "branch", "framework", "sdk", "commit", "vendor")
DRAFT_ALL_SCORE_MULT = 0.85
DRAFT_HINT_TOP_SCORE = 0.25
DRAFT_HINT_SCORE = 0.20
DRAFT_HINT_LIMIT = 3


def _j(value):
    return json.loads(value) if value not in (None, "") else None


def _rows(con, sql, params=()):
    return [dict(r) for r in con.execute(sql, params).fetchall()]


def _card_bundle(con, row):
    cid = row["id"]
    return {
        "card": row,
        "fm": _j(row["fm_json"]),
        "claims": _rows(con, "SELECT * FROM claims WHERE card_id=?", (cid,)),
        "contracts": _rows(con, "SELECT * FROM contracts WHERE card_id=?", (cid,)),
        "variants": _rows(con, "SELECT * FROM variants WHERE card_id=?", (cid,)),
        "source_refs": _rows(con, "SELECT * FROM source_refs WHERE card_id=?", (cid,)),
    }


def _register_values(repo):
    return repo.gov["values"]


def normalize_filters(raw: dict, repo, *, allow_empty: bool = False) -> dict:
    values = _register_values(repo)
    domains = {r["domain"] for r in repo.gov["routes"]}
    techs = {r["technology"] for r in repo.gov["routes"]}
    profiles = set(repo.gov["profiles"])
    out = {}
    if raw.get("query") is not None:
        q = str(raw["query"]).strip()
        if q:
            out["query"] = q
    for key, allowed, err in (
        ("domain", domains, "domain"),
        ("technology", techs, "technology"),
        ("profile", profiles, "profile"),
    ):
        if raw.get(key) is not None:
            val = str(raw[key])
            if val not in allowed:
                raise KnowledgeError(f"arg.unknown_{err}", f"unknown {key}: {val}", hint=f"已登记值：{', '.join(sorted(allowed))}", exit_code=2)
            out[key] = val
    route_keys = [k for k in ("domain", "technology", "profile") if k in out]
    if len(route_keys) >= 2:
        def _route_ok(route: dict) -> bool:
            if "domain" in out and route.get("domain") != out["domain"]:
                return False
            if "technology" in out and route.get("technology") != out["technology"]:
                return False
            if "profile" in out and out["profile"] not in (route.get("profiles") or []):
                return False
            return True
        if not any(_route_ok(r) for r in repo.gov["routes"]):
            raise KnowledgeError(
                "arg.illegal_route_filter",
                f"{'/'.join(route_keys)} combination is not registered",
                hint=f"检查 registries/routes.yaml（{', '.join(route_keys)}）",
                exit_code=2,
            )
    if raw.get("platform") is not None:
        val = str(raw["platform"]).strip().lower()
        if val not in values.get("platforms", []):
            raise KnowledgeError("arg.unknown_platform", f"unknown platform: {val}", hint=f"已登记平台：{', '.join(values.get('platforms', []))}", exit_code=2)
        out["platform"] = val
    if raw.get("branch") is not None:
        out["branch"] = normalize_branch(str(raw["branch"]), repo.gov)
    if raw.get("framework") is not None:
        val = str(raw["framework"]).strip().lower()
        allowed_frameworks = [f for f in values.get("frameworks", []) if f != "none"]
        if val not in allowed_frameworks:
            raise KnowledgeError("arg.unknown_framework", f"unknown framework: {val}", hint=f"已登记框架：{'、'.join(allowed_frameworks)}", exit_code=2)
        out["framework"] = val
    if raw.get("sdk") is not None:
        val = str(raw["sdk"]).strip().lower()
        if val not in values.get("sdks", []):
            raise KnowledgeError("arg.unknown_sdk", f"unknown sdk: {val}", hint=f"已登记 SDK：{', '.join(values.get('sdks', []))}", exit_code=2)
        out["sdk"] = val
    if raw.get("commit") is not None:
        val = str(raw["commit"])
        if not SHA_PREFIX_RE.match(val):
            raise KnowledgeError("arg.invalid_commit", f"invalid commit filter: {val}", hint="使用 7–40 位小写十六进制 SHA", exit_code=2)
        out["commit"] = val
    if raw.get("vendor") is not None:
        val = str(raw["vendor"]).strip().lower()
        allowed_vendors = all_allowed_vendor_filters(repo.gov)
        if val not in allowed_vendors:
            raise KnowledgeError(
                "arg.unknown_vendor",
                f"unknown vendor: {val}",
                hint=f"已登记厂商：{', '.join(sorted(allowed_vendors))}",
                exit_code=2,
            )
        out["vendor"] = val
    if raw.get("hardware_binding") is not None:
        val = str(raw["hardware_binding"]).strip().lower()
        if val not in HARDWARE_BINDINGS:
            raise KnowledgeError(
                "arg.unknown_hardware_binding",
                f"unknown hardware_binding: {val}",
                hint=f"可用：{', '.join(HARDWARE_BINDINGS)}",
                exit_code=2,
            )
        out["hardware_binding"] = val
    if raw.get("vendor_only"):
        out["vendor_only"] = True
    if raw.get("tags") is not None or raw.get("tag") is not None:
        raw_tags = raw.get("tags") if raw.get("tags") is not None else raw.get("tag")
        if isinstance(raw_tags, str):
            raw_tags = [raw_tags]
        registered = repo.gov.get("tags") or {}
        normalized_tags: list[str] = []
        for item in raw_tags or []:
            tag = str(item).strip()
            if not tag:
                continue
            if tag not in registered:
                raise KnowledgeError(
                    "arg.unknown_tag",
                    f"unknown tag: {tag}",
                    hint=f"已登记标签见 governance/registries/tags.yaml（{len(registered)} 项）",
                    exit_code=2,
                )
            if tag not in normalized_tags:
                normalized_tags.append(tag)
        if normalized_tags:
            out["tags"] = normalized_tags
    if raw.get("operator") is not None:
        out["operator"] = str(raw["operator"]).strip()
    contracts = {}
    raw_contracts = raw.get("contracts") or {}
    if isinstance(raw_contracts, dict):
        contracts.update({str(k): str(v) for k, v in raw_contracts.items()})
    else:
        for item in raw_contracts:
            if "=" not in str(item):
                raise KnowledgeError("arg.contract_format", f"contract must be key=value: {item}", hint="例如 --contract layout=TNT", exit_code=2)
            k, v = str(item).split("=", 1)
            contracts[k.strip()] = v.strip()
    if contracts:
        out["contracts"] = contracts
    if raw.get("strict"):
        out["strict"] = True
    status_view = raw.get("status") or "stable"
    out["status"] = normalize_status(status_view)
    if not allow_empty and not any(k in out for k in ("query", "domain", "technology", "profile", "platform", "branch", "framework", "sdk", "commit", "operator", "contracts", "tags", "vendor", "hardware_binding", "vendor_only")):
        raise KnowledgeError("arg.empty_query", "search requires text or at least one filter", hint="提供 query 或 --domain/--platform/--operator/--tag 等过滤条件", exit_code=2)
    return out


def _visible(card_row, status_filter: str) -> bool:
    if status_filter == "stable":
        return card_row["status"] == "stable" and card_row["workflow_stage"] == "stable"
    if status_filter == "all":
        return _visible(card_row, "stable") or card_row["status"] == "draft"
    return card_row["status"] == status_filter


def _scope_filters(filters: dict) -> dict:
    out = {}
    for k in SCOPE_FILTER_KEYS:
        if k not in filters:
            continue
        if k == "vendor" and str(filters[k]).strip().lower() == ALL_VENDORS_SENTINEL:
            continue
        out[k] = filters[k]
    return out


def _scope_match(claim_scope: dict, filters: dict, repo) -> bool:
    """Delegate claim scope matching to the canonical 3-state evaluator.

    Only an overall ``match`` state passes; ``conflict`` and ``unknown`` are
    both rejected (preserving strict platform/branch/framework/sdk/commit semantics).
    """
    query_scope = _scope_filters(filters)
    if not query_scope:
        return True
    states = evaluate_scope_states(
        claim_scope,
        query_scope,
        gov=repo.gov,
        dims=SCOPE_FILTER_KEYS,
    )
    return states["state"] == "match"


def _claim_evidence_status(claim, source_refs: list[dict]) -> dict:
    keys = _j(claim["evidence_json"]) or []
    refs = {r["source_key"]: r for r in source_refs}
    statuses = []
    blocked_keys = []
    for k in keys:
        r = refs.get(k)
        if not r:
            statuses.append("missing")
            blocked_keys.append(k)
        elif r.get("verification_status") in ("blocked", "pending", None):
            statuses.append("blocked")
            blocked_keys.append(k)
        elif r.get("verification_status") == "partial":
            statuses.append("partial")
        elif r.get("verification_status") == "verified_remote":
            statuses.append("remote")
        else:
            statuses.append("verified")
    if not keys:
        st = "empty"
    elif any(s in ("blocked", "missing") for s in statuses):
        st = "blocked"
    elif any(s == "partial" for s in statuses):
        st = "partial"
    elif any(s == "remote" for s in statuses):
        st = "remote"
    else:
        st = "verified"
    return {"status": st, "blocked_keys": blocked_keys}


def _variant_matches(variant_row: dict, filters: dict, req_contracts: dict | None) -> bool:
    """Variant applicability intersects explicit platform/dtype filters."""
    vj = _j(variant_row.get("variant_json")) or {}
    app = vj.get("applicability") if isinstance(vj.get("applicability"), dict) else {}
    if "platform" in filters:
        chips = app.get("chips")
        vals = [str(c) for c in chips] if isinstance(chips, list) else []
        if not vals or "unknown" in vals:
            return False
        if "any" not in vals and filters["platform"] not in vals:
            return False
    if req_contracts:
        dtype = req_contracts.get("dtype")
        if dtype is not None and str(dtype).lower() != "any":
            dtypes = app.get("dtypes")
            vals = dtypes if isinstance(dtypes, list) else ([dtypes] if dtypes is not None else [])
            if not any(str(v).lower() == str(dtype).lower() for v in vals):
                return False
    return True


def _claim_operator_usages(fm_claim: dict) -> list[dict]:
    """Read explicit structured operator usage annotations; never infer from note/body text."""
    raw = fm_claim.get("operator_usages") if isinstance(fm_claim, dict) else None
    if raw is None or raw == []:
        return []
    if isinstance(raw, (str, dict)):
        raw = [raw]
    if not isinstance(raw, list):
        return []
    out = []
    for item in raw:
        if isinstance(item, str):
            op = item.strip()
            if op:
                out.append({"operator": op, "relation": "uses"})
        elif isinstance(item, dict):
            op = str(item.get("operator") or "").strip()
            if not op:
                continue
            rec = {"operator": op}
            for key in ("relation", "locator", "note"):
                if item.get(key):
                    rec[key] = str(item[key])
            out.append(rec)
    return out


def _claim_relevant_to_contracts(claim_id: str, contract_ids: set[str], variant_ids: set[str]) -> bool:
    if claim_id.startswith("contract-"):
        return claim_id[len("contract-"):] in contract_ids
    if claim_id.startswith("variant-"):
        return claim_id[len("variant-"):] in variant_ids
    return True


def _operator_matches(contract_operator, operator_filter) -> bool:
    """Case-insensitive match against a contract operator or compound alternatives."""
    wanted = str(operator_filter or "").strip().casefold()
    if not wanted:
        return True
    value = str(contract_operator or "").strip().casefold()
    if value == wanted:
        return True
    tokens = [tok.strip() for tok in re.split(r"[|/]", value) if tok.strip()]
    return wanted in tokens


def _match_contract(contract: dict, operator_filter, req_contracts: dict):
    if operator_filter and not _operator_matches(contract["operator"], operator_filter):
        return None
    match = _j(contract["match_json"]) or {}
    pending = _j(contract["pending_json"]) or []
    if not req_contracts:
        return {"contract": contract, "level": "exact", "pending": list(pending)}
    pending_hit = []
    for key, val in req_contracts.items():
        if key in match:
            allowed = match[key] if isinstance(match[key], list) else [match[key]]
            if not any(str(val).lower() == str(a).lower() or str(a).lower() == "any" for a in allowed):
                return None
        elif key in pending:
            pending_hit.append(key)
        else:
            return None
    level = "candidate" if pending_hit else "exact"
    return {"contract": contract, "level": level, "pending": list(pending)}


def _bundle_fields(bundle: dict) -> dict[str, str]:
    """Lowercased searchable fields (plus code sub-token fields) for one card bundle."""
    fm = bundle["fm"]
    aliases = [str(a) for a in fm.get("aliases") or []]
    constraints = [str(x) for x in fm.get("constraints") or []]
    tags = [str(t) for t in fm.get("tags") or []]
    symbols = [str(x) for x in fm.get("public_api") or []]
    symbols += [str(c["operator"]) for c in bundle["contracts"]]
    symbols += [str(v["variant_id"]) for v in bundle["variants"]]
    symbols += [str(cl["claim_id"]) for cl in bundle["claims"]]
    raw_fields = {
        "symbol": "\n".join(symbols),
        "alias_exact": "\n".join(aliases),
        "alias": " ".join(aliases),
        "title": str(fm.get("title", "")),
        "description": str(fm.get("description", "")),
        "tags": " ".join(tags),
        "constraints": " ".join(constraints),
        "body": str(bundle["card"]["body"]),
        "id": str(bundle["card"]["id"]),
    }
    fields = {key: value.casefold() for key, value in raw_fields.items()}
    for key, value in raw_fields.items():
        sub_tokens = expand_code_subtokens(value)
        if sub_tokens:
            fields[key + "_sub"] = sub_tokens.casefold()
        fields[key + "_cased"] = value
    return fields


def _bundle_field_lengths(fields: dict[str, str]) -> dict[str, float]:
    return {
        key: field_token_length(fields.get(key) or "")
        for key in FIELD_ORDER
    }


def _text_score_detailed(
    bundle: dict,
    query: str,
    plan: QueryPlan | None = None,
    *,
    fields: dict[str, str] | None = None,
    alias_df: dict[str, int] | None = None,
) -> dict:
    """Full text-scoring detail: lexically normalized score, exact tier and basis."""
    q = query.strip().casefold()
    tokens = TEXT_TOKEN_RE.findall(q)
    if tokens and not any(
        ASCII_TOKEN_RE.match(tok) or not _cjk_ignored_token(tok) for tok in tokens
    ):
        return {
            "exact_kind": None, "raw_score": 0.0, "s_lex": 0.0,
            "match_level": None, "match_basis": [],
        }
    if fields is None:
        fields = _bundle_fields(bundle)
    if plan is None:
        plan = QueryPlan(query, texts=None)
    raw_score, level, basis = score_fields_detailed(plan, fields)
    s_lex = plan.normalize(raw_score) if raw_score > 0 else 0.0
    exact_kind = exact_match_kind(query, fields, alias_df=alias_df)
    if exact_kind:
        merged_basis = [exact_kind] + [tier for tier in basis if tier != exact_kind]
        return {
            "exact_kind": exact_kind,
            "raw_score": raw_score,
            "s_lex": s_lex,
            "match_level": exact_kind,
            "match_basis": merged_basis,
        }
    return {
        "exact_kind": None,
        "raw_score": raw_score,
        "s_lex": s_lex,
        "match_level": level,
        "match_basis": basis,
    }


def _text_score(bundle: dict, query: str, plan: QueryPlan | None = None):
    """Backward-compatible tuple score: legacy exact scale or raw lexical score."""
    detail = _text_score_detailed(bundle, query, plan)
    if detail["exact_kind"]:
        return (
            LEGACY_EXACT_SCORE[detail["exact_kind"]],
            detail["match_level"],
            detail["match_basis"],
        )
    return detail["raw_score"], detail["match_level"], detail["match_basis"]


def _row_tags(row) -> set[str]:
    raw_tags = row.get("tags_json") if hasattr(row, "get") else None
    values = None
    if raw_tags not in (None, ""):
        try:
            parsed = json.loads(raw_tags)
            if isinstance(parsed, list):
                values = parsed
        except (TypeError, ValueError):
            values = None
    if values is None:
        try:
            fm = json.loads(row.get("fm_json") or "{}")
        except (TypeError, ValueError):
            fm = {}
        values = fm.get("tags") or []
    return {str(tag).casefold() for tag in values}


def _row_vendor_binding(row, gov=None) -> tuple[str, str]:
    """Read indexed vendor metadata, falling back to deterministic resolution."""
    row_get = row.get if hasattr(row, "get") else (lambda _key, _default=None: None)
    vendor = str(row_get("vendor") or "").strip().lower()
    binding = str(row_get("hardware_binding") or "").strip().lower()
    if vendor and binding:
        return vendor, binding
    fm = _j(row_get("fm_json")) or {}
    resolved = resolve_card_vendor(
        fm if isinstance(fm, dict) else {},
        domain=str(row_get("domain") or ""),
        technology=str(row_get("technology") or ""),
        gov=gov,
    )
    return (
        vendor or resolved["vendor"],
        binding or resolved["hardware_binding"],
    )


def _effective_vendor_filter(filters: dict, gov, *, default_to_primary: bool = True) -> str | None:
    return resolve_effective_vendor(
        vendor=filters.get("vendor"),
        platform=filters.get("platform"),
        domain=filters.get("domain"),
        technology=filters.get("technology"),
        hardware_binding=_hardware_binding_filter(filters),
        gov=gov,
        default_to_primary=default_to_primary,
    )


def _hardware_binding_filter(filters: dict) -> str | None:
    if filters.get("hardware_binding"):
        return str(filters["hardware_binding"]).strip().lower()
    if filters.get("vendor_only"):
        return "vendor_specific"
    return None


def _row_passes_vendor(row, filters: dict, gov, *, default_to_primary: bool = True) -> bool:
    requested_vendor = _effective_vendor_filter(filters, gov, default_to_primary=default_to_primary)
    hardware_binding = _hardware_binding_filter(filters)
    vendor_only = bool(filters.get("vendor_only"))
    if not requested_vendor and not hardware_binding and not vendor_only:
        return True
    card_vendor, card_binding = _row_vendor_binding(row, gov)
    shared_vendor = load_vendor_registry(gov)["shared_vendor"]
    return vendor_matches(
        card_vendor,
        card_binding,
        requested_vendor=requested_vendor,
        hardware_binding_filter=hardware_binding,
        include_shared=not vendor_only,
        shared_vendor=shared_vendor,
    )


def _row_passes_metadata(
    row,
    filters: dict,
    required_tags: set[str],
    status_filter: str,
    *,
    gov=None,
    default_to_primary: bool = True,
) -> bool:
    if not _visible(row, status_filter):
        return False
    if "domain" in filters and row["domain"] != filters["domain"]:
        return False
    if "technology" in filters and row["technology"] != filters["technology"]:
        return False
    if "profile" in filters and row["profile"] != filters["profile"]:
        return False
    if required_tags and not required_tags <= _row_tags(row):
        return False
    if not _row_passes_vendor(row, filters, gov, default_to_primary=default_to_primary):
        return False
    return True


def _load_active_exclusions(knowledge_home, apply_exclusions, warnings: list[str]) -> list[dict]:
    if apply_exclusions is False:
        return []
    try:
        from .online import list_offline_exclusions
    except Exception:
        return []
    try:
        return list_offline_exclusions(status="active", limit=1000, knowledge_home=knowledge_home)
    except sqlite3.Error as exc:
        warning = f"online_exclusions_unavailable:{exc}"
        if warning not in warnings:
            warnings.append(warning)
        return []


def _match_active_exclusion(row, exclusions: list[dict], query_scope: dict, repo):
    if not exclusions:
        return None
    for ex in exclusions:
        if ex.get("card_id") != row["id"] or ex.get("card_sha256") != row["sha256"]:
            continue
        if scope_applies(ex.get("scope") or {}, query_scope, gov=repo.gov):
            return ex
    return None


def _exclusion_record(row, ex: dict) -> dict:
    return {
        "card_id": row["id"],
        "card_sha256": row["sha256"],
        "exclusion_id": ex.get("exclusion_id"),
        "scope": ex.get("scope") or {},
        "rationale": ex.get("rationale"),
        "audit_id": ex.get("audit_id"),
        "status": "excluded",
    }


def cmd_search(
    root: Path,
    raw_filters: dict,
    *,
    limit: int = 20,
    knowledge_home=None,
    apply_exclusions=None,
) -> dict:
    con, meta, repo = open_valid_index(root)
    try:
        filters = normalize_filters(raw_filters, repo)
        cards_rows = _rows(con, "SELECT * FROM cards")
        return _search_core(
            repo, cards_rows, lambda row: _card_bundle(con, row), filters,
            limit=limit, knowledge_home=knowledge_home, apply_exclusions=apply_exclusions,
        )
    finally:
        con.close()


def _search_core(
    repo,
    cards_rows,
    bundle_getter,
    filters,
    *,
    limit=20,
    query_texts=None,
    knowledge_home=None,
    apply_exclusions=None,
    fields_getter=None,
    fields_lengths_getter=None,
    plan_override=None,
    plan_cls=None,
):
    has_contract_query = "operator" in filters or "contracts" in filters
    status_filter = filters["status"]
    warnings = []
    local_only_ids = []
    excluded_offline: list[dict] = []
    required_tags = {str(tag).casefold() for tag in (filters.get("tags") or [])}
    scope_filters = _scope_filters(filters)
    exclusions = _load_active_exclusions(knowledge_home, apply_exclusions, warnings)

    # Filter by visibility/domain/technology/profile/tags/exclusions FIRST so
    # QueryPlan corpus statistics only see the filtered visible subset.
    filtered_rows = []
    for row in cards_rows:
        if not _row_passes_metadata(row, filters, required_tags, status_filter, gov=repo.gov):
            continue
        ex = _match_active_exclusion(row, exclusions, scope_filters, repo)
        if ex is not None:
            excluded_offline.append(_exclusion_record(row, ex))
            warning = f"offline_excluded:{row['id']}:{str(row['sha256'])[:12]}:{ex.get('exclusion_id')}"
            if warning not in warnings:
                warnings.append(warning)
            continue
        filtered_rows.append(row)

    # Scope filtering also happens before corpus statistics are computed.
    scoped_rows = []
    bundles: dict[str, dict] = {}
    fields_by_id: dict[str, dict[str, str]] = {}
    lengths_by_id: dict[str, dict[str, float]] = {}
    for row in filtered_rows:
        bundle = bundle_getter(row)
        if scope_filters and not any(
            _scope_match(_j(cl["scope_json"]) or {}, scope_filters, repo)
            for cl in bundle["claims"]
        ):
            continue
        bundles[row["id"]] = bundle
        cid = row["id"]
        if fields_getter is not None:
            fields = fields_getter(row)
        else:
            fields = fields_by_id.get(cid)
            if fields is None:
                fields = _bundle_fields(bundle)
        fields_by_id[cid] = fields
        if "query" in filters:
            if fields_lengths_getter is not None:
                lengths = fields_lengths_getter(row)
            else:
                lengths = lengths_by_id.get(cid)
                if lengths is None:
                    lengths = _bundle_field_lengths(fields)
            lengths_by_id[cid] = lengths
        scoped_rows.append(row)
    candidate_rows = scoped_rows
    alias_df = (
        alias_cardinality(bundles[row["id"]]["fm"].get("aliases") for row in candidate_rows)
        if "query" in filters
        else {}
    )

    query_plan = plan_override
    if "query" in filters and query_plan is None:
        subset_texts = [row["search_text"].lower() for row in candidate_rows]
        subset_lengths = [lengths_by_id[row["id"]] for row in candidate_rows]
        plan_builder = plan_cls or QueryPlan
        query_plan = plan_builder(
            filters["query"], subset_texts, field_lengths=subset_lengths
        )

    hits = []
    for row in candidate_rows:
        bundle = bundles[row["id"]]
        fields = fields_by_id[row["id"]]
        req_contracts = filters.get("contracts") or {}
        operator_filter = filters.get("operator")
        usage_mode = bool(operator_filter) and not req_contracts and not filters.get("strict")
        fm_claims = {str(c.get("id")): c for c in (bundle["fm"].get("claims") or []) if isinstance(c, dict)}
        matched_contracts = []
        pending = []
        variant_ids = []
        level = None
        score = 1.0
        contract_ids: set[str] = set()
        variant_set: set[str] = set()
        contract_matched = False
        contract_claims = []
        usage_matches = []
        usage_claim_ids: set[str] = set()
        if has_contract_query:
            kept = []
            for c in bundle["contracts"]:
                m = _match_contract(c, operator_filter, req_contracts)
                if m:
                    kept.append(m)
            if filters.get("strict"):
                kept = [m for m in kept if m["level"] == "exact"]
            if kept:
                contract_ids = {m["contract"]["contract_id"] for m in kept}
                matched_contracts = sorted(contract_ids)
                level = "exact" if any(m["level"] == "exact" for m in kept) else "candidate"
                pending += [p for m in kept for p in m["pending"]]
                declared = {m["contract"]["contract_id"]: set(_j(m["contract"]["variants_json"]) or []) for m in kept}
                for v in bundle["variants"]:
                    vid, cid = v["variant_id"], v["contract_id"]
                    if cid not in declared or (declared[cid] and vid not in declared[cid]):
                        continue
                    if not _variant_matches(v, filters, req_contracts):
                        continue
                    variant_set.add(vid)
                variant_ids = sorted(variant_set)
                for cl in bundle["claims"]:
                    if not _claim_relevant_to_contracts(cl["claim_id"], contract_ids, variant_set):
                        continue
                    scope = _j(cl["scope_json"]) or {}
                    if scope_filters and not _scope_match(scope, scope_filters, repo):
                        continue
                    contract_claims.append(cl)
                contract_matched = bool(contract_claims)
        if usage_mode and not contract_matched:
            op_norm = str(operator_filter).strip().casefold()
            for cl in bundle["claims"]:
                scope = _j(cl["scope_json"]) or {}
                if scope_filters and not _scope_match(scope, scope_filters, repo):
                    continue
                usages = [u for u in _claim_operator_usages(fm_claims.get(cl["claim_id"]) or {})
                          if u["operator"].casefold() == op_norm]
                if not usages:
                    continue
                for u in usages:
                    usage_matches.append({
                        "claim_id": cl["claim_id"],
                        "operator": u["operator"],
                        "relation": u.get("relation"),
                        "locator": u.get("locator") or cl.get("locator"),
                        "scope": scope,
                        "evidence": _j(cl["evidence_json"]) or [],
                    })
                usage_claim_ids.add(cl["claim_id"])
            if not usage_matches:
                continue
            matched_contracts = []
            variant_ids = []
            contract_ids = set()
            variant_set = set()
            pending = []
            level = "operator_usage"

        text_detail = None
        if has_contract_query:
            if not contract_matched and not usage_matches:
                continue
            if "query" in filters:
                text_detail = _text_score_detailed(bundle, filters["query"], query_plan, fields=fields, alias_df=alias_df)
                if text_detail["exact_kind"] is None and text_detail["raw_score"] <= 0:
                    continue
        else:
            if "query" in filters:
                text_detail = _text_score_detailed(bundle, filters["query"], query_plan, fields=fields, alias_df=alias_df)
                if text_detail["exact_kind"] is None and text_detail["raw_score"] <= 0:
                    continue
                level = text_detail["match_level"]
            else:
                level = "filter"
            variant_ids = sorted({v["variant_id"] for v in bundle["variants"] if _variant_matches(v, filters, None)})

        matched_claims = []
        blocked_keys = []
        if contract_matched:
            claim_candidates = contract_claims
        elif usage_matches:
            claim_candidates = [cl for cl in bundle["claims"] if cl["claim_id"] in usage_claim_ids]
        else:
            claim_candidates = bundle["claims"]
        for cl in claim_candidates:
            if not contract_matched and not usage_matches:
                scope = _j(cl["scope_json"]) or {}
                if scope_filters and not _scope_match(scope, scope_filters, repo):
                    continue
            matched_claims.append(cl)
            ev = _claim_evidence_status(cl, bundle["source_refs"])
            blocked_keys += ev["blocked_keys"]
        if (scope_filters or bundle["claims"]) and not matched_claims:
            continue
        pending = list(dict.fromkeys(pending + [f"evidence_blocked:{k}" for k in sorted(set(blocked_keys))]))
        evidence_keys = sorted({k for cl in matched_claims for k in (_j(cl["evidence_json"]) or [])})
        matched_claim_ids = [cl["claim_id"] for cl in matched_claims]
        matched_claim_ids.sort()
        local_only = bundle["fm"].get("local_only") is True
        if local_only:
            local_only_ids.append(row["id"])
        verification_level = card_verification_level(bundle["fm"], bundle["claims"])
        if text_detail is not None:
            exact_kind = text_detail["exact_kind"]
            if not has_contract_query and exact_kind in ("alias", "symbol"):
                mult = 1.0
            else:
                mult = VERIFICATION_SCORE_MULT.get(verification_level, 1.0)
            effective_score = compose_normalized_score(text_detail["s_lex"], exact_kind, mult)
            rank_score = float(text_detail["raw_score"])
            if status_filter == "all" and row["status"] == "draft":
                effective_score *= DRAFT_ALL_SCORE_MULT
                rank_score *= DRAFT_ALL_SCORE_MULT
            if has_contract_query:
                basis = [f"contract:{level}"] if contract_matched else ["operator_usage"]
                if filters.get("tags"):
                    basis.append("tag")
                exact_flag = False
            else:
                basis = list(text_detail["match_basis"])
                if filters.get("tags") and "tag" not in basis:
                    basis.append("tag")
                exact_flag = bool(exact_kind)
        else:
            effective_score = 1.0
            rank_score = 1.0
            if status_filter == "all" and row["status"] == "draft":
                effective_score *= DRAFT_ALL_SCORE_MULT
                rank_score *= DRAFT_ALL_SCORE_MULT
            if has_contract_query:
                basis = [f"contract:{level}"] if contract_matched else ["operator_usage"]
                if filters.get("tags"):
                    basis.append("tag")
            else:
                basis = (["tag"] if filters.get("tags") else []) + ["filter"]
            exact_flag = False
        row_vendor, row_binding = _row_vendor_binding(row, repo.gov)
        hits.append({
            "id": row["id"],
            "title": row["title"],
            "status": row["status"],
            "vendor": row_vendor,
            "hardware_binding": row_binding,
            "local_only": local_only,
            "distribution_scope": "local_only" if local_only else "normal",
            "verification_level": verification_level,
            "unverified": verification_level == "unverified",
            "card_sha256": row["sha256"],
            "matched_claims": matched_claim_ids,
            "matched_contracts": matched_contracts,
            "variant_ids": variant_ids,
            "matched_operator_usages": usage_matches,
            "operator_usage_only": bool(usage_matches) and not contract_matched,
            "match_level": level,
            "match_basis": basis,
            "pending": pending,
            "evidence_keys": evidence_keys,
            "workflow_stage": row["workflow_stage"],
            "_score": effective_score,
            "_rank_score": rank_score,
            "_exact": exact_flag,
        })
    hits.sort(key=lambda h: (
        -h["_score"],
        0 if h["status"] == "stable" else 1,
        -h.get("_rank_score", 0.0),
        LEVEL_RANK.get(h["match_level"], 6), h["id"],
    ))
    unpruned_total = len(hits)
    if "query" in filters and hits:
        single_unit = bool(query_plan is not None and query_plan.is_single_short)
        hits = prune_ranked_scores(
            hits,
            lambda h: h["_score"],
            exact_fn=lambda h: bool(h.get("_exact")),
            single_unit=single_unit,
        )
    pruned_count = max(0, unpruned_total - len(hits))
    for h in hits:
        h["score"] = round(float(h.pop("_score", 0.0)), 4)
        h.pop("_rank_score", None)
        h.pop("_exact", None)
    total = len(hits)
    hits = hits[: max(0, int(limit))]
    usage_hit_ids = sorted(h["id"] for h in hits if h.get("operator_usage_only"))
    visible_local_only_ids = sorted(h["id"] for h in hits if h.get("local_only"))
    if visible_local_only_ids:
        warnings.append(f"{LOCAL_ONLY_WARNING}: {', '.join(visible_local_only_ids)}")
    visible_unverified_ids = sorted(h["id"] for h in hits if h.get("unverified"))
    if visible_unverified_ids:
        warnings.append(f"{UNVERIFIED_WARNING}: {', '.join(visible_unverified_ids)}")
    draft_hints: list[dict] = []
    if (
        status_filter == "stable"
        and "query" in filters
        and (not hits or hits[0]["score"] < DRAFT_HINT_TOP_SCORE)
    ):
        draft_result = _search_core(
            repo, cards_rows, bundle_getter, {**filters, "status": "draft"},
            limit=DRAFT_HINT_LIMIT,
            query_texts=query_texts,
            knowledge_home=knowledge_home,
            apply_exclusions=apply_exclusions,
            fields_getter=fields_getter,
            fields_lengths_getter=fields_lengths_getter,
            plan_override=None,
            plan_cls=_textmatch.QueryPlan,
        )
        for h in draft_result["hits"]:
            if h["score"] < DRAFT_HINT_SCORE:
                break
            draft_hints.append({
                "id": h["id"],
                "title": h["title"],
                "score": h["score"],
                "local_only": h.get("local_only", False),
            })
            if len(draft_hints) >= DRAFT_HINT_LIMIT:
                break
        if draft_hints:
            warnings.append(
                "matching draft cards exist "
                f"(top: {draft_hints[0]['id']}); re-run with --status draft "
                "or --status all to inspect unverified drafts"
            )
    effective_vendor = _effective_vendor_filter(filters, repo.gov, default_to_primary=True) or ALL_VENDORS_SENTINEL
    return {
        "hits": hits,
        "draft_hints": draft_hints,
        "total": total,
        "unpruned_total": unpruned_total,
        "pruned_count": pruned_count,
        "status_view": status_filter,
        "effective_vendor": effective_vendor,
        "usage_hit_ids": usage_hit_ids,
        "local_only_hit_ids": visible_local_only_ids,
        "unverified_hit_ids": visible_unverified_ids,
        "excluded_offline": excluded_offline,
        "warnings": warnings,
    }


def _resolve_visible(con, repo, ref: str, status_filter: str) -> str:
    rows = _rows(con, "SELECT * FROM cards WHERE id=?", (ref,))
    if rows:
        if not _visible(rows[0], status_filter):
            raise KnowledgeError("not_found", f"object not found or not visible in status view: {ref}", hint="使用 --status draft/deprecated 查看对应阶段", exit_code=4)
        return rows[0]["id"]
    alias_rows = _rows(con, "SELECT DISTINCT card_id FROM aliases WHERE alias=?", (ref,))
    candidates = []
    for r in alias_rows:
        crow = _rows(con, "SELECT * FROM cards WHERE id=?", (r["card_id"],))
        if crow and _visible(crow[0], status_filter):
            candidates.append(crow[0])
    if not candidates:
        raise KnowledgeError("not_found", f"object not found or not visible in status view: {ref}", hint="检查 ID/别名或使用 --status", exit_code=4)
    if len(candidates) > 1:
        raise KnowledgeError(
            "alias_ambiguous",
            f"alias {ref!r} matches multiple cards; choose one candidate",
            hint="使用完整 Concept ID 读取",
            exit_code=5,
            details={"candidates": [{"id": c["id"], "path": c["path"], "title": c["title"]} for c in sorted(candidates, key=lambda x: x["id"])]},
        )
    return candidates[0]["id"]


def _check_expect_sha(row, expect_sha256: str | None) -> None:
    if expect_sha256 and expect_sha256 != row["sha256"]:
        raise KnowledgeError("snapshot_changed", f"card content changed: expected {expect_sha256}, actual {row['sha256']}", hint="重新搜索并读取当前内容", exit_code=6)


def _read_card(row, bundle: dict, *, gov=None) -> dict:
    cid = row["id"]
    row_vendor, row_binding = _row_vendor_binding(row, gov)
    fm_claims = {str(c.get("id")): c for c in (bundle["fm"].get("claims") or []) if isinstance(c, dict)}
    matched, unmatched, claims_out = [], [], []
    for cl in bundle["claims"]:
        ev = _claim_evidence_status(cl, bundle["source_refs"])
        st = ev["status"]
        (unmatched if st == "blocked" else matched).append(cl["claim_id"])
        entry = {"id": cl["claim_id"], "section": cl["section"], "evidence": _j(cl["evidence_json"]), "evidence_status": st}
        usages = _claim_operator_usages(fm_claims.get(cl["claim_id"]) or {})
        if usages:
            entry["operator_usages"] = usages
        claims_out.append(entry)
    local_only = bundle["fm"].get("local_only") is True
    verification_level = card_verification_level(bundle["fm"], bundle["claims"])
    warnings = [f"{LOCAL_ONLY_WARNING}: {cid}"] if local_only else []
    if verification_level == "unverified":
        warnings.append(f"{UNVERIFIED_WARNING}: {cid}")
    return {
        "id": cid,
        "path": row["path"],
        "status": row["status"],
        "vendor": row_vendor,
        "hardware_binding": row_binding,
        "local_only": local_only,
        "distribution_scope": "local_only" if local_only else "normal",
        "verification_level": verification_level,
        "unverified": verification_level == "unverified",
        "workflow_stage": row["workflow_stage"],
        "card_sha256": row["sha256"],
        "frontmatter": bundle["fm"],
        "body": row["body"],
        "matched_claims": sorted(matched),
        "unmatched_claims": sorted(unmatched),
        "claims": claims_out,
        "warnings": warnings,
    }


def cmd_read(root: Path, ref: str, status: str | None = None, expect_sha256: str | None = None) -> dict:
    con, meta, repo = open_valid_index(root)
    try:
        status_filter = normalize_status(status or "stable")
        cid = _resolve_visible(con, repo, ref, status_filter)
        row = _rows(con, "SELECT * FROM cards WHERE id=?", (cid,))[0]
        _check_expect_sha(row, expect_sha256)
        return _read_card(row, _card_bundle(con, row), gov=repo.gov)
    finally:
        con.close()


def cmd_sources(root: Path, ref: str, status: str | None = None) -> dict:
    con, meta, repo = open_valid_index(root)
    try:
        status_filter = normalize_status(status or "stable")
        cid = _resolve_visible(con, repo, ref, status_filter)
        card_row = _rows(con, "SELECT * FROM cards WHERE id=?", (cid,))[0]
        card_fm = _j(card_row["fm_json"]) or {}
        local_only = card_fm.get("local_only") is True
        warnings = [f"{LOCAL_ONLY_WARNING}: {cid}"] if local_only else []
        rows = _rows(con, "SELECT * FROM source_refs WHERE card_id=? ORDER BY source_key", (cid,))
        out = []
        for r in rows:
            source = repo.sources.get(r["source_id"], {}).get("data", {})
            local_exists = None
            resource = r["resource"] or ""
            if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", resource):
                local_exists = (repo.root / resource).exists()
            snap_data = repo.snapshots.get(r["snapshot"], {}).get("data", {}) if r["snapshot"] else {}
            remote_checked = r["verification_status"] == "verified_remote"
            out.append({
                "key": r["source_key"],
                "snapshot": r["snapshot"],
                "observation": r["observation"],
                "resource": r["resource"],
                "locator": r["locator"],
                "source_id": r["source_id"],
                "canonical_uri": source.get("canonical_uri"),
                "owner": source.get("owner"),
                "access": r["access"],
                "license": r["license"],
                "revision": r["revision"],
                "verification": r["verification_status"],
                "accessible": bool(r["verification_status"] in ("verified", "partial", "verified_remote")),
                "remote_checked": remote_checked,
                "local_status": snap_data.get("local_status"),
                "verification_method": (snap_data.get("remote_check") or {}).get("method") if remote_checked else None,
                "local_resource_exists": local_exists,
                "online_checked": False,
            })
        return {
            "id": cid,
            "status": card_row["status"],
            "local_only": local_only,
            "distribution_scope": "local_only" if local_only else "normal",
            "sources": out,
            "warnings": warnings,
        }
    finally:
        con.close()


def cmd_related(root: Path, ref: str, status: str | None = None, hops: int = 1) -> dict:
    con, meta, repo = open_valid_index(root)
    try:
        status_filter = normalize_status(status or "stable")
        start = _resolve_visible(con, repo, ref, status_filter)
        hops = max(1, min(int(hops), 3))
        visible = {r["id"] for r in _rows(con, "SELECT * FROM cards") if _visible(r, status_filter)}
        frontier = {start}
        seen = {start}
        edges_out = []
        for _ in range(hops):
            nxt = set()
            for nid in sorted(frontier):
                out_rows = _rows(con, "SELECT * FROM links WHERE from_id=? AND to_id IS NOT NULL", (nid,))
                for l in out_rows:
                    if l["to_id"] in visible:
                        edges_out.append({"from": nid, "to": l["to_id"], "direction": "outgoing", "anchor": l["anchor"], "target": l["to_id"]})
                        if l["to_id"] not in seen:
                            seen.add(l["to_id"]); nxt.add(l["to_id"])
                in_rows = _rows(con, "SELECT * FROM links WHERE to_id=?", (nid,))
                for l in in_rows:
                    if l["from_id"] in visible:
                        edges_out.append({"from": l["from_id"], "to": nid, "direction": "incoming", "anchor": l["anchor"], "target": l["from_id"]})
                        if l["from_id"] not in seen:
                            seen.add(l["from_id"]); nxt.add(l["from_id"])
            frontier = nxt
            if not frontier:
                break
        uniq = {(e["from"], e["to"], e["direction"], e["anchor"]): e for e in edges_out}
        edges = [uniq[k] for k in sorted(uniq)]
        return {"id": start, "hops": hops, "related": edges}
    finally:
        con.close()


def cmd_matrix(
    root: Path,
    raw_filters: dict,
    *,
    knowledge_home=None,
    apply_exclusions=None,
) -> dict:
    con, meta, repo = open_valid_index(root)
    try:
        filters = normalize_filters(raw_filters, repo, allow_empty=True)
        status_filter = filters["status"]
        required_tags = {str(tag).casefold() for tag in (filters.get("tags") or [])}
        scope_filters = _scope_filters(filters)
        warnings: list[str] = []
        exclusions = _load_active_exclusions(knowledge_home, apply_exclusions, warnings)
        candidates = []
        for row in _rows(con, "SELECT * FROM cards WHERE type='Capability' ORDER BY id"):
            if not _row_passes_metadata(row, filters, required_tags, status_filter, gov=repo.gov):
                continue
            if _match_active_exclusion(row, exclusions, scope_filters, repo) is not None:
                continue
            bundle = _card_bundle(con, row)
            if scope_filters and not any(
                _scope_match(_j(cl["scope_json"]) or {}, scope_filters, repo)
                for cl in bundle["claims"]
            ):
                continue
            candidates.append((row, bundle, _bundle_fields(bundle)))
        query_plan = None
        alias_df = {}
        if "query" in filters:
            query_plan = QueryPlan(
                filters["query"],
                [row["search_text"].lower() for row, _b, _f in candidates],
                field_lengths=[_bundle_field_lengths(fields) for _r, _b, fields in candidates],
            )
            alias_df = alias_cardinality(
                bundle["fm"].get("aliases") for _r, bundle, _f in candidates
            )
        rows_out = []
        for row, bundle, fields in candidates:
            if "query" in filters:
                detail = _text_score_detailed(
                    bundle, filters["query"], query_plan, fields=fields, alias_df=alias_df
                )
                if detail["exact_kind"] is None and detail["raw_score"] <= 0:
                    continue
            scopes = []
            for cl in bundle["claims"]:
                sc = _j(cl["scope_json"]) or {}
                if scope_filters and not _scope_match(sc, scope_filters, repo):
                    continue
                scopes.append(sc)
            if scope_filters and not scopes:
                continue
            fm = bundle["fm"]
            evidence = [
                {"key": r["source_key"], "snapshot": r["snapshot"], "observation": r["observation"], "verification": r["verification_status"]}
                for r in bundle["source_refs"]
            ]
            row_vendor, row_binding = _row_vendor_binding(row, repo.gov)
            rows_out.append({
                "id": row["id"],
                "vendor": row_vendor,
                "hardware_binding": row_binding,
                "support_status": fm.get("support_status"),
                "scope": scopes,
                "public_api": fm.get("public_api") or [],
                "constraints": fm.get("constraints") or [],
                "evidence": evidence,
                "gaps": fm.get("gaps") or [],
                "workflow_stage": row["workflow_stage"],
            })
        effective_vendor = _effective_vendor_filter(filters, repo.gov, default_to_primary=True) or ALL_VENDORS_SENTINEL
        return {"rows": rows_out, "total": len(rows_out), "status_view": status_filter, "effective_vendor": effective_vendor}
    finally:
        con.close()


def cmd_discover(
    root: Path,
    raw_filters: dict,
    *,
    knowledge_home=None,
    apply_exclusions=None,
) -> dict:
    con, meta, repo = open_valid_index(root)
    try:
        filters = normalize_filters(raw_filters, repo, allow_empty=True)
        rows = _rows(con, "SELECT * FROM cards ORDER BY id")
        return _discover_core(
            repo, rows, lambda row: _card_bundle(con, row), filters,
            knowledge_home=knowledge_home, apply_exclusions=apply_exclusions,
        )
    finally:
        con.close()


def _discover_core(
    repo,
    rows,
    bundle_getter,
    filters,
    query_texts=None,
    *,
    knowledge_home=None,
    apply_exclusions=None,
    fields_getter=None,
    fields_lengths_getter=None,
):
    status_filter = filters["status"]
    required_tags = {str(tag).casefold() for tag in (filters.get("tags") or [])}
    scope_filters = _scope_filters(filters)
    warnings: list[str] = []
    exclusions = _load_active_exclusions(knowledge_home, apply_exclusions, warnings)
    base_rows = []
    for row in rows:
        if not _row_passes_metadata(row, filters, required_tags, status_filter, gov=repo.gov, default_to_primary=False):
            continue
        if _match_active_exclusion(row, exclusions, scope_filters, repo) is not None:
            continue
        base_rows.append(row)
    bundles: dict[str, dict] = {}
    fields_by_id: dict[str, dict[str, str]] = {}
    lengths_by_id: dict[str, dict[str, float]] = {}
    if scope_filters or "query" in filters:
        scoped_rows = []
        for row in base_rows:
            bundle = bundle_getter(row)
            if scope_filters and not any(
                _scope_match(_j(cl["scope_json"]) or {}, scope_filters, repo)
                for cl in bundle["claims"]
            ):
                continue
            bundles[row["id"]] = bundle
            cid = row["id"]
            if fields_getter is not None:
                fields = fields_getter(row)
            else:
                fields = fields_by_id.get(cid)
                if fields is None:
                    fields = _bundle_fields(bundle)
            fields_by_id[cid] = fields
            if "query" in filters:
                if fields_lengths_getter is not None:
                    lengths = fields_lengths_getter(row)
                else:
                    lengths = lengths_by_id.get(cid)
                    if lengths is None:
                        lengths = _bundle_field_lengths(fields)
                lengths_by_id[cid] = lengths
            scoped_rows.append(row)
        base_rows = scoped_rows
    query_plan = None
    alias_df = {}
    if "query" in filters:
        query_plan = QueryPlan(
            filters["query"],
            [row["search_text"].lower() for row in base_rows],
            field_lengths=[lengths_by_id[row["id"]] for row in base_rows],
        )
        alias_df = alias_cardinality(
            bundles[row["id"]]["fm"].get("aliases") for row in base_rows
        )
    matched = []
    for row in base_rows:
        bundle = bundles.get(row["id"])
        if bundle is None:
            bundle = bundle_getter(row)
            bundles[row["id"]] = bundle
        if "query" in filters:
            fields = fields_by_id.get(row["id"])
            if fields is None:
                fields = _bundle_fields(bundle)
                fields_by_id[row["id"]] = fields
            detail = _text_score_detailed(
                bundle, filters["query"], query_plan, fields=fields, alias_df=alias_df
            )
            if detail["exact_kind"] is None and detail["raw_score"] <= 0:
                continue
        matched.append((row, bundle, scope_filters))
    domains, techs, profiles, types, raw_statuses, stages = Counter(), Counter(), Counter(), Counter(), Counter(), Counter()
    platforms, branches, vendors, hardware_bindings = Counter(), Counter(), Counter(), Counter()
    unknown_platform_cards = unknown_branch_cards = 0
    local_only_cards = 0
    for row, bundle, scope_filters in matched:
        if bundle["fm"].get("local_only") is True:
            local_only_cards += 1
        row_vendor, row_binding = _row_vendor_binding(row, repo.gov)
        vendors[row_vendor] += 1
        hardware_bindings[row_binding] += 1
        domains[row["domain"]] += 1
        techs[row["technology"]] += 1
        profiles[row["profile"]] += 1
        types[row["type"]] += 1
        raw_statuses[row["status"]] += 1
        stages[row["workflow_stage"]] += 1
        explicit_plats, explicit_branches = set(), set()
        for cl in bundle["claims"]:
            sc = _j(cl["scope_json"]) or {}
            if scope_filters and not _scope_match(sc, scope_filters, repo):
                continue
            for p in platform_values(sc.get("platforms", "unknown")):
                if p not in ("unknown", "any"):
                    explicit_plats.add(p)
            if sc.get("branch") and sc["branch"] not in ("unknown", "any"):
                explicit_branches.add(str(sc["branch"]))
        for p in explicit_plats:
            platforms[p] += 1
        for b in explicit_branches:
            branches[b] += 1
        if not explicit_plats:
            unknown_platform_cards += 1
        if not explicit_branches:
            unknown_branch_cards += 1
    vendor_registry = load_vendor_registry(repo.gov)
    effective_vendor = _effective_vendor_filter(filters, repo.gov, default_to_primary=False) or ALL_VENDORS_SENTINEL
    return {
        "cards": len(matched),
        "domains": dict(sorted(domains.items())),
        "technologies": dict(sorted(techs.items())),
        "profiles": dict(sorted(profiles.items())),
        "types": dict(sorted(types.items())),
        "statuses": dict(sorted(raw_statuses.items())),
        "workflow_stages": dict(sorted(stages.items())),
        "platforms": dict(sorted(platforms.items())),
        "branches": dict(sorted(branches.items())),
        "vendors": dict(sorted(vendors.items())),
        "hardware_bindings": dict(sorted(hardware_bindings.items())),
        "default_vendor": vendor_registry["default_vendor"],
        "effective_vendor": effective_vendor,
        "unknown": {"platform_cards": unknown_platform_cards, "branch_cards": unknown_branch_cards},
        "local_only_cards": local_only_cards,
        "status_view": status_filter,
    }


def _load_bundles(con):
    """Load card rows and their related rows once for batch reuse."""
    cards_rows = _rows(con, "SELECT * FROM cards ORDER BY id")
    grouped = {}
    for table in ("claims", "contracts", "variants", "source_refs"):
        by_card = defaultdict(list)
        for row in _rows(con, f"SELECT * FROM {table}"):
            by_card[row["card_id"]].append(row)
        grouped[table] = by_card
    bundles = {}
    for row in cards_rows:
        cid = row["id"]
        bundles[cid] = {
            "card": row,
            "fm": _j(row["fm_json"]),
            "claims": grouped["claims"].get(cid, []),
            "contracts": grouped["contracts"].get(cid, []),
            "variants": grouped["variants"].get(cid, []),
            "source_refs": grouped["source_refs"].get(cid, []),
        }
    return cards_rows, bundles


class QueryBatch:
    """Explicit batch session reusing one validated index connection and card data.

    open_valid_index() validates the index once on open; search, read, and
    discover reuse the loaded card rows, bundles, and search texts. A normal
    context exit re-runs open_valid_index() to ensure inputs and index stayed
    unchanged before closing the connection.
    """

    def __init__(
        self,
        root: Path | str,
        *,
        knowledge_home=None,
        apply_exclusions=None,
    ):
        self.root = Path(root).resolve()
        con, meta, repo = open_valid_index(self.root)
        self._closed = False
        self._con = con
        self._knowledge_home = knowledge_home
        self._apply_exclusions = apply_exclusions
        try:
            self._meta = meta
            self._repo = repo
            self._fingerprint = meta.get("fingerprint")
            self._rows, self._bundles = _load_bundles(con)
            self._rows_by_id = {row["id"]: row for row in self._rows}
            self._query_texts = [row["search_text"].lower() for row in self._rows]
            self._fields_cache: dict[str, dict[str, str]] = {}
            self._field_lengths_cache: dict[str, dict[str, float]] = {}
        except Exception:
            con.close()
            self._closed = True
            raise

    @property
    def meta(self) -> dict:
        return self._meta

    @property
    def repo(self):
        return self._repo

    @property
    def fingerprint(self) -> str | None:
        return self._fingerprint

    @property
    def closed(self) -> bool:
        return self._closed

    def _ensure_open(self) -> None:
        if self._closed:
            raise RuntimeError("query batch is closed")

    def _bundle_for(self, row) -> dict:
        return self._bundles[row["id"]]

    def _fields_for(self, row) -> dict[str, str]:
        cid = row["id"]
        fields = self._fields_cache.get(cid)
        if fields is None:
            fields = _bundle_fields(self._bundles[cid])
            self._fields_cache[cid] = fields
        return fields

    def _field_lengths_for(self, row) -> dict[str, float]:
        cid = row["id"]
        lengths = self._field_lengths_cache.get(cid)
        if lengths is None:
            lengths = _bundle_field_lengths(self._fields_for(row))
            self._field_lengths_cache[cid] = lengths
        return lengths

    def search(
        self,
        raw_filters: dict,
        *,
        limit: int = 20,
        allow_empty: bool = False,
        knowledge_home=None,
        apply_exclusions=None,
    ) -> dict:
        self._ensure_open()
        filters = normalize_filters(raw_filters, self._repo, allow_empty=allow_empty)
        return _search_core(
            self._repo, self._rows, self._bundle_for, filters,
            limit=limit, query_texts=self._query_texts,
            knowledge_home=self._knowledge_home if knowledge_home is None else knowledge_home,
            apply_exclusions=self._apply_exclusions if apply_exclusions is None else apply_exclusions,
            fields_getter=self._fields_for,
            fields_lengths_getter=self._field_lengths_for,
        )

    def discover(
        self,
        raw_filters: dict,
        *,
        knowledge_home=None,
        apply_exclusions=None,
    ) -> dict:
        self._ensure_open()
        filters = normalize_filters(raw_filters, self._repo, allow_empty=True)
        return _discover_core(
            self._repo, self._rows, self._bundle_for, filters,
            query_texts=self._query_texts,
            knowledge_home=self._knowledge_home if knowledge_home is None else knowledge_home,
            apply_exclusions=self._apply_exclusions if apply_exclusions is None else apply_exclusions,
            fields_getter=self._fields_for,
            fields_lengths_getter=self._field_lengths_for,
        )

    def read(self, ref: str, status: str | None = None, expect_sha256: str | None = None) -> dict:
        self._ensure_open()
        status_filter = normalize_status(status or "stable")
        cid = _resolve_visible(self._con, self._repo, ref, status_filter)
        row = self._rows_by_id[cid]
        _check_expect_sha(row, expect_sha256)
        return _read_card(row, self._bundles[cid], gov=self._repo.gov)

    def verify(self) -> None:
        self._ensure_open()
        con, meta, repo = open_valid_index(self.root)
        try:
            if meta.get("fingerprint") != self._fingerprint:
                raise KnowledgeError(
                    "index_stale",
                    "knowledge index changed during batch; rerun the batch",
                    hint="重新运行查询或评测",
                    exit_code=3,
                )
        finally:
            con.close()

    def close(self) -> None:
        if not self._closed:
            self._closed = True
            self._con.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        try:
            if exc_type is None and not self._closed:
                self.verify()
        finally:
            self.close()
        return False
