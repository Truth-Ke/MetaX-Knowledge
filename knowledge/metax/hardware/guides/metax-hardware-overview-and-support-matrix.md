---
type: Guide
title: MetaX 硬件总览与支持矩阵（源仓可证的 SKU、target 线索、阈值与冲突）
description: 复用现有 c500/c550/model-lookup/compiler-targets 等总览卡的源仓口径索引：汇总 metax_agent4kernel_all-master 中可回查的 MXC500/MXC550/MXC588 命名与阈值配置（mxvs/xcore/mccl 契约）、C500 wiki 架构约束摘要、kernel_build 的 CUCC_TARGETS 默认值与 cudaDeviceQuery 注释、以及源仓内部冲突族；不补写源仓没有的完整 firmware/VBIOS/sGPU 矩阵或 C600-U 推断，所有阈值是配置门限而非实测。
tags:
- task.lookup
- task.validation
- topic.hardware
- topic.architecture
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: src-ov-arch
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L20-L99
  role: reference
- key: src-ov-arch-dpc
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L198-L228
  role: reference
- key: src-ov-limits
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/hw-limitations.md#L7-L27
  role: reference
- key: src-ov-throughput
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/hw-limitations.md#L52-L59
  role: reference
- key: src-ov-compiler
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/mxmaca-language-compiler.md#L124-L145
  role: reference
- key: src-ov-progguide
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/mxmaca-programming-guide.md#L193-L202
  role: reference
- key: src-ov-summary
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L7-L32
  role: reference
- key: src-ov-mxvs-specs
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs-ops-pcie-check/references/gpu_specs.yaml#L1-L35
  role: constraint
- key: src-ov-xcore-specs
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/gpu-xcore-stress-check/references/gpu_specs.yaml#L1-L18
  role: constraint
- key: src-ov-mccl-contract
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/references/execution-contract.md#L1-L24
  role: constraint
- key: src-ov-kernelbuild
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-kernel-build-verify/scripts/kernel_build.py#L503-L503
  role: implementation
- key: src-ov-op-hw
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/hardware/c500.md#L16-L23
  role: reference
- key: src-ov-maca-json
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/hardware_specs/maca_c500.json#L1-L49
  role: constraint
- key: src-ov-maca-arch
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/maca-c500-architecture.md#L45-L70
  role: reference
- key: src-ov-maca-kopt
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/maca-kernel-optimization.md#L32-L60
  role: reference
- key: src-ov-maca-quick
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/maca-quick-ref.md#L7-L31
  role: reference
- key: src-ov-maca-hwlim
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/maca-hw-limitations.md#L7-L15
  role: reference
- key: src-ov-maca-opt-guide
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/maca-c500-optimization-guide.md#L1-L34
  role: reference
- key: src-ov-maca-hwlim-freq
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/maca-hw-limitations.md#L52-L59
  role: reference
- key: src-ov-summary-formula
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L54-L66
  role: reference
aliases:
- MetaX hardware overview
- MetaX 硬件总览
- MetaX 硬件支持矩阵
- MXC500 MXC550 MXC588
- hardware support matrix
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: overview-sku-config-c500-c550
  kind: config
  section: 源仓 SKU 与规格配置矩阵
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - src-ov-mxvs-specs
  - src-ov-xcore-specs
  - src-ov-mccl-contract
  locator: metax_atomic_skills/skills/mxvs-ops-pcie-check/references/gpu_specs.yaml#L1-L35
  note: 源仓阈值配置以 MXC500/MXC550 为键：mxvs gpu_specs 给 MXC500 ops int8/bf16/fp16/fp32_vector/fp32_matrix/tf32=480/240/240/15/30/120、p2p raw_bw_unidirection=62/raw_bw=122；MXC550 ops=584/292/292/18.3/36.5/146、p2p=62/122；xcore gpu_specs 给 MXC500 max_power=350/gap_stress=20、MXC550 max_power=450/gap_stress=30，hotspot.max=83；mccl 契约归一化 MXC500→C500、MXC550→C550，非四卡 MCCL 阈值 C500=310 GB/s、C550=65 GB/s，四卡统一 180 GB/s，通过条件 actual>=threshold*0.95（等号 PASS）。gpu_specs 未写 ops/power 单位（不能推断为实测 TFLOPS/W）；所有数值是验收阈值配置，不是设备测量或产品标称。
