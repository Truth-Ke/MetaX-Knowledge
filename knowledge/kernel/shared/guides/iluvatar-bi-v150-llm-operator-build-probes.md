---
type: Guide
title: Iluvatar BI-V150 LLM 算子构建与精度探针矩阵（CoreX 4.4.0 / clang++ 18.1.8）
description: 汇总 Iluvatar BI-V150（天数智芯 CoreX 4.4.0）35 个 LLM 算子的 build-* 历史探针与 CoreX FP64 GEMM 隔离约束：cuda-cpp · corex 4.4.0 (clang++ 18.1.8, libcudart 10.2.89)、shape/dtype、入口、参考与容差、中位延迟与最大误差；全部为 reference_only 探针，无配对基线、host clock 含 launch 开销，尚未在当前目标机复验。
tags:
- task.implementation
- task.validation
- topic.operators
- topic.tooling
- topic.precision
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: build-add-rms-norm-bias
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-add-rms-norm-bias.md
  locator: all/iluvatar-bi-v150/build-add-rms-norm-bias.md
  role: reference
- key: build-add-rms-norm
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-add-rms-norm.md
  locator: all/iluvatar-bi-v150/build-add-rms-norm.md
  role: reference
- key: build-attention
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-attention.md
  locator: all/iluvatar-bi-v150/build-attention.md
  role: reference
- key: build-cast
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-cast.md
  locator: all/iluvatar-bi-v150/build-cast.md
  role: reference
- key: build-dynamic-quant
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-dynamic-quant.md
  locator: all/iluvatar-bi-v150/build-dynamic-quant.md
  role: reference
- key: build-embedding
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-embedding.md
  locator: all/iluvatar-bi-v150/build-embedding.md
  role: reference
- key: build-flash-attention
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-flash-attention.md
  locator: all/iluvatar-bi-v150/build-flash-attention.md
  role: reference
- key: build-gelu-and-mul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-gelu-and-mul.md
  locator: all/iluvatar-bi-v150/build-gelu-and-mul.md
  role: reference
- key: build-gelu
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-gelu.md
  locator: all/iluvatar-bi-v150/build-gelu.md
  role: reference
- key: build-gqa
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-gqa.md
  locator: all/iluvatar-bi-v150/build-gqa.md
  role: reference
- key: build-grouped-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-grouped-matmul.md
  locator: all/iluvatar-bi-v150/build-grouped-matmul.md
  role: reference
- key: build-kv-cache-append-repeat
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-kv-cache-append-repeat.md
  locator: all/iluvatar-bi-v150/build-kv-cache-append-repeat.md
  role: reference
- key: build-kv-cache-append
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-kv-cache-append.md
  locator: all/iluvatar-bi-v150/build-kv-cache-append.md
  role: reference
- key: build-kv-cache-block-table
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-kv-cache-block-table.md
  locator: all/iluvatar-bi-v150/build-kv-cache-block-table.md
  role: reference
- key: build-layernorm
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-layernorm.md
  locator: all/iluvatar-bi-v150/build-layernorm.md
  role: reference
- key: build-masked-softmax
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-masked-softmax.md
  locator: all/iluvatar-bi-v150/build-masked-softmax.md
  role: reference
- key: build-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-matmul.md
  locator: all/iluvatar-bi-v150/build-matmul.md
  role: reference
- key: build-mla-prolog
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-mla-prolog.md
  locator: all/iluvatar-bi-v150/build-mla-prolog.md
  role: reference
- key: build-mla
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-mla.md
  locator: all/iluvatar-bi-v150/build-mla.md
  role: reference
- key: build-moe-grouped-gemm-ragged
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-moe-grouped-gemm-ragged.md
  locator: all/iluvatar-bi-v150/build-moe-grouped-gemm-ragged.md
  role: reference
- key: build-moe-grouped-gemm
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-moe-grouped-gemm.md
  locator: all/iluvatar-bi-v150/build-moe-grouped-gemm.md
  role: reference
- key: build-moe-topk
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-moe-topk.md
  locator: all/iluvatar-bi-v150/build-moe-topk.md
  role: reference
- key: build-paged-attention-decode
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-paged-attention-decode.md
  locator: all/iluvatar-bi-v150/build-paged-attention-decode.md
  role: reference
- key: build-paged-kv-gather
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-paged-kv-gather.md
  locator: all/iluvatar-bi-v150/build-paged-kv-gather.md
  role: reference
