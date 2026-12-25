---
type: API
title: MCTlassEx contiguous grouped GEMM API
description: MCTlassEx contiguous grouped GEMM 接口约束：seg_indptr 分段、m_num_tiles_indptr、仅五种 threadblock shape 有真实 mainloop、未支持/空组边界；对照 SDK 3.8.2.6 header manifest 与本地 mcoplib/SGLang 源码。
tags:
- task.implementation
- task.lookup
- topic.operators
- topic.quantization
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-21'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-ex-contiguous-grouped-gemm.md#L1-L550
  locator: wiki/api/mctlass-ex-contiguous-grouped-gemm.md
  role: reference
- key: sg-cr1-kernels
  snapshot: sglang-metax-5e6ce8f9
  resource: https://github.com/MetaX-MACA/sglang/blob/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e/python/sglang/kernels/ops/moe/ep_moe_kernels.py#L3041-L3074
  locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py:3041-3074
  role: reference
- key: sdk-header-manifest
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/header-manifest.sha256#L1-L653
  locator: sources/sdk/3.8.2.6/header-manifest.sha256
  role: header
- key: local-mcoplib-grouped
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu#L1-L80
  locator: op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu
  role: implementation
- key: local-sglang-ep-moe
  snapshot: kernel-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/moe/ep_moe_kernels.py#L1-L3340
  locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py
  role: implementation
- key: sdk-maca-3-8-2-6
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md
  role: constraint
aliases:
- api-mctlass-ex-contiguous-grouped-gemm
- ContinuousGroupedGEMM
- mctlass_contiguous_group_gemm
- mctlassContiguousGroupedGemm
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
constraints:
- 'Problem is segmented by seg_indptr: the I8 kernel uses batchsize+1 cumulative ends with seg_indptr[0]==0; the bf16 x int8 W8A16 specialization instead uses batchsize entries (cumulative ends, no leading zero).'
- Only the I8 kernel uses weight_indices[e] to select the B expert of segment e; the W8A16 specialization ignores weight_indices and uses batch_id.
- m_num_tiles_indptr must be [0]=0 then the prefix sum of ceil((seg_indptr[i+1]-seg_indptr[i])/block_size_m), computed with the same block_size_m as the selected kernel (m_num_tiles_indptr helper).
- get_blocksize_m returns -1 for unsupported dtype/layout; it computes gemm_m = M/batchsize, so batchsize==0 divides by zero.
- 'Only five threadblock shapes have a real mainloop: i8 TN 16/32/64/128 x128x256 and w8a16 TT 128x128x64. Any other instantiation compiles to the empty primary Mma and empty epilogue, so C is untouched.'
- lda/ldb/ldc/ldd in Arguments are overwritten with K,K,N,N by run_w8a8/run_w8a16; custom strides are silently ignored.
- A uint8 B operand is reinterpreted as int8_t by run_w8a16; weight values above 127 are read with the wrong sign.
- NormalScale is dead in this SDK (declared '(not use now)' at :35); only FuseScale changes behavior.
- The 18-argument contiguousGroupedArguments constructor initializes weight_indices from seg_indptr (:153); use the 15-argument field-wise constructor.
- 'Index-level consequence differs by branch: I8 reads weight_indices[batch_id], so pointer aliasing seg_indptr would expose seg_indptr[batch_id] (0 only for batch 0 by the leading-zero convention; cumulative row offsets for later batches, potentially out of [0,E_B)); W8A16 ignores weight_indices and uses batch_id. The old Wiki note "expert 0 for every segment" is not supported by this index derivation; field type still needs SDK header check.'
- Python ContinuousGroupedGEMM builds self.config only inside get_blocksize_m; calling __call__ or compute_m_num_tiles_indptr first raises AttributeError.
- 'Consumer (mcoplib `39511c53`): `grouped_gemm_mctlass_int8_cuda.cu:33-43` instantiates the i8 TNT config and launches at :78. The .cu fixes no CTA; `gemm_i8_tnt_kernel_selector` picks 16/32/64/128x128x256 at run time. The frontend passes `Stages=4` and AlignmentA/B=16 as template arguments; each per-shape threadblock shadows the stage count (2/2/2/4, w8a16 1).'
- The consumer exports `get_blocksize_m`, which returns -1 on an unsupported pair; pybind passes that through. The launcher never calls `can_implement` and discards the returned `Status`.
- Both mcoplib mctlass targets were removed in `f325795`. At `04c43a8` they were registered (`setup.py:632-636`, `CMakeLists.txt:608-666`) but added neither `$MACA_PATH/include` nor `mctlassEx`, unlike `sgl_kernel`.
- 'Consumer reachability (SGLang `5e6ce8f9`): `ContinuousGroupedGEMM` is live in `ep_moe_kernels.grouped_gemm_triton`. The W4A8 branch (`ep_moe_kernels.py:3041-3073`) is not env-gated; the INT8 branch (`:3083-3097`) is gated by `ENABLE_MACA_SGLANG_GROUPED_GEMM_MCTLASS_INT8` (default 1). Both call `get_blocksize_m` -> `compute_m_num_tiles_indptr` -> `gemm([M,N,K], A, B, C, scale_a, scale_b, None, seg_indptr, weight_indices, m_num_tiles_indptr)`.'
- 'The SGLang W4A8 branch feeds a `quint4x2` B whose last dim is K/2 while the call names K as the activation K. This contradicts the SDK `get_gemm_compute_type` rule (static, type-only: bf16 x {int8,uint8}; no 4-bit flavor). Whether the deployed wheel frontend handles pack factor outside the SDK header is inferred/open.'
claims:
- id: m0-early-return
  kind: code
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - sg-cr1-kernels
  - local-sglang-ep-moe
  locator: 'python/sglang/kernels/ops/moe/ep_moe_kernels.py#L2981-L3007 (dab23465) / #L3041-L3074 (5e6ce8f9)'
  note: M==0 提前返回只出现在 SGLang W4A8 wrapper 参数检查之后（本地 dab23465 ep_moe_kernels.py:2981-3007；cr1 5e6ce8f9:3041-3074 为 remote verified）；不是 MCTlass SDK 保证；batchsize==0 会在 get_blocksize_m 除零，局部空组 seg_indptr=[0,3,3,5] 仍待验证。
