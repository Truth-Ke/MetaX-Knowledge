---
type: Guide
title: C500 源仓参考值、微基准缺陷历史与复测边界（不把文档表当实测）
description: 记录源仓 metax_kernelopt_wiki 中 C500 微基准参考值（shared/L2/DRAM 延迟与带宽等）的来源层次与冲突，说明 microbenchmark 16 个程序当前只有源码/Makefile/plot 脚本而无原始输出，并汇总主要构建/编译/方法学缺陷；给出从 source-reported 参考值晋升为一手实测所需的最小复测纪律（设备查询、环境记录、warmup/重复/统计、单位与读写口径、正确性 A/B）以及 profiling 工具与指标解释边界；不写任何未测数字，roofline 方法学另见 roofline-and-metric-interpretation。
tags:
- task.validation
- task.lookup
- topic.hardware
- topic.performance
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-24'
sources:
- key: src-obs-arch-bench
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L144-L165
  role: reference
- key: src-obs-arch-storage
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L72-L87
  role: reference
- key: src-obs-index
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/index.md#L44-L48
  role: reference
- key: src-obs-mb-makefile
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/Makefile#L1-L20
  role: constraint
- key: src-obs-mb-common
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/common/common.mk#L1-L55
  role: constraint
- key: src-obs-devq
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/common/include/cudaDeviceQuery.h#L10-L17
  role: header
- key: src-obs-devq-freq
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/common/include/cudaDeviceQuery.h#L78-L83
  role: header
- key: src-obs-l2-cu
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/cache/l2_lat_roofline/l2_lat_roofline.cu#L21-L33
  role: implementation
- key: src-obs-l2-devq
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/cache/l2_lat_roofline/deviceQuery.h#L8-L8
  role: header
- key: src-obs-gls
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency_sweep/global_latency_sweep.cu#L98-L136
  role: implementation
- key: src-obs-gs1
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_strided_1sm/global_strided_1sm.cu#L79-L89
  role: implementation
- key: src-obs-dram
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/dram_bandwidth/dram_bandwidth.cu#L27-L72
  role: implementation
- key: src-obs-launch
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/system/kernel_launch/kernel_launch.cu#L27-L87
  role: implementation
- key: src-obs-shared
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/shared/shared_latency/shared_latency.cu#L29-L98
  role: implementation
- key: src-obs-wmma
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/wmma/wmma_maxflops.cu#L76-L160
  role: implementation
- key: src-obs-align
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/wmma_align/wmma_align.cu#L57-L74
  role: implementation
- key: src-obs-sched-global
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/scheduler/scheduler.cu#L9-L11
  role: implementation
- key: src-obs-sched-test
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/scheduler/scheduler.cu#L106-L111
  role: implementation
- key: src-obs-gl-global
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency/global_latency.cu#L79-L97
  role: implementation
- key: src-obs-d2d-symbols
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/d2d_memcpy/d2d_memcpy.cu#L47-L112
  role: implementation
- key: src-obs-gl-sink
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency/global_latency.cu#L61-L72
  role: implementation
- key: src-obs-gls-sink
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency_sweep/global_latency_sweep.cu#L74-L84
  role: implementation
- key: src-obs-gs1-sink
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_strided_1sm/global_strided_1sm.cu#L31-L42
  role: implementation
- key: src-obs-gsf-sink
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_strided_full/global_strided_full.cu#L23-L27
  role: implementation
- key: src-obs-sched-sink
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/scheduler/scheduler.cu#L44-L48
  role: implementation
- key: src-obs-wflops-sink
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/wmma_flops/wmma_flops.cu#L44-L48
  role: implementation
- key: src-obs-wlat-sink
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/wmma_latency/wmma_latency.cu#L44-L48
  role: implementation
- key: src-obs-gs1-bw
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_strided_1sm/global_strided_1sm.cu#L118-L124
  role: implementation
- key: src-obs-d2d-bw
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/d2d_memcpy/d2d_memcpy.cu#L122-L126
  role: implementation
- key: src-obs-l2-bw
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/cache/l2_lat_roofline/l2_lat_roofline.cu#L161-L166
  role: implementation
- key: src-obs-gsf-bw
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_strided_full/global_strided_full.cu#L67-L90
  role: implementation
