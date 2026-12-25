#!/usr/bin/env python3
"""Offline stable retrieval evaluation.

Runs the independent stable cases in evals/stable_cases.yaml against the
explicit stable view and fails on leakage, missing stable cards, failed
expectations, or required language/filter gaps. Evaluation never approves or
publishes cards. Legacy draft/fixture evaluation is intentionally unsupported.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from metax_knowledge.loader import KnowledgeError, resolve_knowledge_root  # noqa: E402
from metax_knowledge.query import QueryBatch, normalize_filters  # noqa: E402

STABLE_CASES = ROOT / "evals" / "stable_cases.yaml"


def _raw_filters(case: dict, status: str) -> dict:
    f = dict(case.get("filters") or {})
    raw = {k: f[k] for k in ("platform", "branch", "framework", "sdk", "commit", "operator", "domain", "technology", "profile") if k in f}
    if f.get("tags"):
        raw["tags"] = list(f["tags"]) if isinstance(f["tags"], list) else [f["tags"]]
    if case.get("query"):
        raw["query"] = case["query"]
    contracts = {}
    if isinstance(f.get("contract"), dict):
        contracts.update({str(k): str(v) for k, v in f["contract"].items()})
    if isinstance(f.get("contracts"), dict):
        contracts.update({str(k): str(v) for k, v in f["contracts"].items()})
    if contracts:
        raw["contracts"] = contracts
    raw["status"] = status
    return raw


def _read_expectations(case: dict) -> tuple[list[str], list[list[str]], list[str]]:
    expected = list(case.get("expected_ids") or [])
    any_groups = [list(g) for g in (case.get("expected_any") or [])]
    order = []
    for cid in expected:
        if cid not in order:
            order.append(cid)
    for group in any_groups:
        if group and group[0] not in order:
            order.append(group[0])
    return expected, any_groups, order


def _visible_ids(repo, status: str) -> set[str]:
    out = set()
    for card in repo.cards:
        fm = card["fm"]
        if status == "stable":
            if fm.get("status") == "stable" and card.get("workflow_stage") == "stable":
                out.add(card["id"])
        elif fm.get("status") == status:
            out.add(card["id"])
    return out


def _missing_reason(repo, cid: str) -> str:
    card = repo.cards_by_id.get(cid)
    if not card:
        return "missing_card"
    status = card["fm"].get("status")
    stage = card.get("workflow_stage")
    if status != "stable":
        return f"status={status}"
    if stage != "stable":
        return f"workflow_stage={stage}"
    return "not_visible"


def _empty_stats() -> dict:
    return {
        "cases": 0, "positive_cases": 0, "filtered_positive_cases": 0,
        "expected_slots": 0, "hit_slots_top5": 0,
        "rr_sum": 0.0, "rr5_sum": 0.0,
        "precision_sum": 0.0, "noise_sum": 0.0,
        "neg_dcg_sum": 0.0, "neg_dcg5_sum": 0.0,
        "hard_negative_cases": 0, "hard_negative_rejected": 0,
    }


def _finish_stats(stats: dict) -> dict:
    slots = stats["expected_slots"]
    positives = stats["positive_cases"]
    hard_cases = stats.get("hard_negative_cases", 0)
    hard_rejected = stats.get("hard_negative_rejected", 0)
    return {
        "cases": stats["cases"],
        "positive_cases": positives,
        "filtered_positive_cases": stats["filtered_positive_cases"],
        "expected_slots": slots,
        "hit_slots_top5": stats["hit_slots_top5"],
        "recall_at_5": round(stats["hit_slots_top5"] / slots, 4) if slots else None,
        "mrr": round(stats["rr_sum"] / positives, 4) if positives else None,
        "mrr_at_5": round(stats["rr5_sum"] / positives, 4) if positives else None,
        "precision_at_k_star": round(stats["precision_sum"] / positives, 4) if positives else None,
        "noise_at_k_star": round(stats["noise_sum"] / positives, 4) if positives else None,
        "neg_dcg": round(stats["neg_dcg_sum"] / positives, 4) if positives else None,
        "neg_dcg_at_5": round(stats["neg_dcg5_sum"] / positives, 4) if positives else None,
        "hard_negative_cases": hard_cases,
        "hard_negative_rejection_rate": round(hard_rejected / hard_cases, 4) if hard_cases else None,
    }


def case_retrieval_metrics(returned_ids: list[str], relevant_ids: set[str]) -> dict:
    """Precision/noise and negative-penalty DCG over a returned hit list."""
    returned = list(returned_ids)
    k_star = len(returned)
    relevant_hits = sum(1 for hid in returned if hid in relevant_ids)
    precision = (relevant_hits / k_star) if k_star else 0.0
    neg_dcg = sum(
        (1.0 if hid in relevant_ids else -1.0) / math.log2(index + 1)
        for index, hid in enumerate(returned, start=1)
    )
    neg_dcg_at_5 = sum(
        (1.0 if hid in relevant_ids else -1.0) / math.log2(index + 1)
        for index, hid in enumerate(returned[:5], start=1)
    )
    return {
        "k_star": k_star,
        "relevant_hits": relevant_hits,
        "precision_at_k_star": round(precision, 4),
        "noise_at_k_star": round(1.0 - precision, 4),
        "neg_dcg": round(neg_dcg, 4),
        "neg_dcg_at_5": round(neg_dcg_at_5, 4),
    }


def run_cases(root: Path, cases_data: dict, *, status: str = "stable", limit: int = 20, mode: str = "release") -> dict:
    if status != "stable" or mode != "release":
        raise KnowledgeError("eval.stable_only", "retrieval evaluation only supports the stable release view", exit_code=2)
    with QueryBatch(root) as batch:
        return _run_cases_with_batch(batch, cases_data, limit=limit)


def _run_cases_with_batch(batch, cases_data: dict, *, limit: int = 20) -> dict:
    status = "stable"
    meta = batch.meta
    repo = batch.repo
    corpus_cards = batch.discover({"status": status})["cards"]
    stable_cards = batch.discover({"status": "stable"})["cards"]
    visible_ids = _visible_ids(repo, status)
    stable_visible_ids = _visible_ids(repo, "stable")
    required_stable = list(cases_data.get("required_stable_ids") or [])
    required_languages = [str(x) for x in (cases_data.get("required_languages") or [])]
    results = []
    cat_cases = Counter()
    cat_passed = Counter()
    cat_known_gaps = Counter()
    total_slots = hit_slots = 0
    rr_sum = 0.0
    rr5_sum = 0.0
    positive_cases = 0
    precision_sum = noise_sum = 0.0
    neg_dcg_sum = neg_dcg5_sum = 0.0
    hard_negative_cases = hard_negative_rejected = 0
    cases_any_hit = cases_all_hit = 0
    read_ok_cards = read_total_cards = 0
    sum_total_after = 0
    filtered_cases = filtered_positive_cases = filtered_positive_hits = 0
    missing_evidence = []
    forbidden_leaks = []
    view_leaks = []
    missing_stable_details = []
    failed = []
    known_gaps = []
    lang_stats = defaultdict(_empty_stats)

    def note_missing_stable(cid: str, reason: str, *, source: str, case_id: str | None = None):
        rec = {"id": cid, "reason": reason, "source": source}
        if case_id:
            rec["case_id"] = case_id
        missing_stable_details.append(rec)

    for case in cases_data.get("cases") or []:
        cid = case["id"]
        lang = str(case.get("language") or "unspecified")
        raw = _raw_filters(case, status)
        expected_ids, expected_any, order = _read_expectations(case)
        is_positive = bool(expected_ids or expected_any)
        filters_present = bool(case.get("filters"))
        if filters_present:
            filtered_cases += 1
        if is_positive and filters_present:
            filtered_positive_cases += 1
        case_rec = {
            "id": cid, "category": case.get("category"), "language": lang,
            "question": case.get("question"),
            "filters_raw": case.get("filters") or {}, "filters_new": raw,
            "known_gap": bool(case.get("known_gap")), "must_hit_top5": bool(case.get("must_hit_top5", True)),
            "status": "pass", "error": None, "total_after_filter": 0,
            "top5_ids": [], "top20_ids": [], "hit_ids_top5": [],
            "missing_expected_top5": list(expected_ids),
            "forbidden_ids_found": [], "required_claims_missing": [],
            "required_evidence_missing": [], "read_checks_failed": [],
            "view_leak_ids": [], "missing_stable": [],
            "needs_info": list(case.get("notes") or []) if isinstance(case.get("notes"), list) else ([case["notes"]] if case.get("notes") else []),
        }
        for eid in expected_ids:
            if eid not in stable_visible_ids:
                reason = _missing_reason(repo, eid)
                case_rec["missing_stable"].append({"id": eid, "reason": reason})
                note_missing_stable(eid, reason, source="expected", case_id=cid)
        for group in expected_any:
            if group and not any(g in stable_visible_ids for g in group):
                reason = "no_expected_any_stable:" + ",".join(f"{g}={_missing_reason(repo, g)}" for g in group)
                case_rec["missing_stable"].append({"id": "ANY(" + ",".join(group) + ")", "reason": reason})
                note_missing_stable("ANY(" + ",".join(group) + ")", reason, source="expected_any", case_id=cid)
        expect_error = case.get("expect_error")
        try:
            filt = normalize_filters(raw, repo, allow_empty=True)
            data = batch.search(filt, limit=limit)
        except KnowledgeError as exc:
            case_rec["error"] = {"code": exc.code, "exit_code": exc.exit_code, "message": exc.message}
            if expect_error:
                if exc.code == expect_error:
                    case_rec["status"] = "pass"
                else:
                    case_rec["status"] = "fail"
                    failed.append(cid)
            else:
                case_rec["status"] = "fail"
                failed.append(cid)
            results.append(case_rec)
            continue
        if expect_error:
            case_rec["status"] = "fail"
            case_rec["error"] = {"code": None, "message": f"expected error {expect_error} but search succeeded"}
            failed.append(cid)
            results.append(case_rec)
            continue
        hits = data.get("hits") or []
        top5 = hits[:5]
        top20 = hits
        top5_ids = [h["id"] for h in top5]
        top20_ids = [h["id"] for h in top20]
        hits_by_id = {h["id"]: h for h in hits}
        case_rec["total_after_filter"] = data.get("total", 0)
        sum_total_after += data.get("total", 0)
        case_rec["top5_ids"] = top5_ids
        case_rec["top20_ids"] = top20_ids
        # Any hit outside the requested status/workflow view is a view leak.
        leaked_view = sorted({hid for hid in top20_ids if hid not in visible_ids})
        if leaked_view:
            case_rec["view_leak_ids"] = leaked_view
            view_leaks.append({"case_id": cid, "ids": leaked_view, "view": status})
        # forbidden leak check against top20
        leaked = sorted(set(case.get("forbidden_ids") or []) & set(top20_ids))
        if leaked:
            case_rec["forbidden_ids_found"] = leaked
            forbidden_leaks.append({"case_id": cid, "ids": leaked})
        if case.get("expect_empty"):
            hard_negative_cases += 1
            rejected = data.get("total", 0) == 0
            if rejected:
                hard_negative_rejected += 1
            case_rec["hard_negative"] = True
            case_rec["hard_negative_rejected"] = rejected
        if case.get("expect_empty") and data.get("total", 0) != 0:
            case_rec["expected_empty_but_total"] = data.get("total", 0)
        # expected slots and hits
        hit_ids = []
        missing = []
        case_slots = case_hit_slots = 0
        for eid in expected_ids:
            total_slots += 1
            case_slots += 1
            if eid in top5_ids:
                hit_slots += 1
                case_hit_slots += 1
                hit_ids.append(eid)
            else:
                missing.append(eid)
        for group in expected_any:
            total_slots += 1
            case_slots += 1
            found = [x for x in group if x in top5_ids]
            if found:
                hit_slots += 1
                case_hit_slots += 1
                hit_ids.extend(found)
            else:
                missing.append("ANY(" + ",".join(group) + ")")
        case_rec["hit_ids_top5"] = sorted(set(hit_ids))
        case_rec["missing_expected_top5"] = missing
        case_rr = case_rr5 = 0.0
        case_precision = case_noise = case_neg_dcg = case_neg_dcg5 = 0.0
        if is_positive:
            positive_cases += 1
            relevant_ids = set(expected_ids)
            for group in expected_any:
                relevant_ids.update(str(x) for x in group)
            metrics = case_retrieval_metrics(top20_ids, relevant_ids)
            case_rec.update(metrics)
            case_precision = metrics["precision_at_k_star"]
            case_noise = metrics["noise_at_k_star"]
            case_neg_dcg = metrics["neg_dcg"]
            case_neg_dcg5 = metrics["neg_dcg_at_5"]
            precision_sum += case_precision
            noise_sum += case_noise
            neg_dcg_sum += case_neg_dcg
            neg_dcg5_sum += case_neg_dcg5
            if hit_ids:
                cases_any_hit += 1
                if is_positive and filters_present:
                    filtered_positive_hits += 1
            if not missing:
                cases_all_hit += 1
            # MRR: first expected/group member in top20; mrr_at_5 only if inside top5.
            rank = 0
            for i, hid in enumerate(top20_ids, start=1):
                if hid in expected_ids or any(hid in g for g in expected_any):
                    rank = i
                    break
            if rank:
                rr_sum += 1.0 / rank
                case_rr = 1.0 / rank
                if rank <= 5:
                    rr5_sum += 1.0 / rank
                    case_rr5 = 1.0 / rank
        # required claims / evidence for expected cards that are present in top5
        req_claims = case.get("required_claims") or {}
        req_ev = case.get("required_evidence_keys") or {}
        for eid in expected_ids:
            if eid not in hits_by_id or eid not in top5_ids:
                continue
            hit = hits_by_id[eid]
            for cl in req_claims.get(eid) or []:
                if cl not in (hit.get("matched_claims") or []):
                    miss = {"case_id": cid, "card_id": eid, "missing_claim": cl}
                    case_rec["required_claims_missing"].append(miss)
                    missing_evidence.append(miss)
            for ev in req_ev.get(eid) or []:
                if ev not in (hit.get("evidence_keys") or []):
                    miss = {"case_id": cid, "card_id": eid, "missing_evidence_key": ev}
                    case_rec["required_evidence_missing"].append(miss)
                    missing_evidence.append(miss)
            # read check for expected hit card
            read_total_cards += 1
            try:
                rd = batch.read(eid, status=status)
                if rd.get("status") == status:
                    read_ok_cards += 1
                else:
                    case_rec["read_checks_failed"].append({"card_id": eid, "reason": f"status={rd.get('status')}"})
            except KnowledgeError as exc:
                case_rec["read_checks_failed"].append({"card_id": eid, "reason": exc.code})
        hard_missing = bool(
            missing or case_rec["forbidden_ids_found"] or case_rec["required_claims_missing"]
            or case_rec["required_evidence_missing"] or case_rec["read_checks_failed"] or case_rec["view_leak_ids"]
        )
        if case.get("expect_empty") and data.get("total", 0) != 0:
            hard_missing = True
        if hard_missing:
            case_rec["status"] = "fail"
            failed.append(cid)
        results.append(case_rec)
        # language metrics
        lst = lang_stats[lang]
        lst["cases"] += 1
        if is_positive:
            lst["positive_cases"] += 1
            if filters_present:
                lst["filtered_positive_cases"] += 1
        lst["expected_slots"] += case_slots
        lst["hit_slots_top5"] += case_hit_slots
        lst["rr_sum"] += case_rr
        lst["rr5_sum"] += case_rr5
        if is_positive:
            lst["precision_sum"] += case_precision
            lst["noise_sum"] += case_noise
            lst["neg_dcg_sum"] += case_neg_dcg
            lst["neg_dcg5_sum"] += case_neg_dcg5
        if case.get("expect_empty"):
            lst["hard_negative_cases"] += 1
            if case_rec.get("hard_negative_rejected"):
                lst["hard_negative_rejected"] += 1

    for rid in required_stable:
        if rid not in stable_visible_ids:
            note_missing_stable(rid, _missing_reason(repo, rid), source="required_stable")
    missing_stable_ids = sorted({row["id"] for row in missing_stable_details})
    missing_stable_details.sort(key=lambda r: (r["id"], r["source"], r.get("case_id") or ""))
    present_languages = sorted({r["language"] for r in results if r["language"] != "unspecified"})
    missing_required_languages = [lang for lang in required_languages if lang not in present_languages]

    for r in results:
        cat = str(r.get("category") or "uncategorized")
        cat_cases[cat] += 1
        if r["status"] == "pass":
            cat_passed[cat] += 1
        if r["status"] == "known_gap":
            cat_known_gaps[cat] += 1
    recall = (hit_slots / total_slots) if total_slots else None
    mrr = (rr_sum / positive_cases) if positive_cases else None
    mrr_at_5 = (rr5_sum / positive_cases) if positive_cases else None
    local_gate_ok = not failed and not forbidden_leaks and not view_leaks and not any(r["status"] == "fail" for r in results)
    release_reasons = []
    if stable_cards == 0:
        release_reasons.append("stable view is empty (0 stable cards)")
    if missing_stable_ids:
        release_reasons.append("missing stable cards: " + ", ".join(missing_stable_ids[:12]))
    if forbidden_leaks:
        release_reasons.append(f"{len(forbidden_leaks)} forbidden leakage case(s)")
    if view_leaks:
        release_reasons.append(f"{len(view_leaks)} non-stable view leak case(s)")
    if failed:
        release_reasons.append("failed cases: " + ", ".join(failed))
    if missing_evidence:
        release_reasons.append(f"{len(missing_evidence)} missing claim/evidence check(s)")
    if missing_required_languages:
        release_reasons.append("missing required languages: " + ", ".join(missing_required_languages))
    release_ok = not release_reasons
    release_gate = {
        "status": "eligible_for_manual_release_review" if release_ok else "blocked",
        "external": True,
        "reason": (
            "stable retrieval eval passed; manual review and publication remain separate maintainer actions"
            if release_ok else "; ".join(release_reasons)
        ),
    }
    return {
        "schema_version": "metax-knowledge.retrieval-eval.v1",
        "mode": "release",
        "view": "stable",
        "cases_file": cases_data.get("_source_path"),
        "index_fingerprint": meta.get("fingerprint"),
        "note": "Independent stable retrieval evaluation; release gate does not approve or publish cards.",
        "summary": {
            "cases": len(results),
            "positive_cases": positive_cases,
            "cases_with_filters": filtered_cases,
            "filtered_positive_cases": filtered_positive_cases,
            "filtered_positive_hits_top5": filtered_positive_hits,
            "corpus_visible_cards": corpus_cards,
            "default_stable_cards": stable_cards,
            "after_filter_samples_total": sum_total_after,
            "expected_slots": total_slots,
            "hit_slots_top5": hit_slots,
            "recall_at_5": round(recall, 4) if recall is not None else None,
            "mrr": round(mrr, 4) if mrr is not None else None,
            "mrr_at_5": round(mrr_at_5, 4) if mrr_at_5 is not None else None,
            "precision_at_k_star": round(precision_sum / positive_cases, 4) if positive_cases else None,
            "noise_at_k_star": round(noise_sum / positive_cases, 4) if positive_cases else None,
            "neg_dcg": round(neg_dcg_sum / positive_cases, 4) if positive_cases else None,
            "neg_dcg_at_5": round(neg_dcg5_sum / positive_cases, 4) if positive_cases else None,
            "hard_negative_cases": hard_negative_cases,
            "hard_negative_rejected": hard_negative_rejected,
            "hard_negative_rejection_rate": round(hard_negative_rejected / hard_negative_cases, 4) if hard_negative_cases else None,
            "cases_any_hit_top5": cases_any_hit,
            "cases_all_expected_hit_top5": cases_all_hit,
            "read_ok_cards": read_ok_cards,
            "read_total_cards": read_total_cards,
            "failed_cases": failed,
            "known_gaps": known_gaps,
            "forbidden_leaks": forbidden_leaks,
            "view_leaks": view_leaks,
            "missing_evidence": missing_evidence,
            "missing_stable_ids": missing_stable_ids,
            "missing_stable": missing_stable_details,
            "required_stable_ids": required_stable,
            "languages": present_languages,
            "required_languages": required_languages,
            "missing_required_languages": missing_required_languages,
            "by_language": {lang: _finish_stats(st) for lang, st in sorted(lang_stats.items())},
            "by_category": {
                cat: {"cases": cat_cases[cat], "passed": cat_passed[cat], "known_gaps": cat_known_gaps[cat]}
                for cat in sorted(cat_cases)
            },
        },
        "local_gate_ok": local_gate_ok,
        "release_ok": release_ok,
        "release_gate": release_gate,
        "cases": results,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Run offline stable retrieval evaluation cases")
    ap.add_argument("--knowledge-root", default=None)
    ap.add_argument("--cases", default=None)
    ap.add_argument("--mode", choices=["release"], default="release")
    ap.add_argument("--out", default=None)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        root, _ = resolve_knowledge_root(args.knowledge_root)
        cases_path = Path(args.cases) if args.cases else STABLE_CASES
        if not cases_path.is_file():
            raise KnowledgeError("eval.cases_missing", f"cases file not found: {cases_path}", exit_code=3)
        cases_data = yaml.safe_load(cases_path.read_text(encoding="utf-8"))
        if not isinstance(cases_data, dict) or not isinstance(cases_data.get("cases"), list):
            raise KnowledgeError("eval.cases_format", "cases file must contain a cases list", exit_code=2)
        cases_data = dict(cases_data, _source_path=cases_path.relative_to(root).as_posix() if cases_path.resolve().is_relative_to(root) else str(cases_path))
        report = run_cases(root, cases_data)
        if args.out:
            out = Path(args.out)
            if not out.is_absolute():
                out = root / out
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
            report = {**report, "out": str(out)}
        report = {**report, "blocked": not report["release_ok"]}
        print(json.dumps(report, ensure_ascii=False, sort_keys=True) if args.json else json.dumps(report["summary"], ensure_ascii=False, sort_keys=True))
        return 0 if report["release_ok"] else 3
    except KnowledgeError as exc:
        if args.json:
            print(json.dumps({"ok": False, "error": exc.as_dict()}, ensure_ascii=False, sort_keys=True))
        else:
            print(f"ERROR {exc.code}: {exc.message}", file=sys.stderr)
        return exc.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