- id: overview-sku-config-c588
  kind: config
  section: 源仓 SKU 与规格配置矩阵
  scope:
    platforms:
    - unknown
  evidence:
  - src-ov-mxvs-specs
  - src-ov-xcore-specs
  - src-ov-mccl-contract
  locator: metax_atomic_skills/skills/mxvs-ops-pcie-check/references/gpu_specs.yaml#L25-L35
  note: 源仓配置还列出 MXC588：mxvs ops int8/bf16/fp16/fp32_vector/fp32_matrix/tf32=1200/600/600/37.5/79/300、p2p=62/122、xcore max_power=850/gap_stress=30；mccl 契约把 MXC588 归一化为 C588，视为双 die（card_count=2*phisical_card_count，命令卡数最大 16），非四卡阈值 330 GB/s，且注明 330 是已批准修复、不得沿用旧摘要 65 GB/s。C588 不在本仓平台枚举 c500/c550/c600u 中，源仓也没有 C588 架构文档；不得把 C588 配置当作 C550 或 C600-U 证据。
- id: overview-arch-c500-source
  kind: doc
  section: 源仓架构约束摘要（C500 文档口径）
  scope:
    platforms:
    - c500
  evidence:
  - src-ov-arch
  - src-ov-arch-dpc
  - src-ov-limits
  - src-ov-throughput
  - src-ov-compiler
  - src-ov-progguide
  - src-ov-summary
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L7-L32
  note: C500 源仓 wiki 口径摘要：104 AP、4 PEU/AP、8 waves/PEU、64-thread wave、16 lanes/PEU、5 issue slots（MMA 与 Vector ALU 共用槽 2）；Max Threads/Block 1024、Max Warps/AP 32（2048 线程）、Shared Memory 64KB/AP、32 banks×4B（512×32 two-port 1R/1W）、L2 8MB/128B line、DRAM 64GB、MTREG 2048/AP+STREG 3200/AP、每 wave 上限 256 MTREG/104 STREG、Block Size 建议≥512、Occupancy 至少 8 active warps/AP（25%）；GVM Buffer ≤12 正常/13-16 拥堵/≥17 严重，BSM 16 条两通道且 sts 不能连续 cycle；private memory 在片外、max 256 MTREG/warp、可用 `ldp`/`.local` 检测；线程吞吐 512 threads/6 cycles≈85/cycle、16B/thread 约 50% 效率；编程指南建议 16 字节对齐、warpSize=64 不可硬编码 32。全为 source-reported/经验口径，无本仓实测；细节由 c500/memory-hierarchy/maca-execution-model/matrix-compute 卡承载。
- id: overview-target-hints
  kind: code
  section: 目标与命名线索
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - src-ov-kernelbuild
  - src-ov-mccl-contract
  locator: metax_atomic_skills/skills/sglang-kernel-build-verify/scripts/kernel_build.py#L503-L503
  note: sglang-kernel-build-verify 的 CLI 默认 `--cucc-targets xcore1000,xcore1500`（后续导出为 CUCC_TARGETS）；这是该构建脚本的默认值，不是按 SKU 的官方映射，也不能证明 C550 或 C600-U 的目标串。mccl 契约只做型号字符串归一化 MXC500→C500、MXC550→C550（C588 另见上），不是 target 映射。完整 target/宏轴与 C600-U 冲突以 compiler-targets/model-lookup 既有卡为准；源仓不提供 `__MACA_ARCH__` 映射或 C600-U target 结论。