- key: src-obs-tools
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/profiling-tools.md#L9-L26
  role: reference
- key: src-obs-metric
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/performance-metric-interpretation.md#L9-L16
  role: reference
- key: src-obs-pitfalls
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/optimization-pitfalls.md#L19-L43
  role: reference
- key: src-obs-precision
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/guide/precision-guard.md#L53-L69
  role: reference
- key: src-obs-op-hw
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/hardware/c500.md#L16-L23
  role: reference
- key: src-obs-maca-json
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/hardware_specs/maca_c500.json#L13-L23
  role: constraint
- key: src-obs-roof-readme
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/2.reduction/roofline/README.md#L19-L35
  role: reference
- key: src-obs-roof-readme-note
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/2.reduction/roofline/README.md#L44-L46
  role: reference
- key: tuner-bandwidth-ladder
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/c500-bandwidth-ladder.md
  locator: all/metax-c500/c500-bandwidth-ladder.md
  role: reference
- key: tuner-vector-add-noise-floor
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/metax-c500-vector-add-noise-floor.md
  locator: all/metax-c500/metax-c500-vector-add-noise-floor.md
  role: reference
aliases:
- C500 measured observations
- C500 参考值口径
- C500 微基准缺陷
- C500 remeasurement boundary
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: measured-reference-values-provenance
  kind: doc
  section: 源仓记录的 C500 参考值：来源层次与冲突
  scope:
    platforms:
    - c500
  evidence:
  - src-obs-arch-bench
  - src-obs-arch-storage
  - src-obs-index
  - src-obs-op-hw
  - src-obs-maca-json
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L144-L165
  note: 源仓 C500 参考表写 Warp Size 64、AP 104、Shared Latency 64 cycle、Shared Bandwidth 128 B/cycle、L2 Latency 170 cycle、L2 Bandwidth 4096 B/cycle、DRAM Latency 420 cycle、DRAM Bandwidth 1843 B/cycle；测试程序列含仓内不存在的 cache/l2_latency、cache/l2_bandwidth、memory/dram_latency。同页存储表 L85 写 DRAM ~1843GB/s，与 1843 B/cycle 单位冲突；maca_c500.json:13-23 写 955MHz、HBM 1.2TB/s 理论、600-800GB/s 有效、shared total 64KB/max per block 16KB、L1 line 1024B；maca_operator_skill hardware/c500.md:18-22 写约 1.55TB/s、64K 32-bit registers、约 104 SM、64KB shared。这些是 source-reported/脚本常量/文档口径，不是任何已运行微基准的输出；本卡不把它们改写为实测。
- id: measured-suite-defect-state
  kind: code
  section: 微基准程序的历史状态与缺陷摘要
  scope:
    platforms:
    - c500
  evidence:
  - src-obs-mb-makefile
  - src-obs-mb-common
  - src-obs-devq
  - src-obs-devq-freq
  - src-obs-l2-cu
  - src-obs-l2-devq
  - src-obs-gls
  - src-obs-gs1
  - src-obs-dram
  - src-obs-launch
  - src-obs-shared
  - src-obs-wmma
  - src-obs-align
  - src-obs-sched-global
  - src-obs-sched-test
  - src-obs-gl-global
  - src-obs-d2d-symbols
  - src-obs-gl-sink
  - src-obs-gls-sink
  - src-obs-gs1-sink
  - src-obs-gsf-sink
  - src-obs-sched-sink
  - src-obs-wflops-sink
  - src-obs-wlat-sink
  - src-obs-gs1-bw
  - src-obs-d2d-bw
  - src-obs-l2-bw
  - src-obs-gsf-bw
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/Makefile#L1-L20
  note: microbenchmark 目录实有 16 个 .cu 与 15 个 leaf Makefile（wmma_align 无 Makefile），而 wiki/index.md:48 写 13 个测试程序；根 Makefile wildcard 会进入 wmma_align 失败；common.mk 的 GENCODE_SM89 重复赋值、leaf 的 NVCC_FLGAS 拼写错误使 flags 不生效、METAX 分支只有 asm 且 exe 规则仍拼非 METAX 架构变量；l2_lat_roofline 缺 hw_def.h/deviceQuery 被注释、局部头 CLK_FREQUENCY=1410 且固定 32 线程、数组 32 MiB 大于 C500 8MB L2 且注释按 40MB L2；global_latency/sweep/d2d/shared 引用未定义符号；dram_bandwidth/d2d_memcpy/global_strided 等用 MiB/ms 标 GB/s（shared_latency 用 bytes/clock 得 B/cycle，单位一致）、global_latency_sweep 用 GiB/s 标 GB/sec、d2d 单方向；7 处恒假 sink（global_latency:68、global_latency_sweep:76、global_strided_1sm:33、global_strided_full:25、scheduler:46、wmma_flops:48、wmma_latency:46）；global_strided_1sm 在 METAX 下 32×64=2048 threads/block；wmma_maxflops 用 half 累加且未乘 warp 数、wmma_align 输出缓冲越界；scheduler 局部变量遮蔽全局常量；kernel_launch 用 PTX nanosleep、缺 sqrt 头、stream 未销毁；cudaDeviceQuery.h 在 _METAX 固定 1125MHz（注释 C500 1125/C550 1500）。源仓目录未发现结果 CSV/输出/日期文件；未编译或运行任何程序。详见 c500-microbenchmark-suite 与 gpu-microbenchmark-methodology。
