---
type: Optimization
title: Ascend 通用算子模式与防错核对（卷积 halo、双缓冲、矩阵分块、在线 softmax、MoE、NMS、量化、TopK、转置）
description: 汇总 14 篇 Ascend 910B2/Ascend 通用算子模式卡片（depthwise_conv_2d halo/膨胀、copy 双缓冲与布局规整、matmul 分段后处理与分块占用、grouped_gemm 专家分组、softmax 在线归一、quant_matmul 分组尺度、rms_norm 归约、strided_slice 分段、transpose 分块、top_k 并列稳定、moe_gating_top_k_softmax、nms 剪枝）及离线核对数值例；全部为 reference_only 历史资料，未在目标机独立复验。
tags:
- task.design
- task.optimization
- topic.operators
- topic.precision
- topic.data_movement
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: card-depthwise-conv-halo-reuse
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/card-depthwise-conv-halo-reuse.md
  locator: all/ascend/card-depthwise-conv-halo-reuse.md
  role: reference
- key: card-double-buffer
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/card-double-buffer.md
  locator: all/ascend/card-double-buffer.md
  role: reference
- key: card-epilogue-fusion
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/card-epilogue-fusion.md
  locator: all/ascend/card-epilogue-fusion.md
  role: reference
- key: card-expert-grouping
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/card-expert-grouping.md
  locator: all/ascend/card-expert-grouping.md
  role: reference
- key: card-layout-regularization
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/card-layout-regularization.md
  locator: all/ascend/card-layout-regularization.md
  role: reference
- key: card-matmul-tiling-occupancy
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/card-matmul-tiling-occupancy.md
  locator: all/ascend/card-matmul-tiling-occupancy.md
  role: reference
- key: card-moe-gating-topk-softmax
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/card-moe-gating-topk-softmax.md
  locator: all/ascend/card-moe-gating-topk-softmax.md
  role: reference
- key: card-nms-pruning-regimes
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/card-nms-pruning-regimes.md
  locator: all/ascend/card-nms-pruning-regimes.md
  role: reference
- key: card-online-softmax
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/card-online-softmax.md
  locator: all/ascend/card-online-softmax.md
  role: reference
- key: card-quantized-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/card-quantized-matmul.md
  locator: all/ascend/card-quantized-matmul.md
  role: reference
- key: card-reduce-normalization
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/card-reduce-normalization.md
  locator: all/ascend/card-reduce-normalization.md
  role: reference
- key: card-strided-slice-run-aggregation
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/card-strided-slice-run-aggregation.md
  locator: all/ascend/card-strided-slice-run-aggregation.md
  role: reference
- key: card-topk-stable-tie-aware
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/card-topk-stable-tie-aware.md
  locator: all/ascend/card-topk-stable-tie-aware.md
  role: reference
- key: card-transpose-tiled
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/card-transpose-tiled.md
  locator: all/ascend/card-transpose-tiled.md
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
- davinci
- 深度可分离卷积
- depthwise_conv_2d
- double buffer
- matmul
- grouped_gemm
- online softmax
- quant_matmul
- rms_norm
- strided_slice
- transpose
- top_k
- moe_gating_top_k_softmax
- nms
claims:
- id: conv-buffer-layout-patterns
  kind: doc
  section: 卷积、双缓冲与布局搬运
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - card-depthwise-conv-halo-reuse
  - card-double-buffer
  - card-layout-regularization
  note: depthwise_conv_2d 的 groups=C 按通道独立累加，连续 T 个输出覆盖输入跨度 (T−1)×stride+(K−1)×dilation+1，先算含 padding 边界再分配 UB，1×1 stride 1 无 halo 收益；单行 [0..6]、权重 [1,1,1]、stride=2、dilation=2 时两次取 0,2,4 与 2,4,6 得 [6,12]。copy 双缓冲把搬入/计算/搬出拆成生产消费，发出异步搬运不等于完成，复用槽前等读者释放并分别核算输入/输出队列深度；[2,3,5] 三块平方延迟搬出应得 [4,9,25]，首项变 25 说明槽 0 过早复用。布局规整区分逻辑 shape、物理 stride 与 storage offset，比较显式规整+连续访问与多次 gather 的端到端耗时；缓冲 [9,1,2,8,3,4,7]、shape=(2,2)、stride=(3,1)、offset=1 规整得 [1,2,3,4]，不得读入 8 或覆盖 7。
