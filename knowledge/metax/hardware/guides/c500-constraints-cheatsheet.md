---
type: Guide
title: C500 约束速查表：资源归属、issue slots、bank/GVM/BSM、对齐、occupancy、寄存器与反例
description: 只汇总 metax_kernelopt_wiki/wiki/arch 与 optimize/ref 源仓文档中的 C500 约束与症状：AP/PEU/wave 资源归属与 5 发射槽、16 线程 128B transaction 与 b32/b64/b128 合并规则、32 banks×4B 与 bank conflict 宽度判据、8/16-bit 读优化与写串行化、GVM buffer ≤12/13-16/≥17 与 GvmFlBsm、BSM 16 条两通道、private memory/partial write/page size、occupancy 公式与 launch 建议、MMA 每线程片段预算、延迟/吞吐口径与优化反例；全为 source-reported/经验口径，不写实测。
tags:
- task.lookup
- task.optimization
- task.validation
- topic.hardware
- topic.memory
- topic.performance
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: src-cs-arch-map
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L20-L62
  role: reference
- key: src-cs-arch-storage
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L72-L99
  role: reference
- key: src-cs-arch-duplex
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L120-L132
  role: reference
- key: src-cs-arch-issue
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L218-L228
  role: reference
- key: src-cs-hw-limits
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/hw-limitations.md#L7-L27
  role: reference
- key: src-cs-hw-mitigations
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/hw-limitations.md#L29-L59
  role: reference
- key: src-cs-hw-partial
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/hw-limitations.md#L61-L78
  role: reference
- key: src-cs-kopt-occ
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L30-L60
  role: reference
- key: src-cs-kopt-coalesce
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L174-L207
  role: reference
- key: src-cs-kopt-gvm
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L223-L249
  role: reference
- key: src-cs-kopt-shared
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L264-L292
  role: reference
- key: src-cs-kopt-launch
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L141-L149
  role: reference
- key: src-cs-gemm-l2
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/gemm-optimization.md#L123-L162
  role: reference
- key: src-cs-gemm-bank
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/gemm-optimization.md#L166-L223
  role: reference
- key: src-cs-gemm-latency
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/gemm-optimization.md#L226-L262
  role: reference
- key: src-cs-comp-shared
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/mxmaca-language-compiler.md#L124-L145
  role: reference
- key: src-cs-progguide-perf
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/mxmaca-programming-guide.md#L193-L202
  role: reference
- key: src-cs-memcpy
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/memcpy-async-experience.md#L22-L69
  role: reference
- key: src-cs-pitfalls
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/optimization-pitfalls.md#L19-L43
  role: reference
- key: src-cs-precision
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/guide/precision-guard.md#L53-L69
  role: reference
- key: src-cs-mma-fp32
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/mma-fp32-in-fp32-out-16x16x4-layout.md#L11-L17
  role: reference
- key: src-cs-mma-fp16
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/mma-fp16-in-fp32-out-16x16x16-layout.md#L11-L17
  role: reference
- key: src-cs-mma-fp16-note
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/mma-fp16-in-fp32-out-16x16x16-layout.md#L114-L115
  role: reference
- key: src-cs-mma-int8
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/mma-int8-in-int32-out-16x16x16-layout.md#L12-L18
  role: reference
- key: src-cs-mma-int8-note
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/mma-int8-in-int32-out-16x16x16-layout.md#L106-L107
  role: reference
- key: src-cs-summary
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L7-L32
  role: reference
- key: src-cs-progguide-shuffle
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/mxmaca-programming-guide.md#L81-L109
  role: reference
- key: src-cs-compiler-warp
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/mxmaca-language-compiler.md#L48-L48
  role: reference
- key: src-cs-compiler-exec
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/mxmaca-language-compiler.md#L112-L120
  role: reference
- key: src-cs-kopt-bandwidth
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L344-L381
  role: reference
- key: src-cs-arch-bench
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L144-L156
  role: reference
aliases:
- C500 constraints cheatsheet
- C500 约束速查
- C500 limitations cheatsheet
- C500 occupancy shared MTREG
- C500 bank GVM BSM
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: cs-resource-model
  kind: doc
  section: 资源归属与发射模型
  scope:
    platforms:
    - c500
  evidence:
  - src-cs-arch-map
  - src-cs-arch-storage
  - src-cs-arch-issue
  - src-cs-summary
  - src-cs-progguide-perf
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L20-L62
  note: C500 104 AP；Grid→GPU、Block→AP（Block 不跨 AP）、Warp(64 线程)→PEU、Thread→Lane；4 PEU/AP、8 resident waves/PEU、4 VPG/PEU、16 lanes/PEU；AP 三类执行单元 STE/MTE(PEU)/MMA；每 AP 每周期最多 5 发射槽（Scalar ALU/Scalar Mem；MMA 或 Vector ALU 共用；Vector Memory；Shared Memory；MISC/BRA）；Max Threads/Block 1024、Max Warps/AP 32（2048 线程）；shared 64KB/AP；MTREG 2048/AP（512/PEU，2048-bit 每 MTREG）+ STREG 3200/AP（800/PEU，32-bit）；每 wave 上限 256 MTREG/104 STREG；L2 8MB、128B line、4096B/cycle；编程指南建议全局/共享按 16 字节对齐、warpSize=64 不可硬编码 32。全为 source-reported 文档值，无实测。
