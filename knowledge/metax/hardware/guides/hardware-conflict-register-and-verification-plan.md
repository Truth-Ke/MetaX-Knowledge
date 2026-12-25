---
type: Guide
title: MetaX 硬件冲突登记与验证计划：频率/带宽/shared/寄存器/AP/MMA 顺序/空 stub 与最小核对办法
description: 汇总 metax_agent4kernel_all-master 源仓内部仍并列的硬件与模板冲突，每条给出 相对路径:行段 的双方/多方来源、当前处理状态与最小验证办法：核心频率 1125/955/1410 与 C550 1500 注释、HBM ~1843GB/s vs 1843 B/cycle vs 1.55TB/s vs 1.2TB/s 理论/600-800 有效、shared 64KB/AP vs 16KB/block、寄存器 131072/512KB vs 64K、STREG 104 vs 256、DPC 13 vs 13-14 AP、L2 8MB vs 32MiB 数组/40MB 注释、index 13 程序 vs 16 .cu/缺失目录、RuntimeActiveWarp 的未定义 SharedActiveWarp、MMA 操作数 a-first/b-first 与 cp_async_fenc 空 stub、C588 330 已批准修复；给出设备查询/头文件审计/编译探针/非对称单测/修正微基准的验证计划，不擅自裁决。
tags:
- task.validation
- task.lookup
- task.debugging
- topic.hardware
- topic.performance
- topic.compilation
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: src-conf-devq
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/common/include/cudaDeviceQuery.h#L78-L83
  role: header
- key: src-conf-summary
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L7-L32
  role: reference
- key: src-conf-summary-formula
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L54-L66
  role: reference
- key: src-conf-maca-json
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/hardware_specs/maca_c500.json#L1-L49
  role: constraint
- key: src-conf-maca-arch
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/maca-c500-architecture.md#L45-L70
  role: reference
- key: src-conf-maca-arch-dpc
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/maca-c500-architecture.md#L123-L141
  role: reference
- key: src-conf-maca-kopt
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/maca-kernel-optimization.md#L32-L60
  role: reference
- key: src-conf-maca-quick
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/maca-quick-ref.md#L7-L31
  role: reference
- key: src-conf-maca-quick-formula
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/maca-quick-ref.md#L50-L56
  role: reference
- key: src-conf-maca-hwlim
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/maca-hw-limitations.md#L52-L59
  role: reference
- key: src-conf-maca-opt-guide
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/maca-c500-optimization-guide.md#L1-L34
  role: reference
- key: src-conf-op-hw
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/hardware/c500.md#L16-L23
  role: reference
- key: src-conf-wiki-arch
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L72-L99
  role: reference
- key: src-conf-wiki-arch-bench
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L144-L156
  role: reference
- key: src-conf-wiki-arch-dpc
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L198-L205
  role: reference
- key: src-conf-wiki-hwlim
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/hw-limitations.md#L52-L59
  role: reference
- key: src-conf-wiki-index
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/index.md#L44-L48
  role: reference
- key: src-conf-l2-cu
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/cache/l2_lat_roofline/l2_lat_roofline.cu#L21-L33
  role: implementation
- key: src-conf-l2-devq
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/cache/l2_lat_roofline/deviceQuery.h#L8-L8
  role: header
- key: src-conf-occ
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L46-L60
  role: reference
- key: src-conf-kernel-utils
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/kernel_utils.h#L22-L23
  role: implementation
- key: src-conf-kernel-utils-stub
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/kernel_utils.h#L1-L13
  role: implementation
- key: src-conf-tmp-cute
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L71-L77
  role: implementation
- key: src-conf-tmp-use
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_use.cuh#L18-L20
  role: implementation
- key: src-conf-mccl-contract
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/references/execution-contract.md#L11-L24
  role: constraint
- key: src-conf-mccl-skill
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/SKILL.md#L45-L54
  role: constraint
- key: src-conf-glossary
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/glossary.md#L11-L13
  role: reference
- key: src-conf-mma-builtins
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/maca-builtins.md#L157-L158
  role: reference
- key: src-conf-mma-quickref
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/raw/GEMM_Builtin_Quick_Reference.md#L8-L9
  role: reference
- key: src-conf-mma-bf16guide
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/raw/BF16_GEMM_Arow_Bcol_Guide.md#L9-L9
  role: reference
- key: src-conf-mma-vs-call
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L20-L33
  role: reference
- key: src-conf-mma-vs-tile
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L330-L339
  role: reference
- key: src-mb-mma-list
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/maca-builtins.md#L17-L27
  role: reference
- key: src-mb-conv-list
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/maca-builtins.md#L72-L89
  role: reference
- key: src-mb-conv-soft
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/maca-builtins.md#L219-L238
  role: reference
- key: src-mb-quickref
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/raw/GEMM_Builtin_Quick_Reference.md#L8-L12
  role: reference
- key: src-mb-bf16guide
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/raw/BF16_GEMM_Arow_Bcol_Guide.md#L6-L35
  role: reference
- key: src-mb-mma-order-call
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L20-L33
  role: reference
- key: src-mb-mma-order-tile
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L330-L339
  role: reference
- key: src-mb-inventory-conv1
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/raw/MACA_Builtin_API_Inventory.md#L52-L54
  role: reference
