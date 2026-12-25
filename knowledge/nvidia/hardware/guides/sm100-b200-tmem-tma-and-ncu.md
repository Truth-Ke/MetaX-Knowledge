---
type: Guide
title: NVIDIA B200 SM100 TMEM 分配、TMA 屏障、MMA ownership、CLC 与 NCU 计数（5 篇硬件笔记）
description: 汇总 NVIDIA B200 / SM100 的 5 篇历史硬件笔记：TMEM 128 lane × 512 列、32–512 二次幂列对齐、warp 一致分配释放与 4-warp 回读；TMA 预期字节与代次屏障；tcgen05.mma 单/双 CTA 发射与 warp 管理；持久化调度/尾波/CLC；NCU 指标名与瓶颈假设；全部为 reference_only 历史参考并附离线手算核对。
tags:
- task.design
- task.debugging
- topic.hardware
- topic.architecture
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: b200-ncu-counts
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/nvidia-b200/b200-ncu-counts.md
  locator: all/nvidia-b200/b200-ncu-counts.md
  role: reference
- key: sm100-mma-ownership
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/nvidia-b200/sm100-mma-ownership.md
  locator: all/nvidia-b200/sm100-mma-ownership.md
  role: reference
- key: sm100-tile-claim
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/nvidia-b200/sm100-tile-claim.md
  locator: all/nvidia-b200/sm100-tile-claim.md
  role: reference
- key: sm100-tma-barrier
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/nvidia-b200/sm100-tma-barrier.md
  locator: all/nvidia-b200/sm100-tma-barrier.md
  role: reference
- key: sm100-tmem-columns
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/nvidia-b200/sm100-tmem-columns.md
  locator: all/nvidia-b200/sm100-tmem-columns.md
  role: reference
aliases:
- sm100-b200-tmem-tma-and-ncu
- NVIDIA B200 SM100 TMEM
- SM100 TMA barrier
- SM100 tcgen05 mma ownership
- B200 NCU counts
- NVIDIA
- B200
- Blackwell
- SM100
- TMEM
- NVFP4
- NCU
platforms:
- nvidia-b200
vendor: nvidia
hardware_binding: vendor_specific
claims:
- id: sm100-tmem-columns
  kind: doc
  section: SM100 TMEM 地址、列对齐与回读
  scope:
    platforms:
    - nvidia-b200
    vendor: nvidia
  evidence:
  - sm100-tmem-columns
  note: CTA 可见 TMEM 128 lane×512 列×32 位；地址编码 lane/列不可当普通全局指针；列数 32..512 二次幂；分配释放完整 warp 一致、先共享内存返回地址可见再交接；回读全 lane 需四 warp；退出前释放；离线核对 129→256 列 131072B、513 拆列、cols 序列。
- id: sm100-tma-barrier
  kind: doc
  section: SM100 TMA 预期字节与屏障代次
  scope:
    platforms:
    - nvidia-b200
    vendor: nvidia
  evidence:
  - sm100-tma-barrier
  note: 生产者等槽空、设到达计数与预期字节、发 TMA；消费者等同代到达+传输完成，末次读后归还槽；空闲/就绪独立状态；加深流水核算 SMEM/寄存器/等待；离线核对 [64,32]+[32,64] FP16=8192B、缺 4096B、arrivals/done 条件与两槽相位。
- id: sm100-mma-ownership
  kind: doc
  section: SM100 MMA ownership 与异步矩阵乘迁移
  scope:
    platforms:
    - nvidia-b200
    vendor: nvidia
  evidence:
  - sm100-mma-ownership
  note: Hopper WGMMA 不能原样映射；tcgen05.mma 单 CTA 一线程发射、双 CTA 配对中一线程发射；分配管理双方各完整 warp；同内核 CTA 组参数一致；异步完成后读 TMEM；离线核对 3 段→3 次或重复 6 次、贡献 2+3+4=9 vs 18。
- id: sm100-clc-tile-claim
  kind: doc
  section: 持久化调度、尾波与 CLC
  scope:
    platforms:
    - nvidia-b200
    vendor: nvidia
  evidence:
  - sm100-tile-claim
  note: 静态持久化固定步长；CLC 仅在取消未启动块成功后接管块号；读取消结果前等异步完成；取消失败不复用旧编号；检查每逻辑块恰好一次再测尾波；离线核对 7 任务/3 工作者静态 [0,3,6]/[1,4]/[2,5]，已处理 0..4 且接管 6 时 5 仍运行。
- id: b200-ncu-counts
  kind: doc
  section: B200 NCU 指标名称与瓶颈假设
  scope:
    platforms:
    - nvidia-b200
    vendor: nvidia
  evidence:
  - b200-ncu-counts
  note: 确认设备/范围/启动序号；B200 全局加载先查实际名，区分 smsp__inst_executed_op_global_ld.sum 与 smsp__sass_inst_executed_op_global_ld.sum；不叠加同义字段、缺列保留未知；分列设备时间/访存字节/发射/等待；局部内存增加查寄存器溢出；多遍重放另列；离线核对 8,000,000B/20μs=400GB/s、1000 加载指令缺 lane/type 不可推带宽。
