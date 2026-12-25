---
type: Guide
title: 'MACA 跨芯片架构约束、宏/镜像分派与 104 AP 调度基线'
description: 13 仓固定源码的 xcore1000/1008/1500/1600/1610 宏与镜像分派矩阵、C600-U target 冲突消解（ISA 15.x/16.x 两代镜像）、跨芯片硬件参数与证据等级、gpuBenchmark/maca-samples 实测口径、StaticActiveWarp 与 Slot 2/GVM/BSM 约束方程及跨仓运行时陷阱；status draft，未在 C600-U 上机验证。
tags:
- task.lookup
- task.design
- task.validation
- topic.hardware
- topic.architecture
- topic.compilation
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: mcoplib-arch-quant
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/scale_dynamic_quant.cu#L67-L87
  locator: op/scale_dynamic_quant.cu
  role: implementation
- key: mcoplib-arch-triton
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py#L16-L37
  locator: mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py
  role: implementation
- key: mcoplib-arch-gdn
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/chunk_gated_delta_rule_fwd_h_native.cu#L44-L51
  locator: op/chunk_gated_delta_rule_fwd_h_native.cu
  role: implementation
- key: mcoplib-arch-tilelang
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/tilelang_mhc_post.py#L17-L18
  locator: mcoplib/tilelang_mhc_post.py
  role: implementation
- key: mcoplib-cmake
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L300-L308
  locator: CMakeLists.txt
  role: constraint
- key: mcoplib-c600-guide
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L24-L50
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: mcoplib-moe-routing
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L155-L162
  locator: op/moe_init_routing_v4.cu
  role: implementation
- key: sglang-dcp-merge
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py#L123
  locator: python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py
  role: implementation
- key: sglang-humming-maca
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/maca.py#L161-L164
  locator: python/sglang/srt/layers/quantization/humming/maca.py
  role: implementation
- key: flashattn-cute-copy
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/mctlass/include/cute/arch/copy_sm80.hpp#L43-L45
  locator: csrc/mctlass/include/cute/arch/copy_sm80.hpp
  role: header
- key: mcflashmla-cute-copy
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/mctlass/include/cute/arch/copy_sm80.hpp#L41-L43
  locator: csrc/mctlass/include/cute/arch/copy_sm80.hpp
  role: header
- key: mcflashinfer-cute-copy
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/3rdparty/mcTlass/include/cute/arch/copy_sm80.hpp#L39-L40
  locator: 3rdparty/mcTlass/include/cute/arch/copy_sm80.hpp
  role: header
- key: mcflashinfer-prefill-utils
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/prefill_utils.cuh#L107-L116
  locator: include/flashinfer/attention/prefill_utils.cuh
  role: implementation
- key: gpubenchmark-device-query
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/utils/cudaDeviceQuery.h#L60-L91
  locator: utils/cudaDeviceQuery.h
  role: implementation
- key: maca-samples-shared
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/sharedMemory/sharedMemory.cpp#L30-L108
  locator: 0_Introduction/sharedMemory/sharedMemory.cpp
  role: example
- key: mcpytorch-loops
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h#L293-L296
  locator: aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h
  role: implementation
- key: vllm-async-util
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/async_util.cuh#L24-L31
  locator: csrc/libtorch_stable/async_util.cuh
  role: implementation
- key: mccl-device
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/include/device.h#L62-L69
  locator: src/include/device.h
  role: header
- key: mcsparse-config
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/include/mcsp_config.h#L4-L8
  locator: mcsparse/src/include/mcsp_config.h
  role: header
- key: mctlass-memory
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L44-L53
  locator: include/mctlass/arch/memory_sm80.h
  role: header
aliases:
- cross-chip-arch-constraints
- maca-cross-chip-arch
- MACA 跨芯片架构约束
- xcore1600
- xcore1610
- C600-U target 冲突
- StaticActiveWarp
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: c600u-target-conflict-resolution
  kind: code
  section: C600-U target 冲突消解：xcore1500 / xcore1600 / xcore1610
  scope:
    platforms:
    - c600u
  evidence:
  - mcoplib-arch-quant
  - mcoplib-arch-triton
  - mcoplib-arch-gdn
  - mcoplib-cmake
  - mcoplib-arch-tilelang
  - sglang-dcp-merge
  note: xcoreNNNN 由 mcExtDeviceGetAttribute 的 IsaMajor/IsaMinor（attr 6/7）拼成 `xcore{major:02d}{minor:02d}`；mcoplib 注释把 1600..1699 绑定 C600-U/C600，sglang 以 --offload-arch=xcore1610 编译 C600 barrier；C600-U/C600-UL 属于 ISA 16.x，xcore1500 为旧 15.0 镜像；不能写死单一 target。
- id: cross-chip-hardware-params
  kind: doc
  section: 跨芯片硬件参数与证据等级
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-c600-guide
  - mcoplib-arch-tilelang
  - mcoplib-moe-routing
  note: C500 运行时值为 104 AP/wave64/64 KiB/131072×32-bit/8 MiB L2；C600-U 仅 source-reported（128 KB SMEM、shuffle 子组 16、64K 32-bit 寄存器、L1 32 KB、L2 2 MB、物理 AP 32/64 与 mpc=28/32 冲突）；xcore1500 只有 128 KiB 动态 SMEM 与 ISA 0x1500 口径，无主机验证；C550 family-inherited。
- id: lds-trans-and-runtime-gates
  kind: code
  section: LDS_TRANS、cp.async 与设备名/运行时分派
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - flashattn-cute-copy
  - mcflashmla-cute-copy
  - mcflashinfer-cute-copy
  - mcflashinfer-prefill-utils
  - mcoplib-moe-routing
  - sglang-humming-maca
  - vllm-async-util
  - mcsparse-config
  - mccl-device
  note: cute 的 cp.async 宏恒关闭；LDS_TRANS 在 flashattn 对 1500||1600 开、mcFlashMLA 仅 1500、McFlashInfer 用模板 bool；mcTlass/mcoplib/mcSparse/DeepEP 全仓无 MACA_ARCH_LDS_TRANS_ENABLED 命中；vLLM USE_MACA 把 cp.async 退化为同步 int4 且 WARP_SIZE 固定 32；设备名 “MetaX C600-U”/“MetaX C600-UL” 门控独立于编译宏。
- id: canonical-resource-equations
  kind: doc
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mcpytorch-loops
  - mcoplib-arch-quant
  - mcoplib-c600-guide
  note: StaticActiveWarp=min(floor(2048/mtreg), floor(800/streg))；104 STREG 得 7 waves/PEU；131072×32-bit=2048×2048-bit MTREG，STREG 3200/AP 单独统计不相加；SMEM 64/128 KiB；AP 5 发射槽 Slot 2 由 MMA 与 Vector ALU 共享；GVM ≤12 安全、BSM 16 条目且 sts 非连续发射。
- id: microbench-and-sample-scope
  kind: code
  section: gpuBenchmark 与 maca-samples 的实测口径
  scope:
    platforms:
    - c500
  evidence:
  - gpubenchmark-device-query
  - maca-samples-shared
  note: gpuBenchmark 在 METAX_GPU_ARCH 下 kWarpSize=64、CoreFrequency=1125 硬编码、d2d num_blocks=208=2×104 AP、full_block 2×NumSM 与 16×kWarpSize 线程；仓内无结果文件、max_bw 为未使用死变量；maca-samples 仅 0_Introduction API 样例，无微基准硬件常数。
- id: runtime-pitfalls
  kind: code
  section: 跨仓运行时陷阱
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mcpytorch-loops
  - vllm-async-util
  - mcoplib-arch-triton
  - mccl-device
  note: __syncwarp() 在 32-bit WARP_SIZE 定义下不能可靠同步 64-lane wave（mcoplib 测试记录 stale batch_idx）；mcPytorch 使用 64-bit mask 与 C10_WARP_SIZE=64；vLLM WARP_SIZE=32 与 32 线程逻辑路径并存；LL128 默认关闭源自 FakeHcclCap=119。
