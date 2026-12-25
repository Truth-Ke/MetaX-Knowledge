"""Strict YAML/schema loading, repository model, digest, links, navigation."""

from __future__ import annotations

import hashlib
import json
import os
import re
from collections import defaultdict
from pathlib import Path

import yaml

from .vendors import default_vendor_registry

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_VERSION = "metax-knowledge.cli.v1"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SHA40_RE = re.compile(r"[0-9a-f]{40}")
TOKENIZER_VERSION = "metax-token-v2"
# Reviewer/actor identity: canonical human:<id>, process:<id> (e.g.
# process:codex-source-review), or producer/version.  Bare tokens are not
# valid actor identities.  Never infer or rewrite one form into another.
ACTOR_RE = re.compile(
    r"^(?:human:[A-Za-z0-9][A-Za-z0-9_.-]*|process:[A-Za-z0-9][A-Za-z0-9_.-]*|"
    r"[A-Za-z0-9][A-Za-z0-9_.-]*/[A-Za-z0-9][A-Za-z0-9_.-]*)$"
)


def valid_actor(actor) -> bool:
    return isinstance(actor, str) and bool(ACTOR_RE.fullmatch(actor))


GIT_HOOK_ENV_VARS = (
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR", "GIT_PREFIX",
    "GIT_NAMESPACE", "GIT_CEILING_DIRECTORIES", "GIT_DISCOVERY_ACROSS_FILESYSTEM",
)


def clean_git_env(base: dict | None = None) -> dict:
    """Return an environment stripped of hook-injected Git repository overrides."""
    env = dict(os.environ if base is None else base)
    for key in GIT_HOOK_ENV_VARS:
        env.pop(key, None)
    return env


class KnowledgeError(Exception):
    def __init__(self, code: str, message: str, *, hint: str = "", exit_code: int = 2, details=None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.hint = hint
        self.exit_code = exit_code
        self.details = details or {}

    def as_dict(self):
        d = {"code": self.code, "message": self.message, "hint": self.hint}
        if self.details:
            d["details"] = self.details
        return d


class DuplicateKeyError(ValueError):
    pass


class UnquotedTimestampError(ValueError):
    pass


class StrictLoader(getattr(yaml, "CSafeLoader", yaml.SafeLoader)):
    pass


def _construct_mapping(loader, node, deep=False):
    loader.flatten_mapping(node)
    seen = set()
    out = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in seen:
            raise DuplicateKeyError(f"duplicate YAML key: {key!r}")
        seen.add(key)
        out[key] = loader.construct_object(value_node, deep=deep)
    return out


def _reject_timestamp(loader, node):
    raise UnquotedTimestampError(
        f"unquoted timestamp at line {node.start_mark.line + 1}; date/time strings must be quoted"
    )


StrictLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping
)
StrictLoader.add_constructor("tag:yaml.org,2002:timestamp", _reject_timestamp)


def load_yaml_text(text: str, source: str = "") -> object:
    try:
        return yaml.load(text, Loader=StrictLoader)
    except (DuplicateKeyError, UnquotedTimestampError) as exc:
        raise KnowledgeError("yaml.invalid", f"{source}: {exc}", hint="修复 YAML 语法（重复键/日期引号）") from exc
    except yaml.YAMLError as exc:
        raise KnowledgeError("yaml.invalid", f"{source}: {exc}", hint="修复 YAML 语法") from exc


def load_yaml_file(path: Path) -> object:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise KnowledgeError("file.unreadable", f"{path}: {exc}", hint="检查文件是否存在及权限", exit_code=3) from exc
    return load_yaml_text(text, str(path))


