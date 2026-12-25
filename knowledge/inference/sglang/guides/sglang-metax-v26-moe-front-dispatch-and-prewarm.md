---
type: Guide
title: 'SGLang MetaX v26 MoE 前端分派与预热门禁：mega/aux cap、SB 桶与 k1/k3 缓存键'
description: 'SGLang MetaX v26 MoE 前端（mega/aux/silu front）的 cap 语义、env×T 路由矩阵、k3 SB 桶（16384→256、>131072→512）、k1/k3 缓存键与预热陷阱（32748/32768、odd-T bm1 冷编译）、SILU_ROLE 放置与回退链；公开 sglang/mcoplib 源码交叉核对 gate/前端锚点；status draft，C550 实测来自内部经验日志。'
tags:
- task.lookup
- task.optimization
- task.implementation
- task.validation
- topic.operators
- topic.runtime
- topic.compilation
- topic.model_serving
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
local_only: true
platforms:
- c550
vendor: metax
hardware_binding: vendor_specific
aliases:
- sglang-metax-v26-moe-front-dispatch
- moe-mega-aux-cap-65535
- moe-front-k3-sb512-bucket
- moe-front-k1-k3-cache-key
- moe-front-prewarm-32748-32768
- sglang-metax-moe-front-env-matrix
- moe-front-silu-role-gate
- moe-front-odd-t-bm1-cold-compile
sources:
- key: exp08-mega
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/08_moe_mega_large_t.md#L1-L52
  locator: 08_moe_mega_large_t.md
  role: evidence
- key: exp-summary-case08
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/SUMMARY.md#L25-L25
  locator: SUMMARY.md
  role: reference
- key: exp-summary-env
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/SUMMARY.md#L48-L48
  locator: SUMMARY.md
  role: reference
- key: exp-summary-gap9
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/SUMMARY.md#L90-L90
  locator: SUMMARY.md
  role: reference
- key: sg-topk-maca
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/moe/topk.py#L2037-L2049
  locator: python/sglang/srt/layers/moe/topk.py
  role: implementation
- key: sg-topk-gate-opt
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/moe/topk.py#L2705-L2737
  locator: python/sglang/srt/layers/moe/topk.py
  role: implementation
- key: mc-gate
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_moe_fused_gate.py#L498-L700
  locator: mcoplib/triton_sglang_moe_fused_gate.py
  role: implementation
- key: sg-moe-front
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/moe_front.py#L61-L235
  locator: python/sglang/kernels/ops/moe/moe_front.py
  role: implementation
- key: sg-shared-gate
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/shared_expert_gate.py#L10-L35
  locator: python/sglang/kernels/ops/moe/shared_expert_gate.py
  role: implementation
- key: sg-moe-runner
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/moe/moe_runner/triton_utils/fused_moe.py#L163-L180
  locator: python/sglang/srt/layers/moe/moe_runner/triton_utils/fused_moe.py
  role: implementation
- key: sg-environ-moe
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/environ.py#L1403-L1413
  locator: python/sglang/srt/environ.py
  role: reference
claims:
- id: cap-semantics-routing
  kind: experiment
  section: mega 与 aux 的 cap 语义：16384 未 clamp vs min(env,65535) 与 env×T 路由矩阵
  scope:
    platforms:
    - c550
  evidence:
  - exp08-mega
  - exp-summary-case08
  - exp-summary-env
  - exp-summary-gap9
  locator: 08_moe_mega_large_t.md
  note: '内部 C550：部署 mega 默认 cap 16384（env 未 clamp），aux cap=min(env or 65535,65535)；候选把 mega cap 改为 min(env or 65535,65535) 并修正 k3 桶。env=16384 时 mega 与 aux 都夹到 16384，T>16384 两臂都拒绝并走 generic fallback（并非“mega rejects -> aux handles”）；env=70000 时部署 mega 暴露 70000 未 clamp 风险，候选/aux clamp 到 65535。'
- id: sb-bucket-and-k3
  kind: code
  section: SB 桶选择与 k3 几何：16384→256、>131072→512 与 C550 实测中性
  scope:
    platforms:
    - c550
  evidence:
  - exp08-mega
  - exp-summary-gap9
  - sg-moe-front
  locator: 08_moe_mega_large_t.md
  note: '内部 C550：_k3_geom：numel<=2048→sb64，<=32768→128，<=131072→256，else→512；nb=ceil(numel/sb)，exact_div=numel%sb==0。K=8,N=E=256,H=2048 时 16384*8=131072→SB256（nb512,exact）；16385/20000/32748→SB512 不整除；32768→SB512 恰好整除（nb512）。C550 实测 SB256→512 延迟中性（<0.5us/layer，parity True），SB512 变体 16 regs/4096B SMEM/0 spill/0 scratch，k1 76 regs；公开 moe_front.py 为 K3 GB300 合并前端，仅作 token 桶/精确策略表模式对照。'