gaps:
- C600-U/C600-UL/xcore1600/xcore1610 无本仓主机查询（缺 mcExtDeviceGetAttribute 6/7、设备名与 multiProcessorCount 的一次性实机记录），ISA 映射与 AP 数 28/32/物理 32/64 仍为 source-reported。
- C600-U 的 MACA_ARCH_LDS_TRANS_ENABLED、shuffle width=16 与 64-lane wave 下 __syncwarp()/mask 语义未实测。
- gpuBenchmark 1125 MHz 常量只对 C500 主机成立；C600-U DVFS 514→1900 MHz 为指南口径。
---
# MACA 跨芯片架构约束、宏/镜像分派与 104 AP 调度基线

## 核心结论与适用边界

本卡把 13 个固定源码仓（`flashattn`、`mcFlashMLA`、`McFlashInfer`、`mcTlass`、`mcoplib`、`mcSparse`、`DeepEP`、`gpuBenchmark`、`maca-samples`、`mcPytorch`、`mccl-nccl`、`sglang`、`vLLM-metax`）的跨芯片证据合并为一份硬件约束与分派基线；C500 的 104 AP、Wave-64、64 KiB shared、131072×32-bit 寄存器、8 MiB L2、5 issue slots 等基础事实沿用 [c500](c500.md) 与 [memory-hierarchy](memory-hierarchy.md)，本卡只给跨芯片增量、冲突消解、精确方程与运行时陷阱。所有 `status: draft` 结论未经独立 stable 复核；C550/C600/C600-U/C600-UL 均无本仓主机验证。

- **C600-U 的编译 target 不是单一值**：`xcore1500`（旧 C600 口径/旧 registry）、`xcore1600`（mcoplib 注释/门控）、`xcore1610`（sglang 实证 barrier）在固定源码中同时存在；`xcoreNNNN` 是 ISA `(major, minor)` 的两位十进制拼接，说明 C600 族至少跨 ISA 15.x 与 16.x 两代镜像。
- **C500 与 C600-U 的硬件参数不可互推**：C600-U 的 128 KB SMEM/AP、16-lane shuffle 子组、64K 32-bit 寄存器、L1 32 KB、L2 2 MB、mpc 28/32 与 C500 的 64 KiB、8 MiB L2、131072×32-bit、104 AP 完全不同，且多为软件指南口径。
- **分派依赖运行时而不是单一宏**：mcoplib 的 CMake 同一编译单元发出四个 offload target；设备名 `"MetaX C600-U"`、`warpSize==64`、`getSMVersion()`、`__CUDA_ARCH__`（mxcc 未定义）共同决定分支；`__MACA_ARCH__` 数值门控只覆盖部分能力（如 FP8 pack）。
- **纯文档结论边界**：本卡不包含 C600-U 上机、编译或性能外推；所有推导周期/队列/占用率均标注为源码级方程或静态估算，见 [c600u-software-evidence](c600u-software-evidence.md)、[compiler-targets](compiler-targets.md)。

## C600-U target 冲突消解：xcore1500 / xcore1600 / xcore1610

### 固定源码证据链

| 方向 | 证据位置 | 事实 |
|---|---|---|
| `xcore1600 = C600-U` | `mcoplib/op/scale_dynamic_quant.cu:67-87` | 注释 “fp8_e4m3 uses the 4-wide HW pack `__builtin_mxc_cvt_pk4_f32tof8` (arch 1600 = C600-U)”；门控 `__MACA_ARCH__ >= 1600 && < 1700` |
| `xcore1600` 同侧 | `mcoplib/op/sglang/include/vec_dtypes.cuh:197-204` | 仅 `__MACA_ARCH__ == 1600` 启用 `cvt_pk4_f32tof8` |
| 指南把 1600 绑定 C600 | `mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:1019` | “C600 是 `__MACA_ARCH__==1600`（属用 `_cfg` 变体的区间）” |
| 构建同时发四镜像 | `mcoplib/CMakeLists.txt:300-308` | `_C` 目标同时发 `--offload-arch=xcore1000 --offload-arch=xcore1008 --offload-arch=xcore1500 --offload-arch=xcore1600`（另在 `:516-523,600-606,632-636` 重复） |
| `xcore1500 = 旧 C600` | `flashattn/csrc/mctlass/include/cute/config.hpp:60-66`；`mcFlashMLA/csrc/mctlass/include/cute/config.hpp:60-66` | `__MACA_ARCH__ == 1500` 定义 `CUTE_MACA_XCORE1500_ENABLED`；两仓 README/旧 Wiki 称 xcore1500 为 C600 |
| 第三值 `xcore1610` | `sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:123` | `mxcc -x maca --offload-arch=xcore1610` 编译 “validated C600 barrier”；文件号 `:1,107,136` 以 C600 门控 |
| 设备名门控 | `sglang/python/sglang/srt/layers/quantization/humming/maca.py:161-164` | 设备名必须为 `MetaX C600-U` 或 `MetaX C600-UL`，注释 “C600U reports CUDA compatibility 8.7” |
| 另一设备名门控 | `mcoplib/op/moe_init_routing_v4.cu:155-162` | `#ifdef USE_MACA` 下 `props->warpSize == 64 && strcmp(props->name,"MetaX C600-U")==0` 才启用 inverse sort；`:1857-1871`、`:1892-1898` 有其它设备名门控 |
| ISA 拼串机制 | `mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:16-37` | 读取 `libmcruntime.so` 的 `mcExtDeviceGetAttribute(..., 6/7)`（IsaMajor/IsaMinor），返回 `f"xcore{major.value:02d}{minor.value:02d}"` |
| C500 双镜像 | `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:44-51` | `kC500DeviceImage = (__MACA_ARCH__ == 1000) || (__MACA_ARCH__ == 1008)`；xcore1008 只是 C500 备用镜像，不是第二颗芯片 |

### 消解结论（source 推导，非实测）

1. `xcore1500`=ISA 15.0、`xcore1600`=ISA 16.0、`xcore1610`=ISA 16.10（minor 两位拼接；16.01 才会拼成 1601）。`xcore1000/1008` 为 C500 的 ISA 10.0/10.8 镜像。
2. 语料内 **C600 族至少有两代 ISA 镜像**：ISA 16.x 是当前 C600-U/C600-UL 线（mcoplib 注释/门控/triton 调优与 sglang 设备名门控），ISA 15.0 是更早的 C600 世代/回退镜像（被 `flashattn`/`mcFlashMLA`/`McFlashInfer` 的 cute 层与 mcoplib 四镜像构建保留）。
3. `flashattn/csrc/mctlass/include/cute/arch/copy_sm80.hpp:43-45`、`McFlashInfer/include/flashinfer/attention/prefill_utils.cuh:107-116` 的 `1500 || 1600` 双门控把 ISA 16.x 当作 1500 特性超集；`mcFlashMLA/csrc/mctlass/include/cute/arch/copy_sm80.hpp:41-43` 只开 1500，同一 C600-U 设备在两个注意力仓上的 LDS_TRANS/fast-bf16-cvt 开关可能不同。
4. 不能把 `xcore1500` 写死 C600-U，也不能把 `xcore1600` 写死 C600：`C600 族 = ISA 15.x/16.x`，`C600-U/C600-UL ⊂ ISA 16.x`（1600 与 1610 均出现在源码）；`xcore1610` 是 C600-U 还是 C600-UL 专属、1600 与 1610 是 SKU 还是步进差异，13 仓内无运行时查询可判定。
5. C600-U AP 报告口径内部冲突：c600 指南 `:32` 写物理 32 AP、设备 mpc 报 28，`:467` 写物理 64、设备报 mpc=28；`mcoplib/mcoplib/tilelang_mhc_post.py:17-18` 写死 `C600U_AP_COUNT = 28`、`C600UL_AP_COUNT = 32` 并按运行时 `multi_processor_count` 分支调参（`:130-167`）。软件实际按 28/32 两档调优，物理 32/64 是文档口径。