- key: build-per-channel-quant-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-per-channel-quant-matmul.md
  locator: all/iluvatar-bi-v150/build-per-channel-quant-matmul.md
  role: reference
- key: build-per-group-quant-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-per-group-quant-matmul.md
  locator: all/iluvatar-bi-v150/build-per-group-quant-matmul.md
  role: reference
- key: build-quant-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-quant-matmul.md
  locator: all/iluvatar-bi-v150/build-quant-matmul.md
  role: reference
- key: build-rms-norm
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-rms-norm.md
  locator: all/iluvatar-bi-v150/build-rms-norm.md
  role: reference
- key: build-rotary-embedding
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-rotary-embedding.md
  locator: all/iluvatar-bi-v150/build-rotary-embedding.md
  role: reference
- key: build-silu-and-mul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-silu-and-mul.md
  locator: all/iluvatar-bi-v150/build-silu-and-mul.md
  role: reference
- key: build-softmax
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-softmax.md
  locator: all/iluvatar-bi-v150/build-softmax.md
  role: reference
- key: build-swi-glu
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-swi-glu.md
  locator: all/iluvatar-bi-v150/build-swi-glu.md
  role: reference
- key: build-top-k
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-top-k.md
  locator: all/iluvatar-bi-v150/build-top-k.md
  role: reference
- key: build-vector-add
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-vector-add.md
  locator: all/iluvatar-bi-v150/build-vector-add.md
  role: reference
- key: build-weight-quant-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/build-weight-quant-matmul.md
  locator: all/iluvatar-bi-v150/build-weight-quant-matmul.md
  role: reference
- key: op-history-iv-fp64
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/iluvatar-bi-v150/op-history-iv-fp64.md
  locator: all/iluvatar-bi-v150/op-history-iv-fp64.md
  role: reference
aliases:
- Iluvatar
- BI-V150
- CoreX
- ivcore
- 天数智芯
- iluvatar-bi-v150-llm-operator-build-probes
- BI-V150 LLM 算子探针
platforms:
- iluvatar-bi-v150
vendor: iluvatar
hardware_binding: vendor_specific
claims:
- id: iluvatar-build-toolchain-boundary
  kind: doc
  section: 探针工具链与判定边界
  scope:
    platforms:
    - iluvatar-bi-v150
    vendor: iluvatar
  evidence:
  - build-matmul
  - build-attention
  - build-top-k
  - op-history-iv-fp64
- id: iluvatar-build-35-matrix
  kind: doc
  section: 35 算子构建与精度探针矩阵
  scope:
    platforms:
    - iluvatar-bi-v150
    vendor: iluvatar
  evidence:
  - build-add-rms-norm-bias
  - build-add-rms-norm
  - build-attention
  - build-cast
  - build-dynamic-quant
  - build-embedding
  - build-flash-attention
  - build-gelu-and-mul
  - build-gelu
  - build-gqa
  - build-grouped-matmul
  - build-kv-cache-append-repeat
  - build-kv-cache-append
  - build-kv-cache-block-table
  - build-layernorm
  - build-masked-softmax
  - build-matmul
  - build-mla-prolog
  - build-mla
  - build-moe-grouped-gemm-ragged
  - build-moe-grouped-gemm
  - build-moe-topk
  - build-paged-attention-decode
  - build-paged-kv-gather
  - build-per-channel-quant-matmul
  - build-per-group-quant-matmul
  - build-quant-matmul
  - build-rms-norm
  - build-rotary-embedding
  - build-silu-and-mul
  - build-softmax
  - build-swi-glu
  - build-top-k
  - build-vector-add
  - build-weight-quant-matmul
- id: iluvatar-build-implementation-contracts
  kind: doc
  section: 关键实现与输入契约
  scope:
    platforms:
    - iluvatar-bi-v150
    vendor: iluvatar
  evidence:
  - build-matmul
  - build-grouped-matmul
  - build-mla-prolog
  - build-mla
  - build-paged-attention-decode
  - build-dynamic-quant
  - build-per-channel-quant-matmul
  - build-rms-norm
  - build-top-k
  - build-kv-cache-block-table
- id: iluvatar-build-fp64-isolation
  kind: doc
  section: CoreX FP64 GEMM 约束与隔离边界
  scope:
    platforms:
    - iluvatar-bi-v150
    vendor: iluvatar
  evidence:
  - op-history-iv-fp64
