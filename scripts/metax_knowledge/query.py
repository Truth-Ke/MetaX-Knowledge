"""Query v1 semantics over the SQLite index (search/read/related/sources/matrix/discover/status)."""

from __future__ import annotations

import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

from .index import open_valid_index, status_info
from .loader import (
    KnowledgeError,
    normalize_branch,
    normalize_status,
    platform_values,
)
from .textmatch import (
    ASCII_TOKEN_RE,
    TEXT_TOKEN_RE,
    QueryPlan,
    cjk_ignored_token as _cjk_ignored_token,
    score_fields,
)

SCHEMA_VERSION = "metax-knowledge.cli.v1"
LOCAL_ONLY_WARNING = (
    "local_only: source license/access metadata flagged as restricted or unknown "
    "(local_only 标记：来源许可/访问元数据受限或未知)"
)
SHA_PREFIX_RE = re.compile(r"^[0-9a-f]{7,40}$")
LEVEL_RANK = {"alias": 0, "symbol": 0, "exact": 0, "title": 1, "filter": 2, "candidate": 3, "operator_usage": 4, "body": 4, None: 5}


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
    if {"domain", "technology", "profile"} <= out.keys():
        if not any(r["domain"] == out["domain"] and r["technology"] == out["technology"] and out["profile"] in r["profiles"] for r in repo.gov["routes"]):
            raise KnowledgeError("arg.illegal_route_filter", "domain/technology/profile combination is not registered", hint="检查 registries/routes.yaml", exit_code=2)
    if raw.get("platform") is not None:
        val = str(raw["platform"]).strip().lower()
        if val not in values.get("platforms", []):
            raise KnowledgeError("arg.unknown_platform", f"unknown platform: {val}", hint=f"已登记平台：{', '.join(values.get('platforms', []))}", exit_code=2)
        out["platform"] = val
    if raw.get("branch") is not None:
        out["branch"] = normalize_branch(str(raw["branch"]), repo.gov)
    if raw.get("framework") is not None:
        val = str(raw["framework"]).strip().lower()
        if val not in [f for f in values.get("frameworks", []) if f != "none"]:
            raise KnowledgeError("arg.unknown_framework", f"unknown framework: {val}", hint="已登记框架：sglang、vllm", exit_code=2)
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
    if not allow_empty and not any(k in out for k in ("query", "domain", "technology", "profile", "platform", "branch", "framework", "sdk", "commit", "operator", "contracts")):
        raise KnowledgeError("arg.empty_query", "search requires text or at least one filter", hint="提供 query 或 --domain/--platform/--operator 等过滤条件", exit_code=2)
    return out


def _visible(card_row, status_filter: str) -> bool:
    if status_filter == "stable":
        return card_row["status"] == "stable" and card_row["workflow_stage"] == "stable"
    return card_row["status"] == status_filter


def _scope_match(claim_scope: dict, filters: dict, repo) -> bool:
    values = _register_values(repo)
    if "platform" in filters:
        plats = platform_values(claim_scope.get("platforms", "unknown"))
        if "unknown" in plats or not plats:
            return False
        if "any" not in plats and filters["platform"] not in plats:
            return False
    if "branch" in filters:
        br = claim_scope.get("branch")
        if not br or br in ("unknown", "any"):
            return False
        try:
            br = normalize_branch(str(br), repo.gov)
        except KnowledgeError:
            return False
        if br != filters["branch"]:
            return False
    if "framework" in filters:
        fw = claim_scope.get("framework")
        if not fw or fw == "unknown":
            return False
        if fw != "any" and fw != filters["framework"]:
            return False
    if "sdk" in filters:
        sdk = claim_scope.get("sdk")
        if not sdk:
            return False
        vals = sdk if isinstance(sdk, list) else [sdk]
        if "any" not in vals and filters["sdk"] not in vals:
            return False
    if "commit" in filters:
        c = str(claim_scope.get("commit") or "")
        if not c or not (c.startswith(filters["commit"]) or filters["commit"].startswith(c)):
            return False
    return True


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


