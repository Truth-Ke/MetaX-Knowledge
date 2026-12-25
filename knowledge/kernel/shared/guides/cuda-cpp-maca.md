---
type: Guide
title: MACA 上的 CUDA 兼容 C++ 指南
description: MACA 接受 CUDA 兼容 C++ 子集，但执行模型、wave 宽度、内建指令与共享内存约束不同；移植不是 nvcc 到 mxcc 的纯替换。
tags:
- task.migration
- task.implementation
- topic.architecture
- topic.hardware
- topic.compilation
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/languages/cuda-cpp-maca.md
  locator: wiki/languages/cuda-cpp-maca.md
- key: exp-c500-device-query
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L57-L117
  locator: sources/experiments/exp-c500-device-query.md#L57-L117
- key: doc-c500-architecture
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-architecture.md#L1-L41
  locator: sources/docs/metax-c500-architecture.md#L1-L41
- key: doc-hw-limitations
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-hw-limitations.md#L1-L31
  locator: sources/docs/metax-c500-hw-limitations.md#L1-L31
- key: doc-compiler
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-mxmaca-language-compiler.md#L1-L34
  locator: sources/docs/metax-mxmaca-language-compiler.md#L1-L34
- key: sdk-env
  role: constraint
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md#L1-L80
- key: code-mcflashinfer-arch
  role: implementation
  snapshot: practice-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla.cuh#L31-L39
  locator: include/flashinfer/attention/mla.cuh#L31-L39; prefill_utils.cuh#L107
- key: code-mcoplib-builtins
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/Hgemm_common.cuh#L20-L90
  locator: op/vllm/quantization/gptq/Hgemm_common.cuh#L20-L90; kernel/fused_moe_gate_deepseek.cuh#L8
- key: code-mcoplib-ptx
  role: constraint
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/dsv3_fused_a_gemm.cu#L75-L666
  locator: op/vllm/dsv3_fused_a_gemm.cu#L75-L666
- key: doc-mcoplib-c500-guide
  role: supporting
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L152-L163
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L152-L163
aliases:
- lang-cuda-cpp-maca
- cuda-cpp-maca
- maca
- cuda-cpp
- mxcc
- wave64
- builtin
- porting
- async-copy
- mma
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: c500-execution-facts
  kind: doc
  section: 执行模型要点
  scope:
    platforms:
    - c500
  evidence:
  - exp-c500-device-query
  - doc-c500-architecture
  note: C500 运行时查询确认 104 AP、wave 64、每块最多 1024 线程、每 AP 2048 线程、每 AP/块 64 KiB 共享内存；4 PEU/AP 与 32 bank 来自架构文档（source-reported，非运行时查询）。
- id: maca-arch-macro-and-builtins
  kind: code
  section: 后端条件编译与 MACA 内建
  scope:
    platforms:
    - c500
  evidence:
  - code-mcflashinfer-arch
  - code-mcoplib-builtins
  - old-wiki
  locator: include/flashinfer/attention/mla.cuh#L31-L39; op/vllm/quantization/gptq/Hgemm_common.cuh#L20-L90
  note: 消费者代码用 __MACA_ARCH__ 分支（1000/1008、1500、1600）；mcoplib/McFlashInfer 实际使用 __builtin_mxc_ldg/store/arrive/mma_16x16x16bf16/rcpf 等内建；__MACA__ 与 USE_MACA 不是可靠设备宏。
- id: cuda-ptx-is-not-proof
  kind: code
  section: 移植检查清单与反例
  scope:
    platforms:
    - c500
  evidence:
  - code-mcoplib-ptx
  - doc-compiler
  - old-wiki
  locator: op/vllm/dsv3_fused_a_gemm.cu#L75-L666
  note: mcoplib 部分文件仍含 mma.sync/cp.async/mbarrier/griddepcontrol PTX，不能证明原生 MACA 支持；移植需替换 32-lane 假设/重写内建路径并记录 mxcc 目标。
gaps: []
---
# MACA 上的 CUDA 兼容 C++ 指南

MACA 接受较大的 CUDA 兼容 C++ 子集，但执行模型、wave 宽度、内建指令与资源约束不同。把代码从 NVIDIA 移植到 MACA 不是把 `nvcc` 换成 `mxcc` 的纯替换；一个能编译的 `.cu` 文件也不等于正确或高效。以下内容以 C500 运行时查询与固定 SDK 3.8.2.6 消费者源码为主；C550 属同一 XCORE 1.0 家族但未在主机验证，C600U 是相邻产品。

## 执行模型要点

- **运行时查询事实（2026-11-30，C500，MACA 3.8.2.6）**：`ap_count=104`、`wave_size=64`、`max_threads_per_ap=2048`、`max_threads_per_block=1024`、共享内存每 AP 和每 block 均为 `65536 B`、寄存器每 AP `131072×32-bit`、L2 `8388608 B`；compute capability 报告为 8.0，是 MACA 兼容编号，不是 NVIDIA SM 8.0。
- **架构文档补充（source-reported）**：每 AP 4 个 PEU、每 PEU 16 lane、32 banks × 4 B 共享内存；不同文档对时钟/HBM 带宽/共享内存上限存在冲突（例如 64 KB vs 164 KB、1.55 TB/s vs 2.0 TB/s），数值约束应优先以运行时查询和实测为准。
- **wave 64**：按 32-lane CUDA warp 编写的归约、掩码与 `threadIdx.x % 32` 假设在 C500 上会出错或半空闲。但 mcoplib 在 head-wise 归约中也有 16-lane 子 warp shuffle（`__shfl_down_sync_16`）的局部优化；这是特定模式，不能替代通用 64-lane 归约，也不意味着可把 block 级归约随意改成 16 lane。

