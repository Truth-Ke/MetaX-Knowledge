# mcTlass 样例与模板

<!-- BEGIN MANAGED NAVIGATION -->
结合 mcTlass 头文件与 mcoplib/vLLM/SGLang 真实调用方整理的端到端实例化模板与元数据契约样例。

> 状态（含子目录）：稳定版（stable）0 张 · 草稿（draft）2 张 · 已废弃（deprecated）0 张。

## 主题导航

### Dense / Split-K / Grouped / W8A8 GEMM 样例

#### 草稿（draft）
- [mcTlass 稠密 GEMM、Split-K Parallel、Universal 与 StreamK 实例：形状参数、workspace 与 initialize 调用序列](mctlass-dense-and-splitk-gemm-example.md)
- [mcTlass Grouped/Masked Grouped GEMM 与 W8A8/FP8 缩放 GEMM 实例：元数据缓冲、scale epilogue 与平台门卫](mctlass-grouped-and-w8a8-scaled-gemm-example.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [mcTlass 稠密 GEMM、Split-K Parallel、Universal 与 StreamK 实例：形状参数、workspace 与 initialize 调用序列](mctlass-dense-and-splitk-gemm-example.md) — 基于固定 mcTlass 快照与 McFlashInfer vendored mcTlass 的可核对实例：device::Gemm、GemmSplitKParallel、GemmUniversal/GemmUniversalBase 与 StreamK 的模板形状、Alignment、kStages、EpilogueOutputOp、workspace 尺寸公式、can_implement/initialize/run 调用序列，以及 McFlashInfer/mcoplib/vLLM-metax 消费方的真实参数。 (`kernel/mctlass/examples/mctlass-dense-and-splitk-gemm-example`, draft)
- [mcTlass Grouped/Masked Grouped GEMM 与 W8A8/FP8 缩放 GEMM 实例：元数据缓冲、scale epilogue 与平台门卫](mctlass-grouped-and-w8a8-scaled-gemm-example.md) — 固定快照中的可核对实例：mcoplib/SGLang 的 MaskedGroupedGEMM 与 ContinuousGroupedGEMM int8 路径、vLLM-metax W8A8 scaled_mm/azp 的 shape/stride/alignment 检查、FP8 block-scale 的 group_size 与 layout kwargs、scale epilogue 枚举，以及 C500/C550/C600-U 设备名与 capability 门卫。 (`kernel/mctlass/examples/mctlass-grouped-and-w8a8-scaled-gemm-example`, draft)
<!-- END GENERATED INDEX -->