- id: unsupported-blocksize
  kind: code
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
    sdk: 3.8.2.6
  evidence:
  - wiki
  - sdk-header-manifest
  - sdk-maca-3-8-2-6
  locator: wiki/api/mctlass-ex-contiguous-grouped-gemm.md#L84-L138
  note: get_blocksize_m 对不支持组合返回 -1；launcher 不调用 can_implement 且丢弃 Status；run_w8a8/run_w8a16 末尾缺 return；lda/ldb/ldc/ldd 被覆盖为 K,K,N,N，uint8 B 在 W8A16 被按 int8_t 重解释。SDK 源码未离线提供，凭旧 Wiki 固定记录与 header manifest。
- id: base-template-boundary
  kind: code
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
    sdk: 3.8.2.6
  evidence:
  - wiki
  - sdk-header-manifest
  locator: wiki/api/mctlass-ex-contiguous-grouped-gemm.md#L84-L138
  note: 仅五种 threadblock shape 有真实 mainloop（i8 TN 16/32/64/128x128x256 与 w8a16 TT 128x128x64）；其他实例化为空 primary Mma/epilogue，C 不被写。header manifest 中的 frontend_op/mctlass_contiguous_grouped_gemm.h 存在，但内容仅旧 Wiki 记录。
- id: manifest-public-match
  kind: doc
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
    sdk: 3.8.2.6
  evidence:
  - wiki
  - sdk-header-manifest
  locator: sources/sdk/3.8.2.6/header-manifest.sha256
  note: 固定 SDK 3.8.2.6 header manifest 653 项（652 mctlass + 1 mctlassEx）；public mcTlass 3d125cdd 共 396 headers，全部有对应 manifest 路径且 348 byte-identical / 48 differ；mctlassEx.h 在 manifest 但 public 无 mctlassEx/。
