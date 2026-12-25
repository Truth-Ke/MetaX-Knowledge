#!/usr/bin/env python3
"""C500 PyTorch/contract verification probe for merged MetaX-Knowledge claims (2026-12-24).

Deterministic; run on one idle C500 GPU:
  CUDA_VISIBLE_DEVICES=4 MACA_VISIBLE_DEVICES=4 python3 - < probe_c500_ops_and_contracts.py
"""
import json
import math
import os
import subprocess
import sys

import torch
import torch.nn.functional as F

SEED = 20261224


def emit(name, obj):
    print(name + " " + json.dumps(obj, ensure_ascii=False, sort_keys=True))


def max_abs(a, b):
    return float((a.double().cpu() - b.double().cpu()).abs().max().item())


def main():
    assert torch.cuda.is_available(), "MACA/CUDA device not available"
    assert torch.cuda.device_count() == 1, f"expected one visible GPU, got {torch.cuda.device_count()}"
    p = torch.cuda.get_device_properties(0)
    version = {}
    for k in ("name", "multi_processor_count", "warp_size", "shared_memory_per_block", "total_memory"):
        if hasattr(p, k):
            version[k] = getattr(p, k)
    try:
        mxcc_out = subprocess.check_output(["mxcc", "--version"], text=True, stderr=subprocess.STDOUT)
    except Exception as exc:
        mxcc_out = f"unavailable: {type(exc).__name__}: {exc}"
    env = {
        "python": sys.version.split()[0],
        "torch": torch.__version__,
        "torch_version_maca": getattr(torch.version, "maca", None),
        "torch_version_cuda_compat": getattr(torch.version, "cuda", None),
        "device_count_visible": torch.cuda.device_count(),
        "device_name": torch.cuda.get_device_name(0),
        "device_properties": version,
        "mxcc_version_first_line": mxcc_out.splitlines()[0] if mxcc_out else "",
        "CUDA_VISIBLE_DEVICES": os.environ.get("CUDA_VISIBLE_DEVICES"),
        "MACA_VISIBLE_DEVICES": os.environ.get("MACA_VISIBLE_DEVICES"),
    }
    mcoplib = None
    try:
        import mcoplib  # noqa: F401
        import mcoplib.op as mop
        mcoplib = mop
        env["mcoplib_importable"] = True
    except Exception as exc:
        env["mcoplib_importable"] = False
        env["mcoplib_import_error"] = f"{type(exc).__name__}: {str(exc)[:160]}"
    emit("ENV", env)

    # 1) exact FP32 GELU erf vs tanh, GPU vs CPU FP64
    torch.manual_seed(SEED)
    xs_cpu = torch.tensor([-1.0, 0.0, 1.0], dtype=torch.float64)
    xr_cpu = torch.randn(4096, generator=torch.Generator().manual_seed(SEED), dtype=torch.float64)
    def exact64(x):
        return 0.5 * x * (1.0 + torch.erf(x / math.sqrt(2.0)))
    xs_gpu = xs_cpu.float().cuda()
    xr_gpu = xr_cpu.float().cuda()
    for label, xg, xd in (("special", xs_gpu, xs_cpu), ("random4096", xr_gpu, xr_cpu)):
        exact = F.gelu(xg, approximate="none").double().cpu()
        tanh = F.gelu(xg, approximate="tanh").double().cpu()
        ref = exact64(xd)
        emit("CHECK_GELU", {
            "set": label,
            "gpu_exact_vs_cpu_fp64_max_abs": float((exact - ref).abs().max().item()),
            "gpu_tanh_vs_cpu_fp64_max_abs": float((tanh - ref).abs().max().item()),
            "gpu_exact_vs_gpu_tanh_max_abs": float((exact - tanh).abs().max().item()),
            "ref_first3": [float(v) for v in ref[:3].tolist()] if label == "special" else None,
            "gpu_exact_first3": [float(v) for v in exact[:3].tolist()] if label == "special" else None,
        })

    # 2) BMM K=1 vs broadcast outer product; K=2 negative counterexample
    torch.manual_seed(SEED + 1)
    a1 = torch.randn(1024, 16, 1, dtype=torch.float64, device="cuda")
    b1 = torch.randn(1024, 1, 16, dtype=torch.float64, device="cuda")
    out1 = torch.bmm(a1, b1)
    ref1 = a1 * b1
    a2 = torch.randn(1024, 16, 2, dtype=torch.float64, device="cuda")
    b2 = torch.randn(1024, 2, 16, dtype=torch.float64, device="cuda")
    out2 = torch.bmm(a2, b2)
    naive2 = a2[..., 0:1] * b2[..., 0:1, :]
    emit("CHECK_BMM_K1", {
        "shape": "[1024,16,1] @ [1024,1,16] fp64",
        "k1_bmm_vs_broadcast_max_abs": float((out1 - ref1).abs().max().item()),
        "k1_equal": bool(torch.equal(out1, ref1)),
        "k2_bmm_vs_first_term_broadcast_max_abs": float((out2 - naive2).abs().max().item()),
        "k2_broadcast_insufficient": bool(float((out2 - naive2).abs().max().item()) > 1e-3),
    })

    # 3) Split-KV LSE merge + fully-masked -inf guard
    m = torch.tensor([0.0, math.log(2.0)], dtype=torch.float64, device="cuda")
    z = torch.tensor([1.0, 2.0], dtype=torch.float64, device="cuda")
    a = torch.tensor([2.0, 12.0], dtype=torch.float64, device="cuda")
    M = m.max()
    merged = (a * torch.exp(m - M)).sum() / (z * torch.exp(m - M)).sum()
    naive = (a / z).mean()
    scores = torch.tensor([[1.0, 2.0], [float("-inf"), float("-inf")]], dtype=torch.float32, device="cuda")
    naive_m = scores.max(dim=-1, keepdim=True).values
    naive_exp = torch.exp(scores - naive_m)
    naive_nan = int(torch.isnan(naive_exp).sum().item())
    safe_m = torch.where(torch.isinf(naive_m) & (naive_m < 0), torch.zeros_like(naive_m), naive_m)
    guarded_exp = torch.exp(scores - safe_m)
    denom = guarded_exp.sum(dim=-1, keepdim=True)
    guarded = torch.where(denom > 0, guarded_exp / denom, torch.zeros_like(guarded_exp))
    guarded_nan = int(torch.isnan(guarded).sum().item())
    emit("CHECK_SPLITKV_LSE", {
        "merged_value": float(merged.item()),
        "merged_expected": 5.2,
        "naive_local_average": float(naive.item()),
        "naive_expected": 4.0,
        "fully_masked_naive_nan_count": naive_nan,
        "fully_masked_guarded_nan_count": guarded_nan,
        "fully_masked_guarded_row_sum": float(guarded[1].sum().item()),
    })

    # 4) sparse attention invalid-index pre-filter
    sc = torch.tensor([0.0, 100.0, 0.0], dtype=torch.float64, device="cuda")
    vals = torch.tensor([2.0, 9.0, 4.0], dtype=torch.float64, device="cuda")
    idx = torch.tensor([0, 2], dtype=torch.long, device="cuda")
    fs = sc.index_select(0, idx)
    fv = vals.index_select(0, idx)
    w = torch.softmax(fs - fs.max(), dim=0)
    filtered = float((w * fv).sum().item())
    # If invalid score is kept high but only value is zeroed, output stays near 0.
    w_naive = torch.softmax(sc - sc.max(), dim=0)
    vals_zero_mid = torch.tensor([2.0, 0.0, 4.0], dtype=torch.float64, device="cuda")
    naive_zero_value = float((w_naive * vals_zero_mid).sum().item())
    emit("CHECK_SPARSE_FILTER", {
        "filtered_value": filtered,
        "filtered_expected": 3.0,
        "naive_zero_value_only": naive_zero_value,
        "invalid_index_high_score_dominates": bool(abs(naive_zero_value) < 0.1),
    })

    # 5a) GDN warmup state-reset trap
    def step(s):
        return 0.5 * s + 5.0 - s
    s0 = torch.tensor(2.0, dtype=torch.float64, device="cuda")
    ref_hist = torch.stack([s0, step(s0), step(step(s0))])
    warm = step(s0)  # warmup mutates state to 4
    cand_hist = torch.stack([warm, step(warm), step(step(warm))])
    emit("CHECK_GDN_RESET", {
        "reference_after_1_2": [float(ref_hist[1].item()), float(ref_hist[2].item())],
        "warmup_inherited_after_1_2": [float(cand_hist[1].item()), float(cand_hist[2].item())],
        "reset_required_abs_diff_step2": float((cand_hist[2] - ref_hist[2]).abs().item()),
        "match_after_reset": bool(torch.equal(torch.stack([s0, step(s0), step(step(s0))]), ref_hist)),
    })

    # 5b) KDA cu_seqlens segment isolation
    bounds = [0, 271, 1234]
    chunk = 32
    tails = []
    totals = []
    for a0, b0 in zip(bounds, bounds[1:]):
        lens = [min(chunk, b0 - i) for i in range(a0, b0, chunk)]
        tails.append(lens[-1])
        totals.append(sum(lens))
    V = torch.tensor(3.0, dtype=torch.float64, device="cuda")
    beta = torch.tensor(1.0, dtype=torch.float64, device="cuda")
    L = torch.tensor(1.0, dtype=torch.float64, device="cuda")
    Kd = torch.tensor(1.0, dtype=torch.float64, device="cuda")
    S_zero = torch.tensor(0.0, dtype=torch.float64, device="cuda")
    U_first = L * ((V - Kd * S_zero) * beta)
    S_prev = U_first
    V_zero = torch.tensor(0.0, dtype=torch.float64, device="cuda")
    U_new_zero = L * ((V_zero - Kd * S_zero) * beta)
    U_leak = L * ((V_zero - Kd * S_prev) * beta)
    emit("CHECK_KDA_SEQ", {
        "bounds": bounds,
        "chunk": chunk,
        "tails": tails,
        "tails_expected": [15, 3],
        "totals": totals,
        "first_seq_U": float(U_first.item()),
        "new_seq_zero_init_U": float(U_new_zero.item()),
        "new_seq_state_leak_U": float(U_leak.item()),
    })

    # 5c) FlashMLA effective page split count on C500 APs
    aps = int(getattr(p, "multi_processor_count", 0))
    def splits(k, page):
        return min(aps, (k + page - 1) // page)
    emit("CHECK_FLASHMLA_SPLIT", {
        "multi_processor_count": aps,
        "topk": 2048,
        "page": 64,
        "active_splits": splits(2048, 64),
        "empty_if_split_by_ap_count": max(0, aps - splits(2048, 64)),
        "boundary_splits_2047_2048_2049": [splits(k, 64) for k in (2047, 2048, 2049)],
    })

    # 5d) stride-aware cache key check
    base = torch.arange(64 * 32, dtype=torch.float32, device="cuda").reshape(64, 32)
    trans = base.t()  # shape [32,64], stride (1,32)
    contig = torch.arange(32 * 64, dtype=torch.float32, device="cuda").reshape(32, 64)
    def cache_key(t):
        return (tuple(t.shape), tuple(t.stride()), str(t.dtype))
    emit("CHECK_STRIDE_KEY", {
        "contig_shape": list(contig.shape),
        "contig_stride": list(contig.stride()),
        "trans_shape": list(trans.shape),
        "trans_stride": list(trans.stride()),
        "same_shape": bool(contig.shape == trans.shape),
        "keys_distinct": bool(cache_key(contig) != cache_key(trans)),
        "last_dim_contiguous_contig": bool(contig.stride(1) == 1),
        "last_dim_contiguous_trans": bool(trans.stride(1) == 1),
    })

    # 5e) rms_norm and silu_and_mul on GPU vs CPU FP64 reference
    torch.manual_seed(SEED + 2)
    x = torch.randn(32, 256, dtype=torch.float32, device="cuda")
    w = torch.randn(256, dtype=torch.float32, device="cuda")
    eps = 1e-6
    xd = x.double().cpu()
    wd = w.double().cpu()
    rms_ref = xd * torch.rsqrt(xd.pow(2).mean(dim=-1, keepdim=True) + eps) * wd
    if hasattr(F, "rms_norm"):
        rms_out = F.rms_norm(x, (256,), w, eps)
    else:
        rms_out = x * torch.rsqrt(x.pow(2).mean(dim=-1, keepdim=True) + eps) * w
    rms_max = max_abs(rms_out, rms_ref)
    mc_rms = {"attempted": False}
    if mcoplib is not None and hasattr(mcoplib, "rms_norm"):
        try:
            xb = x.bfloat16()
            wb = w.bfloat16()
            ob = torch.empty_like(xb)
            mcoplib.rms_norm(ob, xb, wb, eps, None, None, False)
            torch.cuda.synchronize()
            xbd = xb.cpu().double()
            wbd = wb.cpu().double()
            ref_b = xbd * torch.rsqrt(xbd.pow(2).mean(dim=-1, keepdim=True) + eps) * wbd
            mc_rms = {
                "attempted": True,
                "max_abs_vs_cpu_fp64_on_bf16_inputs": max_abs(ob, ref_b),
                "dtype": "bfloat16",
                "shape": list(ob.shape),
            }
        except Exception as exc:
            mc_rms = {"attempted": True, "error": f"{type(exc).__name__}: {str(exc)[:200]}"}
    x2 = torch.randn(64, 512, dtype=torch.float32, device="cuda")
    gate = x2[:, :256]
    up = x2[:, 256:]
    silu_gpu = F.silu(gate) * up
    gd = gate.double().cpu()
    ud = up.double().cpu()
    silu_ref = (gd * torch.sigmoid(gd)) * ud
    silu_max = max_abs(silu_gpu, silu_ref)
    emit("CHECK_RMS_SILU", {
        "torch_version": torch.__version__,
        "rms_norm_torch_fp32_vs_cpu_fp64_max_abs": rms_max,
        "rms_norm_mcoplib": mc_rms,
        "silu_and_mul_torch_fp32_vs_cpu_fp64_max_abs": silu_max,
        "silu_and_mul_mcoplib_available": bool(mcoplib is not None and hasattr(mcoplib, "silu_and_mul")),
    })

    emit("OPS_CHECKS_DONE", {"seed": SEED, "device_count_visible": torch.cuda.device_count()})


if __name__ == "__main__":
    main()
