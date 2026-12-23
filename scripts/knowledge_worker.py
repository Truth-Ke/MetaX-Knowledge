#!/usr/bin/env python3
"""Async Agent worker consuming event_queue for Online distillation and auditable Curation."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))
from metax_knowledge.curation import (  # noqa: E402
    create_curation_proposal,
    curate_online_entry,
    deprecate_offline_card,
)
from metax_knowledge.events import (  # noqa: E402
    claim_batch,
    enqueue_curation,
    finish_task,
    task_state,
)
from metax_knowledge.evidence import validate_candidate  # noqa: E402
from metax_knowledge.loader import KnowledgeError, load_repo, resolve_knowledge_root  # noqa: E402
from metax_knowledge.online import (  # noqa: E402
    connect_online_db,
    list_entries,
    upsert_entry,
)

_JSON_BLOCK_RE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.S)


def extract_json_payload(text: str) -> dict:
    """Parse a JSON object from raw or markdown-fenced Agent CLI output."""
    raw = (text or "").strip()
    if not raw:
        raise ValueError("empty agent response")
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass
    m = _JSON_BLOCK_RE.search(raw)
    if m:
        return json.loads(m.group(1))
    start = raw.find("{")
    end = raw.rfind("}")
    if start != -1 and end > start:
        return json.loads(raw[start : end + 1])
    raise ValueError("no valid JSON object found in agent output")


_MODEL_ENV = {
    "claude": "METAX_WORKER_CLAUDE_MODEL",
    "codex": "METAX_WORKER_CODEX_MODEL",
}


def resolve_cli_model(agent: str, model: str | None = None) -> str | None:
    """Resolve explicit --model first, then agent-specific env; never hardcode a model."""
    explicit = str(model).strip() if model is not None else ""
    if explicit:
        return explicit
    env_key = _MODEL_ENV.get(agent)
    if env_key:
        env_value = (os.environ.get(env_key) or "").strip()
        if env_value:
            return env_value
    return None


def build_cli_agent_command(agent: str, model: str | None = None) -> list[str]:
    """Build pure non-interactive prompt-only CLI arguments (no tool approval flags)."""
    resolved = resolve_cli_model(agent, model)
    if agent == "claude":
        cmd = ["claude", "-p", "--output-format", "text"]
        if resolved:
            cmd.extend(["--model", resolved])
        return cmd
    if agent == "codex":
        cmd = ["codex", "exec"]
        if resolved:
            cmd.extend(["--model", resolved])
        cmd.append("-")
        return cmd
    raise ValueError(f"unsupported agent backend: {agent}")


def invoke_cli_agent(
    agent: str,
    prompt: str,
    *,
    cwd: Path,
    timeout: int = 300,
    model: str | None = None,
) -> dict:
    """Invoke local claude or codex non-interactive CLI via stdin and return parsed JSON."""
    cmd = build_cli_agent_command(agent, model)
    proc = subprocess.run(
        cmd,
        cwd=str(cwd),
        input=prompt,
        text=True,
        capture_output=True,
        timeout=timeout,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"{agent} exited {proc.returncode}: {(proc.stderr or proc.stdout).strip()[:400]}")
    return extract_json_payload(proc.stdout)


def build_distill_prompt(events: list[dict], existing_online: list[dict]) -> str:
    return (
        "You are the MetaX-Knowledge Online Distillation Agent.\n"
        "Distill verified optimization/failure/constraint/observation knowledge from the events below.\n"
        "Rules:\n"
        "1. Strictly separate deterministic observed_fact narrative from hypothesis (root-cause guess, "
        "applicability boundaries, retry conditions).\n"
        "2. You only supply title, observed_fact narrative and hypothesis; Knowledge derives scope, "
        "candidate identity, verification verdict, metrics and keys deterministically from the events. "
        "Platform/sdk/framework/branch/metrics fields in your output are ignored.\n"
        "3. Every entry MUST cite non-empty source_event_ids drawn exactly from the supplied batch. "
        "Never invent or backfill event IDs.\n"
        "4. contribution_kind MUST be allowed by the cited event's subscription contribute list. "
        "An optimization requires verified passing comparison/gate evidence; a boolean passed=true alone "
        "is not evidence.\n"
        "5. Distill BOTH positive optimizations AND failures with retry boundaries. If a new verified "
        "result contradicts an existing Online or Offline entry, include a refutation.\n"
        "6. Return ONLY a single JSON object with schema:\n"
        '{"entries": [{"contribution_kind": str, "title": str, "observed_fact": str, '
        '"hypothesis": str, "source_event_ids": [str]}], '
        '"supersede_online": [{"entry_id": str, "reason": str, "replaced_by_title": str}], '
        '"refute_offline": [{"card_id": str, "summary": str, "event_id": str}]}\n\n'
        f"Existing active Online entries for context:\n{json.dumps(existing_online[:10], ensure_ascii=False)}\n\n"
        f"New contribution events:\n{json.dumps(events, ensure_ascii=False)}\n"
    )


def _collect_task_card_ids(tasks: list[dict]) -> list[str]:
    ids: list[str] = []

    def add(value) -> None:
        if value is None:
            return
        if isinstance(value, (list, tuple, set)):
            for item in value:
                add(item)
            return
        if isinstance(value, dict):
            for key in ("card_id", "id", "target_card_id"):
                if value.get(key):
                    add(value[key])
            return
        text = str(value).strip()
        if text and text not in ids:
            ids.append(text)

    for task in tasks:
        if not isinstance(task, dict):
            continue
        add(task.get("target_ids"))
        add(task.get("target_id"))
        nested = task.get("payload") if isinstance(task.get("payload"), dict) else {}
        for key in (
            "target_ids",
            "target_card_id",
            "target_card_ids",
            "card_id",
            "card_ids",
            "related_card_ids",
        ):
            add(nested.get(key))
        add(nested.get("direct_hits"))
        add(nested.get("direct_hit_card_ids"))
        add(nested.get("potential_impacts"))
        add(nested.get("potential_impact_ids"))
        if isinstance(nested.get("materials"), dict):
            add(nested["materials"].get("card_id"))
        add(nested.get("related_cards"))
        add(nested.get("targets"))
        add(nested.get("cited"))
    return ids


def _build_offline_context(root: Path, tasks: list[dict]) -> dict:
    """Read real cards, claims, pinned evidence and diffs before invoking the curation agent."""
    try:
        repo = load_repo(root)
    except (KnowledgeError, OSError) as exc:
        return {"cards": [], "signals": [], "error": str(exc)}
    card_ids = _collect_task_card_ids(tasks)
    cards: list[dict] = []
    for cid in card_ids[:30]:
        card = repo.cards_by_id.get(cid)
        if card is None:
            cards.append({"card_id": cid, "found": False, "note": "target card not present in knowledge_root"})
            continue
        fm = card["fm"]
        sources_expanded: list[dict] = []
        for src in fm.get("sources") or []:
            if not isinstance(src, dict):
                continue
            item = dict(src)
            snap_id = src.get("snapshot")
            if snap_id and snap_id in repo.snapshots:
                item["snapshot_data"] = repo.snapshots[snap_id].get("data")
            obs_id = src.get("observation")
            if obs_id and obs_id in repo.observations:
                item["observation_data"] = repo.observations[obs_id].get("data")
            resource = str(src.get("resource") or "")
            if resource and not re.match(r"^[a-z][a-z0-9+.-]*://", resource, re.I):
                local = (root / resource).resolve()
                try:
                    inside = local.is_relative_to(root.resolve())
                except ValueError:
                    inside = False
                if inside and local.is_file():
                    raw_bytes = local.read_bytes()
                    item["local_exists"] = True
                    item["local_sha256"] = hashlib.sha256(raw_bytes).hexdigest()
                    try:
                        text = raw_bytes.decode("utf-8")
                        item["local_content"] = text[:12000]
                    except UnicodeDecodeError:
                        item["local_content"] = None
                else:
                    item["local_exists"] = False
            sources_expanded.append(item)
        cards.append(
            {
                "card_id": card["id"],
                "rel_path": card["rel_path"],
                "title": fm.get("title"),
                "description": fm.get("description"),
                "status": fm.get("status"),
                "workflow_stage": card.get("workflow_stage"),
                "card_sha256": card["sha256"],
                "card_version": card["sha256"][:12],
                "frontmatter": fm,
                "body": card["body"],
                "claims": list(fm.get("claims") or []),
                "sources": sources_expanded,
                "gaps": list(fm.get("gaps") or []),
                "aliases": list(fm.get("aliases") or []),
            }
        )
    signals: list[dict] = []
    for task in tasks:
        if not isinstance(task, dict):
            continue
        nested = task.get("payload") if isinstance(task.get("payload"), dict) else {}
        signal = {
            "signal_type": task.get("signal_type"),
            "summary": task.get("summary"),
            "target_ids": task.get("target_ids"),
            "payload": nested,
        }
        signals.append(signal)
    return {"cards": cards, "signals": signals}


def build_curate_prompt(
    tasks: list[dict],
    active_online: list[dict],
    offline_context: dict | None = None,
) -> str:
    context_block = ""
    if offline_context is not None:
        context_block = (
            "Grounded Offline card context (read from knowledge_root before curation: "
            "full card body, claims, pinned snapshot/observation/local evidence, and old/new diffs):\n"
            f"{json.dumps(offline_context, ensure_ascii=False, indent=2)}\n\n"
        )
    return (
        "You are the MetaX-Knowledge Curation Agent responsible for handling stale or erroneous knowledge.\n"
        "Every change you propose will be snapshotted and archived before applying.\n"
        "A single unconfirmed report is only a suspicion; confirmed errors and same-scope contradictions\n"
        "must cite the target card/claim or entry revision and preserve old-version validity when scopes differ.\n"
        "When direct Offline writes are disabled, return structured offline_proposals so maintainers can review them.\n"
        "Return ONLY a single JSON object with schema:\n"
        '{"online_actions": [{"entry_id": str, "action": "supersede|reject|withdraw|approve|update", '
        '"rationale": str, "superseded_by": str|null, '
        '"updates": {"title": str, "observed_fact": str, "hypothesis": str}|null}], '
        '"offline_proposals": [{"card_id": str, "card_sha256": str|null, "rationale": str, '
        '"scope": {}, "evidence": [str], "suggested_action": "revise|narrow_scope|add_version|deprecate", '
        '"replaced_by": str|null, "suggested_patch": str|null}], '
        '"offline_deprecations": [{"card_id": str, "reason": str, "replaced_by": str|null}]}\n\n'
        f"Active Online entries:\n{json.dumps(active_online[:20], ensure_ascii=False)}\n\n"
        f"{context_block}"
        f"Curation tasks:\n{json.dumps(tasks, ensure_ascii=False)}\n"
    )


def _distill_group(
    cmp_id: str,
    group: list[dict],
    *,
    runner: Callable[[str, str], dict],
    knowledge_home: Path | str | None,
    agent: str,
) -> dict:
    event_ids = [g["event_id"] for g in group]
    existing = list_entries(
        knowledge_key=group[0]["knowledge_key"],
        limit=10,
        knowledge_home=knowledge_home,
    )
    prompt = build_distill_prompt([g["payload"] for g in group], existing)
    out = runner("distill", prompt)
    payloads = {g["event_id"]: g["payload"] for g in group}
    records: list[dict] = []
    rejections: list[dict] = []
    for entry in out.get("entries") or []:
        record, reason = validate_candidate(entry, payloads)
        if reason is not None:
            rejections.append(
                {
                    "title": entry.get("title") if isinstance(entry, dict) else None,
                    "contribution_kind": (
                        entry.get("contribution_kind") if isinstance(entry, dict) else None
                    ),
                    "source_event_ids": (
                        entry.get("source_event_ids") if isinstance(entry, dict) else None
                    ),
                    "reason": reason,
                }
            )
            continue
        records.append(record)

    entry_ids: list[str] = []
    audit_ids: list[str] = []
    con = connect_online_db(knowledge_home)
    try:
        con.execute("BEGIN IMMEDIATE")
        title_to_eid: dict[str, str] = {}
        for record in records:
            saved = upsert_entry(
                knowledge_key=record["knowledge_key"],
                comparison_id=record["comparison_id"] or cmp_id,
                domain=record["domain"],
                technology=record["technology"],
                contribution_kind=record["contribution_kind"],
                title=record["title"],
                observed_fact=record["observed_fact"],
                hypothesis=record["hypothesis"],
                platform=record["platform"],
                sdk=record["sdk"],
                framework=record["framework"],
                branch=record["branch"],
                strategy=record["strategy"],
                metrics=record["metrics"],
                conditions=record["conditions"],
                counterexamples=record["counterexamples"],
                evidence_refs=record["evidence_refs"],
                source_event_ids=record["source_event_ids"],
                knowledge_home=knowledge_home,
                connection=con,
            )
            if saved.get("resurrect_blocked") or saved.get("status") in ("rejected", "withdrawn"):
                rejections.append(
                    {
                        "title": record["title"],
                        "contribution_kind": record["contribution_kind"],
                        "source_event_ids": record["source_event_ids"],
                        "reason": "resurrect_blocked: rejected/withdrawn entry cannot be revived by old source_event_ids",
                    }
                )
                continue
            if saved.get("status") != "active":
                rejections.append(
                    {
                        "title": record["title"],
                        "contribution_kind": record["contribution_kind"],
                        "source_event_ids": record["source_event_ids"],
                        "reason": f"entry_not_active:{saved.get('status')}",
                    }
                )
                continue
            entry_ids.append(saved["entry_id"])
            title_to_eid[saved["title"]] = saved["entry_id"]

        for sup in out.get("supersede_online") or []:
            if not isinstance(sup, dict) or not sup.get("entry_id"):
                continue
            res = curate_online_entry(
                sup["entry_id"],
                "supersede",
                actor=f"agent:{agent}",
                rationale=sup.get("reason") or "superseded by newer verified observation",
                trigger_event_ids=event_ids,
                superseded_by=title_to_eid.get(sup.get("replaced_by_title", ""), sup.get("superseded_by")),
                knowledge_home=knowledge_home,
                connection=con,
            )
            audit_ids.append(res["audit"]["audit_id"])

        for ref in out.get("refute_offline") or []:
            if not isinstance(ref, dict) or not ref.get("card_id"):
                continue
            enqueue_curation(
                "refutation",
                summary=ref.get("summary") or "online observation refuted offline card",
                target_ids=[ref["card_id"]],
                payload={"refuting_event_id": ref.get("event_id") or event_ids[0]},
                connection=con,
            )

        if entry_ids:
            outcome = "published"
        elif rejections:
            outcome = "rejected"
        else:
            outcome = "skipped"
        result_payload = {
            "comparison_id": cmp_id,
            "outcome": outcome,
            "published_entry_ids": entry_ids,
            "rejected_candidates": rejections,
            "superseded_audit_ids": audit_ids,
        }
        for item in group:
            eid = item["event_id"]
            finished = finish_task(
                eid,
                status="done",
                result=result_payload,
                lease_token=item.get("lease_token"),
                connection=con,
            )
            if not finished:
                raise RuntimeError(f"lease lost for {eid} before commit")
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()
    return {"entry_ids": entry_ids, "audit_ids": audit_ids, "rejections": rejections}


def _curate_batch(
    curate_items: list[dict],
    *,
    root: Path,
    runner: Callable[[str, str], dict],
    knowledge_home: Path | str | None,
    agent: str,
    allow_offline_write: bool,
) -> dict:
    cur_ids = [c["event_id"] for c in curate_items]
    active_online = list_entries(status="active", limit=30, knowledge_home=knowledge_home)
    task_payloads = [c["payload"] for c in curate_items]
    offline_context = _build_offline_context(root, task_payloads)
    prompt = build_curate_prompt(task_payloads, active_online, offline_context)
    out = runner("curate", prompt)
    audit_ids: list[str] = []
    deferred_deprecations: list[dict] = []
    proposals: list[dict] = []
    proposal_ids: list[str] = []
    first_task = task_payloads[0] if task_payloads and isinstance(task_payloads[0], dict) else {}
    source_signal_type = first_task.get("signal_type") or curate_items[0].get("stage_id")
    con = connect_online_db(knowledge_home)
    try:
        con.execute("BEGIN IMMEDIATE")
        for act in out.get("online_actions") or []:
            if not isinstance(act, dict) or not act.get("entry_id") or not act.get("action"):
                continue
            res = curate_online_entry(
                act["entry_id"],
                act["action"],
                actor=f"agent:{agent}",
                rationale=act.get("rationale") or "agent curation",
                trigger_event_ids=cur_ids,
                superseded_by=act.get("superseded_by"),
                updates=act.get("updates"),
                knowledge_home=knowledge_home,
                connection=con,
            )
            audit_ids.append(res["audit"]["audit_id"])

        raw_proposals = [
            p for p in (out.get("offline_proposals") or []) if isinstance(p, dict)
        ]
        offline_deprecations = [
            dep for dep in (out.get("offline_deprecations") or []) if isinstance(dep, dict)
        ]
        if allow_offline_write:
            for dep in offline_deprecations:
                if not dep.get("card_id"):
                    continue
                res = deprecate_offline_card(
                    root,
                    dep["card_id"],
                    reason=dep.get("reason") or "deprecated by curation agent",
                    replaced_by=dep.get("replaced_by"),
                    actor=f"agent:{agent}",
                    trigger_event_ids=cur_ids,
                    knowledge_home=knowledge_home,
                    connection=con,
                )
                audit_ids.append(res["audit"]["audit_id"])
        else:
            deferred_deprecations = offline_deprecations
            for dep in offline_deprecations:
                if not dep.get("card_id"):
                    continue
                raw_proposals.append(
                    {
                        "card_id": dep.get("card_id"),
                        "rationale": dep.get("reason") or "deprecated by curation agent",
                        "scope": dep.get("scope") or {},
                        "evidence": dep.get("evidence") or [],
                        "suggested_action": "deprecate",
                        "replaced_by": dep.get("replaced_by"),
                        "suggested_patch": dep.get("suggested_patch"),
                    }
                )

        grounded_cards = {
            card.get("card_id"): card
            for card in (offline_context.get("cards") or [])
            if isinstance(card, dict) and card.get("card_id") and card.get("found") is not False
        }
        task_refs = []
        for item in curate_items:
            for ref in item.get("evidence_refs") or []:
                if isinstance(ref, dict):
                    value = ref.get("path") or ref.get("resource") or ref.get("artifact")
                    if value:
                        task_refs.append(str(value))
                elif ref:
                    task_refs.append(str(ref))
        for prop in raw_proposals:
            cid = prop.get("card_id") or prop.get("target_card_id") or prop.get("id") or prop.get("card")
            if not cid:
                continue
            card_ctx = grounded_cards.get(str(cid)) or {}
            scope_value = prop.get("scope") or prop.get("affected_scope")
            if not scope_value and card_ctx:
                for claim in card_ctx.get("claims") or []:
                    if isinstance(claim, dict) and isinstance(claim.get("scope"), dict) and claim["scope"]:
                        scope_value = claim["scope"]
                        break
            evidence_value = prop.get("evidence") or prop.get("evidence_refs")
            if not evidence_value and card_ctx:
                evidence_value = [
                    src.get("resource") or src.get("key")
                    for src in (card_ctx.get("sources") or [])
                    if isinstance(src, dict) and (src.get("resource") or src.get("key"))
                ]
            if not evidence_value:
                evidence_value = task_refs
            action = prop.get("suggested_action") or prop.get("action") or "revise"
            try:
                saved = create_curation_proposal(
                    target_card_id=str(cid),
                    knowledge_root=root,
                    rationale=prop.get("rationale") or prop.get("reason") or "agent offline curation proposal",
                    scope=scope_value or {},
                    evidence=evidence_value or [],
                    suggested_action=action,
                    replaced_by=prop.get("replaced_by"),
                    suggested_patch=prop.get("suggested_patch") or prop.get("patch"),
                    source_task_ids=cur_ids,
                    source_signal_type=source_signal_type,
                    source_event_id=cur_ids[0] if cur_ids else None,
                    actor=f"agent:{agent}",
                    card_sha256=prop.get("card_sha256") or card_ctx.get("card_sha256"),
                    card_version=(
                        prop.get("card_version")
                        or prop.get("version")
                        or card_ctx.get("card_version")
                    ),
                    knowledge_home=knowledge_home,
                    connection=con,
                )
            except KnowledgeError:
                continue
            if saved["proposal_id"] not in proposal_ids:
                proposal_ids.append(saved["proposal_id"])
                proposals.append(saved)

        if audit_ids:
            outcome = "curated"
        elif proposals:
            outcome = "proposed"
        elif deferred_deprecations:
            outcome = "deferred"
        else:
            outcome = "noop"
        result_payload = {
            "outcome": outcome,
            "audit_ids": audit_ids,
            "proposal_ids": proposal_ids,
            "proposals": proposals,
            "deferred_offline_deprecations": deferred_deprecations,
        }
        for item in curate_items:
            eid = item["event_id"]
            finished = finish_task(
                eid,
                status="done",
                result=result_payload,
                lease_token=item.get("lease_token"),
                connection=con,
            )
            if not finished:
                raise RuntimeError(f"lease lost for {eid} before commit")
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()
    return {
        "audit_ids": audit_ids,
        "deferred": deferred_deprecations,
        "proposal_ids": proposal_ids,
        "proposals": proposals,
        "outcome": outcome,
    }


def _attempt_limit(item: dict, max_attempts: int | None) -> int:
    if max_attempts is not None:
        return max(1, int(max_attempts))
    return max(1, int(item.get("max_attempts") or 3))


def _record_failure(
    items: list[dict],
    exc: Exception,
    *,
    knowledge_home: Path | str | None,
    max_attempts: int | None,
) -> list[dict]:
    failures: list[dict] = []
    message = str(exc)
    for item in items:
        eid = item["event_id"]
        attempts = int(item.get("attempts") or 1)
        limit = _attempt_limit(item, max_attempts)
        status = "queued" if attempts < limit else "failed"
        payload = {
            "outcome": "retry" if status == "queued" else "failed",
            "attempts": attempts,
            "max_attempts": limit,
            "error": message,
        }
        finished = finish_task(
            eid,
            status=status,
            error=message,
            result=payload,
            lease_token=item.get("lease_token"),
            knowledge_home=knowledge_home,
        )
        failures.append(
            {
                "event_id": eid,
                "status": status if finished else "lease_lost",
                "attempts": attempts,
                "max_attempts": limit,
                "error": message,
            }
        )
    return failures


def _process_claimed(
    claimed: list[dict],
    *,
    root: Path,
    knowledge_home: Path | str | None,
    agent: str,
    allow_offline_write: bool,
    agent_runner: Callable[[str, str], dict],
    max_attempts: int | None = None,
) -> dict:
    if not claimed:
        return {
            "claimed": 0,
            "distilled": 0,
            "distilled_entry_ids": [],
            "rejected": 0,
            "rejections": [],
            "curated": 0,
            "audit_ids": [],
            "proposed": 0,
            "proposal_ids": [],
            "proposals": [],
            "deferred_deprecations": [],
            "errors": [],
        }
    distill_items = [c for c in claimed if c["task_kind"] == "distill"]
    curate_items = [c for c in claimed if c["task_kind"] == "curate"]
    distilled_entries: list[str] = []
    rejections: list[dict] = []
    curation_audits: list[str] = []
    proposal_ids: list[str] = []
    proposals: list[dict] = []
    deferred_deprecations: list[dict] = []
    errors: list[dict] = []

    if distill_items:
        groups: dict[str, list[dict]] = {}
        for item in distill_items:
            groups.setdefault(item["comparison_id"], []).append(item)
        for cmp_id, group in groups.items():
            event_ids = [g["event_id"] for g in group]
            try:
                res = _distill_group(
                    cmp_id,
                    group,
                    runner=agent_runner,
                    knowledge_home=knowledge_home,
                    agent=agent,
                )
                distilled_entries.extend(res["entry_ids"])
                rejections.extend(res["rejections"])
                curation_audits.extend(res["audit_ids"])
            except Exception as exc:
                failures = _record_failure(
                    group,
                    exc,
                    knowledge_home=knowledge_home,
                    max_attempts=max_attempts,
                )
                errors.append(
                    {"comparison_id": cmp_id, "error": str(exc), "events": failures}
                )

    if curate_items:
        cur_ids = [c["event_id"] for c in curate_items]
        try:
            res = _curate_batch(
                curate_items,
                root=root,
                runner=agent_runner,
                knowledge_home=knowledge_home,
                agent=agent,
                allow_offline_write=allow_offline_write,
            )
            curation_audits.extend(res["audit_ids"])
            proposal_ids.extend(res.get("proposal_ids") or [])
            proposals.extend(res.get("proposals") or [])
            deferred_deprecations.extend(res.get("deferred") or [])
        except Exception as exc:
            failures = _record_failure(
                curate_items,
                exc,
                knowledge_home=knowledge_home,
                max_attempts=max_attempts,
            )
            errors.append(
                {"curation_batch": cur_ids, "error": str(exc), "events": failures}
            )

    requeued = sum(
        1
        for error in errors
        for item in error.get("events", [])
        if item.get("status") == "queued"
    )
    return {
        "claimed": len(claimed),
        "distilled": len(distilled_entries),
        "distilled_entry_ids": distilled_entries,
        "rejected": len(rejections),
        "rejections": rejections,
        "curated": len(dict.fromkeys([*curation_audits, *proposal_ids])),
        "audit_ids": curation_audits,
        "proposed": len(proposal_ids),
        "proposal_ids": proposal_ids,
        "proposals": proposals,
        "deferred_deprecations": deferred_deprecations,
        "requeued": requeued,
        "errors": errors,
    }


def process_once(
    *,
    knowledge_root: Path | str | None = None,
    knowledge_home: Path | str | None = None,
    mode: str = "all",
    agent: str = "claude",
    run_id: str | None = None,
    limit: int = 10,
    timeout: int = 300,
    model: str | None = None,
    allow_offline_write: bool = False,
    agent_runner: Callable[[str, str], dict] | None = None,
    max_attempts: int | None = None,
) -> dict:
    """Claim pending tasks from SQLite queue, invoke Agent, and apply distilled/curated outputs."""
    root, _ = resolve_knowledge_root(str(knowledge_root) if knowledge_root else None)
    runner = agent_runner or (
        lambda kind, prompt: invoke_cli_agent(
            agent, prompt, cwd=root, timeout=timeout, model=model
        )
    )

    task_kind = None if mode == "all" else mode
    claimed = claim_batch(
        task_kind=task_kind,
        run_id=run_id,
        limit=limit,
        knowledge_home=knowledge_home,
    )
    return _process_claimed(
        claimed,
        root=root,
        knowledge_home=knowledge_home,
        agent=agent,
        allow_offline_write=allow_offline_write,
        agent_runner=runner,
        max_attempts=max_attempts,
    )


def process_event(
    event_id: str,
    *,
    knowledge_root: Path | str | None = None,
    knowledge_home: Path | str | None = None,
    agent: str = "claude",
    timeout: int = 300,
    model: str | None = None,
    allow_offline_write: bool = False,
    agent_runner: Callable[[str, str], dict] | None = None,
    max_attempts: int | None = None,
) -> dict:
    """Consume only one explicit event_id without draining unrelated queued tasks."""
    root, _ = resolve_knowledge_root(str(knowledge_root) if knowledge_root else None)
    runner = agent_runner or (
        lambda kind, prompt: invoke_cli_agent(
            agent, prompt, cwd=root, timeout=timeout, model=model
        )
    )
    claimed = claim_batch(event_id=event_id, limit=1, knowledge_home=knowledge_home)
    if claimed:
        res = _process_claimed(
            claimed,
            root=root,
            knowledge_home=knowledge_home,
            agent=agent,
            allow_offline_write=allow_offline_write,
            agent_runner=runner,
            max_attempts=max_attempts,
        )
        res["event_id"] = event_id
        if res["errors"]:
            state = task_state(event_id, knowledge_home=knowledge_home) or {}
            res["status"] = "queued" if state.get("status") == "queued" else "failed"
        else:
            res["status"] = "done"
        return res
    state = task_state(event_id, knowledge_home=knowledge_home)
    if state is None:
        return {
            "event_id": event_id,
            "claimed": 0,
            "status": "not_found",
            "distilled": 0,
            "errors": [],
        }
    return {
        "event_id": event_id,
        "claimed": 0,
        "status": state.get("status"),
        "result": state.get("result"),
        "distilled": 0,
        "errors": [],
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="MetaX-Knowledge Async Agent Worker")
    p.add_argument("--knowledge-root", default=None)
    p.add_argument("--knowledge-home", default=None)
    p.add_argument("--mode", choices=("all", "distill", "curate"), default="all")
    p.add_argument("--agent", choices=("claude", "codex"), default="claude")
    p.add_argument(
        "--model",
        default=None,
        help="Optional CLI model override (or METAX_WORKER_CLAUDE_MODEL / METAX_WORKER_CODEX_MODEL)",
    )
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--timeout", type=int, default=300)
    p.add_argument("--max-attempts", type=int, default=None)
    p.add_argument("--drain-run", default=None, help="Drain queued events for a specific run_id")
    p.add_argument("--event-id", default=None, help="Consume only one explicit event_id")
    p.add_argument("--allow-offline-write", action="store_true", help="Allow Agent to deprecate offline cards (archived first)")
    p.add_argument("--daemon", action="store_true", help="Poll queue continuously")
    p.add_argument("--poll-interval", type=int, default=15)
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if args.event_id:
        res = process_event(
            args.event_id,
            knowledge_root=args.knowledge_root,
            knowledge_home=args.knowledge_home,
            agent=args.agent,
            timeout=args.timeout,
            model=args.model,
            allow_offline_write=args.allow_offline_write,
            max_attempts=args.max_attempts,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if not res["errors"] else 1
    if args.daemon:
        while True:
            res = process_once(
                knowledge_root=args.knowledge_root,
                knowledge_home=args.knowledge_home,
                mode=args.mode,
                agent=args.agent,
                run_id=args.drain_run,
                limit=args.limit,
                timeout=args.timeout,
                model=args.model,
                allow_offline_write=args.allow_offline_write,
                max_attempts=args.max_attempts,
            )
            if res["claimed"] > 0:
                print(json.dumps(res, ensure_ascii=False), flush=True)
            time.sleep(max(1, args.poll_interval))
    res = process_once(
        knowledge_root=args.knowledge_root,
        knowledge_home=args.knowledge_home,
        mode=args.mode,
        agent=args.agent,
        run_id=args.drain_run,
        limit=args.limit,
        timeout=args.timeout,
        model=args.model,
        allow_offline_write=args.allow_offline_write,
        max_attempts=args.max_attempts,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if not res["errors"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