- id: cs-memory-access
  kind: doc
  section: 访存、合并与对齐
  scope:
    platforms:
    - c500
  evidence:
  - src-cs-arch-duplex
  - src-cs-kopt-coalesce
  - src-cs-kopt-gvm
  - src-cs-gemm-l2
  - src-cs-progguide-perf
  - src-cs-kopt-bandwidth
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L174-L207
  note: 全局内存事务按 32/64/128 字节访问且需自然对齐；16 线程对齐聚合为 128B transaction（L2 Cacheline=128B，32B 最小、128B 最优）；每线程访问宽度支持 1/2/4/8/16B 且需自然对齐；编译器合并规则 ldg_b32+b32(连续)→b64、最大 b128、小于 b32 不合并，store 同规则；结构体用 `__align__(n)`，非自然对齐的 8/16B 访问可能读错相邻字；编程指南建议按 16 字节对齐；DRAM↔L2 半双工，L2↔VL1↔寄存器与 Shared↔寄存器全双工；Vector L1 默认关闭，全局向量访存默认走 L2；block 下发顺序按 x,y,z，m>>n 时调换 gridx/gridy 可能提升 L2 复用；源经验（kernel-optimization.md:344,381）称达到 1TB/s 有效带宽算优化较好，并按（输入+输出数据量 GB）/耗时(s) 估算带宽利用率（非验收门限）。
- id: cs-shared-bank
  kind: doc
  section: Shared memory、bank 与 BSM/WSM
  scope:
    platforms:
    - c500
  evidence:
  - src-cs-arch-storage
  - src-cs-kopt-shared
  - src-cs-gemm-bank
  - src-cs-comp-shared
  - src-cs-arch-bench
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L264-L292
  note: shared 64KB/AP，32 banks×4B（每 bank 512×32 two-port RAM，1R/1W/cycle，32 threads/cycle 读或写，128B/cycle/AP，延迟 ~60 cycles 文档/64 cycles 微基准参考（c500-architecture.md:79,150））；同 bank 不同地址 n-way conflict 吞吐 1/n，同 bank 同地址 broadcast 无冲突；bank conflict 判断宽度：b16/b32 看连续 32 线程，b64 看 16，b128 看 8；连续地址时硬件 buffer 最多同时读 32 线程；访问模式 shrd[baseIndex+s*tid.x] 下 s*n 为 32 倍时 tid 与 tid+n 同 bank，仅 warp 大小≤32/d（d=gcd(32,s)）才无冲突，C500 wave=64>32 时偶数/奇数 stride 都可能冲突；8/16-bit 读同 bank 同地址可一次读 32-bit 分发（读优化），写入串行化；padding/swizzle 可缓解；BSM Buffer 16 条、两个通道（PEU0/1 与 PEU2/3），4 PEU 连续 Issue 4 条即占满通道，`sts` 不能连续 cycle，`lds` 数十至 ~100 cycles；用 b128 合并读写。
- id: cs-gvm-async
  kind: doc
  section: GVM buffer、GvmFlBsm 与异步搬运
  scope:
    platforms:
    - c500
  evidence:
  - src-cs-kopt-gvm
  - src-cs-gemm-l2
  - src-cs-gemm-bank
  - src-cs-memcpy
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L223-L249
  note: GVM Buffer 按 AP 记在途访存指令：≤12 正常、13-16 逐渐拥堵、≥17 严重堵塞；用宽指令减少条数（b32×2→b64×1、b64×2→b128×1）；GvmFlBsm 使 ldg 直接从 Global→SM→Register（普通路径 Global→Register→SM→Register），减少寄存器中转与压力。异步搬运建议：优先 128-bit predicated load（ldg_b128_bsm_predicator），对齐/尾块不足再降 64/32/16-bit；搬运完成后用匹配的 arrive_gvmcnt/arrive_bsmcnt/barrier 保证可见性；先单缓冲跑通再加 double buffering；wait/barrier 放在数据首次读取前最近必要位置，避免每个微操作都 barrier；搬运布局与计算布局可分离但要显式验证重排成本；验证对齐/非对齐/tail shape、shared 未初始化读、指令宽度与 stall/带宽。源文未给出 GvmFlBsm 与普通路径的实测差值。
