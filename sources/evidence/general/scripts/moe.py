#!/usr/bin/env python3
"""Deterministic CPU-only derivations for MoE cards (no hardware claims)."""
import math


def close(a, b, tol=1e-9):
    assert abs(a - b) <= tol * max(1.0, abs(a), abs(b)), (a, b)


def router_expert_selection():
    # 8 experts in 2 groups of 4; sigmoid scores with correction bias.
    logits = [0.2, -0.5, 1.0, 0.1, 2.0, 0.5, -1.0, 0.3]
    bias = [0.0, 0.0, 0.1, 0.0, -0.1, 0.0, 0.0, 0.2]
    scores = [1 / (1 + math.exp(-x)) for x in logits]
    choice = [s + b for s, b in zip(scores, bias)]
    # Top-2 scores per group -> group score; choose top-1 group.
    group0 = sorted(choice[0:4], reverse=True)[:2]
    group1 = sorted(choice[4:8], reverse=True)[:2]
    gscore = [sum(group0), sum(group1)]
    chosen_group = 0 if gscore[0] >= gscore[1] else 1
    assert chosen_group == 1
    # Select top-2 inside chosen group using biased choice, weights from raw scores.
    idxs = sorted(range(4), key=lambda i: choice[4 + i], reverse=True)[:2]
    picked = [4 + i for i in idxs]
    raw_w = [scores[i] for i in picked]
    s = sum(raw_w)
    norm_w = [w / s for w in raw_w]
    close(sum(norm_w), 1.0)
    # Softmax example with renormalization for 3 chosen of 4 logits.
    z = [1.0, 2.0, 0.0, -1.0]
    ex = [math.exp(v) for v in z]
    soft = [v / sum(ex) for v in ex]
    close(sum(soft), 1.0)
    a, b = sorted(range(4), key=lambda i: soft[i], reverse=True)[:2]
    renorm = soft[a] / (soft[a] + soft[b])
    close(renorm + soft[b] / (soft[a] + soft[b]), 1.0)
    print(f"CASE router_expert_selection chosen_group={chosen_group} picked={picked} weights={[round(w,4) for w in norm_w]} gscores={[round(g,4) for g in gscore]} softmax_sum={sum(soft):.6f} renorm_top1={renorm:.4f}")


def token_dispatch():
    T, K, H, b = 64, 2, 4096, 2
    rows = T * K
    bytes_expanded = rows * H * b
    assert rows == 128 and bytes_expanded == 128 * 4096 * 2 == 1048576
    # Alignment bound from classic moe_align: T*K + E_local*(block-1)
    E_local, block = 8, 16
    bound = rows + E_local * (block - 1)
    assert bound == 248
    # Per-rank received rows on average when EP=8 and routes spread evenly.
    ep = 8
    per_rank_rows = rows / ep
    assert per_rank_rows == 16
    # Cross-rank bytes ~ (EP-1)/EP of expanded rows (each route crosses with prob (EP-1)/EP).
    cross_bytes = bytes_expanded * (ep - 1) / ep
    close(cross_bytes, 917504.0)
    # Dropped routes: 2 tokens have a -1 slot -> 2 fewer valid rows; sentinel kept.
    valid_rows = rows - 2
    assert valid_rows == 126
    print(f"CASE token_dispatch T={T} K={K} rows={rows} expanded_MiB={bytes_expanded/1024**2:.2f} aligned_bound={bound} per_rank_rows={per_rank_rows} cross_MiB={cross_bytes/1024**2:.2f} valid_rows={valid_rows}")


def expert_compute():
    # Gated FFN per expert: w13 is [2*I, H], w2 is [H, I], bf16.
    H, I, b = 4096, 14336, 2
    flops_per_token = 6 * H * I
    assert flops_per_token == 352321536
    weight_bytes = 3 * H * I * b
    assert weight_bytes == 352321536  # 336 MiB
    peak, bw = 300e12, 2e12
    ridge = peak / bw
    assert ridge == 150.0
    for m in (1, 16, 512):
        ai = flops_per_token * m / weight_bytes
        # Exact = 2*m/b for bf16.
        close(ai, 2 * m / b)
        roofline_t = max(flops_per_token * m / peak, weight_bytes / bw)
        if m == 16:
            assert ai < ridge and weight_bytes / bw > flops_per_token * m / peak
            close(roofline_t * 1e6, 176.160768, 1e-5)
        if m == 512:
            assert ai > ridge and flops_per_token * m / peak > weight_bytes / bw
    # Imbalance: 8 local experts, 128 valid routes. Max load determines latency.
    mean_m = 128 / 8
    skewed_max = 48
    imbalance = skewed_max / mean_m
    assert mean_m == 16.0 and imbalance == 3.0
    print(f"CASE expert_compute flops/token={flops_per_token} weight_MiB={weight_bytes/1024**2:.0f} ridge={ridge:.1f} AI(m=16)={2*16/b:.1f} AI(m=512)={2*512/b:.1f} roofline_m16_us={max(flops_per_token*16/peak, weight_bytes/bw)*1e6:.2f} skew={imbalance:.1f}x")


