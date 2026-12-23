# 算子样例与模板

<!-- BEGIN MANAGED NAVIGATION -->
本页按原型总览与模板类别组织可运行样例和起点模板。

> 状态（含子目录）：稳定版（stable）7 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 算子原型总览

#### 稳定版（stable）
- [算子模板的核型地图](kernel-archetypes.md)

### 注意力与 MoE 模板

#### 稳定版（stable）
- [McFlashInfer 分页 decode attention 算子模板](operator-template-mcflashinfer-batch-decode.md)
- [mcoplib MoE gate 算子模板](operator-template-mcoplib-moe-gate.md)

### GEMM 与逐元素模板

#### 稳定版（stable）
- [mcTlass 稠密 GEMM 算子模板（C500，FP16/BF16）](operator-template-mctlass-dense-gemm.md)
- [独立式 BF16 分块 GEMM 与 RMSNorm 反向算子模板](operator-template-standalone-bf16-training.md)
- [独立式掩码 softmax 与包含式 cumprod 行算子模板](operator-template-standalone-row-ops.md)
- [手写 MACA CuTe/warp BF16 GEMM 模板（tmp_cute_ori / tmp_use / 64_64_64）常量、fragment 映射与反例](operator-template-maca-builtin-bf16-gemm.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [算子模板的核型地图](kernel-archetypes.md) — 按算子形状组织的适配地图：线程/块映射、内存布局、启动、参考测试与失败模式；库模板与独立模板的已验证范围与反例。 (`kernel/shared/examples/kernel-archetypes`, stable)
- [手写 MACA CuTe/warp BF16 GEMM 模板（tmp_cute_ori / tmp_use / 64_64_64）常量、fragment 映射与反例](operator-template-maca-builtin-bf16-gemm.md) — 三类手写 MACA BF16 GEMM 模板的实例化与手算：vllm_e2e warp 128x128x16（13 参 wmma_launch）、未接线 CuTe 4-stage 128x128x128（64KB shared、arrive_gvmcnt/bsmcnt、XOR swizzle、谓词加载）、gemm_builtin_testgen 64_64_64 32x32x16（ptx.h 同步 CP_ASYNC stub）；包含 64-lane 16x16x16 BF16 fragment 映射、f32x2→bf16x2 RNE 打包与 builtin 习惯，标明手写模板非 mcTlass 库、源仓矛盾与未验证项。 (`kernel/shared/examples/operator-template-maca-builtin-bf16-gemm`, stable)
- [McFlashInfer 分页 decode attention 算子模板](operator-template-mcflashinfer-batch-decode.md) — 基于固定 McFlashInfer 源码与 JIT 生成单元的可运行分页 batch-decode 模板；记录 C500 单配置构建、正确性、负向测试与计时边界。 (`kernel/shared/examples/operator-template-mcflashinfer-batch-decode`, stable)
- [mcoplib MoE gate 算子模板](operator-template-mcoplib-moe-gate.md) — mcoplib fused_moe_gate_deepseek 的独立可运行抽取模板；覆盖 sigmoid/softmax 门控选择、分组 top-k、可选重归一化与缩放，记录 C500 单模板验证边界。 (`kernel/shared/examples/operator-template-mcoplib-moe-gate`, stable)
- [mcTlass 稠密 GEMM 算子模板（C500，FP16/BF16）](operator-template-mctlass-dense-gemm.md) — 通过 MacaGemmGrouped（problem_count=1）的 SDK 专有路径在 C500 上运行稠密 FP16/BF16 GEMM 的模板；记录 shape 守卫、构建/测试/计时与失败路径。 (`kernel/shared/examples/operator-template-mctlass-dense-gemm`, stable)
- [独立式 BF16 分块 GEMM 与 RMSNorm 反向算子模板](operator-template-standalone-bf16-training.md) — 基于 KernelWiki 固定模板的独立 CUDA-C++ 实现，覆盖 BF16 GEMM 与 RMSNorm 反向；仅记录 C500 round-10 回放结果与边界。 (`kernel/shared/examples/operator-template-standalone-bf16-training`, stable)
- [独立式掩码 softmax 与包含式 cumprod 行算子模板](operator-template-standalone-row-ops.md) — 独立 CUDA-C++ 行算子模板：FP32 掩码行 softmax 与包含式 cumprod；仅记录 C500 round-10 回放结果与契约边界。 (`kernel/shared/examples/operator-template-standalone-row-ops`, stable)
<!-- END GENERATED INDEX -->
