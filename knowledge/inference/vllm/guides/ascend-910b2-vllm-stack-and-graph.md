---
type: Guide
title: Ascend 910B2 vLLM-Ascend 运行栈、设备选择、图模式、模型支持与 Profiling（v0.30.0 历史参考）
description: 整理 vLLM-Ascend 在 Ascend 910B2 的运行栈与图执行边界：在线/离线 benchmark 口径、ASCEND_RT_VISIBLE_DEVICES 与 --device-ids 映射（可见 4,5,6,7 选 3,1 → 物理 7,5）、ACLGraph/Npugraph_ex FULL/FULL_DECODE_ONLY/PIECEWISE 路径与 207008、Qwen3-Dense/30B-A3B A2/A3 支持矩阵、torch/MS Service Profiler 采集与 27B W8A8 MTP/图回放回归；全部 reference_only 历史资料（v0.30.0 / main，2026-12-17 快照）。
tags:
- task.integration
- task.debugging
- topic.graph_execution
- topic.model_serving
- topic.tooling
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: ref-vllm-ascend-benchmarking
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/ref-vllm-ascend-benchmarking.md
  locator: vllm/ascend-910b2/ref-vllm-ascend-benchmarking.md
  role: reference
- key: ref-vllm-ascend-device-selection
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/ref-vllm-ascend-device-selection.md
  locator: vllm/ascend-910b2/ref-vllm-ascend-device-selection.md
  role: reference
- key: ref-vllm-ascend-graph-mode
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/ref-vllm-ascend-graph-mode.md
  locator: vllm/ascend-910b2/ref-vllm-ascend-graph-mode.md
  role: reference
- key: ref-vllm-ascend-model-support
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/ref-vllm-ascend-model-support.md
  locator: vllm/ascend-910b2/ref-vllm-ascend-model-support.md
  role: reference
- key: ref-vllm-ascend-profiling
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/ref-vllm-ascend-profiling.md
  locator: vllm/ascend-910b2/ref-vllm-ascend-profiling.md
  role: reference
- key: serving-graph-negative
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend/serving-graph-negative.md
  locator: vllm/ascend/serving-graph-negative.md
  role: reference
platforms:
- ascend-910b2
vendor: ascend
hardware_binding: vendor_specific
aliases:
- Ascend 910B2
- 910B2
- 昇腾
- vLLM-Ascend
- v0.30.0
- ASCEND_RT_VISIBLE_DEVICES
- device-ids
- ACLGraph
- Npugraph_ex
- FULL_DECODE_ONLY
- PIECEWISE
- '207008'
- MTP
- Ascend PyTorch Profiler
- MS Service Profiler
- vllm bench serve
claims:
- id: benchmark-and-device-selection
  kind: doc
  section: 基准测试边界与设备选择
  scope:
    platforms:
    - ascend-910b2
    framework: vllm
    vendor: ascend
  evidence:
  - ref-vllm-ascend-benchmarking
  - ref-vllm-ascend-device-selection
  note: 在线 vllm bench serve 含请求调度与服务链路，离线 vllm bench throughput 对应不同测量边界；快照在线例为 --backend vllm --model Qwen/Qwen3-8B --endpoint /v1/completions --dataset-name sharegpt --num-prompts 10（仍需数据集文件，10 条仅适合检查路径）。对比需固定分词器、数据集版本、提示长度、输出长度、到达率、最大并发与结束策略；记录成功数、输出 token 数、总时长、TTFT、TPOT 与尾延迟；提前停止/请求失败先核对有效输出再比吞吐。单机 mp 执行器先应用进程启动前的 ASCEND_RT_VISIBLE_DEVICES；显式整数 --device-ids 按可见列表从零索引，顺序影响 worker 映射：可见列表 4,5,6,7 时选 3,1 得物理设备 7,5；省略参数按并行配置分配；记录物理列表、逻辑索引、每 worker 实际绑定与 TP/DP，预填充/解码分进程分别检查；模型架构设备探测不等于 worker 最终绑定。
- id: graph-mode-and-mtp-regression
  kind: doc
  section: 图模式与 MTP/图回放回归
  scope:
    platforms:
    - ascend-910b2
    framework: vllm
    vendor: ascend
  evidence:
  - ref-vllm-ascend-graph-mode
  - serving-graph-negative
  note: 分离编译与运行阶段：ACLGraph 承担设备侧捕获与回放；FULL 与 FULL_DECODE_ONLY 可在编译期经 Npugraph_ex 优化 FX 图，PIECEWISE 使用分段路径，FULL_AND_PIECEWISE 下混合批与统一解码批可能走不同路径。先用 enforce_eager=True 建立相同负载对照，分别记录预热、捕获形状、实际回放与回退次数；遇 207008 同时检查日志是否明确显示流资源不足；复查动态形状、编码器/解码器结构与图覆盖范围；关闭 eager 只开放图路径，仍需证明请求实际回放。回归方法（4×910B4、DP2×TP2、CANN 9.1.0、27B W8A8 decode，输入 2048/输出 256/并发 16）：对照固定推测 3 个 token、动态推测、动态加 padding，记录每 batch 图命中率、实际接受 token、吞吐与 TPOT；开启 MTP 可能将一段 GDN 拆为两次启动，分别数设备任务；比较服务版本时固定运行时、输入长度分布与请求速率。离线例：16 个请求×256=4096 个输出 token，若多执行 512 个未接受/填充 token，分母仍用实测时间、分子不能写成 4608；查分桶后是否减少图重建。
