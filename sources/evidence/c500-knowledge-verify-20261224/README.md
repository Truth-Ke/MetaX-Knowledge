# C500 MACA C++ and PyTorch contract verification evidence (2026-12-24)

Real-hardware verification on one confirmed-idle MetaX C500 GPU (`GPU 4`, 0% util,
Available, `no process found` before and after; `GPU 7 Not Available` excluded) inside
the existing **C500 MACA 3.10.1 container**. No installs, service changes, persistent
container files, or GPU 7 access. Remote temporary directory was removed after output
collection.

## Probes

- `probe_c500_maca_claims.cu` — compiled with
  `mxcc -x maca -std=c++17 -O2 -I/opt/maca-3.10.1/include probe_c500_maca_claims.cu
  -o probe_c500_maca_claims --maca-path=/opt/maca -lmcruntime` (rc=0); run with
  `CUDA_VISIBLE_DEVICES=4 MACA_VISIBLE_DEVICES=4`. Covers:
  1. Wave64 64-bit `__ballot_sync` (lanes 0/32/63), 32-bit truncation, 6-step
     `__shfl_down_sync` 65-element row sum.
  2. Runtime RoPE FMA contraction (`fmaf`) vs explicit `__fmul_rn`/`__fadd_rn` vs
     default `a*b - 1.0f` at `-O2`.
  3. Runtime FP32→BF16 midpoint ties via software RNE and `__float2bfloat16` /
     `__float2bfloat16_rn`.
  4. `N=1048576` FP32 `add_f32(x,y)` vs swapped `add_f32(y,x)` exactness, 31 A/A pairs,
     31 alternating-order A/B pairs, per-pair event times, median latency, bandwidth,
     different deltas, AB/BA order bias and 10,000-rep 95% bootstrap CI.
  5. 200 sequential launches (20 warmups) of a single-block 64-thread FP64
     shuffle-reduction kernel, with min/p5/p25/p50/p75/p95/max, IQR, 1 µs histogram
     and raw 200 sample times.
- `probe_c500_ops_and_contracts.py` — run with
  `CUDA_VISIBLE_DEVICES=4 MACA_VISIBLE_DEVICES=4 python3 - < probe_c500_ops_and_contracts.py`.
  Records torch/mxcc/device properties and checks GELU erf vs tanh, BMM K=1/K=2,
  Split-KV LSE merge and fully-masked `-inf` guard, sparse invalid-index pre-filter,
  GDN state reset, KDA `cu_seqlens` isolation, FlashMLA split count on 104 APs,
  stride-aware cache key, and torch/mcoplib `rms_norm` plus torch `silu_and_mul`
  (in this mcoplib 0.4.13 wheel `silu_and_mul` is not exposed in `mcoplib.op`).

## Key measured results (details in `raw-output.txt`)

- **Wave64 ballot / shuffle**: `0x8000000100000001` exact; 32-bit cast = `0x1`;
  65-element row 6-step shuffle sum = 3.0.
- **RoPE rounding**: `fmaf(a,b,-1)` bits `0xb2800000` (-2^-26);
  `__fadd_rn(__fmul_rn(a,b),-1)` bits `0x00000000`; default `a*b-1.0f` at `-O2`
  also `0xb2800000` (contracts to FMA on this build).
- **BF16 RNE ties**: both software RNE and hardware `__float2bfloat16[_rn]` return
  `0x3f80` for `0x3f808000` and `0x3f82` for `0x3f818000`.
- **Vector add**: outputs exactly `1.0f` on all 1,048,576 elements (0 mismatches).
  Base A median 31.488 µs, swapped B median 30.720 µs, effective bandwidth
  399.61 / 409.60 GB/s (12 bytes/element). A/A median delta -6.20% (CI
  [-8.94%, -3.23%]); A/B order-adjusted median delta -1.65% with 95% bootstrap CI
  [-5.88%, +2.50%] containing 0. Strong first-vs-second order bias: AB-order
  `B-A` -8.33%, BA-order `B-A` +8.00%, AB-vs-BA bias -0.92%. No verified operand-swap
  speedup; raw deltas are dominated by order/launch timing.
- **Small-kernel timing**: 200 samples 8.192–12.544 µs, p50 9.984 µs, p25 9.472 µs,
  p75 11.008 µs, IQR 1.536 µs, histogram counts `[8,9):28, [9,10):73, [10,11):39,
  [11,12):43, [12,13):17`. **Empirical verdict: unimodal/broad launch-floor
  distribution (~8–12.5 µs); no ~15 µs slow mode observed in this 200-sample idle run,
  so this run does not reproduce the historical ~8 vs ~15 µs bimodal split.**
- **PyTorch/contracts**: exact erf GELU vs CPU FP64 max_abs 3.19e-08 (special) /
  2.86e-07 (4096 random), while tanh approx diverges by 1.53e-04 / 4.73e-04; BMM
  K=1 matches broadcast exactly (max_abs 0.0), K=2 diverges (10.81); Split-KV merged
  5.2 vs naive 4.0, guarded fully-masked row 0 NaN (naive 2 NaN); sparse filter 3.0
  vs zero-value-only 2.23e-43; GDN warmup inherited state shifts step 2 by 0.5;
  KDA tails [15,3] and zero-init 0 vs state leak -3; FlashMLA active splits 32
  (72 empty if split by 104 APs); stride keys distinct; torch FP32 RMSNorm max_abs
  6.58e-07, torch silu_and_mul 5.35e-07, mcoplib BF16 rms_norm 0.01437 vs CPU FP64
  on BF16 inputs.

## Files

- `probe_c500_maca_claims.cu` — SHA256 `da4603b1dc6c5c8932142b3916528898e4f458d875f9a07f48274435940acd99`
- `probe_c500_ops_and_contracts.py` — SHA256 `5ef2a388ba6d088f831ba0d5ca857c4bbf686abd80260600e09058521692f1bb`
- `raw-output.txt` — SHA256 `c87d9e036e71dc612fb4d7e2d25ebf847de0e5c213f2e02a05941d0ed10a5b7e`
- `sources/observations/obs-c500-knowledge-verify-20261224.yaml` — structured observation
