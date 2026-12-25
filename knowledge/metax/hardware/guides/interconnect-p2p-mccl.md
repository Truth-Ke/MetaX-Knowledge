---
type: Guide
title: 多卡互联与验收阈值：MetaXLink 拓扑、PCIe/P2P 基准与 MCCL busbw
description: 汇总 MetaX 多卡互联的工具面与验收判据：mx-smi topo/mxlk 观测、mxvs 的 pcie/p2p/metaxlink 测试命令与 ops/pcie 阈值表、mccl_tests 的 p2p.sh 与 mccl.sh 固定命令及 P/M、busbw 阈值（含 C588 双 die 与 4 卡 180 GB/s 规则），并明确验收阈值不是实测峰值。
tags:
- task.validation
- task.lookup
- topic.hardware
- topic.parallelism
- topic.performance
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: p2p-contract
  role: constraint
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/gpu-p2p-performance-check/references/execution-contract.md#L1-L24
- key: p2p-eval
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/gpu-p2p-performance-check/scripts/evaluate_p2p.py#L1-L158
- key: mccl-contract
  role: constraint
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/references/execution-contract.md#L1-L24
- key: mccl-eval
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/scripts/evaluate_mccl_performance.py#L1-L161
- key: ops-specs
  role: constraint
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs-ops-pcie-check/references/gpu_specs.yaml#L1-L35
- key: ops-eval
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs-ops-pcie-check/scripts/evaluate_mxvs_ops_pcie.py#L1-L312
- key: mxvs-pcie
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L182-L372
- key: mxvs-mxlk
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L460-L586
- key: mxvs-p2p
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L598-L672
- key: mxvs-ops
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L684-L766
- key: smi-topo
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/mx-smi-commands.md#L54-L61
- key: smi-mxlk
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/mx-smi-commands.md#L90-L97
aliases:
- interconnect-p2p-mccl
- 多卡互联验收阈值
- MetaXLink 拓扑与 P2P 验收
- p2p.sh 阈值 P M
- mccl.sh busbw 180 GB/s
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: p2p-fixed-commands-parse
  kind: code
  section: P2P 脚本与固定区间（p2p.sh）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - p2p-contract
  - p2p-eval
  locator: metax_atomic_skills/skills/gpu-p2p-performance-check/references/execution-contract.md#L3-L24
  note: 固定命令仅两条：PERF-09-01 为 /usr/bin/mx-smi topo -m 或 mx-smi topo -m，PERF-09-02 为 /opt/maca/samples/mccl_tests/benchmark/p2p.sh；其余命令会触发 P2P_COMMAND_FORBIDDEN。解析先按表格竖线分单元格，再在单元格内收集带标签数值（33.84-P / 33.84 P / 33.84 - P 均归 P；48.70-M 等归 M；3.00-N 忽略），P 取最小值判 [45,55]、M 取最小值判 [25,35]，闭区间边界算 PASS。
- id: p2p-verdict-warn-gap
  kind: code
  section: P2P 脚本与固定区间（p2p.sh）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - p2p-contract
  - p2p-eval
  locator: metax_atomic_skills/skills/gpu-p2p-performance-check/scripts/evaluate_p2p.py#L109-L158
  note: 两命令 exit_code=127 返回 WARN + WARN_EXECUTION_GAP；topo 非 0 或输出为空 FAIL；p2p 非 0 或 exit 0 但只解析到 P 或只解析到 M 均返回 WARN + WARN_EXECUTION_GAP，不得误判 FAIL；两类均解析且任一最小值越界才 FAIL；verdict 按 FAIL > WARN > PASS 汇总。topology 关键字只从 mx-smi topo -m 的 stdout 中按 OAM/Balance/Common/Cascade 顺序做词边界匹配，源未解释关键字含义（待核实）。
- id: mccl-inventory-threshold
  kind: code
  section: MCCL 单节点 busbw 阈值（mccl.sh）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mccl-contract
  - mccl-eval
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/references/execution-contract.md#L3-L24
  note: 库存固定 /usr/bin/mx-smi -L（或等价路径），按 ^GPU# 行数计物理卡；型号归一化 MXC500->C500、MXC550->C550、MXC588->C588，混合或其他为 OTHER。C588 为双 die，card_count=2*physical 且上限 16；其他型号 card_count=physical。命令固定 PATH=/opt/maca/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin bash /opt/maca/samples/mccl_tests/perf/mccl.sh <card_count>（1..16）。card_count=4 统一阈值 180 GB/s；非 4 卡 C500 310、C550 65、C588 330 GB/s；通过条件 actual >= threshold*0.95。源契约声明 C588 330 GB/s 为冲突修复后的采用值，旧值 65 GB/s 不得再采用。
