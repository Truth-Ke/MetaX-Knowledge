#!/usr/bin/env python3
"""Unified read-only query CLI (Query v1 contract)."""

from __future__ import annotations

import argparse
import json
import os
import shlex
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from metax_knowledge import query as Q  # noqa: E402
from metax_knowledge.index import status_info  # noqa: E402
from metax_knowledge.loader import REPO_ROOT, KnowledgeError, resolve_knowledge_root  # noqa: E402


def add_filter_args(p, *, offline_only: bool = True):
    p.add_argument("--query", dest="query_opt", default=None)
    p.add_argument("--domain")
    p.add_argument("--technology")
    p.add_argument("--profile")
    p.add_argument("--platform")
    p.add_argument("--sdk")
    p.add_argument("--framework")
    p.add_argument("--branch")
    p.add_argument("--vendor")
    p.add_argument("--hardware-binding")
    p.add_argument("--vendor-only", action="store_true")
    p.add_argument("--tag", dest="tags", action="append", default=[])
    if offline_only:
        p.add_argument("--commit")
        p.add_argument("--operator")
        p.add_argument("--contract", action="append", default=[])
        p.add_argument("--strict", action="store_true")
        p.add_argument("--status", default=None)
        p.add_argument("--knowledge-home", default=None)
        p.add_argument("--include-excluded", action="store_true")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--json", action="store_true")


def build_parser():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--knowledge-root", default=argparse.SUPPRESS)
    parser = argparse.ArgumentParser(description="MetaX-Knowledge Query v1")
    parser.add_argument("--knowledge-root", default=None)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("status", parents=[common]).add_argument("--json", action="store_true")
    p = sub.add_parser("discover", parents=[common])
    for flag in ("--domain", "--technology", "--profile", "--platform", "--branch", "--framework", "--sdk", "--status", "--vendor", "--hardware-binding"):
        p.add_argument(flag)
    p.add_argument("--vendor-only", action="store_true")
    p.add_argument("--tag", dest="tags", action="append", default=[])
    p.add_argument("--knowledge-home", default=None)
    p.add_argument("--include-excluded", action="store_true")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("search", parents=[common])
    p.add_argument("text", nargs="?")
    add_filter_args(p)
    p = sub.add_parser("read", parents=[common])
    p.add_argument("id")
    p.add_argument("--status")
    p.add_argument("--expect-sha256")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("related", parents=[common])
    p.add_argument("id")
    p.add_argument("--status")
    p.add_argument("--hops", type=int, default=1)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("sources", parents=[common])
    p.add_argument("id")
    p.add_argument("--status")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("matrix", parents=[common])
    p.add_argument("--status", default=None)
    p.add_argument("--platform")
    p.add_argument("--branch")
    p.add_argument("--framework")
    p.add_argument("--domain")
    p.add_argument("--technology")
    p.add_argument("--vendor")
    p.add_argument("--hardware-binding")
    p.add_argument("--vendor-only", action="store_true")
    p.add_argument("--query", dest="query_opt", default=None)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("unified", parents=[common])
    p.add_argument("text", nargs="?")
    add_filter_args(p, offline_only=False)
    p.add_argument("--knowledge-key", default=None)
    p.add_argument("--knowledge-home", default=None)
    p.add_argument("--allow-approximate", action="store_true")
    p.add_argument("--include-excluded", action="store_true")
    from metax_knowledge.online import DEFAULT_MAX_TOTAL_CHARS
    p.add_argument("--max-total-chars", type=int, default=DEFAULT_MAX_TOTAL_CHARS)
    p.add_argument("--no-offline", action="store_true")
    p.add_argument("--no-online", action="store_true")
    return parser


def filters_from(args):
    raw = {
        "query": getattr(args, "text", None) or getattr(args, "query_opt", None),
        "domain": getattr(args, "domain", None),
        "technology": getattr(args, "technology", None),
        "profile": getattr(args, "profile", None),
        "platform": getattr(args, "platform", None),
        "sdk": getattr(args, "sdk", None),
        "framework": getattr(args, "framework", None),
        "branch": getattr(args, "branch", None),
        "commit": getattr(args, "commit", None),
        "operator": getattr(args, "operator", None),
        "contracts": getattr(args, "contract", []) or [],
        "strict": getattr(args, "strict", False),
        "status": getattr(args, "status", None),
        "tags": getattr(args, "tags", []) or [],
        "vendor": getattr(args, "vendor", None),
        "hardware_binding": getattr(args, "hardware_binding", None),
        "vendor_only": getattr(args, "vendor_only", False),
    }
    return {k: v for k, v in raw.items() if v not in (None, [], False)}


