---
type: Guide
title: mcTlass grouped GEMM 元数据：seg_indptr、weight_indices 与 m_num_tiles_indptr
description: C500/SDK 3.8.2.6 grouped GEMM 的元数据生产与消费：seg_indptr 两种端点约定、weight_indices、m_num_tiles_indptr 前缀和手算、masked mask[g] 对比与静默不写反例。
tags:
- task.implementation
- task.debugging
- task.validation
- task.lookup
- topic.operators
- topic.data_movement
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: wiki-contiguous
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-ex-contiguous-grouped-gemm.md#L1-L550
  locator: wiki/api/mctlass-ex-contiguous-grouped-gemm.md
  role: reference
- key: wiki-masked
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-ex-masked-grouped-gemm.md#L1-L506
  locator: wiki/api/mctlass-ex-masked-grouped-gemm.md
  role: reference
- key: wiki-grouped
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/grouped-gemm.md#L1-L880
  locator: wiki/kernels/grouped-gemm.md
  role: reference
- key: wiki-ex-fused-moe
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-ex-fused-moe.md#L1-L756
  locator: wiki/api/mctlass-ex-fused-moe.md
  role: reference
- key: sdk-env
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md
  role: constraint
- key: sdk-manifest
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/header-manifest.sha256#L1-L653
  locator: sources/sdk/3.8.2.6/header-manifest.sha256
  role: header
aliases:
- mctlass-grouped-metadata
- grouped-metadata
- m_num_tiles_indptr
- seg_indptr
- weight_indices
- mcTlass grouped 元数据
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
constraints:
- Contiguous grouped GEMM is segmented by seg_indptr and is not masked grouped GEMM, MoE mctlassMoeGemm, or the array-of-pointers MacaGemmGrouped API.
- I8 kernel uses batchsize+1 cumulative ends with seg_indptr[0]==0; W8A16 uses batchsize cumulative ends (E entries, no separate leading-zero sentinel, but first endpoint may be 0 when the first segment is empty) and ignores weight_indices (uses batch_id) and m_num_tiles_indptr.
- For I8, m_num_tiles_indptr must be [0]=0 followed by the prefix sum of ceil((seg_indptr[i+1]-seg_indptr[i])/block_size_m), using the same block_size_m returned by get_blocksize_m for the selected kernel; W8A16 does not read m_num_tiles_indptr.
- 'Only five contiguous threadblock shapes have real mainloops: i8 TN 16/32/64/128x128x256 and w8a16 TT 128x128x64; per the old Wiki SDK 3.8.2.6 header record, other shapes compile to empty primary Mma/epilogue and leave C untouched.'
- Masked grouped uses int32 mask[g] row counts (fixed MxNxK per group), not seg_indptr; per the old Wiki record, mask above 38400 rows is silently truncated and mask<=0 returns immediately.
- 'The old Wiki records the 18-argument contiguousGroupedArguments initializer as weight_indices(seg_indptr) (:153). Indexed by branch: I8 reads weight_indices[batch_id], so pointer aliasing would expose seg_indptr[batch_id] (0 for batch 0 under the leading-zero convention, and also for a later batch if the first segment is empty; otherwise cumulative row offsets potentially out of [0,E_B)); W8A16 ignores weight_indices and uses batch_id, so its B selection is unaffected. Use the 15-argument field-wise constructor with a separate weight_indices array.'
claims:
- id: metadata-roles
  kind: code
  section: 四类 grouped 元数据不要混用
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - wiki-contiguous
  - wiki-masked
  - wiki-grouped
  - wiki-ex-fused-moe
  locator: wiki/api/mctlass-ex-contiguous-grouped-gemm.md#L39-L47; wiki/api/mctlass-ex-masked-grouped-gemm.md#L51-L59; wiki/kernels/grouped-gemm.md#L292-L319
  note: contiguous grouped 按 seg_indptr 分段，I8 用 weight_indices 选 B expert（W8A16 用 batch_id 并忽略 weight_indices）；masked grouped 固定每组 MxNxK 并用 int32 mask[g] 限制有效行；MacaGemmGrouped 是 per-problem problem_sizes/指针数组 API，不是 seg_indptr；MoE 用 num_tokens_post_padded/expert_ids 块路由；四者不能互喂。
