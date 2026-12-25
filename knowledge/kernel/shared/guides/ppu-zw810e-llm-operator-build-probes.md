---
type: Guide
title: PPU-ZW810E LLM 算子构建与精度探针矩阵（PPU SDK 2.2.0 / nvcc CUDA 13.0）
description: 汇总 PPU-ZW810E（平头哥 T-Head）35 个 LLM 算子的 build-* 历史探针：cuda-cpp · nvcc CUDA 13.0, PPU SDK 2.2.0 主矩阵给出 shape/dtype、入口、参考与容差、中位延迟与最大误差；6 个算子另有 pytorch 2.13.0 eager 记录。全部为 reference_only 探针，无配对基线、host clock 含 launch 开销，尚未在目标机复验。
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
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-add-rms-norm-bias.md
  locator: all/ppu-zw810e/build-add-rms-norm-bias.md
  role: reference
- key: build-add-rms-norm
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-add-rms-norm.md
  locator: all/ppu-zw810e/build-add-rms-norm.md
  role: reference
- key: build-attention
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-attention.md
  locator: all/ppu-zw810e/build-attention.md
  role: reference
- key: build-cast
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-cast.md
  locator: all/ppu-zw810e/build-cast.md
  role: reference
- key: build-dynamic-quant
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-dynamic-quant.md
  locator: all/ppu-zw810e/build-dynamic-quant.md
  role: reference
- key: build-embedding
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-embedding.md
  locator: all/ppu-zw810e/build-embedding.md
  role: reference
- key: build-flash-attention
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-flash-attention.md
  locator: all/ppu-zw810e/build-flash-attention.md
  role: reference
- key: build-gelu-and-mul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-gelu-and-mul.md
  locator: all/ppu-zw810e/build-gelu-and-mul.md
  role: reference
- key: build-gelu
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-gelu.md
  locator: all/ppu-zw810e/build-gelu.md
  role: reference
- key: build-gqa
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-gqa.md
  locator: all/ppu-zw810e/build-gqa.md
  role: reference
- key: build-grouped-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-grouped-matmul.md
  locator: all/ppu-zw810e/build-grouped-matmul.md
  role: reference
- key: build-kv-cache-append-repeat
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-kv-cache-append-repeat.md
  locator: all/ppu-zw810e/build-kv-cache-append-repeat.md
  role: reference
- key: build-kv-cache-append
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-kv-cache-append.md
  locator: all/ppu-zw810e/build-kv-cache-append.md
  role: reference
- key: build-kv-cache-block-table
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-kv-cache-block-table.md
  locator: all/ppu-zw810e/build-kv-cache-block-table.md
  role: reference
- key: build-layernorm
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-layernorm.md
  locator: all/ppu-zw810e/build-layernorm.md
  role: reference
- key: build-masked-softmax
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-masked-softmax.md
  locator: all/ppu-zw810e/build-masked-softmax.md
  role: reference
- key: build-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-matmul.md
  locator: all/ppu-zw810e/build-matmul.md
  role: reference
- key: build-mla-prolog
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-mla-prolog.md
  locator: all/ppu-zw810e/build-mla-prolog.md
  role: reference
- key: build-mla
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-mla.md
  locator: all/ppu-zw810e/build-mla.md
  role: reference
- key: build-moe-grouped-gemm-ragged
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-moe-grouped-gemm-ragged.md
  locator: all/ppu-zw810e/build-moe-grouped-gemm-ragged.md
  role: reference
- key: build-moe-grouped-gemm
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-moe-grouped-gemm.md
  locator: all/ppu-zw810e/build-moe-grouped-gemm.md
  role: reference
- key: build-moe-topk
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-moe-topk.md
  locator: all/ppu-zw810e/build-moe-topk.md
  role: reference
- key: build-paged-attention-decode
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-paged-attention-decode.md
  locator: all/ppu-zw810e/build-paged-attention-decode.md
  role: reference
- key: build-paged-kv-gather
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-paged-kv-gather.md
  locator: all/ppu-zw810e/build-paged-kv-gather.md
  role: reference
- key: build-per-channel-quant-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-per-channel-quant-matmul.md
  locator: all/ppu-zw810e/build-per-channel-quant-matmul.md
  role: reference
