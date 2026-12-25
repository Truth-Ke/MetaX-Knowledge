---
type: Guide
title: MACA C500 builtin 函数目录（324 项分类索引）：MMA / Global→Shared / 同步 / 转换 / 位操作 / 调试
description: 从所引来源材料的 MACA Builtin 函数索引与 GEMM 速查提取分类总览：324 unique all-occurrence / 284 table 清单、MMA 变体与签名、ldg_b*_bsm_predicator 家族、arrive/barrier 同步、类型转换、FMA/数学/位操作、查询与调试 builtin；标注 retired/unreleased/internal 与提取噪音名，并记录 F32→BF16 builtin 与软件实现说法的冲突；不复制完整大表。
tags:
- task.lookup
- task.implementation
- task.optimization
- topic.operators
- topic.architecture
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: a4k-builtins-gemm-quick
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/maca-builtins.md#L9-L121
- key: a4k-builtins-bf16-guide
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/maca-builtins.md#L123-L176
- key: a4k-builtins-index
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/maca-builtins.md#L242-L342
- key: a4k-builtin-inventory-header
  role: supporting
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/raw/MACA_Builtin_API_Inventory.md#L1-L7
- key: a4k-builtin-inventory-full
  role: supporting
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/raw/MACA_Builtin_API_Inventory.md#L1-L643
- key: a4k-builtin-quickref
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/raw/GEMM_Builtin_Quick_Reference.md#L6-L86
- key: a4k-builtin-gemm-mma
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/gemm-optimization.md#L57-L121
- key: a4k-builtin-bf16-guide-raw
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/raw/BF16_GEMM_Arow_Bcol_Guide.md#L6-L90
aliases:
- maca-builtins
- MACA Builtin 函数目录
- builtin API inventory
- __builtin_mxc_mma
- __builtin_mxc_ldg_b128_bsm_predicator
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: inventory-counts-and-categories
  kind: doc
  section: 清单口径、分类总览与提取噪音
  scope:
    platforms: c500
  evidence:
  - a4k-builtin-inventory-header
  - a4k-builtin-inventory-full
  - a4k-builtins-index
  note: 源清单自报 Unique APIs from all occurrences = 324，Unique APIs from tables = 284（来源：MACA_Builtin_Function_User_Guide.md）；按清单反引号名称可复算 all-occurrence 去重为 324。分类包含：2.1 用户数据/索引（thread_id/block_id/block_dim/grid_dim/grid_size/dispatch_ptr/implicitarg_ptr/kernarg_segment_ptr/blockstaticsize）；2.2 比较（fcmp/fcmpf/fcmph、sicmp/sicmpl、uicmp/uicmpl）；2.3 类型转换（标量 bf16_to_f32、cvt_f32tobf16/_fast、cvt_f32totf32、f32_to_bf16/f16、f16_to_i16/u16、i16/u16_to_f16、b0..b3_cast_to_f32；packed cvt_pk_f16tof32、cvt_pk_f32tobf16、cvt_pk_f32tou8、cvt_pk4_f16tobf8/tof8、cvt_pk4_f32tobf8/tof8、cvt_pk4_f4to…、cvt_pk8_f4to…、cvt_pk_bf16tof8、bf8tof16、f8tobf16/f16 及 _cfg 变体）；2.4 Bitwise Cast（建议用 reinterpret_cast 替代）；2.5 调度（igroup_config、schedbound_begin/end）；2.6 原子（atomic_add_bf16、atomic_dec32/64、atomic_inc32/64、bsm_faddf）；2.7 内存访问（ldg/stg、load_shared_trans、bsm_permute/bpermute/faddf 等）；2.8 shuffle/permute；2.9 FMA；2.10 MMA 完整列表；2.11 计算（rcpf/rcph/rsqf/rsqh/rsq_clampf/sqrtf/sqrth/sinf/cosf/sinh/cosh/expaddf/expaddh/log_clampf、除法辅助 div_fixup/fixupf/fixuph、div_fmas/fmasf、div_scale/scalef、mad_wide_i32/u32、swap_b32、alignbit/alignbyte、sbfe/ubfe、byte_perm、get_exp/mant/fract/kindof、fmul、pk_add/pk_mul_f32、mbcnt_hi/lo、pi_seg_sel）；2.12
    其他（get_time/get_pc/get_hwreg/set_hwreg/init_debug_buffer/strace_st/fprintf_stderr、inv_il1/inv_kl1/wb_l2/arrive、is_private/is_shared、trap/nop/sleep/nanosleep/endk/uimp/program_assist、readlane/writelane/readfirstlane、read_xmsk/_hi/_lo/sendmsg）。清单中存在 8 个可疑/截断或拼写异常名：atomic_dec、atomic_inc、bsm_bpermute_、bsm_permute_、mov_shfl_、update_shfl_、update_shlf、schedbound_bgein；未对照已安装 SDK 头文件确认，引用前必须核对。
