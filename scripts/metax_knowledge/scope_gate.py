"""Domain Scope Gate for MetaX-Knowledge Offline Knowledge cards.

Enforces the strict repository boundary: MetaX-Knowledge ONLY accepts
technical knowledge about:
  1. Chip hardware, architecture, MACA runtime APIs, drivers, and profiling/diag toolchains
  2. GPU operators / kernels (pipelines, languages like MACA-C/mcTriton/TileLang/mctlass/mcoplib,
     fusion, numerical/precision contracts, micro-optimizations, CUDA->MACA migration)
  3. Inference & model serving frameworks (vLLM, SGLang, LMDeploy, LMCache, KV cache,
     quantization, MoE, MTP, graph capture, PD/cross-chip transfer, model deployment & tuning)

Out-of-scope content (agent/tuner orchestrators such as Hyperloom/GEAK/OneEvolve/AKH
round ledgers, generic LLM report/CI harnesses, unrelated AI4S physics, pure CPU generic
algorithms, generic Python packaging, or standalone non-MetaX vendor dossiers) is rejected
at ingest, promotion, verification, and full-repo lint time.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from .loader import REPO_ROOT, load_governance, load_repo
from .vendors import (
    dynamic_vendor_anchor_regex,
    load_vendor_plugins,
    load_vendor_registry,
    registered_vendors,
)

SCOPE_GATE_SCHEMA_VERSION = "metax-knowledge.scope_gate.v1"

BASE_ALLOWED_DOMAINS = frozenset({"runtime", "kernel", "inference"})
ALLOWED_DOMAINS = BASE_ALLOWED_DOMAINS | {"metax"}
_DEFAULT_SCOPE_GOV: dict[str, Any] | None = None


def _scope_gov(gov: dict[str, Any] | None = None) -> dict[str, Any]:
    global _DEFAULT_SCOPE_GOV
    if gov is not None:
        return gov
    if _DEFAULT_SCOPE_GOV is None:
        try:
            _DEFAULT_SCOPE_GOV = load_governance(REPO_ROOT)
        except Exception:
            _DEFAULT_SCOPE_GOV = {"values": {}}
    return _DEFAULT_SCOPE_GOV


def allowed_domains(gov: dict[str, Any] | None = None) -> frozenset[str]:
    domains = set(BASE_ALLOWED_DOMAINS)
    for plugin in load_vendor_plugins(_scope_gov(gov)).values():
        domains.update(plugin.exclusive_domains)
    return frozenset(domains)

# At least one concrete technical anchor from chip/hardware/runtime, operator/kernel,
# or inference-framework serving must appear in the card's title/description/aliases/body.
IN_SCOPE_ANCHOR_RE = re.compile(
    r"(?:"
    r"\b(?:c500|c550|c600(?:-[a-z0-9]+)?|mxc500|maca|metax|mxcc|mx-smi|mctracer|mcprofiler|cycletrace|mcsim|mccl|mxvs|xcore\d+|wave64|peu|vpg|hbm|bsm|wsm|gvm|mma|wmma)\b"
    r"|\bmc[A-Z][A-Za-z0-9_]+\b"
    r"|\b(?:mctlass|mctriton|tilelang|mcoplib|mcflashinfer|mcflashmla|tileops|triton|cuda|kernel|gemm|sgemm|hgemm|bmm|rmsnorm|layernorm|rope|softmax|gelu|silu|swiglu|attention|flashattn|flashmla|pagedattention|mla|moe|mtp|fp8|fp4|bf16|fp16|int8|int4|w8a8|w4a8|awq|gptq|smoothquant|allreduce|allgather|all-to-all|nccl|deepep|roofline|occupancy|double[- ]?buffering|shared memory|register|warp|gpu|tensor|sram)\b"
    r"|\b(?:vllm|sglang|lmdeploy|lmcache|mooncake|kv[- ]?cache|prefill|decode|chunked prefill|prefix cache|radix|cuda graph|cudagraph|speculative|disagg|serving|ttft|tpot|throughput|msprobe|onnx|pytorch|torch\.compile|custom_op|transformer|llm|scheduler)\b"
    r"|芯片|硬件|微架构|算子|核函数|融合|流水线|双缓冲|归约|分块|向量化|量化|显存|共享内存|寄存器|推理框架|推理服务|模型部署|模型服务|调度|批处理|吞吐|延迟|精度|投机解码|预填充|解码|运行时|驱动|编译器"
    r")",
    re.I,
)

# Hard out-of-scope rules checked ONLY on card prose & claims (never on source provenance URLs).
HARD_REJECT_RULES: tuple[tuple[str, str, re.Pattern[str]], ...] = (
    (
        "agent_orchestrator.hyperloom",
        "Hyperloom/GEAK/OneEvolve agent orchestrator internals are out of scope",
        re.compile(
            r"\b(?:hyperloom|oneevolve|geak|kept_inert|intent_router\.py|coordinator\.py|policy/gate\.py|_integrate_perf_gate)\b",
            re.I,
        ),
    ),
    (
        "agent_orchestrator.tuner_harness",
        "Tuner/AKH agent iteration harness, round ledger, or search-budget process is out of scope",
        re.compile(
            r"(?:"
            r"\b(?:op_plan\.json|round_summary\.json|write_round_summary\.py|evidence_and_shortlist\.md|step3-shortlist-gate|sdk_op_hit|rlcr_reported_status|vllm-sota-humanize-loop|maca_skill_evolver)\b"
            r"|\b(?:operator_device_gate|below_noise_threshold)\b"
            r"|\bstop_reason\s*=\s*(?:cycles_exhausted|final_reserve_reached)\b"
            r"|measured_pass\s*[≠!=]+\s*promoted"
            r"|\bsealed[- ]?json\b"
            r"|\bITERATIONS\.md\b"
            r"|18/4/1/1\s*(?:分布|搜索预算)"
            r"|轮次账本|搜索预算"
            r")",
            re.I,
        ),
    ),
    (
        "generic_harness.llm_report_or_ci",
        "Generic LLM report-writing templates, CI test-runner state machines, or workflow harnesses are out of scope",
        re.compile(
            r"(?:"
            r"##\s*9\.\s*LLM\s+Follow-?up\s+Diagnosis"
            r"|\bLLM\s+Follow-?up\s+Diagnosis\b"
            r"|\bREPORT_<tag>[^\s`'\"]*\.md\b"
            r"|\breport_check\.py\b"
            r"|\bfinalize-run\s+--diagnosis-file\b"
            r"|\bneeds_llm_followup\b"
            r"|\bTR-(?:LLM|REP|WF)-\d+\b"
            r"|\bNext\s+Concrete\s+Edit\b"
            r"|\bReasoning\s+Chain\b"
            r"|\[UT_DONE\]"
            r"|\bWAITING_ASYNC\b"
            r"|\b\.workflow_state\.json\b"
            r"|\bremote_async_job\b"
            r"|\bsglang-test-suite-run\b"
            r")",
            re.I,
        ),
    ),
    (
        "unrelated_domain.ai4s_or_cpu_generic",
        "Unrelated AI4S domain physics, pure CPU non-GPU algorithms, or generic non-MetaX packaging are out of scope",
        re.compile(
            r"(?:"
            r"\b(?:anisotropic[_ ]subcell|subcell[_ ]reconstruction|minimum[_ ]image[_ ]vectors)\b"
            r"|\b(?:ai4s|alame)\b"
            r"|\bcpu-integer-sum-exactness-bound\b"
            r"|CPU\s*整数(?:向量)?和精确性门槛"
            r"|不依赖\s*MetaX\s*硬件或框架"
            r"|适用于任何\s*Python\s*原生扩展"
            r"|\bport-archive-merge-evidence\b"
            r"|归档合并计数\s*\d+→\d+"
            r")",
            re.I,
        ),
    ),
)

# Standalone non-MetaX vendor dossier detection: if title/description heavily names
# foreign accelerators without MetaX/C500/C550/C600/MACA/CUDA->MACA context.
FOREIGN_CHIP_RE = re.compile(
    r"(?:\b(?:dcu\s*bw\d+|mlu\d+|br106m|bi-v\d+|zw810e|npugraph|h200|h100|a100|b200|ascend\s*\d+)\b|昇腾\s*910)",
    re.I,
)
METAX_CONTEXT_RE = re.compile(
    r"(?:\b(?:metax|maca|c500|c550|c600|mxcc|mctlass|mctriton|mcoplib|mcflash|mccl|cuda[- ]?to[- ]?maca)\b|沐曦|曦云)",
    re.I,
)


def _searchable_card_text(fm: dict[str, Any], body: str) -> str:
    """Collect card prose, claims, and structured runbook/gap fields (excluding source provenance URLs)."""
    parts: list[str] = [
        str(fm.get("title") or ""),
        str(fm.get("description") or ""),
        " ".join(str(a) for a in (fm.get("aliases") or [])),
    ]
    for list_field in ("symptoms", "steps", "exit_criteria", "gaps"):
        vals = fm.get(list_field)
        if isinstance(vals, list):
            parts.extend(str(v) for v in vals if v)
    if fm.get("rollback"):
        parts.append(str(fm.get("rollback")))
    ver = fm.get("verification")
    if isinstance(ver, dict) and ver.get("summary"):
        parts.append(str(ver["summary"]))
    for claim in fm.get("claims") or []:
        if isinstance(claim, dict):
            parts.append(str(claim.get("id") or ""))
            parts.append(str(claim.get("section") or ""))
            parts.append(str(claim.get("note") or ""))
    parts.append(body or "")
    return "\n".join(parts)


IN_SCOPE_TOPIC_TAGS = frozenset({
    "topic.hardware", "topic.architecture", "topic.memory", "topic.operators",
    "topic.kv_cache", "topic.model_serving", "topic.quantization", "topic.runtime",
    "topic.compilation", "topic.data_movement", "topic.communication", "topic.precision",
})


def evaluate_card_scope(
    fm: dict[str, Any],
    body: str,
    rel_path: str = "",
    *,
    gov: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Evaluate whether a card is strictly within MetaX-Knowledge's domain scope."""
    resolved_gov = _scope_gov(gov)
    allowed_domain_set = allowed_domains(resolved_gov)
    violations: list[dict[str, str]] = []
    rel = rel_path.replace("\\", "/")

    # 1. Domain directory check (if path is under knowledge/).
    parts = Path(rel).parts
    if len(parts) >= 2 and parts[0] == "knowledge":
        domain = parts[1]
        if domain not in allowed_domain_set:
            violations.append({
                "rule": "domain.unsupported",
                "message": f"domain {domain!r} is outside allowed domains {sorted(allowed_domain_set)}",
                "match": domain,
            })

    text = _searchable_card_text(fm, body)

    # 2. Must contain at least one concrete chip/operator/inference-framework technical anchor
    #    (in prose/claims, specific platform metadata, technical topic tag, or specific path slug).
    anchor_context = [text]
    for p in (fm.get("platforms") or []):
        ps = str(p).strip().lower()
        if ps and ps not in ("any", "unknown"):
            anchor_context.append(ps)
    if len(parts) >= 3 and parts[0] == "knowledge":
        for seg in parts[2:]:
            if seg not in ("shared", "models", "guides", "concepts", "runbooks", "optimizations", "examples"):
                anchor_context.append(seg)
    has_topic_tag = any(str(t).strip() in IN_SCOPE_TOPIC_TAGS for t in (fm.get("tags") or []))
    anchor_text = "\n".join(anchor_context)
    has_anchor = bool(IN_SCOPE_ANCHOR_RE.search(anchor_text))
    if not has_anchor:
        has_anchor = bool(dynamic_vendor_anchor_regex(resolved_gov).search(anchor_text))
    if fm.get("status") != "draft" and not has_topic_tag and not has_anchor:
        violations.append({
            "rule": "domain.missing_technical_anchor",
            "message": "card has no chip/hardware/runtime, operator/kernel, or inference-framework technical anchor",
            "match": str(fm.get("title") or rel)[:80],
        })

    # 3. Hard reject known out-of-scope frameworks, harnesses, and unrelated domains.
    for rule_id, reason, pattern in HARD_REJECT_RULES:
        m = pattern.search(text)
        if m:
            violations.append({
                "rule": rule_id,
                "message": f"{reason} (matched {m.group(0)!r})",
                "match": m.group(0),
            })

    # 4. Reject unregistered foreign multi-chip vendor dossiers when the card is
    #    not explicitly owned by another registered chip vendor.
    header_text = f"{fm.get('title') or ''}\n{fm.get('description') or ''}"
    foreign_hits = FOREIGN_CHIP_RE.findall(header_text)
    declared_vendor = str(fm.get("vendor") or "").strip().lower()
    registry = load_vendor_registry(resolved_gov)
    owned_by_other_vendor = (
        declared_vendor in registered_vendors(resolved_gov)
        and declared_vendor != registry["default_vendor"]
    )
    if (
        len(foreign_hits) >= 2
        and not METAX_CONTEXT_RE.search(header_text)
        and not owned_by_other_vendor
    ):
        violations.append({
            "rule": "unrelated_domain.non_metax_vendor_dossier",
            "message": f"standalone non-MetaX multi-vendor dossier without MetaX context (matched {foreign_hits[:3]})",
            "match": ", ".join(str(x) for x in foreign_hits[:3]),
        })

    return {
        "ok": len(violations) == 0,
        "rel_path": rel,
        "title": str(fm.get("title") or ""),
        "violations": violations,
    }