- id: iluvatar-build-gaps
  kind: doc
  section: 历史状态与复验缺口
  scope:
    platforms:
    - iluvatar-bi-v150
    vendor: iluvatar
  evidence:
  - build-matmul
  - build-grouped-matmul
  - build-mla-prolog
  - build-top-k
  - op-history-iv-fp64
gaps:
- 全部 36 篇为 reference_only 历史探针/约束（2026-12-15 采集），未在当前目标机独立复验；镜像摘要仅标识复现配置。
- 无配对基线、host clock 含 launch 开销，不能推算加速比、端到端收益或设备验收；probe threshold 仅用于初筛。
- 探针为自定义 CUDA-compatible kernel；grouped_matmul（4 次 launch）、mla_prolog（9 次 launch）、quant_matmul（逐线程）与 top_k 受实现策略影响，不能与融合实现混比。
- CoreX 4.4.0 设备 FP64 参考曾出现非零乘零/除 NaN/矩阵乘不支持，10 条记录已隔离；不能外推整个 BI-V150 系列，新镜像须先做独立 CPU FP64 对照与最小数值检查。
- 源快照丢失早期算子构建文档后重建；CoreX 4.4.0 之外版本未覆盖。
---

# Iluvatar BI-V150 LLM 算子构建与精度探针矩阵

> 边界声明：本卡整理 35 篇 `build-*` 与 1 篇 `op-history-iv-fp64` 的 reference_only 历史探针（源快照 `wopeizl/knowledge@47faf935`，采集 2026-12-15），尚未在当前目标机独立复验。探针只用于确定复测输入与工具链；无配对基线不能推算加速比；中位数/误差/容差均为原报告观测值，不是端到端服务收益或设备验收结论。

## 探针工具链与判定边界

- 目标环境：Iluvatar BI-V150（天数智芯 CoreX 4.4.0；`cuda-cpp · corex 4.4.0 (clang++ 18.1.8, libcudart 10.2.89)`）。35 篇 `build-*.md` 全部为自定义 CUDA-compatible 探针 kernel（非 cuBLAS/mcBLAS 或厂商库调用），编译与正确性全部 `passed`，每篇原始用例明确正确 1/1。
- 采集时间戳与镜像：21 篇为 `2026-12-15T07:49:30Z`，14 篇为 `2026-12-15T07:49:39Z`；35 篇探针镜像均为 `sha256:fd86ad5a6a71be9defd5b3ca0da27231b7b9afc4aaf3a912128e3509ac6c4557`。镜像摘要仅标识历史配置，未独立核实运行时组件。
- 计时口径：`5 warmups + 20 timed iterations`，`host clock around kernel launch plus device synchronize`，取中位数；host clock 包含 launch 开销；`historical` 表示引用旧结果、`not_run` 表示未运行。探针阈值仅用于初筛（screening only），正式验收使用冻结 gate。
- 容差语义：表中为 `atol/rtol`；`0/0` 为按位精确比较；`dynamic_quant` 为重建界 `max(1.5*step, 0.05)`（`step=row_absmax/127`）并核对 row scale；attention/MLA 类多为 `1e-4/1e-3`，GEMM/量化/权重类多为 `1e-3/1e-3` 或 `0.05/0.02`。

## 35 算子构建与精度探针矩阵