def validate_schema(instance, schema, path: str = "$") -> list[dict]:
    errs = []

    def add(code, field, msg, hint):
        errs.append({"code": code, "path": path, "field": field, "message": msg, "hint": hint})

    if schema is True or schema == {}:
        return errs
    if "oneOf" in schema:
        ok = any(not validate_schema(instance, sub, path) for sub in schema["oneOf"])
        if not ok:
            add("schema.type", "", f"value does not match any allowed shape", "检查字段类型")
        return errs
    typ = schema.get("type")
    if typ is not None:
        types = typ if isinstance(typ, list) else [typ]

        def is_type(t):
            if t == "object":
                return isinstance(instance, dict)
            if t == "array":
                return isinstance(instance, list)
            if t == "string":
                return isinstance(instance, str)
            if t == "integer":
                return isinstance(instance, int) and not isinstance(instance, bool)
            if t == "number":
                return isinstance(instance, (int, float)) and not isinstance(instance, bool)
            if t == "boolean":
                return isinstance(instance, bool)
            if t == "null":
                return instance is None
            return True

        if not any(is_type(t) for t in types):
            add("schema.type", "", f"expected {typ}, got {type(instance).__name__}", "检查字段类型")
            return errs
    if "enum" in schema and instance not in schema["enum"]:
        add("schema.enum", "", f"value {instance!r} not in {schema['enum']}", "使用受控词表中的值")
    if isinstance(instance, str):
        if "pattern" in schema and not re.search(schema["pattern"], instance):
            add("schema.pattern", "", f"value {instance!r} does not match {schema['pattern']}", "检查格式/引号")
        if "minLength" in schema and len(instance) < schema["minLength"]:
            add("schema.min_length", "", "string shorter than minLength", "补充内容")
    if isinstance(instance, list):
        if "minItems" in schema and len(instance) < schema["minItems"]:
            add("schema.min_items", "", f"expected at least {schema['minItems']} items", "补充数组项")
        if "maxItems" in schema and len(instance) > schema["maxItems"]:
            add("schema.max_items", "", f"expected at most {schema['maxItems']} items", "减少数组项")
        if "items" in schema:
            for i, item in enumerate(instance):
                errs.extend(validate_schema(item, schema["items"], f"{path}[{i}]"))
    if isinstance(instance, dict):
        props = schema.get("properties", {})
        for req in schema.get("required", []):
            if req not in instance:
                add("schema.required", req, f"missing required field {req!r}", "补全必填字段")
        addl = schema.get("additionalProperties", True)
        for key, val in instance.items():
            if key in props:
                for e in validate_schema(val, props[key], f"{path}.{key}"):
                    e["field"] = f"{key}.{e['field']}" if e["field"] else key
                    errs.append(e)
            elif addl is False:
                add("schema.unknown_field", key, f"unknown field {key!r}", "删除未知字段或通过治理变更登记")
            elif isinstance(addl, dict):
                errs.extend(validate_schema(val, addl, f"{path}.{key}"))
    return errs


def split_frontmatter(text: str, source: str = "") -> tuple[dict, str]:
    if not text.startswith("---"):
        raise KnowledgeError("frontmatter.missing", f"{source}: missing YAML frontmatter", hint="在文件开头添加 --- frontmatter")
    m = re.match(r"^---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", text, re.S)
    if not m:
        raise KnowledgeError("frontmatter.invalid", f"{source}: malformed frontmatter", hint="检查 --- 分隔符")
    data = load_yaml_text(m.group(1), source)
    if not isinstance(data, dict):
        raise KnowledgeError("frontmatter.invalid", f"{source}: frontmatter must be a mapping", hint="使用 YAML 映射")
    body = text[m.end() :]
    return data, body


def canonical_json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_governance(root: Path) -> dict:
    base = root / "governance"
    profiles = yaml.safe_load((base / "profiles" / "cards.yaml").read_text(encoding="utf-8"))["profiles"]
    routes = yaml.safe_load((base / "registries" / "routes.yaml").read_text(encoding="utf-8"))["routes"]
    values = yaml.safe_load((base / "registries" / "values.yaml").read_text(encoding="utf-8"))
    vendors_path = base / "registries" / "vendors.yaml"
    if vendors_path.is_file():
        vendors = yaml.safe_load(vendors_path.read_text(encoding="utf-8")) or {}
        if not isinstance(vendors, dict) or not isinstance(vendors.get("vendors"), dict):
            raise KnowledgeError("governance.vendors", "governance/registries/vendors.yaml vendors must be a mapping", hint="修复受控厂商注册表")
    else:
        vendors = default_vendor_registry(values if isinstance(values, dict) else {})
    tags_path = base / "registries" / "tags.yaml"
    tags = {}
    if tags_path.is_file():
        tags_data = yaml.safe_load(tags_path.read_text(encoding="utf-8")) or {}
        tags = tags_data.get("tags") or {}
        if not isinstance(tags, dict):
            raise KnowledgeError("governance.tags", "governance/registries/tags.yaml tags must be a mapping", hint="修复受控标签注册表")
    schemas = {
        p.stem.replace(".schema", ""): json.loads(p.read_text(encoding="utf-8"))
        for p in sorted((base / "schemas").glob("*.json"))
    }
    return {"profiles": profiles, "routes": routes, "values": values, "vendors": vendors, "tags": tags, "schemas": schemas}


