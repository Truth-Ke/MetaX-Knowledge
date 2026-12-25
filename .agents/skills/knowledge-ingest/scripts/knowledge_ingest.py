#!/usr/bin/env python3
"""MetaX-Knowledge ingest/sync CLI with the cannbot knowledge-ingest surface."""

from __future__ import annotations

import argparse
import copy
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import yaml

SCRIPT_FILE = Path(__file__).resolve()


def _load_compat() -> Path:
    for parent in (SCRIPT_FILE, *SCRIPT_FILE.parents):
        compat_dir = parent / ".agents" / "skills" / "knowledge-query" / "scripts"
        if (compat_dir / "compat.py").is_file():
            if str(compat_dir) not in sys.path:
                sys.path.insert(0, str(compat_dir))
            return parent
    raise ValueError(f"cannot locate MetaX-Knowledge repository from {SCRIPT_FILE}")


REPO_ROOT = _load_compat()
import compat  # noqa: E402
from metax_knowledge.scope_gate import evaluate_card_scope  # noqa: E402
from metax_knowledge.ingest import sync_indexes as metax_sync_indexes  # noqa: E402
from metax_knowledge.loader import (  # noqa: E402
    KnowledgeError,
    index_dirs,
    load_governance,
    load_repo,
    route_for_rel,
    validate_schema,
)

sys.dont_write_bytecode = True


def atomic_create_card(path: Path, content: str) -> None:
    if path.is_symlink() or path.exists():
        raise ValueError(f"refusing to overwrite existing card: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_value = tempfile.mkstemp(
        prefix=f"{path.name}.", suffix=".tmp", dir=path.parent
    )
    temporary = Path(temporary_value)
    try:
        os.fchmod(descriptor, 0o644)
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        try:
            os.link(temporary, path)
        except FileExistsError as exc:
            raise ValueError(f"refusing to overwrite existing card: {path}") from exc
    finally:
        temporary.unlink(missing_ok=True)


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_value = tempfile.mkstemp(
        prefix=f"{path.name}.", suffix=".tmp", dir=path.parent
    )
    temporary = Path(temporary_value)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(content)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _looks_like_observation(root: Path, source: str) -> bool:
    if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", source):
        return False
    parts = tuple(part for part in Path(source).parts if part != ".")
    if parts[:2] == ("sources", "observations"):
        return True
    target = (root / source).resolve()
    try:
        target.relative_to(root.resolve())
    except ValueError:
        return False
    if target.is_file() and target.suffix.lower() in (".yaml", ".yml"):
        try:
            data = yaml.safe_load(target.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError):
            return False
        if isinstance(data, dict) and str(data.get("kind", "")).lower() in ("experiment", "observation"):
            return True
    return False


def _doc_claim_evidence_keys(raw: list[str], source_count: int) -> list[str]:
    if source_count < 1:
        raise ValueError("--doc-claim requires at least one --source")
    if not raw:
        if source_count == 1:
            return ["source-1"]
        raise ValueError(
            "--doc-claim requires --doc-claim-evidence with 1-based --source positions "
            "(e.g. 1,2) when multiple --source values are given"
        )
    selected: set[int] = set()
    for item in raw:
        for token in str(item).split(","):
            value = token.strip()
            if not value.isdigit():
                raise ValueError(
                    "--doc-claim-evidence expects 1-based --source positions, "
                    f"got {value!r}"
                )
            index = int(value)
            if not 1 <= index <= source_count:
                raise ValueError(
                    f"--doc-claim-evidence position {index} is out of range for "
                    f"{source_count} --source value(s)"
                )
            selected.add(index)
    return [f"source-{index}" for index in sorted(selected)]