- id: local-consumer-check
  kind: code
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
    framework: sglang
    branch: v0522
    commit: dab234654b0630d30c7041d0239154188b20c35c
  evidence:
  - local-mcoplib-grouped
  - local-sglang-ep-moe
  - wiki
  locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py#L2981-L3050 (dab23465)
  note: 本地核对 mcoplib 39511c53:op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu（sha256 75e005ed... 与变体一致；target 已被 f325795 移除）与 SGLang dab23465 ep_moe_kernels.py:2981-3050 的 W4A8/INT8 分支调用；未运行或测性能。
---
# MCTlassEx contiguous grouped GEMM API

> **文档版本范围**：SDK 3.8.2.6 / mctlassEx 0.1.1 的固定旧 Wiki 记录（2026-11-30；SDK 专有 headers 与闭源库未随仓分发）；public mcTlass 2.20.2（3d125cdd）无 `frontend_op/` 与 `mctlassEx/`，不是本 API 源码。平台登记 c500/c550，但没有 C500/C550 数值运行记录（C550 为 family-inherited）；本地消费者核对 mcoplib 39511c53 与 SGLang dab23465，旧 Wiki 的 SGLang cr1 5e6ce8f9 仅为远端记录。路径缩写：`F/` = SDK `include/mctlass/frontend_op/`，`PY/` = wheel `mctlassEx/`。

## 调用契约速查

| 符号 / 入口 | 参数 / 形状 | 返回与限制 | 出处 |
|---|---|---|---|
| `mctlassContiguousGroupedGemm<ElementA,LayoutA,ElementB,LayoutB,ElementC,LayoutC,ElementCompute,ArchTag=Sm80,FuseScale=ScaleAvBv,NormalScale=Nothing>`（`mctlass_ex.h` 包含） | `Arguments{mode=kGroupedContiguous, epilogueParams{scale_a,scale_b,bias}, quantscaleParams{pack_factor,group_size,scale_b_quant}, contiguousGroupedArguments{ptr_A/B/C/D, seg_indptr, weight_indices, m_num_tiles_indptr, batchsize, M, N, K, batch_stride_A..D, lda..ldd}}`；I8 TNT：A `(M_total,K)` int8 RowMajor、B `(E_B,N,K)` int8 ColumnMajor、C `(M_total,N)` bf16 RowMajor；W8A16 TTT：A bf16 × B int8，C bf16（旧 Wiki 记录 B 实际按 N-contiguous/K-strided 读） | `operator()` 返回 `Status`（不支持 dtype 返回 `kErrorInvalidDataType`；不支持 layout 返回 `kErrorInvalidProblem`）；`update()` 为恒 `kSuccess` 空操作；`NormalScale` 死参数；18 参 `contiguousGroupedArguments` 构造有缺陷（应使用 15 参 field-wise；若 `weight_indices` 别名 `seg_indptr`，I8 按 `weight_indices[batch_id]` 读到累计行偏移而非每段 0，W8A16 不读它）；`lda..ldd` 被覆写为 K,K,N,N，`batch_stride_*` 被忽略；仅五种 threadblock shape 有真实 mainloop，其余编译为空 primary Mma/epilogue、不写 C | 旧 Wiki L48-L83、L274-L372（SDK header `F/mctlass_contiguous_grouped_gemm.h:16-192,618-632`） |
| `get_blocksize_m(batchsize, M, N, K)` / `compute_m_num_tiles_indptr(...)` | 输入 `batchsize=E`、总行 `M`、`N`、`K`、`seg_indptr`（I8 为 E+1 项且 `[0]==0`；W8A16 为 E 项累计端点）、`block_size_m` | `get_blocksize_m` 返回 16/32/64/128 或 `-1`（I8 按 `floor(M/batchsize)` 及 `K<4096` 分支；W8A16 恒 128）；`batchsize==0` 除零；helper 单线程写 `m_num_tiles_indptr[0]=0` 及 `ceil(seg_len/block)` 前缀和，必须与所选 kernel 的 `block_size_m` 相同 | 旧 Wiki L139-L192（SDK header `F/mctlass_contiguous_grouped_gemm.h:330-362`、`F/utils_device_kernel.hpp:3-17`） |
| Python `ContinuousGroupedGEMM` | 调用序列 `get_blocksize_m(...)` → `compute_m_num_tiles_indptr(...)` → `gemm([M,N,K], A, B, C, scale_a, scale_b, None, seg_indptr, weight_indices, m_num_tiles_indptr)`；SGLang W4A8/INT8 分支沿用该顺序 | 固定记录未给 Python 返回值；`self.config` 只在 `get_blocksize_m` 中创建，先调 `__call__`/`compute_m_num_tiles_indptr` 会 `AttributeError`；`use_fp8` 不读取；`is_blockwise` + 非 bf16 C 返回 `None`，+ bf16 走 fp8 符号且不校验 A/B dtype；`quint4x2` 与 SDK 静态类型规则冲突未决 | 旧 Wiki L346-L360、L415-L456 |
| `grouped_gemm_mctlass_kernel_int8`（mcoplib 消费者） | 传入 `a,b,c,batch_size,m,n,k,seg_indptr,weight_indices,m_num_tiles_indptr,scale_a,scale_b`，实例化 I8 TNT、`Stages=4`、Alignment 16；`get_blocksize_m` 透传 | 包装器不调用 `can_implement` 且丢弃 `Status`；mcoplib target 已被 `f325795` 移除（source-only）；SGLang `5e6ce8f9` W4A8 无 env gate、INT8 默认开 | 旧 Wiki L373-L456；本地 `op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu`（39511c53） |

