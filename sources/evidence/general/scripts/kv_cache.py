#!/usr/bin/env python3
"""Deterministic arithmetic checks for KV-cache-state concept cards (CPU only)."""
import math


def close(a, b, tol=1e-9):
    assert abs(a - b) <= tol * max(1.0, abs(a), abs(b)), (a, b)


def kv_lifecycle():
    total = 1000
    active, prefix, reserved, inflight = 400, 300, 50, 20
    free = total - active - prefix - reserved - inflight
    assert free == 230
    # Two owners release once each: refcount 2 -> 1 -> 0; double release goes negative.
    ref = 2
    ref -= 1
    assert ref == 1
    ref -= 1
    assert ref == 0
    # Recompute vs host restore for a retracted 2048-token request.
    P_model, F, T = 7e9, 300e12, 2048
    recompute = 2 * P_model * T / F
    close(recompute * 1e3, 95.5733333, 1e-6)
    kv_bytes = T * 128 * 1024
    assert kv_bytes == 256 * 1024 * 1024
    restore = kv_bytes / 25e9
    close(restore * 1e3, 10.73741824)
    print(f"CASE kv_lifecycle free_pages={free} ref_ok; retract T={T} recompute={recompute*1e3:.2f} ms restore@25GB/s={restore*1e3:.2f} ms")


def paged_kv_allocation():
    batch, max_len = 32, 8192
    kv_token = 128 * 1024
    contiguous = batch * max_len * kv_token
    assert contiguous == 32 * 1024**3
    # Actual average length 1000 with page_size 16: ceil(1000/16)=63 pages -> 1008 tokens.
    page = 16
    avg_len = 1000
    pages = (avg_len + page - 1) // page
    alloc_tokens = pages * page
    assert pages == 63 and alloc_tokens == 1008
    used = batch * alloc_tokens * kv_token
    assert used == 32 * 1008 * 128 * 1024
    close(used / 1024**3, 3.9375)
    close((alloc_tokens - avg_len) / alloc_tokens, 8 / 1008)
    # Best-case request aligned: 1024 -> 64 pages no waste.
    assert (1024 + 15) // 16 * 16 == 1024
    table_entries = batch * pages
    assert table_entries == 2016
    print(f"CASE paged_kv_allocation contiguous={contiguous/1024**3:.0f} GiB used_avg1000={used/1024**3:.4f} GiB pages/req={pages} waste={8/1008:.3%} table_entries={table_entries}")


def prefix_cache():
    P_model, F = 7e9, 300e12
    total_tokens, hit = 4096, 2048
    saved_flops = 2 * P_model * hit
    close(saved_flops / 1e12, 28.672, 1e-6)
    saved_s = saved_flops / F
    close(saved_s * 1e3, 95.5733333, 1e-6)
    kv_saved = hit * 128 * 1024
    assert kv_saved == 256 * 1024 * 1024
    # Hash collision birthday estimate for n blocks in 64-bit space (unverified hash map).
    n = 1_000_000_000
    p_collision = 1 - math.exp(-(n * n) / (2 * 2**64))
    close(p_collision, 0.0271, 1e-2)
    # Namespace mismatch -> hit 0 despite identical tokens.
    print(f"CASE prefix_cache hit={hit}/{total_tokens} saved={saved_s*1e3:.2f} ms kv_saved={kv_saved/1024**2:.0f} MiB collision_est(n=1e9,64bit)={p_collision:.4f}")