- id: cs-limits-pitfalls
  kind: doc
  section: 延迟、吞吐与软硬件反例
  scope:
    platforms:
    - c500
  evidence:
  - src-cs-hw-limits
  - src-cs-hw-mitigations
  - src-cs-hw-partial
  - src-cs-gemm-latency
  - src-cs-pitfalls
  - src-cs-precision
  locator: metax_kernelopt_wiki/wiki/arch/hw-limitations.md#L7-L27
  note: 指令延迟与吞吐：fmma 32 cycles、大多数指令 issue 间隔约 4 cycles（可穿插其他指令掩盖）；线程吞吐 512 threads/6 cycles（~85/cycle），16B/thread 需求 1360B/cycle，~955MHz 下约 1200B/cycle、效率约 50%，建议每线程 2-4 倍数据。Private Memory 实际在片外，每 wave 最多 256 MTREG、单线程最大 256，检测 `.local`/`ld.local`/`st.local` 或 `ldp`；5 种缓解：forceinline、向量类型替换栈数组（如 `__NATIVE_VECTOR_(4,float)`）、缩短生命周期、用具体值替换循环条件中的 PM 变量、`__launch_bounds__`。Partial Write：在 128B cacheline 只写部分数据触发 RMW，Cycle Trace 中 GVM Store→Arrive >600ns 为信号，解决是完整 128B 对齐写或 RMW atomics。Page Size Dilemma：hw-limitations.md:13,71-78 写全局性能差且访问范围 >256MB×(ATUL2 entries) 时可把 page size 设为 2^16×4KB=256MB（内核模块参数 xcore_page_size=16），表行另写若预知 ≤64MB 用 2MB page；两种说法如何取舍源文未说明。限制总表另有 Shuffle 延迟大（用内置 Reduce/fast_shuffle）与 Partial Read（coalesce/SM 复用）。反例：__restrict__ 后回退、ILP unroll 无收益、shared 向量宽度过大、tile 过大、过度 barrier、重复 global load、atomic 争用、warmup 污染 benchmark；正确性反例：32-bit shuffle mask、向量 load 元素数误判、tail predicator 不完整、shared 未初始化、低精度转换顺序改变。精度防护要求按 dtype 设容差（FP32 严，FP16/BF16 查溢出/下溢/NaN，INT8/INT4 查 scale/饱和/打包顺序，FP8/BF8
    明确格式/舍入/饱和/特殊值），并跑 scalar 参考、主路径/非对齐/边界/特殊值 shape、比较误差分布。
- id: cs-occupancy-launch
  kind: doc
  section: Occupancy 与 launch 配置
  scope:
    platforms:
    - c500
  evidence:
  - src-cs-kopt-occ
  - src-cs-kopt-launch
  - src-cs-summary
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L46-L60
  note: StaticActiveWarp=min(floor(2048/mtreg), floor(800/streg))（mtreg/streg 按每 wave 口径）；RuntimeActiveWarp=min(ceil(blockDim/64)×ceil(gridDim/AP), SharedActiveWarp, StaticActiveWarp) 但源文未定义 SharedActiveWarp；最佳实践：每 AP 至少 8 active warps（512 线程，25%）、计算密集 Active Warp ≥ AP 数×4、访存密集 Block 数 ≥64、Grid 维度取 AP 整数倍避免尾部效应、关注 occupancy 报告警惕性能悬崖；block_size 最大 1024，建议 ≥512（wave=64 需 8+ waves 填满 4 PEU）；`__launch_bounds__` 只是编译器提示，需回读资源报告。全为 source-reported/经验，未测量。
- id: cs-mma-fragments
  kind: doc
  section: MMA 线程片段预算
  scope:
    platforms:
    - c500
  evidence:
  - src-cs-mma-fp32
  - src-cs-mma-fp16
  - src-cs-mma-fp16-note
  - src-cs-mma-int8
  - src-cs-mma-int8-note
  - src-cs-arch-storage
  locator: metax_kernelopt_wiki/wiki/ref/mma-fp32-in-fp32-out-16x16x4-layout.md#L11-L17
  note: 一次 16×16 MMA 由 64-thread wave 协作；每线程片段：FP32 16×16×4 为 A 1 FP32 in 1 MTREG、B 1 FP32 in 1 MTREG、C 4 FP32 in 4 MTREG；FP16 16×16×16 为 A 4 FP16 in 2 MTREG、B 4 FP16 in 2 MTREG、C 4 FP32 in 4 MTREG；INT8 16×16×16 为 A 4 INT8 packed i8x4 in 1 MTREG、B 同、C 4 INT32 in 4 MTREG；每 wave 上限 256 MTREG，大 tile/多累加器会迅速消耗（16 个 FP32 累加 tile 即 64 MTREG/线程）。布局文档明确未确认项：v4f16 内 lane0..3 是否按 K 递增、int 内 byte 顺序是否按 K 递增，不能用于位精确重排；详见 matrix-compute。
