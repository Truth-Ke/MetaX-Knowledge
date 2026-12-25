---
type: Runbook
title: 静默错误答案：别名、布局、dtype 与边界陷阱
description: kernel 返回成功、启动并给出看似合理但错误的数值。汇总 mcoplib/FlashMLA 固定源码中可核实的别名、空张量、半区激活、跨步、布局与精度 granularity 陷阱及整张量参考验证。
tags:
- task.debugging
- task.validation
- topic.precision
- topic.operators
- topic.debugging
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/silent-wrong-answer.md
  locator: wiki/patterns/silent-wrong-answer.md
- key: act-src
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/activation_kernels.cu#L600-L614
  locator: op/vllm/activation_kernels.cu#L600-L614, L786-L801
- key: merge-src
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/attention/merge_attn_states.cu#L101-L118
  locator: op/vllm/attention/merge_attn_states.cu#L54-L59, L101-L118
- key: flashmla-mla
  role: implementation
  snapshot: practice-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_16x16_4waves_stage1_xcore1000.h#L264-L266
  locator: csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_16x16_4waves_stage1_xcore1000.h#L264-L266
- key: cache-src
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/cache_kernels.cu#L268-L292
  locator: op/vllm/cache_kernels.cu#L268-L292
- key: exp-mismatch
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-mctlass-base-gemm-mismatch.md#L35-L51
  locator: sources/experiments/exp-c500-mctlass-base-gemm-mismatch.md#L35-L51
- key: commit-bb5
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/bb5fab97837e.md#L25-L43
  locator: sources/commits/mcoplib/bb5fab97837e.md#L25-L43
- key: commit-d664
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/d664aeb3731e.md#L25-L44
  locator: sources/commits/mcoplib/d664aeb3731e.md#L25-L44
- key: commit-f325
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/f325795aac1e.md#L1-L40
  locator: sources/commits/mcoplib/f325795aac1e.md#L1-L40
- key: commit-8a
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/8aada6c7bfcc.md#L1-L40
  locator: sources/commits/mcoplib/8aada6c7bfcc.md#L1-L40
aliases:
- pattern-silent-wrong-answer
- silent-wrong-answer
- aliasing
- layout-trap
- empty-tensor
- precision-granularity
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- plausible-wrong-output
- spot-check-passes-full-tensor-fails
- dtype-or-layout-only-failure
steps:
- 对整个输出张量对比 FP32/更高精度参考；报告 max_abs、RMSE、cosine，不只查单点或 cosine。
- 给所有可选输入（vcache、residual、scales、zero-points）传独立哨兵值，验证被忽略的参数会改变结果。
- 显式测试每种布局、dtype 组合、empty/zero-length/单行/奇数尾维，并断言 wrapper 实际选择的路径/布局。
- 先证明选中 specialization 非空（见 silent-no-launch），再比较数值；对历史 fix 用提交信息定位受影响 op 与形状。
exit_criteria:
- 整张量参考在目标芯片/dtype/layout 上通过；哨兵参数确实生效；空张量与边界行为符合合同。
- 精度/scale 粒度与输出 dtype 在合同写明；忽略参数/别名若为设计允许需显式文档化。
rollback: 回退到已验证的数值路径或连续输入/显式 layout 转换；不要用宽松容差或单点检查掩盖系统性错误。
claims:
- id: local-code-traps
  kind: code
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - act-src
  - merge-src
  - flashmla-mla
  - cache-src
  locator: activation_kernels.cu#L600-L614, L786-L801; merge_attn_states.cu#L54-L59; stage1_xcore1000.h#L264-L266; cache_kernels.cu#L268-L292
  note: 本地 mcoplib 39511c53：silu_and_mul/gelu_and_mul 等在 num_tokens==0||d==0 时直接 return（输出未写）；mul_and_silu 注释明确对输入后半做 SiLU，与 silu_and_mul 约定相反；merge_attn_states 的 suffix 指针复用 prefix_head_stride（L54-59）。本地 FlashMLA 82c9f1bb 的 xcore1000 dense kernel 用 sK.data() 构造 sV；本地 cache_kernels 非 auto/int8 分支写 Float8_e4m3fn（E5M2 静态风险，未运行）。
- id: historical-fixes
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - old-wiki
  - exp-mismatch
  - commit-bb5
  - commit-d664
  - commit-f325
  - commit-8a
  locator: wiki/patterns/silent-wrong-answer.md; commits/mcoplib/bb5fab97837e.md#L25-L43; commits/mcoplib/d664aeb3731e.md#L25-L44
  note: 提交记录：bb5fab97837e 修复 qwen3 精度与 rms_norm 非连续输入（改 batch_invariant.hpp/layernorm_kernels.cu）；d664aeb3731e 修复 fused_mla_absorb_rotary_emb 精度（改 fused_mla_impl.cuh 等）；f325795aac1e 改 597 路径、8aada6c7bfcc 修复 GLM MoE 精度。旧 Wiki 还列出 flashattn xcore1500 append+rotary Q 分支被注释、hdim512 dropout 符号、dequant scale mask 等 source-read 项，未在本仓本地固定树复核，均属待验证线索。
gaps: []
---
# 静默错误答案：别名、布局、dtype 与边界陷阱

## 症状与触发条件

- `Status::kSuccess`、无异常/无 stderr，但整张量与参考不符；单点（如 `C[0,0]`）通过而多数元素错误。
- 只在特定 layout、dtype、empty row、传入独立分配的张量、非连续视图或特定 shape 上失败。
- 同一形状换权重/激活 dtype 或 `.contiguous()` 前后结果改变。

