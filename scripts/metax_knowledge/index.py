"""SQLite index build, fingerprinting, and freshness checks."""

from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import uuid
from pathlib import Path

from .loader import (
    REPO_ROOT,
    SCHEMA_VERSION,
    TOKENIZER_VERSION,
    KnowledgeError,
    canonical_json,
    load_repo,
    sha256_text,
)
from .textmatch import expand_code_subtokens
from .vendors import resolve_card_vendor

INDEX_FORMAT_VERSION = 4
INDEX_REL = Path("artifacts") / "index" / "knowledge.sqlite3"
POSTING_TOKEN_RE = re.compile(r"[A-Za-z0-9_+./:-]+|[\u4e00-\u9fff]{2,}")


def index_path(root: Path) -> Path:
    return root / INDEX_REL


def _file_hashes(root: Path, rels: list[str]) -> str:
    items = []
    for rel in sorted(rels):
        p = root / rel
        if p.exists():
            items.append([rel, hashlib.sha256(p.read_bytes()).hexdigest()])
    return sha256_text(canonical_json(items))


def fingerprint_components(root: Path, repo=None) -> dict:
    root = Path(root).resolve()
    repo = repo or load_repo(root)
    card_rels = sorted(c["rel_path"] for c in repo.cards)
    source_rels = []
    for sub in ("registry", "snapshots", "observations"):
        d = root / "sources" / sub
        if d.exists():
            source_rels += [p.relative_to(root).as_posix() for p in sorted(d.glob("*.yaml"))]
    gov_rels = []
    g = root / "governance"
    if g.exists():
        gov_rels = [p.relative_to(root).as_posix() for p in sorted(g.rglob("*")) if p.is_file()]
    aliases = canonical_json({k: sorted(v) for k, v in sorted(repo.aliases.items())})
    return {
        "cards": _file_hashes(root, card_rels),
        "sources": _file_hashes(root, source_rels),
        "aliases": sha256_text(aliases),
        "governance": _file_hashes(root, gov_rels),
        "rules": sha256_text(canonical_json({"tokenizer": TOKENIZER_VERSION, "format": INDEX_FORMAT_VERSION, "schema": SCHEMA_VERSION})),
    }


def combined_fingerprint(components: dict) -> str:
    return sha256_text(canonical_json(components))


def expected_fingerprint(root: Path, repo=None) -> tuple[str, dict]:
    comp = fingerprint_components(root, repo)
    return combined_fingerprint(comp), comp


def _search_text(card: dict) -> str:
    fm = card["fm"]
    parts = [card["id"], fm.get("title", ""), fm.get("description", "")]
    parts += list(fm.get("aliases") or [])
    parts += list(fm.get("tags") or [])
    parts += list(fm.get("constraints") or [])
    parts += list(fm.get("public_api") or [])
    for c in fm.get("contracts") or []:
        parts += [str(c.get("id", "")), str(c.get("operator", "")), str(c.get("boundary", "")), canonical_json(c.get("match") or {})]
    for v in fm.get("variants") or []:
        parts += [str(v.get("id", "")), str(v.get("repository", "")), str(v.get("code_path", ""))]
    for cl in fm.get("claims") or []:
        parts += [str(cl.get("id", "")), str(cl.get("section", ""))]
    parts.append(card["body"])
    # Dual code-identifier indexing: keep original identifiers and add split
    # sub-tokens (camelCase/snake_case/digit boundaries) for corpus statistics.
    sub_tokens = expand_code_subtokens("\n".join(str(p) for p in parts))
    if sub_tokens:
        parts.append(sub_tokens)
    return "\n".join(str(p) for p in parts)


