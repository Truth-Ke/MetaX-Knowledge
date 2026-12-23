#!/usr/bin/env python3
"""Render guided Chinese navigation into knowledge/**/index.md.

The hand-authored navigation (titles, intros, topic grouping, stable/draft
sections) comes from governance/registries/navigation.yaml. Managed navigation
lives between BEGIN/END MANAGED NAVIGATION comment markers; the generated
index block between BEGIN/END GENERATED INDEX markers stays owned by
`knowledge_ingest.py sync-indexes`. Everything outside those markers (root
frontmatter, human intros, appended notes, custom titles) is preserved.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from metax_knowledge.ingest import sync_indexes  # noqa: E402
from metax_knowledge.loader import (  # noqa: E402
    BEGIN_MARK,
    END_MARK,
    KnowledgeError,
    expected_index_text,
    index_dirs,
    load_repo,
    load_yaml_file,
    resolve_knowledge_root,
)

REGISTRY_REL = "governance/registries/navigation.yaml"
REGISTRY_SCHEMA = "metax-knowledge.navigation.v1"
NAV_BEGIN_MARK = "<!-- BEGIN MANAGED NAVIGATION -->"
NAV_END_MARK = "<!-- END MANAGED NAVIGATION -->"
FRONTMATTER_RE = re.compile(r"\A(---[ \t]*\r?\n.*?\r?\n---[ \t]*(?:\r?\n|$))", re.S)
STATUS_ORDER = ("stable", "draft", "deprecated")
DEFAULT_STATUS_LABELS = {"stable": "稳定版", "draft": "草稿", "deprecated": "已废弃"}
DIR_KEYS = {"title", "entry_summary", "intro", "topics"}
TOPIC_KEYS = {"title", "note", "cards", "dirs"}


def _registry_error(message: str, hint: str = "检查 governance/registries/navigation.yaml") -> KnowledgeError:
    return KnowledgeError("nav.registry", message, hint=hint)


def validate_navigation_registry(data) -> dict:
    if not isinstance(data, dict):
        raise _registry_error("navigation registry must be a mapping")
    unknown = sorted(set(data) - {"schema_version", "status_labels", "dir_titles", "directories"})
    if unknown:
        raise _registry_error(f"unknown top-level keys: {', '.join(unknown)}")
    if data.get("schema_version") != REGISTRY_SCHEMA:
        raise _registry_error(f"schema_version must be {REGISTRY_SCHEMA!r}")

    labels = dict(DEFAULT_STATUS_LABELS)
    raw_labels = data.get("status_labels") or {}
    if not isinstance(raw_labels, dict) or not all(
        isinstance(k, str) and isinstance(v, str) and k.strip() and v.strip() for k, v in raw_labels.items()
    ):
        raise _registry_error("status_labels must map non-empty strings to non-empty strings")
    labels.update(raw_labels)

    titles = data.get("dir_titles") or {}
    if not isinstance(titles, dict) or not all(
        isinstance(k, str) and isinstance(v, str) and k.strip() and v.strip() for k, v in titles.items()
    ):
        raise _registry_error("dir_titles must map non-empty strings to non-empty strings")

    dirs = data.get("directories") or {}
    if not isinstance(dirs, dict):
        raise _registry_error("directories must be a mapping")
    for key, cfg in dirs.items():
        if (
            not isinstance(key, str) or not key.strip() or key.startswith("/")
            or ".." in key.split("/") or "" in key.split("/")
        ):
            raise _registry_error(f"invalid directory key: {key!r}")
        if key != "knowledge" and key.startswith("knowledge/"):
            raise _registry_error(f"directory key {key!r} must be relative to knowledge/ (use 'knowledge' for the root)")
        if not isinstance(cfg, dict):
            raise _registry_error(f"directories.{key} must be a mapping")
        extra = sorted(set(cfg) - DIR_KEYS)
        if extra:
            raise _registry_error(f"directories.{key} has unknown keys: {', '.join(extra)}")
        if not isinstance(cfg.get("title"), str) or not cfg["title"].strip():
            raise _registry_error(f"directories.{key}.title must be a non-empty string")
        for field in ("entry_summary", "intro"):
            if field in cfg and (not isinstance(cfg[field], str) or not cfg[field].strip()):
                raise _registry_error(f"directories.{key}.{field} must be a non-empty string")
        topics = cfg.get("topics") or []
        if not isinstance(topics, list):
            raise _registry_error(f"directories.{key}.topics must be a list")
        seen_cards, seen_dirs = set(), set()
        for i, topic in enumerate(topics):
            where = f"directories.{key}.topics[{i}]"
            if not isinstance(topic, dict):
                raise _registry_error(f"{where} must be a mapping")
            extra = sorted(set(topic) - TOPIC_KEYS)
            if extra:
                raise _registry_error(f"{where} has unknown keys: {', '.join(extra)}")
            if not isinstance(topic.get("title"), str) or not topic["title"].strip():
                raise _registry_error(f"{where}.title must be a non-empty string")
            if "note" in topic and (not isinstance(topic["note"], str) or not topic["note"].strip()):
                raise _registry_error(f"{where}.note must be a non-empty string")
            cards = topic.get("cards") or []
            ref_dirs = topic.get("dirs") or []
            for field, values, seen in (("cards", cards, seen_cards), ("dirs", ref_dirs, seen_dirs)):
                if not isinstance(values, list) or not all(
                    isinstance(v, str) and v.strip() for v in values
                ):
                    raise _registry_error(f"{where}.{field} must be a list of non-empty strings")
                dupes = set()
                seen_here = set()
                for value in values:
                    if value in seen or value in seen_here:
                        dupes.add(value)
                    seen_here.add(value)
                if dupes:
                    raise _registry_error(
                        f"{where}.{field} repeats entries already used on this page: {', '.join(sorted(dupes))}"
                    )
                seen.update(values)
            if not cards and not ref_dirs:
                raise _registry_error(f"{where} must reference at least one card or directory")

    return {"status_labels": labels, "dir_titles": titles, "directories": dirs}


def load_navigation_registry(root: Path) -> dict:
    path = Path(root) / REGISTRY_REL
    if not path.is_file():
        raise KnowledgeError(
            "nav.registry_missing",
            f"missing {REGISTRY_REL}",
            hint="创建导航注册表，参见 docs/navigation.md",
        )
    return validate_navigation_registry(load_yaml_file(path))


def _rel_dir_for_key(key: str) -> str:
    return "knowledge" if key == "knowledge" else f"knowledge/{key}"


def _key_for_rel_dir(rel_dir: str) -> str:
    if rel_dir == "knowledge":
        return "knowledge"
    prefix = "knowledge/"
    if not rel_dir.startswith(prefix):
        raise KnowledgeError("nav.path", f"unexpected index directory: {rel_dir}")
    return rel_dir[len(prefix):]


def _parent_key(key: str) -> str | None:
    if key == "knowledge":
        return None
    if "/" not in key:
        return "knowledge"
    return key.rsplit("/", 1)[0]


def _basename(key: str) -> str:
    return "" if key == "knowledge" else key.rsplit("/", 1)[-1]


def _status_of(card: dict) -> str:
    return str(card["fm"].get("status") or "unknown")


def _md_text(value: str) -> str:
    return " ".join(str(value).splitlines()).replace("[", "\\[").replace("]", "\\]")


def _status_heading(status: str, labels: dict) -> str:
    return f"{labels.get(status, status)}（{status}）"


def _ordered_statuses(stats: dict) -> list[str]:
    present = [s for s in STATUS_ORDER if stats.get(s)]
    present.extend(sorted(s for s in stats if stats.get(s) and s not in STATUS_ORDER))
    return present


def _status_breakdown(stats: dict, labels: dict) -> str:
    parts = []
    for status in STATUS_ORDER:
        parts.append(f"{_status_heading(status, labels)}{stats.get(status, 0)} 张")
    for status in sorted(s for s in stats if s not in STATUS_ORDER and stats.get(s)):
        parts.append(f"{labels.get(status, status)}（{status}）{stats[status]} 张")
    return " · ".join(parts)


def _status_badge(stats: dict, labels: dict) -> str:
    parts = [f"{labels.get(s, s)} {stats[s]}" for s in _ordered_statuses(stats)]
    return " · ".join(parts) if parts else "无卡片"


def _dir_bucket(stats: dict) -> str:
    for status in STATUS_ORDER:
        if stats.get(status):
            return status
    extra = sorted(s for s in stats if stats.get(s))
    return extra[0] if extra else "unknown"


def _bucket_heading(bucket: str, labels: dict) -> str:
    if bucket == "stable":
        return f"含{_status_heading('stable', labels)}卡片"
    if bucket == "draft":
        return f"仅{_status_heading('draft', labels)}卡片"
    return f"仅{_status_heading(bucket, labels)}卡片"


class NavModel:
    def __init__(self, root: Path, repo, registry: dict):
        self.root = root
        self.repo = repo
        self.registry = registry
        self.labels = registry["status_labels"]
        self.dir_titles = registry["dir_titles"]
        self.directories = registry["directories"]

        self.cards_by_id = {c["id"]: c for c in repo.cards}
        self.direct_cards: dict[str, list[dict]] = defaultdict(list)
        for card in repo.cards:
            rel_dir = card["rel_path"].rsplit("/", 1)[0]
            self.direct_cards[_key_for_rel_dir(rel_dir)].append(card)
        for cards in self.direct_cards.values():
            cards.sort(key=lambda c: c["id"])

        self.keys = sorted(_key_for_rel_dir(d) for d in index_dirs(repo))
        self.key_set = set(self.keys)
        self.children: dict[str, list[str]] = defaultdict(list)
        for key in self.keys:
            parent = _parent_key(key)
            if parent is not None:
                self.children[parent].append(key)
        for key in self.children:
            self.children[key].sort()
        self._stats_cache: dict[str, Counter] = {}
        self.unresolved: list[dict] = []
        self.skipped_empty_topics: list[dict] = []

    def _tech_prefix_for(self, key: str) -> str:
        for segment in reversed(key.split("/")[:-1]):
            if segment == "vllm":
                return "vLLM"
            if segment == "sglang":
                return "SGLang"
        return ""

    def title_for(self, key: str) -> str:
        cfg = self.directories.get(key) or {}
        if cfg.get("title"):
            return cfg["title"]
        if key == "knowledge":
            return "知识库"
        base = _basename(key)
        label = self.dir_titles.get(base, base)
        prefix = self._tech_prefix_for(key)
        if prefix and not label.startswith(prefix):
            return f"{prefix} {label}"
        return label

    def entry_summary_for(self, key: str) -> str:
        cfg = self.directories.get(key) or {}
        if cfg.get("entry_summary"):
            return cfg["entry_summary"]
        if key not in self.directories:
            return "自动发现的子目录，待补充导航登记"
        return ""

    def intro_for(self, key: str) -> str:
        cfg = self.directories.get(key) or {}
        if cfg.get("intro"):
            return cfg["intro"].strip()
        if key == "knowledge":
            return (
                "本 Bundle 以领域、技术栈与 Profile 分层组织，入口只做导航，不替代卡片正文与来源。"
                "建议先按领域进入，再沿主题分组找到目标卡；引用前请用查询 CLI 读取卡片全文、来源与缺口。"
            )
        return (
            "本目录尚未在导航注册表中登记，以下条目由生成器按卡片元数据自动汇总；"
            "可在 `governance/registries/navigation.yaml` 补充中文标题、导语与主题分组。"
        )

    def stats_for(self, key: str) -> Counter:
        if key in self._stats_cache:
            return self._stats_cache[key]
        stats = Counter(_status_of(c) for c in self.direct_cards.get(key, []))
        for child in self.children.get(key, []):
            stats.update(self.stats_for(child))
        self._stats_cache[key] = stats
        return stats

    def _topic(self, title: str, *, note: str | None = None, cards: list[dict] | None = None, dirs: list[str] | None = None) -> dict:
        return {"title": title, "note": note, "cards": list(cards or []), "dirs": list(dirs or [])}

    def topics_for(self, key: str) -> list[dict]:
        cfg = self.directories.get(key) or {}
        curated = cfg.get("topics") or []
        covered_cards: set[str] = set()
        covered_dirs: set[str] = set()
        topics: list[dict] = []
        for i, topic in enumerate(curated):
            resolved_cards = []
            for cid in topic.get("cards") or []:
                card = self.cards_by_id.get(cid)
                if card is None:
                    self.unresolved.append({"directory": key, "kind": "card", "ref": cid, "topic": topic["title"]})
                    continue
                card_key = _key_for_rel_dir(card["rel_path"].rsplit("/", 1)[0])
                if card_key != key:
                    self.unresolved.append({
                        "directory": key, "kind": "card_not_direct", "ref": cid,
                        "actual_directory": card_key, "topic": topic["title"],
                    })
                    continue
                resolved_cards.append(card)
                covered_cards.add(cid)
            resolved_dirs = []
            for dref in topic.get("dirs") or []:
                if dref not in self.key_set or _parent_key(dref) != key:
                    self.unresolved.append({"directory": key, "kind": "dir", "ref": dref, "topic": topic["title"]})
                    continue
                resolved_dirs.append(dref)
                covered_dirs.add(dref)
            if not resolved_cards and not resolved_dirs:
                self.skipped_empty_topics.append({"directory": key, "index": i, "title": topic["title"]})
                continue
            topics.append(self._topic(topic["title"], note=topic.get("note"), cards=resolved_cards, dirs=resolved_dirs))

        extra_cards = [c for c in self.direct_cards.get(key, []) if c["id"] not in covered_cards]
        extra_dirs = [d for d in self.children.get(key, []) if d not in covered_dirs]
        auto_named = bool(curated)
        if extra_cards:
            topics.append(self._topic(
                "新增或未归类卡片" if auto_named else "目录直属卡片",
                cards=extra_cards,
            ))
        if extra_dirs:
            topics.append(self._topic(
                "自动发现的子主题" if auto_named else "子主题",
                dirs=extra_dirs,
            ))
        return topics

    def _render_card_entries(self, cards: list[dict]) -> list[str]:
        grouped: dict[str, list[dict]] = defaultdict(list)
        for card in cards:
            grouped[_status_of(card)].append(card)
        order = [s for s in STATUS_ORDER if grouped.get(s)]
        order.extend(sorted(s for s in grouped if s not in STATUS_ORDER))
        blocks = []
        for status in order:
            lines = [f"#### {_status_heading(status, self.labels)}"]
            for card in grouped[status]:
                fname = card["rel_path"].rsplit("/", 1)[1]
                lines.append(f"- [{_md_text(card['fm']['title'])}]({fname})")
            blocks.append("\n".join(lines))
        return blocks

    def _dir_entry_line(self, key: str) -> str:
        title = _md_text(self.title_for(key))
        summary = self.entry_summary_for(key)
        badge = f"共 {sum(self.stats_for(key).values())} 张：{_status_badge(self.stats_for(key), self.labels)}"
        link = f"[{title}]({_basename(key)}/index.md)"
        if summary:
            return f"- {link} — {summary}（{badge}）"
        return f"- {link}（{badge}）"

    def _render_dir_entries(self, dirs: list[str]) -> list[str]:
        buckets: dict[str, list[str]] = defaultdict(list)
        for key in dirs:
            buckets[_dir_bucket(self.stats_for(key))].append(key)
        order = [s for s in STATUS_ORDER if buckets.get(s)]
        order.extend(sorted(s for s in buckets if s not in STATUS_ORDER))
        blocks = []
        if len(order) <= 1:
            blocks.append("\n".join(self._dir_entry_line(d) for d in dirs))
        else:
            for bucket in order:
                lines = [f"#### {_bucket_heading(bucket, self.labels)}"]
                lines.extend(self._dir_entry_line(d) for d in buckets[bucket])
                blocks.append("\n".join(lines))
        return blocks

    def render_topics(self, key: str) -> list[str]:
        sections = []
        for topic in self.topics_for(key):
            blocks = [f"### {topic['title']}"]
            if topic["note"]:
                blocks.append(topic["note"])
            if topic["dirs"]:
                blocks.extend(self._render_dir_entries(topic["dirs"]))
            if topic["cards"]:
                blocks.extend(self._render_card_entries(topic["cards"]))
            sections.append("\n\n".join(blocks))
        return sections

    def _root_status_section(self) -> str:
        stats = self.stats_for("knowledge")
        stable_cards = sorted(
            (c for c in self.repo.cards if _status_of(c) == "stable"),
            key=lambda c: c["id"],
        )
        lines = ["## 状态视图", ""]
        for status in STATUS_ORDER:
            count = stats.get(status, 0)
            label = _status_heading(status, self.labels)
            if status == "stable":
                tail = (
                    "独立审核通过的稳定版本。"
                    if count
                    else "当前无独立审核通过的 stable 卡片；新增 stable 卡片重新生成导航后会自动出现在下方速查。"
                )
            elif status == "draft":
                tail = "未经独立 stable 审核的草稿结论，引用时请核对来源、适用范围与未决条件。"
            else:
                tail = "仅保留历史导航，不作为推荐入口。"
            lines.append(f"- **{label}**：{count} 张。{tail}")
        for status in sorted(s for s in stats if s not in STATUS_ORDER and stats.get(s)):
            lines.append(f"- **{_status_heading(status, self.labels)}**：{stats[status]} 张。")
        if stable_cards:
            lines.extend(["", "### 稳定版卡片速查", ""])
            for card in stable_cards:
                rel_dir = card["rel_path"].rsplit("/", 1)[0]
                dir_key = _key_for_rel_dir(rel_dir)
                lines.append(
                    f"- [{_md_text(card['fm']['title'])}]({card['id']}.md) — {self.title_for(dir_key)}"
                )
        return "\n".join(lines)

    def render_managed(self, key: str) -> str:
        blocks = [self.intro_for(key)]
        if key == "knowledge":
            blocks.append(self._root_status_section())
        else:
            stats = self.stats_for(key)
            blocks.append(f"> 状态（含子目录）：{_status_breakdown(stats, self.labels)}。")
        topics = self.render_topics(key)
        if topics:
            blocks.append("## 主题导航")
            blocks.extend(topics)
        return f"{NAV_BEGIN_MARK}\n" + "\n\n".join(blocks) + f"\n{NAV_END_MARK}"

    def _bootstrap_head(self, key: str, head: str) -> str:
        """Preserve existing pre-generated content; only upgrade a loader auto H1 once."""
        match = FRONTMATTER_RE.match(head)
        frontmatter = match.group(1) if match else ""
        body = head[match.end():] if match else head
        if key == "knowledge" and not frontmatter and "okf_version" not in body:
            frontmatter = '---\nokf_version: "0.2"\n---\n'
        title = self.title_for(key)
        auto_title = "知识库" if key == "knowledge" else _basename(key)
        lines = body.splitlines(keepends=True)
        first = next((i for i, line in enumerate(lines) if line.strip()), None)
        if first is None:
            return frontmatter + f"# {title}\n\n"
        heading = re.match(r"^#[ \t]+(.+?)[ \t]*(?:\r?\n|\r)?$", lines[first])
        if heading:
            existing_title = heading.group(1).strip()
            if existing_title == auto_title and existing_title != title:
                eol = lines[first][len(lines[first].rstrip("\r\n")):] or "\n"
                lines[first] = f"# {title}{eol}"
        elif not re.search(r"(?m)^#[ \t]+\S", body):
            lines.insert(first, f"# {title}\n\n")
        return frontmatter + "".join(lines)

    def compose_page(self, key: str, existing: str, fresh_generated: str) -> str:
        """Update only the managed nav and generated block; preserve all other text."""
        rel = f"{_rel_dir_for_key(key)}/index.md"
        if existing.count(BEGIN_MARK) != 1 or existing.count(END_MARK) != 1:
            raise KnowledgeError("nav.markers", rel, hint="保留 BEGIN/END GENERATED INDEX 标记")
        gen_start = existing.find(BEGIN_MARK)
        gen_end = existing.find(END_MARK, gen_start)
        if gen_end < gen_start:
            raise KnowledgeError("nav.markers", rel, hint="保留 BEGIN/END GENERATED INDEX 标记顺序")
        gen_end += len(END_MARK)

        nav_begin_count = existing.count(NAV_BEGIN_MARK)
        nav_end_count = existing.count(NAV_END_MARK)
        managed = self.render_managed(key)
        if nav_begin_count == 0 and nav_end_count == 0:
            head = self._bootstrap_head(key, existing[:gen_start])
            post = existing[gen_end:]
            if not head or head.endswith("\n\n"):
                lead = ""
            elif head.endswith("\n"):
                lead = "\n"
            else:
                lead = "\n\n"
            return head + lead + managed + "\n\n" + fresh_generated + post
        if nav_begin_count != 1 or nav_end_count != 1:
            raise KnowledgeError("nav.markers", rel, hint="保留单个 BEGIN/END MANAGED NAVIGATION 标记")
        nav_start = existing.find(NAV_BEGIN_MARK)
        nav_end = existing.find(NAV_END_MARK, nav_start)
        if nav_end < nav_start:
            raise KnowledgeError("nav.markers", rel, hint="保留 BEGIN/END MANAGED NAVIGATION 标记顺序")
        nav_end += len(NAV_END_MARK)
        if not (nav_end <= gen_start or nav_start >= gen_end):
            raise KnowledgeError("nav.markers", rel, hint="MANAGED NAVIGATION 与 GENERATED INDEX 区块不能重叠")
        edits = sorted(
            [(nav_start, nav_end, managed), (gen_start, gen_end, fresh_generated)],
            key=lambda edit: edit[0],
            reverse=True,
        )
        out = existing
        for start, end, replacement in edits:
            out = out[:start] + replacement + out[end:]
        return out


def _generated_block(repo, rel_dir: str) -> str:
    expected = expected_index_text(repo, rel_dir)
    start = expected.find(BEGIN_MARK)
    end = expected.find(END_MARK, start)
    if start < 0 or end < 0:
        raise KnowledgeError("nav.markers", f"{rel_dir}/index.md", hint="保留 BEGIN/END GENERATED INDEX 标记")
    return expected[start:end + len(END_MARK)]


def build_texts(root: Path) -> tuple[dict[str, str], dict]:
    root = Path(root).resolve()
    repo = load_repo(root)
    registry = load_navigation_registry(root)
    model = NavModel(root, repo, registry)
    texts: dict[str, str] = {}
    for key in model.keys:
        rel_dir = _rel_dir_for_key(key)
        block = _generated_block(repo, rel_dir)
        idx = root / rel_dir / "index.md"
        existing = idx.read_text(encoding="utf-8") if idx.exists() else expected_index_text(repo, rel_dir)
        texts[rel_dir] = model.compose_page(key, existing, block)
    report = {
        "schema_version": "metax-knowledge.navigation-report.v1",
        "registry": REGISTRY_REL,
        "directories": len(model.keys),
        "cards": len(repo.cards),
        "unresolved_refs": model.unresolved,
        "skipped_empty_topics": model.skipped_empty_topics,
        "status_counts": dict(Counter(_status_of(c) for c in repo.cards)),
    }
    return texts, report


def build_navigation(root: Path | str, *, check: bool = False) -> dict:
    root = Path(root).resolve()
    sync_result = None
    if not check:
        load_navigation_registry(root)  # fail fast before touching any index file
        sync_result = sync_indexes(root, check=False)
        if sync_result.get("errors"):
            first = sync_result["errors"][0]
            raise KnowledgeError(
                first["code"],
                f"{first['path']}: {first['message']}",
                hint=first.get("hint", ""),
            )
    texts, report = build_texts(root)
    changed, missing, created = [], [], []
    for rel_dir, new_text in sorted(texts.items()):
        idx = root / rel_dir / "index.md"
        if not idx.exists():
            if check:
                missing.append(f"{rel_dir}/index.md")
                continue
            idx.parent.mkdir(parents=True, exist_ok=True)
            idx.write_text(new_text, encoding="utf-8")
            created.append(f"{rel_dir}/index.md")
            continue
        old_text = idx.read_text(encoding="utf-8")
        if old_text != new_text:
            changed.append(f"{rel_dir}/index.md")
            if not check:
                idx.write_text(new_text, encoding="utf-8")
    if check:
        ok = not changed and not missing and not report["unresolved_refs"]
    else:
        ok = not missing and not report["unresolved_refs"]
    report.update({
        "ok": ok,
        "check": check,
        "changed": changed,
        "missing": missing,
        "created": created,
        "sync": sync_result,
    })
    return report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Render guided navigation into knowledge indexes")
    parser.add_argument("--knowledge-root", default=None)
    parser.add_argument("--check", action="store_true", help="只检查是否需要更新，不写文件")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        root, source = resolve_knowledge_root(args.knowledge_root)
        report = build_navigation(root, check=args.check)
        report["root"] = str(root)
        report["root_source"] = source
        if args.json:
            print(json.dumps(report, ensure_ascii=False, sort_keys=True))
        else:
            action = "check" if args.check else "updated"
            print(
                f"navigation {action}: ok={report['ok']} changed={len(report['changed'])} "
                f"missing={len(report['missing'])} unresolved={len(report['unresolved_refs'])} "
                f"dirs={report['directories']} cards={report['cards']}"
            )
        return 0 if report["ok"] else 1
    except KnowledgeError as exc:
        if args.json:
            print(json.dumps({"ok": False, "error": exc.as_dict()}, ensure_ascii=False, sort_keys=True))
        else:
            print(f"ERROR {exc.code}: {exc.message}" + (f" ({exc.hint})" if exc.hint else ""), file=sys.stderr)
        return exc.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
