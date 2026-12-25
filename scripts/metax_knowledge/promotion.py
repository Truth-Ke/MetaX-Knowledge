"""Online -> Offline long-term promotion (verified observation + draft -> stable finalize)."""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import re
from pathlib import Path

import yaml

from .curation_common import append_daily_log, card_file, normalize_card_id, record_audit
from .loader import (
    KnowledgeError,
    load_governance,
    resolve_knowledge_root,
    split_frontmatter,
    validate_schema,
)
from .online import get_entry, list_offline_exclusions
from .scope import canonical_scope_value
from .scope_gate import evaluate_card_scope

_PROMOTION_TAGS = {
    "optimization": ["task.optimization", "topic.performance"],
    "failure": ["task.debugging", "topic.debugging"],
    "constraint": ["task.validation", "topic.hardware"],
    "observation": ["task.validation", "topic.performance"],
    "api_behavior": ["task.lookup", "topic.architecture"],
    "hardware_fact": ["task.lookup", "topic.hardware"],
    "env_behavior": ["task.validation", "topic.runtime"],
    "hypothesis_refuted": ["task.debugging", "topic.debugging"],
}


def _plain_text(value) -> str:
    text = str(value or "").replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return text.strip()


def _promotion_evidence_path(root: Path, evidence_path) -> str:
    if not evidence_path:
        raise KnowledgeError(
            "promotion.evidence_missing",
            "promotion requires an independently accessible evidence path",
            hint="传入 knowledge_root 内真实存在且可独立访问的证据文件路径",
            exit_code=2,
        )
    root_res = root.resolve()
    raw = Path(str(evidence_path)).expanduser()
    if raw.is_absolute():
        if raw.is_symlink():
            raise KnowledgeError("promotion.evidence_symlink", f"evidence path is a symlink: {evidence_path}", exit_code=2)
        try:
            raw_rel = raw.absolute().relative_to(root_res)
        except ValueError:
            raw_rel = None
        if raw_rel is not None:
            cur = root_res
            for part in raw_rel.parts:
                cur = cur / part
                if cur.is_symlink():
                    raise KnowledgeError("promotion.evidence_symlink", f"evidence path contains a symlink: {evidence_path}", exit_code=2)
        resolved = raw.resolve()
        if not resolved.is_relative_to(root_res):
            raise KnowledgeError(
                "promotion.evidence_outside_root",
                f"evidence path must be an independently accessible file inside knowledge_root: {evidence_path}",
                exit_code=2,
            )
        rel = resolved.relative_to(root_res).as_posix()
    else:
        normalized = Path(str(evidence_path).replace("\\", "/"))
        if normalized.is_absolute() or ".." in normalized.parts:
            raise KnowledgeError("promotion.evidence_outside_root", f"unsafe evidence path: {evidence_path}", exit_code=2)
        rel = normalized.as_posix()
        while rel.startswith("./"):
            rel = rel[2:]
        if not rel:
            raise KnowledgeError("promotion.evidence_missing", "evidence path is empty", exit_code=2)
    cur = root_res
    for part in Path(rel).parts:
        cur = cur / part
        if cur.is_symlink():
            raise KnowledgeError("promotion.evidence_symlink", f"evidence path contains a symlink: {rel}", exit_code=2)
    resolved = (root_res / rel).resolve()
    if not resolved.is_relative_to(root_res):
        raise KnowledgeError(
            "promotion.evidence_outside_root",
            f"evidence path escapes knowledge_root: {evidence_path}",
            exit_code=2,
        )
    if not resolved.is_file():
        raise KnowledgeError(
            "promotion.evidence_missing",
            f"independently accessible evidence file not found: {rel}",
            exit_code=4,
        )
    if resolved.name in ("online.sqlite3", "online.sqlite3-wal", "online.sqlite3-shm"):
        raise KnowledgeError(
            "promotion.evidence_not_independent",
            "local Online SQLite rows are not acceptable as independent Offline evidence",
            exit_code=2,
        )
    return rel