- key: src-mb-inventory-conv2
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/raw/MACA_Builtin_API_Inventory.md#L83-L83
  role: reference
- key: src-mb-gemm-opt-conv
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/gemm-optimization.md#L106-L114
  role: reference
- key: src-mb-mma-example
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/maca-builtins.md#L157-L158
  role: reference
- key: src-conf-wiki-arch-peu
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L45-L61
  role: reference
aliases:
- hardware conflict register
- MetaX 硬件冲突登记
- C500 conflict verification
- 频率 955 1125 1410
- shared 64KB 16KB
- MMA operand order conflict
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: conflict-clock-frequency
  kind: code
  section: 冲突登记表
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - src-conf-devq
  - src-conf-summary-formula
  - src-conf-maca-json
  - src-conf-maca-quick
  - src-conf-wiki-hwlim
  - src-conf-maca-hwlim
  - src-conf-l2-devq
  - src-conf-maca-quick-formula
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/common/include/cudaDeviceQuery.h#L78-L83
  note: 核心频率冲突（全部源码常量/注释/文档，无锁频实测）：cudaDeviceQuery.h:78-83 在 `_METAX` 下 CoreFrequency 硬编码 1125，注释称来自 mx-smi --show-dpm all 的最大 xcore 行并写典型 C500=1125、C550=1500 MHz；SUMMARY.md:59（及 maca-quick-ref.md:55）峰值公式用 1125 MHz；maca-hw-limitations.md:56 与 wiki/arch/hw-limitations.md:56 用 ~955MHz 估算约 1200 B/cycle；maca_c500.json:13 写 frequency_mhz=955；l2_lat_roofline/deviceQuery.h:8 写 CLK_FREQUENCY=1410。当前状态未消解；需目标机 `mx-smi --show-dpm all`/`--show-clock` 与设备属性实查并记录。
- id: conflict-bandwidth
  kind: config
  section: 冲突登记表
  scope:
    platforms:
    - c500
  evidence:
  - src-conf-maca-json
  - src-conf-op-hw
  - src-conf-maca-opt-guide
  - src-conf-maca-hwlim
  - src-conf-maca-arch
  - src-conf-wiki-arch
  - src-conf-wiki-arch-bench
  - src-conf-summary
  - src-conf-l2-cu
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/hardware_specs/maca_c500.json#L13-L23
  note: HBM/DRAM 带宽与单位冲突：c500-architecture.md:85 存储表写 DRAM ~1843GB/s，同页 :155 微基准表写 DRAM Bandwidth 1843 B/cycle（同工作台单位冲突）；SUMMARY.md:25 写 DRAM Bandwidth ~1843 B/cycle；maca_c500.json:15-17 写理论 1.2 TB/s、有效 600-800 GB/s；maca-c500-optimization-guide.md:30 写 1.2 TB/s 理论、~600-800 GB/s 有效，:8 写频率 955MHz；maca_operator_skill hardware/c500.md:18 写 HBM 约 1.55 TB/s；maca-hw-limitations.md:56 写 ~955MHz 下约 1200 B/cycle；maca-c500-architecture.md:55 写 DRAM ~1843B/cycle。l2_lat_roofline.cu:21-33 的 32 MiB 数组与 40MB L2 注释又提供另一种容量假设。未解决；需修正单位/协议后用同机微基准复核，不能取平均或任选其一。
- id: conflict-shared-registers-ap
  kind: config
  section: 冲突登记表
  scope:
    platforms:
    - c500
  evidence:
  - src-conf-maca-json
  - src-conf-maca-quick
  - src-conf-op-hw
  - src-conf-maca-arch
  - src-conf-maca-kopt
  - src-conf-wiki-arch
  - src-conf-glossary
  - src-conf-wiki-arch-dpc
  - src-conf-maca-opt-guide
  - src-conf-maca-arch-dpc
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/hardware_specs/maca_c500.json#L18-L27
  note: shared/寄存器/AP 计数冲突：shared 容量 maca_c500.json:18-19 写 total 64KB、max per block 16KB，maca-c500-optimization-guide.md:9 同写 total 64KB/max 16KB per block，而 c500-architecture.md:79 写 64KB/AP（需实测区分 AP 总量与 per-block 上限/分配粒度）；寄存器 c500-architecture.md:91-95 写 STREG 3200/AP+MTREG 2048/AP（2048-bit/MTREG=131072×32-bit/AP），maca-c500-architecture.md:51 写 512KB/AP (64 lane×2048×32-bit)，maca_operator_skill hardware/c500.md:22 写 64K 32-bit registers，maca_c500.json:25 只写 max_mt_reg_per_warp=256；per-wave STREG maca-quick-ref.md:22 写 256，c500-architecture.md:99 写 104；L1/L2 line maca_c500.json:22/opt-guide:31 写 L1 1024 B，c500-architecture.md:84 写 L2 128 B（层级不同但常被混用）；DPC/AP c500-architecture.md:198-205 与 maca-c500-architecture.md:125-128 写最多 13-14 AP/DPC 与 4×13×8=416 PEU(104 AP)，glossary.md:12 写每 DPC 13 AP。全部保留，需设备查询/头文件/内存分配测试裁决。