- key: build-per-group-quant-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-per-group-quant-matmul.md
  locator: all/ppu-zw810e/build-per-group-quant-matmul.md
  role: reference
- key: build-quant-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-quant-matmul.md
  locator: all/ppu-zw810e/build-quant-matmul.md
  role: reference
- key: build-rms-norm
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-rms-norm.md
  locator: all/ppu-zw810e/build-rms-norm.md
  role: reference
- key: build-rotary-embedding
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-rotary-embedding.md
  locator: all/ppu-zw810e/build-rotary-embedding.md
  role: reference
- key: build-silu-and-mul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-silu-and-mul.md
  locator: all/ppu-zw810e/build-silu-and-mul.md
  role: reference
- key: build-softmax
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-softmax.md
  locator: all/ppu-zw810e/build-softmax.md
  role: reference
- key: build-swi-glu
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-swi-glu.md
  locator: all/ppu-zw810e/build-swi-glu.md
  role: reference
- key: build-top-k
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-top-k.md
  locator: all/ppu-zw810e/build-top-k.md
  role: reference
- key: build-vector-add
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-vector-add.md
  locator: all/ppu-zw810e/build-vector-add.md
  role: reference
- key: build-weight-quant-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/build-weight-quant-matmul.md
  locator: all/ppu-zw810e/build-weight-quant-matmul.md
  role: reference
aliases:
- PPU
- ZW810E
- T-Head
- 平头哥
- ppu-zw810e-llm-operator-build-probes
- ZW810E LLM 算子探针
platforms:
- ppu-zw810e
vendor: ppu
hardware_binding: vendor_specific
claims:
- id: ppu-build-toolchain-boundary
  kind: doc
  section: 探针工具链与判定边界
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
  evidence:
  - build-matmul
  - build-softmax
  - build-rotary-embedding
  - build-silu-and-mul
- id: ppu-build-35-matrix
  kind: doc
  section: 35 算子 CUDA-C++ 探针矩阵
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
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
- id: ppu-build-eager-dual
  kind: doc
  section: PyTorch Eager 双工具链探针对照
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
  evidence:
  - build-matmul
  - build-rms-norm
  - build-rotary-embedding
  - build-silu-and-mul
  - build-softmax
  - build-vector-add
- id: ppu-build-implementation-contracts
  kind: doc
  section: 关键实现与输入契约
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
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
- id: ppu-build-gaps
  kind: doc
  section: 历史状态与复验缺口
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
  evidence:
  - build-matmul
  - build-rotary-embedding
  - build-softmax
  - build-grouped-matmul
  - build-mla-prolog
  - build-top-k
gaps:
- 全部 35 篇为 reference_only 历史探针（cuda-cpp 2026-12-15、pytorch-eager 2026-12-12），未在当前目标机独立复验；镜像摘要仅标识复现配置。
- 无配对基线、host clock 含 launch 开销，不能推算加速比或设备验收；probe threshold 仅用于初筛，探针为自定义 kernel 非厂商库。
- 6 篇 pytorch-eager 只有运行结果与调用记录、未绑定 Python 函数正文，其 float16/30 次采样口径与 cuda-cpp 的 fp32/20 次不同，不能混比。
- grouped_matmul（4 次 launch）、mla_prolog（9 次 launch）、quant_matmul（逐线程）与 top_k 受实现策略影响。
- PPU SDK 2.2.0 / nvcc CUDA 13.0 / PyTorch 2.13.0 之外未覆盖；源快照丢失早期文档后重建。
---

# PPU-ZW810E LLM 算子构建与精度探针矩阵

> 边界声明：本卡整理 35 篇 `build-*.md` 的 reference_only 历史探针（源快照 `wopeizl/knowledge@47faf935`，采集 2026-12-12 与 2026-12-15），尚未在当前目标机独立复验。探针只用于确定复测输入与工具链；无配对基线不能推算加速比；延迟/误差/容差为原报告观测值，不是端到端收益或设备验收结论。

## 探针工具链与判定边界

