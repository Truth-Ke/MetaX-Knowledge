# mcTriton 指南

<!-- BEGIN MANAGED NAVIGATION -->
按全局硬约束、编译/自动调优、vLLM/SGLang 真实补丁排坑以及按算子类别划分的设计指南组织。

> 状态（含子目录）：稳定版（stable）0 张 · 草稿（draft）5 张 · 已废弃（deprecated）0 张。

## 主题导航

### 全局约束、启发式与排坑

#### 草稿（draft）
- [mcTriton 全局硬约束与 64-lane warp（warp64）规则](mctriton-global-constraints-and-wave64-rules.md)
- [mcTriton Inductor MACA 启发式与 Autotune 配置矩阵](mctriton-inductor-maca-heuristics-and-autotune.md)
- [mcTriton 在 vLLM/SGLang 的缺陷补丁与迁移陷阱](mctriton-vllm-sglang-bugfix-and-migration-pitfalls.md)

### 算子设计指南（Attention/MLA/KV/MoE/Mamba/Norm）

#### 草稿（draft）
- [mcTriton 算子设计：Attention、MLA 与 KV Cache 布局](mctriton-operator-design-attention-mla-and-kvcache.md)
- [mcTriton 算子设计：MoE、Mamba SSD 与 Norm 融合边界](mctriton-operator-design-moe-mamba-and-norm.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [mcTriton 全局硬约束与 64-lane warp（warp64）规则](mctriton-global-constraints-and-wave64-rules.md) — 从 mcoplib/vLLM-metax/sglang/mcPytorch 固定源码提炼的 MACA Triton 设计期硬约束：64-lane warp 与 16-lane shuffle 子组、255 寄存器/线程、C500/C550 64 KiB 与 C600-U 128 KiB 共享内存及 num_stages/num_warps 封顶、xcore1000/xcore1008 arch==80 与 METAX C600-U 两套分派、tl.constexpr 与边界掩码、编译器硬限制（无 3D 批量 dot、无切片/constexpr[0]、fp8e4nv 不能作 tl.dot RHS、e2m1x2 指令无法加载、TMA 不支持）与 tl.dot 精度规则；status draft，未上机复测。 (`kernel/mctriton/guides/mctriton-global-constraints-and-wave64-rules`, draft)
- [mcTriton Inductor MACA 启发式与 Autotune 配置矩阵](mctriton-inductor-maca-heuristics-and-autotune.md) — mcPytorch torch/_inductor/maca/triton_heuristics 的 MACA 专用 pointwise/reduction/persistent 阈值表（bs=clamp(numel//128,256,2048)、MAX_R0_BLOCK=2048、MAX_PERSISTENT_BLOCK_NUMEL_MACA=8192、xblock∈{1,8,32,128}、warp=nel//(k*64) 封顶 16），叠加 mcoplib KDA/GLA/chunk-KDA、sglang Mamba SSD/DSV4 分桶与 MoE/INT8 组 GEMM 的 autotune 配置档位与裁剪规则；含 64-lane warp 接线、MACA_TORCH_COMPILE_CONF 开关与各内核默认配置表；status draft，未上机复测。 (`kernel/mctriton/guides/mctriton-inductor-maca-heuristics-and-autotune`, draft)
- [mcTriton 算子设计：Attention、MLA 与 KV Cache 布局](mctriton-operator-design-attention-mla-and-kvcache.md) — 固定源码驱动的 Attention/MLA/KV Cache 算子设计指南：vLLM decode_attention 的 MACA 专用 BLOCK 8/16、num_warps 1、grouped num_stages=1 与 split-KV（幂次 2、最小工作 512、SM*2 封顶）；unified_attention 的 TILE_SIZE 选择、64KiB 共享内存 stage 降级、TMA 拒绝与 2D/3D 路径；TritonMLA 后端 dtype/block-size/workspace 契约；DeepSeek V4 paged FP8 KV 布局（448+64 bytes、7+1 ue8m0）与分桶反量化；sparse prefill block-score 与 bitonic top-k；indexer/RoPE 量化插入与 KV store 的 FP8/MXFP4/INT8 布局；含 tile/grid/autotune 对比表；status draft，未上机复测。 (`kernel/mctriton/guides/mctriton-operator-design-attention-mla-and-kvcache`, draft)
- [mcTriton 算子设计：MoE、Mamba SSD 与 Norm 融合边界](mctriton-operator-design-moe-mamba-and-norm.md) — 固定源码驱动的 MoE/Mamba/Norm 算子设计指南：SGLang/mcoplib fused MoE（IS_MACA 提升 fp8 dot、mctlassEx 直通、BLOCK512 act_and_mul、moe_sum_reduce BLOCK_M=1/BLOCK_DIM=2048/nw16、共享专家追加）、vLLM TritonMoE（staged_config、SWIGLUSTEP clamp 7.0 补丁、W4A16 仅 bf16、filter_expert 门禁）、INT8 组 GEMM+combine（128×256×128 nw8 ns2、int32 累加、relaxed atomic_add）、Mamba SSD 四段流水与 autotune 裁剪表、Diffusion RMSNorm/GroupNorm+SiLU 的单遍-分块-两遍边界、McFlashInfer Triton norm/activation/quant 的 fp32 规约与 dtype clamp 契约；status draft，未上机复测。 (`kernel/mctriton/guides/mctriton-operator-design-moe-mamba-and-norm`, draft)
- [mcTriton 在 vLLM/SGLang 的缺陷补丁与迁移陷阱](mctriton-vllm-sglang-bugfix-and-migration-pitfalls.md) — 按 vLLM-metax patch/bugfix/triton_support 与 mcoplib/sglang 固定源码整理的 6 类真实缺陷：chunk_delta_h 共享内存超限只留 num_stages=1、KDA 不支持 32-warp 配置、MoE-LoRA 驱动上报 98304 与 Triton 65536 校验不一致、rejection_sample 1024 重采样块设备内存越界与四重 clamp、xcore1000 GLM5.3 KDA 分支隔离/workspace 复用、SGLang/vLLM 的 FP8 dot 提升、TMA 拒绝、decode attention BLOCK/num_stages 调低与 SWIGLUSTEP clamp 补丁；每条给出症状→根因→代码级修法；status draft，未上机复测。 (`kernel/mctriton/guides/mctriton-vllm-sglang-bugfix-and-migration-pitfalls`, draft)
<!-- END GENERATED INDEX -->
