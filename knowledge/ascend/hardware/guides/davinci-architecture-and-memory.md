---
type: Guide
title: DaVinci 架构、Ascend 910B2 片上容量、UB/工作区生命周期与全局地址边界（CANN 9.0.0–9.2 历史参考）
description: 整理 Ascend 910B2 DaVinci 平台硬指标（24 Cube/48 Vector、1.8 GHz、16×16×16 MAC、HBM 64 GiB、L2 192 MiB、L0A/L0B 64 KiB、L0C 128 KiB、L1 512 KiB、UB 196608 B、L1→L0 512/256 B/cycle、L0C→UB 256 B/cycle）及 cann-memory/cann-address/cann-platform 的 UB 记账、资源寿命、乘法溢出与平台能力/构建边界，含 129 元素 544 B 槽位与 65536×65536 FP16 地址溢出等离线核对；全部 reference_only 历史资料，未在目标机独立复验。
tags:
- task.design
- task.debugging
- topic.hardware
- topic.memory
- topic.architecture
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: davinci-memory
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/davinci-memory.md
  locator: all/ascend-910b2/davinci-memory.md
  role: reference
- key: aog-cross-generation
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/aog-cross-generation.md
  locator: all/ascend/aog-cross-generation.md
  role: reference
- key: cann-address
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/cann-address.md
  locator: all/ascend/cann-address.md
  role: reference
- key: cann-memory
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/cann-memory.md
  locator: all/ascend/cann-memory.md
  role: reference
- key: cann-platform
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/cann-platform.md
  locator: all/ascend/cann-platform.md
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
- Ascend
- DaVinci
- 昇腾
- 达芬奇架构
- UB
- L0A
- L0B
- L0C
- L1
- HBM
- cann-memory
- cann-address
- cann-platform
- workspace
- 溢出
- FixPipe
claims:
- id: davinci-910b2-hardware
  kind: doc
  section: 910B2 硬件规格与理论算力
  scope:
    platforms:
    - ascend-910b2
    vendor: ascend
  evidence:
  - davinci-memory
  note: CANN 9.0.0 平台参数：24 Cube、48 Vector 分离执行，Cube 时钟 1.8 GHz，每次 16×16×16 MAC；HBM 64 GiB、共享 L2 192 MiB；L0A/L0B 各 64 KiB、L0C 128 KiB、L1 512 KiB、UB 196608 B；L1→L0A/L0B 512/256 B/cycle，L0C→UB 256 B/cycle。FixPipe 转换和向量后处理要考虑跨核同步。旧实验把 256 KiB 当 UB 总容量，不能用于此配置。两块 128×128 FP16 输入双缓冲各需 65536 B，恰占各自 L0A/L0B；FP32 输出累加 65536 B；理论算力 24×4096×2×1.8 GHz≈354 TFLOP/s，不能当实测吞吐。
- id: cross-generation-porting
  kind: doc
  section: 跨代移植与基准分层
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - aog-cross-generation
  note: 迁移 arch22 算法到 arch35 先提炼张量合同、可选参数、同步与尾块分支，不机械照搬旧代流水/微指令；登记真实命中的实现，检查 Python 入口是否落到不同变体；先对照独立高精度规格，再在同设备、同流、同输入上测性能；移植实验可从每方案预热 3 次、实测 10 次起步并报告离散程度。离线例：末轴两等半，半宽 63/64/65 → 整宽 126/128/130；左侧 2、右侧 3，逐项乘法均 6；仅中间宽度通过时优先查对齐与分派。
- id: ub-workspace-lifetime
  kind: doc
  section: UB、工作区与临时张量寿命
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - cann-memory
  note: 按真实中间类型、对齐宽度、队列深度记账，先扣常驻空间再算可容纳行数；互斥分支取较大峰值、同时存活相加，主机与内核同单位。硬约束：L0C 1024 对齐（tla.mmad；MxFP8 的 L0A/L0B 1024 由 MmadMxOp::verify 强制）；Mask UB 为 i8/u8 且 origin_shape 静态，N 由字节数/8 反推；Paged KV 容量按 block 数而非 token 数，kvSeqlen 不整除 blockSize 时 totalKvNumtokens≤numBlocks*blockSize 会放过越界；UB 越界编译期不报错；mSize 按 ELE_NUM_PER_BLK 向上取整；epilogue/workspace 字节按 ElementC 计算；workspace 用 aclrtMalloc（torch 缓存分配器会使部分 tile C0 变 ±inf），H2D struct 数组走 g_catlassWorkspaceAllocFromHost；950 需 -DCATLASS_ARCH=3510（否则 fixpipe blockLen 64B/128B 错）；递推状态保持 UB FP32，低精度快照只送下一次 MMAD。离线：129 个 FP32 元素按 32 B 对齐每槽 544 B、双缓冲 1088 B，误用 FP16 宽度只留 576 B、缺 512 B。