## 核心结论

- MCTlassEx contiguous grouped GEMM 按 `seg_indptr` 分段：I8 kernel 使用 `batchsize+1` 个累计端点且 `seg_indptr[0]==0`；bf16×int8 W8A16 特化使用 `batchsize` 个累计端点（无前导 0），二者不能混用。
- I8 kernel 用 `weight_indices[e]`（按 `batch_id` 读取）选择第 e 段的 B expert；W8A16 特化不读取它而使用 `batch_id`；`m_num_tiles_indptr` 必须 `[0]=0` 后接按所选 kernel 的 `block_size_m` 计算的 `ceil((seg_indptr[i+1]-seg_indptr[i])/block_size_m)` 前缀和。
- SDK 3.8.2.6 头文件只有五种 threadblock shape 有真实 mainloop：i8 TN 16/32/64/128 ×128×256 与 w8a16 TT 128×128×64；其他实例化编译为空 primary Mma/epilogue，C 不被写入（静默无结果）。
- `get_blocksize_m` 对不支持 dtype/layout 返回 -1 且 `M/batchsize` 在 `batchsize==0` 时除零；`lda/ldb/ldc/ldd` 会被 `run_w8a8/run_w8a16` 覆盖为 K,K,N,N，自定义 stride 被静默忽略；uint8 B 被 W8A16 当 int8_t 重解释（>127 符号错误）。
- 本地固定源码核对：mcoplib `39511c53` 的 `op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu` 存在且 sha256 与变体一致，但该 mctlass target 已被 `f325795` 移除（source-only）；SGLang `dab23465`（v0522）`ep_moe_kernels.py` 仍调用 `ContinuousGroupedGEMM`（W4A8 分支无环境变量门控，INT8 分支受 `ENABLE_MACA_SGLANG_GROUPED_GEMM_MCTLASS_INT8` 控制），旧 Wiki 记录的 cr1 `5e6ce8f9` 为 remote-only 证据。

## 适用条件与反例

