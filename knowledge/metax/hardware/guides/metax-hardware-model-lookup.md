---
type: Guide
title: 'MetaX hardware model lookup: C500 / C550 / C600-U names, targets, device strings and AP reporting'
description: MetaX 硬件型号查找入口：对照 C500/C550/C600/C600-U 的产品名、MXC 字符串、平台枚举、软件设备名、--offload-arch/xcore 与 __MACA_ARCH__、compute capability 及 AP 报告口径；明确 C550 family-inherited xcore1000、C600-U 的 xcore1500/xcore1600 冲突与 32/64/mpc28 AP 报告矛盾，并链接 c500/c550/c600u 卡片与 compiler-targets。
tags:
- task.lookup
- task.validation
- topic.hardware
- topic.terminology
- topic.compilation
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: wiki-compiler
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/compiler-targets.md#L1-L390
  locator: wiki/hardware/compiler-targets.md
  role: reference
- key: wiki-c500
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/c500.md#L1-L227
  locator: wiki/hardware/c500.md
  role: reference
- key: wiki-c550
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/c550.md#L1-L231
  locator: wiki/hardware/c550.md
  role: reference
- key: wiki-c600u
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c600u-profile.md#L1-L18
  locator: sources/docs/metax-c600u-profile.md
  role: reference
- key: exp-c500-device-query
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L1-L117
  locator: sources/experiments/exp-c500-device-query.md
  role: evidence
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
aliases:
- hw-metax-hardware-model-lookup
- MetaX 型号查找
- 怎么辨别 C500 C550 C600-U
- 硬件型号查找
- MXC500 MXC550 MXC600U
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: lookup-product-strings
  kind: doc
  section: 型号、字符串与平台枚举
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - wiki-c500
  - wiki-c550
  - wiki-c600u
  - exp-c500-device-query
  - mcoplib-routing
  locator: wiki/hardware/compiler-targets.md#L39-L53
  note: C500 设备名 MetaX C500（MXC500），完成运行时查询（104 AP/64 wave/2048 threads 等）的是 C500 主机；C550 产品名 MetaX C550（MXC550），OAM 1.5/2.0，无主机验证；C600-U 的软件设备名精确字符串为 "MetaX C600-U"（mcoplib 在 warpSize==64 时门控）；C600 与 C600-U 是不同名称/条目，不能按名称等同。平台枚举仅 c500/c550/c600u。
- id: lookup-target-mapping
  kind: code
  section: 编译 target 与宏映射
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - wiki-compiler
  - mcoplib-cmake
  - mcoplib-scale-quant
  - mcoplib-c600-guide
  locator: wiki/hardware/compiler-targets.md#L39-L80
  note: C500=xcore1000（另有 xcore1008 C500 分支），__MACA_ARCH__ 1000；C550 无独立 target，按 xcore1000 family-inherited（未发现 C550 专属值/构建目标）；C600=xcore1500/1500（source-reported）；C600-U 冲突：旧 Wiki registry 写 xcore1500，mcoplib CMakeLists.txt:307 同时发射 xcore1000/1008/1500/1600，scale_dynamic_quant.cu:67-87 以 __MACA_ARCH__>=1600&&<1700 门控并注 arch1600=C600-U，c600 guide:1019 称 C600 __MACA_ARCH__==1600；冲突未消解，不能写死单一 target。compute capability 8.0 是 MACA 兼容号，不是 xcore target/SM 8.0。
- id: lookup-runtime-ap-reporting
  kind: doc
  section: 运行时设备属性与 AP 报告口径
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - exp-c500-device-query
  - wiki-c500
  - wiki-c550
  - mcoplib-c600-guide
  - mcoplib-c600u-triton
  locator: sources/experiments/exp-c500-device-query.md#L1-L117
  note: C500 运行时报告 104 AP、wave 64、2048 threads/AP、1024 threads/block、65536 B shared/AP 与 /block、131072×32-bit regs/AP、8 MiB L2、compute capability 8.0（2026-11-30）；C550 同值仅 family-inherited，无主机查询；C600-U 软件指南报告互相矛盾：c600 guide:32 物理32 AP/设备 mpc 28，:467 物理64/设备 mpc 28，triton guide:65 64 AP（4 PEU/AP、8 warp/PEU、≤2048 thread/AP），另有 shared 128KB/L1 32KB/L2 2MB/regs 64K 32-bit/AP max255；均未在 C600-U 主机验证，不能与 C500 104 AP 或 C550 继承混写。
