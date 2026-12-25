---
type: Guide
title: 'MACA matrix compute: MMA units, shapes and operand layouts'
description: MACA 矩阵计算（C500/C550 共架构入口）：64-thread wave 协作的 16x16 MMA、builtin 形状、消费者 atom 组合、lane 布局与 ArchTag 陷阱；新增 BF16/INT8/FP8/FP4 四层 dtype 视图（存储/转换/指令累加/框架可达）、操作数顺序与 BF16 转换冲突、性能指标推导与 C600-U 软件边界。
tags:
- task.lookup
- task.optimization
- topic.hardware
- topic.operators
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-24'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/matrix-compute.md#L1-L255
  locator: wiki/hardware/matrix-compute.md
  role: reference
- key: wiki-mctlass-arch-mma
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-arch-mma.md#L1-L825
  locator: wiki/api/mctlass-arch-mma.md
  role: reference
- key: wiki-mctlass-warp-mma
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-warp-mma.md#L1-L1472
  locator: wiki/api/mctlass-warp-mma.md
  role: reference
- key: mctlass-mma-sm80
  snapshot: kernel-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/mma_sm80.h#L1-L2805
  locator: include/mctlass/arch/mma_sm80.h
  role: header
- key: mctlass-bfloat16
  snapshot: kernel-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/bfloat16.h#L1-L687
  locator: include/mctlass/bfloat16.h
  role: header
- key: mcoplib-mma-utils
  snapshot: hardware-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/utils.cuh#L1-L281
  locator: kernel/utils.cuh
  role: implementation
- key: mcoplib-mma-sparse-attn
  snapshot: hardware-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/attention/sparse_attention_generated.cuh#L1-L1679
  locator: op/sglang/csrc/attention/sparse_attention_generated.cuh
  role: implementation
- key: mcoplib-fp8-pack
  snapshot: hardware-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/scale_dynamic_quant.cu#L1-L717
  locator: op/scale_dynamic_quant.cu
  role: implementation
- key: mcoplib-fp8-cache
  snapshot: hardware-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/cache_kernels.cu#L1-L2769
  locator: op/vllm/cache_kernels.cu
  role: implementation
- key: mcoplib-fp8-quant
  snapshot: hardware-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/quantization/fp8_quantize_kernel.cu#L1-L281
  locator: op/sglang/csrc/quantization/fp8_quantize_kernel.cu
  role: implementation
- key: mcoplib-c600-guide
  snapshot: hardware-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L1-L1264
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: mcoplib-moe-routing
  snapshot: hardware-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L1-L2074
  locator: op/moe_init_routing_v4.cu
  role: implementation
- key: doc-metax-gemm-optimization
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-gemm-optimization.md#L1-L22
  locator: sources/docs/metax-gemm-optimization.md
  role: reference
- key: doc-metax-c500-architecture
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-architecture.md#L1-L41
  locator: sources/docs/metax-c500-architecture.md
  role: reference
- key: repo-flashmla-kernel-traits
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashmla/kernel-traits.md#L1-L25
  locator: sources/repos/flashmla/kernel-traits.md
  role: reference
- key: repo-flashattn-kernel-traits
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashattn/kernel-traits.md#L1-L21
  locator: sources/repos/flashattn/kernel-traits.md
  role: reference
- key: repo-mctlass-readme-mx
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mctlass/README_MX.md#L1-L101
  locator: sources/repos/mctlass/README_MX.md
  role: reference
- key: doc-mcoplib-c600-optimization-guide
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-c600-optimization-guide.md#L1-L20
  locator: sources/docs/mcoplib-c600-optimization-guide.md
  role: reference
- key: doc-metax-c550-profile
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c550-profile.md#L1-L37
  locator: sources/docs/metax-c550-profile.md
  role: reference
- key: doc-metax-c600u-profile
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c600u-profile.md#L1-L18
  locator: sources/docs/metax-c600u-profile.md
  role: reference
- key: repo-flashmla-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashmla/README.md#L1-L106
  locator: sources/repos/flashmla/README.md
  role: reference
- key: exp-c500-device-query
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L1-L117
  locator: sources/experiments/exp-c500-device-query.md
  role: evidence
- key: tuner-mma-bf16
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/c500-mma-bf16.md
  locator: all/metax-c500/c500-mma-bf16.md
  role: reference
aliases:
- hw-matrix-compute
- MACA MMA
- MMA 16x16x16
- MACA_16x16
- matrix core
- fmma
- tensor core
- mcTlass MMA
- MACA dtype
- MMA operand order
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: matrix-builtin-shapes
  kind: doc
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - doc-metax-gemm-optimization
  - doc-metax-c500-architecture
  - exp-c500-device-query
  locator: wiki/hardware/matrix-compute.md#L41-L52
  note: C500 MMA 为 64-thread wave 级 16x16 输出 tile；builtin 清单列出 FP32 16x16x4、FP16/BF16/TF32/INT8 16x16x16、INT8 16x16x32、BF8/FP8 16x16x32、FP64 16x16x4，均为旧 Wiki source-reported 接口事实；C550 为 xcore1000 family-inherited；C600-U 单独边界见 matrix-dtype-fp8-fp4。
- id: matrix-atom-composition
  kind: doc
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - wiki
  - repo-flashmla-kernel-traits
  - repo-flashattn-kernel-traits
  - repo-mctlass-readme-mx
  locator: sources/repos/flashmla/kernel-traits.md
  note: 消费者 atom 名称不等于单指令：MACA_16x16x32 FP16/BF16 为两条 16x16x16 堆叠；MACA_16x16x32_I32I8I8I32 仅由 CUTE_MACA_XCORE1500_ENABLED 保护；16x64x16 为 flashattn 特定 atom；C550 继承 xcore1000 路径，不能据此把 xcore1500 atom 当作 C550 可用。
- id: matrix-layout-boundary
  kind: doc
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - doc-metax-gemm-optimization
  - doc-mcoplib-c600-optimization-guide
  - repo-flashmla-readme
  locator: wiki/hardware/matrix-compute.md#L25-L31
  note: lane 布局列为旧 Wiki 图重建（部分内部顺序未确认）；ArchTag/Sm80 不是芯片 ID；未运行 MMA 编译/正确性/性能测试。
