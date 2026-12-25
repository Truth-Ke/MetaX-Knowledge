---
type: Optimization
title: 'C550 Decode 元数据快路径：Split-Policy 运行时 while 消融、Token-Parallel kv_indices 与冻结 Graph 回放契约'
description: 'sglang@1c1ca8ba 源码与内部 C550 经验：decode 元数据 split-policy 静态 40 次搜索→runtime while + int32（43.72→4.02µs）、kv_indices 2-D token-block 并行（table_width=单行最大、阈值 32768、误用总和致 0.8056x）、seq_len_fill_value=1 冻结网格、glue fail-closed、输出 poison -17/workspace 入 inputs；draft。'
tags:
- task.optimization
- task.implementation
- task.validation
- topic.performance
- topic.kv_cache
- topic.graph_execution
- topic.runtime
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
local_only: true
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
aliases:
- c550-decode-metadata-fastpath
- c550-split-policy-while-ablation
- decode-kv-indices-token-parallel
- kv-indices-table-width-hint
- c550-frozen-grid-graph-replay
- metadata-glue-graph-fail-closed
- c550-decode-metadata-output-poison
- seq-len-fill-value-frozen-grid
sources:
- key: exp09-metadata
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/09_decode_metadata_fastpath.md#L1-L52
  locator: 09_decode_metadata_fastpath.md
  role: evidence
- key: exp-summary-noise
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/SUMMARY.md#L38-L43
  locator: SUMMARY.md
  role: reference
- key: exp-summary-case09
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/SUMMARY.md#L114-L114
  locator: SUMMARY.md
  role: reference
- key: exp-summary-gap3
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/SUMMARY.md#L84-L84
  locator: SUMMARY.md
  role: reference
- key: kv-indices
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/kvcache/kv_indices.py#L7-L102
  locator: python/sglang/kernels/ops/kvcache/kv_indices.py
  role: implementation
- key: kv-translator
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/mem_cache/kv_index_translator.py#L449-L519
  locator: python/sglang/srt/mem_cache/kv_index_translator.py
  role: implementation
- key: aiter-threshold
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/attention/aiter_backend.py#L164-L164
  locator: python/sglang/srt/layers/attention/aiter_backend.py
  role: reference
- key: aiter-kv-blocks
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/attention/aiter_backend.py#L1967-L1973
  locator: python/sglang/srt/layers/attention/aiter_backend.py
  role: implementation
- key: aiter-kv-launch
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/attention/aiter_backend.py#L2213-L2222
  locator: python/sglang/srt/layers/attention/aiter_backend.py
  role: implementation
- key: seq-fill-triton
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/attention/triton_backend.py#L1389-L1390
  locator: python/sglang/srt/layers/attention/triton_backend.py
  role: implementation
- key: seq-fill-flashinfer
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/attention/flashinfer_backend.py#L1327-L1328
  locator: python/sglang/srt/layers/attention/flashinfer_backend.py
  role: implementation
- key: decode-buffers
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/model_executor/runner/base_runner.py#L95-L115
  locator: python/sglang/srt/model_executor/runner/base_runner.py
  role: implementation
- key: runner-buffers
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/model_executor/runner_utils/buffers.py#L157-L175
  locator: python/sglang/srt/model_executor/runner_utils/buffers.py
  role: implementation
- key: metadata-split-kernel
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/metadata.py#L11-L61
  locator: python/sglang/kernels/ops/attention/metadata.py
  role: implementation
- key: extend-start-loc
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/model_executor/forward_batch_info.py#L2294-L2298
  locator: python/sglang/srt/model_executor/forward_batch_info.py
  role: implementation
claims:
- id: split-policy-while-ablation
  kind: experiment
  section: Split-Policy 运行时 while 二分与 int32 快路径消融
  scope:
    platforms:
    - c550
  evidence:
  - exp09-metadata
  - exp-summary-gap3
  - metadata-split-kernel
  locator: sglang/python/sglang/kernels/ops/attention/metadata.py
  note: '内部 C550 经验：static40 43.72/43.75µs → while_int64 7.90/7.89µs → while_int32 6.00/6.01µs → int32 MAX_NUM_SEQ=32/1-warp 4.02/3.99µs；b1 126k 43.25→7.30µs、b128 43.60→9.45µs；fresh profiler split 44.49→4.17µs(bs15)/7.50µs(long B1)；radix/x 搜索结构在公开 metadata.py:11-61 以 MAX_NUM_SEQ constexpr 通用内核交叉核对。'
- id: kv-indices-token-parallel-hint
  kind: code
  section: kv_indices Token-Block 并行：table_width 单位、32768 阈值与 nb 区间
  scope:
    platforms:
    - c550
  evidence:
  - exp09-metadata
  - exp-summary-gap3
  - kv-indices
  - kv-translator
  - aiter-threshold
  - aiter-kv-blocks
  - aiter-kv-launch
  locator: python/sglang/kernels/ops/kvcache/kv_indices.py
  note: '公开源码给出 _MIN_TOKENS_PER_BLOCK=8192、_TARGET_PROGRAMS=512、kb_indices_num_token_blocks(table_width, base_programs) 与 2-D 跨步循环；aiter 以 _KV_INDEX_BLOCKS_MIN_CONTEXT=32768 和 req_to_token.shape[1]（单行表宽）调用。内部 C550 经验证明把 batch 总和当 hint 会触发 0.8056x 回归（49.184→61.904µs）；改用 max(seq_lens)/ceil(sum/bs) 后 1.328x；长行 2-D 设备时间 59.29→10.65µs，短行 1-D 2.84µs 优于 2-D 6.84µs。'