- 空组/空 batch：M=0 提前返回仅发生在 SGLang W4A8 wrapper 参数检查之后，不是 MCTlass SDK 保证；`batchsize==0` 会在 SDK `get_blocksize_m` 除零，`seg_indptr=[0,3,3,5]` 的局部空组边界仍待上机确认（empty_group_policy pending）。
- 不要把 SGLang W4A8 的 `quint4x2` B（最后一维 K/2）与 SDK `get_gemm_compute_type` 的静态类型规则（bf16×{int8,uint8}，无 4-bit flavor）混为一项；是否需要额外 pack factor 处理仍属推断/未决。
- 只有五种 threadblock shape 可用；其它 shape 不是“较慢”，而是空 mainloop 不写 C，必须按返回值/结果检查而不能只看编译成功。
- C550 包范围按同 XCORE 1.0 family-inherited，无 C550 测试；`M=0` 返回不能证明设备后端、正确性或性能。

## 契约与变体核对

- 本卡无 contracts/variants 条目；接口/版本范围见核心结论与证据边界，历史行级引用见下方固定旧 Wiki 技术参考。

## 证据与验证边界

- SDK 3.8.2.6 固定 header manifest 共 653 项（652 mctlass + 1 mctlassEx）；`frontend_op/mctlass_contiguous_grouped_gemm.h` 等 SDK 文件在 manifest 中，但专有 headers 未随仓分发，只能核对存在性与 hash，不能离线重读内容；行级语义引用旧 Wiki 固定快照 `wiki/api/mctlass-ex-contiguous-grouped-gemm.md` 的 2026-11-30 记录。
- 本地 public mcTlass `3d125cdd`（分支 2.20.2）无 frontend_op/mctlassEx 文件，不能当作 SDK 源码副本。
- 本地 mcoplib `39511c53:op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu`（80 行，sha256 75e005ed...23622）与 SGLang `dab23465` ep_moe_kernels 源码已核对；SGLang cr1 `5e6ce8f9` 本地缺提交，仅有 remote_check snapshot。
- 未做 C500/C550 数值运行或性能测量；无 preferred 实现。
- 路径约定：文中 `SDK-3.8.2.6/...` 指旧 Wiki 记录的本机 MACA SDK 3.8.2.6 树（专有 headers/binaries 未随仓分发；文件存在性/哈希以固定 header manifest 为准）；`public-mcTlass-3d125cdd/...` 指本地 public mcTlass 3d125cdd；`old-source:` 指本仓本地不可用的旧来源路径；这些不等同于当前设备 MACA 3.10.1.11。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-ex-contiguous-grouped-gemm.md#L1-L550)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：SDK 3.8.2.6 headers 与 libmctlassEx.so 未随仓分发；行级实现结论只能引用旧 Wiki 固定记录与 header manifest hash，未离线重新读取 SDK 头文件；未上机运行：设备后端、数值正确性、`seg_indptr=[0,3,3,5]` 局部空组、W8A16 uint8/int4 pack 语义均未验证；empty_group_policy pending 未清；SGLang cr1 `5e6ce8f9` 本地缺失（remote verified only）；本地已核对 v0522 `dab23465`，两者分支差异未逐行对齐；C550 无主机测试（family-inherited）；无性能数据，不声称 preferred。


## 详细技术参考（固定旧 Wiki 摘要与定位）

以下为固定旧 Wiki 对 SDK 3.8.2.6 / mctlassEx 0.1.1 的 2026-11-30 行级记录摘要；SDK 专有 headers 与闭源库未随仓分发，本任务未离线重读或运行。