- id: mma-and-gemm-priority
  kind: code
  section: MMA 变体与 GEMM 优先级速查
  scope:
    platforms: c500
  evidence:
  - a4k-builtins-gemm-quick
  - a4k-builtin-quickref
  - a4k-builtin-gemm-mma
  - a4k-builtins-index
  note: MMA 命名规则 mma_MxNxK<type>（M×N 输出 tile，K 维一次乘加）；一个 Wave=64 threads 协作完成一次 MMA。QuickReference 给出的代表性签名：__builtin_mxc_mma_16x16x16f16(v4f16,v4f16,v4f32)->v4f32；16x16x16bf16(v4f16,v4f16,v4f32)->v4f32；16x16x8tf32(v2f32,v2f32,v4f32)->v4f32；16x16x16i8(int,int,v4i32)->v4i32；16x16x32i8(v2i32,v2i32,v4i32)->v4i32。gemm-optimization 给出 fp32 基础 MMA：A 16×4、B 4×16、C 16×16，一个线程负责 C 的 4 个数、Wave 64 线程协作；fmma 需 32 cycles，一条 16×16×4 MMA 计算量 16×16×4×2=2048 flops。优先级：A MMA（第一优先级）；B Global→Shared 搬运（首选 ldg_b128_bsm_predicator，其次 b64/b32/b16/b96 等，配 arrive_gvmcnt/arrive_bsmcnt/barrier_inst/barrier_shared）；C 调度编排（schedbound_begin/end；igroup_config 需编译选项且文档标 internal，需 A/B 验证，建议先在 K-loop 外围加 schedbound）；D 数据转换（cvt_f32tobf16/_fast/pk、bf16_to_f32、cvt_pk_f16tof32 等，尽量在内循环外做）；E 位操作（sbfe/ubfe/byte_perm/alignbit/alignbyte，前置到 load 阶段避免压入 MMA 热路径）；F 同步与栅栏（barrier_inst/barrier_shared/barrier_warp/barrier_and_wait<N>/fence，最小必要屏障）；G 不建议优先（load_global_async* 文档标记 retired、bitwise cast 老接口建议 reinterpret_cast、unreleased
    接口先确认编译器/芯片可用）。
- id: bf16-gemm-whitelist-and-pitfalls
  kind: doc
  section: BF16 GEMM 最小白名单、结构与坑位
  scope:
    platforms: c500
  evidence:
  - a4k-builtins-bf16-guide
  - a4k-builtins-gemm-quick
  - a4k-builtin-bf16-guide-raw
  note: 场景 C=A(M×K)*B(K×N)，A[m*K+k] 行主序、B[col*K+k] 列主序。最稳 5 API 白名单：__builtin_mxc_mma_16x16x16bf16（核心乘加）、__builtin_mxc_ldg_b128_bsm_predicator（Global→BSM/Shared）、__builtin_mxc_arrive_gvmcnt（等待异步搬运）、__builtin_mxc_barrier_inst（指令屏障）、__builtin_mxc_cvt_f32tobf16（或 __float2bfloat16，FP32 累加→BF16 输出）。尾块或对齐复杂时再补 ldg_b64_bsm_predicator、arrive_bsmcnt、barrier_shared。来源示例主循环：异步 ldg_b128_bsm_predicator 加载下一批→__syncthreads()→调用 __builtin_mxc_mma_16x16x16bf16（示例参数顺序 b[stage][n][k], a[stage][m][k], accum）→arrive_gvmcnt((kStages-1)*kLdgNum)→barrier_inst()；epilogue 用 cvt_f32tobf16。4 个坑：数学等价≠性能等价（A row/B col 与转置等价写法性能常不等价）；边界 predicator 不严谨（K 尾块如 K=129 最容易越界或补零错误）；等待点放错（arrive/barrier 提前或滞后影响正确性/吞吐）；过早引入 internal/unreleased API（先跑通主路径再打开高级接口）。