- id: mccl-parse-gap
  kind: code
  section: MCCL 单节点 busbw 阈值（mccl.sh）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mccl-contract
  - mccl-eval
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/scripts/evaluate_mccl_performance.py#L95-L161
  note: 'busbw 优先解析 Avg bus bandwidth : <n>，兼容 busbw=<n> 与 busbw_gbps=<n>，取最后一次匹配。card_count 与当前库存不一致会触发 MCCL_COMMAND_FORBIDDEN；库存/型号/卡数无法解析时阈值检查返回 WARN + WARN_NO_THRESHOLD，且不得回退 lspci 或默认 8 卡；benchmark 缺失返回 WARN + WARN_EXECUTION_GAP；非零失败且无有效 busbw 时 PERF-11-01 FAIL。契约字段拼写 phisical_card_count 与代码 physical_card_count 不一致（以代码为目标字段，待统一）。'
- id: mxvs-pcie-p2p-commands
  kind: doc
  section: mxvs 命令面与阈值表
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mxvs-pcie
  - mxvs-mxlk
  - mxvs-p2p
  - mxvs-ops
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L182-L240
  note: mxvs pcie bandwidth 支持 -d/--devices 与 -c/--continuous；unidirection 必填 --src-devices/--dst-devices（支持单个、多个或 all），--data-sizes 默认 7GB，支持 --pre-malloc、--iteration（默认 100）、--parallel（须配合 --pre-malloc）、--no-check（默认校验开启）与 --json；bidirection 用 -d/--devices 指定至少两个设备或 all。metaxlink benchmark --mode ingress|egress 默认 egress、--data-sizes 默认 7GB；p2p 必填源/目的设备，--filter-topo-type pcie|metaxlink|eth|all 默认 all，--sdma 指定 SDMA engine（默认 XCORE），默认遍历指定设备组合；ops -m 支持 int8/bf16/fp16_matrix/fp16_vector/fp32_matrix/fp32_vector/tf32，无后缀为 matrix，--mode 0 全 0 矩阵（默认）/1 随机 sin/cos/2 随机。
- id: mxvs-ops-thresholds
  kind: config
  section: mxvs 命令面与阈值表
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - ops-specs
  - ops-eval
  locator: metax_atomic_skills/skills/mxvs-ops-pcie-check/references/gpu_specs.yaml#L1-L35
  note: gpu_specs.yaml 的 ops 门限按 int8/bf16/fp16/fp32_vector/fp32_matrix/tf32：MXC500 480/240/240/15/30/120，MXC550 584/292/292/18.3/36.5/146，MXC588 1200/600/600/37.5/79/300；判定为逐项 actual >= threshold*0.99。pcie 的 raw_bw_unidirection=62.0、raw_bw=122.0 三型号相同；源 yaml 未标单位，评估脚本字段名为 pcie_unidirection_gbps/pcie_bidirection_gbps（按 GB/s 口径使用，待核实），判定为解析值最小值 actual >= threshold。
- id: mxvs-evaluator-contract
  kind: code
  section: 评估脚本的固定命令与缺口
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - ops-eval
  locator: metax_atomic_skills/skills/mxvs-ops-pcie-check/scripts/evaluate_mxvs_ops_pcie.py#L27-L71
  note: 评估脚本固定 5 条命令：inventory /usr/bin/mx-smi -L；PERF-12-04 mkdir -p <run_dir>/artifacts/step-12；PERF-12-01 sudo -n /opt/maca/bin/mxvs ops --json <step>/mxvs_ops.json；PERF-12-02 unidirection --dst-devices 0,1,2,3,4,5,6,7 --src-devices 同列表 --json；PERF-12-03 bidirection --devices all --json。timeout 库存/mkdir 120s、其余 600s；需 log_ref.global_seq 且 mkdir 的 seq 早于所有基准命令。PCIe exit 124 返回 WARN + WARN_TIMEOUT（600s 超时）；exit 127 返回 WARN + WARN_EXECUTION_GAP；非 0 FAIL；阈值缺失 WARN_NO_THRESHOLD；JSON 与 stdout 都解析不到 WARN_EXECUTION_GAP。
