---
type: Guide
title: 'C550 mcTriton 启动 Binder、直接 _c_launch ABI 与布局/寄存器门禁'
description: "C550-PL 上 mcTriton 小 kernel 从“设备时间快但 wall 不变”到可稳定提速的工程边界：eager JIT binder 21–33 µs/call vs 缓存 CompiledKernel.run（32.5→23 µs、0.816x→1.183x）、cache key/current stream/hooks/graph 安全、零 constexpr 固定内核与 do_not_specialize runtime scalar、driver.py:111 直接 _c_launch 的 constexpr None 占位规则（31 arguments vs 30 given）、#ttg.maca_mma warpsPerCTA [1,4]/[4,1] 统一与 spills/shared 门禁（BM128/nw8 318 spills 0.0486x、cpasync 80 spills 0.263x、unprefetch 147 spills 0.153x、qdirect 59392 B 编译拒、32768 B→2 CTA/AP）、动态 tl.range(loop_unroll_factor=1) 避 36/46 spills、metadata.hash/asm['mcfatbin'] 检查，以及 pipeline=\"basic-prefetch\"+scenario=\"mla\" 非法组合。"
tags:
- task.optimization
- task.debugging
- task.validation
- topic.compilation
- topic.performance
- topic.operators
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
local_only: true
verification:
  level: unverified
  method: none
  scope_checked: true
  summary: "启动开销、缓存收益、spills/shared 门禁、_c_launch 参数数量与编译器断言来自内部 C550 算子调优经验档案，并由公开 mcoplib/sglang 源码的 do_not_specialize/arch/grid 约定交叉核对；C550 数值未由本仓在物理硬件上重跑。"
sources:
- key: exp-moe-sum
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/01_vllm_moe_sum_shared_epilogue.md#L7-L43
  locator: 01_vllm_moe_sum_shared_epilogue.md
  role: evidence
- key: exp-shared-gate
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/02_vllm_shared_expert_gate_fusion.md#L21-L43
  locator: 02_vllm_shared_expert_gate_fusion.md
  role: evidence
- key: exp-splitkv-weka
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/06_verify_splitkv_weka.md#L9-L59
  locator: 06_verify_splitkv_weka.md
  role: evidence
- key: exp-weka-long
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/07_extend_attn_weka_long.md#L9-L54
  locator: 07_extend_attn_weka_long.md
  role: evidence
- key: exp-decode-meta
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/09_decode_metadata_fastpath.md#L9-L52
  locator: 09_decode_metadata_fastpath.md
  role: evidence
- key: exp-gdn-grid
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/10_gdn_prefill_compact_grid.md#L9-L55
  locator: 10_gdn_prefill_compact_grid.md
  role: evidence
- key: mt-triton-arch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_causal_conv1d_fwd.py#L11-L22
  locator: mcoplib/triton_causal_conv1d_fwd.py
  role: implementation
- key: mt-triton-dns
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_kda.py#L101-L104
  locator: mcoplib/triton_kda.py
  role: implementation
- key: sgl-kv-stride
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/kvcache/kv_indices.py#L22-L45
  locator: python/sglang/kernels/ops/kvcache/kv_indices.py
  role: implementation
- key: sgl-extend-grid
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/extend_attention.py#L480-L500
  locator: python/sglang/kernels/ops/attention/extend_attention.py
  role: implementation
- key: sgl-verify-stage1
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/verify_splitkv.py#L120-L175
  locator: python/sglang/kernels/ops/attention/verify_splitkv.py
  role: implementation
aliases:
- mctriton-c550-launch-binder-abi
- mctriton-compiled-kernel-run-cache
- mctriton-c-launch-constexpr-placeholder
- mctriton-maca-mma-warps-per-cta
- mctriton-c550-spills-occupancy-gates
- mctriton-basic-prefetch-mla-assert
- mctriton-zero-constexpr-fixed-kernel
- mctriton-loop-unroll-factor-spills
platforms:
- c550
vendor: metax
hardware_binding: vendor_specific
constraints:
- launch binder 与缓存收益只在 C550-PL（MACA 3.10 / triton 3.6.0+metax）测量；换 Triton backend 版本、warp size 或设备后必须重测 binder 成本与参数绑定 ABI。
- 任何直接 `_c_launch` 调用必须与编译元数据中的 runtime/constexpr 参数个数逐个对齐；参数数量不匹配时禁止通过 try/except 吞错后继续计时。
- spills/shared/scratch 门禁是编译期硬门槛：超出 regs<=256、spills==0、shared<=65536、scratch==0 的变体不得进入生产热路径，即使单行设备时间看起来更快。
- 编译器 hint（pipeline/scenario 等）组合以目标 Triton 版本的真实行为为准；不要在未编译成功前把 hint 写入默认配置。
claims:
- id: launch-binder-cost-and-cache
  kind: experiment
  section: "启动 Binder 成本与 `CompiledKernel.run` 缓存"
  scope:
    platforms:
    - c550
  evidence:
  - exp-moe-sum
  - exp-shared-gate
  - exp-decode-meta
  locator: 01_vllm_moe_sum_shared_epilogue.md#L7-L31; 02_vllm_shared_expert_gate_fusion.md#L29-L31; 09_decode_metadata_fastpath.md#L14-L14
  note: "C550 eager JIT binder 约 21–33 µs/call；moe_sum+shared 在 M=52 标准 JIT screen 仅 wall 0.816x/event 0.793x（JIT dispatch ~32.5 µs vs baseline ~26.7 µs），缓存 CompiledKernel.run 后 1.1827x/1.1589x（32.5→23 µs）。键含 device/H/K/block_h/strides；首次走标准 JIT 并缓存 CompiledKernel，后续直接调其 launcher 并传当前 raw stream 与激活 hooks；缺 launcher 属性不缓存、重试 JIT；热路径无 sync/D2H/H2D/alloc/stream 切换，M=52 与 M=7616 graph capture/replay 数值一致。"
