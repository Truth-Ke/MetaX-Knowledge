---
type: Guide
title: Ascend C、CATLASS、Triton-Ascend 与 HCCL CCU 算子开发边界（CANN 8.0/9.x 历史参考）
description: 汇总 Ascend 910B2/Ascend 通用的 Triton-Ascend 块形状与循环降级、Ascend C 搬运/内存 API 与 host/device tiling、CATLASS 分块求逆与动态布局/DLPack 步长换算、HCCL CCU AllGather 启动参数与 PyPTO 变秩/分块等 8 篇历史笔记及离线核对例；全部为 reference_only，未在当前目标机独立复验。
tags:
- task.implementation
- task.validation
- topic.operators
- topic.data_movement
- topic.compilation
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: ascend-triton-lowering
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/ascend-triton-lowering.md
  locator: all/ascend-910b2/ascend-triton-lowering.md
  role: reference
- key: ref-ascend-c-operator-memory-api
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/ref-ascend-c-operator-memory-api.md
  locator: all/ascend-910b2/ref-ascend-c-operator-memory-api.md
  role: reference
- key: ref-ascend-c-operator-tiling
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/ref-ascend-c-operator-tiling.md
  locator: all/ascend-910b2/ref-ascend-c-operator-tiling.md
  role: reference
- key: catlass-inverse-residual
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/catlass-inverse-residual.md
  locator: all/ascend/catlass-inverse-residual.md
  role: reference
- key: catlass-strides
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/catlass-strides.md
  locator: all/ascend/catlass-strides.md
  role: reference
- key: hccl-ccu-allgather
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/hccl-ccu-allgather.md
  locator: all/ascend/hccl-ccu-allgather.md
  role: reference
- key: pypto-rank
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/pypto-rank.md
  locator: all/ascend/pypto-rank.md
  role: reference
- key: triton-ascend-tail-route
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/triton-ascend-tail-route.md
  locator: all/ascend/triton-ascend-tail-route.md
  role: reference
platforms:
- ascend-910b2
- ascend-910c
vendor: ascend
hardware_binding: vendor_specific
aliases:
- Ascend 910B2
- Ascend 910C
- 昇腾
- Ascend C
- Ascend-C
- CATLASS
- Triton-Ascend
- HCCL
- CCU
- PyPTO
- DataCopy
- TQue
- TQueBind
- TQueSync
- DLPack
- AllGather
- matrix_inverse
- triton-ascend
claims:
- id: triton-ascend-blocks-and-tail
  kind: doc
  section: Triton-Ascend 分块、降级与尾块快路径
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - ascend-triton-lowering
  - triton-ascend-tail-route
  note: 在 910B2 先验证最小可编译块：矩阵块 M/N/K 先试 16 的倍数，int8 的 K 试 32 的倍数，块长为编译期常量；限制 Python 标量索引的后端改用向量掩码与归约，where 条件至少一维张量；动态退出或循环携带多状态的 IR 若无法降级，改为固定次数掩码循环或两遍扫描（[1,2,3] 取索引 1、块长 4 时其余置零求和得 2）。连续切片无尾块快路径仅在起址、stride、长度与所有相关轴同时满足时删除边界判断，离散访问保留安全路径，归约优先考虑改变遍历方向省显式转置；宽度 128 块对长度 255/256/257 需 2/2/3 块，最后有效元素 127/128/1，长度 256 但偏移 1 个 FP16 仍可能违反 16B 对齐。
- id: ascend-c-memory-api-and-tiling
  kind: doc
  section: Ascend C 搬运/内存 API 与 tiling
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - ref-ascend-c-operator-memory-api
  - ref-ascend-c-operator-tiling
  note: Ascend C 向量算子先列 GM 输入、片上临时量、GM 输出三类缓冲区的元素数、dtype、对齐要求与生存期；DataCopy 负责搬运，TQue 在计算阶段间传数据，TQueBind 绑定逻辑位置，TQueSync 显式同步。队列版检查顺序为分配输入→搬入→入队→出队→计算→释放输入→输出入队→出队→搬回→释放，所有分支必须成对入队/出队；队列深度改变后重算片上占用，尾块按有效元素数验证读写边界，禁止把填充区计入结果；API 列表未给出某一型号最佳块长。Host 按形状、dtype、片上容量求每次搬运量与循环次数并传参，Kernel 解析同一布局后按块执行搬入/计算/搬出；先估算同时存活的输入、输出、临时区与双缓冲再决定每块元素数。1D 例 N=1025、B=256 为 4 个整块加 1 个有效元素，N=0 或余数为零跳过尾块，多核还要按各核分片验证偏移与总覆盖。两份资料基于 CANN 8.0.0 快照，迁移前核对版本。