def _match_contract(contract: dict, operator_filter, req_contracts: dict):
    if operator_filter and contract["operator"] != operator_filter:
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
    """Lowercased searchable fields for one card bundle."""
    fm = bundle["fm"]
    aliases = [str(a) for a in fm.get("aliases") or []]
    constraints = [str(x) for x in fm.get("constraints") or []]
    symbols = [str(x) for x in fm.get("public_api") or []]
    symbols += [str(c["operator"]) for c in bundle["contracts"]]
    symbols += [str(v["variant_id"]) for v in bundle["variants"]]
    symbols += [str(cl["claim_id"]) for cl in bundle["claims"]]
    return {
        "symbol": "\n".join(s.casefold() for s in symbols),
        "alias_exact": "\n".join(a.casefold() for a in aliases),
        "alias": " ".join(aliases).casefold(),
        "title": str(fm.get("title", "")).casefold(),
        "description": str(fm.get("description", "")).casefold(),
        "tags": "",
        "constraints": " ".join(constraints).casefold(),
        "body": str(bundle["card"]["body"]).casefold(),
        "id": str(bundle["card"]["id"]).casefold(),
    }


def _text_score(bundle: dict, query: str, plan: QueryPlan | None = None):
    q = query.strip().casefold()
    tokens = TEXT_TOKEN_RE.findall(q)
    if tokens and not any(
        ASCII_TOKEN_RE.match(tok) or not _cjk_ignored_token(tok) for tok in tokens
    ):
        return 0.0, None
    fm = bundle["fm"]
    aliases = [str(a).casefold() for a in fm.get("aliases") or []]
    symbols = [str(x).casefold() for x in fm.get("public_api") or []]
    symbols += [str(c["operator"]).casefold() for c in bundle["contracts"]]
    symbols += [str(v["variant_id"]).casefold() for v in bundle["variants"]]
    symbols += [str(cl["claim_id"]).casefold() for cl in bundle["claims"]]
    title = str(fm.get("title", "")).casefold()
    if q:
        if any(q == a for a in aliases):
            return 100.0, "alias"
        if any(q == s for s in symbols):
            return 90.0, "symbol"
        if q == title:
            return 70.0, "title"
    if plan is None:
        plan = QueryPlan(query, texts=None)
    return score_fields(plan, _bundle_fields(bundle))


def cmd_search(root: Path, raw_filters: dict, *, limit: int = 20) -> dict:
    con, meta, repo = open_valid_index(root)
    try:
        filters = normalize_filters(raw_filters, repo)
        cards_rows = _rows(con, "SELECT * FROM cards")
        return _search_core(repo, cards_rows, lambda row: _card_bundle(con, row), filters, limit=limit)
    finally:
        con.close()


