"""Navigation registry, generator, link safety, and stable/draft separation tests."""

from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import helpers as H  # noqa: E402
from metax_knowledge.lint import lint_repo  # noqa: E402
from metax_knowledge.loader import (  # noqa: E402
    BEGIN_MARK,
    END_MARK,
    KnowledgeError,
    index_dirs,
    load_repo,
    resolve_knowledge_root,
)
from navigation import (  # noqa: E402
    NAV_BEGIN_MARK,
    NAV_END_MARK,
    load_navigation_registry,
    validate_navigation_registry,
)

LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def _links(text: str) -> list[str]:
    return [m.group(2) for m in LINK_RE.finditer(text)]


def _manual(text: str) -> str:
    assert BEGIN_MARK in text and END_MARK in text
    return text.split(BEGIN_MARK, 1)[0]


def _resolve_inside_knowledge(root: Path, index_path: Path, target: str) -> Path:
    assert not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target), target
    assert not target.startswith("#") and not target.startswith("/"), target
    dest = (index_path.parent / target.split("#", 1)[0]).resolve()
    dest.relative_to((root / "knowledge").resolve())
    return dest


STATUS_ORDER = ("stable", "draft", "deprecated")
STATUS_LABELS = {"stable": "稳定版", "draft": "草稿", "deprecated": "已废弃"}


def _cards_under(repo, rel_dir: str) -> list[dict]:
    prefix = f"knowledge/{rel_dir}/"
    return [c for c in repo.cards if c["rel_path"].startswith(prefix)]


def _status_counts(cards: list[dict]) -> Counter:
    return Counter(c["fm"]["status"] for c in cards)


def _status_breakdown(cards: list[dict]) -> str:
    counts = _status_counts(cards)
    parts = [
        f"{STATUS_LABELS[s]}（{s}）{counts.get(s, 0)} 张"
        for s in STATUS_ORDER
    ]
    parts += [
        f"{STATUS_LABELS.get(s, s)}（{s}）{counts[s]} 张"
        for s in sorted(s for s in counts if s not in STATUS_ORDER)
    ]
    return " · ".join(parts)


def _status_badge(cards: list[dict]) -> str:
    counts = _status_counts(cards)
    order = [s for s in STATUS_ORDER if counts.get(s)]
    order += sorted(s for s in counts if counts.get(s) and s not in STATUS_ORDER)
    parts = [f"{STATUS_LABELS.get(s, s)} {counts[s]}" for s in order]
    return " · ".join(parts) if parts else "无卡片"


def _dir_bucket(cards: list[dict]) -> str:
    counts = _status_counts(cards)
    for status in STATUS_ORDER:
        if counts.get(status):
            return status
    extra = sorted(s for s in counts if counts.get(s))
    return extra[0] if extra else "unknown"


def _bucket_heading(bucket: str) -> str:
    if bucket == "stable":
        return f"含{STATUS_LABELS['stable']}（stable）卡片"
    if bucket == "draft":
        return f"仅{STATUS_LABELS['draft']}（draft）卡片"
    return f"仅{STATUS_LABELS.get(bucket, bucket)}（{bucket}）卡片"


class NavigationTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.root = H.synthetic_repo(Path(self.td.name) / "repo")
        registry = {
            "schema_version": "metax-knowledge.navigation.v1",
            "status_labels": {"stable": "稳定版", "draft": "草稿", "deprecated": "已废弃"},
            "dir_titles": {
                "inference": "推理",
                "sglang": "SGLang 沐曦适配",
                "vllm": "vLLM 适配",
                "guides": "指南",
                "concepts": "概念",
                "attention": "注意力",
                "debugging": "调试排障",
                "shared": "通用推理机制",
            },
            "directories": {
                "knowledge": {
                    "title": "知识库",
                    "topics": [{"title": "按领域进入", "dirs": ["inference"]}],
                },
                "inference": {
                    "title": "推理",
                    "topics": [{"title": "推理目录", "dirs": ["inference/sglang", "inference/shared"]}],
                },
                "inference/sglang": {
                    "title": "SGLang 沐曦适配",
                    "topics": [{"title": "使用指南", "dirs": ["inference/sglang/guides"]}],
                },
                "inference/sglang/guides": {
                    "title": "使用指南（Guides）",
                    "topics": [{"title": "示例", "cards": ["inference/sglang/guides/sample-guide"]}],
                },
                "inference/shared": {
                    "title": "通用推理机制",
                    "topics": [{"title": "概念", "dirs": ["inference/shared/concepts"]}],
                },
                "inference/shared/concepts": {
                    "title": "推理核心概念",
                    "topics": [{"title": "注意力", "dirs": ["inference/shared/concepts/attention"]}],
                },
                "inference/shared/concepts/attention": {
                    "title": "注意力",
                    "topics": [{"title": "注意力算法", "cards": [
                        "inference/shared/concepts/attention/attention-algorithms"
                    ]}],
                },
            },
        }
        (self.root / "governance/registries/navigation.yaml").write_text(
            yaml.safe_dump(registry, allow_unicode=True, sort_keys=False), encoding="utf-8"
        )
        H.write_card(
            self.root,
            "knowledge/inference/shared/concepts/attention/attention-algorithms.md",
            H.base_card(type="Concept", title="注意力算法", description="最小导航测试卡"),
            "## 说明\n\nbody\n",
        )
        H.write_card(
            self.root,
            "knowledge/inference/sglang/guides/sample-guide.md",
            H.base_card(type="Guide", title="示例指南", description="最小导航测试卡"),
            "## 说明\n\nbody\n",
        )
        p = H.run_cli("navigation.py", self.root, ["--json"])
        assert p.returncode == 0, p.stdout + p.stderr

    def tearDown(self):
        self.td.cleanup()

    def run_nav(self, *args):
        return H.run_cli("navigation.py", self.root, list(args))

    def test_real_repo_navigation_check_and_idempotence(self):
        p = H.run_cli("navigation.py", H.ROOT, ["--check", "--json"])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        data = json.loads(p.stdout)
        self.assertTrue(data["ok"])
        self.assertEqual(data["changed"], [])
        self.assertEqual(data["missing"], [])
        self.assertEqual(data["unresolved_refs"], [])
        self.assertEqual(data["skipped_empty_topics"], [])
        self.assertEqual(data["cards"], len(load_repo(H.ROOT).cards))

        p = H.run_cli("knowledge_ingest.py", H.ROOT, ["sync-indexes", "--check", "--json"])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

        # Fresh copy: generating twice produces no changed files.
        p = self.run_nav("--json")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        first = json.loads(p.stdout)
        self.assertEqual(first["changed"], [])
        self.assertEqual(first["created"], [])
        p = self.run_nav("--json")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        second = json.loads(p.stdout)
        self.assertEqual(second["changed"], [])
        self.assertEqual(second["created"], [])
        p = self.run_nav("--check", "--json")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_manual_links_stay_inside_bundle_and_cover_all_cards(self):
        p = self.run_nav("--json")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        repo = load_repo(self.root)
        dirs = index_dirs(repo)
        card_paths = {(self.root / c["rel_path"]).resolve() for c in repo.cards}
        found_cards = set()
        found_indexes = set()
        for rel_dir in dirs:
            idx = self.root / rel_dir / "index.md"
            self.assertTrue(idx.exists(), rel_dir)
            text = idx.read_text(encoding="utf-8")
            self.assertEqual(text.count(BEGIN_MARK), 1, rel_dir)
            self.assertEqual(text.count(END_MARK), 1, rel_dir)
            self.assertEqual(text.count(NAV_BEGIN_MARK), 1, rel_dir)
            self.assertEqual(text.count(NAV_END_MARK), 1, rel_dir)
            self.assertLess(text.index(NAV_BEGIN_MARK), text.index(BEGIN_MARK), rel_dir)
            self.assertEqual(len(re.findall(r"(?m)^# .+$", text)), 1, rel_dir)
            manual = _manual(text)
            self.assertIn("## 主题导航", manual, rel_dir)
            for target in _links(manual):
                dest = _resolve_inside_knowledge(self.root, idx, target)
                self.assertTrue(dest.exists(), f"{idx}: {target}")
                if dest in card_paths:
                    found_cards.add(dest)
                if dest.name == "index.md":
                    found_indexes.add(dest)
            if rel_dir == "knowledge":
                self.assertIn('okf_version: "0.2"', text)
            else:
                self.assertNotIn("okf_version", text)
        # Every card is reachable from hand-authored topic navigation, not only the generated block.
        self.assertEqual(card_paths - found_cards, set())
        # Every subordinate index is linked from its parent's hand-authored navigation.
        all_indexes = {(self.root / d / "index.md").resolve() for d in dirs if d != "knowledge"}
        self.assertEqual(all_indexes - found_indexes, set())
        self.assertEqual(lint_repo(self.root), [])

    def test_sync_indexes_preserves_manual_topic_navigation(self):
        p = self.run_nav("--json")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        repo = load_repo(self.root)
        index_files = [self.root / d / "index.md" for d in index_dirs(repo)]
        before = {p: _manual(p.read_text(encoding="utf-8")) for p in index_files}

        # Add a new draft card directly in a curated directory, then run existing sync-indexes.
        H.write_card(
            self.root,
            "knowledge/inference/shared/concepts/sync-check-card.md",
            H.base_card(type="Concept", title="同步保留测试卡", description="用于验证人工导航保留"),
            "## 说明\n\nbody\n",
        )
        H.sync(self.root)
        for p in index_files:
            text = p.read_text(encoding="utf-8")
            self.assertEqual(_manual(text), before[p], p)
            self.assertIn(BEGIN_MARK, text)
            self.assertIn(END_MARK, text)
        concepts = (self.root / "knowledge/inference/shared/concepts/index.md").read_text(encoding="utf-8")
        generated = concepts.split(BEGIN_MARK, 1)[1].split(END_MARK, 1)[0]
        self.assertIn("sync-check-card.md", generated)

        # The generator then adds the new card to the hand-authored auto topic without touching the block.
        p = self.run_nav("--json")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        concepts = (self.root / "knowledge/inference/shared/concepts/index.md").read_text(encoding="utf-8")
        manual = _manual(concepts)
        self.assertIn("### 新增或未归类卡片", manual)
        self.assertIn("[同步保留测试卡](sync-check-card.md)", manual)
        self.assertEqual(
            H.run_cli("knowledge_ingest.py", self.root, ["sync-indexes", "--check", "--json"]).returncode, 0
        )

    def test_new_nested_stable_and_draft_cards_auto_discovery(self):
        stable_fm = H.base_card(
            type="Concept",
            title="新主题稳定卡",
            description="稳定测试卡",
            tags=["task.validation", "topic.precision"],
        )
        H.make_stable(
            self.root,
            "knowledge/inference/shared/concepts/stable-topic/new-stable.md",
            stable_fm,
            "## 说明\n\nbody\n",
        )
        H.write_card(
            self.root,
            "knowledge/inference/shared/concepts/new-direct.md",
            H.base_card(type="Concept", title="新直属草稿卡", description="直属草稿测试"),
            "## 说明\n\nbody\n",
        )
        H.write_card(
            self.root,
            "knowledge/inference/shared/concepts/draft-topic/new-draft.md",
            H.base_card(type="Concept", title="新嵌套草稿卡", description="嵌套草稿测试"),
            "## 说明\n\nbody\n",
        )
        repo = load_repo(self.root)
        expected_counts = _status_counts(repo.cards)
        p = self.run_nav("--json")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        data = json.loads(p.stdout)
        self.assertTrue(data["ok"])
        self.assertEqual(data["unresolved_refs"], [])
        self.assertEqual(data["skipped_empty_topics"], [])
        self.assertEqual(data["status_counts"], dict(expected_counts))
        self.assertEqual(data["cards"], sum(expected_counts.values()))

        # New nested stable directory: fallback page, stable section, link, and Chinese status line.
        stable_topic_cards = _cards_under(repo, "inference/shared/concepts/stable-topic")
        nested = (self.root / "knowledge/inference/shared/concepts/stable-topic/index.md").read_text(encoding="utf-8")
        self.assertIn("# stable-topic", nested)
        self.assertIn("尚未在导航注册表中登记", nested)
        self.assertIn("#### 稳定版（stable）\n- [新主题稳定卡](new-stable.md)", nested)
        self.assertNotIn("#### 草稿（draft）", nested)
        self.assertIn(f"> 状态（含子目录）：{_status_breakdown(stable_topic_cards)}。", nested)

        # New nested draft directory and direct draft card are auto-discovered/grouped.
        draft_topic_cards = _cards_under(repo, "inference/shared/concepts/draft-topic")
        draft_nested = (self.root / "knowledge/inference/shared/concepts/draft-topic/index.md").read_text(encoding="utf-8")
        self.assertIn("#### 草稿（draft）\n- [新嵌套草稿卡](new-draft.md)", draft_nested)
        self.assertIn(f"> 状态（含子目录）：{_status_breakdown(draft_topic_cards)}。", draft_nested)
        concepts_manual = _manual(
            (self.root / "knowledge/inference/shared/concepts/index.md").read_text(encoding="utf-8")
        )
        self.assertIn("### 新增或未归类卡片", concepts_manual)
        self.assertIn("[新直属草稿卡](new-direct.md)", concepts_manual)
        self.assertIn("### 自动发现的子主题", concepts_manual)
        self.assertIn("[stable-topic](stable-topic/index.md)", concepts_manual)
        self.assertIn("[draft-topic](draft-topic/index.md)", concepts_manual)
        concepts_cards = _cards_under(repo, "inference/shared/concepts")
        self.assertIn(f"> 状态（含子目录）：{_status_breakdown(concepts_cards)}。", concepts_manual)

        # Root separates statuses and auto-lists stable cards.
        root_text = (self.root / "knowledge/index.md").read_text(encoding="utf-8")
        self.assertIn("## 状态视图", root_text)
        self.assertIn(f"**稳定版（stable）**：{expected_counts.get('stable', 0)} 张", root_text)
        self.assertIn(f"**草稿（draft）**：{expected_counts.get('draft', 0)} 张", root_text)
        self.assertIn(f"**已废弃（deprecated）**：{expected_counts.get('deprecated', 0)} 张", root_text)
        self.assertIn("### 稳定版卡片速查", root_text)
        self.assertIn("(inference/shared/concepts/stable-topic/new-stable.md)", root_text)

        # Every level uses generated counts; domain bucket headings appear only
        # when root domains fall into more than one status bucket.
        registry = load_navigation_registry(self.root)
        root_dirs = [
            d
            for topic in registry["directories"]["knowledge"].get("topics", [])
            for d in topic.get("dirs", [])
        ]
        buckets: dict[str, list[str]] = {}
        for dom in root_dirs:
            cards = _cards_under(repo, dom)
            self.assertIn(f"（共 {len(cards)} 张：{_status_badge(cards)}）", root_text, dom)
            dom_text = (self.root / "knowledge" / dom / "index.md").read_text(encoding="utf-8")
            self.assertIn(f"> 状态（含子目录）：{_status_breakdown(cards)}。", dom_text, dom)
            buckets.setdefault(_dir_bucket(cards), []).append(dom)
        expected_headings = (
            {_bucket_heading(bucket) for bucket in buckets} if len(buckets) > 1 else set()
        )
        for bucket in set(STATUS_ORDER) | set(buckets):
            heading = f"#### {_bucket_heading(bucket)}"
            if _bucket_heading(bucket) in expected_headings:
                self.assertIn(heading, root_text)
            else:
                self.assertNotIn(heading, root_text)

        # New cards are valid repository content and both gates stay clean/idempotent.
        self.assertEqual(lint_repo(self.root), [])
        self.assertEqual(
            H.run_cli("knowledge_ingest.py", self.root, ["sync-indexes", "--check", "--json"]).returncode, 0
        )
        p = self.run_nav("--check", "--json")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(json.loads(p.stdout)["changed"], [])


    def test_human_intro_and_appended_text_preserved_and_check_read_only(self):
        page = self.root / "knowledge/inference/shared/concepts/index.md"
        original = page.read_text(encoding="utf-8")
        intro = "人工补充导语：请保留本段。"
        appended = "人工附录：请保留本段。"
        modified = original.replace("\n\n" + NAV_BEGIN_MARK, f"\n\n{intro}\n\n{NAV_BEGIN_MARK}", 1)
        self.assertNotEqual(modified, original)
        modified += f"\n{appended}\n"
        page.write_text(modified, encoding="utf-8")

        snapshot = {p: p.read_bytes() for p in (self.root / "knowledge").rglob("index.md")}
        p = self.run_nav("--check", "--json")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(json.loads(p.stdout)["changed"], [])
        self.assertEqual({p: p.read_bytes() for p in snapshot}, snapshot)
        p = self.run_nav("--json")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(json.loads(p.stdout)["changed"], [])
        self.assertEqual(page.read_text(encoding="utf-8"), modified)

        # A stale managed update must show up in --check without mutating any file.
        H.write_card(
            self.root,
            "knowledge/inference/shared/concepts/human-preserve.md",
            H.base_card(type="Concept", title="人工保留验证卡", description="验证人工内容保留"),
            "## 说明\n\nbody\n",
        )
        snapshot = {p: p.read_bytes() for p in (self.root / "knowledge").rglob("index.md")}
        p = self.run_nav("--check", "--json")
        self.assertNotEqual(p.returncode, 0)
        data = json.loads(p.stdout)
        self.assertIn("knowledge/inference/shared/concepts/index.md", data["changed"])
        self.assertEqual({p: p.read_bytes() for p in snapshot}, snapshot)

        p = self.run_nav("--json")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        text = page.read_text(encoding="utf-8")
        self.assertIn(intro, text)
        self.assertIn(appended, text)
        self.assertIn("[人工保留验证卡](human-preserve.md)", text)
        self.assertEqual(text.count(NAV_BEGIN_MARK), 1)
        self.assertEqual(text.count(NAV_END_MARK), 1)
        self.assertEqual(text.count(BEGIN_MARK), 1)
        self.assertEqual(text.count(END_MARK), 1)
        p = self.run_nav("--check", "--json")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(
            H.run_cli("knowledge_ingest.py", self.root, ["sync-indexes", "--check", "--json"]).returncode, 0
        )

    def test_bootstrap_old_format_root_frontmatter_and_dynamic_titles(self):
        def generated_block(path: Path) -> str:
            text = path.read_text(encoding="utf-8")
            start = text.index(BEGIN_MARK)
            end = text.index(END_MARK) + len(END_MARK)
            return text[start:end]

        root_page = self.root / "knowledge/index.md"
        inf_page = self.root / "knowledge/inference/index.md"
        guides_page = self.root / "knowledge/inference/sglang/guides/index.md"
        root_frontmatter = '---\nokf_version: "0.2"\ncustom_note: "保留"\n---\n'
        root_page.write_text(
            root_frontmatter + "# 知识库\n\n" + generated_block(root_page) + "\n", encoding="utf-8"
        )
        inf_page.write_text(
            "# inference\n\n人工引言：老页面导语。\n\n" + generated_block(inf_page) + "\n\n人工尾注：老页面后记。\n",
            encoding="utf-8",
        )
        guides_page.write_text("# guides\n\n" + generated_block(guides_page) + "\n", encoding="utf-8")

        snapshot = {p: p.read_bytes() for p in (self.root / "knowledge").rglob("index.md")}
        p = self.run_nav("--check", "--json")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("knowledge/inference/index.md", json.loads(p.stdout)["changed"])
        self.assertEqual({p: p.read_bytes() for p in snapshot}, snapshot)

        p = self.run_nav("--json")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        root_text = root_page.read_text(encoding="utf-8")
        self.assertTrue(root_text.startswith(root_frontmatter))
        self.assertIn("# 知识库", root_text)
        self.assertEqual(len(re.findall(r"(?m)^# .+$", root_text)), 1)
        self.assertIn(NAV_BEGIN_MARK, root_text)
        inf_text = inf_page.read_text(encoding="utf-8")
        self.assertIn("# 推理", inf_text)
        self.assertNotIn("# inference", inf_text)
        self.assertIn("人工引言：老页面导语。", inf_text)
        self.assertIn("人工尾注：老页面后记。", inf_text)
        self.assertEqual(len(re.findall(r"(?m)^# .+$", inf_text)), 1)
        self.assertLess(inf_text.index(NAV_BEGIN_MARK), inf_text.index(BEGIN_MARK))
        guides_text = guides_page.read_text(encoding="utf-8")
        self.assertIn("# 使用指南（Guides）", guides_text)
        self.assertNotIn("# guides", guides_text)
        self.assertEqual(len(re.findall(r"(?m)^# .+$", guides_text)), 1)
        p = self.run_nav("--check", "--json")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(json.loads(p.stdout)["changed"], [])

        # Dynamic vLLM / SGLang directories inherit friendly Chinese titles and computed counts.
        H.write_card(
            self.root,
            "knowledge/inference/vllm/guides/overview.md",
            H.base_card(type="Guide", title="vLLM 总览示例", description="动态 vLLM 指南"),
            "## 说明\n\nbody\n",
        )
        H.write_card(
            self.root,
            "knowledge/inference/sglang/concepts/attention/attention-note.md",
            H.base_card(type="Concept", title="SGLang 注意力示例", description="动态 SGLang 主题"),
            "## 说明\n\nbody\n",
        )
        H.write_card(
            self.root,
            "knowledge/inference/sglang/debugging/debug-note.md",
            H.base_card(type="Guide", title="SGLang 调试示例", description="动态 SGLang 调试"),
            "## 说明\n\nbody\n",
        )
        repo = load_repo(self.root)
        p = self.run_nav("--json")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        data = json.loads(p.stdout)
        self.assertEqual(data["unresolved_refs"], [])
        for rel, expected_title in (
            ("inference/vllm/index.md", "# vLLM 适配"),
            ("inference/vllm/guides/index.md", "# vLLM 指南"),
            ("inference/sglang/concepts/index.md", "# SGLang 概念"),
            ("inference/sglang/concepts/attention/index.md", "# SGLang 注意力"),
            ("inference/sglang/debugging/index.md", "# SGLang 调试排障"),
        ):
            text = (self.root / "knowledge" / rel).read_text(encoding="utf-8")
            self.assertIn(expected_title, text, rel)
            self.assertEqual(len(re.findall(r"(?m)^# .+$", text)), 1, rel)
            self.assertIn(NAV_BEGIN_MARK, text, rel)
            dir_key = rel[: -len("/index.md")]
            dir_counts = Counter(
                c["fm"]["status"]
                for c in repo.cards
                if c["rel_path"].startswith(f"knowledge/{dir_key}/")
            )
            self.assertIn(f"草稿（draft）{dir_counts.get('draft', 0)} 张", text, rel)
        inf_text = inf_page.read_text(encoding="utf-8")
        self.assertIn("[vLLM 适配](vllm/index.md)", inf_text)
        sglang_text = (self.root / "knowledge/inference/sglang/index.md").read_text(encoding="utf-8")
        self.assertIn("[SGLang 概念](concepts/index.md)", sglang_text)
        self.assertIn("[SGLang 调试排障](debugging/index.md)", sglang_text)
        self.assertEqual(lint_repo(self.root), [])
        self.assertEqual(
            H.run_cli("knowledge_ingest.py", self.root, ["sync-indexes", "--check", "--json"]).returncode, 0
        )
        p = self.run_nav("--check", "--json")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(json.loads(p.stdout)["changed"], [])

    def test_registry_validation_rejects_bad_shape_and_unresolved_refs(self):
        registry = load_navigation_registry(self.root)
        self.assertEqual(registry["status_labels"]["stable"], "稳定版")
        bad = {
            "schema_version": "metax-knowledge.navigation.v1",
            "directories": {
                "knowledge": {
                    "title": "知识库",
                    "topics": [
                        {"title": "重复", "cards": ["inference/shared/concepts/attention/attention-algorithms", "inference/shared/concepts/attention/attention-algorithms"]}
                    ],
                }
            },
        }
        with self.assertRaises(KnowledgeError) as ctx:
            validate_navigation_registry(bad)
        self.assertEqual(ctx.exception.code, "nav.registry")

        # An unknown reference is reported, not rendered as an empty link.
        path = self.root / "governance/registries/navigation.yaml"
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace(
            "      - inference/shared/concepts/attention/attention-algorithms\n",
            "      - inference/shared/concepts/attention/attention-algorithms\n      - inference/shared/concepts/attention/missing-card\n",
            1,
        ), encoding="utf-8")
        p = self.run_nav("--json")
        self.assertNotEqual(p.returncode, 0)
        data = json.loads(p.stdout)
        self.assertTrue(any(r["kind"] == "card" and r["ref"].endswith("missing-card") for r in data["unresolved_refs"]))
        concepts_manual = _manual(
            (self.root / "knowledge/inference/shared/concepts/attention/index.md").read_text(encoding="utf-8")
        )
        self.assertNotIn("missing-card", concepts_manual)


if __name__ == "__main__":
    unittest.main()