## 诊断证据与机制

| 机制 | 固定源码/记录 | 边界 |
|---|---|---|
| 空张量直接返回 | 本地 `op/vllm/activation_kernels.cu:600-614,685-698`：`num_tokens==0 || d==0` 时 `return`，不写输出 | 若调用方期望清零/特定空值，输出为分配器残留；合同需定义 |
| 半区约定相反 | 本地 `activation_kernels.cu:786-801`：`mul_and_silu` 注释明确对**后半**做 SiLU，而 `silu_and_mul` 对前半/门控半；名字相近易接错 | 函数名/注释是接口合同；调用方按错误半区会得到合理但错误的门控输出 |
| V cache 别名 | 本地 FlashMLA 82c9f1bb `xcore1000/...stage1_xcore1000.h:264-266` 用 `sK.data()` 构造 `sV`；旧 Wiki 记 48b347b79493 起独立 vcache 被接受不读 | 传独立 V 哨兵可暴露；MLA 架构上 V 可能由 K 后缀推导，需按 API 合同 |
| 非连续 LSE/strided 输出 | 本地 `merge_attn_states.cu:54-59,101-118` 使用显式 stride，但 suffix_head_ptr 复用 prefix stride | 转置/切片视图与不同 head stride 需测试；见 attention-merge-empty-state |
| FP8 E5M2 编码 | 本地 `cache_kernels.cu:268-292` 非 auto/int8 一律写 `Float8_e4m3fn` | 静态推断，未运行；见 cache-layout-mismatch |
| mcTlass Base 不完整输出 | 负例实验 `exp-c500-mctlass-base-gemm-mismatch.md:35-51`：C[0,0] 对，max_abs 0.0554/rmse 0.0173 | 空/部分 specialization 同时造成“成功但错”；先查 silent-no-launch |
| 历史精度修复 | `bb5fab97837e`（RMSNorm 非连续/qwen3）、`d664aeb3731e`（fused_mla_absorb_rotary_emb）、`f325795aac1e`、`8aada6c7bfcc`（GLM MoE） | 提交记录说明受影响 op/路径；旧 Wiki 额外 flashattn source-read bug（append+rotary、hdim512 dropout、dequant scale mask）未本地复核，列待验证 |

FP8/量化还有 granularity 陷阱：per-tensor、per-block、per-group、per-token、smooth-scale、UE8M0 的 scale 语义不可互换；`use_v2_format` 决定 GPTQ zero-point 偏移（本地 `q_gemm.cu:194` `zero_offset = use_v2_format ? 0 : 1`，需与权重格式一致）。

## 处置步骤

1. **整张量参考**：用 FP32/双精度参考对比完整输出，记录 max_abs、RMSE、cosine；任一项异常都不得用单点通过掩盖。
2. **哨兵参数**：对可选输入（V cache、residual、scales、zero-points、expert_map）填独立哨兵；输出不变说明参数被忽略/别名。
3. **显式布局/dtype 矩阵**：逐一测试 NHD/HND、转置/切片视图、空/零长度/单行/奇数尾维、所有支持 dtype 与 scale 粒度，并检查 wrapper 实际选择。
4. **定位历史修复**：对可疑 op 查对应提交（如 `bb5fab97837e`、`d664aeb3731e`、`f325795aac1e`、`8aada6c7bfcc`）与当前树是否已包含修复；不要跨版本套用结论。
5. 先确认选中 specialization 非空，再做数值对比；两者都要通过。

## 退出条件与回滚

- 退出条件：整张量参考在目标芯片、目标 dtype/layout、边界/空输入/哨兵参数下通过；scale 语义与别名行为写入合同。
- 回滚：回退到已验证数值路径或显式 layout/dtype 转换；不用放宽容差、跳过行或改测试期望值来“修复”。

## 反例与停止条件

- **反例：cosine≈1 即正确。** 单个错行/少量 token 可能被整体 cosine 平均掉；同时看 max_abs 与逐行/逐块指标。
- **反例：最后一个维度 contiguous 检查覆盖所有布局。** 需显式断言完整 strides 与 storage offset（见 strided-layout-misread）。
- **停止条件：** 任一可疑别名/空状态/布局/dtype/scale 组合未做整张量验证，不得宣称“已修复”。

## 参考与旧链接

- 旧 Wiki 页面：[silent-wrong-answer](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/silent-wrong-answer.md)（`pattern-silent-wrong-answer`，`confidence: source-reported`）
- 相关卡：[silent-no-launch](silent-no-launch.md)、[cache-layout-mismatch](cache-layout-mismatch.md)、[attention-merge-empty-state](attention-merge-empty-state.md)、[strided-layout-misread](strided-layout-misread.md)、[fine-grained-quantization](../optimizations/fine-grained-quantization.md)、[vectorized-loads](../optimizations/vectorized-loads.md)

## 旧链接保留

- [kernel-flashmla](../operators/flashmla.md)
- [kernel-flash-attention](../operators/flash-attention.md)
- [kernel-kv-cache](../operators/kv-cache.md)
- [kernel-activation](../operators/activation.md)
- [kernel-quantization](../operators/quantization.md)
- [kernel-dense-gemm](../operators/dense-gemm.md)
- [kernel-paged-attention](../operators/paged-attention.md)