- id: matmul-normalization-softmax-patterns
  kind: doc
  section: 矩阵、归一化与在线 Softmax
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - card-matmul-tiling-occupancy
  - card-epilogue-fusion
  - card-reduce-normalization
  - card-online-softmax
  note: matmul 独立输出块数 ceil(M/BM)×ceil(N/BN)，需结合可调度核心数、L0 容量、K 分段归约与末轮利用率选块长，切 K 引入额外 partial 与同步；M=257,N=128,BM=BN=128 为 3 块（末块 1 行），BM=64 为 5 块仍 257 有效行，全 1 输入 K=17 每结果 17。epilogue 融合中 Cube 生成 partial、Vector 最后合并后做 bias/激活/转换，按输出列广播并检查跨核事件；partial −3、2 与 bias=2 应 ReLU(−3+2+2)=1，分段加 bias 后 ReLU 再求和会得 4。rms_norm 在 FP32 累加平方、以有效列数为分母、epsilon 在开方内、最后乘权重并转目标类型，LayerNorm 还须扣均值；[3,4]、weight [1,2]、eps=3.5 分母 sqrt(25/2+3.5)=4、输出 [0.75,2]，填充到 4 列仍按 2 列。在线 softmax 有效块更新 max 并用 exp(old_m−m) 重标旧分母/分子，跳过空块、零值 sink 仍参与 max 与分母；得分 [0,ln2]、值 [3,6] 分两块时第二块把旧分母 1→0.5、分子 1.5+6 得 5，加 sink(0,0) 得 15/4；Triton-Ascend 3.4 + CANN 9.0.0 需检查单循环携带 m/l/acc 的 lowering，失败则拆阶段或整块归约。
- id: moe-nms-quant-topk-patterns
  kind: doc
  section: MoE、NMS、量化与 TopK/切片/转置
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - card-expert-grouping
  - card-moe-gating-topk-softmax
  - card-nms-pruning-regimes
  - card-quantized-matmul
  - card-topk-stable-tie-aware
  - card-strided-slice-run-aggregation
  - card-transpose-tiled
  note: grouped_gemm 按专家计数、前缀和与逆置换分配工作，非空同布局/步长组聚集，热点专家可拆分，填充行不参与输出/路由；route [2,0,2]、值 [3,4,5]、系数 [2,3,4] → 计数 [1,0,2]、偏移 [0,1,1,3]、逆置换 [12,8,20]。moe_gating_top_k_softmax 先固定分母范围、并列次序与索引类型，全量 softmax 后取前 k 与只对入选项 softmax 不同；logits [0,0,0]、k=2 按索引升序打破并列，全量 top 值 [1/3,1/3]，只归一入选值得 [1/2,1/2]。nms 按分数降序、原索引升序贪心抑制，先用坐标区间排除不相交框，高重叠按块生成位掩码；三框分数 3/2/1 相邻 IoU=1/3，阈值 0.3 保留 [0,2]，阈值恰 1/3 且严格大于才抑制时保留全部。quant_matmul 固定有符号编码、半字节次序、零点、缩放轴与累加精度，沿 K 变化的尺度需分组恢复再相加；低位先读、无符号 4bit、字节 [0x32,0xf4]、K=3、零点 1、尺度 [2,2,0.5] 解码 [2,4,1.5] 与全 1 内积得 7.5。top_k 比较键为值降序、原索引升序，块内与块间同一全序；[4,7,7,7,2]、块长 2、k=2 合并得索引 [1,2]（局部索引加块偏移）。strided_slice 按轴长规范化负索引/缺省端点/负步长，只合并物理连续且方向一致的区间；3×4 矩阵 [::2,1:3]=[[1,2],[9,10]] 需两段，末行 [::-1]=[11,10,9,8]。transpose 按输出轴到输入轴的映射生成 stride，只合并在输入输出都连续的轴组；[[0,1,2],[3,4,5]] 置换 [1,0] 得扁平 [0,3,1,4,2,5]，2×2 分块末块仅一列。
- id: generic-pattern-history-boundary
  kind: doc
  section: 历史边界与复测条件
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - card-depthwise-conv-halo-reuse
  - card-online-softmax
  - card-nms-pruning-regimes
  - card-topk-stable-tie-aware
  note: 以上均为 reference_only 历史模式卡片；阈值、分支与收益结论需在目标芯片与软件栈重新验证；离线核对只重算局部算术例，不构成性能或完整算子验收。