- id: consumption-offsets
  kind: code
  section: seg_indptr 与 weight_indices 的消费路径
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - wiki-contiguous
  - sdk-env
  locator: wiki/api/mctlass-ex-contiguous-grouped-gemm.md#L193-L273,L293-L372
  note: 旧 Wiki 对 SDK 3.8.2.6 headers 的记录：i8 kernel 以 m_num_tiles_indptr 线性查找 batch_id，再算 m_start=seg_indptr[batch_id]、gemm_M=seg_indptr[batch_id+1]-m_start、batch_B=weight_indices[batch_id]，指针偏移 A+m_start*K、B+batch_B*N*K、C+m_start*N，并要求 K%256==0；w8a16 用 E 个累计端点（首段为空时首项可为 0）、忽略 weight_indices（batch_B=batch_id）且不用 m_num_tiles_indptr，要求 K%64==0；lda/ldb/ldc/ldd 被覆盖为 K,K,N,N，batch_stride 被忽略；uint8 B 被按 int8_t 重解释。18 参构造的 weight_indices 初始化与按索引条件后果另见 constructor-weight-indices claim。
- id: constructor-weight-indices
  kind: code
  section: seg_indptr 与 weight_indices 的消费路径
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - wiki-contiguous
  locator: wiki/api/mctlass-ex-contiguous-grouped-gemm.md#L120-L171,L293-L343
  note: 旧 Wiki 记 18 参 contiguousGroupedArguments 在 :153 写成 weight_indices(seg_indptr)；旧 Wiki 原文附注“selecting expert 0 for every segment”与 I8 按索引读取的消费路径不符，不应作为结论。按旧 Wiki 记录的消费路径：I8（8-bit A/B，TNT）读 batch_B=weight_indices[batch_id]；若字段确与 seg_indptr 指向同一数组，则 seg_indptr=[0,100,350,600] 时 batch_B=0,100,350（通常只有 batch 0 为 0；若首段为空如 [0,0,3,5]，后续 batch 也可为 0；其余为累计行偏移，可能越界 [0,E_B)）；W8A16（16-bit A×8-bit B，TTT）用 batch_B=batch_id，不读 weight_indices，因此该字段对 W8A16 的 B 选择无影响。旧 Wiki 未保留字段类型及是否指针别名，实际字段类型与运行结果暂不推断；规避为使用 15 参逐字段构造并传独立 weight_indices。
- id: mn-tiles-production
  kind: code
  section: m_num_tiles_indptr 的生产与手算实例
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - wiki-contiguous
  locator: wiki/api/mctlass-ex-contiguous-grouped-gemm.md#L139-L192,L274-L292
  note: get_blocksize_m 对不支持组合返回 -1，gemm_m=M/batchsize（batchsize==0 除零），i8 选择 <=16→16、<=32→32、<=64 且 K<4096→64、否则 128，w8a16 恒 128；compute_m_num_tiles_indptr 单线程生成 [0]=0 后接 ceil(seg 长度/block_size_m) 前缀和（供 I8 消费，W8A16 不读取）；手算 E=3、M=600、K=256、seg=[0,100,350,600] 得 block=128、tiles=[0,1,3,5]、grid_x=ceil(600/128)+2=7，5 个有效 tile 后 bidy=5,6 提前返回。
