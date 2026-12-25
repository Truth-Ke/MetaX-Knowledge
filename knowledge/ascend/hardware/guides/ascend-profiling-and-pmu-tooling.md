---
type: Guide
title: 昇腾性能归因、msprof 流水指标与算子接口检查（CANN 9.0.0/9.2.0 历史参考）
description: 汇总 Ascend 910B2 性能归因与计时、CANN 9.0.0 msprof 任务/流水指标可见性、算子插件注册到执行的检查顺序、fused_infer_attention_score 新增参数兼容性、分派阈值邻点试验与同步审计召回/误报统计方法及离线核对例；全部为 reference_only 历史资料，未在当前目标机独立复验。
tags:
- task.debugging
- task.validation
- topic.tooling
- topic.performance
- topic.operators
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: ascend-profile
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/ascend-profile.md
  locator: all/ascend-910b2/ascend-profile.md
  role: reference
- key: ascend-task-pmu
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/ascend-task-pmu.md
  locator: all/ascend-910b2/ascend-task-pmu.md
  role: reference
- key: ascend-tooling
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/ascend-tooling.md
  locator: all/ascend/ascend-tooling.md
  role: reference
- key: operator-interface-schemas
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/operator-interface-schemas.md
  locator: all/ascend/operator-interface-schemas.md
  role: reference
- key: shape-threshold-probes
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/shape-threshold-probes.md
  locator: all/ascend/shape-threshold-probes.md
  role: reference
- key: sync-pair-analysis
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/sync-pair-analysis.md
  locator: all/ascend/sync-pair-analysis.md
  role: reference
platforms:
- ascend-910b2
- ascend-910c
vendor: ascend
hardware_binding: vendor_specific
aliases:
- Ascend 910B2
- 910B2
- Ascend 910C
- 昇腾
- msprof
- task-pmu
- aic_mac_ratio
- CANN 9.0.0
- Ascend 性能归因
- fused_infer_attention_score
- 算子插件注册
- 分派阈值
- 形状阈值探针
- 同步审计
- PMU
claims:
- id: timing-and-msprof-metrics
  kind: doc
  section: 910B2 性能归因与 msprof 指标
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - ascend-profile
  - ascend-task-pmu
  note: 性能归因用同步后的设备事件与主机端到端时间交叉检查：先预热编译/绑定/图捕获/内存分配，固定与变形状分开记录；Cube 利用率低查尾波与 L1 供给，Vector 停顿查步长与 UB bank 冲突，标量繁忙查地址除法与串行循环，每次只改一个因素。100 次调用主机 20 ms、设备 8 ms 时，主机串行且其余 12 ms 不变，核耗时减半后总时长 16 ms、端到端仅 1.25×；多流取区间并集。CANN 9.0.0 msprof 的 --task-time=l1 与 --aic-mode=task-based 才给出任务级流水比例，l0/off 可能为 N/A；AI_VECTOR_CORE 看 aiv 指标，AI_CORE 矩阵路径看 aic_mac_ratio 与 Cube 利用率，按任务类型过滤后聚合，主机 ACL 调用单列；10/30 μs 两项 20%/60% 利用率时间加权得 50%，若第二项缺失只能报告首项 20% 且覆盖时长 25%，不能补零。
- id: plugin-interface-and-thresholds
  kind: doc
  section: 算子插件、接口参数与阈值邻点
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - ascend-tooling
  - operator-interface-schemas
  - shape-threshold-probes
  note: 算子插件从能力声明、算子定义、形状推导、tiling、设备实现、构建注册到运行时发现拆开检查；固定插件版本、目标 SoC、工具链与依赖，模板生成后用相同参数重跑排查重复注册与覆盖手写逻辑，静态检查/构建/路径命中/正确性/性能分开验收；例：FP16 一元算子 [2,3] 形状推导保持 [2,3]，未注册 int8 入口拒绝，重复加载两遍同键仅匹配 1 个实现。fused_infer_attention_score 新增可选参数时默认/显式/等形分测；变长注意力最大查询长度与最大 KV 长度独立推导，查询前缀 [0,2,7]→5、KV 前缀 [0,8,9]→8，仅传查询上界 5 时 KV 仍按 8 分配，显式 KV 上界 7 应拒绝或安全重算。分派阈值邻点：inputTopK>512 检查 511/512/513，innerDim<512 检查同三点，numHead<=4095 检查 4094/4095/4096；长度 514 递减向量取前 511/512/513 时短结果必须是长结果前缀；这些阈值只描述实验条件，不是芯片规格。
- id: sync-audit-recall-precision
  kind: doc
  section: 同步审计的召回与误报配对
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - sync-pair-analysis
  note: 文件级召回按“有至少一条候选的缺陷文件”占比；规则命中率分母是已检出缺陷文件；正常文件出现任意候选与出现高严重度候选分别计数；配对判别先去行号，用规则+消息构成签名，按多重集合扣除正确版本已有噪声。缺陷样本 4 个、3 个有告警、2 个命中目标规则 → 召回 3/4、规则命中率 2/3；good=[wait,release]、bad=[wait,wait,release] 差集仍有一次新增 wait。
- id: profiling-history-boundary
  kind: doc
  section: 历史边界与复测条件
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - ascend-profile
  - ascend-task-pmu
  - shape-threshold-probes
  - ascend-tooling
  note: 以上均为固定快照中的历史参考（reference_only）；CANN 9.0.0 的 msprof 采集选项与可见性需在实际目标机与当前 CANN 版本重新核对；阈值表与离线例只用于设计复测点，不构成性能或正确性验收结论。