def kv_layout_addressing():
    L, B, H, N, C = 32, 128, 8, 64, 512
    l, blk, h, off = 3, 7, 2, 5
    nhd = (((l * B + blk) * N + off) * H + h) * C
    hnd = (((l * B + blk) * H + h) * N + off) * C
    assert nhd == (((3 * 128 + 7) * 64 + 5) * 8 + 2) * 512
    assert hnd == (((3 * 128 + 7) * 8 + 2) * 64 + 5) * 512
    # Contiguous run per inner axis:
    run_nhd = H * C          # one token's all heads
    run_hnd = N * C          # one head's whole page
    assert run_nhd == 4096 and run_hnd == 32768
    # Page base offset stride between pages in bytes:
    page_bytes = N * H * C
    assert page_bytes == 64 * 8 * 512
    print(f"CASE kv_layout_addressing NHD_offset={nhd} HND_offset={hnd} diff={hnd-nhd} run_nhd={run_nhd} run_hnd={run_hnd} page_bytes={page_bytes}")


def kv_quantization():
    # MHA 32 heads, d=128: per-token per-layer elements = 2*32*128 = 8192.
    elems = 2 * 32 * 128
    assert elems == 8192
    bf16 = elems * 2
    fp8 = elems * 1
    fp4 = elems // 2
    assert bf16 == 16384 and fp8 == 8192 and fp4 == 4096
    # Per-token-head FP32 scale adds 32 heads * 4 B = 128 B/layer for FP4/FP8.
    scale_bytes = 32 * 4
    fp4_total = fp4 + scale_bytes
    assert fp4_total == 4224
    close(bf16 / fp4_total, 3.8787878788, 1e-6)
    # Rounding relative error at 1.0 for 3-bit vs 2-bit mantissa (E4M3-like / E5M2-like):
    step_e4m3 = 2 ** -3
    step_e5m2 = 2 ** -2
    close(step_e4m3 / 2, 0.0625)   # max relative error near 1.0
    close(step_e5m2 / 2, 0.125)
    # Random relative perturbation eps=0.05 on d=128 dot product: score relative
    # error std ~ eps/sqrt(d) under independent rounding.
    eps, d = 0.05, 128
    close(eps / math.sqrt(d), 0.004419417, 1e-6)
    print(f"CASE kv_quantization elems={elems} bf16={bf16} fp8={fp8} fp4={fp4} fp4+scale={fp4_total} saving={bf16/fp4_total:.2f}x e4m3_maxrel={step_e4m3/2} e5m2_maxrel={step_e5m2/2} score_err_std={eps/math.sqrt(d):.4f}")


def cache_offload_tiering():
    # Toy model: 32 layers, 32 heads, d=128, bf16 KV, page=64 tokens.
    layers, heads, d, elem = 32, 32, 128, 2
    bytes_per_token = layers * 2 * heads * d * elem
    assert bytes_per_token == 524288  # 0.5 MiB/token
    # Recompute one token: 2 * 14B params FLOPs at 300 TFLOP/s.
    params, peak = 14_000_000_000, 300e12
    t_recompute = 2 * params / peak
    close(t_recompute * 1e6, 93.333333, 1e-4)
    # Crossover effective bandwidth: transfer cost = bytes / BW.
    bw_cross = bytes_per_token / t_recompute
    close(bw_cross / 1e9, 5.61714286, 1e-4)
    # 1 GiB offload at 20 GB/s effective PCIe bandwidth.
    payload = 1 << 30
    t_transfer = payload / 20e9
    close(t_transfer * 1e3, 53.6870912, 1e-4)
    # Write-through backfill of 1024 new tokens to host + later reload.
    new_tokens = 1024
    write_bytes = new_tokens * bytes_per_token
    assert write_bytes == 512 * 1024 * 1024
    close(write_bytes / 20e9 * 1e3, 26.8435456, 1e-4)
    # L2 host tier capacity from hicache_ratio=2 relative to device pool.
    device_pool = 1 << 30
    host_pool = 2 * device_pool
    print(f"CASE cache_offload_tiering bytes/token={bytes_per_token} t_recompute_us={t_recompute*1e6:.2f} bw_cross_GBs={bw_cross/1e9:.3f} transfer_1GiB_ms={t_transfer*1e3:.2f} write_1024tok_ms={write_bytes/20e9*1e3:.2f} L1={device_pool/1024**2:.0f}MiB L2={host_pool/1024**2:.0f}MiB")


