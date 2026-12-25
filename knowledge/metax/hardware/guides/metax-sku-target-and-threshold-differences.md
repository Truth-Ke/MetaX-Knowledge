---
type: Guide
title: MetaX SKU、target 线索与阈值差异（源仓可证范围，区分配置/注释/实测）
description: 仅使用 metax_agent4kernel_all-master 实际文件，区分 MXC500/MXC550/MXC588 的 SKU 命名归一化（MCCL 契约）、阈值配置差异（mxvs ops/p2p、xcore power/hotspot、MCCL 95% 门限）、target/默认值线索（kernel_build 的 CUCC_TARGETS 默认 xcore1000,xcore1500、cudaDeviceQuery.h 的 C550 1500MHz 注释与 1125 硬编码）以及源仓未建立的关系（无 C550 target/架构文档/主机实测、无 C600-U target、无跨代迁移教程）；不把配置门限当实测峰值，也不把 C588 映射到 c550/c600u。
tags:
- task.lookup
- task.validation
- task.migration
- topic.hardware
- topic.compilation
- topic.terminology
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: src-sku-mxvs-specs
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs-ops-pcie-check/references/gpu_specs.yaml#L1-L35
  role: constraint
- key: src-sku-xcore-specs
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/gpu-xcore-stress-check/references/gpu_specs.yaml#L1-L18
  role: constraint
- key: src-sku-mccl-contract
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/references/execution-contract.md#L1-L24
  role: constraint
- key: src-sku-mccl-skill-1
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/SKILL.md#L29-L35
  role: constraint
- key: src-sku-mccl-skill-2
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/SKILL.md#L45-L54
  role: constraint
- key: src-sku-mccl-eval
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/scripts/evaluate_mccl_performance.py#L7-L12
  role: implementation
- key: src-sku-mccl-eval-pass
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/scripts/evaluate_mccl_performance.py#L132-L144
  role: implementation
- key: src-sku-devq
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/common/include/cudaDeviceQuery.h#L78-L83
  role: header
- key: src-sku-kernelbuild
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-kernel-build-verify/scripts/kernel_build.py#L503-L503
  role: implementation
- key: src-sku-kernelbuild-test
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-kernel-build-verify/scripts/kernel_build.py#L545-L557
  role: implementation
- key: src-sku-maca-arch
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/maca-c500-architecture.md#L111-L141
  role: reference
- key: src-sku-kernelbuild-export
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-kernel-build-verify/scripts/kernel_build.py#L177-L177
  role: implementation
aliases:
- MetaX SKU differences
- MXC500 MXC550 MXC588 threshold
- C500 C550 target differences
- SKU 阈值差异
- 跨代迁移缺口
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: sku-normalization-c500-c550
  kind: config
  section: SKU 名称归一化与平台枚举边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - src-sku-mccl-contract
  - src-sku-mxvs-specs
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/references/execution-contract.md#L5-L8
  note: MCCL 契约用一次成功的 `/usr/bin/mx-smi -L`（或等价绝对路径）解析库存，物理卡数按 `^GPU#` 行数计数（字段保留来源拼写 `phisical_card_count`），型号归一化 MXC500→C500、MXC550→C550、MXC588→C588，混合或其他为 OTHER；C588 双 die 规则另述。mxvs/xcore 的 gpu_specs 以 MXC500/MXC550/MXC588 为顶层键。这些是配置/契约字符串，不是硬件验证或编译 target 映射；KB 平台枚举固定为 c500/c550/c600u，C588 不在其中，不得把 OTHER 或未知型号默认成某 SKU。
- id: sku-c588-rules
  kind: config
  section: SKU 名称归一化与平台枚举边界
  scope:
    platforms:
    - unknown
  evidence:
  - src-sku-mccl-contract
  - src-sku-mccl-skill-1
  - src-sku-mccl-skill-2
  - src-sku-mccl-eval
  - src-sku-mxvs-specs
  - src-sku-xcore-specs
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/references/execution-contract.md#L13-L15
  note: MXC588 仅在源仓配置/契约中出现：gpu_specs 写 ops int8/bf16/fp16/fp32_vector/fp32_matrix/tf32=1200/600/600/37.5/79/300、p2p raw_bw_unidirection=62/raw_bw=122、max_power=850/gap_stress=30；MCCL 契约与 SKILL 规定 C588 为双 die，card_count=2*phisical_card_count（最大 16），非四卡阈值 330 GB/s，并注明 330 是针对来源摘要冲突的已批准修复、不得沿用旧摘要 65 GB/s；evaluate_mccl_performance.py:11 的 NON_FOUR_THRESHOLDS 字典写 C500=310/C550=65/C588=330；SKILL 声称 fixture 覆盖四卡/非四卡、C588 双 die、16 卡上限、缺库存与 95% 边界（是源仓声明，本卡未运行）。C588 无注册平台枚举、无架构文档，不得映射为 c550 或 c600u。