- **构造缺陷的逐索引修正**：旧 Wiki `:120-171` 记 18 参 `contiguousGroupedArguments` 在 `:153` 写 `weight_indices(seg_indptr)`，并附注“selecting expert 0 for every segment”；按下标消费推导，I8 分支读 `weight_indices[batch_id]`，若是指针别名则逐段得到 `seg_indptr[batch_id]`（以 `[0,100,350,600]` 为例是 0、100、350，只有 batch 0 为 0，后两段可能越界 `[0,E_B)`）；W8A16 分支用 `batch_B=batch_id`，不读 `weight_indices`，不受该字段影响。字段类型待真实 SDK header 复核；应使用 15 参逐字段构造。详见 [grouped 元数据指南](../guides/grouped-metadata.md)。
- **分段与寻址**：旧 Wiki `:193-273` 记录 i8 kernel 以 `m_num_tiles_indptr` 线性查找 `batch_id`，`m_start=seg_indptr[batch_id]`、`gemm_M=seg[batch_id+1]-m_start`、`batch_B=weight_indices[batch_id]`，指针偏移 `A+m_start*K`、`B+batch_B*N*K`、`C+m_start*N`；`bidy=blockIdx.x` 为 M tile、`bidx=blockIdx.y` 为 N tile；`grid_x=ceil(M/kTileM)+batchsize-1`、`grid_y=ceil(N/kTileN)`。W8A16 使用 E 项累计端点、`batch_B=batch_id`、忽略 `weight_indices` 与 `m_num_tiles_indptr`，且 B 读取为 N-contiguous / K-strided（与 i8 约定相反）。
- **特化常数**：旧 Wiki `:157-192` 记录五种真实 mainloop 的 kStages / kSmemSize：i8 TN `16/32/64/128 x128x256` 为 stages `2/2/2/4`、smem `20480/24576/32768/65536`；w8a16 TT `128x128x64` 为 stage `1`、smem `24576`。
- **失败与死参数**：旧 Wiki `:318-372` 记录 `run_w8a8` 末尾 `:551-552`、`run_w8a16` 末尾 `:616-617` 缺 `return`；i8 epilogue 在 `!no_fuse` 时解引用 `scale_a`/`scale_b`，w8a16 默认构造会解引用空 `bias`；`NormalScale` 死参数；`lda..ldd`/`batch_stride_A..D` 被忽略；`uint8 B` 被按 `int8_t` 解释。
- **Python 包装器**：旧 Wiki `:373-414` 记录 `self.config` 仅在 `get_blocksize_m` 内创建（先调 `__call__`/`compute_m_num_tiles_indptr` 会 `AttributeError`）；`use_fp8` 从不读取；`is_blockwise` + 非 bf16 C 返回 `None`；`get_gemm_type` 读未设 `self.layout`；`is_blockwise` + bf16 走 fp8 符号。
- **消费者状态**：旧 Wiki `:415-478` 记录 mcoplib `39511c53` 的 `.cu` 使用 15 参构造且 target 已被 `f325795` 移除（source-only）；SGLang `5e6ce8f9` 的 W4A8 分支无 env gate、INT8 分支默认开；W4A8 `quint4x2` 与 SDK 静态类型规则冲突仍未决。


<details>
<summary>旧 Wiki 固定快照完整附录（原 stable 内容；点击展开）</summary>

## 详细技术参考（固定旧 Wiki 快照）

## 概览

MCTlassEx contiguous grouped GEMM 的接口约束、空输入与未支持组合边界；迁移 draft。

相关卡：
- [Grouped GEMM 算子契约](../../shared/operators/grouped-gemm.md)

## 接口约束

