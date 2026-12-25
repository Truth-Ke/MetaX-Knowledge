---
type: Guide
title: Biren BR106M LLM 算子构建与精度探针矩阵（BirenSUPA 1.10 / brcc 1.12.0）
description: 汇总 Biren BR106M（壁仞）35 个 LLM/通用算子的 build-* 历史探针：supa-cpp · birensupa 1.10.0.0-24387 (brcc 1.12.0, libbesu 1.11.1)，使用 brcc -x supa --supa-gpu-arch=br100 与本机 supa_runtime.h 兼容 shim；给出 shape/dtype、入口、参考与容差、中位延迟与最大误差，并保留 probe-only 与 reference_only 边界（无配对基线，host clock 含 launch 开销），尚未在当前目标机复验。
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
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-add-rms-norm-bias.md
  locator: all/biren-br106m/build-add-rms-norm-bias.md
  role: reference
- key: build-add-rms-norm
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-add-rms-norm.md
  locator: all/biren-br106m/build-add-rms-norm.md
  role: reference
- key: build-attention
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-attention.md
  locator: all/biren-br106m/build-attention.md
  role: reference
- key: build-cast
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-cast.md
  locator: all/biren-br106m/build-cast.md
  role: reference
- key: build-dynamic-quant
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-dynamic-quant.md
  locator: all/biren-br106m/build-dynamic-quant.md
  role: reference
- key: build-embedding
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-embedding.md
  locator: all/biren-br106m/build-embedding.md
  role: reference
- key: build-flash-attention
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-flash-attention.md
  locator: all/biren-br106m/build-flash-attention.md
  role: reference
- key: build-gelu-and-mul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-gelu-and-mul.md
  locator: all/biren-br106m/build-gelu-and-mul.md
  role: reference
- key: build-gelu
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-gelu.md
  locator: all/biren-br106m/build-gelu.md
  role: reference
- key: build-gqa
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-gqa.md
  locator: all/biren-br106m/build-gqa.md
  role: reference
- key: build-grouped-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-grouped-matmul.md
  locator: all/biren-br106m/build-grouped-matmul.md
  role: reference
- key: build-kv-cache-append-repeat
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-kv-cache-append-repeat.md
  locator: all/biren-br106m/build-kv-cache-append-repeat.md
  role: reference
- key: build-kv-cache-append
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-kv-cache-append.md
  locator: all/biren-br106m/build-kv-cache-append.md
  role: reference
- key: build-kv-cache-block-table
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-kv-cache-block-table.md
  locator: all/biren-br106m/build-kv-cache-block-table.md
  role: reference
- key: build-layernorm
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-layernorm.md
  locator: all/biren-br106m/build-layernorm.md
  role: reference
- key: build-masked-softmax
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-masked-softmax.md
  locator: all/biren-br106m/build-masked-softmax.md
  role: reference
- key: build-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-matmul.md
  locator: all/biren-br106m/build-matmul.md
  role: reference
- key: build-mla-prolog
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-mla-prolog.md
  locator: all/biren-br106m/build-mla-prolog.md
  role: reference
- key: build-mla
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-mla.md
  locator: all/biren-br106m/build-mla.md
  role: reference
- key: build-moe-grouped-gemm-ragged
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-moe-grouped-gemm-ragged.md
  locator: all/biren-br106m/build-moe-grouped-gemm-ragged.md
  role: reference
- key: build-moe-grouped-gemm
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-moe-grouped-gemm.md
  locator: all/biren-br106m/build-moe-grouped-gemm.md
  role: reference
- key: build-moe-topk
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-moe-topk.md
  locator: all/biren-br106m/build-moe-topk.md
  role: reference
- key: build-paged-attention-decode
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-paged-attention-decode.md
  locator: all/biren-br106m/build-paged-attention-decode.md
  role: reference
- key: build-paged-kv-gather
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-paged-kv-gather.md
  locator: all/biren-br106m/build-paged-kv-gather.md
  role: reference
- key: build-per-channel-quant-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-per-channel-quant-matmul.md
  locator: all/biren-br106m/build-per-channel-quant-matmul.md
  role: reference
