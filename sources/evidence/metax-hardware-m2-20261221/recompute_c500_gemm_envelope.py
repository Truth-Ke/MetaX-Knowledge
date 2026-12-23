#!/usr/bin/env python3
"""Independent arithmetic recomputation for the C500 GEMM hardware-envelope card.

Pure Python standard library; no network, GPU, compiler, or external reads by
default. The script uses only constants extracted from the fixed local source
workspace (hash identity in source-manifest.tsv) and recomputes the static
array arithmetic and assumed resource upper bound documented in
knowledge/metax/hardware/guides/c500-gemm-hardware-envelope.md. The nominal
source-array element total is not a register lower bound or allocation, and
the occupancy figure is only an upper bound under stated assumptions, not an
actual residency/occupancy guarantee.

Optional: --source-root <dir> re-hashes the local workspace files listed in the
manifest and fails on mismatch. It prints relative paths only.

Run from the knowledge-repository root:
    python3 sources/evidence/metax-hardware-m2-20261221/recompute_c500_gemm_envelope.py
"""

from __future__ import annotations

import argparse
import hashlib
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "source-manifest.tsv"

EXPECTED_TMP_CUTE_SHA256 = "14b38bf91bf070a76e703f3793d33c9a110d70d18634279297b1b36b8baafa27"
TMP_CUTE_REL = "vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh"

# Constants as written in tmp_cute_ori.cuh (line numbers recorded in the card;
# code and comments disagree on several values, asserted below).
kTileM = 128
kTileN = 128
kTileK = 128                 # line 40 (header comment line 15 says 256)
kStage = 4                   # line 41
kThreadNum = 256             # line 42
kWarpSize = 64               # line 43
kWaveM = 2                   # line 45
sizeof_LdgType = 16          # __NATIVE_VECTOR__(4, int32_t) = 4 * 4 B
sizeof_ABType = 8            # __NATIVE_VECTOR__(2, uint32_t) = 2 * 4 B
sizeof_AccumType = 16        # __NATIVE_VECTOR__(4, float) = 4 * 4 B
sizeof_T = 2                 # maca_bfloat16; header comment says int8 (1 B)

# C500 runtime-observed profile (old-wiki exp-c500-device-query, 2026-11-30).
c500_ap = 104
c500_wave = 64
c500_max_threads_per_ap = 2048
c500_max_threads_per_block = 1024
c500_shared_per_ap = 65536
c500_shared_per_block = 65536
c500_regs_per_ap = 131072        # 32-bit registers
c500_mtreg_per_ap = 2048         # source-reported microarchitecture
c500_mtreg_per_peu = 512
c500_streg_per_ap = 3200
c500_streg_per_peu = 800
c500_max_mtreg_per_wave = 256
c500_max_streg_per_wave = 104
c500_l2_bytes = 8388608
c500_core_mhz_observed = 1125
c500_core_mhz_doc_alt = 955
c500_mem_mhz = 1800
c500_mem_bus_bits = 4096

# Source-reported per-cycle/geometry constants used for derivations.
vl1_bytes_per_cycle_per_ap = 128
l2_bytes_per_cycle = 4096
fmma_cycles = 32
fmma_flops_fp32 = 16 * 16 * 4 * 2  # 2048


def case(name: str, **values) -> None:
    parts = " ".join(f"{k}={v}" for k, v in values.items())
    print(f"CASE {name} {parts}")


