"""Deterministic derivation and evidence approval gate for online distillation candidates."""

from __future__ import annotations

import hashlib
import math

from .loader import canonical_json
from .online import CONTRIBUTION_KINDS
from .scope import GENERIC_SCOPE_VALUES, SCOPE_FIELDS, canonical_scope_value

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
FAILURE_VERDICTS = frozenset(
    {
        "fail",
        "failed",
        "reject",
        "rejected",
        "regression",
        "worse",
        "worse_than_baseline",
        "error",
        "timeout",
        "refuted",
        "mismatch",
        "invalid",
    }
)
BAD_STATE_TOKENS = frozenset(
    {
        "cancelled",
        "canceled",
        "skipped",
        "env_anomaly",
        "stop",
        "escalate",
        "error",
        "timeout",
        "incomplete",
        "pending",
        "blocked",
        "unknown",
    }
)
_HIGHER_IS_BETTER_KEYS = frozenset(
    {
        "throughput",
        "tps",
        "output_tokens_per_second",
        "tokens_per_second",
        "qps",
        "bandwidth_gb_s",
        "tflops",
        "gflops",
    }
)
_LOWER_IS_BETTER_KEYS = frozenset(
    {
        "latency",
        "latency_ms",
        "latency_us",
        "latency_ns",
        "ttft",
        "ttft_ms",
        "tpot",
        "tpot_ms",
        "itl",
        "itl_ms",
        "p50_ms",
        "p95_ms",
        "p99_ms",
        "median_ms",
        "elapsed",
        "time_ms",
        "time_us",
        "duration_s",
        "duration_ms",
    }
)
_PERF_KEYS = (
    "throughput",
    "tps",
    "qps",
    "output_tokens_per_second",
    "tokens_per_second",
    "bandwidth_gb_s",
    "tflops",
    "gflops",
    "latency_ms",
    "latency_us",
    "latency_ns",
    "ttft_ms",
    "tpot_ms",
    "itl_ms",
    "p50_ms",
    "p95_ms",
    "p99_ms",
    "median_ms",
    "latency",
    "ttft",
    "tpot",
    "itl",
    "elapsed",
    "time_ms",
    "time_us",
    "duration_s",
    "duration_ms",
)
_LOWER_SUFFIXES = ("_ms", "_us", "_ns", "_s", "_latency", "_time", "_duration")
_LOWER_PREFIXES = ("p50", "p95", "p99", "ttft", "tpot", "itl", "latency", "time_", "elapsed")
_HIGHER_SUFFIXES = ("_tps", "_qps", "_throughput", "_tflops", "_gflops", "_gb_s", "_per_second")
_GAIN_KEYS = (
    "speedup",
    "gain",
    "ratio",
    "improvement",
    "median_speedup",
    "end_to_end_speedup",
    "speedup_vs_baseline",
)
_STATE_KEYS = ("status", "state", "outcome", "verdict", "failure_class")


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def derive_scope(event: dict) -> dict[str, str | None]:
    data = event.get("data") if isinstance(event.get("data"), dict) else {}
    context = event.get("context") if isinstance(event.get("context"), dict) else {}
    metadata = event.get("metadata") if isinstance(event.get("metadata"), dict) else {}
    found: dict[str, str] = {}
    for container in (
        data.get("environment"),
        data.get("scope"),
        data,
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
                if val in (None, "") and container is not data:
                    val = container.get("target")
            if val in (None, ""):
                continue
            norm = canonical_scope_value(field, val)
            if not norm or norm in GENERIC_SCOPE_VALUES:
                continue
            found.setdefault(field, norm)
    return {field: found.get(field) for field in SCOPE_FIELDS}


def derive_candidate(event: dict) -> dict:
    data = event.get("data") if isinstance(event.get("data"), dict) else {}
    configuration = data.get("configuration")
    if configuration is None:
        return {"configuration": None, "candidate_id": None, "configuration_sha256": None}
    raw = canonical_json(configuration)
    sha = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    return {
        "configuration": configuration,
        "candidate_id": "cfg-" + sha[:12],
        "configuration_sha256": sha,
    }


def _metric_direction(key: str | None) -> str | None:
    if not key:
        return None
    norm = str(key).strip().lower()
    if norm in _LOWER_IS_BETTER_KEYS:
        return "lower"
    if norm in _HIGHER_IS_BETTER_KEYS:
        return "higher"
    if norm.endswith(_LOWER_SUFFIXES) or norm.startswith(_LOWER_PREFIXES):
        return "lower"
    if norm.endswith(_HIGHER_SUFFIXES):
        return "higher"
    return None


def _primary_perf(mapping: dict | None) -> tuple[str | None, float | None]:
    if not isinstance(mapping, dict):
        return None, None
    for key in _PERF_KEYS:
        if key in mapping and _is_number(mapping[key]):
            return key, float(mapping[key])
    for key, value in sorted(mapping.items()):
        if _is_number(value) and _metric_direction(str(key)) is not None:
            return str(key), float(value)
    return None, None


def _has_non_finite_number(value) -> bool:
    if isinstance(value, float):
        return not math.isfinite(value)
    if isinstance(value, dict):
        return any(_has_non_finite_number(v) for v in value.values())
    if isinstance(value, list):
        return any(_has_non_finite_number(v) for v in value)
    return False


def _has_negative_flag(data: dict, raw_verification) -> bool:
    if data.get("accepted") is False or data.get("passed") is False:
        return True
    if raw_verification is False:
        return True
    if isinstance(raw_verification, dict):
        return any(raw_verification.get(k) is False for k in ("passed", "approved", "accepted", "verified"))
    return False


def _cases_exact(cases) -> bool | None:
    """Three-state case evaluation: any explicit False -> False; all valid True -> True; else None."""
    if not isinstance(cases, list) or not cases:
        return None
    saw_false = False
    all_valid = True
    for case in cases:
        if not isinstance(case, dict):
            all_valid = False
            continue
        bools = [
            case[key]
            for key in ("correct", "passed", "ok", "exact")
            if isinstance(case.get(key), bool)
        ]
        if not bools:
            all_valid = False
            continue
        if any(flag is False for flag in bools):
            saw_false = True
    if saw_false:
        return False
    return True if all_valid else None


def derive_verification(event: dict) -> dict:
    data = event.get("data") if isinstance(event.get("data"), dict) else {}
    raw_verification = data.get("verification")
    verification = raw_verification if isinstance(raw_verification, dict) else {}
    metrics = data.get("metrics") if isinstance(data.get("metrics"), dict) else {}
    comparison = data.get("comparison") if isinstance(data.get("comparison"), dict) else {}
    baseline = data.get("baseline") if isinstance(data.get("baseline"), dict) else None
    reasons: list[str] = []

    verdict_raw = None
    if raw_verification is False:
        verdict_raw = "failed"
    elif isinstance(raw_verification, str) and raw_verification.strip():
        verdict_raw = raw_verification.strip()
    else:
        verdict_raw = verification.get("verdict")
        if verdict_raw is None:
            verdict_raw = verification.get("status")
        if verdict_raw is None:
            if verification.get("approved") is True:
                verdict_raw = "accepted"
            elif verification.get("approved") is False:
                verdict_raw = "rejected"
            elif verification.get("passed") is False:
                verdict_raw = "failed"
            elif verification.get("verified") is True:
                verdict_raw = "verified"
            elif isinstance(verification.get("verification_status"), str) and verification["verification_status"].strip():
                verdict_raw = verification["verification_status"]
    verdict = None
    if isinstance(verdict_raw, str) and verdict_raw.strip():
        verdict = verdict_raw.strip().lower()
    else:
        reasons.append("missing_structured_verdict")

    exact_signals: list[bool] = []
    for source in (metrics, verification):
        for flag_key in ("exact", "correct"):
            if isinstance(source.get(flag_key), bool):
                exact_signals.append(source[flag_key])
        cases_ok = _cases_exact(source.get("cases"))
        if isinstance(cases_ok, bool):
            exact_signals.append(cases_ok)
    if any(sig is False for sig in exact_signals):
        exact = False
    elif exact_signals:
        exact = True
    elif data.get("accepted") is True and verification.get("attribution_consistent") is True:
        exact = True
    else:
        exact = None
    if exact is False:
        reasons.append("correctness_failed")
    elif exact is None:
        reasons.append("missing_correctness")

    if _has_negative_flag(data, raw_verification):
        reasons.append("conflicting_negative_signal")

    if any(_has_non_finite_number(src) for src in (baseline, metrics, comparison, raw_verification)):
        reasons.append("non_finite_metric")

    speedup = None
    for source in (verification, comparison, metrics, data):
        if not isinstance(source, dict):
            continue
        for key in _GAIN_KEYS:
            value = source.get(key)
            if _is_number(value):
                speedup = float(value)
                break
        if speedup is not None:
            break
    if speedup is None and _is_number(data.get("comparison")):
        speedup = float(data["comparison"])
    baseline_key, baseline_value = _primary_perf(baseline)
    candidate_key_name, candidate_value = _primary_perf(metrics)
    if baseline_value is not None and candidate_value is not None:
        direction = _metric_direction(baseline_key)
        if baseline_key != candidate_key_name:
            reasons.append("comparison_metric_mismatch")
        elif direction is None:
            reasons.append("ambiguous_comparison_metric")
        elif baseline_value <= 0 or candidate_value <= 0:
            reasons.append("non_positive_comparison_metric")
        else:
            computed = (
                baseline_value / candidate_value
                if direction == "lower"
                else candidate_value / baseline_value
            )
            if not math.isfinite(computed):
                reasons.append("non_finite_metric")
            else:
                if computed <= 1.0:
                    reasons.append("no_verified_gain")
                if speedup is None:
                    speedup = computed
                elif abs(computed - speedup) > max(0.02, 0.05 * abs(speedup)):
                    reasons.append("comparison_mismatch_baseline")
    if speedup is None:
        reasons.append("missing_comparison_metric")
    elif speedup <= 1.0 and "no_verified_gain" not in reasons:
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
            key = canonical_json(ref)
            if key not in seen:
                seen.add(key)
                merged.append(ref)
    return merged


def _state_tokens(event: dict, facts: dict) -> set[str]:
    tokens: set[str] = set()
    failure_class = str(event.get("failure_class") or facts.get("failure_class") or "").strip().lower()
    if failure_class:
        tokens.add(failure_class)
    raw_verification = facts["verification"].get("verification")
    containers: list[dict] = []
    if isinstance(raw_verification, dict):
        containers.append(raw_verification)
    data = event.get("data") if isinstance(event.get("data"), dict) else {}
    containers.append(data)
    for key in ("verification", "gate", "decision", "result"):
        nested = data.get(key)
        if isinstance(nested, dict):
            containers.append(nested)
    for container in containers:
        for key in _STATE_KEYS:
            value = container.get(key)
            if isinstance(value, str) and value.strip():
                tokens.add(value.strip().lower())
    verdict = facts["verification"].get("verdict")
    if verdict:
        tokens.add(str(verdict).strip().lower())
    return tokens


def _has_evidence_refs(event: dict) -> bool:
    refs = event.get("evidence_refs")
    return isinstance(refs, list) and any(
        (isinstance(ref, dict) and bool(ref)) or (isinstance(ref, str) and bool(ref.strip()))
        for ref in refs
    )


def _has_failure_evidence(event: dict, facts: dict) -> bool:
    tokens = _state_tokens(event, facts)
    if tokens & {"env_anomaly", "cancelled", "canceled", "skipped"}:
        return False
    verification = facts["verification"]
    verdict = verification.get("verdict")
    if verdict in FAILURE_VERDICTS or (tokens & FAILURE_VERDICTS):
        return True
    if verification.get("exact") is False:
        return True
    speedup = verification.get("speedup")
    if _is_number(speedup) and float(speedup) < 1.0:
        return True
    if facts.get("failure_class") and facts["failure_class"] not in {"none", "unknown", "env_anomaly"}:
        return True
    data = event.get("data") if isinstance(event.get("data"), dict) else {}
    if data.get("hypothesis_refuted") is True or data.get("refuted") is True:
        return True
    return _has_negative_flag(data, verification.get("verification"))


def _gate_reason(
    kind: str,
    cited_events: list[dict],
    facts_list: list[dict],
    source_ids: list[str],
) -> str | None:
    for eid, event, facts in zip(source_ids, cited_events, facts_list, strict=True):
        verification = facts["verification"]
        tokens = _state_tokens(event, facts)
        if kind == "optimization":
            comparison_id = str(event.get("comparison_id") or "")
            if not comparison_id or comparison_id.startswith("cmp-isolated-"):
                return (
                    "evidence_gate:optimization_requires_verified_comparison:"
                    f"isolated_comparison:{eid}"
                )
            if not verification["passed"]:
                detail = ";".join(verification["reasons"]) or "unverified"
                return f"evidence_gate:optimization_requires_verified_comparison:{detail}"
        elif kind in ("failure", "hypothesis_refuted"):
            if not _has_failure_evidence(event, facts):
                return f"evidence_gate:{kind}_requires_failure_evidence:{eid}"
        elif kind in ("hardware_fact", "constraint"):
            verdict = verification.get("verdict")
            if verdict not in PASS_VERDICTS:
                label = "missing" if verdict is None else str(verdict)
                return f"evidence_gate:verified_fact_requires_passing_verdict:{label}"
            if tokens & BAD_STATE_TOKENS:
                bad = sorted(tokens & BAD_STATE_TOKENS)[0]
                return f"evidence_gate:verified_fact_requires_passing_verdict:{bad}"
            if verification.get("exact") is False:
                return "evidence_gate:verified_fact_requires_passing_verdict:exact_false"
        elif kind in ("observation", "api_behavior", "env_behavior"):
            if tokens & BAD_STATE_TOKENS:
                bad = sorted(tokens & BAD_STATE_TOKENS)[0]
                return f"evidence_gate:{kind}_rejects_{bad}_event:{eid}"
            data = event.get("data") if isinstance(event.get("data"), dict) else {}
            if (
                verification.get("verdict") in FAILURE_VERDICTS
                or verification.get("exact") is False
                or _has_negative_flag(data, verification.get("verification"))
            ):
                return f"evidence_gate:{kind}_rejects_failed_event:{eid}"
        if not _has_evidence_refs(event):
            return f"evidence_gate:{kind}_requires_evidence:{eid}"
    return None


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

    knowledge_keys = {str(event.get("knowledge_key") or "").strip().lower() for event in cited_events}
    if len(knowledge_keys) > 1:
        return None, "incomparable_knowledge_keys"
    knowledge_key = next(iter(knowledge_keys)) or ""

    gate_reason = _gate_reason(kind, cited_events, facts_list, source_ids)
    if gate_reason:
        return None, gate_reason

    comparison_ids = {str(event.get("comparison_id") or "").strip() for event in cited_events if event.get("comparison_id")}
    if len(comparison_ids) > 1:
        return None, "cross_comparison_join"
    domains = {str(event.get("domain") or "").strip().lower() for event in cited_events if event.get("domain")}
    if len(domains) > 1:
        return None, "cross_domain_join"

    configs = {
        canonical_json(facts["candidate"]["configuration"])
        for facts in facts_list
        if facts["candidate"]["configuration"] is not None
    }
    if len(configs) > 1:
        return None, "cross_candidate_join"
    baseline_sigs = {
        canonical_json(facts["verification"]["baseline"])
        for facts in facts_list
        if facts["verification"].get("baseline") not in (None, {})
    }
    if len(baseline_sigs) > 1:
        return None, "cross_event_baseline_conflict"
    metrics_sigs = {canonical_json(facts["metrics"]) for facts in facts_list if facts["metrics"]}
    if len(metrics_sigs) > 1:
        return None, "cross_event_metrics_conflict"
    verification_sigs = {
        canonical_json(facts["verification"]["verification"])
        for facts in facts_list
        if facts["verification"]["verification"] not in (None, {}, [])
    }
    if len(verification_sigs) > 1:
        return None, "cross_event_verification_conflict"

    candidate = next(
        (f["candidate"] for f in facts_list if f["candidate"].get("configuration") is not None),
        facts_list[0]["candidate"],
    )
    metrics_dict = next((f["metrics"] for f in facts_list if f["metrics"]), {})
    verification_facts = next(
        (
            f["verification"]
            for f in facts_list
            if f["verification"].get("verification") not in (None, {}, [])
            or f["verification"].get("verdict") is not None
        ),
        facts_list[0]["verification"],
    )
    failure_class = next((f["failure_class"] for f in facts_list if f.get("failure_class")), None) or ""
    environment_val = next(
        (
            (ev.get("data") or {}).get("environment")
            for ev in cited_events
            if isinstance((ev.get("data") or {}).get("environment"), dict)
            and (ev.get("data") or {}).get("environment")
        ),
        (cited_events[0].get("data") or {}).get("environment"),
    )
    candidate_id = candidate.get("candidate_id") or ""
    verdict = verification_facts["verdict"] or ""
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

    stored_metrics = dict(metrics_dict) if isinstance(metrics_dict, dict) else {}
    if candidate_id:
        stored_metrics["candidate_id"] = candidate_id
    verification_summary = {
        key: verification_facts.get(key)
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
    if verification_facts.get("baseline") is not None:
        stored_metrics["baseline"] = verification_facts["baseline"]

    conditions = {
        "comparison_id": next(iter(comparison_ids), None) or cited_events[0].get("comparison_id"),
        "environment": environment_val,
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
        "comparison_id": next(iter(comparison_ids), "") or cited_events[0].get("comparison_id") or "",
        "domain": next(iter(domains), "") or cited_events[0].get("domain") or "inference",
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
        "counterexamples": None,
        "evidence_refs": _merge_evidence_refs(cited_events),
        "source_event_ids": source_ids,
    }
    return record, None
