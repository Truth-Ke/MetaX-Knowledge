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
from metax_knowledge.trace import sanitize_text  # noqa: E402

_FENCED_BLOCK_RE = re.compile(r"```(?:json)?\s*(.*?)```", re.S)
_PAYLOAD_HINT_KEYS = {
    "entries",
    "online_actions",
    "offline_proposals",
    "offline_deprecations",
    "supersede_online",
    "refute_offline",
}


def _prefer_payload_dict(candidates: list[dict]) -> dict | None:
    for candidate in candidates:
        if _PAYLOAD_HINT_KEYS & set(candidate.keys()):
            return candidate
    return candidates[0] if candidates else None


def _scan_json_objects(text: str, *, stop_on_hint: bool = False) -> list[dict]:
    decoder = json.JSONDecoder()
    found: list[dict] = []
    index = 0
    length = len(text)
    while index < length:
        brace = text.find("{", index)
        if brace < 0:
            break
        try:
            obj, end = decoder.raw_decode(text, brace)
        except json.JSONDecodeError:
            index = brace + 1
            continue
        if isinstance(obj, dict):
            found.append(obj)
            if stop_on_hint and (_PAYLOAD_HINT_KEYS & set(obj.keys())):
                break
        index = max(brace + 1, end)
    return found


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
    fenced: list[dict] = []
    for block in _FENCED_BLOCK_RE.findall(raw):
        candidate = block.strip()
        if not candidate:
            continue
        try:
            parsed = json.loads(candidate)
            if isinstance(parsed, dict):
                fenced.append(parsed)
                continue
        except json.JSONDecodeError:
            pass
        fenced.extend(_scan_json_objects(candidate, stop_on_hint=True))
    chosen = _prefer_payload_dict(fenced)
    if chosen is not None:
        return chosen
    chosen = _prefer_payload_dict(_scan_json_objects(raw, stop_on_hint=True))
    if chosen is not None:
        return chosen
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


DISTILL_OUTPUT_SCHEMA: dict = {
    "type": "object",
    "properties": {
        "entries": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "source_event_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "minItems": 1,
                    },
                    "contribution_kind": {"type": "string"},
                    "title": {"type": "string"},
                    "observed_fact": {"type": "string"},
                    "hypothesis": {"type": "string"},
                },
                "required": [
                    "source_event_ids",
                    "contribution_kind",
                    "title",
                    "observed_fact",
                    "hypothesis",
                ],
                "additionalProperties": False,
            },
        },
        "supersede_online": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "entry_id": {"type": "string"},
                    "reason": {"type": "string"},
                    "replaced_by_title": {"type": "string"},
                },
                "required": ["entry_id", "reason"],
            },
        },
        "refute_offline": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "card_id": {"type": "string"},
                    "summary": {"type": "string"},
                    "event_id": {"type": "string"},
                },
                "required": ["card_id", "summary", "event_id"],
            },
        },
    },
    "required": ["entries", "supersede_online", "refute_offline"],
}


def build_cli_agent_command(
    agent: str,
    model: str | None = None,
    *,
    json_schema: dict | None = None,
) -> list[str]:
    """Build pure non-interactive prompt-only CLI arguments (no tool approval flags)."""
    resolved = resolve_cli_model(agent, model)
    if agent == "claude":
        if json_schema is not None:
            cmd = [
                "claude",
                "-p",
                "--output-format",
                "json",
                "--json-schema",
                json.dumps(json_schema, separators=(",", ":")),
            ]
        else:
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
    json_schema: dict | None = None,
) -> dict:
    """Invoke local claude or codex non-interactive CLI via stdin and return parsed JSON."""
    cmd = build_cli_agent_command(agent, model, json_schema=json_schema)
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
    if agent == "claude" and json_schema is not None:
        for line in reversed(proc.stdout.splitlines()):
            line = line.strip()
            if line.startswith("{"):
                try:
                    envelope = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(envelope, dict):
                    if envelope.get("is_error"):
                        raise RuntimeError(f"claude returned error: {envelope.get('result') or envelope}")
                    if isinstance(envelope.get("structured_output"), dict):
                        return envelope["structured_output"]
                    if isinstance(envelope.get("result"), str):
                        return extract_json_payload(envelope["result"])
    return extract_json_payload(proc.stdout)


