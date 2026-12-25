---
type: Guide
title: Cambricon MLU590 存储账本、布局与常驻执行模式（6 篇 mlu-* 硬件笔记）
description: 汇总寒武纪 MLU590 的 6 篇 mlu-* 历史笔记：全量归约与原子目标初始化、三维归约降维与非连续布局、NRAM 512 KiB 账本与重新切块、数学库替换误差边界、网格上限与常驻程序、避免重复 JIT/autotune 装饰；全部为 reference_only 历史参考并附离线核对示例。
tags:
- task.design
- task.optimization
- topic.hardware
- topic.memory
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: mlu-atomic-reduce
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/mlu-atomic-reduce.md
  locator: all/cambricon-mlu590/mlu-atomic-reduce.md
  role: reference
- key: mlu-layout
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/mlu-layout.md
  locator: all/cambricon-mlu590/mlu-layout.md
  role: reference
- key: mlu-live-memory
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/mlu-live-memory.md
  locator: all/cambricon-mlu590/mlu-live-memory.md
  role: reference
- key: mlu-math
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/mlu-math.md
  locator: all/cambricon-mlu590/mlu-math.md
  role: reference
- key: mlu-persistent
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/mlu-persistent.md
  locator: all/cambricon-mlu590/mlu-persistent.md
  role: reference
- key: mlu-tuning
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/mlu-tuning.md
  locator: all/cambricon-mlu590/mlu-tuning.md
  role: reference
aliases:
- mlu590-memory-and-execution-patterns
- Cambricon MLU590 memory patterns
- MLU590 NRAM 账本
- MLU590 常驻程序与网格上限
- 寒武纪 MLU590 执行模式
- Cambricon
- MLU590
- MLU
- 寒武纪
platforms:
- cambricon-mlu590
vendor: cambricon
hardware_binding: vendor_specific
claims:
- id: mlu590-atomic-mean
  kind: doc
  section: mean 全量归约与原子目标初始化
  scope:
    platforms:
    - cambricon-mlu590
    vendor: cambricon
  evidence:
  - mlu-atomic-reduce
  note: 块内归约后每块更新同一标量；sum/or 从零开始；每次调优重置目标；mean 按全局有效元素总数除一次；浮点原子加顺序不定，逐位一致需固定树形第二阶段；负值 max 补位用负无穷。
- id: mlu590-layout-reduce
  kind: doc
  section: sum 三维归约降维与非连续布局
  scope:
    platforms:
    - cambricon-mlu590
    vendor: cambricon
  evidence:
  - mlu-layout
  note: 连续 [A,B,C] 沿 B 归约输出打平 i，a=i//C、c=i%C，基址 a×B×C+c 跨步 C；转置视图用实际 stride；矩阵乘优先用描述符表达转置。
- id: mlu590-nram-ledger
  kind: doc
  section: NRAM 账本与重新切块
  scope:
    platforms:
    - cambricon-mlu590
    vendor: cambricon
  evidence:
  - mlu-live-memory
  note: 每核 512 KiB 初筛上限；区分 NRAM/WRAM/共享 SRAM 与 DMA 完成；核算同时存活副本；超预算先缩非归约维再拆归约轴；65536 项 10B/项 655360B 超 524288B。
- id: mlu590-math-boundary
  kind: doc
  section: 数学库替换的误差边界
  scope:
    platforms:
    - cambricon-mlu590
    vendor: cambricon
  evidence:
  - mlu-math
  note: 排除隐式 FP64 与不支持双精度路径；fast_* 按容差核对，ultra 单独评估；除换倒数乘多一次舍入；softmax 测近并列与大负值。
- id: mlu590-grid-persistent
  kind: doc
  section: MLU 网格上限与常驻程序
  scope:
    platforms:
    - cambricon-mlu590
    vendor: cambricon
  evidence:
  - mlu-persistent
  note: 总核数=cluster_num×core_num_per_cluster；按 num_warps 估算并发；单维网格限 65535 与实际块数；常驻循环按实际网格步长、尾部掩码。
- id: mlu590-jit-cache
  kind: doc
  section: 避免重复装饰与失效调优缓存
  scope:
    platforms:
    - cambricon-mlu590
    vendor: cambricon
  evidence:
  - mlu-tuning
  note: 模块层定义 JIT/autotune 一次；按设备/dtype/形状/连续性过滤并排除超 NRAM/网格候选；torch_mlu 注册设备、张量放 mlu、计时前后 torch.mlu.synchronize()；缓存键区分 stride 视图。