- id: matrix-dtype-bf16-int8
  kind: doc
  section: 数据类型：能存、能转还是能原生计算
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - wiki-mctlass-arch-mma
  - wiki-mctlass-warp-mma
  - mctlass-mma-sm80
  - mctlass-bfloat16
  - doc-metax-c500-architecture
  locator: wiki/hardware/matrix-compute.md#L41-L52
  note: BF16 2B 存储；public mctlass bfloat16_t 在 __MACA_ARCH__ 下 convert(float) 用 __float2bfloat16，显式构造函数走软件 RNE 且 cvt.rn.bf16.f32 asm 被
- id: matrix-dtype-fp8-fp4
  kind: doc
  section: 数据类型：能存、能转还是能原生计算
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - wiki
  - wiki-mctlass-arch-mma
  - wiki-mctlass-warp-mma
  - mcoplib-fp8-pack
  - mcoplib-fp8-cache
  - mcoplib-fp8-quant
  - mcoplib-c600-guide
  - mcoplib-moe-routing
  - doc-metax-c600u-profile
  locator: wiki/api/mctlass-arch-mma.md#L180-L245
  note: FP8 e4m3 1B；public mcTlass 3d125cdd 无 float8.h/FP8 Mma 特化，SDK-only float8.h 为软件 satfinite RNE（旧 Wiki）；mcoplib __builtin_mxc_cvt_pk4_f32tof8 受 __MACA_ARCH__>=1600&&<1700 门控且注释 arch 1600=C600-U，溢出/饱和语义在 cache_kernels 与 fp8_quantize_kernel 注释冲突；SDK float_e4m3_t 的 16x16x32f8 仅在 __MACA_ARCH__==1600，其它走软件 f16 转换（旧 Wiki）；C500 FlashMLA 显式拒绝 FP8 KV，C550 FP8 attention/KV 未验证；FP4 仅在 mcoplib MoE routing 中出现 Float4_e2m1fn_x2 + device name C600-U 的软件分支，public mcTlass sm80 int4 特化均为
- id: matrix-operand-order-conflict
  kind: code
  section: 操作数顺序与转换冲突
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - wiki
  - wiki-mctlass-arch-mma
  - mctlass-mma-sm80
  - mcoplib-mma-utils
  - mcoplib-mma-sparse-attn
  locator: wiki/api/mctlass-arch-mma.md#L390-L420
  note: 固定源码对 __builtin_mxc_mma_16x16x16bf16 的操作数顺序互相矛盾：mcoplib kernel/utils.cuh:213-214 宏 a,b,c 且 op/sparse_attention_generated.cuh:205 传 B_local 在前；public mctlass mma_sm80.h:2722-2723 与 2781-2782 传 b,a,c；同文件 f16 16x8x16 在 :398-399/:540-541 传 a,b；旧 Wiki mctlass-arch-mma 记录 16x8 与 16x16 族顺序不同且 SDK MacaMma/compiler wrapper 也不同。未做正确性单测，禁止在调用方统一改写；手写模板算例另见 c500-gemm-hardware-envelope。
- id: matrix-throughput-metrics
  kind: doc
  section: 性能指标口径
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - doc-metax-gemm-optimization
  - doc-metax-c500-architecture
  - exp-c500-device-query
  locator: wiki/hardware/matrix-compute.md#L41-L52
  note: fmma 延迟 32 cycles、其它指令 issue 间隔约 4 cycles；16x16x4 FP32 MMA=2048 FLOP；按 104 AP×4 PEU、32 cycles/MMA 与核心频率推导 FP32 MMA 峰值 29.952 TFLOPS @1125 MHz、25.426 TFLOPS @955 MHz（inferred，非实测）；C550 为 family-inherited。
- id: matrix-mma-bf16-rounding
  kind: doc
  section: 16×16 MMA 分片与 BF16 偶数舍入
  scope:
    platforms:
    - c500
  evidence:
  - tuner-mma-bf16
  locator: all/metax-c500/c500-mma-bf16.md#L1-L18
  note: 共享知识复核（固定 commit 47faf935）：一条 C500 MMA 对应 16×16 输出块，整波 64 线程平均每线程 4 个累加元素；核对 A 行主序与 B 列主序，K 预取到寄存器后再进 WSM，换槽前等待上一轮读完。FP32 回写 BF16 时有限数按保留位奇偶决定中点方向，0x3f808000 保留低位为偶数应向下得 0x3f80，0x3f818000 保留低位为奇数应向上得 0x3f82；NaN 与溢出须另查目标语义。
---
# MACA matrix compute: MMA units, shapes and operand layouts

## 核心结论

- C500 的 MMA 单元在每个 AP 内，单条 MMA 是 64-thread wave 级操作：一个 64-thread wave 协作完成一个 16x16 输出 tile；这不是 NVIDIA 32-thread warp 的两条 m16n8k16 组合。
- builtin 形状（source-reported 接口清单）：16x16x4 FP32、16x16x16 FP16/BF16/TF32/INT8、16x16x16i8_clamp、16x16x32 INT8、16x16x32 BF8/FP8、16x16x4 FP64；`__builtin_mxc_mma_16x16x32i8` 的 target/atom gating 依 xcore 目标不同。
- 消费者 atom 名称不等于单条硬件指令：`MACA_16x16x32_F32F16F16F32` 是两条堆叠的 16x16x16 调用；`MACA_16x16x32_I32I8I8I32` 在头文件仅由 `CUTE_MACA_XCORE1500_ENABLED` 保护，C500 builtin 清单列出该 builtin 不能证明该 atom 可在 C500 使用。
- FP32 MMA 16x16x4 为 2048 FLOP、fmma 延迟 32 cycles；FP16/BF16 的 C accumulator 为每线程 4 个 FP32 值（16x16 tile 跨 64 lanes）。
- ArchTag/Sm80 等是模板策略标签，不是 MACA 芯片 ID；MACA 用 xcore1000/xcore1500 等设备镜像与 __MACA_ARCH__ 区分目标。
- 数据类型要按四层分别判断：**装载/存储表示 → 转换/打包 → 指令与累加 → 框架/库可达**。只证明其中一层时，其余层在表中保持“未确认”；C550 为 xcore1000 family-inherited，C600-U 只能引用其软件门控与冲突，不能把 C500/C550/C600-U 互相外推。