- id: counterexamples
  kind: code
  section: 反例：块大小、端点约定与空组
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - wiki-contiguous
  - wiki-masked
  locator: wiki/api/mctlass-ex-contiguous-grouped-gemm.md#L274-L372; wiki/api/mctlass-ex-masked-grouped-gemm.md#L292-L343
  note: 以旧 Wiki 记录的手算参数 seg=[0,100,350,600] 反算：若 m_num_tiles 用 block=64 得 [0,2,6,10] 而 grid_x=7，最后一段只启动 1/4 tiles 导致尾行未写；若用 block=256 得 [0,1,2,3]，每段只算首个 128 行 tile、漏掉后半段；W8A16 误喂 i8 的 [0,100,350,600] 四元素表会把 batch0 算成空、整体前移并丢掉最后一段；旧 Wiki 记录的 masked 路径中 mask>38400 被 60 个 640 行 chunk 截断，mask<=0 立即返回。
- id: masked-and-moe-contrast
  kind: doc
  section: masked grouped 与 MoE 的元数据对比
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - wiki-masked
  - wiki-ex-fused-moe
  - wiki-grouped
  locator: wiki/api/mctlass-ex-masked-grouped-gemm.md#L173-L262; wiki/api/mctlass-ex-fused-moe.md#L405-L452
  note: masked 只有 i8 TN 128x128x256 有真实 mainloop，其他 shape/layout/dtype 为空 primary 不写；grid.y 固定 5（640/128），每轮 640 行共 60 个展开重复（上限 38400 行），Python 不支持组合返回 None；MoE 用 expert_ids/num_tokens_post_padded，-1 只允许 padding 或 filter_expert 处理时出现；两者都不使用 seg_indptr。
---
# mcTlass grouped GEMM 元数据：seg_indptr、weight_indices 与 m_num_tiles_indptr

grouped GEMM 的元数据错误常表现为编译/启动成功，但部分行没写、行被重复写到别的段、或选错 B expert。本页只讲元数据怎么生产、kernel 怎么消费以及可手算反例；接口选取与静默排查见 [接口选取、构建版本与特化核验](interface-selection-build.md) 和 [成功却输出没变与精度检查](success-but-wrong-output.md)。

## 四类 grouped 元数据不要混用

| 形态 | 分组元数据 | 张量约定 | 入口 |
|---|---|---|---|
| Contiguous grouped | `seg_indptr` 分段 + `weight_indices[e]` 选 B expert（I8；W8A16 忽略并用 `batch_id`）+ `m_num_tiles_indptr` 调度前缀（I8；W8A16 不读取） | A `(M_total,K)` 按行拼接、C `(M_total,N)`、B 按 expert 存 `(E_B,N,K)` | `mctlassContiguousGroupedGemm` / Python `ContinuousGroupedGEMM` |
| Masked grouped | `int32 mask[g]` 为第 g 组有效行数（每组固定 `M×N×K`） | A `(n_group,M,K)`、B `(n_group,N,K)`、C `(n_group,M,N)` | `MCTlassEx.MaskedGroupedGEMM` / `MacaMaskedGroupedGemm` |
| Array-of-pointers `MacaGemmGrouped` | 每个 problem 一组 `problem_sizes` 与独立指针数组，`problem_count` 个 | 单组 dense 也可用 `problem_count=1` 表达 | `device::MacaGemmGrouped`（见 [dense 示例](../apis/mctlass-example-dense-gemm.md)） |
| MoE fused | `num_tokens_post_padded` + `expert_ids` 描述计算块与路由 | top-k 路由后的 token 排列 | `mctlassMoeGemm` / `FusedMoeGEMM` |

`seg_indptr`、`mask[g]`、`problem_sizes`、`expert_ids` 互不兼容；把一种表传给另一种入口通常不会报错，而是静默写下错的行或漏写。

## seg_indptr 与 weight_indices 的消费路径

### I8 kernel（A/B int8，TNT）

