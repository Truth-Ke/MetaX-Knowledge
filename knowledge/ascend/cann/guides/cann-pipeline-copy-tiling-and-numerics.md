---
type: Guide
title: CANN 搬运尾部、流水同步、分块键、形状、矩阵、精度、量化、注意力、索引与路由边界（历史参考）
description: 高密度提炼 10 篇 CANN 9.x 指导文档（cann-copy/pipeline/tiling/shape/matrix/numerics/quant/attention/indices/routing）：覆盖 32B 对齐与 65535 块上限、DataCopyPad 尾部、双缓冲与 Set/Wait 配对、tiling key 位域公式 2+(5<<2)=22、广播 [2,0,3]、K 分段矩阵、FP32 求和顺序、FP4/INT4 低位解码、页表与 RoPE 逻辑位置、重复写语义与多卡收发矩阵；全部 reference_only 历史资料。
tags:
- task.design
- task.validation
- topic.operators
- topic.data_movement
- topic.architecture
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: cann-attention
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/cann-attention.md
  locator: all/ascend/cann-attention.md
  role: reference
- key: cann-copy
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/cann-copy.md
  locator: all/ascend/cann-copy.md
  role: reference
- key: cann-indices
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/cann-indices.md
  locator: all/ascend/cann-indices.md
  role: reference
- key: cann-matrix
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/cann-matrix.md
  locator: all/ascend/cann-matrix.md
  role: reference
- key: cann-numerics
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/cann-numerics.md
  locator: all/ascend/cann-numerics.md
  role: reference
- key: cann-pipeline
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/cann-pipeline.md
  locator: all/ascend/cann-pipeline.md
  role: reference
- key: cann-quant
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/cann-quant.md
  locator: all/ascend/cann-quant.md
  role: reference
- key: cann-routing
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/cann-routing.md
  locator: all/ascend/cann-routing.md
  role: reference
- key: cann-shape
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/cann-shape.md
  locator: all/ascend/cann-shape.md
  role: reference
- key: cann-tiling
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/cann-tiling.md
  locator: all/ascend/cann-tiling.md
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
- CANN
- DataCopy
- DataCopyPad
- 流水同步
- SetFlag
- WaitFlag
- SyncAll
- tiling key
- 广播
- Welford
- FP4
- INT4
- E8M0
- 在线 softmax
- page table
- scatter
- AllGather
- MoE dispatch
claims:
- id: copy-and-pipeline
  kind: doc
  section: 数据搬运、对齐与流水同步
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - cann-copy
  - cann-pipeline
  note: 搬运按字节/32B 块/元素区分：DataCopy 需 32B 对齐，尾部用 DataCopyPad（blockLen 字节，上限 65535）；17 个 FP16 数 34 B 经一个 32B 块余 2 B，15 个哨兵 7 须保留。双缓冲需预置 available、每轮 set、结束 drain；事件 ID 按 stage 分配并配对 Set/Wait；SyncAll/跨核 barrier 的 kernel 须 SetScheduleMode(1)，950 要求 Set/Wait 严格一一匹配；生产者 3 块、消费者每 2 块确认时尾部须确认第 3 块。
- id: tiling-shape-matrix
  kind: doc
  section: 分块键、形状与矩阵布局
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - cann-tiling
  - cann-shape
  - cann-matrix
  note: tiling key 按字段顺序/位宽/范围编码，host、模板与设备同检；低位 2 位+3 位字段值 2/5 得 key 2+(5<<2)=22（解码 22&3=2、(22>>2)&7=5，首字段 4 拒绝）；tiling 结构体为 ABI，字段只追加，host/kernel 同版本，SUPPORT_COMPUTE_UNIT 与 SUPPORT_TILING_DIR 等长同序，usedCoreNum=min(CeilDiv(total,tileLen),coreNum)。形状区分缺失/0 维标量/含 0 维张量；[2,0,3] 与 [1,1,3] 广播得 [2,0,3]，[] 为单元素标量；-1/-2/rank0 语义分开。矩阵按逻辑 M/N/K 与转置核对 leading dimension，分段有效 K 各自算，累加器仅首段清零；A=[1,2,3]、B=[1,0,2]/[0,3,0] 的 ABᵀ=[7,6]，K 分 2+1 段为 [1,6]/[6,0]。