def _promotion_source_registry(root: Path, source_id: str) -> dict:
    if not source_id or not str(source_id).strip():
        raise KnowledgeError("promotion.source_id_missing", "promotion requires a registered source_id", exit_code=2)
    sid = str(source_id).strip()
    if "/" in sid or "\\" in sid or ".." in sid:
        raise KnowledgeError("promotion.source_id_invalid", f"invalid source_id: {source_id}", exit_code=2)
    path = root / "sources" / "registry" / f"{sid}.yaml"
    if not path.is_file() or path.is_symlink():
        raise KnowledgeError(
            "promotion.source_registry_missing",
            f"source registry entry not found: {sid}",
            hint="先在 sources/registry 登记固定来源/访问/许可元数据",
            exit_code=4,
        )
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError) as exc:
        raise KnowledgeError("promotion.source_registry_invalid", f"invalid source registry {sid}: {exc}", exit_code=2) from exc
    return data if isinstance(data, dict) else {}


def _promotion_claim_scope(entry: dict, gov: dict) -> dict:
    values = gov.get("values") or {}
    scope: dict = {}
    platforms_allowed = {str(p).lower() for p in (values.get("platforms") or [])}
    platform = canonical_scope_value("platform", entry.get("platform"))
    scope["platforms"] = [platform] if platform and platform in platforms_allowed else "unknown"
    framework = canonical_scope_value("framework", entry.get("framework"))
    frameworks_allowed = {str(f).lower() for f in (values.get("frameworks") or []) if f != "none"}
    if framework and framework in frameworks_allowed:
        scope["framework"] = framework
    sdks_allowed = {str(s).lower() for s in (values.get("sdks") or [])}
    sdk = canonical_scope_value("sdk", entry.get("sdk"))
    if sdk and sdk in sdks_allowed:
        scope["sdk"] = sdk
    branch = canonical_scope_value("branch", entry.get("branch"), gov=gov)
    if branch:
        branches = {str(k).lower(): v for k, v in (values.get("branches") or {}).items()}
        if branch in branches:
            scope["branch"] = branch
        elif any(branch in {str(a).lower() for a in (aliases or [])} for aliases in branches.values()):
            scope["branch"] = branch
    return scope


def _promotion_tags(kind: str) -> list[str]:
    tags = list(_PROMOTION_TAGS.get(kind, ["task.validation", "topic.performance"]))
    if not any(t.startswith("verify.") for t in tags):
        tags.append("verify.unverified")
    return tags


def _unique_observation_id(root: Path, entry_id: str, revision) -> str:
    safe = re.sub(r"[^A-Za-z0-9._-]+", "-", str(entry_id)).strip("-") or "entry"
    base = f"obs-promoted-{safe}-r{revision}"
    obs_dir = root / "sources" / "observations"
    candidate = base
    counter = 2
    while (obs_dir / f"{candidate}.yaml").exists():
        candidate = f"{base}-{counter}"
        counter += 1
    return candidate


def _write_new_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as fh:
        fh.write(text)