- id: zero-constexpr-and-runtime-scalar
  kind: code
  section: "零 constexpr 固定内核与 runtime scalar"
  scope:
    platforms:
    - c550
  evidence:
  - exp-decode-meta
  - exp-gdn-grid
  - mt-triton-arch
  - mt-triton-dns
  - sgl-kv-stride
  locator: 09_decode_metadata_fastpath.md#L9-L9,14-14,32-34; 10_gdn_prefill_compact_grid.md#L22-L37; mcoplib/mcoplib/triton_kda.py:101-104; sglang/kernels/ops/kvcache/kv_indices.py:30-45
  note: "零 constexpr 固定特化（MAX_NUM_SEQ=32/64/128/256、int32/int64、num_warps=1/4）避免按 shape 重 JIT；runtime scalar 用 do_not_specialize（公开 triton_kda.py 对 T；kv_indices.py 明确 runtime stride 而非 constexpr；GDN compact 对 num_seqs）。split_policy runtime while 消融 static40 43.72→int64 7.90→int32 6.00→MAX32/1-warp 4.02 µs。JITFunction 需 .fn；cold CUDA Graph capture 前清 host cache 并控制 binary cache 预热，未预热 capture 必须在编译/launch 前 RuntimeException fail-closed。"
- id: direct-c-launch-constexpr-placeholders
  kind: code
  section: "直接 `_c_launch` 的 constexpr 占位 ABI"
  scope:
    platforms:
    - c550
  evidence:
  - exp-weka-long
  - exp-decode-meta
  - sgl-verify-stage1
  locator: 07_extend_attn_weka_long.md#L17-L17,34-37; 09_decode_metadata_fastpath.md#L32-L32; sglang/kernels/ops/attention/verify_splitkv.py:135-165
  note: "直接 C launcher 走 triton/backends/metax/driver.py:111 make_launcher，每个 constexpr 需一个位置占位（尾随 None），总数=runtime+constexpr。grouped 有 9 constexpr（baseline 8），漏第 9 个在 _try_fast_v2 的 _c_launch 报 TypeError: function takes exactly 31 arguments (30 given)，补齐 9 个尾随 None 通过。C550 verify v6 缓存元组 (ck.run.launch, ck.function, ck.packed_metadata)；stage1 9 runtime+8 constexpr、stage2 9 runtime+9 constexpr，用 kernel_metadata 对照签名；scratch 非零退回 JIT-only。"
- id: maca-mma-layout-and-spills-gates
  kind: experiment
  section: "`#ttg.maca_mma` 布局、spills 与 shared 门禁"
  scope:
    platforms:
    - c550
  evidence:
  - exp-weka-long
  - exp-splitkv-weka
  - exp-gdn-grid
  locator: 07_extend_attn_weka_long.md#L21-L21,35-37; 06_verify_splitkv_weka.md#L9-L9,31-31; 10_gdn_prefill_compact_grid.md#L30-L30
  note: "TTGIR 中 #ttg.maca_mma 常见 warpsPerCTA=[1,4] 与 [4,1]；baseline/candidate _fwd_kernel_v2(_group) 均 4 warps、32768 B shared、0 spill（240/246 regs，TTGIR/LLIR/mcfatbin 存在）；BM128/nw8 被统一为 #mma [8,1] 且 spills=318/0.0486x；cpasync 80 spills/0.263x；unprefetch 147 spills/0.153x；qdirect 59392 B 拒编（1 CTA/AP；指令 2783 vs 2715）。static_range G2/G4 展开 spills=36/46（0.9562/0.8164x），动态 tl.range(loop_unroll_factor=1) G64 0 spill；快路径以 metadata.hash/asm['mcfatbin'] 与 regs<=256/spills=0/shared<=65536/scratch=0/launch finite 门禁记录。"
- id: illegal-hint-combination
  kind: config
  section: "编译器 hint 组合与非法矩阵"
  scope:
    platforms:
    - c550
  evidence:
  - exp-splitkv-weka
  - exp-weka-long
  locator: 06_verify_splitkv_weka.md#L41-L41; 07_extend_attn_weka_long.md#L35-L35
  note: "pipeline=\"basic-prefetch\" 与精确 scenario=\"mla\" 同用触发 AssertionError: Please set pipeline for mla!；scenario=\"mla fullstage\" 或 \"mla unprefetch\" 作为不同 token 可编译/运行（0.5915x/0.1532x），pipeline=\"basic\"/num_stages=1 + scenario=\"mla\" 为可用基线。其他负面：cpasync 0.263x（80 spills）、mixed 0.8772x、flashattn-fwd 0.6904x、storeCoalesce/.ca/reduceSmemUsage 无收益、st4/st2/st1 0.993/0.953/0.878x；需按目标 Triton 版本重编译确认。"
