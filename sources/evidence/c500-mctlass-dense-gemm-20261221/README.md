# C500 MACA 3.10.1 device properties + installed mcTlass 2.10.0 dense GEMM evidence (2026-12-21)

Single idle MetaX C500 GPU (GPU 0), existing container environment, no installs,
service changes or persistent container files (temporary build directory removed).
The probes report:

- torch-visible device properties and version fields (`probe_device_env.py`),
  including both shared-memory limits (`shared_memory_per_multiprocessor` and
  `shared_memory_per_block`, both 65536 B) and `warp_size` = 64.
- installed mcTlass/mctlassEx header tree, `mctlass/version.h` version 2.10.0
  (empty Git revision), key header/library SHA256 hashes, and the mctlassEx
  wheel identity (`probe_mctlass_env.py`).
- a minimal BF16 dense GEMM compiled against `/opt/maca/include/mctlass`
  (`probe_dense_gemm.cu`): one dense problem through
  `mctlass::gemm::device::MacaGemmGrouped` (128x128x128, 64x64x128, 16x16x16,
  two stages, 256 threads, alpha=1, beta=0), with an independent CPU double
  reference, a BF16 NaN (`0x7FC0`) output sentinel and explicit
  `mcDeviceSynchronize()`.

## Reproduce

Run inside the target MACA container (scripts are stdin-piped; only `probe.cu`
uses a temporary container directory and it is removed afterwards):

```bash
CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0 python3 - < probe_device_env.py
python3 - < probe_mctlass_env.py

d=$(mktemp -d)
cp probe_dense_gemm.cu "$d/probe.cu"
(cd "$d" && mxcc -x maca -std=c++17 -O2 -Wno-macro-redefined \
  -I/opt/maca/include probe.cu -o probe --maca-path=/opt/maca -lmcruntime && \
  CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0 ./probe)
rm -rf "$d"
```

`probe_device_env.py` and `probe_mctlass_env.py` print one JSON line each
(`DEVICE_ENV`, `MCTLASS_ENV`). `probe_dense_gemm.cu` prints `MCTLASS_INFO` and
`MCTLASS_GEMM`; exit code is 0 only when initialize/run/synchronize succeed,
the sentinel is fully overwritten, no NaN remains, and every output element
matches the CPU reference within `atol=rtol=0.01`.

## Files

- `probe_device_env.py` — torch device properties/version probe
  (SHA256 `c953a872356d96a1cc3d31f5c73438bd23fb1e4520164ad4654c36ca62b040f9`).
- `probe_mctlass_env.py` — installed header/version/hash probe
  (SHA256 `b904de2528b4f6c8cad3d1a19724c145a477cc41de0e46e284eec851a9704291`).
- `probe_dense_gemm.cu` — minimal dense GEMM source
  (SHA256 `854b478b8abbd61e8347d0cacdaaaa15e8faa5ea36cd7c553a96a32934b9d8c1`).
- `raw-output.txt` — sanitized environment excerpt and exact probe stdout
  (SHA256 `23a704fa12d976307dd80b9cbb902c5f5b3a5180b4ea7a0ea66c9d810969abf1`).
- `sources/observations/obs-c500-mctlass-dense-gemm-20261221.yaml` — structured
  observation with the raw-output SHA256.