def build_index(root: Path | str | None = None) -> dict:
    root = Path(root or REPO_ROOT).resolve()
    repo = load_repo(root)
    fp_before, comp_before = expected_fingerprint(root, repo)
    path = index_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp.{os.getpid()}.{uuid.uuid4().hex}")
    try:
        con = sqlite3.connect(str(tmp))
        cur = con.cursor()
        cur.executescript(
            """
            CREATE TABLE metadata(key TEXT PRIMARY KEY, value TEXT);
            CREATE TABLE cards(id TEXT PRIMARY KEY, path TEXT, type TEXT, profile TEXT, domain TEXT,
              technology TEXT, status TEXT, workflow_stage TEXT, support_status TEXT, title TEXT,
              description TEXT, sha256 TEXT, fm_json TEXT, body TEXT, tags_json TEXT, search_text TEXT,
              vendor TEXT, hardware_binding TEXT);
            CREATE INDEX idx_cards_vendor ON cards(vendor);
            CREATE INDEX idx_cards_hw_binding ON cards(hardware_binding);
            CREATE TABLE card_tags(card_id TEXT, tag TEXT);
            CREATE INDEX idx_card_tags_tag ON card_tags(tag);
            CREATE INDEX idx_card_tags_card ON card_tags(card_id);
            CREATE TABLE claims(card_id TEXT, claim_id TEXT, kind TEXT, section TEXT, scope_json TEXT,
              evidence_json TEXT, locator TEXT);
            CREATE TABLE contracts(card_id TEXT, contract_id TEXT, operator TEXT, match_json TEXT,
              pending_json TEXT, boundary TEXT, variants_json TEXT);
            CREATE TABLE variants(card_id TEXT, variant_id TEXT, contract_id TEXT, variant_json TEXT);
            CREATE TABLE links(from_id TEXT, to_id TEXT, anchor TEXT, label TEXT, raw_target TEXT);
            CREATE TABLE source_refs(card_id TEXT, source_key TEXT, snapshot TEXT, observation TEXT,
              resource TEXT, locator TEXT, source_id TEXT, revision TEXT, access TEXT, license TEXT,
              verification_status TEXT);
            CREATE TABLE aliases(alias TEXT, card_id TEXT);
            CREATE TABLE fulltext(card_id TEXT, text TEXT);
            """
        )
        posting_count = 0
        for c in repo.cards:
            fm = c["fm"]
            search_text = _search_text(c)
            posting_count += len(set(POSTING_TOKEN_RE.findall(search_text.lower())))
            tags = [str(t) for t in (fm.get("tags") or [])]
            vendor_info = resolve_card_vendor(
                fm, domain=c["domain"], technology=c["technology"], gov=repo.gov
            )
            cur.execute(
                "INSERT INTO cards VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    c["id"], c["rel_path"], c["type"], c["profile"], c["domain"], c["technology"],
                    fm.get("status"), c["workflow_stage"], fm.get("support_status") or "", fm.get("title"),
                    fm.get("description"), c["sha256"], canonical_json(fm), c["body"],
                    canonical_json(tags), search_text,
                    vendor_info["vendor"], vendor_info["hardware_binding"],
                ),
            )
            cur.execute("INSERT INTO fulltext VALUES (?,?)", (c["id"], search_text))
            for tag in dict.fromkeys(tags):
                cur.execute("INSERT INTO card_tags VALUES (?,?)", (c["id"], tag))
            for cl in fm.get("claims") or []:
                cur.execute("INSERT INTO claims VALUES (?,?,?,?,?,?,?)", (
                    c["id"], cl["id"], cl.get("kind"), cl.get("section"), canonical_json(cl.get("scope") or {}),
                    canonical_json(cl.get("evidence") or []), cl.get("locator"),
                ))
            for conr in fm.get("contracts") or []:
                cur.execute("INSERT INTO contracts VALUES (?,?,?,?,?,?,?)", (
                    c["id"], conr["id"], conr["operator"], canonical_json(conr.get("match") or {}),
                    canonical_json(conr.get("pending") or []), conr.get("boundary") or "",
                    canonical_json(conr.get("variants") or []),
                ))
            for v in fm.get("variants") or []:
                cur.execute("INSERT INTO variants VALUES (?,?,?,?)", (
                    c["id"], v["id"], v.get("contract"), canonical_json(v),
                ))
            for src in fm.get("sources") or []:
                snap_id, obs_id = src.get("snapshot"), src.get("observation")
                source_id = revision = access = license_v = status = None
                if snap_id and snap_id in repo.snapshots:
                    sd = repo.snapshots[snap_id]["data"]
                    source_id = sd.get("source_id")
                    revision = sd.get("revision")
                    status = sd.get("retrieval_status")
                    reg = repo.sources.get(source_id, {}).get("data", {})
                    access, license_v = reg.get("access"), reg.get("license")
                elif obs_id and obs_id in repo.observations:
                    od = repo.observations[obs_id]["data"]
                    source_id = od.get("source_id")
                    status = od.get("verification_status")
                    reg = repo.sources.get(source_id, {}).get("data", {})
                    access, license_v = reg.get("access"), reg.get("license")
                cur.execute("INSERT INTO source_refs VALUES (?,?,?,?,?,?,?,?,?,?,?)", (
                    c["id"], src["key"], snap_id, obs_id, src.get("resource"), src.get("locator"),
                    source_id, revision, access, license_v, status,
                ))
            for l in c["links"]:
                cur.execute("INSERT INTO links VALUES (?,?,?,?,?)", (
                    c["id"], l.get("target_id"), l.get("anchor"), l.get("label"), l.get("raw_target") or l.get("anchor"),
                ))
        for alias, ids in sorted(repo.aliases.items()):
            for cid in ids:
                cur.execute("INSERT INTO aliases VALUES (?,?)", (alias, cid))
        meta = {
            "schema_version": SCHEMA_VERSION,
            "index_format_version": str(INDEX_FORMAT_VERSION),
            "tokenizer": TOKENIZER_VERSION,
            "fingerprint": fp_before,
            "components": canonical_json(comp_before),
            "card_count": str(len(repo.cards)),
            "posting_count": str(posting_count),
        }
        for k, v in meta.items():
            cur.execute("INSERT INTO metadata VALUES (?,?)", (k, v))
        con.commit()
        con.close()
        # Recheck inputs after build; discard temp if changed.
        fp_after, _ = expected_fingerprint(root, load_repo(root))
        if fp_after != fp_before:
            raise KnowledgeError("index.input_changed", "inputs changed during index build; temporary index discarded", hint="重新运行 knowledge_index.py build", exit_code=6)
        os.replace(tmp, path)
        return {"path": str(path), "fingerprint": fp_before, "components": comp_before, "card_count": len(repo.cards)}
    finally:
        if tmp.exists():
            tmp.unlink()