- id: cache-key-prewarm
  kind: code
  section: 缓存键与预热陷阱：k1/k3 键只含 sb+exact_div、32748/32768 预热与 odd-T bm1 冷编译
  scope:
    platforms:
    - c550
  evidence:
  - exp08-mega
  - exp-summary-gap9
  locator: 08_moe_mega_large_t.md
  note: '内部 C550：k1 键含 (dev,n,k,h,oi_bits,bm,gm,exact_slots,exact_gate,lstride,s_role,sstride,sd,sd_block)；k3 键仅 (dev,n,ep,sb,exact_div)（不含 T/numel/nb）。预热列表 (129,256,891,1408,4098,8192,32748,32768) 覆盖 k3 SB512 exact/inexact 与 bm=2 gate-role k1；奇数大 T 走 bm=1 不在 warm 集，首次调用在 capture 外 eager 编译（prefill eager；图捕获 fail-closed）；可选加 (32749,128)。'
- id: decode-prefill-dispatch
  kind: code
  section: Decode/PreFill 分派层级、SILU_ROLE 放置与回退链
  scope:
    platforms:
    - c550
  evidence:
  - exp08-mega
  - exp-summary-case08
  - sg-topk-maca
  - sg-shared-gate
  - sg-moe-runner
  locator: 08_moe_mega_large_t.md
  note: '内部 C550 分派：T<=2 且 T<=bs 且 next_pow2(T*K)<=16 → mega decode direct；T<=128 → decode hist；128<T<=cap → prefill k1 role-split（SILU_ROLE gate=2）+ k3 align；mega guard miss → aux front + standalone silu；mega+aux miss → router_p90 + align_p90 + small_numel + standalone silu；cold CUDA graph capture miss → ColdCaptureError/False。SILU_ROLE=gate 默认正收益，router 为负（0.939x@32768/0.812x@16384），none 0.9355x@32768。公开 sglang topk.py 与 mcoplib gate 给出 MACA 路由/gate 分派锚点。'
- id: public-moe-anchors
  kind: code
  section: 公开 SGLang 快照中的 MACA MoE 门控与前端锚点
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sg-topk-maca
  - sg-topk-gate-opt
  - mc-gate
  - sg-moe-front
  - sg-shared-gate
  - sg-moe-runner
  - sg-environ-moe
  locator: python/sglang/srt/layers/moe/topk.py
  note: '公开 sglang@1c1ca8ba：is_maca() 时 biased group topk 走 mcoplib.triton_sglang_moe_fused_gate.moe_fused_gate；满足 (256,8,4)/(320,1,1)/(384,1,1)/(448,1,1) 且 top_k∈{8,9} 且 MACA 时走 sgl_kernel.fused_moe_gate_opt；moe_fused_gate 在 FP32 scoring contract 下做 softcap/renorm/packed_out 校验并启 _router_triton_kernel（grid=cdiv(M,BLOCK_M)）；moe_front.py 是 K3 GB300 合并前端（MERGED_FRONT_MAX_TOKENS=1024、exact-match strategy table）；shared_expert_gate.py 为 FP32 sigmoid gate；moe_runner 启用 mctlassEx FusedMoeGEMM Python API。'
---

# SGLang MetaX v26 MoE 前端分派与预热门禁：mega/aux cap、SB 桶与 k1/k3 缓存键

## 适用边界与核心结论

本卡覆盖 SGLang MetaX v26 的 MoE 前端（mega 融合前端 / aux 大 T 前端 / fallback router+align）在 C550 上的 **cap 语义、env×T 路由、k3 SB 桶、缓存键与预热**。v26 私有的 `moe_front_silu_candidate.py`、`moe_aux_fusion_p90_opt.py`、`shared_gateup_router_gate_candidate.py` 不在固定公开快照中；公开快照 `sglang@1c1ca8ba` 与 `mcoplib@39511c53` 提供同类 MACA MoE gate/前端/runner 锚点。C550 实测数字来自受限经验材料（`local_only`、`verify.unverified`）。相关卡：[sglang-maca-attention-moe-and-quantization-layer-dispatch](sglang-maca-attention-moe-and-quantization-layer-dispatch.md)、[maca-moe-dispatch](maca-moe-dispatch.md)、[mcoplib-native-moe-routing-mx4-finalize-and-gate-kernels](../../../kernel/shared/optimizations/mcoplib-native-moe-routing-mx4-finalize-and-gate-kernels.md)。