- id: sku-target-defaults
  kind: code
  section: target、默认值与注释差异
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - src-sku-kernelbuild
  - src-sku-kernelbuild-export
  - src-sku-kernelbuild-test
  - src-sku-devq
  locator: metax_atomic_skills/skills/sglang-kernel-build-verify/scripts/kernel_build.py#L503-L503
  note: sglang-kernel-build-verify 的 CLI 默认 `--cucc-targets xcore1000,xcore1500`，self_test 断言导出命令含 `CUCC_TARGETS=xcore1000,xcore1500`；这是该脚本同时编两个设备镜像的默认值，不是按 SKU 的官方映射，不能据此推断 C550 专属 target 或 C600-U 目标。cudaDeviceQuery.h:78-83 在 _METAX 分支把 CoreFrequency 硬编码为 1125 MHz，注释称 mx-smi --show-dpm all 最大值行典型 C500=1125、C550=1500 MHz；这是频率注释与硬编码（关于 C550 只出现 1500 注释，且未在任何 C550 主机验证），不是 offload target/__MACA_ARCH__ 证据。源仓没有 `--offload-arch` 清单、`__MACA_ARCH__` 分支表或 C600/C600-U target 结论；相关冲突与既有映射见 compiler-targets 与 metax-hardware-model-lookup。
- id: sku-migration-gap
  kind: doc
  section: 源仓未建立的关系与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - src-sku-maca-arch
  - src-sku-mxvs-specs
  - src-sku-xcore-specs
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/maca-c500-architecture.md#L111-L141
  note: 源仓没有 C500→C550 迁移教程或跨代对照：vllm 副本 maca-c500-architecture.md 只含 C500 架构（含对照平台 7 GPC→108 SM 推导、C500 8 DPC 最多 13-14 AP、4 PEU/AP、4×13×8=416 PEU(104 AP)、术语映射 DPC/AP/PEU/Wave(64)/mtreg/sreg），不是 C550 资料；C550 在源仓仅出现于 gpu_specs 阈值、MCCL 归一化与 cudaDeviceQuery.h 的 1500MHz 注释。跨代迁移与验证边界只在既有 [c500-to-c550](../../../kernel/shared/interoperability/c500-to-c550.md) 卡按旧 Wiki/产品来源记录，本卡不新增源仓无依据的迁移结论。
- id: sku-threshold-table
  kind: config
  section: 阈值配置差异（按 SKU）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - src-sku-mxvs-specs
  - src-sku-xcore-specs
  - src-sku-mccl-contract
  - src-sku-mccl-eval
  locator: metax_atomic_skills/skills/mxvs-ops-pcie-check/references/gpu_specs.yaml#L1-L35
  note: 源仓阈值配置按 SKU 差异：MXC500 ops(int8/bf16/fp16/fp32_vector/fp32_matrix/tf32)=480/240/240/15/30/120，MXC550=584/292/292/18.3/36.5/146；两者 p2p 均 raw_bw_unidirection=62、raw_bw=122；xcore 配置 MXC500 power max_power=350/gap_stress=20、MXC550=450/gap_stress=30，全局 hotspot max=83；MCCL 非四卡阈值 C500=310 GB/s、C550=65 GB/s，四卡统一 180 GB/s。gpu_specs 未给 ops 字段单位；所有数值是验收/压测配置门限，不是实测峰值、也不是产品标称；MXC550 阈值高于 MXC500 仅说明配置档位不同，不能直接换算架构差异或性能比例。完整门限与判定规则见 metax-hardware-acceptance-thresholds。