- id: conversion-builtin-conflict
  kind: doc
  section: F32→BF16 转换冲突与数据类别边界
  scope:
    platforms: c500
  evidence:
  - a4k-builtins-gemm-quick
  - a4k-builtin-quickref
  - a4k-builtin-gemm-mma
  - a4k-builtins-bf16-guide
  - a4k-builtin-bf16-guide-raw
  note: 同一工作区存在并列说法且未裁决：maca-builtins 索引与 QuickReference 列出 __builtin_mxc_cvt_f32tobf16、__builtin_mxc_cvt_f32tobf16_fast、__builtin_mxc_cvt_pk_f32tobf16；BF16 GEMM 指南 Epilogue 给 __builtin_mxc_cvt_f32tobf16 或 __float2bfloat16；而 maca-builtins 的对比说明和 gemm-optimization 又写“F32→BF16 转换=软件实现（舍入+byte_perm）”，并给出宏 CVT_F32X2_TO_BF16X2 用 `((src>>16)&1)+src+0x7fff` 与 __builtin_mxc_byte_perm(src0,src1,0x03020706)。可能在区分 builtin 封装与底层指令/版本差异，也可能是文档漂移；需用已安装 SDK 头文件与最小编译探针确认，不得在知识卡中强行选边。
- id: ldg-stg-variant-matrix
  kind: code
  section: ldg/stg 变体矩阵与清单使用边界
  scope:
    platforms: c500
  evidence:
  - a4k-builtin-inventory-full
  - a4k-builtins-index
  note: maca-builtins.md 的分类描述是概括写法（“位宽 b8/b16/b32/b64/b96/b128，每类含基础/BSM/predicator/predicator_ret/向量变体”），实际 Inventory 名单更窄：ldg 基础版与 _bsm 版仅出现在 b32/b64/b128（b8/b16/b96 没有裸基础/bsm）；向量化变体仅 b32 的 _v2h/_v2s/_v4c、b64 的 _v4h/_v4s/_v8c、b128 的 _v16c/_v8h/_v8s；b8/b16/b96 只有 bsm_predicator/predicator/predicator_ret（b8/b16/b96），没有 bsm_predicator_ret；另有 ldg_i8/i16_predicator_sext(_ret) 与 ldg_i32_predicator_sext（无 _ret）。stg 名单含 b32/b64/b128 基础/向量/谓词版本及 b8/b16/b96 predicator（例如 stg_b128、stg_b128_predicator(_v8h/_v8s)、stg_b32/_v2h/_v2s、stg_b64/_v4h/_v4s、stg_b8_predicator、stg_b96_predicator 等）；另有 load_shared_trans_4x16/8x16（及 i64/v4i16/v8i8 变体）与 bsm_permute/bpermute/faddf。清单只有名称，绝大多数条目没有签名/语义；不要把概括段落当完整 API 列表。
- id: builtin-source-boundaries
  kind: doc
  section: 来源边界、retired/internal 标记与反例
  scope:
    platforms: c500
  evidence:
  - a4k-builtin-inventory-header
  - a4k-builtins-gemm-quick
  - a4k-builtin-quickref
  note: 清单提取自 MACA Builtin 用户指南文本，含 8 个可疑/截断名且未对照已安装 SDK 头；部分接口文档标记 retired（如 load_global_async* / 旧 bitwise cast）、internal（igroup_config 等）或 unreleased，必须先确认编译器/芯片可用并做 A/B。没有性能实测或硬件数据；所有性能/正确性结论需在目标工具链验证。反例：把清单里存在的名字当作当前 SDK 一定可编译；把 324 项全部塞进主循环或忽略 retired/internal 标记；不核对 operation layout 就直接按示例顺序调用 MMA（本卡只记录来源示例参数顺序）。