- **cap 语义不对称是最大坑**：部署 mega 默认 cap **16384 且 env 未 clamp**；aux cap 是 **`min(env or 65535, 65535)`**；候选把 mega 也改为 `min(env or 65535, 65535)`。因此 `KDA_MOE_AUX_PREFILL_MAX_T=16384` 时 **mega 与 aux 都夹到 16384**，`T>16384` 两条路都拒绝并落 generic `router_p90 + align_p90` fallback，**不是**“mega rejects → aux handles”。`env=70000` 则暴露部署 mega 未 clamp 的 70000 风险，候选与 aux 都夹到 65535。
- **k3 SB 桶按 numel 分四档**：`<=2048→64`、`<=32768→128`、`<=131072→256`、`>131072→512`；`nb=ceil(numel/sb)`、`exact_div=(numel%sb)==0`。K=8、N=E=256、H=2048 时 `T=16384` 恰为 `numel=131072` → **SB256**（nb=512，exact）；`T=16385/20000/32748` 落 **SB512**（不整除）；`T=32768` 落 **SB512**（nb=512，exact）。C550 上 SB256→512 **延迟中性（<0.5µs/layer）**，保留 SB512 是为对齐 aux 契约并关闭 env hazard，不是为提速。
- **缓存键只区分 `sb + exact_div`**：k3 key = `("pf_k3", dev, n, ep, sb, exact_div)`，不含 T/numel/nb；所以 `T=16385/20000/32748`（都 SB512、inexact）共享一个 key（`(…,512,False)`），`T=32768` 才是 `(…,512,True)`；k1 key 额外含 `bm`、`gm`、`s_role` 等。预热列表必须含 `32748/32768`；**奇数大 T 用 `bm=1` 不在 warm 集**，首次调用会在 capture 外 eager 编译（prefill 是 eager；图捕获 fail-closed）。
- **收益来自 silu 融合，不是 SB512**：T=32748/32768 前端+silu 省 ~29–31µs/layer（AB1 1.1656/1.1666x 与 1.1645/1.1682x），40 层约 1.19ms（T=16385 0.553ms、T=20000 0.519ms）；T=16385 13.83/14.26µs/layer（1.0778/1.0793x）、T=20000 12.97/14.46µs/layer（1.0730/1.0809x）；`<=16384` 与部署逐位一致且 ~0.99–1.00x。SB512 单独增益不可测。
- **SILU_ROLE 只选 gate**：gate-role 复用 gate CTA 写 silu，正收益；router-role 为负（0.939x@32768、0.812x@16384），none 也慢（0.9355x@32768）；**永远不要把 silu 内联进 router**。
- 内部 C550 证据：correctness `overall_ok=True`（frozen 64/64 等）、compile 18 kernels / 0 spill / max 78 regs / 4096B shared、trace proof ok（T=32748 208.51→177.41µs、T=32768 207.87→176.64µs、T=16384 93.18→92.54µs）、AB1 T32748/32768 1.1656/1.1666x 与 1.1645/1.1682x、AB2 T32768 1.0947/1.0995x、生产行 min 0.9952/0.9944、AA band 0.986–1.012；`sorted_ids` 原序受 atomic scatter 影响不可 bitwise，按 multiset/sentinel/block 校验。

## mega 与 aux 的 cap 语义：16384 未 clamp vs min(env,65535) 与 env×T 路由矩阵

**v26 部署语义（内部 C550 经验）**：

```text
mega（moe_front_silu_candidate.py）
  _PREFILL_MAX_T = min(int(env KDA_MOE_AUX_PREFILL_MAX_T or 65535), 65535)   # 候选
  部署旧值 == 16384（env 未设时）且 env 覆盖未 clamp → env=70000 可放大到 70000
aux（moe_aux_fusion_p90_opt.py）
  cap = min(env or 65535, 65535)                                            # 始终 clamp
shared_gateup_router_gate_candidate.MAX_T = stride_front.prefill_max_t()    # 跟随前端 cap
```

