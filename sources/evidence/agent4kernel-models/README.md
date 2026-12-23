# agent4kernel models evidence: local source hashes for model-history and model-download cards

2026-12-21 · read-only evidence bundle for the `inference/models` and `inference/shared` R2 batch.

## Source identity and boundary

- Source workspace label: `metax_agent4kernel_all-master` (local directory).
- This bundle copies **no source text**. `manifest.tsv` records only relative path, SHA-256 of the original file bytes, and line count for each cited file (tab-separated, one file per line, with header `path`, `sha256`, `lines`).
- Paths are relative to the workspace root and kept exactly as stored there; no absolute host path is committed.
- Scope: 155 Markdown history docs and `scripts/query.py` under `vllm_opt_skill/skills/model-pr-optimization-history/`, four companion reference/skill docs under `vllm_opt_skill/skills/`, and seven ModelScope/model-download docs and scripts under `metax_atomic_skills/skills/` (167 files total).
- Cards cite `<relative_path>#L<start>-L<end>` locators against this manifest as their local resource; claims bind those locators and remain documentation-level evidence (no runtime reproduction, no hardware measurement, no fabricated commit).

## Verify

```bash
sha256sum <workspace>/<relative_path>   # compare with column 2 in manifest.tsv
wc -l <workspace>/<relative_path>       # compare with column 3 in manifest.tsv
```

## Documented limitations

- PR histories are generated documentation (SGLang/vLLM histories refreshed 2026-05-19 against their upstream snapshots; vLLM-MetaX histories generated 2026-05-31 against a local v0.17.0 baseline). Many vLLM-MetaX entries are title/file/test-hit evidence rather than hunk-level diff audits.
- History categories and snippets are heuristic/excerption-based (`query.py` extracts `### PR #...` cards from `README.zh.md`); counts and category labels are documentation metadata, not performance measurements or support claims.
- `metax_atomic_skills` ModelScope scripts are operational helpers; their formulas and commands are documented as code behavior, not validated against a live network or download in this batch.