- id: multiplication-overflow-address
  kind: doc
  section: 乘法溢出与全局地址
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - cann-address
  note: 先把行号与元素宽度扩展到能容纳最大乘积的类型再乘 stride；先算逻辑元素数再算字节地址，检查负值、零除数、乘加与向设备 API 缩窄的界限。workspace/长度乘法先把最小操作数转 size_t；设备偏移/任务数 uint32 时 host 按 batch*beamSize*numHeads*(D+1) 整体校验；大 k/n 即使 stride 已降级仍可能 blockLen 溢出；gmOffset/nd2nz/gather/scale 偏移先转 uint64_t 再乘加；GetShapeSize 先查 kInvalidDimValue 再查元素数×元素字节溢出；CeilDiv(totalElements, perCoreElements) 与 coreNum 钳制全程 int64 最后才转 int32；exp 前钳位 88；GE 属性一律 int64，必须用 int64_t 读取；格式串 int64 用 %ld、size_t 用 %lu/%zu；负索引转 uint64 会变近 2^64 偏移。离线：行号 65536、步长 65536 个 FP16 元素 → 元素偏移 4294967296、字节偏移 8589934592；先在 uint32 相乘再转 uint64 会写到零地址偏移。
- id: platform-capability-build
  kind: doc
  section: 平台能力、接口与构建
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - cann-platform
  note: 按运行目标和实际后端选能力，不用构建机型号替代；核对注册 dtype 组合、可选参数、输出数、图推导与设备实例，新开关同时测开启/关闭分支。ARCH（codegen 选模板）≠ AICORE_ARCH（编译器架构）；DLPack kDLBool 必须显式进 dtype 映射；寄存器注解须全 lane 有效（256 字节，lane=256//dtype_size）；dtype 列表须在 op def、binary 配置、host 校验、kernel key 四处同步；binary json 的 bin_filename 是内容哈希；IsRegBase 与非 regbase dtype 白名单一致；新 arch 需显式加入平台/融合白名单；SyncAll/跨核同步 kernel 必须 SetScheduleMode(1)（batch mode）；A2 多余 CrossCoreSetFlag 会被 HWTS 清零计数，950 要求 Set/Wait 严格一一匹配，否则挂死；SoC 名与 arch 名不是一一映射（如仅 Ascend910_93 走 A3 分支，其余按 950）；平台全局态在测试 SetUp/TearDown 成对保存恢复。离线：只支持 (FP16,FP16) 与 (BF16,BF16) 时 2×2 笛卡尔积应有 2 合法/2 拒绝，逐参数集合检查会误放混合输入。
- id: davinci-history-boundary
  kind: doc
  section: 历史边界与复测条件
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - davinci-memory
  - aog-cross-generation
  - cann-memory
  - cann-address
  - cann-platform
  note: 以上均为固定快照中的 reference_only 历史资料；910B2 平台参数需按实际 CANN 版本与目标芯片复核，CANN 9.x 各文档中的待验证边界不等于当前版本缺陷，354 TFLOP/s 只是理论峰值而非实测。
gaps:
- 来源为固定快照 47faf9358036fd01524cb544ad00fd7fec2eb6c1 的 reference_only 历史资料；910B2 平台参数记录对应 CANN 9.0.0，其他条目跨越 CANN 9.x/950/arch35 资料，未在当前目标机独立复验。
- cann-memory/cann-address/cann-platform 的条目多为不同实现的待验证边界与代码复核线索，不构成当前 CANN 版本存在缺陷的结论。
- 354 TFLOP/s 为 24×4096×2×1.8 GHz 的理论峰值推算，不是实测吞吐；离线核对仅验证局部算术。
---
# DaVinci 架构、Ascend 910B2 片上容量、UB/工作区生命周期与全局地址边界（CANN 9.0.0–9.2 历史参考）

