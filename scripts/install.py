#!/usr/bin/env python3
"""Project installer for MetaX-Knowledge consumer/contributor skills (codex/claude).

Also supports the common cannbot-knowledge installer options that make sense
offline: default consumer mode, --knowledge-root (existing local root only),
--platform project default, --prompt-action, --skip-resources and
--skip-repository-update.  No cloning, updating, resource download, or MCP
configuration is performed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shlex
import stat
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from metax_knowledge.index import build_index, status_info  # noqa: E402
from metax_knowledge.loader import KnowledgeError  # noqa: E402

QUERY_SKILLS = [
    "knowledge-query", "kernel-knowledge-query", "mctlass-knowledge-query",
    "mctriton-knowledge-query", "maca-knowledge-query", "sglang-knowledge-query",
    "vllm-knowledge-query", "model-knowledge-query",
]
CONTRIB_SKILLS = ["knowledge-ingest", "knowledge-lint", "source-ingest", "model-knowledge-ingest"]
BINS_QUERY = ["knowledge_query.py"]
BINS_CONTRIB = ["knowledge_index.py", "knowledge_lint.py", "knowledge_ingest.py", "resources.py"]
CLIENTS = {
    "codex": {"adapter": None, "instructions": "AGENTS.md"},
    "claude": {"adapter": ".claude/skills", "instructions": "CLAUDE.md"},
}
CANONICAL_ROOT = ".agents/skills"
STATE_DIR = ".metax-knowledge"
ENV_REL = Path(".cannbot") / "knowledge.env"
BEGIN = "<!-- BEGIN METAX-KNOWLEDGE MANAGED -->"
END = "<!-- END METAX-KNOWLEDGE MANAGED -->"
ALLOWED_STATE_ENTRIES = {"config.json", "codex.json", "claude.json", "bin"}
KNOWN_DIRS = (
    ".agents", ".agents/skills", ".claude", ".claude/skills",
    ".metax-knowledge", ".metax-knowledge/bin", ".cannbot",
)


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def lexists(p: Path) -> bool:
    return p.is_symlink() or p.exists()


def error(code: str, msg: str, hint: str = "", exit_code: int = 6, details=None):
    return KnowledgeError(code, msg, hint=hint, exit_code=exit_code, details=details)


def _check_dir_chain(project: Path, rel_dir: Path):
    cur = project
    for part in rel_dir.parts:
        cur = cur / part
        if cur.is_symlink():
            raise error("install.unsafe_path", f"destination parent leaves project: {cur.relative_to(project)} (symlink)", "移除符号链接或使用真实项目内目录")
        if cur.exists() and not cur.is_dir():
            raise error("install.path_conflict", f"destination parent is not a directory: {cur.relative_to(project)}", "移走同名文件后重试")


def desired_skills(mode: str) -> list[str]:
    return QUERY_SKILLS + (CONTRIB_SKILLS if mode == "contributor" else [])


def desired_bins(modes: list[str]) -> list[str]:
    if not modes:
        return []
    bins = list(BINS_QUERY)
    if "contributor" in modes:
        bins += BINS_CONTRIB
    return bins


def load_json_file(path: Path, *, label: str) -> dict | None:
    if not lexists(path):
        return None
    if path.is_symlink() or not path.is_file():
        raise error("install.state_conflict", f"{label} is not a regular file: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise error("install.state_conflict", f"invalid {label}: {exc}", "修复或移除该托管文件后重试")
    if not isinstance(data, dict):
        raise error("install.state_conflict", f"{label} must be a JSON object")
    return data


def all_manifests(project: Path) -> dict[str, dict]:
    manifests = {}
    for client in CLIENTS:
        manifest = load_json_file(project / STATE_DIR / f"{client}.json", label=f"{client} manifest")
        if manifest:
            manifests[client] = manifest
    return manifests


def other_modes(project: Path, exclude_client: str | None) -> list[str]:
    modes = []
    for client, manifest in all_manifests(project).items():
        if client == exclude_client:
            continue
        if manifest.get("mode") in ("consumer", "contributor"):
            modes.append(manifest["mode"])
    return modes


def old_skill_links(rec: dict) -> list[tuple[str, str]]:
    links = rec.get("links")
    if isinstance(links, list):
        out = []
        for link in links:
            if isinstance(link, dict) and isinstance(link.get("path"), str) and isinstance(link.get("target"), str):
                out.append((link["path"], link["target"]))
        return out
    path = rec.get("path")
    target = rec.get("target")
    if isinstance(path, str) and isinstance(target, str):
        return [(path, target)]
    return []


def manifest_managed_links(manifests: dict[str, dict]) -> dict[str, set[str]]:
    managed: dict[str, set[str]] = {}
    for manifest in manifests.values():
        for rec in (manifest.get("skills") or {}).values():
            if not isinstance(rec, dict):
                continue
            for rel, target in old_skill_links(rec):
                managed.setdefault(rel, set()).add(target)
    return managed


def protected_skill_names(project: Path, exclude_client: str) -> set[str]:
    names: set[str] = set()
    for client, manifest in all_manifests(project).items():
        if client == exclude_client:
            continue
        mode = manifest.get("mode")
        if mode in ("consumer", "contributor"):
            names.update(desired_skills(mode))
    return names


def _env_line_re(key: str):
    return re.compile(r"^\s*(?:export\s+)?" + re.escape(key) + "=")


def env_has_key(text: str, key: str) -> bool:
    return any(_env_line_re(key).match(line) for line in text.splitlines())


def read_env_value(text: str, key: str) -> str | None:
    found = None
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        try:
            tokens = shlex.split(stripped, comments=True)
        except ValueError:
            continue
        if tokens and tokens[0] == "export":
            tokens = tokens[1:]
        for token in tokens:
            if token.startswith(f"{key}="):
                found = token.split("=", 1)[1]
                break
    return found


def update_env_text(existing: str, root: Path, mode: str, platform: str | None) -> str:
    root_line = f"export CANNBOT_KNOWLEDGE_ROOT={shlex.quote(str(root))}"
    profile_line = f"export CANNBOT_KNOWLEDGE_PROFILE={shlex.quote(mode)}"
    platform_line = (
        f"export CANNBOT_KNOWLEDGE_PLATFORM={shlex.quote(platform)}"
        if platform else ""
    )
    keys = ("CANNBOT_KNOWLEDGE_ROOT", "CANNBOT_KNOWLEDGE_PROFILE", "CANNBOT_KNOWLEDGE_PLATFORM")
    patterns = {key: _env_line_re(key) for key in keys}
    replacements = {
        "CANNBOT_KNOWLEDGE_ROOT": root_line,
        "CANNBOT_KNOWLEDGE_PROFILE": profile_line,
        "CANNBOT_KNOWLEDGE_PLATFORM": platform_line,
    }
    found = {key: False for key in keys}
    out = []
    for line in (existing.splitlines() if existing else []):
        matched = next((key for key in keys if patterns[key].match(line)), None)
        if matched is None:
            out.append(line)
            continue
        if found[matched]:
            continue
        found[matched] = True
        if matched == "CANNBOT_KNOWLEDGE_PLATFORM" and not platform_line:
            out.append(line)
        else:
            out.append(replacements[matched])
    for key in keys:
        if found[key]:
            continue
        if key == "CANNBOT_KNOWLEDGE_PLATFORM" and not platform_line:
            continue
        out.append(replacements[key])
    return "\n".join(out) + ("\n" if out else "")


def render_block(client: str, mode: str, root: Path) -> str:
    lines = [
        BEGIN,
        f"## MetaX-Knowledge ({client}, {mode})",
        f"- Knowledge root: `{root}`",
        "- Project config: `.metax-knowledge/config.json`; cannbot-compatible env: `.cannbot/knowledge.env`.",
        "- Query entrypoint: `python3 .metax-knowledge/bin/knowledge_query.py ...`",
        "- Reference-compatible Skill CLIs: `python3 .agents/skills/knowledge-query/scripts/knowledge_query.py --knowledge-root <root> discover|search`; regular search defaults to `stable` (e.g. `--query \"SGLang SamplingParams\" --platform c500 --json`; also `vLLM plugin` and `C500 RMSNorm`).",
        "- Search does not force draft. Use `--status draft` only as an explicit opt-in when draft content is needed, and report actual stable/draft counts from `discover`. `--scope-json/--scope-file` supports MetaX branch/commit/framework/platforms/sdk with same-claim matching.",
        "- Read the installed `knowledge-query` Skill before searching; verify `status`, `workflow_stage`, `local_only`, `gaps`, and `sources` before citing. Never promote draft content to stable; `local_only` is a distribution restriction independent of correctness or status: internal use is allowed, public redistribution is prohibited, and query output marks it with a warning.",
        "- Graph export is regenerated from card links; API/operator output is candidate-only. Retrieval audit is opt-in and writes only new caller-specified paths.",
    ]
    if mode == "contributor":
        lines.append("- Contributor mode adds ingest/lint/source/model skills. Plans only write drafts; preserve manual edits; never auto-publish stable or write card verified.")
    lines.append(END)
    return "\n".join(lines) + "\n"


def parse_block(text: str) -> tuple[str | None, int, int]:
    starts = text.count(BEGIN)
    ends = text.count(END)
    if starts == 0 and ends == 0:
        return None, -1, -1
    if starts != 1 or ends != 1:
        raise error("install.block_malformed", "managed instructions block markers are partial or duplicated", "人工修复说明段标记后重试")
    i = text.index(BEGIN)
    j = text.index(END)
    if j < i:
        raise error("install.block_malformed", "managed instructions block markers are reversed", "人工修复说明段标记后重试")
    end_pos = j + len(END)
    if text[end_pos:end_pos + 1] == "\n":
        end_pos += 1
    return text[i:end_pos], i, end_pos


def plan_instructions(project: Path, client: str, mode: str, root: Path, old: dict | None, uninstall: bool):
    rel = CLIENTS[client]["instructions"]
    path = project / rel
    if lexists(path):
        if path.is_symlink() or not path.is_file():
            raise error("install.path_conflict", f"instructions path is not a regular file: {rel}", "移走同名目录/符号链接后重试")
        raw = path.read_bytes()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise error("install.path_conflict", f"instructions file is not UTF-8: {rel}: {exc}")
    else:
        raw, text = None, None
    block, i, j = (parse_block(text) if text is not None else (None, -1, -1))
    old_inst = (old or {}).get("instructions") or {}
    if block is not None:
        if not old:
            raise error("install.block_foreign", f"{rel} already contains MetaX-Knowledge markers without a matching manifest", "移走人工标记或手工合并说明段")
        if sha_bytes(block.encode("utf-8")) != old_inst.get("block_sha256"):
            if uninstall:
                return {"path": rel, "write": False, "warning": f"{rel} managed block was modified; preserved as-is", "remove_file": False}
            raise error("install.block_modified", f"managed block in {rel} was modified by user", "先人工合并或移除被修改的片段，再重新安装")
    if uninstall:
        if not old:
            return {"path": rel, "write": False, "remove_file": False}
        if block is None:
            return {"path": rel, "write": False, "remove_file": False}
        sep = old_inst.get("separator", "")
        before, after = text[:i], text[j:]
        if sep and before.endswith(sep):
            before = before[:-len(sep)]
        new_text = before + after
        remove_file = bool(old_inst.get("created_file")) and new_text == ""
        return {"path": rel, "write": True, "text": new_text, "remove_file": remove_file, "path_obj": path}
    new_block = render_block(client, mode, root)
    if text is None:
        new_text = new_block
        created_file, sep = True, ""
    elif block is not None:
        new_text = text[:i] + new_block + text[j:]
        created_file, sep = bool(old_inst.get("created_file")), old_inst.get("separator", "")
    else:
        sep = "" if text == "" or text.endswith("\n") else "\n"
        new_text = text + sep + new_block
        created_file = bool(old_inst.get("created_file")) if old else False
    return {
        "path": rel, "write": True, "text": new_text, "remove_file": False, "path_obj": path,
        "created_file": created_file, "separator": sep,
        "block_sha256": sha_bytes(new_block.encode("utf-8")),
    }


class Tx:
    def __init__(self, project: Path):
        self.project = project
        self.backups: dict[str, tuple] = {}
        self.created_dirs: list[Path] = []

    def _record(self, p: Path):
        key = str(p)
        if key in self.backups:
            return
        if p.is_symlink():
            self.backups[key] = ("symlink", os.readlink(p))
        elif p.is_file():
            self.backups[key] = ("file", p.read_bytes(), stat.S_IMODE(p.stat().st_mode))
        elif lexists(p):
            self.backups[key] = ("other", None)
        else:
            self.backups[key] = ("absent", None)

    def ensure_dir(self, p: Path):
        missing = []
        cur = p
        while not lexists(cur):
            missing.append(cur)
            if cur.parent == cur:
                break
            cur = cur.parent
        for d in reversed(missing):
            d.mkdir()
            self.created_dirs.append(d)

    def write(self, p: Path, text: str):
        self._record(p)
        self.ensure_dir(p.parent)
        p.write_text(text, encoding="utf-8")

    def unlink(self, p: Path):
        if not lexists(p):
            return
        self._record(p)
        p.unlink()

    def symlink(self, p: Path, target: str):
        self._record(p)
        self.ensure_dir(p.parent)
        if lexists(p):
            p.unlink()
        os.symlink(target, p)

    def rollback(self):
        for key, rec in reversed(list(self.backups.items())):
            p = Path(key)
            try:
                if p.is_symlink() or p.exists():
                    if p.is_dir() and not p.is_symlink():
                        continue
                    p.unlink()
            except FileNotFoundError:
                pass
            if rec[0] == "symlink":
                p.parent.mkdir(parents=True, exist_ok=True)
                os.symlink(rec[1], p)
            elif rec[0] == "file":
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(rec[1])
                os.chmod(p, rec[2])
        for d in reversed(self.created_dirs):
            try:
                d.rmdir()
            except OSError:
                pass


def _cleanup_created_dirs(project: Path, old: dict | None):
    dirs = set((old or {}).get("created_dirs") or [])
    for rel in sorted((d for d in dirs if d in KNOWN_DIRS), key=lambda r: r.count("/"), reverse=True):
        p = project / rel
        try:
            if p.is_dir() and not p.is_symlink():
                p.rmdir()
        except OSError:
            pass


def _created_dirs(project: Path, client: str, old: dict | None) -> list[str]:
    dirs = {d for d in ((old or {}).get("created_dirs") or []) if d in KNOWN_DIRS}
    for manifest in all_manifests(project).values():
        dirs.update(d for d in (manifest.get("created_dirs") or []) if d in KNOWN_DIRS)
    client_dirs = [".agents", ".agents/skills"]
    if client == "claude":
        client_dirs += [".claude", ".claude/skills"]
    for rel in (*client_dirs, ".metax-knowledge", ".metax-knowledge/bin", ".cannbot"):
        if not lexists(project / rel):
            dirs.add(rel)
    return sorted(dirs)


def _owned_symlink(p: Path, targets: set[str]) -> bool:
    if not p.is_symlink():
        return False
    raw = os.readlink(p)
    try:
        resolved = str(Path(raw).resolve()) if not Path(raw).is_absolute() else raw
    except OSError:
        resolved = raw
    return raw in targets or resolved in targets or any(raw == str(Path(t)) for t in targets)


def _link_same_resolved(dest: Path, target: Path) -> bool:
    try:
        return dest.is_symlink() and Path(os.readlink(dest)).resolve() == target.resolve()
    except OSError:
        return False


def _check_cannbot_markers(project: Path) -> None:
    begin = b"<!-- cannbot-knowledge:start -->"
    end = b"<!-- cannbot-knowledge:end -->"
    for rel in ("AGENTS.md", "CLAUDE.md"):
        path = project / rel
        if path.is_symlink() or not path.is_file():
            continue
        try:
            lines = [line.rstrip(b"\r\n") for line in path.read_bytes().splitlines(keepends=True)]
        except OSError as exc:
            raise error("install.path_conflict", f"cannot read {rel}: {exc}")
        starts = [index for index, value in enumerate(lines) if value == begin]
        ends = [index for index, value in enumerate(lines) if value == end]
        if not starts and not ends:
            continue
        if len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]:
            raise error(
                "install.block_malformed",
                f"malformed cannbot-knowledge prompt markers in {rel} (begin={len(starts)} end={len(ends)})",
                "人工修复或移走 cannbot-knowledge 提示标记后重试",
            )


def _validate_root(root: Path) -> None:
    required = [
        root / "knowledge",
        root / "scripts" / "knowledge_query.py",
        root / "scripts" / "knowledge_index.py",
        root / ".agents" / "skills" / "knowledge-query" / "SKILL.md",
        root / "governance" / "registries" / "values.yaml",
    ]
    if not root.is_dir():
        raise error("install.root_invalid", f"knowledge root does not exist: {root}", "本地兼容安装不联网克隆；提供已有知识仓路径", 2)
    if not required[0].is_dir() or not all(path.is_file() for path in required[1:]):
        raise error("install.root_invalid", f"knowledge root invalid: {root}", "从完整知识仓运行 install.sh", 3)


def _validate_platform(root: Path, platform: str) -> str:
    if not platform.strip():
        raise error("install.unknown_platform", "--platform requires a non-empty value", exit_code=2)
    if any(ch.isspace() for ch in platform):
        raise error("install.unknown_platform", "platform must be a single registered platform id", exit_code=2)
    try:
        values = yaml.safe_load((root / "governance" / "registries" / "values.yaml").read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise error("install.root_invalid", f"cannot read platform registry: {exc}", exit_code=3)
    platforms = values.get("platforms") if isinstance(values, dict) else None
    normalized = platform.lower()
    if not isinstance(platforms, list) or normalized not in {str(value).lower() for value in platforms}:
        raise error("install.unknown_platform", f"unknown platform: {platform}", exit_code=2)
    return normalized


def _ensure_index(root: Path) -> None:
    compat_dir = root / ".agents" / "skills" / "knowledge-query" / "scripts"
    if (compat_dir / "compat.py").is_file():
        if str(compat_dir) not in sys.path:
            sys.path.insert(0, str(compat_dir))
        try:
            import compat

            compat.load_index_meta(root)
            return
        except Exception:
            pass
    info = status_info(root)
    if info.get("corrupt") or info.get("stale") or not info.get("index_exists"):
        try:
            build_index(root)
        except KnowledgeError as exc:
            raise error(
                "install.index_invalid",
                f"knowledge index could not be prepared: {exc.message}",
                hint=exc.hint or info.get("rebuild_command", f"python3 {root}/scripts/knowledge_index.py build"),
                exit_code=3,
                details=info,
            ) from exc


def preflight(project: Path, root: Path, client: str, mode: str, old: dict | None, uninstall: bool, args) -> dict:
    if not project.is_dir():
        raise error("install.project_missing", f"project directory does not exist: {project}", "创建目标项目目录后重试", 3)
    _check_cannbot_markers(project)
    state_dir = project / STATE_DIR
    if lexists(state_dir):
        if state_dir.is_symlink() or not state_dir.is_dir():
            raise error("install.path_conflict", f"{STATE_DIR} is not a real directory", "移走同名文件/符号链接")
        unexpected = sorted(p.name for p in state_dir.iterdir() if p.name not in ALLOWED_STATE_ENTRIES)
        if unexpected:
            raise error("install.state_conflict", f"{STATE_DIR} contains unmanaged entries: {', '.join(unexpected)}", "移走无关内容后重试")
    for rel in (".agents", ".agents/skills", ".claude", ".claude/skills", STATE_DIR, f"{STATE_DIR}/bin", ".cannbot"):
        try:
            _check_dir_chain(project, Path(rel))
        except KnowledgeError:
            raise
    manifests = all_manifests(project)
    for other_client, manifest in manifests.items():
        if other_client == client:
            continue
        other_root = manifest.get("knowledge_root")
        if not other_root:
            continue
        try:
            same_root = Path(other_root).expanduser().resolve() == root.resolve()
        except OSError:
            same_root = False
        if not same_root:
            raise error(
                "install.root_conflict",
                f"project is already installed for {other_client} with a different knowledge root: {other_root}; refusing to override shared project config",
                "使用独立项目目录，或先用相同知识仓完成所有客户端安装/卸载",
            )
    managed_links = manifest_managed_links(manifests)
    old_skills = (old or {}).get("skills") or {}
    old_root = (old or {}).get("knowledge_root")
    desired = desired_skills(mode) if not uninstall else []
    protected = protected_skill_names(project, client)
    ops_skills = {}
    for name in desired:
        src = root / ".agents" / "skills" / name
        if not (src / "SKILL.md").is_file():
            raise error("install.source_missing", f"canonical skill missing: {src}", "检查知识仓 .agents/skills 是否完整")
        links = [{"path": f"{CANONICAL_ROOT}/{name}", "target": str(src)}]
        if client == "claude":
            links.append({
                "path": f"{CLIENTS[client]['adapter']}/{name}",
                "target": str(project / CANONICAL_ROOT / name),
            })
        old_links = dict(old_skill_links(old_skills[name])) if name in old_skills else {}
        for link in links:
            rel = link["path"]
            dest = project / rel
            if not lexists(dest):
                continue
            if name in old_skills and dest.is_symlink():
                old_target = old_links.get(rel)
                if old_target is not None and os.readlink(dest) == old_target:
                    continue
                if os.readlink(dest) == link["target"] or _link_same_resolved(dest, Path(link["target"])):
                    continue
                raise error("install.skill_modified", f"managed skill link was changed by user: {rel}", "保留用户改动；移走或恢复该链接后重试")
            if dest.is_symlink() and (
                os.readlink(dest) in managed_links.get(rel, set())
                or os.readlink(dest) == link["target"]
                or _link_same_resolved(dest, Path(link["target"]))
            ):
                continue
            raise error(
                "install.skill_conflict",
                f"same-name non-managed Skill already exists: {rel} (refusing to overwrite existing path)",
                "移走同名 Skill 后重试",
            )
        ops_skills[name] = {"links": links}
    removals: dict[str, dict] = {}
    if not uninstall:
        for name, rec in old_skills.items():
            if name in desired:
                continue
            canonical_rel = f"{CANONICAL_ROOT}/{name}"
            canonical_path = project / canonical_rel
            if name in protected:
                continue
            for rel, target in old_skill_links(rec):
                dest = project / rel
                if rel == canonical_rel and name in protected:
                    continue
                if not lexists(dest):
                    continue
                if dest.is_symlink() and os.readlink(dest) == target:
                    removals[rel] = {"path": rel, "target": target}
                elif dest.is_symlink() and rel.endswith(f"/{name}") and rel.startswith(".claude/skills/"):
                    if os.readlink(dest) == str(canonical_path) or _link_same_resolved(dest, canonical_path):
                        removals[rel] = {"path": rel, "target": os.readlink(dest)}
                    else:
                        raise error("install.skill_modified", f"managed skill link was modified by user: {rel}", "保留用户改动；移走或恢复该链接后重试")
                else:
                    raise error("install.skill_modified", f"managed skill link was modified by user: {rel}", "保留用户改动；移走或恢复该链接后重试")
            adapter_rel = f".claude/skills/{name}"
            dest = project / adapter_rel
            if name not in protected and adapter_rel not in removals and lexists(dest):
                if dest.is_symlink() and (
                    os.readlink(dest) == str(canonical_path) or _link_same_resolved(dest, canonical_path)
                ):
                    removals[adapter_rel] = {"path": adapter_rel, "target": os.readlink(dest)}
    inst = plan_instructions(project, client, mode, root, old, uninstall)
    config_path = project / STATE_DIR / "config.json"
    config_old = load_json_file(config_path, label="project config")
    if config_old is not None and not isinstance(config_old.get("knowledge_root"), str):
        raise error("install.config_conflict", "project config has no valid knowledge_root", "修复或移除 .metax-knowledge/config.json")
    old_roots = {str(p) for p in [old_root] if p}
    for client_name, manifest in manifests.items():
        if manifest.get("knowledge_root"):
            old_roots.add(str(manifest["knowledge_root"]))
    if config_old and config_old.get("knowledge_root"):
        old_roots.add(str(config_old["knowledge_root"]))
    # .cannbot/knowledge.env: managed only when our manifests own it.
    env_path = project / ENV_REL
    env_rel = ENV_REL.as_posix()
    env_text_old = ""
    env_managed = False
    env_created_old = False
    env_sha_old = None
    for manifest in [old or {}] + [m for c, m in manifests.items() if c != client]:
        record = manifest.get("env") if isinstance(manifest, dict) else None
        if isinstance(record, dict) and record.get("path") == env_rel:
            env_managed = True
            env_created_old = env_created_old or bool(record.get("created"))
            env_sha_old = env_sha_old or record.get("sha256")
    env_existed = lexists(env_path)
    if env_existed:
        if env_path.is_symlink() or not env_path.is_file():
            raise error("install.path_conflict", f"refusing to overwrite non-regular config path: {env_rel}", "移走同名目录/符号链接后重试")
        if not env_managed:
            raise error(
                "install.env_conflict",
                f"unmanaged project config exists: {env_rel}; refusing to overwrite existing path",
                "移走已有 .cannbot/knowledge.env（例如 cannbot-knowledge 的配置）或使用独立项目目录",
            )
        try:
            env_text_old = env_path.read_text(encoding="utf-8")
        except OSError as exc:
            raise error("install.path_conflict", f"cannot read {env_rel}: {exc}")
    explicit_platform = getattr(args, "platform", None)
    effective_platform = explicit_platform
    if effective_platform is None:
        if isinstance(config_old, dict) and isinstance(config_old.get("default_platform"), str):
            effective_platform = config_old["default_platform"]
        if not effective_platform and env_text_old:
            effective_platform = read_env_value(env_text_old, "CANNBOT_KNOWLEDGE_PLATFORM")
        if not effective_platform and isinstance(old, dict) and isinstance(old.get("default_platform"), str):
            effective_platform = old["default_platform"]
    remaining_modes = other_modes(project, client)
    if not uninstall:
        remaining_modes.append(mode)
    bins_desired = desired_bins(remaining_modes)
    bin_targets = set()
    for name in BINS_QUERY + BINS_CONTRIB:
        if name in bins_desired:
            target = str(root / "scripts" / name)
            if not (root / "scripts" / name).is_file():
                raise error("install.source_missing", f"CLI missing: {root / 'scripts' / name}")
            bin_targets.add(target)
    for name in BINS_QUERY + BINS_CONTRIB:
        dest = project / STATE_DIR / "bin" / name
        if not lexists(dest):
            continue
        if dest.is_symlink():
            if name in bins_desired and not _owned_symlink(dest, bin_targets | {str(Path(r) / "scripts" / name) for r in old_roots}):
                raise error("install.bin_conflict", f"unmanaged bin symlink exists: {dest.relative_to(project)}", "移走同名符号链接后重试")
        elif name in bins_desired:
            raise error("install.bin_conflict", f"unmanaged bin path exists: {dest.relative_to(project)}", "移走同名文件后重试")
    return {
        "skills": ops_skills, "removals": removals, "instructions": inst,
        "config_old": config_old, "bins_desired": bins_desired,
        "remaining_modes": remaining_modes, "root": root, "project": project,
        "state_dir": state_dir, "config_path": config_path,
        "old_roots": old_roots, "old": old, "client": client, "mode": mode,
        "env_path": env_path, "env_rel": env_rel, "env_text_old": env_text_old,
        "env_managed": env_managed, "env_created_old": env_created_old,
        "env_sha_old": env_sha_old, "effective_platform": effective_platform,
        "env_existed": env_existed, "manifests": manifests,
    }


def run_smoke(project: Path, root: Path) -> dict:
    bin_path = project / STATE_DIR / "bin" / "knowledge_query.py"
    query_skill = project / CANONICAL_ROOT / "knowledge-query" / "scripts" / "knowledge_query.py"
    env = dict(os.environ)
    for key in ("METAX_KNOWLEDGE_ROOT", "CANNBOT_KNOWLEDGE_ROOT", "CANNBOT_KNOWLEDGE_PLATFORM"):
        env.pop(key, None)

    def call_bin(*args):
        proc = subprocess.run([sys.executable, str(bin_path), *args], cwd=str(project), env=env, capture_output=True, text=True)
        if proc.returncode != 0:
            raise error("install.smoke_failed", f"smoke command failed ({' '.join(args)}): rc={proc.returncode} {proc.stderr.strip()[:300]}", "检查知识仓索引与安装状态；本次安装已回滚", 6)
        try:
            return json.loads(proc.stdout)
        except json.JSONDecodeError as exc:
            raise error("install.smoke_failed", f"smoke command returned invalid JSON: {exc}", "检查 knowledge_query.py", 6)

    status = call_bin("status", "--json")
    sdata = status.get("data") or {}
    if sdata.get("corrupt") or sdata.get("stale") or not sdata.get("index_exists"):
        raise error("install.smoke_failed", "index is missing, stale or corrupt after install", "检查知识仓索引", 6)
    proc = subprocess.run(
        [sys.executable, str(query_skill), "discover", "--json"],
        cwd=str(project), env=env, capture_output=True, text=True,
    )
    if proc.returncode != 0:
        raise error("install.smoke_failed", f"compatible discover failed: rc={proc.returncode} {proc.stderr.strip()[:300]}", "检查兼容 Skill 脚本与项目配置", 6)
    try:
        discover = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise error("install.smoke_failed", f"compatible discover returned invalid JSON: {exc}", "检查兼容知识查询脚本", 6)
    statuses = discover.get("statuses") or {}
    draft_cards = int(statuses.get("draft", 0))
    stable_cards = int(statuses.get("stable", 0))
    draft_hits = 0
    draft_read_id = None
    if draft_cards > 0:
        draft_disc = call_bin("discover", "--status", "draft", "--json")
        domains = sorted((draft_disc.get("data") or {}).get("domains") or {})
        if domains:
            search = call_bin("search", "--domain", domains[0], "--status", "draft", "--json")
            hits = (search.get("data") or {}).get("hits") or []
            draft_hits = len(hits)
            if hits:
                first_id = hits[0]["id"]
                read = call_bin("read", first_id, "--status", "draft", "--json")
                if (read.get("data") or {}).get("id") != first_id:
                    raise error("install.smoke_failed", "draft read smoke id mismatch", "检查查询索引", 6)
                draft_read_id = first_id
            if not hits:
                raise error("install.smoke_failed", "draft search smoke returned no hits", "检查索引内容", 6)
        else:
            raise error("install.smoke_failed", "draft discover returned no domains", "检查索引内容", 6)
    if stable_cards == 0 and draft_cards > 0:
        note = "Default stable view has 0 card(s); use --status draft only when draft content is explicitly requested."
    elif stable_cards == 0:
        note = "Default stable view has 0 card(s)."
    elif draft_cards > 0:
        note = f"Default stable view has {stable_cards} card(s); draft cards ({draft_cards}) require explicit --status draft."
    else:
        note = f"Default stable view has {stable_cards} card(s)."
    if stable_cards and draft_cards:
        status_view = "mixed"
    elif stable_cards:
        status_view = "stable"
    elif draft_cards:
        status_view = "draft"
    else:
        status_view = "none"
    return {
        "discover_cards": int(discover.get("cards", 0)),
        "status_view": status_view,
        "draft_discover_cards": draft_cards,
        "draft_search_hits": draft_hits,
        "draft_read_id": draft_read_id,
        "default_stable_cards": stable_cards,
        "default_stable_note": note,
    }


def install(args) -> dict:
    root = Path(args.knowledge_root).expanduser().resolve() if args.knowledge_root else ROOT.resolve()
    project = Path(args.project).expanduser().resolve()
    client = args.client
    mode = args.mode or "consumer"
    if args.with_mcp:
        raise error("install.unsupported_option", "--with-mcp is not supported by MetaX-Knowledge (MCP is out of scope)", exit_code=2)
    _validate_root(root)
    if args.platform is not None:
        args.platform = _validate_platform(root, args.platform)
    if not project.is_dir():
        raise error("install.project_missing", f"project directory does not exist: {project}", "创建目标项目目录后重试", 3)
    old = load_json_file(project / STATE_DIR / f"{client}.json", label=f"{client} manifest")
    plan = preflight(project, root, client, mode, old, False, args)
    _ensure_index(root)
    created_dirs = _created_dirs(project, client, old)
    tx = Tx(project)
    warnings = []
    effective_platform = plan["effective_platform"]
    try:
        state_dir = project / STATE_DIR
        tx.ensure_dir(state_dir)
        config_data = dict(plan["config_old"] or {})
        config_data.update({"schema_version": 1, "knowledge_root": str(root)})
        if effective_platform:
            config_data["default_platform"] = effective_platform
        else:
            config_data.pop("default_platform", None)
        tx.write(plan["config_path"], json.dumps(config_data, ensure_ascii=False, sort_keys=True) + "\n")
        env_text = update_env_text(plan["env_text_old"], root, mode, effective_platform)
        env_path = plan["env_path"]
        if not env_path.exists() or env_path.read_text(encoding="utf-8") != env_text:
            tx.write(env_path, env_text)
        # bins
        bin_dir = state_dir / "bin"
        for name in BINS_QUERY + BINS_CONTRIB:
            dest = bin_dir / name
            if name in plan["bins_desired"]:
                target = str(root / "scripts" / name)
                if not (dest.is_symlink() and os.readlink(dest) == target):
                    tx.symlink(dest, target)
            else:
                if dest.is_symlink() and _owned_symlink(dest, {str(root / "scripts" / name)} | {str(Path(r) / "scripts" / name) for r in plan["old_roots"]}):
                    tx.unlink(dest)
        # removals then desired links
        old_skills = (old or {}).get("skills") or {}
        for rec in plan["removals"].values():
            tx.unlink(project / rec["path"])
        for name, rec in plan["skills"].items():
            for link in rec["links"]:
                dest = project / link["path"]
                target = link["target"]
                if not (dest.is_symlink() and os.readlink(dest) == target):
                    tx.symlink(dest, target)
        # instructions
        inst = plan["instructions"]
        if inst.get("write"):
            p = project / inst["path"]
            if inst.get("remove_file"):
                tx.unlink(p)
            else:
                tx.write(p, inst["text"])
        env_created = (
            plan["env_created_old"] if plan["env_managed"] else not plan["env_existed"]
        )
        manifest = {
            "schema_version": 1,
            "client": client,
            "mode": mode,
            "knowledge_root": str(root),
            "created_dirs": created_dirs,
            "skills": plan["skills"],
            "instructions": {
                "path": inst["path"],
                "block_sha256": inst.get("block_sha256"),
                "created_file": inst.get("created_file", False),
                "separator": inst.get("separator", ""),
            },
            "env": {
                "path": plan["env_rel"],
                "created": bool(env_created),
                "sha256": sha_bytes(env_text.encode("utf-8")),
            },
            "default_platform": effective_platform,
        }
        tx.write(state_dir / f"{client}.json", json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
        smoke = run_smoke(project, root)
    except Exception:
        tx.rollback()
        raise
    return {
        "ok": True, "action": "install", "client": client, "mode": mode,
        "project": str(project), "knowledge_root": str(root),
        "skills": sorted(plan["skills"]), "instructions": inst["path"],
        "manifest": str((state_dir / f"{client}.json").relative_to(project)),
        "project_config": str((state_dir / "config.json").relative_to(project)),
        "env_config": plan["env_rel"],
        "default_platform": effective_platform,
        "smoke": smoke, "warnings": warnings,
        "stable_note": smoke["default_stable_note"],
    }


def uninstall(args) -> dict:
    root = Path(args.knowledge_root).expanduser().resolve() if getattr(args, "knowledge_root", None) else ROOT.resolve()
    project = Path(args.project).expanduser().resolve()
    client = args.client
    if not project.is_dir():
        raise error("install.project_missing", f"project directory does not exist: {project}", exit_code=3)
    manifest_path = project / STATE_DIR / f"{client}.json"
    old = load_json_file(manifest_path, label=f"{client} manifest")
    if not old:
        return {"ok": True, "action": "uninstall", "client": client, "project": str(project), "removed_skills": [], "warnings": ["not installed; nothing to remove"]}
    root = Path(old.get("knowledge_root") or root).expanduser().resolve()
    inst_plan = plan_instructions(project, client, "consumer", root, old, True)
    protected = protected_skill_names(project, client)
    tx = Tx(project)
    warnings = []
    if inst_plan.get("warning"):
        warnings.append(inst_plan["warning"])
    removed_skills = []
    try:
        for name, rec in (old.get("skills") or {}).items():
            for rel, target in old_skill_links(rec):
                if rel.startswith(f"{CANONICAL_ROOT}/") and name in protected:
                    continue
                dest = project / rel
                if not lexists(dest):
                    continue
                if dest.is_symlink() and os.readlink(dest) == target:
                    tx.unlink(dest)
                elif dest.is_symlink() and rel.startswith(".claude/skills/"):
                    canonical_path = project / CANONICAL_ROOT / name
                    if os.readlink(dest) == str(canonical_path) or _link_same_resolved(dest, canonical_path):
                        tx.unlink(dest)
                    else:
                        warnings.append(f"preserved modified skill path: {rel}")
                else:
                    warnings.append(f"preserved modified skill path: {rel}")
            removed_skills.append(name)
        if inst_plan.get("write") and not inst_plan.get("remove_file"):
            p = project / inst_plan["path"]
            if lexists(p):
                tx.write(p, inst_plan["text"])
        elif inst_plan.get("remove_file"):
            tx.unlink(project / inst_plan["path"])
        tx.unlink(manifest_path)
        remaining = other_modes(project, client)
        bins_desired = desired_bins(remaining)
        old_roots = {str(root)}
        if old.get("knowledge_root"):
            old_roots.add(str(old["knowledge_root"]))
        for name in BINS_QUERY + BINS_CONTRIB:
            dest = project / STATE_DIR / "bin" / name
            if name in bins_desired:
                continue
            if dest.is_symlink() and _owned_symlink(dest, {str(root / "scripts" / name)} | {str(Path(r) / "scripts" / name) for r in old_roots}):
                tx.unlink(dest)
        cfg = project / STATE_DIR / "config.json"
        if remaining:
            if lexists(cfg):
                cfg_data = load_json_file(cfg, label="project config") or {}
                cfg_data.update({"schema_version": 1, "knowledge_root": str(old.get("knowledge_root") or root)})
                if isinstance(old.get("default_platform"), str):
                    cfg_data["default_platform"] = old["default_platform"]
                tx.write(cfg, json.dumps(cfg_data, ensure_ascii=False, sort_keys=True) + "\n")
        else:
            env_record = old.get("env") if isinstance(old.get("env"), dict) else None
            env_path = project / ENV_REL
            if env_record and env_record.get("created") and env_path.is_file() and not env_path.is_symlink():
                try:
                    current_text = env_path.read_text(encoding="utf-8")
                except (OSError, UnicodeDecodeError):
                    current_text = ""
                keep = []
                managed_patterns = (
                    _env_line_re("CANNBOT_KNOWLEDGE_ROOT"),
                    _env_line_re("CANNBOT_KNOWLEDGE_PROFILE"),
                    _env_line_re("CANNBOT_KNOWLEDGE_PLATFORM"),
                )
                for line in current_text.splitlines():
                    if any(pattern.match(line) for pattern in managed_patterns):
                        continue
                    keep.append(line)
                while keep and not keep[-1].strip():
                    keep.pop()
                remaining_text = "\n".join(keep) + ("\n" if keep else "")
                if not remaining_text:
                    tx.unlink(env_path)
                else:
                    tx.write(env_path, remaining_text)
                    warnings.append(f"preserved user lines in {ENV_REL.as_posix()}")
            if lexists(cfg):
                cfg_data = load_json_file(cfg, label="project config") or {}
                if cfg_data.get("knowledge_root") in old_roots:
                    tx.unlink(cfg)
    except Exception:
        tx.rollback()
        raise
    _cleanup_created_dirs(project, old)
    return {"ok": True, "action": "uninstall", "client": client, "project": str(project), "removed_skills": sorted(removed_skills), "warnings": warnings}


def prompt_action(args) -> dict:
    project = Path(args.project).expanduser().resolve()
    client = args.client
    if not project.is_dir():
        raise error("install.project_missing", f"project directory does not exist: {project}", exit_code=3)
    old = load_json_file(project / STATE_DIR / f"{client}.json", label=f"{client} manifest")
    action = args.prompt_action
    rel = CLIENTS[client]["instructions"]
    if action == "uninstall":
        plan = plan_instructions(project, client, "consumer", ROOT.resolve(), old, True)
        tx = Tx(project)
        try:
            if plan.get("write"):
                p = project / plan["path"]
                if plan.get("remove_file"):
                    tx.unlink(p)
                else:
                    tx.write(p, plan["text"])
        except Exception:
            tx.rollback()
            raise
        return {"ok": True, "action": "prompt-uninstall", "client": client, "project": str(project), "prompt": rel, "warnings": [plan["warning"]] if plan.get("warning") else []}
    if action == "reinstall":
        if not old:
            raise error("install.not_installed", f"{client} is not installed in {project}", "先运行 install.sh 安装", 3)
        mode = args.mode or old.get("mode") or "consumer"
        root = Path(old.get("knowledge_root") or ROOT.resolve()).expanduser().resolve()
        _validate_root(root)
        plan = plan_instructions(project, client, mode, root, old, False)
        tx = Tx(project)
        try:
            if plan.get("write"):
                tx.write(project / plan["path"], plan["text"])
            old_inst = old.get("instructions") or {}
            old_inst.update({
                "path": plan["path"],
                "block_sha256": plan.get("block_sha256"),
                "created_file": plan.get("created_file", old_inst.get("created_file", False)),
                "separator": plan.get("separator", old_inst.get("separator", "")),
            })
            old["instructions"] = old_inst
            old["mode"] = mode
            tx.write(project / STATE_DIR / f"{client}.json", json.dumps(old, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
        except Exception:
            tx.rollback()
            raise
        return {"ok": True, "action": "prompt-reinstall", "client": client, "mode": mode, "project": str(project), "prompt": rel, "warnings": []}
    raise error("install.unsupported_option", f"unknown prompt action: {action}", exit_code=2)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="MetaX-Knowledge project installer (cannbot-knowledge compatible subset)",
        epilog="Offline local installer for codex/claude consumer or contributor. Uses an existing local --knowledge-root only; --repository-url, --repository-ref and --with-mcp are rejected.",
    )
    ap.add_argument("client", choices=sorted(CLIENTS))
    ap.add_argument("project")
    ap.add_argument("mode", nargs="?", choices=["consumer", "contributor"])
    ap.add_argument("--knowledge-root", default=None)
    ap.add_argument("--platform", default=None)
    ap.add_argument("--skip-repository-update", action="store_true")
    ap.add_argument("--skip-resources", action="store_true")
    ap.add_argument("--repository-url", default=None)
    ap.add_argument("--repository-ref", default=None)
    ap.add_argument("--prompt-action", choices=["uninstall", "reinstall"], default=None)
    ap.add_argument("--with-mcp", nargs="?", const="true", default="false")
    ap.add_argument("--uninstall", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        supplied_repository = []
        if args.repository_url is not None:
            supplied_repository.append("--repository-url")
        if args.repository_ref is not None:
            supplied_repository.append("--repository-ref")
        if (os.environ.get("CANNBOT_KNOWLEDGE_REPOSITORY_URL") or "").strip():
            supplied_repository.append("CANNBOT_KNOWLEDGE_REPOSITORY_URL")
        if (os.environ.get("CANNBOT_KNOWLEDGE_REPOSITORY_REF") or "").strip():
            supplied_repository.append("CANNBOT_KNOWLEDGE_REPOSITORY_REF")
        if supplied_repository:
            raise error(
                "install.unsupported_option",
                f"{', '.join(supplied_repository)} is not supported: installer uses existing local knowledge roots only and never clones or updates repositories",
                "使用 --knowledge-root 指向已有本地知识仓；去掉 repository-url/ref 参数",
                exit_code=2,
            )
        if args.with_mcp not in ("false", "true"):
            raise error("install.unsupported_option", f"unknown with-mcp value: {args.with_mcp}", exit_code=2)
        if args.with_mcp == "true":
            args.with_mcp = True
        else:
            args.with_mcp = False
        if args.prompt_action and args.with_mcp:
            raise error("install.unsupported_option", "--with-mcp is not supported and cannot be combined with --prompt-action", exit_code=2)
        if args.prompt_action and args.uninstall:
            raise error("install.unsupported_option", "--prompt-action cannot be combined with --uninstall", exit_code=2)
        if args.prompt_action:
            data = prompt_action(args)
        elif args.uninstall:
            data = uninstall(args)
        else:
            if not args.mode:
                args.mode = "consumer"
            data = install(args)
        if args.json:
            print(json.dumps(data, ensure_ascii=False, sort_keys=True))
        else:
            if data["action"] == "uninstall":
                print(f"uninstalled client={data['client']} project={data['project']} skills_removed={len(data['removed_skills'])}")
                for w in data.get("warnings") or []:
                    print(f"warning: {w}")
            elif data["action"].startswith("prompt-"):
                print(f"Prompt {data['prompt']}: {data['action'].split('-', 1)[1]}ed")
                for w in data.get("warnings") or []:
                    print(f"warning: {w}")
            else:
                sm = data["smoke"]
                canonical_root = Path(data["project"]) / CANONICAL_ROOT
                project_root = Path(data["project"])
                print(f"Installed MetaX-Knowledge (cannbot-compatible)")
                print(f"  agent:           {data['client']}")
                print(f"  client:          {data['client']}")
                print(f"  mode:            {data['mode']}")
                print(f"  project:         {data['project']}")
                print(f"  canonical root:  {canonical_root}")
                print(f"  knowledge root:  {data['knowledge_root']}")
                print(f"  project config:  {project_root / data['project_config']}")
                print(f"  env config:      {project_root / data['env_config']}")
                print(f"  skills:          {len(data['skills'])}")
                print(f"  instructions:    {data['instructions']}")
                print(f"  smoke: default_stable_cards={sm['default_stable_cards']} status_view={sm['status_view']} draft_cards={sm['draft_discover_cards']} draft_hits={sm['draft_search_hits']} draft_read={sm['draft_read_id']}")
                print(f"  note: {sm['default_stable_note']}")
                print(f"For direct shell access, run: source {project_root / ENV_REL}")
                for w in data.get("warnings") or []:
                    print(f"warning: {w}")
        return 0
    except KnowledgeError as exc:
        if args.json:
            print(json.dumps({"ok": False, "error": exc.as_dict()}, ensure_ascii=False, sort_keys=True))
            return exc.exit_code
        message = exc.message + (f" ({exc.hint})" if exc.hint else "")
        print(f"error: {message}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