- `seg_indptr` 长度为 `E+1`，是累计结束行且 `seg_indptr[0]==0`；后续允许相邻相等（空段）；`batchsize=E`。
- 对每个 block：
  1. 线性查找 `batch_id = first i in [0,E) with bidy < m_num_tiles_indptr[i+1]`；找不到直接 `return`。
  2. `if (batch_id > 0) bidy -= m_num_tiles_indptr[batch_id]`；`m_start = seg_indptr[batch_id]`；`gemm_M = seg_indptr[batch_id+1] - m_start`；`batch_B = weight_indices[batch_id]`。
  3. 指针偏移：`ptr_A += m_start * K`，`ptr_B += batch_B * N * K`，`ptr_C += m_start * N`。
- 要求 `K % 256 == 0`；`lda/ldb/ldc/ldd` 被覆盖为 `K,K,N,N`，`batch_stride_A..D` 被忽略；自定义 stride 不会生效。

### W8A16 kernel（bf16 A × int8 B，TTT）

- `seg_indptr` 长度为 `E`，是各段累计结束行，**没有单独的前导 0 哨兵**；首段为空时首项也可为 0。`m_start = batch_id==0 ? 0 : seg_indptr[batch_id-1]`，`gemm_M = seg_indptr[batch_id] - m_start`。
- `batch_B = batch_id`，**忽略 `weight_indices`**；`m_num_tiles_indptr` 也不被读取，kernel 自己从 `seg_indptr` 重算 tile。
- 要求 `K % 64 == 0`；`uint8` B 会被按 `int8_t` 重解释，>127 的权重符号错误；默认构造时 w8a16 epilogue 会解引用默认空 `bias`。

### 共同陷阱

- `NormalScale` 在该 SDK 中是死参数；`contiguousGroupedArguments` 的 18 参构造函数在旧 Wiki `:153` 的记录为 `weight_indices(seg_indptr)`，不能简写成“所有段都选 expert 0”。旧 Wiki 未保留字段类型，以下只是按 I8/W8A16 消费路径的条件展开，不把字段别名或具体运行结果当作已证事实：
  - **I8（8-bit A/B，TNT）**：kernel 读 `batch_B = weight_indices[batch_id]`。若 `weight_indices` 与 `seg_indptr` 共用起点，则 `batch_B = seg_indptr[batch_id]`；以 `seg_indptr=[0,100,350,600]` 为例，三段依次为 `0, 100, 350`——通常只有 batch 0 因前导 0 得到 0，batch 1/2 得到累计行数，通常超出 `[0,E_B)`，会选错或越界读 B；若首段为空（如 `[0,0,3,5]`），后续 batch 也可读到 0。原文“全选 expert 0”的附注与逐项下标不符。
  - **W8A16（16-bit A × 8-bit B，TTT）**：kernel 用 `batch_B = batch_id`，不读 `weight_indices`，因此该字段对 W8A16 的 B 选择没有影响；它仍使用自己的 E 项累计端点约定（首段为空时首项可为 0），并忽略 `m_num_tiles_indptr`。
  - 规避：使用逐字段的 15 参构造并传独立的 `weight_indices`；I8 逐项校验 `weight_indices[e] ∈ [0,E_B)`。
- 按旧 Wiki 对 SDK 3.8.2.6 headers 的记录，只有五种 threadblock shape 有真实 mainloop：`i8 TN 16/32/64/128 × 128 × 256` 与 `w8a16 TT 128×128×64`；其他实例化编译到空 primary Mma + 空 epilogue，C 不被写入。该结论来自旧 Wiki 头审计记录。
- 按旧 Wiki 记录，不支持的 dtype/layout 会由 frontend 返回错误状态而非 trap；`get_blocksize_m` 返回 `-1`。旧 Wiki 记录的 mcoplib 包装器不调用 `can_implement` 且丢弃返回 `Status`，调用方需自行检查 `-1`。
- Python `ContinuousGroupedGEMM` 的 `self.config` 只在 `get_blocksize_m` 内创建；先调 `__call__` 或 `compute_m_num_tiles_indptr` 会 `AttributeError`（旧 Wiki 记录）。

## m_num_tiles_indptr 的生产与手算实例

生产规则（SDK 3.8.2.6 frontend 记录）：