---
**直接结论**：本卡是名称/分类索引而非 SDK 契约；先用 5 个 BF16 GEMM API 白名单跑通主路径，再按 inventory 核对变体名与 retired/internal/unreleased 标记；F32→BF16 builtin 与软件实现两种说法存在冲突，未查已安装 SDK 头前不要选边。操作数顺序与 layout/fragment 映射有冲突时，跳转 [matrix-compute](../../../metax/hardware/guides/matrix-compute.md) 与 [mctlass-arch-mma](../../mctlass/apis/mctlass-arch-mma.md) 并用数值测试裁决。

## 清单口径、分类总览与提取噪音

本卡从所引来源材料的 `wiki/ref/maca-builtins.md`、`raw/MACA_Builtin_API_Inventory.md`、`raw/GEMM_Builtin_Quick_Reference.md` 与 `raw/BF16_GEMM_Arow_Bcol_Guide.md` 整理分类索引；**不复制 324 项全表**，只记录口径、关键类别、高频 GEMM API 与风险边界。

- Inventory 自报：**Unique APIs from all occurrences: 324**；**Unique APIs from tables: 284**；来源标注为 `maca_builtin/MACA_Builtin_Function_User_Guide.md`。按 inventory 中反引号名称去重可复算得到 324 个 all-occurrence 名称。
- 清单中存在 8 个可疑/截断/拼写异常名：`__builtin_mxc_atomic_dec`、`__builtin_mxc_atomic_inc`、`__builtin_mxc_bsm_bpermute_`、`__builtin_mxc_bsm_permute_`、`__builtin_mxc_mov_shfl_`、`__builtin_mxc_update_shfl_`、`__builtin_mxc_update_shlf`、`__builtin_mxc_schedbound_bgein`。它们**未对照已安装 SDK 头文件**，引用前必须核对。
- 清单只有名称（绝大多数条目没有签名/语义/版本），不要把分类描述里的概括当作完整名单；变体矩阵的真实成员以 inventory 为准（见下节）。

### 分类总览

