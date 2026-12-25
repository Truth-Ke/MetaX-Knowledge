---
type: Guide
title: Hygon DCU HIP 采样归因、时间线关联与 BW1000 赛题复核（BW1000 / BW200）
description: 汇总海光 DCU 的 5 篇历史笔记：BW1000 赛题权重与复核顺序、hipprof 观测范围与时间线归因、HIP 采样与运行时开销、HIP 事件关联键与时钟域、BW200 递推状态复测重置边界；全部为 reference_only 历史参考。
tags:
- task.validation
- task.debugging
- topic.performance
- topic.tooling
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: bw1000-evaluation
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw1000/bw1000-evaluation.md
  locator: all/dcu-bw1000/bw1000-evaluation.md
  role: reference
- key: bw200-profile-coverage
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw200/bw200-profile-coverage.md
  locator: all/dcu-bw200/bw200-profile-coverage.md
  role: reference
- key: hygon-timeline-gdn
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw200/hygon-timeline-gdn.md
  locator: all/dcu-bw200/hygon-timeline-gdn.md
  role: reference
- key: hip-measurement-joins
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu/hip-measurement-joins.md
  locator: all/dcu/hip-measurement-joins.md
  role: reference
- key: hipprof-timeline
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu/hipprof-timeline.md
  locator: all/dcu/hipprof-timeline.md
  role: reference
aliases:
- dcu-hip-profiling-and-bw1000-eval
- Hygon DCU HIP profiling
- DCU hippocrof 时间线
- BW1000 赛题权重
- BW200 递推状态复测
- Hygon
- DCU
- BW1000
- BW200
- gfx936
- hipprof
- BoltOPs
- 海光
platforms:
- dcu-bw1000
- dcu-bw200
vendor: hygon
hardware_binding: vendor_specific
claims:
- id: bw1000-eval-weights
  kind: doc
  section: BW1000 赛题权重与复核顺序
  scope:
    platforms:
    - dcu-bw1000
    - dcu-bw200
    vendor: hygon
  evidence:
  - bw1000-evaluation
  note: KDA/Group GEMM/Grouped MoE 线上权重 40%/30%/30%，线上占总成绩 70%；先判数值后算性能分，错误输出标记无有效性能结果；核心计算不得直接调用未申报厂商算子库。
- id: dcu-hipprof-attribution
  kind: doc
  section: hipprof 观测范围与时间线归因
  scope:
    platforms:
    - dcu-bw1000
    - dcu-bw200
    vendor: hygon
  evidence:
  - bw200-profile-coverage
  - hip-measurement-joins
  note: 区分 HIP API/设备核/传输；高调用次数低核时长先查提交同步；稳态分配查工作区复用；单核占用集中才深入；时间线不能单独证明 bank 冲突/停顿/缓存命中/占用率；关联键含进程/设备/上下文/correlation id；跨设备需时钟域与偏移。
- id: dcu-hip-runtime-overhead
  kind: doc
  section: HIP 采样与运行时开销
  scope:
    platforms:
    - dcu-bw1000
    - dcu-bw200
    vendor: hygon
  evidence:
  - hipprof-timeline
  note: 按进程/设备/流/关联号配对提交与设备事件，报启动次数/总时长/自耗时/区间并集；冷启动分列模块加载/查找/卸载；BW200 批量加载 7.457272s、查找 5.949560s、卸载 1.064055s，5416 次启动 36.785ms（约 6.79μs/次）；复用句柄并预热，主机 API 时间非设备核时间。
- id: bw200-recurrent-state-reset
  kind: doc
  section: BW200 递推状态复测的重置边界
  scope:
    platforms:
    - dcu-bw1000
    - dcu-bw200
    vendor: hygon
  evidence:
  - hygon-timeline-gdn
  note: 区分单步与连续多步；单步从同一状态快照开始，多步两侧同推进；预热会改状态，复测初态需计时前恢复；主机重置与设备更新分列；S'=beta*S+k*(v-k*S) 示例 S=2→4→3。