- id: frozen-grid-graph-contract
  kind: code
  section: CUDA Graph 冻结网格回放契约：seq_len_fill_value=1、2-D 跨步覆盖与 fail-closed
  scope:
    platforms:
    - c550
  evidence:
  - exp09-metadata
  - seq-fill-triton
  - seq-fill-flashinfer
  - decode-buffers
  - runner-buffers
  - kv-indices
  - kv-translator
  locator: python/sglang/srt/model_executor/runner/base_runner.py
  note: '公开源码：triton/flashinfer 后端 get_cuda_graph_seq_len_fill_value() 返回 1；decode buffers 以 torch.full((max_bs,), seq_len_fill_value) 初始化 seq_lens，custom_mask 尺寸含 max_bs*seq_len_fill_value。内部 C550 经验：捕获期 seq_lens=1 令 hint 落 1-D，冻结 1-D/2-D 网格靠 blk>=num_loop 早退与跨步循环覆盖更长回放（40000→80000/131072 bitwise）；glue 默认 False，RuntimeError 永久关闭并 eager 回退；cold capture 未 warm 时在编译/分配前 raise。'
- id: chain-wall-and-poison
  kind: experiment
  section: 链级 wall/event 归因、输出 poison -17 与 workspace 分离
  scope:
    platforms:
    - c550
  evidence:
  - exp09-metadata
  - exp-summary-noise
  - exp-summary-case09
  - extend-start-loc
  locator: sglang/python/sglang/srt/model_executor/forward_batch_info.py
  note: '内部 C550 经验：split 44.49→4.17µs(10.7x) 与 kv 60.83→10.91µs(5.6x) 是设备时间；chain wall 仅 1.11–1.13x（共享 torch.cumsum 约 71µs + Triton binder 20–35µs）。公开 forward_batch_info.py:2294-2298 交叉核对 extend_start_loc 的 torch.cumsum。poison -17 填充整型输出使 kv_indptr 缺前导 0 时触发非法地址；最终把 kv_indptr 放入 inputs 并保留 tail poison 全缓冲比对。'
- id: fixed-kernel-fallback-dispatch
  kind: code
  section: 固定零 constexpr 内核、warm key 与 1-D 精确回退
  scope:
    platforms:
    - c550
  evidence:
  - exp09-metadata
  - kv-indices
  - kv-translator
  - metadata-split-kernel
  locator: python/sglang/kernels/ops/kvcache/kv_indices.py
  note: '公开 kv_indices.py 说明 runtime stride 为避免按宽度 JIT 特化重编译；内部 C550 经验构造 fixed 零 constexpr 1-D/2-D 内核（binder 省 4–6µs）、warm key 与 _LAST 身份 memo；无 hint/短 hint/坏 hint 回 1-D 精确体，int64/guard miss 保留 int64 内核，translated 分支委托 build_kv_read_table_packed 不变；356/356 bitwise、graph 56/56、26 特化 0 spill/0 scratch。'
---

# C550 Decode 元数据快路径：Split-Policy 运行时 while 消融、Token-Parallel kv_indices 与冻结 Graph 回放契约

## 适用边界与核心结论

本卡聚焦 decode 每步开头的**元数据准备**（KV split 策略、CSR `kv_indices` 生成、metadata glue graph）在 MetaX C550 上的快路径契约。公开源码锚点来自固定快照 `sglang@1c1ca8ba367ba7ff3032870c30fd197926164d1f`；C550 实测数字、v26 内部模块（`split_policy_maca.py`、`MetadataGlueGraph`）来自本地受限经验材料，均已标注 `local_only` 与 `verify.unverified`。相关主题见 [dispatch-cost-model](dispatch-cost-model.md)、[mcflashmla-sparse-dcp-and-metadata-scheduling](mcflashmla-sparse-dcp-and-metadata-scheduling.md) 与 [maca-torch-profiler-category-patterns](../../../metax/maca/guides/maca-torch-profiler-category-patterns.md)。