def _search_core(repo, cards_rows, bundle_getter, filters, *, limit=20, query_texts=None):
    has_contract_query = "operator" in filters or "contracts" in filters
    status_filter = filters["status"]
    warnings = []
    local_only_ids = []
    if query_texts is None:
        query_texts = [row["search_text"].lower() for row in cards_rows] if "query" in filters else None
    query_plan = (
        QueryPlan(filters["query"], query_texts)
        if "query" in filters else None
    )
    hits = []
    for row in cards_rows:
        if not _visible(row, status_filter):
            continue
        if "domain" in filters and row["domain"] != filters["domain"]:
            continue
        if "technology" in filters and row["technology"] != filters["technology"]:
            continue
        if "profile" in filters and row["profile"] != filters["profile"]:
            continue
        bundle = bundle_getter(row)
        scope_filters = {k: filters[k] for k in ("platform", "branch", "framework", "sdk", "commit") if k in filters}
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
        if has_contract_query:
            if not contract_matched and not usage_matches:
                continue
            if "query" in filters:
                score, _ = _text_score(bundle, filters["query"], query_plan)
                if score <= 0:
                    continue
        else:
            if "query" in filters:
                score, level = _text_score(bundle, filters["query"], query_plan)
                if score <= 0:
                    continue
            else:
                score, level = 1.0, "filter"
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
        # pending markers from blocked evidence in matched claims
        pending = list(dict.fromkeys(pending + [f"evidence_blocked:{k}" for k in sorted(set(blocked_keys))]))
        evidence_keys = sorted({k for cl in matched_claims for k in (_j(cl["evidence_json"]) or [])})
        matched_claim_ids = [cl["claim_id"] for cl in matched_claims]
        matched_claim_ids.sort()
        local_only = bundle["fm"].get("local_only") is True
        if local_only:
            local_only_ids.append(row["id"])
        hits.append({
            "id": row["id"],
            "title": row["title"],
            "status": row["status"],
            "local_only": local_only,
            "distribution_scope": "local_only" if local_only else "normal",
            "card_sha256": row["sha256"],
            "matched_claims": matched_claim_ids,
            "matched_contracts": matched_contracts,
            "variant_ids": variant_ids,
            "matched_operator_usages": usage_matches,
            "operator_usage_only": bool(usage_matches) and not contract_matched,
            "match_level": level,
            "pending": pending,
            "evidence_keys": evidence_keys,
            "workflow_stage": row["workflow_stage"],
            "_score": score if has_contract_query or "query" in filters else 1.0,
        })
    hits.sort(key=lambda h: (-h["_score"], LEVEL_RANK.get(h["match_level"], 5), h["id"]))
    for h in hits:
        h.pop("_score", None)
    total = len(hits)
    hits = hits[: max(0, int(limit))]
    usage_hit_ids = sorted(h["id"] for h in hits if h.get("operator_usage_only"))
    visible_local_only_ids = sorted(h["id"] for h in hits if h.get("local_only"))
    if visible_local_only_ids:
        warnings.append(f"{LOCAL_ONLY_WARNING}: {', '.join(visible_local_only_ids)}")
    return {
        "hits": hits,
        "total": total,
        "status_view": status_filter,
        "usage_hit_ids": usage_hit_ids,
        "local_only_hit_ids": visible_local_only_ids,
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


def _read_card(row, bundle: dict) -> dict:
    cid = row["id"]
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
    warnings = [f"{LOCAL_ONLY_WARNING}: {cid}"] if local_only else []
    return {
        "id": cid,
        "path": row["path"],
        "status": row["status"],
        "local_only": local_only,
        "distribution_scope": "local_only" if local_only else "normal",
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
        return _read_card(row, _card_bundle(con, row))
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


def cmd_matrix(root: Path, raw_filters: dict) -> dict:
    con, meta, repo = open_valid_index(root)
    try:
        filters = normalize_filters(raw_filters, repo, allow_empty=True)
        status_filter = filters["status"]
        query_plan = None
        if "query" in filters:
            all_rows = _rows(con, "SELECT search_text FROM cards")
            query_plan = QueryPlan(filters["query"], [r["search_text"].lower() for r in all_rows])
        rows = []
        for row in _rows(con, "SELECT * FROM cards WHERE type='Capability' ORDER BY id"):
            if not _visible(row, status_filter):
                continue
            if "domain" in filters and row["domain"] != filters["domain"]:
                continue
            if "technology" in filters and row["technology"] != filters["technology"]:
                continue
            if "profile" in filters and row["profile"] != filters["profile"]:
                continue
            if "query" in filters:
                score, _ = _text_score(_card_bundle(con, row), filters["query"], query_plan)
                if score <= 0:
                    continue
            bundle = _card_bundle(con, row)
            scope_filters = {k: filters[k] for k in ("platform", "branch", "framework", "sdk", "commit") if k in filters}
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
            rows.append({
                "id": row["id"],
                "support_status": fm.get("support_status"),
                "scope": scopes,
                "public_api": fm.get("public_api") or [],
                "constraints": fm.get("constraints") or [],
                "evidence": evidence,
                "gaps": fm.get("gaps") or [],
                "workflow_stage": row["workflow_stage"],
            })
        return {"rows": rows, "total": len(rows), "status_view": status_filter}
    finally:
        con.close()


def cmd_discover(root: Path, raw_filters: dict) -> dict:
    con, meta, repo = open_valid_index(root)
    try:
        filters = normalize_filters(raw_filters, repo, allow_empty=True)
        rows = _rows(con, "SELECT * FROM cards ORDER BY id")
        return _discover_core(repo, rows, lambda row: _card_bundle(con, row), filters)
    finally:
        con.close()


def _discover_core(repo, rows, bundle_getter, filters, query_texts=None):
    status_filter = filters["status"]
    if query_texts is None:
        query_texts = [row["search_text"].lower() for row in rows] if "query" in filters else None
    query_plan = (
        QueryPlan(filters["query"], query_texts)
        if "query" in filters else None
    )
    matched = []
    for row in rows:
        if not _visible(row, status_filter):
            continue
        if "domain" in filters and row["domain"] != filters["domain"]:
            continue
        if "technology" in filters and row["technology"] != filters["technology"]:
            continue
        if "profile" in filters and row["profile"] != filters["profile"]:
            continue
        if "query" in filters:
            score, _ = _text_score(bundle_getter(row), filters["query"], query_plan)
            if score <= 0:
                continue
        bundle = bundle_getter(row)
        scope_filters = {k: filters[k] for k in ("platform", "branch", "framework", "sdk", "commit") if k in filters}
        if scope_filters:
            if not any(_scope_match(_j(cl["scope_json"]) or {}, scope_filters, repo) for cl in bundle["claims"]):
                continue
        matched.append((row, bundle, scope_filters))
    domains, techs, profiles, types, raw_statuses, stages = Counter(), Counter(), Counter(), Counter(), Counter(), Counter()
    platforms, branches = Counter(), Counter()
    unknown_platform_cards = unknown_branch_cards = 0
    local_only_cards = 0
    for row, bundle, scope_filters in matched:
        if bundle["fm"].get("local_only") is True:
            local_only_cards += 1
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

    def __init__(self, root: Path | str):
        self.root = Path(root).resolve()
        con, meta, repo = open_valid_index(self.root)
        self._closed = False
        self._con = con
        try:
            self._meta = meta
            self._repo = repo
            self._fingerprint = meta.get("fingerprint")
            self._rows, self._bundles = _load_bundles(con)
            self._rows_by_id = {row["id"]: row for row in self._rows}
            self._query_texts = [row["search_text"].lower() for row in self._rows]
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

    def search(self, raw_filters: dict, *, limit: int = 20, allow_empty: bool = False) -> dict:
        self._ensure_open()
        filters = normalize_filters(raw_filters, self._repo, allow_empty=allow_empty)
        return _search_core(
            self._repo, self._rows, self._bundle_for, filters,
            limit=limit, query_texts=self._query_texts,
        )

    def discover(self, raw_filters: dict) -> dict:
        self._ensure_open()
        filters = normalize_filters(raw_filters, self._repo, allow_empty=True)
        return _discover_core(
            self._repo, self._rows, self._bundle_for, filters,
            query_texts=self._query_texts,
        )

    def read(self, ref: str, status: str | None = None, expect_sha256: str | None = None) -> dict:
        self._ensure_open()
        status_filter = normalize_status(status or "stable")
        cid = _resolve_visible(self._con, self._repo, ref, status_filter)
        row = self._rows_by_id[cid]
        _check_expect_sha(row, expect_sha256)
        return _read_card(row, self._bundles[cid])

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