- id: cs-boundaries
  kind: doc
  section: 证据与验证边界
  scope:
    platforms:
    - c500
  evidence:
  - src-cs-arch-map
  - src-cs-summary
  - src-cs-pitfalls
  - src-cs-kopt-occ
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L20-L62
  note: 本卡只是源仓 C500 约束页的速查重述，全部 source-reported/经验口径，无本仓编译/运行/计数测量；955MHz 与 1125MHz、13-14 AP、shared 16KB 与 64KB、streg 104 与 256 等冲突未裁决，见 hardware-conflict-register-and-verification-plan；公式、吞吐与阈值不能替代目标 kernel 的资源报告与 A/B 实测；本卡不覆盖 C550/C600-U。
- id: cs-source-vecmem-flow
  kind: doc
  section: 访存、合并与对齐
  scope:
    platforms:
    - c500
  evidence:
  - src-cs-arch-duplex
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L125-L132
  note: 源仓 c500-architecture.md:125-132 的向量访存流水：指令发射使 warp 的 gvm_count+1；AP 发地址到 Vector L1，每 16 线程对齐到 128B 聚合成一笔 transaction；L1 命中检查（Vector L1 默认关闭，未开启时直接发 L2）；L2 命中检查；内存控制器访问 DRAM 逐级返回；数据写回寄存器后 gvm_count-1。该计数/流水为文档模型说明，用于解释在途访存与并发，未在本仓用计数器复核。
- id: cs-source-warp-api
  kind: doc
  section: Warp 原语与编程提示（源仓）
  scope:
    platforms:
    - c500
  evidence:
  - src-cs-progguide-shuffle
  - src-cs-progguide-perf
  - src-cs-compiler-warp
  - src-cs-compiler-exec
  locator: metax_kernelopt_wiki/wiki/arch/mxmaca-programming-guide.md#L81-L109
  note: 源仓 mxmaca-language-compiler.md:48 写 warpSize 在 C500=64；:112-120 执行层次为 Grid→Blocks→Threads（组织为 Warps/Waves），每 Block 映射到 AP、Block 内以 64 线程 Warp 调度。mxmaca-programming-guide.md:81-109 列 warp shuffle/vote/match API：__shfl_sync/__shfl_up_sync/__shfl_down_sync/__shfl_xor_sync(mask,var,...,width) 的 width 必须是 2 的幂且 ≤warpSize(64)，mask 用 C500 64 位掩码（如 0xFFFFFFFFFFFFFFFF）；__all_sync/__any_sync/__ballot_sync 与 __activemask() 返回 64 位掩码，__match_any_sync/__match_all_sync 做 warp 内匹配。:193-202 提示：寄存器越少可驻留线程/block 越多；自动变量默认在寄存器但可能被放 Local Memory；__syncwarp() 可替代 __syncthreads() 做 warp 内同步且开销更低（但不提供跨 wave 同步）；全局/共享建议 16 字节对齐；Kernel 边界带来隐式状态无效化；__launch_bounds__ 帮助寄存器分配；C500 Warp Size=64，warp-synchronize 代码不可硬编码 32。源仓库未在 C500 上给出逐条性能实测；辅助 shuffle 变体需查目标头文件。
---
# C500 约束速查表：资源归属、issue slots、bank/GVM/BSM、对齐、occupancy、寄存器与反例

本卡只汇总源仓 `metax_kernelopt_wiki/wiki/arch` 与 `wiki/optimize`、`wiki/ref`、`wiki/guide` 中可回查的 **C500 约束/症状**，用于快速定位与排查；它是 [c500](c500.md)、[maca-execution-model](maca-execution-model.md)、[memory-hierarchy](memory-hierarchy.md)、[matrix-compute](matrix-compute.md) 的速查入口，不替代这些卡，也不重复完整硬件画像。来源全部为 `metax_agent4kernel_all-master` 的实际文件（`sources/evidence/agent4kernel-hw/manifest.tsv`）。**所有值为 source-reported/经验口径，不是本仓实测。**

**直接结论**：C500 的主要约束是 AP 级 64KB shared/32 banks、64-thread wave、每 wave 256 MTREG/104 STREG 与每 AP 至多 5 个发射槽；具体数值须用目标 kernel 的编译资源报告与 A/B 测量验证。

## 资源归属与发射模型

