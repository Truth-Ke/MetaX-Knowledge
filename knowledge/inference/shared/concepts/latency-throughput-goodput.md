---
type: Concept
title: Latency, Throughput, Goodput
description: 延迟、吞吐与 goodput 的定义、Little 定律与排队关系、goodput 拐点机制，以及 SGLang v0522 计时/压测指标的源码边界（指出该固定提交无独立 goodput.py）。
tags:
- task.validation
- topic.performance
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-stats
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/observability/req_time_stats.py#L229-L275
  locator: python/sglang/srt/observability/req_time_stats.py#L229-L275
  role: primary
- key: sglang-tpot
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/observability/req_time_stats.py#L485-L501
  locator: python/sglang/srt/observability/req_time_stats.py#L485-L501
  role: primary
- key: sglang-bench
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/benchmark/serving.py#L100-L125
  locator: python/sglang/benchmark/serving.py#L100-L125
  role: primary
- key: sglang-metrics
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/observability/metrics_collector.py#L354-L408
  locator: python/sglang/srt/observability/metrics_collector.py#L354-L408
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/fundamentals.py
  role: evidence
  locator: latency_throughput_goodput
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/concepts/latency-throughput-goodput.md
  locator: knowledge/generic/concepts/latency-throughput-goodput.md
  role: reference
aliases:
- mechanism.fundamentals.latency-throughput
- TTFT
- TPOT
- ITL
- goodput
- SLO attainment
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: ltg-definitions
  kind: doc
  section: 定义与第一性原理
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: latency_throughput_goodput
  note: TTFT/TPOT/E2EL/goodput/attainment 定义及排队与批处理拐点关系；示例由脚本断言。
- id: ltg-sglang-instrumentation
  kind: code
  section: SGLang 源码与固定版本边界（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-stats
  - sglang-tpot
  - sglang-bench
  - sglang-metrics
  locator: req_time_stats.py:485-501; serving.py:100-125,1049; metrics_collector.py:354-408
  note: 固定提交含逐请求计时、压测字段与运行中/排队/吞吐 Gauge；无 goodput.py。
- id: ltg-goodput-boundary
  kind: declaration
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: latency_throughput_goodput
  note: goodput 必须绑定显式 SLO 与失败口径；单 token TPOT 为空；平均与尾部分离报告。
---
## 问题与边界

基准里 tokens/s 变高，用户却感到首 token 更晚、流式输出成块；或平均 TPOT 改善而 p99 端到端延迟回退。延迟（TTFT/TPOT/ITL/E2EL）、吞吐（请求或 token 速率）与 goodput（满足全部 SLO 的请求速率）是不同目标，同一优化可能提升其一而恶化另一。本卡定义指标、推导排队关系并给出 SLO 拐点边界；不声称任何具体实测数值。

## 定义与第一性原理

对单请求（\(n_{out}\) 为输出 token 数，\(n_{out}>1\) 时）：

\[
TTFT=t_{first}-t_{arrival},\quad E2EL=t_{last}-t_{arrival},\quad TPOT=\frac{E2EL-TTFT}{n_{out}-1},\quad ITL_i=t_i-t_{i-1}
\]

单 token 输出时 TPOT 按定义无解码间隔，应报告为空/未定义而不是 0 后混入均值。聚合指标：

\[
R_{req}=\frac{N_{done}}{T},\quad R_{tok}=\frac{\sum n_{out}}{T},\quad Goodput=\frac{N_{good}}{T},\quad Attainment=\frac{N_{good}}{N_{sent}}
\]

其中 \(N_{good}\) 要求请求同时满足所有配置的 SLO（例如 TTFT、TPOT、E2EL 阈值）。注意 `Attainment` 的分母包含失败/被拒请求，而 goodput 的分母是时间；两者不能互换。

**排队关系**：固定服务率 \(\mu\) 与到达率 \(\lambda\) 下，利用率 \(\rho=\lambda/\mu\)；在简化 M/M/1 近似中等待时间 \(W_q=\rho/[\mu(1-\rho)]\)。当 \(\rho\to1\) 时等待项非线性上升；因此吞吐接近饱和前，排队已经把 TTFT 推高。Little 定律 \(L=\lambda W\) 说明同样的并发上限在更高延迟下能承载的速率更低。

**批处理与 goodput 拐点**：若批次 \(B\)、步时间 \(t_{step}\)，输出吞吐约 \(B/t_{step}\)。增大 \(B\) 会摊薄权重读取成本，但当 KV 带宽或计算成为瓶颈时 \(t_{step}\) 随 \(B\) 增长，吞吐平台化；若 SLO 约束 TPOT（每步时间），超过 SLO 的批次只增加吞吐、不增加 goodput：

\[
Goodput \le \min\!\left(\frac{B}{t_{step}},\ \text{capacity at SLO}\right)
\]

## 数值算例

