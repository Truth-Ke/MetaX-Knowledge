"""Full-repository lint for governance, evidence, review, navigation, and links."""

from __future__ import annotations

import hashlib
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

from .loader import (
    BEGIN_MARK,
    END_MARK,
    SHA40_RE,
    KnowledgeError,
    expected_index_text,
    index_dirs,
    load_governance,
    load_yaml_file,
    parse_links,
    platform_values,
    resolve_link,
    route_for_rel,
    split_frontmatter,
    valid_actor,
    validate_schema,
)
from .scope_gate import evaluate_card_scope
from .vendors import (
    HARDWARE_BINDINGS,
    all_allowed_vendors,
    exclusive_vendor_for_route,
    load_vendor_registry,
    vendor_for_platform,
)

AT_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
CONFLICT_MARKER_RE = re.compile(r"^(?:<{7}|={7}|>{7})")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")


def _conflict_marker_lines(text: str, *, markdown: bool = False) -> list[int]:
    """Return 1-based line numbers of Git conflict markers; skip Markdown fences."""
    found: list[int] = []
    fence_char = None
    fence_len = 0
    for lineno, line in enumerate(text.splitlines(), start=1):
        if markdown:
            m = FENCE_RE.match(line)
            if m:
                marker = m.group(1)
                if fence_char is None:
                    fence_char, fence_len = marker[0], len(marker)
                elif (
                    marker[0] == fence_char
                    and len(marker) >= fence_len
                    and line.strip() == marker[0] * len(marker)
                ):
                    fence_char = None
                    fence_len = 0
                continue
            if fence_char is not None:
                continue
        if CONFLICT_MARKER_RE.match(line):
            found.append(lineno)
    return found


def _valid_verified_at(value) -> bool:
    if not isinstance(value, str) or not AT_RE.fullmatch(value):
        return False
    try:
        datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return False
    return True


def _heading_anchors(body: str) -> set[str]:
    return {m.group(1).strip() for m in re.finditer(r"^#{1,6}\s+(.+?)\s*$", body, re.M)}


def _add(errs, code, path, field, message, hint):
    errs.append({"code": code, "path": path, "field": field, "message": message, "hint": hint})


def _lower_values(value) -> set[str]:
    if value is None:
        return set()
    if isinstance(value, str):
        return {value.strip().lower()}
    if isinstance(value, (list, tuple, set)):
        return {str(v).strip().lower() for v in value if str(v).strip()}
    return {str(value).strip().lower()}


def _claim_platforms(scope: dict) -> set[str]:
    return _lower_values((scope or {}).get("platforms"))


def _observation_platforms(obs: dict) -> set[str]:
    env = obs.get("environment") if isinstance(obs.get("environment"), dict) else {}
    vals: set[str] = set()
    for key in ("chip", "chips", "platform", "platforms", "device", "devices"):
        if key in env:
            vals |= _lower_values(env.get(key))
    # Some local material observations put the platform in package_identity.
    pkg = obs.get("package_identity") if isinstance(obs.get("package_identity"), dict) else {}
    for key in ("chip", "platform", "platforms"):
        if key in pkg:
            vals |= _lower_values(pkg.get(key))
    return vals


def _scope_matches_observation(claim: dict, obs: dict) -> bool:
    scope = claim.get("scope") if isinstance(claim.get("scope"), dict) else {}
    cplats = _claim_platforms(scope)
    oplats = _observation_platforms(obs)
    if not cplats or cplats == {"unknown"}:
        return False
    if cplats == {"any"}:
        if not oplats:
            return False
    elif not (cplats & oplats):
        return False
    env = obs.get("environment") if isinstance(obs.get("environment"), dict) else {}
    for dim in ("framework", "branch", "technology"):
        wanted = scope.get(dim)
        if wanted is None:
            continue
        actual = env.get(dim)
        if actual is not None and str(wanted).strip().lower() != str(actual).strip().lower():
            return False
    return True


def _verify_observation_original_hash(root: Path, obs: dict, snapshots: dict) -> tuple[bool, str]:
    mat = obs.get("original_material") if isinstance(obs.get("original_material"), dict) else {}
    resource = str(mat.get("resource") or "").strip()
    declared = mat.get("sha256")
    if not resource:
        return False, "missing original_material.resource"
    if not isinstance(declared, str) or not re.fullmatch(r"[0-9a-f]{64}", declared):
        return False, "missing or invalid original_material.sha256"
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", resource):
        # Remote material is only verifiable offline through a pinned snapshot
        # recording the same original-file sha256.
        locator = mat.get("locator")
        for rec in snapshots.values():
            data = rec["data"] if isinstance(rec, dict) else getattr(rec, "data", {})
            if not isinstance(data, dict) or data.get("source_id") != obs.get("source_id"):
                continue
            if data.get("retrieval_status") not in ("verified",):
                continue
            for f in data.get("files") or []:
                if not isinstance(f, dict) or f.get("sha256") != declared:
                    continue
                if locator and f.get("path") not in (locator, str(locator).lstrip("./")):
                    continue
                return True, ""
        return False, "remote original material has no matching pinned snapshot sha256"
    path = Path(resource)
    if path.is_absolute() or ".." in path.parts or "\\" in resource:
        return False, f"unsafe local original_material.resource: {resource}"
    target = (root / resource).resolve()
    try:
        target.relative_to(root.resolve())
    except ValueError:
        return False, f"original material escapes repository: {resource}"
    if not target.is_file():
        return False, f"original material missing: {resource}"
    actual = hashlib.sha256(target.read_bytes()).hexdigest()
    if actual != declared:
        return False, f"original material sha256 mismatch for {resource}"
    return True, ""


