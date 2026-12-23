#!/usr/bin/env python3
"""Deterministic arithmetic checks for input-reduction and multimodal cards (CPU only)."""
import math


def close(a, b, tol=1e-9):
    assert abs(a - b) <= tol * max(1.0, abs(a), abs(b)), (a, b)


def input_reduction():
    N, T, F = 7e9, 4096, 300e12
    linear = 2 * N * T
    assert linear == 5.7344e13
    t_lin = linear / F
    close(t_lin * 1e3, 191.1466667, 1e-6)
    r = 0.5
    T2 = int(T * (1 - r))
    t_lin2 = 2 * N * T2 / F
    close(t_lin2 * 1e3, 95.5733333, 1e-6)
    # Mixed prefill: 80% linear, 20% quadratic in T; attention term scales T^2.
    lin_share, quad_share = 0.8, 0.2
    saved_frac = lin_share * r + quad_share * (1 - (1 - r) ** 2)
    close(saved_frac, 0.55)
    # KV bytes scale linearly with T: halved at r=0.5.
    print(f"CASE input_reduction T={T}->{T2} linear_full={t_lin*1e3:.2f} ms linear_reduced={t_lin2*1e3:.2f} ms")
    print(f"  prefill_saved_fraction(r={r},lin={lin_share},quad={quad_share})={saved_frac:.2f}")


def semantic_cache():
    h, C_engine, C_lookup, C_error = 0.30, 0.200, 0.005, 10.0
    h_fp = 0.005
    net = h * (C_engine - C_lookup) - (1 - h) * C_lookup - h_fp * C_error
    close(net, 0.005)
    net_bad = h * (C_engine - C_lookup) - (1 - h) * C_lookup - 0.02 * C_error
    close(net_bad, -0.145)
    # Prefix-cache hit saves prefill only (example 120/200 ms); semantic hit
    # bypasses both prefill and decode (200 ms).
    print(f"CASE semantic_cache h={h} C_engine={C_engine} h_fp={h_fp} net={net*1e3:.2f} ms; h_fp=0.02 net={net_bad*1e3:.2f} ms")


def model_cascade():
    C_s, C_l, C_chk = 0.020, 0.200, 0.002
    p = 0.10
    e_cost = C_s + C_chk + p * C_l
    close(e_cost, 0.042)
    Q_s, Q_l = 0.80, 0.98
    e_quality = (1 - p) * Q_s + p * Q_l
    close(e_quality, 0.818)
    # p needed to reach Q*=0.95 when Q_l=0.98, Q_s=0.80.
    p_q95 = (0.95 - Q_s) / (Q_l - Q_s)
    close(p_q95, 0.8333333333, 1e-8)
    # Cost crossover vs always-large for target cost 42 ms:
    p_cost = (C_l - e_cost) / (C_l - C_s + C_chk)
    close(p_cost, 0.8681318681, 1e-8)
    # Escalated latency is additive: 20 + 2 + 200 = 222 ms.
    esc_lat = C_s + C_chk + C_l
    close(esc_lat, 0.222)
    print(f"CASE model_cascade p={p} E_cost={e_cost*1e3:.1f} ms E_quality={e_quality:.3f} p_Q95={p_q95:.3f} p_cost={p_cost:.3f} esc_lat={esc_lat*1e3:.0f} ms")


def audio_serving():
    dur = 600.0
    raw_48k_stereo_16 = dur * 48000 * 2 * 2
    raw_16k_mono_16 = dur * 16000 * 1 * 2
    assert raw_48k_stereo_16 == 115200000
    assert raw_16k_mono_16 == 19200000
    close(raw_48k_stereo_16 / 1024**2, 109.86328125)
    # 75 s clip with 30 s window -> chunks 30, 30, 15 (last may be shorter).
    clip, window = 75.0, 30.0
    chunks = math.ceil(clip / window)
    assert chunks == 3
    # Energy-aware search per cut: 1 s window at 16 kHz in 100 ms strides (1600 samples).
    search_samples = int(16_000 * 1.0)
    stride = 1600
    windows_per_cut = search_samples // stride
    assert windows_per_cut == 10
    cuts = chunks - 1
    total_window_evals = cuts * windows_per_cut
    assert total_window_evals == 20
    # Streaming: chunk_size=2 s, unfixed_chunk_num=2 -> first emission after
    # 2 chunks (+ encode), 2 chunks still revisable.
    chunk_s = 2.0
    close(chunk_s * 2, 4.0)
    print(f"CASE audio_serving 10min48kstereo={raw_48k_stereo_16/1024**2:.2f} MiB 16kmono={raw_16k_mono_16/1024**2:.2f} MiB clip75s_chunks={chunks}")
    print(f"  search_windows/cut={windows_per_cut} total={total_window_evals}; streaming first_emit_chunk2={chunk_s*2:.1f}s")


def multimodal_runtime():
    E_ms, P_ms, D_ms = 80.0, 120.0, 20.0
    colocated = max(E_ms + P_ms, D_ms)
    decoupled_llm = P_ms + D_ms
    assert colocated == 200.0 and decoupled_llm == 140.0
    # Embedding handoff: 1024 tokens * hidden 4096 * bf16.
    emb_bytes = 1024 * 4096 * 2
    assert emb_bytes == 8 * 1024 * 1024
    t_xfer = emb_bytes / 25e9
    rtt = 0.001
    handoff_ms = (t_xfer + rtt) * 1e3
    close(handoff_ms, 1.33554432, 1e-5)
    assert handoff_ms < E_ms
    # Placeholder mismatch example: encoder emits 1000 tokens, placeholder count
    # 1024 -> splice must fail rather than silently truncate.
    assert 1000 != 1024
    print(f"CASE multimodal_runtime colocated_step={colocated:.0f} ms llm_only={decoupled_llm:.0f} ms emb={emb_bytes/1024**2:.0f} MiB handoff={handoff_ms:.3f} ms < E={E_ms:.0f} ms")


if __name__ == "__main__":
    for fn in (input_reduction, semantic_cache, model_cascade, audio_serving, multimodal_runtime):
        fn()
    print("SUMMARY input_multimodal PASS")