| 项 | C500 源仓口径 | 注意 |
|---|---|---|
| 调度映射 | Grid→GPU；Block→AP（不跨 AP）；Warp(64 线程，本仓称 wave)→PEU；Thread→Lane | 104 AP、4 PEU/AP、8 resident waves/PEU、16 lanes/PEU、4 VPG/PEU |
| AP 单元 | STE（标量/控制流）、MTE/PEU（向量计算+访存）、MMA（矩阵） | 源仓将 PEU 描述为 wave 指令执行单元 |
| 发射槽 | 每 AP/cycle 至多 5 槽：1) Scalar ALU 或 Scalar Mem；2) MMA 或 Vector ALU（共用）；3) Vector Memory（Global Load/Store/Atomics）；4) Shared Memory；5) MISC/BRA | 是发射宽度，不是 5 条退休保证 |
| 线程/块 | 每 AP 2048 线程，Block 最大 1024 线程（64-thread wave 下为 16 waves/block 上限） | 2048 为源仓文档口径（运行时验证记录见旧 Wiki [c500](c500.md)，非本卡 manifest 来源）；4 PEU×8 waves 为 source-reported |
| 寄存器 | MTREG 2048/AP（512/PEU，2048-bit=64 lane×32-bit）；STREG 3200/AP（800/PEU，32-bit）；每 wave 上限 256 MTREG / 104 STREG | STREG 单独统计，不与 MTREG 盲目相加 |
| shared / L2 / DRAM | shared 64KB/AP；L2 8MB 共享（128B line，4096B/cycle）；DRAM 64GB | 架构表另写 DRAM ~1843GB/s，微基准表写 1843 B/cycle（单位冲突） |
| 对齐 | 全局/共享建议 16 字节对齐；warpSize=64 不可写死 32 | 编程指南性能注意事项 |

## 访存、合并与对齐

- **事务与合并**：全局内存事务为 32/64/128 字节，必须自然对齐；**16 线程**对齐聚合成一笔 **128B transaction**（L2 cacheline=128B，32B 最小、128B 最优）。每线程访问宽度支持 1/2/4/8/16B，且类型需自然对齐；结构体用 `__align__(n)`，非自然对齐的 8B/16B 访问可能读错相邻字，宽数组切分时每个子数组起始偏移仍需满足对齐。
- **编译器合并规则（Warp/wave 粒度）**：连续地址的 `ldg_b32 + ldg_b32` 可合并为 `ldg_b64`；最大到 `b128`；小于 `b32` 的指令**不会合并**（4 个连续 `ldg_b8` 也不会变成 `b32`）；store 同规则。汇编中确认实际生成的是 `b32/b64/b128`。
- **合并 checklist**：相邻线程访问相邻元素（stride=1）；首地址落在 32/64/128B 自然边界；尾块/mask/padding 只影响边界路径；非规则访问可先合并读入 shared 再重排。
- **双工与缓存**：DRAM↔L2 半双工（同刻只有一个方向）；L2↔VL1↔寄存器、Shared↔寄存器全双工；**Vector L1 默认关闭**，未开启时全局向量访存走 L2。L2 复用受 Block 下发顺序（x,y,z）影响，`m >> n` 时可交换 gridx/gridy 下发顺序（`gridx=ceil(n/tile_n)`、`gridy=ceil(m/tile_m)`）。
- **有效带宽经验**：源仓工作流把“带宽达到 1TB/s”当作优化良好的经验线（非验收门限，也不是锁频基准）；带宽利用率按 `(输入+输出数据量 GB)/耗时(s)` 计算并明确读写口径（`kernel-optimization.md:344,381`）。

- **向量访存流水（`ldg_xxx`）**：指令发射使 warp 的 `gvm_count` +1 → AP 发地址到 Vector L1，每 16 线程对齐到 128B 聚合成一笔 transaction → L1 命中检查（默认关闭，直接发 L2）→ L2 命中 → 内存控制器访问 DRAM 逐级返回 → 数据写回寄存器后 `gvm_count` -1。该流水为源文档模型，用于理解在途访存并发；具体并发拐点见 [gpu-microbenchmark-methodology](../../../kernel/shared/guides/gpu-microbenchmark-methodology.md)。

## Shared memory、bank 与 BSM/WSM

- **组织**：64KB/AP 由 resident block 共享（不是每 block 独占）；32 banks × 4B，每 bank 512×32 two-port RAM，1R/1W/cycle；每 cycle 可同时服务 32 个线程读写，128B/cycle/AP；延迟约 60 cycles（文档）/64 cycles（微基准参考，`c500-architecture.md:79,150`）。同 bank 同地址为 Broadcast（无冲突），同 bank 不同地址为 n-way conflict（吞吐 1/n）。
- **bank conflict 宽度判据**：

| 指令宽度 | 判断线程组 | 规则 |
|---|---|---|
| `sts/lds_b16`、`sts/lds_b32` | 连续 32 线程 | 连续 32 线程内无冲突即可 |
| `sts/lds_b64` | 连续 16 线程 | 连续 16 线程内无冲突即可 |
| `sts/lds_b128` | 连续 8 线程 | 连续 8 线程内无冲突即可 |

  > 连续地址访问时硬件有 buffer，最多同时读 32 个线程，因此仍需按 32 线程范围检查 conflict。