1. `block_size_m = get_blocksize_m(batchsize, M, N, K)`：
   - 不支持的类型/布局组合返回 `-1`；`batchsize==0` 会在 `M / batchsize` 除零。
   - `gemm_m = M / batchsize`（整数除法，`M` 是总行数）。
   - i8 selector：`gemm_m <= 16` → 16；`<= 32` → 32；`<= 64 && K < 4096` → 64；否则 128。W8A16 恒为 128。
2. `compute_m_num_tiles_indptr`（单线程 helper）按同一 `block_size_m` 生成：
   `m_num_tiles_indptr[0] = 0`，`m_num_tiles_indptr[i+1] = m_num_tiles_indptr[i] + ceil((seg_indptr[i+1] - seg_indptr[i]) / block_size_m)`。
3. 该数组必须与所选 kernel 的 `block_size_m` 一致；helper 的启动不会替调用方检查 selector。

**手算实例**：int8 TN，`E=3`、`M=600`、`N=512`、`K=256`、`seg_indptr=[0, 100, 350, 600]`（三段行数 100、250、250）。

```text
gemm_m = 600 / 3 = 200 > 64  ->  block_size_m = 128  (选中 i8 TN 128x128x256, TileM=128)
各段 tiles = ceil(100/128)=1, ceil(250/128)=2, ceil(250/128)=2
m_num_tiles_indptr = [0, 1, 3, 5]
grid_x = ceil(M/TileM) + batchsize - 1 = ceil(600/128) + 2 = 5 + 2 = 7
grid_y = ceil(N/128) = 4, grid_z = 1
```

映射核对（旧 Wiki 记录 `bidy = blockIdx.x` 为 M tile 轴、`bidx = blockIdx.y` 为 N tile 轴）：

| bidy | 命中 batch | 段内 tile | m_start | gemm_M | 备注 |
|---:|---:|---:|---:|---:|---|
| 0 | 0 | 0 | 0 | 100 | 第 0 行起，100 行 |
| 1, 2 | 1 | 0, 1 | 100 | 250 | 行 100..349 |
| 3, 4 | 2 | 0, 1 | 350 | 250 | 行 350..599 |
| 5, 6 | 无 | — | — | — | 查不到 `batch_id`，提前返回 |

校验：有效 tile 总数 `1+2+2=5`，grid 提供 7 个 M-block，恰好多出 2 个早退 block；`sum ceil(rows_i/T) <= ceil(M/T)+E-1` 在此为 `5 <= 7`。若 `weight_indices=[2,0,1]`，三段分别使用 B 的 expert 2、0、1。

## 反例：块大小、端点约定与空组

### 块大小不一致（同一组数据）

同一 `seg_indptr=[0,100,350,600]`、kernel 仍选中 128×128×256（`grid_x=7`）：

- **用 block=64 算 tiles**（高估）：`ceil(100/64)=2`、`ceil(250/64)=4`、`ceil(250/64)=4` → `[0,2,6,10]`。launch 只有 `bidy=0..6`：batch 0 占 `bidy 0,1`（第二个 tile 超出仅 100 行的段）、batch 1 占 `bidy 2..5`、batch 2 只拿到 `bidy=6` 的 1 个 tile；batch 2 本应 2 个 tile（`gemm_M=250`，tile 0 覆盖段内行 0..127，tile 1 覆盖 128..249），因此全局行 478..599 不会被写入，输出保持哨兵。
- **用 block=256 算 tiles**（低估）：`ceil(100/256)=1`、`ceil(250/256)=1`、`ceil(250/256)=1` → `[0,1,2,3]`。`bidy=0,1,2` 各给三段 1 个 tile，`bidy=3..6` 早退；每段只算前 128 行，batch 1 的段内行 128..249（全局 228..349）与 batch 2 的段内行 128..249（全局 478..599）漏写。

结论：`m_num_tiles_indptr` 必须用与 kernel 相同的 `block_size_m`，不能用过期的硬编码 64/256，也不能只按 `M/TileM` 猜前缀。