def _project_env_platform(text: str) -> str | None:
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
            if token.startswith("CANNBOT_KNOWLEDGE_PLATFORM="):
                return token.split("=", 1)[1].strip() or None
    return None


def default_platform(cwd: Path | None = None) -> str | None:
    configured = (os.environ.get("CANNBOT_KNOWLEDGE_PLATFORM") or "").strip()
    if configured:
        return configured
    cur = (cwd or Path.cwd()).resolve()
    for parent in (cur, *cur.parents):
        env_file = parent / ".cannbot" / "knowledge.env"
        if env_file.is_file():
            try:
                value = _project_env_platform(env_file.read_text(encoding="utf-8"))
            except OSError as exc:
                raise KnowledgeError("root.config_invalid", f"无法读取 {env_file}: {exc}", exit_code=3)
            if value:
                return value
            break
    for parent in (cur, *cur.parents):
        cfg = parent / ".metax-knowledge" / "config.json"
        if cfg.is_file():
            try:
                data = json.loads(cfg.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                return None
            if isinstance(data, dict):
                value = data.get("default_platform")
                if isinstance(value, str) and value.strip():
                    return value.strip()
            break
    return None


def emit(args, command, data, *, index_fingerprint=None, filters=None, warnings=None):
    all_warnings = list(warnings or [])
    if isinstance(data, dict):
        for warning in data.get("warnings") or []:
            if warning not in all_warnings:
                all_warnings.append(warning)
    payload = {
        "schema_version": Q.SCHEMA_VERSION,
        "command": command,
        "index_fingerprint": index_fingerprint,
        "filters": filters or {},
        "data": data,
        "warnings": all_warnings,
        "error": None,
    }
    if getattr(args, "json", False):
        print(json.dumps(payload, ensure_ascii=False, sort_keys=True))
    else:
        if command == "search":
            for h in (data or {}).get("hits", []):
                marker = "\tlocal_only=true" if h.get("local_only") else ""
                print(f"{h['id']}\t{h['match_level']}\t{h['title']}{marker}")
        elif command == "read":
            if (data or {}).get("local_only"):
                print(f"local_only: true ({data.get('distribution_scope')})")
            print(data.get("body", ""))
        elif command == "matrix":
            for r in (data or {}).get("rows", []):
                print(f"{r['id']}\t{r.get('support_status')}\t{'; '.join(r.get('public_api') or [])}")
        else:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        for warning in all_warnings:
            print(f"WARNING: {warning}", file=sys.stderr)
    return 0


def _index_fingerprint(root):
    con, meta, _ = Q.open_valid_index(root)
    con.close()
    return meta.get("fingerprint")


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    command = args.command
    filters = {}
    try:
        if command == "unified":
            root, root_source = (
                (None, None)
                if args.no_offline
                else resolve_knowledge_root(getattr(args, "knowledge_root", None))
            )
        else:
            root, root_source = resolve_knowledge_root(getattr(args, "knowledge_root", None))
        if command == "status":
            data = status_info(root)
            data["root_source"] = root_source
            data["script_root"] = str(REPO_ROOT)
            return emit(args, command, data, index_fingerprint=data.get("actual"))
        if command == "discover":
            filters = filters_from(args)
            batch = Q.QueryBatch(
                root,
                knowledge_home=getattr(args, "knowledge_home", None),
                apply_exclusions=False if getattr(args, "include_excluded", False) else None,
            )
            try:
                filters = Q.normalize_filters(filters, batch.repo, allow_empty=True)
                data = batch.discover(filters)
                fingerprint = batch.fingerprint
            finally:
                batch.close()
            return emit(args, command, data, index_fingerprint=fingerprint, filters=filters)
        if command == "search":
            filters = filters_from(args)
            batch = Q.QueryBatch(
                root,
                knowledge_home=getattr(args, "knowledge_home", None),
                apply_exclusions=False if getattr(args, "include_excluded", False) else None,
            )
            try:
                if not filters.get("platform"):
                    fallback = default_platform()
                    if fallback:
                        from metax_knowledge.vendors import exclusive_vendor_for_route, vendor_for_platform
                        fb_norm = fallback.lower()
                        fb_vendor = vendor_for_platform(fb_norm, batch.repo.gov)
                        req_vendor = str(filters.get("vendor") or "").strip().lower() or None
                        route_vendor = exclusive_vendor_for_route(
                            str(filters.get("domain") or ""),
                            str(filters.get("technology") or ""),
                            batch.repo.gov,
                        )
                        hw_binding = str(filters.get("hardware_binding") or "").strip().lower() or None
                        vendor_compatible = (req_vendor is None or req_vendor == fb_vendor)
                        route_compatible = (route_vendor is None or route_vendor == fb_vendor)
                        if vendor_compatible and route_compatible and hw_binding != "hardware_agnostic":
                            filters["platform"] = fb_norm
                filters = Q.normalize_filters(filters, batch.repo)
                data = batch.search(filters, limit=args.limit)
                fingerprint = batch.fingerprint
            finally:
                batch.close()
            return emit(args, command, data, index_fingerprint=fingerprint, filters=filters)
        if command == "read":
            data = Q.cmd_read(root, args.id, status=args.status, expect_sha256=args.expect_sha256)
            filters = {"id": args.id, "status": args.status or "stable"}
            return emit(args, command, data, index_fingerprint=_index_fingerprint(root), filters=filters)
        if command == "related":
            data = Q.cmd_related(root, args.id, status=args.status, hops=args.hops)
            filters = {"id": args.id, "status": args.status or "stable", "hops": args.hops}
            return emit(args, command, data, index_fingerprint=_index_fingerprint(root), filters=filters)
        if command == "sources":
            data = Q.cmd_sources(root, args.id, status=args.status)
            filters = {"id": args.id, "status": args.status or "stable"}
            return emit(args, command, data, index_fingerprint=_index_fingerprint(root), filters=filters)
        if command == "matrix":
            filters = filters_from(args)
            con, meta, repo = Q.open_valid_index(root)
            try:
                filters = Q.normalize_filters(filters, repo, allow_empty=True)
            finally:
                con.close()
            data = Q.cmd_matrix(root, filters)
            return emit(args, command, data, index_fingerprint=meta.get("fingerprint"), filters=filters)
        if command == "unified":
            from metax_knowledge.online import unified_search
            filters = filters_from(args)
            data = unified_search(
                root,
                query=filters.get("query"),
                domain=filters.get("domain"),
                technology=filters.get("technology"),
                profile=filters.get("profile"),
                platform=filters.get("platform"),
                sdk=filters.get("sdk"),
                framework=filters.get("framework"),
                branch=filters.get("branch"),
                vendor=filters.get("vendor"),
                hardware_binding=filters.get("hardware_binding"),
                vendor_only=bool(filters.get("vendor_only")),
                knowledge_key=args.knowledge_key,
                allow_approximate=args.allow_approximate,
                max_total_chars=args.max_total_chars,
                include_offline=not args.no_offline,
                include_online=not args.no_online,
                limit=args.limit,
                knowledge_home=args.knowledge_home,
                tags=filters.get("tags"),
                apply_exclusions=False if args.include_excluded else None,
            )
            return emit(args, command, data, filters=filters)
    except KnowledgeError as exc:
        payload = {
            "schema_version": Q.SCHEMA_VERSION,
            "command": command,
            "index_fingerprint": None,
            "filters": filters,
            "data": None,
            "warnings": [],
            "error": exc.as_dict(),
        }
        if getattr(args, "json", False):
            print(json.dumps(payload, ensure_ascii=False, sort_keys=True))
        else:
            print(f"ERROR {exc.code}: {exc.message}" + (f" ({exc.hint})" if exc.hint else ""), file=sys.stderr)
        return exc.exit_code
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
