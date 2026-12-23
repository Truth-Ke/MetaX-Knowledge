# agent4kernel kernel evidence: local workspace hash/locator manifest

2026-12-21 · read-only evidence bundle for kernel tooling, testing, methods and optimization cards.

## Source identity and boundary

- Source workspace label: `metax_agent4kernel_all-master` (local directory).
- This bundle contains no copied source implementation or large source tables — only hashes, relative paths, line locators and distilled knowledge.
- `manifest.tsv` has three tab-separated columns: `path`, `sha256`, `lines`. One row per source file; `path` is the relative path exactly as it exists under the source workspace root; `sha256` is the SHA-256 of the original file bytes; `lines` is the actual line count.
- No absolute host path and no reconstructed commit are recorded. For each card source entry, `resource` points to `sources/evidence/agent4kernel-kernel/manifest.tsv` and `locator` uses the exact relative path plus `#L<start>-L<end>`.
- Source files were read-only during preparation; the repository does not run or redistribute them. The 86 files listed cover only the source ranges referenced by the cards using this bundle.

## Usage boundary

- Do not treat document statements, test-harness templates, or code comments as measured performance or hardware support. Cards explicitly separate doc/code/config claims and state when no runtime/compile observation was made.
- Two template/config drifts were observed in the source workspace and are recorded in cards rather than copied: per-harness defaults (warmup/test/exec_mode), and container/personal-path fields. Personal paths, container names and credential-like fields are omitted from cards.