- key: build-per-group-quant-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-per-group-quant-matmul.md
  locator: all/biren-br106m/build-per-group-quant-matmul.md
  role: reference
- key: build-quant-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-quant-matmul.md
  locator: all/biren-br106m/build-quant-matmul.md
  role: reference
- key: build-rms-norm
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-rms-norm.md
  locator: all/biren-br106m/build-rms-norm.md
  role: reference
- key: build-rotary-embedding
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-rotary-embedding.md
  locator: all/biren-br106m/build-rotary-embedding.md
  role: reference
- key: build-silu-and-mul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-silu-and-mul.md
  locator: all/biren-br106m/build-silu-and-mul.md
  role: reference
- key: build-softmax
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-softmax.md
  locator: all/biren-br106m/build-softmax.md
  role: reference
- key: build-swi-glu
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-swi-glu.md
  locator: all/biren-br106m/build-swi-glu.md
  role: reference
- key: build-top-k
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-top-k.md
  locator: all/biren-br106m/build-top-k.md
  role: reference
- key: build-vector-add
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-vector-add.md
  locator: all/biren-br106m/build-vector-add.md
  role: reference
- key: build-weight-quant-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/biren-br106m/build-weight-quant-matmul.md
  locator: all/biren-br106m/build-weight-quant-matmul.md
  role: reference
aliases:
- Biren
- BR106M
- BirenSUPA
- supa-cpp
- brcc
- 壁仞
- biren-br106m-llm-operator-build-probes
- BR106M LLM 算子探针
- Biren build probe matrix
- BirenSUPA 1.10 operator probes
platforms:
- biren-br106m
vendor: biren
hardware_binding: vendor_specific
claims:
- id: biren-build-toolchain-boundary
  kind: doc
  section: 探针工具链与判定边界
  scope:
    platforms:
    - biren-br106m
    vendor: biren
  evidence:
  - build-matmul
  - build-attention
  - build-top-k
- id: biren-build-35-matrix
  kind: doc
  section: 35 算子 Supa-C++ 探针矩阵
  scope:
    platforms:
    - biren-br106m
    vendor: biren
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
- id: biren-build-implementation-contracts
  kind: doc
  section: 关键实现与输入契约
  scope:
    platforms:
    - biren-br106m
    vendor: biren
  evidence:
  - build-matmul
  - build-grouped-matmul
  - build-moe-grouped-gemm
  - build-moe-grouped-gemm-ragged
  - build-attention
  - build-flash-attention
  - build-gqa
  - build-mla-prolog
  - build-mla
  - build-paged-attention-decode
  - build-dynamic-quant
  - build-per-channel-quant-matmul
  - build-per-group-quant-matmul
  - build-quant-matmul
  - build-weight-quant-matmul
  - build-rms-norm
  - build-layernorm
  - build-add-rms-norm
  - build-add-rms-norm-bias
  - build-gelu
  - build-gelu-and-mul
  - build-cast
  - build-rotary-embedding
  - build-softmax
  - build-masked-softmax
  - build-silu-and-mul
  - build-swi-glu
  - build-vector-add
  - build-embedding
  - build-moe-topk
  - build-top-k
  - build-kv-cache-append
  - build-kv-cache-append-repeat
  - build-kv-cache-block-table
  - build-paged-kv-gather
- id: biren-build-gaps
  kind: doc
  section: 历史状态与复验缺口
  scope:
    platforms:
    - biren-br106m
    vendor: biren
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
gaps:
- 全部 35 篇为 reference_only 历史探针（2026-12-15 采集）；尚未在当前目标机独立复验，镜像摘要仅标识复现配置。
- 无配对基线：host clock 含 kernel launch 开销，不能推算加速比、端到端服务收益或设备验收结论；probe threshold 仅用于初筛。
- 探针依赖 brcc -x supa --supa-gpu-arch=br100 与本地 cuda_runtime.h -> supa_runtime.h 兼容 shim；探针为自定义 kernel，非厂商库调用。
- grouped_matmul 为 4 次 launch、mla_prolog 为 9 次 launch、quant_matmul 为朴素逐线程实现；top_k 为 105085.825 μs，与实现策略强相关，不能与融合实现混比。
- BirenSUPA 1.10 / BR106M 之外的版本未覆盖；源快照丢失早期算子构建文档后重建。
---