- id: measured-metric-discipline
  kind: doc
  section: 源仓指标解释与验收纪律
  scope:
    platforms:
    - c500
  evidence:
  - src-obs-tools
  - src-obs-metric
  - src-obs-pitfalls
  - src-obs-precision
  locator: metax_kernelopt_wiki/wiki/ref/performance-metric-interpretation.md#L9-L16
  note: 源仓 profiling-tools.md:9-26 列 6 类工具并按粒度分工：Compiler Explorer（静态汇编/occupancy/ldp/访存宽度）、AP 时钟计数器（插桩段计时）、Perf Counter（kernel 级采样）、mcTracer（应用级事件/多进程多卡/同步）、mcProfiler（kernel 级指标+Roofline）、Cycle Trace（指令级每周期发射/Wave/PEU）；建议 mcTracer 初筛→mcProfiler 判断瓶颈→Cycle Trace 深挖→Compiler Explorer+AP 计数器做微架构验证。performance-metric-interpretation.md:9-16 明确：单指标只是信号、不能独立证明根因；需结合 kernel 类型/shape/源码/汇编/优化前后 A/B；mcProfiler 的 stall layout 是 issue-side 统计信号，不等同于 per-warp stall reason；Roofline 给理论上限与差距，不直接给出唯一代码修改。optimization-pitfalls.md:19-43 列性能反例（__restrict__ 回退、ILP unroll 无收益、shared 向量宽度过大、tile 过大、过度 barrier、重复 global load、atomic 争用、warmup 污染）与正确性反例（padding/异步 layout 冲突、32-bit shuffle mask、向量 load 元素数误判、尾块 predicator 不完整、shared 未初始化、低精度转换顺序）。precision-guard.md:53-69 要求按 dtype 设容差、跑主路径/非对齐/边界/特殊值与 scalar 参考、比较误差分布、correctness 通过后再记录性能。
- id: measured-remeasurement-boundary
  kind: doc
  section: 复测与晋升边界
  scope:
    platforms:
    - c500
  evidence:
  - src-obs-arch-bench
  - src-obs-pitfalls
  - src-obs-precision
  - src-obs-roof-readme
  - src-obs-roof-readme-note
  - src-obs-devq-freq
  - src-obs-tools
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L144-L165
  note: 源仓未附参考表对应的原始输出/CSV/复测日期，本卡也未编译或运行；因此当前只能记录“参考值及其冲突”，不能声称实测。要把参考值晋升为一手观测，至少：(1) 先修套件缺陷（Makefile flags/缺 Makefile/缺头/未定义符号/sink/单位/数组尺寸/线程数）；(2) 记录设备与软件身份（设备属性、mx-smi、mxcc/SDK/驱动、时钟状态而非 _METAX 硬编码 1125）；(3) 固定输入/seed/shape/编译 flags，预热+多次重复并报 mean/median/min/标准差；(4) 区分 kernel 内 clock64 周期与 event 墙钟/launch 开销；(5) 写明带宽字节口径（单向/读写双向、十进制 GB/s vs MiB/ms）与 FLOP 乘 warp 数；(6) 正确性用 scalar/参考实现与分布误差验证后再记录性能；(7) 保留原始输出与时间戳。roofline/README.md:19-35 的示例输出（108 个计算单元、block 512、1326/1454/1574 GB/s、123.45 flop/clk/SM、18.799 TFLOPS）是另一平台的记录（README.md:46 也要求替换 roofline.py 数据），只能作格式示例，不能写成 C500 或任何目标平台数值。