- **设备时间收益不等于端到端 wall 收益**：split 设备 44.49→4.17µs（bs15，10.7x / long B1 7.50µs，5.9x）、kv 设备 60.83→10.91µs（126k，5.6x）与 90.21→23.32µs（B11，3.9x），但 chain wall 只有 `1.11–1.13x`；瓶颈是共享 `torch.cumsum`（约 71µs）与 C550 Triton Python/Triton launch binder（约 20–35µs/call）。固定零 `constexpr` 内核可省约 4–6µs/call。
- **`kv_indices` 的 `table_width` 是单行最大宽度，不是 batch 总和**：公开 `kv_indices.py` 的 `kv_indices_num_token_blocks(table_width, base_programs)` 把 `table_width` 当单行宽度；`aiter_backend` 传 `self.req_to_token.shape[1]`。内部 C550 经验中误用 `seq_lens_sum` 作为 hint 导致 `kv_long_bs8_32768` wall **0.8056x**（49.184→61.904µs）；改为 `max(seq_lens)` 或 `ceil(sum/bs)` 后 1.328x。
- **2-D token-block 并行只对长行有利，阈值 32768**：`hint < 32768` 时 1-D 更快（`bs15_8192` 1-D 6.48µs vs 2-D nb16 14.17µs）；长行 2-D 把 1-D 串行拷贝拆成 `nb` 个 program 跨步循环。2-D 网格天然支持冻结 CUDA Graph 回放更长输入（`blk >= num_loop` 早退，额外 block 立即返回）。
- **CUDA Graph 冻结网格依赖 `seq_len_fill_value=1`**：捕获时 `seq_lens` 填 1，host hint 极小，因此冻结 1-D；2-D 只有在 eager 分派重算 hint 时才命中。`SGLANG_ENABLE_METADATA_GLUE_GRAPH` 默认 `False`；开启后若捕获 miss 抛 `RuntimeError`，glue 永久关闭并 eager 重算，属 fail-closed 回退而非正确性错误。
- **输出 poison `-17` 与 workspace 必须分离**：把输出 dict 的整型张量统一填 `-17` 时，若把 `kv_indptr`（需前导 0 的 workspace）误当输出，row0 offset 会被改成 `-17` 而越界；正确做法是 `kv_indptr` 放 `inputs`，只对真输出填 poison 并做全缓冲（含 tail）逐位比对。
- 正式证据（内部 C550）：correctness **356/356** bitwise、graph **56/56**、73 行 A/A 中位 `0.9996`（min `0.9784`/max `1.0291`）、AB1/AB2 各 73/73 PASS；`split_production` wall geomean `1.5994x`、`kv_long` `1.9377x`；生产行最小 `1.0197x`，非生产 edge 行 `kv_edge_req_pool_padded` 为 `0.9781x`。

## Split-Policy 运行时 while 二分与 int32 快路径消融

部署版 v26 的 split policy 在 Triton 内核里用 **40 次 `tl.static_range(0, 40)`** 做整数二分，搜索满足 `sum_i min(ceil(seq_i / chunk), budget) <= budget` 的最小 chunk / 最大 split 数。40 次对最多 32 条生产序列是固定上界，但每次迭代都展开进指令流，短序列也付满 40 轮代价。候选把搜索改成运行时 `while lo < hi`（收敛 `ceil(log2(hi))` 轮），并加 int32 快路径、`MAX_NUM_SEQ` 分桶与固定零 `constexpr` 内核。

```text
host wrapper（无 D2H、无 .item/.cpu/.tolist、纯 Python/int 元数据）
  num_seq <= 32   -> _get_num_kv_splits_i32_32 / i64_32   MAX_NUM_SEQ=32,  num_warps=1, 固定内核
  33..64          -> ..._i32_64 / i64_64                  MAX_NUM_SEQ=64,  num_warps=4
  65..128         -> ..._i32_128 / i64_128                MAX_NUM_SEQ=128, num_warps=4
  129..256        -> ..._i32_256 / i64_256                MAX_NUM_SEQ=256, num_warps=4
  >256            -> next_power_of_2(num_seq) 的通用 constexpr 内核（与公开 metadata.py 同构）
wave 内核体：
  while lo < hi:
      mid  = (lo + hi) >> 1
      chunk = cdiv(seq, mid)            # int32 快路径用等价恒等式
      ok   = sum(min(cdiv(t, chunk), budget)) <= budget
      if ok: hi = mid else: lo = mid + 1
  clamp / 写 num_kv_splits；最后才 cast 到 int32
```

**int32 恒等式与溢出保护**（经验稿关键不变量）：

- `ceil(seq / (16*mid)) == ceil(ceil(seq/16) / mid)`；令 `q16 = ((max(seq,1) - 1) >> 4) + 1`（`seq <= 0` 时置 0），避免先乘后除溢出。
- 上界 `hi = (max_len >> 4) + (max_len & 15 != 0) + 1`；host 守卫 `_use_int32_fast` 要求 `seq_lens.dtype is int32`、`max_kv_splits * num_seq <= INT32_MAX`、`num_group * max(num_head,1) <= INT32_MAX`、标量参数与 `core <= INT32_MAX >> 2` 均在 int32 范围。任一不满足回精确 int64 内核；**不在 clamp 前做窄化**，clamp 后才 cast。
- 零/负行输出 `0`（代码契约，不是 docstring 声称的 1）；`device_core_count <= 0` 覆盖为 `max_kv_splits`；`num_group <= 0` 不写任何输出；`num_seq == 0` 在 wrapper 空操作返回。
- 公开源码 `sglang/python/sglang/kernels/ops/attention/metadata.py:11-61` 给出通用 `get_num_kv_splits_triton(..., MAX_NUM_SEQ: tl.constexpr)` 的相同分组/`token_grid` 结构：`max_kv_splits_1 = min(cdiv(max_seq,min_seq), max_kv_splits)`，`ext_device_core_count = device_core_count * max(log2(max_seq/64), 1)`，`num_kv_group` 按 `num_head//num_kv_head` 选择 `block_h=16` 或 `min(16, num_kv_group)`，最终 `num_kv_splits = max(cdiv(seq, kv_chunk_1), cdiv(seq, kv_chunk_2))` 并按 `offs_token = offs_seq * num_group` 写出。v26 的 MACA 版 `split_policy_maca.py` 不在公开快照中，但上述 `MAX_NUM_SEQ` 分桶与 `next_power_of_2` 通用内核与之同构。

