"""Ingest plan/apply/resources tests using synthetic fixtures only."""

from __future__ import annotations

import copy
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import helpers as H  # noqa: E402
from metax_knowledge import ingest as ingest_mod  # noqa: E402
from metax_knowledge.ingest import three_way  # noqa: E402
from metax_knowledge.loader import KnowledgeError  # noqa: E402
from resources import _local_repo_for_source, restore_snapshot, verify_resources  # noqa: E402

DEMO_SHA = "5e6ce8f91a491df888b9fe07d4339f534c1bfd5e"

DEMO_OP_FIXTURE = """---
id: demo-op-legacy
title: Demo operator (synthetic fixture)
type: kernel
chips: [c500]
contracts:
  - contract_id: demo-contiguous
    operator: demo-op
    match: {grouping: contiguous, dtype: [int8, bf16]}
    pending: [alignment]
    boundary: Contiguous only.
    variants: [demo-variant-v1]
variants:
  - variant_id: demo-variant-v1
    repository: example-repo
    source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
    code_path: demo.cu
    code_sha256: 75e005ed7391e0dfe05d3957272dc555bad62d43331fba9ee8075a1064e23622
    applicability: {chips: [c500], dtypes: [int8]}
    correctness: {status: unverified}
    performance: {status: unmeasured}
    selection: {status: experimental, preferred_for: []}
---

# Demo operator

Synthetic fixture body for ingest tests.
"""

DEMO_CAP_FIXTURE = """id: cap-demo
knowledge_scope: mixed
title: Demo capability (synthetic fixture)
type: capability
status: supported
public_api: [DEMO_ENV]
constraints:
  - Demo constraint one.
  - Demo constraint two.
tests: [test/test_demo.py]
performance: not measured
"""


def kw_entry(entry_id="demo", target="knowledge/kernel/shared/operators/demo-op.md", **over):
    e = {
        "entry_id": entry_id,
        "source_id": "demo-source",
        "snapshot_id": None,
        "input_type": "kernelwiki_card",
        "fixture_path": "fixtures/demo-op.md",
        "old_id": "demo-op-legacy",
        "path": target,
        "title": "Demo operator draft",
        "description": "Synthetic demo operator draft.",
        "tags": ["maca", "demo"],
        "sources": [{"key": "code", "resource": "sources/evidence/demo-source.txt"}],
        "gaps": ["fixture gap"],
    }
    e.update(over)
    return e


class IngestTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.root = Path(self.td.name) / "repo"
        self.root.mkdir(parents=True)
        shutil.copytree(H.ROOT / "governance", self.root / "governance")
        for sub in ("registry", "snapshots", "observations"):
            (self.root / "sources" / sub).mkdir(parents=True, exist_ok=True)
        for sub in ("fixtures", "artifacts", "knowledge", "logs/reviews"):
            (self.root / sub).mkdir(parents=True, exist_ok=True)
        (self.root / "fixtures/demo-op.md").write_text(DEMO_OP_FIXTURE, encoding="utf-8")
        (self.root / "fixtures/demo-cap.yaml").write_text(DEMO_CAP_FIXTURE, encoding="utf-8")
        (self.root / "sources/evidence").mkdir(parents=True, exist_ok=True)
        (self.root / "sources/evidence/demo-source.txt").write_text("synthetic source material\n", encoding="utf-8")
        (self.root / "sources/registry/demo-source.yaml").write_text(yaml.safe_dump({
            "kind": "repo", "canonical_uri": "https://example.invalid/demo-source",
            "owner": "test", "access": "public", "license": "MIT",
        }, sort_keys=False), encoding="utf-8")

    def tearDown(self):
        self.td.cleanup()

    def plan(self, name, entries):
        man = H.write_manifest(self.root / "artifacts/manifests" / f"{name}.yaml", entries)
        out = self.root / "artifacts" / "plans" / name
        p = H.run_cli("knowledge_ingest.py", self.root, ["plan", "--input", str(man.relative_to(self.root)), "--out", str(out.relative_to(self.root)), "--json"])
        return p, json.loads(p.stdout) if p.stdout.strip().startswith("{") else None, out

    def test_adapter_contracts_variants_and_plan_apply_skip(self):
        entries = [kw_entry()]
        p, plan, out = self.plan("demo", entries)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(plan["counts"], {"create": 1})
        self.assertEqual(plan["lint_errors"], [])
        # deterministic candidate bytes across two plans
        p2, plan2, out2 = self.plan("demo2", entries)
        self.assertEqual((out / "patches/demo.md").read_bytes(), (out2 / "patches/demo.md").read_bytes())
        pa = H.run_cli("knowledge_ingest.py", self.root, ["apply", "--plan", str(out.relative_to(self.root)), "--json"])
        self.assertEqual(pa.returncode, 0, pa.stdout + pa.stderr)
        target = self.root / "knowledge/kernel/shared/operators/demo-op.md"
        text = target.read_text(encoding="utf-8")
        self.assertIn("status: draft", text)
        self.assertIn("contracts:", text)
        self.assertIn("demo-contiguous", text)
        self.assertIn("demo-variant-v1", text)
        self.assertIn("performance:", text)
        self.assertIn("unmeasured", text)
        self.assertIn("demo-op-legacy", text)
        # identical plan/apply is an idempotent skip with no card rewrite
        p3, plan3, out3 = self.plan("demo3", entries)
        self.assertEqual(plan3["counts"], {"skip": 1})
        before = target.read_bytes()
        pa2 = H.run_cli("knowledge_ingest.py", self.root, ["apply", "--plan", str(out3.relative_to(self.root)), "--json"])
        self.assertEqual(pa2.returncode, 0)
        self.assertEqual(json.loads(pa2.stdout)["applied"], [])
        self.assertEqual(target.read_bytes(), before)
        sidecar = self.root / "artifacts/records/demo.jsonl"
        recs = sidecar.read_text(encoding="utf-8").strip().splitlines()
        self.assertEqual(json.loads(recs[0])["old_id"], "demo-op-legacy")
        self.assertFalse((self.root / "migration").exists())

    def test_plan_normalizes_retired_snapshot_ids(self):
        for rel in (
            "sources/registry/metax-kernelwiki.yaml",
            "sources/registry/mcoplib.yaml",
            "sources/snapshots/kernel-kernelwiki-738a1268.yaml",
            "sources/snapshots/kernel-mcoplib-39511c53.yaml",
        ):
            shutil.copy(H.ROOT / rel, self.root / rel)
        kw_sha = "738a12684143734c19ebe749b4ee0990f82470ff"
        mc_sha = "39511c53f37e309128284b5fd0097cbe3ee721de"
        entries = [
            kw_entry(
                "old-kw",
                "knowledge/kernel/shared/operators/demo-old-kw.md",
                old_id="demo-old-kw",
                source_id="metax-kernelwiki",
                snapshot_id="kernelwiki-738a1268",
                sources=[{
                    "key": "wiki",
                    "snapshot": "kernelwiki-738a1268",
                    "resource": f"https://github.com/Truth-Ke/MetaX-KernelWiki/blob/{kw_sha}/wiki/kernels/grouped-gemm.md",
                }],
            ),
            kw_entry(
                "old-mcoplib",
                "knowledge/kernel/shared/operators/demo-old-mcoplib.md",
                old_id="demo-old-mcoplib",
                source_id="mcoplib",
                snapshot_id="mcoplib-39511c53",
                sources=[{
                    "key": "code",
                    "snapshot": "mcoplib-39511c53",
                    "resource": f"https://github.com/MetaX-MACA/mcoplib/blob/{mc_sha}/benchmark/config/awq_gemm.json",
                }],
            ),
        ]
        expected = {
            "knowledge/kernel/shared/operators/demo-old-kw.md": ("kernel-kernelwiki-738a1268", "kernelwiki-738a1268"),
            "knowledge/kernel/shared/operators/demo-old-mcoplib.md": ("kernel-mcoplib-39511c53", "mcoplib-39511c53"),
        }
        p, plan, out = self.plan("retired-old-ids", entries)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(plan["counts"], {"create": 2})
        self.assertEqual(plan["lint_errors"], [])
        for item in plan["items"]:
            new_snap, _old_snap = expected[item["target_path"]]
            self.assertEqual(item["snapshot_id"], new_snap)
        for rec in plan["records"]:
            new_snap, _old_snap = expected[rec["target_path"]]
            self.assertEqual(rec["snapshot_id"], new_snap)
        for eid, rel in (("old-kw", "knowledge/kernel/shared/operators/demo-old-kw.md"),
                         ("old-mcoplib", "knowledge/kernel/shared/operators/demo-old-mcoplib.md")):
            new_snap, old_snap = expected[rel]
            patch_text = (out / "patches" / f"{eid}.md").read_text(encoding="utf-8")
            self.assertIn(f"snapshot: {new_snap}", patch_text)
            self.assertNotIn(f"snapshot: {old_snap}\n", patch_text)
        pa = H.run_cli("knowledge_ingest.py", self.root, ["apply", "--plan", str(out.relative_to(self.root)), "--json"])
        self.assertEqual(pa.returncode, 0, pa.stdout + pa.stderr)
        for rel, (new_snap, old_snap) in expected.items():
            card = (self.root / rel).read_text(encoding="utf-8")
            self.assertIn(f"snapshot: {new_snap}", card)
            self.assertNotIn(f"snapshot: {old_snap}\n", card)
        sidecar = self.root / "artifacts/records/retired-old-ids.jsonl"
        for line in sidecar.read_text(encoding="utf-8").strip().splitlines():
            rec = json.loads(line)
            self.assertEqual(rec["snapshot_id"], expected[rec["target_path"]][0])
        # plan_manifest must not mutate the loaded manifest entries in memory
        manifest_obj = {"version": 1, "entries": entries}
        manifest_before = copy.deepcopy(manifest_obj)
        man_path = self.root / "artifacts/manifests/retired-old-ids.yaml"
        real_load = ingest_mod.load_yaml_file

        def fake_load(path, *args, **kwargs):
            if Path(path) == man_path:
                return manifest_obj
            return real_load(path, *args, **kwargs)

        with mock.patch.object(ingest_mod, "load_yaml_file", side_effect=fake_load):
            inmem = ingest_mod.plan_manifest(man_path, self.root / "artifacts/plans/retired-inmem", self.root)
        self.assertEqual(manifest_obj, manifest_before)
        self.assertEqual(inmem["counts"], {"skip": 2})

    def test_manual_edit_conflict_and_three_way(self):
        p, plan, out = self.plan("demo", [kw_entry()])
        H.run_cli("knowledge_ingest.py", self.root, ["apply", "--plan", str(out.relative_to(self.root)), "--json"])
        target = self.root / "knowledge/kernel/shared/operators/demo-op.md"
        target.write_text(target.read_text(encoding="utf-8") + "\nmanual edit\n", encoding="utf-8")
        p, plan, out2 = self.plan("demo4", [kw_entry()])
        self.assertEqual(plan["counts"], {"conflict": 1})
        pa = H.run_cli("knowledge_ingest.py", self.root, ["apply", "--plan", str(out2.relative_to(self.root)), "--json"])
        self.assertEqual(pa.returncode, 6)
        self.assertIn("manual edit", target.read_text(encoding="utf-8"))
        # A3.2 three-way table
        self.assertEqual(three_way("B", "N", "B")["action"], "apply_new")
        self.assertEqual(three_way("B", "N", "N")["action"], "skip")
        self.assertEqual(three_way("B", "B", "L")["action"], "keep_local")
        r = three_way("B", "N", "L")
        self.assertEqual(r["action"], "review")
        self.assertTrue(r["diff"])

    def test_split_status_forbidden_license_unknown_and_blocked_snapshot(self):
        # split old object to two targets
        p, plan, out = self.plan("split", [
            kw_entry("demo-a", "knowledge/kernel/shared/operators/demo-a.md"),
            kw_entry("demo-b", "knowledge/kernel/shared/operators/demo-b.md"),
        ])
        self.assertEqual(plan["counts"], {"split": 2})
        pa = H.run_cli("knowledge_ingest.py", self.root, ["apply", "--plan", str(out.relative_to(self.root)), "--json"])
        self.assertEqual(pa.returncode, 0, pa.stdout + pa.stderr)
        self.assertTrue((self.root / "knowledge/kernel/shared/operators/demo-a.md").exists())
        self.assertTrue((self.root / "knowledge/kernel/shared/operators/demo-b.md").exists())
        # status stable forbidden
        p, plan, _ = self.plan("stable", [kw_entry("bad", "knowledge/kernel/shared/operators/demo-c.md", status="stable")])
        self.assertEqual(plan["counts"], {"conflict": 1})
        self.assertIn("status_forbidden", plan["items"][0]["reason"])
        # unknown-license source conflict (synthetic registry)
        (self.root / "sources/registry/restricted-fixture.yaml").write_text(yaml.safe_dump({
            "kind": "wiki", "canonical_uri": "https://example.invalid/restricted-fixture",
            "owner": "fixture", "access": "unknown", "license": "unknown",
        }, sort_keys=False), encoding="utf-8")
        p, plan, _ = self.plan("lic", [kw_entry("lic", "knowledge/kernel/shared/operators/demo-d.md", source_id="restricted-fixture", snapshot_id=None)])
        self.assertEqual(plan["counts"], {"conflict": 1})
        self.assertIn("license", plan["items"][0]["reason"])
        # blocked snapshot is allowed as draft with pending + gaps
        (self.root / "sources/snapshots/demo-blocked.yaml").write_text(yaml.safe_dump({
            "source_id": "demo-source", "revision": DEMO_SHA, "ref": "blocked-demo", "retrieval_status": "blocked",
            "recorded_at": "2026-12-17", "retrieved_at": None, "files": [], "gap": "demo blocked snapshot",
        }, sort_keys=False), encoding="utf-8")
        sg = {
            "entry_id": "blocked", "source_id": "demo-source", "snapshot_id": "demo-blocked",
            "input_type": "sglang_card", "fixture_path": "fixtures/demo-cap.yaml", "old_id": "cap-demo",
            "path": "knowledge/inference/sglang/capabilities/demo-cap.md",
            "title": "Demo blocked draft", "description": "blocked snapshot draft", "tags": ["sglang", "demo"],
            "sources": [{"key": "code", "snapshot": "demo-blocked",
                         "resource": f"https://example.invalid/demo/blob/{DEMO_SHA}/demo.py"}],
        }
        p, plan, out = self.plan("blocked", [sg])
        self.assertEqual(plan["counts"], {"create": 1})
        self.assertTrue(plan["pending"])
        self.assertEqual(plan["lint_errors"], [])
        pa = H.run_cli("knowledge_ingest.py", self.root, ["apply", "--plan", str(out.relative_to(self.root)), "--json"])
        self.assertEqual(pa.returncode, 0, pa.stdout + pa.stderr)
        card_text = (self.root / "knowledge/inference/sglang/capabilities/demo-cap.md").read_text(encoding="utf-8")
        self.assertIn("blocked", card_text.lower())
        # tampered patch rejected
        patch = out / "patches/blocked.md"
        patch.write_text(patch.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        (self.root / "knowledge/inference/sglang/capabilities/demo-cap.md").unlink()
        pa = H.run_cli("knowledge_ingest.py", self.root, ["apply", "--plan", str(out.relative_to(self.root)), "--json"])
        self.assertEqual(pa.returncode, 6)
        self.assertEqual(json.loads(pa.stdout)["error"]["code"], "ingest.patch_tampered")


class ResourceTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.root = Path(self.td.name) / "repo"
        self.root.mkdir()
        shutil.copytree(H.ROOT / "governance", self.root / "governance")
        (self.root / "sources/registry").mkdir(parents=True)
        (self.root / "sources/snapshots").mkdir(parents=True)
        (self.root / "sources/observations").mkdir(parents=True)
        self.up = self.root / "upstream_repo"
        self.up.mkdir()
        git_env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=self.up, check=True, env=git_env)
        subprocess.run(["git", "config", "user.email", "t@example.com"], cwd=self.up, check=True, env=git_env)
        subprocess.run(["git", "config", "user.name", "t"], cwd=self.up, check=True, env=git_env)
        (self.up / "demo.txt").write_text("hello\n", encoding="utf-8")
        subprocess.run(["git", "add", "demo.txt"], cwd=self.up, check=True, env=git_env)
        subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=self.up, check=True, env=git_env)
        self.sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=self.up, env=git_env).decode().strip()
        blob = subprocess.check_output(["git", "rev-parse", "HEAD:demo.txt"], cwd=self.up, env=git_env).decode().strip()
        sha = hashlib.sha256(b"hello\n").hexdigest()
        (self.root / "sources/registry/testsrc.yaml").write_text(yaml.safe_dump({
            "kind": "repo", "canonical_uri": "https://example.invalid/testsrc", "owner": "test",
            "access": "public", "license": "MIT"}, sort_keys=False), encoding="utf-8")
        (self.root / "sources/snapshots/testsrc-snap.yaml").write_text(yaml.safe_dump({
            "source_id": "testsrc", "revision": self.sha, "ref": "main", "retrieval_status": "verified",
            "recorded_at": "2026-12-17", "retrieved_at": "2026-12-17",
            "files": [{"path": "demo.txt", "blob": blob, "sha256": sha, "lines": 1}]}, sort_keys=False), encoding="utf-8")
        self.obs_sha = hashlib.sha256(b"obs-data\n").hexdigest()
        (self.root / "data").mkdir()
        (self.root / "data/obs.txt").write_text("obs-data\n", encoding="utf-8")
        (self.root / "sources/observations/obs-test.yaml").write_text(yaml.safe_dump({
            "kind": "experiment", "title": "t", "source_id": "testsrc", "observed_at": "2026-12-17",
            "environment": {"chip": "c500"}, "original_material": {"resource": "data/obs.txt", "sha256": self.obs_sha},
            "verification_status": "verified", "gaps": []}, sort_keys=False), encoding="utf-8")
        self.old_env = os.environ.get("METAX_LOCAL_REPO_TESTSRC")
        os.environ["METAX_LOCAL_REPO_TESTSRC"] = str(self.up)

    def tearDown(self):
        if self.old_env is None:
            os.environ.pop("METAX_LOCAL_REPO_TESTSRC", None)
        else:
            os.environ["METAX_LOCAL_REPO_TESTSRC"] = self.old_env
        self.td.cleanup()

    def test_verify_restore_and_tamper(self):
        r = verify_resources(self.root)
        self.assertTrue(r["ok"], r)
        out = self.root / "restored"
        res = restore_snapshot(self.root, "testsrc-snap", out)
        self.assertEqual((out / "demo.txt").read_text(encoding="utf-8"), "hello\n")
        self.assertEqual(res["written"], ["demo.txt"])
        # tamper observation file -> hash mismatch reported
        (self.root / "data/obs.txt").write_text("tampered\n", encoding="utf-8")
        r = verify_resources(self.root)
        self.assertFalse(r["ok"])
        self.assertTrue(any("observation_hash_mismatch" in e for e in r["errors"]))
        # tamper snapshot manifest hash -> mismatch reported separately
        (self.root / "data/obs.txt").write_text("obs-data\n", encoding="utf-8")
        snap = self.root / "sources/snapshots/testsrc-snap.yaml"
        snap.write_text(snap.read_text(encoding="utf-8").replace(hashlib.sha256(b"hello\n").hexdigest(), "0" * 64), encoding="utf-8")
        r = verify_resources(self.root)
        self.assertFalse(r["ok"])
        self.assertTrue(any("hash_mismatch" in e for e in r["errors"]))
        # blocked snapshot restore reports blocked, no network
        (self.root / "sources/snapshots/blocked.yaml").write_text(yaml.safe_dump({
            "source_id": "testsrc", "revision": self.sha, "ref": "x", "retrieval_status": "blocked",
            "recorded_at": "2026-12-17", "retrieved_at": None, "files": [], "gap": "missing commit"}, sort_keys=False), encoding="utf-8")
        with self.assertRaises(KnowledgeError) as ctx:
            restore_snapshot(self.root, "blocked", self.root / "out2")
        self.assertEqual(ctx.exception.code, "resource.blocked")

    def test_local_observation_evidence_and_repro_checks(self):
        repro = b"print('obs repro')\n"
        (self.root / "data/repro.py").write_bytes(repro)
        obs_path = self.root / "sources/observations/obs-test.yaml"
        base_obs = yaml.safe_load(obs_path.read_text(encoding="utf-8"))
        obs = dict(base_obs)
        obs["environment"] = {"chip": "c500", "repro_path": "data/repro.py",
                              "repro_sha256": hashlib.sha256(repro).hexdigest()}
        obs_path.write_text(yaml.safe_dump(obs, sort_keys=False), encoding="utf-8")
        r = verify_resources(self.root)
        self.assertTrue(r["ok"], r)
        entry = next(e for e in r["observations"] if e["id"] == "obs-test")
        self.assertTrue(entry.get("local_evidence"))
        self.assertTrue(entry.get("material_checked"))
        self.assertTrue(entry.get("repro_checked"))
        # tampered repro hash is reported explicitly
        (self.root / "data/repro.py").write_bytes(b"tampered\n")
        r = verify_resources(self.root)
        self.assertFalse(r["ok"])
        self.assertTrue(any("observation_repro_hash_mismatch" in e for e in r["errors"]))
        (self.root / "data/repro.py").write_bytes(repro)
        # missing local observation evidence must fail rather than silently pass
        (self.root / "data/obs.txt").unlink()
        r = verify_resources(self.root)
        self.assertFalse(r["ok"])
        self.assertTrue(any("observation_file_missing" in e for e in r["errors"]))
        (self.root / "data/obs.txt").write_text("obs-data\n", encoding="utf-8")
        # unsafe local evidence paths are rejected
        obs["original_material"] = {"resource": "../escape.txt", "sha256": self.obs_sha}
        obs_path.write_text(yaml.safe_dump(obs, sort_keys=False), encoding="utf-8")
        r = verify_resources(self.root)
        self.assertFalse(r["ok"])
        self.assertTrue(any("observation_unsafe_resource" in e for e in r["errors"]))

    def test_vllm_local_mirror_layout_discovery(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            root = base / "wiki" / "repo"
            root.mkdir(parents=True)
            mirror = base / "data" / "metax" / "MetaX-MACA" / "vLLM-metax"
            mirror.mkdir(parents=True)
            keys = ("METAX_LOCAL_REPO_METAX_VLLM", "METAX_LOCAL_REPO_METAX_MACA_VLLM_METAX")
            old = {k: os.environ.pop(k, None) for k in keys}
            try:
                found = _local_repo_for_source(root, "metax-vllm", "https://github.com/MetaX-MACA/vLLM-metax")
                self.assertIsNotNone(found)
                self.assertEqual(found.resolve(), mirror.resolve())
            finally:
                for k, v in old.items():
                    if v is not None:
                        os.environ[k] = v

    def test_remote_verified_local_missing_is_distinct(self):
        (self.root / "sources/snapshots/testsrc-remote.yaml").write_text(yaml.safe_dump({
            "source_id": "testsrc", "revision": "a" * 40, "ref": "remote", "retrieval_status": "verified_remote",
            "local_status": "missing_commit", "recorded_at": "2026-12-17", "retrieved_at": "2026-12-17",
            "files": [],
            "remote_check": {
                "method": "github-file-api", "checked_by": "test", "checked_at": "2026-12-17",
                "scope": "source only; not approval or hardware verification",
                "files": [{"path": "demo.txt", "blob": "b" * 40, "line_ranges": ["1-1"]}],
            },
            "gap": "local commit missing; remote source checked",
        }, sort_keys=False), encoding="utf-8")
        r = verify_resources(self.root)
        self.assertTrue(r["ok"], r)
        entry = next(e for e in r["snapshots"] if e["id"] == "testsrc-remote")
        self.assertEqual(entry["status"], "remote_verified_local_missing")
        self.assertTrue(entry["remote_checked"])
        self.assertEqual(entry["declared_status"], "verified_remote")
        self.assertTrue(any("remote source checked; local commit missing" in w for w in r["warnings"]))
        with self.assertRaises(KnowledgeError) as ctx:
            restore_snapshot(self.root, "testsrc-remote", self.root / "out-remote")
        self.assertEqual(ctx.exception.code, "resource.local_missing")


if __name__ == "__main__":
    unittest.main()