- id: sku-mccl-thresholds
  kind: config
  section: MCCL 判定阈值与版本差异
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - src-sku-mccl-contract
  - src-sku-mccl-skill-1
  - src-sku-mccl-skill-2
  - src-sku-mccl-eval
  - src-sku-mccl-eval-pass
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/references/execution-contract.md#L13-L16
  note: 'MCCL 单节点性能门限：最终执行 card_count==4 时阈值 180 GB/s；其他 card_count 用非四卡阈值（C500 310、C550 65；C588 330 且为已批准修复，旧摘要 65 不得再用）。通过条件固定 actual >= threshold*0.95，精确等于下限时 PASS；解析优先 `Avg bus bandwidth : <number>`，兼容 `busbw=`/`busbw_gbps=`；工具缺失或 exit 0 但 busbw 无法解析返回 WARN_EXECUTION_GAP；库存/卡数/型号无法解析返回 WARN_NO_THRESHOLD，且不得回退 lspci 或默认 8 卡；基准命令明确非零且无有效 busbw 时 PERF-11-01 FAIL。evaluate_mccl_performance.py:11 的 NON_FOUR_THRESHOLDS 与契约一致；SKILL 的验证状态声明（fixture 覆盖四卡/非四卡、C550、C588 双 die、16 卡上限、库存缺失与 95% 精确边界）是源仓文档声明，本卡未运行其测试。'
- id: sku-boundaries
  kind: doc
  section: 源仓未建立的关系与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - src-sku-kernelbuild
  - src-sku-kernelbuild-test
  - src-sku-mxvs-specs
  - src-sku-xcore-specs
  - src-sku-mccl-contract
  - src-sku-devq
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/references/execution-contract.md#L1-L24
  note: 反例与边界：把 kernel_build 的 CUCC_TARGETS 默认 xcore1000,xcore1500 当成 C550 或 C600 支持证明；把 cudaDeviceQuery.h 注释里的 C550 1500MHz 当成实测频率或 target 字符串；把配置门限（480/584/...、62/122、310/65）当成实测吞吐或产品标称；把 C588 330 GB/s 或双 die 规则套给 C550；把 C588 映射为注册平台；假定源仓有 C550 架构/迁移教程或 C600-U target；忽略 gpu_specs 未标单位。源仓无 C550 host 记录、无 C600/C600-U target/架构。
---
# MetaX SKU、target 线索与阈值差异（源仓可证范围，区分配置/注释/实测）

本卡只使用本地只读工作区 `metax_agent4kernel_all-master` 的实际文件，回答“源仓里 C500/C550/C588 到底有哪些 SKU/target/阈值差异，哪些不能推”。本卡不展开源仓没有的跨代迁移教程，也不重复 [metax-hardware-model-lookup](metax-hardware-model-lookup.md)、[compiler-targets](compiler-targets.md) 的旧 Wiki target 映射；两者关系是：旧卡记录既有 target/设备字符串与 C600-U 冲突，本卡记录源仓新增的 SKU 归一化、阈值配置、构建脚本默认值与注释。**直接结论**：源仓只证明配置键、阈值门限、构建脚本默认 targets 与注释级差异，不能证明 C550 专属 target、C600/C600-U 结论或跨代迁移。来源哈希/行数见 `sources/evidence/agent4kernel-hw/manifest.tsv`，未造 commit。

## SKU 名称归一化与平台枚举边界

- **MCCL 契约的归一化**（`execution-contract.md:5-8`）：库存固定用一次成功的 `/usr/bin/mx-smi -L`（或等价绝对路径）；物理卡数按原始输出 `^GPU#` 行数计，字段保留来源拼写 `phisical_card_count`；型号归一化 `MXC500 -> C500`、`MXC550 -> C550`、`MXC588 -> C588`；混合或其他型号为 `OTHER`。
- **阈值 YAML 的键**（`mxvs-ops-pcie-check/references/gpu_specs.yaml:1-35`、`gpu-xcore-stress-check/references/gpu_specs.yaml:1-18`）：顶层键为 `MXC500`、`MXC550`、`MXC588`；这只是配置键，不是型号发现方法或硬件能力证明。
- **MXC588 特例**（契约 `:8,13-15`、SKILL `:29-35,45-54`、evaluate 脚本 `:11`）：C588 视为**双 die**，执行 `card_count = 2 * phisical_card_count`，命令卡数最大 16；非四卡阈值 **330 GB/s**，并注明 330 是针对来源摘要冲突的已批准修复、不得沿用旧摘要 65 GB/s；配置另给 MXC588 ops 1200/600/600/37.5/79/300、p2p 62/122、power 850±30。
- **平台枚举边界**：本仓 `governance/registries/values.yaml` 的平台只有 `c500`/`c550`/`c600u`；C588 **不是注册平台**，源仓也没有 C588 架构文档。不要把它伪造成 c550 或 c600u，也不要把 `OTHER` 默认成某个 SKU。
- **来源声明 vs 实测**：SKILL 写“受控 fixture 已覆盖四卡/非四卡、C550、C588 双 die、16 卡上限、库存缺失和 95% 精确边界”，这是源仓文档/测试声明，本卡没有运行这些测试，也没有任何设备测量。

