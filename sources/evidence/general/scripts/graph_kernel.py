#!/usr/bin/env python3
"""Deterministic arithmetic checks for graph-compile and kernel-gpu cards (CPU only)."""
import math


def close(a, b, tol=1e-9):
    assert abs(a - b) <= tol * max(1.0, abs(a), abs(b)), (a, b)


def cuda_graph():
    # Decode: K=200 kernels, launch 3 us each, GPU work 1 us each.
    K, t_l, t_k, t_g = 200, 3e-6, 1e-6, 10e-6
    eager = K * (t_k + t_l)
    replay = K * t_k + t_g
    close(eager * 1e6, 800.0)
    close(replay * 1e6, 210.0)
    close(eager / replay, 800 / 210)
    # Large prefill: GPU work 20 ms, launches 600 us -> only ~2.9%.
    prefill_eager = 20e-3 + K * t_l
    close((K * t_l / prefill_eager) * 100, 2.9126, 1e-3)
    # Padding: capture bucket 8 for batch 5 -> 3/8 wasted rows.
    close((8 - 5) / 8, 0.375)
    print(f"CASE cuda_graph decode_eager={eager*1e6:.0f} us replay={replay*1e6:.0f} us ratio={eager/replay:.2f}; prefill_launch_share={(K*t_l/prefill_eager)*100:.2f}% pad_waste(5->8)=37.5%")


def runtime_graph_management():
    buckets = [1, 2, 4, 8, 16, 32]
    # Expected padding efficiency for uniform arrival over 1..16.
    def selected(bs):
        for b in buckets:
            if b >= bs:
                return b
        return None
    eff = sum(bs / selected(bs) for bs in range(1, 17)) / 16
    close(eff, 0.828125, 1e-8)
    # Startup capture cost: 0.5 s per bucket.
    startup = len(buckets) * 0.5
    assert startup == 3.0
    # Adding bucket 12 would improve shapes 9..12 but costs 0.5 s and memory.
    print(f"CASE runtime_graph_management buckets={buckets} avg_util={eff:.4f} startup={startup:.1f}s")


def torch_compile():
    # Launch overhead saved by fusing 20 elementwise ops into 1.
    t_l = 3e-6
    saved_per_call = (20 - 1) * t_l
    close(saved_per_call * 1e6, 57.0)
    # Compile 20 s per shape vs per-call saving -> break-even calls.
    compile_s = 20.0
    n_break = compile_s / saved_per_call
    close(n_break, 350877.193, 1e-2)
    # Guard specialization: 10 shapes -> 10 compiles = 200 s if dynamic dims unmarked.
    assert 10 * compile_s == 200.0
    print(f"CASE torch_compile saved_per_call={saved_per_call*1e6:.0f} us compile={compile_s:.0f}s break_even_calls={n_break:.0f} 10shape_startup={10*compile_s:.0f}s")


def gemm_gemv():
    N = K = 4096
    b = 2
    for M in (1, 512):
        flops = 2 * M * N * K
        elems = M * K + K * N + M * N
        nbytes = elems * b
        ai = flops / nbytes
        if M == 1:
            close(flops, 33554432)
            close(nbytes, 33570816)
            close(ai, 0.99951, 1e-3)
        else:
            close(flops, 17179869184.0)
            close(ai, 409.6, 1e-6)
    # Ridge point example: 300 TFLOP/s / 2 TB/s = 150 FLOP/B.
    assert 300e12 / 2e12 == 150.0
    print("CASE gemm_gemv M=1 AI=0.9995 FLOP/B (memory-bound at ridge 150); M=512 AI=409.6 FLOP/B (compute-bound)")


def kernel_dispatch():
    predicate_us = 20.0
    kernel_us = 5.0
    assert predicate_us / kernel_us == 4.0
    cached_us = 1.0
    assert (predicate_us - cached_us) / kernel_us == 3.8
    # Deterministic selection: 1 eligible -> direct; 2 eligible & no backend -> error.
    specs = {"jit": True, "aot": True}
    eligible = [k for k, ok in specs.items() if ok]
    assert len(eligible) == 2
    print(f"CASE kernel_dispatch predicate={predicate_us}us kernel={kernel_us}us ratio={predicate_us/kernel_us:.1f} cached={cached_us}us; eligible_without_backend={eligible}")


def kernel_fusion():
    # Intermediate tensor y: T=4096 tokens, H=4096, bf16 -> 32 MiB.
    T, H, b = 4096, 4096, 2
    y_bytes = T * H * b
    assert y_bytes == 32 * 1024 * 1024
    # Unfused has write y + read y for the intermediate = 2x; fusion saves 1x.
    saved_bytes = 2 * y_bytes
    B = 2e12
    saved_s = saved_bytes / B
    close(saved_s * 1e6, 33.554432)
    # Launch saving ~ one launch 3 us; compute cost may dominate when y is tiny.
    print(f"CASE kernel_fusion intermediate={y_bytes/1024**2:.0f} MiB saved_traffic={saved_bytes/1024**2:.0f} MiB ({saved_s*1e6:.2f} us at 2TB/s) + one launch ~3 us")


def memory_access():
    # 32-byte sector fetched for 4 useful bytes -> 7/8 wasted.
    close(1 - 4 / 32, 0.875)
    # 128-bit vector per thread: 32 lanes -> 512 B contiguous = 4 sectors of 128 B? (sector 32B -> 16 sectors)
    lane_bytes = 16
    warp_bytes = 32 * lane_bytes
    assert warp_bytes == 512
    # Shared memory 32 banks x 4 B: stride 32 floats -> all lanes same bank = 32-way conflict.
    banks = 32
    stride_conflict = math.gcd(32, banks)
    assert stride_conflict == 32
    # Stride 33 (coprime) -> conflict-free for 32 lanes.
    assert math.gcd(33, banks) == 1
    print(f"CASE memory_access sector_waste={1-4/32:.3f} warp_vec_bytes={warp_bytes} bank_conflict_stride32={stride_conflict} stride33_coprime={math.gcd(33,banks)}")


def runtime_kernels():
    # Launch-bound: 50 small kernels * 3 us = 150 us vs a 200 us GEMM.
    launches_us = 50 * 3
    assert launches_us == 150
    # Sampling vocab V=128k float32 logits: 512 KiB per row; batch 32 -> 16 MiB.
    V, B, row_batch = 128_000, 4, 32
    row_bytes = V * B
    assert row_bytes == 512_000
    total = row_bytes * row_batch
    assert total == 16_384_000
    t_read = total / 2e12
    close(t_read * 1e6, 8.192)
    # Penalty sparse update vs full tensor read+write: full = 2*V*4 = 1.024 MB/row.
    full_rw = 2 * V * B
    assert full_rw == 1_024_000
    print(f"CASE runtime_kernels launches_50x3us={launches_us} us; sampling_read(B=32)={total/1024**2:.3f} MiB t@2TB/s={t_read*1e6:.3f} us; full_logit_rw={full_rw/1024**2:.3f} MiB/row")


if __name__ == "__main__":
    for fn in (cuda_graph, runtime_graph_management, torch_compile, gemm_gemv,
               kernel_dispatch, kernel_fusion, memory_access, runtime_kernels):
        fn()
    print("SUMMARY graph_kernel PASS")