- 主工具链：`cuda-cpp · nvcc CUDA 13.0, PPU SDK 2.2.0`（35 篇均有该节）；两批时间戳为 `2026-12-15T07:43:58Z`（21 篇）与 `2026-12-15T07:47:34Z`（14 篇）。35 篇探针镜像均为 `sha256:55454f6df5e6a63f3d53741962615225cac4b562505f1584c0166eaf2bacb168`；镜像摘要只标识历史配置，未核实运行时组件。
- 自定义 kernel 边界：35 篇均为自定义 CUDA-compatible 探针 kernel（非 cuBLAS/mcBLAS 或厂商库），编译与正确性全部 `passed`，原始用例明确正确 1/1；`5 warmups + 20 timed iterations`、`host clock around launch plus device synchronize`、中位数（含 launch 开销）；探针阈值仅初筛，正式验收用冻结 gate。
- 双工具链差异：6 篇（`matmul`、`rms_norm`、`rotary_embedding`、`silu_and_mul`、`softmax`、`vector_add`）另含 `pytorch-eager · pytorch 2.13.0 · 2026-12-12T05:20:57Z` 节，入口 `op_probe.py:*`，输入 float16、`编译 not_applicable`、eager PyTorch primitive（非厂商融合算子）、`10 warmups then 30 timed iterations, backend synchronize`、mean-scaled 相对容差 `{"relative": 0.05}`、30 次采样。两批工具链/dtype/输入/计时协议不同，不能直接对比倍率，只能作为同算子两条复核线索。
- 容差语义：表中为 `atol/rtol`；`0/0` 为按位精确比较；`dynamic_quant` 重建界 `max(1.5*step, 0.05)`（`step=row_absmax/127`）；attention/MLA 类多为 `1e-4/1e-3`，GEMM/量化/权重类多为 `1e-3/1e-3` 或 `0.05/0.02`。

## 35 算子 CUDA-C++ 探针矩阵

