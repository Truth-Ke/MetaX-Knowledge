---
type: Concept
title: Multi-stage Serving
description: 多阶段服务：串行/流水吞吐公式、单请求延迟不降边界与阶段瓶颈/显存拆分；SGLang v0522 扩散分离角色（server/encoder/denoiser/decoder）、启动校验与协调器快慢路径源码定位。
tags:
- task.design
- topic.architecture
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-diffusion-doc
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/docs/docs/sglang-diffusion/disaggregation.mdx#L11-L85
  locator: docs/docs/sglang-diffusion/disaggregation.mdx#L11-L85
  role: primary
- key: sglang-launch-server
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/multimodal_gen/runtime/launch_server.py#L506-L545
  locator: python/sglang/multimodal_gen/runtime/launch_server.py#L506-L545
  role: primary
- key: sglang-launch-role
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/multimodal_gen/runtime/launch_server.py#L602-L625
  locator: python/sglang/multimodal_gen/runtime/launch_server.py#L602-L625
  role: primary
- key: sglang-orch-fast
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/multimodal_gen/runtime/disaggregation/orchestrator.py#L1098-L1160
  locator: python/sglang/multimodal_gen/runtime/disaggregation/orchestrator.py#L1098-L1160
  role: primary
- key: sglang-orch-staged
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/multimodal_gen/runtime/disaggregation/orchestrator.py#L1067-L1075
  locator: python/sglang/multimodal_gen/runtime/disaggregation/orchestrator.py#L1067-L1075
  role: primary
- key: sglang-orch-pushed
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/multimodal_gen/runtime/disaggregation/orchestrator.py#L1252-L1260
  locator: python/sglang/multimodal_gen/runtime/disaggregation/orchestrator.py#L1252-L1260
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/disaggregation.py
  role: evidence
  locator: multistage_serving
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/disaggregation/multistage-serving.md
  locator: knowledge/generic/mechanisms/disaggregation/multistage-serving.md
  role: reference
aliases:
- mechanism.disaggregation.multistage
- stage graph
- stage deployments
- diffusion disaggregation
- SPG
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: multistage-pipeline-math
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: multistage_serving
  note: 串行/流水吞吐公式、单请求延迟与瓶颈上限；算例由脚本断言。
- id: multistage-sglang-diffusion
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-diffusion-doc
  - sglang-launch-server
  - sglang-launch-role
  - sglang-orch-fast
  - sglang-orch-staged
  - sglang-orch-pushed
  locator: disaggregation.mdx:11-85; launch_server.py:506-545,602-625; orchestrator.py:1067-1075,1098-1160,1252-1260
  note: 扩散分离角色、头节点 URL 校验、角色启动与协调器快/慢/推送路径可定位。
- id: multistage-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: multistage_serving
  note: 单请求延迟不降、瓶颈上限、分支不合并与超时状态是边界。
---
## 问题与边界

多阶段服务把请求流拆成若干阶段（例如扩散的 encoder→denoiser→decoder，或多级模型/预处理阶段），每阶段独立部署与扩缩。重要边界：**流水线提升吞吐但不降低单请求经过所有阶段的总延迟**；单请求仍须串行经过 \(S\) 阶段并承担阶段间传输。只有在阶段负载均衡且请求并发足够时，吞吐收益才接近理论值；阶段严重失衡时瓶颈阶段决定吞吐。本卡给出流水公式、显存/故障边界，并定位固定树中扩散分离（多阶段 serving）的 SGLang v0522 实现。

## 第一性原理与公式

\(S\) 个阶段单请求时间 \(t_1,\dots,t_S\)：

\[
T_{serial}=\sum_i t_i,\qquad Throughput_{serial}=\frac{1}{\sum_i t_i}
\]

流水化后（无气泡稳态）瓶颈为 \(t_{max}=\max_i t_i\)，跨 \(N\) 请求总时间近似：

\[
T_{pipeline}(N)\approx t_{max}\cdot(N+S-1)+\sum_i transfer_i
\]

\[
Throughput_{pipeline}\approx\frac{1}{t_{max}},\qquad Speedup\le\frac{\sum_i t_i}{\max_i t_i}
\]

单请求延迟 \(T_{single}\ge \sum_i t_i+\sum_i transfer_i\)，通常比同机串行更慢（多传输）。流水收益上限由最慢阶段决定；若某阶段耗时为总和的绝大部分，拆分只增加阶段间传输而不扩吞吐，除非能把瓶颈阶段本身拆成可并行多副本/更细阶段。显存上，每池只持本阶段权重，使单池无法同时容纳的多阶段模型成为可能；代价是阶段间激活/潜变量传输与缓冲内存。

## 数值算例