- id: lookup-software-device-name
  kind: code
  section: 软件设备名与门控
  scope:
    platforms:
    - c600u
  evidence:
  - mcoplib-routing
  locator: op/moe_init_routing_v4.cu#L155-L162
  note: mcoplib@39511c53 在 USE_MACA 下检查 props->warpSize==64 && strcmp(props->name,"MetaX C600-U")==0 选择 inverse sort；同文件 :1857-1871 用同一字符串门控 Float4_e2m1fn_x2/BF16 行路径，:1892-1898 仅按 name 选择 MXFP4/FP8 warp-group 分支。只证明软件期待的设备名，不证明平台枚举/编译 target/硬件能力。
- id: lookup-boundaries
  kind: doc
  section: 适用边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - wiki-compiler
  - wiki-c550
  - wiki-c600u
  locator: wiki/hardware/compiler-targets.md#L295-L323
  note: C600 与 C600-U 不按名称推导等价；C600-U 的 FP8/FP4、128KB shared、AP 32/64/mpc28 不得外推到 C550/C500；C550 无 C550 主机验证，不能把 C500 运行时值写成 C550 实测；平台过滤 unknown 不命中；型号判定需记录 mx-smi/设备属性/mxcc 版本而不仅靠名称。
---
# MetaX hardware model lookup: C500 / C550 / C600-U

## 型号、字符串与平台枚举

本卡是 `metax/hardware` 的型号查找入口：先按产品名/字符串/平台枚举定位，再查执行模型、存储与 target。芯片详细画像见 [c500](c500.md) / [c550](c550.md)，C600-U 软件证据见 [c600u-software-evidence](c600u-software-evidence.md)，编译器四轴与完整映射见 [compiler-targets](compiler-targets.md)。

| 产品 | 常见别名/字符串 | 本仓平台枚举 | 形态/定位 | 主机验证状态 | 主卡 |
|---|---|---|---|---|---|
| MetaX C500 | MetaX C500、MXC500、曦云 C500 | `c500` | PCIe board；XCORE 1.0；xcore1000 | 有 2026-11-30 运行时查询（104 AP 等） | [c500](c500.md) |
| MetaX C550 | MetaX C550、MXC550、C550（工具清单另有 C550-PL 名称，未作为平台） | `c550` | OAM 1.5/2.0；XCORE 1.0；xcore1000 family-inherited | **无 C550 主机验证**；产品级 claims 为 source-reported | [c550](c550.md) |
| MetaX C600 | C600（旧 Wiki 消费者构建映射 xcore1500） | 无独立枚举（本仓平台枚举不含 c600；不要用 c550 代替） | 与 C600-U 不同条目 | 无本仓主机验证 | [compiler-targets](compiler-targets.md) |
| MetaX C600-U | 运行时软件设备名精确为 `MetaX C600-U`（mcoplib 门控） | `c600u` | 相邻产品；target 与 AP 报告存在固定来源冲突 | 无本机验证；仅有 mcoplib 软件门控/指南 | [c600u-software-evidence](c600u-software-evidence.md)、[hardware-c600u](../../../inference/sglang/guides/hardware-c600u.md) |

- 平台枚举取值只用 `governance/registries/values.yaml` 的 `c500`/`c550`/`c600u`；`unknown` 不作为通配；C600 不在枚举中时不要伪造成 `c600u`。
- mcoplib 的 `strcmp(props->name, "MetaX C600-U") == 0`（`op/moe_init_routing_v4.cu:155-162` 等）是**运行时设备字符串门控**，不是型号签发或硬件能力证明；源码注释中 “C600” 与设备名 “MetaX C600-U” 不能被合并。

## 编译 target 与宏映射

