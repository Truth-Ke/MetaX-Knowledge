#!/usr/bin/env python3
"""Static syntax, data-format and relative documentation link check."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
DOC_FILES = ("README.md", "CONTRIBUTING.md", "CHANGELOG.md", "AGENTS.md")


def _strip_code(text: str) -> str:
    lines, fenced = [], False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            fenced = not fenced
            continue
        if not fenced:
            lines.append(line)
    return "\n".join(lines)


def _validate_stable_cases(data, path: Path) -> list[str]:
    errors = []
    rel = path.relative_to(ROOT).as_posix()
    if not isinstance(data, dict):
        return [f"stable_cases: {rel}: top level must be a mapping"]
    cases = data.get("cases")
    if not isinstance(cases, list) or not cases:
        return [f"stable_cases: {rel}: cases must be a non-empty list"]
    seen = set()
    langs = set()
    for i, c in enumerate(cases):
        if not isinstance(c, dict):
            errors.append(f"stable_cases: {rel}: cases[{i}] must be a mapping")
            continue
        cid = c.get("id")
        if not isinstance(cid, str) or not cid.strip():
            errors.append(f"stable_cases: {rel}: cases[{i}] missing id")
        elif cid in seen:
            errors.append(f"stable_cases: {rel}: duplicate case id {cid!r}")
        else:
            seen.add(cid)
        if not isinstance(c.get("question"), str) or not c["question"].strip():
            errors.append(f"stable_cases: {rel}: {cid or i} missing question")
        if not isinstance(c.get("filters"), dict):
            errors.append(f"stable_cases: {rel}: {cid or i} filters must be a mapping")
        for key in ("expected_ids", "expected_any", "forbidden_ids"):
            if key in c and not isinstance(c[key], list):
                errors.append(f"stable_cases: {rel}: {cid or i} {key} must be a list")
        if c.get("language"):
            langs.add(str(c["language"]))
    req_ids = data.get("required_stable_ids")
    if req_ids is not None and (not isinstance(req_ids, list) or not all(isinstance(x, str) and x for x in req_ids)):
        errors.append(f"stable_cases: {rel}: required_stable_ids must be a list of strings")
    for lang in data.get("required_languages") or []:
        if str(lang) not in langs:
            errors.append(f"stable_cases: {rel}: required language {lang!r} has no cases")
    return errors


def check() -> dict:
    errors = []
    py_files = sorted(
        [p for base in ("scripts", ".agents/skills", "evals", "tests") if (ROOT / base).is_dir()
         for p in (ROOT / base).rglob("*.py") if "__pycache__" not in p.parts]
    )
    for p in py_files:
        try:
            compile(p.read_text(encoding="utf-8"), str(p), "exec")
        except SyntaxError as exc:
            errors.append(f"python syntax: {p.relative_to(ROOT)}: {exc}")
    json_files = sorted(p for p in (ROOT / "governance").rglob("*.json"))
    for p in json_files:
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"json: {p.relative_to(ROOT)}: {exc}")
    yaml_files = []
    for base in ("governance", "sources", ".agents/skills/knowledge-ingest/references"):
        if (ROOT / base).is_dir():
            yaml_files += [p for p in (ROOT / base).rglob("*.yaml") if "__pycache__" not in p.parts]
    evals_dir = ROOT / "evals"
    if evals_dir.is_dir():
        yaml_files += sorted(p for p in evals_dir.glob("*.yaml"))
    if (ROOT / ".github").is_dir():
        yaml_files += [p for p in (ROOT / ".github").rglob("*.yaml")]
    for p in sorted(set(yaml_files)):
        try:
            data = yaml.safe_load(p.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            errors.append(f"yaml: {p.relative_to(ROOT)}: {exc}")
            continue
        if p == evals_dir / "stable_cases.yaml":
            errors += _validate_stable_cases(data, p)
    md_files = []
    for name in DOC_FILES:
        if (ROOT / name).is_file():
            md_files.append(ROOT / name)
    for base in ("docs", "recipes"):
        if (ROOT / base).is_dir():
            md_files += sorted(p for p in (ROOT / base).rglob("*.md"))
    if (ROOT / ".agents/skills").is_dir():
        md_files += sorted(p for p in (ROOT / ".agents/skills").rglob("*.md"))
    links_checked = 0
    for p in sorted(set(md_files)):
        text = _strip_code(p.read_text(encoding="utf-8"))
        rel = p.relative_to(ROOT).as_posix()
        for m in LINK_RE.finditer(text):
            target = m.group(1).strip().strip("<>")
            if not target or target.startswith(("http://", "https://", "mailto:", "#", "//")) or "<" in target or ">" in target:
                continue
            target = target.split("#", 1)[0]
            if not target:
                continue
            links_checked += 1
            dest = (p.parent / target).resolve()
            try:
                dest.relative_to(ROOT.resolve())
            except ValueError:
                errors.append(f"doc link escapes repo: {rel}: {target}")
                continue
            if not dest.exists():
                errors.append(f"doc link missing: {rel}: {target}")
    return {
        "schema_version": "metax-knowledge.static-check.v1",
        "ok": not errors,
        "errors": errors,
        "python_files": len(py_files),
        "json_files": len(json_files),
        "yaml_files": len(yaml_files),
        "markdown_files": len(md_files),
        "links_checked": links_checked,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Static repository check")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    data = check()
    print(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2 if args.json else None))
    return 0 if data["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