def promote_online_to_offline_draft(
    knowledge_root: Path | str | None,
    entry_id: str,
    *,
    card_id: str,
    source_id: str,
    evidence_path=None,
    actor: str = "human",
    rationale: str | None = None,
    knowledge_home: Path | str | None = None,
) -> dict:
    """Create a valid ADR 0005 Offline draft card + verified local observation from an active Online entry."""
    root, _ = resolve_knowledge_root(str(knowledge_root) if knowledge_root else None)
    entry = get_entry(entry_id, knowledge_home=knowledge_home)
    if entry is None:
        raise KnowledgeError("promotion.entry_missing", f"online entry not found: {entry_id}", exit_code=4)
    if entry.get("status") != "active":
        raise KnowledgeError(
            "promotion.entry_not_active",
            f"online entry {entry_id} is {entry.get('status')}, not active",
            exit_code=6,
        )
    if entry.get("review_status") == "needs_review":
        raise KnowledgeError(
            "promotion.entry_unverified",
            f"online entry {entry_id} requires review before promotion",
            exit_code=6,
        )
    registry = _promotion_source_registry(root, source_id)
    rel_evidence = _promotion_evidence_path(root, evidence_path)
    evidence_bytes = (root / rel_evidence).resolve().read_bytes()
    evidence_sha = hashlib.sha256(evidence_bytes).hexdigest()
    cid = normalize_card_id(card_id)
    card_path = card_file(root, cid)
    rel_card = f"knowledge/{cid}.md"
    if card_path.exists():
        raise KnowledgeError(
            "promotion.card_exists",
            f"offline card already exists: {cid}",
            hint="使用新的 draft 卡 ID，或走现有卡补丁流程",
            exit_code=6,
        )
    from .loader import route_for_rel

    gov = load_governance(root)
    route = route_for_rel(rel_card, gov)
    if route is None:
        raise KnowledgeError("promotion.card_id_route", f"invalid card path: {rel_card}", exit_code=2)
    today = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d")
    title = _plain_text(entry.get("title")) or f"Promoted Online entry {entry_id}"
    observed_fact = _plain_text(entry.get("observed_fact")) or title
    hypothesis = _plain_text(entry.get("hypothesis"))
    description = observed_fact.splitlines()[0][:240] if observed_fact.splitlines() else title
    description = description or title
    conditions = entry.get("conditions") or {}
    metrics = entry.get("metrics") or {}
    counterexamples = entry.get("counterexamples") or []
    failure_class = conditions.get("failure_class") or metrics.get("failure_class") or ""
    claim_scope = _promotion_claim_scope(entry, gov)
    access = str(registry.get("access") or "").strip().lower()
    license_v = str(registry.get("license") or "").strip().lower()
    local_only = access in ("restricted", "unknown") or license_v in ("", "unknown")

    obs_id = _unique_observation_id(root, entry_id, entry.get("revision"))
    rel_obs = f"sources/observations/{obs_id}.yaml"
    obs_doc = {
        "kind": "online_entry_promotion",
        "title": f"Verified evidence for {title}"[:240],
        "source_id": source_id,
        "observed_at": today,
        "environment": {
            "platform": canonical_scope_value("platform", entry.get("platform"), gov=gov) or "unknown",
            "sdk": canonical_scope_value("sdk", entry.get("sdk"), gov=gov) or "unknown",
            "framework": canonical_scope_value("framework", entry.get("framework"), gov=gov) or "unknown",
            "branch": canonical_scope_value("branch", entry.get("branch"), gov=gov) or "unknown",
        },
        "original_material": {
            "resource": rel_evidence,
            "sha256": evidence_sha,
            "locator": f"online-entry:{entry_id}@r{entry.get('revision')}",
        },
        "verification_status": "verified",
        "gaps": [],
        "summary": observed_fact[:1000],
    }
    schema_errors = validate_schema(obs_doc, (gov.get("schemas") or {}).get("observation") or {}, rel_obs)
    if schema_errors:
        first = schema_errors[0]
        raise KnowledgeError(
            "promotion.observation_invalid",
            f"generated observation failed schema: {first['field']}: {first['message']}",
            exit_code=2,
        )
    obs_text = yaml.safe_dump(obs_doc, allow_unicode=True, sort_keys=False, width=1000)

    counter_lines: list[str] = []
    if isinstance(counterexamples, list):
        for item in counterexamples:
            text = _plain_text(item)
            if text:
                counter_lines.append(f"- {text}")
    if not counter_lines:
        counter_lines.append("- 暂无已记录反例；继续保留失败边界与未验证条件。")

    condition_lines = [
        f"- Online entry: `{entry_id}` revision `{entry.get('revision')}`",
        f"- contribution_kind: `{entry.get('contribution_kind')}`",
        f"- scope: platform={entry.get('platform') or 'unknown'}, sdk={entry.get('sdk') or 'unknown'}, "
        f"framework={entry.get('framework') or 'unknown'}, branch={entry.get('branch') or 'unknown'}",
    ]
    source_event_ids = entry.get("source_event_ids") or []
    if source_event_ids:
        condition_lines.append(
            "- source_event_ids: `" + json.dumps(list(source_event_ids), ensure_ascii=False) + "`"
        )
    if failure_class:
        condition_lines.append(f"- failure_class: `{failure_class}`")
    if hypothesis:
        condition_lines.append(f"- hypothesis / boundary: {hypothesis}")
    if conditions:
        condition_lines.append(
            "- conditions: `" + json.dumps(conditions, ensure_ascii=False, sort_keys=True) + "`"
        )
    if metrics:
        condition_lines.append(
            "- metrics: `" + json.dumps(metrics, ensure_ascii=False, sort_keys=True) + "`"
        )
    body = (
        "\n## 结论与适用范围\n\n"
        + observed_fact
        + "\n\n## 适用条件与失败边界\n\n"
        + "\n".join(condition_lines)
        + "\n\n## 反例与未决条件\n\n"
        + "\n".join(counter_lines)
        + "\n"
    )
    fm = {
        "type": route["okf_type"],
        "title": title,
        "description": description,
        "tags": _promotion_tags(str(entry.get("contribution_kind") or "")),
        "status": "draft",
        "created_at": today,
        "updated_at": today,
        "sources": [
            {
                "key": "online-evidence",
                "resource": rel_evidence,
                "locator": f"online-entry:{entry_id}@r{entry.get('revision')}",
                "role": "evidence",
                "observation": obs_id,
            }
        ],
        "claims": [
            {
                "id": "c1",
                "kind": "declaration",
                "section": "结论与适用范围",
                "scope": claim_scope,
                "evidence": ["online-evidence"],
                "note": f"Promoted from verified Online entry {entry_id} revision {entry.get('revision')} (source_id={source_id}).",
            }
        ],
        "source_paths": [rel_evidence],
    }
    profile_def = gov.get("profiles", {}).get(route["profile"], {})
    required_fields = [str(f) for f in (profile_def.get("required") or []) if str(f) not in fm]
    default_profile_values = {
        "symptoms": [description],
        "steps": ["复核固定来源、适用范围、失败边界与反例", "合并后刷新导航与索引并执行 lint"],
        "exit_criteria": ["对应 stable 卡已合入且可查询"],
        "rollback": "如发现错误，使用 deprecate 并填写 replaced_by；旧证据保留原版本",
        "source_technology": str(entry.get("technology") or "unknown"),
        "target_technology": str(entry.get("technology") or "unknown"),
        "support_status": "unknown",
        "public_api": [],
        "constraints": [],
        "contracts": [],
        "variants": [],
    }
    for field in required_fields:
        fm[field] = default_profile_values.get(field, "")
    if local_only:
        fm["local_only"] = True
    scope_res = evaluate_card_scope(fm, body, rel_card, gov=gov)
    if not scope_res["ok"]:
        first_v = scope_res["violations"][0]
        raise KnowledgeError(
            "promotion.out_of_scope",
            f"entry rejected by Domain Scope Gate ({first_v['rule']}): {first_v['message']}",
            hint="MetaX-Knowledge 仅收录芯片/硬件/运行时、算子/Kernel、推理框架相关技术知识",
            exit_code=2,
        )
    card_text = (
        "---\n"
        + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False, width=1000).strip()
        + "\n---\n"
        + body
    )
    obs_path = root / rel_obs
    created_files: list[Path] = []
    try:
        _write_new_text(obs_path, obs_text)
        created_files.append(obs_path)
        _write_new_text(card_path, card_text)
        created_files.append(card_path)
        from .ingest import sync_indexes

        sync_indexes(root, check=False)
        from .lint import lint_repo

        errors = lint_repo(root)
        if errors:
            first = errors[0]
            raise KnowledgeError(
                "promotion.lint_failed",
                f"generated draft failed lint: {first.get('code')} at {first.get('path')}: {first.get('message')}",
                exit_code=6,
            )
    except Exception:
        for p in reversed(created_files):
            try:
                if p.exists():
                    p.unlink()
            except OSError:
                pass
        if created_files:
            try:
                from .ingest import sync_indexes

                sync_indexes(root, check=False)
            except Exception:
                pass
        raise
    text_reason = rationale or f"promote verified online entry {entry_id} revision {entry.get('revision')} to draft"
    log_path = append_daily_log(
        root,
        f"[curation:{actor}] promote-draft `{cid}` from online `{entry_id}` r{entry.get('revision')}",
    )
    audit = record_audit(
        "offline",
        cid,
        "promote_draft",
        actor,
        text_reason,
        before_snapshot=None,
        after_snapshot=card_text,
        knowledge_home=knowledge_home,
    )
    sha = hashlib.sha256(card_path.read_bytes()).hexdigest()
    return {
        "card_id": cid,
        "card_path": str(card_path),
        "rel_path": rel_card,
        "status": "draft",
        "card_sha256": sha,
        "card_version": sha[:12],
        "source_id": source_id,
        "evidence_path": rel_evidence,
        "evidence_sha256": evidence_sha,
        "observation_id": obs_id,
        "observation_path": rel_obs,
        "entry_id": entry_id,
        "entry_revision": entry.get("revision"),
        "daily_log": str(log_path),
        "audit": audit,
        "audit_id": audit["audit_id"],
    }