- id: measured-boundaries
  kind: doc
  section: 适用条件与反例
  scope:
    platforms:
    - c500
  evidence:
  - src-obs-arch-bench
  - src-obs-maca-json
  - src-obs-op-hw
  - src-obs-devq-freq
  - src-obs-index
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L144-L165
  note: 反例：把 arch 页参考表当成本套件实测；把 1843 B/cycle 当 GB/s 或与 ~1843GB/s 混用；用 955/1125/1410MHz 任一值做未标口径的周期↔时间换算；把 maca_c500.json 的 16KB/block 与文档 64KB/AP、64K 32-bit 与 MTREG 2048+STREG 3200 之间的冲突当已解决；把源仓 README 的另一平台输出写成 C500；把 C550 继承值写成 C500/C550 实测。所有冲突见 hardware-conflict-register-and-verification-plan；C550 见 c550 与 c500-to-c550。
- id: measured-bandwidth-ladder
  kind: doc
  section: 带宽微测阶梯与 GEMV 字节口径
  scope:
    platforms:
    - c500
  evidence:
  - tuner-bandwidth-ladder
  locator: all/metax-c500/c500-bandwidth-ladder.md#L1-L10
  note: 共享知识复核（固定 commit 47faf935）：先用两读一写的向量加估计有效带宽，再依次测归约的交错寻址、连续活跃线程、递减步长、读入合并、多项累加与波内 shuffle，保持 N 和计时区间不变。矩阵向量乘用矩阵读取字节估算主要流量，并另算向量复用与输出。参考样例 N=1048576 的 FP32 向量加耗时 12 μs 时有效带宽约 1048.576 GB/s；矩阵 [1024,1024] 乘向量仅矩阵就有 4194304 B，向量和输出不能当作第二份矩阵计入。
- id: measured-vector-add-noise-floor
  kind: doc
  section: VectorAdd 操作数交换与噪声底筛查
  scope:
    platforms:
    - c500
  evidence:
  - tuner-vector-add-noise-floor
  locator: all/metax-c500/metax-c500-vector-add-noise-floor.md#L1-L11
  note: 共享知识复核（固定 commit 47faf935）：FP32 向量长 1048576，交换 add_f32 源操作数；各做 31 对 A/A 与 A/B 交错测量，并按 AB、BA 拆分检查顺序偏差。历史汇总 A/A -0.275%、A/B +0.026%、95% bootstrap 区间 [-0.234%, +0.172%]（包含 0）、AB -0.086%、BA +0.065%；方向不稳定，仅 14/31 对更快，该负例说明操作数交换无稳定收益。缺逐对时长，不能重算区间。离线核对构造 x[i]=i%8、y[i]=1-x[i]，交换前后每项精确为 1。
---
# C500 源仓参考值、微基准缺陷历史与复测边界（不把文档表当实测）

本卡记录本地只读工作区 `metax_agent4kernel_all-master` 中 C500 微基准**参考值的来源层次、程序现状与复测边界**；不产生新测量、不写未测数字，也不重复 roofline 指标方法学（见 [roofline-and-metric-interpretation](../../../kernel/shared/guides/roofline-and-metric-interpretation.md) 与 [gpu-microbenchmark-methodology](../../../kernel/shared/guides/gpu-microbenchmark-methodology.md)）。来源文件哈希/行数见 `sources/evidence/agent4kernel-hw/manifest.tsv`。

**直接结论**：源仓参考表只有 source-reported 口径、没有对应原始输出；套件当前缺陷未修，任何吞吐/延迟数字都不能当作本卡实测引用。

## 源仓记录的 C500 参考值：来源层次与冲突

