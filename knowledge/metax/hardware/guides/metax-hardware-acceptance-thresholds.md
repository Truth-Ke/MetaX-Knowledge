---
type: Guide
title: MetaX 硬件验收阈值：OPS/PCIe、XCORE 压测功耗与热点、MCCL 的配置门限与判定规则
description: 仅基于 metax_agent4kernel_all-master 的 mxvs-ops-pcie-check、gpu-xcore-stress-check、mccl-single-node-performance-check 配置与契约，逐项登记 MXC500/MXC550（及非注册平台 MXC588）的 OPS/PCIe 阈值、压测 max_power±gap_stress 与 hotspot 83°C、MCCL 四卡 180 GB/s 与非四卡 310/65/330 GB/s、95%/99% 判定边界、解析与 WARN/FAIL 规则、C588 双 die 与已批准 330 修复；强调这些是配置门限而非实测峰值或产品标称，并标注单位缺省与未运行边界。
tags:
- task.lookup
- task.validation
- topic.hardware
- topic.tooling
- topic.performance
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: src-acc-mxvs-specs
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs-ops-pcie-check/references/gpu_specs.yaml#L1-L35
  role: constraint
- key: src-acc-xcore-specs
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/gpu-xcore-stress-check/references/gpu_specs.yaml#L1-L18
  role: constraint
- key: src-acc-mccl-contract
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/references/execution-contract.md#L1-L24
  role: constraint
- key: src-acc-mccl-skill-1
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/SKILL.md#L29-L35
  role: constraint
- key: src-acc-mccl-skill-2
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/SKILL.md#L52-L54
  role: constraint
- key: src-acc-mccl-eval
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/scripts/evaluate_mccl_performance.py#L7-L41
  role: implementation
- key: src-acc-mccl-eval-pass
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/scripts/evaluate_mccl_performance.py#L132-L144
  role: implementation
- key: src-acc-mxvs-contract
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs-ops-pcie-check/references/execution-contract.md#L1-L27
  role: constraint
- key: src-acc-mxvs-skill-1
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs-ops-pcie-check/SKILL.md#L29-L35
  role: constraint
- key: src-acc-mxvs-skill-2
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs-ops-pcie-check/SKILL.md#L52-L54
  role: constraint
- key: src-acc-xcore-contract
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/gpu-xcore-stress-check/references/execution-contract.md#L16-L23
  role: constraint
aliases:
- MetaX acceptance thresholds
- MetaX 硬件验收阈值
- OPS PCIe threshold
- XCORE power hotspot threshold
- MCCL busbw threshold
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: acc-ops-pcie
  kind: config
  section: 阈值总表（配置值，非实测）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - src-acc-mxvs-specs
  - src-acc-mxvs-contract
  - src-acc-mxvs-skill-1
  - src-acc-mxvs-skill-2
  locator: metax_atomic_skills/skills/mxvs-ops-pcie-check/references/gpu_specs.yaml#L1-L35
  note: mxvs gpu_specs 给 MXC500 OPS int8/bf16/fp16/fp32_vector/fp32_matrix/tf32=480/240/240/15/30/120、MXC550=584/292/292/18.3/36.5/146；两者 PCIe raw_bw_unidirection=62、raw_bw=122（MXC588 另见独立 claim）；文件未写 OPS/power 单位。mxvs 契约规定 OPS 每项通过条件 actual >= threshold*0.99；PCIe 单向用 raw_bw_unidirection、双向用 raw_bw，按实际值不低于阈值判定；解析固定先 JSON 后 stdout 回退，PCIe stdout 回退只看 RAW BANDWIDTH 列并取最小值；PCIe exit_code=124 返回 WARN_TIMEOUT，工具缺失 WARN_EXECUTION_GAP，mxvs 可执行但普通非零 FAIL；未识别型号/字段缺失保留证据并返回 WARN_NO_THRESHOLD；命令顺序与目录约束见契约 L3-L11（本卡只登记阈值/裁决语义，mxvs 命令与运维操作由工具卡负责）。SKILL:54 声称 fixture 覆盖 OPS 99% 下限、PCIe 超时、JSON→stdout 回退与目录失败，属于源仓声明，本卡未运行。