# Biren BR106M LLM 算子构建与精度探针矩阵

> 边界声明：本卡整理 35 篇 `build-*.md` 的 reference_only 历史探针（源快照 `wopeizl/knowledge@47faf935`，采集时间 2026-12-15），尚未在当前目标机独立复验。历史探针只用于确定复测输入与工具链；无配对基线时不能推算加速比；以下延迟、误差与容差均为原报告观测值，不是端到端服务收益或设备验收结论。

## 探针工具链与判定边界

- 工具链：`supa-cpp · birensupa 1.10.0.0-24387 (brcc 1.12.0, libbesu 1.11.1)`（35 篇统一）。编译命令统一为 `brcc -x supa --supa-gpu-arch=br100`，并使用本地 `cuda_runtime.h -> supa_runtime.h` 兼容 shim；35 篇均为自定义 SUPA-C++ 探针 kernel（非厂商库调用），编译与正确性全部 `passed`，原始用例明确正确 1/1。
- 采集时间戳与镜像：21 篇为 `2026-12-15T07:52:53Z`，14 篇为 `2026-12-15T07:53:04Z`；35 篇探针镜像均为 `sha256:2282d255fb5055159a55a96b5079562be1a9ec92f319d927a9b716f1acfacf49`。镜像摘要仅标识历史配置，未独立核实运行时组件。
- 计时口径：`5 warmups + 20 timed iterations`，`host clock around kernel launch plus device synchronize`，取中位数；host clock 含 launch 开销；`historical` 表示引用旧结果、`not_run` 表示未运行；探针阈值仅用于初筛（screening only），正式验收使用冻结 gate。
- 容差语义：表中容差为 `atol/rtol`；`0/0` 为按位精确比较；`dynamic_quant` 为重建界 `max(1.5*step, 0.05)`（`step=row_absmax/127`）并核对 row scale；attention/MLA 类多为 `1e-4/1e-3`；GEMM/量化/权重类多为 `1e-3/1e-3` 或 `0.05/0.02`。
- 覆盖说明：35 个算子与分配源文件一一对应（35/35）；每行数据取自该源文档的“原探针共 20 次采样”复核节，最大误差为原报告最大误差。

## 35 算子 Supa-C++ 探针矩阵

