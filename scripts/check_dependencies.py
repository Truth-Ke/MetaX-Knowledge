#!/usr/bin/env python3
"""Offline dependency/lock/license/local-path checks for delivered files."""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_LOCK = ROOT / "requirements.lock"
LICENSES_DOC = ROOT / "docs" / "licenses.md"
DELIVERED_DIRS = ("scripts", ".agents/skills", "docs", "recipes", "governance", "sources", ".github")
DELIVERED_FILES = ("README.md", "CONTRIBUTING.md", "CHANGELOG.md", "requirements.lock", "AGENTS.md")
ALLOWED_THIRD_PARTY = {"yaml"}
FORBIDDEN_PATTERNS = [
    re.compile(r"/home/[A-Za-z0-9_.-]+"),
    re.compile(r"/mnt\d?/[A-Za-z0-9_.-]+"),
    re.compile(r"kezeng" + r"xiang"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\b(?:sk|pk)-[A-Za-z0-9_-]{16,}"),
]


def _lock_versions() -> tuple[dict, list[str]]:
    versions, errors = {}, []
    if not REQUIRED_LOCK.is_file():
        return versions, ["missing requirements.lock"]
    for line in REQUIRED_LOCK.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "==" not in line:
            errors.append(f"unpinned requirement: {line}")
            continue
        name, version = line.split("==", 1)
        versions[name.strip().lower()] = version.strip()
    if "pyyaml" not in versions:
        errors.append("requirements.lock missing PyYAML pin")
    return versions, errors


def _imports() -> tuple[set[str], list[str], list[str]]:
    local = {p.stem for p in (ROOT / "scripts").rglob("*.py")}
    local |= {p.stem for p in (ROOT / ".agents" / "skills").rglob("*.py")}
    if (ROOT / "evals").is_dir():
        local |= {p.stem for p in (ROOT / "evals").rglob("*.py")}
    third = set()
    errors = []
    files = list((ROOT / "scripts").rglob("*.py")) + list((ROOT / ".agents" / "skills").rglob("*.py"))
    for p in sorted(files):
        if "__pycache__" in p.parts:
            continue
        try:
            tree = ast.parse(p.read_text(encoding="utf-8"), filename=str(p))
        except SyntaxError as exc:
            errors.append(f"syntax error in {p.relative_to(ROOT)}: {exc}")
            continue
        modules = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    modules.add(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                if node.level == 0 and node.module:
                    modules.add(node.module.split(".")[0])
        for m in modules:
            if m in sys.stdlib_module_names or m in local or m == "metax_knowledge":
                continue
            third.add(m)
            if m not in ALLOWED_THIRD_PARTY:
                errors.append(f"unlocked third-party import {m!r} in {p.relative_to(ROOT)}")
    return third, sorted(local), errors


def _delivered_files() -> list[Path]:
    files = []
    for d in DELIVERED_DIRS:
        base = ROOT / d
        if base.is_dir():
            files += [p for p in base.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix not in (".pyc", ".sqlite3")]
    for name in DELIVERED_FILES:
        p = ROOT / name
        if p.is_file():
            files.append(p)
    return sorted(files)


def _license_summary() -> dict:
    gov = yaml.safe_load((ROOT / "governance/registries/values.yaml").read_text(encoding="utf-8")) if (ROOT / "governance/registries/values.yaml").exists() else {}
    regs = {}
    for p in sorted((ROOT / "sources/registry").glob("*.yaml")):
        d = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        regs[p.stem] = {"license": d.get("license"), "access": d.get("access")}
    return {"registries": regs}


def check() -> dict:
    errors, warnings = [], []
    versions, lock_errs = _lock_versions()
    errors += lock_errs
    try:
        import yaml as _yaml
        actual_yaml = _yaml.__version__
    except Exception as exc:  # pragma: no cover
        actual_yaml = None
        errors.append(f"missing PyYAML: {exc}")
    if actual_yaml and versions.get("pyyaml") and versions["pyyaml"] != actual_yaml:
        errors.append(f"PyYAML runtime {actual_yaml} != requirements.lock {versions['pyyaml']}")
    if sys.version_info < (3, 10):
        errors.append(f"Python 3.10+ required, running {sys.version.split()[0]}")
    third, local, import_errs = _imports()
    errors += import_errs
    if not LICENSES_DOC.is_file():
        errors.append("missing docs/licenses.md")
    else:
        text = LICENSES_DOC.read_text(encoding="utf-8")
        for needle in ("PyYAML", "MIT", "metax-kernelwiki", "metax-sglang-wiki", "metax-sglang", "mcoplib", "local_only"):
            if needle not in text:
                errors.append(f"docs/licenses.md missing required entry: {needle}")
        if versions.get("pyyaml") and versions["pyyaml"] not in text:
            errors.append("docs/licenses.md missing locked PyYAML version")
    scanned = 0
    for p in _delivered_files():
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        scanned += 1
        rel = p.relative_to(ROOT).as_posix()
        for rx in FORBIDDEN_PATTERNS:
            m = rx.search(text)
            if m:
                errors.append(f"forbidden local path/secret pattern in {rel}: {m.group(0)[:40]}")
    summary = _license_summary()
    return {
        "schema_version": "metax-knowledge.dependency-check.v1",
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "python": sys.version.split()[0],
        "pyyaml_runtime": actual_yaml,
        "locked_versions": versions,
        "third_party_imports": sorted(third),
        "delivered_files_scanned": scanned,
        "licenses": summary,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Offline dependency/lock/license check")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    data = check()
    print(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2 if args.json else None))
    return 0 if data["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