- id: catlass-inverse-and-dlpack-strides
  kind: doc
  section: CATLASS 求逆、动态布局与 DLPack
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - catlass-inverse-residual
  - catlass-strides
  note: CATLASS 批量矩阵求逆按每个矩阵实际步长分配工作区；子块求解后先确认依赖块完成再复用临时空间；对照 A×X 与 X×A 的单位阵残差，单独测试奇异与病态输入；下三角块对角块可逆时左下块为 −D⁻¹CA⁻¹，不能漏负号（A=[[2,0],[3,4]] → 对角 0.5/0.25、左下 −0.375，两方向乘积均为单位阵）。CATLASS DSL 动态布局要区分逻辑维度、步长与首元素字节偏移；DLPack 传递视图时检查设备、类型、所有者寿命与流；张量步长以元素计、byte_offset 以字节计，编译期布局参数不能充当运行期动态值，复制前后检查真实跨度与同步点；FP16 shape=[2,3]、stride=[5,1]、byte_offset=4 时访问 [1,2] 字节偏移为 4+2×(5+2)=18（误把偏移当元素会得 22），地址为 [[4,6,8],[14,16,18]]。
- id: hccl-ccu-and-pypto-rank
  kind: doc
  section: HCCL CCU AllGather 与 PyPTO 变秩
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - hccl-ccu-allgather
  - pypto-rank
  note: AllGather Mesh1D 的 selector 经注册约束、executor 与 TopoMatch 选择模板；CalcRes 确认 kernel 数、channel 对端、die 与 resGroup；注册期 CcuKernelArg 与启动期 uint64_t taskArgs 分开记账，按 LoadArg 顺序核对 FastLaunch 缓存与地址刷新；主机构图与设备动态分支分开，本地 Event 不能替代对端 Notify，16 位 mask 复用前确认上一轮完成。两 rank 各发 [1,2] 与 [3,4] 两侧都得 [1,2,3,4]；第二轮仅交换输入地址预期 [3,4,1,2]，仍读到首轮值先查地址缓存再查通知复用。PyPTO 的 mul/add/sub/div 标量参数直接传 Python 标量避免重复包装；reshape、插入/移除轴与跨函数边界后核对向量 tile 秩和每轴长度；不同矩阵乘使用独立切分参数；合并广播轴前检查变化方向，不能把零步长广播当连续（[2,3] 插中轴→[2,1,3] 广播到 [2,4,3]，步长 [3,1]→[3,0,1]，位置 [1,3,2] 线性偏移 5）。
- id: ascend-c-ccu-history-boundary
  kind: doc
  section: 历史边界与复测条件
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - ref-ascend-c-operator-memory-api
  - ref-ascend-c-operator-tiling
  - hccl-ccu-allgather
  - catlass-strides
  note: 以上为固定快照的历史参考（reference_only），Ascend C 两篇明确标注 CANN 8.0.0 快照边界；HCCL CCU 与 CATLASS 接口随 CANN 版本/芯片架构变化，当前目标机上需按实际版本重新核对 API 与 ABI，离线核对不能替代上机验证。
gaps:
- 8 篇来源均为 reference_only 历史笔记；Ascend C 内存 API 与 tiling 两篇基于 2026-12-17 保存的 CANN 8.0.0 资料，迁移前需核对实际 CANN 版本。
- 未在当前 Ascend 910B2/910C 目标机独立复验；Triton-Ascend 块形状、CATLASS 求逆残差与 HCCL CCU 参数需按实际编译器与 CANN 版本重测。
- 离线核对只重算小规模地址/矩阵算术，不代表设备端性能或完整算子正确性。
---
# Ascend C、CATLASS、Triton-Ascend 与 HCCL CCU 算子开发边界（CANN 8.0/9.x 历史参考）

本卡汇总 8 篇 Ascend 910B2/Ascend 通用的 Ascend C、CATLASS、Triton-Ascend、HCCL CCU 与 PyPTO 历史笔记。全部为固定提交 `47faf9358036fd01524cb544ad00fd7fec2eb6c1` 的 `reference_only` 历史参考，未在当前目标机独立复验；两份 Ascend C 资料明确基于 2026-12-17 保存的 CANN 8.0.0 快照。

## Triton-Ascend 分块、降级与尾块快路径

- **910B2 块形状**：先验证最小可编译块；矩阵块 M/N/K 先试 16 的倍数，int8 的 K 试 32 的倍数；块长使用编译期常量。对限制 Python 标量索引的后端改用向量掩码与归约；`where` 条件用至少一维张量；动态退出或循环携带多状态的 IR 若无法降级，改成固定次数掩码循环或两遍扫描。
- **离线核对**：`[1,2,3]` 选索引 1，块长 4 时前三项有效；其他位置置零再求和应为 2，第 4 项不读；无效项以负无穷参与求和会破坏结果。
- **连续切片与无尾块快路径**：把指针计算、传输量、布局转换、流水重叠和标量开销分开定位；仅当起址、stride、长度与所有相关轴同时满足条件时删除边界判断；离散访问保留安全路径；归约优先检查能否改变遍历方向来省掉显式转置。
- **离线核对**：宽度 128 的块对长度 255/256/257 分别需 2/2/3 块，最后一块有效元素 127/128/1；即使长度 256，偏移 1 个 FP16 元素也可能违反 16 B 对齐（快速判据为 `n>0 && n%128==0 && start%16==0`，且长度 256、start=2 不满足）。