---

# C550 mcTriton 启动 Binder、直接 `_c_launch` ABI 与布局/寄存器门禁

C550-PL 上 mcTriton 的常见陷阱不是 kernel 算得不够快，而是**host 侧每次调用的 Python/JIT binder 成本**与**编译后的 layout/spill/shared 门禁**。前者可以从小 kernel 的“设备时间快 10x、wall 只快 1.1x”一路误导到错误的优化结论；后者会让一个看似合理的 tile/hint 改动在编译为 fatbin 后变成 318 spills 或 59 KB shared，把性能从 1.4x 拉到 0.05x。本卡把这两类问题收敛成可执行的检查表：

1. 何时应该缓存 `CompiledKernel.run`、何时应该做零 constexpr 固定内核与 `do_not_specialize` runtime scalar；
2. 直接调用 `_c_launch` 时 constexpr 占位参数的数量公式与真实报错；
3. `#ttg.maca_mma` 的 `warpsPerCTA`、spills、shared、scratch 与 `mcfatbin` 门禁；
4. 编译器 `pipeline`/`scenario` 的非法组合与负面消融结果。

相关背景见 [mcTriton 指南](mctriton.md)、[dispatch cost model](../optimizations/dispatch-cost-model.md)、[MACA builtins](maca-builtins.md)，以及 [C550 8-DPC 调度与 ragged grid](../../../metax/hardware/guides/c550-dpc-scheduling-empty-cta-and-ragged-grid.md)。

## 启动 Binder 成本与 `CompiledKernel.run` 缓存

### 为什么小 kernel 的 wall 与设备时间脱节

C550 上 Triton Python 侧 `@triton.jit` 调用的每次 eager 入队开销约 **21–33 µs/call**（内部 C550 实测；不同 kernel/参数数量与 hooks 状态有波动）。当设备时间降到 3–10 µs 时，wall 几乎全部由 binder 决定：

| 观测行 / 场景 | 设备 / event 时间 | eager JIT wall | 缓存后 wall 或比值 | 说明 |
|---|---|---|---|---|
| `moe_sum + shared add` M=52 | — | 0.816x（event 0.793x） | **1.1827x**（event 1.1589x） | 候选 JIT dispatch ~32.5 µs vs baseline ~26.7 µs；缓存 `CompiledKernel.run` 后 32.5→23 µs，screen 从临破 0.98 floor 变为稳定增益 |
| 典型 Triton split 入队（`probe4.py`） | kernel 4.17 µs | baseline split 入队 25.3 µs | 零 constexpr 20.97 µs | 设备 4.17 µs 而 wall ~27.9 µs；“52.2→10–15 µs”是设备口径 |
| metadata split policy（bs15 / long B1） | 44.49→4.17 µs / 7.50 µs | wall geomean 1.5994x | 链 wall 仅 1.11–1.13x | 链里共享的 `torch.cumsum` + binder 支配 wall；必须分开报设备与 wall |
| `shared_expert_gate` M=52 / M=2440 / M=7616 | CUDA graph 10.89→3.86 / 31.16→24.20 / 76.91→68.04 µs | eager wall 1.4008x（event 1.3480x） | graph 2.82x / 1.29x / 1.13x | Python/ATen ABI 使 eager wall 把真实 2.8x 写成 1.4x |
| 小 T host floor（GDN preproc 1024） | graph-replay 纯 kernel 1.000x（65.5→65.6 µs） | tiny base 50.39 µs / cand 51.35 µs | 静态 launch 缓存后 AB1 pure_p1024 wall 1.1096x | ~50 µs host/Python wrapper 主导；必须附 graph-replay 与 host 对照 |

**结论**：写收益前先测 eager JIT wall/event/设备时间/缓存或 CUDA graph 后 wall 四项；设备时间降但 cache 频繁 miss 时先做 binder 缓存。

### 缓存 `CompiledKernel.run` 的契约

内部 C550 的 vLLM 侧融合 kernel 采用如下缓存模式（`moe_sum + shared epilogue` 的 dispatch 设计）：

```python
_LAUNCH_CACHE = {}  # key: (device_index, H, K, block_h, stride_0, stride_1, ...)

def launch_moe_sum_shared(routed, shared, out, K, H, block_h):
    key = (routed.device.index, H, K, block_h,
           routed.stride(0), routed.stride(1), shared.stride(0), out.stride(0))
    ent = _LAUNCH_CACHE.get(key)
    stream = torch.cuda.current_stream(routed.device).cuda_stream
    hooks = triton.knobs.runtime.launch_hooks if ... else None   # 激活中的 hooks
    if ent is not None:
        ent.run(grid, stream, *args, launch_hooks=hooks)         # 已缓存的 CompiledKernel.run
        return
    ck = _moe_sum_shared_kernel[grid] (*args)                     # 标准 mcTriton JIT
    if hasattr(ck, "run"):
        _LAUNCH_CACHE[key] = ck
    if hooks is not None:
        ...  # 首次 JIT 已走常规路径；后续 hooks 由缓存 launcher 传递
```