本卡汇总 5 篇 DaVinci/昇腾硬件与 CANN 内存、地址、平台构建历史资料。全部内容为固定提交 `47faf9358036fd01524cb544ad00fd7fec2eb6c1` 的 `reference_only` 历史参考，未在当前 Ascend 910B2/910C 目标机独立复验；其中 910B2 平台参数记录对应 CANN 9.0.0。

## 910B2 硬件规格与理论算力

| 项目 | 值 / 约束 |
|---|---|
| 计算单元 | 24 Cube、48 Vector，分离执行；Cube 时钟 1.8 GHz，每次 16×16×16 MAC |
| 显存与共享缓存 | HBM 64 GiB；共享 L2 192 MiB |
| 片上存储 | L0A/L0B 各 64 KiB；L0C 128 KiB；L1 512 KiB；UB 196608 B（旧实验把 256 KiB 当 UB 总容量，不能用于此配置） |
| 片上带宽 | L1→L0A/L0B 分别为 512/256 B/cycle；L0C→UB 256 B/cycle |
| 跨核约束 | FixPipe 转换与向量后处理要考虑跨核同步 |

- **离线核对**：两块 FP16 输入 `128×128` 双缓冲各需 65536 B，恰占各自 L0A/L0B；FP32 输出累加占 65536 B；理论算力 `24×4096×2×1.8 GHz≈354 TFLOP/s`，这是理论推算，不能当实测吞吐。

## 跨代移植与基准分层

- 迁移 arch22 算法到 arch35 时先提炼张量合同、可选参数、同步与尾块分支；不要把旧代流水或微指令机械照搬。登记真实命中的实现，检查 Python 入口是否落到不同变体；先对照独立高精度规格，再在同设备、同流、同输入上测性能。移植实验可从每方案预热 3 次、实测 10 次起步，并报告离散程度。
- **离线核对**：末轴分成两个相等半段，半宽 63/64/65 → 整宽 126/128/130；左侧填 2、右侧填 3，若合同为逐项乘法输出全为 6；仅中间宽度通过时优先查对齐与分派。

## UB、工作区与临时张量寿命

**总则**：每段按真实中间类型、对齐宽度、队列深度记账；先扣常驻空间再算可容纳行数；互斥分支按较大峰值预留，同时存活则相加；主机端与内核使用相同单位。UB 越界在编译期不报错，运行期表现为数据覆盖或精度异常，难以定位。

