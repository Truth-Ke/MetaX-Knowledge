#!/usr/bin/env python3
"""Deterministic arithmetic checks for disaggregation concept cards (CPU only)."""


def close(a, b, tol=1e-9):
    assert abs(a - b) <= tol * max(1.0, abs(a), abs(b)), (a, b)


def pd_disaggregation():
    # Workload: P=2048 prompt, G=128 output tokens; KV per token 128 KiB; link 50 GB/s.
    P, G = 2048, 128
    kv_per_token = 128 * 1024
    kv_bytes = P * kv_per_token
    assert kv_bytes == 256 * 1024 * 1024
    transfer_s = kv_bytes / 50e9
    handoff_s = transfer_s + 0.001  # + 1 ms bootstrap/post/completion example
    close(transfer_s * 1e3, 5.36870912)
    close(handoff_s * 1e3, 6.36870912)
    # Interference break-even: mixed-batch TPOT inflation delta over G steps must
    # exceed one-time handoff cost.
    delta_break_even = handoff_s / G
    close(delta_break_even * 1e6, 49.7555400, 1e-5)
    # Example: 2 ms/step inflation -> 256 ms, vs 6.37 ms handoff.
    step_penalty = 0.002
    total_penalty = step_penalty * G
    assert total_penalty == 0.256
    # Prefill compute reference (7B model, 300 TFLOP/s ideal): 2*P_model*P/F.
    prefill_s = 2 * 7e9 * P / 300e12
    close(prefill_s * 1e3, 95.5733333, 1e-6)
    print(f"CASE pd_disaggregation P={P} G={G} kv_bytes={kv_bytes/1024**2:.0f} MiB transfer={transfer_s*1e3:.3f} ms handoff={handoff_s*1e3:.3f} ms")
    print(f"  break_even_tpot_inflation={delta_break_even*1e6:.2f} us/step; 2ms_penalty_total={total_penalty*1e3:.0f} ms; prefill_ref={prefill_s*1e3:.2f} ms")


def kv_handoff():
    P, L, H, D, b, T, r = 4096, 32, 8, 128, 2, 4, 1
    kv_mha = P * L * 2 * H * D * b * r // T
    kv_mla = P * L * (512 + 64) * b * r // T
    assert kv_mha == 134217728
    assert kv_mla == 37748736
    close(kv_mha / 1024**2, 128.0, 1e-9)
    close(kv_mla / 1024**2, 36.0, 1e-9)
    fixed = 0.002 + 0.0005 + 0.0002 + 0.0005
    B = 40e9
    t_long = fixed + kv_mha / B
    close(fixed * 1e3, 3.2)
    close((kv_mha / B) * 1e3, 3.3554432)
    close(t_long * 1e3, 6.5554432)
    # Short prompt: P=128 -> 1/32 of bytes.
    P_small = 128
    kv_small = kv_mha * P_small // P
    assert kv_small == 4194304
    t_short = fixed + kv_small / B
    close(t_short * 1e3, 3.3048576)
    frac_fixed_short = fixed / t_short
    close(frac_fixed_short, 3.2 / 3.3048576, 1e-6)
    print(f"CASE kv_handoff P={P} MHA={kv_mha/1024**2:.0f} MiB MLA={kv_mla/1024**2:.0f} MiB t_long={t_long*1e3:.3f} ms")
    print(f"  short P={P_small} bytes={kv_small/1024**2:.0f} MiB t_short={t_short*1e3:.3f} ms fixed_share={frac_fixed_short:.2%}")


def pd_transfer_optimization():
    tokens, layers = 2048, 32
    per_token_layer = tokens * layers
    staged = layers
    assert per_token_layer == 65536 and staged == 32
    overhead = 1e-6
    saved = (per_token_layer - staged) * overhead
    close(saved * 1e3, 65.504)
    # Prefix reuse: history H=3072, new suffix N=1024.
    H, N = 3072, 1024
    total = H + N
    sent_fraction = N / total
    close(sent_fraction, 0.25)
    # Transfer time example for 128 MiB full KV at 40 GB/s -> 3.355 ms.
    full_bytes = 128 * 1024 * 1024
    t_full = full_bytes / 40e9
    t_suffix = t_full * sent_fraction
    close(t_full * 1e3, 3.3554432)
    close(t_suffix * 1e3, 0.8388608)
    # Staging is for heterogeneous TP; same TP bypass means no gain.
    print(f"CASE pd_transfer_optimization requests per-token-layer={per_token_layer} staged={staged} saved_at_1us={saved*1e3:.3f} ms")
    print(f"  reuse H={H} N={N} sent_fraction={sent_fraction:.2f} t_full={t_full*1e3:.3f} ms t_suffix={t_suffix*1e3:.3f} ms")