- id: overview-conflict-families
  kind: config
  section: 源仓内的口径冲突
  scope:
    platforms:
    - c500
  evidence:
  - src-ov-maca-json
  - src-ov-op-hw
  - src-ov-maca-arch
  - src-ov-maca-kopt
  - src-ov-maca-quick
  - src-ov-maca-hwlim
  - src-ov-arch
  - src-ov-summary
  - src-ov-maca-opt-guide
  - src-ov-maca-hwlim-freq
  - src-ov-summary-formula
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/hardware_specs/maca_c500.json#L1-L49
  note: 源仓冲突族：频率（maca_c500.json:13 与 maca-hw-limitations:56 写 955MHz，SUMMARY:59 峰值公式写 1125MHz）；HBM 带宽（c500-architecture:85 存储表 ~1843GB/s vs :155 微基准表 1843 B/cycle；maca_c500.json:15-17 写 1.2TB/s 理论+600-800GB/s 有效；operator hardware/c500.md:18 写约 1.55TB/s）；shared（maca_c500.json:18-19 与 maca-c500-optimization-guide.md:9 写 64KB 总/每 block 16KB，架构/编程资料写 64KB/AP）；L1/L2 line（maca_c500.json:22 写 L1 line 1024B，架构页写 L2 line 128B）；寄存器（operator hardware/c500.md:22 写 64K 32-bit，arch 页 MTREG 2048×64×32-bit + STREG 3200/AP，maca-c500-architecture:51 写 512KB/AP）；per-wave STREG（maca-quick-ref:22 写 256，arch 页写 104）；DPC/AP（arch 页写 13-14 AP/DPC 与 4×13×8=416 PEU/104 AP）；Kernel 优化副本 maca-kernel-optimization（393 行）与 wiki/optimize/kernel-optimization（438 行）存在差异但未逐项对账。逐条来源与验证方法见硬件冲突登记卡。
- id: overview-boundaries
  kind: doc
  section: 支持矩阵边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - src-ov-mxvs-specs
  - src-ov-kernelbuild
  - src-ov-maca-arch
  - src-ov-mccl-contract
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/references/execution-contract.md#L1-L24
  note: 支持矩阵只表示“源仓存在哪些 SKU 配置/命名/阈值/文档片段”：源仓没有 C550 架构文档或主机实测，没有 C600/C600-U 的 target/架构证据，没有完整 firmware/VBIOS/sGPU 矩阵；阈值配置不是实测、也不是产品标称；maca-kernel-optimization 等 vllm 副本是源仓内的重复拷贝；型号/target 细节复用现有 metax-hardware-model-lookup、compiler-targets、c500、c550、c600u-software-evidence 与 c500-gemm-hardware-envelope，不在本卡重复展开。
---
# MetaX 硬件总览与支持矩阵（源仓可证的 SKU、target 线索、阈值与冲突）

## 总览与复用入口

本卡是源仓口径的硬件总览/支持矩阵，**复用现有总览与型号卡**而不重复其细节：芯片档案与运行时字段见 [c500](c500.md)、[c550](c550.md)，型号/设备字符串与 target 映射见 [metax-hardware-model-lookup](metax-hardware-model-lookup.md)、[compiler-targets](compiler-targets.md)、[c600u-software-evidence](c600u-software-evidence.md)，共架构执行/存储/矩阵见 [maca-execution-model](maca-execution-model.md)、[memory-hierarchy](memory-hierarchy.md)、[matrix-compute](matrix-compute.md)，GEMM 预算见 [c500-gemm-hardware-envelope](c500-gemm-hardware-envelope.md)，约束速查见 [c500-constraints-cheatsheet](c500-constraints-cheatsheet.md)，验收门限见 [metax-hardware-acceptance-thresholds](metax-hardware-acceptance-thresholds.md)，SKU/目标/阈值区别见 [metax-sku-target-and-threshold-differences](metax-sku-target-and-threshold-differences.md)，冲突见 [hardware-conflict-register-and-verification-plan](hardware-conflict-register-and-verification-plan.md)。

