---
type: Guide
title: 'MetaX C600-U software evidence: device-name gate, build target set and AP reporting'
description: MetaX C600-U 的独立软件证据（mcoplib@39511c53）：运行时设备名 “MetaX C600-U” 与 warpSize 64 门控、CMake 同时发射 xcore1000/1008/1500/1600 四个 offload target、arch 1600..1700 FP8 pack 门控与 xcore1500 registry 冲突、AP 报告 32/64 vs mpc 28 的内部矛盾；明确 C600-U 无主机验证且不能与 C600/C550 按名称互推。
tags:
- task.lookup
- task.validation
- topic.hardware
- topic.compilation
- topic.architecture
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: mcoplib-cmake
  snapshot: hardware-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L1-L640
  locator: CMakeLists.txt
  role: implementation
- key: mcoplib-routing
  snapshot: hardware-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L1-L2074
  locator: op/moe_init_routing_v4.cu
  role: implementation
- key: mcoplib-scale-quant
  snapshot: hardware-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/scale_dynamic_quant.cu#L1-L717
  locator: op/scale_dynamic_quant.cu
  role: implementation
- key: mcoplib-c600-guide
  snapshot: hardware-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L1-L1264
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: mcoplib-c600u-triton
  snapshot: hardware-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md#L1-L685
  locator: Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md
  role: reference
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/compiler-targets.md#L1-L390
  locator: wiki/hardware/compiler-targets.md
  role: reference
- key: wiki-c600u
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c600u-profile.md#L1-L18
  locator: sources/docs/metax-c600u-profile.md
  role: reference
aliases:
- hw-c600u-software-evidence
- MetaX C600-U 编译 target
- C600-U software evidence
- C600-U device name
- MetaX C600-U device name
- C600U xcore1600
platforms:
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: c600u-device-name-gate
  kind: code
  section: 软件设备名门控
  scope:
    platforms:
    - c600u
  evidence:
  - mcoplib-routing
  locator: op/moe_init_routing_v4.cu#L155-L162
  note: mcoplib@39511c53 在
- id: c600u-build-target-conflict
  kind: code
  section: 构建 target 集合与冲突
  scope:
    platforms:
    - c600u
  evidence:
  - mcoplib-cmake
  - mcoplib-scale-quant
  - mcoplib-c600-guide
  - wiki
  locator: CMakeLists.txt#L295-L308
  note: mcoplib CMakeLists.txt:307（并重复于 :394,435,523,605,634）同一 target_compile_options 发出 --offload-arch=xcore1000/xcore1008/xcore1500/xcore1600 四镜像；scale_dynamic_quant.cu:67-87 注释 arch 1600=C600-U 并以 __MACA_ARCH__>=1600&&<1700 门控 __builtin_mxc_cvt_pk4_f32tof8；c600 guide:1019 称 C600 是 __MACA_ARCH__==1600；旧 Wiki compiler-targets 记录 registry c600u=xcore1500（source-reported）。冲突未消解，构建集合不能映射到唯一 target，C600 与 C600-U 不能按名称等同。
- id: c600u-ap-reporting
  kind: doc
  section: AP 与资源报告口径
  scope:
    platforms:
    - c600u
  evidence:
  - mcoplib-c600-guide
  - mcoplib-c600u-triton
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L24-L50
  note: c600-optimization-guide.md:32 写物理 32 AP 但设备 multiProcessorCount 报 28；:467 速记表写物理 64、设备报 mpc=28；c600u_triton_kernel_optimize.md:65 写 64 AP、每 AP 4 PEU、8 warp/PEU、≤2048 thread/AP。指南另给 shared 128KB/AP（Triton 写 128KB/SM）、L1 32KB、L2 2MB、寄存器 64K 32-bit/AP 且 255/thread、warp64/shuffle 子组16。均为软件指南口径，内部矛盾且无 C600-U 主机验证，不能与 C500 104 AP/64 KiB/131072 regs/8 MiB L2 互推。