| 产品/线索 | `--offload-arch` | `__MACA_ARCH__` | 固定证据 | 状态/用法 |
|---|---|---|---|---|
| C500 | `xcore1000`（另有 `xcore1008` 同属 C500 分支） | 1000（1008 备用） | 旧 Wiki `compiler-targets`；FlashMLA/flashattn 构建；mcoplib C500 分支注释 | source-reported，强旁证；运行时 compute capability 8.0 不是 target |
| C550 | `xcore1000` | 1000 | 无 C550 专属 target 串；C500/C550 同属 XCORE 1.0；旧 Wiki 记录无独立 C550 target | **family-inherited**；发布 C550 二进制前需 C550 目标编译确认 |
| C600 | `xcore1500` | 1500 | mcoplib CV CMake C600→xcore1500；FlashMLA/flashattn xcore1500 构建；旧 Wiki | source-reported；非本机验证 |
| C600-U（registry 侧） | `xcore1500` | 1500（对应 registry 推断） | 旧 Wiki `data/chip-capabilities.yaml` c600u row（经 `wiki/hardware/compiler-targets.md` 引用） | source-reported；与下行冲突 |
| C600-U（mcoplib/指南侧） | 构建集合同时发 xcore1000/xcore1008/xcore1500/xcore1600（`CMakeLists.txt:307`） | 1600..1700 区间门控（`op/scale_dynamic_quant.cu:67-87` 注释 arch1600=C600-U；`c600-optimization-guide.md:1019` 称 C600 `__MACA_ARCH__==1600`） | mcoplib@39511c53 固定快照 | **冲突未消解**；不得写死 `xcore1500` 或 `xcore1600` |

- `-arch=sm_80`（C500/C600-U 指南均出现）是 cu-bridge 的 CUDA 兼容级别，不是 `--offload-arch=xcoreNNNN`，也不代表 NVIDIA SM80 特性可用；见 [compiler-targets](compiler-targets.md)。
- `xcore1089`、`xcore1501` 仅出现在陈旧 README/CLAUDE 文本，没有构建目标使用；`major/minor` 的 8.0 也不能直接喂给 MACA arch switch（FlashMLA 按 `major*100+minor` 期待 1000/1500；确切 `mcGetCurrentDeviceProperties` 值需目标机验证）。

## 运行时设备属性与 AP 报告口径

| 产品 | 报告来源 | AP 数量 | 其他高频属性 | 口径类型 | 可比较性 |
|---|---|---|---|---|---|
| C500 | 2026-11-30 `torch.cuda.get_device_properties` / `mx-smi` | 104 AP | wave 64；2048 threads/AP；1024 threads/block；65536 B shared/AP 与 /block；131072×32-bit regs/AP；8 MiB L2；compute capability 8.0（MACA 兼容号）；1125 MHz core observed；1800 MHz memory | runtime-verified / runtime-observed | C500 单机固定记录；C550 可作 family-inherited 起点但非实测 |
| C550 | 无主机查询 | 104（family-inherited） | wave 64、shared 65536 B、regs 131072、L2 8 MiB、cc 8.0 全部 family-inherited；产品级 HBM 1600-1800 GB/s、896 GB/s 8-card 聚合、450/250 W | 继承 + product source-reported | 不可写成 C550 实测 |
| C600-U | `c600-optimization-guide.md:32,467` | 文本写物理 32 AP/设备 mpc 28，表格写物理 64 AP/设备 mpc 28（自相矛盾） | shared 128 KB/AP（Triton 128 KB/SM）、L1 32 KB、L2 2 MB、寄存器 64K 32-bit/AP 且 255/thread、warp 64、shuffle 子组 16 lane | 软件指南口径，非主机查询 | 与 C500/C550 不同；不能拿来反驳或替代 C500 记录 |
| C600-U | `c600u_triton_kernel_optimize.md:61-78` | 计算单元 64 AP；4 PEU/AP；8 warp/PEU；≤2048 thread/AP | bf16 Tensor Core ~270 TFLOP/s、fp32/TF32 dot ~34 TFLOP/s（指南值）；单 die 流式只读 ~1474 GB/s | 软件指南口径 | 同上；无数值可作 C550 证据 |