| 类别 | 代表条目（仅摘要，不是全表） |
|---|---|
| 用户数据/索引 | `thread_id_x/y/z`、`block_id_x/y/z`、`block_dim_x/y/z`、`grid_dim_x/y/z`、`grid_size_x/y/z`、`dispatch_ptr`、`implicitarg_ptr`、`kernarg_segment_ptr`、`blockstaticsize` |
| 比较 | `fcmp/fcmpf/fcmph`、`sicmp/sicmpl`、`uicmp/uicmpl` |
| 类型转换 | 标量：`bf16_to_f32`、`cvt_f32tobf16`、`cvt_f32tobf16_fast`、`cvt_f32totf32`、`f32_to_bf16/f16`、`f16_to_i16/u16`、`i16/u16_to_f16`、`b0..b3_cast_to_f32`；packed：`cvt_pk_f16tof32`、`cvt_pk_f32tobf16`、`cvt_pk_f32tou8`、`cvt_pk4_f16tobf8/tof8`、`cvt_pk4_f32tobf8/tof8`、`cvt_pk4_f4tobf16/f16_scale_hi/lo`、`cvt_pk8_f4tobf8/f8_scale_hi/lo`、`cvt_pk_bf16tof8`、`cvt_pk_bf8tof16`、`cvt_pk_f8tobf16/f16` 及 `_cfg` 变体 |
| Bitwise Cast | `i16/i32/i64/u16/u32/u64_cast_to_*`（索引建议用 `reinterpret_cast` 替代） |
| 调度控制 | `igroup_config`、`schedbound_begin`、`schedbound_end` |
| 原子 | `atomic_add_bf16`、`atomic_dec32/64`、`atomic_inc32/64`、`bsm_faddf` |
| 内存访问 | `ldg_b*` / `_bsm` / `_bsm_predicator` / `_predicator` / `_predicator_ret` / 向量后缀；`stg_b*` / `_predicator` / 向量；`load_shared_trans_4x16/8x16` 及变体；`bsm_permute`、`bsm_bpermute`、`bsm_faddf`；`arrive`、`barrier*`、`fence`、`inv_il1`、`inv_kl1`、`wb_l2` |
| Shuffle / Permute | `bsm_bpermute`、`bsm_permute`、`byte_perm`、`mov_raw_shfl`、`mov_shfl`、`update_shfl` |
| FMA | `fma_bf16`、`fma_clamp`、`fmaf_clamp`、`fmah_clamp`、`pk_fma_bf16/f16/f32` |
| MMA | `mma_16x16x16bf16`、`16x16x16f16`、`16x16x16i8`、`16x16x16i8_clamp`、`16x16x32bf8(_cfg)`、`16x16x32f8(_cfg)`、`16x16x32i8`、`16x16x4f32`、`16x16x4f64`、`16x16x8tf32`、`mma_f16_16x16x16f16` |
| 计算/数学 | `rcpf/rcph`、`rsqf/rsqh`、`rsq_clampf`、`sqrtf/sqrth`、`sinf/cosf`、`sinh/cosh`、`expaddf/expaddh`、`log_clampf`；除法辅助 `div_fixup/fixupf/fixuph`、`div_fmas/fmasf`、`div_scale/scalef`；整数 `mad_wide_i32/u32`、`swap_b32`；数据操作 `alignbit/alignbyte`、`sbfe/ubfe`、`byte_perm`、`get_exp/expf/exph`、`get_mant/mantf/manth`、`fract/fractf/fracth`、`kindof/kindoff/kindofh`、`fmul/fmulf/fmulh`；pack `pk_add_f32`、`pk_mul_f32`；位掩码 `mbcnt_hi/lo`、`pi_seg_sel` |
| 调试/性能 | `get_time`（AP 时钟计数）、`get_pc`（PC 指针）、`get_hwreg`/`set_hwreg`、`init_debug_buffer`、`strace_st`、`fprintf_stderr` |
| 指针/控制/Lane/掩码 | `is_private`/`is_shared`；`trap/nop/sleep/nanosleep/endk/uimp/program_assist`；`readlane/writelane/readfirstlane`；`read_xmsk/_hi/_lo`、`sendmsg` |

## MMA 变体与 GEMM 优先级速查

### MMA 命名、线程与算力（来源片段）

- 命名规则：`__builtin_mxc_mma_<M>x<N>x<K><type>`（M×N 输出 tile，K 维一次乘加）。
- C500 上一个 **Wave = 64 threads** 协作完成一次 MMA。
- `gemm-optimization.md` 对 fp32 基础 MMA 的描述：`C=A×B`，A 为 16×4（列主序排布），B 为 4×16（行主序排布），C 为 16×16（列主序排布）；一个线程负责 C 的 4 个数；`fmma` 需 32 cycles；一条 16×16×4 MMA 计算量 `16×16×4×2 = 2048 flops`；104 AP 同时计算：`2048 × 104 × 4 PEU`。
- QuickReference 给出的 5 条签名：

```text
__builtin_mxc_mma_16x16x16f16(v4f16 a, v4f16 b, v4f32 c) -> v4f32
__builtin_mxc_mma_16x16x16bf16(v4f16 a, v4f16 b, v4f32 c) -> v4f32
__builtin_mxc_mma_16x16x8tf32(v2f32 a, v2f32 b, v4f32 c) -> v4f32
__builtin_mxc_mma_16x16x16i8(int a, int b, v4i32 c) -> v4i32
__builtin_mxc_mma_16x16x32i8(v2i32 a, v2i32 b, v4i32 c) -> v4i32
```

完整变体表还包括 `16x16x16i8_clamp`、`16x16x32bf8(_cfg)`、`16x16x32f8(_cfg)`、`16x16x4f32`、`16x16x4f64`、`mma_f16_16x16x16f16` 等。

### 按优先级的使用顺序