## 后端条件编译与 MACA 内建

```cpp
#if defined(__MACA_ARCH__)
  // MACA 设备代码
#else
  // NVIDIA 设备代码
#endif
```

- `__MACA_ARCH__` 的观察值：`1000/1008`（C500 家族）、`1500`（C600/xcore1500）、`1600`（C600U，见 mcoplib 的 vec_dtypes/C600 指南）。McFlashInfer 的 `include/flashinfer/attention/mla.cuh:31-39` 与 `prefill_utils.cuh:107` 直接按这些值分支。
- `__MACA__` 未出现在 mcoplib/attention 仓库的设备分支中；`USE_MACA` 是构建系统标志，不是可靠的设备代码宏。
- **观察到并使用的 MACA 内建（示例，不是完整 API 保证）**：
  - `__builtin_mxc_ldg_b32/b64/b128[_bsm][_predicator]` 与 `__builtin_mxc_stg_b*_predicator`（`mcoplib/op/vllm/quantization/gptq/Hgemm_common.cuh:20-80`）；
  - `__builtin_mxc_arrive` / `__builtin_mxc_barrier` / `__builtin_mxc_barrier_inst`；
  - `__builtin_mxc_mma_16x16x16bf16`（`Hgemm_common.cuh:86`）；
  - `__builtin_mxc_rcpf`（`kernel/fused_moe_gate_deepseek.cuh:8`）与 `__builtin_mxc_cvt_pk4_f32tof8`（`op/vllm/quantization/fused_kernels/fused_silu_mul_block_quant.cu:262`）。
- **NVIDIA inline PTX 不是兼容性证明**：`op/vllm/dsv3_fused_a_gemm.cu` 仍含 `mma.sync`（L75）、`cp.async`（L94）、`mbarrier`（L127 起）与 `griddepcontrol`（L335/L666）；这些路径经 CUDA bridge 运行，不代表原生 MACA 指令支持或移植等价。

## Warp 归约与 64-lane mask

```cpp
// C500：覆盖完整 64-lane wave，而不是 32-lane CUDA warp
for (int offset = 32; offset > 0; offset >>= 1) {
    val += __shfl_down_sync(0xffffffffffffffffULL, val, offset);
}
```

必须确认所选 SDK 的 `__shfl_*_sync` 接受 64 位 mask 且生成正确结果；先用小输入做与 CPU 参考的逐元素对比。不要仅凭代码能编译就假定 mask 语义与 NVIDIA 相同，也不要忽略 16-lane 局部模式与 64-lane 全 wave 归约的适用范围差异。

## 移植检查清单与反例

1. 把所有 32-lane 假设改为 64-lane wave 逻辑，检查 `& 31`、`/ 32`、mask 与偏移。
2. 替换 `__shfl_*_sync` 的 mask 与 offset，并测试归约正确性（含子 warp 特例的边界）。
3. 把 `cp.async` 替换为 MACA 内建路径或同步加载；确认所依赖 SDK 版本的 fallback 语义，不要把公共仓库或另一 SDK 版本的行为套用到当前安装。
4. 把 `mma.sync`/`wgmma` 替换为 mcTlass/TileLang/mcTriton 路径，或逐条验证 CUDA bridge 是否实际执行；含 `griddepcontrol` 的代码需单独审计。
5. 检查共享内存预算（C500 每 AP 64 KiB，另有文档冲突需留意）与 stage 数，避免 stage tile 占满预算导致 occupancy 下降。
6. 检查 `__launch_bounds__`、寄存器压力与 private memory 溢出（C500 溢出到片外 Private Memory，表现为 `ldp`/`.local`/`st.local`）。
7. 用 `mxcc` 重新构建，记录目标与完整命令；不要复用 `-arch=sm_80`，应使用 MACA 目标参数或 `cucc` bridge。
8. 重新做正确性验证，报告 max abs/relative/RMS 误差，不要只用 cosine；同时记录环境（SDK/KMD/mxcc/torch）与输入形状。

**反例：**
- “能编译就说明支持”：`mxcc` 成功不代表运行时掩码、内建或 PTX bridge 正确。
- “把 `__MACA__` 当宏”：消费者仓库未见使用；错误分支会导致编进 NVIDIA 路径。
- “所有 64-lane 归约必须重复 64 次 shuffle”：子 warp 优化有局部适用场景，但需要单独验证且不通用。
- “`Sm80` 标签说明是 NVIDIA 架构”：mcTlass 的 `Sm80` 只是模板标签；实际 kernel 发 MACA 内建。

## 参考与旧链接

- 旧 Wiki 页面：[cuda-cpp-maca](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/languages/cuda-cpp-maca.md)（`lang-cuda-cpp-maca`）
- 相关卡：[lang-mxcc](mxcc.md)、[lang-mctlass](mctlass.md)、[migration-cuda-to-maca](../interoperability/cuda-to-maca.md)、[technique-wave-reduction](../optimizations/wave-reduction.md)、[hw-maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)
- 旧来源：`sdk-maca-3-8-2-6`、`exp-c500-device-query`、`doc-metax-mxmaca-language-compiler`、`doc-metax-c500-hw-limitations`、`repo-maca-samples-readme`、`repo-mcoplib-readme`
- 旧结构化字段：`reproducibility: snippet`、`confidence: verified`；`evidence_basis`：C500 运行时设备查询与已安装 SDK/mxcc 版本为主，语言/编译器行为部分来自厂商文档；无 C550 主机。
