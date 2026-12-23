#!/usr/bin/env python3
"""Deterministic arithmetic checks for communication concept cards (CPU only)."""


def close(a, b, tol=1e-9):
    assert abs(a - b) <= tol * max(1.0, abs(a), abs(b)), (a, b)


def collective_algorithms():
    N = 8
    alpha = 2e-6
    B = 200e9
    # All-reduce algorithm portfolio at small and large message sizes.
    def ring(S):
        return 2 * (N - 1) * alpha + 2 * (N - 1) / N * S / B, 2 * (N - 1), 2 * (N - 1) / N * S

    def tree(S):
        rounds = 2 * int(round(__import__("math").log2(N)))
        return rounds * alpha + 2 * S / B, rounds, 2 * S

    def oneshot(S):
        return alpha + (N - 1) * S / B, 1, (N - 1) * S

    def twoshot(S):
        total_bytes = 2 * (N - 1) / N * S
        return 2 * alpha + total_bytes / B, 2, total_bytes

    small, large = 4096, 8 * 1024 * 1024
    r_s = ring(small)
    t_s = tree(small)
    o_s = oneshot(small)
    assert r_s[1] == 14 and r_s[2] == 7168.0
    close(r_s[0] * 1e6, 28.03584)
    close(t_s[0] * 1e6, 12.04096)
    close(o_s[0] * 1e6, 2.14336)
    r_l = ring(large)
    t_l = tree(large)
    o_l = oneshot(large)
    w_l = twoshot(large)
    assert r_l[2] == 14680064.0
    close(r_l[0] * 1e6, 101.40032)
    close(w_l[0] * 1e6, 77.40032)
    close(t_l[0] * 1e6, 95.88608)
    close(o_l[0] * 1e6, 295.60128)
    # Crossover one-shot vs ring: (N-2) alpha = (N-1 - 2(N-1)/N)*S/B
    S_star = (2 * (N - 1) - 1) * alpha * B / ((N - 1) - 2 * (N - 1) / N)
    close(S_star, 990476.190476, 1e-6)
    # Hierarchical reduction: per-rank message on the slow inter-node link is
    # still S only if reduction happens intra-node first; bytes on inter-node
    # link = S for one representative per node instead of 2(N-1)/N*S per rank.
    print(f"CASE collective_algorithms small S={small} ring={r_s[0]*1e6:.5f}us tree={t_s[0]*1e6:.5f}us one-shot={o_s[0]*1e6:.5f}us")
    print(f"  large S={large} ring={r_l[0]*1e6:.3f}us two-shot={w_l[0]*1e6:.3f}us tree={t_l[0]*1e6:.3f}us one-shot={o_l[0]*1e6:.3f}us")
    print(f"  crossover_oneshot_ring={S_star/1024:.1f} KiB")


def communication_overlap():
    C, K, c = 10.0, 4.0, 0.15
    T_seq = C + K
    T_real = max(C * (1 + c), K)
    assert T_seq == 14.0 and T_real == 11.5
    # At K=C: overlap saves C minus SM contention cost C*c.
    T_real_eq = max(C * (1 + c), C)
    saving_eq = 2 * C - T_real_eq
    close(saving_eq, 8.5)
    # K=2C: communication critical; saving = 3C - 2C = C.
    K2 = 20.0
    saving_2c = (C + K2) - max(C * (1 + c), K2)
    close(saving_2c, 10.0)
    # Event handoff overhead: two stream events at 3 us each.
    handoff = 2 * 3e-6
    close((saving_eq - handoff * 1e3) * 1e-3 * 1e3, 8.494, 1e-6)
    # Eligible overlap band K/C in [0.5, 2].
    lo, hi = 0.5 * C, 2.0 * C
    assert (lo, hi) == (5.0, 20.0)
    print(f"CASE communication_overlap C={C} K={K} c_sm={c} T_seq={T_seq} T_real={T_real} saving={T_seq-T_real} ms")
    print(f"  K=C saving={saving_eq} ms; K=2C saving={saving_2c} ms; handoff={handoff*1e6:.0f} us; band=[{lo:.0f},{hi:.0f}] ms")


def communication_primitives():
    N = 8
    S = 1024 * 1024
    alpha = 2e-6
    B = 200e9
    rows = {
        "allreduce_ring": (2 * (N - 1) / N * S, 2 * (N - 1)),
        "reduce_scatter_ring": ((N - 1) / N * S, N - 1),
        "all_gather_ring": ((N - 1) / N * S, N - 1),
        "broadcast_tree": (3 * S, 3),
        "all_to_all": (S, 1),
        "send_recv": (S, 1),
    }
    assert rows["allreduce_ring"][0] == 1835008.0 and rows["allreduce_ring"][1] == 14
    assert rows["reduce_scatter_ring"][0] == 917504.0
    # Ring all-reduce bytes == reduce-scatter + all-gather bytes, rounds sum.
    assert rows["reduce_scatter_ring"][0] + rows["all_gather_ring"][0] == rows["allreduce_ring"][0]
    assert rows["reduce_scatter_ring"][1] + rows["all_gather_ring"][1] == rows["allreduce_ring"][1]
    timings = {k: r * alpha + b / B for k, (b, r) in rows.items()}
    close(timings["allreduce_ring"] * 1e6, 37.17504)
    close(timings["all_to_all"] * 1e6, 7.24288)
    print(f"CASE communication_primitives N={N} S={S} rows={rows}")
    print("  timings_us=" + ", ".join(f"{k}:{v*1e6:.4f}" for k, v in timings.items()))


def interconnect_network():
    S = 128 * 1024 * 1024
    pcie = 25e9
    nic = 50e9
    nvlink = 400e9
    t_direct = S / min(pcie, nic)          # GPUDirect RDMA, device<->NIC path
    t_staged = 2 * S / pcie                # host bounce traverses PCIe twice
    t_intra_only = S / nvlink
    close(t_direct * 1e3, 5.36870912)
    close(t_staged * 1e3, 10.73741824)
    close(t_intra_only * 1e3, 0.33554432)
    # Shared NIC: 2 GPUs share one 25 GB/s NIC -> 12.5 GB/s each when both active.
    per_gpu_shared = 25e9 / 2
    assert per_gpu_shared == 12.5e9
    # Hop latency example: 3 hops at 2 us each adds 6 us per collective round-trip path.
    hop_latency = 3 * 2e-6
    # One-shot cross-node small message: 2 us base + hop; ring 14 rounds pays hop per step.
    one_shot_penalty = hop_latency
    ring_penalty = 14 * hop_latency
    close(ring_penalty * 1e6, 84.0)
    print(f"CASE interconnect_network S=128MiB direct={t_direct*1e3:.4f} ms staged_host={t_staged*1e3:.4f} ms intra_nvlink={t_intra_only*1e3:.4f} ms")
    print(f"  shared_nic_per_gpu={per_gpu_shared/1e9:.1f} GB/s hop3={hop_latency*1e6:.0f} us ring14_penalty={ring_penalty*1e6:.1f} us oneshot_penalty={one_shot_penalty*1e6:.0f} us")


if __name__ == "__main__":
    for fn in (collective_algorithms, communication_overlap, communication_primitives, interconnect_network):
        fn()
    print("SUMMARY communication PASS")