gaps:
- 6 篇 mlu-* 为固定快照 47faf935 的 reference_only 历史笔记，未在 MLU590 目标机独立复验，也没有配对基线或实测吞吐。
- NRAM 每核 512 KiB 为初筛上限，运行时可用空间可能更小；BANG C 路径的 NRAM/WRAM/共享 SRAM 实际容量与 DMA 完成语义需在目标工具链复核。
- 各节“离线核对”是标量或小张量示例，用于核对公式与边界，不代表实际 kernel 性能或精度验收。
---
# Cambricon MLU590 存储账本、布局与常驻执行模式（6 篇 mlu-* 硬件笔记）

本卡归纳 MLU590 上手写或迁移算子时反复出现的 6 类硬件/执行约束。内容来自固定快照的 **reference_only 历史笔记**，并按每篇附带的离线核对示例保留公式边界；未在 MLU590 上独立复验，不作性能承诺。

## mean 全量归约与原子目标初始化

- 先在块内归约，再由每块更新同一标量；`sum` 与按位 `or` 从零开始，`mean` 按全局有效元素总数除一次。
- 每次调优/重复运行都要重置原子目标；浮点原子加顺序不固定，若要求逐位一致，应改用固定树形的第二阶段归约。
- 对 `max` 类负值输入，补位必须使用负无穷而不是 0。
- **离线核对**：输入 `[2,2,8]` 分两块，部分和 4 与 8，全局均值应为 4；若先算块均值再平均会得到 5。`max([-7,-2,-inf]) == -2`。

## sum 三维归约降维与非连续布局

- 连续 `[A,B,C]` 沿 `B` 归约时，把输出坐标打平为 `i`：`a=i//C`、`c=i%C`；先求基址 `a×B×C+c`，再按 `C` 跨步遍历 `B`。
- 转置视图必须使用实际 stride；矩阵乘也先判断能否用描述符表达转置，避免全量中间复制。
- **离线核对**：连续整数 0..11、形状 `[2,3,2]` 沿中轴求和得到 `[[6,9],[24,27]]`；误按连续三项相加会得到不同结果。

## NRAM 账本与重新切块

- 以每核 **512 KiB** 作初筛上限，运行时可用空间可能更小；BANG C 路径区分 **NRAM、WRAM、共享 SRAM**，并分别跟踪 DMA 完成。
- 先核算同时存活的输入、输出、精度转换、掩码与流水副本；整轴消除循环若超预算，优先缩非归约维，再拆归约轴并保存部分结果。
- **离线核对**：两份 FP16 输入 + FP32 中间量 + FP16 输出共 10 B/项；65536 项需 655360 B，超过 524288 B；改为 32768 项需 327680 B，仍要扣除临时空间。

## 数学库替换的误差边界

- 先排除隐式 FP64 常量与不支持的双精度路径；要求 FP64 的接口不能静默转 FP32。
- `fast_silu`、`fast_gelu`、`fast_log` 等按容差核对；`ultra` 路径单独评估误差；除法换倒数乘法会增加一次舍入；softmax 重点测试近并列与大负值。
- **离线核对**：FP32 中 `1/3` 先舍入再乘 5，与直接计算 `5/3` 后只舍入一次末位不同；若要求逐位一致应拒绝该替换。

## MLU 网格上限与常驻程序

- 先取运行时 `cluster_num` 与 `core_num_per_cluster` 相乘得到总核数，再按每程序占用的 `num_warps` 估算并发上限。
- 单维网格限制到 **65535** 与实际分块数；无法容纳一个程序时重新选配置；常驻程序以实际网格大小为步长循环，尾部按元素掩码。
- **离线核对**：假设 4 簇 × 每簇 4 核、每程序占 2 核，17 个块只启动 8 个程序；程序 0 处理 0、8、16，所有块恰好出现一次。

## 避免重复装饰与失效调优缓存

- 在模块层定义一次 JIT 与 autotune；配置按设备、输入类型、形状和连续性筛选，先排除超过 NRAM 与网格限制的候选。
- 主机用 `torch_mlu` 注册设备，张量放在 `mlu`，计时前后调用 `torch.mlu.synchronize()`；区分编译、搜索与稳态执行。
- **离线核对**：相同形状 `[32,64]` 的两个视图 stride 分别为 `[64,1]` 与 `[1,32]`；若 kernel 要求最后一维连续，只有前者可命中，缓存键必须区分二者。
