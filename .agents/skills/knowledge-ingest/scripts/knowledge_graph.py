#!/usr/bin/env python3
"""Regenerate deterministic forward/reverse relation graph from Markdown card links."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
from metax_knowledge.loader import KnowledgeError, load_repo, resolve_knowledge_root  # noqa: E402


def build_graph(root: Path) -> dict:
    repo = load_repo(root)
    nodes = {}
    forward: dict[str, list] = defaultdict(list)
    reverse: dict[str, list] = defaultdict(list)
    seen = set()
    for card in repo.cards:
        nodes[card["id"]] = {
            "id": card["id"], "path": card["rel_path"], "type": card["type"],
            "status": card["fm"].get("status"), "workflow_stage": card["workflow_stage"],
            "local_only": bool(card["fm"].get("local_only")),
        }
    for card in repo.cards:
        for link in card["links"]:
            tid = link.get("target_id")
            if not tid:
                continue
            key = (card["id"], tid, link.get("anchor") or "", link.get("label") or "")
            if key in seen:
                continue
            seen.add(key)
            forward[card["id"]].append({"to": tid, "anchor": link.get("anchor") or "", "label": link.get("label") or ""})
            reverse[tid].append({"from": card["id"], "anchor": link.get("anchor") or "", "label": link.get("label") or ""})
    fwd = {k: sorted(v, key=lambda x: (x["to"], x["anchor"], x["label"])) for k, v in sorted(forward.items())}
    rev = {k: sorted(v, key=lambda x: (x["from"], x["anchor"], x["label"])) for k, v in sorted(reverse.items())}
    return {
        "schema_version": "metax-knowledge.graph.v1",
        "source": "markdown_links",
        "node_count": len(nodes),
        "edge_count": len(seen),
        "nodes": [nodes[k] for k in sorted(nodes)],
        "forward": fwd,
        "reverse": rev,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="MetaX-Knowledge graph export")
    ap.add_argument("--knowledge-root", default=None)
    ap.add_argument("--out", default="artifacts/graph/knowledge-graph.json")
    ap.add_argument("--check", action="store_true", help="compare regenerated graph with --out instead of writing")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        root, _ = resolve_knowledge_root(args.knowledge_root)
        out = Path(args.out)
        if not out.is_absolute():
            out = root / out
        text = json.dumps(build_graph(root), ensure_ascii=False, indent=2, sort_keys=True) + "\n"
        if args.check:
            if not out.exists():
                raise KnowledgeError("graph.missing", f"graph output missing: {out}", hint="运行 knowledge_graph.py 导出", exit_code=3)
            ok = out.read_text(encoding="utf-8") == text
            result = {"ok": ok, "out": str(out), "sha256": hashlib.sha256(text.encode()).hexdigest()}
            print(json.dumps(result, ensure_ascii=False, sort_keys=True) if args.json else f"graph check {'PASS' if ok else 'DIFF'}")
            return 0 if ok else 1
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(out.name + f".tmp.{os.getpid()}")
        tmp.write_text(text, encoding="utf-8")
        os.replace(tmp, out)
        data = json.loads(text)
        result = {"ok": True, "out": str(out), "nodes": data["node_count"], "edges": data["edge_count"], "sha256": hashlib.sha256(text.encode()).hexdigest()}
        print(json.dumps(result, ensure_ascii=False, sort_keys=True) if args.json else f"graph nodes={data['node_count']} edges={data['edge_count']} out={out}")
        return 0
    except KnowledgeError as exc:
        print(json.dumps({"ok": False, "error": exc.as_dict()}, ensure_ascii=False, sort_keys=True) if args.json else f"ERROR {exc.code}: {exc.message}", file=sys.stderr if not args.json else sys.stdout)
        return exc.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