gaps:
- 14 篇来源均为固定快照 47faf9358036fd01524cb544ad00fd7fec2eb6c1 中的 reference_only 历史模式卡片，未在当前 Ascend 910B2/910C 目标机独立复验。
- 卡片中的阈值与适用条件来自具体实现/实验，不是芯片规格；离线核对只重算小规模算术例，不代表完整算子或性能验收。
- 在线 softmax 提到 Triton-Ascend 3.4 与 CANN 9.0.0 组合的单循环 lowering 风险，需按实际版本复测。
---
# Ascend 通用算子模式与防错核对（卷积 halo、双缓冲、矩阵分块、在线 softmax、MoE、NMS、量化、TopK、转置）

本卡汇总 14 篇 Ascend 通用算子模式与防错笔记，每条保留核心规则与离线核对数值例。全部内容来自固定提交 `47faf9358036fd01524cb544ad00fd7fec2eb6c1`，为 `reference_only` 历史资料，未在当前 Ascend 910B2/910C 目标机独立复验。

## 卷积、双缓冲与布局搬运

| 模式/算子 | 核心规则与边界 | 离线核对例 |
|---|---|---|
| `depthwise_conv_2d` halo 与膨胀 | groups=C，按通道独立累加；连续 T 个输出覆盖输入跨度 `(T−1)×stride+(K−1)×dilation+1`；先算含 padding 的边界再分配 UB；1×1 且步长 1 时没有 halo 收益；测试 K=1/3/5、步长 1/2、膨胀 1/2/3 与质数通道。 | 单行输入 [0,1,2,3,4,5,6]、权重 [1,1,1]、stride=2、dilation=2、无填充：两次分别取 (0,2,4) 与 (2,4,6)，输出 [6,12]；按连续 3 个输入加载会漏末项。 |
| copy 双缓冲与事件所有权 | 把搬入、计算、搬出拆成生产与消费；发出异步搬运不等于完成；交替使用两个槽前等上一次读者释放；分别核算输入/输出队列深度并尾部排空；只有时间线出现重叠且 UB 不挤占有效 tile 时才保留。 | 输入块 [2,3,5] 依次占槽 0、1、0 并计算平方；延迟首次搬出输出 [4,9,25]；若第一项变 25，检查槽 0 过早复用。 |
| copy 布局规整与补齐成本 | 区分逻辑 shape、物理 stride 与 storage offset；对不能直接连续搬运的行，比较一次显式规整加多次连续访问与多次 gather 的端到端耗时，并计入还原与填充。 | 物理缓冲 [9,1,2,8,3,4,7]，shape=(2,2)、stride=(3,1)、offset=1 → 规整得 [1,2,3,4]；禁止读入 8 或覆盖 7。 |

## 矩阵、归一化与在线 Softmax

| 模式/算子 | 核心规则与边界 | 离线核对例 |
|---|---|---|
| `matmul` 分块与末轮空闲 | 独立输出块数 `ceil(M/BM)×ceil(N/BN)`；结合可调度核心数、L0 容量、K 分段归约和末轮利用率选块长；切 K 引入额外 partial 与同步，不能把更多任务直接当收益。 | M=257,N=128,BM=BN=128 只有 3 块、最后一块 1 行；BM=64 得 5 块、仍 257 有效行；全 1 输入 K=17 时每结果 17。 |
| `matmul` 分段后处理融合 | Cube 生成 partial，Vector 在最后合并后做 bias、激活与类型转换；按输出列广播，检查读写依赖与跨核事件；过早施加非线性改变语义；拆开测量全局写回、同步与转换成本。 | FP32 两分段积 −3、2，bias=2：正确 `ReLU(−3+2+2)=1`；若每段分别加 bias 后 ReLU 再求和得 4。 |
| `rms_norm` 归约顺序与精度 | 先在 FP32 累加平方，用有效列数作分母，epsilon 在开方内，最后乘权重并转回目标类型；大行按块归约，小行尝试一核多行；LayerNorm 还要扣均值，不能复用未中心化二阶矩。 | 输入 [3,4]、权重 [1,2]、eps=3.5：分母 `sqrt(25/2+3.5)=4`，输出 [0.75,2]；填充到 4 列后分母仍按两列。 |
| `softmax` 分块在线归一 | 对有效块计算新最大 m，旧分母与分子乘 `exp(old_m−m)`，再加新块指数和与加权和；初始空块跳过，整行无有效项按接口约定处理；零值 sink 仍参与最大值与分母；Triton-Ascend 3.4 与 CANN 9.0.0 组合需检查单循环同时携带 m、l、acc 的 lowering，失败则拆阶段或整块归约。 | 得分 [0,ln2]、值 [3,6] 分两块：第二块把旧分母 1 缩为 0.5，分子 1.5+6，结果 5；增加得分 0、值 0 的 sink，结果变为 15/4。 |