| 要素 | 要求 | 失败模式 |
|---|---|---|
| 缓存键 | 覆盖 `device`、全部编译常量（`H`/`K`/`block_h`/`block`/dtype）与 strides；分支字段（`group`/`grid_mode`/`sm_const`）入键 | 只按 shape 缓存会命中旧 launcher，输出错位 |
| 缓存值 | 保存 `CompiledKernel` 或其 `run.launch`；若缺 launcher 属性则不缓存并重试 JIT | 把 `None` 或半初始化对象放入缓存，首次调用后永久失败 |
| stream | 传当前 PyTorch stream 的 raw handle（`torch.cuda.current_stream(dev).cuda_stream`），不固定流 | 在 side-stream 或 graph capture 下写入错误流，产生竞争或 replay 失败 |
| hooks / profiler | 激活的 Triton launch hooks 必须传给缓存 launcher；若 hooks 改变执行语义（如 `_hooks_active`）则退回 JIT | profiler 看不到 kernel 或 hooks 注入的 metadata 丢失 |
| 首次调用 | 冷调用需确定性：有预运行/hooks 时先按原路径编译；覆盖实现保证首调用输出与后续一致 | 首调用与后续不一致，golden 掩盖问题 |
| graph 安全 | 热路径无 alloc/sync/D2H/H2D/stream 切换；首次编译与 workspace 分配必须在 capture 外完成 | capture 期触发分配或编译 → 报错或静默错图 |
| 缺失/异常 | 加载/缓存失败保持 `entry=None`，精确 fallback 到 baseline kernel | 用缓存空 launcher 跳过实际计算 |

## 零 constexpr 固定内核与 runtime scalar

### 两类参数要分开处理

Triton 的 JIT 编译键包含 `tl.constexpr` 参数与张量指针/形状信息。小 kernel 若把 `num_seqs`、`T`、`stride`、`ENTRY_PAGE_SIZE` 等运行时值写成 `constexpr`，会按取值不断产生新二进制，使 host 侧反复走缓存查找/特化分支甚至重编译。正确策略分两类：

| 参数性质 | 处理方式 | C550 实例 | 注意点 |
|---|---|---|---|
| 固定桶（桶边界少且语义稳定） | 生成**零 constexpr** 的专用函数或固定 `tl.constexpr` 桶 | `split_policy`：`MAX_NUM_SEQ=32/64/128/256`、int32/int64 两个版本、`num_warps=1`（32 桶）/`4`（其余）；`kv_indices`：`_create_flashinfer_kv_indices_{1d,2d}_fixed` | 桶边界必须来自宿主参数范围，不是数据集 shape 表；每个桶都要编译 metadata 门禁 |
| 运行时标量（取值连续/多） | `@triton.jit(do_not_specialize=["T", ...])` 或直接作 runtime 参数（非 constexpr） | 公开 `mcoplib/mcoplib/triton_kda.py` 对 `T` 用 `do_not_specialize`；GDN compact QSL scan 对 `num_seqs` 用 `do_not_specialize`；`kv_indices.py` 明确 `req_to_token_ptr_stride` 用 runtime 而非 constexpr，避免每个 decode 步按表宽重编 | `do_not_specialize` 只是阻止按值特化，仍需保证同一个二进制能正确处理全部运行时取值（含 0/负数/大值边界） |
| 分支路径（经/常驻 plan） | host 侧元数据判断后选固定入口；launcher 与 plan handle 缓存 | `select_plan` 纯静态元数据（bs/total_prefix/tokens/h_q/head_dim/l_ext）；`verify_splitkv` stage1/stage2 直接 launcher 缓存 | 缓存键必须包含所有影响分支的元数据；不要用 `.item()` 读设备值 |

### runtime `while` 消融：不要静态展开 40 次

C550 的 `split_policy` 需要做 int64 最小 chunk 二分；旧实现固定 `tl.static_range(0, 40)`（40 次迭代全部展开/保留），候选改为运行时 `while lo < hi` 后收敛到 `ceil(log2(hi))` 次（多出的静态迭代原本是 no-op）。内部消融（fresh profiler device 时间）：

| 变体 | 设备时间 | 相对改进 | 说明 |
|---|---:|---:|---|
| `static40`（固定 40 次静态展开） | 43.72 µs | 1.0x | 指令体积与静态迭代空转主导 |
| runtime `while` + int64 | 7.90 µs | 5.5x | 消除静态展开，仍用 int64 算术 |
| runtime `while` + 溢出安全 int32 | 6.00 µs | 7.3x | 用恒等式 `ceil(seq/(16*mid)) == ceil(ceil(seq/16)/mid)` 与 `q16 = ((max(seq,1)-1)>>4)+1`，附加 host 侧 int32 范围守卫 |
| MAX_NUM_SEQ=32 + `num_warps=1` + int32 | 4.02 µs | 10.9x | 固定桶避免按 N 特化；仍保留 `do_not_specialize` 的运行时标量 |