**运行时 while + int32 + `MAX_NUM_SEQ` + 固定内核消融**（设备时间 µs，全部 golden=True；来自内部 C550 轨迹的 `ablation_report.json` 摘要）：

| 变体 | bs15_short | b1_126k | b128_mix | 说明 |
|---|---:|---:|---:|---|
| `baseline_static40_int64_max256_w4` | 43.75 | 43.25 | 43.60 | 40 轮静态展开，int64，w4 |
| `while_int64_max256_w4` | 7.89 | 16.13 | 13.43 | `while` 收敛 + 256 桶 |
| `while_int32_max256_w4` | 6.01 | 12.01 | 10.14 | int32 恒等式快路径 |
| `while_int32_max32_w4` | 3.99 | 7.30 | — | 生产最多 32 序列窄化 |
| `while_int32_max32_w1_fixed` | 4.03 | 7.32 | — | 零 `constexpr` 固定内核 + 1 warp |
| `while_int64_max32_w1_fixed` | 5.63 | 10.71 | — | 仅 int64 回退路径 |
| 公开 `max128_w4_fixed`（参考） | — | — | 9.45 | 128 桶固定特化 |

- 轨迹口径：`static40` **43.72µs → int64 7.90µs → int32 6.00µs → MAX32 4.02µs**；fresh torch.profiler split `44.49 → 4.17µs`（bs15，10.7x）/ `44.49 → 7.50µs`（B=1 126k，5.9x）。`device_caches`/`_LAST_STATIC`/`_LAST_DET`/`_LAST_WAVE` 身份 memo 只在同 tensors/args 且 eager 已 warm 后才跳过 key 重算。
- 静态分支保持 `fill_(max_kv_splits)`，key `("static", dev_idx, seq_lens.dtype, max_kv_splits, num_token)`；确定性 tile 分支 key `("det", dev_idx, seq_lens.dtype, schedule_seq, enc(num_seq), enc(num_group), enc(tile))`，默认 `tile=256`、`schedule_seq` 下限 256，显式 tile 要求 `>=1`。
- 依赖成本模型与 binder 说明见 [dispatch-cost-model](dispatch-cost-model.md)；`host-device-geometry-parity` 的同类思路要求 host 网格与内核早退谓词共享同一几何。

## kv_indices Token-Block 并行：table_width 单位、32768 阈值与 nb 区间

公开源码 `sglang/python/sglang/kernels/ops/kvcache/kv_indices.py:7-102` 给出全部参数化常量与 2-D 内核契约：

| 项 | 公开源码行为 | 内部 C550 对应 |
|---|---|---|
| 常量 | `_MIN_TOKENS_PER_BLOCK = 8192`、`_TARGET_PROGRAMS = 512` | 阈值 `KV_INDEX_BLOCKS_MIN_CONTEXT = 32768` |
| `table_width` 语义 | `kv_indices_num_token_blocks(table_width, base_programs)`：`cap = ceil(table_width/8192)`，`want = 512 // max(1, base_programs)`，`nb = max(1, min(cap, want))` | 要求传**单行最大长度**，禁止传 batch 总和 |
| `table_width` 实参 | `aiter_backend.py:1967-1973` 传 `self.req_to_token.shape[1]`（最大上下文 / 单行表宽） | 同样用 `max(seq_lens_cpu)` / `ceil(seq_lens_sum/bs)` / 静态表宽 |
| 阈值 | `aiter_backend.py:164` `_KV_INDEX_BLOCKS_MIN_CONTEXT = 32768`；`max_context_len < 32768` 返回 1 | hint 存在且 `>= 32768` 才尝试 2-D |
| 网格 | `create_flashinfer_kv_indices_triton[(bs, nb)]`，`TOKEN_BLOCK_PARALLEL=True`；见 `aiter_backend.py:2213-2222` | 1-D `(bs,)` 为精确回退；2-D `(bs, nb)` |
| 内核循环 | `blk = program_id(1)`、`num_blk = num_programs(1)`；`if blk >= num_loop: return`；`for i in range(blk, num_loop, num_blk)` | 冻结网格跨步覆盖全部 block；额外 block 早退 |
| stride | `req_to_token_ptr_stride` 是**运行时参数**（注释：避免按宽度每几 decode step 重编译） | 保持 runtime stride，不转 constexpr |
| 翻译路径 | `kv_index_translator.py:458-519` 的 `pack_read_stream` 在非翻译分支默认发 1-D `[(bs,)]`；`reads_are_translated=True` 走 `build_kv_read_table_packed` | 候选只改非翻译分支；翻译/DCP/unified 池不变 |

**无同步 host hint 分派公式**（候选仅在 `type(hint) is int and bs >= 1 and hint >= 32768` 时选 2-D）：

```python
if type(hint) is int and bs >= 1 and hint >= 32768:      # KV_INDEX_BLOCKS_MIN_CONTEXT
    cap  = (hint + 8192 - 1) // 8192                     # _MIN_TOKENS_PER_BLOCK
    want = 512 // bs                                     # _TARGET_PROGRAMS
    nb   = max(1, min(cap, want))
    if nb > 1:
        launch 2-D grid (bs, nb), TOKEN_BLOCK_PARALLEL=True
    else:
        launch 1-D grid (bs,)
else:
    launch exact 1-D grid (bs,), TOKEN_BLOCK_PARALLEL=False
```