| 算子 | 输入/形状 dtype | 探针入口 | 正确性参考 | 容差 | 中位 μs (min–max) | 最大误差 |
|---|---|---|---|---|---|---|
| `add_rms_norm_bias` | 2048x4096 ND fp32 | `k_add_rms_norm` | fused s=x1+x2; y=s*rstd*gamma+beta; x_out/rstd checked | 1e-5/1e-4 | 5995.559 (5897.582–6171.07) | 5.782837e-07 |
| `add_rms_norm` | 2048x4096 ND fp32 | `k_add_rms_norm` | fused s=x1+x2; y=s*rstd*gamma; x_out/rstd checked | 1e-5/1e-4 | 5841.202 (5738.63–6087.438) | 4.618723e-07 |
| `attention` | S=256,H=4,D=64 ND fp32 | `k_attn_online` | causal MHA H=4, Q pre-scaled 1/sqrt(64) | 1e-4/1e-3 | 1275.785 (1255.67–1310.904) | 1.06138e-07 |
| `cast` | 4096x4096 ND fp32->bf16 | `k_cast_bf16` | RNE fp32->bf16 exact bits | 0/0 | 5494.661 (5482.217–5522.026) | 0 |
| `dynamic_quant` | 4096x4096 ND fp32->int8 | `k_dynamic_quant` | per-row int8 q*scale + row scale | 0.05/0.01 | 4319.005 (4199.206–4496.541) | 0.03149605 |
| `embedding` | 8192x4096 ND fp32 | `k_embedding` | row lookup (exact) | 0/0 | 7103.35 (7067.99–7151.976) | 0 |
| `flash_attention` | S=256,H=8,D=64 ND fp32 | `k_attn_online` | causal attention H=8, Q pre-scaled | 1e-4/1e-3 | 2542.351 (2509.987–2588.246) | 1.234519e-07 |
| `gelu_and_mul` | 4096x4096 ND fp32 | `k_gelu_mul` | GELU(x1)*x2 exact erf | 1e-5/1e-4 | 7053.678 (7020.29–7132.37) | 1.161654e-06 |
| `gelu` | 1024x1024 ND fp32 | `k_gelu` | exact erf GELU | 1e-5/1e-4 | 257.5205 (252.128–264.192) | 2.947541e-07 |
| `gqa` | S=256,H=8,D=64 ND fp32 | `k_attn_online` | causal GQA group=4 (kv_heads=2) | 1e-4/1e-3 | 2553.91 (2507.72–2581.006) | 1.140195e-07 |
| `grouped_matmul` | 4x128x512x512 ND fp32 | `k_gemm_f32` | matmul per group | 1e-3/1e-3 | 790.9355 (722.896–824.902) | 3.252702e-05 |
| `kv_cache_append_repeat` | 2048x128 ND fp32 | `k_kv_scatter` | scatter 512 rows x4 | 0/0 | 94.775 (89.227–103.866) | 0 |
| `kv_cache_append` | 4096x128 ND fp32 | `k_kv_scatter` | scatter rows at int64 indices | 0/0 | 39.44 (36.529–43.327) | 0 |
| `kv_cache_block_table` | 1024x128 ND fp32 | `k_kv_scatter` | slot=bt[t/16]*16+t%16; bt[j]=(j*7+3)%64 | 0/0 | 39.317 (35.343–42.17) | 0 |
| `layernorm` | 2048x4096 ND fp32 | `k_layernorm` | LayerNorm last axis, w/b | 1e-5/1e-4 | 3377.464 (3321.391–3479.19) | 1.490964e-06 |
| `masked_softmax` | 2048x4096 ND fp32 | `k_masked_softmax` | softmax(x+mask), mask=-100 | 1e-5/1e-4 | 3614.051 (3499.537–3712.085) | 4.771892e-10 |
| `matmul` | 512x512x512 ND fp32 | `k_gemm_f32` | tiled SGEMM 16x16 shared | 1e-3/1e-3 | 697.106 (670.418–741.46) | 3.126432e-05 |
| `mla_prolog` | T=128,H=1024,q_lora=512,kv_lora=256,rope=32,heads=8,nope=64 ND fp32 | `k_gemm_f32+k_rms_norm_rows+k_rope_half_impl` | 4 outputs: proj/RMSNorm/RoPE chain | 1e-3/1e-3 | 1026.318 (1008.908–1043.473) | 3.747428e-05 |
| `mla` | S=256,H=8,L=128,R=32 ND fp32 | `k_mla` | causal latent attn q_nope@c_kv^T+q_pe@k_pe^T; probs@c_kv | 1e-4/1e-3 | 3074.264 (3053.054–3111.816) | 1.606693e-07 |
| `moe_grouped_gemm_ragged` | 8 ragged groups ND fp32 | `k_grouped_gemm_ragged` | matmul per expert (ragged) | 1e-3/1e-3 | 1129.755 (1103.836–1148.277) | 3.010206e-05 |
| `moe_grouped_gemm` | 8 groups ND fp32 | `k_gemm_f32` | matmul per expert | 1e-3/1e-3 | 719.974 (675.506–745.794) | 2.926281e-05 |
| `moe_topk` | 512x8 ND fp32 | `k_moe_topk` | softmax then top-2 desc, smaller index tie-break | 1e-5/1e-4 | 63.795 (62.665–64.62) | 8.423919e-08 |
| `paged_attention_decode` | B=8,H=4,D=64,S=128 ND fp32 | `k_paged_decode` | decode attn over gathered slots | 1e-4/1e-3 | 366.9715 (366.874–367.49) | 8.194416e-08 |
| `paged_kv_gather` | 512x4x64->4096x4x64 ND fp32 | `k_kv_gather` | gather paged cache rows (exact) | 0/0 | 313.61 (304.895–321.815) | 0 |
| `per_channel_quant_matmul` | 512x512x512 ND int8->fp32 | `k_pcqmm` | int32 acc * base scale * per-col residual | 0.05/0.02 | 4603.809 (4576.706–4648.635) | 3.823348e-07 |
| `per_group_quant_matmul` | 512x512x512 ND int8->fp32 | `k_pgqmm` | 2 K-groups scale0*(X0@W0)+scale1*(X1@W1) | 0.05/0.02 | 4514.486 (4440.273–4557.498) | 2.218876e-07 |
| `quant_matmul` | 512x512x512 ND int8->fp32 | `k_qmm_i8` | int32 acc * deqScale=1/(127*127*8) | 0.05/0.02 | 4595.817 (4540.778–4662.539) | 2.254092e-07 |
| `rms_norm` | 2048x4096 ND fp32 | `k_rms_norm` | RMSNorm x*rsqrt(mean(x^2)+eps)*gamma; rstd checked | 1e-5/1e-4 | 3136.48 (3072.814–3254.324) | 3.157093e-07 |
| `rotary_embedding` | 512x8x128 ND fp32 | `k_rope_half_impl` | half-rotation x*cos+rotate_half(x)*sin | 1e-5/1e-4 | 197.072 (183.184–205.983) | 8.940482e-08 |
| `silu_and_mul` | 2048x8192 ND fp32 | `k_silu_mul_rows` | silu(x[:,:D])*x[:,D:] | 1e-5/1e-4 | 2844.837 (2815.881–2883.67) | 9.718354e-08 |
| `softmax` | 2048x4096 ND fp32 | `k_softmax` | softmax last axis | 1e-5/1e-4 | 3043.209 (2985.299–3137.293) | 4.246834e-10 |
| `swi_glu` | 4096x8192 ND fp32 | `k_silu_mul_rows` | silu(x[:,:D])*x[:,D:] | 1e-5/1e-4 | 5714.694 (5618.841–5828.105) | 9.904659e-08 |
| `top_k` | 4096x8192 ND fp32 | `k_topk8` | k=8 desc, smaller index tie-break; int64 idx | 0/0 | 105085.8 (104867.2–105339.9) | 0 |
| `vector_add` | 2048x4096 ND fp32 | `k_vector_add` | x+1*y | 1e-5/1e-5 | 3352.074 (3312.093–3387.441) | 5.960464e-08 |
| `weight_quant_matmul` | 512x512x512 ND int8->fp32 | `k_wqmm` | sum_k A*(int8W*per-col scale) in fp64 | 1e-3/1e-3 | 4582.168 (4545.758–4623.153) | 3.598197e-05 |

