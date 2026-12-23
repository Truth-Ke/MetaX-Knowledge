"""Deterministic derivation and evidence approval gate for online distillation candidates."""

from __future__ import annotations

import hashlib

from .loader import canonical_json
from .online import CONTRIBUTION_KINDS, GENERIC_SCOPE_VALUES, SCOPE_FIELDS

PASS_VERDICTS = frozenset(
    {
        "improved",
        "better",
        "pass",
        "passed",
        "accepted",
        "verified",
        "ok",
        "success",
        "keep",
        "would_keep",
        "selected",
        "selected_limited",
    }
)
_PERF_KEYS = (
    "throughput",
    "output_tokens_per_second",
    "tokens_per_second",
    "tps",
    "value",
    "score",
    "median",
)
_GAIN_KEYS = (
    "speedup",
    "gain",
    "ratio",
    "improvement",
    "median_speedup",
    "end_to_end_speedup",
    "speedup_vs_baseline",
)
_IGNORED_NUMERIC_KEYS = frozenset(
    {
        "pid",
        "schema_version",
        "exit_code",
        "attempts",
        "max_attempts",
        *_GAIN_KEYS,
    }
)


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _canonical(value) -> str:
    return canonical_json(value)


def derive_scope(event: dict) -> dict[str, str | None]:
    data = event.get("data") if isinstance(event.get("data"), dict) else {}
    context = event.get("context") if isinstance(event.get("context"), dict) else {}
    metadata = event.get("metadata") if isinstance(event.get("metadata"), dict) else {}
    found: dict[str, str] = {}
    for container in (
        data.get("environment"),
        data.get("scope"),
        context.get("environment"),
        context,
        metadata.get("environment"),
        metadata,
    ):
        if not isinstance(container, dict):
            continue
        for field in SCOPE_FIELDS:
            val = container.get(field)
            if field == "platform" and val in (None, ""):
                val = container.get("chip")
            if val in (None, ""):
                continue
            norm = str(val).strip().lower()
            if norm in GENERIC_SCOPE_VALUES:
                continue
            found.setdefault(field, norm)
    return {field: found.get(field) for field in SCOPE_FIELDS}


def derive_candidate(event: dict) -> dict:
    data = event.get("data") if isinstance(event.get("data"), dict) else {}
    configuration = data.get("configuration")
    if configuration is None:
        return {"configuration": None, "candidate_id": None, "configuration_sha256": None}
    raw = _canonical(configuration)
    sha = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    return {
        "configuration": configuration,
        "candidate_id": "cfg-" + sha[:12],
        "configuration_sha256": sha,
    }


def _primary_perf(mapping: dict | None) -> tuple[str | None, float | None]:
    if not isinstance(mapping, dict):
        return None, None
    for key in _PERF_KEYS:
        if key in mapping and _is_number(mapping[key]):
            return key, float(mapping[key])
    for key, value in sorted(mapping.items()):
        if _is_number(value) and key not in _IGNORED_NUMERIC_KEYS:
            return str(key), float(value)
    return None, None


