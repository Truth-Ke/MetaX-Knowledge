---
type: Concept
title: Expert Load Balance
description: 专家负载均衡：逻辑/物理专家映射、冗余副本、EPLB 分块重排与阈值触发、记录窗口约束；SGLang v0522 ExpertLocationMetadata、EPLBManager、ExpertLocationUpdater 与参数源码定位。
tags:
- task.design
- topic.parallelism
- task.optimization
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-eplb-meta
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/eplb/expert_location.py#L63-L110
  locator: python/sglang/srt/eplb/expert_location.py#L63-L110
  role: primary
- key: sglang-eplb-dispatch-map
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/eplb/expert_location.py#L612-L744
  locator: python/sglang/srt/eplb/expert_location.py#L612-L744
  role: primary
- key: sglang-eplb-manager
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/eplb/eplb_manager.py#L32-L120
  locator: python/sglang/srt/eplb/eplb_manager.py#L32-L120
  role: primary
- key: sglang-eplb-threshold
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/eplb/eplb_manager.py#L232-L245
  locator: python/sglang/srt/eplb/eplb_manager.py#L232-L245
  role: primary
- key: sglang-eplb-updater
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/eplb/expert_location_updater.py#L38-L78
  locator: python/sglang/srt/eplb/expert_location_updater.py#L38-L78
  role: primary
- key: sglang-eplb-updater-p2p
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/eplb/expert_location_updater.py#L181-L252
  locator: python/sglang/srt/eplb/expert_location_updater.py#L181-L252
  role: primary
- key: sglang-eplb-dispatch-info
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/eplb/expert_location_dispatch.py#L25-L70
  locator: python/sglang/srt/eplb/expert_location_dispatch.py#L25-L70
  role: primary
- key: sglang-eplb-args
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/exec_.py#L856-L888
  locator: python/sglang/srt/arg_groups/fields/exec_.py#L856-L888
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/moe.py
  role: evidence
  locator: expert_load_balance
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/moe/expert-load-balance.md
  locator: knowledge/generic/mechanisms/moe/expert-load-balance.md
  role: reference
aliases:
- mechanism.moe.eplb
- EPLB
- Expert Parallel Load Balancer
- Expert Placement
- 专家负载均衡
- 冗余专家
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: eplb-model
  kind: doc
  section: 第一性原理与模型
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: expert_load_balance
  note: 逻辑/物理专家整除约束、副本分担、利用率与重排窗口模型；算例由脚本断言。
- id: eplb-sglang-mapping
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-eplb-meta
  - sglang-eplb-dispatch-map
  - sglang-eplb-dispatch-info
  locator: expert_location.py:63-110,612-744; expert_location_dispatch.py:25-70
  note: ExpertLocationMetadata 映射、同 GPU/节点优先与公平回退、dispatch info 可定位。
- id: eplb-sglang-manager
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-eplb-manager
  - sglang-eplb-threshold
  - sglang-eplb-updater
  - sglang-eplb-updater-p2p
  - sglang-eplb-args
  locator: eplb_manager.py:32-120,232-245; expert_location_updater.py:38-78,181-252; fields/exec_.py:856-888
  note: EPLBManager 周期/窗口校验/阈值、P2P 权重迁移与参数默认值可定位。
- id: eplb-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: expert_load_balance
  note: 整除/映射校验、窗口覆盖、迁移停顿、副本放置与阈值误用。
---
## 问题与边界

MoE 的专家热度由数据决定且随任务漂移。专家按 EP 固定分片时，热门专家所在 rank 成为长尾，其他 rank 空闲；增加冗余物理专家副本可把同一逻辑专家的路由分到多个 rank，但副本占用显存和权重迁移带宽，且映射必须保持每 rank 物理专家数相等。重排需要暂停或分块更新权重，并与记录窗口、阈值及弹性扩缩容协调。本卡给出映射/冗余/利用率模型，并定位 SGLang v0522 EPLB 实现。

## 第一性原理与模型

- **逻辑与物理**：\(E\) 个逻辑专家 + \(R\) 个冗余副本 = \(P=E+R\) 个物理专家，要求 \(P\) 可被 \(EP\) 整除，每 rank 持有 \(P/EP\) 个本地物理专家。`physical_to_logical_map` 将每个物理槽映射到逻辑专家；`logical_to_all_physical_map` 列出每个逻辑专家的所有物理副本及有效数。
- **副本分配**：热门逻辑专家获得多个副本后其负载近似分担到副本；若副本落在不同 rank，则该逻辑专家的最热 rank 负载降低。均匀假设下最优峰值约 \(\lceil \bar L\rceil\)；不均衡的副本放置/路由选择仍会造成偏差。
- **利用率与偏斜**：设逻辑负载 \(L_i\)，不均衡度可用 \(\max_i L_i / \bar L\) 表示。有效利用率（以最热专家为瓶颈）\(U=\bar L/\max_i L_i\)；副本后按每物理专家负载重新计算。理论上有 \(P>E\) 时最大可降峰值至约总负载/P，但数据依赖与调度粒度使实际收益更低。
- **重排周期**：每 `eplb_rebalance_num_iterations` 次前向统计窗口后重排；记录器环形缓冲必须不短于重排间隔，否则覆盖/陈旧数据。若平均利用率高于阈值可跳过重排（阈值范围 [0,1]）。弹性 EP 扩缩容后映射需全局一致广播。