- id: acc-power-hotspot
  kind: config
  section: 阈值总表（配置值，非实测）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - src-acc-xcore-specs
  - src-acc-xcore-contract
  locator: metax_atomic_skills/skills/gpu-xcore-stress-check/references/gpu_specs.yaml#L1-L18
  note: xcore gpu_specs 给全局 temperature.hotspot.max=83（°C）、MXC500 power max_power=350/gap_stress=20、MXC550=450/gap_stress=30（MXC588 见独立 claim）；压测契约规则：按请求设备过滤 CSV，请求设备不存在则 FAIL；从第一条 GPU 利用率达到 99% 的样本开始算尾段，要求 tail_ratio>=0.90；尾段热点温度平均使用全局 83°C 上限；已知型号尾段平均功耗必须落在 max_power±gap_stress；缺关键列/数据返回 WARN_EXECUTION_GAP，未知型号功耗阈值返回 WARN_NO_THRESHOLD，不得伪造 PASS；cleanup 失败不覆盖业务裁决但原 PASS/WARN 至少提升为 WARN 并返回 CLEANUP_FAILED。均为配置/契约阈值与裁决规则，不是实测功耗/温度。
- id: acc-mccl-thresholds
  kind: config
  section: 阈值总表（配置值，非实测）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - src-acc-mccl-contract
  - src-acc-mccl-skill-1
  - src-acc-mccl-skill-2
  - src-acc-mccl-eval
  - src-acc-mccl-eval-pass
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/references/execution-contract.md#L13-L16
  note: 'MCCL 契约：最终执行 card_count==4 时阈值 180 GB/s；其他 card_count 采用非四卡阈值 C500=310 GB/s、C550=65 GB/s（C588=330 另述）；通过条件固定 actual >= threshold*0.95，精确等于下限时 PASS；优先解析 `Avg bus bandwidth : <number>`，兼容 `busbw=`/`busbw_gbps=`；基准工具缺失或 exit 0 但 busbw 无法解析返回 WARN_EXECUTION_GAP；基准命令明确非零且无有效 busbw 时 PERF-11-01 FAIL；库存/卡数/型号无法解析返回 WARN_NO_THRESHOLD，保留证据但不得回退 lspci、不得默认 8 卡；PERF-11-02 保存型号/卡数/阈值/95% 判定。evaluate_mccl_performance.py:11 的 NON_FOUR_THRESHOLDS 与契约一致，L132-L144 实现 minimum_pass=threshold*0.95 与 busbw>=minimum_pass 判定；SKILL:35 重述阈值，SKILL:54 声明 fixture 覆盖 C500 四卡/非四卡、C550、C588 双 die、16 卡上限、缺库存与 95% 精确边界（源仓声明，本卡未运行）。'
- id: acc-c588-config
  kind: config
  section: 阈值总表（配置值，非实测）
  scope:
    platforms:
    - unknown
  evidence:
  - src-acc-mxvs-specs
  - src-acc-xcore-specs
  - src-acc-mccl-contract
  - src-acc-mccl-skill-2
  locator: metax_atomic_skills/skills/mxvs-ops-pcie-check/references/gpu_specs.yaml#L25-L35
  note: MXC588 配置值：mxvs OPS int8/bf16/fp16/fp32_vector/fp32_matrix/tf32=1200/600/600/37.5/79/300、p2p raw_bw_unidirection=62/raw_bw=122；xcore max_power=850/gap_stress=30；MCCL 契约把 MXC588→C588 且为双 die（card_count=2*phisical_card_count，最大 16），非四卡阈值 330 GB/s，并注明这是针对来源摘要冲突的已批准修复、不得沿用旧摘要 65 GB/s（SKILL:48 同述）。C588 不是本仓注册平台（仅 c500/c550/c600u），源仓无 C588 架构文档；不得把 C588 的 330 GB/s 或双 die 规则套给 C550/C600-U。