- id: interconnect-topology-observability
  kind: doc
  section: 拓扑与 MetaXLink 观测（mx-smi）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - smi-topo
  - smi-mxlk
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/mx-smi-commands.md#L54-L61
  note: 只读观测入口：mx-smi topo -d（距离矩阵）/ -t（拓扑树）/ -m（通信矩阵，含 CPU 亲和）/ -n（GPU 与网卡矩阵）；mx-smi mxlk --show/--show-peer/--show-state/--show-traffic-stat/--show-aer（另有写操作 --set-state {0|1} 禁用/启用 MetaXLink，仅记风险）。mxvs metaxlink eye 的端口参数需先用 mx-smi mxlk --show 确认已连接端口。
- id: interconnect-scope-boundary
  kind: doc
  section: 适用范围与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - p2p-contract
  - mccl-contract
  - ops-specs
  locator: metax_atomic_skills/skills/gpu-p2p-performance-check/references/execution-contract.md#L19-L24
  note: 所有阈值均来自评估脚本/配置文件的验收默认值，不是实测峰值；本卡未在 C500/C550/C588 实机执行任何基准。p2p.sh 的 P/M 标签分别代表何种链路源文件未说明（待核实）；mxvs ops JSON 键名与 CLI --models 名称存在 fp16 细分口径差异（CLI 有 fp16_matrix/fp16_vector，评估器字段为 fp16），解析失败按 WARN_EXECUTION_GAP 而非静默通过；禁止网络、驱动、固件或系统参数重配置，禁止安装软件或执行替代脚本。
---

# 多卡互联与验收阈值：MetaXLink 拓扑、PCIe/P2P 基准与 MCCL busbw

## 核心结论与适用范围

- MetaX 多卡互联验收由三套独立材料组成：**mx-smi** 提供拓扑/MetaXLink 只读观测；**mxvs** 提供 PCIe / MetaXLink / P2P / ops 的可参数化基准；**mccl_tests** 的 `p2p.sh` 与 `mccl.sh` 提供固定脚本与源码内写死的 P/M、busbw 阈值。
- 本卡所有阈值都是**源脚本/配置中的验收默认值（code/config）**，不是实测峰值，也不是 C500/C550/C588 上的本次测量结果。C588 只出现在源文件型号分支中，卡片平台登记为 c500/c550，不把 c588 专属数值外推到 c550。
- 证据来自本地只读工作区 `metax_agent4kernel_all-master`，清单见 `sources/evidence/agent4kernel-ops/manifest.tsv`。
- 若需要 `mxvs` 的眼图、stress、sGPU 软切分等完整命令参数，跳转到 [mxvs 验收测试套件命令面](mxvs-acceptance-test-suite.md)；若排查 NIC/RDMA 侧观测，跳转到 [NIC/RDMA 只读观测](network-rdma-observation-checks.md)；框架如何消费拓扑与通信指标，见 [互连与网络机制](../../../inference/shared/concepts/communication/interconnect-network.md) 与 [通信指标](../../../inference/shared/concepts/observability/communication-metrics.md)。

## 拓扑与 MetaXLink 观测（mx-smi）

| 目的 | 只读命令 | 说明 |
|---|---|---|
| GPU 距离矩阵 | `mx-smi topo -d` | 卡间距离 |
| GPU 拓扑树 | `mx-smi topo -t` | 拓扑树形视角 |
| GPU 通信矩阵 | `mx-smi topo -m` | 含 CPU 亲和；`p2p.sh` 快捷检查的固定拓扑命令也是它 |
| GPU 与网卡矩阵 | `mx-smi topo -n` | 用于核对 GPU—NIC 位置 |
| MetaXLink 状态 | `mx-smi mxlk --show` / `--show-peer` / `--show-state` / `--show-traffic-stat` / `--show-aer` | 带宽/速率、对端、up/down、流量统计、AER 错误统计 |

- `evaluate_p2p.py` 从 `mx-smi topo -m` 输出中按 `OAM` → `Balance` → `Common` → `Cascade` 顺序做词边界匹配，写入 `metrics.server_topology`；源文件没有解释这些关键字对应哪类拓扑，引用时应标“待核实”。
- 写操作 `mx-smi mxlk --set-state {0|1}` 会改变互联状态，属维护窗口配置变更，本卡只记风险，不给执行流程。

