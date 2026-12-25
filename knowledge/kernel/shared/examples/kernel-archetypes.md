---
type: Example
title: 算子模板的核型地图
description: 按算子形状组织的适配地图：线程/块映射、内存布局、启动、参考测试与失败模式；库模板与独立模板的已验证范围与反例。
tags:
- task.design
- task.implementation
- topic.operators
- topic.architecture
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/templates/kernel-archetypes.md
  locator: wiki/templates/kernel-archetypes.md
- key: repo-mcoplib-readme
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcoplib/README.md#L1-L27
  locator: sources/repos/mcoplib/README.md#L1-L27
- key: repo-mcflashinfer-readme
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcflashinfer/README.md#L1-L99
  locator: sources/repos/mcflashinfer/README.md#L1-L99
- key: repo-mctlass-readme-mx
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mctlass/README_MX.md#L1-L101
  locator: sources/repos/mctlass/README_MX.md#L1-L101
- key: sdk-maca-3-8-2-6
  role: constraint
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md#L1-L80
- key: template-mctlass-readme
  role: primary
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/mctlass-dense-gemm/README.md#L1-L175
  locator: artifacts/templates/mctlass-dense-gemm/README.md#L1-L175
- key: template-mcflashinfer-readme
  role: primary
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/mcflashinfer-batch-decode/README.md#L1-L216
  locator: artifacts/templates/mcflashinfer-batch-decode/README.md#L1-L216
- key: template-moe-gate-readme
  role: primary
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/mcoplib-moe-gate/README.md#L1-L111
  locator: artifacts/templates/mcoplib-moe-gate/README.md#L1-L111
- key: template-row-ops-readme
  role: primary
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-row-ops/README.md#L1-L29
  locator: artifacts/templates/standalone-row-ops/README.md#L1-L29
- key: template-bf16-readme
  role: primary
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-bf16-training/README.md#L1-L29
  locator: artifacts/templates/standalone-bf16-training/README.md#L1-L29
- key: code-mcoplib-elementwise
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_bias_gelu.cu
  locator: op/fused_bias_gelu.cu; kernel/fused_gelu_kernel.h
- key: code-mcoplib-row-scan
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/rms_norm_vllm.cuh
  locator: kernel/rms_norm_vllm.cuh; op/qk_rms_norm.cu; op/chunk_gated_delta_rule_fwd_h_native.cu; op/fused_sigmoid_gating_delta_rule_update_native.cu
- key: code-mcoplib-moe
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_moe_gate_deepseek.cu#L64-L138
  locator: op/fused_moe_gate_deepseek.cu#L64-L138; kernel/fused_moe_gate_deepseek.cuh#L129-L365
- key: code-mcflashinfer
  role: implementation
  snapshot: practice-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/batch_decode.cu#L37-L196
  locator: csrc/batch_decode.cu#L37-L196; include/flashinfer/attention/decode.cuh#L209-L213; csrc/activation.cu; include/flashinfer/norm.cuh
- key: code-mctlass
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/gemm_grouped.h#L50-L61
  locator: include/mctlass/gemm/device/gemm_grouped.h#L50-L61
aliases:
- template-kernel-archetypes
- kernel-archetypes
- archetype-cards
- maca
- metax
- moe
- gemm
- attention
- normalization
- routing
- topk
- reduction
- scan
- paged-attention
- cuda-cpp
- mctlass-cpp
- python
- build
- jit
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: masked-softmax-row-fp32
  operator: masked-softmax
  match:
    layout: row-major
    dtype: fp32
    mask_dtype: uint8
    axis: last
    all_masked: excluded
  pending:
  - hidden_size
  - input_stride
  boundary: Contract from the round-10 standalone task. At least one uint8 keep value per row is required.
  semantics: Normalize FP32 scores across the last axis using only kept entries.
  fields:
    reference: Stable softmax after setting masked positions to negative infinity.
  evidence:
  - old-wiki
  - template-row-ops-readme