## 跨芯片硬件参数与证据等级

> 证据等级：**R**=runtime-verified（仅 C500，来自 [c500](c500.md) 的 2026-11-30 固定设备查询）；**S**=source-reported（源码/指南/注释）。C550/C600/C600-U/C600-UL 均无本仓主机验证。

| 维度 | `xcore1000`（C500；C550 family-inherited） | `xcore1008`（C500 备用镜像） | `xcore1500`（旧 C600 口径） | `xcore1600`（C600-U 口径） | `xcore1610`（sglang C600） |
|---|---|---|---|---|---|
| 产品对应 | C500（R）；C550 无独立 target | C500 分支（S，`chunk_gated_delta_rule_fwd_h_native.cu:44-51`） | C600（S，cute/README） | C600-U（S，`scale_dynamic_quant.cu:67-68`） | C600 barrier（S，`dcp_peer_merge_maca.py:123`） |
| ISA | 10.0（S，attr 6/7 推断） | 10.8（S） | 15.0（S） | 16.0（S） | 16.10（S） |
| AP 数 | **104**（R） | C500 分支，无独立值 | 无本仓数据 | 物理 32 或 64、设备 mpc=28（S，c600 guide `:32,467`；tilelang `:17`） | C600-UL mpc=32（S，tilelang `:18`）；无 1610 专属 AP 数据 |
| Wave / shuffle 子组 | wave=64（R）；SIMD-16 子组（S，C500 指南） | 同族 | 无单独记录 | wave=64、**shuffle 子组=16**（S，c600 guide `:35,133,466`） | 无数据 |
| 每 AP 线程/PEU | 2048 threads/AP（R/S）；4 PEU×8 wave×64 | 同族 | 未单独记录 | 4 PEU×8 warp×64=2048（S，c600 guide `:33-34,468`） | 无数据 |
| SMEM / AP | **64 KiB**（R） | 同族 | **128 KiB**（S，FlashMLA/flashattn 动态 smem 上限） | **128 KB/AP**，4 PEU 共享，多 block 平分（S，c600 guide `:43`） | 128 KiB 系（S） |
| 寄存器 / 上限 | 131072×32-bit/AP（R）；每 wave 256 MTREG/104 STREG（S） | 同族 | 无数据 | 64K 32-bit/AP、单线程 ≤255（S，c600 guide `:46,470`） | 无数据（triton 注释提及 255 regs） |
| L1 / L2 | L1 Vector 32 KB/AP（S，默认关）；L2 **8 MiB**（R） | 同族 | 无数据 | L1 32 KB、L2 2 MB（S，c600 guide `:44-45,470`） | 无数据 |
| 异步拷贝路径 | `_vmov_cp_async` 与 `__builtin_mxc_ldg_b*_bsm[_predicator]` 双路径（S，`mcTlass/include/mctlass/arch/memory_sm80.h:44-53`） | 同族 | cute cp.async gate 恒 0（`mcFlashMLA/csrc/mctlass/include/cute/arch/copy_sm80.hpp:37-43`） | vLLM `USE_MACA` 下 cp.async→同步 int4（`vLLM-metax/csrc/libtorch_stable/async_util.cuh:24-31`） | 同 vLLM/sglang 编译环境 |
| `MACA_ARCH_LDS_TRANS_ENABLED` | 未启用；cute LDS_TRANS 调用走 `CUTE_RUNTIME_ASSERT` | 未启用 | 仅 1500（mcFlashMLA；`copy_sm80.hpp:41-43`） | flashattn 放宽到 `1500\|\|1600`（`copy_sm80.hpp:43-45`）；mcFlashMLA 不含 1600；McFlashInfer 模板 bool | 无证据 |
| Swizzle 口径 | 424；另有 K242/K333（注意力仓） | 无数据 | K242 + LDS_TRANS | 仅 McFlashInfer `SwizzleMode::k128B/k64B` | 无数据 |
| 5 issue slots / GVM / BSM | Slot 2 共享 MMA/VALU；GVM ≤12 安全、13-16 拥堵、≥17 严重；BSM 16 条目、`sts` 非连续（S，[c500-vector-unit](c500-vector-unit.md)） | 同族 | 无数据 | 无数据（c600 指南未提） | 无数据 |
| HBM | 1843.2 GB/s 推算；1558 GB/s 旧只读实测（R/S，[c500](c500.md)） | 同族 | 无数据 | datasheet 3.4–4.0 TB/s 为双 die；单 die 只读 ~1474 GB/s、copy 882–1322、triad 1294–1350（S，c600 guide `:76-84,472`） | 无数据 |
| DVFS / 频率 | 运行时 1125 MHz（R）；955 MHz 文档口径 | 同族 | 无数据 | 空载 ~514 MHz → 持续负载 ~1900 MHz（S，c600 guide `:185`） | 无数据 |
| Compute Capability | 8.0（R）；Triton `arch==80` 识别 1000/1008 | 同 | 未记录 | 8.7（S，`humming/maca.py:161-163`）；mcoplib 文档多处写 sm_80 → source 冲突 | 未记录 |

**读法**：`xcore1008` 在所有证据里只作为 C500 镜像分支出现（`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:44-51`），不要当成第二颗芯片；`xcore1500` 的 128 KiB 动态 SMEM 上限来自 FlashMLA/flashattn 的 cute/launch 代码而非器件查询；C600-U 的 L2=2 MB、L1=32 KB、64K 寄存器、16-lane shuffle 子组只来自 mcoplib C600 指南，不可套用于 C500，也不可反向外推到 C550。

## LDS_TRANS、cp.async 与设备名/运行时分派