gaps:
- 5 篇笔记为固定快照 47faf935 的 reference_only 历史参考，未在 B200/SM100 目标机独立复验，也没有实测吞吐或验收结论。
- TMEM 128 lane×512 列仅描述 CTA 可见视图；实际分配上限、可用 SMEM/寄存器与 CLC 行为需按目标驱动与编译器复核。
- NCU 指标名（如 smsp__inst_executed_op_global_ld.sum 与 smsp__sass_inst_executed_op_global_ld.sum）需在目标 NCU 版本上查询实际可用名，缺列保留未知。
---
# NVIDIA B200 SM100 TMEM 分配、TMA 屏障、MMA ownership、CLC 与 NCU 计数（5 篇硬件笔记）

本卡整理 NVIDIA B200（SM100）上写 kernel 最易出错的 5 类硬件与计数约束。内容为固定快照的 **reference_only 历史笔记**，每节保留离线手算示例；未在 B200 上独立复验，不作性能承诺。

## SM100 TMEM 地址、列对齐与回读

- SM100 的 CTA 可见 **TMEM 视图为 128 lane × 512 列**，每格 32 位；地址编码 lane 与列，**不能按普通全局指针运算**。
- 列数限制为 **32 至 512 的二次幂**（32、64、128、256、512）；分配与释放由**完整 warp 一致执行**，先让共享内存中的返回地址可见，再交给使用者。
- 回读覆盖全部 128 lane 需协调**四个 warp**；退出前必须释放；重复分配不能要求更多列。
- **离线核对**：128×129 的 32 位累加器在每列正好覆盖 128 行时需向上取整为 **256 列**，占 `128×256×4 = 131072 B`；513 列必须拆分。`cols(1)=32`、`32→32`、`33→64`、`129→256`、`512→512`。

## SM100 TMA 预期字节与屏障代次

- 生产者等待槽位空闲，为本轮设置**到达计数**与**预期传输字节**，发起 TMA；消费者必须同时等到**本代到达**与**传输完成**；消费者最后一次读取结束后再归还槽位。
- 空闲与就绪使用独立状态；增加流水深度时一起核算共享内存、寄存器与等待。
- **离线核对**：同一屏障关联两个 FP16 块 `[64,32]` 与 `[32,64]`，总计 `64×32×2 + 32×64×2 = 8192 B`；只完成一个块时尚缺 4096 B。就绪条件为 `arrivals==1 and done==8192`；两槽交替运行时各槽独立翻转相位：`i=0..3` 的状态为 `(0,0),(1,0),(0,1),(1,1)`。

## SM100 MMA ownership 与异步矩阵乘迁移

- **Hopper WGMMA 的 warpgroup 协同发射不能原样映射到 SM100**。`tcgen05.mma` 的**单 CTA 模式由一个线程发射**；**双 CTA 模式由配对中的一个线程发射**。
- 分配管理仍需**双方各一个完整 warp**，不能把所有操作都放进单线程分支；同一内核的 CTA 组参数必须保持一致；**异步计算完成后才可读 TMEM**。
- 调试生成代码时核对：目标架构、描述符布局、组模式和提交/等待次序。
- **离线核对**：两 CTA 协作处理 3 个 K 分段，若每段只需一条 MMA，总发射 **3 次**；若各 CTA 都发射会变成 **6 次**。每段贡献分别为 2、3、4、初值 0，正确累加得 **9**，重复累加得 **18**。

## 持久化调度、尾波与 CLC

- 静态持久化用固定步长分派逻辑块；动态 **CLC** 只在取消尚未启动的块成功后接管其块号。
- 消费者读取取消结果前等待异步操作完成；取消失败时**不能复用上次成功的编号**；检查每个逻辑块恰好执行一次，再测尾波。
- 分组重排可提高相邻块的 L2 复用，也可能把长任务聚在一起，需同时观察尾波。
- **离线核对**：7 个任务交给 3 个工作者，静态分派为 `[0,3,6]`、`[1,4]`、`[2,5]`；若已处理 0 到 4 且仅接管 6，原任务 5 仍必须运行（三段并集恰为 0..6）。

## B200 NCU 指标名称与瓶颈假设

- 先确认采到正确的设备、范围和启动序号；对 B200 的全局加载计数**先查询实际可用名**，区分 `smsp__inst_executed_op_global_ld.sum` 与 `smsp__sass_inst_executed_op_global_ld.sum`。
- 不能叠加同义字段；缺列保留未知。分别比较设备时间、访存字节、发射与等待；局部内存访问增加时结合寄存器与溢出复查；多遍重放耗时另列。
- **离线核对**：同口径读写总量 8,000,000 B、独立计时 20 μs → `400 GB/s`；若仅有 1000 条加载指令而缺有效 lane 与类型，无法推出该带宽（不能假设每条指令满 lane 或固定访问宽度）。
