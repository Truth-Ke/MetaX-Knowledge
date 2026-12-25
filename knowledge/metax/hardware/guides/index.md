# 硬件与执行模型指南

<!-- BEGIN MANAGED NAVIGATION -->
本页先区分芯片代际与型号/target，再沿共用执行模型、存储层次、矩阵/dtype 理解硬件，随后查看 GEMM 硬件预算算例、约束速查、验收门限与冲突登记，再进入多卡互联、安装布局、宿主机性能与 mx-* 工具，最后定位编译器目标与 C600-U 软件边界。

> 状态（含子目录）：稳定版（stable）25 张 · 草稿（draft）5 张 · 已废弃（deprecated）0 张。

## 主题导航

### 芯片档案与型号查找

#### 稳定版（stable）
- [MetaX C500 (MXC500) hardware profile](c500.md)
- [MetaX C550 (MXC550) product profile](c550.md)
- [MetaX hardware model lookup: C500 / C550 / C600-U names, targets, device strings and AP reporting](metax-hardware-model-lookup.md)

### 总览、约束速查与 SKU/target 差异

#### 稳定版（stable）
- [MetaX 硬件总览与支持矩阵（源仓可证的 SKU、target 线索、阈值与冲突）](metax-hardware-overview-and-support-matrix.md)
- [C500 约束速查表：资源归属、issue slots、bank/GVM/BSM、对齐、occupancy、寄存器与反例](c500-constraints-cheatsheet.md)
- [MetaX SKU、target 线索与阈值差异（源仓可证范围，区分配置/注释/实测）](metax-sku-target-and-threshold-differences.md)

### 执行模型、向量单元、存储层次与矩阵计算

#### 稳定版（stable）
- [MACA execution model: AP, PEU, VPG, wave and issue slots](maca-execution-model.md)
- [C500 向量/矩阵执行单元画像：AP 内 STE/MTE/MMA、PEU 的 VPG 组成、5 发射槽与线程吞吐](c500-vector-unit.md)
- [MACA memory hierarchy: registers, shared, L1, L2 and HBM](memory-hierarchy.md)
- [MACA matrix compute: MMA units, shapes and operand layouts](matrix-compute.md)

### GEMM 硬件预算与 mcTlass 桥接

#### 稳定版（stable）
- [C500 GEMM hardware envelope: static shared/stage accounting and mcTlass bridge](c500-gemm-hardware-envelope.md)

### 验收门限、观测方法论与冲突登记

#### 稳定版（stable）
- [MetaX 硬件验收阈值：OPS/PCIe、XCORE 压测功耗与热点、MCCL 的配置门限与判定规则](metax-hardware-acceptance-thresholds.md)
- [C500 源仓参考值、微基准缺陷历史与复测边界（不把文档表当实测）](c500-measured-observations-and-methodology.md)
- [MetaX 硬件冲突登记与验证计划：频率/带宽/shared/寄存器/AP/MMA 顺序/空 stub 与最小核对办法](hardware-conflict-register-and-verification-plan.md)

### 编译目标与 C600-U 软件证据

#### 稳定版（stable）
- [MACA compiler targets: mxcc, __MACA_ARCH__ and xcore device images](compiler-targets.md)
- [MetaX C600-U software evidence: device-name gate, build target set and AP reporting](c600u-software-evidence.md)

#### 草稿（draft）
- [MACA 跨芯片架构约束、宏/镜像分派与 104 AP 调度基线](cross-chip-arch-constraints-and-macro-dispatch.md)

### 多卡互联、网络与 RDMA 检查

#### 稳定版（stable）
- [多卡互联与验收阈值：MetaXLink 拓扑、PCIe/P2P 基准与 MCCL busbw](interconnect-p2p-mccl.md)
- [NIC/RDMA 只读观测与双节点吞吐检查：NIC 家族、ibstat/GID、RoCE 参数与 ib_write_bw](network-rdma-observation-checks.md)

### 安装布局、宿主机性能与功耗包络

#### 稳定版（stable）
- [MACA SDK 与驱动安装布局、设备节点与就绪校验清单](maca-sdk-driver-install-layout.md)
- [宿主机性能预设、PCIe ACS/IOMMU 与 GPU 功耗/温度验收包络](server-perf-env-and-power-envelope.md)

