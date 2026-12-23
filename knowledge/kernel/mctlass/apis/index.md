# mcTlass API 参考

<!-- BEGIN MANAGED NAVIGATION -->
本页按使用路径汇总 mcTlass 与 MCTlassEx 的接口契约：先看入门与目录，再看架构布局、GEMM 主循环、卷积归约和 MCTlassEx 融合算子。

> 状态（含子目录）：稳定版（stable）20 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 入门、作者指南与内核目录

#### 稳定版（stable）
- [mcTlass operator authoring guide](mctlass-authoring-guide.md)
- [mcTlass GEMM kernel-class catalog](mctlass-gemm-kernel-catalog.md)
- [mcTlass dense GEMM example (C500, FP16/BF16)](mctlass-example-dense-gemm.md)

### 架构、布局与基础工具

#### 稳定版（stable）
- [mcTlass arch MMA and MACA builtins](mctlass-arch-mma.md)
- [mcTlass vendored CuTe layer](mctlass-cute-layer.md)
- [mcTlass tensor-op layouts](mctlass-layout.md)
- [mcTlass public core utilities](mctlass-public-core.md)
- [mcTlass transform iterators and thread maps](mctlass-public-transform.md)

### GEMM 设备层、主循环与 Epilogue

#### 稳定版（stable）
- [mcTlass device GEMM](mctlass-device-gemm.md)
- [mcTlass threadblock MMA mainloop](mctlass-threadblock-mma.md)
- [mcTlass warp MMA](mctlass-warp-mma.md)
- [mcTlass epilogue](mctlass-epilogue.md)

### 卷积与归约

#### 稳定版（stable）
- [mcTlass convolution (Conv2d / Conv3d implicit GEMM)](mctlass-conv.md)
- [mcTlass reduction (TensorReduction, ReduceSplitK, thread/CTA reductions)](mctlass-reduction.md)

### MCTlassEx 与融合算子接口