def create(args: argparse.Namespace) -> int:
    root = compat.resolve_compat_root(args.knowledge_root, __file__)
    relative = Path(args.path)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError(f"card path must stay inside knowledge/: {args.path}")
    target = (root / relative).resolve()
    knowledge_root = (root / "knowledge").resolve()
    if knowledge_root not in target.parents:
        raise ValueError("target escapes knowledge root")
    if target != (root / relative):
        raise ValueError("card path must not traverse symbolic links")
    gov = load_governance(root)
    route = route_for_rel(relative.as_posix(), gov)
    if route is None:
        raise ValueError("card path must not be a navigation index")
    body_path = Path(args.body_file).resolve()
    body = body_path.read_text(encoding="utf-8").strip()
    if not body:
        raise ValueError("--body-file must contain distilled knowledge")
    title = args.title.strip()
    description = args.description.strip()
    if not title:
        raise ValueError("--title must not be empty")
    if not description:
        raise ValueError("--description must not be empty")
    if args.status != "draft":
        raise ValueError(
            "only draft cards can be created by the compatibility ingest CLI; "
            "stable/deprecated status is changed through maintainer PR review"
        )
    if args.verified_by or args.verified_at:
        raise ValueError(
            "--verified-by/--verified-at are not supported; verified is optional and only records real reviewer/process identity and time"
        )
    if args.cann_version:
        raise ValueError("--cann-version is not supported by the MetaX-Knowledge card schema")
    if args.doc_claim_evidence and not args.doc_claim:
        raise ValueError("--doc-claim-evidence requires --doc-claim")
    tags = [str(tag).strip() for tag in args.tag if str(tag).strip()]
    if not tags:
        raise ValueError("--tag requires at least one non-empty value")
    if not any(tag.startswith("verify.") for tag in tags):
        tags.append("verify.unverified")
    allowed_platforms = set((gov["values"].get("platforms") or [])) | {"unknown", "any"}
    platforms = list(args.platform)
    for platform in platforms:
        if platform not in allowed_platforms:
            raise ValueError(f"unknown platform: {platform}")
    stamp = datetime.now(timezone.utc).date().isoformat()
    metadata: dict[str, object] = {
        "type": route["okf_type"],
        "title": title,
        "description": description,
        "tags": tags,
        "status": "draft",
        "created_at": stamp,
        "updated_at": stamp,
        "sources": [
            {"key": f"source-{index}", "resource": url}
            for index, url in enumerate(args.source, start=1)
        ],
        "claims": [],
    }
    if route["profile"] != "glossaries":
        metadata["platforms"] = platforms
    if args.alias:
        metadata["aliases"] = list(args.alias)
    if route["profile"] == "interoperability":
        if not args.source_technology or not args.target_technology:
            raise ValueError("interoperability requires source and target technology")
        metadata["source_technology"] = args.source_technology
        metadata["target_technology"] = args.target_technology
    if args.replaced_by:
        metadata["replaced_by"] = args.replaced_by
    scope_data = None
    if args.scope_file:
        scope_path = Path(args.scope_file).resolve()
        scope = yaml.safe_load(scope_path.read_text(encoding="utf-8"))
        if not isinstance(scope, dict):
            raise ValueError("--scope-file must contain a mapping")
        scope_data = scope
        if not args.doc_claim:
            metadata["scope"] = scope
    if args.doc_claim:
        if route["okf_type"] not in ("Concept", "Guide"):
            raise ValueError(
                "--doc-claim only supports ordinary Concept/Guide drafts; "
                "use explicit claims/scope/contracts/variants for other card types"
            )
        if not args.source:
            raise ValueError("--doc-claim requires at least one --source")
        if any(
            _looks_like_observation(root, str(source)) for source in args.source
        ) or any(
            part.lower() in ("observation", "observations") for part in relative.parts
        ):
            raise ValueError(
                "--doc-claim cannot declare observation/experiment evidence; "
                "keep explicit experiment claims and observation binding"
            )
        evidence_keys = _doc_claim_evidence_keys(
            args.doc_claim_evidence, len(args.source)
        )
        if args.scope_file:
            if platforms:
                raise ValueError("--doc-claim: use --platform or --scope-file, not both")
            claim_scope = copy.deepcopy(scope_data)
            if "platforms" not in claim_scope:
                raise ValueError("--doc-claim requires explicit platforms in --scope-file")
            scope_plats = claim_scope["platforms"]
            metadata["platforms"] = (
                list(scope_plats) if isinstance(scope_plats, list) else [scope_plats]
            )
        else:
            claim_scope = {"platforms": platforms if platforms else "unknown"}
            if not platforms:
                metadata["platforms"] = ["unknown"]
        headings = re.findall(r"^#{1,6}\s+(.+?)\s*$", body, re.M)
        if not headings:
            raise ValueError(
                "--doc-claim requires a Markdown heading in --body-file to anchor the claim"
            )
        claim = {
            "id": "doc-1",
            "kind": "doc",
            "section": headings[0].strip(),
            "scope": claim_scope,
            "evidence": evidence_keys,
        }
        metadata["claims"] = [claim]
        print(
            f"draft doc claim for review: section={claim['section']!r} "
            f"scope={claim_scope} evidence={','.join(evidence_keys)}",
            file=sys.stderr,
        )
    issues = validate_schema(metadata, gov["schemas"]["card"], relative.as_posix())
    if issues:
        first = issues[0]
        raise ValueError(f"{first['code']}: {first['message']}")
    scope_res = evaluate_card_scope(metadata, body, relative.as_posix(), gov=gov)
    if not scope_res["ok"]:
        first_v = scope_res["violations"][0]
        raise ValueError(f"scope_gate.{first_v['rule']}: {first_v['message']}")
    rendered = (
        "---\n"
        + yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False).rstrip()
        + "\n---\n\n"
        + body
        + "\n"
    )
    if args.dry_run:
        sys.stdout.write(rendered)
        return 0
    atomic_create_card(target, rendered)
    print(target)
    return 0