### mx-* 工具、验收与可观测性

#### 稳定版（stable）
- [mx-smi 命令参考：查询族、输出字段语义、写操作风险分层与固件回滚](mx-smi-command-reference.md)
- [mxvs 验收测试套件命令面：PCIe/eye/显存/MetaXLink/P2P/ops/stress/om 的参数、默认值与约束](mxvs-acceptance-test-suite.md)
- [mx-diagease 命令参考：诊断模块、默认配置、监控异常文本、无驱动检查与日志解析](mx-diagease-command-reference.md)
- [mx-report 命令参考：日志导出/级别/模块位图、envinfo 采集与对比、die/pid 选项](mx-report-command-reference.md)
- [mx-exporter GPU 指标：/metrics 端点、mx_ 指标名与部署位置](mx-exporter-metrics.md)

### 微基准方法与采样口径（draft）

#### 草稿（draft）
- [gpuBenchmark 与 maca-samples 微基准方法论：C500 标定常数、计时口径与样例惯用法](gpubenchmark-and-maca-samples-microbench-methodology.md)
- [gpuBenchmark 计算与算子内核审计：FFT1D_512、gemmEx/testBlas、cyclic matrixMulti 与 Op attention/cooling/cross/layout/zeropoint](gpubenchmark-compute-fft-gemm-and-op-kernels.md)

### C550 DPC 调度、空 CTA 与 Ragged Grid（draft）

#### 草稿（draft）
- [C550 8-DPC mod-8 稀疏活性、空 CTA 成本与 ragged grid 几何](c550-dpc-scheduling-empty-cta-and-ragged-grid.md)

### 跨代芯片迁移清单（C500/C550→C600-U，draft）