| env | 候选 mega cap | 部署 mega cap | aux cap | 观察到的路由 |
|---|---:|---:|---:|---|
| 未设（生产） | 65535 | 16384 | 65535 | T≤16384 mega 融合；16384<T≤32768 候选 mega 融合 vs 基线 aux+silu；T>65535 fallback |
| `KDA_MOE_AUX_PREFILL_MAX_T=16384` | 16384 | 16384 | 16384 | T≤16384 mega；T=20000/32768 两臂拒绝 → 精确 fallback（不是 aux） |
| `=20000` | 20000 | 20000 | 20000 | T=20000 mega（部署 mega SB256 hazard vs 候选 SB512）；T=32748 fallback |
| `=32768` | 32768 | 32768 | 32768 | T=32748/32768 mega（部署 SB256 vs 候选 SB512） |
| `=65535` | 65535 | 65535 | 65535 | T=32748/32768 mega |
| `=70000` | 65535（clamp） | **70000（未 clamp，hazard）** | 65535（clamp） | clamp 关闭 >65535 mega 风险 |
| `SGLANG_ENABLE_MOE_AUX_FUSION_P90=0` | 禁用 | 禁用 | 禁用 | 两臂 fallback（T=12/16384/32768） |
| `SGLANG_ENABLE_MOE_AUX_PREFILL=0` | decode-only 128 | 128 | 128 | T=128 decode hist；T=32768 fallback |
| `KDA_MEGA_SILU_ROLE_PREFILL=none` | 65535 | 16384 | 65535 | T=32768 基线 aux+silu；候选 mega ok 但 silu_written False → 独立 silu 回退，逐位一致 |
| `KDA_MEGA_SILU_ROLE_PREFILL=router` | 65535 | 16384 | 65535 | T=32768 候选 router-role silu（负收益，逐位一致） |

- **误判案例**：旧卡写 “env=16384 T=20000 → mega rejects → aux handles”，实际 aux 也 `min(env,65535)=16384`；观测到 `route expectation failed base=fallback_router_p90_alignp90 cand=fallback_router_p90_alignp90`，被迫重跑 4 组 env。**env 值 `<T` 时两个前端都拒绝，落到 generic fallback；只有 env>16384 才暴露部署 mega 的 SB256/未 clamp hazard**。
- **env 读取时机**：这些 env 在模块 import 时读取；覆盖必须在新进程里跑（`--env-tag` 子进程）；改 env 需重启进程。
- **生产建议**：保持 `KDA_MOE_AUX_PREFILL_MAX_T` 未设 → 候选 mega cap 65535（与 aux 及 `shared_gateup` MAX_T 对齐）；回滚到 16384 会让 16384<T≤65535 全部 fallback，若想回到旧 mega-off 行为需回滚模块文件而非仅改 env。
- **Cap 边界**：T=65535 接受、T=65536 拒绝（wrapper quick reject / classify 行）；T=0 或 guard 不匹配回退；这些边界须在 `classify` 行单独验证，不能依赖大张量实跑。

## SB 桶选择与 k3 几何：16384→256、>131072→512 与 C550 实测中性

**k3 `_k3_geom(numel)` 分桶**（候选对齐 aux；部署 mega 旧版 `numel>131072` 仍给 SB256，形成 env hazard）：

```python
def _k3_geom(numel):
    if   numel <= 2048:   sb = 64
    elif numel <= 32768:  sb = 128
    elif numel <= 131072: sb = 256
    else:                 sb = 512
    nb = (numel + sb - 1) // sb
    exact = (numel % sb) == 0
    return sb, nb, exact
```

生产 K=8、N=E=256、H=2048（k3 grid = `nb + 256`；k1 bm/grid）：

| T | numel=T*K | 部署 mega k3（旧） | aux / 候选 k3 | nb | exact_div | grid_k3 | k1 bm / grid_k1 |
|---:|---:|---|---|---:|---|---:|---|
| 8192 | 65536 | SB256 | SB256 | 256 | True | 512 | 2 / 8192 |
| 16384 | 131072 | SB256 | SB256 | 512 | True | 768 | 2 / 16384 |
| 16385 | 131080 | SB256（hazard） | SB512 | 257 | False | 513 | 1 / 32770 |
| 20000 | 160000 | SB256（hazard） | SB512 | 313 | False | 569 | 2 / 20000 |
| 32748 | 261984 | SB256（hazard） | SB512 | 512 | False | 768 | 2 / 32748 |
| 32768 | 262144 | SB256（hazard） | SB512 | 512 | True | 768 | 2 / 32768 |