- id: acc-threshold-semantics
  kind: doc
  section: 阈值 ≠ 标称 ≠ 实测
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - src-acc-mxvs-specs
  - src-acc-xcore-specs
  - src-acc-mccl-contract
  - src-acc-mxvs-contract
  - src-acc-xcore-contract
  locator: metax_atomic_skills/skills/mxvs-ops-pcie-check/references/execution-contract.md#L21-L27
  note: 这些数值只存在于验收 Skill 的 gpu_specs.yaml 与 execution-contract/SKILL/脚本中：gpu_specs 未写 OPS 与 power 的单位（power 上下文为 W，OPS 不能擅自标为 TFLOPS），也没有版本字段；它们是门限配置，不是设备实测峰值，也不是产品标称（产品标称见 c550/c500 既有卡）。SKILL 中的 fixture 验证状态与契约中的裁决逻辑只是源仓文档/实现声明；本卡未运行 mxvs/xcore/mccl 脚本、未连接设备、未产生任何压力测试或 benchmark 结果。95%/99% 边界是判定规则（MCCL 明确等号 PASS；mxvs OPS 为 actual>=threshold*0.99），不是测量误差。
- id: acc-boundaries
  kind: doc
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - src-acc-mxvs-specs
  - src-acc-mccl-contract
  - src-acc-mxvs-contract
  - src-acc-xcore-contract
  - src-acc-xcore-specs
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/references/execution-contract.md#L11-L24
  note: 反例：把这些门限当实测峰值或产品标称；给 OPS/power 字段擅自补单位；把 C588 的 330 GB/s/850W/双 die 规则套给 C550；把 C550 非四卡 65 GB/s 当成性能结论（源仓未解释，仅配置）；用四卡 180 阈值替代非四卡判定；在型号/卡数无法解析时默认 8 卡或回退 lspci；把 WARN_NO_THRESHOLD/WARN_EXECUTION_GAP 当 PASS；混淆 95%（MCCL）与 99%（mxvs OPS）或把等号边界当异常；把 fixture 声明当真实执行。所有阈值仅在对应 Skill 的验收上下文中适用。
---
# MetaX 硬件验收阈值：OPS/PCIe、XCORE 压测功耗与热点、MCCL 的配置门限与判定规则

本卡只登记本地只读工作区 `metax_agent4kernel_all-master` 中三个验收 Skill 的**阈值配置与判定语义**；`mxvs`/`mx-diagease`/`mx-report` 等工具命令与运维操作由对应工具卡处理，本卡不展开。来源文件哈希/行数见 `sources/evidence/agent4kernel-hw/manifest.tsv`，未造 commit。**所有数值是配置门限，不是实测结果或产品标称。**

**直接结论**：这些数值只用于对应验收/压测 Skill 的判定；需要跨 SKU/型号阈值与 target 差异见 [metax-sku-target-and-threshold-differences](metax-sku-target-and-threshold-differences.md)，需要核对硬件标称/实测与冲突口径见 [c500](c500.md)、[c550](c550.md) 与 [hardware-conflict-register-and-verification-plan](hardware-conflict-register-and-verification-plan.md)。

## 阈值总表（配置值，非实测）

### MXVS OPS 与 PCIe 阈值（`mxvs-ops-pcie-check/references/gpu_specs.yaml`）

| SKU | int8 | bf16 | fp16 | fp32_vector | fp32_matrix | tf32 | raw_bw_unidirection | raw_bw |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| MXC500 | 480 | 240 | 240 | 15 | 30 | 120 | 62 | 122 |
| MXC550 | 584 | 292 | 292 | 18.3 | 36.5 | 146 | 62 | 122 |
| MXC588 | 1200 | 600 | 600 | 37.5 | 79 | 300 | 62 | 122 |