- id: conflict-mma-operand-and-stub
  kind: code
  section: 冲突登记表
  scope:
    platforms:
    - c500
  evidence:
  - src-conf-kernel-utils
  - src-conf-kernel-utils-stub
  - src-conf-tmp-cute
  - src-conf-tmp-use
  - src-conf-mma-builtins
  - src-conf-mma-quickref
  - src-conf-mma-bf16guide
  - src-conf-mma-vs-call
  - src-conf-mma-vs-tile
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/kernel_utils.h#L22-L23
  note: 手写模板同名 `__builtin_mxc_mma_16x16x16bf16` 操作数顺序冲突：kernel_utils.h:23 调用 `(b[stage][n][k], a[stage][m][k], accum[m][n])`（b-first）；tmp_cute_ori.cuh:77 与 tmp_use.cuh:20 调用 `(a, b, c)`（a-first）；源仓文档也分裂：maca-builtins.md:157-158 与 MMA 对照文档 :20/:32/:337 为 b-first，GEMM_Builtin_Quick_Reference.md:8-9 与 BF16_GEMM_Arow_Bcol_Guide.md:9 为 a-first。同名宏/调用同一仓内不统一。另 kernel_utils.h:3 的 `cp_async_fenc()` 展开为 asm 空语句 `asm(";--------------")`，LDS/STS 只是在其前后插入该空 asm，tmp_cute_ori.cuh:71-74 的 LDS_OFS 也用同样空 asm；这是同步 stub 不是真实 fence。未做编译/非对称单测前不得统一改写调用点或把空宏当同步保证；详见 matrix-compute。
- id: conflict-index-missing-programs-l2
  kind: code
  section: 冲突登记表
  scope:
    platforms:
    - c500
  evidence:
  - src-conf-wiki-index
  - src-conf-wiki-arch-bench
  - src-conf-wiki-arch
  - src-conf-l2-cu
  - src-conf-l2-devq
  locator: metax_kernelopt_wiki/wiki/index.md#L44-L48
  note: 微基准索引与仓内文件不符：wiki/index.md:48 写 13 个测试程序，目录实有 16 个 .cu（15 个 Makefile，wmma_align 无 Makefile；本卡文件清点）；c500-architecture.md:146-155 的测试程序列引用 cache/l2_latency、cache/l2_bandwidth、memory/dram_latency 三个不存在目录。l2_lat_roofline.cu:21-33 用 32 MiB 指针数组（32*1024*1024/8 个 uint64）且注释写 40MB L2、512MB 与“ArraySizeMax<L2_SIZE”，与 c500-architecture.md:84 的 L2 8MB 冲突；同目录 deviceQuery.h:8 写 1410MHz。需修正索引/程序与数组尺寸后再引用。
- id: conflict-occupancy-formula
  kind: doc
  section: 冲突登记表
  scope:
    platforms:
    - c500
  evidence:
  - src-conf-occ
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L46-L60
  note: kernel-optimization.md:48-52 给出 StaticActiveWarp=min(floor(2048/mtreg),floor(800/streg)) 与 RuntimeActiveWarp=min(ceil(blockDim/64)×ceil(gridDim/AP), SharedActiveWarp, StaticActiveWarp)，但源文件未定义 SharedActiveWarp，且 gridDim/AP 的语义/量纲未解释；同时同文件 :56-60 的最佳实践使用另一种口径（每 AP 8 active warps/AP=25%）。保留为 source-reported 近似与缺口，不得用它替代静态公式或编译器占用率报告。
- id: conflict-mccl-c588-fix
  kind: doc
  section: 冲突登记表
  scope:
    platforms:
    - unknown
  evidence:
  - src-conf-mccl-contract
  - src-conf-mccl-skill
  locator: metax_atomic_skills/skills/mccl-single-node-performance-check/references/execution-contract.md#L13-L15
  note: MCCL 非四卡阈值中 C588=330 GB/s 是针对来源摘要冲突的“已批准修复”，契约明确不得继续采用旧摘要 65 GB/s（SKILL:48 同述）；C550 非四卡 65 GB/s 保持为独立配置值。该条目是已记录的配置决策/来源冲突修复，不是硬件实测；C588 不在本仓平台枚举中。
- id: conflict-verification-plan
  kind: doc
  section: 验证计划（最小实验/审计）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - src-conf-devq
  - src-conf-maca-json
  - src-conf-wiki-arch
  - src-conf-kernel-utils
  - src-conf-occ
  - src-conf-mccl-contract
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L72-L99
  note: 最小验证计划：(1) 目标机设备查询与时钟记录：读设备属性 name/warpSize/multiProcessorCount/maxThreadsPerMultiProcessor/maxThreadsPerBlock/sharedMemPerMultiprocessor/PerBlock/regsPerMultiprocessor/l2CacheSize/memoryClockRate/memoryBusWidth 与 `mx-smi --show-dpm all`/`--show-clock`，裁决频率、AP 数（13 vs 13-14→104）、L2 容量、shared 16KB vs 64KB；用静态/动态 shared 小测试确认 per-block 实际可用上限与分配粒度；记录 SDK/mxcc/driver。(2) 头文件审计与编译探针：在目标 SDK 头中检索 `__builtin_mxc_mma_16x16x16bf16` 等签名/宏与 `__builtin_mxc_cvt_f32tobf16*`/`byte_perm` 定义，记录头文件 SHA-256 与 mxcc 版本及 `__MACA_ARCH__` 预处理输出；不把 wiki/副本当最终依据。(3) 非对称 MMA 单测：用非对称小矩阵（A≠B，如 A=1/B=2 或非交换值）分别编译 a-first 与 b-first 调用，16×16×16/tf32/i8 等覆盖，与 CPU 参考比对并做逐位/容差检查，同时验证转换 builtin 与软件宏的数值等价性及空 stub 是否影响同步。(4) 修正微基准后复测：按 gpu-microbenchmark-methodology 修 sink/单位/数组/线程/缺失符号，固定设备/频率/flags/输入，warmup+重复统计，重测延迟/带宽/占用率并与参考表对比。(5) 编译资源报告：用 `--resource-usage` 获取寄存器/共享内存/spill，核对 occupancy 公式与 RuntimeActiveWarp 缺口。(6) 验收配置：对 MCCL/mxvs/xcore 阈值仅做配置一致性检查（确认单位与版本），不把门限当性能数据；所有新结果另立观测卡并保留原始输出，未完成前继续并列。