矩阵读数边界：所有延迟仅对表中输入形状、dtype、自研 tiled kernel、`brcc -x supa --supa-gpu-arch=br100` 与 BirenSUPA 1.10 工具链有效。该批探针中 `top_k` 中位数为 105085.825 μs（约 105 ms），其他元素级算子多在 2000–7100 μs 区间，反映 BR106M 上这些朴素自定义 kernel 的实现特征，不能据此比较算子理论性能或外推业务模型。

## 关键实现与输入契约

- 编译链：所有 probe 都以 CUDA 兼容源码编写，用 `brcc -x supa --supa-gpu-arch=br100` 编译，并通过本地 `cuda_runtime.h -> supa_runtime.h` shim 适配；调用签名需和该工具链同时复核。探针不是 `libbesu` 等厂商库调用；延迟为 probe-kernel specific。
- GEMM 族：`matmul`/`moe_grouped_gemm` 使用 16×16 共享内存分块 SGEMM；`grouped_matmul` 为 4 个顺序 tiled GEMM launch（非融合，4 次 launch 均在计时区）；`moe_grouped_gemm` 以 `blockIdx.z=8` 分发专家，每专家 `[64,512]×[512,512]→[64,512]`；`moe_grouped_gemm_ragged` 单次 launch `grid.z=8`，专家 token 数 `{96,64,32,16,80,48,112,64}`（合计 512），行拼接使用 `offsets[9]` 设备数组。
- Attention/MLA：`attention`/`flash_attention`/`gqa` 单 kernel，每 (query row, head) 一个 block，32-key tile online softmax，causal，Q 在 host 预缩放（不计时）；`attention` H=4、`flash_attention` H=8、`gqa` H=8/kv_heads=2（group=4）。`mla_prolog` 9 次 launch（3 输入投影 GEMM + 2 行 RMSNorm eps=1e-6 + 2 输出投影 GEMM + 2 rotate-half RoPE dim=32），比较 4 输出；`mla` 单 kernel（每 head/query row 128 threads），causal，latent=128、rope=32，共享 c_kv/k_pe，Q 预缩 `1/sqrt(160)`，非完整 DeepSeek 实现；`paged_attention_decode` 每 (batch, head) 64 threads，`block_table[b,j]=(j*5+b*3+1)%32`，32 blocks×16 slots，cache `[H,512,64]`。
- 量化：`dynamic_quant` fp32 `[4096,4096]` → int8 + fp32 scale `[4096]`；`per_channel_quant_matmul` int8 matmul + 标量 base scale + 设备内 per-column `[512]` residual；`per_group_quant_matmul` K 分 256+256 两组（组 scale `1/(127^2*16)` 与 `2/(127^2*16)`）；`quant_matmul` 为朴素 one-output-per-thread int8×int8→fp32（int32 累加 + 标量 deqScale，非分块 tensor-core）；`weight_quant_matmul` 为 fp32 激活 × int8 权重 `[K,N]` + 设备内 per-column fp32 scale。
- Norm 与元素级：`rms_norm` eps=1e-6、独立 fp32 gamma 并核对 rstd；`layernorm` eps=1e-5、独立 weight/bias；`add_rms_norm(_bias)` 融合 `s=x1+x2` 并写 `x_out`、rstd、y；`gelu` 精确 erf（erff）；`gelu_and_mul` 两个独立 `[4096,4096]` 输入；`cast` 手工 RNE 按精确 bf16 bits 比较；`rotary_embedding` half 模式、`cos/sin [512,8,128]` 复制两半；`softmax`/`masked_softmax` 每行一个 block（256 threads shared reduction），mask 为 additive fp32 `-100`；`silu_and_mul`/`swi_glu` 拼接输入 `[..,2D]→[..,D]`；`vector_add` `x+1*y`；`embedding` vocab=8192、dim=4096、4096 int32 索引。
- 排序与 KV：`moe_topk` 在 `[512,8]` 先 row softmax 再 top-2 降序、较小索引 tie-break；`top_k` k=8、dim=1、largest、sorted，值与 int64 索引精确匹配（本批 105085.825 μs，明显偏离其他算子）。`kv_cache_append` cache `[4096,128]` + 512 随机槽位；`kv_cache_append_repeat` 512 token 行重复 4 次且 host 预生成；`kv_cache_block_table` 64 blocks×16 slots=`[1024,128]`，`slot=block_table[t/16]*16+(t%16)`、`block_table[j]=(j*7+3)%64`；`paged_kv_gather` cache `[512,4,64]`、int32 index `[4096]`（8 seq×512 slots）→ `[4096,4,64]`。

## 历史状态与复验缺口

- 全部 35 篇为 reference_only 历史探针，采集于 BirenSUPA 1.10 / brcc 1.12.0 固定环境，尚未在当前目标机独立复验；镜像摘要仅标识配置。
- 无配对基线，host clock 含 launch 开销，不能推算加速比或端到端收益；探针为自定义 kernel（非厂商库），probe threshold 仅用于初筛。
- 所有 probe 依赖本地 `cuda_runtime.h -> supa_runtime.h` 兼容 shim 与 `--supa-gpu-arch=br100`，复测需核对 brcc/libbesu 版本、shim 与加载路径一致。
- `top_k`（105085.825 μs）、`embedding`/`gelu_and_mul` 等元素级探针耗时与实现策略强相关；`grouped_matmul` 为 4 次 launch、`mla_prolog` 9 次 launch、`quant_matmul` 为朴素逐线程实现，复测时不能替换为融合实现后与历史数字直接比较。
- 源快照丢失早期算子构建文档后重建；BirenSUPA 1.10 / BR106M 之外版本未覆盖。