def eviction_admission():
    # Deterministic LRU vs LFU on a small trace with capacity 2.
    cap = 2
    trace = ["A", "B", "A", "C", "A", "B", "D", "A", "B", "C"]
    cache, order, lru_hits = [], [], 0
    for x in trace:
        if x in cache:
            lru_hits += 1
            order.remove(x)
            order.append(x)
        else:
            if len(cache) == cap:
                ev = order.pop(0)
                cache.remove(ev)
            cache.append(x)
            order.append(x)
    # LFU: evict smallest count; tie -> oldest insertion order.
    freq, cache2, order2, lfu_hits = {}, [], [], 0
    for x in trace:
        if x in cache2:
            lfu_hits += 1
            freq[x] += 1
        else:
            if len(cache2) == cap:
                ev = min(order2, key=lambda k: (freq[k], order2.index(k)))
                order2.remove(ev)
                cache2.remove(ev)
            cache2.append(x)
            order2.append(x)
            freq[x] = 1
    assert lru_hits == 2 and lfu_hits == 3
    # SLRU: protected capacity 1, probation capacity 2, promote at 2 hits.
    protected, probation, slru_hits = [], [], 0
    counts = {}
    for x in trace:
        if x in protected:
            slru_hits += 1
        elif x in probation:
            slru_hits += 1
            counts[x] += 1
            if counts[x] >= 2:
                probation.remove(x)
                if len(protected) == 1:
                    probation.append(protected.pop(0))
                protected.append(x)
                if len(probation) > 2:
                    probation.pop(0)
        else:
            probation.append(x)
            counts[x] = 1
            if len(probation) > 2:
                probation.pop(0)
    assert slru_hits == 5
    # Admission watermark: with 10 pages free, 4 pages requested and low-water=2
    # admit directly; if only 3 free, one eviction is required.
    free = 10
    need = 4
    low = 2
    evictions_needed = max(0, need - (free - low))
    assert evictions_needed == 0
    assert max(0, 4 - (3 - 2)) == 3
    print(f"CASE eviction_admission cap={cap} lru_hits={lru_hits} lfu_hits={lfu_hits} slru_hits={slru_hits} evictions_if_free3_need4_low2={max(0, 4-(3-2))}")