#### 草稿（draft）
- [C500/C550 → C600U 跨芯片移植清单：硬件差异、编译目标、分派门禁与算子 Default 切换](c500-c550-to-c600u-cross-chip-porting-checklist.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [MetaX C500 (MXC500) hardware profile](c500.md) — MetaX C500（MXC500）硬件画像：2026-11-30 运行时记录、微架构来源结论与推断值，逐项区分标称/推导/历史观测/工具口径（1125 vs 955 MHz、HBM 1843.2 vs 1558 GB/s、shared 64 KiB 归属），并注明 C550 继承边界与 GEMM 预算入口。 (`metax/hardware/guides/c500`, stable)
- [C500/C550 → C600U 跨芯片移植清单：硬件差异、编译目标、分派门禁与算子 Default 切换](c500-c550-to-c600u-cross-chip-porting-checklist.md) — 固定源码驱动的跨芯片移植清单：C500/C550 与 C600U 的 warp/shuffle/AP/SMEM/寄存器/L2 差异（含 C600U AP 32 vs 64/mpc 28 内部冲突）；CMake 四目标 xcore1000/1008/1500/1600 与 C600-U target 未决；设备名与 ISA 探测门禁；chunk delta、sigmoid gating、KDA、MHC、Humming、DCP、quant/MoE 的 C500/C600U 相反调参与形参切换；Triton/编译硬限制；寄存器/带宽/发射方程与移植检查表；status draft，源码核验、无跨卡实测。 (`metax/hardware/guides/c500-c550-to-c600u-cross-chip-porting-checklist`, draft)
- [C500 约束速查表：资源归属、issue slots、bank/GVM/BSM、对齐、occupancy、寄存器与反例](c500-constraints-cheatsheet.md) — 只汇总 metax_kernelopt_wiki/wiki/arch 与 optimize/ref 源仓文档中的 C500 约束与症状：AP/PEU/wave 资源归属与 5 发射槽、16 线程 128B transaction 与 b32/b64/b128 合并规则、32 banks×4B 与 bank conflict 宽度判据、8/16-bit 读优化与写串行化、GVM buffer ≤12/13-16/≥17 与 GvmFlBsm、BSM 16 条两通道、private memory/partial write/page size、occupancy 公式与 launch 建议、MMA 每线程片段预算、延迟/吞吐口径与优化反例；全为 source-reported/经验口径，不写实测。 (`metax/hardware/guides/c500-constraints-cheatsheet`, stable)
- [C500 GEMM hardware envelope: static shared/stage accounting and mcTlass bridge](c500-gemm-hardware-envelope.md) — C500 GEMM 硬件预算算例（mcTlass 桥接）：以手写 tmp_cute_ori.cuh 的 128x128x128、4-stage、256-thread/64-thread wave 常量为输入，独立复算 64 KiB 静态 shared（不乘 stage）、4 waves/block，在给定假设下给出至多 1 block/AP、4 waves/AP、12.5% thread/wave 的资源上限（非实际驻留保证），核算源级数组元素名义 192 个 32-bit/thread（非寄存器下界），核对 K 注释 256 与定义 128、int8 注释与 bfloat16 定义冲突，并用来源哈希与复算脚本取证。 (`metax/hardware/guides/c500-gemm-hardware-envelope`, stable)
- [C500 源仓参考值、微基准缺陷历史与复测边界（不把文档表当实测）](c500-measured-observations-and-methodology.md) — 记录源仓 metax_kernelopt_wiki 中 C500 微基准参考值（shared/L2/DRAM 延迟与带宽等）的来源层次与冲突，说明 microbenchmark 16 个程序当前只有源码/Makefile/plot 脚本而无原始输出，并汇总主要构建/编译/方法学缺陷；给出从 source-reported 参考值晋升为一手实测所需的最小复测纪律（设备查询、环境记录、warmup/重复/统计、单位与读写口径、正确性 A/B）以及 profiling 工具与指标解释边界；不写任何未测数字，roofline 方法学另见 roofline-and-metric-interpretation。 (`metax/hardware/guides/c500-measured-observations-and-methodology`, stable)
- [C500 向量/矩阵执行单元画像：AP 内 STE/MTE/MMA、PEU 的 VPG 组成、5 发射槽与线程吞吐](c500-vector-unit.md) — C500 每个 AP 的执行单元与吞吐口径（source-reported）：标量 STE、向量/访存 MTE/PEU、矩阵 MMA；4 PEU/AP、每 PEU 4 VPG 与 8 resident waves、16 lanes；1 VPG = 8 DPE(FP64)+4 CPE(FP32)+4 SPE(非计算)+8 MPE(矩阵)+1 TPE(超越函数)；每 AP 每周期至多 5 个发射槽（MMA 与 Vector ALU 共用槽 2）；512 threads/6 cycles ≈85 threads/cycle、16B/thread 在 ~955MHz 下约 50% 效率并建议线程粗化；与 maca-execution-model/c500 去重并保留 955/1125 MHz 冲突与 C550 边界。 (`metax/hardware/guides/c500-vector-unit`, stable)
- [MetaX C550 (MXC550) product profile](c550.md) — MetaX C550（MXC550）产品画像：产品级差异为 source-reported，XCORE 1.0 资源按 C500 family-inherited；逐项区分 HBM 产品档位、C500 单卡观测/推导、896 GB/s 8-card 互连聚合、验收门限与标称峰值，明确无 C550 主机验证与功耗冲突。 (`metax/hardware/guides/c550`, stable)
- [C550 8-DPC mod-8 稀疏活性、空 CTA 成本与 ragged grid 几何](c550-dpc-scheduling-empty-cta-and-ragged-grid.md) — C550-PL 调度新观测：104 AP/64 KiB shared/131072 regs/2048 threads/wave 208 的基线几何；矩形 grid.x=chunk_blocks 为 8 的倍数时短行 x=0 CTA 按线性编号 mod-8 全部落到同一 DPC 的稀疏负载失衡；实测空 CTA 约 1.2 ns/个而非历史 24.7 ns 估计（稀疏行 DPC 集中才是主因）；Attention ragged batch=2 旧 grid ~1.89x parity 锁与 head-first (8,batch,nb)/mode1 (nb,8,batch) 的 +3.0–5.6% 长期收益及 small-prefix 0.934x 回归；GDN compact grid=(total_blocks,tg,1) 与 59,392 B→1 CTA/AP vs 32,768 B→2 CTA/AP（wave 208）的 shared 悬崖。 (`metax/hardware/guides/c550-dpc-scheduling-empty-cta-and-ragged-grid`, draft)
- [MetaX C600-U software evidence: device-name gate, build target set and AP reporting](c600u-software-evidence.md) — MetaX C600-U 的独立软件证据（mcoplib@39511c53）：运行时设备名 “MetaX C600-U” 与 warpSize 64 门控、CMake 同时发射 xcore1000/1008/1500/1600 四个 offload target、arch 1600..1700 FP8 pack 门控与 xcore1500 registry 冲突、AP 报告 32/64 vs mpc 28 的内部矛盾；明确 C600-U 无主机验证且不能与 C600/C550 按名称互推。 (`metax/hardware/guides/c600u-software-evidence`, stable)
- [MACA compiler targets: mxcc, __MACA_ARCH__ and xcore device images](compiler-targets.md) — MACA 编译目标四个独立轴：SDK/编译器版本、--offload-arch 设备镜像、__MACA_ARCH__ 预处理分支、运行时设备属性；明确 xcore1000/1500/1600 映射、C600U 冲突与 compute capability 8.0 不等于 SM 8.0，并加入 mcoplib@39511c53 的 C600-U 软件证据（设备名门控、四 target 集合、AP 报告口径冲突）。 (`metax/hardware/guides/compiler-targets`, stable)
- [MACA 跨芯片架构约束、宏/镜像分派与 104 AP 调度基线](cross-chip-arch-constraints-and-macro-dispatch.md) — 13 仓固定源码的 xcore1000/1008/1500/1600/1610 宏与镜像分派矩阵、C600-U target 冲突消解（ISA 15.x/16.x 两代镜像）、跨芯片硬件参数与证据等级、gpuBenchmark/maca-samples 实测口径、StaticActiveWarp 与 Slot 2/GVM/BSM 约束方程及跨仓运行时陷阱；status draft，未在 C600-U 上机验证。 (`metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch`, draft)
- [gpuBenchmark 与 maca-samples 微基准方法论：C500 标定常数、计时口径与样例惯用法](gpubenchmark-and-maca-samples-microbench-methodology.md) — 固定源码 gpuBenchmark@c036397f 与 maca-samples@e6de14cc 的微基准测量协议：common.mk 宏开关、cudaDeviceQuery CoreFrequency=1125 硬编码、d2d-memcpy num_blocks=208=2×104 AP、global_load_full_block/single_block、gemmEx/fft1D_512/cuThomasBatch/attention 用例与验证阈值、maca-samples API 惯用法，以及死 sink 守卫、未锁频与 C600-U 迁移陷阱；status draft，仅源码核验，未在硬件复跑。 (`metax/hardware/guides/gpubenchmark-and-maca-samples-microbench-methodology`, draft)
- [gpuBenchmark 计算与算子内核审计：FFT1D_512、gemmEx/testBlas、cyclic matrixMulti 与 Op attention/cooling/cross/layout/zeropoint](gpubenchmark-compute-fft-gemm-and-op-kernels.md) — 固定源码 gpuBenchmark@c036397f 的 Compute/Op 用例深读：common.mk 的 CC=cucc/METAX_GPU_ARCH 与 64-lane 假设；FFT1D_512 的 64-thread/block、8 元素/线程、8×8×9 shared 与 66/72 stride 转置，以及 forward+inverse 时间双计导致 GB/s 减半；gemmEx 的列主序换参、fp16 ComputeType=16F 与 goldenfC 未初始化比较 bug；testBlas 的 config 12 字段读取、isSB/verify/ldc 边界与 TIME(us) 量纲；matrixMulti-f32 实为循环相关的非 GEMM 计算；attention 无 max 减法/单 float atomicAdd/d_query 泄漏；cooling T<0 NaN 盲检；cross/layout 流量与 AoS 非合并访存；zeropoint 单边 scale 校验与流量低估；status draft，仅源码核验、未上机。 (`metax/hardware/guides/gpubenchmark-compute-fft-gemm-and-op-kernels`, draft)
- [MetaX 硬件冲突登记与验证计划：频率/带宽/shared/寄存器/AP/MMA 顺序/空 stub 与最小核对办法](hardware-conflict-register-and-verification-plan.md) — 汇总 metax_agent4kernel_all-master 源仓内部仍并列的硬件与模板冲突，每条给出 相对路径:行段 的双方/多方来源、当前处理状态与最小验证办法：核心频率 1125/955/1410 与 C550 1500 注释、HBM ~1843GB/s vs 1843 B/cycle vs 1.55TB/s vs 1.2TB/s 理论/600-800 有效、shared 64KB/AP vs 16KB/block、寄存器 131072/512KB vs 64K、STREG 104 vs 256、DPC 13 vs 13-14 AP、L2 8MB vs 32MiB 数组/40MB 注释、index 13 程序 vs 16 .cu/缺失目录、RuntimeActiveWarp 的未定义 SharedActiveWarp、MMA 操作数 a-first/b-first 与 cp_async_fenc 空 stub、C588 330 已批准修复；给出设备查询/头文件审计/编译探针/非对称单测/修正微基准的验证计划，不擅自裁决。 (`metax/hardware/guides/hardware-conflict-register-and-verification-plan`, stable)
- [多卡互联与验收阈值：MetaXLink 拓扑、PCIe/P2P 基准与 MCCL busbw](interconnect-p2p-mccl.md) — 汇总 MetaX 多卡互联的工具面与验收判据：mx-smi topo/mxlk 观测、mxvs 的 pcie/p2p/metaxlink 测试命令与 ops/pcie 阈值表、mccl_tests 的 p2p.sh 与 mccl.sh 固定命令及 P/M、busbw 阈值（含 C588 双 die 与 4 卡 180 GB/s 规则），并明确验收阈值不是实测峰值。 (`metax/hardware/guides/interconnect-p2p-mccl`, stable)
- [MACA execution model: AP, PEU, VPG, wave and issue slots](maca-execution-model.md) — MACA 执行模型（C500/C550 共架构入口）：Grid→GPU、Block→AP、64-thread wave→PEU、PEU 内 8 resident waves/4 VPG/16 lanes、每 AP 每周期 5 个发射槽、资源按 AP/block 归属与寄存器/occupancy 口径，并标注 C500 runtime-verified 与 C550 family-inherited 边界。 (`metax/hardware/guides/maca-execution-model`, stable)
- [MACA SDK 与驱动安装布局、设备节点与就绪校验清单](maca-sdk-driver-install-layout.md) — 沉淀 /opt/maca 与 /opt/mxdriver 两条安装树的路径/文件/探针（Version.txt、bin/macainfo、bin/mxcc、samples/0_Introduction/vectorAdd、wheel、tools、kernel_module）、驱动加载与设备节点校验命令（lsmod metax、lspci 9999、mx-smi -L、/dev/mxcd*、/dev/dri/）、安装/固件包格式与 VBIOS 模型优先级，不含 SSH/EULA/重试流程。 (`metax/hardware/guides/maca-sdk-driver-install-layout`, stable)
- [MACA matrix compute: MMA units, shapes and operand layouts](matrix-compute.md) — MACA 矩阵计算（C500/C550 共架构入口）：64-thread wave 协作的 16x16 MMA、builtin 形状、消费者 atom 组合、lane 布局与 ArchTag 陷阱；新增 BF16/INT8/FP8/FP4 四层 dtype 视图（存储/转换/指令累加/框架可达）、操作数顺序与 BF16 转换冲突、性能指标推导与 C600-U 软件边界。 (`metax/hardware/guides/matrix-compute`, stable)
- [MACA memory hierarchy: registers, shared, L1, L2 and HBM](memory-hierarchy.md) — MACA 存储层级（C500/C550 共架构入口）：字段逐项口径（SKU/数值/单位/来源类型）、131072×32-bit 寄存器/AP、64 KiB shared/AP 与 per-block 上限及多 block 共享、MTREG/STREG、BSM/WSM bank 规则、默认关闭的 Vector L1、带宽/时钟口径与 C550 family-inherited 边界。 (`metax/hardware/guides/memory-hierarchy`, stable)
- [MetaX 硬件验收阈值：OPS/PCIe、XCORE 压测功耗与热点、MCCL 的配置门限与判定规则](metax-hardware-acceptance-thresholds.md) — 仅基于 metax_agent4kernel_all-master 的 mxvs-ops-pcie-check、gpu-xcore-stress-check、mccl-single-node-performance-check 配置与契约，逐项登记 MXC500/MXC550（及非注册平台 MXC588）的 OPS/PCIe 阈值、压测 max_power±gap_stress 与 hotspot 83°C、MCCL 四卡 180 GB/s 与非四卡 310/65/330 GB/s、95%/99% 判定边界、解析与 WARN/FAIL 规则、C588 双 die 与已批准 330 修复；强调这些是配置门限而非实测峰值或产品标称，并标注单位缺省与未运行边界。 (`metax/hardware/guides/metax-hardware-acceptance-thresholds`, stable)
- [MetaX hardware model lookup: C500 / C550 / C600-U names, targets, device strings and AP reporting](metax-hardware-model-lookup.md) — MetaX 硬件型号查找入口：对照 C500/C550/C600/C600-U 的产品名、MXC 字符串、平台枚举、软件设备名、--offload-arch/xcore 与 __MACA_ARCH__、compute capability 及 AP 报告口径；明确 C550 family-inherited xcore1000、C600-U 的 xcore1500/xcore1600 冲突与 32/64/mpc28 AP 报告矛盾，并链接 c500/c550/c600u 卡片与 compiler-targets。 (`metax/hardware/guides/metax-hardware-model-lookup`, stable)
- [MetaX 硬件总览与支持矩阵（源仓可证的 SKU、target 线索、阈值与冲突）](metax-hardware-overview-and-support-matrix.md) — 复用现有 c500/c550/model-lookup/compiler-targets 等总览卡的源仓口径索引：汇总 metax_agent4kernel_all-master 中可回查的 MXC500/MXC550/MXC588 命名与阈值配置（mxvs/xcore/mccl 契约）、C500 wiki 架构约束摘要、kernel_build 的 CUCC_TARGETS 默认值与 cudaDeviceQuery 注释、以及源仓内部冲突族；不补写源仓没有的完整 firmware/VBIOS/sGPU 矩阵或 C600-U 推断，所有阈值是配置门限而非实测。 (`metax/hardware/guides/metax-hardware-overview-and-support-matrix`, stable)
- [MetaX SKU、target 线索与阈值差异（源仓可证范围，区分配置/注释/实测）](metax-sku-target-and-threshold-differences.md) — 仅使用 metax_agent4kernel_all-master 实际文件，区分 MXC500/MXC550/MXC588 的 SKU 命名归一化（MCCL 契约）、阈值配置差异（mxvs ops/p2p、xcore power/hotspot、MCCL 95% 门限）、target/默认值线索（kernel_build 的 CUCC_TARGETS 默认 xcore1000,xcore1500、cudaDeviceQuery.h 的 C550 1500MHz 注释与 1125 硬编码）以及源仓未建立的关系（无 C550 target/架构文档/主机实测、无 C600-U target、无跨代迁移教程）；不把配置门限当实测峰值，也不把 C588 映射到 c550/c600u。 (`metax/hardware/guides/metax-sku-target-and-threshold-differences`, stable)
- [mx-diagease 命令参考：诊断模块、默认配置、监控异常文本、无驱动检查与日志解析](mx-diagease-command-reference.md) — mx-diagease 578 行命令矩阵的完整整理：安装与版本门限（2.27.0/2.31.0/3.7.0）、-i 选择器与全部参数、7 类诊断模块与 10+ 诊断项目（含 PCIe atomic CSV、vSwitch、ACS/IOMMU/CPU 检查）、diagease-config.json 默认值与 11 类内存测试名称、结果矩阵与 PASS/FAIL 语义、监控模式异常日志与 3% counter 阈值、无驱动 --check 输出字段、log -p/-f/--detail 解析输出与术语表。 (`metax/hardware/guides/mx-diagease-command-reference`, stable)
- [mx-exporter GPU 指标：/metrics 端点、mx_ 指标名与部署位置](mx-exporter-metrics.md) — 列出 mx-exporter 的 Prometheus 暴露约定（/metrics、默认 Service metax-data-exporter:8000）、代表性 mx_ 指标名（利用率/显存/温度/功耗/时钟/PCIe/MetaXLink/HBM/DPM/RAS/ECC/sGPU）及 mx_mma_usage 的特权依赖，并补充 gpu-scheduler v2 的 mx_scheduler_sgpu_* 与 controller-exporter 的 metax_operator_* 指标、标签与校验错误码。 (`metax/hardware/guides/mx-exporter-metrics`, stable)
- [mx-report 命令参考：日志导出/级别/模块位图、envinfo 采集与对比、die/pid 选项](mx-report-command-reference.md) — mx-report 386 行命令矩阵的完整整理：默认导出目录语义、--path/--logmodule(umd|firmware|kmd|mccl|all)/-c 持续导出/--set-fwlog-capacity(20Mb×4)/-p 打包与 KMD 软链、KMD 0-8/UMD 0-6/FW 0-5 级别表与默认值、--show-logmodule/--set-logmodule（28 模块 0~0fffffff、需 FW 5:debug）、--get-envinfo 四产物、--compare 五 sheet 与排除字段（单机多卡+双机）、-i/-L/--die/--pid（memInfo.csv）、--dump-queue ARM 限制、容器挂载与卸载。 (`metax/hardware/guides/mx-report-command-reference`, stable)
- [mx-smi 命令参考：查询族、输出字段语义、写操作风险分层与固件回滚](mx-smi-command-reference.md) — 汇总 mx-smi 的只读查询族（-L/-i 选择器、--show-memory 的 vis_vram/vram/xtt、--show-clock/-dpm/-clk-tr、dmon、topo -d/-t/-m/-n、mxlk、ras/ecc/event、--show-unavailable-reason）、配置变更命令与风险分层、高危复位/刷写边界与固件升级回滚流程、常见故障排查锚点（lsmod metax、lspci 9999、/opt/mxdriver），并附 vram 预检/TP 整除性检查的字段解析规则。 (`metax/hardware/guides/mx-smi-command-reference`, stable)
- [mxvs 验收测试套件命令面：PCIe/eye/显存/MetaXLink/P2P/ops/stress/om 的参数、默认值与约束](mxvs-acceptance-test-suite.md) — mxvs 1122 行命令矩阵的统一整理：工具部署（AppImage/FUSE、2.31.0 /opt/maca/bin/mxvs、/var/log/mxvs、MXVS_REPORT_DIR）、dashboard 8 个 panel、pcie bandwidth/benchmark/eye、memory bandwidth/benchmark、metaxlink bandwidth/benchmark/eye、p2p（--filter-topo-type/--sdma/--force/--unidirection/--parallel）、ops（precision/models/mode/blas/iteration 与 sGPU 软切分示例）、stress xcore/metaxlink/eth（datatype/metaxlink-mode/panels/00:30）、ETH eye 与 C500X-only 光模块 om（单机/跨机 switch box）。 (`metax/hardware/guides/mxvs-acceptance-test-suite`, stable)
- [NIC/RDMA 只读观测与双节点吞吐检查：NIC 家族、ibstat/GID、RoCE 参数与 ib_write_bw](network-rdma-observation-checks.md) — 汇总 GPU 服务器 NIC/RDMA 的只读检查命令与判据：Mellanox/Broadcom/ZTE 家族探针、ibdev2netdev/ibstat 的 Active+Link-layer 判定、ip -br a/show_gids/MTU 显式期望、/dev/infiniband 与 openibd 状态、RoCE QoS/PFC/ECN/tcp_ecn 观测命令，以及 ib_write_bw 路径与 10 Gbps 验收阈值。 (`metax/hardware/guides/network-rdma-observation-checks`, stable)
- [宿主机性能预设、PCIe ACS/IOMMU 与 GPU 功耗/温度验收包络](server-perf-env-and-power-envelope.md) — 汇总压测前宿主机性能状态三要素（CPU governor=performance、vendor 9999 设备 PCI ACS 禁用、GPU 电源模式 High）及只读判据、IOMMU/firewalld/NUMA 观测项，以及 XCORE 压测的利用率/热点温度/功耗验收阈值（C500 350±20W、C550 450±30W、C588 850±30W，热点 83°C，util 尾段≥99%/90%），包含写操作确认门禁与源文件差异。 (`metax/hardware/guides/server-perf-env-and-power-envelope`, stable)
<!-- END GENERATED INDEX -->