- **判定规则**（`mxvs-ops-pcie-check/references/execution-contract.md:21-27` 与 `SKILL.md:29-35`）：OPS 每个字段通过条件 `actual >= threshold * 0.99`；PCIe 单向使用 `raw_bw_unidirection`、双向使用 `raw_bw`，按实际值不低于阈值判定；解析固定先 JSON 后 stdout 回退，PCIe stdout 回退只定位 `RAW BANDWIDTH` 列并取该列最小值（不得读其他数字列）；PCIe `exit_code=124` 返回 `WARN_TIMEOUT`，工具缺失或 JSON/stdout 均无法取值返回 `WARN_EXECUTION_GAP`，mxvs 可执行但普通非零返回 FAIL；未识别型号/字段缺失返回 `WARN_NO_THRESHOLD`；三项基准超时 600s、固定 `sudo -n`（不先非 sudo 再重试；这是契约行为，属特权执行，本卡仅记录判定语义，不提供执行建议）。SKILL:54 声明 fixture 覆盖全量通过、OPS 99% 下限、PCIe 超时、JSON→stdout 回退与目录创建失败（源仓声明，本卡未运行）。
- **单位缺省**：YAML 给的是裸数字，没有写 OPS 字段的单位（不能擅自当 TFLOPS）或 `raw_bw` 单位（契约/SKILL 上下文以 GB/s 论 PCIe，但 YAML 本身未标）；引用时必须注明“配置值，单位以契约/Skill 上下文为准”。

### XCORE 压测功耗与热点（`gpu-xcore-stress-check/references/gpu_specs.yaml` 与 `execution-contract.md:16-23`）

| 项 | 值 | 说明 |
|---|---|---|
| `temperature.hotspot.max` | 83 | 全局热点温度上限（契约说“当前为 83°C”） |
| MXC500 `power.max_power` / `gap_stress` | 350 / 20 | 尾段平均功耗须落在 `max_power ± gap_stress` |
| MXC550 `power.max_power` / `gap_stress` | 450 / 30 | 同上 |
| MXC588 `power.max_power` / `gap_stress` | 850 / 30 | 同上（C588 非注册平台） |

- **裁决规则**（`execution-contract.md:18-23`）：先按请求设备过滤 CSV，请求设备不存在则该设备 FAIL；从第一条 GPU 利用率达到 99% 的样本开始计算尾段，要求 `tail_ratio >= 0.90`；尾段热点温度平均值使用全局 83°C；已知型号尾段平均功耗必须落在 `max_power ± gap_stress`；缺关键列或数据返回 `WARN_EXECUTION_GAP`，未知型号功耗阈值返回 `WARN_NO_THRESHOLD`，不得伪造 PASS；cleanup 失败不覆盖业务裁决，但原 PASS/WARN 至少提升为 WARN 并返回 `CLEANUP_FAILED`。

### MCCL 单节点性能阈值（`mccl-single-node-performance-check/`）

| 条件 | 阈值 | 说明 |
|---|---:|---|
| `card_count == 4`（任意 SKU） | 180 GB/s | 四卡统一阈值 |
| 非四卡：C500 | 310 GB/s | 归一化 MXC500→C500 |
| 非四卡：C550 | 65 GB/s | 归一化 MXC550→C550；配置值，无解释/无实测 |
| 非四卡：C588 | 330 GB/s | 已批准修复，**不得再用旧摘要 65 GB/s**；双 die：`card_count = 2 * phisical_card_count`（最大 16） |

- **判定与解析**（`execution-contract.md:13-24`；`SKILL.md:29-35,45-54`；`evaluate_mccl_performance.py:7-41,132-144`）：
  - 通过条件 `actual >= threshold * 0.95`；**精确等于下限时 PASS**；`PERF-11-01` 保存基准执行结论，`PERF-11-02` 保存型号、卡数、阈值与 95% 判定。
  - 库存固定用一次成功的 `/usr/bin/mx-smi -L`（或等价绝对路径）；物理卡数按 `^GPU#` 行数计（字段拼写 `phisical_card_count`）；型号归一化 `MXC500 -> C500`、`MXC550 -> C550`、`MXC588 -> C588`；混合或其他为 `OTHER`。
  - 解析优先 `Avg bus bandwidth : <number>`，兼容 `busbw=<number>`、`busbw_gbps=<number>`；基准工具缺失或 exit 0 但 busbw 无法解析 → `WARN_EXECUTION_GAP`；基准明确非零且无有效 busbw → `PERF-11-01` FAIL；库存/卡数/型号无法解析 → `WARN_NO_THRESHOLD`，保留证据但不得回退 lspci、不得默认 8 卡。
  - 实现一致性：`evaluate_mccl_performance.py:11` 的 `NON_FOUR_THRESHOLDS` 为 `{"C500": 310.0, "C550": 65.0, "C588": 330.0}`，与契约一致；L132-L144 的 `minimum_pass = threshold * 0.95` 与 `busbw >= minimum_pass` 与契约一致。SKILL:54 声明 fixture 已覆盖 C500 四卡/非四卡、C550、C588 双 die、16 卡上限、缺库存与 95% 精确边界（源仓声明，本卡未运行）。