def route_for_rel(rel: str, gov: dict) -> dict | None:
    """Return route/ID info for knowledge/<...>.md or None for index/navigation."""
    if not rel.startswith("knowledge/"):
        raise KnowledgeError("path.outside_knowledge", rel, hint="卡片必须在 knowledge/ 下")
    if rel.endswith("/index.md") or rel == "knowledge/index.md":
        return None
    if not rel.endswith(".md"):
        raise KnowledgeError("path.extension", rel, hint="知识卡必须为 .md")
    parts = rel.split("/")
    if len(parts) < 5:
        raise KnowledgeError("path.too_shallow", rel, hint="路径需为 knowledge/<domain>/<technology>/<profile>/.../<slug>.md")
    domain, technology, profile = parts[1], parts[2], parts[3]
    matched = [
        r for r in gov["routes"]
        if r["domain"] == domain and r["technology"] == technology and profile in r["profiles"]
    ]
    if not matched:
        raise KnowledgeError("path.route", rel, hint=f"非法 domain/technology/profile 组合：{domain}/{technology}/{profile}")
    if profile not in gov["profiles"]:
        raise KnowledgeError("path.profile", rel, hint=f"未登记 Profile：{profile}")
    okf_type = gov["profiles"][profile]["okf_type"]
    concept_id = rel[len("knowledge/") : -3]
    return {
        "domain": domain,
        "technology": technology,
        "profile": profile,
        "okf_type": okf_type,
        "id": concept_id,
    }


def normalize_platforms(value) -> list[str] | str:
    if isinstance(value, str):
        return value
    return list(value) if isinstance(value, list) else [str(value)]


def platform_values(value) -> set[str]:
    if isinstance(value, str):
        return {value}
    return {str(v) for v in value}


def normalize_branch(value: str, gov: dict) -> str:
    branches = gov["values"].get("branches") or {}
    if value in branches:
        return value
    for key, aliases in branches.items():
        if value in (aliases or []):
            return key
    raise KnowledgeError("arg.unknown_branch", f"unknown branch: {value}", hint=f"已登记分支：{', '.join(sorted(branches))}", exit_code=2)


def normalize_status(value: str) -> str:
    if value not in ("draft", "stable", "deprecated", "all"):
        raise KnowledgeError("arg.unknown_status", f"unknown status: {value}", hint="可用：draft、stable、deprecated、all", exit_code=2)
    return value

def find_project_config(start: Path | str | None = None) -> Path | None:
    cur = Path(start or Path.cwd()).resolve()
    for d in (cur, *cur.parents):
        cfg = d / ".metax-knowledge" / "config.json"
        if cfg.is_file():
            return cfg
    return None