| 优先级 | 类别 | 选择/动作 | 注意事项 |
|---|---|---|---|
| A | MMA 核心 | 主乘加计算；BF16 原生 kernel 优先 `16x16x16bf16`，acc 保持 `v4f32` | 先确认操作数 layout 与线程 fragment 映射；本卡只记录来源示例顺序 |
| B | Global→Shared 搬运 | 首选 `ldg_b128_bsm_predicator`（一次 16B）；对齐/边界不满足时 b64/b32；尾块 b16/b96；无条件版本 `ldg_b128/b64/b32_bsm` | 配 `arrive_gvmcnt(count)`（等待 GM 异步搬运完成）、`arrive_bsmcnt(count)`（等待 BSM）、`barrier_inst`（指令屏障）、`barrier_shared`（shared fence） |
| C | 调度编排 | `schedbound_begin/end`；`igroup_config` 需编译选项 | 文档标 internal，先在外围加 schedbound 确认收益再调 igroup，需 A/B 验证 |
| D | 数据转换 | `cvt_f32tobf16/_fast`、`cvt_pk_f32tobf16`、`bf16_to_f32`、`cvt_pk_f16tof32` 等 | 尽量在内循环外做转换，避免压入 MMA 热路径 |
| E | 位操作 | `sbfe/ubfe`、`byte_perm`、`alignbit/alignbyte` | 前置到 load 阶段做 unpack/repack |
| F | 同步与栅栏 | `barrier_inst`、`barrier_shared`、`barrier_warp`、`barrier_and_wait<N>`、`fence(order,scope)` | 使用最小必要屏障，避免过同步 |
| G | 不建议优先 | `load_global_async*`（文档标 retired）、bitwise cast 老接口（建议 `reinterpret_cast`）、标记 `unreleased` 的接口 | 先确认编译器/芯片可用 |

## BF16 GEMM 最小白名单、结构与坑位

场景：`C = A(M×K) * B(K×N)`，其中 `A[m*K+k]` 行主序、`B[col*K+k]` 列主序。

### 最小白名单（5 个）

1. `__builtin_mxc_mma_16x16x16bf16` — 核心乘加，BF16 输入、FP32 累加。
2. `__builtin_mxc_ldg_b128_bsm_predicator` — Global→BSM/Shared 搬运。
3. `__builtin_mxc_arrive_gvmcnt` — 等待异步搬运完成。
4. `__builtin_mxc_barrier_inst` — 指令屏障。
5. `__builtin_mxc_cvt_f32tobf16`（或 `__float2bfloat16`）— FP32 累加结果 → BF16 输出。

尾块或对齐复杂时再补：`ldg_b64_bsm_predicator`、`arrive_bsmcnt`、`barrier_shared`。

### 来源示例主循环（仅摘要结构，不复制源码）

```text
for tile_k:
  for stage:
    异步加载下一批数据 (ldg_b128_bsm_predicator(..., pred_val, pred_limit, MACA_ICMP_SLT))
    同步 shared (__syncthreads)
    计算当前 tile: __builtin_mxc_mma_16x16x16bf16(b[stage][n][k], a[stage][m][k], accum[m][n])
    等待搬运: arrive_gvmcnt((kStages - 1) * kLdgNum)
    指令屏障: __builtin_mxc_barrier_inst()
epilogue: output = __builtin_mxc_cvt_f32tobf16(accum)
```

> 注意上面 MMA 参数顺序来自来源示例（先 b 后 a），其他卡/模板可能采用相反的操作数顺序；不要把示例顺序当作所有 layout 的规范，需结合 layout 文档与数值测试确认。

### 四个常见坑位

1. **数学等价 ≠ 性能等价**：A row/B col 与转置等价写法在性能上经常不等价。
2. **边界 predicator 不严谨**：K 尾块（如 K=129）最容易读越界或补零错误。
3. **等待点放错**：`arrive/barrier` 提前或滞后都会影响正确性或吞吐。
4. **过早引入 internal/unreleased API**：先跑通主路径，再逐步打开高级接口。

## F32→BF16 转换冲突与数据类别边界

**重要未决冲突（不由本卡选边）**：

- 索引与 QuickReference 列出了 `__builtin_mxc_cvt_f32tobf16`、`__builtin_mxc_cvt_f32tobf16_fast`、`__builtin_mxc_cvt_pk_f32tobf16` 等转换 builtin。
- `BF16_GEMM_Arow_Bcol_Guide.md` 的 Epilogue 写 `__builtin_mxc_cvt_f32tobf16(...)`（或 `__float2bfloat16`）。
- 但 `maca-builtins.md` 的架构差异说明与 `gemm-optimization.md` 写 “F32→BF16 转换 = 软件实现（舍入 + byte_perm）”，并给出：