来源全部为本地只读工作区 `metax_agent4kernel_all-master` 的实际文件（`sources/evidence/agent4kernel-hw/manifest.tsv` 记录相对路径/SHA-256/行数；来源登记见 `sources/registry/agent4kernel-all.yaml`），不造 commit，不把配置门限或文档值写成实测或“已支持”。

**直接结论**：源仓只能支持 C500/C550/C588 的 SKU 配置键、阈值门限、target 默认值与注释级线索；不能证明完整产品线/firmware/VBIOS/sGPU 矩阵、C600-U 推断或任何实测。

## 源仓 SKU 与规格配置矩阵

源仓能证的三类 SKU 名字来自阈值 YAML 与 MCCL 契约（**不是架构文档全集**）：

| SKU 键 | 归一化名 | mxvs OPS 阈值（int8 / bf16 / fp16 / fp32_vector / fp32_matrix / tf32） | PCIe p2p（单向 raw_bw_unidirection / 双向 raw_bw） | xcore 压测（max_power ± gap_stress） | MCCL 非四卡阈值 |
|---|---|---|---|---|---|
| MXC500 | C500 | 480 / 240 / 240 / 15 / 30 / 120 | 62 / 122 | 350 ± 20 | 310 GB/s |
| MXC550 | C550 | 584 / 292 / 292 / 18.3 / 36.5 / 146 | 62 / 122 | 450 ± 30 | 65 GB/s |
| MXC588 | C588（契约双 die 规则） | 1200 / 600 / 600 / 37.5 / 79 / 300 | 62 / 122 | 850 ± 30 | 330 GB/s |

- **全局热点上限**：`temperature.hotspot.max = 83`°C（xcore `gpu_specs.yaml:1-4`），压测契约按尾段热点平均与 `max_power ± gap_stress` 裁决（见验收门限卡）。
- **MCCL 四卡**：无论 SKU，`card_count == 4` 阈值统一 180 GB/s；其他卡数用上表非四卡值；通过条件 `actual >= threshold * 0.95`（等号 PASS）。C588 的 330 GB/s 是针对来源摘要冲突的已批准修复，契约明确不得沿用旧摘要的 65 GB/s；C550 的 65 GB/s 仍是源仓配置值（与 C500 310 差异很大，源仓未解释原因）。
- **单位未声明**：`gpu_specs.yaml` 的 ops（与 power）字段没有写单位（`power` 从上下文看是 W；ops 不能擅自写成实测 TFLOPS）。这些是**阈值配置**，既不是设备实测峰值，也不是产品标称；不能拿来算 roofline 分母或与 c550 卡的产品档位直接比较。
- **C588 边界**：mccl 契约把 MXC588→C588 并规定双 die `card_count = 2 * phisical_card_count`、命令卡数上限 16；但本仓平台枚举只有 `c500`/`c550`/`c600u`，C588 不是注册平台，源仓也没有 C588 架构文档。不要用 C588 配置替代 C550/C600-U 结论。

## 源仓架构约束摘要（C500 文档口径）

以下是源仓 wiki/副本中可回查的 C500 条目（**全部 source-reported/经验值，无本仓测量**）；详细字段与反例见 [c500](c500.md)、[memory-hierarchy](memory-hierarchy.md)、[maca-execution-model](maca-execution-model.md)、[matrix-compute](matrix-compute.md)、[c500-constraints-cheatsheet](c500-constraints-cheatsheet.md)：