`metax_kernelopt_wiki/wiki/arch/c500-architecture.md:144-155` 的“Microbenchmark 参考值”表列出：

| 微架构参数 | C500 参考值 | 表内“测试程序”列 | 源仓实际状态 |
|---|---:|---|---|
| Warp Size | 64 | `system/gpu_info` | 程序存在（打印 `gDeviceParams`，_METAX 频率硬编码见下） |
| AP/SM 数量 | 104 | `system/gpu_info` | 程序存在 |
| Shared Latency | 64 cycle | `shared/shared_latency` | 程序存在但有未定义符号与输出问题 |
| Shared Bandwidth | 128 B/cycle | `shared/shared_latency` | 同上 |
| L2 Latency | 170 cycle | `cache/l2_latency` | **目录不存在**（实际只有 `cache/l2_lat_roofline`） |
| L2 Bandwidth | 4096 B/cycle | `cache/l2_bandwidth` | **目录不存在** |
| DRAM Latency | 420 cycle | `memory/dram_latency` | **目录不存在** |
| DRAM Bandwidth | 1843 B/cycle | `memory/dram_bandwidth` | 程序存在，但输出用 MiB/ms 标 GB/s 且 data guard 有越界风险 |

- **来源层次**：这些数字只出现在 wiki 参考表中，源仓没有对应 CSV/日志/复测日期；`wiki/index.md:48` 同时写“13 个测试程序”，而目录实有 16 个 `.cu`（见 [c500-microbenchmark-suite](../../../kernel/shared/guides/c500-microbenchmark-suite.md)）。因此它们只能标为 **source-reported 参考口径**，不是本套件运行产物。
- **单位/数值冲突**：
  - 同页存储表 `c500-architecture.md:85` 写 DRAM 带宽 `~1843GB/s`，微基准表 `:155` 写 `1843 B/cycle`，同一工作台不同文件/单位冲突。
  - `maca_c500.json:13-23` 写 `frequency_mhz=955`、HBM 理论 1.2 TB/s、有效 600-800 GB/s、shared total 64KB / max per block 16KB、L1 cache line 1024B。
  - `maca_operator_skill/.../hardware/c500.md:18-22` 写 HBM 约 1.55 TB/s、内存事务 64B 较小/128B 更理想、约 104 SM、64KB shared、**64K 32-bit registers**、最多 2048 threads。
  - `cudaDeviceQuery.h:79-83` 注释写 C500 1125 MHz / C550 1500 MHz，代码在 `_METAX` 硬编码 1125；`l2_lat_roofline/deviceQuery.h:8` 写 1410 MHz。
- **结论**：参考值、脚本常量、文档说法与硬编码注释必须分开；任何声称“C500 实测 1843 GB/s / 64 cycle”都需先补齐原始输出与协议，并说明是哪一层口径。

## 微基准程序的历史状态与缺陷摘要

源仓微基准目录当前只有源码、Makefile 与少量 plot 脚本，**没有结果输出文件**；本卡未编译或运行。主要问题按类别汇总（逐程序细节与行号见 [c500-microbenchmark-suite](../../../kernel/shared/guides/c500-microbenchmark-suite.md) 与 [gpu-microbenchmark-methodology](../../../kernel/shared/guides/gpu-microbenchmark-methodology.md)）：