- **步长公式（针对 `shrd[baseIndex + s*threadIdx.x]` 模式）**：当 `s*n` 是 32 的整数倍时，`tid` 与 `tid+n` 访问同一 bank；只有 Warp 大小 ≤ `32/d`（`d = gcd(32,s)`）才保证无冲突；**C500 wave=64 > 32**，即便 `s` 为奇数也可能冲突（与 32-lane warp 规则不同）。公式绑定该访问模式，推广到其他索引写法前需先推导。
- **8/16-bit 访问**：读取同一 bank 相同地址的 32-bit 时可一次读取再分发给不同线程（读优化）；**写入会串行化**（无对应写优化）。
- **BSM Buffer**：BSM 访存指令以 AP 为单位，两个通道（PEU0/1 共用、PEU2/3 共用），Buffer 16 条；4 个 PEU 同时连续 Issue 4 条即占满通道导致堵塞；`sts` 不能在连续 cycle Issue；`lds` 需要数十至 ~100 cycles（随位宽变化）。用 `sts/lds_b128` 合并代替 4 次 `b32`。shared 不足时（256 线程需 32KB、512 线程需 64KB）可用线程间数据交换指令（TN 模式）减少 SM 使用。Swizzle 示例 `s[threadIdx.x][threadIdx.y ^ threadIdx.x]` 对每组 64B 做 XOR 循环偏移以消除冲突（padding 也是手段但有空间开销）。

## GVM buffer、GvmFlBsm 与异步搬运

- **GVM Buffer**：访存指令 Issue 以 AP 为单位，在途未返回的 GVM 指令 ≤12 条正常、13-16 条逐渐拥堵、≥17 条严重堵塞。宽位访存减少条数（`ldg_b32×2 → ldg_b64×1`；`ldg_b64×2 → ldg_b128×1`）。
- **GvmFlBsm**：`ldg` 可直接从 Global Memory 读到 Shared Memory 跳过 Register：普通路径 `Global → Register → SM → Register`；GvmFlBsm 路径 `Global → SM → Register`，减少寄存器中转与压力（源文未给实测收益）。
- **异步搬运建议**（`memcpy-async-experience`）：只在数据在 block 内重复使用、global 非合并损失大于 shared 往返/barrier 成本时引入 BSM/shared staging；优先 128-bit predicated load，对齐/尾块不足降 64/32/16-bit；搬运后用匹配的 wait/barrier 保证可见性；先单缓冲跑通再加 double buffering；wait/barrier 放在数据首次读取前最近必要位置，避免每个微操作后 barrier；padding/swizzle 不得破坏搬运粒度假设；搬运布局与计算布局可分离但需显式验证重排成本。验证清单包含对齐/非对齐/tail shape、shared 未初始化读、搬运指令宽度、barrier 数量、带宽/stall/耗时 A/B。

## Warp 原语与编程提示（源仓）

以下为源仓 `mxmaca-programming-guide.md:81-109,193-202` 与 `mxmaca-language-compiler.md:48,112-120` 的文档口径（`sources/evidence/agent4kernel-hw/manifest.tsv`），未在 C500 上实测：

- **Warp 宽度与执行层次**：C500 `warpSize=64`；执行层次为 `Grid → Blocks → Threads`（组织为 Warps/Waves），每 Block 映射到 AP、Block 内按 64 线程 Warp 调度。
- **shuffle / vote / match**：`__shfl_sync`/`__shfl_up_sync`/`__shfl_down_sync`/`__shfl_xor_sync(mask, var, ..., width)` 的 `width` 必须为 2 的幂且 ≤ `warpSize`(64)；`mask` 用 C500 64 位掩码（如 `0xFFFFFFFFFFFFFFFF`）。`__all_sync`/`__any_sync`/`__ballot_sync`、`__activemask()` 返回 64 位掩码，`__match_any_sync`/`__match_all_sync` 做 warp 内匹配；32-bit mask 只覆盖半个 C500 wave。
- **编程提示与反例**：寄存器越少可驻留线程/block 越多；自动变量默认寄存器但可能落入 Local Memory；`__syncwarp()` 可替代 `__syncthreads()` 做 warp 内同步（开销更低，**不提供跨 wave 同步**）；全局/共享建议 16 字节对齐；Kernel 边界带来隐式状态无效化；`__launch_bounds__` 帮助寄存器分配；C500 Warp Size=64，warp-synchronize 代码不可硬编码 32。源仓未给出这些原语的逐条性能/可用性实测，辅助 shuffle 变体需查目标头文件。

## 延迟、吞吐与软硬件反例