- id: numerics-quant-attention
  kind: doc
  section: 归约精度、量化与注意力边界
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - cann-numerics
  - cann-quant
  - cann-attention
  note: 精度以独立高精度参考逐元素检查 atol/rtol，单列 NaN/Inf/负零/空集合，确定性按位比较；FP32 [16777216,1,−16777216] 左到右得 0、先加首尾得 1、精确值 1；ULP 按输出 dtype，matmul 阈值含 K，split-K 按实际块截断，Kahan 在 +Inf 后接有限值得 NaN，SetAtomicAdd 前须清零。量化 4bit 补码低位先读 0x8f→−1/−8，零点 0/scale 0.25→−0.25/−2（整字节 int8 得 −113）；MX scale=ceil(轴/32) pad 偶数填 0、K 64 对齐；E8M0 raw 为 biased exponent（raw−127）；FP8_E4M3FN 与 HIFLOAT8 分支不同。注意力按逻辑位置算页表/RoPE、先滤无效槽再 gather：页表 [3,1] 逻辑 5→物理 5、位置 0→12，有效长度 6 时位置 6 须屏蔽；在线 softmax hm=max(lm,gm)、dm=exp(gm−hm)，哨兵 −inf，softmax_lse 为带 max 平移 logsumexp；cu_seqlens 首 0、末等于长度、严格递增。
- id: indices-and-routing
  kind: doc
  section: 索引、重复写与多卡路由
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - cann-indices
  - cann-routing
  note: 索引先规定越界/负索引/并列/重复写语义，重复写按累加/首写/末写；零向量长 3、索引 [2,0,2]、更新 [3,4,5] → 累加 [4,0,8]、末写 [4,0,5]、首写 [4,0,3]；groupIndex 非递减，负索引先 +=axis_dim，inplace_update 重复索引未定义，Sort/TopK aicore 不支持 double。多卡先冻结 rank→专家映射与每对收发计数，空专家可无数据但集合操作顺序一致；dispatch/combine 的约束、窗口偏移、状态字与通信缓冲区公式双侧一致，HCCL 窗口由算法反推；两卡发送矩阵 [[1,2],[0,3]] 接收矩阵为其转置 [[1,0],[2,3]]、总行数 6。
- id: cann-history-boundary
  kind: doc
  section: 历史边界与复测条件
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - cann-copy
  - cann-pipeline
  - cann-tiling
  - cann-shape
  - cann-matrix
  - cann-numerics
  - cann-quant
  - cann-attention
  - cann-indices
  - cann-routing
  note: 10 篇均为固定快照 47faf9358036fd01524cb544ad00fd7fec2eb6c1 的 reference_only 历史边界资料，跨 A2/A3/A5/950 与多个 CANN 版本；分派阈值与离线例只描述实验条件，不是芯片规格，复用前须在目标芯片与 CANN 版本复核。
gaps:
- 10 篇来源均为固定快照 47faf9358036fd01524cb544ad00fd7fec2eb6c1 中的 reference_only 历史资料，未在当前 Ascend 910B2/910C/CANN 目标机独立复验。
- 文档主体是跨多个实现、多个 CANN 版本/架构的待验证边界清单；条目只在接口与分支条件相符时才可构造反例，不据此推定当前版本存在缺陷。
- 分派阈值邻点表来自实验条件，不是芯片规格；离线核对只重算局部算术例，不代表完整算子正确性或性能验收。
---
# CANN 搬运尾部、流水同步、分块键、形状、矩阵、精度、量化、注意力、索引与路由边界（历史参考）