- id: conflict-boundaries
  kind: doc
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - src-conf-maca-json
  - src-conf-wiki-arch
  - src-conf-kernel-utils
  - src-conf-mccl-contract
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/hardware_specs/maca_c500.json#L1-L49
  note: 反例：按文档权威或数量投票直接裁决冲突；把 1843 B/cycle 当 GB/s；把 C550 1500MHz 注释当 C550 实测；把 C588 330 修复套给 C550 或把 C550 65 当性能结论；未做头文件/单测就统一 MMA 操作数顺序；把 cp_async_fenc 空 stub 当同步保证；把 RuntimeActiveWarp 当精确公式；把 wiki/脚本常量当实测。冲突项在获得目标头文件/设备/编译/单测证据前保持并列，未造 commit，无实测。
- id: matrix-source-builtin-list
  kind: doc
  section: 源仓 builtin 与转换冲突补充
  scope:
    platforms:
    - c500
  evidence:
  - src-mb-mma-list
  - src-mb-quickref
  - src-mb-bf16guide
  - src-mb-conv-list
  locator: metax_kernelopt_wiki/wiki/ref/maca-builtins.md#L17-L27
  note: 源仓 maca-builtins.md:17-27 的 MMA 速查表列出 16x16x16f16/bf16、16x16x8tf32、16x16x16i8、16x16x16i8_clamp、16x16x32i8、16x16x4f32、16x16x4f64、16x16x32bf8、16x16x32f8，并在 :27 另列 __builtin_mxc_mma_f16_16x16x16f16（表内未给输入类型）；GEMM_Builtin_Quick_Reference.md:8-12 声明 f16/bf16 原型为 (v4f16 a, v4f16 b, v4f32 c) -> v4f32、tf32/i8 为对应 a/b/c 形参；BF16_GEMM_Arow_Bcol_Guide.md:9 调用 __builtin_mxc_mma_16x16x16bf16(a_frag, b_frag, c_frag)。这些只是源仓文档接口清单，非 SDK 头审计；f16 变体语义未由这些行定义。
- id: matrix-source-cvt-conflict
  kind: doc
  section: 源仓 builtin 与转换冲突补充
  scope:
    platforms:
    - c500
  evidence:
  - src-mb-conv-list
  - src-mb-conv-soft
  - src-mb-inventory-conv1
  - src-mb-inventory-conv2
  - src-mb-gemm-opt-conv
  locator: metax_kernelopt_wiki/wiki/ref/maca-builtins.md#L72-L89
  note: 源仓同一工作区对 F32→BF16 转换自相矛盾：maca-builtins.md:76-78 列出 __builtin_mxc_cvt_f32tobf16、__builtin_mxc_cvt_f32tobf16_fast、__builtin_mxc_cvt_pk_f32tobf16，:79-87 另有 bf16_to_f32/f32_to_bf16 等；raw/MACA_Builtin_API_Inventory.md:52-54 列 cvt_f32tobf16/_fast/cvt_f32totf32，:83 列 cvt_pk_f32tobf16；但 maca-builtins.md:219 与 wiki/optimize/gemm-optimization.md:112 写 F32→BF16 为软件实现（舍入+byte_perm），maca-builtins.md:232-238 给出 CVT_F32X2_TO_BF16X2 软件宏（RNE 位运算 + __builtin_mxc_byte_perm(0x03020706)）。本卡不裁决硬件转换 builtin 是否存在或可用，需按目标 SDK 头审计与 0/±正常/极值/NaN/Inf/tie 数值探针核实；启用前不要把 software-only 结论或 builtin 列表任一当成全平台事实。
- id: matrix-source-operand-order
  kind: doc
  section: 源仓 builtin 与转换冲突补充
  scope:
    platforms:
    - c500
  evidence:
  - src-mb-mma-list
  - src-mb-quickref
  - src-mb-bf16guide
  - src-mb-mma-order-call
  - src-mb-mma-order-tile
  - src-mb-mma-example
  locator: metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L20-L33
  note: 源仓对 __builtin_mxc_mma_16x16x16bf16 操作数顺序给出互相矛盾的调用：GEMM_Builtin_Quick_Reference.md:8-9 声明 (a, b, c) 且 BF16_GEMM_Arow_Bcol_Guide.md:9 用 (a_frag, b_frag, c_frag)（a-first）；maca-builtins.md:157-158 示例用 (b[stage][n][k], a[stage][m][k], accum[m][n])（b-first）；MMA 对照文档 :20 列出参数 b、a、accum，:32 引用 kernel_utils.h:23 的 (b, a, accum) 宏，:337 再次用 (b[n][k], a[m][k], accum)（b-first）。同一源仓文档/示例不统一，不能从文档约定推断头文件实参顺序；需目标 SDK 头签名审计与非对称矩阵最小正确性单测，未裁决前不得统一改写调用点。
