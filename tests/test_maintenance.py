"""Maintenance workflows: trace, issue triage, version scan, eval and static/dependency checks."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import helpers as H  # noqa: E402

ROOT = H.ROOT
OPS_TRACE = ROOT / ".agents/skills/ops-knowledge-trace-ingest/scripts/trace_ingest.py"
MODEL_TRACE = ROOT / ".agents/skills/model-knowledge-trace-ingest/scripts/trace_ingest.py"
ISSUE = ROOT / ".agents/skills/knowledge-issue-handler/scripts/issue_triage.py"
SCAN = ROOT / ".agents/skills/knowledge-ingest/scripts/version_scan.py"
EVAL = ROOT / "evals/run_retrieval.py"


def clean_env(**extra):
    env = dict(os.environ)
    for k in list(env):
        if k.startswith("GIT_"):
            env.pop(k, None)
    env.update(extra)
    return env


def run(script: Path, args: list[str], *, env=None, cwd=None):
    return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True, env=env, cwd=cwd)


def json_run(script: Path, args: list[str], *, env=None, cwd=None):
    p = run(script, args, env=env, cwd=cwd)
    try:
        data = json.loads(p.stdout)
    except json.JSONDecodeError:
        data = None
    return p, data


def tree_digest(path: Path) -> str:
    h = hashlib.sha256()
    if not path.exists():
        return h.hexdigest()
    for p in sorted(path.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts:
            h.update(p.relative_to(path).as_posix().encode())
            h.update(p.read_bytes())
    return h.hexdigest()


def minimal_root(base: Path) -> Path:
    root = base / "repo"
    root.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "governance", root / "governance")
    for sub in ("registry", "snapshots", "observations", "evidence"):
        (root / "sources" / sub).mkdir(parents=True, exist_ok=True)
    (root / "knowledge").mkdir(exist_ok=True)
    (root / "logs/reviews").mkdir(parents=True, exist_ok=True)
    (root / "artifacts").mkdir(exist_ok=True)
    return root


class TraceWorkflowTests(unittest.TestCase):
    def test_ops_trace_sanitize_cluster_dedup_review_tamper_and_publish_block(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            store = base / "trace-ops"
            root = minimal_root(base / "repo")
            knowledge_before = tree_digest(root / "knowledge")
            reviews_before = tree_digest(root / "logs/reviews")
            raw = {
                "operator": "grouped-gemm",
                "platform": "c500",
                "symptom": "grouped gemm failed with token sk-secret123456 at /home/alice/work/run.log",
                "trigger": "contiguous int8 M=64",
                "root_cause": "maybe scale_b mismatch in wrapper",
                "speculation": ["wrapper fallback may choose wrong template"],
                "fix": "set TOKEN=abc12345 and rerun",
                "verification": ["59/59 configs pass after fix"],
                "boundaries": ["M=0 not covered"],
                "raw": "INTERNAL-RAW-TRANSCRIPT-MARKER full conversation password=hunter2",
            }
            src = base / "session.json"
            src.write_text(json.dumps(raw), encoding="utf-8")
            p, d = json_run(OPS_TRACE, ["--knowledge-root", str(root), "ingest", "--input", str(src), "--store", str(store), "--json"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertTrue(d["ok"])
            self.assertFalse(d["duplicate"])
            self.assertFalse(d["raw_trace_copied"])
            self.assertFalse(d["publish_allowed"])
            self.assertTrue(d["redactions"] > 0)
            self.assertTrue(d["speculation_present"])
            self.assertEqual(d["kind"], "ops")
            item = d["item_id"]
            cluster = d["cluster_id"]
            self.assertTrue(cluster.startswith("ops-"))
            evidence = store / "evidence" / f"{cluster}.json"
            ev = json.loads(evidence.read_text(encoding="utf-8"))
            self.assertEqual(ev["schema_version"], "metax-knowledge.trace-evidence.v1")
            self.assertEqual(ev["normalized"]["operator"], "grouped-gemm")
            self.assertTrue(ev["normalized"]["raw_trace_copied"] is False)
            self.assertTrue(ev["speculation_present"])
            self.assertTrue(ev["review_required"])
            self.assertFalse(ev["published"])
            # No secret, private path, raw transcript, or fix token leaked anywhere in the store.
            for f in store.rglob("*"):
                if f.is_file():
                    text = f.read_text(encoding="utf-8")
                    for secret in ("sk-secret123456", "/home/alice", "INTERNAL-RAW-TRANSCRIPT-MARKER", "hunter2", "abc12345"):
                        self.assertNotIn(secret, text, f"{f}: {secret}")
            # Duplicate import is a no-op: no new occurrence/queue item, store bytes unchanged.
            store_bytes = (store / "store.json").read_bytes()
            p2, d2 = json_run(OPS_TRACE, ["ingest", "--input", str(src), "--store", str(store), "--json"])
            self.assertEqual(p2.returncode, 0, p2.stdout + p2.stderr)
            self.assertTrue(d2["duplicate"])
            self.assertEqual(d2["cluster_count"], 1)
            self.assertEqual(d2["pending_items"], 1)
            self.assertEqual((store / "store.json").read_bytes(), store_bytes)
            # A different record with same symptom/operator joins the same cluster without duplicating queue items.
            raw2 = dict(raw)
            raw2["messages"] = ["another message different digest"]
            raw2["boundaries"] = ["M=0 not covered", "C550 untested"]
            src2 = base / "session2.json"
            src2.write_text(json.dumps(raw2), encoding="utf-8")
            p3, d3 = json_run(OPS_TRACE, ["ingest", "--input", str(src2), "--store", str(store), "--json"])
            self.assertEqual(p3.returncode, 0, p3.stdout + p3.stderr)
            self.assertFalse(d3["duplicate"])
            self.assertEqual(d3["cluster_id"], cluster)
            self.assertEqual(d3["cluster_count"], 1)
            self.assertEqual(d3["pending_items"], 1)
            # Guard before review fails.
            p4, d4 = json_run(OPS_TRACE, ["guard", "--store", str(store), "--item", item, "--action", "draft", "--json"])
            self.assertEqual(p4.returncode, 6)
            self.assertEqual(d4["error"]["code"], "trace.review_required")
            # needs_changes receipt blocks draft guard; new receipt path default does not collide.
            p5, d5 = json_run(OPS_TRACE, ["review", "--store", str(store), "--item", item, "--actor", "reviewer-a", "--decision", "needs_changes", "--note", "need exact repro", "--receipt-out", str(base / "receipt-changes.json"), "--json"])
            self.assertEqual(p5.returncode, 0, p5.stdout + p5.stderr)
            self.assertEqual(d5["status"], "needs_changes")
            self.assertFalse(d5["publish_allowed"])
            self.assertFalse(d5["knowledge_card_writes"])
            p6, d6 = json_run(OPS_TRACE, ["guard", "--store", str(store), "--item", item, "--action", "draft", "--json"])
            self.assertEqual(p6.returncode, 6)
            self.assertEqual(d6["error"]["code"], "trace.review_not_ready")
            # draft_ready receipt allows only draft; publish/promote-stable are always blocked.
            p7, d7 = json_run(OPS_TRACE, ["review", "--store", str(store), "--item", item, "--actor", "reviewer-b", "--decision", "draft_ready", "--json"])
            self.assertEqual(p7.returncode, 0, p7.stdout + p7.stderr)
            receipt = Path(d7["receipt"])
            self.assertTrue(receipt.is_file())
            rec = json.loads(receipt.read_text(encoding="utf-8"))
            self.assertEqual(rec["schema_version"], "metax-knowledge.trace-review-receipt.v1")
            self.assertFalse(rec["publish_allowed"])
            self.assertEqual(rec["decision"], "draft_ready")
            p8, d8 = json_run(OPS_TRACE, ["guard", "--store", str(store), "--item", item, "--action", "draft", "--json"])
            self.assertEqual(p8.returncode, 0, p8.stdout + p8.stderr)
            self.assertTrue(d8["allowed"])
            self.assertEqual(d8["target_status"], "draft")
            self.assertFalse(d8["writes_cards"])
            self.assertFalse(d8["publish_allowed"])
            for action in ("publish", "promote-stable"):
                pa, da = json_run(OPS_TRACE, ["guard", "--store", str(store), "--item", item, "--action", action, "--json"])
                self.assertEqual(pa.returncode, 6, action)
                self.assertEqual(da["error"]["code"], "trace.publish_blocked")
            # Existing receipt is never overwritten.
            pe, de = json_run(OPS_TRACE, ["review", "--store", str(store), "--item", item, "--actor", "reviewer-c", "--decision", "draft_ready", "--json"])
            self.assertEqual(pe.returncode, 6)
            self.assertEqual(de["error"]["code"], "trace.receipt_exists")
            # Tampering receipt or evidence fails guard.
            tampered = base / "receipt-tampered.json"
            rec["decision"] = "needs_changes"
            tampered.write_text(json.dumps(rec), encoding="utf-8")
            pt, dt = json_run(OPS_TRACE, ["guard", "--store", str(store), "--item", item, "--action", "draft", "--json"])
            self.assertEqual(pt.returncode, 0)  # original receipt still intact
            ev["normalized"]["symptom"] = "changed"
            evidence.write_text(json.dumps(ev), encoding="utf-8")
            pv, dv = json_run(OPS_TRACE, ["guard", "--store", str(store), "--item", item, "--action", "draft", "--json"])
            self.assertEqual(pv.returncode, 6)
            self.assertEqual(dv["error"]["code"], "trace.evidence_tampered")
            # No knowledge card or review log writes.
            self.assertEqual(tree_digest(root / "knowledge"), knowledge_before)
            self.assertEqual(tree_digest(root / "logs/reviews"), reviews_before)

    def test_quoted_json_and_nested_sensitive_keys_redacted_in_persisted_files(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        from metax_knowledge.trace import normalize_record, sanitize_text

        exact, n = normalize_record({"symptom": 'ERROR {"api_key":"SYNTHETIC_TEST_KEY"}', "fix": "retry"}, "ops")
        dumped = json.dumps(exact, ensure_ascii=False)
        self.assertNotIn("SYNTHETIC_TEST_KEY", dumped)
        self.assertIn("ERROR", exact["symptom"])
        self.assertIn("<REDACTED>", exact["symptom"])
        self.assertEqual(exact["fix"], "retry")
        self.assertGreaterEqual(n, 1)
        normal, n_normal = normalize_record({"symptom": "ERROR retry normal text", "fix": "retry"}, "ops")
        self.assertEqual(normal["symptom"], "ERROR retry normal text")
        self.assertEqual(n_normal, 0)
        nested, n_nested = normalize_record({
            "symptom": "ERROR retry",
            "fix": "retry",
            "environment": {
                "chip": "c500",
                "note": "normal environment text",
                "auth": {"api_key": "SYNTHETIC_NESTED_KEY", "token": "SYNTHETIC_NESTED_TOKEN"},
            },
        }, "ops")
        nested_dump = json.dumps(nested, ensure_ascii=False)
        self.assertNotIn("SYNTHETIC_NESTED_KEY", nested_dump)
        self.assertNotIn("SYNTHETIC_NESTED_TOKEN", nested_dump)
        self.assertIn("c500", nested_dump)
        self.assertIn("normal environment text", nested_dump)
        self.assertIn("<REDACTED>", nested_dump)
        self.assertGreaterEqual(n_nested, 2)
        note_text, note_n = sanitize_text('check {"api_key": "SYNTHETIC_NOTE_DIRECT"} keep normal words')
        self.assertNotIn("SYNTHETIC_NOTE_DIRECT", note_text)
        self.assertIn("keep normal words", note_text)
        self.assertGreaterEqual(note_n, 1)
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            store = base / "trace-store"
            root = minimal_root(base / "repo")
            record = {
                "operator": "grouped-gemm", "platform": "c500",
                "symptom": 'ERROR {"api_key":"SYNTHETIC_PERSIST_SYMPTOM"} normal retry text',
                "fix": "retry", "root_cause": {"kind": "wrapper", "api_key": "SYNTHETIC_PERSIST_CAUSE"},
                "environment": {
                    "chip": "c500", "note": "normal environment",
                    "auth": {"api_key": "SYNTHETIC_PERSIST_NESTED", "secret": "SYNTHETIC_PERSIST_SECRET"},
                },
            }
            src = base / "record.json"
            src.write_text(json.dumps(record), encoding="utf-8")
            p, d = json_run(OPS_TRACE, ["--knowledge-root", str(root), "ingest", "--input", str(src), "--store", str(store), "--json"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            item = d["item_id"]
            pr, dr = json_run(OPS_TRACE, ["review", "--store", str(store), "--item", item, "--actor", "reviewer",
                                          "--decision", "draft_ready", "--note", 'review {"api_key":"SYNTHETIC_PERSIST_NOTE"} keep normal note', "--json"])
            self.assertEqual(pr.returncode, 0, pr.stdout + pr.stderr)
            receipt_path = Path(dr["receipt"])
            all_text = "\n".join(f.read_text(encoding="utf-8") for f in sorted(store.rglob("*")) if f.is_file())
            for secret in ("SYNTHETIC_TEST_KEY", "SYNTHETIC_NESTED_KEY", "SYNTHETIC_NESTED_TOKEN",
                           "SYNTHETIC_NOTE_DIRECT", "SYNTHETIC_PERSIST_SYMPTOM", "SYNTHETIC_PERSIST_CAUSE",
                           "SYNTHETIC_PERSIST_NESTED", "SYNTHETIC_PERSIST_SECRET", "SYNTHETIC_PERSIST_NOTE"):
                self.assertNotIn(secret, all_text, secret)
            self.assertIn("normal retry text", all_text)
            self.assertIn("normal environment", all_text)
            self.assertIn("keep normal note", all_text)
            receipt_text = receipt_path.read_text(encoding="utf-8")
            self.assertIn("<REDACTED>", receipt_text)
            self.assertIn("keep normal note", receipt_text)

    def test_model_trace_wrapper_fields_and_unsafe_out(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            store = base / "trace-model"
            record = {
                "model": "DeepSeek-V4", "model_revision": "rev-xyz", "framework": "sglang",
                "platform": "c500", "quantization": "W4A8", "parallel": "TP8 DP1 EP8",
                "kv_cache": "INT8", "workload": "prefill 8k", "baseline": "bf16 TP8",
                "metrics": "latency -12%", "symptom": "OOM during prefill after kv quant",
                "trigger": "kv cache int8 + prefill 8k", "root_cause": "kv headroom smaller",
                "fix": "reduce max running requests", "verification": ["stable for 30min"],
                "speculation": ["maybe allocator fragmentation"],
            }
            src = base / "model.json"
            src.write_text(json.dumps(record), encoding="utf-8")
            p, d = json_run(MODEL_TRACE, ["ingest", "--input", str(src), "--store", str(store), "--json"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertTrue(d["cluster_id"].startswith("model-"))
            ev = json.loads((store / "evidence" / f"{d['cluster_id']}.json").read_text(encoding="utf-8"))
            for key in ("model_revision", "quantization", "parallel", "kv_cache", "workload", "baseline", "metrics", "speculation"):
                self.assertIn(key, ev["normalized"])
            self.assertEqual(ev["normalized"]["kind"], "model")
            self.assertTrue(ev["speculation_present"])
            # Unsafe store inside knowledge/logs is rejected in a synthetic root.
            repo = minimal_root(base / "repo")
            bad = repo / "knowledge" / "trace_store_should_not_exist"
            pu, du = json_run(MODEL_TRACE, ["--knowledge-root", str(repo), "ingest", "--input", str(src), "--store", str(bad), "--json"])
            self.assertEqual(pu.returncode, 6)
            self.assertEqual(du["error"]["code"], "trace.unsafe_out")
            self.assertFalse(bad.exists())
            # Missing required material rejected.
            bad_src = base / "empty.json"
            bad_src.write_text(json.dumps({"symptom": "only symptom"}), encoding="utf-8")
            pm, dm = json_run(MODEL_TRACE, ["ingest", "--input", str(bad_src), "--store", str(base / "trace-bad"), "--json"])
            self.assertEqual(pm.returncode, 2)
            self.assertEqual(dm["error"]["code"], "trace.missing_fields")


class IssueTriageTests(unittest.TestCase):
    def test_categories_needs_info_duplicate_redaction_and_no_external_actions(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            root = minimal_root(base / "repo")
            (root / "sources/evidence").mkdir(parents=True, exist_ok=True)
            (root / "sources/evidence/rmsnorm.txt").write_text("synthetic rmsnorm material\n", encoding="utf-8")
            H.write_card(root, "knowledge/kernel/shared/operators/rmsnorm.md", {
                "type": "Operator", "title": "RMSNorm fixture", "description": "Synthetic issue triage fixture card.",
                "tags": ["task.lookup", "topic.operators"], "status": "draft",
                "created_at": "2026-12-17", "updated_at": "2026-12-17",
                "sources": [{"key": "src", "resource": "sources/evidence/rmsnorm.txt"}],
                "claims": [{"id": "c1", "kind": "doc", "section": "说明", "scope": {"platforms": ["c500"]}, "evidence": ["src"]}],
            }, "## 说明\n\nRMSNorm fixture body.\n")
            # knowledge_error complete, with related card + lint field
            p, d = json_run(ISSUE, ["--knowledge-root", str(root), "--json", "--text", "卡片 kernel/shared/operators/rmsnorm 结论错误：来源 commit 9ca2367 与卡中预期不符，应说明 build SHA 缺口 /home/alice/x sk-issue123456"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertEqual(d["classification"], "knowledge_error")
            self.assertEqual(d["status"], "draft-ready")
            self.assertFalse(d["needs_info"])
            self.assertTrue(any(c["id"] == "kernel/shared/operators/rmsnorm" for c in d["related_cards"]))
            self.assertIn("lint_findings", d)
            self.assertIn("建议动作", d["reply_draft"])
            self.assertFalse(d["external_actions_performed"])
            self.assertFalse(d["posting_allowed"])
            self.assertFalse(d["auto_close"])
            self.assertNotIn("/home/alice", d["reply_draft"])
            self.assertNotIn("sk-issue123456", d["reply_draft"])
            self.assertTrue(d["materials"]["redactions"] >= 2)
            # knowledge_gap insufficient vs sufficient
            p, gap_bad = json_run(ISSUE, ["--knowledge-root", str(root), "--json", "--text", "缺少卡片"])
            self.assertEqual(p.returncode, 0)
            self.assertEqual(gap_bad["classification"], "knowledge_gap")
            self.assertEqual(gap_bad["status"], "needs-info")
            self.assertTrue(gap_bad["needs_info"])
            self.assertIn("needs-info", gap_bad["reply_draft"])
            self.assertTrue(gap_bad["missing"])
            p, gap_ok = json_run(ISSUE, ["--knowledge-root", str(root), "--json", "--text", "缺少 GLM-5.3-flash 部署量化覆盖卡，场景是 SGLang W8A8 推理配置"])
            self.assertEqual(gap_ok["classification"], "knowledge_gap")
            self.assertEqual(gap_ok["status"], "draft-ready")
            self.assertIn("Producer", gap_ok["suggested_action"])
            # tool_defect complete vs incomplete
            p, tool_ok = json_run(ISSUE, ["--knowledge-root", str(root), "--json", "--text", "knowledge_query.py 搜索命令报错 traceback exit code 1"])
            self.assertEqual(tool_ok["classification"], "tool_defect")
            self.assertEqual(tool_ok["status"], "draft-ready")
            self.assertIn("命令", tool_ok["reply_draft"])
            p, tool_bad = json_run(ISSUE, ["--knowledge-root", str(root), "--json", "--text", "工具坏了"])
            self.assertEqual(tool_bad["classification"], "tool_defect")
            self.assertEqual(tool_bad["status"], "needs-info")
            self.assertIn("command", tool_bad["missing"])
            # Distinct drafts for three types
            self.assertNotEqual(d["reply_draft"], gap_ok["reply_draft"])
            self.assertNotEqual(gap_ok["reply_draft"], tool_ok["reply_draft"])
            # Duplicate with existing file and without
            first_out = base / "first.json"
            p, first = json_run(ISSUE, ["--knowledge-root", str(root), "--json", "--out", str(first_out), "--text", "卡片 kernel/shared/operators/rmsnorm 缺少来源说明"])
            self.assertEqual(p.returncode, 0)
            p, dup = json_run(ISSUE, ["--knowledge-root", str(root), "--json", "--existing", str(first_out), "--text", "卡片 kernel/shared/operators/rmsnorm 缺少来源说明"])
            self.assertEqual(dup["classification"], "duplicate")
            self.assertEqual(dup["duplicate_of"], first["issue_id"])
            self.assertEqual(dup["status"], "draft-ready")
            p, dup_bad = json_run(ISSUE, ["--knowledge-root", str(root), "--json", "--text", "重复 issue 需要处理"])
            self.assertEqual(dup_bad["classification"], "duplicate")
            self.assertEqual(dup_bad["status"], "needs-info")
            self.assertIn("existing_issue_reference", dup_bad["missing"])
            # stale and unknown
            p, stale = json_run(ISSUE, ["--knowledge-root", str(root), "--json", "--text", "kernel/shared/operators/rmsnorm 旧版本已过期 pin 9ca2367"])
            self.assertEqual(stale["classification"], "stale")
            self.assertEqual(stale["status"], "draft-ready")
            p, unknown = json_run(ISSUE, ["--knowledge-root", str(root), "--json", "--text", "你好，请帮忙"])
            self.assertEqual(unknown["classification"], "unknown")
            self.assertEqual(unknown["status"], "needs-info")
            self.assertIn("issue_type", unknown["missing"])
            # existing output is not overwritten
            pe, de = json_run(ISSUE, ["--knowledge-root", str(root), "--json", "--out", str(first_out), "--text", "知识错误"])
            self.assertEqual(pe.returncode, 6)
            self.assertEqual(de["error"]["code"], "issue.exists")


class VersionScanTests(unittest.TestCase):
    def test_sdk_change_scan_review_queue_no_change_and_remote_incomparable(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            root = minimal_root(base / "repo")
            snap_sha = "a" * 40
            (root / "sources/registry/demo-src.yaml").write_text(yaml.safe_dump({
                "kind": "repo", "canonical_uri": "https://example.invalid/demo-src",
                "owner": "test", "access": "public", "license": "MIT",
            }, sort_keys=False), encoding="utf-8")
            (root / "sources/snapshots/scan-snap.yaml").write_text(yaml.safe_dump({
                "source_id": "demo-src", "revision": snap_sha, "ref": "main", "retrieval_status": "verified",
                "recorded_at": "2026-12-17", "files": [
                    {"path": "src/rmsnorm.py", "blob": "b" * 40, "sha256": "c" * 64, "lines": 1},
                    {"path": "src/keep.py", "blob": "d" * 40, "sha256": "e" * 64, "lines": 1},
                ],
            }, sort_keys=False), encoding="utf-8")
            H.write_card(root, "knowledge/kernel/shared/operators/rmsnorm.md", H.base_card(
                type="Operator", title="RMSNorm scan fixture", description="Synthetic version-scan fixture.",
                tags=["task.lookup", "topic.operators"],
                sources=[{
                    "key": "src", "snapshot": "scan-snap",
                    "resource": f"https://example.invalid/demo-src/blob/{snap_sha}/src/rmsnorm.py",
                    "locator": "src/rmsnorm.py",
                }],
                claims=[{"id": "c1", "kind": "code", "section": "说明",
                         "scope": {"platforms": ["c500"]}, "evidence": ["src"]}],
            ), "## 说明\n\nscan fixture body\n")
            new_manifest = base / "new-manifest.yaml"
            new_manifest.write_text(yaml.safe_dump({
                "source_id": "demo-src", "revision": "f" * 40, "files": [
                    {"path": "src/rmsnorm.py", "sha256": "1" * 64},
                    {"path": "src/keep.py", "sha256": "e" * 64},
                    {"path": "src/new-op.py", "sha256": "2" * 64},
                ],
            }, sort_keys=False), encoding="utf-8")
            out = base / "report.json"
            queue = base / "queue.json"
            p, d = json_run(SCAN, ["--knowledge-root", str(root), "--old", "scan-snap", "--new", str(new_manifest), "--out", str(out), "--queue", str(queue), "--json"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertTrue(d["comparable"])
            self.assertEqual(d["status"], "review_required")
            self.assertFalse(d["writes_cards"])
            self.assertFalse(d["published"])
            self.assertFalse(d["network_used"])
            changes = {c["path"]: c["change"] for c in d["changed_files"]}
            self.assertEqual(changes.get("src/rmsnorm.py"), "changed")
            self.assertEqual(changes.get("src/new-op.py"), "added")
            direct_ids = {h["card_id"] for h in d["direct_hits"]}
            self.assertIn("kernel/shared/operators/rmsnorm", direct_ids)
            self.assertIn("src/new-op.py", d["unmapped_changed_files"])
            self.assertTrue(d["review_tasks"])
            self.assertTrue(all(t["status"] == "pending_review" and not t["auto_approve"] and not t["writes_cards"] for t in d["review_tasks"]))
            q = json.loads(queue.read_text(encoding="utf-8"))
            self.assertEqual(q["schema_version"], "metax-knowledge.review-queue.v1")
            self.assertEqual(q["status"], "pending_review")
            self.assertFalse(q["auto_approve"])
            self.assertTrue(out.is_file())
            # Existing queue path is not overwritten.
            p2, d2 = json_run(SCAN, ["--knowledge-root", str(root), "--old", "scan-snap", "--new", str(new_manifest), "--queue", str(queue), "--json"])
            self.assertEqual(p2.returncode, 6)
            self.assertEqual(d2["error"]["code"], "scan.queue_exists")
            # No change detected when snapshot and manifest match.
            p3, d3 = json_run(SCAN, ["--knowledge-root", str(root), "--old", "scan-snap", "--new", "sources/snapshots/scan-snap.yaml", "--json"])
            self.assertEqual(p3.returncode, 0, p3.stdout + p3.stderr)
            self.assertTrue(d3["comparable"])
            self.assertEqual(d3["status"], "no_changes_detected")
            self.assertEqual(d3["changed_files"], [])
            self.assertEqual(d3["summary"]["changed"], 0)
            # Remote-only snapshot without local files is incomparable/blocked, never "no changes".
            (root / "sources/snapshots/remote-only.yaml").write_text(yaml.safe_dump({
                "source_id": "demo-src", "revision": "9" * 40, "ref": "remote", "retrieval_status": "verified_remote",
                "recorded_at": "2026-12-17", "files": [],
            }, sort_keys=False), encoding="utf-8")
            p4, d4 = json_run(SCAN, ["--knowledge-root", str(root), "--old", "remote-only", "--new", str(new_manifest), "--json"])
            self.assertEqual(p4.returncode, 0, p4.stdout + p4.stderr)
            self.assertFalse(d4["comparable"])
            self.assertIn(d4["status"], ("blocked", "incomparable"))
            self.assertNotEqual(d4["status"], "no_changes_detected")
            self.assertTrue(d4["network_required"])
            self.assertFalse(d4["network_used"])
            self.assertTrue(d4["incomparable"])


class ProducerRulesTests(unittest.TestCase):
    def test_ten_producer_routes_have_input_action_and_refusal(self):
        data = yaml.safe_load((ROOT / ".agents/skills/knowledge-ingest/references/producers.yaml").read_text(encoding="utf-8"))
        producers = data["producers"]
        self.assertEqual([p["id"] for p in producers], ["kernel", "mctlass", "mctriton", "maca", "framework", "model", "api", "version", "trace", "runbook"])
        for p in producers:
            self.assertTrue(p["inputs"], p["id"])
            self.assertTrue(p["expected_actions"], p["id"])
            self.assertTrue(p["refuse_examples"], p["id"])
            self.assertTrue(p["evidence_checks"], p["id"])
        for name in ("ops-knowledge-vv-ingest", "ops-knowledge-cv-ingest"):
            text = (ROOT / ".agents/skills" / name / "SKILL.md").read_text(encoding="utf-8")
            for marker in ("触发例", "调用命令", "停止条件", "正例任务", "反例任务", "direct_kernel", "library_dispatch", "mixed", "fallback"):
                self.assertIn(marker, text, name)
        for name in ("ops-knowledge-trace-ingest", "model-knowledge-trace-ingest", "trace-knowledge-ingest", "knowledge-issue-handler"):
            text = (ROOT / ".agents/skills" / name / "SKILL.md").read_text(encoding="utf-8")
            for marker in ("触发例", "调用命令", "停止条件", "正例任务", "反例任务"):
                self.assertIn(marker, text, name)


class ReleaseEvalAndChecksTests(unittest.TestCase):
    def test_stable_cases_cover_main_topics_languages_and_filters(self):
        data = yaml.safe_load((ROOT / "evals/stable_cases.yaml").read_text(encoding="utf-8"))
        required = set(data.get("required_stable_ids") or [])
        self.assertTrue({
            "inference/sglang/guides/deepep-normal-w4a8/normal-w4a8-path",
            "inference/sglang/concepts/sampling-params/params-normalization",
            "inference/sglang/guides/queue-policy/priority-policies",
            "inference/vllm/guides/plugin-registration/entrypoints",
            "inference/shared/concepts/radix-eviction/leaf-eviction",
        } <= required)
        langs = {c.get("language") for c in data["cases"]}
        self.assertTrue({"en", "zh"} <= langs)
        self.assertGreaterEqual(len(data.get("required_languages") or []), 2)
        filtered_positives = [
            c for c in data["cases"]
            if (c.get("expected_ids") or c.get("expected_any")) and c.get("filters")
        ]
        self.assertGreaterEqual(len(filtered_positives), 1)
        self.assertTrue(any(c.get("forbidden_ids") for c in data["cases"]))
        ids = [c["id"] for c in data["cases"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_stable_retrieval_eval_fixture_pass_leak_and_missing(self):
        from metax_knowledge.index import build_index

        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            root = H.synthetic_repo(base / "repo")
            ok_rel = "knowledge/inference/sglang/guides/retrieval-fixture/stable-answer.md"
            leak_rel = "knowledge/inference/sglang/guides/retrieval-fixture/leak-twin.md"
            draft_rel = "knowledge/inference/sglang/guides/retrieval-fixture/draft-only.md"
            ok_id = "inference/sglang/guides/retrieval-fixture/stable-answer"
            leak_id = "inference/sglang/guides/retrieval-fixture/leak-twin"
            draft_id = "inference/sglang/guides/retrieval-fixture/draft-only"
            H.write_card(root, draft_rel, H.base_card(
                title="Draft only fixture", aliases=["draft-only-fixture"]), "## 说明\n\ndraft only body\n")
            H.sync(root)
            H.make_stable(
                root, ok_rel,
                H.base_card(
                    title="稳定检索夹具 Stable retrieval fixture",
                    description="Fixture card for independent stable retrieval evaluation.",
                    aliases=["retrieval-fixture-alias"],
                ),
                "## 说明\n\n稳定检索夹具正文 retrieval-fixture-alias。\n",
            )
            H.make_stable(
                root, leak_rel,
                H.base_card(
                    title="zzleakfixture forbidden twin",
                    description="Stable fixture that will be listed as forbidden.",
                    aliases=["zzleakfixture-alias"],
                ),
                "## 说明\n\nzzleakfixture stable twin body。\n",
            )
            build_index(root)
            cases_dir = base / "cases"
            cases_dir.mkdir()

            def write_cases(name: str, payload: dict) -> Path:
                path = cases_dir / f"{name}.yaml"
                path.write_text(yaml.safe_dump(payload, allow_unicode=True, sort_keys=False), encoding="utf-8")
                return path

            pass_cases = write_cases("pass", {
                "schema_version": "metax-knowledge.retrieval-cases.v1",
                "required_languages": ["en", "zh"],
                "required_stable_ids": [ok_id],
                "cases": [
                    {
                        "id": "fx_en", "category": "fixture", "language": "en",
                        "question": "English fixture query", "query": "retrieval-fixture-alias",
                        "filters": {"framework": "sglang", "branch": "v0522"},
                        "expected_ids": [ok_id],
                        "required_claims": {ok_id: ["c1"]},
                        "required_evidence_keys": {ok_id: ["env"]},
                        "forbidden_ids": [draft_id],
                    },
                    {
                        "id": "fx_zh", "category": "fixture", "language": "zh",
                        "question": "中文夹具查询", "query": "稳定检索夹具",
                        "filters": {"framework": "sglang", "branch": "v0522"},
                        "expected_ids": [ok_id],
                    },
                ],
            })
            p, d = json_run(EVAL, ["--knowledge-root", str(root), "--mode", "release", "--cases", str(pass_cases), "--json"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertTrue(d["release_ok"])
            self.assertFalse(d["blocked"])
            self.assertEqual(d["release_gate"]["status"], "eligible_for_manual_release_review")
            self.assertEqual(d["summary"]["recall_at_5"], 1.0)
            self.assertEqual(d["summary"]["mrr"], 1.0)
            self.assertEqual(d["summary"]["filtered_positive_cases"], 2)
            self.assertTrue({"en", "zh"} <= set(d["summary"]["languages"]))
            self.assertEqual(d["summary"]["missing_stable_ids"], [])

            leak_cases = write_cases("leak", {
                "required_stable_ids": [ok_id],
                "cases": [{
                    "id": "fx_leak", "category": "leakage", "language": "en",
                    "question": "Stable forbidden id leaks", "query": "zzleakfixture",
                    "filters": {"framework": "sglang", "branch": "v0522"},
                    "forbidden_ids": [leak_id],
                }],
            })
            p, d = json_run(EVAL, ["--knowledge-root", str(root), "--mode", "release", "--cases", str(leak_cases), "--json"])
            self.assertEqual(p.returncode, 3, p.stdout + p.stderr)
            self.assertTrue(d["blocked"])
            self.assertFalse(d["release_ok"])
            self.assertEqual(d["release_gate"]["status"], "blocked")
            self.assertTrue(d["summary"]["forbidden_leaks"])
            self.assertEqual(d["summary"]["forbidden_leaks"][0]["ids"], [leak_id])

            missing_cases = write_cases("missing", {
                "required_stable_ids": [ok_id, draft_id],
                "cases": [{
                    "id": "fx_missing", "category": "missing_stable", "language": "en",
                    "question": "Draft card is not stable", "query": "retrieval-fixture-alias",
                    "filters": {"framework": "sglang", "branch": "v0522"},
                    "expected_ids": [ok_id, draft_id],
                }],
            })
            p, d = json_run(EVAL, ["--knowledge-root", str(root), "--mode", "release", "--cases", str(missing_cases), "--json"])
            self.assertEqual(p.returncode, 3, p.stdout + p.stderr)
            self.assertTrue(d["blocked"])
            self.assertIn(draft_id, d["summary"]["missing_stable_ids"])
            self.assertIn("status=draft", [m["reason"] for m in d["summary"]["missing_stable"] if m["id"] == draft_id])

    def test_static_and_dependency_checks(self):
        p, d = json_run(ROOT / "scripts/check_static.py", ["--json"])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertTrue(d["ok"], d["errors"])
        self.assertGreaterEqual(d["yaml_files"], len(list((ROOT / "evals").glob("*.yaml"))))
        self.assertGreaterEqual(d["yaml_files"], 2)
        p, d = json_run(ROOT / "scripts/check_dependencies.py", ["--json"])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertTrue(d["ok"], d["errors"])
        self.assertEqual(d["third_party_imports"], ["yaml"])
        self.assertEqual(d["locked_versions"].get("pyyaml"), d["pyyaml_runtime"])
        self.assertNotIn("baseline_license_status_counts", d["licenses"])
        self.assertTrue(d["licenses"]["registries"])

    def test_git_hook_env_does_not_pollute_subrepos(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            repo = base / "subrepo"
            repo.mkdir()
            env = clean_env()
            subprocess.run(["git", "init", "-q", "-b", "main"], cwd=repo, check=True, env=env)
            subprocess.run(["git", "config", "user.email", "t@example.com"], cwd=repo, check=True, env=env)
            subprocess.run(["git", "config", "user.name", "t"], cwd=repo, check=True, env=env)
            (repo / "demo.txt").write_text("subrepo-content\n", encoding="utf-8")
            subprocess.run(["git", "add", "demo.txt"], cwd=repo, check=True, env=env)
            subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=repo, check=True, env=env)
            sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, env=env).decode().strip()
            # Simulate Git hook environment pointing at a bogus repository.
            old = {k: os.environ.get(k) for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")}
            os.environ["GIT_DIR"] = str(base / "bogus.git")
            os.environ["GIT_WORK_TREE"] = str(base / "bogus-worktree")
            os.environ["GIT_INDEX_FILE"] = str(base / "bogus.index")
            try:
                sys.path.insert(0, str(ROOT / "scripts"))
                import importlib
                resources = importlib.import_module("resources")
                self.assertEqual(resources._git_show(repo, sha, "demo.txt"), b"subrepo-content\n")
                self.assertIsNotNone(resources._git_blob(repo, sha, "demo.txt"))
                self.assertTrue(resources._has_commit(repo, sha))
            finally:
                for k, v in old.items():
                    if v is None:
                        os.environ.pop(k, None)
                    else:
                        os.environ[k] = v


if __name__ == "__main__":
    unittest.main()
