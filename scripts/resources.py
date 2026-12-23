"""Offline snapshot/observation resource verify and restore (no network)."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from metax_knowledge.loader import REPO_ROOT, KnowledgeError, clean_git_env, load_yaml_file, load_governance, resolve_knowledge_root, validate_schema  # noqa: E402


SOURCE_REPO_NAMES = {
    "metax-sglang": ["metax_sglang", "sglang"],
    "metax-vllm": ["MetaX-MACA/vLLM-metax", "vLLM-metax", "vllm-metax", "vllm_metax", "vllm"],
    "mcoplib": ["mcoplib"],
}
SOURCE_ENV_KEYS = {
    "metax-kernelwiki": ["METAX_KERNELWIKI_REPO"],
    "metax-sglang-wiki": ["METAX_SGLANG_WIKI_REPO"],
    "metax-sglang": ["METAX_LOCAL_REPO_METAX_SGLANG"],
    "metax-vllm": ["METAX_LOCAL_REPO_METAX_VLLM"],
    "mcoplib": ["METAX_LOCAL_REPO_MCOPIBL"],
}


def _sanitize(name: str) -> str:
    return "".join(c if c.isalnum() else "_" for c in name).upper()


def _local_repo_for_source(root: Path, source_id: str, canonical_uri: str | None = None) -> Path | None:
    env_keys = [f"METAX_LOCAL_REPO_{_sanitize(source_id)}"] + list(SOURCE_ENV_KEYS.get(source_id, []))
    for key in env_keys:
        env = os.environ.get(key)
        if env:
            return Path(env).expanduser()
    names = list(SOURCE_REPO_NAMES.get(source_id, []))
    if canonical_uri:
        slug = canonical_uri.rstrip("/").split("/")[-2:]
        if len(slug) == 2:
            key = "/".join(slug)
            env2 = os.environ.get("METAX_LOCAL_REPO_" + _sanitize(key))
            if env2:
                return Path(env2).expanduser()
            names += [slug[-1], key]
    # Candidate workspace layouts: siblings of the repo, siblings of its parent
    # directory, and the pinned data/metax/<owner>/<repo> mirror layout.
    bases = [
        root.parent,
        root.parent.parent,
        root.parent.parent / "data" / "metax",
        root.parent.parent / "data" / "metax" / "MetaX-MACA",
        root.parent.parent / "data",
    ]
    seen = set()
    for base in bases:
        for name in names:
            if not name:
                continue
            cand = base / name
            key = str(cand)
            if key in seen:
                continue
            seen.add(key)
            if cand.is_dir():
                return cand.resolve()
    return None


def _resolve_local_resource(root: Path, resource: str) -> Path | None:
    """Resolve a repo-relative evidence path; return None for unsafe/absolute paths."""
    rp = Path(resource)
    if rp.is_absolute() or ".." in rp.parts:
        return None
    target = (root / rp).resolve()
    try:
        target.relative_to(root)
    except ValueError:
        return None
    return target


def _check_local_file(root: Path, resource: str, declared_sha: str | None, entry: dict, *, label: str, field: str) -> None:
    """Verify a repo-relative observation material/repro file exists and matches sha256."""
    codes = {
        "material": ("observation_unsafe_resource", "observation_file_missing", "observation_hash_mismatch"),
        "repro": ("observation_repro_unsafe_path", "observation_repro_missing", "observation_repro_hash_mismatch"),
    }[label]
    target = _resolve_local_resource(root, resource)
    if target is None:
        entry["errors"].append(f"{codes[0]}:{resource}")
        return
    if not target.is_file():
        entry["errors"].append(f"{codes[1]}:{resource}")
        return
    actual = hashlib.sha256(target.read_bytes()).hexdigest()
    entry[f"{field}_checked"] = True
    entry[f"{field}_sha256"] = actual
    if declared_sha and actual != declared_sha:
        entry["errors"].append(codes[2])


def _git_show(repo: Path, sha: str, path: str) -> bytes | None:
    proc = subprocess.run(["git", "-C", str(repo), "show", f"{sha}:{path}"], capture_output=True, env=clean_git_env())
    if proc.returncode != 0:
        return None
    return proc.stdout


def _git_blob(repo: Path, sha: str, path: str) -> str | None:
    proc = subprocess.run(["git", "-C", str(repo), "rev-parse", f"{sha}:{path}"], capture_output=True, env=clean_git_env())
    if proc.returncode != 0:
        return None
    return proc.stdout.decode().strip()


def _has_commit(repo: Path, sha: str) -> bool:
    proc = subprocess.run(["git", "-C", str(repo), "cat-file", "-e", f"{sha}^{{commit}}"], capture_output=True, env=clean_git_env())
    return proc.returncode == 0


def verify_resources(root: Path | str) -> dict:
    root = Path(root or REPO_ROOT).resolve()
    gov = load_governance(root)
    results = {"snapshots": [], "observations": [], "ok": True, "errors": [], "warnings": []}
    regs = {}
    rd = root / "sources" / "registry"
    for p in sorted(rd.glob("*.yaml")) if rd.exists() else []:
        d = load_yaml_file(p)
        if isinstance(d, dict):
            regs[p.stem] = d
    sd = root / "sources" / "snapshots"
    for p in sorted(sd.glob("*.yaml")) if sd.exists() else []:
        d = load_yaml_file(p)
        errs = validate_schema(d, gov["schemas"]["snapshot"], p.relative_to(root).as_posix())
        entry = {"id": p.stem, "source_id": d.get("source_id"), "revision": d.get("revision"), "declared_status": d.get("retrieval_status"), "status": "verified", "errors": [], "files_checked": 0}
        if errs:
            entry["errors"].append("schema:" + errs[0]["message"]); entry["status"] = "error"
        if d.get("retrieval_status") in ("blocked", "pending"):
            entry["status"] = "blocked"
            entry["note"] = d.get("gap", "declared blocked/pending")
            results["snapshots"].append(entry); continue
        repo = _local_repo_for_source(root, d.get("source_id", ""), regs.get(d.get("source_id"), {}).get("canonical_uri"))
        entry["local_repo"] = str(repo) if repo else None
        if d.get("retrieval_status") == "verified_remote":
            entry["remote_checked"] = True
            entry["local_status"] = d.get("local_status") or ("missing_commit" if not (repo and repo.exists() and _has_commit(repo, d.get("revision", ""))) else "available")
            if not repo or not repo.exists() or not _has_commit(repo, d.get("revision", "")):
                entry["status"] = "remote_verified_local_missing"
                results["warnings"].append(f"{p.stem}: remote source checked; local commit missing")
                results["snapshots"].append(entry); continue
            ok = True
            for rf in (d.get("remote_check") or {}).get("files") or []:
                entry["files_checked"] += 1
                if _git_blob(repo, d["revision"], rf["path"]) != rf["blob"]:
                    entry["errors"].append(f"remote_blob_mismatch:{rf['path']}"); ok = False
            entry["status"] = "remote_verified_local_available" if ok else "error"
            if not ok:
                results["ok"] = False
                results["errors"].extend(f"{p.stem}:{e}" for e in entry["errors"])
            results["snapshots"].append(entry); continue
        if not repo or not repo.exists():
            entry["status"] = "unverified_missing_local"
            results["warnings"].append(f"{p.stem}: local repo unavailable")
            results["snapshots"].append(entry); continue
        if not _has_commit(repo, d.get("revision", "")):
            entry["status"] = "unverified_missing_commit"
            results["warnings"].append(f"{p.stem}: commit {d.get('revision')} not present locally")
            results["snapshots"].append(entry); continue
        ok = True
        for f in d.get("files") or []:
            entry["files_checked"] += 1
            data = _git_show(repo, d["revision"], f["path"])
            if data is None:
                entry["errors"].append(f"file_missing:{f['path']}"); ok = False; continue
            actual_sha = hashlib.sha256(data).hexdigest()
            blob = _git_blob(repo, d["revision"], f["path"])
            if actual_sha != f["sha256"]:
                entry["errors"].append(f"hash_mismatch:{f['path']}"); ok = False
            if blob and blob != f["blob"]:
                entry["errors"].append(f"blob_mismatch:{f['path']}"); ok = False
        entry["status"] = "verified" if ok else "error"
        if not ok:
            results["ok"] = False
            results["errors"].extend(f"{p.stem}:{e}" for e in entry["errors"])
        results["snapshots"].append(entry)
    od = root / "sources" / "observations"
    for p in sorted(od.glob("*.yaml")) if od.exists() else []:
        d = load_yaml_file(p)
        errs = validate_schema(d, gov["schemas"]["observation"], p.relative_to(root).as_posix())
        entry = {
            "id": p.stem, "source_id": d.get("source_id"),
            "declared_status": d.get("verification_status"),
            "status": d.get("verification_status"), "errors": [],
            "observed_at": d.get("observed_at"),
            "chip": (d.get("environment") or {}).get("chip"),
            "result_count": len(d.get("results") or []),
        }
        if errs:
            entry["errors"].append("schema:" + errs[0]["message"]); entry["status"] = "error"
        if d.get("source_id") and d.get("source_id") not in regs:
            entry["errors"].append(f"unknown_source_id:{d.get('source_id')}")
        mat = d.get("original_material") or {}
        resource = str(mat.get("resource") or "")
        declared_sha = mat.get("sha256")
        if resource.startswith("https://github.com/"):
            m = re.match(r"^https://github\.com/([^/]+)/([^/]+)/blob/([0-9a-f]{40})/(.+)$", resource)
            if m:
                owner_repo = f"{m.group(1)}/{m.group(2)}"
                revision, path = m.group(3), m.group(4)
                env = os.environ.get("METAX_LOCAL_REPO_" + _sanitize(owner_repo))
                repo = Path(env).expanduser() if env else None
                if repo is None:
                    for k, reg in regs.items():
                        if reg.get("canonical_uri", "").rstrip("/") == f"https://github.com/{owner_repo}":
                            repo = _local_repo_for_source(root, k, reg.get("canonical_uri")); break
                if repo and repo.exists() and _has_commit(repo, revision):
                    data = _git_show(repo, revision, path)
                    entry["original_material_checked"] = True
                    entry["material_locator"] = f"{owner_repo}/{revision}:{path}"
                    if data is None:
                        entry["errors"].append(f"observation_file_missing:{path}")
                    elif declared_sha and hashlib.sha256(data).hexdigest() != declared_sha:
                        entry["errors"].append("observation_hash_mismatch")
                else:
                    entry["original_material_checked"] = False
                    results["warnings"].append(f"{p.stem}: observation local material unavailable")
            else:
                entry["original_material_checked"] = False
                results["warnings"].append(f"{p.stem}: observation external material not verifiable offline")
        elif resource and not resource.startswith(("http://", "https://")):
            entry["local_evidence"] = True
            _check_local_file(root, resource, declared_sha, entry, label="material", field="material")
        elif not resource:
            entry["errors"].append("observation_material_missing:empty")
        def repro_pairs(obj):
            if not isinstance(obj, dict):
                return
            for key, val in obj.items():
                if (key == "repro_path" or key.startswith("repro_")) and key.endswith("_path") and isinstance(val, str) and val:
                    sha_key = key[:-5] + "_sha256"
                    field = "repro" if key == "repro_path" else key[:-5]
                    yield field, val, obj.get(sha_key)
                elif isinstance(val, dict):
                    yield from repro_pairs(val)
        for field, repro_path, repro_sha in repro_pairs(d.get("environment") or {}):
            _check_local_file(root, repro_path, repro_sha, entry, label="repro", field=field)
        if entry["errors"]:
            entry["status"] = "error"
            results["ok"] = False
            results["errors"].extend(f"{p.stem}:{e}" for e in entry["errors"])
        results["observations"].append(entry)
    return results


def restore_snapshot(root: Path | str, snapshot_id: str, out_dir: Path | str) -> dict:
    root = Path(root or REPO_ROOT).resolve()
    p = root / "sources" / "snapshots" / f"{snapshot_id}.yaml"
    if not p.exists():
        raise KnowledgeError("resource.unknown_snapshot", f"unknown snapshot: {snapshot_id}", hint="检查 sources/snapshots", exit_code=4)
    d = load_yaml_file(p)
    if d.get("retrieval_status") in ("blocked", "pending"):
        raise KnowledgeError("resource.blocked", f"snapshot {snapshot_id} is {d.get('retrieval_status')}; cannot restore offline", hint=d.get("gap", "先补齐本地固定对象"), exit_code=3)
    if d.get("retrieval_status") == "verified_remote" and not d.get("files"):
        raise KnowledgeError("resource.local_missing", f"snapshot {snapshot_id} was remote-checked; local snapshot files are unavailable", hint="远程源码已核对但本地缺提交；离线 restore 不可用，不联网下载", exit_code=3)
    if not d.get("files"):
        raise KnowledgeError("resource.blocked", f"snapshot {snapshot_id} has no local files; cannot restore offline", hint=d.get("gap", "先补齐本地固定对象"), exit_code=3)
    reg = load_yaml_file(root / "sources" / "registry" / f"{d['source_id']}.yaml")
    repo = _local_repo_for_source(root, d["source_id"], reg.get("canonical_uri"))
    if not repo or not repo.exists() or not _has_commit(repo, d["revision"]):
        raise KnowledgeError("resource.unavailable", f"local source for {snapshot_id} is unavailable at {d['revision']}", hint="离线缺件；不得下载", exit_code=3)
    out = Path(out_dir)
    written = []
    for f in d["files"]:
        data = _git_show(repo, d["revision"], f["path"])
        if data is None:
            raise KnowledgeError("resource.missing_file", f"missing file {f['path']} at {d['revision']}", exit_code=3)
        if hashlib.sha256(data).hexdigest() != f["sha256"]:
            raise KnowledgeError("resource.hash_mismatch", f"hash mismatch for {f['path']}", exit_code=3)
        dest = out / f["path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        written.append(f["path"])
    return {"snapshot": snapshot_id, "out_dir": str(out), "written": written}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline resources verify/restore")
    parser.add_argument("--knowledge-root", default=None)
    sub = parser.add_subparsers(dest="command", required=True)
    pv = sub.add_parser("verify")
    pv.add_argument("--json", action="store_true")
    pv.add_argument("--knowledge-root", default=argparse.SUPPRESS)
    pr = sub.add_parser("restore")
    pr.add_argument("--snapshot", required=True)
    pr.add_argument("--out", required=True)
    pr.add_argument("--json", action="store_true")
    pr.add_argument("--knowledge-root", default=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    try:
        root, _root_source = resolve_knowledge_root(getattr(args, "knowledge_root", None))
        if args.command == "verify":
            data = verify_resources(root)
            print(json.dumps(data, ensure_ascii=False, sort_keys=True) if args.json else f"resources ok={data['ok']} snapshots={len(data['snapshots'])} observations={len(data['observations'])}")
            return 0 if data["ok"] else 1
        data = restore_snapshot(root, args.snapshot, args.out)
        print(json.dumps(data, ensure_ascii=False, sort_keys=True) if args.json else f"restored {len(data['written'])} file(s) to {data['out_dir']}")
        return 0
    except KnowledgeError as exc:
        if getattr(args, "json", False):
            print(json.dumps({"ok": False, "error": exc.as_dict()}, ensure_ascii=False, sort_keys=True))
        else:
            print(f"ERROR {exc.code}: {exc.message}" + (f" ({exc.hint})" if exc.hint else ""), file=sys.stderr)
        return exc.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