## P2P 脚本与固定区间（p2p.sh）

固定命令（仅这两条被接受，其他命令报 `P2P_COMMAND_FORBIDDEN`）：

- `PERF-09-01`：`/usr/bin/mx-smi topo -m`（或工具发现得到的 `mx-smi topo -m`）
- `PERF-09-02`：`/opt/maca/samples/mccl_tests/benchmark/p2p.sh`

解析规则（`evaluate_p2p.py:66-85`）：

1. 先按 `|` 把每行拆成表格单元格，再在每个单元格内收集所有带标签的数值；不能每行只取第一个匹配。
2. 标签允许紧贴、空格或短横线：`33.84-P`、`33.84 P`、`33.84 - P` 归入 P；`48.70-M`、`48.70 M`、`48.70 - M` 归入 M；`3.00-N` 归入 N 并被忽略。
3. 取标签前的数字为数值；**P 集合取最小值**判是否落在闭区间 `[45, 55]`，**M 集合取最小值**判是否落在闭区间 `[25, 35]`。边界值算 PASS。
4. 源脚本把结果字段命名为 `p_min_gbps` / `m_min_gbps` 与 `p_values_gbps` / `m_values_gbps`（单位按 GB/s），但 P/M 分别对应哪种链路（例如元数据路径/内存路径）在源仓未说明，卡片不推断。

失败与缺口反例：

- 两条命令任一 `exit_code=127` → 该检查 `WARN`，`warning_codes` 含 `WARN_EXECUTION_GAP`。
- `topo` 非 0 或 stdout 为空 → `PERF-09-01 FAIL`。
- `p2p.sh` 非 0，或 `exit_code=0` 但只解析到 P、只解析到 M、两类都没解析到 → `PERF-09-02 WARN` + `WARN_EXECUTION_GAP`，**不要误判为 FAIL**。
- 仅当 P、M 两类都解析且任一最小值越界才 `FAIL`；总 verdict 按 `FAIL > WARN > PASS` 汇总。
- 契约明确禁止网络、驱动、固件或系统参数重配置，禁止安装软件或执行替代脚本。

## MCCL 单节点 busbw 阈值（mccl.sh）

- 库存命令固定 `/usr/bin/mx-smi -L`（或工具发现等价绝对路径）；物理卡数按原始输出 `^GPU#` 行计数。
- 型号归一化：`MXC500 -> C500`、`MXC550 -> C550`、`MXC588 -> C588`；混合或其它型号记为 `OTHER`。
- 卡数规则：C588 为双 die，`card_count = 2 × physical`；其它型号 `card_count = physical`；命令卡数封顶 16（`min(16, ...)`）。
- 基准命令固定为：

```bash
PATH=/opt/maca/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
  bash /opt/maca/samples/mccl_tests/perf/mccl.sh <card_count>
```

`<card_count>` 必须与本次 `mx-smi -L` 推导值一致（1..16），否则报 `MCCL_COMMAND_FORBIDDEN`；不得用历史库存或默认 8 卡替代。

| 条件 | 阈值 | 通过线 |
|---|---:|---|
| `card_count == 4`（任意受支持型号） | 180 GB/s | `busbw >= 180 × 0.95 = 171` |
| 非 4 卡，C500 | 310 GB/s | `>= 294.5` |
| 非 4 卡，C550 | 65 GB/s | `>= 61.75` |
| 非 4 卡，C588 | 330 GB/s | `>= 313.5` |

- 源契约注明 C588 的 330 GB/s 是冲突修复后的采用值；旧值 65 GB/s 不得继续使用。
- busbw 解析优先 `Avg bus bandwidth : <number>`，兼容 `busbw=<number>` 与 `busbw_gbps=<number>`，取最后一次匹配。
- 库存/型号/卡数无法解析时 `PERF-11-02` 返回 `WARN` + `WARN_NO_THRESHOLD`，保留基准证据，但不得回退 `lspci`、不得默认 8 卡；基准命令缺失（127）或 exit 0 但 busbw 不可解析返回 `WARN` + `WARN_EXECUTION_GAP`；基准明确非零失败且无有效 busbw 时 `PERF-11-01 FAIL`。
- 契约文字中的 `phisical_card_count` 与评估脚本输出 `physical_card_count` 拼写不一致，消费方以脚本实际字段为准（待统一）。