def derive_verification(event: dict) -> dict:
    data = event.get("data") if isinstance(event.get("data"), dict) else {}
    raw_verification = data.get("verification")
    verification = raw_verification if isinstance(raw_verification, dict) else {}
    metrics = data.get("metrics") if isinstance(data.get("metrics"), dict) else {}
    comparison = data.get("comparison") if isinstance(data.get("comparison"), dict) else {}
    baseline = data.get("baseline") if isinstance(data.get("baseline"), dict) else None
    reasons: list[str] = []

    verdict_raw = verification.get("verdict")
    if verdict_raw is None:
        verdict_raw = verification.get("status")
    if verdict_raw is None:
        if verification.get("approved") is True:
            verdict_raw = "accepted"
        elif verification.get("approved") is False:
            verdict_raw = "rejected"
    verdict = None
    if isinstance(verdict_raw, str) and verdict_raw.strip():
        verdict = verdict_raw.strip().lower()
    else:
        reasons.append("missing_structured_verdict")

    exact = None
    for source in (metrics, verification):
        if isinstance(source.get("exact"), bool):
            exact = source["exact"]
            break
    if exact is None:
        for source in (metrics, verification):
            if isinstance(source.get("correct"), bool):
                exact = source["correct"]
                break
    if exact is None and isinstance(metrics.get("cases"), list) and metrics["cases"]:
        case_correct = [
            item.get("correct")
            for item in metrics["cases"]
            if isinstance(item, dict) and isinstance(item.get("correct"), bool)
        ]
        if len(case_correct) == len(metrics["cases"]):
            exact = all(case_correct)
    if exact is None and data.get("accepted") is True and verification.get("attribution_consistent") is True:
        exact = True
    if exact is False:
        reasons.append("correctness_failed")
    elif exact is None:
        reasons.append("missing_correctness")

    speedup = None
    for source in (verification, comparison, metrics, data):
        for key in _GAIN_KEYS:
            value = source.get(key)
            if _is_number(value):
                speedup = float(value)
                break
        if speedup is not None:
            break
    if speedup is None and _is_number(data.get("comparison")):
        speedup = float(data["comparison"])
    if speedup is None and _is_number(data.get("speedup_vs_baseline")):
        speedup = float(data["speedup_vs_baseline"])
    baseline_key, baseline_value = _primary_perf(baseline)
    candidate_key_name, candidate_value = _primary_perf(metrics)
    if baseline_value is not None and candidate_value is not None:
        if baseline_value > 0 and candidate_value > 0:
            computed = candidate_value / baseline_value
            if speedup is None:
                speedup = computed
            elif abs(computed - speedup) > max(0.02, 0.05 * abs(speedup)):
                reasons.append("comparison_mismatch_baseline")
        else:
            reasons.append("non_positive_comparison_metric")
    if speedup is None:
        reasons.append("missing_comparison_metric")
    elif speedup <= 1.0:
        reasons.append("no_verified_gain")

    candidate_trial = metrics.get("key") if isinstance(metrics.get("key"), str) else None
    verification_trial = verification.get("key") if isinstance(verification.get("key"), str) else None
    if candidate_trial and verification_trial and candidate_trial != verification_trial:
        reasons.append("trial_identity_mismatch")

    verdict_passed = verdict in PASS_VERDICTS
    if verdict is not None and not verdict_passed:
        reasons.append(f"verdict_not_passing:{verdict}")
    passed = bool(verdict_passed and exact is True and speedup is not None and speedup > 1.0 and not reasons)
    return {
        "verdict": verdict,
        "exact": exact,
        "speedup": round(speedup, 6) if speedup is not None else None,
        "candidate_key": candidate_trial or verification.get("key"),
        "verification_key": verification_trial,
        "metric_key": candidate_key_name or baseline_key,
        "baseline_key": baseline_key,
        "baseline": baseline,
        "metrics": metrics,
        "verification": raw_verification,
        "passed": passed,
        "reasons": reasons,
    }


def derive_event_facts(event: dict) -> dict:
    data = event.get("data") if isinstance(event.get("data"), dict) else {}
    return {
        "scope": derive_scope(event),
        "candidate": derive_candidate(event),
        "verification": derive_verification(event),
        "metrics": data.get("metrics") if isinstance(data.get("metrics"), dict) else {},
        "failure_class": str(event.get("failure_class") or "").strip().lower() or None,
    }


def _merge_evidence_refs(events: list[dict]) -> list[dict]:
    merged: list[dict] = []
    seen: set[str] = set()
    for event in events:
        for ref in event.get("evidence_refs") or []:
            key = _canonical(ref)
            if key not in seen:
                seen.add(key)
                merged.append(ref)
    return merged