- id: model-support-and-profiling
  kind: doc
  section: 模型支持矩阵与 Profiling
  scope:
    platforms:
    - ascend-910b2
    framework: vllm
    vendor: ascend
  evidence:
  - ref-vllm-ascend-model-support
  - ref-vllm-ascend-profiling
  note: 支持矩阵按模型变体与硬件行区分：快照中 Qwen3-Dense 与 Qwen3-30B-A3B 在 A2/A3 文本模型行标记支持，BF16、W8A8、分块预填充、前缀缓存分列；相同模型在 Atlas 300I DUO 另有记录，不能复用 A2/A3 的长度与精度上限；逐项核对实际架构、设备族、精度、量化格式、并行模式与上下文长度，空白不作支持结论，区分实验性/未验证/停止维护/明确不支持；替换权重或后端后重新做独立精度对照。定位算子与设备执行时间用 Ascend PyTorch Profiler；定位服务框架阶段用 MS Service Profiler（需额外构建安装）。启动时设置 --profiler-config（如 {"profiler":"torch","torch_profiler_dir":"./vllm_profile","torch_profiler_with_stack":false}）并核对采集接口是否注册；授权本地测试服务预热后依次 POST /start_profile、发送固定请求、POST /stop_profile 并等待落盘；分离部署按角色与请求标识对齐时间线；正式基准关闭采集重跑，避免把写盘/栈采样开销算入收益。
- id: vllm-stack-history-boundary
  kind: doc
  section: 历史边界与复测条件
  scope:
    platforms:
    - ascend-910b2
    framework: vllm
    vendor: ascend
  evidence:
  - ref-vllm-ascend-benchmarking
  - ref-vllm-ascend-device-selection
  - ref-vllm-ascend-graph-mode
  - ref-vllm-ascend-model-support
  - ref-vllm-ascend-profiling
  - serving-graph-negative
  note: 以上为 reference_only 历史资料：5 篇 ref 基于 2026-12-17 保存的 v0.30.0/main 资料，serving-graph-negative 为 4×910B4 历史回归；迁移前核对实际版本、SoC 与硬件配置，示例与 10 样本结果只适合路径检查，不能当作性能或精度验收结论。
gaps:
- 6 篇来源均为固定快照 47faf9358036fd01524cb544ad00fd7fec2eb6c1 中的 reference_only 历史资料（ref-* 基于 2026-12-17 保存的 v0.30.0 或 main；serving-graph-negative 为历史回归记录），未在当前 Ascend 910B2 目标机独立复验。
- vLLM-Ascend 模型支持矩阵、图模式与设备选择随版本变化，分支或 latest 是采集标签、不表示内容固定；示例连通性/10 样本只适合检查路径。
- serving-graph-negative 记录为 4×910B4、DP2×TP2、CANN 9.1.0，与 910B2 配置不同，仅作回归方法参考，不能直接外推数值。
---
# Ascend 910B2 vLLM-Ascend 运行栈、设备选择、图模式、模型支持与 Profiling（v0.30.0 历史参考）

本卡汇总 6 篇 vLLM-Ascend 运行栈与图执行历史资料（5 篇 ref-* 基于 2026-12-17 保存的 v0.30.0/main 资料，1 篇为 serving-graph-negative 历史回归）。全部内容来自固定提交 `47faf9358036fd01524cb544ad00fd7fec2eb6c1`，为 `reference_only` 历史参考，未在当前 Ascend 910B2 目标机独立复验。

## 基准测试边界与设备选择

