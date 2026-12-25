# 编程与工具指南

<!-- BEGIN MANAGED NAVIGATION -->
本页覆盖沐曦内核编程的工具链、语言特性、环境与版本证据、单测/验收方法学、各技术路线入门、Profiler 原生工具与 trace-report 采集配置、C500 六维度/诊断 playbook 与报告动作、微基准方法与性能剖析证据契约；先定位编译工具与语言/内建参考，再按测试方法、模板库/DSL 或剖析问题深入。

> 状态（含子目录）：稳定版（stable）43 张 · 草稿（draft）12 张 · 已废弃（deprecated）0 张。

## 主题导航

### 编译工具、构建环境与版本证据

#### 稳定版（stable）
- [mxcc 编译器与 MACA 目标](mxcc.md)
- [mxcc CLI 选项语义与设备链接：产品范围、编译阶段、寄存器上限与 fast-math 默认值](mxcc-cli-options-and-device-link.md)
- [MACA 上的 CUDA 兼容 C++ 指南](cuda-cpp-maca.md)
- [MACA 构建环境变量、cu-bridge 工具链与容器设备注入](maca-environment-and-build-vars.md)
- [MACA 版本探测与依赖证据：SDK/driver/torch/triton/mcoplib 与源码 ref 对齐](maca-version-evidence-and-alignment.md)

### 语言特性与 MACA 内建

#### 稳定版（stable）
- [MXMACA C++ 编程指南要点：assume/expect、launch_bounds、Warp Vote/Match、WMMA、Cooperative Groups、memcpy_async、内联汇编](mxmaca-cpp-programming-guide.md)
- [MACA C500 builtin 函数目录（324 项分类索引）：MMA / Global→Shared / 同步 / 转换 / 位操作 / 调试](maca-builtins.md)

### 入门、独立单测与仿真

#### 稳定版（stable）
- [MACA 环境搭建与第一个 Kernel：cucc/CUDA_PATH、video 组权限排障、cudaEvent 计时与 warmup](maca-environment-and-first-kernel.md)
- [MACA C500 独立 C++ 单测工作区与 harness 契约：cucc Makefile、exec_mode 与四标签输出](maca-standalone-ut-harness.md)
- [McSim C500 ISA 仿真器：寄存器类型、运行与环境变量、Dump 调试](mcsim-simulator.md)

### 精度、测试、验收与失败分类

#### 稳定版（stable）
- [Kernel 优化精度防护：shape 覆盖、输入分布、NaN 来源、dtype 容差与 A/B 检查](precision-guard.md)
- [算子单测的容差与数据域/累加长度耦合：绝对门假失败、rtol 忽略与输入初始化设计](kernel-test-tolerance-and-data-domain.md)
- [算子迭代验收门禁与基准证据有效性：正确性优先、同入口、同步/预热、容差与拒绝规则](kernel-iteration-acceptance-gates.md)
- [算子优化失败/瓶颈标签分类法：11 类标签、证据判据与 runbook 路由](kernel-optimization-failure-taxonomy.md)
- [MACA 算子族必测边界清单与 C500 优化提示：elementwise/layernorm/softmax/matmul/reduction](operator-family-test-optimization-checklists.md)
- [Host 端算子 Checklist：预计算、变体门控、16KB 设计预算与源内不一致](host-side-operator-checklist.md)

### C500 算子构建与精度探针

#### 稳定版（stable）
- [C500 LLM 算子构建与精度探针矩阵（MACA 3.10.2.6 / PyTorch 2.10.0+metax3.10.2.6）](c500-llm-operator-build-probes.md)

### 模板库与 DSL 路线

#### 稳定版（stable）
- [mcTlass C++ 模板模型指南](mctlass.md)
- [MACA 上的 mcTriton 指南](mctriton.md)
- [MACA 上的 TileLang 指南](tilelang-maca.md)

### GEMM 单测契约与优化闭环

#### 稳定版（stable）
- [三套 MACA GEMM harness/模板契约对照：标签、时间单位、比值方向、数据域、exec_mode 与已知 bug](gemm-kernel-harness-contract.md)
- [vLLM GEMM 优化四步闭环：profile → gen-case → opt → writeback 的契约、bug 与边界](vllm-gemm-optimization-loop.md)

### 算子优化模式、反例与家族速查

#### 稳定版（stable）
- [MACA DivModFast 与倒数近似陷阱：rcpf 精度反例、源内口径冲突与 PPL 线索](maca-divmodfast-and-reciprocal-pitfalls.md)
- [C500 峰值算力/Roofline 公式来源与源内冲突汇总：补充公开硬件卡](maca-peak-formula-and-roofline-notes.md)
- [C500 归约/shuffle 建议与 32-lane 反例：源 wiki 与 microbenchmark 对照](maca-wave-reduce-and-32lane-counterexamples.md)
- [PPL/Torch 算子优化经验总览（62 类 PPL / 29 类 Torch）：类别矩阵、复用模式与计数口径](ppl-torch-operator-kernel-inventory.md)
- [Torch 适配层算子内核家族：CUDALoops / IndexKernel / PersistentSoftmax / Misc 的 MACA 实现要点](torch-adapted-kernel-families.md)
- [PyTorch ATen 内核结构模式：elementwise 向量化循环、broadcast 特化、索引/归一化/Softmax 与杂项算子](pytorch-aten-kernel-patterns.md)

### 性能剖析、阶段计时与报告解读

#### 稳定版（stable）
- [MACA（C500）抓 Kernel 用什么 Profiler：mcTracer / mcProfiler / CycleTrace 工具选择与采集入口](profiling-toolchain.md)
- [Kernel 阶段耗时分析：AP 时钟计数器 __builtin_mxc_get_time 与 Cycle Trace Wave/PE 视图](stage-timing-analysis.md)
- [Roofline 与性能指标解读：四阶段循环、手算 gap、Stall/Bank Conflict/Occupancy 边界与反例](roofline-and-metric-interpretation.md)

### Profiler 原生工具与 trace-report 采集配置

#### 稳定版（stable）
- [mcTracer / mcProfiler / CycleTrace 原生用法：选项、产物、采样模式与限制](profiling-native-tools.md)
- [trace-report collect-run 配置与产物：31 键 active config、执行模式与 run 目录](trace-report-collect-run-config.md)
- [trace-report collect-run 阶段顺序、失败清理与 MACA_VISIBLE_DEVICES=-1 自动选卡](trace-report-collect-stages-and-autoselect.md)

### CycleTrace 有效性、source-latency 与 pydpg 入口