def _observation_complete(obs: dict) -> bool:
    return obs.get("verification_status") in ("verified", "complete") and not (obs.get("gaps") or [])


def _is_migration_source_id(source_id, gov: dict) -> bool:
    ids = {
        str(x).lower()
        for x in ((gov.get("values") or {}).get("migration_source_ids")
                  or ["metax-sglang-wiki", "metax-kernelwiki"])
    }
    sid = str(source_id or "").lower()
    return sid in ids or "wiki" in sid


def _source_is_first_party(root: Path, src: dict, snapshots: dict, observations: dict, gov: dict) -> bool:
    """First-party/non-migration evidence: fixed repo/observation/local material,
    excluding legacy wiki migration-origin snapshots and provenance-only sources.
    """
    if not isinstance(src, dict):
        return False
    if src.get("snapshot"):
        rec = snapshots.get(src["snapshot"])
        data = rec.get("data") if isinstance(rec, dict) else getattr(rec, "data", None)
        if not isinstance(data, dict):
            return False
        snap_id = str(src["snapshot"]).lower()
        note = str(data.get("note") or "").lower()
        if _is_migration_source_id(data.get("source_id"), gov) or "wiki" in snap_id:
            return False
        if "migration-origin" in note or "provenance metadata only" in note:
            return False
        if data.get("retrieval_status") in ("blocked", "pending"):
            return False
        return True
    if src.get("observation"):
        rec = observations.get(src["observation"])
        data = rec.get("data") if isinstance(rec, dict) else getattr(rec, "data", None)
        if not isinstance(data, dict):
            return False
        if _is_migration_source_id(data.get("source_id"), gov):
            return False
        if data.get("verification_status") in ("blocked", "unverified"):
            return False
        return True
    resource = str(src.get("resource") or "")
    if resource and not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", resource):
        rel = Path(resource)
        if rel.is_absolute() or ".." in rel.parts or "\\" in resource:
            return False
        target = (root / resource).resolve()
        try:
            target.relative_to(root.resolve())
        except ValueError:
            return False
        return target.is_file()
    return False


def _claimed_evidence_keys(fm: dict) -> set:
    keys = set()
    for claim in fm.get("claims") or []:
        if not isinstance(claim, dict):
            continue
        for k in claim.get("evidence") or []:
            keys.add(k)
    return keys


def _is_legacy_wiki_provenance(src: dict, snapshots: dict, observations: dict, gov: dict) -> bool:
    if src.get("snapshot"):
        rec = snapshots.get(src["snapshot"])
        data = rec.get("data") if isinstance(rec, dict) else getattr(rec, "data", None)
        if isinstance(data, dict) and _is_migration_source_id(data.get("source_id"), gov):
            return True
    resource = str(src.get("resource") or "").lower()
    return "metax-sglang-wiki" in resource or "kernelwiki" in resource or "metax-kernelwiki" in resource


def _source_requires_local_only(fm: dict, src_key, src: dict, snapshots: dict, observations: dict,
                               registries: dict, gov: dict) -> bool:
    """Whether a restricted/unknown-license source imposes local_only.

    Uncited reference-only legacy wiki migration provenance URLs (role:
    reference, key absent from every claim evidence) do not impose the
    restriction on cards whose technical proof comes from other sources.
    Evidence usage, restricted observations, and other restricted sources do.
    """
    if not isinstance(src, dict) or not _source_registry_restricted(src, snapshots, observations, registries):
        return False
    if src.get("observation"):
        return True
    if src_key in _claimed_evidence_keys(fm):
        return True
    if src.get("role") == "reference" and _is_legacy_wiki_provenance(src, snapshots, observations, gov):
        return False
    return True


def _source_registry_restricted(src: dict, snapshots: dict, observations: dict, registries: dict) -> bool:
    source_id = None
    if src.get("snapshot") in snapshots:
        data = snapshots[src["snapshot"]].get("data") if isinstance(snapshots[src["snapshot"]], dict) else getattr(snapshots[src["snapshot"]], "data", None)
        if isinstance(data, dict):
            source_id = data.get("source_id")
    elif src.get("observation") in observations:
        data = observations[src["observation"]].get("data") if isinstance(observations[src["observation"]], dict) else getattr(observations[src["observation"]], "data", None)
        if isinstance(data, dict):
            source_id = data.get("source_id")
    reg_rec = registries.get(source_id) if source_id else None
    reg = reg_rec.get("data") if isinstance(reg_rec, dict) else None
    if not isinstance(reg, dict):
        return False
    access = str(reg.get("access") or "").strip().lower()
    license_v = str(reg.get("license") or "").strip().lower()
    return access in ("restricted", "unknown") or license_v in ("", "unknown")