- **对齐与容量硬约束**：L0C 必须 1024 对齐（`tla.mmad` 累加器要求），MxFP8 的 L0A/L0B 1024 由 `MmadMxOp::verify` 单独强制；`byte_alignment` 必须是空间最小对齐的整倍数，首地址与 size 都按它对齐；`mSize` 按 `ELE_NUM_PER_BLK` 向上取整，UB 目标必须按取整后的 M 分配；Mask UB 必须是 i8/u8 且 `origin_shape` 静态，N 由字节数 `N/8` 反推；逻辑 shape 与 allocation capacity 是两件事，不能从 origin shape 反推容量；非对齐路径用 `CeilDiv(originShape)` 算 tile 尺寸，`l1K` 方向例外（沿 stride）；组高与组起点必须是 `L1_TM`(256) 的倍数以保证 `tile_view` 可寻址；b32 选核所需的 tile/UB 预算与 b16 不同，不能直接套用。
- **容量判据风险**：Paged KV 容量判据是 block 数而不是 token 数，`totalKvNumtokens ≤ numBlocks*blockSize` 在 `kvSeqlen` 不整除 `blockSize` 时会放过越界；带 padding 的子块必须按 desc stride 生成地址，不能当连续内存；填充范围按物理单元，前导不完整单元保留原值、尾部可能覆盖逻辑范围外 Padding，分配容量必须覆盖；动态 extent 的 memref 不得用于容量判断；切换 tag 时三处（workspace size、workspace layout、COMPUTE_LENGTH）必须一起改，注释里的枚举列表已过时（缺 NZ）。
- **workspace 与编译/缓存**：workspace 由调用方按 `batch*GetCoreLoops()*effectiveSlices*TILE_AREA` 分配；epilogue/workspace 字节数按 mmad 中间结果类型 `ElementC` 计算，不能假设 fp16；kernel 侧没有静态/运行期校验 `elementSize` 与 `ElementC` 一致，传 half 尺寸会少申请一半 workspace 而越界写；需要 H2D 的 struct 数组用 `g_catlassWorkspaceAllocFromHost(data,size)`（内部 `torch.copy_()`，不能对 torch tensor 内存做 `aclrtMemcpy` H2D，会 segfault）；workspace 用 torch 缓存分配器会让部分 tile 的 C0 变成 ±inf，必须 `aclrtMalloc`；`HAS_BIAS && initC` 时先调无 bias `tileMmad` 再调带 bias 版本会重复累加 L0C；共享 buffer 需要显式 `sync_threads` 屏障；mix kernel 的 ping-pong buffer 索引应由 `loopIdx` 推导而非可变成员；extern op 缓存键必须包含 UB 信息与 include 顺序，variant 选择必须纯静态可判定；在 950 上编译必须显式 `-DCATLASS_ARCH=3510`，否则 fixpipe C2PIPE2GM 的 blockLen 粒度错（64 B vs 128 B）、`CopyL1ToFP` 按 A2 的 128 B datablock 切分；950 的 248 KB 推导在 960 上更宽松，但硬编码 950 容量/上限的逻辑需单独审计。
- **UB 预算与生命周期**：UB 缩减停止条件从 `LEAST_DEAL_NUMBER(1024)` 提高到 `max(1024, 2KB)`（`MIN_UB_TILE_BYTES`）；UB 预算要把 `PopStackBuffer` 的固定栈空间（本处 8 KB）先扣掉再算 `elem_per_loop`；UB 预算要按 `InitBuffer` 真实槽位与每槽对齐复算，并额外校验「整张量装入」对齐后元素数；递推状态始终用 UB 中的 fp32，低精度快照只送给下一次 MMAD，避免把快照舍入误差反馈进递推；运行期 mask 选出的元素按实际字节数追加，调用方必须为全部保留元素预留容量；`TQueBind`/`TBuf + InitBuffer` 是安全基线，重新开启 scalar/tpipe 优化前必须验证寄存器初始化与精度。
- **离线核对**：129 个 FP32 元素按 32 B 对齐后每槽 544 B，双缓冲 1088 B；若错误使用 FP16 宽度，仅留 576 B，缺少 512 B。

## 乘法溢出与全局地址

**总则**：先把行号和元素宽度扩展到能容纳最大乘积的类型，再乘 stride；先算逻辑元素数，再算字节地址；检查负值、零除数、乘加和向设备 API 缩窄时的界限。

- **宽化与校验顺序**：workspace/长度类乘法先把最小操作数转成 `size_t`，避免 `uint32` 中间结果溢出；`static_cast` 放在和式第一个操作数上即可让后续按 64 位运算；`CheckShapeInfo` 用 `gert::Shape::GetShapeSize()` 算 `totalVolume`，先查 `kInvalidDimValue` 再查「元素数×元素字节」溢出；`CeilDiv(totalElements, perCoreElements)` 与 `coreNum` 钳制全程 int64，最后才 `static_cast<int32_t>`；`ge::MulOverflow` 是判断 reshape 维度连乘溢出的标准做法；`exp` 前必须钳位到 88，否则 fp32 溢出成 inf 后一路污染；`EZ0009` 同时用于「负维」和「溢出」两种语义，用户侧无法区分。
- **设备偏移与任务数**：设备侧偏移/任务数用 uint32 时，host 要按 `batch*beamSize*numHeads*(D+1)` 整体校验，不能逐维检查；超大 `k`/`n` 时即使 stride 已降级，仍可能因 `blockLen` 溢出而算错；计算 gmOffsetSparseCount/gmOffsetSparseIdx/maskOffset/indexOffset、nd2nz 长度、gather 长度与 scale 偏移时，先把参与运算的维度量显式转 `uint64_t` 再乘加；行号乘积可能超过 32 位（大 batch×gSize），偏移量必须用 64 位；负数 index 转 `uint64_t` 后变成接近 2^64 的偏移，越界正数则越过 scale/shift 的 R*D 分配。
- **属性/接口与格式化**：GE 属性一律是 int64，`GetAttrPointer<int>` 属类型不匹配（aarch64 上读半寄存器），必须用 `int64_t`；`outputSize = denseShapeRows * sizeVal` 先在 int64 计算再与 `u32SafeLimit` 比较，未防 int64 乘积溢出；`size_t` 配 `%lu`/`%zu`、`int64_t` 配 `%ld`，格式串与实参类型必须成对；`Conver2InIndex(static_cast<uint64_t*>(...), inIndex)` 对 int32 缓冲按 8 字节写会越界；`usedCoreNum` 被 `static_cast<int16_t>` 截断、`endTensorIdx` 用 int16 存张量下标（>32767 溢出）；`if (blockIdx >= coreNum) return;` 提前返回会跳过恢复溢出控制状态，导致同核后续算子静默产出 Inf/NaN。
- **离线核对**：行号 65536、步长 65536 个 FP16 元素，元素偏移 `4294967296`、字节偏移 `8589934592`；先在 uint32 相乘再转 uint64 会写到零地址偏移。

