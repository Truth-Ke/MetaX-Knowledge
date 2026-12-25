# mcTlass 使用指南

<!-- BEGIN MANAGED NAVIGATION -->
本页按实际任务入口组织 mcTlass 短指南：先选对接口并核对 SDK 版本与特化，再从症状排查返回成功却输出没变，核对 grouped GEMM 元数据的生产与消费，并通过消费者/profiler 可观测名称与补充证据理解源仓中的 mcTlass 线索；细节以固定来源和 API 卡为准。

> 状态（含子目录）：稳定版（stable）5 张 · 草稿（draft）1 张 · 已废弃（deprecated）0 张。

## 主题导航

### 接口选择、正确性与 grouped 元数据

#### 稳定版（stable）
- [mcTlass 接口选取、构建版本与特化核验](interface-selection-build.md)
- [mcTlass 返回成功却输出没变：静默空操作与精度检查](success-but-wrong-output.md)
- [mcTlass grouped GEMM 元数据：seg_indptr、weight_indices 与 m_num_tiles_indptr](grouped-metadata.md)

### 源仓可观测名称与 MMA 操作数顺序证据

#### 稳定版（stable）
- [mcTlass 在消费者、热点分析与 profiler/trace 中的可观测名称](mctlass-observable-names-in-consumers-and-profilers.md)
- [mcTlass arch MMA 操作数顺序的源仓模板补充证据（A-first 与 B-first 并存，仍未裁决）](mctlass-mma-operand-order-source-evidence.md)

### C550 能力矩阵与负面索引（draft）

#### 草稿（draft）
- [MCTlassEx / mcTlass Base C550 能力矩阵与负面索引：attention 空白、Gather int32、softmax epilogue 与 Split-K 边界](mctlass-c550-capability-and-negative-index.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [mcTlass grouped GEMM 元数据：seg_indptr、weight_indices 与 m_num_tiles_indptr](grouped-metadata.md) — C500/SDK 3.8.2.6 grouped GEMM 的元数据生产与消费：seg_indptr 两种端点约定、weight_indices、m_num_tiles_indptr 前缀和手算、masked mask[g] 对比与静默不写反例。 (`kernel/mctlass/guides/grouped-metadata`, stable)
- [mcTlass 接口选取、构建版本与特化核验](interface-selection-build.md) — 按调用层与数据类型选取可用的 mcTlass 路径；区分公开 2.20.2 与 SDK 3.8.2.6/MCTLASS 2.10.0，给出头文件手算、构建命令、特化定位与错误分支。 (`kernel/mctlass/guides/interface-selection-build`, stable)
- [MCTlassEx / mcTlass Base C550 能力矩阵与负面索引：attention 空白、Gather int32、softmax epilogue 与 Split-K 边界](mctlass-c550-capability-and-negative-index.md) — C550-PL（MACA 3.10 / mctlassex 0.1.1）MCTlassEx 与 mcTlass Base 的固定能力矩阵：654 个头文件审计中 attention header=0、7 个 softmax 头仅服务 GEMM epilogue/预计算 norm-sum、Gather 迭代器只接受 32 位 int const*、GemmSplitKParallel 无 LSE 合并、TensorReduction 固定 4-D 切片、MCTlassEx MoE/GEMM API 的 dtype/activation/arch 限制，以及新 SDK 到达时的最小重审与恢复条件（不虚构 launch 上限与分配次数）。 (`kernel/mctlass/guides/mctlass-c550-capability-and-negative-index`, draft)
- [mcTlass arch MMA 操作数顺序的源仓模板补充证据（A-first 与 B-first 并存，仍未裁决）](mctlass-mma-operand-order-source-evidence.md) — 记录源仓手写 MACA GEMM 模板（64_64_64、vllm_e2e warp/CuTe）按 (a,b,accum) 调 __builtin_mxc_mma_16x16x16bf16，而 raw/wiki 文档与 legacy kernel_utils.h 宏写 (b,a,accum) 的证据冲突（A-first 与 B-first 并存）；只列证据，不裁决顺序，需数值测试确认。 (`kernel/mctlass/guides/mctlass-mma-operand-order-source-evidence`, stable)
- [mcTlass 在消费者、热点分析与 profiler/trace 中的可观测名称](mctlass-observable-names-in-consumers-and-profilers.md) — 仅依据源仓实际文件整理 mcTlass/mctlassEx 如何被 vLLM-MetaX 消费者、热点分析、profiler 后端正则、trace 类别与日志环境变量识别；明确源仓没有 mcTlass 头文件或实现，不声明 API、参数、内部实现、精度或性能。 (`kernel/mctlass/guides/mctlass-observable-names-in-consumers-and-profilers`, stable)
- [mcTlass 返回成功却输出没变：静默空操作与精度检查](success-but-wrong-output.md) — C500/SDK 3.8.2.6 上 mcTlass 编译并 launch 成功但 C/D 未变、部分错或尾块写坏的分层排查；哨兵、参考对比、阈值陷阱与可手算的向量尾块反例。 (`kernel/mctlass/guides/success-but-wrong-output`, stable)
<!-- END GENERATED INDEX -->
