# M2 hardware evidence: local workspace hashes and C500 GEMM envelope recomputation

2026-12-21 · read-only evidence bundle for `metax/hardware` M2 cards.

## Source identity and boundary

- Source workspace label: `metax_agent4kernel_all-master` (local directory).
- This bundle contains no copied source implementation, only hashes, relative paths, line locators and independent arithmetic.
- `source-manifest.tsv` records `relative_path`, `sha256`, `lines`, role and usage. Paths are relative to the workspace root; no absolute host path is committed.
- The primary hand-written template is `vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh` (`630` lines, SHA-256 `14b38bf91bf070a76e703f3793d33c9a110d70d18634279297b1b36b8baafa27`).

## Files

- `source-manifest.tsv` — 24 source files hashed for this milestone (hardware docs, metrics constants, acceptance configs, hand-written GEMM templates).
- `recompute_c500_gemm_envelope.py` — pure-Python standard-library recomputation of the C500 GEMM envelope card derivations. Default mode needs no external files; `--source-root <workspace>` additionally re-hashes every manifest file.
- `raw-output.txt` — one complete run with `--source-root` on the read-only local workspace (SHA-256 `3b50acf83b02d23f82f179bcbe4af0d224b5164afd424ed7b2d161ccd082e88b`); its hash check line reports `files=24 mismatches=0`. The recomputation script SHA-256 is `9c13cbc13cf043f2195dc11ecd30dd5c5ef3b65a10ddf9755e773818b579e4d6`.

## Run

```bash
python3 sources/evidence/metax-hardware-m2-20261221/recompute_c500_gemm_envelope.py
# optional hash check against a local read-only workspace:
python3 sources/evidence/metax-hardware-m2-20261221/recompute_c500_gemm_envelope.py --source-root <metax_agent4kernel_all-master>
```

`raw-output.txt` is the run with `--source-root`; it contains only relative paths.

## What the recomputation asserts

- `kTileM/N/K = 128/128/128`, `kStage = 4`, `kThreadNum = 256`, `kWarpSize = 64` → `4` waves per block; header comment `Tile: 128x128x256` and the `int8` type comments conflict with code `kTileK = 128` and `T = maca_bfloat16` (`sizeof(T) = 2`).
- Static shared declaration is one array of `(kABSize + kABSize) * sizeof(T) = 2 × 128 × 128 × 2 B = 65536 B = 64 KiB`; `smem_A` and `smem_B` are 32 KiB each. `kStage` does not add a shared array dimension; stage START offsets are `0/8192/16384/24576 B` inside the same array. Only these start offsets are checked; this does not prove per-access or half-buffer bounds. Multiplying 64 KiB by 4 (256 KiB) is wrong.
- Nominal source-level array element total per thread in 32-bit equivalents: 16 accumulator tiles × 4 FP32 = 64; `a` and `b` each `4 × 4 × 2` `ABType` (2 × uint32) = 64 each; total 192 32-bit equivalents before addresses/loop/output/temporaries. This is NOT a register lower bound or actual register allocation: the compiler may reuse lifetimes, eliminate dead values, or spill; it also says nothing about compiled register count.
- Resource upper bound under stated assumptions (C500 runtime caps: 2048 threads/AP, 1024 threads/block, 65536 B shared/AP and per block; this block's static shared counted as 65536 B with no dynamic/extra shared; allocation granularity and other limits ignored): threads side allows at most 8 blocks/AP; shared side allows at most 1 block/AP; thread-per-block cap 1024 is satisfied; tightest is at most 1 block/AP → 4 waves/AP → 256 threads/AP = 12.5% thread/wave. This is ONLY an upper bound under those assumptions, not an actual residency/occupancy guarantee and not a measurement; compiled register allocation/spill, allocation granularity, dynamic shared behavior, other limits, runtime scheduling, alignment and actual launch need separate compiler/device checks. Actual residency can be lower.
- Metric arithmetic only: HBM `2 × 1800 MHz × 4096 bit / 8 = 1843.2 GB/s` derived vs `1558 GB/s` historical read-only measurement; shared `104 × 128 B/cycle × 1.125 GHz = 14976 GB/s` (955 MHz → 12712.96 GB/s); L2 `4096 × 1.125 GHz = 4608 GB/s`; FP32 MMA `2048 FLOP × 416 units × 1.125 GHz / 32 cycles = 29.952 TFLOPS` (955 MHz → 25.426 TFLOPS). All inputs are source-reported/observed and none is a new measurement.