## mxvs 命令面与阈值表

### PCIe 基准（只读/规格观测命令示例）

> 以下命令来自源手册与评估脚本，除 `pcie bandwidth` 速率查询外都属于占用 GPU/PCIe 的基准测试；这里只整理命令面与阈值口径，不构成在业务机直接执行的建议。

```bash
# 实时速率查询（只读观测）
/opt/maca/bin/mxvs pcie bandwidth --devices 0
# 单向带宽：起点/终点必填，支持单个、多个或 all，data-sizes 默认 7GB
/opt/maca/bin/mxvs pcie benchmark unidirection --src-devices 0 --dst-devices 1
# 双向带宽：至少两个设备或 all
/opt/maca/bin/mxvs pcie benchmark bidirection --devices 0,1
```

- `unidirection` 常用选项：`-s/--data-sizes`（KB/MB/GB，示例 `1KB,1MB,1GB`，默认 `7GB`）、`--cpu-affinity`、`--bref`、`--json <file>`、`--pre-malloc`、`-i/--iteration`（随 `--pre-malloc` 使用，默认 100）、`--parallel`（需指定 `--pre-malloc`）、`--monitor-log`、`--no-check`（默认数据校验开启）、`--detail`。
- `bidirection` 必填 `-d/--devices`，源文档表述为“选择两个以上设备测试”（即至少 2 张，或 `all`）。
- 不同 NUMA 节点带宽差异大时，源手册建议先尝试 `--cpu-affinity`，并提到可用 `echo 3 > /proc/sys/vm/drop_caches` 清缓存（写系统文件，仅记录为源手册建议，不在本卡作为操作步骤）。

### MetaXLink / P2P / ops 参数要点

- `mxvs metaxlink benchmark --devices <IDS>`：`--mode ingress|egress`（默认 `egress`）、`--data-sizes` 默认 7GB、`--monitor-log`、`--detail`、`--json`。
- `mxvs p2p --src-devices ... --dst-devices ...`：`--filter-topo-type pcie|metaxlink|eth|all`（默认 `all`）、`--sdma`（默认 XCORE engine）、`-f/--force`（忽略 TOPO 关系强测）、`--unidirection` + `--parallel`（并行示例：`--src-devices 0 --dst-devices 1,2,3 --unidirection --parallel` 等）、`--data-sizes` 默认 7GB、`--no-check`（默认校验开）；多源/多目的默认遍历设备组合。
- `mxvs ops`：`-m/--models` 支持 `int8`、`bf16`、`fp16_matrix`、`fp16_vector`、`fp32_matrix`、`fp32_vector`、`tf32`（无后缀默认 `matrix`，不指定则测所有支持精度）；`--mode 0` 全 0 矩阵（默认）/ `1` 随机 sin/cos / `2` 随机；`--blas` 指定 gemm 执行，`-i/--iteration` 默认 10000，指定 `--blas` 时默认 100。

### 阈值表（`mxvs-ops-pcie-check` 配置，验收默认值）

| 型号 | pcie `raw_bw_unidirection` / `raw_bw`（yaml 未标单位，脚本字段按 GB/s 命名） | ops: int8 / bf16 / fp16 / fp32_vector / fp32_matrix / tf32 |
|---|---|---|
| MXC500 | 62.0 / 122.0 | 480 / 240 / 240 / 15 / 30 / 120 |
| MXC550 | 62.0 / 122.0 | 584 / 292 / 292 / 18.3 / 36.5 / 146 |
| MXC588 | 62.0 / 122.0 | 1200 / 600 / 600 / 37.5 / 79 / 300 |

- ops 判定：逐字段 `actual >= threshold × 0.99`；任一字段低于门限即 `FAIL`。
- PCIe 判定：取 JSON 递归发现的 `rawbandwidth`/`rawbw` 字段（或 stdout 表格 `RAW BANDWIDTH` 列 / `RAW BANDWIDTH: n`）的**最小值**，要求 `actual >= threshold`（未乘 0.99）。JSON 与 stdout 都解析不到时 `WARN` + `WARN_EXECUTION_GAP`；模型无法识别导致阈值缺失时 `WARN` + `WARN_NO_THRESHOLD`。

### 评估脚本的固定命令与缺口