source_paths:
- op/fused_moe_gate_deepseek.cu
- kernel/fused_moe_gate_deepseek.cuh
- csrc/batch_decode.cu
- include/flashinfer/attention/decode.cuh
- include/mctlass/gemm/device/gemm_grouped.h
claims:
- id: contract-masked-softmax-row-fp32
  kind: code
  section: 契约：掩码行 softmax
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - template-row-ops-readme
  - code-mcoplib-row-scan
  locator: wiki/templates/kernel-archetypes.md; artifacts/templates/standalone-row-ops/README.md#L1-L12
  note: 契约 masked-softmax-row-fp32：FP32 行优先 logits、uint8 keep mask、末维归约、排除全掩码行；pending=[hidden_size, input_stride] 保持不变。
- id: template-evidence-map
  kind: doc
  section: 模板索引与证据范围
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - template-mctlass-readme
  - template-mcflashinfer-readme
  - template-moe-gate-readme
  - template-row-ops-readme
  - template-bf16-readme
  locator: artifacts/templates/*/README.md
  note: 各核型均有归档 C500 记录：GEMM 与 MoE gate 和 McFlashInfer decode 有 2026-12-04 模板记录，独立 BF16/行算子有 round-10 回放；Transpose 仅 round-6 归档而无本地工作树。
- id: gemm-attention-moe-caveats
  kind: code
  section: GEMM（稠密与分组）
  scope:
    platforms:
    - c500
  evidence:
  - template-mctlass-readme
  - code-mctlass
  - template-mcflashinfer-readme
  - code-mcflashinfer
  - template-moe-gate-readme
  - code-mcoplib-moe
  locator: artifacts/templates/mctlass-dense-gemm/README.md#L120-L175; csrc/batch_decode.cu#L128-L133; op/fused_moe_gate_deepseek.cu#L99-L138
  note: 已验证 GEMM 仅 TN 约定与固定 tile；decode 不校验 page id/last_page_len 且 C500 仅测一配置；MoE gate host 仅接受枚举组合、输出权重 FP32/IDs INT32、DeepSeek 与 SGLang 缩放方向相反。
- id: elementwise-row-scan-seams
  kind: code
  section: 逐元素与融合逐元素
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - code-mcoplib-elementwise
  - code-mcoplib-row-scan
  - code-mcflashinfer
  locator: wiki/templates/kernel-archetypes.md; mcoplib/kernel/rms_norm_vllm.cuh
  note: 逐元素/行归约/扫描的映射、FP32 累加、尾部与状态重置反例来自旧 Wiki 汇总与固定源码；LayerNorm 均值中心化与 RMSNorm 源码不应混用。
gaps: []
---
# 算子模板的核型地图

库模板（`mctlass-dense-gemm`、`mcflashinfer-batch-decode`、`mcoplib-moe-gate`）固定了构建、host 绑定、参考、测试与 benchmark 骨架；本卡固定随算子形状变化的部分：线程/块映射、内存布局、启动配置、测试形状与该形状引入的失败模式。卡不是完整实现：可运行代码是模板，卡是适配地图。表中每个核型都有归档 C500 证据来源；库模板覆盖 GEMM/Attention/MoE 路由，独立模板覆盖逐元素、行归约/扫描、卷积与 gather/scatter；Transpose 仅有 round-6 归档运行，没有本地工作树。

| 核型 | 工作模板 | C500 证据 |
|---|---|---|
| GEMM | `template-mctlass-dense-gemm` | 编译 + 运行（2026-12-04） |
| Attention | [Contiguous decode](../operators/paged-attention.md#worked-template)、`template-mcflashinfer-batch-decode` | 固定配置 CUDA-C++ 运行（2026-12-04） |
| MoE routing | `template-mcoplib-moe-gate` | 运行（2026-12-04） |
| Elementwise | [SwiGLU](../operators/activation.md#worked-template) | 归档 C500 运行 |
| Row reduction | [Masked softmax](operator-template-standalone-row-ops.md) | round-10 C500 回放 |
| Scan / recurrent | [Inclusive cumprod](operator-template-standalone-row-ops.md) | round-10 C500 回放 |
| Stencil / convolution | [Direct Conv2d](../operators/stencil-conv.md#worked-template) | 归档 C500 运行 |
| Gather / scatter | [Scatter-add](../operators/gather-scatter.md#worked-template) | 归档 C500 运行 |
| Transpose / layout | [Tiled transpose](../operators/transpose.md) | round-6 |

## 契约：掩码行 softmax

`masked-softmax-row-fp32` 契约（来自 round-10 独立任务，`pending: [hidden_size, input_stride]` 保持待定）：输入 FP32 行优先 logits 与 uint8 keep mask，沿最后一维只对保留项归一化；每行至少有一个非零 keep 值，全掩码行被排除。参考实现是把掩码位置置为负无穷后的稳定 softmax。模板 `operator-template-standalone-row-ops.md` 的 `softmax_scalar/softmax_block` 实现该语义，被掩码 lane 输出 0；不要把它误读为可处理全掩码行或任意 stride 的通用契约。

## 逐元素与融合逐元素

适用于输出元素只依赖同位置的一或两个输入及可选 per-channel 参数：bias、GELU、SiLU、RoPE、residual add。

- **映射**：每线程处理 16 字节向量，`vec = 16 / sizeof(T)`，`blocks = ceil(numel / (block * vec))`；最后一个向量用标量尾部处理。
- **内存**：合并读写，不使用共享内存，无需同步。
- **启动**：256 或 512 线程；块大小在占用率与每线程工作量之间折中。
- **参考与测试**：对齐与非对齐 hidden、FP16/BF16/FP32，以及一个应被 kernel 拒绝的 dtype；用 FP32 torch 表达式作参考。
- **benchmark**：大 `numel` 受带宽限制；小张量受 event 计时下限支配。报告搬运字节数，并在同一对 event 间使用 burst。
- **失败模式**：`float4` 强转要求 16 字节对齐；用 `idx % hidden_size` 索引 bias 在向量跨行时错误；half/bfloat16 需 FP32 中间量；原地别名会改变参考结果。
- 源码入口：`mcoplib/op/fused_bias_gelu.cu`、`kernel/fused_gelu_kernel.h`、`McFlashInfer/csrc/activation.cu`。

## 行归约（RMSNorm、LayerNorm、softmax）

适用于每行产生一个标量或小状态再缩放整行：RMSNorm、LayerNorm、softmax、per-token quantization。

- **映射**：当 `hidden` 在块向量预算内时一块一行；否则拆行到多块后合并，或一块多行。先 warp 级归约，再跨 warp 共享内存。
- **累加**：即使输入 FP16/BF16 也用 FP32 求和，最后转回输入 dtype。
- **启动**：块大小跟随 `hidden / vec`；小于一个向量的行需要掩码尾部。
- **参考与测试**：非块倍数行、`hidden` 取 37/128/512/1002/3072/4096/8192/16384、非连续输入、短于一个向量的行。
- **benchmark**：受带宽限制，计入行读、权重读与输出写。
- **失败模式**：部分行越界读；非连续行改变 stride；FP16 累加丢失均值；`eps` 放置位置在 `rsqrt(mean + eps)` 与 `1 / sqrt(mean + eps)` 间不同。
- 源码入口：`mcoplib/kernel/rms_norm_vllm.cuh`、`op/qk_rms_norm.cu`、`McFlashInfer/include/flashinfer/norm.cuh`、`csrc/norm.cu`。LayerNorm 的均值中心化契约与 TileOPs/flash-attn 证据在 `kernel-layernorm`，不要把 RMSNorm 源码映射过去。

## 扫描与循环状态

适用于位置 `t` 的输出依赖 `t-1` 状态：chunked delta rule、KDA、prefix scan、循环门控更新、mamba。

- **映射**：一块一条序列或一个 chunk；顺序依赖留在块内，chunk 间由第二遍或 prefix-scan kernel 合并；状态可在寄存器或共享内存跨位置保留。
- **启动**：grid 覆盖 `batch * chunks`，block 覆盖状态与特征 tile。
- **参考与测试**：短/长序列、chunk 边界长度、batch=0、调用间状态重置；比较完整状态轨迹，而不只是最后位置。
- **benchmark**：时间随序列长度与状态规模增长；短序列与长序列都报告。
- **失败模式**：缺跨 chunk 前缀会让首 chunk 正确、后续 chunk 错；状态未重置会在序列间泄漏；不同归约顺序改变低位；workspace 偏移必须与 plan 一致。
- 源码入口：`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu`、`op/fused_sigmoid_gating_delta_rule_update_native.cu`。

## GEMM（稠密与分组）

适用于 `C = A @ B`，可选 bias/epilogue，稠密或按 expert 分组。

- **映射**：验证的 C500 TN 路径 CTA tile 为 128x128x128（warp 64x64x128，MMA 16x16x16，FP16/BF16）；共享内存暂存 A/B tile，warp MMA 消费，epilogue 做 bias/activation 或直接写回。
- **布局**：已运行模板固定 A RowMajor `[M,K]`、B ColumnMajor `[N,K]`（B 以 `[N,K]` 行优先存储）、C RowMajor；NN/TN/TT/NT 是不同模板参数，不能仅改一个名字。
- **启动与形状**：grid 覆盖 `M/128 × N/128`；grouped 增加 problem 数与每组指针/stride 数组。已验证路径的 host 守卫是 `N%4==0`、`K%8==0`；kernel 的 `can_implement()` 不校验形状（恒 `kSuccess`）。
- **参考与测试**：M=1 decode、方形、宽/高形；FP16/BF16；FP32 累加；比较 `max_abs` 与 `rmse`，不只 allclose。
- **benchmark**：报告 GFLOPS 与形状；小 GEMM 测到的是 launch 开销，不是 tensor core 吞吐。
- **失败模式**：SDK 3.8.2.6 中稠密 `device::MacaGemmUniversal` 不可编译、通用 `device::Gemm` 在 MACA 上不产出正确结果；grouped TN 128x128x128 特化是编译验证路径；`MacaSpecialTag == true` 只说明特化存在，不代表形状合法。改 tile 会落到空 primary template。
- 源码/记录：`template-mctlass-readme`、公开谱系 `mctlass/include/mctlass/gemm/device/gemm_grouped.h:50-61`、SDK 2.10.0 头（见 `sdk-maca-3-8-2-6`）。

## Attention（decode、prefill、MLA）

适用于分页 KV decode、批量 prefill、MLA 或 cascade attention。

- **映射**：decode 每 `(batch, q-head group)` 一块，按 tile 遍历 KV 页；prefill 每 `(batch, q-tile)` 一块并带因果 mask。online softmax 维护运行最大值与和；split-K 增加 workspace 与 combine 步骤。
- **plan 与 run 分离**：plan 依赖 batch、页表、page size、head 数与序列长度；run 依赖当前 Q/KV 内容。模板 `batch_decode.cu:37-196` 的 `BatchDecodeWithPagedKVCachePlan/Run` 体现该划分。
- **布局与 GQA**：NHD/HND 页布局；GQA 把每个 KV head 重复映射到 `num_qo_heads / num_kv_heads` 个 Q head（模板要求 group size ∈ {1,2,3,4,8}）；head dim 128/256 需对应实例化。
- **参考与测试**：page size 1/16/32、序列长度 1 与长序列、GQA group 1/4/8、FP16/BF16、非法 page id 与部分填充的末页。
- **benchmark**：报告 batch、序列长度、page size、head 数与 head dim；排除 plan 时间，说明 plan 是否复用。
- **失败模式**：为旧 batch 构建的 plan 不能复用于新 batch；页表布局不是张量布局；scale 默认 `1/sqrt(head_dim)` 除非覆盖；LSE 可选且改变参考；workspace 大小是 ABI 一部分；decode kernel 不校验 page id/`last_page_len`（越界页号可能返回 NaN 或触发非法地址，调用方必须校验）。
- 源码/记录：`McFlashInfer/csrc/batch_decode.cu`、`include/flashinfer/attention/decode.cuh:209-213,383-385,603`、`template-mcflashinfer-readme`。

## MoE 路由（gate、top-k、scatter）

适用于专家 GEMM 前的 gate：sigmoid/softmax 分数、correction bias、分组 top-k、重归一化、routed scaling 与可选共享专家。

- **映射**：一块一个 token，块大小为专家数，每线程负责一个专家分数；warp/子 warp 排序选择 top-k，group mask 只保留选中的组，选中 id 写入输出。DeepSeek 与 SGLang 是两种 `moe_type` 路径（见 `op/fused_moe_gate_deepseek.cu:78-93`）。
- **输出**：权重 FP32 `[tokens, topk]`、id INT32 `[tokens, topk]`，由调用方预分配；`correction_bias` 只进入选择分数，返回权重取无偏 sigmoid 分数（`kernel/fused_moe_gate_deepseek.cuh:129-243,316-365`）。
- **参考与测试**：专家数 256/320/384/448；top-k 8（无共享专家）/9（有共享专家）；group 数 8/1；FP16/BF16/FP32；renormalize 开关；scale 不等于 1。按排序后的行比较集合，因为 top-k 顺序不稳定。
- **benchmark**：tokens 4096、256 experts；kernel 受分数矩阵带宽限制。
- **失败模式**：top-k 顺序与参考不同但排序集合相等；group mask 必须用 `scores + bias` 选择、但输出权重用无偏分数；DeepSeek 与 SGLang 对 routed scale 施加方向相反（SGLang 为 `1/routed_scaling_factor`）；共享专家改变合法 top-k 并占用最后槽位（其随机槽位用 `clock64()`，不保证跨运行一致）；输出权重张量必须为 FP32，即使 score 是 BF16；`float64` 进入宏但 kernel 打印 unsupported 后不写输出。
- 源码/记录：`template-moe-gate-readme`、`op/fused_moe_gate_deepseek.cu`、`kernel/fused_moe_gate_deepseek.cuh`、`unit_test/test_fused_moe_gate_deepseek.py`。

## 模板索引与证据范围

| 模板 | 归档记录 | 关键限制 |
|---|---|---|
| `template-mctlass-dense-gemm` | 2026-12-04 C500：8/8 测试，FP16 0.8428 ms/BF16 1.6408 ms @4096^3 | 仅单问题、alpha=1/beta=0、固定 tile、FP16/BF16；bench 模式 `result=SKIP` |
| `template-mcflashinfer-batch-decode` | 2026-12-04 C500：BF16 max_abs=0.00390625，median 0.013656 ms | 单一固定配置；NHD 实测；不校验页表；未测 C550/C600U |
| `template-mcoplib-moe-gate` | 2026-12-04 C500：8/8 测试，median 0.121240 ms，参考 0.454976 ms | 仅 gate；3.75× 相对逐调用分配 torch 参考，非调优库；C500 only |
| `template-standalone-row-ops` | round-10 C500 回放：softmax 11.84×、cumprod 10.27×（主形状，对行串行控制） | 仅 FP32、cols<=128 走控制；见契约边界 |
| `template-standalone-bf16-training` | round-10 C500 回放：GEMM 1.75×、RMSNorm 反向 2.00×（主形状） | 仅 BF16、固定 eps=1e-5；派生模板无 source_commit |

所有比值都是模板内对比或单次归档记录，不是调优库或芯片峰值结论；C550 属同一 XCORE 1.0 家族但未在主机运行，C600U 为相邻产品，均需新测量后再声明。

## 迁移记录与旧链接

- 旧 Wiki 页面：`template-kernel-archetypes`（`wiki/templates/kernel-archetypes.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`），旧字段 `type: template`、`confidence: source-reported`。
- 旧结构化字段（溯源）：`library: shared`、`language: mixed`、`template_path: artifacts/templates`、`source_repo: shared`、`source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de`、`validation: {status: partial, chip: c500}`、`confidence: source-reported`；契约别名 `masked softmax` / `softmax masked`、路由 `cuda-cpp`。
- 相关卡：[template-mcoplib-moe-gate](operator-template-mcoplib-moe-gate.md)、[template-mctlass-dense-gemm](operator-template-mctlass-dense-gemm.md)、[template-mcflashinfer-batch-decode](operator-template-mcflashinfer-batch-decode.md)、[pattern-memory-bound](../runbooks/memory-bound.md)、[pattern-compute-bound](../runbooks/compute-bound.md)
- 旧来源：`repo-mcoplib-readme`、`repo-mcflashinfer-readme`、`repo-mctlass-readme-mx`、`sdk-maca-3-8-2-6`

## 旧链接保留

- [Conv2d](../operators/stencil-conv.md)
- [scatter-add](../operators/gather-scatter.md)