def sync_indexes(args: argparse.Namespace) -> int:
    root = compat.resolve_compat_root(args.knowledge_root, __file__)
    result = metax_sync_indexes(root, check=args.check)
    if result.get("errors"):
        details = "; ".join(
            f"{error.get('path')}: {error.get('message')}"
            for error in result["errors"]
        )
        raise ValueError(details)
    stale = list(result.get("changed") or []) + list(result.get("missing") or [])
    total = len(index_dirs(load_repo(root)))
    if args.check:
        for relative in stale:
            print(f"stale index: {relative}")
        print(f"Checked {total} indexes, stale {len(stale)}")
        return 1 if stale else 0
    print(f"Synchronized {len(stale)} indexes, unchanged {total - len(stale)}")
    return 0


def build_graph(args: argparse.Namespace) -> int:
    root = compat.resolve_compat_root(args.knowledge_root, __file__)
    repo = load_repo(root)
    nodes = []
    edge_keys: set[tuple[str, str]] = set()
    for card in repo.cards:
        metadata = card["fm"]
        nodes.append(
            {
                "id": card["id"],
                "type": metadata.get("type"),
                "profile": card["profile"],
                "title": metadata.get("title"),
                "status": metadata.get("status"),
                "tags": metadata.get("tags", []),
            }
        )
        for link in card["links"]:
            target_id = link.get("target_id")
            if target_id and target_id != card["id"]:
                edge_keys.add((card["id"], target_id))
    nodes.sort(key=lambda node: node["id"])
    edges = [
        {"source": source, "relation": "links_to", "target": target}
        for source, target in sorted(edge_keys)
    ]
    output = (root / "artifacts" / "graphs" / "graph.json").resolve()
    graphs_root = (root / "artifacts" / "graphs").resolve()
    if graphs_root not in output.parents:
        raise ValueError("graph audit output must stay under artifacts/graphs/")
    payload = {"schema_version": 1, "nodes": nodes, "edges": edges}
    atomic_write(output, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    print(f"output={output} nodes={len(nodes)} edges={len(edges)}")
    return 0


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    result.add_argument("--knowledge-root")
    sub = result.add_subparsers(dest="command", required=True)
    command = sub.add_parser("create", allow_abbrev=False)
    command.add_argument("--path", required=True)
    command.add_argument("--title", required=True)
    command.add_argument("--description", required=True)
    command.add_argument("--tag", action="append", required=True)
    command.add_argument("--status", choices=["draft", "stable", "deprecated"], default="draft")
    command.add_argument("--source", action="append", default=[])
    command.add_argument("--platform", action="append", default=[])
    command.add_argument("--verified-by")
    command.add_argument("--verified-at")
    command.add_argument("--cann-version", action="append", default=[])
    command.add_argument("--alias", action="append", default=[])
    command.add_argument("--source-technology")
    command.add_argument("--target-technology")
    command.add_argument("--replaced-by")
    command.add_argument("--scope-file")
    command.add_argument("--body-file", required=True)
    command.add_argument("--dry-run", action="store_true")
    command.add_argument(
        "--doc-claim",
        action="store_true",
        help="generate a minimal doc claim for a single-scope Concept or Guide draft",
    )
    command.add_argument(
        "--doc-claim-evidence",
        action="append",
        default=[],
        metavar="N[,N...]",
        help=(
            "1-based --source positions used as the doc claim evidence; "
            "required with multiple --source values and never defaults to all sources"
        ),
    )
    command.set_defaults(handler=create)
    indexes = sub.add_parser("sync-indexes", allow_abbrev=False)
    indexes.add_argument("--check", action="store_true")
    indexes.set_defaults(handler=sync_indexes)
    graph = sub.add_parser("build-graph", allow_abbrev=False)
    graph.set_defaults(handler=build_graph)
    return result


def main(argv: list[str] | None = None) -> int:
    try:
        cleaned, explicit = compat.extract_knowledge_root(
            sys.argv[1:] if argv is None else argv
        )
        args = parser().parse_args(cleaned)
        args.knowledge_root = explicit
        return args.handler(args)
    except (OSError, ValueError, yaml.YAMLError, KnowledgeError) as exc:
        if isinstance(exc, KnowledgeError):
            message = exc.message + (f" ({exc.hint})" if exc.hint else "")
        else:
            message = str(exc)
        print(f"error: {message}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