- id: conflict-peu-warp-range
  kind: config
  section: 冲突登记表
  scope:
    platforms:
    - c500
  evidence:
  - src-conf-wiki-arch-peu
  - src-conf-maca-json
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/hardware_specs/maca_c500.json#L5-L12
  note: PEU 驻留 wave 数口径冲突：c500-architecture.md:45-61 写每 PEU 可容纳 8 个 resident Wave（每个 Wave 有独立 PC）；maca_c500.json:5-12 写 peu_per_ap=4、warps_per_peu="2-8"（字符串范围而非精确容量）。两者未对账，需目标机占用率/编译器资源报告确认；不要把 "2-8" 简写成 2 或 8 的实测容量，也不要覆盖架构页的 8 resident waves 口径。
---
# MetaX 硬件冲突登记与验证计划：频率/带宽/shared/寄存器/AP/MMA 顺序/空 stub 与最小核对办法

**直接结论**：源仓内部多组硬件/模板口径仍并列未决；本卡逐项登记双方来源与最小验证办法，不选边、不造实测。

本卡登记本地只读工作区 `metax_agent4kernel_all-master` 内部**仍并列未决**的硬件/模板口径冲突，以及每项的最小验证办法；它不选边、不造实测。来源文件哈希/行数见 `sources/evidence/agent4kernel-hw/manifest.tsv`，来源登记 `sources/registry/agent4kernel-all.yaml`。已有卡中记录的旧 Wiki/外部来源冲突（如 C600-U xcore1500/xcore1600、旧 Wiki 与 mcoplib 的差异）见 [compiler-targets](compiler-targets.md)、[matrix-compute](matrix-compute.md) 与 [metax-hardware-model-lookup](metax-hardware-model-lookup.md)，本卡只列源仓内部可回查的新增/对照冲突。

## 冲突登记表