def stable_promotion_errors(root: Path | str, fm: dict, body: str, rel_path: str,
                            snapshots: dict, observations: dict, gov: dict, *,
                            check_basic: bool = True, registries: dict | None = None) -> list[dict]:
    """Return governance blockers for promoting a card to stable.

    Shared by lint and the explicit review CLI so both reject migration-only
    cards, unresolved gaps, legacy draft tags, experimental stable claims
    without a matched complete observation/original hash, and local_only
    stable cards without first-party non-migration evidence.  local_only marks
    restricted/unknown source license or access metadata; it is not a
    correctness shortcut.
    """
    root = Path(root).resolve()
    errs: list[dict] = []
    claims = [c for c in (fm.get("claims") or []) if isinstance(c, dict)]
    if not claims:
        _add(errs, "stable.claims_missing", rel_path, "claims",
             "stable card requires at least one verifiable claim", "补充带 scope/evidence 的 claims")
    elif all(c.get("kind") == "migration" for c in claims):
        _add(errs, "stable.migration_only", rel_path, "claims",
             "migration-only card cannot become stable", "补充经独立核对的一手 claim/evidence，而非仅迁移摘要")
    if fm.get("gaps"):
        _add(errs, "stable.gaps", rel_path, "gaps",
             "stable card must not carry unresolved gaps", "解决并移除 gaps，或保持 draft")
    sources_by_key = {
        s.get("key"): s for s in (fm.get("sources") or []) if isinstance(s, dict)
    }
    if fm.get("local_only") is True:
        nonmig = [
            (i, c) for i, c in enumerate(fm.get("claims") or [])
            if isinstance(c, dict) and c.get("kind") != "migration"
        ]
        if not nonmig:
            _add(errs, "stable.local_only_evidence", rel_path, "claims",
                 "local_only stable requires first-party non-migration evidence; legacy wiki migration claims do not qualify",
                 "补充固定的一手源码/文档/观测/本地材料 claim/evidence；仅迁移 wiki 内容保持 draft 或退役")
        else:
            for idx, claim in nonmig:
                keys = claim.get("evidence") or []
                if not any(
                    sources_by_key.get(k) and _source_is_first_party(root, sources_by_key[k], snapshots, observations, gov)
                    for k in keys
                ):
                    _add(errs, "stable.local_only_evidence", rel_path, f"claims[{idx}].evidence",
                         "local_only stable claim requires first-party non-migration evidence; legacy wiki migration snapshots do not qualify",
                         "引用固定的一手源码/文档/观测/本地材料，而非旧 wiki 迁移来源")
    elif registries is not None:
        for src_key, src in sources_by_key.items():
            if _source_requires_local_only(fm, src_key, src, snapshots, observations, registries, gov):
                _add(errs, "local_only.required", rel_path, "local_only",
                     f"source {src_key!r} uses restricted/unknown-license evidence; keep local_only: true and license metadata",
                     "保留 local_only 与来源 registry 许可字段；仅未引用 reference 旧 Wiki provenance 元数据可豁免")
                break
    if check_basic:
        for idx, claim in enumerate(fm.get("claims") or []):
            if not isinstance(claim, dict):
                continue
            if not (claim.get("evidence") or []):
                _add(errs, "claim.empty_evidence", rel_path, f"claims[{idx}].evidence",
                     "stable claim must have non-empty evidence", "引用本卡 sources key 或保持 draft")
        if not (fm.get("sources") or []):
            _add(errs, "evidence.empty_sources", rel_path, "sources",
                 "stable card requires sources", "补充固定来源或本地材料相对路径")
        for i, src in enumerate(fm.get("sources") or []):
            if isinstance(src, dict) and src.get("snapshot") in snapshots:
                sd = snapshots[src["snapshot"]]
                data = sd.get("data") if isinstance(sd, dict) else getattr(sd, "data", {})
                if isinstance(data, dict) and data.get("retrieval_status") in ("blocked", "pending"):
                    _add(errs, "evidence.blocked", rel_path, f"sources[{i}].snapshot",
                         f"stable card uses {data['retrieval_status']} snapshot {src['snapshot']}",
                         "保持 draft 或取得可用证据")

    # Controlled tags apply to new stable cards only; legacy drafts remain valid.
    tag_registry = gov.get("tags") or {}
    if tag_registry:
        tags = fm.get("tags") or []
        dims: set[str] = set()
        for tag in tags:
            definition = tag_registry.get(tag)
            if not isinstance(definition, dict):
                _add(errs, "tag.unknown", rel_path, "tags",
                     f"unregistered tag {tag!r} on stable card", "使用 governance/registries/tags.yaml 中的受控标签")
            else:
                dims.add(str(definition.get("dimension")))
        if "task" not in dims:
            _add(errs, "tag.task", rel_path, "tags",
                 "stable card requires at least one task.* tag", "添加受控 task.* 标签，例如 task.validation")
        if "topic" not in dims:
            _add(errs, "tag.topic", rel_path, "tags",
                 "stable card requires at least one topic.* tag", "添加受控 topic.* 标签，例如 topic.precision")

    support = fm.get("support_status")
    relevant_claims = []
    if support == "experimental":
        relevant_claims = list(claims)
    else:
        relevant_claims = [c for c in claims if c.get("kind") == "experiment"]
    if relevant_claims:
        for idx, claim in enumerate(fm.get("claims") or []):
            if not isinstance(claim, dict):
                continue
            if claim not in relevant_claims:
                continue
            evidence_keys = claim.get("evidence") or []
            candidates = []
            for key in evidence_keys:
                src = sources_by_key.get(key)
                if not src or not src.get("observation"):
                    continue
                obs = observations.get(src["observation"])
                if not obs:
                    continue
                od = obs["data"] if isinstance(obs, dict) else getattr(obs, "data", {})
                if isinstance(od, dict):
                    candidates.append((src["observation"], od))
            matched = any(
                _observation_complete(od) and _scope_matches_observation(claim, od)
                and _verify_observation_original_hash(root, od, snapshots)[0]
                for _oid, od in candidates
            )
            if matched:
                continue
            _add(
                errs, "stable.experimental_observation", rel_path,
                f"claims[{idx}].evidence",
                "experimental stable claim requires a matched complete observation (verified/complete, no gaps, matching platform scope)",
                "引用完整观测并匹配 claim scope；无硬件观测则保持 draft 或非 experimental",
            )
            complete_without_hash = []
            for oid, od in candidates:
                if not _observation_complete(od):
                    continue
                ok, reason = _verify_observation_original_hash(root, od, snapshots)
                if not ok:
                    complete_without_hash.append(f"{oid}: {reason}")
            if complete_without_hash:
                _add(
                    errs, "stable.experimental_original_hash", rel_path,
                    f"claims[{idx}].evidence",
                    "experimental stable original material hash is not verifiable: " + "; ".join(complete_without_hash),
                    "记录 original_material.sha256 并确保本地材料文件哈希或固定快照 sha256 匹配",
                )
    return errs