- id: c600u-boundary
  kind: doc
  section: 适用边界
  scope:
    platforms:
    - c600u
  evidence:
  - mcoplib-c600-guide
  - mcoplib-c600u-triton
  - wiki-c600u
  locator: sources/docs/metax-c600u-profile.md#L1-L18
  note: C600-U 指南只支持 sm_80 及以下，使用 cu-bridge 环境与 cucc -arch=sm_80（兼容级别，不是设备镜像）；HBM datasheet 3.4-4.0 TB/s 为双 die，单 die 墙按指南 ~1.3-1.4 TB/s（Triton ~1.3-1.5 TB/s 且只读实测 ~1474 GB/s）；旧 Wiki C600U profile 无显存/互联/微架构表、native fp8+fp4 仅 commit-message 声明未复测；均不能作为 C550/C600 证据，也未在 C600-U 复测。
---
# MetaX C600-U software evidence: device-name gate, build target set and AP reporting

## 核心结论

- **“MetaX C600-U 是哪个编译 target”在固定资料中没有单一已证实答案**。mcoplib@39511c53 的构建命令在一次 `target_compile_options` 中同时发出 `xcore1000`、`xcore1008`、`xcore1500`、`xcore1600` 四个 offload target；源码注释/指南把 `__MACA_ARCH__ == 1600`（或 1600..1700）指向 C600-U/C600，而旧 Wiki 的 `chip-capabilities` registry 仍写 C600-U = `xcore1500`，冲突未消解。不能写死 `xcore1500` 或 `xcore1600`。
- **软件设备名门控**是确定的一手代码事实：mcoplib 用 `props->warpSize == 64 && strcmp(props->name, "MetaX C600-U") == 0`（或仅 name 检查）选择 C600-U 专用软件分支；它只证明运行时期待的设备名字符串，不证明芯片规格或 ISA。
- **AP 报告口径自相矛盾**：同一份 `c600-optimization-guide.md` 先在执行层级写“物理 32 个 AP、设备 multiProcessorCount 报 28”，又在硬件速记表写“物理 64、设备报 mpc=28”；Triton 指南则写“64 AP、4 PEU/AP、8 warp/PEU、≤2048 thread/AP”。这些是文档/软件指南口径，没有 C600-U 主机查询验证。
- **边界**：C600-U 是独立相邻产品；不能把 C600 与 C600-U 按名称视为等价，也不能把其 FP8/FP4 声明或 128 KB shared/2 MB L2 数值外推到 C550/C500。sglang 侧已有 [hardware-c600u](../../../inference/sglang/guides/hardware-c600u.md) 稳定卡记录 v0522 代码门控与材料边界，本卡专注固定源码层软件证据。

## 软件设备名门控

固定来源：`mcoplib@39511c53` 的 `op/moe_init_routing_v4.cu`（资源 URL 在 frontmatter `mcoplib-routing`）。

| 位置 | 条件/作用 | 证据含义 |
|---|---|---|
| `op/moe_init_routing_v4.cu:155-162`（比较在 `:159`） | `#ifdef USE_MACA`；`l.routes` 在区间内时 `props->warpSize == 64 && std::strcmp(props->name, "MetaX C600-U") == 0` 决定 `use_inverse_sort` | 只有 `USE_MACA` + 64-thread wave + 精确设备名同时满足才启用 inverse sort |
| `op/moe_init_routing_v4.cu:1857-1871` | `mode == -1`：`Float4_e2m1fn_x2` 的 `fp4_rows2` 与 BF16 宽对齐行的 `bf16_tokens2` 都要求 `warpSize == 64 && name == "MetaX C600-U"` | 软件对 FP4 dtype 名称（`Float4_e2m1fn_x2`）和 BF16 行路径做 C600-U 专属分派；仅证明分支存在，不证明 FP4 MMA 硬件 |
| `op/moe_init_routing_v4.cu:1892-1898` | `mode==3/9/5` 时仅检查 `strcmp(props->name, "MetaX C600-U") == 0`，设置 `mx_subgroups` / `fp8_warp_groups` | 该分支只依赖设备名，不检查 warpSize；说明设备名门控分散在不同函数且条件不完全一致 |