## target、默认值与注释差异

| 线索 | 源仓位置 | 事实 | 不能推出 |
|---|---|---|---|
| 构建脚本默认 targets | `sglang-kernel-build-verify/scripts/kernel_build.py:503`；self_test `:545-557` | CLI 默认 `--cucc-targets xcore1000,xcore1500`，导出 `CUCC_TARGETS=...`；self_test 断言该默认串 | 不是按 SKU 的官方映射；不能证明 C550 有独立 target，也不能证明 C600-U 使用哪一个 target |
| 频率注释/硬编码 | `microbenchmark/common/include/cudaDeviceQuery.h:78-83` | `_METAX` 下 `CoreFrequency=1125` 硬编码；注释称来自 `mx-smi --show-dpm all` 的 xcore 最大值行，并称典型 C500=1125 MHz、C550=1500 MHz；另一目标分支才读 `deviceProp.clockRate` | 注释不是实测，硬编码不是设备属性；C550 只出现 1500 注释，不是 C550 主机记录或 target 串 |
| 源仓无 C550 target/架构 | `vllm_opt_skill/.../maca-c500-architecture.md:111-141` | 该副本只是 C500 架构（对照平台 7 GPC→108 SM 推导、C500 8 DPC 最多 13-14 AP、4 PEU/AP、4×13×8=416 PEU(104 AP)、术语映射） | 源仓没有 C550 架构页、C550 专属 `--offload-arch`/`__MACA_ARCH__`，也没有 C500→C550 迁移教程 |
| C600/C600-U | 源仓未出现 | 源仓文件不含 C600/C600-U 的 target 或架构结论 | 不得由源仓补造 `__MACA_ARCH__` 或 xcore1500/1600 选边；既有冲突见 [compiler-targets](compiler-targets.md) 与 [c600u-software-evidence](c600u-software-evidence.md) |

## 阈值配置差异（按 SKU）

| 配置项 | MXC500 | MXC550 | MXC588（非注册平台） |
|---|---:|---:|---:|
| mxvs OPS：int8 / bf16 / fp16 | 480 / 240 / 240 | 584 / 292 / 292 | 1200 / 600 / 600 |
| mxvs OPS：fp32_vector / fp32_matrix / tf32 | 15 / 30 / 120 | 18.3 / 36.5 / 146 | 37.5 / 79 / 300 |
| PCIe raw_bw_unidirection / raw_bw | 62 / 122 | 62 / 122 | 62 / 122 |
| xcore max_power / gap_stress | 350 / 20 | 450 / 30 | 850 / 30 |
| MCCL 四卡阈值 | 180 GB/s | 180 GB/s | 180 GB/s |
| MCCL 非四卡阈值 | 310 GB/s | 65 GB/s | 330 GB/s（已批准修复，旧 65 不用） |
| 全局 hotspot 上限 | 83°C | 83°C | 83°C |

- **单位缺省**：`gpu_specs.yaml` 的 OPS 与 power 字段未写单位（power 从上下文与压测契约看是 W；OPS 不能擅自补成实测 TFLOPS）；YAML 没有版本字段。
- **配置 ≠ 标称 ≠ 实测**：这些数是验收/压测门限，不是设备实测峰值，也不是产品标称（产品标称见 [c550](c550.md) 与 [c500](c500.md) 的既有卡；不要拿门限与标称直接比大小）。MXC550 的 OPS 阈值与 max_power 高于 MXC500 只说明门限配置不同。
- **C550 非四卡 65 GB/s 的特殊性**：与 C500 310、C588 330 相差很大，源仓契约/脚本没有解释原因，也没有对应主机实测；只能作为配置事实记录（不是“C550 性能更差”的证据）。

## MCCL 判定阈值与版本差异

