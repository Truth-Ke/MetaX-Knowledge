# Local workspace evidence: hashes and locators

2026-12-21 · read-only evidence metadata for the inference profiling, capture and analysis cards in this bundle.

## Source identity and boundary

- Source workspace label: `metax_agent4kernel_all-master` (local directory).
- This bundle stores only relative paths, SHA-256 digests, line counts and line locators; no source code, logs, traces or large tables are copied into the repository.
- `manifest.tsv` has three tab-separated columns: `path`, `sha256`, `lines`. One row per source file; `path` is the real relative path in the workspace unchanged, `sha256` is the SHA-256 of the raw file bytes, and `lines` is the line count. The 89 files are the unique source files referenced by the cards in this bundle.
- Paths are relative to the workspace root; no absolute host path, credential, internal host address or external-vendor reference is included in this bundle.

## Files

- `manifest.tsv` — 89 source files hashed for this evidence bundle (skill docs, references, scripts and configuration snippets).
- `README.md` — this auxiliary identity/locator note; it is not a source original, is not listed in `manifest.tsv`, and must not be used as claim evidence or attached to the manifest observation.

## Usage rule

- Each card source key uses `resource: sources/evidence/agent4kernel-perf/manifest.tsv` and a `locator` of the form `<real relative path>#L<start>-L<end>`; claims bind the source key.
- Locators were re-read against the source files; the one out-of-range reference in the source locator list (`vllm-profiling-serve/references/PROFILING_SERVE_FACTS.md#L3-L46`, file has 45 lines) is relocated to `#L3-L45`.
- The bundle is metadata/locator evidence only: it does not assert a commit, runtime measurement, benchmark result or support status.
