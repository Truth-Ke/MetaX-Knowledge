# C500 MACA 3.10.1.11 Runtime API smoke + installed SDK header audit (2026-12-21)

Single idle MetaX C500 GPU (GPU 0) in an existing container. No installs, no
service changes, no persistent container files (temporary build directory was
removed). The probes record:

- installed `/opt/maca-3.10.1` (`Version.txt` = `3.10.1.11`), `mxcc 1.0.0
  (a4e493749b)`, `mx-smi 3.100.0`, KMD `2.15.9`, BIOS `1.25.1.0`;
- SHA256/byte/line metadata and cited declarations/line ranges of
  `/opt/maca/include/mcr/{mc_runtime.h,mc_runtime_api.h,mc_runtime_types.h,
  maca.h,mc_common.h,mc_typedef.h,mc_runtime_api_deprecated.h}` and
  `libmcruntime.so` (`header-signatures.txt`, produced by `probe_headers.sh`);
- a lightweight runtime smoke (`runtime_smoke.cpp`) compiled in a temporary
  directory with `mxcc -x maca -std=c++17 -O2 runtime_smoke.cpp -o runtime_smoke
  --maca-path=/opt/maca` (exit 0, zero log/warning lines). It exercises device
  query (`mcGetDeviceCount`/`mcGetDevice`/`mcGetDeviceProperties`/
  `mcDeviceGetAttribute`/`mcSetDevice`), error state (`mcGetLastError`/
  `mcPeekAtLastError` after an invalid `mcSetDevice(-1)`), `mcMalloc`/`mcFree`/
  `mcMallocHost`/`mcFreeHost`, `mcMemcpy`/`mcMemcpyAsync`/`mcMemset`/
  `mcMemsetAsync`, stream create/flags/query/synchronize/destroy, event
  create/record/wait/query/elapsed/destroy with a two-stream fork/join, kernel
  `<<<>>>` launch, `mcLaunchKernel` + `mcFuncGetAttributes`, and success paths
  of `mcStreamAddCallback` and `mcLaunchHostFunc`.

## Reproduce

Run inside the target MACA container (stdin-piped; only `runtime_smoke.cpp` uses
a temporary container directory and it is removed afterwards):

```bash
# read-only header metadata
bash -s < probe_headers.sh

d=$(mktemp -d)
cp runtime_smoke.cpp "$d/"
(cd "$d" && /opt/maca/mxgpu_llvm/bin/mxcc -x maca -std=c++17 -O2 \
  runtime_smoke.cpp -o runtime_smoke --maca-path=/opt/maca && \
  CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0 timeout 60 ./runtime_smoke)
rm -rf "$d"
```

Exit code is 0 only when `RUNTIME_SMOKE_EXIT` reports `failed_checks: 0` and
`passed: true`. The run observed all critical checks passing, no output
mismatch for the 1024-float vector add on either launch path, callback and
host-function executed exactly once with status `mcSuccess`, and `TEMP_CLEANED`.

## Boundaries

- Only this container / single C500 GPU 0 / MACA 3.10.1.11 / mxcc 1.0.0
  (a4e493749b) / the recorded SDK header hashes. Not verified for C550, C600U,
  other MACA versions, multi-GPU, IPC, or performance.
- `mcModuleLoad` / `mcModuleGetFunction` / `mcModuleLaunchKernel` were **not**
  executed by the smoke; they are covered only by installed-header
  declarations and the fixed `maca-samples@e6de14cc` `vectorAdd_mcrtc` sample.
- Error injection was limited to an invalid `mcSetDevice(-1)`; asynchronous
  device-error propagation, callback error status, OOM, double-free and
  invalid-handle paths were not exercised. `mcEventQuery` was observed to
  return `mcSuccess` before sync, after sync, and on an unrecorded event.
- No source code from the proprietary SDK headers is redistributed; only
  hashes, line numbers, declaration lines and minimal quoted doc lines are
  stored in `header-signatures.txt`.

## Files

- `runtime_smoke.cpp` — SHA256 `e973816986022f425e68a1072738830b8ffbe56a46534e3290a577dd1f06bf26`
- `probe_headers.sh` — SHA256 `9e228b0f5a1768011fb2fe6ca9a31b1334e8baf2cb0ac85603e8c462bf6e111f`
- `header-signatures.txt` — SHA256 `1f9891995ad93ae45d49c88a0cf8df908b8b71935c7b2dcb8c172b9faedbe70c`
- `raw-output.txt` — SHA256 `e6660fc651adcb2b98cccff2a81bf464e13699d279c2467b78f4332ecc476fab`
- `sources/observations/obs-c500-runtime-maca-20261221.yaml` — structured
  observation with the sanitized raw-output SHA256.