| 算子 | 输入/形状 dtype | 探针入口 | 正确性参考 | 容差 | 中位 μs (min–max) | 最大误差 |
|---|---|---|---|---|---|---|
| `add_rms_norm_bias` | 2048x4096 ND fp32 | `k_add_rms_norm` | fused s=x1+x2; y=s*rstd*gamma+beta; x_out/rstd checked | 1e-5/1e-4 | 84.164 (81.9–87.757) | 4.985659e-07 |
| `add_rms_norm` | 2048x4096 ND fp32 | `k_add_rms_norm` | fused s=x1+x2; y=s*rstd*gamma; x_out/rstd checked | 1e-5/1e-4 | 82.5975 (81.395–84.46) | 4.504859e-07 |
| `attention` | S=256,H=4,D=64 ND fp32 | `k_attn_online` | causal MHA H=4, Q pre-scaled 1/sqrt(64) | 1e-4/1e-3 | 247.6255 (246.419–248.626) | 1.094999e-07 |
| `cast` | 4096x4096 ND fp32->bf16 | `k_cast_bf16` | RNE fp32->bf16 exact bits | 0/0 | 88.34 (87.988–88.849) | 0 |
| `dynamic_quant` | 4096x4096 ND fp32->int8 | `k_dynamic_quant` | per-row int8 q*scale + row scale | 0.05/0.01 | 88.776 (87.927–89.274) | 0.03149605 |
| `embedding` | 8192x4096 ND fp32 | `k_embedding` | row lookup (exact) | 0/0 | 111.251 (109.752–114.317) | 0 |
| `flash_attention` | S=256,H=8,D=64 ND fp32 | `k_attn_online` | causal attention H=8, Q pre-scaled | 1e-4/1e-3 | 257.884 (257.455–258.307) | 1.25954e-07 |
| `gelu_and_mul` | 4096x4096 ND fp32 | `k_gelu_mul` | GELU(x1)*x2 exact erf | 1e-5/1e-4 | 111.3745 (110.784–112.01) | 1.161654e-06 |
| `gelu` | 1024x1024 ND fp32 | `k_gelu` | exact erf GELU | 1e-5/1e-4 | 11.3075 (11.111–14.838) | 2.947541e-07 |
| `gqa` | S=256,H=8,D=64 ND fp32 | `k_attn_online` | causal GQA group=4 (kv_heads=2) | 1e-4/1e-3 | 260.754 (259.82–261.247) | 1.254292e-07 |
| `grouped_matmul` | 4x128x512x512 ND fp32 | `k_gemm_f32` | matmul per group | 1e-3/1e-3 | 112.7265 (111.876–113.214) | 3.252702e-05 |
| `kv_cache_append_repeat` | 2048x128 ND fp32 | `k_kv_scatter` | scatter 512 rows x4 | 0/0 | 7.3135 (7.13–7.774) | 0 |
| `kv_cache_append` | 4096x128 ND fp32 | `k_kv_scatter` | scatter rows at int64 indices | 0/0 | 6.6495 (6.385–7.045) | 0 |
| `kv_cache_block_table` | 1024x128 ND fp32 | `k_kv_scatter` | slot=bt[t/16]*16+t%16; bt[j]=(j*7+3)%64 | 0/0 | 6.585 (6.334–6.719) | 0 |
| `layernorm` | 2048x4096 ND fp32 | `k_layernorm` | LayerNorm last axis, w/b | 1e-5/1e-4 | 46.485 (44.657–48.546) | 1.418956e-06 |
| `masked_softmax` | 2048x4096 ND fp32 | `k_masked_softmax` | softmax(x+mask), mask=-100 | 1e-5/1e-4 | 125.3285 (124.215–127.052) | 4.197502e-10 |
| `matmul` | 512x512x512 ND fp32 | `k_gemm_f32` | tiled SGEMM 16x16 shared | 1e-3/1e-3 | 72.884 (71.482–75.029) | 3.126432e-05 |
| `mla_prolog` | T=128,H=1024,q_lora=512,kv_lora=256,rope=32,heads=8,nope=64 ND fp32 | `k_gemm_f32+k_rms_norm_rows+k_rope_half_impl` | 4 outputs: proj/RMSNorm/RoPE chain | 1e-3/1e-3 | 184.8105 (184.011–185.415) | 3.39558e-05 |
| `mla` | S=256,H=8,L=128,R=32 ND fp32 | `k_mla` | causal latent attn q_nope@c_kv^T+q_pe@k_pe^T; probs@c_kv | 1e-4/1e-3 | 486.096 (481.251–494.375) | 1.406664e-07 |
| `moe_grouped_gemm_ragged` | 8 ragged groups ND fp32 | `k_grouped_gemm_ragged` | matmul per expert (ragged) | 1e-3/1e-3 | 129.095 (128.3–133.775) | 3.010206e-05 |
| `moe_grouped_gemm` | 8 groups ND fp32 | `k_gemm_f32` | matmul per expert | 1e-3/1e-3 | 72.9575 (70.645–74.422) | 2.926281e-05 |
| `moe_topk` | 512x8 ND fp32 | `k_moe_topk` | softmax then top-2 desc, smaller index tie-break | 1e-5/1e-4 | 12.471 (12.261–12.897) | 8.423919e-08 |
| `paged_attention_decode` | B=8,H=4,D=64,S=128 ND fp32 | `k_paged_decode` | decode attn over gathered slots | 1e-4/1e-3 | 137.6705 (136.675–139.72) | 8.84389e-08 |
| `paged_kv_gather` | 512x4x64->4096x4x64 ND fp32 | `k_kv_gather` | gather paged cache rows (exact) | 0/0 | 11.2315 (11.008–11.524) | 0 |
| `per_channel_quant_matmul` | 512x512x512 ND int8->fp32 | `k_pcqmm` | int32 acc * base scale * per-col residual | 0.05/0.02 | 71.926 (70.65–72.786) | 3.823348e-07 |
| `per_group_quant_matmul` | 512x512x512 ND int8->fp32 | `k_pgqmm` | 2 K-groups scale0*(X0@W0)+scale1*(X1@W1) | 0.05/0.02 | 70.326 (69.598–71.272) | 1.534208e-07 |
| `quant_matmul` | 512x512x512 ND int8->fp32 | `k_qmm_i8` | int32 acc * deqScale=1/(127*127*8) | 0.05/0.02 | 71.5205 (70.287–73.005) | 2.254092e-07 |
| `rms_norm` | 2048x4096 ND fp32 | `k_rms_norm` | RMSNorm x*rsqrt(mean(x^2)+eps)*gamma; rstd checked | 1e-5/1e-4 | 33.7335 (33.249–34.785) | 3.078182e-07 |
| `rotary_embedding` | 512x8x128 ND fp32 | `k_rope_half_impl` | half-rotation x*cos+rotate_half(x)*sin | 1e-5/1e-4 | 9.493 (9.196–9.838) | 8.940482e-08 |
| `silu_and_mul` | 2048x8192 ND fp32 | `k_silu_mul_rows` | silu(x[:,:D])*x[:,D:] | 1e-5/1e-4 | 72.8985 (72.115–73.82) | 9.718354e-08 |
| `softmax` | 2048x4096 ND fp32 | `k_softmax` | softmax last axis | 1e-5/1e-4 | 54.798 (53.795–55.577) | 4.145839e-10 |
| `swi_glu` | 4096x8192 ND fp32 | `k_silu_mul_rows` | silu(x[:,:D])*x[:,D:] | 1e-5/1e-4 | 136.613 (135.48–137.446) | 9.718354e-08 |
| `top_k` | 4096x8192 ND fp32 | `k_topk8` | k=8 desc, smaller index tie-break; int64 idx | 0/0 | 521.1375 (520.568–522.701) | 0 |
| `vector_add` | 2048x4096 ND fp32 | `k_vector_add` | x+1*y | 1e-5/1e-5 | 52.6065 (51.999–53.441) | 5.960464e-08 |
| `weight_quant_matmul` | 512x512x512 ND int8->fp32 | `k_wqmm` | sum_k A*(int8W*per-col scale) in fp64 | 1e-3/1e-3 | 64.3795 (64.188–64.786) | 3.598197e-05 |

