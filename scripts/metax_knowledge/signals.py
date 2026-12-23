"""Signal mapping from version scans, issue triage reports, and refutations."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .curation_common import card_file, card_sha_for, normalize_card_id
from .events import enqueue_curation
from .loader import KnowledgeError, canonical_json, split_frontmatter
from .online import get_entry
from .scope import parse_scope_arg, scope_values


def _dedup_strings(values) -> list[str]:
    out: list[str] = []
    for value in values:
        if value is None:
            continue
        item = str(value).strip()
        if item and item not in out:
            out.append(item)
    return out


def enqueue_from_version_scan(scan_report: dict, *, knowledge_home: Path | str | None = None) -> dict:
    """Turn a validated scan.py report into a curation task; skip empty impact reports."""
    if not isinstance(scan_report, dict) or not isinstance(scan_report.get("direct_hits"), list):
        raise KnowledgeError(
            "curation.scan_report",
            "version scan report requires a direct_hits list",
            exit_code=2,
        )
    direct_hits = list(scan_report["direct_hits"])
    potential_raw = scan_report.get("potential_impacts") or []
    if not isinstance(potential_raw, list):
        raise KnowledgeError("curation.scan_report", "version scan report potential_impacts must be a list", exit_code=2)
    targets = _dedup_strings(
        h.get("card_id") or h.get("id") for h in direct_hits if isinstance(h, dict)
    )
    potential_ids = _dedup_strings(
        p.get("card_id") or p.get("id") for p in potential_raw if isinstance(p, dict)
    )
    changed_files = scan_report.get("changed_files")
    if changed_files is None:
        changed_files = scan_report.get("changed_paths", [])
    comparable = scan_report.get("comparable")
    incomparable = list(scan_report.get("incomparable") or [])
    status = scan_report.get("status")
    needs_evidence = (
        comparable is False
        or status in ("blocked", "incomparable")
        or bool(incomparable)
        or bool(scan_report.get("blocked_reason"))
    )
    if not targets and not potential_ids and not needs_evidence:
        return {
            "status": "skipped_no_impact",
            "event_id": None,
            "target_ids": [],
            "potential_impact_ids": [],
            "comparable": comparable,
            "needs_evidence": needs_evidence,
            "requires_evidence": needs_evidence,
        }
    if not changed_files and not needs_evidence:
        return {
            "status": "skipped_no_changes",
            "event_id": None,
            "target_ids": targets,
            "potential_impact_ids": potential_ids,
            "comparable": comparable,
            "needs_evidence": needs_evidence,
            "requires_evidence": needs_evidence,
        }
    summary = f"version_scan diff: {len(targets)} direct hits, {len(potential_raw)} potential impacts"
    payload = {
        "old_pin": scan_report.get("old_pin"),
        "new_pin": scan_report.get("new_pin"),
        "comparable": comparable,
        "needs_evidence": needs_evidence,
        "requires_evidence": needs_evidence,
        "old_version_conclusions_retained": True,
        "old_version_still_valid": True,
        "changed_files": list(changed_files or []),
        "direct_hits": direct_hits,
        "direct_hit_card_ids": targets,
        "potential_impacts": potential_raw,
        "potential_impact_ids": potential_ids,
        "incomparable": incomparable,
        "unmapped_changed_files": list(scan_report.get("unmapped_changed_files") or []),
        "review_tasks": list(scan_report.get("review_tasks") or []),
        "status": status,
        "blocked_reason": scan_report.get("blocked_reason"),
        "summary": scan_report.get("summary"),
    }
    res = enqueue_curation(
        "version_scan",
        summary=summary,
        target_ids=targets,
        payload=payload,
        knowledge_home=knowledge_home,
    )
    return {
        **res,
        "target_ids": targets,
        "potential_impact_ids": potential_ids,
        "comparable": comparable,
        "needs_evidence": needs_evidence,
        "requires_evidence": needs_evidence,
    }


def enqueue_from_issue(triage_report: dict, *, knowledge_home: Path | str | None = None) -> dict:
    """Turn an issue.py triage report into a deduplicated card-curation task."""
    if not isinstance(triage_report, dict):
        raise KnowledgeError("curation.issue_report", "issue triage report must be a mapping", exit_code=2)
    materials = triage_report.get("materials") if isinstance(triage_report.get("materials"), dict) else {}
    related_raw = [c for c in (triage_report.get("related_cards") or []) if isinstance(c, dict)]
    related_ids = _dedup_strings(c.get("id") for c in related_raw)
    primary = (
        related_ids[0]
        if related_ids
        else (materials.get("card_id") or triage_report.get("card_id") or None)
    )
    targets = _dedup_strings([primary, *related_ids]) if primary else list(related_ids)
    classification = triage_report.get("classification") or "unknown"
    status = triage_report.get("status") or ("needs-info" if triage_report.get("needs_info") else "draft-ready")
    missing = [str(x) for x in (triage_report.get("missing") or [])]
    needs_info = bool(triage_report.get("needs_info")) or status == "needs-info" or bool(missing)
    needs_evidence = needs_info or (classification in ("knowledge_gap", "unknown") and not targets)
    suggested_action = str(triage_report.get("suggested_action") or "").strip()
    if classification in ("duplicate", "tool_defect", "governance_suggestion"):
        return {
            "status": "skipped_duplicate" if classification == "duplicate" else "skipped_non_card",
            "reason": f"classification:{classification}",
            "event_id": None,
            "duplicate_of": triage_report.get("duplicate_of"),
            "target_ids": targets,
            "target_card_id": primary,
            "classification": classification,
            "suggested_action": suggested_action,
            "needs_evidence": needs_evidence,
            "requires_evidence": needs_evidence,
        }
    dedup_related = []
    seen_related: set[str] = set()
    for card in related_raw:
        cid = card.get("id")
        if not cid or cid in seen_related:
            continue
        seen_related.add(cid)
        dedup_related.append(card)
    sanitized_triage = {
        k: v for k, v in triage_report.items() if k not in ("created_at", "out")
    }
    materials_out = dict(materials)
    if primary:
        materials_out["card_id"] = primary
    payload = {
        "issue_id": triage_report.get("issue_id"),
        "signature": triage_report.get("signature"),
        "classification": classification,
        "status": status,
        "needs_info": needs_info,
        "needs_evidence": needs_evidence,
        "requires_evidence": needs_evidence,
        "missing": missing,
        "duplicate_of": triage_report.get("duplicate_of"),
        "materials": materials_out,
        "card_id": primary,
        "target_card_id": primary,
        "target_card_ids": targets,
        "related_cards": dedup_related,
        "related_card_ids": related_ids,
        "alias_candidates": list(triage_report.get("alias_candidates") or []),
        "source_gaps": list(triage_report.get("source_gaps") or []),
        "lint_findings": list(triage_report.get("lint_findings") or []),
        "suggested_action": suggested_action,
        "reply_draft": triage_report.get("reply_draft"),
        "triage": sanitized_triage,
    }
    summary = (
        f"issue {triage_report.get('issue_id') or 'unknown'} {classification} "
        f"status={status}" + (f": {suggested_action[:160]}" if suggested_action else "")
    )
    issue_identity = triage_report.get("issue_id") or triage_report.get("signature")
    dedup_seed = canonical_json(
        [
            "issue",
            issue_identity,
            classification,
            status,
            bool(needs_info),
            sorted(missing),
            sorted(targets),
        ]
    )
    event_id = "cur-" + hashlib.sha256(dedup_seed.encode("utf-8")).hexdigest()[:16]
    res = enqueue_curation(
        f"issue_{classification}",
        summary=summary,
        target_ids=targets,
        payload=payload,
        knowledge_home=knowledge_home,
        event_id=event_id,
    )
    return {
        **res,
        "target_ids": targets,
        "target_card_id": primary,
        "classification": classification,
        "suggested_action": suggested_action,
        "needs_evidence": needs_evidence,
        "requires_evidence": needs_evidence,
    }


def _extract_scope_pair(comparison_scope, refuted_scope=None, observed_scope=None, old_scope=None, new_scope=None, scope=None):
    if isinstance(comparison_scope, str):
        try:
            parsed = json.loads(comparison_scope)
        except (TypeError, ValueError) as exc:
            raise KnowledgeError("curation.scope_invalid", f"invalid comparison_scope JSON: {comparison_scope!r}", exit_code=2) from exc
        raw = parsed if isinstance(parsed, dict) else {}
    else:
        raw = comparison_scope if isinstance(comparison_scope, dict) else {}
    explicit_same = None
    for key in ("same_scope", "same", "scope_match"):
        value = raw.get(key)
        if isinstance(value, bool):
            explicit_same = value
        elif isinstance(value, str):
            lv = value.strip().lower()
            if lv in ("same", "equal", "true", "matched", "same_scope", "same_scope_contradiction"):
                explicit_same = True
            elif lv in ("different", "changed", "false", "split", "scope_split"):
                explicit_same = False
    relation = raw.get("relation") or raw.get("scope_relation")
    if explicit_same is None and isinstance(relation, str):
        lv = relation.strip().lower()
        if lv in ("same", "same_scope", "same_scope_contradiction", "contradiction"):
            explicit_same = True
        elif lv in ("split", "scope_split", "different_scope", "scope_changed"):
            explicit_same = False
    old = refuted_scope or old_scope or raw.get("refuted_scope") or raw.get("refuted") or raw.get("old_scope") or raw.get("old")
    new = observed_scope or new_scope or raw.get("observed_scope") or raw.get("observed") or raw.get("new_scope") or raw.get("new")
    if old is None and new is None:
        dim_old, dim_new = {}, {}
        for key, value in raw.items():
            if isinstance(value, dict) and "old" in value and "new" in value:
                dim_old[key], dim_new[key] = value.get("old"), value.get("new")
        if dim_old or dim_new:
            old, new = dim_old, dim_new
    if new is None and scope is not None:
        new = scope
    old_dict = old if isinstance(old, dict) else (parse_scope_arg(old, strict=False) if isinstance(old, str) else {})
    new_dict = new if isinstance(new, dict) else (parse_scope_arg(new, strict=False) if isinstance(new, str) else {})
    return old_dict, new_dict, explicit_same


def enqueue_from_refutation(
    event_id: str | None = None,
    card_ids: list[str] | None = None,
    summary: str | None = None,
    *,
    card_id: str | None = None,
    claim_id: str | None = None,
    claim_ids: list[str] | None = None,
    entry_id: str | None = None,
    entry_revision: int | None = None,
    revision: int | None = None,
    refuting_event_id: str | None = None,
    verification_artifact=None,
    verification_artifacts: list | None = None,
    comparison_scope=None,
    refuted_scope=None,
    observed_scope=None,
    old_scope=None,
    new_scope=None,
    scope=None,
    evidence_refs: list[dict] | None = None,
    knowledge_root: Path | str | None = None,
    knowledge_home: Path | str | None = None,
) -> dict:
    """Enqueue a refutation with target binding, artifact, and canonical same-scope/scope-split verdict."""
    refuting = event_id or refuting_event_id
    if not refuting:
        raise KnowledgeError("curation.refutation_event_missing", "refuting event_id is required", exit_code=2)
    if isinstance(card_ids, str):
        card_ids = [card_ids]
    if isinstance(claim_ids, str):
        claim_ids = [claim_ids]
    target_card_ids = _dedup_strings(normalize_card_id(cid) for cid in [*(card_ids or []), card_id] if cid)
    primary_card = normalize_card_id(card_id) if card_id else (target_card_ids[0] if target_card_ids else None)
    claim_list = _dedup_strings([claim_id, *(claim_ids or [])])
    primary_claim = claim_id or (claim_list[0] if claim_list else None)
    resolved_revision = revision if revision is not None else entry_revision
    entry_record = None
    if entry_id:
        entry_record = get_entry(entry_id, knowledge_home=knowledge_home)
        if resolved_revision is None and entry_record is not None:
            resolved_revision = entry_record.get("revision")
    root = Path(knowledge_root).resolve() if knowledge_root else None
    card_scope: dict = {}
    if root and primary_card:
        try:
            cpath = card_file(root, primary_card)
            if cpath.is_file():
                fm, _body = split_frontmatter(cpath.read_text(encoding="utf-8"), str(cpath))
                claims = fm.get("claims") or []
                for cl in claims:
                    if isinstance(cl, dict) and cl.get("id") == primary_claim:
                        card_scope = dict(cl.get("scope") or {})
                        break
                if not card_scope and claims and isinstance(claims[0], dict):
                    card_scope = dict(claims[0].get("scope") or {})
        except (KnowledgeError, OSError):
            card_scope = {}
    old_scope, new_scope, explicit_same = _extract_scope_pair(
        comparison_scope,
        refuted_scope=refuted_scope,
        observed_scope=observed_scope,
        old_scope=old_scope,
        new_scope=new_scope,
        scope=scope,
    )
    if not old_scope and card_scope:
        old_scope = dict(card_scope)
    if not old_scope and entry_record is not None and entry_record.get("scope"):
        old_scope = {k: v for k, v in entry_record["scope"].items() if v not in (None, "")}
    old_norm = scope_values(old_scope)
    new_norm = scope_values(new_scope)
    if explicit_same is not None:
        same_scope = bool(explicit_same)
        different_fields = []
        if not same_scope:
            different_fields = [
                dim for dim in sorted(set(old_norm) | set(new_norm)) if old_norm.get(dim) != new_norm.get(dim)
            ] or ["declared_scope"]
        relation = "same_scope_contradiction" if same_scope else "scope_split"
        invalidate_existing = same_scope
    elif old_norm and new_norm:
        different_fields = [
            dim for dim in sorted(set(old_norm) | set(new_norm)) if old_norm.get(dim) != new_norm.get(dim)
        ]
        same_scope = not different_fields
        relation = "same_scope_contradiction" if same_scope else "scope_split"
        invalidate_existing = same_scope
    elif new_norm and not old_norm:
        same_scope = False
        different_fields = ["original_scope_unknown"]
        relation = "needs_review"
        invalidate_existing = False
    else:
        same_scope = True
        different_fields = []
        relation = "same_scope_contradiction"
        invalidate_existing = True
    comparison_out = dict(comparison_scope) if isinstance(comparison_scope, dict) else {}
    comparison_out.update(
        {
            "same_scope": same_scope,
            "scope_match": "same" if same_scope else ("unknown" if relation == "needs_review" else "different"),
            "relation": relation,
            "scope_relation": relation,
            "different_fields": different_fields,
            "refuted_scope": old_norm or old_scope,
            "observed_scope": new_norm or new_scope,
            "normalized": {"refuted": old_norm, "observed": new_norm},
            "invalidate_existing": invalidate_existing,
            "requires_scope_split": relation == "scope_split",
            "scope_split": relation == "scope_split",
            "needs_review": relation == "needs_review",
        }
    )
    if old_scope:
        comparison_out.setdefault("refuted", old_scope)
    if new_scope:
        comparison_out.setdefault("observed", new_scope)
    artifact_list = list(verification_artifacts or [])
    if verification_artifact is not None:
        if isinstance(verification_artifact, list):
            artifact_list = [*artifact_list, *verification_artifact]
        else:
            artifact_list.insert(0, verification_artifact)
    artifact_value = verification_artifact if verification_artifact is not None else (
        artifact_list[0] if len(artifact_list) == 1 else (artifact_list or None)
    )
    bindings: list[dict] = []
    for cid in target_card_ids:
        binding = {"kind": "offline_card", "target_layer": "offline", "card_id": cid}
        sha = card_sha_for(root, cid)
        if sha:
            binding["card_sha256"] = sha
        if primary_claim and cid == primary_card:
            binding["claim_id"] = primary_claim
        bindings.append(binding)
    if primary_claim:
        bindings.append(
            {
                "kind": "offline_claim",
                "target_layer": "offline",
                "card_id": primary_card,
                "claim_id": primary_claim,
            }
        )
    if entry_id:
        entry_binding = {
            "kind": "online_entry",
            "target_layer": "online",
            "entry_id": entry_id,
            "revision": resolved_revision,
        }
        if entry_record is not None:
            entry_binding["status"] = entry_record.get("status")
        bindings.append(entry_binding)
    payload = {
        "refuting_event_id": refuting,
        "event_id": refuting,
        "card_id": primary_card,
        "card_ids": target_card_ids,
        "claim_id": primary_claim,
        "claim_ids": claim_list,
        "entry_id": entry_id,
        "entry_revision": resolved_revision,
        "revision": resolved_revision,
        "targets": bindings,
        "cited": {"card_id": primary_card, "claim_id": primary_claim, "entry_id": entry_id, "revision": resolved_revision},
        "verification_artifact": artifact_value,
        "verification_artifacts": artifact_list,
        "comparison_scope": comparison_out,
        "scope_relation": relation,
        "same_scope": same_scope,
        "scope_split": relation == "scope_split",
        "requires_scope_split": relation == "scope_split",
        "invalidate_existing": invalidate_existing,
        "needs_review": relation == "needs_review",
        "old_scope": old_norm or old_scope,
        "new_scope": new_norm or new_scope,
        "different_fields": different_fields,
    }
    if summary is None:
        target_label = primary_card or entry_id or "knowledge"
        summary = f"refutation {relation}: {target_label} refuted by {refuting}"
    refs = evidence_refs
    if refs is None and artifact_list:
        refs = [
            artifact if isinstance(artifact, dict) else {"kind": "verification_artifact", "path": str(artifact)}
            for artifact in artifact_list
        ]
    enqueue_target_ids = target_card_ids or ([entry_id] if entry_id else [])
    res = enqueue_curation(
        "refutation",
        summary=summary,
        target_ids=enqueue_target_ids,
        payload=payload,
        evidence_refs=refs,
        knowledge_home=knowledge_home,
    )
    return {
        **res,
        "target_ids": enqueue_target_ids,
        "scope_relation": relation,
        "same_scope": same_scope,
        "scope_split": relation == "scope_split",
        "needs_review": relation == "needs_review",
        "entry_id": entry_id,
        "entry_revision": resolved_revision,
    }