- **并行与发射**：104 AP、4 PEU/AP、8 resident waves/PEU、16 lanes/PEU、64-thread wave；5 个发射槽（槽 2 MMA 与 Vector ALU 共用；槽 3 Vector Memory；槽 4 Shared Memory；槽 5 MISC）；Block 上限 1024 threads，建议 ≥512（8+ waves 填 4 PEU）。
- **存储与寄存器**：shared 64KB/AP、32 banks×4B、512×32 two-port RAM、128B/cycle/AP；L2 8MB、128B line、4096B/cycle；DRAM 64GB，表格分别出现 ~1843GB/s 与 ~1843 B/cycle 两种单位写法（冲突）；MTREG 2048/AP + STREG 3200/AP、每 wave 256 MTREG/104 STREG；Vector L1 32KB/AP 默认关闭；Scalar L1 32KB 由 2 AP 共享、IL1 32KB、Dcache 16KB。
- **限制与经验**：private memory 在片外，`ldp`/`.local`/`ld.local`/`st.local` 可检测，`__launch_bounds__`/内联/向量类型/缩短生命周期可缓解；partial write 会触发 128B RMW，Cycle Trace 中 GVM Store→Arrive >600ns 是信号；GVM Buffer ≤12 正常、13-16 拥堵、≥17 严重；BSM Buffer 16 条两通道、4 PEU 连续 4 条即占满、`sts` 不能连续 cycle；线程吞吐 512 threads/6 cycles≈85/cycle，16B/thread 在 ~955MHz 下约 50% 效率；shuffle 延迟大，建议内置 Reduce/fast_shuffle；编程指南建议全局/共享按 16 字节对齐、`warpSize=64` 不可硬编码 32。
- **C550 不在此摘要**：源仓 wiki 没有 C550 架构页；`gpu_specs`/MCCL 契约只提供 C550 的 SKU 阈值与归一化。C550 的 family-inherited 资源值请看 [c550](c550.md) 与 [c500-to-c550](../../../kernel/shared/interoperability/c500-to-c550.md)，不要从本表推断 C550 实测。

## 目标与命名线索

- `sglang-kernel-build-verify/scripts/kernel_build.py:503` 的 CLI 默认 `--cucc-targets xcore1000,xcore1500`，后续 `export CUCC_TARGETS=...` 并用于构建（L177 等）。这只是该构建脚本的默认目标集合（同时编 xcore1000 与 xcore1500 两个镜像），**不是按 SKU 的官方映射**，不能证明 C550 有独立 target，也不能据此给 C600-U 选边。
- MCCL 契约（`execution-contract.md:5-8`）只做字符串归一化：`MXC500 -> C500`、`MXC550 -> C550`、`MXC588 -> C588`，混合或其他型号为 `OTHER`；C588 双 die 规则如上。它不提供 `--offload-arch`、`__MACA_ARCH__` 或产品-镜像映射。
- 源仓没有 `__MACA_ARCH__` 分支表、C550 专属 target 串或 C600/C600-U target 证据；这些只应引用既有 [compiler-targets](compiler-targets.md) 与 [metax-hardware-model-lookup](metax-hardware-model-lookup.md) 中带冲突标注的内容，不在本卡补造。

## 源仓内的口径冲突

源仓文档/脚本副本之间存在多组未消解冲突，本卡只列族类并指向登记表（逐条文件:行与验证方法见 [hardware-conflict-register-and-verification-plan](hardware-conflict-register-and-verification-plan.md)）：

1. **频率**：`maca_c500.json:13` 与 `maca-hw-limitations.md:56` 写 955 MHz，`SUMMARY.md:59` 峰值公式写 1125 MHz，微基准局部 `deviceQuery.h:8` 写 1410 MHz，`cudaDeviceQuery.h:79-83` 注释写 C500 1125 / C550 1500 且代码硬编码 1125。
2. **带宽**：`c500-architecture.md:85` 存储表 ~1843GB/s 与 `:155` 微基准表 1843 B/cycle 单位冲突；`maca_c500.json:15-17` 写 1.2TB/s 理论 + 600-800GB/s 有效；`maca_operator_skill/.../c500.md:18` 写约 1.55TB/s；`hw-limitations.md:56` 写 ~955MHz 下约 1200 B/cycle。
3. **shared/L1/寄存器**：`maca_c500.json:18-19` 与 `maca-c500-optimization-guide.md:9` 写 total 64KB、max 16KB per block；架构页写 64KB/AP。`maca_c500.json:22` 与优化指南写 L1 line 1024B；架构页写 L2 line 128B。`maca_operator_skill/.../c500.md:22` 写 64K 32-bit registers；架构页为 MTREG 2048（2048-bit/MTREG）+STREG 3200/AP，`maca-c500-architecture.md:51` 写 512KB/AP。`maca-quick-ref.md:22` 写 Max streg/Warp 256，架构页写 104。
4. **AP 计数与副本漂移**：`c500-architecture.md:198-205` 写每 DPC 最多 13-14 AP 与 4×13×8=416 PEU(104 AP)；`glossary.md:12` 写每 DPC 13 AP。`vllm_opt_skill/.../maca-kernel-optimization.md`（393 行）与 `wiki/optimize/kernel-optimization.md`（438 行）非逐字节相同、`maca-c500-architecture.md`（161 行）与 `wiki/arch/c500-architecture.md`（236 行）不同、`maca-quick-ref.md`（122 行）与 `SUMMARY.md`（140 行）不同；`maca-hw-limitations.md` 与 `wiki/arch/hw-limitations.md` 字节相同（83 行）。引用时必须固定具体文件与行号。

