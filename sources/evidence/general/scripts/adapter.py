#!/usr/bin/env python3
"""Deterministic arithmetic checks for adapter-serving concept cards (CPU only)."""


def close(a, b, tol=1e-9):
    assert abs(a - b) <= tol * max(1.0, abs(a), abs(b)), (a, b)


def adapter_memory():
    # One dense LoRA layer: A[rank, d_in] + B[d_out, rank], bf16.
    d_in = d_out = 4096
    rank = 16
    per_layer = rank * (d_in + d_out) * 2
    assert per_layer == 262144          # 256 KiB
    layers, modules = 32, 4
    per_adapter = per_layer * layers * modules
    assert per_adapter == 32 * 1024 * 1024  # 32 MiB
    slots = 8
    max_rank = 64
    # Pool buffers are sized by max_rank, so every slot pays 4x a rank-16 adapter.
    slot_pool = slots * per_adapter * (max_rank // rank)
    assert slot_pool == 1024 * 1024 * 1024  # 1 GiB
    # Reload time over an illustrative 25 GB/s host-device link.
    load_s = per_adapter / 25e9
    close(load_s * 1e3, 1.34217728, 1e-6)
    # 80/20 sketch: 4 of 32 adapters serve 80%, 20% miss; serial miss cost:
    miss_rate = 0.20
    expected = miss_rate * load_s * 1e3
    close(expected, 0.268435456, 1e-6)
    print(f"CASE adapter_memory per_layer={per_layer} B per_adapter={per_adapter/1024**2:.0f} MiB")
    print(f"  slots={slots} max_rank={max_rank} slot_pool={slot_pool/1024**2:.0f} MiB load={load_s*1e3:.4f} ms expected_miss_add={expected:.4f} ms")


def distributed_adapters():
    # Replicated vs sharded per-rank memory and compute for one dense layer.
    d_in = d_out = 4096
    rank = 16
    tp = 4
    A_full = rank * d_in * 2
    B_full = d_out * rank * 2
    full = A_full + B_full
    assert A_full == 131072 and B_full == 131072 and full == 262144
    # Column-parallel partial sharding: A replicated, B output-sharded.
    partial = A_full + B_full // tp
    # Fully sharded: A input-sharded, B output-sharded, plus a collective.
    fully = A_full // tp + B_full // tp
    assert partial == 163840 and fully == 65536
    # Per-token MACs per rank.
    macs_full = d_in * rank + rank * d_out
    macs_fully = macs_full // tp
    assert macs_full == 131072 and macs_fully == 32768
    # For decode T=16 tokens, fully sharded collective payload is T*d_out bf16 bytes.
    T = 16
    payload = T * d_out * 2
    assert payload == 131072
    # Crossover in extra latency terms: saving = T*(macs_full-macs_fully)*2 FLOPs;
    # if effective FLOPs/F = 100 TFLOP/s, saving = 16*98304*2/100e12 s.
    F = 100e12
    saved_compute_s = T * (macs_full - macs_fully) * 2 / F
    alpha = 2e-6
    close(saved_compute_s * 1e6, 0.03145728, 1e-5)
    # Collective latency alpha dominates once T*saved_macs*2/F < alpha:
    # T_cross = alpha*F / ((macs_full-macs_fully)*2).
    T_cross = alpha * F / ((macs_full - macs_fully) * 2)
    close(T_cross, 1017.2526, 1e-3)
    print(f"CASE distributed_adapters full={full} B partial={partial} B fully={fully} B (TP={tp})")
    print(f"  MACs/token/rank full={macs_full} fully={macs_fully}; T={T} payload={payload} B saved_compute={saved_compute_s*1e6:.4f} us vs alpha={alpha*1e6:.1f} us T_cross={T_cross:.2f} tok")


def heterogeneous_batching():
    # Segmented LoRA delta work and launch count.
    T = 256
    rank = 16
    d_in = d_out = 4096
    per_tok_macs = rank * (d_in + d_out)
    assert per_tok_macs == 131072
    total_macs = T * per_tok_macs
    assert total_macs == 33554432
    # Decode: 32 requests, one token each, 4 distinct adapters (8 requests each).
    reqs, distinct = 32, 4
    launch_us = 5.0
    per_request_launches = reqs
    grouped_launches = distinct
    close((per_request_launches - grouped_launches) * launch_us, 140.0)
    # Stable sort cost proxy T log2 T.
    sort_cost = T * 8.0  # log2(256)=8
    assert sort_cost == 2048
    # Chunked segmentation example from source docstring: 5 tokens adapter 0, 1 token
    # adapter 1, chunk_size 3 -> segments [3,2,1], indptr [0,3,5,6].
    weights = [0, 0, 0, 0, 0, 1]
    chunk = 3
    seg_lens, seg_w = [], []
    i = 0
    while i < len(weights):
        j = i
        while j < len(weights) and weights[j] == weights[i]:
            j += 1
        run = j - i
        nseg = (run + chunk - 1) // chunk
        seg_w += [weights[i]] * nseg
        seg_lens += [chunk] * (nseg - 1) + [run - (nseg - 1) * chunk]
        i = j
    indptr = [0]
    for x in seg_lens:
        indptr.append(indptr[-1] + x)
    assert seg_w == [0, 0, 1] and seg_lens == [3, 2, 1] and indptr == [0, 3, 5, 6]
    print(f"CASE heterogeneous_batching delta_macs={total_macs} launches/req={per_request_launches} grouped={grouped_launches} saved={ (per_request_launches-grouped_launches)*launch_us:.0f} us/layer")
    print(f"  sort_proxy={sort_cost} seg_w={seg_w} seg_lens={seg_lens} indptr={indptr}")


def tenant_isolation():
    # Isolation trade-off: salting a shared 1024-token prompt prevents a hit.
    shared_tokens = 1024
    P = 7e9
    F = 300e12
    saved_flops = 2 * P * shared_tokens
    saved_s = saved_flops / F
    close(saved_flops / 1e12, 14.336, 1e-6)    # 14.336 TFLOPs
    close(saved_s * 1e3, 47.7866667, 1e-6)    # ms
    # Fair-share slot example: 4 batch slots, global LRU vs reserved slot.
    # Workload: A has 5 hot adapters = 80% traffic, B has 1 adapter = 20%.
    # Global LRU lets A occupy all 4 slots -> B misses; reserve 1 slot for B:
    # B hit 100%; A has 3 slots covering 3/5 of its hot adapters (illustrative 60%).
    close(0.20 / 1.0, 0.2)
    print(f"CASE tenant_isolation shared_prompt_flops={saved_flops/1e12:.2f} TFLOPs recompute={saved_s*1e3:.2f} ms at F={F/1e12:.0f} TFLOP/s")
    print("  global_lru: B_hit=0% (A occupies slots); reserved_1_slot: B_hit=100%, illustrative A_capacity=3/5")


if __name__ == "__main__":
    for fn in (adapter_memory, distributed_adapters, heterogeneous_batching, tenant_isolation):
        fn()
    print("SUMMARY adapter PASS")
