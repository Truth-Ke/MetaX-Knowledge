#!/usr/bin/env bash
# Offline checks for the current bundle.
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
# Git hook variables can override -C and pollute sibling/temp repository reads.
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_OBJECT_DIRECTORY GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_COMMON_DIR GIT_PREFIX GIT_NAMESPACE GIT_CEILING_DIRECTORIES GIT_DISCOVERY_ACROSS_FILESYSTEM
FULL=0
[ "${1:-}" = "--full" ] && FULL=1

OUT_DIR="artifacts/check"
LOG_DIR="$OUT_DIR/logs"
rm -rf "$OUT_DIR"
mkdir -p "$LOG_DIR"
STATUS_FILE="$OUT_DIR/status.tsv"
: > "$STATUS_FILE"
STARTED_AT="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
# Leave the workstation responsive during local checks.
renice 15 -p "$$" >/dev/null 2>&1 || true
ionice -c 3 -p "$$" 2>/dev/null || true

record() {
  local name="$1" status="$2" rc="$3" dur="$4" log="$5" required="$6" reason="${7:-}"
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$name" "$status" "$rc" "$dur" "$log" "$required" "$reason" >> "$STATUS_FILE"
}

run_check() {
  local name="$1" required="$2"; shift 2
  local log="$LOG_DIR/$name.log"
  local t0 t1 rc status dur
  t0="$(date +%s%3N)"
  ( "$@" ) >"$log" 2>&1
  rc=$?
  t1="$(date +%s%3N)"
  dur=$((t1 - t0))
  if [ "$rc" -eq 0 ]; then status="pass"; else status="fail"; fi
  record "$name" "$status" "$rc" "$dur" "artifacts/check/logs/$name.log" "$required" ""
  printf '[%s] %s (rc=%s, %sms)\n' "$status" "$name" "$rc" "$dur"
  return "$rc"
}

mark_skipped() {
  local name="$1"
  record "$name" "skipped" "0" "0" "" "false" "run with --full"
  printf '[skipped] %s (run with --full)\n' "$name"
}

run_check shell_syntax true bash -c '
  bash -n check.sh
  bash -n install.sh
  status=$?
  if [ $status -ne 0 ]; then exit $status; fi
  while IFS= read -r -d "" f; do
    bash -n "$f" || exit 1
  done < <(find scripts .agents/skills -type f -name "*.sh" -print0 2>/dev/null)
'

run_check python_compile true bash -c '
  find scripts .agents/skills evals -type f -name "*.py" -not -path "*/__pycache__/*" -print0 |
    xargs -0 python3 -m py_compile
'

run_check governance_lint true python3 scripts/knowledge_lint.py --json

run_check navigation_check true python3 scripts/knowledge_ingest.py sync-indexes --check --json

run_check index_build_verify true bash -c '
  python3 scripts/knowledge_index.py build --json >/dev/null &&
  python3 scripts/knowledge_index.py verify --json >/dev/null
'

run_check query_smoke true bash -c '
python3 - <<"PY"
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path("scripts").resolve()))
from metax_knowledge.query import QueryBatch
with QueryBatch(Path.cwd()) as batch:
    counts = {s: batch.discover({"status": s})["cards"] for s in ("stable", "draft", "deprecated")}
    assert counts["stable"], counts
    for status, n in counts.items():
        if not n:
            continue
        card = min((c for c in batch.repo.cards if c["fm"]["status"] == status), key=lambda c: c["id"])
        cid = card["id"]
        assert batch.read(cid, status=status)["status"] == status
        query = (card["fm"].get("aliases") or [cid])[0]
        vendor = (card["fm"].get("vendor") or "").strip().lower()
        search_filters = {"query": query, "status": status}
        if vendor and vendor not in ("metax", "shared"):
            search_filters["vendor"] = vendor
        hits = batch.search(search_filters, limit=20)["hits"]
        assert any(h["id"] == cid for h in hits), (cid, hits[:1])
print(json.dumps({"ok": True, "status_counts": counts}))
PY
'

if [ "$FULL" -eq 1 ]; then
  run_check unit_tests true python3 -m unittest discover -s tests -v
  run_check static_check true python3 scripts/check_static.py --json
  run_check dependency_license true python3 scripts/check_dependencies.py --json
  run_check retrieval_eval_release true python3 evals/run_retrieval.py --mode release --json
  run_check installer_tests true python3 evals/test_installer.py -q
else
  for name in unit_tests static_check dependency_license retrieval_eval_release installer_tests; do
    mark_skipped "$name"
  done
fi

FINISHED_AT="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
python3 - "$STATUS_FILE" "$OUT_DIR/summary.json" "$STARTED_AT" "$FINISHED_AT" "$FULL" <<'PY'
import json
import sys
from pathlib import Path

status_file, summary_path, started, finished, full = sys.argv[1:]
checks = []
for line in Path(status_file).read_text(encoding="utf-8").splitlines():
    if not line.strip():
        continue
    parts = line.split("\t")
    name, status, rc, dur, log, required = parts[:6]
    reason = parts[6] if len(parts) > 6 else ""
    checks.append({
        "name": name,
        "status": status,
        "required": required == "true",
        "exit_code": int(rc),
        "duration_ms": int(dur),
        "log": log or None,
        "reason": reason or None,
    })
counts = {"pass": 0, "fail": 0, "blocked": 0, "skipped": 0}
for c in checks:
    counts[c["status"]] = counts.get(c["status"], 0) + 1
required_ok = all(c["status"] == "pass" for c in checks if c["required"])
overall = "pass" if required_ok else "fail"
summary = {
    "schema_version": "metax-knowledge.check.v1",
    "scope": "current bundle" + (" (full)" if full == "1" else " (daily)"),
    "started_at": started,
    "finished_at": finished,
    "overall": overall,
    "counts": counts,
    "checks": checks,
}
Path(summary_path).write_text(
    json.dumps(summary, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
    encoding="utf-8",
)
print(f"overall={overall} pass={counts['pass']} fail={counts['fail']} blocked={counts['blocked']} skipped={counts['skipped']}")
sys.exit(0 if overall == "pass" else 1)
PY