**hint 单位错误的代价（必须记住的回归）**：

- 把 `seq_lens_sum`（batch 总和）当 hint：`kv_long_bs8_32768` 上 sum hint 得 `nb=32`，wall **0.8056x**（49.184→61.904µs）。
- 小探针：`nb=4` 11.56µs vs `nb=32` 14.41µs；`bs15_8192` 1-D 6.48µs vs `nb=16` 14.17µs。原因：2-D grid 只做循环分摊，**多行 batch 的 sum 会把所有行都过度切块**，且短行上多 launch/多 CTA 反而变慢。
- 修复：hint 取单行上界——`max(seq_lens)`、`ceil(seq_lens_sum / bs)`、`max(extend_prefix_lens_cpu)` 或静态模型表宽；改后同 setup 1.328x。
- 该错误**不影响逐位正确性**（2-D 只是把同一 copy 循环按 `blk/num_blk` 拆开，尾 block 早退），但会破坏性能门禁，必须用单行宽度。

**nb 区间与设备时间对照**（内部 C550；设备 µs，全部 `ok=True`）：

| 形状 | hint / nb | 1-D 基线 → 2-D | 说明 |
|---|---|---|---|
| `b1_126195` | 126195 / nb=16 | 59.29 → 10.65 | 2-D 5.6x；nb 扫描 1/2/4/8/12/16/24/32 = 57.99/36.75/20.75/13.70/11.44/10.84/10.52/10.84 |
| `b11_longragged` | 单行 max / nb=41→19（候选） | 85.65 → 21.26 | 长 ragged 行多 block 收益最大 |
| `extend_prefix115k` | 115k / nb=15 | 53.55 → 10.40 | 前缀行同样受益 |
| `bs15_short` | <32768 / nb=1 | 2.84 →（2-D 6.84） | 短行必须保持 1-D |
| 阈值扫描（B=1 126195） | None/8192 → 1-D；32768→nb4；65536→nb8；126195/131072→nb16 | 58.83/58.75 → 21.05 / 13.78 / 10.71 / 10.73 | 以 32768 为界 |
| 短行阈值扫描 | 3045/8192/16384 → 1-D；32768→nb4；65536→nb8；131072→nb16 | 2.77/2.80/2.76 → 12.69 / 18.11 / 18.16 | hint 偏大对短行是灾难 |

正式 73 行中生产行 2-D 结果（AB1/AB2 wall 下界）：`kv_long_b1_126195` 2.167/2.211x、`kv_long_bs12_longragged` 3.566/3.495x、`kv_long_bs11_longragged` 3.438/3.227x、`kv_long_bs8_32768` 1.291/1.280x、`kv_long_bs4_65536` 1.306/1.312x、`kv_long_bs15_8192` 1.343/1.314x（1-D）；regime `kv_long` wall geomean 1.9377x、event 1.9660x；`kv_short` 1.3269x；`kv_fallback` 1.1204x（声明 parity）。窗口滑动 `kv_long_sliding` 走 nb=4，1.310/1.295x。

**strided frozen-grid 安全**：2-D 内核用 `for i in range(blk, num_loop, num_blk)` 而非 `if blk == i`，且 `blk >= num_loop` 早退；所以一旦某 `(bs, nb)` 在冻结 graph 里被捕获，回放更长序列只会增大 `num_loop`，每个 block 仍被某个 program 覆盖，多余 block 立即返回。graph 套件证明：2-D 在 40000 捕获、80000/131072 回放逐位覆盖全部 token；1-D 捕获回放更长输入同样精确。

## CUDA Graph 冻结网格回放契约：seq_len_fill_value=1、2-D 跨步覆盖与 fail-closed

公开源码给出冻结网格的几何起点：

- `triton_backend.py:1389-1390`、`flashinfer_backend.py:1327-1328` 的 `get_cuda_graph_seq_len_fill_value()` 返回 `1`。
- `runner/base_runner.py:95-115` 与 `runner_utils/buffers.py:157-175` 用 `torch.full((max_bs,), seq_len_fill_value, dtype=torch.int64)` 分配 `seq_lens`，并把 `custom_mask` 分配为 `(max_bs * seq_len_fill_value + max_num_token) * num_tokens_per_req`（fill=1 时不会为假想长上下文膨胀 mask）。

**冻结网格与 glue graph 的完整契约**：