- **在线/离线 benchmark**：`vllm bench serve` 包含请求调度及服务链路，离线 `vllm bench throughput` 对应不同测量边界。快照中的在线连通性例采用 `--backend vllm --model Qwen/Qwen3-8B --endpoint /v1/completions --dataset-name sharegpt --num-prompts 10`，还需提供对应数据集文件；十条样本仅适合检查路径。
- **对比口径**：固定分词器、数据集版本、提示长度、输出长度、到达率、最大并发和结束策略；分别记录成功数、输出 token 数、总时长、TTFT、TPOT 与尾延迟；若提前停止或请求失败，先核对有效输出再比较吞吐。快照边界：基于 2026-12-17 保存的 v0.30.0 资料整理，迁移前核对实际版本。
- **设备选择**：单机 mp 执行器先应用进程启动前设置的 `ASCEND_RT_VISIBLE_DEVICES`；显式传入的整数 `--device-ids` 按可见列表从零索引，顺序影响 worker 映射。可见列表为 `4,5,6,7` 时，选择 `3,1` 得到物理设备 `7,5`；省略参数时按并行配置从可见设备中分配。
- **绑定记录**：记录物理列表、逻辑索引、每个 worker 的实际绑定和 TP/DP 关系；预填充与解码分进程部署时分别检查；模型架构解析阶段的设备探测不等于 worker 最终绑定；不同执行器或早期版本不能直接套用此例。快照边界：基于 2026-12-17 保存的 main 资料；分支或 latest 是采集标签，不表示内容固定。

## 图模式与 MTP/图回放回归

- **ACLGraph 模式**：先分开编译和运行两个阶段：ACLGraph 承担设备侧捕获和回放；FULL 与 FULL_DECODE_ONLY 可在编译期通过 Npugraph_ex 优化 FX 图；PIECEWISE 使用分段路径；FULL_AND_PIECEWISE 下混合批和统一解码批可能走不同路径。
- **验证顺序**：先用 `enforce_eager=True` 建立相同负载对照；分别记录预热、捕获形状、实际回放及回退次数；遇到 207008 时同时检查日志是否明确显示流资源不足；复查动态形状、编码器与解码器结构及图覆盖范围；关闭 eager 只开放图路径，仍需证明请求实际回放。快照边界：2026-12-17 保存的 v0.30.0 资料。
- **MTP/图回放回归（4×910B4、DP2×TP2、CANN 9.1.0、27B W8A8 decode）**：固定输入 2048、输出 256、并发 16，对照固定推测 3 个 token、动态推测、动态加 padding；记录每个 batch 的图命中率、实际接受 token、吞吐和 TPOT。开启 MTP 还可能将一段 GDN 拆为两次启动，分别数设备任务；比较服务版本时固定运行时、输入长度分布和请求速率。
- **离线核对**：同一批 16 个请求、每个需输出 256 个 token，实际应计 4096 个；若多执行了 512 个未接受或填充 token，分母仍用实测时间，分子不能写成 4608；查分桶后是否减少图重建。该回归记录为 910B4/DP2×TP2/CANN 9.1.0 历史配置，不能直接外推到 910B2 数值。

## 模型支持矩阵与 Profiling

- **模型支持矩阵**：按模型变体与硬件行区分。快照中 Qwen3-Dense 与 Qwen3-30B-A3B 在 A2/A3 文本模型行标记为支持，BF16、W8A8、分块预填充和前缀缓存各有单独列；相同模型在 Atlas 300I DUO 另有记录，不能复用 A2/A3 的长度和精度上限。逐项核对实际架构、设备族、精度、量化格式、并行模式与上下文长度；空白项不作支持结论；区分实验性、尚未验证、停止维护和明确不支持；替换权重或后端后重新做独立精度对照，不能只依据模型系列名放行。快照边界：2026-12-17 保存的 v0.30.0 资料。
- **Profiling 选型**：定位算子与设备执行时间可用 Ascend PyTorch Profiler；定位服务框架阶段可用 MS Service Profiler（需额外构建安装）。
- **Ascend PyTorch Profiler 流程**：服务启动时设置 `--profiler-config`，例如 `{"profiler":"torch","torch_profiler_dir":"./vllm_profile","torch_profiler_with_stack":false}`，再核对采集接口是否注册；在授权的本地测试服务预热后，依次 POST `/start_profile`、发送固定请求、POST `/stop_profile`，等待落盘。分离部署按角色和请求标识对齐时间线；正式基准关闭采集重跑，避免把写盘和栈采样开销算入收益。快照边界：2026-12-17 保存的 v0.30.0 资料。

## 历史边界与复测条件

- 6 篇来源均为 `reference_only` 历史资料（固定快照 `47faf9358036fd01524cb544ad00fd7fec2eb6c1`）；5 篇 ref-* 对应 2026-12-17 保存的 v0.30.0/main 资料，分支或 latest 是采集标签、不是固定内容，迁移前必须核对实际版本与 SoC。
- 十条在线样本、设备编号示例与 27B W8A8 回归只用于检查路径或方法；serving-graph-negative 为 4×910B4/DP2×TP2/CANN 9.1.0，不能直接套用其数值到 910B2；模型支持矩阵空白项不作支持结论，替换权重/后端后须重做独立精度对照。