本卡高密度提炼 10 篇 CANN 9.x 指导文档（cann-copy、cann-pipeline、cann-tiling、cann-shape、cann-matrix、cann-numerics、cann-quant、cann-attention、cann-indices、cann-routing），保留关键硬指标、对齐约束、流水阶段与公式。全部内容为固定提交 `47faf9358036fd01524cb544ad00fd7fec2eb6c1` 的 `reference_only` 历史资料，未在当前目标机独立复验；条目多为跨实现/跨架构的待验证边界，不推定当前版本存在缺陷。

## 数据搬运、对齐与流水同步

- **搬运单位与对齐**：区分以字节、32 B 块或元素计的长度；计算源/目标真实跨度，先处理完整块，尾部用带显式有效长度的搬运（`DataCopyPad`，`blockLen` 按字节；`DataCopy` 要求 32B 对齐）。`DataCopyPad` 单次 blockLen 上限 `MAX_BLOCK_BYTES=65535`，`DATA_COPY_MAX_BLOCK_COUNT == 65535`；`DataCopyParams`（`blockCount`/`blockLen`/`stride` 为 32B 块）与 `DataCopyExtParams` 单位不可混填；`DataCopyPad` 亚 32B 搬运会广播填充，紧凑 dst 需按广播倍数修正。非对齐尾块只搬逻辑字节；输出要按真实长度用 `DataCopyPad`，不能把 pad 段脏值写回；`PaddingMode::Compact` 表示不补齐块大小，下游不得再依赖对齐 stride。
- **分核、尾部与边界**：「大核/小核」按 block 粒度划分：先 32B 向上对齐再除核，余数 block 逐个分给前面的核，避免尾块跨核；两段式（满块+尾块）尾块必须重新 `UpdateMask`，余数为 0 要特判；`rowNum` 为 0 需兜底避免死循环；`DataCopy` 的 `loop1` 只有 1 次时 stride 置 0 防止跳地址越界；多切片写同一输出时首片覆写、后续用 `SetAtomicAdd` 包住 CopyOut，否则后写抹掉先写；跨核 `/2` 或清零范围须两侧同一公式。
- **典型风险**：`DataCopy` 把字节数当元素个数传入造成 4/8 倍越界读；`sizeof(float)` 硬编码在 fp16/bf16 上按 4 字节读 2 字节数据；`DataCopyPadExtParams{isPad=false}` 时忽略右 padding，尾块仍可能越界或错位；`SetAtomicAdd` 后若搬出需 `SetAtomicNone`；`DataCopyPad` 完成即结束不等于写完，跨轮复用前需全管线屏障；`MAX_BLOCK_BYTES=65535` 超限须自行切分。
- **离线核对**：17 个 FP16 数占 34 B；一个完整 32 B 块后只剩 2 B，后接 15 个值为 7 的哨兵，回写后必须全部保留。邻点：`DATA_COPY_MAX_BLOCK_COUNT==65535`（65534/65535/65536 假/真/假）、`stride<=63`（62/63/64）、`strideW<=63`。
- **流水依赖与同步**：把每块的生产、消费、释放按执行单元列出；跨核事件与同核流水屏障分别验证；空块不可跳过其他核仍等待的同步点；核数变化后重算每个等待对应的通知次数。双缓冲必须预置初始 available、每轮重新 set、结尾 drain；事件 ID 按 stage 分配，避免复用同一 ID 使两拍互相等待，`FetchEventID` 每次取新 ID 并在 Wait 后 Release，否则 8 个硬件 event 耗尽。
- **同步配对硬约束**：`SetFlag` 与 `WaitFlag` 必须同一 ID 集合；`SyncAll`/跨核 barrier 的 kernel 必须 `SetScheduleMode(1)`（batch mode，所有核同波启动），且只在真正用到跨核同步的分支打开；A2 上多余的 `CrossCoreSetFlag` 会被 HWTS 兜底清零计数，950 要求 Set/Wait 严格一一匹配，异常分支提前 return、多 stage 复用同一 flagId、循环迭代次数不齐都会挂死；`PipeBarrier<PIPE_FIX>` 只约束 fixpipe 内部顺序，不能替代与 MTE3/跨核同步；同步事件须匹配流水类型（cast 走 Vector 用 `MTE3_V` 而非 `MTE3_S`；标量读 UB 需 `MTE2_S`）。
- **显式同步与自动同步**：固定 event id 复用会死锁或误同步；`--cce-auto-sync=off`/`AUTO_SYNC false` 时所有同步必须显式且成对；`auto_sync global` 是编译器分析插入、`fused` 是开发者保证，不能写反；`mutex(id=)` 在每个 kernel 内必须唯一；确定性多核 scatter 需双向背压与 `PipeBarrier<PIPE_MTE3>` 串行写回；`set_flag` 初始令牌需在 Destroy 等量回收。
- **离线核对**：生产者处理 3 块，消费者每 2 块确认一次；若生产者等待两次确认，消费者必须在尾部单独确认第 3 块，否则最后一次等待不会完成。