def resolve_knowledge_root(explicit: str | None = None, cwd: Path | str | None = None) -> tuple[Path, str]:
    """Resolve knowledge root: explicit flag > project config > env > script checkout."""
    if explicit:
        return Path(explicit).resolve(), "explicit"
    cfg = find_project_config(cwd)
    if cfg:
        try:
            data = json.loads(cfg.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise KnowledgeError("root.config_invalid", f"invalid project config {cfg}: {exc}", hint="重新运行 install.sh 或修复 .metax-knowledge/config.json", exit_code=3) from exc
        raw = data.get("knowledge_root") if isinstance(data, dict) else None
        if not isinstance(raw, str) or not raw.strip():
            raise KnowledgeError("root.config_invalid", f"project config {cfg} has no knowledge_root", hint="重新运行 install.sh 或修复配置", exit_code=3)
        root = Path(raw).expanduser().resolve()
        if not (root / "knowledge").is_dir() or not (root / "scripts" / "knowledge_query.py").is_file():
            raise KnowledgeError("root.not_found", f"project config points to unavailable knowledge root: {root}", hint="知识仓可能已移动或删除；从新位置重新运行 install.sh，或显式传 --knowledge-root", exit_code=3)
        return root, "project"
    env = os.environ.get("METAX_KNOWLEDGE_ROOT")
    if env:
        return Path(env).resolve(), "env"
    return REPO_ROOT, "script"




def card_digest(repo, card: dict) -> str:
    """Normalized digest per Plan 5.2; excludes status and verified."""
    fm = {k: v for k, v in card["fm"].items() if k not in ("status", "verified")}
    snapshots = {}
    observations = {}
    for src in card["fm"].get("sources") or []:
        key = src["key"]
        if src.get("snapshot"):
            snap = repo.snapshots.get(src["snapshot"])
            snap_data = getattr(snap, "data", snap.get("data") if isinstance(snap, dict) else None) if snap else None
            snapshots[key] = {
                "snapshot": src["snapshot"],
                "digest": sha256_text(canonical_json(snap_data)) if snap_data is not None else None,
            }
        if src.get("observation"):
            obs = repo.observations.get(src["observation"])
            obs_data = getattr(obs, "data", obs.get("data") if isinstance(obs, dict) else None) if obs else None
            observations[key] = {
                "observation": src["observation"],
                "digest": sha256_text(canonical_json(obs_data)) if obs_data is not None else None,
            }
    body = card["body"].replace("\r\n", "\n").replace("\r", "\n")
    payload = {
        "id": card["id"],
        "body": body,
        "frontmatter": fm,
        "snapshots": snapshots,
        "observations": observations,
    }
    return sha256_text(canonical_json(payload))


def workflow_stage(card: dict) -> str:
    """Lifecycle stage is the card's actual status; review happens in PRs."""
    return card["fm"].get("status")


def parse_links(body: str) -> list[dict]:
    """Extract markdown links excluding fenced code, inline code, images, sources/external."""
    lines = []
    in_fence = False
    fence = None
    for line in body.splitlines():
        m = re.match(r"^\s*(```+|~~~+)", line)
        if m:
            tok = m.group(1)[0]
            if not in_fence:
                in_fence, fence = True, tok
            elif tok == fence:
                in_fence, fence = False, None
            continue
        if not in_fence:
            line = re.sub(r"`[^`]*`", "", line)
            line = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", line)
            lines.append(line)
    text = "\n".join(lines)
    links = []
    for m in re.finditer(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", text):
        label, target = m.group(1), m.group(2)
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
            continue
        if target.startswith("#"):
            continue
        path_part, _, fragment = target.partition("#")
        if "sources/" in path_part:
            continue
        links.append({"label": label, "target": path_part, "fragment": fragment, "raw": target})
    return links


def resolve_link(card: dict, link: dict, path_to_id: dict, root: Path) -> dict:
    target_path = (root / card["rel_path"]).parent / link["target"]
    try:
        rel = target_path.resolve().relative_to((root / "knowledge").resolve()).as_posix()
    except ValueError:
        rel = None
    full_rel = f"knowledge/{rel}" if rel else None
    if full_rel and full_rel.endswith("/index.md"):
        return {"skip": True}
    target_id = path_to_id.get(full_rel)
    return {
        "target_path": full_rel,
        "target_id": target_id,
        "anchor": link["raw"],
        "label": link["label"],
    }


class Repo:
    pass


def _load_source_objects(root: Path) -> tuple[dict, dict, dict]:
    registries, snapshots, observations = {}, {}, {}

    def load_dir(dirname, prefix):
        out = {}
        d = root / "sources" / dirname
        if not d.exists():
            return out
        for p in sorted(d.glob("*.yaml")):
            data = load_yaml_file(p)
            out[p.stem] = {"id": p.stem, "path": p.relative_to(root).as_posix(), "data": data, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
        return out

    registries = load_dir("registry", "source")
    snapshots = load_dir("snapshots", "snapshot")
    observations = load_dir("observations", "observation")
    return registries, snapshots, observations


_REPO_CACHE: dict[tuple, Repo] = {}


def _repo_signature(root: Path) -> tuple:
    items = []
    for sub in ("knowledge", "sources", "governance"):
        d = root / sub
        if d.exists():
            for p in sorted(d.rglob("*")):
                if p.is_file():
                    try:
                        st = p.stat()
                    except OSError:
                        continue
                    items.append((p.relative_to(root).as_posix(), st.st_size, st.st_mtime_ns))
    return (str(root), tuple(items))


def load_repo(root: Path | str | None = None) -> Repo:
    root = Path(root or REPO_ROOT).resolve()
    sig = _repo_signature(root)
    cached = _REPO_CACHE.get(sig)
    if cached is not None:
        return cached
    gov = load_governance(root)
    registries, snapshots, observations = _load_source_objects(root)
    cards, card_errors = [], []
    knowledge = root / "knowledge"
    if knowledge.exists():
        for p in sorted(knowledge.rglob("*.md")):
            rel = p.relative_to(root).as_posix()
            if p.name == "index.md":
                continue
            try:
                route = route_for_rel(rel, gov)
            except KnowledgeError as exc:
                raise
            if route is None:
                continue
            fm, body = split_frontmatter(p.read_text(encoding="utf-8"), rel)
            errs = validate_schema(fm, gov["schemas"]["card"], rel)
            if errs:
                first = errs[0]
                raise KnowledgeError(first["code"], f"{rel}: {first['message']}", hint=first["hint"])
            if fm.get("type") != route["okf_type"]:
                raise KnowledgeError("path.type", rel, hint=f"路径 Profile 要求 type={route['okf_type']}，得到 {fm.get('type')}")
            card = {
                "id": route["id"],
                "rel_path": rel,
                "path": p,
                "fm": fm,
                "body": body,
                "body_lf": body.replace("\r\n", "\n").replace("\r", "\n"),
                "profile": route["profile"],
                "domain": route["domain"],
                "technology": route["technology"],
                "type": fm["type"],
                "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
            }
            cards.append(card)
    path_to_id = {c["rel_path"]: c["id"] for c in cards}
    repo = Repo()
    repo.root = root
    repo.gov = gov
    repo.sources = registries
    repo.snapshots = snapshots
    repo.observations = observations
    repo.cards = cards
    repo.cards_by_id = {c["id"]: c for c in cards}
    repo.path_to_id = path_to_id
    for card in cards:
        card["workflow_stage"] = workflow_stage(card)
        card["links"] = []
        for link in parse_links(card["body"]):
            resolved = resolve_link(card, link, path_to_id, root)
            if resolved.get("skip"):
                continue
            resolved["from"] = card["id"]
            card["links"].append(resolved)
    # aliases
    aliases = defaultdict(list)
    for card in cards:
        for alias in card["fm"].get("aliases") or []:
            if alias not in aliases[card["id"]]:
                aliases[alias].append(card["id"])
    repo.aliases = dict(aliases)
    if len(_REPO_CACHE) >= 8:
        _REPO_CACHE.pop(next(iter(_REPO_CACHE)))
    _REPO_CACHE[sig] = repo
    return repo


# ---------------- navigation ----------------

BEGIN_MARK = "<!-- BEGIN GENERATED INDEX -->"
END_MARK = "<!-- END GENERATED INDEX -->"


def _render_generated(repo: Repo, rel_dir: str) -> str:
    prefix = rel_dir.rstrip("/") + "/"
    cards_here = [c for c in repo.cards if c["rel_path"].rsplit("/", 1)[0] == rel_dir]
    dirs_here = sorted({
        c["rel_path"][len(prefix):].split("/", 1)[0]
        for c in repo.cards
        if c["rel_path"].startswith(prefix) and "/" in c["rel_path"][len(prefix):]
    })
    lines = [BEGIN_MARK, "## 子目录", ""]
    for d in dirs_here:
        lines.append(f"- [{d}]({d}/index.md)")
    if not dirs_here:
        lines.append("- （无）")
    lines += ["", "## 直属知识卡", ""]
    if cards_here:
        for c in sorted(cards_here, key=lambda x: x["id"]):
            fm = c["fm"]
            title = fm["title"].replace("\n", " ")
            desc = fm["description"].replace("\n", " ")
            fname = c["rel_path"].rsplit("/", 1)[1]
            lines.append(f"- [{title}]({fname}) — {desc} (`{c['id']}`, {fm['status']})")
    else:
        lines.append("- （无）")
    lines.append(END_MARK)
    return "\n".join(lines)


def expected_index_text(repo: Repo, rel_dir: str) -> str:
    path = repo.root / rel_dir / "index.md"
    generated = _render_generated(repo, rel_dir)
    if path.exists():
        text = path.read_text(encoding="utf-8")
        if BEGIN_MARK in text and END_MARK in text:
            pre = text.split(BEGIN_MARK, 1)[0]
            post = text.split(END_MARK, 1)[1]
            return pre + generated + post
        raise KnowledgeError("nav.markers", f"{rel_dir}/index.md", hint="保留 BEGIN/END GENERATED INDEX 标记")
    title = "知识库" if rel_dir == "knowledge" else rel_dir.rsplit("/", 1)[1]
    front = '---\nokf_version: "0.2"\n---\n' if rel_dir == "knowledge" else ""
    return f"{front}# {title}\n\n{generated}\n"


def index_dirs(repo: Repo) -> list[str]:
    dirs = {"knowledge"}
    for c in repo.cards:
        parts = c["rel_path"].split("/")[:-1]
        for i in range(1, len(parts) + 1):
            dirs.add("/".join(parts[:i]))
    # include directories that only have subdirectories
    expanded = set()
    for d in dirs:
        parts = d.split("/")
        for i in range(1, len(parts) + 1):
            expanded.add("/".join(parts[:i]))
    return sorted(expanded)


def intro_blocks(repo: Repo) -> dict:
    return {}