- `props->name` 是运行时设备属性字符串；在本仓可见的其他产品上（如 C500）不会命中。字符串本身不是 `--offload-arch` 或 `__MACA_ARCH__` 值，也不是平台枚举 `c600u` 的来源；不要从名字直接推导编译 target。
- 门控的存在说明 mcoplib 对 C600-U 有专门的数值/分派路径；仍缺少 C600-U 主机执行记录，因此不能把这些分支当作已运行验证。

## 构建 target 集合与冲突

| 证据 | locator | 内容 | 判定 |
|---|---|---|---|
| mcoplib CMake offload 列表 | `CMakeLists.txt:307`（重复于 `:394,435,523,605,634`） | 同一 `target_compile_options` 发出 `--offload-arch=xcore1000 --offload-arch=xcore1008 --offload-arch=xcore1500 --offload-arch=xcore1600` | 构建产物覆盖 4 个设备镜像；**不能**由此建立 C600-U 与单一 target 的对应 |
| FP8 pack 宏门控与注释 | `op/scale_dynamic_quant.cu:67-87` | 注释 “arch 1600 = C600-U”；`#if defined(__MACA_ARCH__) && (__MACA_ARCH__ >= 1600) && (__MACA_ARCH__ < 1700)` 下调用 `__builtin_mxc_cvt_pk4_f32tof8`；否则走软件转换 | 源码注释把 1600 区间与 C600-U 关联；门控值是区间而非单值，不能替代产品-target 表 |
| C600-U CUDA 指南自述 | `Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:1019` | “C600 是 `__MACA_ARCH__==1600`（属用 `_cfg` 变体的区间）” | 指南称 C600（不是 C600-U）为 `__MACA_ARCH__==1600`；与上面 C600-U 注释措辞并存，需按实际头文件/编译目标核对 |
| 旧 Wiki registry 与消费者构建 | `wiki/hardware/compiler-targets.md` | `data/chip-capabilities.yaml` 写 c600u `compile_target: xcore1500`；FlashMLA/flashattn 的 xcore1500 构建/README 主要对应 C600；C600-U 行标为冲突未解 | 旧 Wiki 已登记 xcore1500 vs xcore1600 冲突；没有官方 product-to-target 表，C600 与 C600-U 不能按名称等同 |

**结论写法**：回答“MetaX C600-U 是哪个编译 target”时，必须同时给两侧证据和未决状态：构建同时发射 xcore1500 与 xcore1600，源码注释/指南偏向 arch 1600（C600-U/C600），registry 写 xcore1500；在 C600-U 目标上编译并记录 `mxcc --version`、设备属性/`__MACA_ARCH__` dump 与运行结果之前，不能选定唯一 target。C550 则明确是 xcore1000 family-inherited，与此冲突无关。

## AP 与资源报告口径

固定来源：`mcoplib@39511c53` 的两份 C600-U 参考（`Skills/optimized-cuda-kernels/references/`），均非设备查询原始日志。

| 指标 | c600-optimization-guide.md | c600u_triton_kernel_optimize.md | 说明 |
|---|---|---|---|
| AP 数量 | `:32` “物理 **32 个 AP**，但设备 `multiProcessorCount` **报 28**”；`:467` “物理 64，设备报 `mpc=28`” | `:65` “计算单元 **64 AP**，每 AP 4 PEU、8 warp/PEU，≤2048 thread/AP” | 同一指南内部 32 vs 64 物理 AP 冲突；设备 mpc 两处都写 28；没有原始 `torch.cuda.get_device_properties` 输出可核 |
| warp / shuffle | `:34,465-466` warp 64；shuffle 硬件子组 16 lane | `:61-62` warp 64、shuffle 16 lane | 两处一致；仍需 C600-U 主机验证 |
| Shared memory | `:43,469` 128 KB/AP（4 block 则每 block 16 KB；多 block 平分） | `:63` 128 KB/SM | 名称 AP vs SM 不同但量级 128 KB；与 C500/C550 64 KiB 不同 |
| L1 / L2 / 寄存器 | `:44-46,470-471` L1 32 KB、L2 2 MB、寄存器 64K 32-bit/AP、单线程最大 255 | `:63-64` shared 128 KB、寄存器 255/thread（未列 L1/L2） | 与 C500 131072×32-bit/AP、8 MiB L2 不同；不得外推到 C500/C550 |
| HBM 口径 | `:48,472` datasheet 3.4–4.0 TB/s 为双 die；单 die 墙 ~1.3–1.4 TB/s | `:71-78` 单 die 流式只读 ~1474 GB/s、copy ~1322、RMW ~1326、triad ~1294 GB/s；datasheet 3480 GB/s 为双 die | 指南/实测案例口径；不是 C600-U 本仓复测，不能作 C550 带宽证据 |
| 计算峰值 | 案例/CUDA 指南未给统一峰值 | `:66-67` bf16 Tensor Core ~270 TFLOP/s、fp32/TF32 dot ~34 TFLOP/s | 仅 Triton 指南给出的 source-reported 数值；无原始基准 |