- **cute cp.async 恒关闭**：`flashattn/csrc/mctlass/include/cute/arch/copy_sm80.hpp:39-45`、`mcFlashMLA/csrc/mctlass/include/cute/arch/copy_sm80.hpp:37-43`、`McFlashInfer/3rdparty/mcTlass/include/cute/arch/copy_sm80.hpp:39-40` 用 `&& 0` 关闭 `CUTE_ARCH_CP_ASYNC_SM80_ENABLED`；`cp_async_fence/wait` 退化为空操作，`SM80_CP_ASYNC_CACHE*` 走同步路径；MACA 专用 `MACA_CP_ASYNC_CACHEGLOBAL` 直接调 `_vmov_cp_async`。
- **LDS_TRANS 宏跨仓宽度不一致**：flashattn 对 `1500 || 1600` 开（`flashattn/csrc/mctlass/include/cute/arch/copy_sm80.hpp:43-45`、`flashattn/csrc/mctlass/include/mctlass/numeric_conversion.h:471`）；mcFlashMLA 仅 `__MACA_ARCH__ == 1500`（`mcFlashMLA/csrc/mctlass/include/cute/arch/copy_sm80.hpp:41-43`、`mcFlashMLA/csrc/mctlass/include/mctlass/numeric_conversion.h:471`）；McFlashInfer 用模板参数 `LDS_TRANS_ENABLE=true`（`McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1500.cuh:41-42`）与 `prefill_utils.cuh:107-116` 的 `1500 || 1600` V 布局。**mcTlass、mcoplib、mcSparse、DeepEP 四仓全仓 grep 无 `MACA_ARCH_LDS_TRANS_ENABLED` / `LDS_TRANS` / `K242` 命中**；这四仓的 GEMM/MoE/稀疏实现用指令级 XOR swizzle 与 padding（`mcTlass/include/mctlass/layout/tensor_op_multiplicand_sm75.h:264-287`、`mcoplib/op/vllm/quantization/awq/Hgemm_nn_128x32x128_8m1n8k_awq.hpp:16`）。
- **运行时设备名门控**：`mcoplib/op/moe_init_routing_v4.cu:155-162` 的 `use_inverse_sort`、`:1857-1871` 的 `fp4_rows2/bf16_tokens2`、`:1892-1898` 的 `mx_subgroups/fp8_warp_groups` 在 C600-U 上启用、C500 上退回通用路径；`sglang/python/sglang/srt/layers/quantization/humming/maca.py:161-164` 同时接受 `MetaX C600-U` 与 `MetaX C600-UL`。设备名字符串不是 `--offload-arch` 或 `__MACA_ARCH__` 值。
- **`__MACA_ARCH__` 数值门控**：`mcoplib/op/scale_dynamic_quant.cu:67-87` 与 `mcoplib/op/sglang/include/vec_dtypes.cuh:197-204` 用 `>=1600 && <1700` / `==1600` 启用硬件 FP8 pack；`mcoplib/op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh:55-100` 因 `__maca_cvt_fp8_to_halfraw` 在 `__MACA_ARCH__ >= 890` 损坏而改为软件 `fp8_to_float` 解码；`mcoplib/op/sglang/include/utils.h:249-257` 的 `getSMVersion()` 在 C500 返回 80，使 CUTLASS SM90/SM100 文件在 host 端 `TORCH_CHECK_NOT_IMPLEMENTED`。
- **平台宏与 WARP_SIZE**：mcSparse 用 `__MACA__` 把 `WARP_SIZE` 改为 64（`mcSparse/mcsparse/src/include/mcsp_config.h:4-8`）并去掉 `__syncwarp()`（`mcSparse/mcsparse/src/include/mcsp_internal_device_kernels.hpp:153-197`）；mccl-nccl 需 `MN_MIXED` 才 `WARP_SIZE=64`（`mccl-nccl/CMakeLists.txt:459`、`mccl-nccl/src/include/device.h:62-69`）；vLLM-metax 在 MACA 编译路径上固定 `WARP_SIZE=32`（`vLLM-metax/csrc/core/cuda_compat.h:35-37`）；mcPytorch 反向以运行时 `warpSize=64` 为一等参数（`mcPytorch/aten/src/ATen/cuda/CUDAContext.cpp:38-40`、`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h:293-296` 的 `getMaxWaveNum()=mpc*8*4`）。
- **USE_MACA 下 cp.async 退化**：`vLLM-metax/csrc/libtorch_stable/async_util.cuh:24-31,42-58,87-95` 把 `cp_async_shared_global_16_cg/ca` 变为同步 `*int4=*int4`，`cp_async_commit_group/wait_group` 变空；按 cp.async 写的双缓冲在 MACA 上会静默失去重叠，需改用显式双缓冲 + barrier 或 MACA 专用路径。

### 13 仓 `__MACA_ARCH__` / xcore / 产品名扫描矩阵

| 仓库 | `__MACA_ARCH__` 文件数 | `xcore*` 命中 | 产品名命中（C500/C550/C600/C600U） | 关键门控 |
|---|---:|---|---|---|
| `DeepEP` | 0 | 0 | 0/0/0/0 | 无 MACA 分支；setup 固定 `TORCH_CUDA_ARCH_LIST='9.0'` 与 NVSHMEM |
| `McFlashInfer` | 67 | 1000×5, 1500×5 | 0/0/0/0 | `mla.cuh:31,39`；`prefill_utils.cuh:107-116`（1500\|\|1600）；cute `copy_sm80.hpp:39` |
| `flashattn` | 66 | 1000×16398, 1500×8898 | 9/1/7/0 | `cute/config.hpp:60-66`、`copy_sm80.hpp:43-45`、`numeric_conversion.h:471` |
| `gpuBenchmark` | 0 | 0 | 0/0/0/0 | 仅 `METAX_GPU_ARCH`/`NVIDIA_GPU_ARCH`；见下节 |
| `maca-samples` | 0 | 0 | 0/0/0/0 | 纯 `mc_*` runtime API |
| `mcFlashMLA` | 63 | 1000×87, 1500×63 | 2/0/2/0 | `cute/config.hpp:60-66`（仅 1500）；`copy_sm80.hpp:41-43` |
| `mcPytorch` | 4（存在性判断） | 1000×2 | 0/0/0/0 | `#if ... \|\| defined(__MACA_ARCH__)` 无 arch 数值分支；以 `USE_MACA`/运行时开关为主 |
| `mcSparse` | 0 | 0 | 0/0/0/0 | `__MACA__` → `WARP_SIZE 64` 与去 `__syncwarp()` |
| `mcTlass` | 46 | 0 | 0/0/0/0 | 全部为 `defined(__MACA_ARCH__)` 存在性判断；`functional.h:449,466,487` 有数值阈值 `>=600` |
| `mccl-nccl` | 0 | 0 | 0/0/0/0 | 平台宏 `__MC_PLATFORM_MXCC__\|\|__MCC__\|\|__MXCC__` + `MN_MIXED`（`CMakeLists.txt:459`） |
| `mcoplib` | 17 | 1000×43, 1008×22, 1500×13, 1600×13; 陈旧文本 1089×2, 1501×2 | 440/198/361/294 | `CMakeLists.txt:307,394,435,523,605,634`；`scale_dynamic_quant.cu:67-87`；设备名门控 |
| `sglang` | 2（存在性判断） | **`xcore1610`×1** | 2/2/3/3 | `dcp_peer_merge_maca.py:123`；`__MACACC__` 分支；设备名 `MetaX C600-U/C600-UL` |
| `vLLM-metax` | 0 | 0 | 26/0/3/2 | 仅 `USE_MACA`（`CMakeLists.txt:28,38`、`setup.py:24`）；`cuda_compat.h:35-37` |

> 表中 `xcore1089`/`xcore1501` 只出现在 mcoplib 的陈旧 README/Makefile 文本，无构建目标；`xcore1610` 是唯一不在 mcoplib 出现的 xcore 字符串，且只出现在 `--offload-arch=` 命令行，没有对应 `__MACA_ARCH__` 判断。

## gpuBenchmark 与 maca-samples 的实测口径

- **编译/宏口径**：`gpuBenchmark/benchmarks/common.mk:10-28` 默认 `CC=nvcc ARCH=sm_80 -DNVIDIA_GPU_ARCH`，`make CC=cucc` 时加 `-DMETAX_GPU_ARCH`；`-arch=sm_80` 是 cu-bridge 兼容级别，不是 `--offload-arch` 设备镜像（见 [compiler-targets](compiler-targets.md)）。
- **warp 与设备参数**：`gpuBenchmark/utils/cudaDeviceQuery.h:9-15` 在 `METAX_GPU_ARCH`/默认下 `kWarpSize=64`；`:60-91` 读取 `multiProcessorCount/maxThreadsPerMultiProcessor/sharedMemPerMultiprocessor/warpSize/regsPerMultiprocessor/maxThreadsPerBlock/sharedMemPerBlock/regsPerBlock/l2CacheSize/totalGlobalMem/memoryClockRate/memoryBusWidth`；**核心频率硬编码 `CoreFrequency=1125`**（`:73-74`），仅对 C500 主机成立，与 C600 指南 514→1900 MHz DVFS 冲突。
- **用例与调度常数**：
  - `global_load_full_block`：`DataType=uint64_t`、`kIter=512`、`kWarpPerBlock=16`、`BlockNum=2*NumSM`、`ThreadsPerBlock=16*kWarpSize`（MACA=1024）；防 DCE 条件恒假，靠编译器保守性保留加载（`gpuBenchmark/benchmarks/Memory/global_load_full_block/main.cu:12-32,37-38,45-47,59-68`）。
  - `global_load_single_block`：`DataType=uint32_t`、`kIter=2048`、`BlockNum=1`、1024 线程（16 waves），单 AP 延迟/吞吐探针（`gpuBenchmark/benchmarks/Memory/global_load_single_block/main.cu:11-31,36-37,61-71`）。
  - `d2d-memcpy`：`ext_vector_type(4)` 16B、`InstPerThread=16`、`8*kWarpSize=512` 线程（8 waves/block）、**`num_blocks=208`（固定 2×104 AP）**（`gpuBenchmark/benchmarks/Memory/d2d-memcpy/main.cu:12-44,46-64,70-86`）；移植到 mpc=28 的 C600-U 会变成 7–8 block/AP，不能照搬。
  - 计时/预热：`WARMUPNUM 10`（`gpuBenchmark/utils/benchmark_config.h:4`）；`global_load_full_block` 里 `max_bw=2*MemFrequency/1000*MemBitWidth/8` 计算后未使用，打印的是 footprint/time 的有效带宽（`gpuBenchmark/benchmarks/Memory/global_load_full_block/main.cu:71-74`）。仓内没有结果文件；历史带宽数字只是单次未锁频观测（见 [c500](c500.md) 与 [c500-measured-observations-and-methodology](c500-measured-observations-and-methodology.md)）。