gaps:
- 5 篇笔记为固定快照 47faf935 的 reference_only 历史总结，未在 BW1000/BW200 目标机独立复验，也没有逐次事件或原始 trace 可重算。
- hipprof 时间线无法单独证明 bank 冲突、指令停顿、缓存命中或占用率；这些假设需额外计数器或实验验证。
- 离线核对中的时长/事件数字为教学示例（含 BW200 一次批量加载/查找/卸载与 5416 次启动 API 的历史汇总），不构成端到端性能或验收结论。
---
# Hygon DCU HIP 采样归因、时间线关联与 BW1000 赛题复核（BW1000 / BW200）

本卡用于海光 DCU 的 HIP 采样判读、时间线归因与 BW1000/BW200 赛题复核。内容来自固定快照的 **reference_only 历史笔记**，强调“观测能支持什么、不能支持什么”的边界；未在目标 DCU 上独立复验。

## BW1000 赛题权重与复核顺序

- **先判数值，再算性能分**：出现错误输出时，先把该项标记为无有效性能结果，禁止把耗时直接代入分数。
- 线上权重：KDA **40%**、Group GEMM **30%**、Grouped MoE **30%**；线上占总成绩 **70%**。
- 通用第三方算法库需要申报；核心计算不得直接调用对应厂商算子库，获准且申报的基线除外。本卡仅保留赛题快照规则。
- **离线核对**：三项归一有效分 90、80、70 → 线上 `0.4×90+0.3×80+0.3×70 = 81`，计入总分 `81×0.7 = 56.7`。

## hipprof 观测范围与时间线归因

- 区分 **HIP API**、**设备核** 与 **传输**；高调用次数且核总时长短时，先检查提交与同步；稳态反复分配时检查工作区复用；设备占用集中于单核时才进一步剖析该核。
- 时间线无法单独证明 bank 冲突、指令停顿、缓存命中或占用率；采样与无采样时间分离报告。
- 关联键使用 **进程、设备、上下文与 correlation id**，同流按时间排序；跨设备必须确认时钟域与偏移。缓存计数器只能支持访存假设，不能单独推导关键路径。
- **离线核对**：100 个 API 调用累计 400 μs、设备活动覆盖 250 μs、其中 200 μs 与主机重叠；若两侧内部不重叠，区间并集为 **450 μs**，不能报 650 μs。进程 1/2 都有编号 7 的操作（各 8/12 μs），只按编号连接产生 4 对，加入进程后只有 2 对；两条时长之和 20 μs，缺时钟对齐不能求跨设备墙钟。

## HIP 采样与运行时开销

- 按进程、设备、流、关联号把提交与设备事件配对，分别报告 **启动次数、总时长、自耗时与区间并集**；模块加载、函数查找与卸载放在冷启动列。
- 一次 BW200 批量调用历史汇总：加载 **7.457272 s**、查找 **5.949560 s**、卸载 **1.064055 s**；**5416** 次启动 API 合计 **36.785 ms**（均摊约 **6.79 μs**）。
- 优先复用句柄、预热后再测；不要把主机 API 时间当作设备核时间。
- **离线核对**：两条流区间 `[0,5)` 与 `[3,8)` ms，累计 10 ms，墙钟覆盖 8 ms；若调用栈还含子区间 `[1,2)`，不能重复加到总时间。

## BW200 递推状态复测的重置边界

- 区分 **单步正确性** 与 **连续更新**：单步对照从同一份状态快照开始；连续多步测试按相同步数推进两侧。
- 预热也会修改状态；若复测需要初态，在计时前恢复。主机重置与设备更新分列记录。
- **离线核对**：一维更新 `S' = beta×S + k×(v − k×S)`，取 `S=2, beta=0.5, k=1, v=5`：第一次后 4，第二次后 3。若候选继承预热状态而参考从初态开始，正确实现也会被判错。