def verify_source_hashes(source_root: Path) -> int:
    mismatches = 0
    checked = 0
    if not MANIFEST.is_file():
        raise SystemExit(f"missing manifest: {MANIFEST}")
    lines = MANIFEST.read_text(encoding="utf-8").splitlines()[1:]
    for line in lines:
        if not line.strip():
            continue
        rel, expected_sha, *_ = line.split("\t")
        path = source_root / rel
        checked += 1
        if not path.is_file():
            mismatches += 1
            print(f"HASH MISSING {rel}")
            continue
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected_sha:
            mismatches += 1
            print(f"HASH MISMATCH {rel}")
    print(f"CASE source-hash-check files={checked} mismatches={mismatches}")
    return mismatches


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", default=None, help="optional local workspace root for hash verification")
    args = parser.parse_args()

    if args.source_root:
        mismatches = verify_source_hashes(Path(args.source_root))
        if mismatches:
            print("SUMMARY recompute_c500_gemm_envelope.py FAIL")
            return 1
        tmp_sha = hashlib.sha256((Path(args.source_root) / TMP_CUTE_REL).read_bytes()).hexdigest()
        assert tmp_sha == EXPECTED_TMP_CUTE_SHA256
        case("tmp-cute-ori-sha256", relative=TMP_CUTE_REL, sha256=tmp_sha)

    # --- Template constant derivations ---
    wave_num = kThreadNum // kWarpSize
    wave_n = wave_num // kWaveM
    ab_size = kTileK * kTileN
    ldg_size = sizeof_LdgType * kThreadNum
    ldg_size_per_wave = ldg_size // wave_num
    ldg_num = ab_size * sizeof_T // ldg_size
    ldg_num_per_stage = ldg_num // kStage
    ldg_n_stride = kTileN // ldg_num_per_stage
    lds_num_per_thread = sizeof_LdgType // sizeof_T
    lds_num_per_k = kTileK // lds_num_per_thread // 4
    lds_row_stride = 16 * kWaveM
    lds_col_stride = 16 * wave_n
    shared_bytes = (ab_size + ab_size) * sizeof_T
    smem_a_bytes = ab_size * sizeof_T
    smem_b_bytes = ab_size * sizeof_T
    stage_stride_elems = lds_row_stride * kTileK
    stage_stride_bytes = stage_stride_elems * sizeof_T
    stage_offsets_bytes = [i * stage_stride_bytes for i in range(kStage)]

    assert wave_num == 4 and wave_n == 2
    assert kThreadNum / kWarpSize == 4
    assert ab_size == 16384
    assert ldg_size == 4096 and ldg_size_per_wave == 1024
    assert ldg_num == 8 and ldg_num_per_stage == 2 and ldg_n_stride == 64
    assert lds_num_per_thread == 8 and lds_num_per_k == 4
    assert lds_row_stride == 32 and lds_col_stride == 32
    assert shared_bytes == 65536 == smem_a_bytes + smem_b_bytes
    assert smem_a_bytes == 32768 and smem_b_bytes == 32768
    assert stage_stride_elems == 4096 and stage_stride_bytes == 8192
    assert stage_offsets_bytes == [0, 8192, 16384, 24576]
    # Only stage START offsets are checked against the array extent. This does
    # not prove that every LDS/STS access or half-buffer access stays in bounds.
    assert all(0 <= off < shared_bytes for off in stage_offsets_bytes)

    # Comment conflicts: header comment says 128x128x256 and int8;
    # code says kTileK=128 and T=maca_bfloat16 (2 B).
    comment_k = 256
    assert kTileK == 128 and comment_k != kTileK
    assert sizeof_T == 2
    lds_num_per_thread_comment = 16  # source comment on line 57 says 16 (int8-sized)
    assert lds_num_per_thread == 8
    assert lds_num_per_thread_comment != lds_num_per_thread

    case("tile-constants", tile=f"{kTileM}x{kTileN}x{kTileK}", stages=kStage,
         threads=kThreadNum, wave_size=kWarpSize, wave_num=wave_num,
         wave_m=kWaveM, wave_n=wave_n)
    case("comment-conflict", header_k=comment_k, code_k=kTileK,
         header_dtype="int8", code_dtype="maca_bfloat16", sizeof_T=sizeof_T)
    case("shared-declaration", expression="(kABSize+kABSize)*sizeof(T)",
         smem_a_bytes=smem_a_bytes, smem_b_bytes=smem_b_bytes,
         total_bytes=shared_bytes, total_kib=shared_bytes // 1024)
    case("stage-offsets", stride_elems=stage_stride_elems,
         stride_bytes=stage_stride_bytes,
         offsets_bytes=",".join(str(x) for x in stage_offsets_bytes),
         max_offset_bytes=max(stage_offsets_bytes),
         static_array_has_stage_dimension=False,
         shared_total_if_naively_multiplied_by_stage=shared_bytes * kStage,
         start_offsets_only=True, per_access_bounds_proven=False,
         note="checks only stage start offsets inside the 64 KiB array; does not prove per-access or half-buffer bounds")
    case("ldg-lds-constants", ldg_size=ldg_size, ldg_size_per_wave=ldg_size_per_wave,
         ldg_num=ldg_num, ldg_num_per_stage=ldg_num_per_stage,
         ldg_n_stride=ldg_n_stride, lds_num_per_thread=lds_num_per_thread,
         lds_num_per_k=lds_num_per_k, lds_num_per_thread_comment=16)

    # --- Nominal source-level array element total (32-bit equivalents) ---
    # This sums declared arrays; it is NOT a register lower bound, NOT actual
    # register allocation, and says nothing about reuse/elimination/spill.
    accum_tiles = kStage * kStage
    accum_nominal_32bit = accum_tiles * 4  # 4 fp32 values per 16x16 tile per thread
    a_abtypes = kStage * lds_num_per_k * 2
    b_abtypes = a_abtypes
    a_nominal_32bit = a_abtypes * (sizeof_ABType // 4)
    b_nominal_32bit = b_abtypes * (sizeof_ABType // 4)
    nominal_32bit_total = accum_nominal_32bit + a_nominal_32bit + b_nominal_32bit
    assert accum_tiles == 16 and accum_nominal_32bit == 64
    assert a_abtypes == 32 and a_nominal_32bit == 64 and b_nominal_32bit == 64
    assert nominal_32bit_total == 192
    case("source-array-nominal-32bit-total", accum_tiles=accum_tiles,
         accum_nominal_32bit=accum_nominal_32bit,
         a_nominal_32bit=a_nominal_32bit, b_nominal_32bit=b_nominal_32bit,
         total_nominal_32bit_per_thread=nominal_32bit_total,
         is_register_lower_bound=False, is_register_allocation=False,
         note="nominal sum of declared source-level array elements in 32-bit equivalents; excludes addresses/loop/output/temporaries; compiler may reuse/eliminate/spill; not a register lower bound or actual allocation")

    # --- Resource upper bound under stated assumptions (not actual residency) ---
    # Assumptions: runtime caps apply; this block's static shared is counted as
    # exactly 65536 B with no dynamic/extra shared; allocation granularity and
    # other limits are ignored. Actual residency can be lower and is unverified.
    blocks_by_threads_upper_bound = c500_max_threads_per_ap // kThreadNum
    blocks_by_shared_upper_bound_assumed = c500_shared_per_ap // shared_bytes
    block_threads_ok = kThreadNum <= c500_max_threads_per_block
    max_blocks_per_ap_source_reported = 32  # document-level, not in the runtime query
    tightest_blocks_upper_bound = min(blocks_by_threads_upper_bound,
                                      blocks_by_shared_upper_bound_assumed,
                                      max_blocks_per_ap_source_reported)
    waves_per_block = kThreadNum // c500_wave
    waves_per_ap_upper_bound = tightest_blocks_upper_bound * waves_per_block
    threads_per_ap_upper_bound = tightest_blocks_upper_bound * kThreadNum
    thread_occupancy_upper_bound_fraction = threads_per_ap_upper_bound / c500_max_threads_per_ap
    wave_occupancy_upper_bound_fraction = waves_per_ap_upper_bound / (c500_max_threads_per_ap // c500_wave)
    waves_per_peu_if_evenly_spread = waves_per_ap_upper_bound / 4
    assert block_threads_ok
    assert tightest_blocks_upper_bound == 1
    assert waves_per_block == 4 and waves_per_ap_upper_bound == 4 and threads_per_ap_upper_bound == 256
    assert math.isclose(thread_occupancy_upper_bound_fraction, 0.125)
    assert math.isclose(wave_occupancy_upper_bound_fraction, 0.125)
    case("assumed-resource-upper-bound",
         blocks_by_threads_upper_bound=blocks_by_threads_upper_bound,
         blocks_by_shared_upper_bound_assumed=blocks_by_shared_upper_bound_assumed,
         block_threads_ok=block_threads_ok,
         max_blocks_per_ap_source_reported=max_blocks_per_ap_source_reported,
         tightest_blocks_upper_bound=tightest_blocks_upper_bound,
         waves_per_block=waves_per_block,
         waves_per_ap_upper_bound=waves_per_ap_upper_bound,
         threads_per_ap_upper_bound=threads_per_ap_upper_bound,
         thread_occupancy_upper_bound_fraction=f"{thread_occupancy_upper_bound_fraction:.3f}",
         wave_occupancy_upper_bound_fraction=f"{wave_occupancy_upper_bound_fraction:.3f}",
         waves_per_peu_if_evenly_spread=f"{waves_per_peu_if_evenly_spread:.2f}",
         is_actual_residency_guarantee=False,
         note="upper bound under assumptions: static shared counted as 65536 B, no dynamic/extra shared, allocation granularity/other limits ignored; not actual residency/occupancy; compiled registers/spill, allocation granularity, dynamic shared and runtime scheduling unverified")

    # --- Metric derivations (source-reported inputs; arithmetic only) ---
    hbm_derived_bps = 2 * c500_mem_mhz * 1e6 * c500_mem_bus_bits / 8
    hbm_derived_gbs = hbm_derived_bps / 1e9
    hbm_measured_read_gbs = 1558.0
    hbm_measured_copy_one_way_gbs = 679.0
    hbm_measured_copy_both_gbs = 1358.0
    shared_peak_gbs_1125 = c500_ap * vl1_bytes_per_cycle_per_ap * c500_core_mhz_observed / 1000.0
    shared_peak_gbs_955 = c500_ap * vl1_bytes_per_cycle_per_ap * c500_core_mhz_doc_alt / 1000.0
    l2_peak_gbs_1125 = l2_bytes_per_cycle * c500_core_mhz_observed / 1000.0
    fp32_mma_units = c500_ap * 4
    fp32_mma_tflops_1125 = fp32_mma_units * fmma_flops_fp32 * (c500_core_mhz_observed * 1e6 / fmma_cycles) / 1e12
    fp32_mma_tflops_955 = fp32_mma_units * fmma_flops_fp32 * (c500_core_mhz_doc_alt * 1e6 / fmma_cycles) / 1e12
    assert math.isclose(hbm_derived_gbs, 1843.2)
    assert math.isclose(shared_peak_gbs_1125, 14976.0)
    assert math.isclose(shared_peak_gbs_955, 12712.96)
    assert math.isclose(l2_peak_gbs_1125, 4608.0)
    assert math.isclose(fp32_mma_tflops_1125, 29.952, rel_tol=1e-9)
    case("metric-derivations", hbm_derived_gbs=f"{hbm_derived_gbs:.1f}",
         hbm_measured_read_gbs=f"{hbm_measured_read_gbs:.1f}",
         measured_over_derived=f"{hbm_measured_read_gbs / hbm_derived_gbs:.3f}",
         hbm_copy_one_way_gbs=f"{hbm_measured_copy_one_way_gbs:.1f}",
         hbm_copy_both_directions_gbs=f"{hbm_measured_copy_both_gbs:.1f}",
         shared_peak_gbs_at_1125=f"{shared_peak_gbs_1125:.1f}",
         shared_peak_gbs_at_955=f"{shared_peak_gbs_955:.2f}",
         l2_peak_gbs_at_1125=f"{l2_peak_gbs_1125:.1f}",
         fp32_mma_tflops_at_1125=f"{fp32_mma_tflops_1125:.3f}",
         fp32_mma_tflops_at_955=f"{fp32_mma_tflops_955:.3f}",
         note="derived/source-reported inputs only; not measured")

    print("SUMMARY recompute_c500_gemm_envelope.py PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