- **maca-samples 边界**：只有 `0_Introduction/` 15 个 API 样例与 `Common/`（`maca-samples/README.md:38-40`），不含微基准硬件常数。唯一与执行模型对齐的代码事实：`sharedMemory` 的 `BLOCK_SIZE 16`、`dimBlock(16,16)=256` 线程（=4 waves，恰覆盖 C500 4 PEU）与 2×1 KiB 静态 smem（`maca-samples/0_Introduction/sharedMemory/sharedMemory.cpp:30,64-108,158-160`）；`vectorAdd` 用 `blocks = multiProcessorCount*6`、256 线程/block（`maca-samples/0_Introduction/vectorAdd/vectorAdd.cpp:31-57,71-72,122-125`）；`soma` 展示 mempool 异步分配（`maca-samples/0_Introduction/soma/soma.cpp:88-143`）。动态并行、graph、IPC、mcrtc 只证明 API 兼容性，不提供带宽/频率常数。

## 数学结构与 Shape-Regime 切换表

### 代数结构（仅源码实际使用的性质）

跨芯片分派本身不做代数变换；它由若干**确定性谓词**把同一 fat binary 的同一逻辑 kernel 映射到不同实现分支：`ISA = (IsaMajor, IsaMinor)` 拼出的 `xcoreNNNN` 字符串、`props->warpSize`、`props->name` 设备名、`getSMVersion()` 的 `major*10+minor`、以及编译期 `__MACA_ARCH__` 数值区间。谓词之间不是同构图：同一设备名可对应多个 ISA 镜像，同一 `__MACA_ARCH__` 数值在两个仓可以有不同宽度（1500 单独 vs 1500||1600）；因此正确模型是**按 (ISA, 设备名, warpSize, 编译宏) 四元组的偏序分支**，不能假设“一颗 SKU ↔ 单一 target”。分派只决定走哪条实现，不改变数值语义；真正影响数值的是各分支内部的索引 swizzle（XOR 双射）、64/32/16-lane 归约顺序与 `rcpf`/`exp2` 近似。

| Shape/Regime 区间 | 硬件瓶颈 | Tile & Stage | 流水/调度策略 | 源码切换条件 |
|---|---|---|---|---|
| C500（ISA 10.0 / 10.8） | 64 KiB SMEM/AP、104 AP、8 MiB L2；wave=64 | 固定按各 kernel tile（如 64×64×4、256 线程=4 waves） | `__MACA_ARCH__` 1000/1008 分支；`getSMVersion()=80` 挡住 SM90+ 文件；cute cp.async 关闭，走 `_vmov_cp_async`/bsm | `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:44-51`；`mcoplib/op/sglang/include/utils.h:249-257` |
| C500 但在 `xcore1008` 备用镜像 | 同上 | 同上 | 与 1000 同侧（测试注明 1008 未上机验证） | `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:44-51` |
| 旧 C600（ISA 15.0 / xcore1500） | 128 KiB SMEM/AP（S）；无 L1/L2 运行时数据 | FlashMLA 64×32×8w；flashattn 128×64×4 等 | cute 门控 `1500` 启用 LDS_TRANS/fast-bf16-cvt；mcFlashMLA 只开 1500；McFlashInfer 模板 bool | `flashattn/csrc/mctlass/include/cute/config.hpp:60-66`；`mcFlashMLA/csrc/mctlass/include/cute/arch/copy_sm80.hpp:41-43` |
| C600-U（ISA 16.0 / xcore1600；C600-UL 另有 1610） | 128 KB SMEM/AP、L1 32 KB、L2 2 MB、64K 32-bit regs（S）；mpc=28/32 | 视仓而定；设备名专用路径（inverse sort、2-row scatter、warp-group FP8、direct mx4/8） | `>=1600 && <1700` 启用硬件 FP8 4-wide pack；flashattn 把 1600 并入 1500 特性；`moe_init_routing_v4` 仅认 `"MetaX C600-U"` | `mcoplib/op/scale_dynamic_quant.cu:67-87`；`mcoplib/op/moe_init_routing_v4.cu:155-162` |
| sglang C600 barrier（xcore1610） | 无独立 AP/SMEM 记录 | 只影响 `dcp_peer_merge_maca.py` 编译的 peer sync `.so` | `mxcc -x maca --offload-arch=xcore1610`；运行时以 `'C600' in device_name` 门控 | `sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:123,136` |
| 未知/新 ISA（非白名单） | 走通用/最慢路径或断言 | 无专用 tile | 设备名不匹配时退回通用 scatter/quant；triton 白名单只认 1000/1008；`fused_hc_head_h5120` 非 1000/1008 直接 `__trap()` | `mcoplib/op/sglang/csrc/elementwise/fused_hc_head_h5120.cuh:52-55,459-462`；`mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:37-38` |

## 硬件约束方程与单轮迭代时序

### 统一的 SMEM 与寄存器约束方程