## PyTorch Eager 双工具链探针对照

下表来自 6 篇同一源文件的 `pytorch-eager · pytorch 2.13.0` 节（2026-12-12）：输入 float16、容差 mean-scaled `relative: 0.05`、结果 SHA-256 均为 `b987ea6b8897c0242af3447f3a064fa689c1dc79318d8fa288a70463ccfcd712`。原始探针只有运行结果与调用记录，未绑定 Python 函数正文；复核需按语义核对（收缩维/转置/累加类型、RoPE 配对与位置索引、SiLU 切分、Softmax 轴）。

| 算子 | 输入/形状 dtype | 探针入口 | 正确性参考 | 容差 | 中位 μs (min–max) | 最大误差 |
|---|---|---|---|---|---|---|
| `matmul` | 2048x2048 contiguous float16 | `op_probe.py:matmul` | CPU fp32 同探针 (mean-scaled) | rel 0.05 | 194.5195 (193.141–214.569) | 0.06321716 |
| `rms_norm` | 4x1024x4096 contiguous float16 | `op_probe.py:rms_norm` | CPU fp32 同探针 (mean-scaled) | rel 0.05 | 526.581 (525.326–530.519) | 0.001953125 |
| `rotary_embedding` | 4x32x1024x128 contiguous float16 | `op_probe.py:rope` | CPU fp32 同探针 (mean-scaled) | rel 0.05 | 517.7705 (515.871–520.416) | 0 |
| `silu_and_mul` | 4x1024x8192 contiguous float16 | `op_probe.py:silu_mul` | CPU fp32 同探针 (mean-scaled) | rel 0.05 | 777.1665 (774.741–780.396) | 0.001953125 |
| `softmax` | 4x1024x4096 contiguous float16 | `op_probe.py:softmax` | CPU fp32 同探针 (mean-scaled) | rel 0.05 | 107.009 (106.23–109.173) | 1.433864e-05 |
| `vector_add` | 2x4096x4096 contiguous float16 | `op_probe.py:add` | CPU fp32 同探针 (mean-scaled) | rel 0.05 | 109.937 (107.944–112.757) | 0.001953125 |

对照说明：同一算子的 cuda-cpp 与 pytorch-eager 不是同一测量（`matmul` 512³ fp32 为 72.884 μs vs 2048² float16 为 194.5195 μs；`rms_norm` 33.7335 vs 526.581 μs）。eager 为逐算子 PyTorch primitive，不代表厂商融合 kernel 或端到端性能。

## 关键实现与输入契约

