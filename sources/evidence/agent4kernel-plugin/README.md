# Plugin/build evidence: local workspace hashes for M8 plugin batch cards

2026-12-21 · read-only hash/locator bundle for the plugin, build and adaptation batch.

## Source identity and boundary

- Source workspace label: `metax_agent4kernel_all-master` (local directory).
- This bundle stores only relative paths, SHA-256 digests and line counts; it does **not** redistribute source code, scripts or large tables.
- `manifest.tsv` has a header row and three tab-separated columns: `path`, `sha256`, `lines`. `path` is the real workspace-relative path as-is, `sha256` is over the original file bytes, and `lines` is the original file's line count. One row per source file; no absolute host path is committed.
- Cards cite this bundle with `resource: sources/evidence/agent4kernel-plugin/manifest.tsv` and a per-source `locator` of the form `<relative/path>#L<start>-L<end>`; each claim binds the exact source key it uses.

## Scope

- Covers only the 72 source files assigned to the plugin batch (vLLM-MetaX custom-op plugin template, vLLM-metax/SGLang source-build helpers, version/dependency probes, image provenance helpers, test execution contracts, LMCache adaptation/build verification, and upstream vLLM compile-fusion references).
- Facts are summarized as documentation/code/config knowledge; naming, constants and error codes come from the source files at the hashed revision. No compilation, container run, probe execution or hardware measurement was performed for this batch; no commit revision is invented for the unversioned workspace.