## 分块键、形状与矩阵布局

- **tiling key 与 ABI**：按声明的字段顺序、位宽与取值范围编码 tiling key，主机编码、模板实例与设备分派一起检查。tiling 结构体是 host/kernel 共享 ABI：字段只能追加不能插入，改顺序/大小/位宽须两侧同版本重编；`REGISTER_TILING_DATA_CLASS` key、`GET_TILING_DATA_WITH_STRUCT` 类型名、`GET_TPL_TILING_KEY` 参数个数必须一一对应；`ASCENDC_TPL_UI_LIST`/binary json 覆盖全部实际组合；`SUPPORT_COMPUTE_UNIT` 与 `SUPPORT_TILING_DIR` 等长且按位置配对；SIMT/vector 等模式与 `kIsSimt`、kernel 模板、tiling key 同步；`tiling key` 必须编码 `sparse_type`/seqused 存在性、DET 位、quant 模式与 dtype；模板参数必须编译期常量，`if constexpr` 分支集合与 host key 同源。
- **分核与空张量**：`usedCoreNum = min(CeilDiv(total, tileLen), coreNum)` 先按“一核至少一个 tile”限核；`PostTiling` 用 `SetBlockDim(usedCoreNums_ == 0 ? 1 : usedCoreNums_)`（blockDim 不能为 0，tiling data 的 usedCoreNums 保持 0 让 kernel 早退）；空 Tensor 用独立 tilingKey/早返回分支，kernel `Process()` 首行按 `blockLength_ <= 0` 早退；`GetCoreNum()` 在 mix 架构返回 AIC 数；`aicNum=24; aivNum=48;` 硬编码只对 910C 成立；`blockDim` 按 `b`/核数与 AIC:AIV 比例推导；tiling 数组容量 ≥ 最大 rank；尾块计算先判 `kLoopNum_ > 0` 避免负长度。
- **核心公式与阈值**：低位起两个字段各占 2 位和 3 位，值为 2 和 5 → 键值 `2+(5<<2)=22`，解码 `22&3=2`、`(22>>2)&7=5`，首字段值 4 应拒绝。邻点示例：`aicCoreNum_ <= 4`（3/4/5 真/真/假）、`aicNum_ >= 24`（23/24/25 假/真/真）、`aivNum == 33`、`blockSize == 32/128`、`coreNum < 2`、`mBaseSize <= 128/256`、`mBaseSize > 256`、`dBaseSize == 256`、`dBaseSize > 128`、`s2BaseSize == 256`、`tile < 256`、`totalScoreTiles == 2`。
- **空张量、广播与可选参数**：先区分缺失、零维标量与含零维度的张量；广播从尾轴比较，等长或一侧为 1 才合法；空结果也要设置正确形状与类型，在读写与除法前返回。`[2,0,3]` 与 `[1,1,3]` 广播得 `[2,0,3]`、元素总数 0（逐维最大值会错成 `[2,1,3]`）；形状 `[]` 是含 1 个元素的标量。`-1`（未知维）与 `-2`（未知秩）走不同分支，`rank-0`/`[1]` 经 `EnsureNotScalar` 后不可区分（rank-0 归一成 `{1}`）；`SetUnknownRank` 与 `SetDimNum(0)` 语义不同；`GetShapeSize()` 对未知维/溢出可能返回负值，必须先判 `IsUnknownRank` 再取维数；`TensorShape::NumElements()` 失败返回 −1 必须显式拒绝；可选输入用 `GetOptionalInputDesc/GetOptionalInputShape` 并判空；`GetDim(1)`/`GetDim(2)` 在 rank<3 时越界；`IsEmpty()` 早退必须在参数校验之后；`BroadcastInferShape` 后要求广播形状等于 self shape 以防写放大；`InferShape` 与 `InferShapeRange` 是并列契约；`GetStorageShape()` 对 NZ/带 stride 视图含补齐维，不能替代逻辑 shape。
- **阈值邻点（shape）**：`batch != 2/4`、`batch < 16`、`batch <= 8`、`batch >= 16`、`batches > 128`、`dimNum < 2 / == 2 / == 3 / == 4`、`dimSize >= 32`、`rank < 2 / <= 8 / > 8` 等；真表示进入该分支，不是芯片规格。
- **矩阵布局与 Cube 流水**：对照逻辑 M、N、K 与转置标志核对 leading dimension；分段时主循环和尾部各自计算有效 K；累加器只在第一段清零，最后一段再做类型转换与后处理。`MAX_SINGLE_MN_ALIGN32_NUM_256/128` 是单次 MMAD 能覆盖的 M*N 上限，`baseM/baseN` 乘积超限要切分；`m == 1` 时 Mmad 的 m 必须抬到 2（硬件最小 M 单元）；K 用 `nZ`、V 用 `zN`，两者分形方向相反；`transposeX2` 在 AlltoAll 语义下是正确性前提；MX 场景 weight 已是 NZ/`.t()` 不能再被 `ConvertMmType` 转置；SPLIT_K 要求 transposeX 为 true、transposeWeight 为 false、bias 为 nullptr 且 weight 非 `FORMAT_FRACTAL_NZ`；空 token 整段跳过 GMM；fixpipe unitFlag 有第二输出时 `ENABLE_ONLY`/`WITH_FLIP` 需显式覆盖，否则 C0 不翻回导致死等；`aligned` 累加器类型不可被 `ELEMENT_C` 覆盖导致 Split-K 步长按 half 得 inf。离线：`A=[1,2,3]`、B 两行 `[1,0,2]/[0,3,0]`，`ABᵀ=[7,6]`；按 K 分 2+1 段，前段 `[1,6]`、尾段 `[6,0]`。