def hybrid_state():
    # Per-request state for a hypothetical hybrid model: 8 full layers and
    # 24 Mamba-2 layers (32 heads, head_v=64, state=128, conv W=4, d_conv=4).
    full_layers, full_heads, d = 8, 32, 128
    full_kv_token = full_layers * 2 * full_heads * d * 2
    assert full_kv_token == 131072  # 128 KiB/token
    mamba_layers, h, hv, st = 24, 32, 64, 128
    ssm_bf16 = mamba_layers * h * hv * st * 2
    assert ssm_bf16 == 24 * 32 * 64 * 128 * 2 == 12582912  # 12 MiB
    ssm_int8 = ssm_bf16 // 2
    assert ssm_int8 == 6291456
    conv = mamba_layers * h * 4 * 4 * 2
    assert conv == 24576
    close(conv / 1024, 24.0)
    # Checkpoint spacing S=64 tokens compared with per-token full KV for 4096 tokens.
    toks = 4096
    full_cache = toks * full_kv_token
    assert full_cache == 512 * 1024 * 1024
    for stride in (1, 64, 256):
        ck_scalar = (toks // stride + 1) * (ssm_int8 + conv)
        if stride == 64:
            assert ck_scalar == 65 * (6291456 + 24576)
            close(ck_scalar / 1024**2, 391.5234375, 1e-9)
    # Replaying from a checkpoint at distance delta costs delta forward steps;
    # if 2 slots share an identical prefix node, COW means 1 stored state but
    # the second branch needs its own slot once mutated.
    print(f"CASE hybrid_state full_kv_per_token={full_kv_token} ssm_bf16={ssm_bf16} ssm_int8={ssm_int8} conv={conv} ckpt_4096_stride64={65*(ssm_int8+conv)/1024**2:.1f}MiB full_4096={full_cache/1024**2:.0f}MiB")


def kv_transfer_connector():
    # 64 tokens x 0.5 MiB/token = 32 MiB KV to move over 50 GB/s effective RDMA.
    tokens = 64
    bytes_per_token = 524288
    total = tokens * bytes_per_token
    assert total == 32 * 1024 * 1024
    bw = 50e9
    t_data = total / bw
    close(t_data * 1e3, 0.67108864, 1e-4)
    setup = 0.2e-3
    poll_interval = 0.05e-3
    raw = setup + t_data
    # Completion observed at next poll tick after data finishes.
    ticks = math.ceil(raw / poll_interval)
    observed = ticks * poll_interval
    assert ticks == 18
    close(observed * 1e3, 0.9, 1e-9)
    # 8 concurrent transfers share bandwidth: each sees 6.25 GB/s.
    per_conn_bw = bw / 8
    t_shared = total / per_conn_bw
    close(t_shared * 1e3, 5.36870912, 1e-4)
    # Pipeline overlap: 4 chunks of 8 MiB; transfer time per chunk = T/4;
    # if receiver compute starts after first chunk, exposed latency falls.
    chunk = total // 4
    t_chunk = chunk / bw
    close(t_chunk * 1e3, 0.16777216, 1e-4)
    print(f"CASE kv_transfer_connector total={total/1024**2:.0f}MiB t_data_ms={t_data*1e3:.3f} setup_ms={setup*1e3:.1f} poll_observed_ms={observed*1e3:.3f} shared8_ms={t_shared*1e3:.3f} chunk_ms={t_chunk*1e3:.3f}")


def recurrent_state_pool():
    # Slot-indexed pool, not token-indexed: 64 usable slots + reserved slot 0.
    slots = 64
    per_slot_bf16 = 16 * 1024 * 1024
    total_bf16 = (slots + 1) * per_slot_bf16
    assert total_bf16 == 65 * 16 * 1024 * 1024
    usable_frac = slots / (slots + 1)
    close(usable_frac, 0.9846153846, 1e-9)
    # int8 checkpoint store halves temporal state; assume 15 MiB temporal + 1 MiB conv.
    temporal, conv = 15 * 1024 * 1024, 1 * 1024 * 1024
    assert temporal + conv == per_slot_bf16
    ck_per_slot = temporal // 2 + conv
    assert ck_per_slot == 8.5 * 1024 * 1024
    ck_slots_capacity = int((slots + 1) * per_slot_bf16 // ck_per_slot)
    assert ck_slots_capacity == 122  # floor(65*16/8.5)
    # Restore 8.5 MiB at 20 GB/s vs recompute 1024 tokens (93.33 us/token).
    t_load = ck_per_slot / 20e9
    t_recompute = 1024 * 2 * 14_000_000_000 / 300e12
    close(t_load * 1e3, 0.4456448, 1e-4)
    close(t_recompute * 1e3, 95.5733333, 1e-4)
    assert slots == 64 and ck_slots_capacity > slots
    print(f"CASE recurrent_state_pool slots={slots} reserved=1 usable={usable_frac:.4f} bf16_total={total_bf16/1024**2:.0f}MiB ckpt_slot={ck_per_slot/1024**2:.1f}MiB ckpt_capacity={ck_slots_capacity} load_ms={t_load*1e3:.3f} recompute_ms={t_recompute*1e3:.2f}")


if __name__ == "__main__":
    for fn in (kv_lifecycle, paged_kv_allocation, prefix_cache, kv_layout_addressing, kv_quantization, cache_offload_tiering, eviction_admission, hybrid_state, kv_transfer_connector, recurrent_state_pool):
        fn()
    print("SUMMARY kv_cache PASS")