## 阈值 ≠ 标称 ≠ 实测

- **三层分开**：
  1. **配置门限**：本卡所列 `gpu_specs.yaml`、MCCL 契约/脚本数字——用于自动验收 PASS/WARN/FAIL 的阈值。YAML 没有单位列与版本字段。
  2. **产品标称**：厂商/产品资料给出的峰值、功耗、带宽档位（见 [c500](c500.md)、[c550](c550.md) 的既有口径；这些也不是本仓实测）。
  3. **实测结果**：带设备/环境/协议/原始输出的测量；源仓当前没有这些验收的真实运行产物被本卡引用，本卡也未运行任何验收脚本或压测。
- **不能用阈值做性能比较**：MXC550 的 OPS 阈值比 MXC500 高、`max_power` 450 vs 350，只能说明验收档位不同；不能推出微架构比例、实测吞吐或能效结论。C550 非四卡 MCCL 阈值 65 GB/s 远低于 C500 310，同样只是配置值，源仓未给依据。
- **边界语义是规则不是误差**：MCCL 95% 与 mxvs OPS 99% 都是显式判定因子（MCCL 等号 PASS），不是测量不确定度；WARN/FAIL 的分流（缺证据 vs 明确失败）是契约定义的流程状态，不能把 WARN 当 PASS。
- **fixture 声明**：SKILL 中“受控 fixture 已覆盖……”属于源仓实现文档声明，不能当作目标机真实运行或硬件支持证明；真实 MXVS/MCCL/压测需按各 Skill 的授权流程单独放行。

## 适用条件与反例

- **只适用于对应 Skill 上下文**：mxvs OPS/PCIe 阈值只用于该 Skill 的 Step12 式验收；xcore 功耗/热点阈值只用于该压测契约；MCCL 阈值只用于单节点 MCCL `busbw` 验收。不要跨工具或跨 SKU 套用。
- **C588 不得借给 C550/C600-U**：C588 的 1200/600/600/37.5/79/300、850±30、双 die、330 GB/s 只属于 `MXC588` 配置；C588 不在本仓平台枚举中，也没有架构文档。C550 保持 65 GB/s（非四卡）与 450±30 W 配置。
- **单位缺省**：YAML 没有写 OPS/power/raw_bw 的单位；引用时写“配置值”并在必要处说明上下文单位来源，不能把裸数字写成实测 TFLOPS/GB/s。
- **解析与告警**：JSON 缺失才回退 stdout；stdout 回退只读指定列/取最小值；未知型号/卡数/字段或工具缺失返回 WARN 类状态而非默认猜测；“不得回退 lspci、不得默认 8 卡”是契约硬规则。
- **来源边界**：来源登记见 `sources/registry/agent4kernel-all.yaml`；未造 commit、未运行测试/压测、未声明任何设备支持。

## 相关卡与参考

- [metax-hardware-overview-and-support-matrix](metax-hardware-overview-and-support-matrix.md) · [metax-sku-target-and-threshold-differences](metax-sku-target-and-threshold-differences.md) · [hardware-conflict-register-and-verification-plan](hardware-conflict-register-and-verification-plan.md)
- [hw-c500](c500.md) · [c550](c550.md) · [c500-constraints-cheatsheet](c500-constraints-cheatsheet.md) · [c500-measured-observations-and-methodology](c500-measured-observations-and-methodology.md)
- 来源定位：`metax_atomic_skills/skills/mxvs-ops-pcie-check/{references/gpu_specs.yaml,references/execution-contract.md,SKILL.md}`，`metax_atomic_skills/skills/gpu-xcore-stress-check/{references/gpu_specs.yaml,references/execution-contract.md}`，`metax_atomic_skills/skills/mccl-single-node-performance-check/{references/execution-contract.md,SKILL.md,scripts/evaluate_mccl_performance.py}`（本地清单 `sources/evidence/agent4kernel-hw/manifest.tsv`）。