配套细节：`do_not_specialize` 的 runtime scalar 若还要带溢出保护，应在 host 侧算好 `hi`/`q16` 的合法范围或把溢出边界纳入不变式，不要在 kernel 内用 int32 计算可能超过 `2^31-1` 的 `seqlen` 乘积。公开 `kv_indices.py:30-33` 的注释也给出同源理由：eager 表按 live 宽度分配，若 stride 写成 constexpr 会每个 decode 步按宽度重编。

### `JITFunction`、host cache 与 cold CUDA Graph fail-closed

- **`JITFunction.fn`**：在把 kernel 对象传给某些通用工具/包装器（或做静态检查/签名遍历）时，拿到的是 `JITFunction` 而不是普通函数，直接当函数调用会报 `TypeError`；需要取 `.fn`（内部 C550 GDN 任务即因此返工一次）。
- **两级缓存要分别清**：
  1. **host 侧 launcher/plan 缓存**（例如 `_V2_FAST_CACHE`、`_SPLIT_DISPATCH_CACHE`、`_LAST_WAVE` memo、wrapper `_try_fast_dispatch` 的 kind-0 plan）；
  2. **Triton 二进制缓存**（磁盘 `TRITON_CACHE_DIR` 或已加载二进制）。
  只清 host 缓存、不动已编译二进制，属于 “host-cache-cleared binary-warm”；两者都冷才是真正 cold。
- **cold CUDA Graph capture fail-closed**：fresh process 且空 `TRITON_CACHE_DIR` 下，对未预热的 covered row 做 capture，必须在 JIT 编译/launch/分配之前抛 `RuntimeError`，同时热缓存 key 计数与 warmed key 计数保持 0；预热/显式 prewarm 后的 capture+replay 才允许成功；若只清 host 缓存而 Triton binary 已热，应成功且 `max_abs` 为 0。任何“capture 里第一次编译/分配”都要通过该测试证明为 fail-closed，而不是靠清理脚本。

## 直接 `_c_launch` 的 constexpr 占位 ABI

### 参数数量公式与真实报错

编译后的 mcTriton kernel 可通过 `driver.py` 的 `make_launcher`（C550 后端 `triton/backends/metax/driver.py:111`）生成 C 侧 launcher。它把 Python 侧参数按编译签名逐一解包；**每个 `tl.constexpr` 参数虽然不传实际值，仍需一个位置占位（通常 `None`）**。因此：

```text
_c_launch 位置参数总数 = runtime 参数个数 + constexpr 参数个数
（constexpr 占位放在调用末尾，按 kernel 声明中的 constexpr 顺序各写一个 None）
```

内部 C550 的 `_fwd_kernel_v2_group` 事件是典型反例：

| 项目 | baseline `_fwd_kernel_v2` | grouped `_fwd_kernel_v2_group` | 差异原因 |
|---|---:|---:|---|
| constexpr 参数 | 8 | 9 | grouped 增加 `GROUP`（或等价分组参数） |
| 直接 `_c_launch` 占位 | 8（已有代码正确） | 未补前仍写 8 | 复用旧基线调用代码 |
| 实际调用参数 | 正常 | `TypeError: function takes exactly 31 arguments (30 given)`（`_try_fast_v2` line 4624） | 总数少 1 |
| 修复 | — | 补第 9 个尾随 `None` | 参数数量与编译签名一致后恢复 |

另一组硬数据来自 C550 verify split-KV：

| kernel | runtime 参数 | constexpr 参数 | 直接 launcher 占位 | 元数据核对 |
|---|---:|---:|---|---|
| verify stage1 v6 | 9（Q, K_Buffer, V_Buffer, sm_scale, qo_indptr, kv_indptr, kv_indices, Att_Out, Att_Lse） | 8（N_SPLITS, H_Q, BLOCK_H, R, R_TOTAL, L_TILE, D, BLOCK_N） | 9 runtime + 8 constexpr | kernel_metadata + compile 签名 |
| verify stage2 v6 | 9（Att_Out, Att_Lse, Q, K_Extend, V_Extend, O_Out, sm_scale, qo_indptr, kv_indptr） | 9（N_SPLITS, H_Q, R, L_TILE, D, BLOCK_N, BLOCK_S, BLOCK_DC, D_TILES） | 9 runtime + 9 constexpr | kernel_metadata + compile 签名 |
| 公开 upstream `verify_splitkv.py` stage1 | 24（Q/K_Buffer/V_Buffer/sm_scale/k_scale/v_scale/qo_indptr/kv_indptr/kv_indices/Att_Out/Att_Lse + 13 个 stride） | 9（kv_group_num, N_SPLITS, L_EXT, HEAD_DIM, V_HEAD_DIM, BLOCK_DMODEL, BLOCK_DV, BLOCK_N, MIN_BLOCK_KV） | 由 Triton JIT 自动绑定，不手写 `_c_launch` | 公开文件 `:120-175` 可核 |

> **注意**：不同版本的 kernel 可能把多个 constexpr 打包成结构化 constexpr 或增加参数；**唯一可信来源是目标 Triton 版本的 `make_launcher` 源码与编译后签名（kernel_metadata / TTGIR/LLIR）**，不是旧任务复制来的参数个数。上表 8/9 的差异只用于说明“同一项目里新增 constexpr 时必须同步倍数”的机制。

### 直接 launcher 缓存元组与退回 JIT 条件