- **16384 边界**：`16384*8=131072` 恰好命中 `<=131072` → SB256；多 1 token（16385）即 `131080>131072` → SB512、nb=257、exact=False。16777216 等极大 T 未覆盖（T>65535 已被 cap 拒绝）。
- **C550 实测**：SB256→512 延迟中性（<0.5µs/layer，within noise；bitwise parity True）；未观察到“CTA 减半带来 1–3µs/layer 额外收益/损失”。保留 SB512 的原因是**对齐 aux 契约 + 关闭部署 mega 的 env/SB256 hazard**。k3 内核参数化 `SB/EXACT_DIV`，编译元数据：SB512 exact/inexact 变体 **16 regs、4096 B shared、0 spills、0 scratch**；k1 变体 **76 regs**；全 18 kernels 0 spill / max 78 regs / max 4096 B shared。
- **为何仍要完整测这两档**：即使均值中性，`exact_div` 改变 grid/kernel 变体与缓存 key，必须分别验证 warm 捕获与 bitwise parity；不能因为“中性”跳过 warm key。
- **公开 `moe_front.py` 的对照**：`sglang/python/sglang/kernels/ops/moe/moe_front.py:61-235` 是 K3 GB300 的 merged front（E=896/topk=16，`MERGED_FRONT_MAX_TOKENS=1024`，策略表 exact-match、未测量形状默认 `merged_fp32` ≤1024 否则 `unfused`，`DEFAULT_EPILOGUE_CONFIG={block_size:224,cast_vec:8,cast_first:False}`，`fused_front_covered` 要求 T≤1024、bf16 输入/权重、fp32 bias、latent%4==0）。它与 v26 C550 前端**不是同一个实现**，但其“token 桶 + 精确匹配策略表 + guard 覆盖”设计模式相同，可作为校验思路参考。

## 缓存键与预热陷阱：k1/k3 键只含 sb+exact_div、32748/32768 预热与 odd-T bm1 冷编译

**缓存键（内部 C550）**：

```text
decode direct: ("dec_direct", dev, n, k, np, h, oi_bits, t, bs, gm, do_done, single_m, lstride, s_role, sstride, sd, sd_block)
decode hist  : ("dec_hist",   dev, n, k, h, oi_bits, bs, gm, scatter_b, lstride, s_role, sstride, sd, sd_block)
prefill k1   : ("pf_k1", dev, n, k, h, oi_bits, bm, gm, exact_slots, exact_gate, lstride, s_role, sstride, sd, sd_block)
prefill k3   : ("pf_k3", dev, n, ep, sb, exact_div)      # 注意：不含 T / numel / nb！
```

| 陷阱 | 现象 | 根因 | 修复 / 验证 |
|---|---|---|---|
| k3 键不包含 T/numel/nb | 多个 T 共享同一 `(…,512,False)`（16385/20000/32748），或 32768 的 `(…,512,True)` 没被预热 | 键只含 `sb + exact_div`，nb 在 launch 时按 T 计算 | 预热必须覆盖两个 exact_div 变体与 bm=2 gate-role；compile 元数据确认 `pf_k3,…,512,False` 与 `True` 都在 | 
| 32748/32768 未进 warm 集 | 候选 mega 放开了 >16384，但 `_PREFILL_WARM_CASES` 旧 tuple 没有 32748/32768，重复 `prewarm_for_model` 循环在 `:1768` 跳过它们 | 副本 warm 列表漂移 | 新 tuple `(129,256,891,1408,4098,8192,32748,32768)`；`prepare_model` 的 wrapper loop warm `fused_front_silu_with_buffers` at 32748/32768；correctness `prewarm_key_coverage` 确认 8 cases + wrapper ok=True + 两 k3 key + k1 bm=2 gate-role |
| **odd-T `bm=1` 不在 warm 集** | 首次奇数大 T（如 32749）调用在 capture 外 eager 编译，产生冷编译尖峰 | 奇数 T 走 bm=1 变体，预热列表只有偶数/规整 T | prefill 为 eager，捕获仍 fail-closed；若日志显示 odd-T 冷编译在热路径，可加 warm case `(32749,128)`；验证 compile_proof 是否覆盖 |
| 冷 CUDA Graph capture | 未 warm key 时捕获抛 `ColdCaptureError`（task-local ABI）或 production wrapper 返回 `(False,None,None,None,None)` → 由 dispatcher 回退 | 捕获内禁止首次编译/分配 | 所有生产 key 由 prewarm 在 capture 外预热；decode CUDA Graph buckets（≤24 core / prewarm 1..128）key/route/kernel 与部署一致；warm capture/replay zero-alloc 且 bitwise（T=1,2,12,15,20,24,128） |
| 预热的 memory 成本 | cap 65535 时 `_align_for` 的 sorted_ids 556919 int32（2.23MB）+ expert_ids 4351 int32（17.4KB）/key；`_topk_for` `[65535,8]` fp32+int32 4.19MB；`_gate_for` 256KiB；scratch ~4KB | prewarm 一次性分配（capture 外） | fast path 分配 0 字节、replay 零分配；确认 per-arm 独立 buffer 不 alias |

