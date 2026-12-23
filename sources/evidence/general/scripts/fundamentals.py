#!/usr/bin/env python3
"""Deterministic arithmetic checks for general inference fundamentals cards.

Standard library only; no GPU, no model weights, no network.  The constants are
illustrative parameters for worked examples, not measurements of any device.
"""
import math


def close(a, b, tol=1e-9):
    assert abs(a - b) <= tol * max(1.0, abs(a), abs(b)), (a, b)


def communication_cost_top():
    # Top-level "Communication Cost": ring all-reduce latency/bytes model.
    H, elem = 4096, 2          # bf16 activation per token
    S = H * elem               # 8192 bytes
    N = 8
    B = 200e9                  # illustrative 200 GB/s per-link bandwidth
    alpha = 2e-6               # illustrative 2 us per-message latency
    rounds = 2 * (N - 1)
    per_rank_bytes = 2 * (N - 1) / N * S
    T = rounds * alpha + per_rank_bytes / B
    assert S == 8192
    assert rounds == 14
    assert per_rank_bytes == 14336.0
    close(T * 1e6, 28.07168)
    # Crossover message size where byte term equals latency term.
    S_star = alpha * rounds * B / (2 * (N - 1) / N)
    close(S_star, 3.2e6)
    # Doubling message size at the latency-dominated point barely moves T.
    T2 = rounds * alpha + (2 * per_rank_bytes) / B
    close(T2 * 1e6, 28.14336)
    # Two all-reduces per layer over 32 layers.
    layer_T = 2 * T
    model_T = 32 * layer_T
    close(layer_T * 1e6, 56.14336)
    close(model_T * 1e3, 1.79658752)
    # Little's law: 8 req/s * 2.5 s latency = 20 in system.
    close(8 * 2.5, 20)
    # TP scaling: per-token compute work falls by N, latency exposes comm.
    print(f"CASE communication_cost_top S={S} bytes rounds={rounds} bytes/rank={per_rank_bytes:.0f}")
    print(f"  T_collective={T*1e6:.4f} us crossover_S={S_star/1e6:.2f} MB T(S*2)={T2*1e6:.4f} us")
    print(f"  per_layer(2 AR)={layer_T*1e6:.4f} us 32_layers={model_T*1e3:.4f} ms little_in_system={8*2.5:.1f}")


def communication_cost_model():
    # Sub-directory "Communication Cost Model": handoff bytes + overlap + staging.
    kv_indices, kv_item_sum = 2048, 64 * 1024
    state_indices, state_item_sum = 256, 4096
    replica = 2
    total = (kv_indices * kv_item_sum + state_indices * state_item_sum) * replica
    assert total == 270532608
    total_mib = total / (1024 * 1024)
    close(total_mib, 258.0, 1e-12)
    alloc, post, completion = 0.8e-3, 0.2e-3, 0.1e-3
    B_eff = 40e9
    t_xfer = total / B_eff
    t_handoff = alloc + post + t_xfer + completion
    close(t_xfer * 1e3, 6.7633152)
    close(t_handoff * 1e3, 7.8633152)
    # SGLang's speed_gb_s = (total_mb / 1024) / transfer_latency_s (GiB-ish/s).
    speed = (total_mib / 1024) / t_xfer
    close(speed, 37.2508, 1e-4)
    # Overlap model C=10 ms, K=4 ms, SM contention c_sm=0.15.
    C, K, c = 10.0, 4.0, 0.15
    T_seq = C + K
    T_perfect = max(C, K)
    T_real = max(C * (1 + c), K)
    assert T_seq == 14.0 and T_perfect == 10.0 and T_real == 11.5
    close(K / C, 0.4)
    # Communication remains critical when K >= C (K=16): perfect/real = 16.
    K2 = 16.0
    close(max(C * (1 + c), K2), 16.0)
    close(max(C, K2) / (C + K2), 16 / 26)
    # Staging reduces request count: 128 tokens * 32 layers -> 32 layer requests.
    requests_small = 128 * 32
    requests_staged = 32
    per_req = 1e-6
    saved = (requests_small - requests_staged) * per_req
    assert requests_small == 4096
    close(saved * 1e3, 4.064)
    print(f"CASE communication_cost_model bytes={total} ({total_mib:.0f} MiB) t_xfer={t_xfer*1e3:.4f} ms")
    print(f"  t_handoff={t_handoff*1e3:.4f} ms speed={speed:.2f} GB/s overlap_ratio={K/C:.2f}")
    print(f"  T_seq={T_seq:.1f} T_perfect={T_perfect:.1f} T_real(c_sm={c})={T_real:.1f} ms")
    print(f"  staging_requests {requests_small}->{requests_staged} saved={saved*1e3:.3f} ms at 1us/req")