内部 C550 verify 使用的缓存 launcher 元组为 `(ck.run.launch, ck.function, ck.packed_metadata)`，按 `device + constexpr config` 建键；调用时传 raw pointers 与当前 raw stream，并保留 `_hooks_active` 处理：

- **只有在 profiler/hooks 未激活时**才走缓存的原生 launcher；hooks 激活时退回 Triton JIT launcher，保证 profiler/注入钩子看到完整 launch。
- **若 `global_scratch_size` 或 `profile_scratch_size` 非零**，禁止走 `_JIT_ONLY` 之外的缓存路径（raises / fallback），因为 scratch 指针需要由 Triton runtime 管理。
- **cold/growth capture**：缓存 launch 前必须确认该 `(device, constexpr config)` 已预热；未预热直接抛 `RuntimeError`（或 capture 错误），不得在 capture 内编译/分配；workspace/plan 增长同样 fail-closed。
- **直接调用单测**：至少构造一个最小 kernel，分别用 `@triton.jit` 入口与 `_c_launch` 手写路径跑同输入，断言输出 bitwise 相同；再故意漏一个 constexpr `None` 确认能复现 `TypeError: function takes exactly N arguments (N-1 given)`，防止后续升级静默错位。

## `#ttg.maca_mma` 布局、spills 与 shared 门禁

### 编译产物门禁（所有快路径必查）

C550 mcTriton 的编译器把 Triton layout 转成 TTGIR 中的 `#ttg.maca_mma`。内部 C550 的 kernel metadata 至少核对：

| 检查项 | 门限 / 期望 | 直接反例（C550 实测） |
|---|---|---|
| `warpsPerCTA` | 记录 TTGIR 中实际布局；常见 `[1,4]` 与 `[4,1]` 两类；跨版本/跨配置比较时不要假设一定按源码的 `[1,8]`/`[8,1]` 出现 | BM128/nw8 在目标 Triton 上统一成单个 `#mma [8,1]`，与期望布局不符，且 spills=318、0.0486x |
| `n_regs` / MTREG | ≤256（C550-PL 每 lane 上限） | 多数稳定变体 238–256；超过 256 的变体不得进默认路由 |
| `n_spills`（stack frame） | **必须为 0** | `cpasync` 变体 spills=80 → 0.263x；`scenario=mla;unprefetch` spills=147 → 0.153x；`static_range` G2/G4 展开 spills=36/46 → 0.9562x/0.8164x |
| `shared` | ≤65536 B；32 KiB/CTA 是“2 CTA/AP”的关键档位 | qdirect 变体 shared=59392 B，编译直接被拒（1 CTA/AP；指令数 2783 vs 2715）；baseline/candidate 均 32768 B → 2 CTA/AP |
| `global_scratch_size` / `profile_scratch_size` | 均为 0 | 非零时禁止缓存 launcher；需退回 JIT 或改设计 |
| TTGIR / LLIR / `mcfatbin` | 三者均存在；记录 `metadata.hash`（编译输入/配置哈希）与 `asm['mcfatbin']` 的 sha256/大小与 `ttgir_warps_per_cta` | 内部门禁按 “TTGIR+LLIR+mcfatbin present、launch finite” 写入 kernel_metadata；只报 n_regs 不报 fatbin/hash 不足以证明测的是同一二进制 |
| 指令数/反汇编核对 | 关键循环指令构成（MMA/exp/max/pk_fma/arrive/lds/ldg）作为瓶颈判据 | baseline 前缀全循环 509 条指令：32 MMA、34 pk_fma、9 max、5 exp、35 arrive、5 barrier、32 lds_u16、12 lds_b128、8 ldg_b64、8 ldg_b128；与 1.11x 上限一致 |

**动态展开 vs 静态展开**：GEMM/attention 的 GROUP 循环若写成 `tl.static_range` 做常量展开（如 G2/G4），寄存器压力立刻上升并 spill；改为 nested 动态 `tl.range(..., loop_unroll_factor=1)` 可以保持 0 spill（G64 为 246 regs、0 spill、32768 B shared、1.1125x；G128 为 246/0/32768、1.1147x）。但动态循环仍需保留 per-tile max 或采用分组 online-softmax，否则精度门禁会拒绝（见 [C550 Split-KV verify 与 extend-attention 契约](../optimizations/c550-splitkv-verify-and-extend-attention-contracts.md)）。

### `metadata.hash` 与 `asm['mcfatbin']` 的作用

- `kernel.metadata.hash`：Triton 编译元数据的配置哈希（依赖 constexpr、num_warps、num_stages、pipeline/scenario 等）。同一源码不同 hint 可能 hash 不同；把它写入 gate 结果可以在回溯时区分“编译配置变了”还是“数值变了”。
- `kernel.asm['mcfatbin']`：MACA fatbin 字节流。计算其 sha256（如 baseline `6b326a2f…` 77980 B、candidate `9a6b862e…` 89340 B），可确认反汇编/资源统计/基准测的是同一二进制，并避免仅根据源码 hash 误判。
- 门禁输出应同时包含：`hash`、`ttgir_sha256`、`llir_sha256`、`mcfatbin_sha256`、`mcfatbin_size`、`ttgir_warps_per_cta`、`shared`、`n_regs`、`n_spills`、`global/profile_scratch_size`、`n_max_threads`、launch finite。