- **构建**：16 个 `.cu` / 15 个 leaf Makefile，`wmma_align` 无 Makefile，根 `Makefile` 的 wildcard 会在该目录失败；`common.mk` 的 `GENCODE_SM89` 两次赋值；leaf 的 `NVCC_FLGAS` 拼写错误且未被引用，`-O0/-dlcm=cv/-dscm=wt/--ptxas-options=-v` 等不生效；METAX 分支只有 `asm` 目标，`exe` 规则仍拼非 METAX 架构变量（源码 common.mk:14,29；METAX 为空）；`memory/global_latency/Makefile` 编的是 `global_latency_sweep.cu` 而非 `global_latency.cu`。
- **编译缺口**：`l2_lat_roofline.cu` include 不存在的 `hw_def/hw_def.h` 且注释掉本地 `deviceQuery.h` 后仍用 `gpuErrchk`；同目录 `build.sh`/`plot.py` 仍引用旧文件名 `mem_lat_roofline.*`、`-lcudar`、1400 与 x/600；`global_latency.cu`/`global_latency_sweep.cu`/`d2d_memcpy.cu` 引用未定义的 `gNumSM`/`gWarpSize`/`gCoreFrequency`/`kNumSM`/`InstPerThread`/`bw`；`shared_latency.cu` 用未定义 `gMaxSharedMem`（应 `gDeviceParams.MaxSharedMem`）；`wmma_align.cu` 重定义 `kWarpSize=32`；`kernel_launch.cu` 只含 cuda.h/stdio 仍用 `sqrt`、用 PTX `nanosleep.u32 1000`、stream 未销毁；`scheduler.cu` 局部 const 遮蔽同名全局量。
- **方法学**：7 处恒假 sink（`global_latency.cu:68`、`global_latency_sweep.cu:76`、`global_strided_1sm.cu:33`、`global_strided_full.cu:25`、`scheduler.cu:46`、`wmma_flops.cu:48`、`wmma_latency.cu:46`）；`dram_bandwidth.cu:30` 数据相关 guard 但 sink 缓冲仅 `kWarpSize*sizeof(DataType)` 与写索引不匹配；`l2_lat_roofline.cu:21-33` 用 32 MiB 数组（大于 C500 8MB L2）且注释按 40MB L2；`global_strided_1sm.cu` 在 METAX 下请求 `32*64=2048` threads/block（超过 SUMMARY 的 1024）；`wmma_maxflops.cu:84` 用 half 累加、`:147` 未乘 warp 数；`wmma_align.cu:57-58` 的 store 16×8 远超 32 元素缓冲；`kernel_launch.cu` 的 `workUnits/1000` 依赖 nanosleep=1us 假设。
- **口径**：`dram_bandwidth.cu:49,70`、`d2d_memcpy.cu:125`、`global_strided_1sm.cu:123`、`global_strided_full.cu:69,87` 用 MiB/ms 标 GB/s；`global_latency_sweep.cu:135` 用 GiB/s 标 GB/sec；`d2d_memcpy` 只计单向；`l2_lat_roofline.cu:164` 的 bytes/(ms*1e6) 为正确十进制 GB/s；`shared_latency.cu:97` B/cycle 正确；`float_maxflops` 无 warmup 且循环不变乘可能折叠；`cudaDeviceQuery.h:83` 与 l2 局部 `deviceQuery.h:8` 硬编码 1125/1410 MHz。
- **前提**：在修复上述问题并保留原始输出前，不应引用该套件声称任何吞吐/延迟/带宽/占用率实测；参考表数值不能当运行产物。

## 源仓指标解释与验收纪律

`wiki/ref/profiling-tools.md:9-26` 列出源仓工具链与选择顺序：

| 工具 | 粒度/方法 | 用途 |
|---|---|---|
| Compiler Explorer | 指令级/静态 | 看汇编、Occupancy 报告、`ldp`/PM、访存位宽、重排 |
| AP 时钟计数器 | kernel 段/插桩 | 分段计时（`__builtin_mxc_get_time`），注意编译器重排 |
| Perf Counter | kernel 级/采样 | 硬件性能计数器，结合性能建模 |
| mcTracer | 应用级/事件追踪 | 多进程/多卡事件、同步/协同、判断 GPU kernel 还是 CPU 调度 |
| mcProfiler | kernel 级/统计采样 | kernel 指标 + Roofline，判断计算/访存瓶颈 |
| Cycle Trace | 指令级/硬件采样 | 每周期指令发射、Wave 分发、PEU 利用率、bank conflict/延迟隐藏 |

