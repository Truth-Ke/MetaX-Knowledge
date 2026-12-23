#!/usr/bin/env python3
"""Deterministic arithmetic checks for attention concept cards (CPU only)."""
import math


def close(a, b, tol=1e-9):
    assert abs(a - b) <= tol * max(1.0, abs(a), abs(b)), (a, b)


def attention_algorithms():
    # Online softmax: exact softmax vs two-tile streaming merge.
    scores = [1.0, 2.0, 3.0, 4.0]
    values = [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0], [2.0, -1.0]]

    def softmax(xs):
        m = max(xs)
        ex = [math.exp(x - m) for x in xs]
        s = sum(ex)
        return [e / s for e in ex]

    def weighted(ws):
        out = [0.0, 0.0]
        for w, v in zip(ws, values):
            for j in range(2):
                out[j] += w * v[j]
        return out

    full = weighted(softmax(scores))

    def tile(ss, vs):
        m = max(ss)
        ex = [math.exp(x - m) for x in ss]
        l = sum(ex)
        o = [0.0, 0.0]
        for e, v in zip(ex, vs):
            for j in range(2):
                o[j] += e * v[j]
        return m, l, o

    m1, l1, o1 = tile(scores[:2], values[:2])
    m2, l2, o2 = tile(scores[2:], values[2:])
    m = max(m1, m2)
    w1 = math.exp(m1 - m)
    w2 = math.exp(m2 - m)
    l = w1 * l1 + w2 * l2
    merged = [(o1[j] * w1 + o2[j] * w2) / l for j in range(2)]
    for a, b in zip(full, merged):
        close(a, b, 1e-12)
    # Split-KV cost: GQA n_kv=8, d=128, L=32, bf16, ctx=32768, n_h=32, S=8.
    n_kv, d, L, b, ctx, n_h, S = 8, 128, 32, 2, 32768, 32, 8
    kv_per_token_per_layer = 2 * n_kv * d * b
    kv_total = kv_per_token_per_layer * L * ctx
    assert kv_per_token_per_layer == 4096
    assert kv_total == 4 * 1024**3
    per_split = kv_total // S
    partial_per_layer = S * n_h * d * b
    assert partial_per_layer == 65536
    ratio = partial_per_layer / (kv_total // L)
    close(ratio, 65536 / (4 * 1024**3 // 32))
    t_read = kv_total / 2e12
    close(t_read * 1e3, 2.147483648)
    print(f"CASE attention_algorithms online_softmax_exact={full} merged={merged}")
    print(f"  kv_per_token_per_layer={kv_per_token_per_layer} kv_total={kv_total/1024**3:.0f} GiB split={S} per_split={per_split/1024**2:.0f} MiB partial/layer={partial_per_layer} B ratio={ratio:.6%} t_read@2TB/s={t_read*1e3:.3f} ms")


def attention_architectures():
    d, b, n_h = 128, 2, 32
    mha = 2 * n_h * d * b
    gqa = 2 * 8 * d * b
    mqa = 2 * 1 * d * b
    mla = (512 + 64) * b
    assert mha == 16384 and gqa == 4096 and mqa == 512 and mla == 1152
    close(mha / gqa, 4.0)
    close(mha / mqa, 32.0)
    close(mha / mla, 14.2222222222, 1e-8)
    close(gqa / mla, 3.5555555556, 1e-8)
    # Attention FLOP/byte ratio per decoded token for MHA/GQA/MQA:
    # FLOPs ~ 2*n_h*d per KV vector, bytes ~ 2*n_kv*d*b.
    ratios = {name: 4 * n_h * d / (2 * nkv * d * b) for name, nkv in (("MHA", 32), ("GQA", 8), ("MQA", 1))}
    assert ratios == {"MHA": 1.0, "GQA": 4.0, "MQA": 32.0}
    # SWA read fraction W/S at S=32768, W=4096.
    close(4096 / 32768, 0.125)
    print(f"CASE attention_architectures bytes/token/layer MHA={mha} GQA={gqa} MQA={mqa} MLA={mla}")
    print(f"  ratios MHA/GQA={mha/gqa:.2f} MHA/MQA={mha/mqa:.1f} MHA/MLA={mha/mla:.2f} GQA/MLA={gqa/mla:.2f}; FLOP/B={ratios}; SWA_fraction=0.125")


def attention_backend_dispatch():
    # Constraint filtering example: head-dim gating for FlashInfer FA2.
    def fa2_ok(qk, vo):
        return qk % 64 == 0 and vo % 64 == 0 and (vo <= 256 or vo % 256 == 0)

    assert fa2_ok(192, 192) and fa2_ok(256, 256)
    assert not fa2_ok(80, 80) and not fa2_ok(320, 320) and not fa2_ok(192, 320)
    # Toy candidate list after validation filters.
    candidates = {
        "fa3": {"phase": "prefill", "page_size": 1, "valid": True},
        "trtllm_mha": {"phase": "decode", "page_size": 1, "valid": True},
        "flashinfer": {"phase": "both", "page_size": 1, "valid": True},
        "triton": {"phase": "both", "page_size": 16, "valid": True},
    }
    valid = [n for n, c in candidates.items() if c["valid"]]
    assert len(valid) == 4
    # Head-dim variants passing/failing FA2.
    cases = [(192, 192, True), (80, 80, False), (192, 320, False)]
    for qk, vo, expected in cases:
        assert fa2_ok(qk, vo) is expected
    print(f"CASE attention_backend_dispatch valid_candidates={valid} fa2_gate_cases={cases}")


def attention_data_layout():
    # Byte offsets for NHD [L,B,N,H,C] vs HND [L,B,H,N,C].
    L, B, N, H, C = 32, 64, 16, 8, 512
    l, blk, h, t = 5, 3, 2, 37
    b_in_blk, off = divmod(t, N)
    assert off == 5
    b_index = blk * 1 + b_in_blk  # blocks numbered globally within layer for illustration
    nhd = (((l * B + b_index) * N + off) * H + h) * C
    hnd = (((l * B + b_index) * H + h) * N + off) * C
    assert nhd == (((5 * 64 + 5) * 16 + 5) * 8 + 2) * 512
    assert hnd == (((5 * 64 + 5) * 8 + 2) * 16 + 5) * 512
    # HND alignment requirement: (size + page_size) % page_size == 0.
    assert (1000 + 16) % 16 == 8  # e.g. size=1000 invalid
    assert (1008 + 16) % 16 == 0
    # vectorized_5d X = 16 / dtype_bytes; bf16 X=8; page_size must be divisible by X.
    X = 16 // 2
    assert X == 8 and 16 % X == 0 and 1 % X != 0
    print(f"CASE attention_data_layout NHD_offset={nhd} HND_offset={hnd} diff={hnd-nhd} HND_align_ok_size=1008 vector_X={X}")


def attention_kernels():
    # Prefill tile waste on 1-row decode: Bq=128 -> 127 wasted rows.
    Bq = 128
    waste = (Bq - 1) / Bq
    close(waste, 0.9921875)
    # Decode split-KV partial memory vs KV read for ctx=32768, GQA-8, L=32.
    n_h, n_kv, d, b, L, ctx, S = 32, 8, 128, 2, 32, 32768, 8
    kv_read = 2 * n_kv * d * b * L * ctx
    partial = S * n_h * d * b * L
    assert kv_read == 4 * 1024**3
    assert partial == 2 * 1024**2
    # Per split context length:
    assert ctx // S == 4096
    # FlashMLA/DSA page-size 64 constraints:
    allowed = {64}
    assert 16 not in allowed and 64 in allowed
    print(f"CASE attention_kernels Bq_waste={waste:.4%} kv_read={kv_read/1024**3:.0f} GiB partial={partial/1024**2:.0f} MiB per_split_ctx={ctx//S} page64_only={allowed}")


if __name__ == "__main__":
    for fn in (attention_algorithms, attention_architectures, attention_backend_dispatch,
               attention_data_layout, attention_kernels):
        fn()
    print("SUMMARY attention PASS")