## 平台能力、接口与构建

**总则**：按运行目标和实际后端选择能力，不用构建机型号替代；核对注册 dtype 组合、可选参数、输出数、图推导和设备实例；新开关既要测开启，也要编译关闭分支。

- **构建与架构标识**：`ARCH`（codegen 选模板）与 `AICORE_ARCH`（编译器架构）不是同一参数，不能混用；DLPack 的 `kDLBool` 必须显式加入 dtype 映射表；寄存器注解必须「全 lane 有效（256 字节）」，lane 数=`256 // dtype_size`；被 host 按名字 `<<<>>>` 调起的 kernel 入口必须 `extern "C"`；架构与规格写成 `key=value`；`Fixpipe` 参数 `unitFlag` 的 MM2 K 循环非最后一块取 2、最后一块取 3，否则为 0；`--cce-auto-sync`、`cce-vf-auto-sync` 等显式同步选项要与 kernel 实际同步策略匹配。
- **dtype/接口注册一致性**：dtype 列表必须在 op def、binary 配置、host 校验、kernel key 四处同步；`binary json` 的 `bin_filename` 是内容哈希，必须与编译产物一致，dtype 组合与 OpDef 完全一致；`GET_TPL_TILING_KEY` 字段数与模板声明一致；`IsRegBase` 与非 regbase 分支的 dtype 白名单必须一致；`aclnn` 头注释需区分「acl 接口支持」与「OpDef 实际注册」；新 arch 必须显式加入平台白名单与融合 pass 白名单；`SoC` 名与 `arch` 名不是一一映射（`GetCurNpuArch` 不能 static_cast 互转，仅 `Ascend910_93` 走 A3 分支，其余按 950）；`A2` 的 `ActsULQInputGradVerify` 等图编译 dtype 约束应放在 InferDataType。
- **平台与同步**：kernel 内出现 `SyncAll` 或跨核 barrier 时，tiling 必须 `SetScheduleMode(1)`（batch mode，所有核同波启动），且只在真正需要跨核同步的分支打开；A2 上多余的 `CrossCoreSetFlag` 会被 HWTS 兜底清零计数，950 要求 Set/Wait 严格一一匹配，异常分支提前 return、多 stage 复用同一 flagId、循环迭代次数不齐都会挂死；`__CCE_AICORE__` 分支选择 `DataCopyPad`/普通 `DataCopy` 的 kernel 上 950 必须补 310 分支；平台全局运行态（`SetPlatformNpuArch`、`GetSocVersion()`）在测试 SetUp/TearDown 成对保存恢复；平台参数异常（coreNum/ubSize 为 0）应显式作为拒绝用例。
- **离线核对**：若只支持 `(FP16,FP16)` 与 `(BF16,BF16)` 两种输入，枚举 2×2 笛卡尔积应有 2 个合法、2 个拒绝；逐个检查每个参数是否在集合内会误放混合输入。

## 历史边界与复测条件

- 全部来源为 `reference_only` 历史资料，未在当前目标机独立复验；910B2 硬指标以 CANN 9.0.0 记录为基线，迁移到其他 CANN/架构前必须复核平台参数与接口。
- `cann-memory`/`cann-address`/`cann-platform` 中的条目多为待验证边界与实现复核线索，不推定当前版本存在缺陷；354 TFLOP/s 只是理论峰值；离线核对只重算局部算术，不能替代上机测试。
