# Operator evidence bundle: local manifest hashes and line locators

2026-12-21 · auxiliary read-only evidence bundle index for cited operator cards.

## Source identity and boundary

- Source workspace label: `metax_agent4kernel_all-master` (local read-only directory).
- This bundle contains no copied source implementation, source snippets or large source tables: only relative paths, SHA-256 hashes, line counts and line-range locators.
- Paths are relative to the workspace root; no absolute host path is committed. No commit revision is invented.
- This README is an auxiliary navigation note, not a source original and not part of the evidence observation; technical claims must cite the manifest-tracked source files directly (via `manifest.tsv` line locators), not this README.

## Files

- `manifest.tsv` — three tab-separated columns: `path`, `sha256`, `lines`, one row per file, real paths unchanged, SHA-256 over the original file bytes, `lines` = logical line count (`splitlines`). It lists 51 source files total (47 unique files named by the cited source lists plus four sibling `metax_kernelopt_wiki/wiki/code/4.sgemm_tt/*.cu` files read to verify the five-version `kWarpSize = 32` statement).
- Line-range notes: `.../template/64_64_64/inc/ptx.h` and `.../template/inc/ptx.h` have 45 logical lines (the final `HMMA16816` line has no trailing newline); cards cite `#L1-L45`, not `#L1-L44`. `sgemv.cu` has 332 logical lines and `cudaDeviceQuery.h` 131; both end without a trailing newline.

## Usage

- Cards list one source entry per cited range: `resource: sources/evidence/agent4kernel-operator/manifest.tsv`, `locator: <relative path>#L<start>-L<end>`, with a unique source key bound by `claims[].evidence`; the claim locator repeats the exact relative path and line range.
- Source categories follow the actual file type: Markdown wiki/raw files are `doc` claims; `.cu`/`.cuh`/`.h` files are `code` claims. No file in this bundle is a config file.
- Evidence is static source inspection only: no compile, device launch, profiler run, benchmark or numerical reproduction was performed for these files. Source-reported performance numbers remain source claims, not measurements.
- The data was hashed directly from the read-only local workspace during preparation; re-hash with `sha256sum` against the workspace to verify.