| 算子 | 输入/形状 dtype | 探针入口 | 正确性参考 | 容差 | 中位 μs (min–max) | 最大误差 |
|---|---|---|---|---|---|---|
| `add_rms_norm_bias` | 2048x4096 ND fp32 | `k_add_rms_norm` | fused s=x1+x2; y=s*rstd*gamma+beta; x_out/rstd checked | 1e-5/1e-4 | 381.6285 (378.575–384.719) | 5.172828e-07 |
| `add_rms_norm` | 2048x4096 ND fp32 | `k_add_rms_norm` | fused s=x1+x2; y=s*rstd*gamma; x_out/rstd checked | 1e-5/1e-4 | 382.2985 (380.392–385.637) | 4.496551e-07 |
| `attention` | S=256,H=4,D=64 ND fp32 | `k_attn_online` | causal MHA H=4, Q pre-scaled 1/sqrt(64) | 1e-4/1e-3 | 429.1605 (427.185–530.407) | 1.099835e-07 |
| `cast` | 4096x4096 ND fp32->bf16 | `k_cast_bf16` | RNE fp32->bf16 exact bits | 0/0 | 246.9565 (246.274–257.426) | 0 |
| `dynamic_quant` | 4096x4096 ND fp32->int8 | `k_dynamic_quant` | per-row int8 q*scale + row scale | 0.05/0.01 | 202.5625 (199.897–205.688) | 0.03149605 |
| `embedding` | 8192x4096 ND fp32 | `k_embedding` | row lookup (exact) | 0/0 | 258.5655 (256.582–263.388) | 0 |
| `flash_attention` | S=256,H=8,D=64 ND fp32 | `k_attn_online` | causal attention H=8, Q pre-scaled | 1e-4/1e-3 | 642.9405 (640.465–646.58) | 1.349263e-07 |
| `gelu_and_mul` | 4096x4096 ND fp32 | `k_gelu_mul` | GELU(x1)*x2 exact erf | 1e-5/1e-4 | 358.1565 (356.862–363.769) | 1.161654e-06 |
| `gelu` | 1024x1024 ND fp32 | `k_gelu` | exact erf GELU | 1e-5/1e-4 | 40.681 (39.328–43.134) | 2.947541e-07 |
| `gqa` | S=256,H=8,D=64 ND fp32 | `k_attn_online` | causal GQA group=4 (kv_heads=2) | 1e-4/1e-3 | 636.8045 (635.157–638.97) | 1.042853e-07 |
| `grouped_matmul` | 4x128x512x512 ND fp32 | `k_gemm_f32` | matmul per group | 1e-3/1e-3 | 454.8585 (451.707–456.687) | 3.252702e-05 |
| `kv_cache_append_repeat` | 2048x128 ND fp32 | `k_kv_scatter` | scatter 512 rows x4 | 0/0 | 32.8345 (31.643–36.614) | 0 |
| `kv_cache_append` | 4096x128 ND fp32 | `k_kv_scatter` | scatter rows at int64 indices | 0/0 | 30.0945 (28.899–32.768) | 0 |
| `kv_cache_block_table` | 1024x128 ND fp32 | `k_kv_scatter` | slot=bt[t/16]*16+t%16; bt[j]=(j*7+3)%64 | 0/0 | 29.6315 (29.08–34.572) | 0 |
| `layernorm` | 2048x4096 ND fp32 | `k_layernorm` | LayerNorm last axis, w/b | 1e-5/1e-4 | 181.195 (178.18–184.321) | 1.234879e-06 |
| `masked_softmax` | 2048x4096 ND fp32 | `k_masked_softmax` | softmax(x+mask), mask=-100 | 1e-5/1e-4 | 356.229 (344.95–366.72) | 5.77032e-10 |
| `matmul` | 512x512x512 ND fp32 | `k_gemm_f32` | tiled SGEMM 16x16 shared | 1e-3/1e-3 | 503.627 (489.861–526.165) | 3.126432e-05 |
| `mla_prolog` | T=128,H=1024,q_lora=512,kv_lora=256,rope=32,heads=8,nope=64 ND fp32 | `k_gemm_f32+k_rms_norm_rows+k_rope_half_impl` | 4 outputs: proj/RMSNorm/RoPE chain | 1e-3/1e-3 | 626.5365 (622.794–636.496) | 3.586315e-05 |
| `mla` | S=256,H=8,L=128,R=32 ND fp32 | `k_mla` | causal latent attn q_nope@c_kv^T+q_pe@k_pe^T; probs@c_kv | 1e-4/1e-3 | 998.997 (982.513–1019.627) | 1.606693e-07 |
| `moe_grouped_gemm_ragged` | 8 ragged groups ND fp32 | `k_grouped_gemm_ragged` | matmul per expert (ragged) | 1e-3/1e-3 | 752.4895 (744.026–761.117) | 3.010206e-05 |
| `moe_grouped_gemm` | 8 groups ND fp32 | `k_gemm_f32` | matmul per expert | 1e-3/1e-3 | 472.6095 (462.35–499.874) | 2.926281e-05 |
| `moe_topk` | 512x8 ND fp32 | `k_moe_topk` | softmax then top-2 desc, smaller index tie-break | 1e-5/1e-4 | 32.8385 (32.35–35.376) | 9.329583e-08 |
| `paged_attention_decode` | B=8,H=4,D=64,S=128 ND fp32 | `k_paged_decode` | decode attn over gathered slots | 1e-4/1e-3 | 195.1285 (194.096–198.88) | 9.684532e-08 |
| `paged_kv_gather` | 512x4x64->4096x4x64 ND fp32 | `k_kv_gather` | gather paged cache rows (exact) | 0/0 | 40.7295 (39.871–41.71) | 0 |
| `per_channel_quant_matmul` | 512x512x512 ND int8->fp32 | `k_pcqmm` | int32 acc * base scale * per-col residual | 0.05/0.02 | 375.3105 (372.289–379.18) | 3.823348e-07 |
| `per_group_quant_matmul` | 512x512x512 ND int8->fp32 | `k_pgqmm` | 2 K-groups scale0*(X0@W0)+scale1*(X1@W1) | 0.05/0.02 | 354.863 (351.717–357.586) | 2.218876e-07 |
| `quant_matmul` | 512x512x512 ND int8->fp32 | `k_qmm_i8` | int32 acc * deqScale=1/(127*127*8) | 0.05/0.02 | 373.992 (372.029–379.582) | 2.254092e-07 |
| `rms_norm` | 2048x4096 ND fp32 | `k_rms_norm` | RMSNorm x*rsqrt(mean(x^2)+eps)*gamma; rstd checked | 1e-5/1e-4 | 160.87 (158.33–162.619) | 2.567419e-07 |
| `rotary_embedding` | 512x8x128 ND fp32 | `k_rope_half_impl` | half-rotation x*cos+rotate_half(x)*sin | 1e-5/1e-4 | 39.738 (38.97–43.211) | 8.940482e-08 |
| `silu_and_mul` | 2048x8192 ND fp32 | `k_silu_mul_rows` | silu(x[:,:D])*x[:,D:] | 1e-5/1e-4 | 209.1015 (206.881–212.022) | 9.324672e-08 |
| `softmax` | 2048x4096 ND fp32 | `k_softmax` | softmax last axis | 1e-5/1e-4 | 179.605 (177.629–183.581) | 5.01352e-10 |
| `swi_glu` | 4096x8192 ND fp32 | `k_silu_mul_rows` | silu(x[:,:D])*x[:,D:] | 1e-5/1e-4 | 374.4075 (372.067–379.91) | 9.831066e-08 |
| `top_k` | 4096x8192 ND fp32 | `k_topk8` | k=8 desc, smaller index tie-break; int64 idx | 0/0 | 5957.15 (5767.094–5965.188) | 0 |
| `vector_add` | 2048x4096 ND fp32 | `k_vector_add` | x+1*y | 1e-5/1e-5 | 197.305 (194.66–226.362) | 5.960464e-08 |
| `weight_quant_matmul` | 512x512x512 ND int8->fp32 | `k_wqmm` | sum_k A*(int8W*per-col scale) in fp64 | 1e-3/1e-3 | 338.0375 (326.395–368.694) | 3.598197e-05 |