- 这些数值若用于容量或 roofline 建模只能标“C600-U 软件指南口径”，并注明同一指南内部 AP 计数冲突；C600-U 实际属性需以 C600-U 主机 `mx-smi`/设备属性查询为准。
- `c600-optimization-guide.md:26` 写 C600-U 与 A100 参数接近、只支持 `sm_80` 及以下；`:420-429` 给出 cu-bridge 环境变量，`:436` 用 `cucc -std=c++17 -arch=sm_80 -O3`。`-arch=sm_80` 是 CUDA 兼容级别，不是 `--offload-arch` 设备镜像（见 [compiler-targets](compiler-targets.md)）。

## 适用边界

- **C600-U ≠ C600**：旧 Wiki 映射 C600 → xcore1500/1500（source-reported）；C600-U 的 target 冲突未解；本卡不把二者按名称等同。
- **C600-U ≠ C550/C500**：C600-U 的 shared 128 KB、L2 2 MB、寄存器 64K/255 per thread、AP 报告 32/64/mpc28、FP8/FP4 声明与 C500/C550 的 64 KiB、8 MiB、131072×32-bit、104 AP 完全不同；C550 无 FP4 声明，C600-U 的 FP8/FP4 不能外推到 C550。C500/C550 请读 [c500](c500.md)、[c550](c550.md)、[maca-execution-model](maca-execution-model.md)、[memory-hierarchy](memory-hierarchy.md)。
- **材料边界**：旧 Wiki `metax-c600u-profile.md` 明确收集材料没有显存/互联/微架构表；“native fp8+fp4” 只是 commit-message 宣称且未复测。sglang 侧 v0522 的 SBO 白名单仅 C550/C500，C600U 不在名单；历史实现与门控见 [hardware-c600u](../../../inference/sglang/guides/hardware-c600u.md)。
- **未验证**：本仓没有 C600-U 主机、编译记录、正确性运行或性能基准；不给出 C600-U 性能/容量外推。

## 证据与验证边界

- 所有 mcoplib 行号来自固定公开快照 `hardware-mcoplib-39511c53`（revision `39511c53f37e309128284b5fd0097cbe3ee721de`，source_id `mcoplib`，Apache-2.0）；旧 Wiki 行号来自 `kernel-kernelwiki-738a1268`。未修改旧快照，未联网。
- 卡内表格只摘录短事实/行号，未复制优化指南或函数实现全文；源码行为可由快照文件逐行回查。
- 未执行编译/预处理器探针；`__MACA_ARCH__` 的 1600 区间、设备名门控与 AP 冲突需在真实 C600-U 目标机或配置了该 target 的构建环境验证；当前结论限于“固定源码中存在这些门控/冲突/文档口径”。
- 关联：[compiler-targets](compiler-targets.md)（四轴与完整映射表）、[metax-hardware-model-lookup](metax-hardware-model-lookup.md)（型号查找入口）、[matrix-compute](matrix-compute.md)（FP8/FP4 dtype 边界）、[hardware-c600u](../../../inference/sglang/guides/hardware-c600u.md)（sglang 代码门控）。