#### 稳定版（stable）
- [CycleTrace 有效性与 kernel filter：args.name、CYCLE_TRACE_KERNEL_NAME、sample mode 与 tools.json](trace-report-cycletrace-validity-kernel-filter.md)
- [trace-report source-latency 与 pydpg bulk 入口：ENABLE_SOURCE_LATENCY、lineinfo 与固定 cycle 模型](trace-report-source-latency-pydpg-entry.md)

### C500 六维度与诊断 playbook

#### 稳定版（stable）
- [C500 profiling 六维度字段与阈值：Occupancy / 指令分布 / SOL / Memory / WSM / Roofline](c500-profiling-six-dimensions.md)
- [C500 诊断 playbook A–H：WSM bank conflict、low occupancy、memory、tensor、pipeline、PM、tail、Roofline](c500-profiling-playbook-ah.md)

### trace-report 报告动作、overlay 与 usecase 归属

#### 稳定版（stable）
- [trace-report Tensor gate 与编辑方向约束：TENSOR_PATH_KERNEL_TOKENS、非 tensor 限制与 kernel-type gate](trace-report-tensor-gate-and-next-edit.md)
- [source-line attribution overlay：source_latency coverage、% total / % mapped 与 top modeled instruction](profiling-source-line-overlay.md)

### 微基准方法学与 C500 测试套件

#### 稳定版（stable）
- [GPU 微基准方法学：延迟/带宽/吞吐/launch 的测量协议、统计与常见陷阱](gpu-microbenchmark-methodology.md)
- [C500 微基准测试套件：16 个程序的测法、METAX 构建分支与移植/口径缺陷](c500-microbenchmark-suite.md)

### 容器与运行时环境

#### 稳定版（stable）
- [MetaX GPU 容器设备注入与运行时默认环境变量](maca-container-device-injection.md)

### C550 AOT 构建、MMA 布局与 mcTriton 调优门禁（draft）

#### 草稿（draft）
- [mcoplib 无 CMake 树外 AOT 构建/加载与 __builtin_mxc_mma_16x16x16bf16 片段布局](mcoplib-out-of-tree-aot-build-and-mma-layout.md)
- [C550 mcTriton 启动 Binder、直接 _c_launch ABI 与布局/寄存器门禁](mctriton-c550-launch-binder-abi-and-layout-gates.md)

### MACA 编译、路线选型与低比特量化契约（draft）

#### 草稿（draft）
- [mxcc/cucc 实构建参数、metaxgpu LLVM pass 与寄存器溢出诊断](mxcc-compiler-flags-llvm-passes-and-spill-diagnosis.md)
- [MACA kernel 实现路线选择：mcBLASLt / MCTlassEx / mcoplib AOT / mcTriton / TileLang / Gluon](maca-kernel-route-selection-mcblaslt-mctlass-mcoplib-mctriton.md)
- [MACA 低比特量化契约：FP8 E4M3/E5M2、MXFP4/NVFP4 与 E2M1 舍入边界](maca-lowbit-fp4-mxfp4-fp8-quantization-rounding-contracts.md)

### 算子测试、空张量边界与参考对齐

#### 草稿（draft）
- [算子空张量、零长度与 ragged 边界语义：num_tokens/seqlen/indptr/tail 对齐与参考容差合同](operator-empty-tensor-ragged-and-boundary-semantics.md)

### 新增或未归类卡片