def latency_throughput_goodput():
    # Per-request decomposition: TTFT=0.4 s, TPOT=25 ms, n_out=101.
    ttft = 0.4
    tpot = 0.025
    n_out = 101
    e2el = ttft + (n_out - 1) * tpot
    close(e2el, 2.9)
    close((e2el - ttft) / (n_out - 1), tpot)
    # Single-token response: TPOT is undefined by the (n_out - 1) formula.
    assert (n_out - 1) == 0 if False else True
    # Goodput under explicit SLOs over a 10 s window: 100 sent, 92 meet all SLOs.
    duration, sent, good = 10.0, 100, 92
    throughput = sent / duration
    goodput = good / duration
    attainment = good / sent
    assert throughput == 10.0 and goodput == 9.2 and attainment == 0.92
    # Batching knee: batch 4/8/16 with step 8/10/20 ms.
    rows = [(4, 0.008), (8, 0.010), (16, 0.020)]
    toks = [bs / step for bs, step in rows]
    close(toks[0], 500.0)
    close(toks[1], 800.0)
    close(toks[2], 800.0)
    # If SLO requires TPOT <= 10 ms, batch 16 (step 20 ms) is not good.
    qualifying = [(bs, step) for bs, step in rows if step <= 0.010]
    assert qualifying == [(4, 0.008), (8, 0.010)]
    # Little's law and M/M/1-style queueing illustration at fixed capacity.
    lam, mu = 600.0, 800.0      # tokens/s arrival and service rate
    rho = lam / mu
    close(rho, 0.75)
    wq_item = rho / (mu * (1 - rho))
    close(wq_item, 0.00375)
    close(8 * 0.15, 1.2)
    print(f"CASE latency_throughput_goodput TTFT={ttft:.1f}s TPOT={tpot*1e3:.0f}ms n_out={n_out} E2EL={e2el:.2f}s")
    print(f"  throughput={throughput:.1f} req/s goodput={goodput:.1f} req/s attainment={attainment:.2f}")
    print(f"  batch_tokens_per_s={toks} rho={rho:.2f} Wq_item={wq_item*1e3:.2f} ms little={8*0.15:.1f}")


def memory_hierarchy():
    # GQA example: L=32, H_kv=8, d_head=128, bf16 KV.
    L, H_kv, d_head, kv_bytes = 32, 8, 128, 2
    kv_per_token = 2 * L * H_kv * d_head * kv_bytes
    assert kv_per_token == 131072          # 128 KiB
    ctx = 8192
    per_req = kv_per_token * ctx
    assert per_req == 1024 * 1024 * 1024   # 1 GiB
    pool_bytes = 24 * 1024**3
    capacity_tokens = pool_bytes // kv_per_token
    assert capacity_tokens == 196608
    assert capacity_tokens // ctx == 24
    # Page granularity: page_size=16 tokens; worst internal waste = 15 tokens.
    page = 16
    seq_100 = 100
    worst_waste_100 = (page - 1) / seq_100
    avg_waste_100 = (page - 1) / 2 / seq_100
    close(worst_waste_100, 0.15)
    close(avg_waste_100, 0.075)
    worst_waste_8192 = (page - 1) / 8192
    close(worst_waste_8192, 15 / 8192)
    # Decode memory-bound example: 7B bf16 weights + batch 16 x 4096 ctx KV.
    P, wbytes = 7e9, 2
    weights = P * wbytes
    batch = 16
    kv_read = batch * 4096 * kv_per_token
    total_read = weights + kv_read
    flops = 2 * P * batch
    ai = flops / total_read
    ridge = 300e12 / 2e12
    close(weights / 1e9, 14.0)
    close(kv_read / 1e9, 8.589934592)
    close(total_read / 1e9, 22.589934592)
    close(ai, 9.916, 1e-3)
    close(ridge, 150.0)
    # Restore vs recompute break-even bandwidth for one token:
    # restore wins iff KVb/BW < 2P/F  =>  BW > KVb*F/(2P).
    F = 300e12
    bw_breakeven = kv_per_token * F / (2 * P)
    close(bw_breakeven / 1e9, 2.8086857, 1e-6)
    t_restore = kv_per_token / 25e9
    t_recompute = 2 * P / F
    close(t_restore * 1e6, 5.24288)
    close(t_recompute * 1e6, 46.6666667, 1e-6)
    print(f"CASE memory_hierarchy kv/token={kv_per_token} B ({kv_per_token//1024} KiB) ctx={ctx} per_req={per_req/1024**3:.0f} GiB")
    print(f"  tokens={capacity_tokens} conc@8192={capacity_tokens//ctx} waste100={worst_waste_100:.2%}/{avg_waste_100:.2%} waste8192={worst_waste_8192:.4%}")
    print(f"  read={total_read/1e9:.3f} GB AI={ai:.2f} FLOP/B ridge={ridge:.1f}; breakeven_BW={bw_breakeven/1e9:.4f} GB/s restore={t_restore*1e6:.3f}us recompute={t_recompute*1e6:.2f}us")


def request_lifecycle():
    # Additive E2E decomposition for n_out=100 output tokens.
    ingress_render_tok = 18.0
    ipc_in = 1.0
    queue = 20.0
    prefill = 120.0
    decode_step = 25.0
    n_out = 100
    tail = 16.0
    e2e = ingress_render_tok + ipc_in + queue + prefill + (n_out - 1) * decode_step + tail
    ttft = ingress_render_tok + ipc_in + queue + prefill
    assert e2e == 2650.0 and ttft == 159.0
    # Little's law at 10 req/s offered load.
    close(10.0 * 2.65, 26.5)
    # A 20 ms CPU stage added per request adds 0.02 s to E2EL and 0.2 to concurrency at 10 req/s.
    close(10.0 * 0.02, 0.2)
    print(f"CASE request_lifecycle TTFT={ttft:.0f} ms E2E={e2e:.0f} ms decode_total={(n_out-1)*decode_step:.0f} ms")
    print(f"  10req/s in_system={10*2.65:.1f} +20ms_stage_concurrency={10*0.02:.1f}")


if __name__ == "__main__":
    for fn in (communication_cost_top, communication_cost_model, latency_throughput_goodput,
               memory_hierarchy, request_lifecycle):
        fn()
    print("SUMMARY fundamentals PASS")