## 归约精度、量化与注意力边界

- **精度、特殊值与确定性**：以独立高精度路径给出参考，逐元素检查绝对与相对容差；单列 NaN、无穷、负零和空集合策略；确定性测试另按位比较，不可用均值误差替代。ULP 必须按输出 dtype 计算（FP16/BF16 大值在 FP32 下算 ULP 会误拒 1 ULP）；matmul 类验收必须把 K 纳入阈值；split-K 按实际归约块数截断；相对误差底用 `max(1, |expected|)`；`computeNum < 2048` 用 rtol `1/256`，否则 `1/128`；低精度 dtype 用高精度算再回写；`NaN` 任何大小比较均为 false、`Inf` 恒越界；arch22 的 `-0.0` 位模式（fp16/bf16 `0x8000`、fp32 `0x80000000`）会被误判为非零。
- **确定性实现手法**：确定性浮点输出用「整数累加 + 末尾 cast」三阶段，避免浮点 GM 原子加顺序不确定；`SetAtomicAdd` 要求目标 GM 已清零，且在 atomic 写后插 `PipeBarrier<PIPE_MTE3>`；确定性模板需额外 workspace 行缓冲并在 tiling 同步扣减 UB；「严格大于 + isnan」可实现 first-wins/last-NaN-wins；稳定排序希望 NaN 与任何值相等；`isDeterministic_`/DET 位必须贯穿 tiling key 与 kernel。`KahanScalarF32` 在块和先变 +Inf 再与有限值相加时 `(0−Inf)+Inf` 得 NaN 并污染补偿项，需掩码短路；非有限值在补偿链中单独短路；补偿项用 `Compare<EQ>(c,c)` 清除非补偿量并传播真 NaN；方差第二遍以真均值 `mean` 为中心累加平方。
- **离线核对**：FP32 数 `[16777216, 1, −16777216]`：严格从左求和为 0，先加首尾为 1，精确值为 1；若接口要求固定顺序，换树形归约前必须验证差异。
- **低位量化与尺度**：把存储单元、每单元逻辑值数、缩放粒度与舍入顺序分别写出；分组尾部不更换前面各组的尺度；反量化前确认零点在整数域还是实数域应用。4bit 补码按低位先读：`0x8f` 解出 −1 和 −8；零点 0、尺度 0.25 期望 −0.25 和 −2；把整字节直接当 int8 得 −113。FP4 以 `float4_e2m1x2_t` 打包，torch dtype 为 `torch.float4_e2m1fn_x2`；FP8/E8M0 用 uint8 视图；MX scale 形状 = 对应轴长度 / 32 向上取整再 pad 偶数、pad 填 0，`mxscale2Out` 需每两行交织；MX 要求 `dim(k) % 64 == 0`，x2 必须转置（或按具体规则要求 N 为偶数），K 偶数；per-channel 的 scale 字是 `uint64` 编码（fp32 scale 低 13 位被截断、bit46 标记 per-channel）；E8M0 raw 字节是 biased exponent（真实指数 `raw − 127`，用 FP64 `ldexp` 解码）；`scale_alg=2` 仅 FLOAT4_E2M1 且 blocksize 32；`scaleAlg==3` 实际要求 16；`fp8_e4m3fn_t` 与 `hifloat8_t` 是两种不同 8bit 格式，不能共用分支；`dynamic_scales` 在 MX 组为 `FLOAT8_E8M0`、其他组为 `FLOAT`；`RoundMode` 作为模板参数与 TilingKey 组合一一对应。
- **注意力、位置编码与缓存**：先确定 B、S、N、D 和变长输入中的 token 坐标；用有效长度映射逻辑位置，再算页表物理地址；先过滤无效槽，后做 gather；旋转位置编码与掩码按逻辑位置计算。每页 4 项、页表 `[3,1]` 时逻辑位置 5 对应物理 `1×4+1=5`、位置 0 对应 12；有效长度 6 时位置 6 即使已分配也必须屏蔽。在线 softmax 需要全局行 max 更新与 rescale 两步：`hm=max(lm,gm)`、`dm=exp(gm−hm)`，再用 dm 缩放已有 O；哨兵必须用 `-inf` 而非有限大负数（`-2e38` 在 fp32 `exp(x−m)` 会给出非零概率）；`softmax_lse` 定义为 `log Σ exp(S−max)+max`（带 max 平移的未归一化 logsumexp）。`cu_seqlens` 首元素 0、末元素等于张量长度、严格递增；BSND/BNSD 下 `cu_seqlens_q`/`seqused_q` 必须为空；TND 下 `Yblocks` 逐 batch 用 cuSeqLens 计算，cuSeqLen flag 首维需 `bSize+1`；GQA 输出按 query 头 `dimN1` 排布；MXFP8 全量化（FP8_E4M3FN + E8M0 组尺度）要求 `innerPrecise=4` 且不支持 LSE/attenMask/pageAttention；M-RoPE 下 `qQuantMode` 必须 NoQuant、layout 为 TND/TND；RoPE 与 M-RoPE 严格互斥；分核后 `bIdx` 是核内局部下标，取 actualSeqLen 必须用全局 batch 下标。阈值邻点：`headDim == 512`、`numHead <= 4095`（4094/4095/4096）、`s1Size > 16/80/128`、`selected_block_count < 1024/>8192`、`vHeadDim <= 128` 等。