- Problem is segmented by seg_indptr: the I8 kernel uses batchsize+1 cumulative ends with seg_indptr[0]==0; the bf16 x int8 W8A16 specialization instead uses batchsize entries (cumulative ends, no leading zero).
- I8 kernel uses weight_indices[e] to select the B expert of segment e; the W8A16 specialization ignores weight_indices and uses batch_id.
- m_num_tiles_indptr must be [0]=0 then the prefix sum of ceil((seg_indptr[i+1]-seg_indptr[i])/block_size_m), computed with the same block_size_m as the selected kernel (m_num_tiles_indptr helper).
- get_blocksize_m returns -1 for unsupported dtype/layout; it computes gemm_m = M/batchsize, so batchsize==0 divides by zero.
- Only five threadblock shapes have a real mainloop: i8 TN 16/32/64/128 x128x256 and w8a16 TT 128x128x64. Any other instantiation compiles to the empty primary Mma and empty epilogue, so C is untouched.
- lda/ldb/ldc/ldd in Arguments are overwritten with K,K,N,N by run_w8a8/run_w8a16; custom strides are silently ignored.
- A uint8 B operand is reinterpreted as int8_t by run_w8a16; weight values above 127 are read with the wrong sign.
- NormalScale is dead in this SDK (declared '(not use now)' at :35); only FuseScale changes behavior.
- The 18-argument contiguousGroupedArguments constructor initializes weight_indices from seg_indptr (:153); use the 15-argument field-wise constructor.
- Python ContinuousGroupedGEMM builds self.config only inside get_blocksize_m; calling __call__ or compute_m_num_tiles_indptr first raises AttributeError.
- Consumer (mcoplib `39511c53`): `grouped_gemm_mctlass_int8_cuda.cu:33-43` instantiates the i8 TNT config and launches at :78. The .cu fixes no CTA; `gemm_i8_tnt_kernel_selector` picks 16/32/64/128x128x256 at run time. The frontend passes `Stages=4` and AlignmentA/B=16 as template arguments; each per-shape threadblock shadows the stage count (2/2/2/4, w8a16 1).
- The consumer exports `get_blocksize_m`, which returns -1 on an unsupported pair; pybind passes that through. The launcher never calls `can_implement` and discards the returned `Status`.
- Both mcoplib mctlass targets were removed in `f325795`. At `04c43a8` they were registered (`setup.py:632-636`, `CMakeLists.txt:608-666`) but added neither `$MACA_PATH/include` nor `mctlassEx`, unlike `sgl_kernel`.
- Consumer reachability (SGLang `5e6ce8f9`): `ContinuousGroupedGEMM` is live in `ep_moe_kernels.grouped_gemm_triton`. The W4A8 branch (`ep_moe_kernels.py:3041-3073`) is not env-gated; the INT8 branch (`:3083-3097`) is gated by `ENABLE_MACA_SGLANG_GROUPED_GEMM_MCTLASS_INT8` (default 1). Both call `get_blocksize_m` -> `compute_m_num_tiles_indptr` -> `gemm([M,N,K], A, B, C, scale_a, scale_b, None, seg_indptr, weight_indices, m_num_tiles_indptr)`.
- The SGLang W4A8 branch feeds a `quint4x2` B whose last dim is K/2 while the call names K as the activation K. This contradicts the SDK `get_gemm_compute_type` rule (static, type-only: bf16 x {int8,uint8}; no 4-bit flavor). Whether the deployed wheel frontend handles pack factor outside the SDK header is inferred/open.

## 证据边界

- 接口约束保留旧 Wiki 记录；SGLang cr1 固定源码经 GitHub 文件接口核对（remote verified），本地缺该提交；MCTlass SDK/public header 差异未在本仓复核。
- 未实测运行、设备后端与正确性。
- M=0 提前返回仅是 SGLang W4A8 wrapper 在参数检查后的行为，不保证 MCTlass SDK 或单专家空组（seg_indptr=[0,3,3,5]）；empty_group_policy 仍 pending，局部空组需单独上机验证。
- source snapshot sglang-metax-5e6ce8f9 is verified_remote; local snapshot missing; remote source checked, not maintainer approval or hardware verification

## 相关卡与参考

- 旧 Wiki 固定来源：`wiki/api/mctlass-ex-contiguous-grouped-gemm.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：maca, mctlass, api, grouped-gemm。

</details>

## 相关卡与回链

- [mcTlass grouped GEMM 元数据指南](../guides/grouped-metadata.md)
- [mcTlass 返回成功却输出没变与精度检查](../guides/success-but-wrong-output.md)
- [Grouped GEMM 算子契约](../../shared/operators/grouped-gemm.md)
- [MCTlassEx masked grouped GEMM](mctlass-ex-masked-grouped-gemm.md)
- [mcTlass threadblock MMA mainloop](mctlass-threadblock-mma.md)
- 旧 Wiki 固定来源：`wiki/api/mctlass-ex-contiguous-grouped-gemm.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（快照 `kernel-kernelwiki-738a1268`）。