对任一 CTA，设每 AP 可分配 shared 为 `SMEM_AP`（C500 65536 B；C600 系 131072 B source-reported），CTA 内 stage 数为 `kStages`，每 stage tile 字节为 `S_stage`：
```
S_cta = kStages * S_stage + S_epilogue + S_pad
N_cta_max_smem = floor(SMEM_AP / S_cta)
N_cta_max_reg  = floor( min(floor(2048/mtreg), floor(800/streg)) / waves_per_cta )
N_cta          = min(N_cta_max_smem, N_cta_max_reg, floor(2048 / threads_per_cta))
waves_per_cta  = threads_per_cta / 64
```
- **MTREG 与 STREG 分开**：C500 runtime `regs_per_multiprocessor=131072×32-bit` 对应 MTREG `2048×2048-bit` 算术（`2048 MTREG/AP = 512/PEU`）；STREG 为 `3200/AP = 800/PEU`，单独统计，**不要把 131072+STREG 相加**（见 [c500](c500.md) 资源归属与 [memory-hierarchy](memory-hierarchy.md) 的 MTREG/STREG 表）。每 wave 上限 256 MTREG / 104 STREG；源公式 `StaticActiveWarp = min(floor(2048/mtreg), floor(800/streg))` 在 104 STREG 时得 **7 waves/PEU**，低于硬件最大 8，是保守启发式（`c500.md:178` 附近与 `memory-hierarchy` 同源）。
- 示例：4 waves/CTA（256 线程）且 `mtreg=128` → `floor(2048/128)=16 waves/AP` → 寄存器允许 4 CTA；若同时 `S_cta=16384 B`（16 KiB），`floor(65536/16384)=4` → SMEM 与寄存器都在 4 CTA/AP 对齐；但 4×4=16 waves 要求 `streg ≤ floor(800/16)=50` 才不成为新瓶颈。8 waves/CTA（512 线程）需 `mtreg ≤ 256`（硬上限）且 `streg ≤ floor(800/8)=100`。
- **C500 AP 发射槽**：每 AP 每周期至多 5 个 issue slots，Slot 2 由 MMA 与 Vector ALU 互斥共享（其余槽为标量/地址、vector mem、shared mem、misc/sync；见 [c500-vector-unit](c500-vector-unit.md)）。单轮 Slot 2 近似预算 `T_slot2 ≈ I_mma + I_valu + I_exp/TPE`；当 `I_valu` 远大于 `I_mma`（4-bit/FP8 反量化、SiLU/量化）时由 VALU 主导，MMA 必须等 Slot 2。
- **GVM / BSM**：GVM 在飞安全深度 ≤12，13–16 拥堵，≥17 严重（source-reported）；BSM 队列 16 条目，`sts` 不能在连续 cycle 发射，因此多 stage copy 需把 `sts` 与 dequant/VALU 交错并显式 `arrive_bsmcnt`/`barrier`。源码中的 `arrive(64)`/`arrive(64+3)`/`arrive(64*64+128*10)` 就是按该编码设置的 GVM≤0/≤3/BSM≤10 阈值（`mcTlass/include/mctlass/arch/memory_sm80.h:44-53`、`mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:601-606`）。
- **C600-U AP 数运行时化**：`mcoplib/mcoplib/tilelang_mhc_post.py:17-18` 的 28/32 常量是按设备名分支的调参，不是可写死的芯片规格；正确 occupancy 计算必须用运行时 `multiProcessorCount`/`warpSize`（参考 `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h:293-296` 的 `mpc*8*4`）。

### 单轮迭代时序：Slot 2 / GVM / BSM / Barrier

以通用两路径主循环（`cp_async`/bsm 异步装载 + MMA + VALU softmax/反量化）为代表；行含义：GVM=全局异步读队列（≤12 安全），BSM=shared store 队列（16 条目、`sts` 非连续），Slot 2=MMA 与 Vector ALU 共享槽，Barrier=`barrier_ex`/同步点。时间不按实测周期，只表达发射与排队关系：

```text
cycle →  |0          T_HBM/ldg i+1       T_smem/sts i+1     T_MMA(i)      T_VALU(I_exp/TPE)      T_smem/LDS V    T_MMA(PV)/next |
GVM      |[ldg/bsm copy i+1 (在飞 ≤12；源码阈值 0/3/8/10) ············································································]|
BSM      |                       [sts stage i+1 (≤16 条目；与 VALU 交错，不连续发射)···]                                     [sts next··]|
Slot 2   |  VALU control          |==== MMA(i) ====|==== VALU + exp2/rcpf (T_VALU + T_exp/TPE) ====|==== MMA(next) ====|             |
Barrier  |                                         ^arrive_gvmcnt(n)+barrier_ex(id) 在数据首次消费前；stage 切换 barrier()           |
HBM/L2   |<-- T_HBM (L2 8 MiB, C500) -->| 下一轮 load 与本轮 MMA/VALU 重叠；若 in-flight >12 则 GVM 拥塞、Slot2 被 VALU 占满时 T_iter ≈ T_VALU+T_exp |
```

- **调度边界**：注意力仓用 `__builtin_mxc_schedbound_begin/end()` 把下一块 K 预取插在 QK MMA 之后、softmax 之前，隔离 Slot 2 争用（见 [maca-attention-mla-pipelines-and-scheduling](../../../kernel/shared/optimizations/maca-attention-mla-pipelines-and-scheduling.md)）。
- **bsm vs 寄存器路径**：xcore1500 主路径 `__builtin_mxc_ldg_b128_bsm[_predicator]` 直接 GMEM→SMEM，只占 GVM 队列不产生 BSM `sts`；xcore1000 常见路径 `ldg` 进寄存器再 `sts`，受 BSM 16 条目与 `sts` 非连续周期约束。两路径在 [async-copy-maca](../../../kernel/shared/optimizations/async-copy-maca.md) 与 [maca-contraction-gemm-moe-sparse-pipelines](../../../kernel/shared/optimizations/maca-contraction-gemm-moe-sparse-pipelines.md) 展开。
- **设备名/宏分派不改变该时序**：分派发生在 host 或 kernel 入口的谓词上；一旦选定 tile 与 copy 路径，上述 GVM/BSM/Slot2 方程对 C500 与 C600-U 形式相同，仅 `SMEM_AP`（64/128 KiB）、寄存器容量（131072 vs 64K）与 L2（8 MiB vs 2 MB）参数不同。

## 跨仓运行时陷阱

1. **32-bit 逻辑 lane 与 64-lane 物理 wave 混用（P0）**：`mcoplib/unit_test/test_cp_gather_indexer_k_cache.py:12-24` 明写 C600-U 物理 warp 是 64 lane 而 `WARP_SIZE` 定义为 32，`__syncwarp()` 不能可靠同步/栅栏所有参与 lane，会把 stale `batch_idx` 读成错 batch 导致精度失败。同类风险：vLLM `WARP_SIZE=32`（`vLLM-metax/csrc/core/cuda_compat.h:35-37`）与 32-lane 归约（`vLLM-metax/csrc/libtorch_stable/kimi_k3/fused_kda_decode_kernel.cu:74-83`）；sglang `kFullMask=0xffffffff`（`warp.cuh:23-24`）vs 64-bit ballot（`minimax_decode_topk.cuh:615-626`）；mccl `WARP_MASK 0xffffffff`（`prims_ll128.h:230`）且 `common.h:26` 无条件定义空 `__syncwarp()`。规避：wave 级归约优先 64-bit mask `__reduce_*_sync(0xffffffffffffffff, ...)` 或 16-lane 子组；跨半 wave 同步用 `__synclds()`/barrier（`mccl-nccl/src/device/common.h:28-30`）。
2. **`USE_MACA` 使 cp.async 双缓冲静默失效（P0）**：`vLLM-metax/csrc/libtorch_stable/async_util.cuh:24-31,42-58,87-95`；cute 树 `copy_sm80.hpp` 的 `&& 0` 同效（见上节）。应核对每个 kernel 的重叠是否真实存在，不能只看源码有 `cp_async_commit/wait`。
3. **LDS_TRANS 与快 bf16 转换门控宽度不一致（P1）**：同节所列 flashattn 1500||1600 vs mcFlashMLA 仅 1500；`mcoplib/op/sglang/include/vec_dtypes.cuh:197-204` 仅 `==1600` 启硬件 pack；`mcoplib/op/scale_dynamic_quant.cu:67-87` 用 1600..1699 区间。统一按 `mcExtDeviceGetAttribute(6/7)` 查询并显式给新 ISA 默认分支，不能依赖 `&&0` 落空。
4. **设备名硬编码与 AP 口径冲突（P1）**：`mcoplib/op/moe_init_routing_v4.cu:155-162` 只认 `"MetaX C600-U"`（C600-UL 不会命中）；`sglang/python/sglang/srt/layers/quantization/humming/maca.py:161-164` 同时认 C600-U/UL；tilelang 用 28/32 而非文档 32/64。所有占用率/grid 计算以运行时 `multiProcessorCount` 为准。
5. **非 MetaX 厂商来源的 PTX/CUTLASS 门控（P1）**：`mcoplib/op/sglang/include/utils.h:249-257` 的 `getSMVersion()=80` 使 `fp8_blockwise_moe_kernel.cu`/`nvfp4_blockwise_moe.cu`/`dsv3_fused_a_gemm.cu` 等在 C500 host 端失败；mxcc 不定义 `__CUDA_ARCH__` 使 `#if defined(__CUDA_ARCH__) && __CUDA_ARCH__>=800/900` 的 device body 为空。这些不是 MACA 原生路径（详见 [maca-contraction-gemm-moe-sparse-pipelines](../../../kernel/shared/optimizations/maca-contraction-gemm-moe-sparse-pipelines.md)）。
6. **mccl LL128 默认关闭（P1）**：`mccl-nccl/src/init.cc:908,974` 设 `FakeHcclCap=119`，tuning 的 `minCompCap` switch 只保留 70/80，119 落 default 使 LL128 `pEnable &= 0`；`prims_ll128.h:200-231` 每线程 120×u64（240 个 32-bit 寄存器）且 `WARP_MASK 0xffffffff` 仍是 32-lane 假定。强制开启会打爆 occupancy 并有 64-lane 掩码风险（详见 [maca-reduce-norm-softmax-topk-collectives](../../../kernel/shared/optimizations/maca-reduce-norm-softmax-topk-collectives.md)）。
7. **SMEM 上限跨代差异与 opt-in（P2）**：C500 64 KiB vs C600-U 128 KiB（`c600-optimization-guide.md:43`）；≥48 KiB 动态 SMEM 需 `cudaFuncSetAttribute(MaxDynamicSharedMemorySize)`；按 C600 写下的 49 KiB `moe_align`、40 KiB LL128、大 vocab topk 在 C500 上会 launch 失败或只 1 block/AP。
8. **64-bit 整数除法热点（P2）**：`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/IndexKernelMaca.cuh:28-36,108-125`、`sglang/python/sglang/kernels/jit/csrc/kvcacheio/relayout.cuh:34-47`、vLLM `moe_permute_unpermute_kernel.inl:26-30` 仍用 64-bit `/` `%`；DivModFast/`fast_mod_div_u32_t` 只保证 divisor<2^31 与 32-bit dividend（`vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:33-57`、`sglang/python/sglang/kernels/jit/include/sgl_kernel/math.cuh:133-169`）。
9. **死代码/未编路径（P2）**：vLLM `fused_kda_decode_kernel.cu` 受 `VLLM_ENABLE_FUSED_KDA_DECODE` 门控且未列入 `VLLM_STABLE_EXT_SRC`；mcPytorch `ScatterGatherKernel_maca.cuh:329-369` 的 `_scatter_gather_elementwise_kernel_opt_pw` 无调用点；mccl `LL128ForceEnable`（`init.cc:548`）无使用点；sglang `__MACACC__` 下 `SGL_ARCH_*=0`（`utils.cuh:132-150`）。
10. **wave 碎片化（P3）**：96 线程（3×32）block 在 64-lane 物理 wave 上占 2 wave 且第二波半空（vLLM `concat_and_cache_ds_mla`）；1024 线程 block=16 waves；所有 launch 配置需核对 `blockDim % 64` 与每代 reg/SMEM/AP。