## 索引、重复写与多卡路由

- **索引与重复写**：先规定越界、负索引、并列和重复位置的语义；分块排序保留全局索引；重复写按接口选择累加、首写或末写，不能用无序原子覆盖实现有序语义。离线：长度 3 的零向量、索引 `[2,0,2]`、更新 `[3,4,5]`：累加得 `[4,0,8]`、末写得 `[4,0,5]`、首写得 `[4,0,3]`。`group_list` 是长度 G+1 的 i32 前缀（含前导 0）；`groupIndex` 非递减是硬约束，`group_index` 语义为每组 token 数，正整数且求和等于总行数；负索引统一 `+= axis_dim` 后再做一次 `< total_value_num` 越界检查；`inplace_update` 重复索引结果未定义；越界/负 index 被静默丢弃时与 CPU scatter 语义不同；`SetAtomicAdd` 显著降低 SIMT 性能，只在索引重叠时必须开启；`Sort/TopK` 的 aicore 实现不支持 double，必须落 aicpu；`index == bins` 是合法哨兵，守卫上界写 `<= bins` 而非 `< bins`；`mean` 的 divisor 必须按实际写入元素数统计；重复 dim 必须在 sort 之后 unique；输出行跨距大于有效列数时走 compact 索引写入；
- **阈值邻点（indices）**：`sortDimValue <= 1024 / <= 10000 / <= 100000`、`sortDimValue > 8900`、`topK >= 2`、`topK_num > 512`、`topk > 1024`、`topkCount_ <= 2048`；这些值只描述对应实验条件。
- **多卡路由与集合通信**：先冻结 rank 到专家的映射和每对收发计数，再做压缩传输；每轮清理陈旧偏移；空专家允许无数据，但所有参与者必须遵守相同的集合操作顺序。离线：两卡发送行数矩阵 `[[1,2],[0,3]]`，接收矩阵应为转置 `[[1,0],[2,3]]`，总行数均为 6；把每卡自己的发送向量当接收向量会导致一侧少分配。dispatch/combine 的约束条目必须逐字一致，窗口偏移常量、状态字（dataState/opCnt）、通信缓冲区公式双侧一致；`ReduceScatter` 集合通信数据总量不能超过 `16*256MB`（按 `m*n*sizeof(output_dtype)`）；`MOE_EP_NOTIFY_TOKEN_LIMIT=15000` 决定 dispatch notify 数 `ceil(nmt/15000)`，信息结构体默认值需 ≥1；`HCCL window size` 由算法反推而非 world_size；`argsort` 必须 `kind="stable"`；`axisMaxBS_ = globalBs / epWorldSizeOriginal_`（elastic 改写后仍按原始 world size）；`isLocal=true` 共享专家即使零 token 也进入 kernel 写零/scale；drop 模式+静态量化时 pad 行也必须写 scale（0 或 1）避免反量化 NaN；`combine` 与 `dispatch` 的 `commAlg` 口径相反，引用必须带算子名。
- **阈值邻点（routing）**：`embeddingSize_ > 256`、`epWorldSize < 32 / > 1024`、`expertCount_ < 2`、`gSize < 32 / <= 64 / == 96 / > 64 / > 128 / > 255 / >= 32 / != 128`、`groupCnt > 32`、`groupListDimNum == 2`、`groupListType_ == 2`、`groupNum <= 4 / == 14`、`groupType == 2`、`moeExpertNum == 32`、`quantGroupSize == 32`、`tokenSize <= 256 / <= 512 / > 35000`；用于核对分支选择，不是芯片规格。

## 历史边界与复测条件

- 10 篇来源均为 `reference_only` 历史边界资料（固定快照 `47faf9358036fd01524cb544ad00fd7fec2eb6c1`），覆盖 A2/A3/A5/950 与多个 CANN 版本，未在当前目标机独立复验。
- 分派阈值与离线例只描述实验条件，不是芯片规格；条目是待核对边界，不能外推为当前版本缺陷；复用前在目标芯片与 CANN 版本重新核对接口、对齐、分派与数值语义。
