"""Local read-only issue triage drafts; never posts, closes, or edits cards."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

import yaml

from .loader import REPO_ROOT, KnowledgeError, load_repo, resolve_knowledge_root
from .lint import lint_repo
from .trace import sanitize_text, utcnow

SCHEMA_VERSION = "metax-knowledge.issue-triage.v1"
ISSUE_TYPES = (
    "knowledge_error", "knowledge_gap", "duplicate", "stale",
    "tool_defect", "governance_suggestion", "unknown",
)
TYPE_PATTERNS = {
    "duplicate": re.compile(r"(?i)重复|duplicate|already\s+(?:exists|reported|tracked)|same\s+issue|重复提交|dup\b"),
    "tool_defect": re.compile(r"(?i)\btool\b|工具|脚本|\bcli\b|command|命令|crash|traceback|exception|exit\s*code|退出码|install\.sh|knowledge_lint|knowledge_query|parser|argparse|安装器|\bbug\b"),
    "stale": re.compile(r"(?i)过期|失效|\bstale\b|outdated|旧版本|过时|旧\s*pin|deprecated|失效链接"),
    "governance_suggestion": re.compile(r"(?i)治理|流程|审批|review\s*event|许可|license|policy|规则|\bgovernance\b|建议增加"),
    "knowledge_gap": re.compile(r"(?i)缺少|缺卡|未覆盖|没有|未记录|无卡|未包含|\bgap\b|missing|not\s+found|找不到|无对应"),
    "knowledge_error": re.compile(r"(?i)错误结论|错误|不准确|不对|不符|矛盾|误导|conflict|mismatch|wrong|incorrect|事实错误"),
}
CARD_RE = re.compile(r"(?<![A-Za-z0-9_])((?:kernel|inference|metax|runtime)/[A-Za-z0-9_./-]+)")
EVIDENCE_RE = re.compile(r"(?i)证据|来源|source|sha|commit|line|行号|预期|expected|实际|actual|复现|repro|claim|结论")
CONTEXT_RE = re.compile(r"(?i)场景|scenario|任务|task|配置|model|模型|框架|算子|api|部署|使用|query|查询|支持|兼容")
COMMAND_RE = re.compile(r"(?i)python3?|bash|install\.sh|knowledge_[a-z_]+\.py|resources\.py|--[a-z][a-z0-9-]*")
ERROR_RE = re.compile(r"(?i)error|报错|失败|异常|exception|traceback|exit|返回码|退出码|不工作|无法")
VERSION_RE = re.compile(r"(?i)\b\d+\.[0-9]+(?:\.[0-9]+){0,3}\b|[0-9a-f]{7,40}|commit|版本|pin|revision|分支|branch")


def _digest_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _signature(text: str, card_id: str | None = None) -> str:
    norm = re.sub(r"[\s\W_]+", " ", text.casefold()).strip()
    if card_id:
        norm = f"{card_id.casefold()} {norm}"
    return _digest_text(norm)


def _load_input(args) -> tuple[dict, str]:
    if args.input:
        p = Path(args.input)
        if not p.is_file():
            raise KnowledgeError("issue.input_missing", f"issue input not found: {p}", exit_code=3)
        raw = p.read_text(encoding="utf-8", errors="replace")
    else:
        raw = args.text or ""
    data: dict = {}
    text = raw
    if args.input and Path(args.input).suffix.lower() in (".json", ".yaml", ".yml"):
        try:
            loaded = json.loads(raw) if Path(args.input).suffix.lower() == ".json" else yaml.safe_load(raw)
        except Exception:
            loaded = None
        if isinstance(loaded, dict):
            data = loaded
            text = str(loaded.get("text") or loaded.get("body") or loaded.get("description") or loaded.get("title") or raw)
    elif args.input and raw.lstrip().startswith("{"):
        try:
            loaded = json.loads(raw)
            if isinstance(loaded, dict):
                data = loaded
                text = str(loaded.get("text") or loaded.get("body") or loaded.get("description") or loaded.get("title") or raw)
        except json.JSONDecodeError:
            pass
    if not text.strip():
        raise KnowledgeError("issue.empty", "issue text is required (--text or --input)", exit_code=2)
    safe_text, n = sanitize_text(text)
    clean = {}
    redactions = n
    for key in ("title", "card_id", "command", "error", "environment", "expected", "actual", "evidence", "reproduction", "source", "proposal", "version", "scope"):
        if key in data and data[key] not in (None, "", []):
            val, k = sanitize_text(" | ".join(map(str, data[key])) if isinstance(data[key], list) else str(data[key]))
            clean[key] = val
            redactions += k
    clean["text"] = safe_text
    clean["redactions"] = redactions
    return clean, raw


def _load_existing(paths) -> list[dict]:
    out = []
    for path in paths or []:
        p = Path(path)
        if not p.is_file():
            raise KnowledgeError("issue.existing_missing", f"existing issue file not found: {p}", exit_code=3)
        raw = p.read_text(encoding="utf-8")
        records = []
        try:
            data = json.loads(raw)
            if isinstance(data, list):
                records = data
            elif isinstance(data, dict):
                records = data.get("issues") if isinstance(data.get("issues"), list) else [data]
        except json.JSONDecodeError:
            data = yaml.safe_load(raw) if p.suffix.lower() in (".yaml", ".yml") else None
            if isinstance(data, list):
                records = data
            elif isinstance(data, dict):
                records = data.get("issues") if isinstance(data.get("issues"), list) else [data]
            else:
                for line in raw.splitlines():
                    if line.strip():
                        try:
                            records.append(json.loads(line))
                        except json.JSONDecodeError:
                            pass
        for rec in records:
            if isinstance(rec, dict):
                out.append(rec)
    return out


def _find_duplicate(existing: list[dict], signature: str, clean: dict) -> dict | None:
    for rec in existing:
        if rec.get("signature") == signature:
            return rec
        rec_text = str(rec.get("text") or rec.get("body") or rec.get("description") or rec.get("title") or "")
        rec_card = rec.get("card_id") or clean.get("card_id")
        if rec_text and _signature(rec_text, rec_card) == signature:
            return rec
    return None


def _classify(clean: dict, has_duplicate: bool) -> str:
    text = " ".join(str(clean.get(k, "")) for k in ("title", "text", "error", "command", "proposal"))
    if has_duplicate:
        return "duplicate"
    scores = {}
    for typ, rx in TYPE_PATTERNS.items():
        scores[typ] = len(rx.findall(text))
    if scores.get("duplicate"):
        return "duplicate"
    best = max(scores.items(), key=lambda kv: (kv[1], -ISSUE_TYPES.index(kv[0])))
    return best[0] if best[1] > 0 else "unknown"


def _card_related(root: Path, clean: dict) -> tuple[list[dict], list[dict], list[str], list[dict]]:
    try:
        repo = load_repo(root)
    except KnowledgeError:
        return [], [], [], []
    text = clean.get("text", "")
    cards = repo.cards
    by_id = repo.cards_by_id
    related = []
    candidates = []
    card_ref = clean.get("card_id")
    if not card_ref:
        m = CARD_RE.search(text)
        if m:
            card_ref = m.group(1).rstrip(".,);]")
    if card_ref:
        if card_ref in by_id:
            related = [by_id[card_ref]]
        else:
            alias_ids = repo.aliases.get(card_ref, [])
            if len(alias_ids) == 1:
                related = [by_id[alias_ids[0]]]
            elif len(alias_ids) > 1:
                candidates = [{"id": cid, "title": (by_id[cid]["fm"].get("title") if cid in by_id else "")} for cid in sorted(alias_ids)]
    if not related and not candidates:
        tokens = [t for t in re.findall(r"[A-Za-z0-9_.-]{3,}|[\u4e00-\u9fff]{2,}", text.casefold()) if t not in {"错误", "缺少", "问题", "卡片"}][:12]
        scored = []
        for c in cards:
            hay = (c["id"] + " " + str(c["fm"].get("title", "")) + " " + " ".join(str(a) for a in c["fm"].get("aliases") or [])).casefold()
            n = sum(1 for t in tokens if t in hay)
            if n:
                scored.append((-n, c["id"], c))
        scored.sort(key=lambda x: (x[0], x[1]))
        related = [c for _, _, c in scored[:3]]
    out_cards, source_gaps, lint_findings = [], [], []
    lint_errors = None
    for c in related:
        fm = c["fm"]
        srcs = []
        for s in fm.get("sources") or []:
            status = None
            if s.get("snapshot") and s["snapshot"] in repo.snapshots:
                sd = repo.snapshots[s["snapshot"]].get("data") or {}
                status = sd.get("retrieval_status")
                if status in ("blocked", "pending", "verified_remote") or sd.get("local_status") == "missing_commit":
                    source_gaps.append(f"{c['id']}:{s.get('key')}:{status or sd.get('local_status')}")
            if s.get("observation") and s["observation"] in repo.observations:
                od = repo.observations[s["observation"]].get("data") or {}
                status = od.get("verification_status")
                if status and status not in ("verified",):
                    source_gaps.append(f"{c['id']}:{s.get('key')}:observation_{status}")
            srcs.append({"key": s.get("key"), "snapshot": s.get("snapshot"), "observation": s.get("observation"), "verification": status})
        for g in fm.get("gaps") or []:
            source_gaps.append(f"{c['id']}:gap:{str(g)[:160]}")
        out_cards.append({
            "id": c["id"], "title": fm.get("title"), "status": fm.get("status"),
            "workflow_stage": c["workflow_stage"], "path": c["rel_path"],
            "sources": srcs, "gaps": list(fm.get("gaps") or []),
        })
        if lint_errors is None:
            lint_errors = lint_repo(root)
        lint_findings.extend(e for e in lint_errors if e.get("path") == c["rel_path"])
    return out_cards, candidates, list(dict.fromkeys(source_gaps)), lint_findings


def _extract_materials(clean: dict) -> dict:
    text = clean.get("text", "")
    m = {
        "command": clean.get("command") or (COMMAND_RE.search(text).group(0) if COMMAND_RE.search(text) else ""),
        "error": clean.get("error") or (text if ERROR_RE.search(text) else ""),
        "evidence": clean.get("evidence") or clean.get("expected") or clean.get("source") or "",
        "version": clean.get("version") or (VERSION_RE.search(text).group(0) if VERSION_RE.search(text) else ""),
        "proposal": clean.get("proposal") or (text if re.search(r"(?i)建议|proposal|should|增加|新建|调整", text) else ""),
        "reproduction": clean.get("reproduction") or "",
    }
    return m


def _missing_for(typ: str, clean: dict, materials: dict, duplicate_of: dict | None, card_ref) -> list[str]:
    missing = []
    text = clean.get("text", "")
    if typ == "knowledge_error":
        if not card_ref:
            missing.append("card_id_or_path")
        if not (materials["evidence"] or EVIDENCE_RE.search(text)):
            missing.append("evidence_or_expected_behavior")
    elif typ == "knowledge_gap":
        if len(text.strip()) < 8:
            missing.append("topic")
        if not CONTEXT_RE.search(text):
            missing.append("scenario_or_context")
    elif typ == "tool_defect":
        if not (clean.get("command") or materials["command"]):
            missing.append("command")
        if not (clean.get("error") or ERROR_RE.search(text)):
            missing.append("error_output")
    elif typ == "duplicate":
        if not duplicate_of:
            missing.append("existing_issue_reference")
    elif typ == "stale":
        if not card_ref:
            missing.append("card_id_or_path")
        if not (clean.get("version") or materials["version"]):
            missing.append("version_or_pin")
    elif typ == "governance_suggestion":
        if not materials["proposal"]:
            missing.append("proposal_or_scope")
    else:
        missing.append("issue_type")
    return missing


def _reply_draft(typ: str, status: str, clean: dict, materials: dict, cards: list, candidates: list, source_gaps: list, missing: list, duplicate_of: dict | None) -> str:
    title = clean.get("title") or "知识库问题"
    lines = [f"# 问题分诊草稿：{title}", "", f"- 分类：`{typ}`", f"- 状态：`{status}`", "- 外部操作：未发帖、未关单、未修改卡片/日志", ""]
    if typ == "knowledge_error":
        lines += ["## 问题概述", f"疑似知识错误：{clean.get('text', '')[:400]}", "", "## 复现与证据", f"- 复现/证据：{materials.get('reproduction') or materials.get('evidence') or clean.get('evidence') or '待补充'}", f"- 期望/实际：{clean.get('expected', '待补充')} / {clean.get('actual', '待补充')}", ""]
    elif typ == "knowledge_gap":
        lines += ["## 缺口描述", f"- 查询/使用场景：{clean.get('text', '')[:400]}", "- 现有覆盖：无匹配卡或仅通用背景；保持缺口，不按卡数推断覆盖。", ""]
    elif typ == "tool_defect":
        lines += ["## 工具缺陷材料", f"- 命令：{materials.get('command') or '待补充'}", f"- 错误输出：{materials.get('error') or '待补充'}", f"- 环境：{clean.get('environment') or '待补充'}", ""]
    elif typ == "duplicate":
        ref = duplicate_of.get("issue_id") or duplicate_of.get("id") if duplicate_of else None
        lines += ["## 重复判定", f"- 关联已有记录：{ref or '待补充'}", f"- 原始描述：{clean.get('text', '')[:300]}", ""]
    elif typ == "stale":
        lines += ["## 过期材料", f"- 版本/固定 pin：{materials.get('version') or '待补充'}", f"- 来源/描述：{clean.get('text', '')[:300]}", ""]
    elif typ == "governance_suggestion":
        lines += ["## 治理建议", f"- 建议范围：{materials.get('proposal') or clean.get('scope') or '待补充'}", f"- 说明：{clean.get('text', '')[:300]}", ""]
    else:
        lines += ["## 待分类", f"- 原始描述：{clean.get('text', '')[:300]}", "- 需要明确这是知识错误、覆盖缺口、工具缺陷、过期内容、重复还是治理建议。", ""]
    lines += ["## 相关卡"]
    if cards:
        for c in cards:
            lines.append(f"- `{c['id']}`（{c.get('status')} / {c.get('workflow_stage')}）：{c.get('title')}")
    else:
        lines.append("- 无已定位卡片")
    if candidates:
        lines += ["", "## 候选卡（别名歧义，需人工选择）"] + [f"- `{c['id']}`：{c['title']}" for c in candidates]
    lines += ["", "## 来源缺口"]
    if source_gaps:
        lines += [f"- {g}" for g in source_gaps[:12]]
    else:
        lines.append("- 当前未定位到来源缺口；仍需回查固定来源。")
    actions = {
        "knowledge_error": "回查固定来源与卡片 digest，准备更正 draft 补丁并说明错误结论/边界；人工审核后才能发布，不自动改卡。",
        "knowledge_gap": "用对应领域 Producer 固定来源后生成 draft（可能需 local_only），保留缺口与反例；不凭卡数宣布覆盖。",
        "tool_defect": "在仓库工具流程中复现并记录命令/环境/输出；修复补测试后运行 `bash check.sh`；不自动改项目或发帖。",
        "duplicate": "关联已有记录并合并证据，保留本记录为重复引用；不重复建单。",
        "stale": "运行本地版本扫描对比 old/new pin，生成复核任务；保留旧 pin，人工确认后更新草稿。",
        "governance_suggestion": "在治理流程中评审规则/审批/许可影响，并补正反例；不绕过审核直接改变发布状态。",
        "unknown": "请补充材料并重新 triage；当前只保留 needs-info 草稿。",
    }
    lines += ["", "## 建议动作", f"- {actions.get(typ, actions['unknown'])}"]
    if missing:
        lines += ["", "## 需要补充（needs-info）"] + [f"- {m}" for m in missing]
    lines += ["", "_本内容仅为本地回复草稿；默认不发送、不评论、不关闭 Issue、不修改知识卡或审核日志。_"]
    return "\n".join(lines) + "\n"


def triage(*, text: str | None = None, input_path: str | None = None, card_id: str | None = None, existing=None, root: Path | None = None) -> dict:
    args = type("Args", (), {"text": text, "input": input_path})()
    clean, _raw = _load_input(args)
    if card_id:
        safe_cid, n = sanitize_text(card_id)
        clean["card_id"] = safe_cid
        clean["redactions"] += n
    root = Path(root or REPO_ROOT).resolve()
    cards, candidates, source_gaps, lint_findings = _card_related(root, clean)
    card_ref = clean.get("card_id") or cards[0]["id"] if cards else clean.get("card_id")
    if cards:
        clean.setdefault("card_id", cards[0]["id"])
    sig = _signature(clean["text"], clean.get("card_id"))
    existing_records = _load_existing(existing or [])
    duplicate_of = _find_duplicate(existing_records, sig, clean)
    typ = _classify(clean, bool(duplicate_of))
    materials = _extract_materials(clean)
    missing = _missing_for(typ, clean, materials, duplicate_of, card_ref)
    if card_ref and not cards and not candidates and clean.get("card_id"):
        missing.append("valid_card")
        source_gaps.append(f"specified card not found: {clean['card_id']}")
    status = "needs-info" if missing else "draft-ready"
    if typ == "duplicate" and duplicate_of:
        status = "draft-ready"
        missing = []
    issue_id = "issue-" + sig[:12]
    out = {
        "schema_version": SCHEMA_VERSION,
        "issue_id": issue_id,
        "signature": sig,
        "created_at": utcnow(),
        "classification": typ,
        "status": status,
        "needs_info": status == "needs-info",
        "missing": list(dict.fromkeys(missing)),
        "duplicate_of": (duplicate_of.get("issue_id") or duplicate_of.get("id")) if duplicate_of else None,
        "materials": {
            "card_id": clean.get("card_id"), "command": materials["command"],
            "error": materials["error"], "version": materials["version"],
            "redactions": clean.get("redactions", 0),
        },
        "related_cards": cards,
        "alias_candidates": candidates,
        "source_gaps": source_gaps,
        "lint_findings": lint_findings,
        "suggested_action": _reply_draft(typ, status, clean, materials, cards, candidates, source_gaps, missing, duplicate_of).split("## 建议动作\n", 1)[-1].split("\n", 1)[0].lstrip("- "),
        "reply_draft": _reply_draft(typ, status, clean, materials, cards, candidates, source_gaps, missing, duplicate_of),
        "external_actions_performed": False,
        "posting_allowed": False,
        "auto_close": False,
        "knowledge_card_writes": False,
    }
    return out


def _safe_out(out: Path, root: Path | None) -> Path:
    rp = Path(out).resolve()
    if root:
        for forbidden in ((root / "knowledge").resolve(), (root / "logs" / "reviews").resolve()):
            if rp == forbidden or rp.is_relative_to(forbidden):
                raise KnowledgeError("issue.unsafe_out", "issue draft must stay outside knowledge cards and review logs", exit_code=6)
    return rp


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "triage":
        argv = argv[1:]
    ap = argparse.ArgumentParser(description="Local read-only issue triage draft generator")
    src = ap.add_mutually_exclusive_group()
    src.add_argument("--text")
    src.add_argument("--input")
    ap.add_argument("--card-id", default=None)
    ap.add_argument("--existing", action="append", default=[])
    ap.add_argument("--out", default=None)
    ap.add_argument("--knowledge-root", default=None)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        try:
            root, _ = resolve_knowledge_root(args.knowledge_root)
        except KnowledgeError:
            root = REPO_ROOT
        if not args.text and not args.input:
            raise KnowledgeError("issue.empty", "--text or --input is required", exit_code=2)
        data = triage(text=args.text, input_path=args.input, card_id=args.card_id, existing=args.existing, root=root)
        if args.out:
            out = _safe_out(Path(args.out), root)
            if out.is_symlink() or out.exists():
                raise KnowledgeError("issue.exists", f"output already exists: {out}", hint="使用新的草稿路径", exit_code=6)
            out.parent.mkdir(parents=True, exist_ok=True)
            tmp = out.with_name(f".{out.name}.tmp.{os.getpid()}")
            tmp.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
            os.replace(tmp, out)
            data = {**data, "out": str(out)}
        if args.json:
            print(json.dumps(data, ensure_ascii=False, sort_keys=True))
        else:
            print(data["reply_draft"])
        return 0
    except KnowledgeError as exc:
        if getattr(args, "json", False):
            print(json.dumps({"ok": False, "error": exc.as_dict()}, ensure_ascii=False, sort_keys=True))
        else:
            print(f"ERROR {exc.code}: {exc.message}", file=sys.stderr)
        return exc.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