- GEMM 族：`matmul`/`moe_grouped_gemm` 使用 16×16 共享内存分块 SGEMM；`grouped_matmul` 为 4 个顺序 tiled GEMM launch（非融合，均计入计时）；`moe_grouped_gemm` 以 `blockIdx.z=8` 分发专家，每专家 `[64,512]×[512,512]→[64,512]`；`moe_grouped_gemm_ragged` 单次 launch `grid.z=8`，专家 token 数 `{96,64,32,16,80,48,112,64}`（合计 512），行拼接使用 `offsets[9]` 设备数组。
- Attention/MLA：`attention`/`flash_attention`/`gqa` 单 kernel，每 (query row, head) 一个 block，32-key tile online softmax，causal，Q 在 host 预缩放（不计时）；`attention` H=4、`flash_attention` H=8、`gqa` H=8/kv_heads=2（group=4）。`mla_prolog` 9 次 launch（3 输入投影 GEMM + 2 行 RMSNorm eps=1e-6 + 2 输出投影 GEMM + 2 rotate-half RoPE dim=32），比较 4 输出；`mla` 单 kernel（每 head/query row 128 threads），causal，latent=128、rope=32，共享 c_kv/k_pe，Q 预缩 `1/sqrt(160)`，非完整 DeepSeek 实现；`paged_attention_decode` 每 (batch, head) 64 threads，`block_table[b,j]=(j*5+b*3+1)%32`，32 blocks×16 slots，cache `[H,512,64]`。
- 量化：`dynamic_quant` fp32 `[4096,4096]` → int8 + fp32 scale `[4096]`；`per_channel_quant_matmul` int8 matmul + 标量 base scale + 设备内 per-column `[512]` residual；`per_group_quant_matmul` K 分 256+256 两组（组 scale `1/(127^2*16)` 与 `2/(127^2*16)`）；`quant_matmul` 为朴素 one-output-per-thread int8×int8→fp32（int32 累加 + 标量 deqScale，非分块 tensor-core）；`weight_quant_matmul` 为 fp32 激活 × int8 权重 `[K,N]` + 设备内 per-column fp32 scale。
- Norm 与元素级：`rms_norm` eps=1e-6、独立 fp32 gamma 并核对 rstd；`layernorm` eps=1e-5、独立 weight/bias；`add_rms_norm(_bias)` 融合 `s=x1+x2` 并写 `x_out`、rstd、y；`gelu` 精确 erf（erff）；`gelu_and_mul` 两个独立 `[4096,4096]` 输入；`cast` 手工 RNE 按精确 bf16 bits 比较；`rotary_embedding` half 模式、`cos/sin [512,8,128]` 复制两半；`softmax`/`masked_softmax` 每行一个 block（256 threads shared reduction），mask 为 additive fp32 `-100`；`silu_and_mul`/`swi_glu` 拼接输入 `[..,2D]→[..,D]`；`vector_add` `x+1*y`；`embedding` vocab=8192、dim=4096、4096 int32 索引。
- 排序与 KV：`moe_topk` 在 `[512,8]` 先 row softmax 再 top-2 降序、较小索引 tie-break；`top_k` k=8、dim=1、largest、sorted，值与 int64 索引精确匹配。`kv_cache_append` cache `[4096,128]` + 512 随机槽位；`kv_cache_append_repeat` 512 token 行重复 4 次且 host 预生成；`kv_cache_block_table` 64 blocks×16 slots=`[1024,128]`，`slot=block_table[t/16]*16+(t%16)`、`block_table[j]=(j*7+3)%64`；`paged_kv_gather` cache `[512,4,64]`、int32 index `[4096]`（8 seq×512 slots）→ `[4096,4,64]`。

## 历史状态与复验缺口

- 全部 35 篇为 reference_only 历史探针（PPU SDK 2.2.0 / nvcc CUDA 13.0 与 PyTorch 2.13.0 两个固定环境），尚未在当前目标机独立复验；镜像摘要仅标识配置。
- 无配对基线且 host clock 含 launch 开销，不能推算加速比或端到端收益；6 篇 pytorch-eager 未绑定 Python 函数正文，其 30 次/float16 与 cuda-cpp 的 20 次/fp32 口径不同。
- `grouped_matmul`（4 launch）、`mla_prolog`（9 launch）、`quant_matmul`（逐线程）与 `top_k` 受实现策略影响，复测须确认实现一致。