## Trick 五问速记

| Trick | ① 省哪种硬件资源 | ② 付什么代价 | ③ 数学性质与精度/确定性 | ④ 负优化场景 | ⑤ 层级 |
|---|---|---|---|---|---|
| `xcoreNNNN` ISA 拼串 + 四镜像 fat binary（`triton_fused...py:16-37`、`CMakeLists.txt:300-308`） | 单一构建产物覆盖 C500/C600 多 SKU，免多套分发 | 分支散落在 host/device；新 ISA 落入默认或 `__trap()`；设备名硬编码 | 谓词分派不改数值；不同镜像的 tile/归约顺序可产生不同末位 | 新芯片/改名设备落通用路径；白名单外 `fused_hc_head_h5120` 直接 trap（`...:52-55`） | 构建/主机分派 |
| `LDS_TRANS` 硬件转置（flashattn 1500\|\|1600 vs mcFlashMLA 1500） | 省 V 的寄存器 `permute_4x4` 与 extra SMEM | 仅特定 ISA/编译宏；layout/swizzle 必须匹配；跨仓宽度不一致 | 转置是双射，不改累加；误开/漏开会走不同实现或断言 | mcFlashMLA 在 1600 丢性能；xcore1000 无 LDS_TRANS 只能寄存器 permute | 线程/CTA |
| `cvt_pk4_f32tof8` 4-wide FP8 pack（`scale_dynamic_quant.cu:67-87`） | Slot 2 VALU 发射数 ÷4（4 元素/指令） | 仅 `__MACA_ARCH__` 1600..1699；VEC 必须 4 倍数；需先 clamp ±448（>464 非饱和输出 NaN） | e4m3fn RNE+饱和量化，是确定性函数；不同 scale 舍入路径可差 1 ulp | C500（1000/1008）走软件回退；VEC 非 4 倍数不可用 | 线程/VALU |
| 16-lane 子组归约 + 64-bit mask（C600 指南 `:35,131-143`；mcPytorch `PersistentSoftmax_maca.cuh:7,17`） | 省 SMEM/barrier 与慢 shuffle 路径；64-lane 一次覆盖全部 lane | 组大小必须 16/64 对齐；跨组需额外合并；width=16/32 在 cu-bridge 语义需实测 | max/sum 结合交换；树顺序改变结果末位；64-bit mask 遗漏高 32 lane 会静默错值 | 32-lane 逻辑模型/32-bit mask/空 `__syncwarp()` 在 wave64 上错值；小行退化 | wave/线程 |
| 设备名门控（`moe_init_routing_v4.cu:155-162`；`humming/maca.py:161-164`） | 在 C600-U 上启用 inverse sort、2-row scatter、warp-group FP8、direct mx4/8 等专路径 | 硬编码字符串与对齐/hidden 范围；同一二进制行为分裂；维护成本高 | 搬运/重排/量化实现，不改最终数学；scale 推导与通用路径一致 | C500 永远不启用；C600-UL 在 mcoplib 分支不命中；改设备名即失效 | 主机分派/设备 |
| `USE_MACA` 下 cp.async 同步化（`async_util.cuh:24-31,87-95`） | 规避缺少硬件 cp.async 兼容层的问题（可编译） | 失去双缓冲重叠但源码仍像异步；commit/wait 空操作可能破坏内存序假设 | 不改数值；但若依赖 group 语义做内存序存在正确性风险 | 所有按 NVIDIA cp.async 写的 stage 重叠在 MACA 上退化为串行 | 线程/CTA |
| `FakeHcclCap=119 → Hopper 表`（`mccl-nccl/src/init.cc:908,974`） | 复用厂商 tuning 模型，免维护独立表 | 模型参数是异构链路口径；LL128 自动门控被默认关掉 | 无 | 多机算法选择可能偏向不适配拓扑的一侧；LL128 需手动 env 且寄存器/掩码风险高 | Grid/多卡调度 |
| `maca-samples`/`gpuBenchmark` 的 104 AP 标定常数（`d2d-memcpy/main.cu:12-44`） | 使微基准在 C500 上 2 block/AP 铺满 | `num_blocks=208`、`CoreFrequency=1125` 写死；C600-U mpc=28/32 失效 | 无（仅测量协议） | 移植到 C600-U 或其它 AP 数时结果不可比；1125 MHz 与 DVFS 冲突 | 主机/Grid |

## 源码证据（固定 HEAD）

### 固定提交与快照

