# 排障手册

<!-- BEGIN MANAGED NAVIGATION -->
排障页以症状为入口：先定位构建/启动/静默错误，再按计算、访存、流水线、资源压力或调度尾波排查；剖析相关入口覆盖 hang/运行日志诊断、profiling 瓶颈分诊、trace-report 错误码排错（配置/SSH/目标环境、采集链路、阶段码与报告质量门、常见问题）与 GEMM shape/trace 门。

> 状态（含子目录）：稳定版（stable）32 张 · 草稿（draft）2 张 · 已废弃（deprecated）0 张。

## 主题导航

### 构建、版本、门控与无启动

#### 稳定版（stable）
- [架构门控内核与 MACA 拒绝路径](arch-gated-kernel.md)
- [编译构建可复现性与基准证据溯源](build-reproducibility.md)
- [算子 Schema 漂移：wheel、HEAD 与框架调用不一致](op-schema-drift.md)
- [静默不启动与空操作路径](silent-no-launch.md)

### 布局、缓存与边界类正确性问题

#### 稳定版（stable）
- [KV Cache 布局与 dtype 不匹配](cache-layout-mismatch.md)
- [跨步视图误读：在非连续张量上用形状算术](strided-layout-misread.md)
- [偏移、页步长与 top-k 边界的整数溢出](int-overflow.md)
- [向量访问边界故障：对齐、尾部与 ticket 越界](vector-access-boundary-fault.md)
- [Split-K 累加漂移：未初始化或被清零的 partial](split-k-accumulation-drift.md)

### 静默错误、MoE 路由与 wave 语义

#### 稳定版（stable）
- [静默错误答案：别名、布局、dtype 与边界陷阱](silent-wrong-answer.md)
- [Attention 状态合并：空状态 NaN 与跨步 LSE](attention-merge-empty-state.md)
- [MoE 路由损坏：错误 expert id、偏移与排序行](moe-routing-corruption.md)
- [手写归约与 scan 中的 32-lane warp 假设](warp-lane-assumption.md)
- [Wave-64 部分 mask、padding lane 与 sentinel 取值](wave64-partial-mask.md)

### 计算、访存与启动瓶颈

#### 稳定版（stable）
- [Compute-bound 内核：GEMM Roofline 与 MMA 利用](compute-bound.md)
- [Memory-bound 内核：HBM/L2 饱和判定与包络](memory-bound.md)
- [Launch-bound 负载与小 kernel 开销](launch-bound.md)
- [低占用率与延迟隐藏](low-occupancy.md)

### 流水线、归约与资源压力

#### 稳定版（stable）
- [Atomic 竞争与模拟原子操作](atomic-contention.md)
- [流水线停顿与 GVM/BSM 拥塞](pipeline-stalls.md)
- [Reduction 瓶颈：shuffle、共享 partial 与 atomic](reduction-bottleneck.md)
- [寄存器压力、溢出与 Private Memory](register-pressure.md)
- [Shared memory 压力与 BSM 限制](shared-memory-pressure.md)

### MoE 负载与尾波调度

#### 稳定版（stable）
- [MoE expert 不均、padding 与 kernel-M](moe-expert-imbalance.md)
- [Wave tail 与 Grid 量化](wave-tail.md)

### 性能剖析、hang 与 trace-report 排障

#### 稳定版（stable）
- [Kernel Hang 与同步死锁排查：mx-report、mx-diagease 运行时日志与最后可见进度分流](hang-and-runtime-log-diagnosis.md)
- [C500 profiling 分诊入口：bound.primary 分类、优先级与自动 diagnose 边界](profiling-bottleneck-triage.md)
- [trace-report 排错入口：TR-* 错误码按族分流、日志定位与双副本边界](trace-report-troubleshooting.md)
- [Profiler GEMM shape 与 trace 门的排障 runbook：CSV/正则、BLAS 日志、trace 类别与 trace-report 门](profiler-gemm-shape-and-trace-gates.md)