## 编译器 hint 组合与非法矩阵

C550 的 mcTriton 接受 `pipeline` / `scenario` 等扩展编译选项（公开文档只覆盖 basic default 与 `pipeline_load_num>=-1` 等基础说明）。内部 C550 的 `tune_pipe` sweep 暴露出一个**字面量组合断言**：

```text
pipeline="basic-prefetch" + scenario="mla"
  -> AssertionError: Please set pipeline for mla!
```

注意 `scenario` 是**完整字符串 token**：同一 sweep 中 `scenario="mla fullstage"` 与 `scenario="mla unprefetch"` 能编译并运行，但分别得到不同的资源/性能；`scenario="mla"` 与 `pipeline="basic-prefetch"` 的精确组合才会命中断言。不能把 “mla” 前缀的所有 `scenario` 都当成同一语义，也不能把 `basic-prefetch` 与 `mla` 的失败推广成 “所有 pipeline 都不能配 mla”。

| 编译选项 / 变体 | 观测状态 | 性能/资源 | 决策 |
|---|---|---|---|
| `scenario="mla"`, `pipeline` 默认/basic, `num_stages=1`（或 3） | 可编译、正确 | 生产稳定基线（如 32768 B shared） | 保留为默认；`num_stages=1/2/3` 需按 baseline 实测选择 |
| `pipeline="basic-prefetch"`, `scenario="mla"` | **AssertionError: Please set pipeline for mla!** | 无结果 | 从 sweep 配置剔除；不要把它写成可行组合 |
| `pipeline="basic-prefetch"`, `scenario="mla fullstage"` | 可运行 | 需重新测；内部 weka 消融的 `fullstage`（无 prefetch 前缀）为 0.5915x | 不默认开启 |
| `pipeline="cpasync"`, `scenario="mla"` | 可编译 | 80 spills、0.2632x | 拒绝（spills 门禁） |
| `pipeline="mixed"`, `scenario="mla"` | 可编译 | 0 spills、0.8772x | 拒绝（慢） |
| `scenario="mla;unprefetch"` | 可编译 | 147 spills、0.1532x | 拒绝 |
| `scenario="mla;fullstage"` | 可编译 | 252 regs、0 spills、34816 B shared、0.5915x | 拒绝（慢且 shared 变化） |
| `scenario="flashattn-fwd"` | 可编译 | 232 regs、0 spills、32768 B、0.6904x | 拒绝（慢） |
| `storeCoalesce` / `cache_modifier=.ca` / `reduceSmemUsage` | 可编译 | 0.9991x–0.9993x（无收益） | 不加入默认 |
| `num_stages=4` / `2` / `1` | 可编译 | 0.9931x / 0.9534x / 0.878x | 以基线最优为准 |
| `qdirect`（直接转置 Q 加载） | 编译被拒（shared=59392 B） | 1 CTA/AP；指令数 2783 vs 2715 | 不采用；检查 shared 档位后再评估 |

**hint 配置实践**：任何新 hint 只允许在“编译成功 + 0 spills + shared/regs 在门限内 + 正确性差分通过 + 目标 row 实测更快”后才进入候选；失败变体要把错误原文（如 `AssertionError: Please set pipeline for mla!`）和资源 metadata 一并记录，避免下一个人重复撞坑。

## Trick / Pitfall 五问表

| 触发信号 | 误判风险 | 正确决策 | 最小验证 | 停止条件 |
|---|---|---|---|---|
| screen wall 只有 0.81x，但 event/设备时间提升明显 | 以为 kernel 优化无效，或改 tile 硬拼 wall | 先量 JIT dispatch vs 缓存 `CompiledKernel.run`（32.5→23 µs）与当前 stream/hooks；确认 cache key 覆盖 device/H/K/strides/block | A/B 对比缓存前后 wall/event + CUDA graph 对照 | 缓存命中且 graph 安全后仍无改进才继续改 kernel |
| 直接 `_c_launch` 报 `TypeError: function takes exactly 31 arguments (30 given)` | 以为参数顺序写错或加假参数随便糊 | 数 runtime + constexpr：每个 constexpr 一个尾随 `None`；对照 kernel_metadata/编译签名 | 补占位后用 raw/op/hot 三入口 bitwise 断言；故意漏一个复现 TypeError | 占位总数与签名一致前禁止绕过异常 |
| 把某变体 tile 调大（BM128/nw8）或加 pipeline hint 后性能暴跌 | 只看源码与 `num_warps`，不看 TTGIR/spills | 查 `#ttg.maca_mma warpsPerCTA`、`n_spills`、shared、scratch、mcfatbin；命中 318 spills/0.0486x 或 80 spills/0.263x 立即拒绝 | kernel_metadata + 反汇编 + failing variant 记录 | spills≠0 或 shared>门限或 scratch≠0 时停止优化该变体 |
| `pipeline="basic-prefetch"` + `scenario="mla"` 编译报错 | 以为所有 `mla` 场景都不能用 prefetch | 精确区分 scenario token：`mla` vs `mla fullstage` vs `mla unprefetch`；以当前 Triton 版本实际断言为准 | 重跑最小 compile probe 记录错误原文与可用 token | 未在当前版本复验前不要把该组合写入默认配置或宣称“mla 不支持 prefetch” |
| cold CUDA Graph capture 偶发失败/首次慢 | 只在已有进程里 warm 后通过，忽略冷启动 | 用 fresh process + 空 `TRITON_CACHE_DIR` 测 cold capture 必须 `RuntimeError` 且 cached/warmed=0；再测 host-cache-cleared binary-warm 成功 | `cold_capture_guard` 三态检查 + `fast_cache/warmed` 计数 + 首次/后续输出一致性 | 任一冷路径未 fail-closed 或计数非 0 时停止宣布 graph-safe |