| 仓库 | 40-char HEAD | 分支 | 快照 |
|---|---|---|---|
| `flashattn` | `8f279843ce18cb5c1c9e695267e28060d0b6273c` | `2.25.2` | `maca-deepdive-flashattn-8f279843` |
| `mcFlashMLA` | `82c9f1bbda344cef2d17c67e3f4de14b235e4959` | `mcFlashMLA` | `maca-deepdive-mcflashmla-82c9f1bb` |
| `McFlashInfer` | `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `master` | `maca-deepdive-mcflashinfer-4d23f89f` |
| `mcTlass` | `3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d` | `2.20.2` | `maca-deepdive-mctlass-3d125cdd` |
| `mcoplib` | `39511c53f37e309128284b5fd0097cbe3ee721de` | `main` | `maca-deepdive-mcoplib-39511c53` |
| `mcSparse` | `d4639412981e3d889e30d12928443813f62a6667` | `2.25.2` | `maca-deepdive-mcsparse-d4639412` |
| `DeepEP` | `3885404ffb31a3d9cbd238aa1a366408881bb069` | `main` | `maca-deepdive-deepep-3885404f` |
| `gpuBenchmark` | `c036397faf50b02173820f4ceba61771c473c181` | `main` | `maca-deepdive-gpubenchmark-c036397f` |
| `maca-samples` | `e6de14cc4d9248768d066a1475450ed7705fd766` | `main` | `maca-deepdive-maca-samples-e6de14cc` |
| `mcPytorch` | `eda08b2f4982b7009704c3d53bdcacfa402e74cb` | `2.10.0-maca3.8.0` | `maca-deepdive-mcpytorch-eda08b2f` |
| `mccl-nccl` | `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `2.20.5` | `maca-deepdive-mccl-nccl-157bc6bb` |
| `sglang` | `1c1ca8ba367ba7ff3032870c30fd197926164d1f` | `release/v0.5.22` | `maca-deepdive-sglang-1c1ca8ba` |
| `vLLM-metax` | `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `master` | `maca-deepdive-vllm-metax-2b99eff7` |

### 关键行段索引

- **target/ISA**：`mcoplib/op/scale_dynamic_quant.cu:67-87`；`mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:16-37`；`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:44-51`；`mcoplib/CMakeLists.txt:300-308,516-523,600-606,632-636`；`mcoplib/mcoplib/tilelang_mhc_post.py:17-18,130-167`；`mcoplib/op/sglang/include/vec_dtypes.cuh:197-204`；`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:1,107,123,136`；`sglang/python/sglang/srt/layers/quantization/humming/maca.py:161-164`。
- **设备名与运行时分派**：`mcoplib/op/moe_init_routing_v4.cu:155-162,1857-1871,1892-1898`；`mcoplib/op/sglang/include/utils.h:249-257`；`mcoplib/op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh:55-100`；`mcoplib/op/sglang/csrc/elementwise/fused_hc_head_h5120.cuh:52-55,459-462`；`mcoplib/op/mhc_pre_big_fuse_kernel.cuh:345-351`；`mcoplib/mcoplib/triton_sigmoid...` 类白名单见 `mcoplib/unit_test/test_fused_sigmoid_gating_delta_rule_update_xcore1000.py:17-22,91-120`。
- **LDS_TRANS / cp.async / cute**：`flashattn/csrc/mctlass/include/cute/config.hpp:60-66`；`flashattn/csrc/mctlass/include/cute/arch/copy_sm80.hpp:39-45`；`flashattn/csrc/mctlass/include/mctlass/numeric_conversion.h:471`；`mcFlashMLA/csrc/mctlass/include/cute/config.hpp:60-66`；`mcFlashMLA/csrc/mctlass/include/cute/arch/copy_sm80.hpp:37-43`；`mcFlashMLA/csrc/mctlass/include/mctlass/numeric_conversion.h:471`；`McFlashInfer/3rdparty/mcTlass/include/cute/arch/copy_sm80.hpp:39-40`；`McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1500.cuh:41-42`；`McFlashInfer/include/flashinfer/attention/prefill_utils.cuh:107-116`；`mcTlass/include/mctlass/arch/memory_sm80.h:44-53`；`mcTlass/include/mctlass/layout/tensor_op_multiplicand_sm75.h:264-287`；`vLLM-metax/csrc/libtorch_stable/async_util.cuh:24-31,42-58,87-95`。
- **C500/C600 指南与跨仓宏**：`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:24-50,145-161,185-187,361-414,467,492-608,609-698,967-1064,1065-1164,1165-1264,1019`；`mcoplib/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:152-165,173-188,612-730`；`mcPytorch/aten/src/ATen/cuda/CUDAContext.cpp:38-40`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh:7,17`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h:293-296`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:7,32-80,107-179,183-250,280-415,435-470,548-660,2071-2160,2171-2250`；`mccl-nccl/CMakeLists.txt:459`；`mccl-nccl/src/include/device.h:62-69,90-98`；`mccl-nccl/src/device/primitives.h:18-32`；`mccl-nccl/src/device/common.h:26-30`；`mccl-nccl/src/init.cc:542-549,908,974`；`mccl-nccl/src/graph/tuning.cc:140,271-317`；`mcSparse/mcsparse/src/include/mcsp_config.h:4-8`；`mcSparse/mcsparse/src/include/mcsp_internal_device_kernels.hpp:153-197`；`mcTlass/include/mctlass/functional.h:449,466,487`；`vLLM-metax/csrc/core/cuda_compat.h:35-37`；`sglang/python/sglang/kernels/jit/include/sgl_kernel/utils.cuh:132-153`。
- **gpuBenchmark / maca-samples**：`gpuBenchmark/benchmarks/common.mk:10-28`；`gpuBenchmark/utils/cudaDeviceQuery.h:9-15,60-91`；`gpuBenchmark/utils/benchmark_config.h:4`；`gpuBenchmark/benchmarks/Memory/global_load_full_block/main.cu:12-32,37-38,45-47,59-68,71-74`；`gpuBenchmark/benchmarks/Memory/global_load_single_block/main.cu:11-31,36-37,61-71`；`gpuBenchmark/benchmarks/Memory/d2d-memcpy/main.cu:12-44,46-64,70-86`；`gpuBenchmark/benchmarks/Compute/fft/fft1D_512.h:1-65`；`gpuBenchmark/benchmarks/Compute/thomas/cuThomasBatch.cu:70-96`；`maca-samples/README.md:38-40`；`maca-samples/0_Introduction/sharedMemory/sharedMemory.cpp:30,64-108,158-160`；`maca-samples/0_Introduction/vectorAdd/vectorAdd.cpp:31-57,71-72,122-125`；`maca-samples/0_Introduction/soma/soma.cpp:88-143`。

## 未决问题与验证边界

- **待实机查询**：目标 C600-U/C600-UL 上 `mcExtDeviceGetAttribute(6/7)`、`get_device_name()`、`get_device_properties().multiProcessorCount`、`warpSize`、`sharedMemPerMultiprocessor` 的一次性记录，用于定案 `xcore1600`/`xcore1610` 与 AP 28/32/物理 32/64 的映射。
- **待实测语义**：`MACA_ARCH_LDS_TRANS_ENABLED` 在 ISA 16.x 是否继承 15.0 语义；cu-bridge 对 `__shfl_*_sync(width=16/32)` 与 32/64-bit mask 的行为；`__syncwarp()`/`__synclds()` 残留在 wave64 上的实际同步范围；C600-U 上 `__builtin_mxc_cvt_pk4_f32tof8`、16-lane shuffle 与 64K 寄存器占用率。
- **证据等级**：C500 的 104 AP、Wave-64、64 KiB、131072×32-bit、8 MiB L2、5 slots、GVM/BSM 阈值均来自固定旧 Wiki 记录与基线卡，未在本卡重跑设备查询；C600-U/C600/ULTRA 的数值只作 source-reported 对照，不外推性能或容量。
- **关联基线**：[c500](c500.md)、[c550](c550.md)、[c500-vector-unit](c500-vector-unit.md)、[memory-hierarchy](memory-hierarchy.md)、[compiler-targets](compiler-targets.md)、[c600u-software-evidence](c600u-software-evidence.md)、[async-copy-maca](../../../kernel/shared/optimizations/async-copy-maca.md)、[double-buffering](../../../kernel/shared/optimizations/double-buffering.md)、[swizzling](../../../kernel/shared/optimizations/swizzling.md)。