| # | 主题 | 来源 A（相对路径:行） | 来源 B/C（相对路径:行） | 当前状态与处理 | 最小验证 |
|---|---|---|---|---|---|
| 1 | 核心频率 | `microbenchmark/common/include/cudaDeviceQuery.h:78-83` `_METAX` 硬编码 1125 MHz，注释写 C500 1125/C550 1500 | `SUMMARY.md:59`、`maca-quick-ref.md:55` 公式用 1125；`hw-limitations.md:56`（及 `maca-hw-limitations.md:56`）~955MHz；`maca_c500.json:13` 955；`l2_lat_roofline/deviceQuery.h:8` 1410 | 并列；1125 是硬编码/注释，955 是文档/脚本，1410 是局部遗留头 | 目标机 `mx-smi --show-dpm all`/`--show-clock` + 设备属性；记录锁频/负载状态 |
| 2 | HBM/DRAM 带宽与单位 | `c500-architecture.md:85` 存储表 `~1843GB/s` | 同页 `:155` 微基准表 `1843 B/cycle`；`SUMMARY.md:25` `~1843 B/cycle`；`maca_c500.json:15-17` 1.2TB/s 理论+600-800GB/s 有效；`maca-c500-optimization-guide.md:30` 同；`maca_operator_skill/.../c500.md:18` 约 1.55TB/s；`hw-limitations.md:56` ~955MHz 下约 1200 B/cycle；`maca-c500-architecture.md:55` ~1843B/cycle | 并列；单位/时钟/有效 vs 理论/推导 vs 实测未分清 | 修好微基准 sink/单位/数组后用锁定协议复测；明确十进制 GB/s、单向/双向与频率 |
| 3 | shared 容量 | `c500-architecture.md:79` 64KB/AP；`maca-c500-architecture.md:52` 64KB/AP | `maca_c500.json:18-19` total 64KB / max per block 16KB；`maca-c500-optimization-guide.md:9` total 64KB / max 16KB per block | 并列；AP 总量与 per-block 上限/分配粒度可能不同但源仓未说明 | 目标机设备属性 + 静态/动态 shared 分配探测（1KB 步进到失败） |
| 4 | 寄存器容量与类型 | `c500-architecture.md:91-95` STREG 3200/AP + MTREG 2048/AP（2048-bit/MTREG=131072×32-bit/AP）；`maca-c500-architecture.md:51` 512KB/AP（64 lane×2048×32-bit） | `maca_operator_skill/.../c500.md:22` 64K 32-bit registers；`maca_c500.json:25` 只列 max_mt_reg_per_warp=256；`maca-kernel-optimization.md:43` 向量寄存器/AP=2048×64×32-bit | 并列；MTREG/STREG 分账与“64K 32-bit”总数口径不同 | SDK 头/编译器资源报告（`--resource-usage`）+ 目标机 `regsPerMultiprocessor`；核对 MTREG/STREG 单位 |
| 5 | 每 wave STREG 上限 | `c500-architecture.md:99` 最多 104 STREG | `maca-quick-ref.md:22` Max streg/Warp = 256 | 并列；104 与 800/PEU 预算自洽，256 疑为陈旧副本 | 头文件/编译器 occupancy 报告或官方状态码文档；核对公式 floor(800/streg) |
| 6 | L1/L2 line 与容量 | `c500-architecture.md:84` L2 8MB、L2 line 128B；`c500-architecture.md:144-155` 参考表 | `maca_c500.json:22` L1 line 1024B；`maca-c500-optimization-guide.md:31` L1 line 1024B；`l2_lat_roofline.cu:21-33` 32 MiB 数组/40MB L2 注释 | 并列；L1 与 L2 line 是不同层级但文档常混用；32MiB 数组大于 8MB L2 | 设备属性 l2CacheSize；针对性 stride/size 延迟曲线；明确层级 |
| 7 | DPC/AP 计数 | `c500-architecture.md:198-205` 8 DPC、每 DPC 最多 13-14 AP、4×13×8=416 PEU(104 AP) | `glossary.md:12` 每 DPC 13 个 AP（8×13=104）；`maca-c500-architecture.md:125-128` 13-14 AP、4×13×8=416（104 AP） | 并列；“最多 13-14”与 104/8=13 的算术不自洽 | 目标机 `multiProcessorCount` 实查（104 或其他）；记录 SKU 与 SKU 变体 |
| 8 | 微基准索引/程序缺失 | `wiki/index.md:48` “13 个测试程序” | `c500-architecture.md:152-154` 引用 `cache/l2_latency`、`cache/l2_bandwidth`、`memory/dram_latency`；目录实有 16 个 .cu / 15 Makefile（`wmma_align` 无 Makefile） | 并列/文档漂移；缺失目录无法回查参考表来源 | 逐程序清单/构建核对；补建或从参考表删除未证项 |
| 9 | Occupancy 运行期公式 | `kernel-optimization.md:52` `RuntimeActiveWarp = min(ceil(blockDim/64)×ceil(gridDim/AP), SharedActiveWarp, StaticActiveWarp)` | 同文件 `:48-49` StaticActiveWarp 与 `:56-60` 最佳实践；`SharedActiveWarp` 全文未定义 | 缺口/近似；`gridDim/AP` 语义与量纲可疑 | 找官方占用率公式/编译器报告；用实测 occupancy 采样对照（小 kernel 扫描 block/grid/shared/reg） |
| 10 | MMA 操作数顺序 | `kernel_utils.h:23` `(b, a, accum)`（b-first） | `tmp_cute_ori.cuh:77`、`tmp_use.cuh:20` `(a, b, c)`（a-first）；MMA 对照文档 `:20,:32,:337` 与 `maca-builtins.md:157-158` 为 b-first；`GEMM_Builtin_Quick_Reference.md:8-9`、`BF16_GEMM_Arow_Bcol_Guide.md:9` 为 a-first | 并列；同一 builtin 名的参数约定未统一（既有 matrix-compute 已记录部分） | 目标 SDK 头审计签名 + 非对称矩阵最小单测（a-first/b-first 各编译运行） |
| 11 | 模板同步 stub | `kernel_utils.h:3` `cp_async_fenc()` 展开为 `asm(";--------------")`，LDS/STS（`:5-13`）仅夹空 asm | `tmp_cute_ori.cuh:71-74` `LDS_OFS` 同样夹空 asm（`:66-69` 另有 arrive/barrier） | 实现 hazard：空宏不提供 fence/同步，且是否为占位未说明 | 审 SDK 头/生成汇编确认 fence 语义；用共享读写竞态小测/同步压力测验证；不要当真实 fence |
| 12 | C588 MCCL 阈值（已批准修复） | 旧摘要（源仓契约称不得再用）65 GB/s | `execution-contract.md:14-15`、`mccl.../SKILL.md:48` C588 非四卡 330 GB/s 为已批准修复；C550 仍 65 GB/s | 已记录配置决策（非硬件测量）；不要反向套给 C550 | 配置文件一致性检查；不作为性能结论 |
| 13 | PEU 驻留 wave 数 | `c500-architecture.md:45-61` 每 PEU 8 个 resident Wave（各有独立 PC） | `maca_c500.json:5-12` `warps_per_peu="2-8"`（字符串范围） | 并列/范围 vs 精确值；源仓未对账 | 目标机占用率与编译器资源报告确认；不要当实测容量 |

> 编号 1–11 在获得目标头文件/设备/编译/单测证据前保持并列；不按“文档更新/数量多/看起来合理”直接裁决。编号 12 是已有明确修复记录，仅作配置事实与防误用提示。

## 源仓 builtin 与转换冲突补充

以下只使用本地只读工作区 `metax_agent4kernel_all-master` 的文档行（`sources/evidence/agent4kernel-hw/manifest.tsv`），不替代目标 SDK 头审计，也不裁决冲突登记表中未决项。