## Ascend C 搬运/内存 API 与 tiling

| 主题 | 规则与边界 | 离线核对例 |
|---|---|---|
| Operator Data Movement and Memory APIs | 做向量算子时先列 GM 输入、片上临时量、GM 输出三种缓冲区，分别记录元素数、数据类型、对齐要求与生存期。`DataCopy` 负责数据搬运，`TQue` 用于计算阶段间传递，`TQueBind` 绑定逻辑位置，`TQueSync` 显式同步。队列版检查顺序：分配输入→搬入→入队→出队→计算→释放输入→输出入队→出队→搬回→释放；所有分支成对入队/出队；队列深度改变后重算片上占用；尾块用有效元素数验证读写边界，禁止把填充区算入结果；API 列表未给出某个型号的最佳块长。 | 快照边界：基于 2026-12-17 保存的 CANN 8.0.0 资料，迁移前核对实际版本。 |
| SIMD Operator Implementation and Tiling | Host 按形状、数据类型与片上容量求每次搬运量与循环次数并传参；Kernel 解析同一布局，按块执行搬入、计算、搬出。先估算所有同时存活的输入、输出、临时区与双缓冲开销，再决定每块元素数。 | 一维核查：某核 N 个元素、块长 B 时整块数 `N//B`、尾长 `N%B`；N=1025、B=256 → 4 个整块加 1 个有效元素；N=0 或余数为零跳过尾块；多核版本还要按各核实际分片验证偏移与总覆盖。快照边界同为 CANN 8.0.0。 |

## CATLASS 求逆、动态布局与 DLPack

| 主题 | 规则与边界 | 离线核对例 |
|---|---|---|
| `matrix_inverse` 分块求逆独立残差 | 批量矩阵求逆按每个矩阵的实际步长分配工作区；子块求解后先确认依赖块完成，再复用临时空间；对照 A×X 与 X×A 的单位矩阵残差，单独测试奇异与病态输入；下三角块矩阵对角块可逆时，左下块为 `−D⁻¹CA⁻¹`，不能漏负号。 | A=[[2,0],[3,4]]：逆对角 0.5、0.25，左下角 −0.375；两个方向乘积都应为单位阵。 |
| CATLASS DSL 动态布局与 DLPack | 区分逻辑维度、步长与首元素字节偏移；以 DLPack 传递视图时检查设备、类型、所有者寿命与流；张量步长以元素计，`byte_offset` 以字节计；编译期布局参数不能充当运行期动态值；复制前后分别检查真实跨度和同步点。 | FP16、shape=[2,3]、stride=[5,1]、byte_offset=4：访问 [1,2] 的字节偏移是 `4+2×(5+2)=18`（把偏移当元素会错误得到 22）；地址表 [[4,6,8],[14,16,18]]。 |

## HCCL CCU AllGather 与 PyPTO 变秩

| 主题 | 规则与边界 | 离线核对例 |
|---|---|---|
| `all_gather` HCCL CCU 资源与启动参数 | AllGather Mesh1D 的 selector 经注册约束、executor 与 TopoMatch 选择模板；CalcRes 确认 kernel 数、channel 对端、die 与 resGroup；注册期 `CcuKernelArg` 与启动期 `uint64_t taskArgs` 分开记账；按 LoadArg 顺序核对 FastLaunch 缓存和地址刷新；主机构图与设备动态分支分开，本地 Event 不能替代对端 Notify；16 位 mask 复用前先确认上一轮完成。 | 两 rank 各发两个整数 [1,2] 与 [3,4]，两侧都应得到 [1,2,3,4]；第二轮仅交换输入地址预期变为 [3,4,1,2]；仍读到首轮值时先检查地址缓存，再查通知复用。 |
| PyPTO 变秩与算子级分块 | `mul/add/sub/div` 的标量参数直接传 Python 标量，避免重复包装；`reshape`、插入/移除轴及跨函数边界后核对向量 tile 的秩与每轴长度；不同矩阵乘使用独立切分参数；合并广播轴前检查变化方向，不能把零步长广播误当连续。 | 输入 [2,3] 插入中轴得 [2,1,3]，广播到 [2,4,3]；原步长 [3,1] 时广播视图可用 [3,0,1]；位置 [1,3,2] 的线性偏移应为 5。 |

## 历史边界与复测条件

- 全部 8 篇来源为 `reference_only` 历史资料，未在当前 Ascend 910B2/910C 目标机独立复验；Ascend C 两篇对应 CANN 8.0.0 快照，CATLASS/HCCL/PyPTO 接口随 CANN 与架构版本变化，复用前必须按实际版本核对。
- 离线核对只重算局部地址、矩阵与切片算术，不代表设备端性能、完整算子正确性或硬件验收结论。