def lint_repo(root: Path | str) -> list[dict]:
    root = Path(root).resolve()
    errs: list[dict] = []
    gov = load_governance(root)
    values = gov["values"]
    platforms_allowed = set(values.get("platforms") or [])
    branches = values.get("branches") or {}
    branch_aliases = {a: k for k, vals in branches.items() for a in (vals or [])}

    def norm_branch(v):
        return v if v in branches else branch_aliases.get(v)

    # ---------------- sources ----------------
    registries, snapshots, observations = {}, {}, {}
    for sub, store in (("registry", registries), ("snapshots", snapshots), ("observations", observations)):
        d = root / "sources" / sub
        if not d.exists():
            continue
        schema_name = {"registry": "source", "snapshots": "snapshot", "observations": "observation"}[sub]
        for p in sorted(d.glob("*.yaml")):
            rel = p.relative_to(root).as_posix()
            raw_text = p.read_text(encoding="utf-8")
            for lineno in _conflict_marker_lines(raw_text):
                _add(errs, "git.conflict_marker", rel, "body",
                     f"unresolved Git conflict marker at line {lineno}",
                     "解决合并冲突并移除冲突标记")
            try:
                data = load_yaml_file(p)
            except KnowledgeError as exc:
                _add(errs, exc.code, rel, "", exc.message, exc.hint)
                continue
            for e in validate_schema(data, gov["schemas"][schema_name], rel):
                _add(errs, e["code"], rel, e["field"], e["message"], e["hint"])
            if isinstance(data, dict):
                store[p.stem] = {"path": rel, "data": data}
    for sid, rec in snapshots.items():
        d = rec["data"]
        if isinstance(d, dict) and d.get("source_id") not in registries:
            _add(errs, "source.ref", rec["path"], "source_id", f"unknown source_id {d.get('source_id')!r}", "先在 sources/registry 登记")
        if isinstance(d, dict) and d.get("retrieval_status") == "verified_remote" and not d.get("remote_check"):
            _add(errs, "source.remote_check", rec["path"], "remote_check", "verified_remote snapshot requires remote_check file/blob records", "补充远程核对文件与 blob 或保持 blocked/pending")
    for oid, rec in observations.items():
        d = rec["data"]
        if isinstance(d, dict) and d.get("source_id") not in registries:
            _add(errs, "source.ref", rec["path"], "source_id", f"unknown source_id {d.get('source_id')!r}", "先在 sources/registry 登记")

    # ---------------- cards ----------------
    cards, path_to_id, seen_ids = [], {}, set()
    knowledge = root / "knowledge"
    for p in sorted(knowledge.rglob("*.md")) if knowledge.exists() else []:
        rel = p.relative_to(root).as_posix()
        if p.name == "index.md":
            continue
        try:
            route = route_for_rel(rel, gov)
        except KnowledgeError as exc:
            _add(errs, exc.code, rel, "path", exc.message, exc.hint)
            continue
        if route is None:
            continue
        raw_text = p.read_text(encoding="utf-8")
        for lineno in _conflict_marker_lines(raw_text, markdown=True):
            _add(errs, "git.conflict_marker", rel, "body",
                 f"unresolved Git conflict marker at line {lineno}",
                 "解决合并冲突并移除冲突标记")
        try:
            fm, body = split_frontmatter(raw_text, rel)
        except KnowledgeError as exc:
            _add(errs, exc.code, rel, "", exc.message, exc.hint)
            continue
        for e in validate_schema(fm, gov["schemas"]["card"], rel):
            _add(errs, e["code"], rel, e["field"], e["message"], e["hint"])
        if not isinstance(fm, dict):
            continue
        if fm.get("type") != route["okf_type"]:
            _add(errs, "path.type", rel, "type", f"profile {route['profile']} requires {route['okf_type']}, got {fm.get('type')}", "按路径 Profile 设置 type")
        prof = gov["profiles"].get(route["profile"], {})
        for req in prof.get("required", []):
            if req not in fm:
                _add(errs, "profile.required", rel, req, f"profile {route['profile']} requires field {req!r}", "补充 Profile 必填字段")
        if route["id"] in seen_ids:
            _add(errs, "card.duplicate_id", rel, "id", f"duplicate card id {route['id']}", "调整路径或删除重复卡")
        seen_ids.add(route["id"])
        path_to_id[rel] = route["id"]
        card = {
            "id": route["id"], "rel_path": rel, "fm": fm, "body": body,
            "profile": route["profile"], "domain": route["domain"],
            "technology": route["technology"], "path": p,
        }
        cards.append(card)
    cards_by_id = {c["id"]: c for c in cards}
    for c in cards:
        rel, fm, body = c["rel_path"], c["fm"], c["body"]
        status = fm.get("status")
        if fm.get("support_status") is not None and fm["support_status"] not in values.get("support_statuses", []):
            _add(errs, "registry.value", rel, "support_status", f"unknown support_status {fm['support_status']!r}", "使用 registries/values.yaml 中的值")
        if fm.get("platforms") is not None:
            for plat in fm["platforms"]:
                if plat not in platforms_allowed and plat not in ("unknown", "any"):
                    _add(errs, "registry.value", rel, "platforms", f"unknown platform {plat!r}", "使用已登记平台")
        allowed_vendors = all_allowed_vendors(gov)
        vendor_registry = load_vendor_registry(gov)
        shared_vendor = vendor_registry["shared_vendor"]
        if fm.get("vendor") is not None:
            vendor_val = fm.get("vendor")
            if not isinstance(vendor_val, str) or vendor_val.strip().lower() not in allowed_vendors:
                _add(errs, "registry.value", rel, "vendor",
                     f"unknown vendor {vendor_val!r}", "使用 vendors.yaml 已登记厂商或 shared")
        if fm.get("hardware_binding") is not None:
            binding_val = fm.get("hardware_binding")
            if not isinstance(binding_val, str) or binding_val.strip().lower() not in HARDWARE_BINDINGS:
                _add(errs, "registry.value", rel, "hardware_binding",
                     f"unknown hardware_binding {binding_val!r}", "使用 vendor_specific 或 hardware_agnostic")
        if status != "deprecated":
            v_norm = str(fm["vendor"]).strip().lower() if isinstance(fm.get("vendor"), str) else None
            b_norm = (
                str(fm["hardware_binding"]).strip().lower()
                if isinstance(fm.get("hardware_binding"), str) else None
            )
            if b_norm == "vendor_specific" and v_norm == shared_vendor:
                _add(errs, "vendor.binding_mismatch", rel, "hardware_binding",
                     f"vendor={v_norm!r} cannot use hardware_binding={b_norm!r}",
                     "shared 卡使用 hardware_agnostic，厂商卡使用 vendor_specific")
            if b_norm == "hardware_agnostic" and v_norm is not None and v_norm != shared_vendor:
                _add(errs, "vendor.binding_mismatch", rel, "hardware_binding",
                     f"vendor={v_norm!r} cannot use hardware_binding={b_norm!r}",
                     "共享/硬件无关卡使用 vendor=shared 与 hardware_binding=hardware_agnostic")
            route_vendor = exclusive_vendor_for_route(c["domain"], c["technology"], gov)
            if route_vendor is not None:
                route_bad = []
                if v_norm == shared_vendor:
                    route_bad.append(f"vendor={v_norm!r}")
                elif v_norm is not None and v_norm != route_vendor:
                    route_bad.append(f"vendor={v_norm!r} (requires {route_vendor!r})")
                if b_norm == "hardware_agnostic":
                    route_bad.append(f"hardware_binding={b_norm!r}")
                if route_bad:
                    _add(errs, "vendor.binding_mismatch", rel, "vendor",
                         f"vendor-exclusive route {c['domain']}/{c['technology']} requires vendor={route_vendor!r} + vendor_specific; got {', '.join(route_bad)}",
                         "厂商独占域/技术路径的卡片必须标记对应 vendor 与 vendor_specific")
            platform_vendors = []
            for plat in fm.get("platforms") or []:
                pv = vendor_for_platform(str(plat), gov)
                if pv:
                    platform_vendors.append((str(plat), pv))
            if platform_vendors:
                owner_set = {pv for _plat, pv in platform_vendors}
                if v_norm == shared_vendor or b_norm == "hardware_agnostic":
                    _add(errs, "vendor.binding_mismatch", rel, "vendor",
                         f"card declares vendor platform(s) {[p for p, _ in platform_vendors]} but vendor={fm.get('vendor')!r}/hardware_binding={fm.get('hardware_binding')!r}",
                         "含具体厂商平台的卡片应标记对应 vendor 与 vendor_specific")
                elif v_norm is not None and v_norm != shared_vendor and v_norm not in owner_set:
                    _add(errs, "vendor.binding_mismatch", rel, "vendor",
                         f"vendor={v_norm!r} conflicts with platform(s) {[p for p, _ in platform_vendors]} owned by {sorted(owner_set)}",
                         "令封面 vendor 与平台归属一致")
        if status != "deprecated":
            verify_tags = sorted({
                str(tag).strip() for tag in (fm.get("tags") or [])
                if isinstance(tag, str) and str(tag).strip().startswith("verify.")
            })
            if len(verify_tags) > 1:
                _add(errs, "tag.verify_conflict", rel, "tags",
                     f"card carries multiple verify tags: {', '.join(verify_tags)}",
                     "仅保留一个 verify.* 核验等级标签")
        # dates ordering
        if isinstance(fm.get("created_at"), str) and isinstance(fm.get("updated_at"), str):
            if fm["updated_at"] < fm["created_at"]:
                _add(errs, "schema.date_order", rel, "updated_at", "updated_at earlier than created_at", "修正日期")
        # sources
        src_keys = {}
        source_roles_allowed = set(values.get("source_roles") or [])
        for i, src in enumerate(fm.get("sources") or []):
            if not isinstance(src, dict):
                continue
            key = src.get("key")
            if key in src_keys:
                _add(errs, "source.duplicate_key", rel, f"sources[{i}].key", f"duplicate source key {key!r}", "令卡内 key 唯一")
            src_keys[key] = src
            if src.get("role") is not None and source_roles_allowed and src["role"] not in source_roles_allowed:
                _add(errs, "registry.value", rel, f"sources[{i}].role", f"unknown source role {src['role']!r}", "使用 registries/values.yaml 的 source_roles")
            has_snap, has_obs = bool(src.get("snapshot")), bool(src.get("observation"))
            resource = str(src.get("resource") or "")
            is_remote_resource = bool(re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", resource))
            if has_snap and has_obs:
                _add(errs, "source.target", rel, f"sources[{i}]", "exactly one of snapshot/observation is required", "指定 snapshot 或 observation")
            elif not has_snap and not has_obs:
                # Local material (e.g. evidence/... or sources/evidence/...) is
                # accepted via a safe repository-relative path; remote URLs
                # still require a fixed snapshot/observation.
                if is_remote_resource:
                    _add(errs, "source.target", rel, f"sources[{i}]", "remote source requires a snapshot or observation", "登记 snapshot/observation 固定资源")
            if has_snap and src["snapshot"] not in snapshots:
                _add(errs, "source.dangling", rel, f"sources[{i}].snapshot", f"unknown snapshot {src['snapshot']!r}", "先登记 snapshot")
            if has_obs and src["observation"] not in observations:
                _add(errs, "source.dangling", rel, f"sources[{i}].observation", f"unknown observation {src['observation']!r}", "先登记 observation")
            if has_snap and src["snapshot"] in snapshots:
                rev = snapshots[src["snapshot"]]["data"].get("revision")
                found = SHA40_RE.findall(resource)
                if found and rev not in found:
                    _add(errs, "source.sha_mismatch", rel, f"sources[{i}].resource", f"resource SHA {found[0]} != snapshot revision {rev}", "使用 snapshot 的完整 SHA")
            if not is_remote_resource:
                if ".." in Path(resource).parts or Path(resource).is_absolute():
                    _add(errs, "source.local_path", rel, f"sources[{i}].resource", f"unsafe local resource path {resource!r}", "使用仓内受控相对路径")
                else:
                    target = (root / resource).resolve()
                    cur = root
                    symlink = False
                    for part in Path(resource).parts:
                        cur = cur / part
                        if cur.is_symlink():
                            symlink = True
                            break
                    try:
                        target.relative_to(root)
                    except ValueError:
                        _add(errs, "source.local_path", rel, f"sources[{i}].resource", f"local path escapes repo: {resource}", "使用仓内路径")
                    else:
                        if symlink:
                            _add(errs, "source.local_path", rel, f"sources[{i}].resource", f"local path contains symlink: {resource}", "使用仓内真实文件相对路径")
                        elif not target.exists():
                            _add(errs, "source.local_missing", rel, f"sources[{i}].resource", f"local resource missing: {resource}", "补齐文件或更正路径")
        # claims
        anchors = _heading_anchors(body)
        claim_ids = set()
        for i, claim in enumerate(fm.get("claims") or []):
            if not isinstance(claim, dict):
                continue
            cid = claim.get("id")
            if cid in claim_ids:
                _add(errs, "claim.duplicate_id", rel, f"claims[{i}].id", f"duplicate claim id {cid!r}", "令 claim id 唯一")
            claim_ids.add(cid)
            if claim.get("kind") not in values.get("claim_kinds", []):
                _add(errs, "registry.value", rel, f"claims[{i}].kind", f"unknown claim kind {claim.get('kind')!r}", "使用已登记 claim kind")
            sec = str(claim.get("section") or "").strip()
            if sec not in anchors:
                _add(errs, "claim.anchor", rel, f"claims[{i}].section", f"section {sec!r} not found as Markdown heading", "添加对应正文标题或修正 claim.section")
            for j, ev in enumerate(claim.get("evidence") or []):
                if ev not in src_keys:
                    _add(errs, "claim.dangling_evidence", rel, f"claims[{i}].evidence[{j}]", f"evidence key {ev!r} not in sources", "使用本卡 sources key")
            scope = claim.get("scope") or {}
            plats = scope.get("platforms")
            if plats is None:
                _add(errs, "scope.platforms_missing", rel, f"claims[{i}].scope.platforms", "scope.platforms is required", "写 unknown、any 或已登记平台集合")
            else:
                vals = platform_values(plats)
                if vals not in ({"unknown"}, {"any"}):
                    bad = sorted(v for v in vals if v not in platforms_allowed)
                    if bad:
                        _add(errs, "registry.value", rel, f"claims[{i}].scope.platforms", f"unknown platform(s): {bad}", "使用已登记平台或 unknown/any")
            br = scope.get("branch")
            if br is not None:
                if br == "any" or norm_branch(br) is None:
                    _add(errs, "scope.branch", rel, f"claims[{i}].scope.branch", f"invalid branch scope {br!r}", "分支断言必须写明 cr1 或 v0522")
            if scope.get("framework") is not None and scope["framework"] not in values.get("frameworks", []):
                _add(errs, "registry.value", rel, f"claims[{i}].scope.framework", f"unknown framework {scope['framework']!r}", "使用已登记 framework")
            if scope.get("vendor") is not None:
                scope_vendor = scope.get("vendor")
                if not isinstance(scope_vendor, str) or scope_vendor.strip().lower() not in allowed_vendors:
                    _add(errs, "registry.value", rel, f"claims[{i}].scope.vendor",
                         f"unknown scope vendor {scope_vendor!r}", "使用 vendors.yaml 已登记厂商或 shared")
            if "sdk" in scope:
                sdk_vals = scope["sdk"] if isinstance(scope["sdk"], list) else [scope["sdk"]]
                for sv in sdk_vals:
                    if sv not in values.get("sdks", []):
                        _add(errs, "registry.value", rel, f"claims[{i}].scope.sdk", f"unknown sdk {sv!r}", "使用已登记 SDK 版本")
            if not (claim.get("evidence") or []) and status != "draft":
                _add(errs, "claim.empty_evidence", rel, f"claims[{i}].evidence", "non-draft claim must have evidence", "补充一手证据或保持 draft")
            if not (claim.get("evidence") or []) and not (fm.get("gaps") or []):
                _add(errs, "claim.empty_evidence", rel, f"claims[{i}].evidence", "empty evidence requires explicit gaps", "列出 gaps 或补充证据")
        if status != "draft":
            for i, src in enumerate(fm.get("sources") or []):
                if isinstance(src, dict) and src.get("snapshot") in snapshots:
                    st = snapshots[src["snapshot"]]["data"].get("retrieval_status")
                    if st in ("blocked", "pending"):
                        _add(errs, "evidence.blocked", rel, f"sources[{i}].snapshot", f"non-draft card uses {st} snapshot {src['snapshot']}", "保持 draft 或取得可用证据")
            if not (fm.get("sources") or []):
                _add(errs, "evidence.empty_sources", rel, "sources", "non-draft card requires sources", "补充固定来源或保持 draft")
        if fm.get("local_only") is not True:
            for i, src in enumerate(fm.get("sources") or []):
                key = src.get("key") if isinstance(src, dict) else None
                if isinstance(src, dict) and _source_requires_local_only(fm, key, src, snapshots, observations, registries, gov):
                    _add(errs, "local_only.required", rel, "local_only",
                         f"sources[{i}] uses restricted/unknown-license evidence; keep local_only: true",
                         "保留 local_only 与来源许可元数据；仅未引用 reference 旧 Wiki provenance 元数据可豁免")
                    break
        if status != "deprecated":
            scope_res = evaluate_card_scope(fm, body, rel, gov=gov)
            for sv in scope_res["violations"]:
                _add(
                    errs,
                    f"scope_gate.{sv['rule']}",
                    rel,
                    "scope_gate",
                    sv["message"],
                    "MetaX-Knowledge 仅收录芯片/硬件/运行时、算子/Kernel、推理框架相关技术知识；请删除或剥离越界内容",
                )
        if status == "stable":
            errs.extend(stable_promotion_errors(root, fm, body, rel, snapshots, observations, gov,
                                                check_basic=False, registries=registries))
        # contracts / variants
        contract_ids = [c.get("id") for c in fm.get("contracts") or [] if isinstance(c, dict)]
        for cid, n in Counter(contract_ids).items():
            if n > 1:
                _add(errs, "contract.duplicate_id", rel, "contracts", f"duplicate contract id {cid!r}", "令 contract id 唯一")
        var_ids = set()
        for i, v in enumerate(fm.get("variants") or []):
            if not isinstance(v, dict):
                continue
            vid = v.get("id")
            if vid in var_ids:
                _add(errs, "variant.duplicate_id", rel, f"variants[{i}].id", f"duplicate variant id {vid!r}", "令 variant id 唯一")
            var_ids.add(vid)
            cref = v.get("contract")
            if cref is not None and cref not in contract_ids:
                _add(errs, "variant.dangling_contract", rel, f"variants[{i}].contract", f"unknown contract {cref!r}", "引用本卡 contracts id")
            chips = (v.get("applicability") or {}).get("chips") if isinstance(v.get("applicability"), dict) else None
            if chips:
                for chip in chips:
                    if chip not in platforms_allowed and chip not in ("unknown", "any"):
                        _add(errs, "registry.value", rel, f"variants[{i}].applicability.chips", f"unknown chip {chip!r}", "使用已登记平台")
        for i, con in enumerate(fm.get("contracts") or []):
            if not isinstance(con, dict):
                continue
            for j, vid in enumerate(con.get("variants") or []):
                if vid not in var_ids:
                    _add(errs, "contract.dangling_variant", rel, f"contracts[{i}].variants[{j}]", f"unknown variant {vid!r}", "引用本卡 variants id")
        # links
        for i, link in enumerate(parse_links(body)):
            res = resolve_link(c, link, path_to_id, root)
            if res.get("skip"):
                continue
            if not res.get("target_id"):
                _add(errs, "link.unresolved", rel, f"links[{i}]", f"link target not found: {link['raw']}", "修正相对链接或创建目标卡")
        c["sha256"] = hashlib.sha256(c["path"].read_bytes()).hexdigest()
        c["links"] = [resolve_link(c, l, path_to_id, root) for l in parse_links(body)]

    # ---------------- verified / lifecycle ----------------
    for c in cards:
        rel, fm, body = c["rel_path"], c["fm"], c["body"]
        status = fm.get("status")
        if "verified" in fm:
            verified = fm.get("verified")
            if not isinstance(verified, dict):
                _add(errs, "review.forged_verified", rel, "verified",
                     "verified must be an object with by/at",
                     "使用 {by: human:<id>|process:<id>|producer/version, at: UTC YYYY-MM-DDTHH:MM:SSZ} 或省略 verified")
            else:
                by = verified.get("by")
                if not isinstance(by, str) or not valid_actor(by):
                    _add(errs, "review.forged_verified", rel, "verified.by",
                         "verified.by must be a canonical actor identity",
                         "使用 human:<id>、process:<id>（如 process:codex-source-review）或 producer/version；不得伪造")
                if not _valid_verified_at(verified.get("at")):
                    _add(errs, "review.forged_verified", rel, "verified.at",
                         "verified.at must be a valid UTC timestamp (YYYY-MM-DDTHH:MM:SSZ)",
                         "记录实际复核时间，例如 '2026-12-16T10:00:00Z'")
        if status == "deprecated":
            if fm.get("local_only") is True:
                reason = fm.get("deprecated_reason")
                text = "\n".join(str(x) for x in (fm.get("title"), fm.get("description"), body) if x)
                explicit = (isinstance(reason, str) and bool(reason.strip())) or bool(
                    re.search(r"退役|弃用|废止|deprecated|retired", text, re.I)
                )
                if not explicit:
                    _add(errs, "review.local_only_retire_reason", rel, "status",
                         "local_only deprecated card requires an explicit deprecation reason",
                         "在卡片 deprecated_reason 或 description/正文记录退役理由（如历史假设/仅限本地）")
            rep = fm.get("replaced_by")
            if rep:
                if rep == c["id"]:
                    _add(errs, "review.replaced_by_self", rel, "replaced_by", "replaced_by cannot point to itself", "指向其他有效卡")
                elif rep not in cards_by_id:
                    _add(errs, "review.replaced_by_missing", rel, "replaced_by", f"replaced_by target {rep!r} does not exist", "指向有效 Concept ID")
                else:
                    seen, cur = set(), c["id"]
                    while cur:
                        if cur in seen:
                            _add(errs, "review.replaced_by_cycle", rel, "replaced_by", "replaced_by cycle detected", "打破替代循环")
                            break
                        seen.add(cur)
                        nxt = cards_by_id.get(cur, {}).get("fm", {}).get("replaced_by")
                        cur = nxt

    # ---------------- navigation ----------------
    root_index = knowledge / "index.md"
    if not knowledge.exists():
        _add(errs, "nav.missing", "knowledge", "", "knowledge/ directory missing", "创建 Bundle 根")
    else:
        for rel_dir in index_dirs(type("R", (), {"cards": cards})()):
            idx = root / rel_dir / "index.md"
            rel = idx.relative_to(root).as_posix()
            try:
                expected = expected_index_text(
                    type("R", (), {"root": root, "cards": cards})(), rel_dir
                )
            except KnowledgeError as exc:
                _add(errs, exc.code, rel, "", exc.message, exc.hint)
                continue
            if not idx.exists():
                _add(errs, "nav.missing", rel, "", "missing navigation index", "运行 knowledge_ingest.py sync-indexes")
                continue
            actual = idx.read_text(encoding="utf-8")
            if actual != expected:
                _add(errs, "nav.drift", rel, "", "navigation index differs from generated block or summary", "运行 knowledge_ingest.py sync-indexes（保留手写导语）")
        if root_index.exists():
            head = root_index.read_text(encoding="utf-8")
            if 'okf_version: "0.2"' not in head:
                _add(errs, "nav.okf_version", "knowledge/index.md", "okf_version", "root index must declare okf_version 0.2", "在根 index frontmatter 写 okf_version")
        for p in sorted(knowledge.rglob("index.md")):
            rel = p.relative_to(root).as_posix()
            if rel == "knowledge/index.md":
                continue
            if "okf_version" in p.read_text(encoding="utf-8"):
                _add(errs, "nav.okf_version_location", rel, "okf_version", "only knowledge/index.md may declare okf_version", "移除该索引的 okf_version")

    errs.sort(key=lambda e: (e["path"], e["field"], e["code"], e["message"]))
    return errs