## 关键实现与输入契约

- GEMM 族：`matmul`/`moe_grouped_gemm` 使用 16×16 共享内存分块 SGEMM；`grouped_matmul` 实际为 4 个顺序 tiled GEMM launch（不是融合 grouped kernel，4 次 launch 均在计时区）；`moe_grouped_gemm` 以 `blockIdx.z=8` 分发专家，每专家 `[64,512]×[512,512]→[64,512]`；`moe_grouped_gemm_ragged` 单次 launch `grid.z=8`，8 个专家 token 数 `{96,64,32,16,80,48,112,64}`（合计 512），行拼接用 `offsets[9]` 设备数组。
- Attention/MLA：`attention`/`flash_attention`/`gqa` 单 kernel，每 (query row, head) 一个 block，32-key tile online softmax，causal，Q 在 host 预缩放（不计时）；`attention` H=4、`flash_attention` H=8、`gqa` H=8/kv_heads=2（group=4）。`mla_prolog` 由 9 次 launch 串接（3 输入投影 GEMM + 2 行 RMSNorm eps=1e-6 + 2 输出投影 GEMM + 2 rotate-half RoPE dim=32），比较 4 输出；`mla` 单 kernel（每 head/query row 128 threads），causal，latent=128、rope=32，共享 c_kv/k_pe，Q 预缩 `1/sqrt(160)`，非完整 DeepSeek 实现；`paged_attention_decode` 每 (batch, head) 64 threads，`block_table[b,j]=(j*5+b*3+1)%32`，32 blocks×16 slots，cache `[H,512,64]`。
- 量化：`dynamic_quant` 为 fp32 `[4096,4096]` → int8 `[4096,4096]` + fp32 scale `[4096]`；`per_channel_quant_matmul` 为 int8 matmul + 标量 base scale + 设备内 per-column `[512]` residual；`per_group_quant_matmul` 将 K 分为 256+256 两组（组 scale 固定 `1/(127^2*16)` 与 `2/(127^2*16)`）；`quant_matmul` 为朴素 one-output-per-thread `int8×int8→fp32`（int32 累加 + 标量 deqScale，不是分块 int8 tensor-core）；`weight_quant_matmul` 为 fp32 激活 × int8 权重 `[K,N]`，per-column fp32 scale 在设备内反量化。
- Norm 与元素级：`rms_norm` eps=1e-6、独立 fp32 gamma 并核对 rstd；`layernorm` eps=1e-5、独立 weight/bias；`add_rms_norm(_bias)` 融合 `s=x1+x2` 并写出 `x_out`、rstd、y；`gelu` 用精确 erf（erff）；`gelu_and_mul` 为两个独立 `[4096,4096]` 输入；`cast` 手工 RNE 按精确 bf16 bits 比较；`rotary_embedding` half 模式、`cos/sin [512,8,128]` 复制两半；`softmax`/`masked_softmax` 每行一个 block（256 threads shared reduction），mask 为 additive fp32 `-100`；`silu_and_mul`/`swi_glu` 为拼接输入 `[..,2D]→[..,D]`；`vector_add` 为 `x+1*y`；`embedding` vocab=8192、dim=4096、4096 个 int32 索引。
- 排序与 KV：`moe_topk` 在 `[512,8]` 上先 row softmax 再 top-2 降序，较小索引 tie-break，值与 int64 索引均核对；`top_k` 为 k=8、dim=1、largest、sorted，值与 int64 索引需精确匹配。`kv_cache_append` cache `[4096,128]` + 512 个随机 int64 槽位；`kv_cache_append_repeat` 512 token 行重复 4 次且重复行在 host 预生成（不计时）；`kv_cache_block_table` 64 blocks×16 slots=`[1024,128]`，`slot=block_table[t/16]*16+(t%16)`、`block_table[j]=(j*7+3)%64`；`paged_kv_gather` cache `[512,4,64]`、int32 index `[4096]`（8 seq×512 slots）→ `[4096,4,64]`。