gaps:
- 6 篇来源均为 reference_only 历史笔记（固定快照 47faf9358036fd01524cb544ad00fd7fec2eb6c1）；msprof 指标可见性对应 CANN 9.0.0，fused_infer_attention_score 参数兼容性例来自接口检查清单，未在当前 CANN 9.2.0/目标 910B2 机复验。
- 计时归因例（host 20 ms / device 8 ms）与利用率加权例只是方法演示，不带真实 Profiler 采集数据。
- 分派阈值邻点表来自具体实验条件，不是芯片规格；只在待测实现存在相同条件时采用，不能跨版本套用。
---
# 昇腾性能归因、msprof 流水指标与算子接口检查（CANN 9.0.0/9.2.0 历史参考）

本卡汇总 6 篇 Ascend 910B2/Ascend 通用工具与检查笔记，覆盖性能归因计时、msprof 流水指标、算子插件注册、接口参数兼容、分派阈值邻点试验与同步审计统计。所有内容为固定提交 `47faf9358036fd01524cb544ad00fd7fec2eb6c1` 的 `reference_only` 历史资料，未在当前目标机独立复验。

## 910B2 性能归因与 msprof 指标

| 主题 | 规则与边界 | 离线核对例 |
|---|---|---|
| 910B2 性能归因和计时 | 用同步后的设备事件与主机端到端时间交叉检查；先预热编译、绑定、图捕获和内存分配，再按固定形状与变形状分开记录。Cube 利用率低查尾波与 L1 供给；Vector 停顿查步长与 UB bank 冲突；标量繁忙查地址除法与串行循环；每项只改一个因素。 | 100 次调用累计主机 20 ms、设备 8 ms；主机串行且其余 12 ms 不变时，核耗时减半后总时长 16 ms，端到端仅 1.25×；多流重叠先求区间并集。 |
| msprof 任务时长与缺失的流水指标 | CANN 9.0.0 采集流程中任务时长与流水计数可见性不同：使用 `--task-time=l1` 与 `--aic-mode=task-based` 获取任务级流水比例；`l0` 或 `off` 时比例可能为 N/A。`AI_VECTOR_CORE` 关注 aiv 指标，`AI_CORE` 的矩阵路径关注 `aic_mac_ratio` 与 Cube 利用率；按任务类型过滤后才聚合，主机 ACL 调用单独列。 | 同类两项持续 10、30 μs，利用率 20%、60%，时间加权得 50%；若第二项读数缺失，只能报告首项 20% 且覆盖时长 25%，不能补零。 |

## 算子插件、接口参数与阈值邻点

| 主题 | 规则与边界 | 离线核对例 |
|---|---|---|
| 算子插件从注册到执行 | 将能力声明、算子定义、形状推导、tiling、设备实现、构建注册和运行时发现拆开检查；固定插件版本、目标 SoC、工具链与依赖。模板生成后用相同参数重跑，排查重复注册与覆盖手写逻辑；把静态检查、构建、路径命中、正确性与性能分开验收；发布说明记录接口变化与回退条件。 | 构造支持 FP16 的一元算子，输入 `[2,3]` 形状推导保持 `[2,3]`；未注册的 int8 在入口拒绝；重复加载两次后同一键仍仅匹配 1 个实现。 |
| `fused_infer_attention_score` 新增参数兼容 | 将新增可选参数的默认路径、显式路径与等价形状分开比较。变长注意力中最大查询长度与最大 KV 长度独立推导，缺一项只补缺项；缓存分块键同时包含布局、设备与长度上界；不信任小于实际值的外部上界。 | 查询前缀 `[0,2,7]`、KV 前缀 `[0,8,9]` → 最大长度 5 与 8；仅传查询上界 5 时 KV 仍须按 8 分配；显式传 KV 上界 7 应拒绝或安全重算。 |
| 分支阈值两侧的连续性检查 | 从输入分派条件提取邻点：`inputTopK > 512` 检查 511、512、513；`innerDim < 512` 检查同三点；`numHead <= 4095` 检查 4094、4095、4096。用于比较相邻实现的形状与结果；分派值只描述这里的实验条件，不是芯片规格。 | 长度 514 的递减整数向量依次选前 511/512/513 项，较短结果必须是较长结果的前缀；分别核对 `k>512` 与 `k<512` 两个方向，防止阈值本身放错分支。 |

## 同步审计的召回与误报配对

- 文件级召回按“有至少一条候选的缺陷文件”占比；规则命中率的分母是已检出的缺陷文件；正常文件出现任意候选与出现高严重度候选分别计数。
- 配对判别先去掉行号，用规则和消息构成签名，按多重集合扣除正确版本已有的噪声。
- 离线核对：缺陷样本 4 个，其中 3 个有告警、2 个命中目标规则 → 召回 3/4、规则命中率 2/3；正确侧重复签名一次、缺陷侧两次，仍有一次新增（`bad - good == {"wait": 1}`）。

## 历史边界与复测条件

- 本卡为 `reference_only` 历史笔记，msprof 选项与指标可见性需结合 CANN 9.0.0/9.2.0 实际版本核对；性能归因例与利用率加权例只是方法演示，不含真实采集数据。
- 分派阈值邻点表来自具体实现的实验条件，只能在待测实现存在相同分支时复用，不能当作芯片规格或验收阈值；阈值两侧连续性检查应与独立参考输出一起验证。