- **builtin 清单与 f16 变体**：`maca-builtins.md:17-27` 的 MMA 速查列出 16x16x16f16/bf16、16x16x8tf32、16x16x16i8、16x16x16i8_clamp、16x16x32i8、16x16x4f32、16x16x4f64、16x16x32bf8、16x16x32f8，并在第 27 行另列 `__builtin_mxc_mma_f16_16x16x16f16`（表内未给输入/累加类型）。`GEMM_Builtin_Quick_Reference.md:8-12` 为 f16/bf16 等声明形参 `a, b, c` 与返回类型（如 bf16 `(v4f16 a, v4f16 b, v4f32 c) -> v4f32`）；`BF16_GEMM_Arow_Bcol_Guide.md:9` 以 `(a_frag, b_frag, c_frag)` 调用 bf16 builtin。f16 变体的类型/返回语义不能仅凭名称推导。
- **F32→BF16 转换自相矛盾**：`maca-builtins.md:76-78` 与 `raw/MACA_Builtin_API_Inventory.md:52-54,83` 列出 `__builtin_mxc_cvt_f32tobf16`、`_fast`、`__builtin_mxc_cvt_pk_f32tobf16` 等 builtin 名（另有 `bf16_to_f32`/`f32_to_bf16` 等）；但 `maca-builtins.md:219` 与 `gemm-optimization.md:112` 把 F32→BF16 写成软件实现（舍入+`byte_perm`），`maca-builtins.md:232-238` 给出 `CVT_F32X2_TO_BF16X2` 软件宏（RNE 位运算 + `__builtin_mxc_byte_perm(..., 0x03020706)`）。两种说法可能对应不同头文件/架构分支或历史版本，现有固定来源不足以判定；启用前需按目标头文件核对并在正常值/极值/NaN/Inf/tie 上与参考逐位比较。
- **操作数顺序三方并存**：
  - `GEMM_Builtin_Quick_Reference.md:8-9` 声明 `(a, b, c)`；`BF16_GEMM_Arow_Bcol_Guide.md:9` 调 `(a_frag, b_frag, c_frag)` → **a-first**。
  - `maca-builtins.md:157-158` 示例调 `(b[stage][n][k], a[stage][m][k], accum[m][n])` → **b-first**。
  - MMA 对照文档 `:20` 参数说明列 `b`、`a`、`accum`，`:32` 引用 `kernel_utils.h:23` 的 `(b[stage][n][k], a[stage][m][k], accum[m][n])`，`:337` 同样 `(b[n][k], a[m][k], accum[m][n])` → **b-first**（精确路径见 `src-mb-mma-order-call`/`src-mb-mma-order-tile` 的 locator）。
  - 同名 `__builtin_mxc_mma_16x16x16bf16` 在源仓文档/示例中的形参/实参顺序不统一，与既有卡中 mcoplib/public mcTlass 冲突同属需要目标头文件 + 非对称单测解决的问题；在确认前不要在调用方按任一文档批量改写，也不要从 `a`/`b` 名字推断语义。详细并列项与最小验证步骤见本卡下方“验证计划（最小实验/审计）”。

## 验证计划（最小实验/审计）

1. **设备与时钟实查（裁决 1、3、4、5、6、7）**
   - 目标 C500/C550 主机上读取设备属性：`name`、`warpSize`、`multiProcessorCount`、`maxThreadsPerMultiProcessor`、`maxThreadsPerBlock`、`sharedMemPerMultiprocessor`、`sharedMemPerBlock`、`regsPerMultiprocessor`、`l2CacheSize`、`memoryClockRate`、`memoryBusWidth`；同时执行 `mx-smi --show-version`、`mx-smi -L`、`mx-smi --show-dpm all`/`--show-clock`（记录原始输出、时间戳、是否锁频/空载/满载）。
   - 对 shared 做静态 `__shared__` 与动态 shared 分配上限探测（逐档递增到编译/launch 失败），确认 AP 总量与 per-block 上限/分配粒度；对寄存器用 `--resource-usage` 编译报告或 occupancy 实验核对 MTREG/STREG 上限（不要只靠 wiki）。
   - 记录 SKU 字符串、SDK/mxcc/驱动/框架版本；所有结果写新观测卡（若含原始输出与哈希）并在获批前保持 draft，不要用本卡直接宣布实测。
2. **头文件审计与编译探针（裁决 4、5、10、11 及转换冲突）**
   - 在目标 SDK（记录版本与头文件 SHA-256）中检索 `__builtin_mxc_mma_16x16x16bf16` 等函数/宏声明、`__builtin_mxc_cvt_f32tobf16`/`_fast`/`__builtin_mxc_cvt_pk_f32tobf16`/`__builtin_mxc_byte_perm` 是否真实存在、参数顺序与返回类型；检索 `arrive_gvmcnt`/`arrive_bsmcnt`/barrier 与模板 stub 的对应实现。
   - 用 `mxcc --version` 与预处理探针记录 `__MACA_ARCH__`、`-arch`/`--offload-arch` 与目标宏；不把源仓 README/注释当 SDK 规范。
3. **非对称 MMA 与转换最小单测（裁决 10 与 BF16 转换冲突）**
   - 选择非对称输入（如 A 全 1、B 按元素递增或随机固定种子）覆盖 16×16×16 bf16/f16、16×16×4 f32、int8 等；分别按 a-first 与 b-first 传参编译运行，与 CPU double 参考比较并记录最大/分布误差；同时测试 `__builtin_mxc_cvt_f32tobf16*` 与软件 RNE+`byte_perm` 宏的逐位结果（含 tie/NaN/Inf/极值）。
   - 对空 `cp_async_fenc`/LDS_OFS stub：检查生成的汇编是否含真实 fence；用超时/数据竞态小测或同步压力场景验证，若只是占位则显式替换为真实同步原语并记录。