def finalize_online_promotion(
    knowledge_root: Path | str | None,
    entry_id: str,
    card_id: str,
    *,
    actor: str = "human",
    rationale: str | None = None,
    knowledge_home: Path | str | None = None,
) -> dict:
    """Link promoted_card_id only after lint/exclusion/index/search verification succeeds."""
    from .curation import curate_online_entry

    root, _ = resolve_knowledge_root(str(knowledge_root) if knowledge_root else None)
    cid = normalize_card_id(card_id)
    entry = get_entry(entry_id, knowledge_home=knowledge_home)
    if entry is None:
        raise KnowledgeError("promotion.entry_missing", f"online entry not found: {entry_id}", exit_code=4)
    if entry.get("status") != "active":
        raise KnowledgeError(
            "promotion.entry_not_active",
            f"online entry {entry_id} is {entry.get('status')}, not active",
            exit_code=6,
        )
    card_path = card_file(root, cid)
    if not card_path.is_file():
        raise KnowledgeError("promotion.card_missing", f"offline card not found: {cid}", exit_code=4)
    fm, _body = split_frontmatter(card_path.read_text(encoding="utf-8"), str(card_path))
    if fm.get("status") != "stable":
        raise KnowledgeError(
            "promotion.card_not_stable",
            f"offline card {cid} is {fm.get('status')}, not stable; keep Online entry active",
            exit_code=6,
        )
    expected_rev = int(entry.get("revision") or 1)
    expected_locator = f"online-entry:{entry_id}@r{expected_rev}"
    matched_source = None
    for src in fm.get("sources") or []:
        if isinstance(src, dict) and str(src.get("locator") or "").strip() == expected_locator:
            matched_source = src
            break
    if matched_source is None:
        raise KnowledgeError(
            "promotion.identity_mismatch",
            f"offline card {cid} does not cite expected locator {expected_locator}",
            hint="确保 Offline 卡由对应 Online 条目的当前 revision 升级生成后再执行 finalize-promotion",
            exit_code=6,
        )
    obs_id = matched_source.get("observation")
    if obs_id:
        obs_path = (root / "sources" / "observations" / f"{obs_id}.yaml").resolve()
        obs_root = (root / "sources" / "observations").resolve()
        if not obs_path.is_relative_to(obs_root) or not obs_path.is_file():
            raise KnowledgeError(
                "promotion.observation_missing",
                f"referenced observation not found: {obs_id}",
                exit_code=4,
            )
        try:
            obs_data = yaml.safe_load(obs_path.read_text(encoding="utf-8")) or {}
        except (OSError, yaml.YAMLError) as exc:
            raise KnowledgeError("promotion.observation_invalid", f"invalid observation {obs_id}: {exc}", exit_code=2) from exc
        orig_mat = obs_data.get("original_material") if isinstance(obs_data, dict) else None
        obs_locator = str(orig_mat.get("locator") or "").strip() if isinstance(orig_mat, dict) else ""
        if obs_data.get("verification_status") != "verified" or obs_locator != expected_locator:
            raise KnowledgeError(
                "promotion.identity_mismatch",
                f"observation {obs_id} does not match verified {expected_locator}",
                exit_code=6,
            )
    rel_card = f"knowledge/{cid}.md"
    card_paths = {rel_card}
    for src in fm.get("sources") or []:
        if isinstance(src, dict) and src.get("observation"):
            card_paths.add(f"sources/observations/{src['observation']}.yaml")
    from .lint import lint_repo

    errors = lint_repo(root)
    card_errors = [
        err for err in errors
        if not err.get("path") or err.get("path") in card_paths or err.get("path") == f"{rel_card}#root"
    ]
    if card_errors:
        first = card_errors[0]
        raise KnowledgeError(
            "promotion.lint_failed",
            f"offline card {cid} failed lint: {first.get('code')}: {first.get('message')}",
            exit_code=6,
        )
    card_sha = hashlib.sha256(card_path.read_bytes()).hexdigest()
    exclusions = list_offline_exclusions(status="active", card_id=cid, limit=1000, knowledge_home=knowledge_home)
    if any(str(ex.get("card_sha256") or "").lower() == card_sha.lower() for ex in exclusions):
        raise KnowledgeError(
            "promotion.card_excluded",
            f"offline card {cid} at sha256 {card_sha[:12]} has an active offline exclusion",
            exit_code=6,
        )
    from .query import open_valid_index, cmd_search

    try:
        con, _meta, _repo = open_valid_index(root)
        try:
            row = con.execute("SELECT id, status, workflow_stage FROM cards WHERE id = ?", (cid,)).fetchone()
        finally:
            con.close()
    except KnowledgeError as exc:
        raise KnowledgeError(
            "promotion.index_not_ready",
            f"offline index is not valid/current for promotion: {exc.message}",
            hint="运行 knowledge_index.py build 后再 finalize-promotion",
            exit_code=3,
        ) from exc
    if row is None or row["status"] != "stable" or row["workflow_stage"] != "stable":
        raise KnowledgeError(
            "promotion.card_not_indexed",
            f"offline card {cid} is not queryable as stable in the valid Offline index",
            exit_code=6,
        )
    search_queries = [cid, str(fm.get("title") or "").strip(), str(fm.get("description") or "").strip()]
    search_queries = [q for q in dict.fromkeys(search_queries) if q]
    found_search = False
    for query in search_queries:
        hits = cmd_search(root, {"query": query, "status": "stable"}, limit=20).get("hits", [])
        if any(hit.get("id") == cid for hit in hits):
            found_search = True
            break
    if not found_search:
        raise KnowledgeError(
            "promotion.card_not_searchable",
            f"offline card {cid} is not returned by Offline search as stable",
            exit_code=6,
        )
    from .online import unified_search

    found_unified = False
    for query in search_queries:
        unified = unified_search(
            root,
            query,
            include_offline=True,
            include_online=False,
            limit=20,
            knowledge_home=knowledge_home,
        )
        if any(hit.get("id") == cid for hit in unified.get("offline") or []):
            found_unified = True
            break
    if not found_unified:
        raise KnowledgeError(
            "promotion.card_not_searchable",
            f"offline card {cid} is not returned by unified Offline search as stable",
            exit_code=6,
        )
    text_reason = rationale or f"finalize promotion of online entry {entry_id} to stable card {cid}"
    res = curate_online_entry(
        entry_id,
        "promote",
        actor=actor,
        rationale=text_reason,
        promoted_card_id=cid,
        expected_revision=expected_rev,
        knowledge_home=knowledge_home,
    )
    return {
        "entry": res["entry"],
        "audit": res["audit"],
        "audit_id": res["audit"]["audit_id"],
        "card_id": cid,
        "card_status": "stable",
        "card_sha256": card_sha,
        "indexed": True,
        "searchable": True,
        "promoted_card_id": cid,
    }