- **指令延迟**：`fmma` 32 cycles；大多数其他指令 issue 间隔约 4 cycles（期间可穿插其他指令掩盖延迟）。大 tile 提高计算访存比，但每个循环需足够 MMA 数才能掩盖访存延迟；延迟隐藏靠循环内先 load 再 MMA、在 MMA 期间穿插下一轮 load 与重排互不依赖指令。
- **线程吞吐**：每 6 cycle 产生 512 threads（约 85 threads/cycle）；16B/thread 需 1360 B/cycle，而 ~955MHz 下每 cycle 约能读写 1200 B，效率约 50%；优化方向是每线程处理 2-4 倍数据（线程粗化）。
- **Private Memory**：名为 private 实为片外；每 wave 最多 256 MTREG、单线程最大 `mtreg_count=256`，线程数增大时单线程可用 MTREG 下降；寄存器不足时编译器把大型结构体/动态索引数组溢出到 PM，访存延迟远大于寄存器。检测：汇编出现 `.local`、`ld.local`/`st.local` 或 `ldp`（有 `ldp` 即存在 PM）。消除方法：`__forceinline__` 内联 device 函数（注意编译时间与寄存器压力）、用向量类型（`__NATIVE_VECTOR_(4,float)`）替换栈数组、缩短变量/数组/结构体生命周期、用具体值替换循环条件中导致 PM 的变量、`__launch_bounds__` 告知线程数（注意它只是提示）。
- **Partial Write**：kernel 只写 128B cacheline 的一部分时硬件要做 read-modify-write；Cycle Trace 中 `GVM Store → Arrive` 间隔 >600ns 是信号；解决：每个 warp/wave 写完整 128B 对齐块，或用 RMW atomics 替代部分写。
- **Page Size Dilemma（高风险配置，仅解释含义与风险）**：源文（`hw-limitations.md:13,71-78`）把全局内存性能差与访问范围 > `256MB × (ATUL2 entries)` 关联，并在配置段给出“重新加载 metax 内核模块并设置参数 `xcore_page_size=16`，把 page 设为 2^16×4KB=256MB”的说明；同表又写“若能预知访问区间 ≤64MB，使用 2MB Page Size”。两种说法的取舍源文未对账。**重新加载内核模块会重置/中断该机 GPU 驱动与运行中的任务，属于高风险特权操作；本卡只解释参数含义与风险，不提供执行命令，不要直接照搬执行**，需变更审批、驱动版本文档与目标机验证。
- **其他限制**：Shuffle 延迟大（用内置 Reduce、FFT 等库或 fast_shuffle）；Partial Read 用 Perf Counter 识别，靠 coalesce 与 block 内复用数据放 shared。
- **性能反例（`optimization-pitfalls`）**：加 `__restrict__` 后性能回退（编译器调度/别名假设变化，-A/B 对比汇编，回退）；ILP unroll 无收益（访存已饱和，只增寄存器压力）；shared 向量宽度过大（WSM/BSM 压力上升或 occupancy 下降）；tile 过大（shared footprint 增大、常驻 wave 下降）；过度 barrier（pipeline bubble 增加）；重复 global load；atomic 争用（分层归约/私有化）；warmup 污染 benchmark（丢弃 warmup、固定统计窗口）。
- **正确性反例**：padding 与异步搬运 layout 冲突；32-bit shuffle mask（C500 wave=64 下部分线程未参与）；向量化 load 元素数误判（按字节数核对打包，bf16/int8/fp8）；尾块 predicator 不完整；shared memory 未初始化；低精度转换顺序改变（固定转换路径与舍入语义，按 dtype 设容差）。
- **精度防护**：FP32 用较严 absolute/relative tolerance；FP16/BF16 重点查溢出/下溢/NaN；INT8/INT4 查 scale/zero point/饱和/打包顺序；FP8/BF8 必须明确格式、舍入、饱和与特殊值语义；跑 scalar/已知正确版本参考、主路径 shape、非对齐/边界 shape、特殊值输入，比较误差分布而非只看最大误差，correctness 通过后再记录性能。

## Occupancy 与 launch 配置

- **公式**：`StaticActiveWarp = min(floor(2048/mtreg), floor(800/streg))`（mtreg/streg 按每 wave 上限 256/104 口径）；源文另写 `RuntimeActiveWarp = min(ceil(blockDim/64) × ceil(gridDim/AP), SharedActiveWarp, StaticActiveWarp)`，但 **SharedActiveWarp 在源文未定义**，且 `gridDim/AP` 的量纲/语义可疑，只能当 source-reported 近似，不能替代静态公式或资源报告。
- **最佳实践（源仓条目）**：每 AP 至少 8 active warps（512 线程，25%）；计算密集型 Active Warp ≥ AP 数量×4；访存密集型 Block 数量 ≥64；Grid 维度取 AP 数量的整数倍避免尾部效应；关注汇编/occupancy 报告警惕性能悬崖。
- **launch 配置**：`kernel<<<grid, block, shared, stream>>>(...)`；`block_size` 最大 1024，建议 ≥512（64-thread wave 需 8+ waves 填满 4 PEU）；`__launch_bounds__(maxT, minB)` 帮助约束寄存器分配但需复核资源报告（`--resource-usage` 可看编译资源）。