def multiturn_pd():
    H, N = 3072, 512
    hit = H / (H + N)
    close(hit, 0.8571428571428571)
    sent_fraction = N / (H + N)
    close(sent_fraction, 0.14285714285714285)
    P_model, F = 7e9, 300e12
    compute_full = 2 * P_model * (H + N) / F
    compute_reuse = 2 * P_model * N / F
    saved = compute_full - compute_reuse
    close(compute_full * 1e3, 167.2533333, 1e-6)
    close(saved * 1e3, 143.36)
    handoff = 0.001 + 0.0005 + 0.0002 + 0.0001 + (N * 128 * 1024) / 40e9
    close(handoff * 1e3, 3.4777216, 1e-6)
    # Small history boundary: H=64 tokens.
    H_small = 64
    saved_small = 2 * P_model * H_small / F
    close(saved_small * 1e3, 2.9866667, 1e-6)
    print(f"CASE multiturn_pd H={H} N={N} hit={hit:.4f} sent_fraction={sent_fraction:.4f}")
    print(f"  compute_full={compute_full*1e3:.2f} ms saved={saved*1e3:.2f} ms handoff={handoff*1e3:.3f} ms; H={H_small} saved={saved_small*1e3:.3f} ms")




def epd():
    # Embedding handoff cost: E=1024 tokens, hidden=4096, bf16.
    E, h, b = 1024, 4096, 2
    emb_bytes = E * h * b
    assert emb_bytes == 8 * 1024 * 1024
    B = 25e9
    t_emb = emb_bytes / B
    close(t_emb * 1e3, 0.33554432)
    rtt = 0.001
    t_handoff = t_emb + rtt
    close(t_handoff * 1e3, 1.33554432)
    # Tiny media: E=64 -> 512 KiB, transfer 0.021 ms + 1 ms RTT.
    E_small = 64
    emb_small = E_small * h * b
    assert emb_small == 512 * 1024
    t_small = emb_small / B + rtt
    close(t_small * 1e3, 1.02097152)
    # Encoder compute saved example: 40 ms vs handoff 1.34 ms.
    print(f"CASE epd E={E} emb={emb_bytes/1024**2:.0f} MiB transfer={t_emb*1e3:.3f} ms handoff={t_handoff*1e3:.3f} ms")
    print(f"  small E={E_small} emb={emb_small/1024:.0f} KiB handoff={t_small*1e3:.3f} ms (RTT-dominated)")


def afd():
    # Decode: T=8, hidden=4096, bf16, link 100 GB/s, per-layer A=0.1 ms, F=0.2 ms.
    T, h, b = 8, 4096, 2
    layer_bytes = T * h * b
    assert layer_bytes == 65536
    B = 100e9
    t_xfer = layer_bytes / B
    close(t_xfer * 1e6, 0.65536)
    A, F = 0.1e-3, 0.2e-3
    t_seq = A + F
    for t_send, t_recv, label in [(5e-6, 5e-6, "rtt10us"), (100e-6, 100e-6, "rtt200us")]:
        t_afd = max(A + t_send, F) + t_recv
        if label == "rtt10us":
            close(t_afd * 1e3, 0.205)
            assert t_afd < t_seq
        else:
            close(t_afd * 1e3, 0.3)
            assert abs(t_afd - t_seq) < 1e-12
    # Prefill bandwidth-bound: T=2048 -> 16 MiB per direction.
    T_pre = 2048
    pre_bytes = T_pre * h * b
    assert pre_bytes == 16 * 1024 * 1024
    t_pre_xfer = pre_bytes / B
    close(t_pre_xfer * 1e3, 0.16777216)
    print(f"CASE afd T={T} layer_bytes={layer_bytes} B xfer={t_xfer*1e6:.4f} us A={A*1e3} ms F={F*1e3} ms colocated={t_seq*1e3} ms")
    print(f"  rtt10us afd={ (max(A+5e-6,F)+5e-6)*1e3:.4f} ms vs seq={t_seq*1e3} ms; prefill T={T_pre} bytes={pre_bytes/1024**2:.0f} MiB xfer={t_pre_xfer*1e3:.3f} ms")


def frontend_disaggregation():
    R, D = 0.015, 0.005
    qps = 20.0
    cpu_per_s = qps * (R + D)
    close(cpu_per_s * 1e3, 400.0)
    # If engine scheduler CPU budget is 0.5 s per wall second, utilization is 80%.
    budget = 0.5
    close(cpu_per_s / budget, 0.8)
    # Split adds a network hop per direction: 1 ms each -> +2 ms E2E.
    hop_total = 0.002
    # Break-even: delay added by CPU contention > hop overhead.
    print(f"CASE frontend_disaggregation qps={qps} render+derender={cpu_per_s*1e3:.0f} ms/s engine_budget={budget*1e3:.0f} ms util={cpu_per_s/budget:.2f} hop_overhead={hop_total*1e3:.0f} ms")


def multistage_serving():
    stages = [10.0, 30.0, 10.0, 20.0]
    serial = sum(stages)
    bottleneck = max(stages)
    assert serial == 70.0 and bottleneck == 30.0
    N = 10
    pipelined = bottleneck * (N + len(stages) - 1)
    serial_N = serial * N
    assert pipelined == 390.0 and serial_N == 700.0
    close(serial_N / pipelined, 700 / 390)
    # Single request still pays sum + transfer per stage; pipelining doesn't cut it.
    print(f"CASE multistage_serving stages={stages} serial_request={serial} ms bottleneck={bottleneck} ms")
    print(f"  N={N} serial_total={serial_N} ms pipelined_total={pipelined} ms ratio={serial_N/pipelined:.2f}; per-request latency >= sum+transfers")

if __name__ == "__main__":
    for fn in (pd_disaggregation, kv_handoff, pd_transfer_optimization, multiturn_pd, epd, afd, frontend_disaggregation, multistage_serving):
        fn()
    print("SUMMARY disaggregation PASS")