- **阈值与通过条件**（`execution-contract.md:13-17`）：`card_count == 4` → 180 GB/s；其他卡数用非四卡值（C500 310、C550 65；C588 330）；通过条件 `actual >= threshold * 0.95`，**精确等于下限时 PASS**；阈值由归一化后的型号与卡数选出。
- **解析与异常**（`:19-24`）：优先解析 `Avg bus bandwidth : <number>`，兼容 `busbw=<number>` 与 `busbw_gbps=<number>`；基准工具缺失或 exit 0 但 busbw 无法解析 → `WARN_EXECUTION_GAP`；基准明确非零失败且无有效 busbw → `PERF-11-01` FAIL；库存/卡数/型号无法解析 → `WARN_NO_THRESHOLD`，保留基准证据但**不得回退 lspci、不得默认 8 卡**；`PERF-11-02` 保存型号、卡数、阈值及 95% 判定结论。
- **实现一致性**：`evaluate_mccl_performance.py:11` 的 `NON_FOUR_THRESHOLDS = {"C500": 310.0, "C550": 65.0, "C588": 330.0}` 与契约一致（脚本 L132-144 的 `minimum_pass = threshold * 0.95` 与 `busbw >= minimum_pass` 判定亦在源文件中）；SKILL `:45-54` 记录 C588 330 的修复理由与 fixture 验证声明。本卡未执行脚本或测试。

## 源仓未建立的关系与反例

- **没有 C550 专属 target**：源仓只出现 `xcore1000,xcore1500` 的构建脚本默认串与 C550 1500MHz 注释；`__MACA_ARCH__`、`--offload-arch` 的 C550 映射不在源仓证据中。C550 一律按 [c550](c550.md) 的 family-inherited 边界与 [c500-to-c550](../../../kernel/shared/interoperability/c500-to-c550.md) 的验证边界处理。
- **没有 C600/C600-U 结论**：不要把 `kernel_build.py` 默认的 `xcore1500` 解释为 C600 或 C600-U 支持；C600-U 在源仓无架构/target 证据，既有消费者证据在 `mcoplib` 快照卡 [c600u-software-evidence](c600u-software-evidence.md) 中，且 xcore1500/xcore1600 冲突未消解。
- **没有跨代迁移教程**：`vllm_opt_skill/.../maca-c500-architecture.md` 是 C500 架构文档的副本（还带对照平台推导），不能当 C500→C550 迁移材料；仓库没有 C550 实测/迁移经验文件。
- **不要把配置当测量/支持**：`gpu_specs` 阈值、MCCL 门限、fixture 声明、`cudaDeviceQuery` 注释与 kernel_build 默认值都不构成“已实测/已支持”的结论；来源登记见 `sources/registry/agent4kernel-all.yaml`，未造 commit。

## 相关卡与参考

- [metax-hardware-overview-and-support-matrix](metax-hardware-overview-and-support-matrix.md) · [metax-hardware-acceptance-thresholds](metax-hardware-acceptance-thresholds.md) · [hardware-conflict-register-and-verification-plan](hardware-conflict-register-and-verification-plan.md)
- [hw-c500](c500.md) · [c550](c550.md) · [metax-hardware-model-lookup](metax-hardware-model-lookup.md) · [compiler-targets](compiler-targets.md) · [c600u-software-evidence](c600u-software-evidence.md)
- [c500-to-c550](../../../kernel/shared/interoperability/c500-to-c550.md) · [maca-execution-model](maca-execution-model.md) · [memory-hierarchy](memory-hierarchy.md)
- 来源定位：`metax_atomic_skills/skills/mxvs-ops-pcie-check/references/gpu_specs.yaml`，`metax_atomic_skills/skills/gpu-xcore-stress-check/references/gpu_specs.yaml`，`metax_atomic_skills/skills/mccl-single-node-performance-check/{references/execution-contract.md,SKILL.md,scripts/evaluate_mccl_performance.py}`，`metax_atomic_skills/skills/sglang-kernel-build-verify/scripts/kernel_build.py:503,545-557`，`metax_kernelopt_wiki/wiki/code/microbenchmark/common/include/cudaDeviceQuery.h:78-83`，`vllm_opt_skill/skills/vllm-custom-op-integration/references/maca-c500-architecture.md:111-141`（本地清单 `sources/evidence/agent4kernel-hw/manifest.tsv`）。