def check_card_scope(
    rel_path: str,
    fm: dict[str, Any],
    body: str,
    *,
    gov: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Compatibility wrapper returning a compact ``{ok, reasons}`` result."""
    result = evaluate_card_scope(fm, body, rel_path, gov=gov)
    reasons = [
        f"scope_gate.{v['rule']}: {v['message']}"
        for v in result["violations"]
    ]
    return {"ok": bool(result["ok"]), "reasons": reasons}


def scan_repo_scope(
    root: Path | str,
    *,
    card_ref: str | None = None,
    include_deprecated: bool = False,
) -> dict[str, Any]:
    """Scan all non-deprecated cards (or one specific card) against the Domain Scope Gate."""
    from .loader import KnowledgeError

    root_path = Path(root).resolve()
    repo = load_repo(root_path)
    targets = repo.cards
    if card_ref:
        targets = [c for c in repo.cards if c["id"] == card_ref or c["rel_path"] == card_ref]
        if not targets:
            raise KnowledgeError("scope_gate.card_not_found", f"card not found: {card_ref}", exit_code=2)
    elif not include_deprecated:
        targets = [c for c in targets if c["fm"].get("status") != "deprecated"]
    results = []
    failed = []
    for card in targets:
        res = evaluate_card_scope(card["fm"], card["body"], card["rel_path"], gov=repo.gov)
        res["card_id"] = card["id"]
        results.append(res)
        if not res["ok"]:
            failed.append(res)
    return {
        "schema_version": SCOPE_GATE_SCHEMA_VERSION,
        "checked": len(results),
        "passed": len(results) - len(failed),
        "failed_count": len(failed),
        "ok": len(failed) == 0,
        "failures": failed,
    }