```cpp
#define CVT_F32X2_TO_BF16X2(dst, src0, src1) \
    (src0) = (((src0) >> 16) & 1) + (src0) + 0x7fff; \
    (src1) = (((src1) >> 16) & 1) + (src1) + 0x7fff; \
    (dst)  = __builtin_mxc_byte_perm((src0), (src1), 0x03020706);
```

两种说法可能分别指 SDK builtin 封装与底层软件序列，或不同版本/文档漂移。未在已安装 SDK 头文件/编译探针验证前，写实现时必须同时记录两种来源并做数值/编译测试；不要以其中一边否定另一边。

## ldg/stg 变体矩阵与清单使用边界

`maca-builtins.md` 的分类描述是概括写法（“位宽 b8/b16/b32/b64/b96/b128，每类含基础版/BSM 版/Predicator 版/Predicator ret 版/向量化变体”），但 Inventory 实际名单更窄：

- `ldg` 基础版与 `_bsm` 版只出现 **b32/b64/b128**；b8/b16/b96 没有裸基础版/`_bsm` 版。
- 向量化后缀只出现：b32 的 `_v2h/_v2s/_v4c`；b64 的 `_v4h/_v4s/_v8c`；b128 的 `_v16c/_v8h/_v8s`。
- b8/b16/b96 只有 `_bsm_predicator` / `_predicator` / `_predicator_ret`（没有 `_bsm_predicator_ret`）。
- 另有 `ldg_i8_predicator_sext(_ret)`、`ldg_i16_predicator_sext(_ret)`、`ldg_i32_predicator_sext`（无 `_ret` 变体）。
- `stg` 名单含 b32/b64/b128 基础/向量/谓词版本及 b8/b16/b96 的 predicator 版本（例如 `stg_b128`、`stg_b128_predicator(_v8h/_v8s)`、`stg_b32(_predicator/_v2h/_v2s)`、`stg_b64(_predicator/_v4h/_v4s)`、`stg_b8_predicator`、`stg_b96_predicator`）。
- 另有 `load_shared_trans_4x16/8x16`（及 i64/v4i16/v8i8 变体）、`bsm_permute`、`bsm_bpermute`、`bsm_faddf`。
- 清单只有名称，绝大多数条目没有签名或语义；不要把分类描述当完整 API 列表，也不要假设每个位宽都有所有变体。

## 来源边界、retired/internal 标记与反例

- **来源边界**：清单提取自 MACA Builtin 用户指南文本，存在 8 个可疑/拼写异常名且未对照已安装 SDK 头；`retired`（如 `load_global_async*`、旧 bitwise cast）、`internal`（如 `igroup_config`）与 `unreleased` 标记必须保留。没有性能实测、周期/吞吐测量或编译器验证。
- **反例：按名字存在就当作当前 SDK 可编译**。清单是文本提取，不是头文件；`retired`/`unreleased`/可疑名必须先核实。
- **反例：把全部 builtin 塞进主循环**。来源建议转换/位操作前置到 load/epilogue，主路径先用 5 个 BF16 白名单跑通正确性再逐步优化。
- **反例：忽略 wait/sync 语义**。`arrive_gvmcnt`/`arrive_bsmcnt`/`barrier_inst`/`barrier_shared` 放错会导致读未就绪 tile、错误结果或性能抖动；`barrier_and_wait<N>` 的 N 取值 1/2/4。
- **反例：把 MMA 示例参数顺序当成唯一规范**。本卡示例来自特定来源（`b` 在前、`a` 在后）；操作数顺序与 layout/fragment 映射冲突见 [matrix-compute](../../../metax/hardware/guides/matrix-compute.md) 与 [mctlass-arch-mma](../../mctlass/apis/mctlass-arch-mma.md)，必须用数值测试裁决。
- **来源**：卡片通过 `sources/evidence/agent4kernel-kernel/manifest.tsv` 记录相对路径/SHA256/行数，不复制 324 项全表或源码。