## 支持矩阵边界

- **源仓能证明的**：MXC500/MXC550/MXC588 的阈值配置键值；MCCL 归一化/双 die/阈值裁决；sglang kernel 构建脚本的 `CUCC_TARGETS` 默认串；C500 wiki/副本中若干架构与限制片段；C500 模板/微基准源码中的常量与冲突。
- **源仓不能证明的**：完整产品线/firmware/VBIOS/sGPU 矩阵；C550 架构规格或任何主机实测；C600/C600-U 的架构/target 结论；任何实测峰值、锁频基线或“已支持”结论；任何 Git commit（工作区无 `.git`）。阈值配置不等于产品标称或实测（标称/实测口径见 [c550](c550.md)、[c500](c500.md) 与观测卡）。
- **证据登记**：来源登记见 `sources/registry/agent4kernel-all.yaml`，仅保存相对路径/SHA-256/行数与提炼知识，不复制源码或大表。

## 相关卡与参考

- 现有总览/型号：[c500](c500.md) · [c550](c550.md) · [metax-hardware-model-lookup](metax-hardware-model-lookup.md) · [compiler-targets](compiler-targets.md) · [c600u-software-evidence](c600u-software-evidence.md)
- 共架构与预算：[maca-execution-model](maca-execution-model.md) · [memory-hierarchy](memory-hierarchy.md) · [matrix-compute](matrix-compute.md) · [c500-gemm-hardware-envelope](c500-gemm-hardware-envelope.md) · [c500-vector-unit](c500-vector-unit.md)
- 速查与专题（需要约束、参考值/复测边界、SKU 差异、验收门限或冲突登记时跳转）：[c500-constraints-cheatsheet](c500-constraints-cheatsheet.md) · [c500-measured-observations-and-methodology](c500-measured-observations-and-methodology.md) · [metax-sku-target-and-threshold-differences](metax-sku-target-and-threshold-differences.md) · [metax-hardware-acceptance-thresholds](metax-hardware-acceptance-thresholds.md) · [hardware-conflict-register-and-verification-plan](hardware-conflict-register-and-verification-plan.md)
- 来源定位：`metax_atomic_skills/skills/{mxvs-ops-pcie-check,gpu-xcore-stress-check, mccl-single-node-performance-check, sglang-kernel-build-verify}/**`，`metax_kernelopt_wiki/wiki/arch/{c500-architecture,hw-limitations,mxmaca-language-compiler,mxmaca-programming-guide}.md`，`metax_kernelopt_wiki/wiki/SUMMARY.md`，`maca_kernel_optimize_assistant/skills/maca_operator_skill/references/hardware/c500.md`，`vllm_opt_skill/skills/{vllm-baseline-hotspot-analysis/scripts/hardware_specs/maca_c500.json, vllm-custom-op-integration/references/maca-*.md}`（本地清单 `sources/evidence/agent4kernel-hw/manifest.tsv`）。