## CoreX FP64 GEMM 约束与隔离边界

- 来源 `op-history-iv-fp64`（`operator: "*"`）仅限历史 BI-V150 CoreX 4.4.0 环境。设备 FP64 参考曾同时出现三类退化：非零相乘结果为零、除法为 NaN、矩阵乘法不支持。
- 原隔离清单共 10 条记录（历史非 LLM 科学计算/几何类记录，均在历史指纹中保留身份），已因 `invalid-device-fp64-reference` 从性能计数与候选晋升中排除。设备参考退化会让不正确的候选也通过比对，因此不能沿用该环境的 FP64 设备结果作为正确性依据。
- 复测门槛：新环境先做独立 CPU FP64 对照与最小数值检查（非零×非零、除法、小矩阵乘各至少一例），再重测并另存记录；新镜像须重测；不能把该约束外推到整个 BI-V150 芯片系列，也不能仅凭隔离清单判定当前硬件能力。
- 其余 35 个 LLM 探针不依赖设备 FP64 GEMM：正确性参考在 CPU float64 上计算（输入为 fp32/int8/bf16），不构成设备 FP64 GEMM 支持声明；若复测引入 FP64 kernel，须先通过上述最小数值检查。

## 历史状态与复验缺口

- 全部 36 篇为 reference_only 历史资料，尚未在当前目标机独立复验；镜像摘要仅标识配置，探针为 self-contained 微基准（非厂商库、非端到端 serving）。
- 无配对基线且 host clock 含 launch 开销，不能推算加速比或真实收益；`grouped_matmul`（4 launch）、`mla_prolog`（9 launch）、`quant_matmul`（逐线程）与 `top_k`（5957.15 μs）受实现策略影响，复测须确认策略一致。
- 源快照丢失早期文档后于 2026-12-15 重建；CoreX 4.4.0 之外版本未覆盖。
