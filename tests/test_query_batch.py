"""Tests for QueryBatch reuse, before/after validation, and connection cleanup."""

from __future__ import annotations

import shutil
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import helpers as H  # noqa: E402
from metax_knowledge.index import build_index, index_path  # noqa: E402
from metax_knowledge.loader import KnowledgeError  # noqa: E402
import metax_knowledge.query as Q  # noqa: E402
from metax_knowledge.query import QueryBatch, cmd_discover, cmd_read, cmd_search  # noqa: E402

ALPHA = "knowledge/inference/sglang/guides/alpha-guide.md"
BETA = "knowledge/inference/sglang/guides/beta-guide.md"
STABLE = "knowledge/inference/sglang/guides/stable-guide.md"
SOLO = "knowledge/inference/sglang/guides/solo-guide.md"


def _error(fn):
    try:
        fn()
    except KnowledgeError as exc:
        return exc.code, exc.exit_code, exc.message, exc.hint, exc.details
    raise AssertionError("expected KnowledgeError")


class QueryBatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._td = tempfile.TemporaryDirectory()
        cls.root = H.synthetic_repo(Path(cls._td.name) / "repo")
        H.write_card(
            cls.root, ALPHA,
            H.base_card(
                title="Alpha Guide",
                description="Alpha guide for batch search.",
                aliases=["shared-alias", "alpha-only"],
            ),
            "## 说明\n\n显存 分配 与 stream 同步 说明。\n",
        )
        H.write_card(
            cls.root, BETA,
            H.base_card(
                title="Beta 指南",
                description="Beta guide 显存 释放",
                aliases=["shared-alias", "beta-only"],
                claims=[{
                    "id": "c2", "kind": "code", "section": "说明",
                    "scope": {"framework": "sglang", "branch": "v0522", "platforms": ["c550"]},
                    "evidence": ["env"],
                }],
            ),
            "## 说明\n\n设备属性查询与回调注册。\n",
        )
        H.make_stable(
            cls.root, STABLE,
            H.base_card(title="Stable Guide", description="Stable guide.", aliases=["stable-alias"]),
            "## 说明\n\n稳定卡 显存 内容。\n",
        )
        build_index(cls.root)
        cls.alpha_id = ALPHA[len("knowledge/"):-3]
        cls.beta_id = BETA[len("knowledge/"):-3]
        cls.stable_id = STABLE[len("knowledge/"):-3]
        cls._solo_td = tempfile.TemporaryDirectory()
        cls._solo_template = H.synthetic_repo(Path(cls._solo_td.name) / "repo")
        H.write_card(
            cls._solo_template, SOLO,
            H.base_card(title="Solo Guide", description="Solo guide.", aliases=["solo-alias"]),
            "## 说明\n\nSolo 显存 内容。\n",
        )
        build_index(cls._solo_template)

    @classmethod
    def tearDownClass(cls):
        cls._td.cleanup()
        cls._solo_td.cleanup()

    def _minimal_root(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        root = Path(td.name) / "repo"
        shutil.copytree(self._solo_template, root)
        return root

    def test_batch_matches_standalone_search_discover_and_read(self):
        search_cases = [
            {"status": "draft", "domain": "inference"},
            {"status": "stable", "technology": "sglang"},
            {"status": "draft", "query": "Alpha"},
            {"status": "stable", "query": "稳定卡"},
            {"status": "draft", "query": "显存", "platform": "c500"},
            {"status": "stable", "query": "显存", "platform": "c500"},
            {"status": "draft", "query": "设备 属性 回调"},
            {"status": "draft", "query": "beta-only"},
        ]
        discover_cases = [
            {"status": "draft"},
            {"status": "stable"},
            {"status": "stable", "query": "稳定卡"},
            {"status": "draft", "platform": "c550"},
            {"status": "draft", "domain": "inference", "technology": "sglang", "profile": "guides"},
        ]
        read_cases = [
            (self.alpha_id, "draft"),
            (self.beta_id, "draft"),
            (self.stable_id, None),
            ("alpha-only", "draft"),
            ("stable-alias", "stable"),
        ]
        with QueryBatch(self.root) as batch:
            for raw in search_cases:
                with self.subTest(search=raw):
                    self.assertEqual(batch.search(raw, limit=20), cmd_search(self.root, raw, limit=20))
            normalized = Q.normalize_filters({"query": "Alpha", "status": "draft"}, batch.repo)
            self.assertEqual(batch.search(normalized, limit=5), cmd_search(self.root, normalized, limit=5))
            for raw in discover_cases:
                with self.subTest(discover=raw):
                    self.assertEqual(batch.discover(raw), cmd_discover(self.root, raw))
            for ref, status in read_cases:
                with self.subTest(read=(ref, status)):
                    self.assertEqual(batch.read(ref, status=status), cmd_read(self.root, ref, status=status))

    def test_batch_errors_match_standalone(self):
        pairs = [
            (
                "alias_ambiguous",
                lambda batch: batch.read("shared-alias", status="draft"),
                lambda: cmd_read(self.root, "shared-alias", status="draft"),
            ),
            (
                "not_found_id",
                lambda batch: batch.read("missing-card", status="draft"),
                lambda: cmd_read(self.root, "missing-card", status="draft"),
            ),
            (
                "not_found_status",
                lambda batch: batch.read(self.alpha_id),
                lambda: cmd_read(self.root, self.alpha_id),
            ),
            (
                "snapshot_changed",
                lambda batch: batch.read(self.alpha_id, status="draft", expect_sha256="0" * 64),
                lambda: cmd_read(self.root, self.alpha_id, status="draft", expect_sha256="0" * 64),
            ),
            (
                "unknown_status",
                lambda batch: batch.read(self.alpha_id, status="nope"),
                lambda: cmd_read(self.root, self.alpha_id, status="nope"),
            ),
            (
                "unknown_platform",
                lambda batch: batch.search({"query": "Alpha", "status": "draft", "platform": "nope"}),
                lambda: cmd_search(self.root, {"query": "Alpha", "status": "draft", "platform": "nope"}),
            ),
            (
                "empty_query",
                lambda batch: batch.search({"status": "draft"}),
                lambda: cmd_search(self.root, {"status": "draft"}),
            ),
        ]
        with QueryBatch(self.root) as batch:
            for name, batch_call, standalone_call in pairs:
                with self.subTest(error=name):
                    self.assertEqual(_error(lambda: batch_call(batch)), _error(standalone_call))

    def test_batch_validates_once_and_reuses_loaded_data(self):
        original = Q.open_valid_index
        calls = []

        def counting(root):
            calls.append(root)
            return original(root)

        Q.open_valid_index = counting
        try:
            with QueryBatch(self.root) as batch:
                self.assertEqual(len(calls), 1)
                statements = []
                batch._con.set_trace_callback(statements.append)
                batch.search({"query": "Alpha", "status": "draft"})
                batch.search({"query": "显存", "status": "stable", "platform": "c500"})
                batch.discover({"status": "stable"})
                self.assertEqual(statements, [])
                self.assertEqual(len(calls), 1)
            self.assertEqual(len(calls), 2)
        finally:
            Q.open_valid_index = original

    def test_stale_index_rejected_before_batch(self):
        root = self._minimal_root()
        H.write_card(
            root, SOLO,
            H.base_card(title="Solo Guide Changed", description="Solo guide.", aliases=["solo-alias"]),
            "## 说明\n\nSolo 显存 已变化。\n",
        )
        with self.assertRaises(KnowledgeError) as ctx:
            QueryBatch(root)
        self.assertEqual(ctx.exception.code, "index_stale")

    def test_input_change_during_batch_fails_on_exit_and_closes_connection(self):
        root = self._minimal_root()
        captured = {}
        with self.assertRaises(KnowledgeError) as ctx:
            with QueryBatch(root) as batch:
                captured["con"] = batch._con
                self.assertEqual(batch.discover({"status": "draft"})["cards"], 1)
                card_path = root / SOLO
                card_path.write_text(card_path.read_text(encoding="utf-8") + "\n追加输入变化。\n", encoding="utf-8")
        self.assertEqual(ctx.exception.code, "index_stale")
        self.assertTrue(batch.closed)
        with self.assertRaises(sqlite3.ProgrammingError):
            captured["con"].execute("SELECT 1")

    def test_index_change_during_batch_fails_on_exit_and_closes_connection(self):
        root = self._minimal_root()
        captured = {}
        with self.assertRaises(KnowledgeError) as ctx:
            with QueryBatch(root) as batch:
                captured["con"] = batch._con
                tamper = sqlite3.connect(str(index_path(root)))
                try:
                    tamper.execute("UPDATE metadata SET value=? WHERE key='fingerprint'", ("0" * 64,))
                    tamper.commit()
                finally:
                    tamper.close()
        self.assertEqual(ctx.exception.code, "index_stale")
        self.assertTrue(batch.closed)
        with self.assertRaises(sqlite3.ProgrammingError):
            captured["con"].execute("SELECT 1")

    def test_body_error_closes_connection_without_masking(self):
        root = self._minimal_root()
        captured = {}
        with self.assertRaises(ValueError):
            with QueryBatch(root) as batch:
                captured["con"] = batch._con
                raise ValueError("batch body failed")
        self.assertTrue(batch.closed)
        with self.assertRaises(sqlite3.ProgrammingError):
            captured["con"].execute("SELECT 1")

    def test_explicit_close_is_idempotent_and_rejects_use(self):
        root = self._minimal_root()
        batch = QueryBatch(root)
        con = batch._con
        batch.close()
        batch.close()
        self.assertTrue(batch.closed)
        with self.assertRaises(sqlite3.ProgrammingError):
            con.execute("SELECT 1")
        with self.assertRaises(RuntimeError):
            batch.search({"query": "Solo", "status": "draft"})
        with self.assertRaises(RuntimeError):
            batch.discover({"status": "draft"})
        with self.assertRaises(RuntimeError):
            batch.read("inference/sglang/guides/solo-guide", status="draft")
        with self.assertRaises(RuntimeError):
            batch.verify()


if __name__ == "__main__":
    unittest.main()