- **工具选择建议**：mcTracer 初筛最耗时活动 → mcProfiler 看 Roofline/指标定瓶颈 → Cycle Trace 看指令级行为（bank conflict、延迟隐藏）→ Compiler Explorer + AP 时钟计数器验证编译器行为/微架构假设。
- **指标解释边界（`performance-metric-interpretation.md:9-16`）**：单个指标只提供信号，不能独立证明根因；必须结合 kernel 类型、shape、源码、汇编与优化前后 A/B；mcProfiler 的 stall layout 是 issue-side 统计信号，不等同于 per-warp stall reason；Roofline 判断回答“理论上限在哪里/离多远”，不直接给出唯一代码修改；shared-memory stall 不能单独证明 bank conflict，应优先看 access efficiency 与 conflict cycles。
- **反例与验收纪律**：`optimization-pitfalls.md:19-43` 列出性能反例（warmup 污染、__restrict__ 回退、ILP unroll 无收益、shared 向量宽度过大、tile 过大、过度 barrier、重复 global load、atomic 争用）与正确性反例（32-bit shuffle mask、向量 load 元素数误判、尾块 predicator 不完整、shared 未初始化、低精度转换顺序）；`precision-guard.md:53-69` 要求按 dtype 设容差、覆盖对齐/非对齐/边界/特殊值、与 scalar/参考版本对比、看误差分布、correctness 通过后再记录性能。

## 复测与晋升边界

- **当前证据状态**：源仓无参考值对应的原始输出/CSV/复测日期；本卡未运行编译/设备探测/基准；本卡没有新实测或硬件观测 claim。要把参考值晋升为可引用的一手观测，至少需要：
  1. **修套件**：修 Makefile/flags、补 Makefile/头文件/未定义符号、修正 sink/单位/数组尺寸/线程数，保持改动可追溯。
  2. **记录环境**：目标机设备属性（torch/cuda 属性、`mx-smi --show-dpm all`/`--show-clock`、`mxcc --version`、SDK/驱动/框架版本、频率状态）；不要沿用 `_METAX` 硬编码 1125 或局部头 1410。
  3. **固定协议**：固定 shape/输入/seed/编译 flags；预热后多次重复，报告 mean/median/min/stddev 与相对标准差；区分 kernel 内 `clock64` 周期与 event 墙钟/launch 开销。
  4. **统一口径**：带宽写明单向/读写双向与十进制 GB/s（`bytes/(ms*1e6)`；MiB/ms 需 ×1.048576；GiB/s 不等于 GB/s）；FLOP 乘实际 warp/wave 数并说明累加精度；峰值公式输入单位（MHz/bit）显式给出。
  5. **校验**：与 scalar/参考实现对比，覆盖 tail/边界/特殊值，确认正确性后再记录性能；保留原始输出与时间戳。
- **复发风险**：`roofline/README.md:19-35` 的示例输出（108 个计算单元、block 512、1326/1454/1574 GB/s、123.45 flop/clk/SM、18.799 TFLOPS）是另一平台记录（README.md:46 也要求替换 roofline.py 数据）；不可写成 C500 或任何目标平台数字。

## 适用条件与反例

- **不能把文档表当实测**：`c500-architecture.md:144-155` 的参考表没有原始产物，且三个“测试程序”目录不存在；同页 `:85` 与 `:155` 的 GB/s vs B/cycle 单位冲突未消解。
- **不能混用频率/寄存器/shared 口径**：955 MHz（`maca_c500.json`、`maca-hw-limitations`）、1125 MHz（`SUMMARY` 峰值公式、`cudaDeviceQuery.h` 硬编码/注释）、1410 MHz（l2 局部头）并存；`maca_operator_skill/.../c500.md:22` 的 64K 32-bit 与 `maca_c500.json:19` 的 16KB/block，而架构页 `c500-architecture.md:79,91-95` 的 shared 64KB/AP、MTREG 2048（2048-bit/MTREG）+STREG 3200/AP（按位宽折算 MTREG 为 131072×32-bit/AP）均未在源仓对账。旧 Wiki 运行时记录的 65536 B AP/block、131072 寄存器只作既有 [c500](c500.md) 来源对照，不是本源仓证据。
- **不能把 C500 口径外推到 C550/C600-U**：源仓没有 C550 架构页或任何主机实测，C600-U 更无证据；C550 仅看 [c550](c550.md) 与 [c500-to-c550](../../../kernel/shared/interoperability/c500-to-c550.md) 的继承/验证边界。
- **不能把工具/参考实现替成知识结论**：profiling 工具输出是指标信号，不是根因；`README.md` 的示例输出、源仓脚本常量与 `maca_operator_skill` 的经验页都不能替代带环境的测量记录。

## 带宽微测阶梯与 GEMV 字节口径