- **`verify` 口径**：`prewarm_front_silu([(129,64),(256,64),(891,64),(1408,64),(4098,128),(8192,128),(32748,128),(32768,128)])` + wrapper calls 编译出 `("pf_k3",dev,256,256,512,False)`、`("pf_k3",dev,256,256,512,True)` 和 bm=2 gate-role k1 key。若只跑 task-local ABI（`fused_front_silu_candidate`）会多出 `tail_bm1` 路由（T>=16 且 prefill_enabled 且 T<=cap → prefill BM=1），生产 wrapper 则保留 T<=128 decode hist、`tail_bm1=False`；两者不要混淆。
- **env 覆盖行需独立进程**：env 在 import 时读取，`--env-tag` 行必须新起进程；`cap70000` 仅 ablation 验证 clamp（cand_cap=65535 vs base exposure 70000），没有单独 workload 行时不能算作覆盖。

## Decode/PreFill 分派层级、SILU_ROLE 放置与回退链

```text
T<=2 且 T<=bs 且 next_pow2(T*K)<=16
    → mega decode direct（_decode_fused_direct_kernel，fused silu gate role）
T<=128（生产 wrapper 且非 direct）
    → mega decode hist（_decode_fused_hist_kernel，fused silu gate role）
128 < T <= max_supported_t()
    → mega prefill：_prefill_k1_role_kernel（SILU_ROLE gate=2） + _prefill_k3_align_kernel
mega guard miss（T=0、dtype/stride/shape/overlap 等）
    → 部署 aux front + 独立 silu_mul_strided_kernel（aux hook 运行 shared down_proj）
mega+aux 都 miss（env off、T>65535、不支持的几何/dtype、nonfinite 不兼容）
    → 精确 router_p90.moe_fused_gate + align（moe_align_block_size / align_p90 / small_numel）
      + 独立 silu
冷 CUDA Graph capture（cache miss）
    → task-local ABI 抛 ColdCaptureError；production wrapper 返回 False 由 dispatcher 回退
```

- **SILU_ROLE 消融**：gate 默认正收益（复用 gate-role CTA 写 `silu_out`，下游 shared down_proj 只做 mm）；router-role 负收益（ablation 0.939x@32768、0.812x@16384；formal env row 0.9385/0.9409x）；none（mega 仅前端 + 独立 silu）也慢（formal 0.9355x@32768），因 mega k1 多参数/codegen 约 +7µs/layer + wrapper guard。**绝不 router-inline**；若未来 gate-norm 移除 gate-role CTA，应把 silu 放到独立 CTA 或追加到 k3 grid（`NB+N+ceil(T/ROWS)` 且输出不相交），不要内联 router。
- **memory/guard**：fast path 0 分配、无 copy/sync/transpose、当前 stream；`_GATE_CACHE/_ALIGN_CACHE` 在 prewarm 按 `_buffer_max_t()` 分配；每 arm 独立实例避免 alias；`sorted_ids` 的 intra-block 顺序由 atomic scatter 完成顺序决定，跨调用可能不同（非有序契约），校验用“per-expert token multiset + sentinel padding == numel + block membership”精确，`expert_ids`/`num_tokens_post_pad` bitwise；`sorted_ids_bitwise` 仅信息项。
- **下游 moe_chain 的非确定性**：真实 `FusedMoeGEMM` stage1/2 有 ~1e-6 FP32 run-to-run 波动（atomic split/scatter；baseline-vs-baseline envelope max_abs 3.05e-5、rel_l2 ≤5.4e-6），而 front 的 ids/weights/gate/align/silu 仍是 strict 0-ULP；不要把 routed stage 的 envelope 噪声当 front 回归。
- **TP2/状态**：候选全 rank-local（无 collective/allreduce/allgather）；TP2 每 rank 输出一致；`reduce_moe_output`/`UnreducedOutput` 边界（`qwen2_moe.py:1028`）与 paged KV/combine 未改动。

## 公开 SGLang 快照中的 MACA MoE 门控与前端锚点

公开 `sglang@1c1ca8ba` 与 `mcoplib@39511c53` 中与 MoE 前端/gate 相关的可验证锚点（用于交叉核对，不等同于 v26 私有前端）：