### seg_indptr 端点约定混用

`E=3`、同样三段 100/250/250：

- I8 表：`[0, 100, 350, 600]`（4 项）。
- W8A16 表：`[100, 350, 600]`（3 项；若首段为空，首项也可为 0，如 `[0, 350, 600]`）。

把 I8 表误喂给 W8A16（按 3 项、累计结束解释）：

```text
batch 0: m_start=0,              gemm_M = seg[0]-0 = 0      -> 空
batch 1: m_start=seg[0]=0,       gemm_M = seg[1]-0 = 100    -> 行 0..99，用 B expert batch_id=1
batch 2: m_start=seg[1]=100,     gemm_M = seg[2]-seg[1]=250 -> 行 100..349，用 B expert batch_id=2
最后一段（全局行 350..599）被丢弃。
```

因为 W8A16 忽略 `weight_indices` 而直接用 `batch_id`，错位不仅漏最后一段，还会让前两段用错 expert。反过来把 E 项表喂给 I8 kernel 会读到 `seg_indptr[batch_id+1]` 越界项且 `seg_indptr[0]!=0` 使基址偏移。

### 空组与边界

- 端点定义允许空段：I8 的 `seg_indptr` 可出现相邻相等（如 `[0,0,3,5]` 表示首段 0 行），W8A16 的 E 项累计端点也可首项为 0（如 `[0,3,5]`）。因此 W8A16 预检不能把“首项非 0”当作条件；`m_num_tiles_indptr` 中空段贡献 `ceil(0/block)=0`，前缀可出现重复值。这些只是长度、端点与手算规则，不等于空段 kernel 的运行行为。
- 固定旧 Wiki 未给出 `seg_indptr=[0,3,3,5]` 等局部空组的运行记录，本页不推断空段是否无操作、是否跳过或如何写 C；实际运行行为不在本页结论范围（见[适用范围](#适用范围)）。`M=0` 提前返回只出现在 SGLang W4A8 wrapper 参数检查之后，不是 SDK 保证；`batchsize==0` 会在 `get_blocksize_m` 除零。

## masked grouped 与 MoE 的元数据对比

以下均为旧 Wiki 对 SDK 3.8.2.6 headers / mctlassEx 0.1.1 的固定记录，不是重新读取 SDK header 或运行结果，也不移植到其他 SDK/公开树。

- **Masked**：`mask[g]` 是 `int32` 有效行数，不是 `seg_indptr`；A/B/C 按 `n_group` 维堆叠，固定每组 `M×N×K`。旧 Wiki 记录的 kernel 中 `total_block_m=640`、转置后 launch `grid.y` 固定为 `ceil(640/128)=5`，每轮 640 行、共 `10 + 5×10 = 60` 个展开重复，所以记录中 `mask > 60×640 = 38400` 的行会被静默截断；`mask <= 0` 的组立即返回且不写 C。手算示例 `M=128, n_group=3, mask=[5,128,0]`：按记录的 `bidy > mask_value / 128` 早退条件，group 2 不写；group 0 只有 `bidy=0` 的 128 行 tile 执行，最终只存有效行 0..4（`row < row_limit`）。
- **Masked 特化限制**：按旧 Wiki 记录，只有 `i8 TN 128×128×256` 有真实 mainloop（A RowMajor、B ColumnMajor、C RowMajor bf16）；其他 shape/layout/dtype 选中空 primary Mma，编译通过但不写 C。记录的 Python 包装器对不支持 dtype 组合 `return None`；blockwise 还要求 C 是 bf16 且提供 `scale_a`/`scale_b` 键，否则 `None` 或 `KeyError`。`n_group` 如何从张量形状推导到 pybind 不在本页结论范围。
- **MoE**：按旧 Wiki 记录，`mctlassMoeGemm` / `FusedMoeGEMM` 使用 `num_tokens_post_padded` 与 `expert_ids` 描述有效计算块；`expert_ids` 中的 `-1` 只允许出现在 padding 或启用 `filter_expert` 处理时。它既不是 `seg_indptr` 分段的 contiguous grouped，也不是 `mask[g]` 的 masked grouped。
- 细节与消费者边界见 [contiguous grouped API 卡](../apis/contiguous-grouped-gemm.md)、[masked grouped API 卡](../apis/mctlass-ex-masked-grouped-gemm.md)、[fused MoE API 卡](../apis/mctlass-ex-fused-moe.md) 与 [grouped-gemm 算子卡](../../shared/operators/grouped-gemm.md)。

## 检查清单与停止条件

1. 启动前按所选 kernel 分支打印并断言：
   - 公共：`seg_indptr` 单调不减（允许相等，表示空段）；末项等于传入的总 `M`（I8 为 `seg_indptr[E]`，W8A16 为 `seg_indptr[E-1]`）；首段为空时累计端点也可为 0。
   - I8：`seg_indptr` 长度 `E+1` 且 `[0]==0`；`weight_indices` 长度 `E` 且每项落在 `[0,E_B)`；`m_num_tiles_indptr[0]==0`，末项与按所选 `block_size_m` 手算的前缀和一致（空段贡献 `ceil(0/block)=0`，前缀可重复）。
   - W8A16：`seg_indptr` 长度 `E`（累计端点，无单独前导哨兵；首段为空时首项可为 0）；kernel 忽略 `weight_indices` 与 `m_num_tiles_indptr`，不要套用 I8 对这两个数组的长度/前缀要求。
2. 核对 selector 输入：dtype pair、layout pair（i8 仅 TNT、w8a16 仅 TTT）、`batchsize>=1`、`M/batchsize` 与 `K`；若 `get_blocksize_m` 返回 `-1` 立即停止，不启动。
3. 核对对齐：i8 `K%256==0`，w8a16 `K%64==0`；不要传自定义 `lda/ldb/ldc/ldd` 期望生效。
4. 预填 C/D 哨兵并全量对比参考，尤其检查尾段与段边界行；方法见 [成功却输出没变与精度检查](success-but-wrong-output.md)。
5. 停止条件：`seg_indptr` 约定与所选 kernel 不匹配、I8 的 `m_num_tiles_indptr` 与 `block_size_m` 不一致、把 I8 端点表误喂 W8A16 或对 W8A16 套用 `weight_indices`/`m_num_tiles_indptr` 要求、dtype/pack 规则未确认、或只有 `Status` 成功而没有数值证据时，停止推断并先核对来源与元数据。

## 适用范围

- 覆盖范围：固定旧 Wiki 对 SDK 3.8.2.6 headers 与 `mctlassEx 0.1.1` wheel 的 grouped 元数据记录，以及基于这些记录的 `seg_indptr` 长度/端点、`weight_indices` 消费分支、`m_num_tiles_indptr` 前缀和与本页手算实例。
- 不在覆盖内：SDK 3.8.2.6 专有 headers 与 `libmctlassEx.so` 未随仓分发，行级细节来自旧 Wiki 与 header manifest；公开 `3d125cdd` 没有 `frontend_op/`、`mctlassEx/` 与 Maca grouped 文件，不能当 SDK 源码副本；固定旧 Wiki 无该 API 的 C500/C550 数值运行记录，本页数值均为手算或契约推导，不提供硬件正确性/性能结论。
- 暂不推断（不作为结论）：局部空组 `seg_indptr=[0,3,3,5]` 等实际运行行为；SGLang W4A8 的 `quint4x2` pack 规则与 SDK 静态类型规则的冲突；masked pybind 对 `n_group`/scale 张量的映射；18 参构造 `weight_indices(seg_indptr)` 的字段类型及是否指针别名（需真实 SDK header）。mcoplib 的 C++ 消费者在固定 HEAD 为 source-only（target 已移除），SGLang 为源码级 Python 消费者；C550 未验证。