## MMA 线程片段预算

一次 16×16 MMA 由 64-thread wave 协作完成，每线程持有：

| MMA 形状 | A 每线程 | B 每线程 | C 每线程 | 布局未确认项 |
|---|---|---|---|---|
| FP32 16×16×4 | 1 FP32 in 1 MTREG | 1 FP32 in 1 MTREG | 4 FP32 in 4 MTREG | — |
| FP16 16×16×16 | 4 FP16 in 2 MTREG | 4 FP16 in 2 MTREG | 4 FP32 in 4 MTREG | v4f16 内 lane0..3 是否按 K 递增未确认 |
| INT8 16×16×16 | 4 INT8 packed in 1 MTREG | 同左 | 4 INT32 in 4 MTREG | packed int 内 byte0..3 是否按 K 递增未确认 |

- 每 wave 上限 **256 MTREG**；例如 16 个 FP32 16×16 累加 tile 即 `16×4=64 MTREG/线程`（源级阵列名义量，不含地址/循环/临时量）。大 tile/多累加器需与寄存器预算、`__launch_bounds__` 与编译报告一起核对。
- 布局图是源文档重建，lane/字节顺序未确认处不得用于位精确重排；operand 顺序与转换冲突见 [matrix-compute](matrix-compute.md)。

## 证据与验证边界

- 本卡是源仓 C500 约束页的速查重述；全部为 source-reported/经验口径，**无本仓编译、运行、计数或带宽/延迟测量**；未复制原文源码或大表，未造 commit（来源登记见 `sources/registry/agent4kernel-all.yaml`）。
- **未决/未对账口径**：955 MHz vs 1125 MHz vs 1410 MHz 注释；DRAM ~1843GB/s vs 1843 B/cycle；shared 64KB/AP vs 16KB/block；per-wave STREG 104 vs 256；DPC 13 vs 13-14 AP；`RuntimeActiveWarp` 的 SharedActiveWarp 未定义——这些并列冲突及验证办法见 [hardware-conflict-register-and-verification-plan](hardware-conflict-register-and-verification-plan.md)。另有 `hw-limitations.md:13,71-78` 的 Page Size 256MB vs 2MB 两说法在源文未对账，该登记卡未收录，需驱动文档/目标机核实。
- **适用范围**：仅 C500 文档口径；C550 参照 [c550](c550.md) 的 family-inherited 边界，C600-U 不得借用本表；公式/阈值不能替代目标 kernel 的资源报告与 A/B 测量。相关方法见 [gpu-microbenchmark-methodology](../../../kernel/shared/guides/gpu-microbenchmark-methodology.md)。

## 相关卡与参考

- [hw-c500](c500.md) · [c550](c550.md) · [maca-execution-model](maca-execution-model.md) · [memory-hierarchy](memory-hierarchy.md) · [matrix-compute](matrix-compute.md) · [c500-vector-unit](c500-vector-unit.md)
- [c500-gemm-hardware-envelope](c500-gemm-hardware-envelope.md) · [metax-hardware-overview-and-support-matrix](metax-hardware-overview-and-support-matrix.md) · [hardware-conflict-register-and-verification-plan](hardware-conflict-register-and-verification-plan.md)
- [occupancy-tuning](../../../kernel/shared/optimizations/occupancy-tuning.md) · [shared-memory-tiling](../../../kernel/shared/optimizations/shared-memory-tiling.md) · [swizzling](../../../kernel/shared/optimizations/swizzling.md) · [async-copy-maca](../../../kernel/shared/optimizations/async-copy-maca.md) · [register-budgeting](../../../kernel/shared/optimizations/register-budgeting.md)
- 来源定位：`metax_kernelopt_wiki/wiki/arch/{c500-architecture,hw-limitations,mxmaca-language-compiler,mxmaca-programming-guide}.md`，`metax_kernelopt_wiki/wiki/optimize/{kernel-optimization,gemm-optimization,memcpy-async-experience}.md`，`metax_kernelopt_wiki/wiki/ref/{mma-*-layout,optimization-pitfalls}.md`，`metax_kernelopt_wiki/wiki/guide/precision-guard.md`，`metax_kernelopt_wiki/wiki/SUMMARY.md:7-32`（本地清单 `sources/evidence/agent4kernel-hw/manifest.tsv`）。