| 组件 | 公开源码锚点 | 行为 |
|---|---|---|
| MACA grouped-topk gate | `sglang/python/sglang/srt/layers/moe/topk.py:2037-2049` | `is_maca()` 时 `from mcoplib.triton_sglang_moe_fused_gate import moe_fused_gate as jit_gate`；BF16 logits 直接透传（BF16→FP32 精确），不支持形状由 gate 内回退 |
| MACA fused gate 快路径 | `sglang/python/sglang/srt/layers/moe/topk.py:2705-2737` | `is_maca()` 且 `gate_supported`（`(256,8,4)/(320,1,1)/(384,1,1)/(448,1,1)`，`top_k==8` 且无 fused shared 或 `top_k==9` 且 1 个）且 `not apply_routed_scaling_factor_on_output` → `from sgl_kernel import fused_moe_gate_opt` |
| mcoplib router gate | `mcoplib/mcoplib/triton_sglang_moe_fused_gate.py:498-700` | `moe_fused_gate(scores,bias,topk,scoring_func,...)`：FP32 scoring contract，支持 `sigmoid/softmax`、softcap、renormalize、`packed_out`（16-bit id 断言）、`bias_alt/input_ids`；`BLOCK_N=next_pow2(N)`、`BLOCK_K=next_pow2(K)`、`_router_triton_kernel[grid=cdiv(M,BLOCK_M)]`；radix-select 快路径用 `if False` 显式禁用（保留 standalone/MACA 兼容） |
| K3 GB300 合并前端 | `sglang/python/sglang/kernels/ops/moe/moe_front.py:61-235` | E=896、TOPK=16、`MERGED_FRONT_MAX_TOKENS=1024`；merged GEMM 输出 fp32（`out_dtype=torch.float32`）后单个 epilogue 做 topk + latent cast bf16；`get_front_strategy` 精确匹配策略表，未命中形状默认 `merged_fp32` ≤1024 else `unfused`；`DEFAULT_EPILOGUE_CONFIG={block_size:224,cast_vec:8,cast_first:False}`；`fused_front_covered` 校验维度/dtype/stride/T≤1024/latent%4==0 |
| FP32 shared gate | `sglang/python/sglang/kernels/ops/moe/shared_expert_gate.py:10-35` | `shared_expert_gate(hidden, weight, out)` 断言 `hidden.shape==(1,2560)`、bf16、权重 2560；`_fused_gate_sigmoid_mul_add_kernel[(hidden.shape[0],)]`，`hidden_dim=2560, BLOCK_SIZE=4096, DO_ADD=False, USE_PDL=True, GATE_ONLY=True, num_warps=16, launch_pdl=True` |
| MACA mctlassEx MoE runner | `sglang/python/sglang/srt/layers/moe/moe_runner/triton_utils/fused_moe.py:163-180` | `enable_mctlass_fused_moe_python_api = is_maca() and (ENABLE_MCTLASS_FUSED_MOE_PYTHON_API=="1")`；启用时 `from mctlassEx import FusedMoeGEMM; gemm = FusedMoeGEMM()`；随后 `@register_custom_op(mutates_args=["hidden_states"]) inplace_fused_experts` |
| MoE 相关 env 默认 | `sglang/python/sglang/srt/environ.py:1403-1413` | `SGLANG_OPT_MOE_QUANT_ONCE=False`、`SGLANG_OPT_DEEPGEMM_MEGA_MOE_NUM_MAX_TOKENS_PER_RANK=8192`、`..._RESERVED_SMS=2`、`..._FUSE_SHARED_EXPERTS=True`（公开环境命名；v26 私有 env 不在此快照） |

- **如何用这些锚点做重审**：检查 MACA 路由应先确认 `is_maca()` 分支是否走 mcoplib gate 还是 `sgl_kernel.fused_moe_gate_opt`；二者互斥条件包含 `apply_routed_scaling_factor_on_output` 与 group/topk 白名单。公开 `moe_front.py` 的 exact-match 策略表说明“GEMM 算法在 row 数变化下非单调”，这正是 v26 以“参数化 cap/SB 桶”而非精确 T 白名单维护跨硬件行为的对照。
- **v26 私有实现不在快照**：`moe_front_silu_candidate.py` 的 `_decode_fused_direct/hist`、`_prefill_k1_role`、`_prefill_k3_align` 只存在于受限经验材料；本卡不把它们描述为公开源码事实。实际核查 v26 时以 `baseline_source.md` 记录的 md5 与 trace 的 kernel 名（`_prefill_k1_role_kernel`、`_prefill_k3_align_kernel`、`silu_mul_strided_kernel`）为证据。

## 源码与实践证据