## 按问题选读

| 要解决的问题 | 页内定位 |
|---|---|
| C500 单条 MMA 的 wave 协作与 builtin 形状有哪些？ | [核心结论](#核心结论)、[Builtin instruction shapes](#builtin-instruction-shapes) |
| 消费者 atom 与单条硬件指令如何对应？ | [Consumer atoms and their composition](#consumer-atoms-and-their-composition) |
| BF16/INT8/FP8/FP4 能存、能转还是能原生计算？ | [数据类型：能存、能转还是能原生计算](#数据类型能存能转还是能原生计算)、[C500 FP8 KV counterexample](#c500-fp8-kv-counterexample) |
| fragment/lane 布局与操作数顺序冲突（a-first/b-first）？ | [Operand and lane layouts](#operand-and-lane-layouts)、[操作数顺序与转换冲突](#操作数顺序与转换冲突) |
| ArchTag/Sm80 与芯片 ID、C600-U 边界？ | [ArchTag is not a chip](#archtag-is-not-a-chip)、[Adjacent C600U (not C500/C550 evidence)](#adjacent-c600u-not-c500c550-evidence) |
| 性能指标口径、吞吐推导与资源约束？ | [性能指标口径](#性能指标口径)、[C500 dense GEMM throughput](#c500-dense-gemm-throughput)、[Memory/Execution Constraints](#memoryexecution-constraints) |
| 反例、证据边界与源仓补充？ | [适用条件与反例](#适用条件与反例)、[证据与验证边界](#证据与验证边界)、[源仓补充](#源仓补充) |

## 数据类型：能存、能转还是能原生计算

| dtype | 装载/存储表示 | 转换/打包 | 指令与累加 | 框架/库可达（固定来源） | 边界与未确认 |
|---|---|---|---|---|---|
| BF16 | 2 B/元素；public `mctlass::bfloat16_t` 以 `uint16_t` 存储（`mctlass/bfloat16.h`）；MMA 操作数按 `v4f16`/2×MTREG 打包（旧 Wiki lane 表） | public `convert(float)` 在 `__MACA_ARCH__` 下用 `__float2bfloat16`（`bfloat16.h:77-79`）；显式构造函数为软件 RNE 位操作，`asm("cvt.rn.bf16.f32")` 位于 `#if 0`（`:248-275`）；`convert(int/unsigned)` 在 `USE_BUILTIN && __MACA_ARCH__` 下用 `__1int2bfloat16_rn`/`__uint2bfloat16_rn`（`:152-170`）；旧 Wiki 记录 SDK-only `numeric_conversion.h` 在 `__MACA_ARCH__==1000` 用 byte-perm，1500/1600 用 `__builtin_mxc_cvt_f32tobf16`（含 N=2 `_fast`） | `__builtin_mxc_mma_16x16x16bf16`（旧 Wiki source-reported）；public `mma_sm80.h` 的 16x16x16 bf16→float 特化在 `MCTLASS_ARCH_MMA_SM80_ENABLED` 下调用该 builtin（`:2780-2782`）；16x16x16 bf16→bf16 特化（`:2720-2723`）把 8 B fragment 当 16 B float4 读取，bfloat16 累加不可表达（旧 Wiki arch-mma 记录） | 消费者 attention/GEMM 与 mcoplib 使用 BF16 MMA；public mcTlass 提供 bf16→float Mma；SDK 3.8.2.6 与 public 2.20.2 的转换/特化不同 | 转换实现分 public 头、SDK-only 头与消费者宏三条路径，数值等价性未由本仓验证；`cvt.rn.bf16.f32` asm 在 public 头是死分支；C550 继承 xcore1000 软件路径假设，未实测 |
| INT8 | 1 B/元素；旧 Wiki lane 表：4 个 INT8 打包进 1 个 MTREG，int32 累加；public Mma fragment 为 `Array<int8_t,4>` | 无有符号 int8 4-wide 打包转换 builtin；mcoplib `scale_dynamic_quant.cu:73-77` 用标量 `quant_i8` round+clamp；旧 Wiki 记录 C600 只有无符号 `__builtin_mxc_cvt_pk_f32tou8`；public `numeric_conversion.h` 的 int4 打包转换整段 `#if 0`（旧 Wiki warp-mma） | `__builtin_mxc_mma_16x16x16i8` / `16x16x32i8`（source-reported）；public `mma_sm80.h` 16x16x16 int8 特化在 `:1097` 等处调用；但 `OpMultiplyAddSaturate` 实际调普通 i8 而非 `i8_clamp`（旧 Wiki arch-mma）；16x16x32 INT8 consumer atom 受 xcore1500 门控（见上） | public mcTlass 有 live int8 16x16x16 特化；SDK 有 7 处 live atom 包在 `__MACA_ARCH__==1000`，public 未加该 guard（旧 Wiki arch-mma）；mcoplib/mctlass 消费者可走 int8 路径 | 打包字节序与 lane 顺序未确认；public int8 操作数顺序混用 A,B 与 B,A（见冲突节）；C550 family-inherited；C600-U 未验证 |
| FP8（e4m3） | 1 B/元素；public mcTlass 3d125cdd 快照无 `float8.h`，无 FP8 Mma 特化；SDK-only `float8.h` 为软件 satfinite RNE（旧 Wiki warp-mma） | mcoplib `scale_dynamic_quant.cu:67-87` 在 `__MACA_ARCH__>=1600 && <1700` 下用 `__builtin_mxc_cvt_pk4_f32tof8`，注释称 arch 1600=C600-U；`cache_kernels.cu:252-266` 称该 builtin RNE+饱和到 ±448，但 `fp8_quantize_kernel.cu:180-185` 称其在 >464/Inf/NaN 时非饱和并先手工 clamp；`c600-optimization-guide.md:1006-1021` 称 C600 `__MACA_ARCH__==1600` 且手工 clamp ±448 与 satfinite 逐位一致 | 旧 Wiki builtin 清单列 `16x16x32f8`/`32bf8`（操作数类别未给）；旧 Wiki mctlass-arch-mma 记录 SDK `float_e4m3_t` 仅在 `__MACA_ARCH__==1600` 用 `__builtin_mxc_mma_16x16x32f8`，否则走软件 f16 转换函数；public mcTlass 无硬件 FP8 Mma 证据 | mcoplib 的 FP8 pack 只出现在 arch 1600..1700 门控和 C600-U 指南案例；C500/C550 的 FlashMLA 显式拒绝 FP8 KV；C550 FP8 GEMM 仅 family-inherited 且 FP8 attention/KV 受限 | C500/C550 未证明原生 FP8 MMA；C600-U 的 FP8 打包/几何来自软件门控与文档，未在 C600-U 主机复测；饱和语义存在固定源码注释冲突，启用前须按目标版本做逐位单测 |
| FP4 | 无固定公开树中的 FP4 MMA 布局；mcoplib `moe_init_routing_v4.cu:1857-1871` 仅在 `Float4_e2m1fn_x2` + device name `MetaX C600-U` 下进入 `fp4_rows2` 软件分支（注释提及 MXFP4） | 未在固定公开树中确认 FP4 pack/convert builtin；public `mma_sm80.h` 的 int4/uint4 特化全部 `#if 0 //mctlass not support this data-type and shape now`（旧 Wiki arch-mma 记录 `:1787` 等） | 无 FP4 MMA 几何或累加器证据；旧 Wiki C600U profile 的 “native fp8+fp4” 为 commit-message 声明未复测；`chip-capabilities` 的 FP4 MMA geometry 为 unknown | 仅在 C600-U 软件路由/MoE 分支看到 FP4 dtype 名称；C550 无 FP4 能力声明，不能借 C600U；C500/C550 无 FP4 MMA 实例 | 存储/转换/MMA/框架四层均未在 C550/C600-U 闭环；不得把 FP4 名称或 C600-U commit 声明当原生算力证明 |

## 操作数顺序与转换冲突

固定源码对同名 MACA MMA builtin 的操作数顺序给出互相矛盾的调用，未做正确性单测前不能统一约定：

| Site family | 固定来源 locator | 传入顺序/现象 |
|---|---|---|
| mcoplib C++ 宏与手写调用 | `kernel/utils.cuh:213-214`（bf16/f16 宏 `(a_reg, b_reg, c_reg)`）；`op/chunk_gated_delta_rule_fwd_h_native.cu:673-674`；`op/sglang/csrc/attention/sparse_attention_generated.cuh:205-207`（`B_local` 在第一个参数） | A-first 宏与 B-first attention 调用并存于同一固定仓库 |
| public mcTlass 2.20.2 | `include/mctlass/arch/mma_sm80.h:2722-2723`、`:2781-2782`（bf16 `b.to_macahalf4(), a.to_macahalf4()`）；`:398-399`、`:540-541`（f16 `a.to_macahalf4(), b.to_macahalf4()`）；`:1097` vs `:2484`（int8 A-first vs B-first） | 同文件不同 dtype/shape 特化混用 A/B 顺序 |
| 旧 Wiki 汇总（SDK/消费者） | `wiki/api/mctlass-arch-mma.md`（Operand order is contradictory；16x8 族 A,B；16x16 族 B,A；compiler `mxmaca::wmma` 与 SDK `MacaMma` A,B） | 编译器 wrapper、SDK MacaMma 与 public Mma 之间不一致 |

- **BF16 转换冲突/并存**：旧 Wiki 硬件页写“consumer macro 用软件 RNE + `__builtin_mxc_byte_perm`”；public `bfloat16.h` 同时存在 `__float2bfloat16` 的 `convert(float)` 与 `#if 0` 的 `cvt.rn.bf16.f32` 软件 RNE 构造函数；SDK-only `numeric_conversion.h` 又按 `__MACA_ARCH__` 分支（1000 byte-perm；1500/1600 `__builtin_mxc_cvt_f32tobf16`）。这些可并存于不同头文件/架构分支，不能把其中一句写成全平台唯一事实；启用前按目标头文件与数值测试核对。
- **手写模板的同一冲突**：本地只读工作区的 `tmp_cute_ori.cuh:77` 以 `(a, b, accum)` 调用，`kernel_utils.h:23`（vllm/testgen 两份字节相同文件）以 `(b, a, accum)` 调用；本地模板不是 mcTlass SDK，其复算与来源哈希见 [c500-gemm-hardware-envelope](c500-gemm-hardware-envelope.md)。

## 性能指标口径

| 指标 | 数值/口径 | 来源类型 | 用途与限制 |
|---|---|---|---|
| `fmma` 延迟 | 32 cycles | source-reported | 单条 MMA 依赖链延迟；不要与普通指令 issue 间隔混淆 |
| 普通指令 issue 间隔 | 大多数约 4 cycles | source-reported | 发射/流水口径，不是 MMA 延迟；可穿插其它指令掩盖 |
| FP32 MMA 工作量 | 16×16×4×2 = 2048 FLOP/指令 | source-reported | 由 16x16x4 FP32 MMA 推导；用于吞吐核算 |
| FP32 MMA 峰值（推导） | 29.952 TFLOPS @1125 MHz；25.426 TFLOPS @955 MHz | inferred（`2048 FLOP × 104 AP × 4 PEU / 32 cycles × f`，假设 4 PEU/AP） | 不是实测峰值，也不等于标称 FP32 ~15 TFLOPS（不同口径/层级） |
| 单 wave 协作 | 64-thread wave 完成 16x16 输出 tile；每线程 4 个 FP32 C 值 | source-reported | C accumulator 每 tile 4 MTREG/线程；大 tile/多累加器快触 256 MTREG/wave 上限 |
| 核心频率口径 | 1125 MHz observed vs 955 MHz 文档口径 | runtime-observed vs source-reported | 两个频率给出不同推导峰值；见 [c500](c500.md) 性能指标口径 |

## 适用条件与反例

- 不要把 16x16x32 atom 名称推断为单条 K=32 硬件 MMA；FP16/BF16 版本是两条 K=16 指令组合。
- 不要在 xcore1000（C500）上假设 16x16x32 INT8 atom 可用，除非检查已安装 SDK 头文件并实际按 xcore1000 编译；头文件门控在 xcore1500。
- 16x64x16 FP16/BF16 是 flashattn 消费者 atom，不在基础 C500 builtin 清单中，应按模板组合处理并核对目标头文件。
- 操作数/lane 映射（tid 公式与 v4f16 内部 lane 顺序）属于源文档重建，部分字节序/lane 顺序未确认，不能在未验证情况下用于位精确重排。

## 16×16 MMA 分片与 BF16 偶数舍入

- 一条 C500 MMA 对应 16×16 输出块，整波 64 线程平均每线程 4 个累加元素；核对 A 行主序与 B 列主序。K 预取到寄存器后再进 WSM，换槽前等待上一轮读完。
- FP32 回写 BF16 时，有限数按保留位奇偶决定中点方向（round-to-nearest-even）：位型 `0x3f808000` 恰在两个 BF16 值中间且保留低位为偶数，向下得 `0x3f80`；`0x3f818000` 保留低位为奇数，向上得 `0x3f82`。
- NaN 与溢出须另查目标语义，不能由上述有限数规则外推（来源：`all/metax-c500/c500-mma-bf16.md`）。

## 契约与变体核对

- 本卡无 contracts/variants 条目；接口/版本范围见核心结论与证据边界，历史行级引用见下方固定旧 Wiki 技术参考。

## 证据与验证边界

- C500 运行时 64-thread wave、104 AP 来自 `sources/experiments/exp-c500-device-query.md`；builtin 形状来自旧 Wiki `sources/docs/metax-gemm-optimization.md` 与消费者源码记录（source-reported）。
- 消费者 atom 的 stacked 实现与 xcore gating 来自 `sources/repos/flashmla/kernel-traits.md`、`sources/repos/flashattn/kernel-traits.md` 与 `sources/repos/mctlass/README_MX.md` 的固定旧 Wiki 记录。
- 本卡未编译或运行任何 MMA 探针；lane 布局图是旧论文档重建，明确标注未确认项。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/matrix-compute.md#L1-L255)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：builtin 操作数类别与部分 lane/byte 顺序未由本仓头文件或编译探针核实，属于 source-reported/重建；`__builtin_mxc_mma_16x16x32i8` 在 C500/xcore1000 的可用性未验证；消费者 atom 门控在 xcore1500；未运行任何 MMA 正确性或吞吐测试；C550/C600U 的 MMA 形状差异未验证。

## 详细技术参考（固定旧 Wiki 快照）

## C500 dense GEMM throughput

See the [full C500 dense GEMM sweep](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-dense-bf16-tflops.md)
for the measured torch and TileLang results, protocol, clock readings and
timing drift. The [dense-GEMM kernel page](../../../kernel/shared/operators/dense-gemm.md#performance)
carries the per-path numbers and scope.

## Overview

C500 executes matrix multiply-accumulate instructions in the MMA unit inside each AP.
A single MMA is a wave-wide operation: one 64-thread C500 wave cooperates on one
16x16 output tile, whereas an NVIDIA A100 uses a 32-thread warp and two
`m16n8k16` instructions to cover the same 16x16 tile. This page records the
instruction shapes, the consumer atom names, and the traps that arise when an agent
mistakes an ArchTag or an FP8 GEMM instruction for a chip-level capability.

## Hardware Model

| Fact | C500 value | Evidence |
|---|---|---|
| Executing unit | MMA unit per AP; matrix work shares issue slot 2 with vector ALU | source-reported (`doc-metax-c500-architecture`; `doc-metax-gemm-optimization`) |
| Threads per MMA | 64, one full wave | source-reported |
| FP32 MMA work | one 16x16x4 MMA = 2048 FLOP | source-reported |
| MMA latency | `fmma` takes 32 cycles; most other instructions issue every 4 cycles | source-reported |
| Result placement | C accumulator is 4 FP32 values per thread for a 16x16 tile | source-reported |
| A100 comparison | 32 threads, two `m16n8k16` instructions for a 16x16 FP16 tile | source-reported |
| BF16 conversion | 旧 Wiki 记录 consumer macro 用软件 RNE + `__builtin_mxc_byte_perm`；public `mctlass/bfloat16.h:77-79` 的 `convert(float)` 在 MACA 下用 `__float2bfloat16`，显式构造函数的 `cvt.rn.bf16.f32` asm 在 `#if 0` 内；SDK-only `numeric_conversion.h` 按 `__MACA_ARCH__` 分支（1000 byte-perm；1500/1600 `__builtin_mxc_cvt_f32tobf16`） | source-reported / header（旧 Wiki 与 public 快照）；关系与数值等价性待核实，见“操作数顺序与转换冲突” |

## Supported Instructions/APIs

### Builtin instruction shapes

The names below follow the C500 builtin index
(`metax_kernelopt_wiki/wiki/ref/maca-builtins.md:17-27` and
`wiki/optimize/gemm-optimization.md:92-102`). Operand classes are the documented
vector classes, not a compile audit of every overload.

| Builtin | Input precision | A operand | B operand | Accumulator | K per instruction | Notes |
|---|---|---|---|---|---|---|
| `__builtin_mxc_mma_16x16x4f32` | FP32 | float | float | v4f32 | 4 | Base FP32 MMA; 2048 FLOP per instruction; `fmma` 32 cycles |
| `__builtin_mxc_mma_16x16x16f16` | FP16 | v4f16 | v4f16 | v4f32 | 16 | FP16 in, FP32 accumulate |
| `__builtin_mxc_mma_16x16x16bf16` | BF16 | v4f16 | v4f16 | v4f32 | 16 | BF16 in, FP32 accumulate |
| `__builtin_mxc_mma_16x16x8tf32` | TF32 | v2f32 | v2f32 | v4f32 | 8 | TF32 input |
| `__builtin_mxc_mma_16x16x16i8` | INT8 | int | int | v4i32 | 16 | INT8 in, INT32 accumulate |
| `__builtin_mxc_mma_16x16x16i8_clamp` | INT8 | int | int | v4i32 | 16 | INT8 plus clamp |
| `__builtin_mxc_mma_16x16x32i8` | INT8 | v2i32 | v2i32 | v4i32 | 32 | Wide-K INT8; atom gating differs by xcore target (below) |
| `__builtin_mxc_mma_16x16x32bf8` | BF8 | - | - | - | 32 | BF8 input; source index gives no operand classes |
| `__builtin_mxc_mma_16x16x32f8` | F8 | - | - | - | 32 | FP8 input; source index gives no operand classes |
| `__builtin_mxc_mma_16x16x4f64` | FP64 | double | double | v4f64 | 4 | Double precision |

Evidence: `doc-metax-gemm-optimization`; exact workbench paths
`old-source:metax_agent4kernel/metax_kernelopt_wiki/wiki/ref/maca-builtins.md:17-27`
and `.../wiki/optimize/gemm-optimization.md:92-102`. These are source-reported
interface facts, not a header audit of the installed SDK.

### Consumer atoms and their composition

The bundled mcTlass in FlashMLA/flashattn exposes `MACA_*` atoms in
`csrc/mctlass/include/cute/arch/mma_sm80.hpp`. A "16x16x32" atom name does not always
mean one 16x16x32 instruction.

| Atom | Geometry | Implementation in the header | xcore gating in the header | Locator |
|---|---|---|---|---|
| `MACA_16x16x16_F32F16F16F32` | 16x16x16 FP16 | one `__builtin_mxc_mma_16x16x16f16(b, a, ...)` | no guard shown | `mma_sm80.hpp:147-171` |
| `MACA_16x16x32_F32F16F16F32` | atom named 16x16x32 FP16 | **two** stacked 16x16x16 calls, K0 then K1 | no guard shown | `mma_sm80.hpp:174-206` |
| `MACA_16x16x16_F32BF16BF16F32` | 16x16x16 BF16 | one BF16 MMA | no guard shown | `mma_sm80.hpp:528-553` |
| `MACA_16x16x32_F32BF16BF16F32` | atom named 16x16x32 BF16 | stacked composition | no guard shown | `mma_sm80.hpp:555` |
| `MACA_16x16x16_I32I8I8I32` | 16x16x16 INT8 | one `__builtin_mxc_mma_16x16x16i8` | `CUTE_MACA_XCORE1000_ENABLED` | `mma_sm80.hpp:281-291` |
| `MACA_16x16x32_I32I8I8I32` | 16x16x32 INT8 | one `__builtin_mxc_mma_16x16x32i8` | `CUTE_MACA_XCORE1500_ENABLED` | `mma_sm80.hpp:295-316` |
| `MACA_16x64x16_F32F16F16F32` | 16x64x16 FP16, C = float[16] | flashattn-specific wide-N atom | not checked | `mma_sm80.hpp:211`; flashattn `kernel_traits.h:35-38` |
| `MACA_16x64x16_F32BF16BF16F32` | 16x64x16 BF16 | flashattn-specific | not checked | `mma_sm80.hpp:592` |

Consequences for agents:

1. A 16x16x32 FP16/BF16 "instruction" in consumer code is a two-instruction atom,
   not a wider single MMA. Do not infer a 32-deep hardware K from the atom name.
2. The bundled 16x16x32 INT8 atom is compiled only under
   `CUTE_MACA_XCORE1500_ENABLED`. The C500 builtin index still lists
   `__builtin_mxc_mma_16x16x32i8`; that does not prove this atom is usable on C500.
   Verify the installed SDK header and compile for xcore1000 before relying on it.
3. 16x64x16 is a consumer atom used by flashattn, not part of the base C500 builtin
   list. Treat it as a template composition unless the target header says otherwise.

### Operand and lane layouts

| Geometry | A per thread | B per thread | C per thread | Lane mapping | Confidence |
|---|---|---|---|---|---|
| 16x16x4 FP32 | 1 FP32 in 1 MTREG | 1 FP32 in 1 MTREG | 4 FP32 in 4 MTREG | `A[row][k] -> tid = k*16 + row`; `B[k][col] -> tid = k*16 + col`; C rows 0-3 on tid 0-15, 4-7 on 16-31, 8-11 on 32-47, 12-15 on 48-63 | source-reported; diagram reconstructed |
| 16x16x16 FP16/BF16 | 4 FP16 in 2 MTREG | 4 FP16 in 2 MTREG | 4 FP32 in 4 MTREG | `tid = (k_base/4)*16 + row`, `k_base` in {0,4,8,12}; B analogous with `col` | source-reported; whether lane0..3 inside `v4f16` map to increasing K is unconfirmed |
| 16x16x16 INT8 | 4 INT8 packed in 1 MTREG | 4 INT8 packed in 1 MTREG | 4 INT32 in 4 MTREG | same `k_base/4*16 + row/col` mapping | source-reported; byte order inside the packed `int` is unconfirmed |

Sources: `metax_kernelopt_wiki/wiki/ref/mma-fp32-in-fp32-out-16x16x4-layout.md`,
`.../mma-fp16-in-fp32-out-16x16x16-layout.md`,
`.../mma-int8-in-int32-out-16x16x16-layout.md`, summarized by `doc-metax-gemm-optimization`.
Layout diagrams are reconstructions; the lane-order caveats are explicit in the source.

### ArchTag is not a chip

| Tag / name | What it is | What it does not prove |
|---|---|---|
| `Sm50`, `Sm60`, `Sm70`, `Sm75`, `Sm80`, `Sm86` | mcTlass policy tags in `mctlass/arch/arch.h`, each with a CUDA `kMinComputeCapability` number; `Sm80` is `80` | Not a MACA chip ID and not proof that C500 implements NVIDIA SM80 features |
| `cute/arch/mma_sm80.hpp` | File name inherited from the CUTLASS/CuTe lineage | Does not mean the atoms are NVIDIA instructions; the `MACA_*` atoms call `__builtin_mxc_mma_*` |
| `Sm90` headers in bundled mcTlass | NVIDIA CUTLASS path present in the bundle | Not used by the xcore1000/xcore1500 kernels; `kernel_traits_sm90.h` includes an unavailable `cutlass/cutlass.h` |
| Runtime compute capability `8.0` | MACA compatibility number reported for C500 | Not NVIDIA SM 8.0; do not assume `cvt.rn.bf16.f32`, `cp.async` wait-group semantics, or sparse tensor-core features |

Exact locators: `mcTlass/include/mctlass/arch/arch.h:67-90` defines the Sm tags;
`repo-mctlass-readme-mx` documents that the public standalone snapshot is MCTLASS
2.10-era and lacks the `cute/` atoms that consumer bundles add; `repo-flashattn-kernel-traits`
notes that `kernel_traits_sm90.h` is the NVIDIA path and is not used by xcore kernels.

### C500 FP8 KV counterexample

An FP8 MMA instruction is not an FP8 attention or KV-cache capability. FlashMLA
contains explicit rejections:

```cpp
// FlashMLA csrc/flash_api/flash_api.cpp
TORCH_CHECK(false, "Sparse fp8 MLA is not supported.");          // :69-70
TORCH_CHECK(!is_fp8_kvcache, "FP8 KV Cache is not supported.");  // :85
TORCH_CHECK(!is_fp8_kvcache, "flash mla with kvcache api not support fp8 now"); // :122
```

flashattn likewise has INT8 KV dequant and no FP8 KV path (`repo-flashattn-kernel-traits`).
The C500 builtin index nevertheless lists `16x16x32f8` and `16x16x32bf8`. The correct
conclusion is: generic FP8 GEMM instructions may exist and be usable, while FP8 KV
attention was explicitly rejected by the consumer implementation on C500. Always check
the operator path, not just the MMA table.

## Memory/Execution Constraints

| Constraint | Rule | Evidence |
|---|---|---|
| Wave cooperation | one 64-thread wave per 16x16 MMA; A/B/C fragments are distributed across all 64 lanes | source-reported |
| Accumulator footprint | 4 FP32 MTREGs per 16x16 tile per thread | source-reported |
| Per-wave register budget | 256 MTREG maximum; large M/N tiles and multiple accumulators consume it quickly | source-reported |
| MMA latency | `fmma` 32 cycles; most instructions 4 cycles; interleave global loads with the current MMA and keep enough MMAs per loop | source-reported |
| K tail | predicate the K tail; `MACA_ICMP_SLT` is used for K-tail protection in the builtin mapping | source-reported |
| Shared layout | consumer attention kernels use 424/242/333 swizzles; xcore1500 uses `LDS_TRANS` plus K242, xcore1000 uses plain copies | source-reported (`repo-flashmla-kernel-traits`) |
| FP32 work per MMA | 16 x 16 x 4 x 2 = 2048 FLOP for one 16x16x4 instruction | source-reported |
| BF16 conversion | 旧 Wiki 记录 consumer macro 用软件 rounding 加 byte permute；public `bfloat16.h` 与 SDK `numeric_conversion.h` 另见 `__float2bfloat16`/`__builtin_mxc_cvt_f32tobf16` 路径（见上文“操作数顺序与转换冲突”）；预算转换指令时按目标架构核对 | source-reported / header（冲突待核实） |

## C500/C550 Differences

| Property | C500 | C550 | Rule |
|---|---|---|---|
| MMA matrix | source-reported table above | family-inherited C500 shapes | Start from the C500 table; confirm the selected atom on a C550 build. |
| FP8 | FP8 MMA builtins listed; FP8 KV rejected by FlashMLA | C500-class FP8 GEMM family-inherited; FP8 attention/KV restricted (sparse-SWA fp8 KV rejected, source-reported) | Do not enable FP8 attention/KV without a C550 correctness run. |
| FP4 | not recorded in this C500 page | unknown | C600U FP4 claims do not transfer. |
| Wave per MMA | 64 | 64 (family-inherited) | Starting assumption; confirm on C550. |
| Compile target | xcore1000 / `__MACA_ARCH__` 1000 | xcore1000 (C500/C550) | Same platform target. |

### Adjacent C600U (not C500/C550 evidence)

| Claim | Value | Evidence |
|---|---|---|
| Native FP8 + FP4 | claimed, not retested | `doc-metax-c600u-profile` (commit-message claim) |
| FP8 pack builtin | `__builtin_mxc_cvt_pk4_f32tof8` gated by `__MACA_ARCH__ >= 1600 && < 1700` | `mcoplib/op/scale_dynamic_quant.cu:67-85`; `doc-mcoplib-c600-optimization-guide` |
| FP8 MMA geometry | 16x16x32, source-reported | `data/chip-capabilities.yaml` c600u row; `doc-mcoplib-c600-optimization-guide` |
| FP4 MMA geometry | unknown | `data/chip-capabilities.yaml` |

C600U compile-target evidence is itself conflicted: mcoplib comments equate
`__MACA_ARCH__ == 1600` with C600-U, while the chip-capability registry lists
`xcore1500` as a source-reported C600U target. See `hw-compiler-targets`. Do not
resolve that conflict by assuming C550 behaves like either.

## Compiler and SDK Requirements

| Item | C500 | C550 |
|---|---|---|
| Intrinsic family | `__builtin_mxc_mma_*` via mxcc / cu-bridge | unknown |
| Header atoms | `MACA_16x16*` in bundled mcTlass `cute/arch/mma_sm80.hpp`; standalone public mcTlass lacks them | unknown |
| Device image | `xcore1000` (source-reported) | unknown |
| `__MACA_ARCH__` | 1000 | unknown |
| SDK / compiler on verified host | MACA 3.8.2.6, mxcc 1.0.0 | unknown |

Header-backed call shape (from the bundled atom, not a standalone compilable sample):

```cpp
// csrc/mctlass/include/cute/arch/mma_sm80.hpp:169
VectorType a = {a0, a1};   // 4 FP16 in two 32-bit registers
VectorType b = {b0, b1};   // 4 FP16 in two 32-bit registers
auto result = __builtin_mxc_mma_16x16x16f16(b, a, {c0, c1, c2, c3});
```

Guard architecture-specific paths explicitly; do not key on `Sm80`:

```cpp
#if defined(__MACA_ARCH__) && (__MACA_ARCH__ == 1000)
    // xcore1000 path: C500 device image (source-reported mapping).
    // Select the MACA_16x16x16 atom for the target dtype here.
#elif defined(__MACA_ARCH__) && (__MACA_ARCH__ == 1500)
    // xcore1500 path: source-reported C600 mapping, not C550.
    // Verify the atom and operand types in the target SDK headers.
#endif
```

## Evidence

| Source ID | Exact path or locator | Supports |
|---|---|---|
| `doc-metax-gemm-optimization` | `old-source:metax_agent4kernel/metax_kernelopt_wiki/wiki/optimize/gemm-optimization.md:88-120` | MMA variant table, 64-thread wave per MMA, 2048 FLOP, 32-cycle `fmma`, A100 comparison |
| Workbench builtin index | `old-source:metax_agent4kernel/metax_kernelopt_wiki/wiki/ref/maca-builtins.md:17-27`; `.../wiki/ref/mma-*-layout.md` | Builtin names, operand classes, layout diagrams |
| `repo-flashmla-kernel-traits` | `sources/repos/flashmla/kernel-traits.md`; `old-source:FlashMLA-b246af19/csrc/flash_kernel/kernel_traits.h:27-34`; `FlashMLA/csrc/mctlass/include/cute/arch/mma_sm80.hpp:147-316` | MACA atoms, 16x16x32 composition, xcore int8 gating, swizzles |
| `repo-flashattn-kernel-traits` | `sources/repos/flashattn/kernel-traits.md`; `old-source:flashattn-8f27984/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:26-38` | 16x64x16 atom, INT8 KV dequant, no FP8 KV, Sm90 header is NVIDIA-only |
| `repo-mctlass-readme-mx` | `sources/repos/mctlass/README_MX.md`; `public-mcTlass-3d125cdd/include/mctlass/arch/arch.h:67-90`; `mcTlass/include/mctlass/gemm/warp/mma_tensor_op_tile_iterator.h:139` | Sm50..Sm86 ArchTags, 32-thread template warp, standalone lacks cute atoms |
| `doc-metax-c550-profile` | `sources/docs/metax-c550-profile.md`, "计算约束" | FP8 not listed, sparse-SWA fp8 KV rejected, no C550 MMA table |
| `repo-flashmla-readme` | `sources/repos/flashmla/README.md`; `old-source:FlashMLA-b246af19/csrc/flash_api/flash_api.cpp:69-122` | FP8 KV rejection strings |
| `doc-mcoplib-c600-optimization-guide` | `mcoplib-39511c53/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:1015-1022` | C600-U `__MACA_ARCH__ == 1600` and packed FP8 conversion, adjacent scope |
| `exp-c500-device-query` | `sources/experiments/exp-c500-device-query.md` | C500 compute capability 8.0 as a MACA compatibility number |

## Related Techniques

Matrix-compute prerequisites:

- `technique-shared-memory-tiling` and `technique-swizzling` — operand staging and layout.
- `technique-double-buffering` and `technique-software-pipeline` — multistage overlap.
- `technique-split-k` — K-parallel accumulation.
- `technique-register-budgeting` — accumulator and per-wave MTREG limits.
- `technique-epilogue-fusion` — applying scale/bias without a round trip.

All depend on the operand layout caveats above and on the per-wave MTREG cap.

## Related Kernels

Matrix instructions are consumed by these kernel pages:

- FlashMLA MLA decode (MACA_16x16x16/32 FP16/BF16 atoms, INT8 16x16x32 atom on
  xcore1500) (`repo-flashmla-kernel-traits`).
- flashattn FA2 forward/backward, including the 16x64x16 atom
  (`repo-flashattn-kernel-traits`).
- mcTlass GEMM templates and device GEMM (`repo-mctlass-readme-mx`).

## 相关卡与参考

- [hw-c500](c500.md)
- [hw-c550](c550.md)
- [hw-maca-execution-model](maca-execution-model.md)
- [hw-memory-hierarchy](memory-hierarchy.md)
- [hw-compiler-targets](compiler-targets.md)
- [hw-c500-gemm-hardware-envelope](c500-gemm-hardware-envelope.md)
- [hw-metax-hardware-model-lookup](metax-hardware-model-lookup.md)
- [hw-c600u-software-evidence](c600u-software-evidence.md)
- [mctlass-arch-mma](../../../kernel/mctlass/apis/mctlass-arch-mma.md)
- [mctlass-threadblock-mma](../../../kernel/mctlass/apis/mctlass-threadblock-mma.md)
- [mctlass-warp-mma](../../../kernel/mctlass/apis/mctlass-warp-mma.md)
- [shared-memory-tiling](../../../kernel/shared/optimizations/shared-memory-tiling.md)
- [register-budgeting](../../../kernel/shared/optimizations/register-budgeting.md)
- 旧 Wiki 固定来源：`wiki/hardware/matrix-compute.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：maca, metax, xcore, hardware, matrix-core, mma, mctlass, arch-tag, tensorop-layout, limitations。

## 源仓补充

需要查源仓 builtin 清单、F32→BF16 转换 builtin/软件宏冲突与操作数顺序三方佐证时，跳到 [hardware-conflict-register-and-verification-plan](hardware-conflict-register-and-verification-plan.md)。本卡保留公开来源结论；引用源仓细节时请连同该卡的证据边界一起阅读。