## 数值算例

\(E=16\) 逻辑专家、\(R=4\) 冗余，\(P=20\)，\(EP=4\) 时每 rank 5 个本地物理槽。设负载 \(L=[100,80,20,10,5,\dots,5]\)（12 个 5，总计 270）：无副本时瓶颈 100，平均 16.875，\(U=16.875/100=0.16875\)。给最热 4 个逻辑专家各加 1 副本（副本数 2,2,2,2,1,...），负载变为 50,40,10,5,5,...，瓶颈 50，平均 13.5，\(U=13.5/50=0.27\)（提升约 1.6×）。默认重排间隔 1000 次前向，记录缓冲容量不得超过该间隔。由 `moe.py::expert_load_balance` 断言核对。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- **映射数据结构**：`python/sglang/srt/eplb/expert_location.py:63-110` 的 `ExpertLocationMetadata` 持 `physical_to_logical_map [layers, num_physical_experts]`、`logical_to_all_physical_map [layers, E, X]`、`logical_to_all_physical_map_num_valid`、`ep_size` 与可选 `logical_to_rank_dispatch_physical_map`，并校验各映射维度一致。
- **按 rank 选择副本**：`expert_location.py:612-738` 的 `compute_logical_to_rank_dispatch_physical_map` 遍历层/逻辑专家/rank，`_find_nearest_expert` 优先同 GPU 副本、其次同节点副本，未匹配的 rank 用 `_fair_choices` 带种子随机公平分配；`_fair_choices` 在 :740-744。
- **记录与触发**：`eplb/eplb_manager.py:32-120` 的 `EPLBManager` 校验 `eplb_rebalance_num_iterations >= expert_distribution_recorder_buffer_size`，由 `_entrypoint` 每 N 次前向 yield 后调用 `rebalance()`；`:232-245` 的 `_check_rebalance_needed` 在平均利用率高于阈值时跳过重排；`rebalance()` 在 :99 起，支持弹性状态检查与单 owner 映射计算后广播。
- **权重迁移**：`eplb/expert_location_updater.py:38-78` 的 `ExpertLocationUpdater.update` 按层更新专家权重，`:181-252` 展示临时缓冲创建、P2P isend/irecv 操作、缓冲区到权重的拷贝与日志指标（并提供带 canary 校验路径）。
- **路由期分发信息**：`eplb/expert_location_dispatch.py:25-70` 的 `ExpertLocationDispatchInfo` 携带 `ep_dispatch_algorithm`（static/dynamic/fake/lp）、部分副本映射与物理专家数，供 `select_experts` 阶段选择副本。
- **参数**：`arg_groups/fields/exec_.py:856-888` 定义 `ep_num_redundant_experts`（默认 0）、`ep_dispatch_algorithm`、`init_expert_location`（默认 trivial）、`enable_eplb`（默认 false）、`eplb_algorithm`（默认 auto）、`eplb_rebalance_num_iterations`（默认 1000）、`eplb_rebalance_layers_per_chunk`、`eplb_min_rebalancing_utilization_threshold`（默认 1.0）、记录器模式/缓冲大小等。

## 失效模式与反例

- **副本布局不可整除**：\(P\) 不能被 \(EP\) 整除，或 `init_by_mapping` 提供的映射不满足每 rank 物理槽数一致，启动/校验失败。
- **记录窗口短于重排间隔**：环形缓冲覆盖旧数据或产生陈旧统计；管理器启动时断言拦截。
- **重排过于频繁/层数过大**：权重迁移与同步造成长尾停顿；分块层更新和增大间隔缓解，但过慢又跟不上负载漂移。
- **副本仍集中同 rank**：仅按逻辑数量配副本而不看 rank 放置，热门专家副本落在同 rank 时峰值不降。
- **路由分发算法/映射不一致**：不同 rank 对同一逻辑专家选择不同副本的约束未满足，或 `fake` 模式仅用于基准却被当真实均衡。
- **阈值配置误用**：默认阈值 1.0 下平均利用率不会大于它，因而不会跳过重排；若设为较低值则可能长期跳过重排，热点得不到迁移。
- **未启用记录/训练期动态**：记录器未启动或只做统计不更新映射，负载仍偏斜。

## 未验证项与限制

本卡未运行 EPLB 重排、权重迁移或弹性扩缩容测试；数值例子仅说明映射与副本的算术效果，真实负载、路由分布、网络和迁移耗时未测量。SGLang 支持的具体算法（如 deepseek/elasticity_aware 等）未在本卡展开验证，不构成硬件性能结论。

## 相关概念

- [Router and Expert Selection](router-expert-selection.md)
- [Expert Compute](expert-compute.md)
- [Token Dispatch](token-dispatch.md)
- [MoE Pipeline](moe-pipeline.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.moe.expert-load-balance`（`knowledge/generic/mechanisms/moe/expert-load-balance.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
