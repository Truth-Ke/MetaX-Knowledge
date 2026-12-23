#!/usr/bin/env python3
"""Report installed mcTlass/mctlassEx visible headers, version and binary hashes.

Read-only; prints one deterministic JSON line. Run inside the target container:

  python3 - < probe_mctlass_env.py
"""
import hashlib
import json
import os
import re
from pathlib import Path


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def count_headers(root):
    suffixes = (".h", ".hpp", ".cuh", ".inl")
    if not root.is_dir():
        return 0
    return sum(1 for p in root.rglob("*") if p.is_file() and p.suffix in suffixes)


maca = Path("/opt/maca").resolve()
inc = maca / "include"
version_h = inc / "mctlass" / "version.h"
version_text = version_h.read_text(errors="replace") if version_h.is_file() else ""
major = re.search(r"#define\s+MCTLASS_MAJOR\s+(\d+)", version_text)
minor = re.search(r"#define\s+MCTLASS_MINOR\s+(\d+)", version_text)
patch = re.search(r"#define\s+MCTLASS_PATCH\s+(\d+)", version_text)
version_str = re.search(r'version\s*=\s*"([^"]+)"', version_text)
git_rev = re.search(r'getGitRevision\(\)[^{]*\{[^"]*"([^"]*)"', version_text, re.S)

key_files = [
    "mctlass/mctlass.h",
    "mctlass/version.h",
    "mctlass/arch/arch.h",
    "mctlass/arch/maca_mma.h",
    "mctlass/gemm/device/gemm.h",
    "mctlass/gemm/device/maca_gemm_grouped.h",
    "mctlass/gemm/threadblock/maca_mma_multistage.h",
    "mctlass/gemm/warp/maca_mma_tensor_op.h",
    "mctlass/kernel_launch.h",
    "mctlassEx/mctlassEx.h",
]
file_hashes = {}
for rel in key_files:
    p = inc / rel
    file_hashes[rel] = {
        "exists": p.is_file(),
        "sha256": sha256_file(p) if p.is_file() else None,
        "bytes": p.stat().st_size if p.is_file() else None,
    }

lib_dir = maca / "lib"
lib_files = [
    "libmctlassEx.so",
    "mctlassEx_xcore1000.mcfb",
    "mctlassEx_xcore1500.mcfb",
    "mctlassEx_xcore1600.mcfb",
]
libs = {}
for name in lib_files:
    p = lib_dir / name
    libs[name] = {
        "exists": p.is_file(),
        "sha256": sha256_file(p) if p.is_file() else None,
        "bytes": p.stat().st_size if p.is_file() else None,
    }

pkg_meta = None
wheel_hash = None
try:
    import importlib.metadata as md
    dist = md.distribution("mctlassEx")
    pkg_meta = {"name": dist.metadata.get("Name"), "version": dist.version}
    for f in sorted(str(x) for x in (dist.files or [])):
        if f.endswith("direct_url.json"):
            du = json.loads(dist.read_text("direct_url.json") or "{}")
            wheel_hash = (du.get("archive_info") or {}).get("hash") or {}
            pkg_meta["direct_url_url_basename"] = os.path.basename((du.get("url") or "").split("?")[0])
except Exception as exc:  # pragma: no cover - diagnostic output only
    pkg_meta = {"error": str(exc)}

out = {
    "maca_realpath": str(maca),
    "include_dir": str(inc),
    "mctlass_header_version": version_str.group(1) if version_str else None,
    "mctlass_macros": {
        "major": int(major.group(1)) if major else None,
        "minor": int(minor.group(1)) if minor else None,
        "patch": int(patch.group(1)) if patch else None,
    },
    "mctlass_git_revision": git_rev.group(1) if git_rev else None,
    "header_counts": {
        "mctlass": count_headers(inc / "mctlass"),
        "mctlassEx": count_headers(inc / "mctlassEx"),
    },
    "key_header_hashes": file_hashes,
    "lib_hashes": libs,
    "mctlassEx_python_package": pkg_meta,
    "mctlassEx_wheel_archive_sha256": wheel_hash,
}
print("MCTLASS_ENV " + json.dumps(out, ensure_ascii=False, sort_keys=True))