```text
默认（SGLANG_ENABLE_METADATA_GLUE_GRAPH=False）
  eager host: 从 forward_batch 的 host 元数据算 per-row hint（max / ceil(sum/bs) / 静态表宽）
              -> 按 32768 阈值选 1-D 或 2-D -> Python 分派每次 replay 重算（长行可命中 2-D）

开启 glue graph（SGLANG_ENABLE_METADATA_GLUE_GRAPH=1）
  per key (bs, capture_mode, actual_mode):
    2 次 eager warmup：为 capture-time fb_view 预热 split + kv 专用化
      fb_view 的 seq_lens 被填成 seq_len_fill_value=1 -> hint 很小 -> warm 的是 1-D 网格
    side stream 捕获 init_forward_metadata_out_graph
    若捕获期发现未 warm 的专用化 key：
        candidate 抛 RuntimeError -> MetadataGlueGraph catch
        -> 永久 disable glue graph -> 本 step prep 改 eager 重算（fail-closed）
  捕获后的冻结网格（1-D 或 2-D）：
    回放输入变长只改变 kernel 内 num_loop；2-D 跨步循环 / 1-D 串行循环都覆盖全部 block
    40000 捕获 -> 80000 / 131072 回放逐位一致；1-D 捕获回放更长输入也逐位一致
  代价：glue 开启期间冻结 1-D 固定网格，长行 2-D 加速拿不到（默认 False 时按 live hint 走 2-D）
```

**冷捕获 fail-closed 与 warm key**：

- split wave warm key：`("wave", dev_idx, seq_lens.dtype, schedule_seq, int32_fast, num_warps, enc(num_seq), enc(num_group), enc(num_head), enc(num_kv_head), enc(max_kv_splits), enc(device_core_count))`。
- kv warm key：`("kv_fixed", parallel, dev_idx, bs, num_blocks, ENTRY_PAGE_SIZE=1, enc(stride), seq_lens.dtype, req_pool_indices.dtype, req_to_token.dtype, indptr.dtype, out.dtype, kv_start_idx is not None, kv_start_idx.dtype)`。
- eager 调用（`_capturing()==False`）先 launch 再登记 key 与 `_LAST_*` 身份 memo；捕获期（`True`）只允许已登记 key，否则在**编译/分配前** `RuntimeError`；捕获状态 API 缺失（`None`）时无条件 raise（fail-closed）。
- graph 套件 56 行覆盖：split_graph 35/35（wave B=1..24、static、det default/tile64/512、int64、group2）、kv_graph 5/5（1-D short、2-D long + 2× 更长回放、rowpad/reqpad、sliding、int32）、cold_capture 7/7、glue_graph 5/5（1-D bs15 frozen、2-D b1 40000→80000、2-D sliding）、tp2_rank_local 3/3、current_stream 1/1；replay 分配增量 0。
- `req_pool_indices` padding：`numel == bs` 时部署版 `req_pool_indices[:bs]` 是纯 view no-op，候选直接传原张量（省约 2.85–2.9µs Python view 创建）；`numel > bs` 仍精确切 `[:bs]`。非生产 edge 行 `kv_edge_req_pool_padded` 因此出现 0.9781x（保留 slice 语义，精确 bitwise，不入生产 floor）。

## 链级 wall/event 归因、输出 poison -17 与 workspace 分离

**为什么设备 10.7x 只换来 chain wall 1.13x**：一次 decode 元数据链包含 `torch.cumsum`（构建 `kv_indptr`/`qo_indptr`，约 71µs wall）、split policy 与 kv_indices 两个小内核，以及 Python/Triton 发射开销。公开源码 `forward_batch_info.py:2294-2298` 与 `triton_backend.py:1075` 显示 `extend_start_loc[1:] = torch.cumsum(...)`、`qo_indptr[1:] = torch.cumsum(...)` 是框架层共享 op，无法由单个元数据候选消除；C550 上 Triton JIT binder 每次 21–33µs，零 `constexpr` 固定内核与 memo 才能压掉 4–6µs/call。

| 指标 | 数值 | 口径 |
|---|---|---|
| split fresh profiler 设备 | 44.49 → 4.17µs（bs15，10.7x）；44.49 → 7.50µs（long B1，5.9x） | torch.profiler 设备时间 |
| kv fresh profiler 设备 | 60.83 → 10.91µs（126k，5.6x）；90.21 → 23.32µs（B11 ragged，3.9x）；short 2.97→2.87µs | 设备时间 |
| chain 设备节省 | bs15 59.01→18.61µs（省 40.40µs/step）；long B1 117.04→30.21µs（省 86.84µs/step） | 约 0.4% 短 / 0.9–1.1% 长 decode step |
| chain wall geomean | chain_bs15 1.1317、chain_long_b1 1.1079、chain_ragged 1.1147、chain_graph 1.1136 | AB1/AB2 下界 |
| 图回放对照 | eager wall 176.83（base）/164.42（cand）→ graph replay 34.15µs（replay 设备 19.35µs） | chain bs15 消融 |
| 正式门禁 | 356/356 bitwise；graph 56/56；A/A median 0.9996（min 0.9784/max 1.0291）；73 行 ×3 轮各 ~35min | 孤立 runner，warmup 10/trials 7 |
| 生产 vs edge | 生产行最小 wall 1.0197x；edge `kv_edge_req_pool_padded` 0.9781x（non-production） | floor 0.98 只统计 production 行 |

**输出 poison `-17` 与 workspace 放 `inputs` 的陷阱**（内部 C550 返工记录）：