## MoE、NMS、量化与 TopK/切片/转置

| 模式/算子 | 核心规则与边界 | 离线核对例 |
|---|---|---|
| `grouped_gemm` 专家负载与有效行 | 按专家计数、前缀和与逆置换分配工作；相同布局/步长的非空组聚集，热点专家可拆分；填充行不得参与输出或路由；统计有效行与实际计算行，偏斜与均匀分开测量。 | route [2,0,2]、值 [3,4,5]、系数 [2,3,4]：计数 [1,0,2]、偏移 [0,1,1,3]；逆置换后得 [12,8,20]。 |
| `moe_gating_top_k_softmax` 归一化范围 | 融合路由前先固定分母范围、并列次序和索引类型；全量 softmax 后取前 k 与仅对入选项 softmax 通常不同；长行先做局部最大值与指数和再缩放合并。 | logits=[0,0,0]、k=2，按原索引升序打破并列：全量归一后取值 [1/3,1/3]，只归一入选项得 [1/2,1/2]，索引均为 [0,1]。 |
| `nms` 精确剪枝 | 按分数降序、原索引升序贪心抑制；先用坐标区间排除不相交框；高重叠时按块生成位掩码，只让已保留框抑制后继；明确坐标是否含右端点、阈值用大于还是大于等于。 | 连续坐标框 [0,0,2,1]、[1,0,3,1]、[2,0,4,1] 分数 3、2、1，相邻 IoU=1/3；阈值 0.3 保留 [0,2]；阈值恰 1/3 且严格大于才抑制时保留全部。 |
| `quant_matmul` 分组尺度 | 固定有符号编码、半字节次序、零点、缩放轴和累加精度；尺度沿 K 变化时分组恢复再相加，不可把单个 scale 移到全量归约外；奇数 K 显式屏蔽填充。 | 低位先读、无符号四位、字节 [0x32,0xf4]、K=3、零点 1、前两项 scale=2、第三项 0.5：解码 [2,4,1.5] 与全 1 内积得 7.5。 |
| `top_k` 并列稳定 | 比较键为值降序、原索引升序；块内选择与块间合并使用相同全序，不能在退出局部排序后才修并列；单独规定 NaN 和 k=0 行为。 | 输入 [4,7,7,7,2]、块长 2、k=2：首块保留索引 1，第二块有 2、3；合并输出 [1,2]，局部索引必须加块偏移。 |
| `strided_slice` 连续区间合并 | 先按轴长规范化负索引、缺省端点和负步长；只合并物理地址连续且遍历方向一致的区间；内轴被截短时外轴相邻不保证跨行连续；零步长拒绝。 | 0..11 排成 3×4 矩阵：切片 `[::2,1:3]` 为 [[1,2],[9,10]]（需两段）；末行 `[::-1]` 得 [11,10,9,8]。 |
| `transpose` 任意轴置换分块 | 按输出轴到输入轴的映射生成 stride；只合并在输入和输出都连续的轴组；尾块按实际宽度存储；使用片上转置时单独检查填充后的跨度与访存冲突。 | 2×3 矩阵 [[0,1,2],[3,4,5]] 置换 [1,0] 输出扁平 [0,3,1,4,2,5]；2×2 分块时末块仅一列。 |

## 历史边界与复测条件

- 14 篇来源均为 `reference_only` 历史模式卡片，未在当前目标芯片独立复验；阈值、分支条件与性能收益需在目标芯片与 CANN/框架版本重新测量。
- 离线核对只重算局部算术例，不代表完整算子正确性或性能验收；NMS 阈值边界（含/不含端点）与 TopK 并列顺序须在接口契约中显式固定。