- **判定口径**：遇到 `MetaX C600-U` 相关数量先问“是设备属性报告、构建配置、registry 还是指南文本”；C600-U 文档内部 32/64 与 mpc 28 冲突，不能把 mpc 28 当作物理 AP 数，也不能把 64 AP 与 C500 的 104 AP 直接比较。
- 若需把某型号声明晋升为实测，记录 `mx-smi -L`/`--show-version`、`mxcc --version`、`torch.cuda.get_device_properties(0)` 的 name/`warp_size`/`multi_processor_count` 等完整输出，并绑定 SDK/驱动/编译 target。

## 软件设备名与门控

- mcoplib@39511c53 在 `op/moe_init_routing_v4.cu:155-162`（`#ifdef USE_MACA` + `warpSize == 64` + name `MetaX C600-U`）门控 inverse sort；`:1857-1871` 用同一设备名门控 `Float4_e2m1fn_x2`/BF16 行路径；`:1892-1898` 仅按设备名选择 MXFP4/FP8 warp-group 模式。字符串证据只说明软件路径，不替代硬件规格或 target 映射。
- C600-U 的 FP8 pack builtin 门控 `__MACA_ARCH__ >= 1600 && < 1700`（`op/scale_dynamic_quant.cu:67-87`）与 C600 指南 `__MACA_ARCH__==1600` 的关系仍需按目标头文件核实；C550 的 xcore1000 不落在此区间。
- sglang 侧 C600-U 的代码门控（SBO 白名单、DeepGEMM mctlassEx 路径等）另见 [hardware-c600u](../../../inference/sglang/guides/hardware-c600u.md)，不要与芯片规格混写。

## 适用边界

- **不要按名称推导**：C600 与 C600-U 不是同一行；C600-U 不能继承 C550/C500 的资源数值，C550 不能继承 C600-U 的 128 KB shared/2 MB L2/FP8-FP4 声明。
- **平台过滤**：查询 `--platform c550` 只应返回明确 c550 或 family-inherited 标注的卡；`unknown` 不命中；C550 产品档位 1600-1800 GB/s 是 product class，不是实测；896 GB/s 是 8-card 互连聚合。
- **型号查找路径**：先用本卡定位产品/字符串/平台枚举 → 读对应 [c500](c500.md)/[c550](c550.md)/[c600u-software-evidence](c600u-software-evidence.md) → 查 [maca-execution-model](maca-execution-model.md)/[memory-hierarchy](memory-hierarchy.md)/[matrix-compute](matrix-compute.md) 的共用硬件事实 → 用 [compiler-targets](compiler-targets.md) 的 target 轴做构建核对。
- 本卡不新增任何硬件测量；所有非 C500 runtime 数值均为 product/guide/source-reported，C550/C600-U 无主机验证。

## 相关卡与参考

- [hw-c500](c500.md) · [hw-c550](c550.md) · [hw-maca-execution-model](maca-execution-model.md) · [hw-memory-hierarchy](memory-hierarchy.md) · [hw-matrix-compute](matrix-compute.md) · [hw-compiler-targets](compiler-targets.md)
- [hw-c500-gemm-hardware-envelope](c500-gemm-hardware-envelope.md) · [hw-c600u-software-evidence](c600u-software-evidence.md) · [hardware-c600u（sglang 侧）](../../../inference/sglang/guides/hardware-c600u.md)
- 固定来源快照：`kernel-kernelwiki-738a1268`（旧 Wiki 硬件/编译器页）、`hardware-mcoplib-39511c53`（mcoplib@39511c53 的 C600-U 软件证据与构建文件）。

## 源仓补充

需要查源仓的 MXC500/MXC550/MXC588 配置键、`cudaDeviceQuery.h` 的 `kWarpSize`/1125 MHz 硬编码与 C550 1500 MHz 注释、`kernel_build.py` 默认 targets 时，跳到 [metax-hardware-overview-and-support-matrix](metax-hardware-overview-and-support-matrix.md)、[metax-sku-target-and-threshold-differences](metax-sku-target-and-threshold-differences.md)、[c500-microbenchmark-suite](../../../kernel/shared/guides/c500-microbenchmark-suite.md) 与 [hardware-conflict-register-and-verification-plan](hardware-conflict-register-and-verification-plan.md)。本卡保留公开来源结论；细节以补充卡为准。