### trace-report 配置、采集与阶段/报告错误码

#### 稳定版（stable）
- [trace-report 配置 / SSH / 目标环境错误：TR-PF、TR-SSH、TR-TGT 与 flat YAML 清理语义](trace-report-config-ssh-target-errors.md)
- [trace-report 采集链路错误：TR-COL-005..013 与 TR-COL-014/015/016/017 plugin / kernel filter 校验](trace-report-collect-kernel-errors.md)

### trace-report 常见问题与参数/指标口径

#### 稳定版（stable）
- [trace-report 常见问题：mcProfiler 代理/端口、kernel filter、mcTracer typo、private_per_thread=0 与 dur=4](trace-report-common-issues.md)

### MACA 跨仓迁移与死代码陷阱（draft）

#### 草稿（draft）
- [NVIDIA 门控死代码、WARP_SIZE=32 与 cp.async 移植陷阱：13 仓审计与排查 Runbook](nvidia-gated-dead-code-and-warp32-porting-traps.md)

### 算子优化反模式与回归排障

#### 草稿（draft）
- [MACA 算子优化反模式与回归排障：wave64 假设、64 KiB SMEM、Slot-2 VALU、GVM/BSM 停顿、静默错误与 mxcc 分诊](maca-operator-optimization-anti-patterns-and-regressions.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [架构门控内核与 MACA 拒绝路径](arch-gated-kernel.md) — 排查 supported_archs、arch==89/90、__CUDA_ARCH__>=900 或文件名后缀把内核在 C500/C550(xcore1000) 上选掉的情形；给出确认门控、profiler 核对与停止条件。 (`kernel/shared/runbooks/arch-gated-kernel`, stable)
- [Atomic 竞争与模拟原子操作](atomic-contention.md) — 原子操作型 kernel 慢于字节/FLOP 预期且随写同一地址线程数恶化。记录按输出元素计数、profiler 无专用 atomic 计数器、A/B 判别、模拟 atomic 的来源报告性质与 block 归约替代。 (`kernel/shared/runbooks/atomic-contention`, stable)
- [Attention 状态合并：空状态 NaN 与跨步 LSE](attention-merge-empty-state.md) — Chunked prefill/MLA 合并 prefix 与 suffix 在线 softmax 状态时，两侧 LSE 均为 -inf 会产生 NaN；LSE 或输出跨步不一致会读错权重。记录 mcoplib merge_attn_states 源码行为与最小测试。 (`kernel/shared/runbooks/attention-merge-empty-state`, stable)
- [编译构建可复现性与基准证据溯源](build-reproducibility.md) — 构建命令成功不等于得到同一二进制。记录固定源码、构建产物、编译器/参数、正确性与计时记录；说明 C500 KDA v20 同命令不同哈希的观测边界与回放政策。 (`kernel/shared/runbooks/build-reproducibility`, stable)
- [KV Cache 布局与 dtype 不匹配](cache-layout-mismatch.md) — 缓存写路径与 attention 读路径必须在物理布局（NHD/HND）、dtype（E4M3/E5M2/INT8）、scale 布局和 page 元数据上一致；记录 mcoplib 39511c53 的当前分支、FlashMLA 拒绝 FP8、sV 别名风险与验证矩阵。 (`kernel/shared/runbooks/cache-layout-mismatch`, stable)
- [Compute-bound 内核：GEMM Roofline 与 MMA 利用](compute-bound.md) — 运行时间随 FLOPs 而非字节变化的预填充 GEMM/attention/卷积需要 compute-pipe duty 与同形状基线证明，而非仅高 AI。记录 C500 实测 FP32 7.37 TFLOPS 的边界、MMA 菜单/峰值口径冲突、反例与停止条件。 (`kernel/shared/runbooks/compute-bound`, stable)
- [Kernel Hang 与同步死锁排查：mx-report、mx-diagease 运行时日志与最后可见进度分流](hang-and-runtime-log-diagnosis.md) — 面向 Kernel Hang、同步死锁与运行期异常的排查手册：先按最后可见进度在主机、stream/event 依赖、是否 launch、通信与框架间分流；mx-report --dump-queue --pid 导出 hang 进程数据（ARM 不支持）、mx-report 日志导出/级别/模块/envinfo/compare；mx-diagease 诊断模块与默认配置、-m 监控异常文本与 3% counter 阈值、--check 与 log -p EID 解析；容器故障保留、退出条件与回退。 (`kernel/shared/runbooks/hang-and-runtime-log-diagnosis`, stable)
- [偏移、页步长与 top-k 边界的整数溢出](int-overflow.md) — 长上下文/paged kernel 的页索引乘步长、token×head×dim 与 batch×heads×partitions 乘积可能在 32 位有符号/无符号中溢出；记录 mcoplib MLA 实测、FlashMLA 修复记录与边界检测。 (`kernel/shared/runbooks/int-overflow`, stable)
- [Launch-bound 负载与小 kernel 开销](launch-bound.md) — 模型 step/算子链大部分时间 GPU 在 kernel 之间空闲。记录 timeline gap 判定、与 low-occupancy/tail/memory-bound 的区分、融合/持久/批处理手段，以及 corpus 无 C500 launch 微基准的限制。 (`kernel/shared/runbooks/launch-bound`, stable)
- [低占用率与延迟隐藏](low-occupancy.md) — 少数驻留 wave/AP 空闲并不自动等于性能瓶颈；记录 C500 mtreg/streg 公式与 per-wave 上限、block 大小与 PEU 关系、指标读取（effective_occupancy 0 不可用）、ReLU/C600 反例与验证。 (`kernel/shared/runbooks/low-occupancy`, stable)
- [MACA 算子优化反模式与回归排障：wave64 假设、64 KiB SMEM、Slot-2 VALU、GVM/BSM 停顿、静默错误与 mxcc 分诊](maca-operator-optimization-anti-patterns-and-regressions.md) — 面向 MACA 算子优化回归的排障手册：按症状定位六类高发问题（wave64 上的 32-lane shuffle/ballot、Triton/C++ 64 KiB 共享内存超限与 num_stages 膨胀、Slot-2 VALU 饱和拖慢 MMA、GVM 在途>12/BSM 16 条/连续 sts 停顿、缺 barrier 或 arrive 编码错配与 BF16 累计漂移导致的静默错解、mxcc 编译/运行时/NaN 非法访问分诊），并覆盖 xcore 架构门控、vLLM-metax patch 与 mcPytorch 兼容 workaround 回归；每条均绑定固定源码或既有硬件卡，status draft、未上机。 (`kernel/shared/runbooks/maca-operator-optimization-anti-patterns-and-regressions`, draft)
- [Memory-bound 内核：HBM/L2 饱和判定与包络](memory-bound.md) — 延迟随字节而非 FLOPs 变化的流式/解码 kernel，需要区分真正带宽饱和与未合并、部分行写、L2 抖动、occupancy、延迟或 wave tail。记录 C500 实测包络、指标线索、反例与停止条件。 (`kernel/shared/runbooks/memory-bound`, stable)
- [MoE expert 不均、padding 与 kernel-M](moe-expert-imbalance.md) — MoE 层慢于总 token 预期可能来自路由偏斜、每 expert M 向上 padding 到 kernel_m 的浪费、或每 expert/tile 调度与前端开销。记录合同术语、filter_expert 正确性语义、诊断指标与 stop 条件。 (`kernel/shared/runbooks/moe-expert-imbalance`, stable)
- [MoE 路由损坏：错误 expert id、偏移与排序行](moe-routing-corruption.md) — 当 expert GEMM 数值本身正确而输入行已损坏时，定位 align/gate/permute/scatter/prefix 发布环节：记录 -1 路由处理、sentinel 填充越界、prefix barrier、部分 wave 排序与流同步证据及断言。 (`kernel/shared/runbooks/moe-routing-corruption`, stable)
- [NVIDIA 门控死代码、WARP_SIZE=32 与 cp.async 移植陷阱：13 仓审计与排查 Runbook](nvidia-gated-dead-code-and-warp32-porting-traps.md) — 跨 mcoplib/vLLM-metax/sglang/DeepEP 的移植陷阱排查：host getSMVersion()=80 让 SM90/SM100 CUTLASS kernel 走 TORCH_CHECK_NOT_IMPLEMENTED 或静默空 kernel（fp8_blockwise_moe、dsv3_fused_a_gemm 两仓版本、qserve、marlin）；mxcc 不定义 __CUDA_ARCH__ 使 #if >=800/>=900 device body 被编空；USE_MACA 默认 ON 并在 vLLM-metax/csrc/core/cuda_compat.h 硬编码 WARP_SIZE=32、把 cp.async 退化为同步 int4/uint2 拷贝且 commit/wait 变空；__syncwarp() 默认 32-bit mask 漏 lanes 32–63（cache_kernels 错 token gather、mhc 用 __syncwarp(uint64_t(-1))、cooperative_topk/kda decode）；__maca_cvt_fp8_to_halfraw 的 __MACA_ARCH__>=890 分支溢出成 inf 需软件 fp8_to_float/子正规修正；vendored flash_attn sglang/python/sglang/kernels/aot/csrc/infllm_v2/flash_attn/src/kernel_traits.h 在 __CUDA_ARCH__ 未定义/<800 时 Has_cp_async=false 且退 SM75 MMA/DefaultCopy；DeepEP@3885404f 全仓 0 处 MACA 代码（CUDA-only、NVSHMEM、arch 9.0）；KDA decode 在 vLLM-metax 未编入 mcoplib 已编入但保留 32-lane 假设。含症状对照、审计步骤、退出条件与回滚；status draft，源码审计未上机复测。 (`kernel/shared/runbooks/nvidia-gated-dead-code-and-warp32-porting-traps`, draft)
- [算子 Schema 漂移：wheel、HEAD 与框架调用不一致](op-schema-drift.md) — 安装 wheel、固定源码 HEAD 与框架调用方的算子签名、参数默认值或命名空间不同，造成 AttributeError/arity 错误或静默派发另一实现；给出 schema 查询、版本核对与源码证据。 (`kernel/shared/runbooks/op-schema-drift`, stable)
- [流水线停顿与 GVM/BSM 拥塞](pipeline-stalls.md) — 多 stage 主循环本应重叠 load 与 compute，却退化为两者之和。记录 MACA 上 cp.async 不是 NVIDIA PTX 路径、wait/barrier 位置、GVM/BSM 资源阈值、stage/宽度权衡与实测 BK 回归。 (`kernel/shared/runbooks/pipeline-stalls`, stable)
- [Profiler GEMM shape 与 trace 门的排障 runbook：CSV/正则、BLAS 日志、trace 类别与 trace-report 门](profiler-gemm-shape-and-trace-gates.md) — 从“profile CSV 为空/相位误判、gemm-only shape 缺失、trace 类别未归类、trace-report 采集失败”入手的排查路径：采集铁律与配置、GetProfilerInfo/tag_backend/ProcessLog 缺陷、trace-category 阈值、trace-report TR 码与采集 scope 门、source-latency actionability 阈值；固定使用源仓原子技能副本，含退出条件与回滚。 (`kernel/shared/runbooks/profiler-gemm-shape-and-trace-gates`, stable)
- [C500 profiling 分诊入口：bound.primary 分类、优先级与自动 diagnose 边界](profiling-bottleneck-triage.md) — 从 trace-report 产出收敛到单一优化方向的前门分诊入口：先读 metrics_key，按 bound.primary（compute/memory/latency/occupancy/mixed/unclear）与 c500-heuristic 信号检查；给出六维度/诊断 playbook A–H/Tensor gate/source-line overlay 专题卡入口、优先级 F→A→C→D→B→E→G→H、自动 diagnose() 7 类 finding、三处文档-代码冲突、TENSOR_PATH_KERNEL_TOKENS gate、N/A 与 0 值边界与同 shape 收敛复测。 (`kernel/shared/runbooks/profiling-bottleneck-triage`, stable)
- [Reduction 瓶颈：shuffle、共享 partial 与 atomic](reduction-bottleneck.md) — 归约密集 kernel 慢于字节预期或半数 wave 出错时，先区分宽度错（32 vs 64）、长依赖链与原子竞争；记录 mcoplib 16-lane 子组/两级归约源码、C500 实测包络、反例与验证。 (`kernel/shared/runbooks/reduction-bottleneck`, stable)
- [寄存器压力、溢出与 Private Memory](register-pressure.md) — 增加并行/粗化/更大 fragment 后变慢，常见根因是寄存器溢出到 off-chip Private Memory 或占用率被 MTREG/STREG 限制。记录 C500 寄存器模型、ldp/stp 检测、降压力方法与反例。 (`kernel/shared/runbooks/register-pressure`, stable)
- [Shared memory 压力与 BSM 限制](shared-memory-pressure.md) — tile 理论可放下但占用低、shared 发射停顿或 bank conflict。分离 64 KiB/AP 容量、BSM 16-entry 两通道发射限制与 32 bank×4B 映射；记录源码 stage 公式、冲突指标、冲突文档与反例。 (`kernel/shared/runbooks/shared-memory-pressure`, stable)
- [静默不启动与空操作路径](silent-no-launch.md) — API 返回成功、输入可能已拷贝，但 kernel 未启动或选中了空模板 specialization；输出保持陈旧/未初始化。记录 mcTlass Base、flashattn hdim512、McFlashInfer 无效 static_assert、TileOPs 门控等检测与哨兵验证。 (`kernel/shared/runbooks/silent-no-launch`, stable)
- [静默错误答案：别名、布局、dtype 与边界陷阱](silent-wrong-answer.md) — kernel 返回成功、启动并给出看似合理但错误的数值。汇总 mcoplib/FlashMLA 固定源码中可核实的别名、空张量、半区激活、跨步、布局与精度 granularity 陷阱及整张量参考验证。 (`kernel/shared/runbooks/silent-wrong-answer`, stable)
- [Split-K 累加漂移：未初始化或被清零的 partial](split-k-accumulation-drift.md) — K 被切到多 block 累加到同一输出时，在累加 kernel 内做 init 未定义顺序，会把已累加 partial 清零或返回陈旧输出；记录 GPTQ split-K 历史修复、memset+copy 正确模式与测试。 (`kernel/shared/runbooks/split-k-accumulation-drift`, stable)
- [跨步视图误读：在非连续张量上用形状算术](strided-layout-misread.md) — kernel 用逻辑 shape（head*T+token、row*stride(-2)+idx）计算地址，而调用方传入 transpose、slice、storage offset 或 rank-3/4 视图；记录 merge LSE 与 RMSNorm 修复及显式 stride 规则。 (`kernel/shared/runbooks/strided-layout-misread`, stable)
- [trace-report 采集链路错误：TR-COL-005..013 与 TR-COL-014/015/016/017 plugin / kernel filter 校验](trace-report-collect-kernel-errors.md) — trace-report TR-COL 采集错误详解：TR-COL-005..013（mcTracer JSON、CycleTrace DPC、DPG SIGSEGV、mcProfiler JSON/per-kernel occurrence、manifest、COLLECT_TIMEOUT_SECONDS、small-workgroup recovery）与 TR-COL-014/015（kernel-probe plugin 加载失败、mxobjdump --list-elf 127）、TR-COL-016（CYCLE_TRACE_KERNEL_NAME 与 mcTracer args.name 不匹配，候选最多 8 个）、TR-COL-017（invalid mcTracer JSON）。 (`kernel/shared/runbooks/trace-report-collect-kernel-errors`, stable)
- [trace-report 常见问题：mcProfiler 代理/端口、kernel filter、mcTracer typo、private_per_thread=0 与 dur=4](trace-report-common-issues.md) — trace-report 03 常见问题速查：--case-name、CYCLE_TRACE_SAMPLE_MODE=C 与 kernel/repeat/tools.json、tools.json SIGKILL、多个 dpc_N.json、CycleTrace dur=4、kernel-probe plugin 与 source-latency 阶段区分、mcTracer shared_memeory_occupancy typo、private_per_thread=0 PM 溢出、mcProfiler 代理与 PROFILER_PORT 占用、replay 10-100x、MMA/NOP/AP busy Duty、Instruction Distribution cat vs name。 (`kernel/shared/runbooks/trace-report-common-issues`, stable)
- [trace-report 配置 / SSH / 目标环境错误：TR-PF、TR-SSH、TR-TGT 与 flat YAML 清理语义](trace-report-config-ssh-target-errors.md) — trace-report 配置、密码 SSH 与目标环境排错：TR-PF-001..023（flat YAML、未知 key、--config/--set 互斥、MACA_LINEINFO/OBJDUMP、PROFILER_PORT）、TR-SSH-001/002/003（TRACE_REPORT_SSH_PASSWORD、sshpass）、TR-TGT-001..009（REMOTE_WORKDIR、工具可执行、自动选卡失败）、SKIP_MCPROFILER 无 TR 码、受保护配置与清理语义。 (`kernel/shared/runbooks/trace-report-config-ssh-target-errors`, stable)
- [trace-report 排错入口：TR-* 错误码按族分流、日志定位与双副本边界](trace-report-troubleshooting.md) — C500（MACA）trace-report collect-run 工具链失败的入口分诊：从 cause_code、last_error_code、last_stderr、failed_stage 与 log: 路径提取 [TR-*]，按 PF/SSH/TGT/COL/SYNC/RUN/ART/CMP 分流到专题卡；附文档-代码漂移、03 常见问题入口与停止条件。 (`kernel/shared/runbooks/trace-report-troubleshooting`, stable)
- [向量访问边界故障：对齐、尾部与 ticket 越界](vector-access-boundary-fault.md) — 向量 load/store 假定对齐、整数个向量和索引不越界；记录未对齐 float4 trap、ceil 向量尾部越界写与 atomic ticket 无界索引三类机制及验证模式。 (`kernel/shared/runbooks/vector-access-boundary-fault`, stable)
- [手写归约与 scan 中的 32-lane warp 假设](warp-lane-assumption.md) — C500/C550 硬件 wave=64，但 CUDA 代码常硬编码 32-lane fold；记录 TileOPs segmented scan 在 C500 的实测错误、当前树 WARP_LANES 现状与多段测试规则。 (`kernel/shared/runbooks/warp-lane-assumption`, stable)
- [Wave tail 与 Grid 量化](wave-tail.md) — kernel 平均吞吐远低于每 block 工作量暗示值，最后波次多数 AP 空闲；记录 104 AP/4 PEU/8 waves-per-PEU 几何、105 块例子、persistent/ReLU 反例、split-K/调度选择和 tail 指标。 (`kernel/shared/runbooks/wave-tail`, stable)
- [Wave-64 部分 mask、padding lane 与 sentinel 取值](wave64-partial-mask.md) — MACA 以 64-lane wave 执行；非 64 倍数 valid lane 或 padding lane 使用 0.0 sentinel 参与 max/sum/sort 会产出错误 expert/NaN/挂起；记录固定源码模式、部分名 barrier 与检测。 (`kernel/shared/runbooks/wave64-partial-mask`, stable)
<!-- END GENERATED INDEX -->