1. 测试框架的 `_poison_outputs` 把输出 dict 里所有整型张量填 `-17`（用来抓“未写满/漏写”）。早期 probe 中 `kv_indptr` 少写前导 0，直接触发 `cudaErrorIllegalAddress`（轨迹 14:14:41Z）；若把 `kv_indptr` 当输出，其 row0 offset 被 poison 成 `-17`，内核据此写 `out[-17 + ...]` 必越界。
2. 正确契约：**把 workspace（`kv_indptr`）与 `req_pool_indices` 等只读/工作张量放进 `inputs`**，只让 `kv_indices` 等真正输出参与 poison/全缓冲比对；`benchmark_method.md` 固化该分离。
3. 即使 `kv_indptr` 在 inputs，`kv_indices` 的 tail poison 仍必须保留并被完整比对：golden 只写 live prefix，比较覆盖整个 buffer 含 `-17` 尾部；graph replay 重填 poison 后再比对全缓冲。
4. 同理，`torch.cumsum` 两侧对称计入（baseline 也分配），不能只把候选侧的 `cumsum` 记进链时间。

**floor 与 edge 行口径**：规则写“production 行无 >2% wall 回归（floor 0.98；edge 行单独记录）”，但初版汇总把 73 行全算 floor，把 `kv_edge_req_pool_padded` 的 0.9781x 误报 `PARTIAL`；改为只统计 `production=true` 后最小 1.0197x，判 `PASS`。同类的 `kv_fallback`、`kv_short`、`split_static_det` 是声明 parity 的保留算法 regime，仍按 floor 计。

## 固定零 constexpr 内核、warm key 与 1-D 精确回退

为了压低 binder 开销同时保证 bitwise 等价，候选只对生产高频桶做**固定零 `constexpr` 特化**，其余保留通用/精确回退：

| 场景 | 分派 | 与部署版等价性 |
|---|---|---|
| kv 非翻译分支，`ENTRY_PAGE_SIZE=1`，hint 有效且 `nb>1` | `_create_flashinfer_kv_indices_2d_fixed`（`(bs, nb)`，`TOKEN_BLOCK_PARALLEL=True`） | 同一 kernel body；尾块早退；全缓冲含 poison 逐位一致 |
| hint 缺失 / `<32768` / `nb<=1` / 坏 hint | `_create_flashinfer_kv_indices_1d_fixed`（`(bs,)`，精确部署循环） | 与部署 1-D 一致；`kv_fallback_*` 1.020–1.350x |
| 通用 `ENTRY_PAGE_SIZE>1` / token_mapping | 通用 `create_flashinfer_kv_indices_triton`（保留 constexpr） | 数学相同；供翻译/静态 SWA 使用 |
| `reads_are_translated=True` | 原样委托 `build_kv_read_table_packed`（`translated_impl`） | 不改 unified pool；缺 impl 时 raise 而非错发 |
| split wave `num_seq<=32` | `_get_num_kv_splits_i32_32` / `i64_32`，固定 1 warp | 0/负行→0、clamp 后 cast、group fan-out 精确 |
| split int32 守卫 miss | 精确 int64 内核（无窄化） | 12/12 dtype 行 + 22/22 error parity |
| split 静态 / 确定性 tile | 精确 `fill_` / tile 内核（key 含 dtype/schedule_seq/tile） | 27/27 static_det 行 |
| 非 MACA 或其它内核 | 无改动（此卡只覆盖 C550/MACA 元数据路径） | — |

**编译与运行时契约**（内部 C550 26 个特化）：

- baseline wave：regs=38、shared=32B、warps=4、stages=3；candidate 固定 `i32_32`：regs=17、shared=0、warps=1、stages=3；`i64_32` regs=36；固定 64/128/256 i32 regs=18/19/21；kv 2-D regs=41、shared=0、warps=4；全部 0 spill、0 scratch（26 entries，记录 fatbin 哈希与 17 个已加载库路径哈希）。
- 运行时契约 8/8：monkey-patch `Tensor.item/cpu/tolist`、`torch.cuda.synchronize`、`torch.cuda.Stream` 在候选调用期 raise 仍通过；`memory_allocated` 5 次 warm 调用增量 0；graph replay 增量 0；当前 stream 指针前后不变；无 `cat/clone/copy_/transpose/permute/contiguous/.to`。
- 精确性证据：356 行分 13 类（split_production 38、split_dtype 12、split_generalization 73、split_boundaries 84、split_static_det 27、split_error_parity 22、split_contract 2、kv_production 24、kv_boundaries 26、kv_contract 26、kv_dispatch 14、runtime_contract 8）；baseline-vs-golden 0/348 失配、candidate-vs-baseline 0/356（atol=rtol=0）；TP2 模拟（rank-local 输出一致）3/3。
- 与公开 `metadata.py:11-61` 的通用 `get_num_kv_splits_triton(MAX_NUM_SEQ constexpr)`、`kv_indices.py:15-102` 的 `_MIN_TOKENS_PER_BLOCK/_TARGET_PROGRAMS/TOKEN_BLOCK_PARALLEL` 及 `kv_index_translator.py:458-519` 的 1-D 默认发射形成源码级交叉证据；未在公开快照找到的 `split_policy_maca.py` 与 `MetadataGlueGraph` 细节仅来自内部经验稿。

## 源码与实践证据

