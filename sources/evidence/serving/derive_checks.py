#!/usr/bin/env python3
"""Reproducible conceptual derivation checks for serving concept cards.

This script performs pure-Python arithmetic/limit checks for the 54 assigned
serving concept cards.  It is a conceptual derivation check only: it does not
query any GPU, does not run an inference engine, and does not measure real
performance.  Where an example names a bandwidth, latency, FLOP rate or token
time, that parameter is an explicitly hypothetical arithmetic input used to
demonstrate a formula's direction and condition; it is not a MetaX hardware
claim.  Hardware/evidence boundaries are written into each check's `boundary`
field.

Run: python3 sources/evidence/serving/derive_checks.py --output sources/evidence/serving/results.txt
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

CHECKS = []


def check(card_id):
    def deco(fn):
        CHECKS.append((card_id, fn))
        return fn

    return deco


def softmax(xs):
    m = max(xs)
    es = [math.exp(x - m) for x in xs]
    s = sum(es)
    return [e / s for e in es]


# ---------------------------------------------------------------------------
# Multimodal
# ---------------------------------------------------------------------------

@check("video-serving")
def _video():
    frames, tok_per_frame, prune_rate = 16, 256, 0.7
    # EVS README: first frame fully retained; prune_rate reduces later frames.
    retained = tok_per_frame + (frames - 1) * tok_per_frame * (1 - prune_rate)
    full = frames * tok_per_frame
    return {
        "formula": "retained = t + (F-1)*t*(1-q); full = F*t",
        "inputs": {"F": frames, "t": tok_per_frame, "q": prune_rate},
        "outputs": {
            "full_tokens": full,
            "retained_tokens": round(retained, 2),
            "retention_ratio": round(retained / full, 4),
            "saved_tokens": round(full - retained, 2),
        },
        "invariant": retained <= full and abs(retained / full - 0.34375) < 1e-9,
        "boundary": "EVS formula follows pinned README: first frame always full; q=0.7 means ~30% retained on later frames. Not a quality/latency guarantee.",
    }


@check("vision-serving")
def _vision():
    h = w = 1024
    patch, merge = 14, 2
    factor = patch * merge  # 28
    max_pixels = 1_100_000  # illustrative cap chosen to avoid the max_pixels rescale branch
    # Qwen-VL smart_resize rounds each side to a multiple of factor when within [min,max].
    hb = round(h / factor) * factor
    wb = round(w / factor) * factor
    approx_tokens = h * w / (factor * factor)
    snapped_tokens = (hb // patch) * (wb // patch) // (merge * merge)
    # With a tighter cap (e.g. max_pixels=1280*28*28=1003520), beta rescale floors to 1008x1008.
    cap2 = 1280 * 28 * 28
    beta = math.sqrt((h * w) / cap2)
    hb2 = math.floor(h / beta / factor) * factor
    wb2 = math.floor(w / beta / factor) * factor
    snapped2 = (hb2 // patch) * (wb2 // patch) // (merge * merge)
    return {
        "formula": "tokens = (H/patch)*(W/patch)/merge^2; smart_resize rounds each side to a multiple of patch*merge before tokenization",
        "inputs": {"H": h, "W": w, "patch": patch, "merge": merge, "illustrative_max_pixels": max_pixels,
                   "tighter_cap": cap2, "snapped_HW": [hb, wb], "snapped_HW_under_cap2": [hb2, wb2]},
        "outputs": {
            "approx_tokens_no_snap": round(approx_tokens, 2),
            "snapped_HW": [hb, wb],
            "snapped_tokens": snapped_tokens,
            "snapped_HW_under_cap2": [hb2, wb2],
            "snapped_tokens_under_cap2": snapped2,
            "pixels_per_token": factor * factor,
        },
        "invariant": snapped_tokens == 1369 and snapped2 == 1225,
        "boundary": "Qwen-VL smart_resize/snap arithmetic; other VLMs use different patch/merge/resize rules. Token count alone does not predict encoder latency.",
    }


# ---------------------------------------------------------------------------
# Observability
# ---------------------------------------------------------------------------

@check("cache-state-metrics")
def _cache_metrics():
    r1_hit, r1_total = 80, 100
    r2_hit, r2_total = 0, 200
    agg = (r1_hit + r2_hit) / (r1_total + r2_total)
    per_req_avg = ((r1_hit / r1_total) + (r2_hit / r2_total)) / 2
    used, total = 100, 200
    return {
        "formula": "hit_rate = sum(hit_tokens)/sum(prompt_tokens); kv_util = used/total; avoid unweighted average of ratios",
        "inputs": {"req1": [r1_hit, r1_total], "req2": [r2_hit, r2_total]},
        "outputs": {
            "token_weighted_hit_rate": round(agg, 4),
            "unweighted_mean_hit_rate": round(per_req_avg, 4),
            "kv_utilization": round(used / total, 4),
            "absolute_hit_tokens": r1_hit + r2_hit,
        },
        "invariant": abs(agg - 0.2666666667) < 1e-6 and abs(per_req_avg - 0.4) < 1e-9,
        "boundary": "Weighted vs unweighted aggregation example; cache hit rate says saved prompt tokens, not end-to-end latency or queue delay.",
    }


@check("communication-metrics")
def _comm_metrics():
    n, size_mb = 8, 16
    per_rank_ring = 2 * (n - 1) / n * size_mb
    total_ring = 2 * (n - 1) * size_mb
    tokens, topk, hidden, bpe = 4096, 8, 7168, 2
    ep_bytes = tokens * topk * hidden * bpe
    bw = 100e9  # hypothetical 100 GB/s, not a hardware claim
    return {
        "formula": "ring all-reduce per-rank bytes = 2*(N-1)/N*S; EP dispatch bytes = T*top_k*h*b",
        "inputs": {"N": n, "S_MiB": size_mb, "T": tokens, "top_k": topk, "h": hidden, "bytes_per_elem": bpe},
        "outputs": {
            "ring_per_rank_MiB": round(per_rank_ring, 3),
            "ring_total_MiB": total_ring,
            "ep_dispatch_MiB": round(ep_bytes / (1 << 20), 2),
            "hypothetical_ring_time_ms_at_100GBps": round(per_rank_ring * (1 << 20) / bw * 1e3, 3),
            "hypothetical_ep_time_ms_at_100GBps": round(ep_bytes / bw * 1e3, 3),
        },
        "invariant": abs(per_rank_ring - 28.0) < 1e-9 and ep_bytes == 469762048,
        "boundary": "Arithmetic volume model; 100 GB/s is hypothetical. Actual collective cost depends on algorithm, topology, dtype, latency, and overlap.",
    }


@check("diagnosis-maps")
def _diagnosis():
    parts = {"queue": 300, "frontend_tokenize": 20, "prefill": 450, "other": 30}
    total = sum(parts.values())
    shares = {k: round(v / total, 4) for k, v in parts.items()}
    return {
        "formula": "TTFT = queue + frontend + prefill + other; attribute by share and verify with stage metrics",
        "inputs": parts,
        "outputs": {"TTFT_ms": total, "shares": shares},
        "invariant": total == 800 and abs(sum(shares.values()) - 1.0) < 1e-9,
        "boundary": "Synthetic decomposition. Real async/overlap timers can overlap or double-count; use instrumented stage timers and request traces.",
    }


@check("end-to-end-metrics")
def _e2e():
    ttft, tpot, n_out = 0.3, 0.02, 100
    e2e_excl_first = ttft + (n_out - 1) * tpot
    e2e_incl_first = ttft + n_out * tpot
    return {
        "formula": "E2E = TTFT + (N_out-1)*TPOT if TPOT is inter-token spacing after first token; document definition",
        "inputs": {"TTFT_s": ttft, "TPOT_s": tpot, "N_out": n_out},
        "outputs": {
            "E2E_excl_first_s": round(e2e_excl_first, 3),
            "E2E_incl_first_s": round(e2e_incl_first, 3),
            "output_tokens_per_s": round(n_out / e2e_excl_first, 3),
        },
        "invariant": abs(e2e_excl_first - 2.28) < 1e-9 and abs(e2e_incl_first - 2.3) < 1e-9,
        "boundary": "Definition trap: TPOT vs ITL and inclusion of first token change the formula. Percentiles cannot be reconstructed from mean TTFT/TPOT.",
    }


@check("gpu-kernel-metrics")
def _gpu_metrics():
    params, tokens_step, step_s = 1e9, 512, 0.01
    flops = 2 * params * tokens_step
    peak = 200e12  # hypothetical 200 TFLOP/s, not a hardware claim
    mfu = flops / (peak * step_s)
    # memory-bound counterexample: same 95% busy GPU can have low MFU
    weight_bytes = params * 2
    bw_eff = 1e12  # hypothetical
    mem_time = weight_bytes / bw_eff
    return {
        "formula": "MFU = achieved_FLOPs / (hypothetical_peak_FLOPs * elapsed); busy_time_ratio != MFU",
        "inputs": {"params": params, "tokens_step": tokens_step, "step_s": step_s, "hypothetical_peak_FLOPS": peak},
        "outputs": {
            "step_FLOPs": flops,
            "achieved_TFLOPs": flops / step_s / 1e12,
            "MFU": round(mfu, 4),
            "weight_read_time_s_at_hypothetical_1TBps": round(mem_time, 6),
        },
        "invariant": abs(mfu - 0.512) < 1e-9,
        "boundary": "Hypothetical peak rate and simplified FLOPs; MFU in SGLang is explicitly an estimate and ignores some KV-quant bytes. Not a MetaX performance measurement.",
    }


@check("workload-dimensions")
def _workload():
    # 99 short requests at 1.0s, 1 long request at 10.0s -> p99 can hide the long class
    vals = sorted([1.0] * 99 + [10.0])
    def p99_nearest(xs):
        return xs[math.ceil(0.99 * len(xs)) - 1]
    return {
        "formula": "aggregate p99 index = ceil(0.99*N); a <1% slow class may disappear",
        "inputs": {"short_count": 99, "short_s": 1.0, "long_count": 1, "long_s": 10.0},
        "outputs": {
            "aggregate_p99_nearest_s": p99_nearest(vals),
            "long_class_own_p99_s": 10.0,
            "short_class_own_p99_s": 1.0,
        },
        "invariant": p99_nearest(vals) == 1.0,
        "boundary": "Percentile convention dependent (nearest-rank vs interpolation). The lesson is to slice by input/output length, cache hit, streaming, priority; labels are required.",
    }


# ---------------------------------------------------------------------------
# Parallelism
# ---------------------------------------------------------------------------

@check("attention-data-parallelism")
def _dpa():
    tp, attn_dp, attn_cp = 8, 4, 1
    attn_tp = tp // attn_dp // attn_cp
    heads = 32
    heads_per_rank = heads // attn_tp
    # SP-style global batch gather padding comparison
    counts = [100, 150, 50, 200]
    width = attn_dp
    max_len, sum_len = max(counts), sum(counts)
    max_padded = max_len * width
    sum_padded = sum_len
    mode = "MAX_LEN" if sum_len * 2 >= max_len * width else "SUM_LEN"
    return {
        "formula": "attn_tp = tp/(attn_dp*attn_cp); rank=(dp,cp,tp) with tp fastest; choose padding mode",
        "inputs": {"tp": tp, "attn_dp": attn_dp, "attn_cp": attn_cp, "heads": heads, "tokens_per_dp": counts},
        "outputs": {
            "attn_tp": attn_tp,
            "heads_per_rank": heads_per_rank,
            "max_len_padding_tokens": max_padded,
            "sum_len_padding_tokens": sum_padded,
            "padding_saving_ratio": round(1 - sum_padded / max_padded, 4),
            "formula_mode_at_2x_threshold": mode,
        },
        "invariant": attn_tp == 2 and mode == "MAX_LEN",
        "boundary": "Rank/padding arithmetic mirrors SGLang runtime_context/dp_attention code; does not claim MetaX multi-GPU performance.",
    }


@check("data-parallelism")
def _dp():
    counts = [100, 120, 80, 200]
    n = len(counts)
    total, mx = sum(counts), max(counts)
    useful_ratio = total / (n * mx)
    lam = 20
    return {
        "formula": "throughput = N*lambda if independent; lockstep padding efficiency = sum(tokens)/(N*max(tokens))",
        "inputs": {"rank_tokens": counts, "per_replica_rps": lam},
        "outputs": {
            "aggregate_rps_if_independent": n * lam,
            "padded_token_slots": n * mx,
            "useful_ratio": round(useful_ratio, 4),
            "padding_waste_ratio": round(1 - useful_ratio, 4),
        },
        "invariant": abs(useful_ratio - 0.625) < 1e-9,
        "boundary": "Assumes homogeneous replicas and balanced external routing; EP/MoE lockstep changes independence.",
    }


@check("decode-context-parallelism")
def _dcp():
    layers, kv_heads, head_dim, dtype_bytes, seq = 64, 8, 128, 2, 32768
    per_token = 2 * layers * kv_heads * head_dim * dtype_bytes
    total = per_token * seq
    dcp = 4
    bw = 1e12  # hypothetical 1 TB/s
    return {
        "formula": "KV_bytes/token = 2*L*H_kv*d*b; request KV = bytes/token*S; per DCP rank = /DCP (+comm)",
        "inputs": {"L": layers, "H_kv": kv_heads, "d": head_dim, "b": dtype_bytes, "S": seq, "DCP": dcp},
        "outputs": {
            "KV_bytes_per_token": per_token,
            "request_KV_GiB": round(total / (1 << 30), 4),
            "per_rank_KV_GiB_at_DCP4": round(total / dcp / (1 << 30), 4),
            "hypothetical_read_ms_1rank_1TBps": round(total / bw * 1e3, 3),
            "hypothetical_read_ms_4ranks_1TBps": round(total / dcp / bw * 1e3, 3),
        },
        "invariant": total == 8 * (1 << 30) and per_token == 262144,
        "boundary": "Hypothetical bandwidth and simplified KV size; ignores MLA compression, KV quantization, attention collectives/LSE merge, latency.",
    }


@check("expert-parallelism")
def _ep():
    E, ep, topk, tokens, h, b = 256, 32, 8, 4096, 7168, 2
    experts_per_rank = E // ep
    tokens_per_expert = tokens * topk / E
    dispatch_bytes = tokens * topk * h * b
    # hot-expert skew: one expert gets 2x average
    hot = 2 * tokens_per_expert
    return {
        "formula": "experts/rank = E/EP; mean routed tokens/expert = T*top_k/E; skew = max/mean",
        "inputs": {"E": E, "EP": ep, "top_k": topk, "T": tokens, "h": h, "b": b},
        "outputs": {
            "experts_per_rank": experts_per_rank,
            "mean_tokens_per_expert": tokens_per_expert,
            "hot_expert_tokens_2x": hot,
            "dispatch_MiB": round(dispatch_bytes / (1 << 20), 2),
            "weight_bytes_per_rank_if_100MB_expert_GB": round(experts_per_rank * 100 / 1024, 3),
        },
        "invariant": experts_per_rank == 8 and tokens_per_expert == 128,
        "boundary": "Balanced-routing arithmetic; actual skew depends on router/token distribution and capacity factor. 100 MB/expert is illustrative.",
    }


@check("parallelism-composition")
def _composition():
    tp, pp, replicas, attn_dp = 4, 2, 2, 2
    attn_tp = tp // attn_dp
    total_gpus = tp * pp * replicas
    # SGLang spawn rank inside one TPxPP replica: tp_size*pp_rank + tp_rank
    def rank_in_replica(pp_rank, tp_rank):
        return {
            "world_in_replica": tp * pp_rank + tp_rank,
            "pp": pp_rank,
            "tp": tp_rank,
            "attn_dp": tp_rank // attn_tp,
            "attn_tp": tp_rank % attn_tp,
        }
    return {
        "formula": "total_gpus = DP_replicas*TP*PP; SGLang spawn rank in replica = tp_size*pp_rank + tp_rank; attn_tp = tp/attn_dp",
        "inputs": {"TP": tp, "PP": pp, "DP_replicas": replicas, "attn_dp_within_tp": attn_dp},
        "outputs": {
            "total_gpus": total_gpus,
            "attn_tp": attn_tp,
            "examples": [rank_in_replica(0, 0), rank_in_replica(0, 3), rank_in_replica(1, 0), rank_in_replica(1, 3)],
        },
        "invariant": total_gpus == 16 and attn_tp == 2 and rank_in_replica(1, 3)["attn_dp"] == 1 and rank_in_replica(1, 3)["attn_tp"] == 1,
        "boundary": "Rank-in-replica arithmetic follows SGLang derive_spawn_ranks; outer DP replicas are separate worlds. Legal constraints vary by model/framework.",
    }


@check("pipeline-parallelism")
def _pp():
    P, M, t_stage = 4, 8, 0.01
    bubble = (P - 1) / (M + P - 1)
    t_ideal = M * t_stage
    t_actual = (M + P - 1) * t_stage
    return {
        "formula": "bubble_fraction=(P-1)/(M+P-1); total=(M+P-1)*t_stage for M microbatches",
        "inputs": {"P": P, "M": M, "t_stage_s": t_stage},
        "outputs": {
            "bubble_fraction": round(bubble, 4),
            "ideal_time_s": round(t_ideal, 4),
            "pipeline_time_s": round(t_actual, 4),
            "efficiency": round(t_ideal / t_actual, 4),
            "weight_memory_per_stage_ratio": round(1 / P, 4),
        },
        "invariant": abs(bubble - 3 / 11) < 1e-9,
        "boundary": "Ideal synchronous pipeline model with equal stage times; real stages vary and 1F1B/async depth changes scheduling.",
    }


@check("prefill-context-parallelism")
def _pcp():
    S, heads_kv, head_dim, b = 131072, 8, 128, 2
    pairs = S * (S + 1) // 2
    per_layer_kv = 2 * heads_kv * head_dim * b * S
    cp = 8
    return {
        "formula": "causal pairs = S(S+1)/2; KV bytes/layer = 2*H_kv*d*b*S; CP shards storage by CP",
        "inputs": {"S": S, "H_kv": heads_kv, "d": head_dim, "b": b, "CP": cp},
        "outputs": {
            "causal_pairs": pairs,
            "pairs_per_rank_storage_only": round(pairs / cp, 1),
            "KV_MiB_per_layer_full": round(per_layer_kv / (1 << 20), 2),
            "KV_MiB_per_layer_per_rank_at_CP8": round(per_layer_kv / cp / (1 << 20), 2),
        },
        "invariant": per_layer_kv == 512 * (1 << 20),
        "boundary": "Storage and pair counts only; ring/zigzag CP still exchanges KV between ranks and total attention work is unchanged.",
    }


@check("tensor-parallelism")
def _tp():
    d, d_ff, layers, tp, tokens, b = 8192, 28672, 1, 8, 512, 2
    w_bytes = 3 * d * d_ff * b * layers
    per_rank = w_bytes / tp
    act_bytes = tokens * d * b
    ring_vol = 2 * (tp - 1) / tp * act_bytes
    bw = 100e9  # hypothetical
    return {
        "formula": "linear Weight_bytes = 3*d*d_ff*b; per rank /= TP; ring all-reduce per rank = 2*(TP-1)/TP*T*d*b",
        "inputs": {"d": d, "d_ff": d_ff, "TP": tp, "T": tokens, "b": b},
        "outputs": {
            "layer_weight_GiB": round(w_bytes / (1 << 30), 4),
            "per_rank_layer_weight_MB": round(per_rank / (1 << 20), 2),
            "activation_AC_MiB": round(act_bytes / (1 << 20), 3),
            "ring_allreduce_per_rank_MiB": round(ring_vol / (1 << 20), 3),
            "hypothetical_comm_ms_at_100GBps": round(ring_vol / bw * 1e3, 4),
        },
        "invariant": abs(per_rank / (1 << 20) - 168.0) < 1e-6,
        "boundary": "One dense MLP layer arithmetic; ignores attention, norms, TP=1 small-batch latency, and actual interconnect bandwidth.",
    }


@check("topology-aware-parallelism")
def _topology():
    size = 16 * (1 << 20)
    nodes, intra = 2, 4
    # Simplified two-level model: intra-node reduce-scatter/all-gather + inter-node all-reduce.
    inter = 2 * (nodes - 1) / nodes * size
    intra_phase = 2 * (intra - 1) / intra * size
    bw_intra, bw_inter = 100e9, 12.5e9  # hypothetical
    t_hier = inter / bw_inter + 2 * intra_phase / bw_intra
    flat_bw = 12.5e9
    t_flat = 2 * (nodes * intra - 1) / (nodes * intra) * size / flat_bw
    return {
        "formula": "two-level all-reduce: inter-node 2*(M-1)/M*S at network BW + intra-node phases at fast link BW",
        "inputs": {"S_MiB": 16, "nodes": nodes, "ranks_per_node": intra, "hyp_BW_intra_GBps": 100e9, "hyp_BW_inter_GBps": 12.5e9},
        "outputs": {
            "inter_bytes_MiB": round(inter / (1 << 20), 3),
            "intra_phase_bytes_MiB": round(intra_phase / (1 << 20), 3),
            "hypothetical_hierarchical_ms": round(t_hier * 1e3, 4),
            "hypothetical_flat_ms": round(t_flat * 1e3, 4),
            "speedup": round(t_flat / t_hier, 3),
        },
        "invariant": t_hier < t_flat,
        "boundary": "Illustrative bandwidths only; actual rank placement depends on NVLink/PCIe/MCCL topology. No MetaX topology mapping is asserted.",
    }


# ---------------------------------------------------------------------------
# Pooling / reranking / fundamentals
# ---------------------------------------------------------------------------

@check("non-generation-serving")
def _nongen():
    seq_lens, hidden = [384], 1024
    params = 3e8  # illustrative
    flops_linear = 2 * params * seq_lens[0]
    w_bytes = params * 2
    return {
        "formula": "prefill-only cost ~ 2*P*S + attention O(S^2); no autoregressive decode loop",
        "inputs": {"S": seq_lens[0], "params_illustrative": params, "b": 2},
        "outputs": {
            "linear_FLOPs": flops_linear,
            "weight_bytes_MB": round(w_bytes / 1e6, 1),
            "kv_cache_needed": False,
        },
        "invariant": flops_linear == 2 * params * 384,
        "boundary": "Simplified dense encoder arithmetic; actual scores depend on model architecture, batching, attention and pooling head.",
    }


@check("pooling")
def _pooling():
    # flattened hidden states for seq lens [3, 5, 2], hidden dim 2
    lens = [3, 5, 2]
    hidden = [[float(i), float(i + 10)] for i in range(sum(lens))]
    last_idx = []
    cls_idx = []
    means = []
    off = 0
    for L in lens:
        last_idx.append(off + L - 1)
        cls_idx.append(off)
        s = [0.0, 0.0]
        for j in range(off, off + L):
            s[0] += hidden[j][0]
            s[1] += hidden[j][1]
        means.append([s[0] / L, s[1] / L])
        off += L
    return {
        "formula": "LAST index = cumsum(lens)-1; CLS index = offset; MEAN = segment sum / len",
        "inputs": {"lens": lens, "hidden_dim": 2},
        "outputs": {"last_indices": last_idx, "cls_indices": cls_idx, "mean_vectors": means},
        "invariant": last_idx == [2, 7, 9] and cls_idx == [0, 3, 8] and means[0] == [1.0, 11.0],
        "boundary": "Matches SGLang Pooler index arithmetic; actual pooling semantics are model-defined (LAST/CLS/MEAN, normalization, matryoshka).",
    }


@check("prefill-vs-decode")
def _prefill_decode():
    bpe = 2
    T_prefill, B_decode = 2048, 32
    i_prefill = T_prefill / bpe  # 2*P*T / (P*bpe)
    i_decode = B_decode / bpe
    ridge = 100.0  # hypothetical FLOP/B
    return {
        "formula": "linear intensity = 2*T / bpe (prefill T tokens; decode batch B tokens); compare to hypothetical ridge",
        "inputs": {"prefill_tokens": T_prefill, "decode_batch_tokens": B_decode, "bpe": bpe, "hyp_ridge_FLOP_per_B": ridge},
        "outputs": {
            "prefill_intensity_FLOP_per_B": i_prefill,
            "decode_intensity_FLOP_per_B": i_decode,
            "prefill_regime": "compute-bound" if i_prefill > ridge else "memory-bound",
            "decode_regime": "compute-bound" if i_decode > ridge else "memory-bound",
        },
        "invariant": i_prefill == 1024 and i_decode == 16 and i_decode < ridge < i_prefill,
        "boundary": "Linear-layer-only arithmetic with hypothetical ridge; attention and KV reads change intensity, and actual ridge is hardware-specific.",
    }


@check("roofline-and-arithmetic-intensity")
def _roofline():
    M, N, K, bpe = 1, 4096, 4096, 2
    flops = 2 * M * N * K
    bytes_ = N * K * bpe + M * K * bpe + M * N * bpe
    ai = flops / bytes_
    M2 = 512
    flops2 = 2 * M2 * N * K
    bytes2 = N * K * bpe + M2 * K * bpe + M2 * N * bpe
    ai2 = flops2 / bytes2
    peak, bw = 200e12, 1e12  # hypothetical
    ridge = peak / bw
    return {
        "formula": "AI=FLOPs/bytes; time=max(FLOPs/peak, bytes/BW); ridge=peak/BW",
        "inputs": {"M1": M, "M2": M2, "N": N, "K": K, "bpe": bpe, "hyp_peak_FLOPS": peak, "hyp_BW_Bps": bw},
        "outputs": {
            "M1_FLOPs": flops,
            "M1_AI": round(ai, 4),
            "M512_FLOPs": flops2,
            "M512_AI": round(ai2, 2),
            "ridge_FLOP_per_B": ridge,
            "M1_bound": "memory" if ai < ridge else "compute",
            "M512_bound": "memory" if ai2 < ridge else "compute",
        },
        "invariant": ai < 1.01 and ai2 > ridge,
        "boundary": "Hypothetical peak/BW; KernelWiki hardware-profile HBM bandwidth claims are marked pending/conflicting, so no real ridge point is asserted here.",
    }


# ---------------------------------------------------------------------------
# Quantization
# ---------------------------------------------------------------------------

@check("activation-quantization")
def _act_quant():
    qmax = 127
    t1 = [0.1, 0.2, -0.3]
    t2 = [10.0, -5.0, 0.0]
    per_tensor_abs = max(abs(x) for x in t1 + t2)
    s_tensor = per_tensor_abs / qmax
    def q(a, s):
        return [max(-qmax, min(qmax, round(x / s))) * s for x in a]
    q_t1_tensor = q(t1, s_tensor)
    s_tok = max(abs(x) for x in t1) / qmax
    q_t1_tok = q(t1, s_tok)
    err_tensor = max(abs(a - b) for a, b in zip(t1, q_t1_tensor))
    err_token = max(abs(a - b) for a, b in zip(t1, q_t1_tok))
    return {
        "formula": "symmetric scale = absmax/qmax; dequant = round(x/s)*s; max error <= s/2 (before clipping)",
        "inputs": {"qmax": qmax, "token1": t1, "token2": t2},
        "outputs": {
            "per_tensor_scale": round(s_tensor, 6),
            "token1_err_per_tensor": round(err_tensor, 6),
            "per_token_scale_token1": round(s_tok, 6),
            "token1_err_per_token": round(err_token, 6),
            "error_ratio": round(err_tensor / err_token, 2),
        },
        "invariant": err_token < err_tensor and err_tensor <= s_tensor / 2 + 1e-9,
        "boundary": "Toy INT8 symmetric arithmetic; FP8 e4m3 has non-uniform mantissa spacing and different saturation, and clipping vs rounding must be tested on real tensors.",
    }


@check("numerical-quality")
def _num_quality():
    # Batch invariance: same token 0.25 quantized per-tensor under two batch maxima
    qmax = 127
    x = 0.25
    s_a = 1.0 / qmax
    s_b = 10.0 / qmax
    qa = round(x / s_a) * s_a
    qb = round(x / s_b) * s_b
    # per-token scale uses own max 0.25? use token max 0.5
    s_tok = 0.5 / qmax
    qt = round(x / s_tok) * s_tok
    return {
        "formula": "per-tensor scale depends on batch absmax -> quantization of x depends on unrelated tokens (batch non-invariance)",
        "inputs": {"x": x, "batch_absmax_A": 1.0, "batch_absmax_B": 10.0, "token_absmax": 0.5, "qmax": qmax},
        "outputs": {
            "dequant_batch_A": round(qa, 6),
            "dequant_batch_B": round(qb, 6),
            "abs_diff_batch": round(abs(qa - qb), 6),
            "dequant_per_token": round(qt, 6),
            "per_token_err": round(abs(x - qt), 6),
        },
        "invariant": abs(qa - qb) > 0.01 and abs(qt - x) < 0.002,
        "boundary": "Toy demonstration of scale granularity and batch invariance; no accuracy/perplexity claim. Kernel accumulation precision and clipping need separate validation.",
    }


@check("quant-runtime-compatibility")
def _quant_compat():
    # Compatibility is a conjunction over independent dimensions
    dims = {
        "checkpoint_format": ["fp8_block", "int8_w8a8", "w4a8", "wna16"],
        "kernel_backend": ["available", "missing"],
        "arch_capability": ["supported", "unsupported"],
        "graph_capture": ["ok", "fallback_eager"],
        "kv_dtype": ["bf16", "fp8", "int8"],
    }
    total = 1
    for v in dims.values():
        total *= len(v)
    example = {
        "checkpoint_format": "fp8_block",
        "kernel_backend": "available",
        "arch_capability": "unsupported",
        "graph_capture": "ok",
        "kv_dtype": "bf16",
    }
    ok = not (example["kernel_backend"] == "missing" or example["arch_capability"] == "unsupported")
    return {
        "formula": "compatible = all dimensions pass (format & kernel & capability & graph & kv dtype & adapters)",
        "inputs": {"dimensions": dims, "example": example},
        "outputs": {"combination_count": total, "example_compatible": ok},
        "invariant": total == 96 and ok is False,
        "boundary": "Logical compatibility conjunction only; actual supported sets must be read from each runtime registry and verified on target hardware. No hardware capability is asserted here.",
    }


@check("quantized-compute")
def _quant_compute():
    M, N, K = 32, 4096, 4096
    bf16_bytes = N * K * 2
    w4_bytes = N * K * 0.5
    scale_bytes = (N * K // 128) * 2  # fp16 scale per 128 weights
    w4_total = w4_bytes + scale_bytes
    flops = 2 * M * N * K
    ratio = bf16_bytes / w4_total
    bw = 1e12  # hypothetical
    peak = 100e12  # hypothetical
    return {
        "formula": "W4 group128 bytes = N*K*0.5 + (N*K/128)*scale_bytes; GEMM FLOPs unchanged",
        "inputs": {"M": M, "N": N, "K": K, "scale_bytes": 2},
        "outputs": {
            "bf16_weight_MB": round(bf16_bytes / 1e6, 2),
            "w4_plus_scales_MB": round(w4_total / 1e6, 2),
            "compression_ratio": round(ratio, 3),
            "GEMM_GFLOPs": round(flops / 1e9, 3),
            "hyp_mem_time_us_bf16": round(bf16_bytes / bw * 1e6, 2),
            "hyp_mem_time_us_w4": round(w4_total / bw * 1e6, 2),
            "hyp_compute_time_us_at_100TF": round(flops / peak * 1e6, 2),
        },
        "invariant": abs(ratio - 3.876) < 0.02 and flops == 2 * M * N * K,
        "boundary": "Arithmetic only; dequantization ops, scale layout, kernel tile efficiency, and hypothetical rates determine actual time. W4A8 uses 8-bit activations.",
    }


@check("weight-quantization")
def _weight_quant():
    params = 7e9
    bf16_bytes = params * 2
    w4_bytes = params * 0.5
    scales = (params / 128) * 2
    total_w4 = w4_bytes + scales
    bw = 1e12  # hypothetical
    return {
        "formula": "decode reads weights once per forward: bytes = P*bits/8 (+scale overhead); lower bound time ~ bytes/BW",
        "inputs": {"params": params, "group_size": 128, "hyp_BW_Bps": bw},
        "outputs": {
            "bf16_weight_GB": round(bf16_bytes / 1e9, 3),
            "w4_weight_GB": round(w4_bytes / 1e9, 3),
            "w4_scales_MB": round(scales / 1e6, 1),
            "w4_total_GB": round(total_w4 / 1e9, 3),
            "scale_overhead_ratio": round(scales / w4_bytes, 4),
            "hyp_decode_ms_bf16_1TBps": round(bf16_bytes / bw * 1e3, 2),
            "hyp_decode_ms_w4_1TBps": round(total_w4 / bw * 1e3, 2),
        },
        "invariant": abs(bf16_bytes / 1e9 - 14.0) < 1e-9 and abs(total_w4 / 1e9 - 3.609) < 0.002,
        "boundary": "Batch-1 GEMV lower-bound model; real decode also reads KV cache/activations and pays dequant/activation-quant overhead. Bandwidth is hypothetical.",
    }


# ---------------------------------------------------------------------------
# Reliability / capacity
# ---------------------------------------------------------------------------

@check("admission-backpressure")
def _admission_backpressure():
    mu = 10.0  # illustrative service rate req/s
    rows = []
    for lam in (8.0, 9.0, 9.5, 9.9):
        wq = lam / (mu * (mu - lam))
        lq = lam * wq
        rows.append({"lambda": lam, "rho": round(lam / mu, 2), "Wq_s": round(wq, 3), "Lq": round(lq, 2)})
    return {
        "formula": "M/M/1: rho=lambda/mu; Wq=lambda/(mu*(mu-lambda)); Lq=lambda*Wq",
        "inputs": {"mu_rps": mu, "lambdas": [8.0, 9.0, 9.5, 9.9]},
        "outputs": {"rows": rows},
        "invariant": rows[-1]["Wq_s"] > 5 * rows[0]["Wq_s"],
        "boundary": "Idealized M/M/1 queue to show nonlinear waiting near saturation; real inference service has batching, priorities and variable service time.",
    }


@check("capacity-planning")
def _capacity():
    lam, svc, target_util = 50.0, 0.15, 0.7
    offered = lam * svc
    replicas = math.ceil(offered / target_util)
    prefill_s, decode_s, arr = 0.05, 0.4, 20.0
    np_ = math.ceil(arr * prefill_s / 0.8)
    nd = math.ceil(arr * decode_s / 0.8)
    return {
        "formula": "offered_load=lambda*S; replicas=ceil(offered/target_util); PD balance Np*rate_p = Nd*rate_d",
        "inputs": {"lambda_rps": lam, "service_s": svc, "target_util": target_util,
                   "PD_example": {"prefill_s": prefill_s, "decode_s": decode_s, "arrival_rps": arr, "headroom_util": 0.8}},
        "outputs": {
            "offered_erlangs": offered,
            "replicas": replicas,
            "PD_Np": np_,
            "PD_Nd": nd,
            "PD_ratio": f"{np_}:{nd}",
        },
        "invariant": replicas == 11 and np_ == 2 and nd == 10,
        "boundary": "Erlang-style sizing arithmetic; ignores SLO distribution, burstiness, startup time, and heterogeneous replicas.",
    }


@check("failure-recovery")
def _failure():
    mtbf_h, mttr_min = 1000.0, 5.0
    avail = mtbf_h / (mtbf_h + mttr_min / 60)
    # illustrative restart + weight load + warmup; recompute cost after KV loss
    recovery_s = 30 + 40 + 10
    prefill_tok_s = 20000.0
    lost_prompt = 2000
    recompute_s = lost_prompt / prefill_tok_s
    n = 8
    a_n = 1 - (1 - avail) ** n  # at least one of n independent failures available, simplistic
    return {
        "formula": "A=MTBF/(MTBF+MTTR); recovery = detect + process restart + weight load + warmup; KV loss -> recompute",
        "inputs": {"MTBF_h": mtbf_h, "MTTR_min": mttr_min, "recovery_parts_s": [30, 40, 10], "lost_prompt_tokens": lost_prompt},
        "outputs": {
            "single_availability": round(avail, 6),
            "downtime_per_year_h": round((1 - avail) * 8760, 2),
            "recovery_s": recovery_s,
            "recompute_s_at_20k_tok_s": round(recompute_s, 3),
            "naive_n8_any_survives": round(a_n, 6),
        },
        "invariant": abs(avail - 0.9999167) < 1e-6 and recovery_s == 80,
        "boundary": "Availability arithmetic only; correlated node failures and failover policy dominate real systems. 20k tok/s prefill is illustrative.",
    }


# ---------------------------------------------------------------------------
# Request frontend
# ---------------------------------------------------------------------------

@check("chat-template-tokenization")
def _chat_tok():
    chars = 4000
    tokens = 1000
    tok_rate = 20000.0  # hypothetical tokens/s per worker
    single_ms = tokens / tok_rate * 1e3
    batch_tokens = 64 * 512
    batch_ms = batch_tokens / tok_rate * 1e3
    ttft = 500.0
    return {
        "formula": "tokenize_time = tokens/tokenizer_rate; share of TTFT = tokenize/(queue+tokenize+prefill)",
        "inputs": {"chars": chars, "tokens": tokens, "hyp_tokens_per_s": tok_rate, "batch": [64, 512], "TTFT_ms": ttft},
        "outputs": {
            "single_tokenize_ms": round(single_ms, 3),
            "single_share_of_500ms": round(single_ms / ttft, 4),
            "batch_tokenize_ms": round(batch_ms, 2),
        },
        "invariant": abs(single_ms - 50.0) < 1e-9,
        "boundary": "CPU timing arithmetic with hypothetical tokenizer throughput; actual cost depends on tokenizer implementation, chat template, caching and batching.",
    }


@check("cpu-scheduler-path")
def _cpu_path():
    C, G = 2.0, 5.0  # ms, illustrative
    sync = C + G
    overlap = C + max(C, G) + G  # 2 batches, fill/drain
    steady_sync, steady_overlap = 2 * (C + G), 2 * max(C, G)
    return {
        "formula": "sync_step=C+G; overlapped steady-state=N*max(C,G); 2-batch pipeline=C+max(C,G)+G",
        "inputs": {"C_sched_ms": C, "G_gpu_ms": G},
        "outputs": {
            "sync_step_ms": sync,
            "steady_speedup_if_G_gt_C": round(steady_sync / steady_overlap, 3),
            "two_batch_sync_ms": 2 * sync,
            "two_batch_overlap_ms": overlap,
        },
        "invariant": abs(sync - 7.0) < 1e-9 and steady_overlap == 10.0,
        "boundary": "Two-stage timing model; ignores dependencies, sampling synchronization, CUDA graph effects and actual scheduler CPU time.",
    }


@check("multimodal-preprocess")
def _mm_preprocess():
    images = 8
    tokens_per_image = 1296
    vision_tokens = images * tokens_per_image
    text_tokens = 512
    # hypothetical preprocess/encoder times per image and per-token prefill time
    pre_ms, enc_ms, prefill_us_per_tok = 25.0, 40.0, 20.0  # illustrative
    cached_ms = 5.0
    return {
        "formula": "expanded prompt tokens = text + sum(image_tokens); TTFT adds decode/resize + ViT + expanded prefill",
        "inputs": {"images": images, "tokens_per_image": tokens_per_image, "text_tokens": text_tokens,
                   "hyp_pre_ms_per_image": pre_ms, "hyp_enc_ms_per_image": enc_ms, "hyp_prefill_us_per_token": prefill_us_per_tok},
        "outputs": {
            "vision_tokens": vision_tokens,
            "total_prompt_tokens": vision_tokens + text_tokens,
            "vision_token_share": round(vision_tokens / (vision_tokens + text_tokens), 4),
            "hyp_preprocess_ms": pre_ms * images,
            "hyp_encoder_ms": enc_ms * images,
            "hyp_expanded_prefill_ms": round((vision_tokens + text_tokens) * prefill_us_per_tok / 1000, 2),
            "hyp_cache_hit_ms": cached_ms * images,
        },
        "invariant": vision_tokens == 10368,
        "boundary": "All millisecond parameters are hypothetical. Token counts follow Qwen-VL-style patch/merge math; preprocessing/ViT performance is model/implementation specific.",
    }


@check("postprocess-parsing")
def _postprocess():
    s = "你好"
    raw = s.encode("utf-8")
    # split inside the 3-byte first character
    parts = [raw[:1], raw[1:]]
    bad = parts[0].decode("utf-8", errors="replace")
    held_prefix = "你".encode("utf-8")
    good = [parts[0] + parts[1]]
    return {
        "formula": "only emit complete UTF-8 prefixes; hold back incomplete tail bytes (like detokenizer printable prefix)",
        "inputs": {"utf8_bytes": list(raw), "split": [list(parts[0]), list(parts[1])]},
        "outputs": {
            "naive_first_chunk_text": bad,
            "naive_has_replacement_char": "\ufffd" in bad,
            "held_back_bytes": len(parts[0]),
            "joined_decoded": good[0].decode("utf-8"),
        },
        "invariant": "\ufffd" in bad and good[0].decode("utf-8") == s,
        "boundary": "UTF-8 boundary toy example; stop-string trimming, reasoning tags, and tool-call parsers also depend on format-specific state and buffer sizes.",
    }


# ---------------------------------------------------------------------------
# Routing / control plane
# ---------------------------------------------------------------------------

@check("admission-control")
def _admission_control():
    capacity_tokens = 100_000
    safety = 0.9
    budget = capacity_tokens * safety
    prompt, max_new = 4_000, 4_000
    reserve = prompt + max_new
    admitted_reserved = int(budget // reserve)
    prompt_only = int(budget // prompt)
    return {
        "formula": "safe_budget = capacity*safety; reserve = prompt + max_new (or prompt only with overcommit risk)",
        "inputs": {"capacity_tokens": capacity_tokens, "safety": safety, "prompt": prompt, "max_new": max_new},
        "outputs": {
            "safe_budget_tokens": budget,
            "reserve_per_req_tokens": reserve,
            "admitted_with_reservation": admitted_reserved,
            "admitted_prompt_only": prompt_only,
        },
        "invariant": admitted_reserved == 11 and prompt_only == 22,
        "boundary": "Static reservation arithmetic; real engines grow KV per decode step and may retract asynchronously. Reservation avoids overcommit at cost of idle capacity.",
    }


@check("cache-aware-routing")
def _cache_aware():
    workers = {
        "w0": {"load": 5, "match_chars": 800},
        "w1": {"load": 5, "match_chars": 0},
        "w2": {"load": 5, "match_chars": 200},
        "w3": {"load": 5, "match_chars": 0},
    }
    prompt_chars = 1000
    cache_threshold = 0.5
    best = max(workers, key=lambda w: workers[w]["match_chars"])
    match_rate = workers[best]["match_chars"] / prompt_chars
    chosen = best if match_rate > cache_threshold else "min_load_tiebreak"
    # imbalance condition: max-min > abs_threshold AND max > min*rel_threshold
    maxl, minl = 12, 2
    imbalanced = (maxl - minl) > 2 and maxl > 1.5 * minl
    return {
        "formula": "match_rate = matched_chars/input_chars; route to best match if > cache_threshold; switch to min-load if imbalanced",
        "inputs": {"workers": workers, "prompt_chars": prompt_chars, "cache_threshold": cache_threshold,
                   "imbalance_example": {"max": maxl, "min": minl, "abs_thr": 2, "rel_thr": 1.5}},
        "outputs": {
            "best_worker": best,
            "best_match_rate": match_rate,
            "route_decision": chosen,
            "imbalance_detected": imbalanced,
        },
        "invariant": best == "w0" and chosen == best and imbalanced is True,
        "boundary": "Policy-decision arithmetic mirrors gateway cache_aware conditions; only a heuristic over request text and load, no KV inspection.",
    }


@check("pd-routing")
def _pd_routing():
    prompt_tokens = 4096
    kv_bytes_per_token = 262144  # from DCP example: 64 layers, 8 KV heads, d=128, bf16
    kv_bytes = prompt_tokens * kv_bytes_per_token
    bw = 25e9  # hypothetical 25 GB/s link
    transfer_ms = kv_bytes / bw * 1e3
    room = 13
    dp = 4
    return {
        "formula": "KV_transfer_bytes = prompt_tokens * KV_bytes/token; transfer_time=bytes/link_BW; decode rank = bootstrap_room % dp",
        "inputs": {"prompt_tokens": prompt_tokens, "KV_bytes_per_token": kv_bytes_per_token, "hyp_link_BW_Bps": bw, "bootstrap_room": room, "dp": dp},
        "outputs": {
            "KV_transfer_GiB": round(kv_bytes / (1 << 30), 3),
            "hyp_transfer_ms_at_25GBps": round(transfer_ms, 2),
            "decode_dp_rank": room % dp,
        },
        "invariant": kv_bytes == 1 * (1 << 30) and room % dp == 1,
        "boundary": "Hypothetical link bandwidth and 256 KiB/token KV; actual MLA/KV quantization/backend changes size. Prefill-decode transfer may overlap partially with compute.",
    }


@check("request-routing")
def _request_routing():
    loads = [10, 2, 8, 0]
    avg = (sum(loads) + 1) / len(loads)  # +1 incoming request in prefix_hash load_ok
    factor = 1.25
    threshold = avg * factor
    overloaded = [i for i, l in enumerate(loads) if l > threshold]
    p2 = min(loads[0], loads[2])
    return {
        "formula": "prefix_hash load_ok: load <= ((total+1)/N)*load_factor; P2 chooses lower of two sampled workers",
        "inputs": {"loads": loads, "load_factor": factor},
        "outputs": {
            "avg_with_incoming": round(avg, 3),
            "load_threshold": round(threshold, 3),
            "workers_over_threshold": overloaded,
            "p2_example_min_of_0_and_2": p2,
        },
        "invariant": overloaded == [0, 2] and p2 == 8,
        "boundary": "Policy arithmetic from gateway prefix_hash/power_of_two code; random sampling makes P2 probabilistic, and load metric must be fed correctly.",
    }


@check("semantic-routing")
def _semantic():
    C_s, C_l, C_chk = 1.0, 10.0, 0.5
    def expected(p):
        return C_s + C_chk + p * C_l
    breakeven = (C_l - (C_s + C_chk)) / C_l
    return {
        "formula": "E[cost]=C_s+C_chk+p*C_l; cascade beats always-large iff p < (C_l-C_s-C_chk)/C_l (ignoring quality penalty)",
        "inputs": {"C_s": C_s, "C_l": C_l, "C_chk": C_chk},
        "outputs": {
            "breakeven_p": round(breakeven, 3),
            "cost_p03": round(expected(0.3), 3),
            "cost_p09": round(expected(0.9), 3),
            "always_large_cost": C_l,
        },
        "invariant": abs(breakeven - 0.85) < 1e-9 and expected(0.3) < C_l < expected(0.9),
        "boundary": "Cost arithmetic only; quality target and classifier error penalty are additional constraints. Pinned SGLang gateway policies route by model_id/worker, not semantic complexity; no core semantic router was found.",
    }


# ---------------------------------------------------------------------------
# Sampling / structured output
# ---------------------------------------------------------------------------

@check("sampling")
def _sampling():
    logits = [2.0, 1.0, 0.0]
    p1 = softmax(logits)
    p05 = softmax([x / 0.5 for x in logits])
    # top_p=0.9 on p1: keep descending until cumulative >= 0.9
    order = sorted(range(3), key=lambda i: -p1[i])
    cum, keep = 0.0, []
    for i in order:
        keep.append(i)
        cum += p1[i]
        if cum >= 0.9:
            break
    kept_mass = sum(p1[i] for i in keep)
    renorm = [p1[i] / kept_mass if i in keep else 0.0 for i in range(3)]
    return {
        "formula": "p_i = softmax(logits/T); greedy is top_k=1 (temperature=0); top_p keeps smallest prefix with mass >= p",
        "inputs": {"logits": logits, "T_cases": [1.0, 0.5], "top_p": 0.9},
        "outputs": {
            "probs_T1": [round(x, 4) for x in p1],
            "probs_T05": [round(x, 4) for x in p05],
            "top_p_kept_indices": keep,
            "top_p_kept_mass": round(kept_mass, 4),
            "renormalized": [round(x, 4) for x in renorm],
        },
        "invariant": keep == [0, 1] and abs(kept_mass - 0.9099) < 0.002,
        "boundary": "Exact toy softmax/top-p arithmetic; tie-breaking, float precision, seeds, penalties and backend kernels need runtime validation (see C500 sampling observation for one installed version).",
    }


@check("structured-output")
def _structured():
    # tiny JSON schema {"a": 1} over toy vocabulary states
    vocab = ["{", '"a"', ":", "1", "}", "x"]
    allowed_by_state = {
        "start": ["{"],
        "key": ['"a"'],
        "colon": [":"],
        "value": ["1"],
        "end": ["}"],
    }
    # Suppose model logits over 6 tokens are uniform-ish at value state
    logits = [1.0, 1.0, 1.0, 2.0, 1.0, 1.0]
    p = softmax(logits)
    mask = [i if tok == "1" else None for i, tok in enumerate(vocab)]
    allowed_idx = [3]
    kept = sum(p[i] for i in allowed_idx)
    constrained = [p[i] / kept if i in allowed_idx else 0.0 for i in range(len(p))]
    return {
        "formula": "mask invalid tokens to -inf; renormalize q_i = p_i / sum_{allowed} p_j; grammar state advances per token",
        "inputs": {"vocab": vocab, "allowed_by_state": allowed_by_state, "value_state_logits": logits},
        "outputs": {
            "unconstrained_value_probs": [round(x, 4) for x in p],
            "constrained_probs": [round(x, 4) for x in constrained],
            "allowed_mass": round(kept, 4),
        },
        "invariant": abs(sum(constrained) - 1.0) < 1e-9 and constrained[3] == 1.0,
        "boundary": "Toy grammar mask; real tokenizer-aware grammar must handle multi-character tokens crossing grammar boundaries, cache compilation, and backend-specific bitmask formats.",
    }


# ---------------------------------------------------------------------------
# Scheduling
# ---------------------------------------------------------------------------

@check("chunked-prefill")
def _chunked():
    S, C = 32768, 2048
    chunks = math.ceil(S / C)
    pairs = S * (S + 1) // 2
    # extra decode interference bound: one long prefill step tokens vs chunk budget
    return {
        "formula": "chunks=ceil(S/C); causal pairs unchanged S(S+1)/2; per-step query token budget bounded by C (+decode tokens)",
        "inputs": {"S": S, "chunk_size": C},
        "outputs": {
            "chunks": chunks,
            "causal_pairs": pairs,
            "uninterrupted_prefill_step_tokens": S,
            "chunk_step_tokens": C,
            "long_step_over_chunk_ratio": round(S / C, 1),
        },
        "invariant": chunks == 16 and S / C == 16.0,
        "boundary": "Chunk-count arithmetic; attention FLOPs are not reduced by chunking (cross-chunk attention remains), and extra per-step overhead exists.",
    }


@check("continuous-batching")
def _cont_batching():
    lens = [10, 50, 100, 200]
    n = len(lens)
    useful = sum(lens)
    static_slots = n * max(lens)
    static_util = useful / static_slots
    return {
        "formula": "static batch runs until longest request: computed slots = N*max(L); utilization = sum(L)/(N*max(L))",
        "inputs": {"lengths": lens},
        "outputs": {
            "useful_tokens": useful,
            "static_computed_slots": static_slots,
            "static_utilization": round(static_util, 4),
            "shortest_req_finish_step_static": max(lens),
            "shortest_req_finish_step_iteration_level": min(lens),
        },
        "invariant": static_slots == 800 and abs(static_util - 0.45) < 1e-9,
        "boundary": "Token-slot accounting ignores padding and per-step fixed overhead; continuous batching also needs arrivals to refill freed slots.",
    }


@check("distributed-scheduling")
def _dist_sched():
    counts = [100, 120, 80, 200]
    n = len(counts)
    mx = max(counts)
    total = sum(counts)
    efficiency = total / (n * mx)
    refresh_ms = 20.0
    burst = 100  # requests arriving within 5ms
    # speculative +1 per dispatch allows burst spreading during refresh window
    return {
        "formula": "DP gather max-padding efficiency = sum(tokens)/(N*max); load budget refresh throttled to 20ms",
        "inputs": {"rank_tokens": counts, "refresh_ms": refresh_ms, "burst": burst},
        "outputs": {
            "max_padded_slots": n * mx,
            "useful_slots": total,
            "efficiency": round(efficiency, 4),
            "refresh_window_ms": refresh_ms,
        },
        "invariant": abs(efficiency - 0.625) < 1e-9,
        "boundary": "Lockstep padding arithmetic and pinned refresh interval; actual DP traffic and wave behavior depend on EP collective backend and load.",
    }


@check("microbatch-overlap")
def _microbatch():
    C, G, N = 2.0, 5.0, 4  # ms, illustrative
    sync = N * (C + G)
    steady_overlap = N * max(C, G)
    two_batch_sync = 2 * (C + G)
    two_batch_overlap = C + max(C, G) + G
    return {
        "formula": "sync = N*(C+G); steady overlapped = N*max(C,G); 2-batch pipeline fill/drain = C+max(C,G)+G",
        "inputs": {"C_sched_ms": C, "G_gpu_ms": G, "N_batches": N},
        "outputs": {
            "sync_total_ms": sync,
            "overlapped_total_ms": steady_overlap,
            "speedup": round(sync / steady_overlap, 3),
            "two_batch_sync_ms": two_batch_sync,
            "two_batch_overlap_ms": two_batch_overlap,
        },
        "invariant": abs(sync - 28.0) < 1e-9 and steady_overlap == 20.0 and two_batch_overlap == 12.0,
        "boundary": "Two-resource timing model; ignores dependency hazards, sampling sync, compute/communication overlap and actual scheduler cost.",
    }


@check("preemption")
def _preemption():
    prompt, generated = 2000, 500
    kv_bytes_per_token = 262144  # 256 KiB/token example
    kv_bytes = (prompt + generated) * kv_bytes_per_token
    link_bw = 25e9  # hypothetical PCIe/offload BW
    swap_out_in_s = 2 * kv_bytes / link_bw
    prefill_rate = 20000.0  # hypothetical tokens/s
    recompute_s = (prompt + generated) / prefill_rate
    small_kv = 16 * 1024
    swap_small_s = 2 * (prompt + generated) * small_kv / link_bw
    return {
        "formula": "swap_time = 2*KV_bytes/offload_BW; recompute_time = tokens/prefill_rate; choose min plus overhead",
        "inputs": {"prompt": prompt, "generated": generated, "KV_bytes_per_token": kv_bytes_per_token,
                   "hyp_BW_Bps": link_bw, "hyp_prefill_tok_s": prefill_rate, "small_KV_bytes_per_token": small_kv},
        "outputs": {
            "kv_MiB": round(kv_bytes / (1 << 20), 1),
            "swap_out_in_ms": round(swap_out_in_s * 1e3, 2),
            "recompute_ms": round(recompute_s * 1e3, 2),
            "swap_small_kv_ms": round(swap_small_s * 1e3, 3),
        },
        "invariant": abs(kv_bytes / (1 << 20) - 625.0) < 1e-6 and swap_out_in_s < recompute_s,
        "boundary": "Hypothetical bandwidth/prefill rate; KV size and recompute cost vary widely. Swap also consumes host memory and serialization capacity.",
    }


@check("scheduling-policies")
def _sched_policies():
    t_a, t_b = 50.0, 0.5  # ms, illustrative prefill times
    fcfs_b_ttft = t_a + t_b
    spf_b_ttft = t_b
    spf_a_ttft = t_a + t_b
    return {
        "formula": "FCFS: later short request waits behind earlier long prefill; SPF serves short first (starvation counterexample under endless short arrivals)",
        "inputs": {"long_prefill_ms": t_a, "short_prefill_ms": t_b},
        "outputs": {
            "fcfs_short_ttft_ms": fcfs_b_ttft,
            "spf_short_ttft_ms": spf_b_ttft,
            "spf_long_ttft_ms": spf_a_ttft,
            "short_speedup_ms_saved": round(fcfs_b_ttft - spf_b_ttft, 1),
        },
        "invariant": fcfs_b_ttft == 50.5 and spf_a_ttft == 50.5,
        "boundary": "Two-request toy schedule; policies interact with chunked prefill, cache hits, priorities and preemption. SGLang exposes lpm/random/fcfs/dfs-weight/lof/priority/routing-key/hrrn/shortest-prefill-first choices.",
    }


@check("slo-aware-scheduling")
def _slo():
    # priority preemption threshold example; slack = deadline - now - service
    threshold = 10
    diff_no = abs(15 - 10)
    diff_yes = abs(22 - 10)
    deadline_s, arrival_s, service_s = 10.0, 6.0, 2.0
    slack = deadline_s - arrival_s - service_s
    return {
        "formula": "slack = deadline - now - service; priority preemption only if priority gap >= threshold (SGLang default 10)",
        "inputs": {"threshold": threshold, "pairs": [[10, 15], [10, 22]], "deadline_s": deadline_s, "arrival_s": arrival_s, "service_s": service_s},
        "outputs": {
            "gap_5_preempts": diff_no >= threshold,
            "gap_12_preempts": diff_yes >= threshold,
            "slack_s": slack,
            "meets_slo_if_started_now": slack >= 0,
        },
        "invariant": (diff_no >= threshold) is False and (diff_yes >= threshold) is True and slack == 2.0,
        "boundary": "Threshold/slack arithmetic; EDF/priority scheduling is not sufficient under overload (U>1), and SLO definitions vary by metric.",
    }


# ---------------------------------------------------------------------------
# Speculative decoding
# ---------------------------------------------------------------------------

@check("adaptive-speculation")
def _adaptive_spec():
    alpha = 0.8
    rows = []
    for k in (0, 1, 3, 5, 7):
        accepted = sum(alpha ** i for i in range(1, k + 1))
        rows.append({"k": k, "E_accepted_draft": round(accepted, 4), "E_total_tokens_per_step": round(1 + accepted, 4)})
    return {
        "formula": "E[accepted draft tokens] = sum_{i=1..k} alpha^i = alpha*(1-alpha^k)/(1-alpha); total/step = 1 + E[accepted]",
        "inputs": {"alpha": alpha, "k_cases": [0, 1, 3, 5, 7]},
        "outputs": {"rows": rows},
        "invariant": abs(rows[2]["E_accepted_draft"] - 1.952) < 1e-9,
        "boundary": "Constant per-token acceptance model; real acceptance varies by position/request and draft/verify costs grow with k. SGLang adaptive defaults change candidate steps by batch size.",
    }


@check("draft-methods")
def _draft_methods():
    target_ms = 5.0  # hypothetical target verify time per token
    methods = {
        "ngram": {"draft_ms": 0.1, "alpha": 0.3},
        "eagle": {"draft_ms": 1.0, "alpha": 0.7},
        "mtp": {"draft_ms": 0.5, "alpha": 0.6},
    }
    k = 3
    out = {}
    for name, m in methods.items():
        accepted = sum(m["alpha"] ** i for i in range(1, k + 1))
        tokens = 1 + accepted
        # simplified: draft cost per step + verify time per draft-window (k+1 tokens)
        verify_ms = target_ms * (k + 1)  # verify k candidates + bonus in one target forward ideally; illustrative
        step_ms = m["draft_ms"] * k + target_ms  # illustrative target verify ~ one target step
        speedup = tokens / (step_ms / target_ms)
        out[name] = {"accepted": round(accepted, 4), "tokens_step": round(tokens, 4),
                     "step_ms_illustrative": round(step_ms, 3), "speedup_vs_target": round(speedup, 3)}
    return {
        "formula": "illustrative speedup = (1+E[accepted])/(draft_time+verify_time)/target_token_time",
        "inputs": {"target_ms_per_token_hyp": target_ms, "k": k, "methods": methods},
        "outputs": {"methods": out},
        "invariant": all(v["tokens_step"] > 1 for v in out.values()),
        "boundary": "Illustrative cost numbers only; no measured speedup. Methods differ in training, tokenizer/vocab, tree width, KV cost and compatibility.",
    }


@check("verification-acceptance")
def _verify_accept():
    p = [0.5, 0.3, 0.2]
    q = [0.7, 0.2, 0.1]
    accept = sum(min(a, b) for a, b in zip(p, q))
    residual = [max(a - b, 0) for a, b in zip(p, q)]
    s = sum(residual)
    residual_norm = [x / s for x in residual]
    return {
        "formula": "accept_prob = sum_v min(p_v,q_v); residual r_v = max(p_v-q_v,0); normalize r / sum(r)",
        "inputs": {"p_target": p, "q_draft": q},
        "outputs": {
            "accept_prob": round(accept, 4),
            "residual_mass": round(s, 4),
            "residual_norm": [round(x, 4) for x in residual_norm],
        },
        "invariant": abs(accept - 0.8) < 1e-9 and abs(sum(residual_norm) - 1.0) < 1e-9,
        "boundary": "Single-position rejection-sampling identity; greedy/tree/block verification and fp rounding need kernel-level tests (vllm_metax patches rejection sampler block size on MACA).",
    }


@check("speculative-runtime")
def _spec_runtime():
    layers, kv_heads, head_dim, b = 5, 4, 128, 2
    draft_bytes = 2 * layers * kv_heads * head_dim * b
    target_layers = 64
    target_bytes = 2 * target_layers * 8 * head_dim * b
    return {
        "formula": "draft KV bytes/token = 2*L_d*H_kv*d*b; compare with target pool; shared slot indexing still consumes per-token slots",
        "inputs": {"draft_L": layers, "draft_Hkv": kv_heads, "d": head_dim, "b": b, "target_L": target_layers, "target_Hkv": 8},
        "outputs": {
            "draft_KV_bytes_per_token": draft_bytes,
            "target_KV_bytes_per_token": target_bytes,
            "draft_fraction_of_target": round(draft_bytes / target_bytes, 4),
        },
        "invariant": draft_bytes == 10240 and abs(draft_bytes / target_bytes - 0.0390625) < 1e-9,
        "boundary": "Arithmetic matches SGLang speculative_draft_kv_cache_dtype doc example (5-layer DFLASH draft 10240 bytes/token bf16); target shape is illustrative.",
    }


# ---------------------------------------------------------------------------
# Weight / memory
# ---------------------------------------------------------------------------

@check("gpu-memory-planning")
def _memory_planning():
    # use KernelWiki verified C500 memory capacity only as a labeled example; arithmetic generic
    capacity_gib = 68283269120 / (1 << 30)  # c500-memory-capacity runtime-query value in hardware-profiles.yaml
    weights, act, graphs, reserved, headroom_frac = 14.0, 4.0, 2.0, 1.0, 0.05
    headroom = capacity_gib * headroom_frac
    kv_gib = capacity_gib - weights - act - graphs - reserved - headroom
    kv_bytes_per_token = 262144
    tokens = int(kv_gib * (1 << 30) // kv_bytes_per_token)
    return {
        "formula": "KV_budget = device_capacity - weights - activations - graph_pools - reserved - headroom; tokens = floor(KV_budget / KV_bytes_per_token)",
        "inputs": {"capacity_query_bytes": 68283269120, "weights_GiB": weights, "act_GiB": act, "graphs_GiB": graphs,
                   "reserved_GiB": reserved, "headroom_frac": headroom_frac, "KV_bytes_per_token": kv_bytes_per_token},
        "outputs": {
            "capacity_GiB": round(capacity_gib, 4),
            "headroom_GiB": round(headroom, 3),
            "KV_budget_GiB": round(kv_gib, 3),
            "token_capacity": tokens,
            "blocks_at_16_tokens": tokens // 16,
        },
        "invariant": abs(capacity_gib - 63.586) < 0.01 and tokens > 0,
        "boundary": "Capacity bytes come from KernelWiki hardware-profiles.yaml c500-memory-capacity (runtime-query, verified); other terms and 256 KiB/token are hypothetical. This is a budget formula, not a measured engine pool.",
    }


@check("weight-loading")
def _weight_loading():
    params = 100e9
    bf16_gb = params * 2 / 1e9
    storage_bw = 5e9  # hypothetical 5 GB/s per replica
    seconds = params * 2 / storage_bw
    tp = 8
    per_rank_gb = bf16_gb / tp
    cluster_gb = bf16_gb * 16
    cluster_seconds = cluster_gb * 1e9 / storage_bw
    return {
        "formula": "weight_bytes = P * bytes_per_param; load_time = bytes / storage_bw; sharded per-rank bytes /= TP (if sharded read)",
        "inputs": {"params": params, "storage_BW_Bps": storage_bw, "TP": tp, "replicas": 16},
        "outputs": {
            "bf16_weight_GB": bf16_gb,
            "per_rank_TP8_GB": per_rank_gb,
            "load_time_s_5GBps": seconds,
            "cluster_16_replicas_GB": cluster_gb,
            "serialized_cluster_load_s_5GBps": cluster_seconds,
        },
        "invariant": bf16_gb == 200.0 and per_rank_gb == 25.0 and seconds == 40.0 and cluster_seconds == 640.0,
        "boundary": "Hypothetical storage bandwidth; real cold start depends on checkpoint format, sharded reads, page cache, parallelism, and overlap with init.",
    }


@check("weight-residency-offload")
def _residency():
    weights_gb = 14.0
    offload_bw = 25e9  # hypothetical
    offload_s = weights_gb * 1e9 / offload_bw
    freed_tokens = weights_gb * (1 << 30) // 262144
    sleep_s = 3600.0
    return {
        "formula": "offload time = weight_bytes / host_link_BW; freed KV tokens = freed_bytes / KV_bytes_per_token",
        "inputs": {"weights_GB": weights_gb, "hyp_link_BW_Bps": offload_bw, "KV_bytes_per_token": 262144, "sleep_s": sleep_s},
        "outputs": {
            "offload_or_reload_s": round(offload_s, 3),
            "roundtrip_s": round(2 * offload_s, 3),
            "freed_KV_tokens": freed_tokens,
            "roundtrip_fraction_of_1h_sleep": round(2 * offload_s / sleep_s, 5),
        },
        "invariant": abs(offload_s - 0.56) < 1e-9 and freed_tokens == 57344,
        "boundary": "Hypothetical link bandwidth and 256 KiB/token; offloading helps only when idle duration amortizes transfer and host RAM is available. vllm_metax MacaMemBackend level semantics are cited from source.",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=str(Path(__file__).with_name("results.txt")))
    parser.add_argument("--json-output", default=None)
    args = parser.parse_args()

    ids = [cid for cid, _ in CHECKS]
    if len(ids) != 54 or len(set(ids)) != 54:
        raise SystemExit(f"expected 54 unique checks, got {len(ids)}/{len(set(ids))}")
    results = {}
    lines = []
    lines.append("Conceptual derivation checks for serving concept cards")
    lines.append("Boundary: pure-Python arithmetic; hypothetical parameters are labeled; no GPU measurement.")
    lines.append("")
    for cid, fn in CHECKS:
        res = fn()
        results[cid] = res
        status = "OK" if res["invariant"] else "FAIL"
        lines.append(f"[{status}] {cid}")
        lines.append(f"  formula: {res['formula']}")
        lines.append(f"  inputs: {json.dumps(res['inputs'], ensure_ascii=False, sort_keys=True)}")
        lines.append(f"  outputs: {json.dumps(res['outputs'], ensure_ascii=False, sort_keys=True)}")
        lines.append(f"  boundary: {res['boundary']}")
        lines.append("")
        if not res["invariant"]:
            raise SystemExit(f"check failed: {cid}")
    text = "\n".join(lines)
    out = Path(args.output)
    out.write_text(text, encoding="utf-8")
    if args.json_output:
        Path(args.json_output).write_text(json.dumps(results, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    print(f"{len(results)} checks OK -> {out}")


if __name__ == "__main__":
    main()