def combine():
    # K=2 routes: weighted sum of expert outputs; weights renormalized.
    h1 = [1.0, -2.0, 3.0, 0.5]
    h2 = [0.5, 4.0, -1.0, 2.5]
    w1, w2 = 0.6, 0.4
    out = [w1 * a + w2 * b for a, b in zip(h1, h2)]
    close(out[0], 0.8); close(out[1], 0.4); close(out[2], 1.4); close(out[3], 1.3)
    # Expanded route buffer [T*K, H] vs final [T, H] bytes.
    T, K, H, b = 64, 2, 4096, 2
    expanded = T * K * H * b
    final = T * H * b
    assert expanded == 2 * final == 1048576
    # Fused reduction avoids materializing [T, K, H] output; memory traffic
    # about 2*expanded read/write for separate mul+sum vs 1 read + 1 write fused.
    sep_traffic = 2 * expanded + final  # mul writes [T,K,H], sum reads + writes [T,H]
    fused_traffic = expanded + final
    assert sep_traffic == 2621440 and fused_traffic == 1572864
    # no_combine means runner returns expanded weighted routes; model reduces later.
    close(sep_traffic / fused_traffic, 5/3)
    print(f"CASE combine out={out} expanded_MiB={expanded/1024**2:.2f} final_MiB={final/1024**2:.2f} sep_traffic={sep_traffic} fused_traffic={fused_traffic} ratio={sep_traffic/fused_traffic:.2f}")


def expert_load_balance():
    # E=16 logical experts, 4 redundant -> 20 physical, EP=4 -> 5 local each.
    E_logical, redundant, ep = 16, 4, 4
    E_phys = E_logical + redundant
    assert E_phys == 20 and E_phys % ep == 0
    local = E_phys // ep
    assert local == 5
    # Skewed token counts per logical expert; each gets 1 physical, extras replicate hottest.
    counts = [100, 80, 20, 10] + [5] * 12
    assert sum(counts) == 270
    base_max = max(counts)
    base_ratio = base_max / (sum(counts) / E_logical)
    # Replicate the 4 hottest logical experts once: each splits load across 2 replicas.
    reps = [2 if i < 3 else 1 for i in range(E_logical)]
    # Give the 4th replica to the next hottest expert (index 3) by replacing? Simplest:
    # extras assigned to top-4 experts: indices 0,1,2,3 each get a replica.
    reps = [2, 2, 2, 2] + [1] * 12
    assert sum(reps) == E_phys
    load = [c / r for c, r in zip(counts, reps)]
    new_max = max(load)
    assert new_max == 50.0 and base_max == 100.0
    # Perfect balance theoretical util = mean/peak.
    util_before = (sum(counts) / E_logical) / base_max
    util_after = (sum(counts) / E_phys) / new_max
    close(util_before, 0.16875); close(util_after, 0.27)
    # Rebalance interval default 1000 iterations; recorder buffer must not exceed it.
    interval, buffer = 1000, 900
    assert buffer <= interval
    print(f"CASE expert_load_balance logical={E_logical} physical={E_phys} local_per_rank={local} max_before={base_max} max_after={new_max} util_before={util_before:.2f} util_after={util_after:.2f} interval={interval}")


def moe_pipeline():
    # Per-layer timings (ms) for full batch: dispatch, expert compute, combine.
    d, e, c = 0.2, 0.5, 0.2
    serial = d + e + c
    close(serial, 0.9)
    # Split into N=2 microbatches; each stage scales by 1/N. Compute and comm
    # on independent engines => schedule total = d/N + N*(e/N) + c/N = (d+e+c)/? no:
    # With 2 chunks and perfect comm/compute overlap:
    # chunk0 dispatch d/2, chunk0 compute e/2 || chunk1 dispatch d/2,
    # chunk0 combine c/2 || chunk1 compute e/2, chunk1 combine c/2.
    # Critical path = d/2 + max(d/2, e/2) + max(c/2, e/2) + c/2 if 2 chunks serialized on compute,
    # but compute serializes both chunks: total >= e. Ideal pipeline time = (d+c)/2 + e when d,c <= e.
    n = 2
    ideal = (d + c) / n + e
    close(ideal, 0.7)
    assert ideal < serial
    saving = 1 - ideal / serial
    close(saving, 0.2222222222, 1e-6)
    # SM partition for combine/down-GEMM overlap: total 132 SMs, comm=3 default,
    # compute gets 129 -> compute capacity 129/132.
    total_sms, comm_sms = 132, 3
    compute_frac = (total_sms - comm_sms) / total_sms
    close(compute_frac, 0.9772727273, 1e-6)
    # If overlapping combine c=0.2 with down GEMM portion of compute (0.25),
    # overlapped stage time approx max(c, 0.25/compute_frac)=0.2558 vs 0.45 serial.
    overlapped = max(c, 0.25 / compute_frac)
    close(overlapped, 0.2558139535, 1e-6)
    serial_tail = c + 0.25
    close(serial_tail, 0.45)
    print(f"CASE moe_pipeline serial_ms={serial:.2f} pipelined_2chunk_ms={ideal:.2f} save={saving*100:.1f}% sm_frac={compute_frac:.4f} tail_serial={serial_tail:.2f} tail_overlap={overlapped:.4f}")


if __name__ == "__main__":
    for fn in (router_expert_selection, token_dispatch, expert_compute, combine, expert_load_balance, moe_pipeline):
        fn()
    print("SUMMARY moe PASS")