def read_metadata(path: Path) -> dict:
    try:
        con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        rows = con.execute("SELECT key, value FROM metadata").fetchall()
        # touch core table to detect obvious corruption
        con.execute("SELECT count(*) FROM cards").fetchone()
        con.close()
    except sqlite3.Error as exc:
        raise KnowledgeError("index_corrupt", f"index unreadable or corrupt: {exc}", hint="运行 knowledge_index.py build", exit_code=3) from exc
    meta = dict(rows)
    try:
        meta["components_parsed"] = json.loads(meta.get("components", "{}"))
    except json.JSONDecodeError as exc:
        raise KnowledgeError("index_corrupt", f"index metadata corrupt: {exc}", hint="运行 knowledge_index.py build", exit_code=3) from exc
    return meta


def status_info(root: Path | str | None = None) -> dict:
    root = Path(root or REPO_ROOT).resolve()
    repo = load_repo(root)
    exp_fp, exp_comp = expected_fingerprint(root, repo)
    path = index_path(root)
    data = {
        "knowledge_root": str(root),
        "index_path": str(path),
        "expected": exp_fp,
        "actual": None,
        "index_exists": path.exists(),
        "stale": True,
        "changed_components": sorted(exp_comp),
        "component_diff": {k: {"expected": exp_comp[k], "actual": None} for k in sorted(exp_comp)},
        "rebuild_command": "python3 scripts/knowledge_index.py build",
    }
    if path.exists():
        try:
            meta = read_metadata(path)
        except KnowledgeError as exc:
            data["corrupt"] = True
            data["error"] = exc.message
            return data
        actual = meta.get("fingerprint")
        comp_actual = meta.get("components_parsed") or {}
        changed = sorted(k for k in set(exp_comp) | set(comp_actual) if exp_comp.get(k) != comp_actual.get(k))
        data.update({
            "actual": actual,
            "stale": actual != exp_fp or bool(changed),
            "changed_components": changed,
            "component_diff": {k: {"expected": exp_comp.get(k), "actual": comp_actual.get(k)} for k in changed},
            "card_count": int(meta.get("card_count", "0") or 0),
        })
    return data


def open_valid_index(root: Path | str | None = None):
    root = Path(root or REPO_ROOT).resolve()
    repo = load_repo(root)
    exp_fp, exp_comp = expected_fingerprint(root, repo)
    path = index_path(root)
    if not path.exists():
        raise KnowledgeError("index_missing", "knowledge index is missing", hint="运行 python3 scripts/knowledge_index.py build", exit_code=3)
    meta = read_metadata(path)
    actual = meta.get("fingerprint")
    if actual != exp_fp:
        comp_actual = meta.get("components_parsed") or {}
        changed = sorted(k for k in set(exp_comp) | set(comp_actual) if exp_comp.get(k) != comp_actual.get(k))
        raise KnowledgeError(
            "index_stale",
            f"knowledge index is stale; changed components: {', '.join(changed)}",
            hint="运行 python3 scripts/knowledge_index.py build",
            exit_code=3,
            details={"changed_components": changed, "expected": exp_fp, "actual": actual},
        )
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con, meta, repo