4. **修正微基准后复测（裁决 1、2、6、8）**
   - 按 [gpu-microbenchmark-methodology](../../../kernel/shared/guides/gpu-microbenchmark-methodology.md) 修复 sink（数据相关且缓冲匹配）、单位（十进制 GB/s、单向/双向）、数组大小（不超过目标 L2 做 L2 延迟）、线程数（不超过 maxThreadsPerBlock、按实际 warpSize）、缺失符号与 Makefile flags；固定输入/seed/编译 flags。
   - 预热 + 多次重复，分别用 kernel 内 clock64 与 event 墙钟，报告 mean/median/min/stddev 与相对标准差；用修正后的程序重测延迟/带宽/占用率并与参考表逐项对照，不预填结论。
5. **占用率与资源报告（裁决 9）**
   - 用 `--resource-usage` 得到寄存器/共享内存/spill，结合设备上限计算可驻留 waves/blocks；用不同 block/grid/shared 配置的实测 occupancy/时长对照 StaticActiveWarp 与 RuntimeActiveWarp 近似，明确 SharedActiveWarp 的定义缺失。
6. **配置一致性检查（编号 12）**
   - 核对 `mccl`/`mxvs`/`xcore` 配置文件与脚本阈值字典一致（C500 310、C550 65、C588 330、四卡 180、95%/99% 因子），确认 YAML 单位/版本缺失项只作为配置事实，不生成硬件性能结论；运行 Skill 测试属于单独授权动作，不在本计划承诺内。

## 适用条件与反例

- **保持并列，不私自选择**：本卡所有 1–11 项均未在目标机/头文件上验证；在验证前，文档/引用/检索都应同时保留双方并标明“待核实”，不要把 1125、955、1410 任一值当唯一真值，也不要把 16KB/64KB、104/256 STREG、13/13-14 AP、131072/64K 寄存器中的任一方写成已解决事实。
- **单位与口径不能硬比**：`1843 B/cycle` 与 `~1843GB/s`、`1.55TB/s`、`1.2TB/s`、`600-800GB/s`、`~1200 B/cycle` 分属不同单位/时钟/有效 vs 理论上限；未经修正与统一口径不得取平均、换算比较或填进 roofline。
- **旧 Wiki 运行时对照（非本卡 manifest 证据）**：旧 Wiki 运行时卡 [c500](c500.md) 另记显存时钟 1800 MHz、shared AP/block 65536 B、寄存器 131072×32-bit 等；这些值不在本源仓来源内，只用于说明它们不能与核心频率或本卡文档口径混用，也不作为本卡冲突裁决证据。
- **不能把注释/配置当实测/硬件结论**：`cudaDeviceQuery.h` 的 1125 硬编码与 C550 1500 注释只是注释；`gpu_specs` 与 MCCL 330/65 是配置/门限；C588 不在注册平台；C600/C600-U 的 target 冲突在既有卡中仍并列，不由本卡解决。
- **模板/同步 stub 风险**：`kernel_utils.h` 的 `cp_async_fenc` 空 asm 与 `LDS_OFS` 空 asm 不能当 fence/同步；MMA operand 顺序在头文件与单测前不能按任一方统一改写，否则会静默算错（见 [matrix-compute](matrix-compute.md)、[success-but-wrong-output](../../../kernel/mctlass/guides/success-but-wrong-output.md)）。
- **证据边界**：来源登记见 `sources/registry/agent4kernel-all.yaml`，未造 commit，未运行任何实验；验证计划的执行需目标机/SDK 与授权，结果另立观测卡。

## 相关卡与参考

- [metax-hardware-overview-and-support-matrix](metax-hardware-overview-and-support-matrix.md) · [metax-sku-target-and-threshold-differences](metax-sku-target-and-threshold-differences.md) · [metax-hardware-acceptance-thresholds](metax-hardware-acceptance-thresholds.md)
- [c500](c500.md) · [c550](c550.md) · [maca-execution-model](maca-execution-model.md) · [memory-hierarchy](memory-hierarchy.md) · [matrix-compute](matrix-compute.md) · [compiler-targets](compiler-targets.md) · [metax-hardware-model-lookup](metax-hardware-model-lookup.md) · [c600u-software-evidence](c600u-software-evidence.md)
- [c500-constraints-cheatsheet](c500-constraints-cheatsheet.md) · [c500-measured-observations-and-methodology](c500-measured-observations-and-methodology.md) · [c500-microbenchmark-suite](../../../kernel/shared/guides/c500-microbenchmark-suite.md) · [gpu-microbenchmark-methodology](../../../kernel/shared/guides/gpu-microbenchmark-methodology.md)
- [c500-gemm-hardware-envelope](c500-gemm-hardware-envelope.md) · [success-but-wrong-output](../../../kernel/mctlass/guides/success-but-wrong-output.md) · [silent-no-launch](../../../kernel/shared/runbooks/silent-no-launch.md)
- 来源定位：见本卡 sources 各 key 的 `relative_path#Lstart-Lend`（本地清单 `sources/evidence/agent4kernel-hw/manifest.tsv`）。