- 带宽微测阶梯：先用两读一写的向量加估计有效带宽，再依次测归约的交错寻址、连续活跃线程、递减步长、读入合并、多项累加与波内 shuffle；保持 N 和计时区间不变。
- 矩阵向量乘（GEMV）用矩阵读取字节估算主要流量，并另算向量复用与输出；向量和输出不能当作第二份矩阵计入。
- 参考样例（共享知识，固定 commit 47faf935）：N=1048576 的 FP32 向量加若耗时 12 μs，有效带宽约 1048.576 GB/s；矩阵 [1024,1024] 乘向量仅矩阵就有 4194304 B（来源：`all/metax-c500/c500-bandwidth-ladder.md`）。

## VectorAdd 操作数交换与噪声底筛查

- FP32 向量长 1048576，交换 `add_f32` 的源操作数；各做 31 对 A/A 与 A/B 交错测量，并按 AB、BA 拆分检查顺序偏差。
- 历史汇总：A/A 为 -0.275%，A/B 为 +0.026%，95% bootstrap 区间 [-0.234%, +0.172%]（包含 0），AB 为 -0.086%，BA 为 +0.065%；方向不稳定，仅 14/31 对更快，该负例不支持继续投入操作数交换优化。缺逐对时长，不能重算区间。
- 离线核对构造 `x[i]=i%8`、`y[i]=1-x[i]`，交换前后每项应精确为 1。该负例说明操作数交换不值得进一步优化（来源：`all/metax-c500/metax-c500-vector-add-noise-floor.md`）。

## 证据与验证边界

- 本卡所有内容来自 `metax_agent4kernel_all-master` 的源文件（`sources/evidence/agent4kernel-hw/manifest.tsv` 记录路径/SHA-256/行数；来源登记见 `sources/registry/agent4kernel-all.yaml`，未造 commit）。
- 未编译、未运行、未连接设备、未产生任何新测量；没有实验结果/硬件观测 claim。未复制原文源码或大表，只引用常量名、行号、简短数值。
- 范围：仅 C500 源仓参考值与微基准/工具纪律；roofline 迭代方法学与指标公式见 [roofline-and-metric-interpretation](../../../kernel/shared/guides/roofline-and-metric-interpretation.md)，本卡只引用其通用概念；C550/C600-U 不在范围内。

## 相关卡与参考

- [c500-microbenchmark-suite](../../../kernel/shared/guides/c500-microbenchmark-suite.md) · [gpu-microbenchmark-methodology](../../../kernel/shared/guides/gpu-microbenchmark-methodology.md)
- [hw-c500](c500.md) · [c550](c550.md) · [memory-hierarchy](memory-hierarchy.md) · [matrix-compute](matrix-compute.md) · [maca-execution-model](maca-execution-model.md)
- [c500-constraints-cheatsheet](c500-constraints-cheatsheet.md) · [hardware-conflict-register-and-verification-plan](hardware-conflict-register-and-verification-plan.md) · [metax-hardware-overview-and-support-matrix](metax-hardware-overview-and-support-matrix.md)
- [roofline-and-metric-interpretation](../../../kernel/shared/guides/roofline-and-metric-interpretation.md)（需要指标公式与根因解释边界时跳转）· [roofline-and-arithmetic-intensity](../../../inference/shared/concepts/roofline-and-arithmetic-intensity.md) · [occupancy-tuning](../../../kernel/shared/optimizations/occupancy-tuning.md) · [memory-bound](../../../kernel/shared/runbooks/memory-bound.md)
- 来源定位：`metax_kernelopt_wiki/wiki/arch/c500-architecture.md:72-87,144-165`，`metax_kernelopt_wiki/wiki/code/microbenchmark/**`，`metax_kernelopt_wiki/wiki/ref/{profiling-tools,performance-metric-interpretation,optimization-pitfalls}.md`，`metax_kernelopt_wiki/wiki/guide/precision-guard.md:53-69`，`metax_kernelopt_wiki/wiki/code/2.reduction/roofline/README.md:19-35`，`metax_kernelopt_wiki/wiki/index.md:44-48`，`maca_kernel_optimize_assistant/skills/maca_operator_skill/references/hardware/c500.md:16-23`，`vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/hardware_specs/maca_c500.json:13-23`（本地清单 `sources/evidence/agent4kernel-hw/manifest.tsv`）。