## 源码与实践证据

| 来源 key | 文件 / 行段 | 核对结论 |
|---|---|---|
| `mt-triton-arch` | `mcoplib/mcoplib/triton_causal_conv1d_fwd.py:11-22` | `triton.runtime.driver.active.get_current_target()` 的 `backend=="maca"` 且 `arch==80` 对应 xcore1000/xcore1008（C500 家族）；C550 运行时镜像同 arch |
| `mt-triton-dns` | `mcoplib/mcoplib/triton_kda.py:101-104` | 公开 kernel 使用 `@triton.jit(do_not_specialize=["T"])` 固定 runtime scalar 编译变体 |
| `sgl-kv-stride` | `sglang/python/sglang/kernels/ops/kvcache/kv_indices.py:22-45` | 注释明确 runtime stride 而非 constexpr，避免按 live 表宽反复 JIT；`kv_indices_num_token_blocks` 公式与 2-D TOKEN_BLOCK_PARALLEL 文档 |
| `sgl-extend-grid` | `sglang/python/sglang/kernels/ops/attention/extend_attention.py:480-500` | 公开 `_fwd_kernel` 的 `cur_seq=program_id(0)`/`cur_head=program_id(1)`/`cur_block_m=program_id(2)` 与早期 `cur_block_m*BLOCK_M >= cur_seq_len_extend` 返回；grid 轴语义与 C550 调优相关 |
| `sgl-verify-stage1` | `sglang/python/sglang/kernels/ops/attention/verify_splitkv.py:120-175` | stage1 kernel 的 runtime 参数与 `tl.constexpr` 列表（`N_SPLITS`、`L_EXT`、`HEAD_DIM` 等）展示 Triton 自动绑定形态，对比手写 `_c_launch` 需补齐的占位 |
| `exp-moe-sum` / `exp-shared-gate` | 内部 C550 经验档案 01 与 02 的 launch/缓存/时序段落 | eager JIT 32.5 µs vs 缓存 23 µs、0.816x→1.1827x、cache key/stream/hooks、M52 CUDA graph 10.89→3.86 µs |
| `exp-splitkv-weka` / `exp-weka-long` / `exp-decode-meta` / `exp-gdn-grid` | 内部 C550 经验档案 06/07/09/10 的调优与消融段落 | `Please set pipeline for mla!`、31 vs 30 arguments、29 变体 spills/比率、`#ttg.maca_mma warpsPerCTA`、static40→int32 ablation、JITFunction.fn、cold capture 与 `mcfatbin` 门禁 |

## 未决问题与验证边界

- **证据来源边界**：本卡的 binder 开销（21–33 µs、32.5→23 µs）、0.816x→1.1827x、spills/shared/性能比值（318 spills/0.0486x、80/0.263x、147/0.153x、59392 B 拒编、32768 B→2 CTA/AP、G64 1.1125x 等）、`31 arguments (30 given)` 与 `AssertionError: Please set pipeline for mla!` 均来自**内部 C550 算子调优经验档案（2026-12-24）**；本仓未在物理 C550 上重新运行这些 Triton 编译/基准/断言，统一以 `local_only: true`、`status: draft`、`verify.unverified` 提供。
- **公开源码可核部分**：`mcoplib@39511c53` 的 Triton arch 判定与 `do_not_specialize` 用法、`sglang@1c1ca8ba` 的 `kv_indices.py` runtime stride 注释与 `extend_attention.py`/`verify_splitkv.py` 参数形态已在固定快照核对；但 `triton/backends/metax/driver.py:111 make_launcher` 源码不在上述公开仓库快照内，行号只能作为内部记录引用，升级 Triton 后需以实际安装路径重新核对。
- **未测/不推断项**：未验证不同 Triton 3.x/metax 版本的 `#ttg.maca_mma` layout 是否仍是 `[1,4]`/`[4,1]` 或 `[8,1]` 统一行为；未验证 `pipeline="basic-prefetch"` 与其他 scenario 的完整笛卡尔积；未测 `CompiledKernel.run` 缓存在多 stream 并发/多 CUDA Graph 实例下的淘汰与线程安全；未测不同 warp size/arch（C600U 等）上的 binder 成本与参数占位规则。
- **落地前检查**：任何 mcTriton 优化进生产前，必须给出：binder/缓存 A/B（含 graph 或静态缓存后 wall）、kernel_metadata（regs/spills/shared/scratch/TTGIR+LLIR+mcfatbin 哈希与 `warpsPerCTA`）、直接 launcher 参数数量单测、cold capture fail-closed 与 warm replay 证据；缺任一项不得把设备时间收益写成端到端收益。
