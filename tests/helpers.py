"""Shared helpers for current-catalog tests."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))


def synthetic_repo(tmp: Path) -> Path:
    """Minimal repo with governance/sources and an empty knowledge tree (no live cards/events)."""
    tmp = Path(tmp)
    tmp.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "governance", tmp / "governance")
    for sub in ("registry", "snapshots", "observations"):
        src = ROOT / "sources" / sub
        if src.is_dir():
            shutil.copytree(src, tmp / "sources" / sub)
    (tmp / "knowledge").mkdir(exist_ok=True)
    (tmp / "artifacts").mkdir(exist_ok=True)
    return tmp


def run_cli(script: str, root: Path, args: list[str]) -> subprocess.CompletedProcess:
    cmd = [sys.executable, str(SCRIPTS / script), "--knowledge-root", str(root)] + args
    return subprocess.run(cmd, capture_output=True, text=True)


def run_cli_json(script: str, root: Path, args: list[str]):
    p = run_cli(script, root, args)
    try:
        data = json.loads(p.stdout)
    except json.JSONDecodeError:
        data = None
    return p.returncode, data, p.stdout, p.stderr


def card_text(fm: dict, body: str) -> str:
    return "---\n" + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False, width=1000) + "---\n" + body


def write_card(root: Path, rel: str, fm: dict, body: str) -> Path:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(card_text(fm, body), encoding="utf-8")
    return p


def base_card(**over):
    fm = {
        "type": "Guide",
        "title": "Stable fixture guide",
        "description": "A stable fixture card for query tests.",
        "tags": ["sglang", "fixture"],
        "status": "draft",
        "created_at": "2026-12-17",
        "updated_at": "2026-12-17",
        "sources": [{
            "key": "env",
            "snapshot": "sglang-metax-dab23465",
            "resource": "https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1077",
        }],
        "claims": [{
            "id": "c1",
            "kind": "code",
            "section": "说明",
            "scope": {"framework": "sglang", "branch": "v0522", "platforms": ["c500"]},
            "evidence": ["env"],
        }],
    }
    fm.update(over)
    return fm


def sync(root: Path):
    p = run_cli("knowledge_ingest.py", root, ["sync-indexes", "--json"])
    assert p.returncode == 0, p.stdout + p.stderr
    return json.loads(p.stdout)


def make_stable(root: Path, rel: str, fm: dict, body: str, *, actor="process:codex-source-review",
                at="2026-12-16T10:00:00Z") -> Path:
    """Create a stable card directly (status drives visibility; review happens in PRs)."""
    fm2 = dict(fm)
    fm2["status"] = "stable"
    p = write_card(root, rel, fm2, body)
    sync(root)
    return p


def make_deprecated(root: Path, rel: str, fm: dict, body: str, *, actor="process:codex-source-review",
                    at="2026-12-16T11:00:00Z", replaced_by=None) -> Path:
    """Create a deprecated card directly; keep an explicit reason for local_only cards."""
    fm2 = dict(fm)
    fm2["status"] = "deprecated"
    if replaced_by:
        fm2["replaced_by"] = replaced_by
    if fm2.get("local_only") and not fm2.get("deprecated_reason"):
        fm2["deprecated_reason"] = "fixture deprecated reason"
    p = write_card(root, rel, fm2, body)
    sync(root)
    return p


def approve_existing(root: Path, rel: str, *, actor="process:codex-source-review", at="2026-12-16T10:00:00Z") -> None:
    from metax_knowledge.loader import load_repo

    repo = load_repo(root)
    card = next(c for c in repo.cards if c["rel_path"] == rel)
    fm = dict(card["fm"])
    fm["status"] = "stable"
    write_card(root, rel, fm, card["body"])
    sync(root)


def deprecate_existing(root: Path, rel: str, *, actor="process:codex-source-review", at="2026-12-16T11:00:00Z") -> None:
    from metax_knowledge.loader import load_repo

    repo = load_repo(root)
    card = next(c for c in repo.cards if c["rel_path"] == rel)
    fm = dict(card["fm"])
    fm["status"] = "deprecated"
    if fm.get("local_only") and not fm.get("deprecated_reason"):
        fm["deprecated_reason"] = "fixture deprecated reason"
    write_card(root, rel, fm, card["body"])
    sync(root)


def write_manifest(path: Path, entries: list[dict]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump({"version": 1, "entries": entries}, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return path