def validate_candidate(entry: dict, batch_payloads: dict[str, dict]) -> tuple[dict | None, str | None]:
    """Validate one model-proposed candidate; return deterministic record or rejection reason."""
    if not isinstance(entry, dict):
        return None, "candidate_not_object"
    raw_ids = entry.get("source_event_ids")
    if not isinstance(raw_ids, list) or not raw_ids:
        return None, "missing_source_event_ids"
    if not all(isinstance(item, str) and item.strip() for item in raw_ids):
        return None, "invalid_source_event_ids"
    source_ids = list(dict.fromkeys(item.strip() for item in raw_ids))
    unknown = [eid for eid in source_ids if eid not in batch_payloads]
    if unknown:
        return None, "fabricated_source_event_ids:" + ",".join(unknown[:5])
    kind_raw = entry.get("contribution_kind")
    if not isinstance(kind_raw, str) or not kind_raw.strip():
        return None, "missing_contribution_kind"
    kind = kind_raw.strip().lower()
    if kind not in CONTRIBUTION_KINDS:
        return None, f"unknown_contribution_kind:{kind}"
    cited_events = [batch_payloads[eid] for eid in source_ids]
    for eid, event in zip(source_ids, cited_events, strict=True):
        allowed = event.get("contribute") or []
        if kind not in allowed:
            return None, f"contribution_kind_not_allowed:{kind}:{eid}"
        if event.get("failure_class") == "env_anomaly":
            return None, f"environment_anomaly_event:{eid}"
    observed_fact = entry.get("observed_fact")
    if not isinstance(observed_fact, str) or not observed_fact.strip():
        return None, "missing_observed_fact"
    title = entry.get("title")
    if not isinstance(title, str) or not title.strip():
        title = None
    hypothesis = entry.get("hypothesis")
    hypothesis = hypothesis.strip() if isinstance(hypothesis, str) else ""

    facts_list = [derive_event_facts(event) for event in cited_events]
    scope: dict[str, str | None] = {}
    for field in SCOPE_FIELDS:
        values = {facts["scope"].get(field) for facts in facts_list if facts["scope"].get(field)}
        if len(values) > 1:
            return None, f"cross_scope_join:{field}"
        scope[field] = next(iter(values)) if values else None

    knowledge_keys = {str(event.get("knowledge_key") or "") for event in cited_events}
    if len(knowledge_keys) > 1:
        return None, "incomparable_knowledge_keys"
    knowledge_key = next(iter(knowledge_keys)) or ""

    configs = {
        _canonical(facts["candidate"]["configuration"])
        for facts in facts_list
        if facts["candidate"]["configuration"] is not None
    }
    if len(configs) > 1:
        return None, "cross_candidate_join"
    metrics_sigs = {_canonical(facts["metrics"]) for facts in facts_list if facts["metrics"]}
    if len(metrics_sigs) > 1:
        return None, "cross_event_metrics_conflict"
    verification_sigs = {
        _canonical(facts["verification"]["verification"])
        for facts in facts_list
        if facts["verification"]["verification"] not in (None, {}, [])
    }
    if len(verification_sigs) > 1:
        return None, "cross_event_verification_conflict"

    facts = facts_list[0]
    if kind == "optimization":
        verification = facts["verification"]
        if not verification["passed"]:
            detail = ";".join(verification["reasons"]) or "unverified"
            return None, f"evidence_gate:optimization_requires_verified_comparison:{detail}"
    claim_verdict = facts["verification"]["verdict"]
    if kind == "hardware_fact" and claim_verdict not in PASS_VERDICTS:
        return None, (
            "evidence_gate:verified_fact_requires_passing_verdict:"
            f"{claim_verdict or 'missing'}"
        )
    if kind == "constraint" and claim_verdict in {
        "incomplete",
        "fail",
        "failed",
        "reject",
        "rejected",
    }:
        return None, (
            "evidence_gate:incomplete_verdict_blocks_verified_constraint:"
            f"{claim_verdict}"
        )

    candidate = facts["candidate"]
    candidate_id = candidate.get("candidate_id") or ""
    failure_class = facts.get("failure_class") or ""
    verdict = facts["verification"]["verdict"] or ""
    strategy_bits = []
    if candidate_id:
        strategy_bits.append(candidate_id)
    if failure_class:
        strategy_bits.append(f"failure={failure_class}")
    if verdict:
        strategy_bits.append(f"verdict={verdict}")
    strategy = ";".join(strategy_bits) or (
        f"{cited_events[0].get('flow_id', '')}:{cited_events[0].get('stage_id', '')}:{kind}"
    )

    stored_metrics = dict(facts["metrics"]) if isinstance(facts["metrics"], dict) else {}
    if candidate_id:
        stored_metrics["candidate_id"] = candidate_id
    verification_summary = {
        key: facts["verification"].get(key)
        for key in (
            "verdict",
            "exact",
            "speedup",
            "candidate_key",
            "verification_key",
            "passed",
            "reasons",
        )
    }
    stored_metrics["verification"] = verification_summary
    if facts["verification"].get("baseline") is not None:
        stored_metrics["baseline"] = facts["verification"]["baseline"]

    conditions = {
        "comparison_id": cited_events[0].get("comparison_id"),
        "environment": (cited_events[0].get("data") or {}).get("environment"),
        "scope": {key: value for key, value in scope.items() if value},
        "candidate": candidate,
        "verification": verification_summary,
    }
    base_title = title or (
        f"{cited_events[0].get('flow_id', 'flow')}:"
        f"{cited_events[0].get('stage_id', 'stage')}:{kind}"
    )
    record = {
        "knowledge_key": knowledge_key,
        "comparison_id": cited_events[0].get("comparison_id") or "",
        "domain": cited_events[0].get("domain") or "inference",
        "technology": cited_events[0].get("technology") or "unknown",
        "contribution_kind": kind,
        "title": base_title.strip(),
        "observed_fact": observed_fact.strip(),
        "hypothesis": hypothesis,
        "platform": scope.get("platform"),
        "sdk": scope.get("sdk"),
        "framework": scope.get("framework"),
        "branch": scope.get("branch"),
        "strategy": strategy,
        "metrics": stored_metrics,
        "conditions": conditions,
        "counterexamples": [],
        "evidence_refs": _merge_evidence_refs(cited_events),
        "source_event_ids": source_ids,
    }
    return record, None