| 事实 | 公开源码锚点（固定快照） | 内部经验锚点 | 级别 |
|---|---|---|---|
| mega/aux cap 16384 vs min(env,65535) | —（v26 私有） | `08` §1/§2-1/§4.1、`SUMMARY` §3.2-2/§4 | 内部 C550 实测（待复测） |
| env×T 路由矩阵与 env=16384 误判 | —（v26 私有） | `08` §2-1、`SUMMARY` §2.3/§4 | 内部 C550 实测（待复测） |
| SB 桶与 k3 几何表 | —（v26 私有） | `08` §1/§2-2/§4.1 | 内部 C550 实测（待复测） |
| k1/k3 缓存键与 warm 陷阱 | —（v26 私有） | `08` §2-2/§2-3/§4.1、`SUMMARY` §3.1-9 | 内部 C550 实测（待复测） |
| SILU_ROLE 放置与消融 | —（v26 私有） | `08` §1/§2-6/§4.1 | 内部 C550 实测（待复测） |
| MACA grouped-topk 路由 | `sglang/python/sglang/srt/layers/moe/topk.py:2037-2049`、`:2705-2737` | — | 公开源码 |
| mcoplib router gate 契约 | `mcoplib/mcoplib/triton_sglang_moe_fused_gate.py:498-700` | — | 公开源码 |
| merged front 桶/策略表模式 | `sglang/python/sglang/kernels/ops/moe/moe_front.py:61-235` | `08` §1（v26 私有参数化桶） | 公开源码（不同实现） |
| shared gate 与 mctlassEx runner | `sglang/python/sglang/kernels/ops/moe/shared_expert_gate.py:10-35`、`sglang/python/sglang/srt/layers/moe/moe_runner/triton_utils/fused_moe.py:163-180` | — | 公开源码 |
| MoE 公开 env 默认 | `sglang/python/sglang/srt/environ.py:1403-1413` | — | 公开源码 |

## 陷阱与 Trick 五问

| 问题 | 现象 | 根因 | 修复 / Trick | 验证 |
|---|---|---|---|---|
| `env=16384, T=20000` 该走 aux 吗？ | route expectation failed：base/cand 都是 `fallback_router_p90_alignp90` | aux 也 `min(env,65535)`，两臂都夹到 16384 并拒绝 | 路由表按 `min(env or 65535,65535)` 生成；`env<T` 记 fallback；想走 aux 需 env≥T 或回滚模块 | env×T 矩阵；8 组子进程覆盖 |
| SB512 能提速吗？ | 以为 CTA 减半可省 1–3µs/layer | C550 上 SB256→512 中性（<0.5µs/layer） | 保留 SB512 仅为对齐 aux 与关闭 env hazard；收益归因给 silu 融合（~29–31µs/layer） | trace 208.51→177.41（T32748）；ablation SB 中性 |
| 为什么 T=32768 与 T=32748 的 k3 不同 key？ | 共享 key 混淆或漏 warm | k3 key 仅 `sb+exact_div`：32768 整除 True，32748 不整除 False | warm 两个变体 `(…,512,False/True)`；odd-T 另需 bm=1 warm（可选 32749） | `prewarm_key_coverage`；compile_metadata |
| 为什么 odd-T 首次调用很慢？ | 32749 等首次运行出现编译尖峰 | 奇数大 T 走 `bm=1`，不在 `_PREFILL_WARM_CASES` | prefill eager 下可在正式计时前先 warm；graph 捕获 fail-closed；需要时加 `(32749,128)` | compile_proof / run_log |
| 为什么 `sorted_ids` 两次不全等？ | 以为 front 回归 | MCTlassEx atomic scatter 顺序不定；`sorted_ids` intra-block 非有序契约 | 按 multiset/sentinel/block 校验，`expert_ids`/`numpad` bitwise；front 输出 strict 0-ULP | correctness `sorted_ids_atomic_nondeterminism` |

## 未决问题与验证边界

- v26 私有前端（mega/aux/silu/shared_gateup）不在公开快照中；C550 的 cap/SB/预热/性能数字来自内部受限经验材料（`c550-operator-experience-20261224`），**未由本知识仓在物理 C550 上独立复跑**；复测需覆盖 env×T 矩阵、warm key、trace kernel 名与 bitwise parity。
- 公开 `moe_front.py` 是 K3 GB300 的 merged front（E=896/topk=16），与 v26 C550 不是同一实现；只作 token 桶/策略表设计模式对照，不能把其数值当 C550 证据。
- `sorted_ids` 原序不可 bitwise；MCTlassEx routed stage 有 ~1e-6 run-to-run 波动，只有 front 的 ids/weights/gate/align/silu 是 strict 0-ULP；集成验收需保留 baseline-vs-baseline envelope。
- `cap70000` 仅 ablation 验 clamp、无单独 workload 行；env 覆盖必须新进程（import 时读取）；T=65535/65536 只做 classify/quick reject，不代表真实长序列 kernel 已测。
- `<=16384` 行与部署逐位一致且在 noise 内（AB1 min event/wall 0.9952/0.9944、AB2 0.9917/0.9914）；AB2 T=32768 掉到 1.0947/1.0995（candidate 采样双峰），kill 门槛仍过但 1.10x stretch 未在 AB2 达成。
- v26 私有前端无公开源码可审计逐行 guard；接入生产前应以固定 md5 的 baseline 与 target 文件做 diff + compile metadata + trace 三重核对，并保留 `SILU_ROLE`/`tail_bm1`/`SSTRIDE` 等参数化开关以便未来 gate-norm 改动迁移。