- 请求 A：TTFT=0.4 s，TPOT=25 ms，输出 101 token → \(E2EL=0.4+100\times0.025=2.9\) s，\(TPOT=(2.9-0.4)/100=25\) ms。
- 10 s 窗口发出 100 个请求，其中 92 个满足全部 SLO → 吞吐 10 req/s，goodput 9.2 req/s，SLO attainment 0.92；若把 goodput 误写成 9.2% 或把 attainment 当 goodput 都会误导容量规划。
- 批次拐点：\(B=4,t=8\) ms 得 500 tok/s；\(B=8,t=10\) ms 得 800 tok/s；\(B=16,t=20\) ms 仍为 800 tok/s 但 TPOT 翻倍。若 SLO 为 TPOT≤10 ms，只有前两组合格，goodput 上限为 800 tok/s，增加批到 16 不会提升 goodput。
- 到达 600 tok/s、服务率 800 tok/s → \(\rho=0.75\)，简化模型单 token 排队 \(W_q=0.75/(800\times0.25)=3.75\) ms；另由 Little 定律 8 req/s×0.15 s=1.2 在途请求。

以上由 `fundamentals.py::latency_throughput_goodput` 断言核对。

## 指标机制与报告纪律

- **分布优先**：同时报告 TTFT、TPOT/ITL 与 E2EL 的 p50/p90/p95/p99，并注明并发、到达模式（开环/闭环）、输入/输出长度分布与统计窗口。
- **同条件比较**：闭环压测与开环生产 trace 的排队行为不同；goodput 数字若没有 SLO 阈值、到达率与超时/失败口径，不可直接横比。
- **失败计入 attainment**：客户端超时、连接错误与服务端拒绝会拉低 attainment；只统计成功请求会高估 SLO 达成率。
- **不要用单一 mean 掩尾**：长提示、抢占重算、缓存 miss 往往只影响尾部分布。

## SGLang 源码与固定版本边界（v0522）

在固定提交 `dab23465` 中：

- `ReqTimeStatsBase` 与 E2E/TPOT 计算：`python/sglang/srt/observability/req_time_stats.py:229-275`、`python/sglang/srt/observability/req_time_stats.py:485-501`；`get_time_per_output_token` 在 `completion_tokens<=1` 时返回 `None`，`get_decode_throughput` 对 `None` 同样返回 `None`，避免把无解码输出伪造成 0 或无穷大。
- 压测结果结构 `RequestFuncOutput` 记录 `latency`、`ttft`、`tpot`、`itl`、`prompt_len`、`output_len` 等：`python/sglang/benchmark/serving.py:100-125`；统计结果字段（mean/median/p50/p90/p95/p99 等）见 `python/sglang/benchmark/serving.py:1049` 起。
- 运行时监控导出 `num_running_reqs`、`num_queue_reqs`、`gen_throughput`、token 使用量等 Gauge：`python/sglang/srt/observability/metrics_collector.py:354-408`。

**证据边界**：旧 Wiki 草稿引用的 `python/sglang/benchmark/goodput.py` 在固定提交 `dab23465` 的树中不存在（全树检索无 goodput/SLO 实现，仅多模态生成基准另含 SLO attainment 字段）；因此本卡不把旧引用当作源码证据。standard serving 压测只提供逐请求计时字段与分位数输出，goodput 需按上述定义在结果上计算。vLLM 侧指标行号未在本地固定源码核验，不纳入证据。

## 失效模式与反例

- **吞吐升、goodput 降**：批次增大把 TPOT 推过 SLO；应降低并发或给预填充/解码设优先级，而不是继续加批。
- **TTFT 高、TPOT 正常 vs 反之**：前者看排队、分词、KV 恢复与预填充；后者看解码步的 KV 带宽、通信、调度与反分词。两者不可混为"延迟高"。
- **均值改善、p99 恶化**：优化只覆盖常见短请求，长提示/抢占/缓存未命中路径被牺牲；必须看分位图与按长度分层。
- **把单 token 的 TPOT 记为 0**：会稀释均值；固定源码显式返回 `None`，聚合时应剔除并报告数量。
- **SLO 事后设定或过松**：goodput 会退化为吞吐，失去区分"够快"与"快"的意义。

## 未验证项与限制

本卡不声明任何具体硬件上的 TTFT、TPOT 或 goodput 数值；示例仅为算术推导。M/M/1 是用于说明排队非线性的简化模型，真实服务受批调度、连续批处理与 KV 缓存影响，不能把其公式当作精确预测器。

## 相关概念

- [End-to-End Metrics](observability/end-to-end-metrics.md)
- [Workload Dimensions](observability/workload-dimensions.md)
- [Inference Request Lifecycle](inference-request-lifecycle.md)
- [Prefill vs Decode](prefill-vs-decode.md)
- [SLO-Aware Scheduling](scheduling/slo-aware-scheduling.md)
- [Admission and Backpressure](reliability-capacity/admission-backpressure.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.fundamentals.latency-throughput`（`knowledge/generic/concepts/latency-throughput-goodput.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；正文为新写中文综合，旧引用中不存在于固定树的 goodput.py 已作为限制说明）。