| 事实 | 公开源码锚点（固定快照） | 内部经验锚点 | 证据级别 |
|---|---|---|---|
| `kv_indices` 常量与 2-D 循环 | `sglang/python/sglang/kernels/ops/kvcache/kv_indices.py:7-102` | `09` §1/§4.1、`SUMMARY` §3.1-3 | 公开源码 + C550 实测 |
| `table_width` 为单行最大宽度 | `sglang/python/sglang/srt/layers/attention/aiter_backend.py:164-164`、`:1967-1973` | `09` §2-1（sum-hint 0.8056x） | 公开源码 + C550 实测 |
| 2-D 发射与阈值 | `sglang/python/sglang/srt/layers/attention/aiter_backend.py:2213-2222` | `09` §4.1 阈值 32768 | 公开源码 + C550 实测 |
| 翻译器默认 1-D 发射 | `sglang/python/sglang/srt/mem_cache/kv_index_translator.py:458-519` | `09` §4.2（非翻译分支） | 公开源码 |
| 序列填充值=1 | `sglang/python/sglang/srt/layers/attention/triton_backend.py:1389-1390`、`flashinfer_backend.py:1327-1328` | `09` §4.1（冻结 1-D） | 公开源码 + C550 实测 |
| decode 缓冲与 mask 尺寸 | `sglang/python/sglang/srt/model_executor/runner/base_runner.py:95-115`、`runner_utils/buffers.py:157-175` | `09` §4.1 | 公开源码 |
| 通用 split 内核分桶 | `sglang/python/sglang/kernels/ops/attention/metadata.py:11-61` | `09` §1/§4.1 | 公开源码 + 同构核对 |
| `torch.cumsum` 链成本 | `sglang/python/sglang/srt/model_executor/forward_batch_info.py:2294-2298` | `09` §2-3/§4.2 | 公开源码 + C550 实测 |
| while/int32/MAX32 消融 | —（MACA 版未在公开快照） | `09` §1/§4.1、`SUMMARY` §3.1-3 | 内部 C550 实测（待复测） |
| poison -17 / workspace 放 inputs | — | `09` §2-3、§4.2 | 内部 C550 实测（待复测） |
| glue graph fail-closed | —（内部 v26 模块） | `09` §2-3/§4.1/§4.2 | 内部 C550 实测（待复测） |

## 陷阱与 Trick 五问

| 问题 | 现象 | 根因 | 修复 / Trick | 验证 |
|---|---|---|---|---|
| hint 到底填什么？ | `kv_long_bs8_32768` wall 0.8056x（49.184→61.904µs） | 把 `seq_lens_sum` 当 `table_width`，多行被过度切块 | 用单行上界 `max(seq_lens)`/`ceil(sum/bs)`；阈值 32768 | 改后 1.328x；hint 扫描表 |
| 短行为何变慢？ | `bs15_8192` 1-D 6.48µs vs 2-D 14.17µs | 2-D 只分摊 copy 循环，短行多 CTA/发射反而贵 | `hint<32768` 或 `nb==1` 保持精确 1-D | `kv_short` 1.3269x |
| 冻结 graph 回放更长输入会漏块吗？ | 担心捕获 1-D/2-D 网格不够长 | 2-D 用跨步循环 + `blk>=num_loop` 早退，长度由 device `num_loop` 动态决定 | 2-D 网格可安全冻结；glue 开启时接受 1-D 收益折损 | graph 56/56；40000→80000/131072 逐位 |
| cold capture 怎么办？ | 捕获期首次编译/分配报错或挂起 | Triton 首次 launch 编译并做 cubin device load | 先 eager warm 精确 key；捕获 miss 在编译前 `RuntimeError`，glue 捕获到后永久 disable 并 eager 回退 | cold_capture 7/7；glue_graph 5/5 |
| 输出 poison 为什么会崩？ | `cudaErrorIllegalAddress` | `kv_indptr` 当输出被填 -17，row0 offset 越界 | workspace 放 `inputs`；只 poison 真输出；保留 tail poison 全缓冲比对 | `kv_indptr` 前导 0 + 356/356 bitwise |

## 未决问题与验证边界

- 本卡所有 C550 微秒/倍率数字来自内部算子优化经验日志（`c550-operator-experience-20261224`），**尚未由本知识仓在物理 C550 上独立复跑验证**；接入生产前需重测 split/kv 设备时间、chain wall 与 graph 回放。
- 公开快照 `sglang@1c1ca8ba` 不含 v26 的 `split_policy_maca.py` 与 `MetadataGlueGraph` 实现；本卡已交叉核对同仓的 `metadata.py` 通用 split 内核、`kv_indices.py` 2-D 内核、`kv_index_translator.py` 1-D 发射、`aiter_backend.py` 的 32768 阈值与单行表宽用法，以及 `seq_len_fill_value=1` 的缓冲填充；v26 私有模块的逐行差异未独立审计。
- 仅覆盖非翻译（plain pool）分支；`reads_are_translated=True`、unified/SWA pool、DCP、TP2 通信与 paged KV 布局未改动，也没有独立上机验证。
- 集成状态未开始：服务端 trace、GSM8K、端到端吞吐与延迟未验证；本卡只声明 standalone 设备/墙钟与正确性证据。
- `SGLANG_ENABLE_METADATA_GLUE_GRAPH=1` 时长行 2-D 加速不生效（冻结 1-D 仍精确）；若部署需要长行收益，应保持 glue 默认 `False` 或为 glue 设计单独的 warm key 策略并重测。
- edge 行（`kv_edge_req_pool_padded` 0.9781x）与生产 floor 0.98 分开统计。