_DEFAULT_INVOKE_CLI_AGENT = invoke_cli_agent


def _call_cli_agent(
    agent: str,
    kind: str,
    prompt: str,
    *,
    cwd: Path,
    timeout: int,
    model: str | None,
) -> dict:
    kwargs: dict = {"cwd": cwd, "timeout": timeout}
    if model is not None:
        kwargs["model"] = model
    if kind == "distill" and invoke_cli_agent is _DEFAULT_INVOKE_CLI_AGENT:
        kwargs["json_schema"] = DISTILL_OUTPUT_SCHEMA
    return invoke_cli_agent(agent, prompt, **kwargs)


def build_distill_prompt(events: list[dict], existing_online: list[dict]) -> str:
    batch_ids = [str(ev.get("event_id")) for ev in events if isinstance(ev, dict) and ev.get("event_id")]
    return (
        "You are the MetaX-Knowledge Online Distillation Agent.\n"
        "Distill verified optimization/failure/constraint/observation knowledge from the events below.\n"
        f"Valid batch event_ids: {json.dumps(batch_ids, ensure_ascii=False)}\n"
        "Rules:\n"
        "1. Strictly separate deterministic observed_fact narrative from hypothesis (root-cause guess, "
        "applicability boundaries, retry conditions).\n"
        "2. You only supply title, observed_fact narrative and hypothesis; Knowledge derives scope, "
        "candidate identity, verification verdict, metrics and keys deterministically from the events. "
        "Platform/sdk/framework/branch/metrics fields in your output are ignored.\n"
        "3. Every entry MUST cite non-empty source_event_ids drawn exactly from the valid batch event_ids above. "
        "Never omit, invent, or backfill event IDs.\n"
        "4. contribution_kind MUST be allowed by the cited event's subscription contribute list. "
        "An optimization requires verified passing comparison/gate evidence; a boolean passed=true alone "
        "is not evidence.\n"
        "5. Distill BOTH positive optimizations AND failures with retry boundaries. If a new verified "
        "result contradicts an existing Online or Offline entry, include a refutation.\n"
        "6. Return ONLY a single JSON object with schema:\n"
        '{"entries": [{"source_event_ids": [str], "contribution_kind": str, "title": str, '
        '"observed_fact": str, "hypothesis": str}], '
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
    card_ids = [cid for cid in _collect_task_card_ids(tasks) if not cid.startswith("onl-")]
    if not card_ids:
        return {"cards": [], "signals": []}
    try:
        repo = load_repo(root)
    except (KnowledgeError, OSError) as exc:
        return {"cards": [], "signals": [], "error": str(exc)}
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


def _verify_leases(con, items: list[dict]) -> None:
    for item in items:
        eid = item["event_id"]
        token = item.get("lease_token")
        if not isinstance(token, str) or not token.strip():
            raise RuntimeError(f"lease lost for {eid} before commit")
        row = con.execute(
            "SELECT status, lease_token FROM event_queue WHERE event_id = ?", (eid,)
        ).fetchone()
        if row is None or row["status"] != "processing" or row["lease_token"] != token:
            raise RuntimeError(f"lease lost for {eid} before commit")


def _superseded_by_event(con, item: dict) -> str | None:
    eid = item["event_id"]
    row = con.execute(
        "SELECT event_id FROM event_queue WHERE supersedes_event_id = ? LIMIT 1",
        (eid,),
    ).fetchone()
    if row is not None:
        return str(row["event_id"])
    cur_row = con.execute(
        "SELECT id, flow_id, run_id, stage_id, instance_json, artifact_digest FROM event_queue WHERE event_id = ?",
        (eid,),
    ).fetchone()
    if cur_row is None:
        return None
    newer = con.execute(
        """
        SELECT event_id FROM event_queue
        WHERE flow_id = ? AND run_id = ? AND stage_id = ?
          AND instance_json = ? AND id > ? AND COALESCE(artifact_digest, '') <> COALESCE(?, '')
        ORDER BY id DESC LIMIT 1
        """,
        (
            cur_row["flow_id"],
            cur_row["run_id"],
            cur_row["stage_id"],
            cur_row["instance_json"],
            cur_row["id"],
            cur_row["artifact_digest"],
        ),
    ).fetchone()
    return str(newer["event_id"]) if newer is not None else None


def _distill_group(
    cmp_id: str,
    group: list[dict],
    *,
    runner: Callable[[str, str], dict],
    knowledge_home: Path | str | None,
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
    queued_curation_ids: list[str] = []
    group_evidence_refs: list = []
    seen_ev_keys: set[str] = set()
    for item in group:
        for ref in item.get("evidence_refs") or []:
            key = json.dumps(ref, ensure_ascii=False, sort_keys=True)
            if key not in seen_ev_keys:
                seen_ev_keys.add(key)
                group_evidence_refs.append(ref)
    con = connect_online_db(knowledge_home)
    try:
        con.execute("BEGIN IMMEDIATE")
        _verify_leases(con, group)
        superseded_map: dict[str, str] = {}
        for item in group:
            newer_id = _superseded_by_event(con, item)
            if newer_id:
                superseded_map[item["event_id"]] = newer_id
        active_records = []
        for record in records:
            stale_ids = [eid for eid in record.get("source_event_ids") or [] if eid in superseded_map]
            if stale_ids:
                rejections.append(
                    {
                        "title": record.get("title"),
                        "contribution_kind": record.get("contribution_kind"),
                        "source_event_ids": record.get("source_event_ids"),
                        "reason": f"event_superseded:{stale_ids[0]}->{superseded_map[stale_ids[0]]}",
                    }
                )
                continue
            active_records.append(record)
        title_to_eid: dict[str, str] = {}
        upsert_errors: list[Exception] = []
        for record in active_records:
            con.execute("SAVEPOINT distill_record")
            try:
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
                elif saved.get("status") != "active":
                    rejections.append(
                        {
                            "title": record["title"],
                            "contribution_kind": record["contribution_kind"],
                            "source_event_ids": record["source_event_ids"],
                            "reason": f"entry_not_active:{saved.get('status')}",
                        }
                    )
                else:
                    entry_ids.append(saved["entry_id"])
                    title_to_eid[saved["title"]] = saved["entry_id"]
                con.execute("RELEASE SAVEPOINT distill_record")
            except Exception as exc:
                con.execute("ROLLBACK TO SAVEPOINT distill_record")
                con.execute("RELEASE SAVEPOINT distill_record")
                upsert_errors.append(exc)
                rejections.append(
                    {
                        "title": record.get("title"),
                        "contribution_kind": record.get("contribution_kind"),
                        "source_event_ids": record.get("source_event_ids"),
                        "reason": f"upsert_error:{sanitize_text(str(exc))[0]}",
                    }
                )
        if upsert_errors and not entry_ids:
            raise upsert_errors[-1]

        # LLM-requested supersede actions are never applied directly here: enqueue a
        # durable curate task so they pass through the same validated curation pipeline.
        for sup in out.get("supersede_online") or []:
            if not isinstance(sup, dict) or not sup.get("entry_id"):
                continue
            con.execute("SAVEPOINT distill_supersede")
            try:
                enq = enqueue_curation(
                    "supersede_online",
                    summary=sup.get("reason") or "superseded by newer verified observation",
                    target_ids=[str(sup["entry_id"])],
                    payload={
                        "entry_id": str(sup["entry_id"]),
                        "action": "supersede",
                        "rationale": sup.get("reason") or "superseded by newer verified observation",
                        "superseded_by": title_to_eid.get(
                            sup.get("replaced_by_title", ""), sup.get("superseded_by")
                        ),
                        "replaced_by_title": sup.get("replaced_by_title"),
                        "source_event_ids": event_ids,
                    },
                    evidence_refs=group_evidence_refs,
                    run_id=group[0].get("run_id") or "offline-curation",
                    connection=con,
                )
                if enq.get("event_id"):
                    queued_curation_ids.append(enq["event_id"])
                con.execute("RELEASE SAVEPOINT distill_supersede")
            except Exception as exc:
                con.execute("ROLLBACK TO SAVEPOINT distill_supersede")
                con.execute("RELEASE SAVEPOINT distill_supersede")
                rejections.append(
                    {
                        "title": None,
                        "contribution_kind": "supersede_online",
                        "source_event_ids": event_ids,
                        "reason": f"supersede_enqueue_error:{sanitize_text(str(exc))[0]}",
                    }
                )

        for ref in out.get("refute_offline") or []:
            if not isinstance(ref, dict) or not ref.get("card_id"):
                continue
            con.execute("SAVEPOINT distill_refute")
            try:
                enq = enqueue_curation(
                    "refutation",
                    summary=ref.get("summary") or "online observation refuted offline card",
                    target_ids=[ref["card_id"]],
                    payload={"refuting_event_id": ref.get("event_id") or event_ids[0]},
                    evidence_refs=group_evidence_refs,
                    run_id=group[0].get("run_id") or "offline-curation",
                    connection=con,
                )
                if enq.get("event_id"):
                    queued_curation_ids.append(enq["event_id"])
                con.execute("RELEASE SAVEPOINT distill_refute")
            except Exception as exc:
                con.execute("ROLLBACK TO SAVEPOINT distill_refute")
                con.execute("RELEASE SAVEPOINT distill_refute")
                rejections.append(
                    {
                        "title": None,
                        "contribution_kind": "refute_offline",
                        "source_event_ids": event_ids,
                        "reason": f"refute_enqueue_error:{sanitize_text(str(exc))[0]}",
                    }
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
            "queued_curation_ids": queued_curation_ids,
        }
        for item in group:
            eid = item["event_id"]
            item_result = (
                {
                    "comparison_id": cmp_id,
                    "outcome": "superseded",
                    "superseded_by": superseded_map[eid],
                    "published_entry_ids": [],
                    "rejected_candidates": rejections,
                }
                if eid in superseded_map
                else result_payload
            )
            finished = finish_task(
                eid,
                status="done",
                result=item_result,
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
        "entry_ids": entry_ids,
        "rejections": rejections,
        "queued_curation_ids": queued_curation_ids,
    }


def _task_for_card(card_id: str, curate_items: list[dict]) -> dict | None:
    matches: list[dict] = []
    for item in curate_items:
        body = item.get("payload") if isinstance(item.get("payload"), dict) else {}
        ids = _collect_task_card_ids([body])
        if str(card_id) in ids:
            matches.append(item)
    if matches:
        return matches[0]
    if len(curate_items) == 1:
        return curate_items[0]
    return None


def _task_attribution(item: dict | None) -> tuple[list[str], str | None, str | None]:
    if item is None:
        return [], None, None
    body = item.get("payload") if isinstance(item.get("payload"), dict) else {}
    event_id = item.get("event_id")
    signal_type = body.get("signal_type") or item.get("stage_id")
    return ([event_id] if event_id else []), signal_type, event_id


def _error_record(target: str, exc: Exception) -> dict:
    if isinstance(exc, KnowledgeError):
        return {"target": target, "code": exc.code, "error": exc.message}
    return {"target": target, "code": "worker.error", "error": sanitize_text(str(exc))[0]}


_WORKER_ONLINE_ACTIONS = frozenset({"supersede", "reject", "withdraw", "update", "revise"})
_WORKER_UPDATE_ALLOWED_FIELDS = frozenset({"title", "hypothesis", "counterexamples"})


def _collect_authorized_online_ids(task_payloads: list[dict]) -> set[str]:
    ids: set[str] = set()

    def add(val) -> None:
        if isinstance(val, str):
            text = val.strip()
            if text.startswith("onl-"):
                ids.add(text)
        elif isinstance(val, list):
            for item in val:
                add(item)
        elif isinstance(val, dict):
            add(val.get("entry_id"))

    for body in task_payloads:
        if not isinstance(body, dict):
            continue
        add(body.get("target_ids"))
        nested = body.get("payload") if isinstance(body.get("payload"), dict) else {}
        add(nested.get("entry_id"))
        add(nested.get("targets"))
        add(nested.get("cited"))
    return ids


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
    authorized_online_ids = _collect_authorized_online_ids(task_payloads)
    expected_revisions: dict[str, int] = {
        str(e["entry_id"]): int(e.get("revision") or 1)
        for e in active_online
        if e.get("entry_id")
    }
    if authorized_online_ids:
        from metax_knowledge.online import get_entry

        for eid in authorized_online_ids:
            if eid not in expected_revisions:
                rec = get_entry(eid, knowledge_home=knowledge_home)
                if rec is not None:
                    expected_revisions[eid] = int(rec.get("revision") or 1)
    offline_context = _build_offline_context(root, task_payloads)
    prompt = build_curate_prompt(task_payloads, active_online, offline_context)
    out = runner("curate", prompt)
    audit_ids: list[str] = []
    deferred_deprecations: list[dict] = []
    proposals: list[dict] = []
    proposal_ids: list[str] = []
    curation_errors: list[dict] = []
    proposal_errors: list[dict] = []
    con = connect_online_db(knowledge_home)
    outcome = "noop"
    disk_rollbacks: list[tuple[Path, str]] = []
    created_archives: list[Path] = []
    try:
        con.execute("BEGIN IMMEDIATE")
        _verify_leases(con, curate_items)
        for act in out.get("online_actions") or []:
            if not isinstance(act, dict) or not act.get("entry_id") or not act.get("action"):
                continue
            target_eid = str(act["entry_id"]).strip()
            raw_action = str(act["action"]).strip().lower()
            if raw_action not in _WORKER_ONLINE_ACTIONS:
                curation_errors.append(
                    _error_record(
                        target_eid,
                        KnowledgeError(
                            "curation.action_disallowed",
                            f"worker agent may not execute online action {raw_action!r}",
                            exit_code=2,
                        ),
                    )
                )
                continue
            is_update = raw_action in ("update", "revise")
            if authorized_online_ids:
                if target_eid not in authorized_online_ids:
                    curation_errors.append(
                        _error_record(
                            target_eid,
                            KnowledgeError(
                                "curation.target_unauthorized",
                                f"worker agent may not modify unauthorized online entry {target_eid}",
                                exit_code=2,
                            ),
                        )
                    )
                    continue
            elif is_update or target_eid not in expected_revisions:
                curation_errors.append(
                    _error_record(
                        target_eid,
                        KnowledgeError(
                            "curation.target_unauthorized",
                            f"worker agent requires explicit task authorization to {raw_action} {target_eid}",
                            exit_code=2,
                        ),
                    )
                )
                continue
            updates_val = act.get("updates")
            if is_update:
                if not isinstance(updates_val, dict) or not updates_val:
                    curation_errors.append(
                        _error_record(
                            target_eid,
                            KnowledgeError(
                                "curation.worker_update_forbidden",
                                "worker update requires a non-empty updates object",
                                exit_code=2,
                            ),
                        )
                    )
                    continue
                forbidden = sorted(set(updates_val) - _WORKER_UPDATE_ALLOWED_FIELDS)
                if forbidden:
                    curation_errors.append(
                        _error_record(
                            target_eid,
                            KnowledgeError(
                                "curation.worker_update_forbidden",
                                f"worker agent may not directly overwrite verified fields: {', '.join(forbidden)}",
                                exit_code=2,
                            ),
                        )
                    )
                    continue
            con.execute("SAVEPOINT cur_online_action")
            try:
                res = curate_online_entry(
                    target_eid,
                    raw_action,
                    actor=f"agent:{agent}",
                    rationale=act.get("rationale") or "agent curation",
                    trigger_event_ids=cur_ids,
                    superseded_by=act.get("superseded_by"),
                    updates=updates_val,
                    expected_revision=expected_revisions.get(target_eid),
                    append_counterexamples=is_update,
                    knowledge_home=knowledge_home,
                    connection=con,
                )
                expected_revisions[target_eid] = int(res["entry"].get("revision") or 1)
                audit_ids.append(res["audit"]["audit_id"])
                if res["audit"].get("archive_file"):
                    created_archives.append(Path(res["audit"]["archive_file"]))
                con.execute("RELEASE SAVEPOINT cur_online_action")
            except Exception as exc:
                con.execute("ROLLBACK TO SAVEPOINT cur_online_action")
                con.execute("RELEASE SAVEPOINT cur_online_action")
                curation_errors.append(_error_record(target_eid, exc))

        raw_proposals = [
            p for p in (out.get("offline_proposals") or []) if isinstance(p, dict)
        ]
        offline_deprecations = [
            dep for dep in (out.get("offline_deprecations") or []) if isinstance(dep, dict)
        ]
        grounded_cards = {
            card.get("card_id"): card
            for card in (offline_context.get("cards") or [])
            if isinstance(card, dict) and card.get("card_id") and card.get("found") is not False
        }
        if allow_offline_write:
            from metax_knowledge.curation import apply_curation_proposal
            from metax_knowledge.curation_common import card_file

            for dep in offline_deprecations:
                if not dep.get("card_id"):
                    continue
                dep_cid = str(dep["card_id"])
                card_ctx = grounded_cards.get(dep_cid) or {}
                owner_task = _task_for_card(dep_cid, curate_items)
                own_task_ids, own_signal, own_event_id = _task_attribution(owner_task)
                con.execute("SAVEPOINT cur_offline_deprecation")
                card_path_before: Path | None = None
                before_text: str | None = None
                try:
                    cpath = card_file(root, dep_cid)
                    if cpath.is_file():
                        card_path_before = cpath
                        before_text = cpath.read_text(encoding="utf-8")
                    dep_prop = create_curation_proposal(
                        target_card_id=dep_cid,
                        knowledge_root=root,
                        rationale=dep.get("reason") or "deprecated by curation agent",
                        scope=dep.get("scope") or {},
                        evidence=dep.get("evidence") or [],
                        suggested_action="deprecate",
                        replaced_by=dep.get("replaced_by"),
                        source_task_ids=own_task_ids or cur_ids,
                        source_signal_type=own_signal,
                        source_event_id=own_event_id,
                        actor=f"agent:{agent}",
                        card_sha256=card_ctx.get("card_sha256") or dep.get("card_sha256"),
                        knowledge_home=knowledge_home,
                        connection=con,
                    )
                    res = apply_curation_proposal(
                        dep_prop["proposal_id"],
                        knowledge_root=root,
                        actor=f"agent:{agent}",
                        rationale=dep.get("reason") or "deprecated by curation agent",
                        knowledge_home=knowledge_home,
                        connection=con,
                    )
                    if card_path_before is not None and before_text is not None:
                        disk_rollbacks.append((card_path_before, before_text))
                    if res.get("audit") and res["audit"].get("archive_file"):
                        created_archives.append(Path(res["audit"]["archive_file"]))
                    if res.get("audit_id"):
                        audit_ids.append(res["audit_id"])
                    if dep_prop["proposal_id"] not in proposal_ids:
                        proposal_ids.append(dep_prop["proposal_id"])
                        proposals.append(res["proposal"])
                    con.execute("RELEASE SAVEPOINT cur_offline_deprecation")
                except Exception as exc:
                    con.execute("ROLLBACK TO SAVEPOINT cur_offline_deprecation")
                    con.execute("RELEASE SAVEPOINT cur_offline_deprecation")
                    curation_errors.append(_error_record(dep_cid, exc))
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
        task_refs = []
        for item in curate_items:
            for ref in item.get("evidence_refs") or []:
                if isinstance(ref, dict):
                    value = ref.get("rel_path") or ref.get("path") or ref.get("resource") or ref.get("artifact")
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
            if not evidence_value:
                card_refs = [
                    src.get("resource") or src.get("key")
                    for src in (card_ctx.get("sources") or [])
                    if isinstance(src, dict) and (src.get("resource") or src.get("key"))
                ] if card_ctx else []
                evidence_value = list(dict.fromkeys([*card_refs, *task_refs]))
            action = prop.get("suggested_action") or prop.get("action") or "revise"
            owner_task = _task_for_card(str(cid), curate_items)
            own_task_ids, own_signal, own_event_id = _task_attribution(owner_task)
            con.execute("SAVEPOINT cur_proposal")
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
                    source_task_ids=own_task_ids or cur_ids,
                    source_signal_type=own_signal,
                    source_event_id=own_event_id,
                    actor=f"agent:{agent}",
                    card_sha256=card_ctx.get("card_sha256") or prop.get("card_sha256"),
                    card_version=(
                        card_ctx.get("card_version")
                        or prop.get("card_version")
                        or prop.get("version")
                    ),
                    knowledge_home=knowledge_home,
                    connection=con,
                )
                con.execute("RELEASE SAVEPOINT cur_proposal")
            except Exception as exc:
                con.execute("ROLLBACK TO SAVEPOINT cur_proposal")
                con.execute("RELEASE SAVEPOINT cur_proposal")
                proposal_errors.append(_error_record(str(cid), exc))
                continue
            if saved["proposal_id"] not in proposal_ids:
                proposal_ids.append(saved["proposal_id"])
                proposals.append(saved)

        if audit_ids:
            outcome = "curated"
        elif proposals:
            outcome = "proposed_with_errors" if proposal_errors else "proposed"
        elif deferred_deprecations:
            outcome = "deferred"
        elif proposal_errors or curation_errors:
            outcome = "errors"
        else:
            outcome = "noop"
        result_payload = {
            "outcome": outcome,
            "audit_ids": audit_ids,
            "proposal_ids": proposal_ids,
            "proposals": proposals,
            "deferred_offline_deprecations": deferred_deprecations,
            "curation_errors": curation_errors,
            "proposal_errors": proposal_errors,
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
        if disk_rollbacks:
            from metax_knowledge.curation_common import write_text_atomic

            for path_obj, orig_text in reversed(disk_rollbacks):
                try:
                    write_text_atomic(path_obj, orig_text)
                except OSError:
                    pass
        for arc in created_archives:
            try:
                if arc.exists():
                    arc.unlink()
            except OSError:
                pass
        raise
    finally:
        con.close()
    if proposals:
        from metax_knowledge.proposals import _refresh_proposal_archive

        for prop in proposals:
            try:
                _refresh_proposal_archive(prop, knowledge_home)
            except OSError:
                pass
    return {
        "audit_ids": audit_ids,
        "deferred": deferred_deprecations,
        "proposal_ids": proposal_ids,
        "proposals": proposals,
        "outcome": outcome,
        "curation_errors": curation_errors,
        "proposal_errors": proposal_errors,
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
            "curation_errors": [],
            "proposal_errors": [],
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
    curation_errors: list[dict] = []
    proposal_errors: list[dict] = []
    errors: list[dict] = []

    if distill_items:
        groups: dict[str, list[dict]] = {}
        for item in distill_items:
            groups.setdefault(item["comparison_id"], []).append(item)
        for cmp_id, group in groups.items():
            try:
                res = _distill_group(
                    cmp_id,
                    group,
                    runner=agent_runner,
                    knowledge_home=knowledge_home,
                )
                distilled_entries.extend(res["entry_ids"])
                rejections.extend(res["rejections"])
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
            curation_errors.extend(res.get("curation_errors") or [])
            proposal_errors.extend(res.get("proposal_errors") or [])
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
        "curation_errors": curation_errors,
        "proposal_errors": proposal_errors,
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
        lambda kind, prompt: _call_cli_agent(
            agent,
            kind,
            prompt,
            cwd=root,
            timeout=timeout,
            model=model,
        )
    )

    task_kind = None if mode == "all" else mode
    lease_seconds = max(600, int(timeout) * max(1, int(limit)) + 120)
    claimed = claim_batch(
        task_kind=task_kind,
        run_id=run_id,
        limit=limit,
        lease_seconds=lease_seconds,
        max_attempts=max_attempts,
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
        lambda kind, prompt: _call_cli_agent(
            agent,
            kind,
            prompt,
            cwd=root,
            timeout=timeout,
            model=model,
        )
    )
    lease_seconds = max(600, int(timeout) + 120)
    claimed = claim_batch(
        event_id=event_id,
        limit=1,
        lease_seconds=lease_seconds,
        max_attempts=max_attempts,
        knowledge_home=knowledge_home,
    )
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
            try:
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
            except Exception as exc:
                print(f"worker daemon error: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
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
