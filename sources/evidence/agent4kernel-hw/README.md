# agent4kernel-hw local evidence manifest

2026-12-21 · read-only evidence index for the M7 hardware batch (`hw` worktree).

## Source identity and boundary

- Source workspace label: `metax_agent4kernel_all-master` (local read-only directory).
- This bundle contains **no copied source text or large tables** — only relative paths, SHA-256 of the original file bytes, and line counts. Cards bind each claim to `relative_path#Lstart-Lend` and paraphrase only the facts they need (constants, symbol names, short identifiers).
- No Git commit is fabricated; no measurement, host run, compilation, or support claim is made here.

## Files

- `manifest.tsv` — tab-separated header `path`, `sha256`, `lines`; one row per source file; paths are relative to the workspace root and kept verbatim; `sha256` is computed over the original file bytes; `lines` is the number of text lines (`splitlines()` counting a final line without trailing newline).

## How cards use it

- Every source entry in a card uses `resource: sources/evidence/agent4kernel-hw/manifest.tsv` with a distinct `key` and a `locator` of the form `relative_path#Lstart-Lend`.
- Claim `evidence` lists reference those keys; claim `locator` repeats the primary `relative_path#Lstart-Lend`.

## Verification

```bash
# from a read-only copy of the workspace root
awk -F '\t' 'NR>1 {print $2 "  " $1}' manifest.tsv | sha256sum -c -
wc -l <workspace>/<path>    # compare with the manifest line count (no-final-newline files may differ by one in wc -l)
```

The manifest was generated from the local read-only workspace on 2026-12-21; `metax-hardware-m2-20261221/source-manifest.tsv` remains a separate earlier bundle for M2 cards.