#### 草稿（draft）
- [Ascend 910B2 LLM 算子构建与精度探针矩阵（CANN 9.2.0 / PyTorch 2.10.0+cpu / CANNBench 2.1.0）](ascend-910b2-llm-operator-build-probes.md)
- [Biren BR106M LLM 算子构建与精度探针矩阵（BirenSUPA 1.10 / brcc 1.12.0）](biren-br106m-llm-operator-build-probes.md)
- [Cambricon MLU590 LLM 算子构建与精度探针矩阵（Neuware 4.2.3 / CNNL 2.1.4）](cambricon-mlu590-llm-operator-build-probes.md)
- [Iluvatar BI-V150 LLM 算子构建与精度探针矩阵（CoreX 4.4.0 / clang++ 18.1.8）](iluvatar-bi-v150-llm-operator-build-probes.md)
- [Kunlun 昆仑芯 P800 LLM 算子构建与精度探针矩阵（PyTorch 2.9.0+cu128，6 算子）](kunlun-p800-llm-operator-build-probes.md)
- [PPU-ZW810E LLM 算子构建与精度探针矩阵（PPU SDK 2.2.0 / nvcc CUDA 13.0）](ppu-zw810e-llm-operator-build-probes.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [Ascend 910B2 LLM 算子构建与精度探针矩阵（CANN 9.2.0 / PyTorch 2.10.0+cpu / CANNBench 2.1.0）](ascend-910b2-llm-operator-build-probes.md) — 汇总 84 个 Ascend 910B2 算子的 build-* 历史探针：CANN 9.2.0 ACLNN/自定义算子、CANNBench 2.1.0 快照与 PyTorch 2.10.0+cpu eager 探针，含 shape/dtype、容差、正确性、中位数及 161001/561002/161002、flash_attention preTokens=2147483647 等边界；probe-only 无配对基线，全部 reference_only。 (`kernel/shared/guides/ascend-910b2-llm-operator-build-probes`, draft)
- [Biren BR106M LLM 算子构建与精度探针矩阵（BirenSUPA 1.10 / brcc 1.12.0）](biren-br106m-llm-operator-build-probes.md) — 汇总 Biren BR106M（壁仞）35 个 LLM/通用算子的 build-* 历史探针：supa-cpp · birensupa 1.10.0.0-24387 (brcc 1.12.0, libbesu 1.11.1)，使用 brcc -x supa --supa-gpu-arch=br100 与本机 supa_runtime.h 兼容 shim；给出 shape/dtype、入口、参考与容差、中位延迟与最大误差，并保留 probe-only 与 reference_only 边界（无配对基线，host clock 含 launch 开销），尚未在当前目标机复验。 (`kernel/shared/guides/biren-br106m-llm-operator-build-probes`, draft)
- [C500 LLM 算子构建与精度探针矩阵（MACA 3.10.2.6 / PyTorch 2.10.0+metax3.10.2.6）](c500-llm-operator-build-probes.md) — 汇总 38 个 C500 LLM/通用算子的 build-* 构建与精度检查历史探针：覆盖 MACA 3.10.2.6 / mxcc 1.0.0 a4e493749b、PyTorch 2.10.0+metax3.10.2.6 与 MACA 2.33.0.12 三类工具链，给出算子、shape/dtype、容差、编译/正确性状态与探针延迟，并严格保留 probe-only 边界（无配对基线不推算加速比，host clock 含 launch 开销）；全部为 reference_only 历史探针。 (`kernel/shared/guides/c500-llm-operator-build-probes`, stable)
- [C500 微基准测试套件：16 个程序的测法、METAX 构建分支与移植/口径缺陷](c500-microbenchmark-suite.md) — 整理 metax_kernelopt_wiki/wiki/code/microbenchmark 下 16 个 .cu 程序（cache 1、compute 6、memory 6、shared 1、system 2）的用途、构建方式（VENDOR 默认为非 METAX 的 nvcc 分支、METAX 用 cucc -D_METAX -mllvm --metaxgpu-opt-private=memcpy2loadstore）与 cudaDeviceQuery.h 的 C500 64-lane/1125 MHz 硬编码；逐项列出缺失 Makefile/头文件、未定义符号、32-thread 假设、恒假 DCE sink、MiB/ms 与 GiB/s 单位误标、数组大于 L2 等现状，明确当前无输出产物、修复前不可当作可运行或可信实测。 (`kernel/shared/guides/c500-microbenchmark-suite`, stable)
- [C500 诊断 playbook A–H：WSM bank conflict、low occupancy、memory、tensor、pipeline、PM、tail、Roofline](c500-profiling-playbook-ah.md) — C500 profiling 06 诊断手册 A–H 的触发信号、排除条件与优先修改：A WSM bank conflict、B low occupancy/launch bound、C memory traffic/latency、D tensor path underuse/vector compute bound、E pipeline bubble/latency、F private memory/spill、G tail/imbalance、H Roofline mismatch；含 C500 wave=64/WSM 32 banks、非 tensor 限制与 N/A 边界。 (`kernel/shared/guides/c500-profiling-playbook-ah`, stable)
- [C500 profiling 六维度字段与阈值：Occupancy / 指令分布 / SOL / Memory / WSM / Roofline](c500-profiling-six-dimensions.md) — C500 trace-report 六维度核对字典：D1 Occupancy & Launch（effective/mtreg/shared/WIF/DPC/achieved waves）、D2 指令分布（cat MTE/STE/MMA/BSM/GLOBAL/ARRIVE/LDU、nop/mte/gvm）、D3 SOL/Pipeline duty（ap_mte/ap_mma/vls/l2c/real_ipc/ISU）、D4 Memory（l2c_hit/DNOC latency/gvm_600cy_peak）、D5 WSM/PM（shared_memory_efficiency/conflict/private/atomic）、D6 Roofline（placement/gap）及 N/A 0 值边界。 (`kernel/shared/guides/c500-profiling-six-dimensions`, stable)
- [Cambricon MLU590 LLM 算子构建与精度探针矩阵（Neuware 4.2.3 / CNNL 2.1.4）](cambricon-mlu590-llm-operator-build-probes.md) — 汇总 35 个寒武纪 MLU590 算子的 build-* 历史探针：覆盖 cnnl-cpp / neuware 4.2.3（CNNL 2.1.4 / CNNL_EXTRA 2.2.0）与 pytorch 2.7.1+cpu eager 两类路径，给出工具链、shape/dtype、容差、正确性与中位数延迟，并保留 reference_only 历史探针与 probe-only 边界。 (`kernel/shared/guides/cambricon-mlu590-llm-operator-build-probes`, draft)
- [MACA 上的 CUDA 兼容 C++ 指南](cuda-cpp-maca.md) — MACA 接受 CUDA 兼容 C++ 子集，但执行模型、wave 宽度、内建指令与共享内存约束不同；移植不是 nvcc 到 mxcc 的纯替换。 (`kernel/shared/guides/cuda-cpp-maca`, stable)
- [三套 MACA GEMM harness/模板契约对照：标签、时间单位、比值方向、数据域、exec_mode 与已知 bug](gemm-kernel-harness-contract.md) — 对照源仓三套 GEMM 单测 harness（vllm_e2e gemm-gen-case、maca-ut-builder/19_ReLU、gemm_builtin_testgen/64_64_64）的标签与时间单位、speedup vs runtime_ratio 方向、数据域/seed、容差与比较对象、exec_mode 默认值冲突、编译 flags、固定路径/模板限制与已知 bug；含手算换算示例与证据边界。 (`kernel/shared/guides/gemm-kernel-harness-contract`, stable)
- [GPU 微基准方法学：延迟/带宽/吞吐/launch 的测量协议、统计与常见陷阱](gpu-microbenchmark-methodology.md) — 从源仓 microbenchmark 16 个程序与 roofline 示例抽象出的通用微基准方法学：指针追逐延迟测量、ILP/线程/在途字节与数组大小×stride 扫描、Little's Law 拐点、clock64 与 event 计时边界、warmup/重复统计、DCE sink 反例（7 处恒假 guard）、单位与流量口径（MiB/ms、GiB/s、单向拷贝）、峰值带宽/FLOP 换算与设备属性实探；用源套件的成功与失败写法作例证，不夹带 C500 实测数值或目标平台结论。 (`kernel/shared/guides/gpu-microbenchmark-methodology`, stable)
- [Host 端算子 Checklist：预计算、变体门控、16KB 设计预算与源内不一致](host-side-operator-checklist.md) — 从所引来源材料的算子实现与优化页汇总 Host 端 5 条通用模式（scale 预计算、DivModFast、one_scalar 标量预加载、按对齐/大小/dtype 选变体、Block≥512），以及 Concat/Pad/Resize/Pooling/LayerNorm/Softmax 的门控条件、16KB 单 kernel 设计预算与来源内部不一致/反例；不把 16KB 当成 C500 64KB 硬件上限。 (`kernel/shared/guides/host-side-operator-checklist`, stable)
- [Iluvatar BI-V150 LLM 算子构建与精度探针矩阵（CoreX 4.4.0 / clang++ 18.1.8）](iluvatar-bi-v150-llm-operator-build-probes.md) — 汇总 Iluvatar BI-V150（天数智芯 CoreX 4.4.0）35 个 LLM 算子的 build-* 历史探针与 CoreX FP64 GEMM 隔离约束：cuda-cpp · corex 4.4.0 (clang++ 18.1.8, libcudart 10.2.89)、shape/dtype、入口、参考与容差、中位延迟与最大误差；全部为 reference_only 探针，无配对基线、host clock 含 launch 开销，尚未在当前目标机复验。 (`kernel/shared/guides/iluvatar-bi-v150-llm-operator-build-probes`, draft)
- [算子迭代验收门禁与基准证据有效性：正确性优先、同入口、同步/预热、容差与拒绝规则](kernel-iteration-acceptance-gates.md) — 汇总厂商无关的基准证据门禁：正确性通过前不做性能结论；原始与优化版本同入口、同输入、同用例集；预热与设备同步（比较逐迭代同步与成对 event 包循环的计时偏差）；错误 kernel/不同 shape dtype/后验改输入判无效；tolerance 不得放宽掩盖系统性错误；重复运行查方差；单用例改善不泛化；报告含 pass/fail 与回退记录；不导入来源项目特定阈值/轮次。 (`kernel/shared/guides/kernel-iteration-acceptance-gates`, stable)
- [算子优化失败/瓶颈标签分类法：11 类标签、证据判据与 runbook 路由](kernel-optimization-failure-taxonomy.md) — 汇总所引来源材料中的 MACA 算子优化问题分类法：compile_error/runtime_memory_error/indexing_error/boundary_error/shape_or_axis_error/precision_error/race_or_sync_error/benchmark_bug/memory_bottleneck/parallelism_bottleneck/reduction_bottleneck 的定义、常见证据、唯一主标签规则、标签优先级，以及到现有 runbook 的导航；属于分类/判据索引，不含实测。 (`kernel/shared/guides/kernel-optimization-failure-taxonomy`, stable)
- [算子单测的容差与数据域/累加长度耦合：绝对门假失败、rtol 忽略与输入初始化设计](kernel-test-tolerance-and-data-domain.md) — 平台无关的测试数值设计指南：绝对容差门（如 1e-2）必须与输入幅值、累加长度 K 和输出 dtype 一起选择——来源注释明示 BF16 GEMM 在 K=1536~8960 时用 [-10,10] 输入会使 C~1e3、bf16 舍入误差越过 1e-2 绝对门造成假 precision=False，因此改用 [-1,1]；只检查 atol 会忽略 rtol；应报告 max_diff/error_rate/max_error_diff；输入初始化需覆盖正负/幅值/尾部并避免依赖测试常量；多输出需全部通过；tolerance 不能放宽到掩盖系统性错误；来源的 fp32 0.1/half 0.0001 硬阈值只是项目约定不是推荐值。 (`kernel/shared/guides/kernel-test-tolerance-and-data-domain`, stable)
- [Kunlun 昆仑芯 P800 LLM 算子构建与精度探针矩阵（PyTorch 2.9.0+cu128，6 算子）](kunlun-p800-llm-operator-build-probes.md) — 汇总昆仑芯 P800 的 6 篇 build-* 历史探针（matmul、rms_norm、rotary_embedding、silu_and_mul、softmax、vector_add）：pytorch 2.9.0+cu128 eager 路径、10 warmups+30 timed iterations、CPU float32 参考与 5% mean-scaled 容差，给出采样 min/median/max、最大误差、镜像与复核要点；全部为 reference_only 历史探针。 (`kernel/shared/guides/kunlun-p800-llm-operator-build-probes`, draft)
- [MACA C500 builtin 函数目录（324 项分类索引）：MMA / Global→Shared / 同步 / 转换 / 位操作 / 调试](maca-builtins.md) — 从所引来源材料的 MACA Builtin 函数索引与 GEMM 速查提取分类总览：324 unique all-occurrence / 284 table 清单、MMA 变体与签名、ldg_b*_bsm_predicator 家族、arrive/barrier 同步、类型转换、FMA/数学/位操作、查询与调试 builtin；标注 retired/unreleased/internal 与提取噪音名，并记录 F32→BF16 builtin 与软件实现说法的冲突；不复制完整大表。 (`kernel/shared/guides/maca-builtins`, stable)
- [MetaX GPU 容器设备注入与运行时默认环境变量](maca-container-device-injection.md) — 按三类说明 MetaX GPU 容器参数：1) 源模板选择（container-create.md、container_exec.py、kernel_build.py、container_lifecycle.py）的固定参数：/dev/dri、/dev/mxcd、--group-add video、host 网络/UTS/IPC、--privileged=true、seccomp/apparmor unconfined、--shm-size、memlock、宿主目录挂载与默认 env；2) 可选的多卡通信/诊断项，包括 /dev/infiniband（先检查存在再挂载）、/dev/mem（部分 profiling/部署场景）与 mx-report 容器采集挂载（/sys/kernel、/var/log、kmd_diagnostic.sh 等）；3) 上述 --privileged=true、seccomp/apparmor unconfined、host namespace 与宿主目录/设备挂载的权限、隔离与暴露风险（不能当作普适安全基线）、禁止 --gpus all/--runtime=nvidia、MACA_VISIBLE_DEVICES 约束、创建后健康校验与故障保留。 (`kernel/shared/guides/maca-container-device-injection`, stable)
- [MACA DivModFast 与倒数近似陷阱：rcpf 精度反例、源内口径冲突与 PPL 线索](maca-divmodfast-and-reciprocal-pitfalls.md) — MetaX/MACA 专属部分：__builtin_mxc_rcpf 精度反例（110*rcpf(55)=1 而非 2）、DivModFast 精确整型对照、源仓“3 指令”与“~5 指令”口径冲突，以及 PPL 算子页的 DivModFast 线索位置与反例；通用算法、Host 预计算与逐算子片段见互链通用卡 divmodfast。 (`kernel/shared/guides/maca-divmodfast-and-reciprocal-pitfalls`, stable)
- [MACA 构建环境变量、cu-bridge 工具链与容器设备注入](maca-environment-and-build-vars.md) — 记录 MetaX MACA/cu-bridge 源码构建的环境初始化（MACA_PATH/CUCC_PATH/CUDA_PATH/CUCC_CMAKE_ENTRY/CUCC_TARGETS/PATH/LD_LIBRARY_PATH）、vLLM-metax→vLLM 与 sglang_kernel→SGLang 的固定构建命令链、容器运行所需设备注入与默认运行时环境变量、内部包镜像的配置方式（正文不写内网主机名），以及版本边界和失败反例。 (`kernel/shared/guides/maca-environment-and-build-vars`, stable)
- [MACA 环境搭建与第一个 Kernel：cucc/CUDA_PATH、video 组权限排障、cudaEvent 计时与 warmup](maca-environment-and-first-kernel.md) — 入门与环境排障：CUCC_PATH/CUDA_PATH=/opt/maca/tools/cu-bridge 与 PATH、cucc your_code.cu -o your_binary、MxcInit mxkwOpenMXCD fail 的 video 组权限排障（仅解释权限风险，不直接给出执行建议）、cudaMalloc/cudaMemcpy 六步流程、cudaEvent 计时+首次 launch warmup、异步错误需同步后检查、SIMT/Warp=64、Docker 设备/特权参数含义与风险；记录 cudaMallocHost 源内描述与 pinned memory 建议的冲突。 (`kernel/shared/guides/maca-environment-and-first-kernel`, stable)
- [MACA kernel 实现路线选择：mcBLASLt / MCTlassEx / mcoplib AOT / mcTriton / TileLang / Gluon](maca-kernel-route-selection-mcblaslt-mctlass-mcoplib-mctriton.md) — 按算子族与 shape/平台门控比较 MetaX C500/C550/C600-U 上的实现路线：torch addmm/linear→mcBLASLt、McFlashInfer bmm_fp8/group_gemm、mcTlass 公开头 vs vendored 头 vs mctlassEx Python 包、mcoplib AOT、mcTriton/Gluon、TileLang、sglang humming 与 DCP peer merge；含分派矩阵、workspace/stage/smem 方程与源码边界；status draft，源码核验、未上机实测。 (`kernel/shared/guides/maca-kernel-route-selection-mcblaslt-mctlass-mcoplib-mctriton`, draft)
- [MACA 低比特量化契约：FP8 E4M3/E5M2、MXFP4/NVFP4 与 E2M1 舍入边界](maca-lowbit-fp4-mxfp4-fp8-quantization-rounding-contracts.md) — 固定源码的 MACA 低比特量化参考：scale_dynamic_quant / per_token_group_quant / SGLang per_token_cast_to_fp8 / Triton indexer 的 scale 公式与块大小；E4M3 饱和/NaN/次正规、E2M1 RNE 边界与 BF16 位级编码；MXFP4 32 元素块、ue8m0 缩放与低高 nibble 顺序；NVFP4 352B/token 布局与 SM100 专属门禁；fast-math 下的 Markstein 除法、rcpf 冲刷与非饱和打包；C500/C600U 分派门槛；status draft，源码核验、未上机实测。 (`kernel/shared/guides/maca-lowbit-fp4-mxfp4-fp8-quantization-rounding-contracts`, draft)
- [C500 峰值算力/Roofline 公式来源与源内冲突汇总：补充公开硬件卡](maca-peak-formula-and-roofline-notes.md) — 本地源仓公式来源与源内口径汇总（不是新推导）：公开硬件卡已记录 29.952/25.426 TFLOPS、14976/12712.96 GB/s 与 1125/955 MHz 口径；本卡记录 SUMMARY/GEMM/Reduction/SGEMM/glossary 的公式原文（峰值算力 = fmma_flops × 104 AP × 4 PEU / (32 cycles / 1125 MHz)、16x16x4 FP32 MMA=2048 FLOP、fmma 32 cycles）、Roofline/指标定义、Reduction AI=0.25 与 ridge 8.53，以及源内冲突/待核实项。 (`kernel/shared/guides/maca-peak-formula-and-roofline-notes`, stable)
- [MACA C500 独立 C++ 单测工作区与 harness 契约：cucc Makefile、exec_mode 与四标签输出](maca-standalone-ut-harness.md) — 描述所引来源材料的自包含 C++ 单测工作区：目录结构、cucc Makefile flags 与链接库、run.sh 三 exec_mode 与 mx-smi 自动选空卡（含默认值/容器配置漂移）、四输出标签与计时/精度检查实现（fp32 atol=0.1 等硬阈值）、输入初始化启发式、maca-ut-builder 三种输入模式与五族模板、GEMM testgen harness 与 ratio/时间单位方向差异，以及模板已知缺陷/敏感信息脱敏边界。 (`kernel/shared/guides/maca-standalone-ut-harness`, stable)
- [MACA 版本探测与依赖证据：SDK/driver/torch/triton/mcoplib 与源码 ref 对齐](maca-version-evidence-and-alignment.md) — 整理可复用的 MACA 版本证据采集入口：四段依赖探针（__SDK__/__PYTORCH__/__TRITON__/__MCOPLIB__）与解析、SDK/GPU 运行时检查契约（macainfo、/opt/maca/Version.txt、mx-smi/mxcc、版本正则）、vLLM Runtime Environment Evidence 结构化报告字段与截断/超时边界、驱动与 SDK 配套及 vllm/vLLM-metax ref 同名/commit 可达规则，以及 mx-smi 常见故障与写操作权限边界；不含完整兼容矩阵。 (`kernel/shared/guides/maca-version-evidence-and-alignment`, stable)
- [C500 归约/shuffle 建议与 32-lane 反例：源 wiki 与 microbenchmark 对照](maca-wave-reduce-and-32lane-counterexamples.md) — 源仓补充：hw-limitations 的 Shuffle 延迟大→内置 Reduce/FFT/fast_shuffle 建议与 kernel-reduction 的 __warp_reduce_sum 建议；operator-reduce 页 32-bit mask/offset 16..1 与自身 tl;dr 64-bit 矛盾；3.sgemv kWarpSize=64 但 uint32 mask/offset 16..1；2.reduction WARP_SIZE=32；4.sgemm_tt 5 个版本 kWarpSize=32；microbenchmark 32-lane 硬编码、gWarpSize/gDeviceParams.WarpSize 混用与 wmma_align/cudaDeviceQuery kWarpSize 重定义。 (`kernel/shared/guides/maca-wave-reduce-and-32lane-counterexamples`, stable)
- [mcoplib 无 CMake 树外 AOT 构建/加载与 __builtin_mxc_mma_16x16x16bf16 片段布局](mcoplib-out-of-tree-aot-build-and-mma-layout.md) — C550-PL 上不依赖 CMake、不改共享 site-packages 的单 kernel 树外 AOT 路径：cu-bridge nvcc + PyTorch cpp_extension/Ninja、TORCH_EXTENSION_ENABLE_XC1500_COMPILE=1 与 4 个 --offload-arch、约 29–36 s 构建、TORCH_LIBRARY_FRAGMENT(sgl_kernel,m) 的 import 顺序、pybind/METH_FASTCALL 与 /proc/self/maps 驻留证明、CMakeLists.txt:604 -use-fast-math 精度分歧，以及 wave-64 lane→A/B/C 的 MMA fragment 映射、stride-36 bank-conflict 修复（1.03x→1.40x）与 4.77e-7 探针残差。 (`kernel/shared/guides/mcoplib-out-of-tree-aot-build-and-mma-layout`, draft)
- [McSim C500 ISA 仿真器：寄存器类型、运行与环境变量、Dump 调试](mcsim-simulator.md) — 从所引来源材料的 GEMM 优化页 McSim 小节整理：C500 ISA 仿真器类 C 语法、mtreg/sreg/特殊寄存器 cmsk/xmsk/smsk、gtest_filter 运行单 kernel、MC_TRACE_ON/MC_DEBUG_BLOCK 环境变量与 DUMP_REG_U32/U64；来源仅一节，工具可得性/版本/安装路径与示例输出未知。 (`kernel/shared/guides/mcsim-simulator`, stable)
- [mcTlass C++ 模板模型指南](mctlass.md) — mcTlass 是 MACA 的 CUTLASS 风格纯头文件模板库；公开 2.20.2 仓库与已安装 SDK 3.8.2.6（MCTLASS 2.10.0）是不同产物，记录头文件差异、构建边界、MACA 内建与失败模式。 (`kernel/shared/guides/mctlass`, stable)
- [MACA 上的 mcTriton 指南](mctriton.md) — mcTriton 是 Triton 的 MACA 分支；区分布署 3.6 与小版本 3.0 分支，记录编译阶段、目标选项、流水线实现边界与 C500 实测样例。 (`kernel/shared/guides/mctriton`, stable)
- [C550 mcTriton 启动 Binder、直接 _c_launch ABI 与布局/寄存器门禁](mctriton-c550-launch-binder-abi-and-layout-gates.md) — C550-PL 上 mcTriton 小 kernel 从“设备时间快但 wall 不变”到可稳定提速的工程边界：eager JIT binder 21–33 µs/call vs 缓存 CompiledKernel.run（32.5→23 µs、0.816x→1.183x）、cache key/current stream/hooks/graph 安全、零 constexpr 固定内核与 do_not_specialize runtime scalar、driver.py:111 直接 _c_launch 的 constexpr None 占位规则（31 arguments vs 30 given）、#ttg.maca_mma warpsPerCTA [1,4]/[4,1] 统一与 spills/shared 门禁（BM128/nw8 318 spills 0.0486x、cpasync 80 spills 0.263x、unprefetch 147 spills 0.153x、qdirect 59392 B 编译拒、32768 B→2 CTA/AP）、动态 tl.range(loop_unroll_factor=1) 避 36/46 spills、metadata.hash/asm['mcfatbin'] 检查，以及 pipeline="basic-prefetch"+scenario="mla" 非法组合。 (`kernel/shared/guides/mctriton-c550-launch-binder-abi-and-layout-gates`, draft)
- [mxcc 编译器与 MACA 目标](mxcc.md) — mxcc 是 MACA 设备编译驱动，接受 CUDA 兼容 C/C++ 与 .maca 源并生成 xcore 目标产物；记录已观察版本、用法、宏、检查手段与常见误区。 (`kernel/shared/guides/mxcc`, stable)
- [mxcc CLI 选项语义与设备链接：产品范围、编译阶段、寄存器上限与 fast-math 默认值](mxcc-cli-options-and-device-link.md) — 从所引来源材料的 mxcc 命令矩阵与模板 Makefile 整理：适用产品列表、操作形态与输入后缀、File/Path、编译阶段与行为/透传/驱动选项、可重定位设备代码与 --maca-link、--maxrregcount/--maxsregcount（MTREG/STREG）、--use-fast-math 与 -ftz/-prec-div/-prec-sqrt/-fmad 默认值，以及模板观测的 mxcc/cucc 构建配方；不复制全部选项表，不声称在目标工具链复跑。 (`kernel/shared/guides/mxcc-cli-options-and-device-link`, stable)
- [mxcc/cucc 实构建参数、metaxgpu LLVM pass 与寄存器溢出诊断](mxcc-compiler-flags-llvm-passes-and-spill-diagnosis.md) — 从 13 个固定源码仓的真实构建脚本反推 MACA 编译参数：flashattn/mcFlashMLA/McFlashInfer/mcoplib/vLLM-metax/sglang/mcPytorch 的 -mllvm -metaxgpu-* 开关、--offload-arch 目标矩阵、-maxmregcount/-minreg 调度、launch_bounds、--resource-usage 报告路径与 fast-math 跨构建链数值分歧；status draft，源码核验、未上机实测。 (`kernel/shared/guides/mxcc-compiler-flags-llvm-passes-and-spill-diagnosis`, draft)
- [MXMACA C++ 编程指南要点：assume/expect、launch_bounds、Warp Vote/Match、WMMA、Cooperative Groups、memcpy_async、内联汇编](mxmaca-cpp-programming-guide.md) — 从所引来源材料的 MXMACA C++ 编程指南摘录 V03 提取性能相关语言特性：编译器提示内建、__launch_bounds__、#pragma unroll、64-lane shuffle/vote/match、wmma fragment 形状、Cooperative Groups、cg::memcpy_async、内联汇编、device 动态分配与性能注意事项；未在已安装 SDK 头或编译探针复核，范围限 C500。 (`kernel/shared/guides/mxmaca-cpp-programming-guide`, stable)
- [算子空张量、零长度与 ragged 边界语义：num_tokens/seqlen/indptr/tail 对齐与参考容差合同](operator-empty-tensor-ragged-and-boundary-semantics.md) — 跨 flashattn、McFlashInfer、mcFlashMLA、mcoplib、SGLang、mcPytorch 的边界语义审计：host API 对 seqlen_k==0 / max_seqlen_k==0 / seqlen_q==0 的零输出与 LSE 哨兵、kernel num_tokens==0/grid==0 早退、ragged cu_seqlens/qo_indptr/kv_indptr 校验与 CUDA Graph 固定 batch 约束、MoE 空 expert/mask/padding 行、16-byte 对齐尾部标量回退，以及 BF16/FP16/FP8 参考容差、精确索引与舍入路径；status draft，源码核验、未上机。 (`kernel/shared/guides/operator-empty-tensor-ragged-and-boundary-semantics`, draft)
- [MACA 算子族必测边界清单与 C500 优化提示：elementwise/layernorm/softmax/matmul/reduction](operator-family-test-optimization-checklists.md) — 从所引来源材料 maca_operator_skill 的五族参考页提炼跨族测试矩阵与正确性失败清单：每族必测输入（N=1/31/32/33/1023/1024/1025、大幅值、小方差、全等行、非 2 的幂尾部）、常见正确性失败、边界保护、归约中性值、fp32 accumulation、融合/mask 规则，以及源内模板冲突与到现有 operator/optimization/runbook 卡的导航；不含硬件实测，C500 硬件细节不重复收录。 (`kernel/shared/guides/operator-family-test-optimization-checklists`, stable)
- [PPL/Torch 算子优化经验总览（62 类 PPL / 29 类 Torch）：类别矩阵、复用模式与计数口径](ppl-torch-operator-kernel-inventory.md) — 源 wiki 的 19 个算子页（15 PPL + 4 Torch）导航：类别、kernel 数、复用模式（向量化、DivModFast、thread_capacity、VPT、三步 Softmax、模板特化、SM Tiling、Warp Shuffle、条件 load 消除）与证据边界（raw xlsx 未在证据清单、计数内部不一致、性能数字未验证）；细节指向相关专题卡。 (`kernel/shared/guides/ppl-torch-operator-kernel-inventory`, stable)
- [PPU-ZW810E LLM 算子构建与精度探针矩阵（PPU SDK 2.2.0 / nvcc CUDA 13.0）](ppu-zw810e-llm-operator-build-probes.md) — 汇总 PPU-ZW810E（平头哥 T-Head）35 个 LLM 算子的 build-* 历史探针：cuda-cpp · nvcc CUDA 13.0, PPU SDK 2.2.0 主矩阵给出 shape/dtype、入口、参考与容差、中位延迟与最大误差；6 个算子另有 pytorch 2.13.0 eager 记录。全部为 reference_only 探针，无配对基线、host clock 含 launch 开销，尚未在目标机复验。 (`kernel/shared/guides/ppu-zw810e-llm-operator-build-probes`, draft)
- [Kernel 优化精度防护：shape 覆盖、输入分布、NaN 来源、dtype 容差与 A/B 检查](precision-guard.md) — 优化前后必须执行的正确性/精度守卫清单：对齐/非对齐/边界/大 shape/奇异 stride 覆盖，特殊输入分布，常见 NaN 与错位来源，分 dtype 误差策略，以及 scalar 参考→主路径→边界→特殊值→误差分布→才记录性能的流程；来源不提供具体 tolerance 数值，需按算子补充。 (`kernel/shared/guides/precision-guard`, stable)
- [mcTracer / mcProfiler / CycleTrace 原生用法：选项、产物、采样模式与限制](profiling-native-tools.md) — MACA C500 原生 profiler 工具契约：mcTracer 安装/libmcToolsExt.so、--odname/--name/--mctx、tracer_out JSON 与 docker 权限风险；mcProfiler GUI+perf_exec、Metrics/Execute Loop、代理与 PROFILER_PORT；CycleTrace .data→.pftrace、ENABLE_DPG/ISU_FASTMODEL、cycle-trace-sampler --sample-mode A/B/C/D、--target-peu/--target-ap、--pure、dpg_config.json 与 Web UI 2GB 等限制。 (`kernel/shared/guides/profiling-native-tools`, stable)
- [source-line attribution overlay：source_latency coverage、% total / % mapped 与 top modeled instruction](profiling-source-line-overlay.md) — trace-report source-line attribution overlay 用法：source_latency.available/source_lines 触发条件、coverage 与 modeled_source_mapped_cycle_share_pct、% total 与 % mapped 语义、top modeled instruction 与 aggregate bound 一致性、源码行定位置信度 70/30 阈值，以及 modeled attribution ≠ wall-clock/per-PC/per-warp 边界。 (`kernel/shared/guides/profiling-source-line-overlay`, stable)
- [MACA（C500）抓 Kernel 用什么 Profiler：mcTracer / mcProfiler / CycleTrace 工具选择与采集入口](profiling-toolchain.md) — MACA（C500）抓 Kernel 的 Profiler 选择决策：按粒度比较 mcTracer、mcProfiler、CycleTrace 与 Compiler Explorer、AP 时钟计数器、Perf Counter；给出 trace-report collect-run 标准入口、31 键 active config、执行模式、run 目录/产物、阶段顺序与自动选卡、CycleTrace 有效性与 kernel filter、source-latency/pydpg 专题卡入口，以及双副本差异、默认冲突与无实测边界。 (`kernel/shared/guides/profiling-toolchain`, stable)
- [PyTorch ATen 内核结构模式：elementwise 向量化循环、broadcast 特化、索引/归一化/Softmax 与杂项算子](pytorch-aten-kernel-patterns.md) — 从 wiki/torch 4 页抽出的 ATen 内核通用模式（不绑定 MetaX）：CUDALoops 维度特化（kernel_1_1/2_1/3_1/4d）+ aligned_vector<T,v_x> + x_remain/tail 小数据快路 + broadcast 特化 dim1_contiguous/dim2_uncontiguous/dim1_dim2；线程粗化 nv=nt*vt、idx=nv*blockIdx.x+tid 且步进 nt，offsets[NARGS] 与 grid.y 行并行；LayerNorm 多版本/单 CTA wave1；warp softmax 按 dim 特化与不均匀 lane 分配模式与 double optional mask；Dropout Philox VEC≤4、DilatedMaxPool、UpSample、TensorTopK、BatchNorm channels_last 等；MACA fork 名称/分支、源阈值与具体 64-lane 算术见互链卡。 (`kernel/shared/guides/pytorch-aten-kernel-patterns`, stable)
- [Roofline 与性能指标解读：四阶段循环、手算 gap、Stall/Bank Conflict/Occupancy 边界与反例](roofline-and-metric-interpretation.md) — metax_kernelopt_wiki 三篇来源的 Roofline 优化方法论与指标解释：Profile→Compute Gaps→Identify Bottleneck→Optimize 四阶段循环与一次一因素；AI/带宽利用率/Compute Gap/Bandwidth Gap/Roofline Ceiling/Roofline Gap 公式与示意手算（算力屋檐 vs 带宽屋檐）；AI 高低 + gap 分流表与判断模板；Stall 信号边界（issue-side，非逐 warp stall reason）、bank conflict 主/辅证据与 padding/swizzle/tile layout 处理、occupancy 归因与“低 occupancy 不一定坏”；性能与正确性反例表（__restrict__ 回退、ILP unroll、tile 过大、过度 barrier、atomic contention、warmup 污染、shuffle mask、尾块、精度顺序等）；同 shape/输入/编译 A/B、warmup、性能+正确性+精度验证纪律。 (`kernel/shared/guides/roofline-and-metric-interpretation`, stable)
- [Kernel 阶段耗时分析：AP 时钟计数器 __builtin_mxc_get_time 与 Cycle Trace Wave/PE 视图](stage-timing-analysis.md) — 用 AP 时钟计数器在 kernel 内插桩拆分逻辑段耗时的四步法（寄存器缓存、结束后打印、编译器重排排查与 __builtin_mxc_get_time 示例），以及用 Cycle Trace 的 Wave Mode/PE Mode、Wave inflight/MMA 利用率/Issue rate 趋势、Model 环境变量、cycle-trace-sampler/cycle-trace 采样解码选项与 Web UI 限制做阶段/指令级定位；含观察点、手算/排错反例与证据边界。 (`kernel/shared/guides/stage-timing-analysis`, stable)
- [MACA 上的 TileLang 指南](tilelang-maca.md) — TileLang 是 Python tile DSL 路线，独立于 mcTlass 与 Triton；区分布署 wheel、TileLang-Metax 源树与 TileOPs 锁定的多个版本，记录构建、内建与已测样例边界。 (`kernel/shared/guides/tilelang-maca`, stable)
- [Torch 适配层算子内核家族：CUDALoops / IndexKernel / PersistentSoftmax / Misc 的 MACA 实现要点](torch-adapted-kernel-families.md) — 汇总 wiki/torch 4 页描述的 29 类 Torch 适配内核（232 原始记录/236 专题条目）：CUDALoops Copy/Arity0~5/Multiout/Highdim 的 aligned_vector<T,v_x>、broadcast 特化、小尺寸路径与 tail；IndexKernelMaca/indexing_opt（LargeIndex）/ScatterGatherKernel/Indexing Backward；LayerNorm 多版本、GroupNorm block40960/512、BatchNorm backward channels_last；Softmax 维度特化（含 64-lane×2 batch 的不均匀分配）与反向；DilatedMaxPool2d、Dropout(Philox,VEC≤4)、UpSample、TensorTopK(smem[64/32])、Shape CatArrayBatchedCopy、Torch Reduce；保留计数口径冲突与 doc-only 边界。 (`kernel/shared/guides/torch-adapted-kernel-families`, stable)
- [trace-report collect-run 配置与产物：31 键 active config、执行模式与 run 目录](trace-report-collect-run-config.md) — trace-report 标准入口与配置契约：trace_report_env.py collect-run --run-dir、--config 与 --set 互斥（TR-PF-022）、31 个 KNOWN_KEYS、默认值与模板冲突、local/docker/ssh/ssh+docker 四模式、受保护配置、run 目录 <kernel>_v<N>_<tag>、artifacts/analysis 产物、collection_manifest 与四阶段复用/清理语义。 (`kernel/shared/guides/trace-report-collect-run-config`, stable)
- [trace-report collect-run 阶段顺序、失败清理与 MACA_VISIBLE_DEVICES=-1 自动选卡](trace-report-collect-stages-and-autoselect.md) — trace-report collect-run 阶段顺序（validate/sync-scripts/create-run-dir/collect/source-latency/refresh-report/check-report/split-usecases/usecase-source-latency）、失败清理、三工具底层命令、MACA_VISIBLE_DEVICES=-1 自动选卡（MACA_MEM_BUSY_PCT 3.0、mx-smi --show-process/--show-memory、AUTO_SELECT_DEVICE_TIMEOUT_SECONDS 120）与 COLLECT_TIMEOUT_SECONDS 共享预算。 (`kernel/shared/guides/trace-report-collect-stages-and-autoselect`, stable)
- [CycleTrace 有效性与 kernel filter：args.name、CYCLE_TRACE_KERNEL_NAME、sample mode 与 tools.json](trace-report-cycletrace-validity-kernel-filter.md) — trace-report CycleTrace 硬件事件有效性（MTE/STE/MMA/BSM/GLOBAL/ARRIVE/LDU cat、traceEvents 非空）、CYCLE_TRACE_KERNEL_NAME 必须为 mcTracer args.name（前 8 个候选、TR-COL-016）、CYCLE_TRACE_KERNEL_REPEAT、CYCLE_TRACE_SAMPLE_MODE A/B/C/D 语义、CYCLE_TRACE_TOOLS_JSON 改写与 EXIT trap/SIGKILL 风险、CYCLE_TRACE_TARGET_PEU/AP/DPC_ID 边界与 small-workgroup recovery。 (`kernel/shared/guides/trace-report-cycletrace-validity-kernel-filter`, stable)
- [trace-report source-latency 与 pydpg bulk 入口：ENABLE_SOURCE_LATENCY、lineinfo 与固定 cycle 模型](trace-report-source-latency-pydpg-entry.md) — trace-report 严格 source-latency 与 pydpg fast path 入口：ENABLE_SOURCE_LATENCY=true、MACA_SOURCE_FILE/MACA_LINEINFO_BINARY、MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD、--kernel-probe、-lineinfo --kernel-probe 0、固定 cycle 模型（MTE 4/Transcendental 16、LDU 64、MMA 16、wrapped latency 排除）、pydpg bulk 安装条件与 CYCLE_TRACE_USE_PYDPG_BULK/CYCLE_TRACE_PYDPG_BULK_STRICT 注入与慢路径 warning。 (`kernel/shared/guides/trace-report-source-latency-pydpg-entry`, stable)
- [trace-report Tensor gate 与编辑方向约束：TENSOR_PATH_KERNEL_TOKENS、非 tensor 限制与 kernel-type gate](trace-report-tensor-gate-and-next-edit.md) — trace-report 的 kernel 类型 gate 与编辑方向约束：TENSOR_PATH_KERNEL_TOKENS（gemm/matmul/mma/attention/flash_attn/mha/bmm/conv）、expects_tensor_path、非 tensor 不能建议 MMA/WSM staging 或降资源的条件、has_shared_memory/has_wsm_activity、按 bound.primary 的单一编辑方向映射。 (`kernel/shared/guides/trace-report-tensor-gate-and-next-edit`, stable)
- [vLLM GEMM 优化四步闭环：profile → gen-case → opt → writeback 的契约、bug 与边界](vllm-gemm-optimization-loop.md) — vllm_e2e/gemm 四步闭环（vllm-profiler-csv → gemm-gen-case → gemm-bench-loop/外部 gemm_builtin_optimizer → gemm-writeback）的输入输出交接、核心契约与静态缺陷：compile 开/cudagraph 关铁律、trace→CSV 解析与后端正则 bug、step2 过滤与单测契约、dispatch.json 两级门/custom_op+F.linear patch/kCaseK 陷阱、ON/OFF smoke；明确源仓无验证产物或收益记录，区分手写模板/库/消费者/profiling。 (`kernel/shared/guides/vllm-gemm-optimization-loop`, stable)
<!-- END GENERATED INDEX -->