取 \(S=4\) 阶段耗时 \([10,30,10,20]\) ms：单请求串行 70 ms；瓶颈 30 ms，理论吞吐上限 \(1/30\text{ ms}=33.3\) req/s（串行 14.3 req/s，理论上限约 2.33×）。\(N=10\) 请求时流水总时间约 \(30\times(10+3)=390\) ms，串行 700 ms，比值 1.79（含填充/排空损失，未计阶段间传输）。瓶颈是好是坏直接看最大项占比：此处 30/70=42.9%；若改为 \([5,80,5,10]\)，理论加速上限仅 100/80=1.25×。数值由 `disaggregation.py::multistage_serving` 断言核对（忽略传输与排队）。

## 机制与边界

- **扩散分离角色**：固定树的多阶段实现主要位于 `multimodal_gen`：以 `--disagg-role` 选择预设角色（`server` 头节点、`encoder`、`denoiser`、`decoder`）；头节点无 GPU，按角色 URL（`--encoder-urls`、`--denoiser-urls`、`--decoder-urls`）调度。预设角色是稳定路径。
- **头节点与协调器**：头节点校验所需角色 URL；协调器有快路径（直接推送到下一角色预分配接收槽）与慢路径（先向接收方申请分配），常见情形避免绕头节点往返。
- **批量策略**：扩散调度器可按兼容的阶段参数对请求分批，不同阶段参数不兼容时不能合批。
- **阶段图限制**：自动上下文传递支持连续阶段组，不支持并行分支合并；声明式 stage deployment 为实验/opt-in，需要所有进程看到相同模型修订、端点与数值设置。
- **故障封闭**：worker 丢失或多 rank OOM 使受影响请求 fail-closed，而不是挂住整个阶段图；单请求超时与传输状态（registered/staged/allocated/pushed/done）用于诊断。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- 扩散分离角色文档：`--disagg-role` 控制单标志分离，角色包括 encoder/denoiser/decoder/server，每个组件独立启动：`docs/docs/sglang-diffusion/disaggregation.mdx:11-85`。
- 头节点 `--disagg-role server` 校验并解析各角色 URL：`python/sglang/multimodal_gen/runtime/launch_server.py:506-545`；独立角色启动 `launch_disagg_role`：`python/sglang/multimodal_gen/runtime/launch_server.py:602-625`。
- 协调器快路径 `_try_fast_path_push`（预分配接收槽直接推送）与慢路径申请分配、传输 staged/pushed 处理：`python/sglang/multimodal_gen/runtime/disaggregation/orchestrator.py:1098-1160`、`python/sglang/multimodal_gen/runtime/disaggregation/orchestrator.py:1067-1075`、`python/sglang/multimodal_gen/runtime/disaggregation/orchestrator.py:1252-1260`。

## 失效模式与反例

- **阶段挂起**：检查协调器每请求超时与传输状态（registered/staged/allocated/pushed/done）；某角色未就绪或无响应会阻塞该请求。
- **角色无法启动**：各进程模型修订、端点或数值设置不一致；端口偏移依赖 `--disagg-server-addr`，需统一配置。
- **并行分支合并失败**：自动上下文传递只支持连续阶段组，不支持并行分支汇聚；需要外部聚合而非假设图编排支持。
- **拆分后单请求更慢**：这是流水的正常代价（多阶段传输）；若目标是低延迟单请求，不应拆分或应保持同机串行。
- **瓶颈未缓解**：瓶颈阶段仍 80% 耗时，拆分其他阶段理论加速有限；应先扩瓶颈阶段或重切阶段。
- **实验性声明式部署不稳定**：stage deployment 为 opt-in 实验路径，非默认稳定路径；生产应以预设角色为准。

## 未验证项与限制

本卡聚焦固定树中多模态生成/扩散的多阶段分离实现；文本 LLM 多阶段 serving（如任意 stage graph）在固定树中无通用运行时，因此不把扩散角色结论外推到文本 LLM 多阶段。未运行扩散部署或吞吐基准，数值为公式推导；旧 Wiki 中部分文档行号已漂移，以本卡固定提交定位为准。

## 相关概念

- [Prefill/Decode Disaggregation](pd-disaggregation.md)
- [Encoder-Prefill-Decode Disaggregation](epd.md)
- [Pipeline Parallelism](../parallelism/pipeline-parallelism.md)
- [KV Handoff](kv-handoff.md)
- [Frontend Disaggregation](frontend-disaggregation.md)
- [End-to-End Metrics](../observability/end-to-end-metrics.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.disaggregation.multistage`（`knowledge/generic/mechanisms/disaggregation/multistage-serving.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合，限定为扩散/多模态分离实现）。