`evaluate_mxvs_ops_pcie.py` 的 step-12 固定命令矩阵（run_dir 下 `artifacts/step-12/`）：

| Check | 命令 | timeout |
|---|---|---:|
| inventory | `/usr/bin/mx-smi -L` | 120s |
| PERF-12-04 | `mkdir -p <step_dir>` | 120s |
| PERF-12-01 | `sudo -n /opt/maca/bin/mxvs ops --json <step_dir>/mxvs_ops.json` | 600s |
| PERF-12-02 | `sudo -n /opt/maca/bin/mxvs pcie benchmark unidirection --dst-devices 0,1,2,3,4,5,6,7 --src-devices 0,1,2,3,4,5,6,7 --json <step_dir>/mxvs_pcie_unidirection.json` | 600s |
| PERF-12-03 | `sudo -n /opt/maca/bin/mxvs pcie benchmark bidirection --devices all --json <step_dir>/mxvs_pcie_bidirection.json` | 600s |

- 命令必须与 `run_dir` 精确匹配，且结果需带 `log_ref.global_seq`；`mkdir` 的 seq 必须早于所有基准命令，否则 `PERF-12-04 FAIL`。
- 缺口处理：PCIe 命令 `exit 124` → `WARN` + `WARN_TIMEOUT`（600 秒超时）；`exit 127` → `WARN` + `WARN_EXECUTION_GAP`；非 0 → `FAIL`；阈值缺失 → `WARN_NO_THRESHOLD`；解析失败 → `WARN_EXECUTION_GAP`。
- 注意 `mxvs ops --json` 的字段名与评估器 `OPS_FIELDS = (int8, bf16, fp16, fp32_vector, fp32_matrix, tf32)` 的对应关系源文件未说明；若输出为 `fp16_matrix`/`fp16_vector` 而评估器找不到 `fp16`，会落入 `WARN_EXECUTION_GAP` 而不是 PASS。

## 适用范围与反例

- **平台范围**：C500/C550 是卡片登记平台；源 yaml 的 MXC588 列与 C588 双 die 规则仅按原文保留，不能外推为 C550 结论。
- **反例 1（验收阈值当峰值）**：把 62.0/122.0、180/310/65/330 GB/s 或 ops 门限当作硬件峰值/实测带宽是错误用法；它们只是脚本的验收下限。
- **反例 2（只解析到一个指标）**：`p2p.sh` 输出只匹配到 P 或只匹配到 M 时是执行缺口（WARN），不是性能 FAIL；解析不到 busbw 也是 WARN，不是默认通过。
- **反例 3（C588 旧阈值）**：旧值 C588 65 GB/s 已被源契约明确废弃，应使用 330 GB/s（非 4 卡）与 4 卡统一 180 GB/s。
- **反例 4（默认 8 卡/回退 lspci）**：MCCL 库存不可解析时源契约要求 `WARN_NO_THRESHOLD`，不得用默认 8 或 `lspci` 顶替。
- **证据边界**：本卡只绑定本地源文件的行段与哈希清单；未执行任何 `mxvs`/`p2p.sh`/`mccl.sh` 命令，未采集目标机输出。

## 相关卡与参考

- 要查 C500/C550 的架构定位和存储/执行模型，跳到 [C500 硬件画像](c500.md)、[C550 产品画像](c550.md)、[MACA 存储层次](memory-hierarchy.md) 与 [MACA 执行模型](maca-execution-model.md)。
- 要展开 `mxvs` 的 PCIe/眼图/stress/sGPU 命令或查 NIC/RDMA 观测，跳到 [mxvs 验收测试套件命令面](mxvs-acceptance-test-suite.md)、[NIC/RDMA 只读观测](network-rdma-observation-checks.md)；需要 `mx-smi` 原始字段语义时跳到 [mx-smi 命令参考](mx-smi-command-reference.md)，需要监控指标时跳到 [mx-exporter 指标](mx-exporter-metrics.md)。
- 要理解框架如何消费互联拓扑和通信指标，跳到 [互连与网络机制](../../../inference/shared/concepts/communication/interconnect-network.md) 与 [通信指标](../../../inference/shared/concepts/observability/communication-metrics.md)。
- 来源清单：`sources/evidence/agent4kernel-ops/manifest.tsv`（62 文件，仅相对路径/SHA-256/行数）。