#### 稳定版（stable）
- [MCTlassEx contiguous grouped GEMM API](contiguous-grouped-gemm.md)
- [MCTlassEx fused MoE GEMM](mctlass-ex-fused-moe.md)
- [MCTlassEx HC prenorm GEMM](mctlass-ex-hc-prenorm-gemm.md)
- [MacaLinearCombinationScale epilogue](mctlass-ex-linear-combination-scale.md)
- [MCTlassEx masked grouped GEMM](mctlass-ex-masked-grouped-gemm.md)
- [MCTlassEx ScaledGEMM](mctlass-ex-scaled-gemm.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [MCTlassEx contiguous grouped GEMM API](contiguous-grouped-gemm.md) — MCTlassEx contiguous grouped GEMM 接口约束：seg_indptr 分段、m_num_tiles_indptr、仅五种 threadblock shape 有真实 mainloop、未支持/空组边界；对照 SDK 3.8.2.6 header manifest 与本地 mcoplib/SGLang 源码。 (`kernel/mctlass/apis/contiguous-grouped-gemm`, stable)
- [mcTlass arch MMA and MACA builtins](mctlass-arch-mma.md) — mcTlass arch MMA 与 MACA builtins：public 2.20.2 与 SDK 3.8.2.6 的 arch 目录行级映射、MACA builtin ABI、MacaMma 特化与编译门控；对照 header manifest 的 23 项 arch 文件与本地 public 树。 (`kernel/mctlass/apis/mctlass-arch-mma`, stable)
- [mcTlass operator authoring guide](mctlass-authoring-guide.md) — mcTlass 算子编写指南：基于旧 Wiki 固定记录与 header manifest 的 SDK 3.8.2.6 三类可工作路径、模板参数与构建/调试清单；对照 public 2.20.2 差异及旧 Wiki 记录的 dense GEMM C500 历史 artifact。 (`kernel/mctlass/apis/mctlass-authoring-guide`, stable)
- [mcTlass convolution (Conv2d / Conv3d implicit GEMM)](mctlass-conv.md) — mcTlass 卷积（Conv2d/Conv3d implicit GEMM）：public/SDK 两树 conv 文件映射、implicit GEMM 设计、iterator 谓词与 3-D 限制、仅 header-reachable 的边界；以 header manifest 核对 66 个 conv 文件的 4 处差异。 (`kernel/mctlass/apis/mctlass-conv`, stable)
- [mcTlass vendored CuTe layer](mctlass-cute-layer.md) — mcTlass vendored CuTe 层：public mcTlass 无 cute/，SDK 3.8.2.6 与 FlashMLA/flashattn/McFlashInfer 各 vendor 一份；记录 71 文件身份、disabled NVIDIA surface、live MACA 路径与本地 McFlashInfer vendor 核对。 (`kernel/mctlass/apis/mctlass-cute-layer`, stable)
- [mcTlass device GEMM](mctlass-device-gemm.md) — mcTlass device GEMM：classic 与 universal 设备包装器、SDK-only Maca* 设备类、Split-K 四种实现、静默 no-op 与失败模式；核对 manifest 中 gemm/device 19 个 public 文件全同与 SDK 31 项差异。 (`kernel/mctlass/apis/mctlass-device-gemm`, stable)
- [mcTlass epilogue](mctlass-epilogue.md) — mcTlass epilogue：继承 CUTLASS epilogue 栈与 MACA direct-store 栈、76 个 public 文件与 143 个 SDK 文件覆盖/差异、Thread/Threadblock/Warp 覆盖表与 no-op 路径；以 manifest 验证 20 个差异文件与 67 个 SDK-only 文件。 (`kernel/mctlass/apis/mctlass-epilogue`, stable)
- [MCTlassEx fused MoE GEMM](mctlass-ex-fused-moe.md) — MCTlassEx fused MoE GEMM（mctlassMoeGemm / FusedMoeGEMM）：SDK 3.8.2.6 frontend_op/闭源 libmctlassEx 契约、INT8/W4A16/BF16 分派与 tile 矛盾、consumer 调用合同；核对 manifest 中 frontend_op 文件与本地 vLLM/SGLang 消费者。 (`kernel/mctlass/apis/mctlass-ex-fused-moe`, stable)
- [MCTlassEx HC prenorm GEMM](mctlass-ex-hc-prenorm-gemm.md) — MCTlassEx HC prenorm GEMM：融合 sqr_sum reduction 与 GEMM 的专用 Ex API，W32A16（bf16 A / fp32 B,C）TN 布局与 ScaleAvBv epilogue；记录 split-K 1/4/16 约束与本地 vLLM 消费者核对。 (`kernel/mctlass/apis/mctlass-ex-hc-prenorm-gemm`, stable)
- [MacaLinearCombinationScale epilogue](mctlass-ex-linear-combination-scale.md) — MacaLinearCombinationScale 量化 epilogue：SDK-only 扩展的模板/ScaleType 编码、算术、构造路径与实例化；public 2.20.2 缺失，记录 header-only 未验证风险与 Open risk 边界。 (`kernel/mctlass/apis/mctlass-ex-linear-combination-scale`, stable)
- [MCTlassEx masked grouped GEMM](mctlass-ex-masked-grouped-gemm.md) — MCTlassEx masked grouped GEMM：固定 MxNxK 每组 + mask[g] 限制有效行、与 contiguous/MoE 语义区分、Python/C++ 分派与未构建 consumer 边界；保留 contract masked-grouped-gemm-api 并核对 manifest 与本地 SGLang 消费者。 (`kernel/mctlass/apis/mctlass-ex-masked-grouped-gemm`, stable)
- [MCTlassEx ScaledGEMM](mctlass-ex-scaled-gemm.md) — MCTlassEx ScaledGEMM：dense W8A8/W8A16/W4A16/FP8 blockwise 分派、header/闭源 libmctlassEx 实例化差异、死参数与 consumer 约束；保留 scaled-gemm-w8a8-dense 契约并核对 manifest 与本地 vLLM/SGLang。 (`kernel/mctlass/apis/mctlass-ex-scaled-gemm`, stable)
- [mcTlass dense GEMM example (C500, FP16/BF16)](mctlass-example-dense-gemm.md) — mcTlass dense GEMM C500 示例与反例：固定旧 Wiki artifact 记录的 MacaGemmGrouped(problem_count=1) FP16/BF16 历史可运行路径、device::Gemm no-op 与 dense MacaGemmUniversal 编译失败证据，含 N%4/K%8 tail guard。 (`kernel/mctlass/apis/mctlass-example-dense-gemm`, stable)
- [mcTlass GEMM kernel-class catalog](mctlass-gemm-kernel-catalog.md) — mcTlass GEMM kernel-class 目录：public/SDK gemm/kernel 与 gemm/thread 的类清单、default_* 工厂、MACA-only kernel 族、Params/workspace/模式分派、no-op/死代码与 vendored 树边界。 (`kernel/mctlass/apis/mctlass-gemm-kernel-catalog`, stable)
- [mcTlass tensor-op layouts](mctlass-layout.md) — mcTlass tensor-op layout：全局/共享内存布局对象模型、Volta/sm75/sm80 swizzle、21 个 Maca layouts、vendored 树差异与 permute 契约违反；以 manifest 核对 9 个 layout 头文件与 SDK 字节一致。 (`kernel/mctlass/apis/mctlass-layout`, stable)
- [mcTlass public core utilities](mctlass-public-core.md) — mcTlass public core utilities：39 个核心头文件与 SDK 2.10.0 的 32/39 字节一致、matrix.h 14129 行与 set_slice3x3 解析阻断、scalar 数值/转换/Matrix/TensorRef 契约与静默错误清单。 (`kernel/mctlass/apis/mctlass-public-core`, stable)
- [mcTlass transform iterators and thread maps](mctlass-public-transform.md) — mcTlass transform iterators 与 thread maps：predicated/regular iterator 家族、谓词引擎的 residue-first 访问顺序、shared/vector/scale-bias 路径、compile-time 除尽契约；核对 manifest 25/24/1 与 SDK 26 项。 (`kernel/mctlass/apis/mctlass-public-transform`, stable)
- [mcTlass reduction (TensorReduction, ReduceSplitK, thread/CTA reductions)](mctlass-reduction.md) — mcTlass reduction：TensorReduction、ReduceSplitK、thread/kernel/device 分层与 MACA-only maca_reduction.h；核对 manifest/public 11 个文件全部一致、SDK 多 1 个文件及契约不匹配/失败模式。 (`kernel/mctlass/apis/mctlass-reduction`, stable)
- [mcTlass threadblock MMA mainloop](mctlass-threadblock-mma.md) — mcTlass threadblock MMA mainloop：MmaMultistage 架构/MmaBase 存储/lane XOR swizzle/8 个 mainloop 特化、DefaultMma dispatch、SDK-only MacaMmaMultistage；核对 manifest/public gemm/threadblock 37 文件与 3 处差异。 (`kernel/mctlass/apis/mctlass-threadblock-mma`, stable)
- [mcTlass warp MMA](mctlass-warp-mma.md) — mcTlass warp MMA：MmaTensorOp 的 fragment/lane 映射、tile iterator 家族（NVIDIA 32-thread 与 Maca* 64-lane）、precompute/SM70/SM80/SIMT/scale-bias/sparse、空实现与 SDK-only MacaMmaTensorOp；核对 manifest/public gemm/warp 35 文件与 4 处差异。 (`kernel/mctlass/apis/mctlass-warp-mma`, stable)
<!-- END GENERATED INDEX -->
