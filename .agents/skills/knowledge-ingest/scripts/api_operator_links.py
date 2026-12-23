#!/usr/bin/env python3
"""Discover API <-> operator candidate links; never emits verified call edges."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
from metax_knowledge.loader import KnowledgeError, canonical_json, load_repo, resolve_knowledge_root  # noqa: E402

TOKEN_RE = re.compile(r"^[A-Za-z0-9_.:-]{5,}$")


def _tokens(meta: dict, extra=()) -> list[str]:
    vals = []
    for v in list(meta.get("aliases") or []) + list(meta.get("public_api") or []) + list(extra):
        s = str(v).strip()
        if TOKEN_RE.match(s):
            vals.append(s)
    return sorted(set(vals))


def discover(root: Path) -> dict:
    repo = load_repo(root)
    apis = [c for c in repo.cards if c["type"] == "API"]
    ops = [c for c in repo.cards if c["type"] == "Operator"]
    linked = set()
    for card in repo.cards:
        for link in card["links"]:
            if link.get("target_id"):
                linked.add((card["id"], link["target_id"]))
    candidates = []
    for api in apis:
        api_fm = api["fm"]
        api_tokens = _tokens(api_fm)
        api_text = (api["body"] + "\n" + canonical_json(api_fm)).casefold()
        for op in ops:
            op_fm = op["fm"]
            op_tokens = _tokens(op_fm, [c.get("operator") for c in op_fm.get("contracts") or []])
            op_text = (op["body"] + "\n" + canonical_json(op_fm)).casefold()
            ev = []
            if (api["id"], op["id"]) in linked or (op["id"], api["id"]) in linked:
                ev.append("markdown_link")
            for tok in api_tokens:
                if tok.casefold() in op_text:
                    ev.append(f"api_symbol_in_operator:{tok}")
            for tok in op_tokens:
                if tok.casefold() in api_text:
                    ev.append(f"operator_symbol_in_api:{tok}")
            if ev:
                candidates.append({
                    "api": api["id"], "operator": op["id"],
                    "status": "candidate", "reviewed": False,
                    "evidence": sorted(set(ev)),
                    "note": "Unreviewed candidate discovered from symbols/links; not a verified call edge.",
                })
    candidates.sort(key=lambda x: (x["api"], x["operator"]))
    return {
        "schema_version": "metax-knowledge.api-operator-candidates.v1",
        "source": "card_symbols_and_links",
        "candidate_count": len(candidates),
        "verified_call_edges": [],
        "candidates": candidates,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="Discover API/operator candidate links")
    ap.add_argument("--knowledge-root", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        root, _ = resolve_knowledge_root(args.knowledge_root)
        data = discover(root)
        if args.out:
            out = Path(args.out)
            if not out.is_absolute():
                out = root / out
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        if args.json or not args.out:
            print(json.dumps(data, ensure_ascii=False, sort_keys=True))
        else:
            print(f"candidates={data['candidate_count']} verified_call_edges=0 out={args.out}")
        return 0
    except KnowledgeError as exc:
        print(json.dumps({"ok": False, "error": exc.as_dict()}, ensure_ascii=False, sort_keys=True) if args.json else f"ERROR {exc.code}: {exc.message}", file=sys.stderr if not args.json else sys.stdout)
        return exc.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
