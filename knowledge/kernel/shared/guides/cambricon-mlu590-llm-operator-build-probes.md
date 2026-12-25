---
type: Guide
title: Cambricon MLU590 LLM 算子构建与精度探针矩阵（Neuware 4.2.3 / CNNL 2.1.4）
description: 汇总 35 个寒武纪 MLU590 算子的 build-* 历史探针：覆盖 cnnl-cpp / neuware 4.2.3（CNNL 2.1.4 / CNNL_EXTRA 2.2.0）与 pytorch 2.7.1+cpu eager 两类路径，给出工具链、shape/dtype、容差、正确性与中位数延迟，并保留 reference_only 历史探针与 probe-only 边界。
tags:
- task.implementation
- task.validation
- topic.operators
- topic.tooling
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: add-rms-norm-bias
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-add-rms-norm-bias.md
  locator: all/cambricon-mlu590/build-add-rms-norm-bias.md
  role: reference
- key: add-rms-norm
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-add-rms-norm.md
  locator: all/cambricon-mlu590/build-add-rms-norm.md
  role: reference
- key: attention
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-attention.md
  locator: all/cambricon-mlu590/build-attention.md
  role: reference
- key: cast
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-cast.md
  locator: all/cambricon-mlu590/build-cast.md
  role: reference
- key: dynamic-quant
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-dynamic-quant.md
  locator: all/cambricon-mlu590/build-dynamic-quant.md
  role: reference
- key: embedding
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-embedding.md
  locator: all/cambricon-mlu590/build-embedding.md
  role: reference
- key: flash-attention
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-flash-attention.md
  locator: all/cambricon-mlu590/build-flash-attention.md
  role: reference
- key: gelu-and-mul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-gelu-and-mul.md
  locator: all/cambricon-mlu590/build-gelu-and-mul.md
  role: reference
- key: gelu
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-gelu.md
  locator: all/cambricon-mlu590/build-gelu.md
  role: reference
- key: gqa
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-gqa.md
  locator: all/cambricon-mlu590/build-gqa.md
  role: reference
- key: grouped-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-grouped-matmul.md
  locator: all/cambricon-mlu590/build-grouped-matmul.md
  role: reference
- key: kv-cache-append-repeat
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-kv-cache-append-repeat.md
  locator: all/cambricon-mlu590/build-kv-cache-append-repeat.md
  role: reference
- key: kv-cache-append
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-kv-cache-append.md
  locator: all/cambricon-mlu590/build-kv-cache-append.md
  role: reference
- key: kv-cache-block-table
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-kv-cache-block-table.md
  locator: all/cambricon-mlu590/build-kv-cache-block-table.md
  role: reference
- key: layernorm
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-layernorm.md
  locator: all/cambricon-mlu590/build-layernorm.md
  role: reference
- key: masked-softmax
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-masked-softmax.md
  locator: all/cambricon-mlu590/build-masked-softmax.md
  role: reference
- key: matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-matmul.md
  locator: all/cambricon-mlu590/build-matmul.md
  role: reference
- key: mla-prolog
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-mla-prolog.md
  locator: all/cambricon-mlu590/build-mla-prolog.md
  role: reference
- key: mla
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-mla.md
  locator: all/cambricon-mlu590/build-mla.md
  role: reference
- key: moe-grouped-gemm-ragged
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-moe-grouped-gemm-ragged.md
  locator: all/cambricon-mlu590/build-moe-grouped-gemm-ragged.md
  role: reference
- key: moe-grouped-gemm
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-moe-grouped-gemm.md
  locator: all/cambricon-mlu590/build-moe-grouped-gemm.md
  role: reference
- key: moe-topk
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-moe-topk.md
  locator: all/cambricon-mlu590/build-moe-topk.md
  role: reference
- key: paged-attention-decode
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-paged-attention-decode.md
  locator: all/cambricon-mlu590/build-paged-attention-decode.md
  role: reference
- key: paged-kv-gather
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-paged-kv-gather.md
  locator: all/cambricon-mlu590/build-paged-kv-gather.md
  role: reference
- key: per-channel-quant-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-per-channel-quant-matmul.md
  locator: all/cambricon-mlu590/build-per-channel-quant-matmul.md
  role: reference
- key: per-group-quant-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-per-group-quant-matmul.md
  locator: all/cambricon-mlu590/build-per-group-quant-matmul.md
  role: reference
- key: quant-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-quant-matmul.md
  locator: all/cambricon-mlu590/build-quant-matmul.md
  role: reference
- key: rms-norm
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-rms-norm.md
  locator: all/cambricon-mlu590/build-rms-norm.md
  role: reference
- key: rotary-embedding
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-rotary-embedding.md
  locator: all/cambricon-mlu590/build-rotary-embedding.md
  role: reference
- key: silu-and-mul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-silu-and-mul.md
  locator: all/cambricon-mlu590/build-silu-and-mul.md
  role: reference
- key: softmax
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-softmax.md
  locator: all/cambricon-mlu590/build-softmax.md
  role: reference
- key: swi-glu
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-swi-glu.md
  locator: all/cambricon-mlu590/build-swi-glu.md
  role: reference
- key: top-k
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-top-k.md
  locator: all/cambricon-mlu590/build-top-k.md
  role: reference
- key: vector-add
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-vector-add.md
  locator: all/cambricon-mlu590/build-vector-add.md
  role: reference
- key: weight-quant-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/cambricon-mlu590/build-weight-quant-matmul.md
  locator: all/cambricon-mlu590/build-weight-quant-matmul.md
  role: reference
aliases:
- cambricon-mlu590-llm-operator-build-probes
- Cambricon MLU590 operator build probes
- MLU590 算子构建探针
- MLU590 CNNL 探针
- 寒武纪 MLU590 build-* 探针
- Cambricon
- MLU590
- MLU
- 寒武纪
platforms:
- cambricon-mlu590
vendor: cambricon
hardware_binding: vendor_specific
claims:
- id: mlu590-probe-toolchain-and-boundary
  kind: doc
  section: 探针工具链与判定边界
  scope:
    platforms:
    - cambricon-mlu590
    vendor: cambricon
  evidence:
  - add-rms-norm-bias
  - matmul
  - rms-norm
  - rotary-embedding
  note: 35 篇探针分 cnnl-cpp（neuware 4.2.3 / CNNL 2.1.4 / CNNL_EXTRA 2.2.0 / g++ 11.4.0；2026-12-15 与 2026-12-16 两批）与 pytorch-eager（pytorch 2.7.1+cpu，2026-12-12）两类工具链；6 个算子含双节。cnnl-cpp 为 5 warmups+20 timed iterations、host clock+cnrtQueueSync、median；pytorch-eager 为 10 warmups+30 timed iterations、backend synchronize。镜像均为 sha256:e673ac39...；全部无配对基线，reference_only 历史探针，不能推算加速比或作为设备验收结论。
- id: mlu590-operator-probe-matrix
  kind: doc
  section: 35 算子构建与精度探针矩阵
  scope:
    platforms:
    - cambricon-mlu590
    vendor: cambricon
  evidence:
  - add-rms-norm-bias
  - add-rms-norm
  - attention
  - cast
  - dynamic-quant
  - embedding
  - flash-attention
  - gelu-and-mul
  - gelu
  - gqa
  - grouped-matmul
  - kv-cache-append-repeat
  - kv-cache-append
  - kv-cache-block-table
  - layernorm
  - masked-softmax
  - matmul
  - mla-prolog
  - mla
  - moe-grouped-gemm-ragged
  - moe-grouped-gemm
  - moe-topk
  - paged-attention-decode
  - paged-kv-gather
  - per-channel-quant-matmul
  - per-group-quant-matmul
  - quant-matmul
  - rms-norm
  - rotary-embedding
  - silu-and-mul
  - softmax
  - swi-glu
  - top-k
  - vector-add
  - weight-quant-matmul
  note: 35 个算子探针均记录编译与正确性 passed（pytorch-eager 为 not_applicable/passed），多为单次或 2–5 次 CNNL/CNNL_EXTRA 调用组合或主机循环，非融合；精确 shape/dtype/容差/采样范围/中位数与组合形态见下表与对应源文件。
- id: mlu590-historical-boundary
  kind: doc
  section: 历史记录与复测边界
  scope:
    platforms:
    - cambricon-mlu590
    vendor: cambricon
  evidence:
  - add-rms-norm-bias
  - mla-prolog
  - silu-and-mul
  - swi-glu
  - paged-attention-decode
  note: 2026-12-15 批次因 unified checkout 丢失早期文档而重建，2026-12-16 补齐 CNNL-B 原生构建；组合调用不等于融合性能；无配对基线不能推出加速比/设备验收结论。
gaps:
- 全部 35 篇 build-* 均为固定提交 47faf935 的 reference_only 历史探针，未在 MLU590 目标机独立复验，也没有配对基线，不能推算加速比或写成设备验收结论。
- 6 个算子同时含 pytorch-eager（2.7.1+cpu，2026-12-12）与 cnnl-cpp（neuware 4.2.3，2026-12-15/16）两节，shape/dtype 不同，不能直接相除当加速比。
- 多数 cnnl-cpp 探针是 2–5 次 CNNL/CNNL_EXTRA 调用组合或主机循环，不是融合 kernel；延迟仅为原输入 host clock 中位数。
- 历史探针只列结果与调用节选，未绑定完整 Python 函数正文；调用签名、workspace 与属性需随目标 Neuware/CNNL 工具链复核。
---
# Cambricon MLU590 LLM 算子构建与精度探针矩阵（Neuware 4.2.3 / CNNL 2.1.4）

汇总 35 个 MLU590 `build-*` 历史探针（快照 `47faf935`，`reference_only`，非端到端结论）。

## 探针工具链与判定边界

- **工具链**：`cnnl-cpp` / neuware 4.2.3（CNNL 2.1.4，多数含 CNNL_EXTRA 2.2.0，g++ 11.4.0；`2026-12-15T07:57:26Z` 与 `2026-12-16T17:57:06+08:00` 两批）；`pytorch-eager` / pytorch 2.7.1+cpu（`2026-12-12T05:20:53Z`，6 个双节算子）。
- **计时约定**：cnnl-cpp 为 5 warmups + 20 timed iterations，host clock around CNNL/CNNL_EXTRA call(s) plus `cnrtQueueSync`，取 median；pytorch-eager 为 10 warmups then 30 timed iterations，backend synchronize，取 median。
- **镜像与基线**：本批 35 篇探针镜像一致为 `sha256:e673ac391050082c857c9ced8539b271e245da00f43c07ecef8d84fc3ce7a480`；所有节均记录 `baseline none: local latency probe without a paired baseline`。
- **严格 probe-only 边界**：`historical` 表示引用旧结果、`not_run` 表示未运行；**无配对基线时不能推算加速比；host clock 包含 launch 开销；probe threshold 仅用于 screening，formal acceptance 使用冻结 gate。** 本卡不是端到端服务收益、vendor 库峰值或设备验收结论。
- **调用形态**：单次原生 CNNL/CNNL_EXTRA 调用者包括 attention/flash_attention/gqa/mla/paged_attention_decode（SDPA v5）、cast、dynamic_quant、embedding、layernorm、paged_kv_gather、rms_norm、rotary_embedding、softmax、top_k、vector_add；2–5 次组合者包括 add_rms_norm/add_rms_norm_bias、gelu_and_mul、masked_softmax、mla_prolog、moe_topk、per_channel/per_group/quant/weight_quant matmul、silu_and_mul、swi_glu；grouped_matmul/moe_grouped_gemm/moe_grouped_gemm_ragged 为主机循环 4×cnnlMatMul_v2。
- **参考类型**：cnnl-cpp 节以 CPU float64 参考为主（部分量化类为重建/反量化参考）；pytorch-eager 节为同探针 CPU float32 参考、mean-scaled 5% relative 容差。`cast`、`embedding`、KV cache append/block-table/repeat、`top_k` 要求 0 容差精确匹配；int8 量化类使用各自 `step/scale` 重建界。

## 35 算子构建与精度探针矩阵

| 算子 | 工具链 / 入口 | shape / dtype | 容差 | 最大误差 / 采样数 | 采样 min–max / 中位数 (us) | 组合方式与边界 |
|---|---|---|---|---|---|---|
| `add_rms_norm_bias` | cnnl-cpp / `cnnlOpTensor(ADD)+cnnlRmsNormForward_v2+cnnlOpTensor(ADD)` | 2048×4096 fp32 | atol=1e-5, rtol=1e-4 | 5.21055e-07 / 20 次 | 165.280–168.060 / **167.29** | 3 次 CNNL 调用组合（beta 主机展开为 [2048,4096]），非融合 |
| `add_rms_norm` | cnnl-cpp / `cnnlOpTensor(ADD)+cnnlRmsNormForward_v2` | 2048×4096 fp32 | atol=1e-5, rtol=1e-4 | 4.887131e-07 / 20 次 | 105.946–113.227 / **112.187** | 2 次 CNNL 调用组合（axis=1, eps=1e-6, scale=gamma），非融合 |
| `attention` | cnnl-cpp / `cnnlScaledDotProductAttn_v5` | b2,s128,h4,d64 fp32 | atol=1e-3, rtol=1e-3 | 3.14088e-08 / 20 次 | 21.450–25.150 / **22.675** | 单次 SDPA v5 pad 模式；compute_dtype float、HIGH_PRECISION、qk_scale 1/sqrt(64) |
| `cast` | cnnl-cpp / `cnnlCastDataType(FLOAT_TO_BFLOAT16)` | 4096×4096 fp32→bf16 | atol=0, rtol=0 | 0 / 20 次 | 63.804–65.514 / **64.9935** | 精确 bf16 位比较（RNE） |
| `dynamic_quant` | cnnl-cpp / `cnnlDynamicFloatQuantize` | 4096×4096 fp32→int8 | atol=0.05, rtol=0.01 | 0.03149605 / 20 次 | 151.799–159.449 / **158.7295** | per-token（block {1,4096}），fp32 scale[4096,1]，重建界 max(1.5*step,0.05) |
| `embedding` | cnnl-cpp / `cnnlEmbeddingForward_v2` | 8192×4096 fp32；int32 idx[4096] | atol=0, rtol=0 | 0 / 20 次 | 88.595–98.306 / **90.521** | padding_idx=-1，逐行精确拷贝 |
| `flash_attention` | cnnl-cpp / `cnnlScaledDotProductAttn_v5` (causal) | b2,s256,h8,d64,causal fp32 | atol=1e-3, rtol=1e-3 | 6.587912e-08 / 20 次 | 26.130–43.590 / **31.54** | 单次 SDPA v5 pad 模式，causal=true，window left/right=-1；vendor 融合 SDPA，非独立 FlashAttention kernel |
| `gelu_and_mul` | cnnl-cpp / `cnnlActivationForward(GELU)+cnnlOpTensor(MUL)` | 4096×4096 fp32 ×2 输入 | atol=1e-4, rtol=1e-3 | 2.861023e-06 / 20 次 | 238.444–249.405 / **240.625** | 2 次 CNNL 调用组合（GELU HIGH_PRECISION 后 MUL） |
| `gelu` | cnnl-cpp / `cnnlActivationForward(GELU)` | 1024×1024 fp32 | atol=1e-4, rtol=1e-3 | 9.536743e-07 / 20 次 | 21.461–24.752 / **21.776** | HIGH_PRECISION 偏好，近 exact-erf |
| `gqa` | cnnl-cpp / `cnnlScaledDotProductAttn_v5` (GQA) | b2,s256,h8kv2,d64 fp32 | atol=1e-3, rtol=1e-3 | 1.278387e-08 / 20 次 | 23.440–35.740 / **30.84** | 单次 SDPA v5，head_num_q=8、head_num_k=2，组映射连续 hq/(Hq/Hk) |
| `grouped_matmul` | cnnl-cpp / 主机循环 4×`cnnlMatMul_v2` | g4,128×256×256 fp32 | atol=1e-3, rtol=1e-3 | 9.418251e-07 / 20 次 | 31.080–45.051 / **31.42** | 4 次顺序调用共享描述符/algo，全部计入计时，非融合 grouped kernel |
| `kv_cache_append_repeat` | cnnl-cpp / `cnnlIndexPut_v2` | 2048×128 fp32；重复 4× | atol=0, rtol=0 | 0 / 20 次 | 30.552–31.672 / **30.777** | int32 恒等 index[2048]，重复源行主机预生成且不计时 |
| `kv_cache_append` | cnnl-cpp / `cnnlIndexPut_v2` | cache 4096×128；int32 idx[512]；src 512×128 fp32 | atol=0, rtol=0 | 0 / 20 次 | 23.452–32.082 / **30.797** | accumulate=false, unsafe=true, deterministic_mode=false，全行精确比较 |
| `kv_cache_block_table` | cnnl-cpp / `cnnlIndexPut_v2` | 1024×128 fp32（64 blocks×16 slots）；512 tokens | atol=0, rtol=0 | 0 / 20 次 | 22.402–32.522 / **30.7165** | 主机计算 block-table slot 索引 |
| `layernorm` | cnnl-cpp / `cnnlLayerNormForward_v2` | 2048×4096 fp32 | atol=1e-5, rtol=1e-4 | 1.662977e-06 / 20 次 | 47.403–56.113 / **48.123** | axis=1, eps=1e-5，独立 fp32 filter/bias[4096] |
| `masked_softmax` | cnnl-cpp / `cnnlOpTensor(ADD)+cnnlSoftmaxForward` | 2048×4096 fp32；additive mask [2048,4096] | atol=1e-5, rtol=1e-4 | 6.043041e-10 / 20 次 | 120.127–125.738 / **121.5025** | 2 次 CNNL 调用组合（masked 位置 -100；3D 视图），非融合 |
| `matmul` | pytorch-eager `op_probe.py:matmul`；cnnl-cpp `cnnlMatMul_v2`+algo heuristic | torch 2048×2048 fp16；cnnl 512×1024×1024 fp32 | torch rel=0.05；cnnl atol=1e-3, rtol=1e-3 | 0.06253052 / 30；1.851014e-06 / 20 | torch 121.199–139.453 / **128.588**；cnnl 40.720–54.270 / **41.785** | 双节独立：torch eager 原语 vs 单次 cnnlMatMul_v2（TF32 关闭，beta=0） |
| `mla_prolog` | cnnl-cpp / 2×matmul+1×rmsnorm+1×gather+1×rotary | t128,h1024,r256,hq8,qk192,v128 fp32 | atol=1e-2, rtol=1e-3 | 8.72907e-07 / 20 次 | 53.220–65.840 / **54.545** | 5 次原生 CNNL/CNNL_EXTRA 调用组合，含 q_pe gather+RoPE，无 kv_a_proj，非融合 |
| `mla` | cnnl-cpp / `cnnlScaledDotProductAttn_v5` (shared KV head) | b2,s128,h16,qk192,v128 fp32 | atol=1e-3, rtol=1e-3 | 1.702566e-08 / 20 次 | 36.140–52.820 / **40.6555** | 单次 SDPA v5，head_num_k=1、head_size_qk=192≠head_size_v=128；仅覆盖 latent attention 形状，不含投影/吸收与 KV 压缩 |
| `moe_grouped_gemm_ragged` | cnnl-cpp / 主机循环 4×`cnnlMatMul_v2`（ragged M） | e4,t[17,33,50,64],256×128 fp32 | atol=1e-3, rtol=1e-3 | 8.352722e-07 / 20 次 | 23.061–47.071 / **23.875** | 按专家独立描述符与 M∈{17,33,50,64} algo heuristic；只做拼接行，不含 router/gather，非融合 |
| `moe_grouped_gemm` | cnnl-cpp / 主机循环 4×`cnnlMatMul_v2` | e4,t64,256×128 fp32 | atol=1e-3, rtol=1e-3 | 8.352722e-07 / 20 次 | 23.600–41.560 / **31.13** | 4 专家×64 token 顺序调用；不含 top-k 加权/散射，非融合 MoE GEMM |
| `moe_topk` | cnnl-cpp / `cnnlSoftmaxForward+cnnlTopKTensor_v3` | 512×8 fp32；k=2 | atol=1e-5, rtol=1e-4 | 5.870164e-08 / 20 次 | 20.942–30.681 / **22.036** | 2 次调用（3D softmax [1,512,8] 后 TopK dim=1）；int32 索引要求精确匹配 |
| `paged_attention_decode` | cnnl-cpp / `cnnlScaledDotProductAttn_v5 + block_tables` | b8,sq1,sk128,h4,d64,block16 fp32 | atol=1e-3, rtol=1e-3 | 2.051487e-08 / 20 次 | 35.440–52.110 / **40.8305** | 单次 SDPA v5 pack 模式，int32 block_tables[8,8]；变长 cu_seqlens_k=[128,64,96,80,112,48,128,32] |
| `paged_kv_gather` | cnnl-cpp / `cnnlGather_v2` (dim=0) | cache 2048×4×64；idx 4096×4×64 fp32 | atol=1e-9, rtol=0 | 0 / 20 次 | 71.951–76.870 / **73.451** | 单次 Gather_v2，index 行号复制到 head/dim；精确 fp32 拷贝 |
| `per_channel_quant_matmul` | cnnl-cpp / `cnnlCastDataType(INT8_TO_FLOAT)+cnnlOpTensor(MUL broadcast)+cnnlMatMul_v2` | 256×512×512 fp32×int8→fp32；scale[512] | atol=1e-2, rtol=1e-3 | 1.083072e-06 / 20 次 | 24.200–44.930 / **32.545** | 3 次原生调用组合；per-output-channel 反量化在 device 内完成，非融合 quant GEMM |
| `per_group_quant_matmul` | cnnl-cpp / `cnnlCastDataType(INT8_TO_FLOAT)+cnnlOpTensor(MUL broadcast)+cnnlMatMul_v2` | 256×512×256 fp32×int8→fp32；g=128×4 组 | atol=1e-2, rtol=1e-3 | 1.779475e-06 / 20 次 | 30.560–49.931 / **31.115** | 3 次原生调用组合：B 视图 [4,128,256] cast + 广播 [4,1,256] MUL + fp32 matmul；非融合 |
| `quant_matmul` | cnnl-cpp / 2×cast+`cnnlMatMul_v2`+`cnnlMultiTensorScale` | 256×512×512 int8→fp32；per-tensor scales | atol=1e-2, rtol=1e-3 | 7.861328e-06 / 20 次 | 54.310–84.780 / **56.585** | 4 次原生调用组合：int8→float 转换、fp32 matmul、per-tensor 输出缩放；非融合 int8 GEMM |
| `rms_norm` | pytorch-eager `op_probe.py:rms_norm`；cnnl-cpp `cnnlRmsNormForward_v2` | torch 4×1024×4096 fp16；cnnl 2048×4096 fp32 | torch rel=0.05；cnnl atol=1e-5, rtol=1e-4 | 0.001953125 / 30；2.806319e-07 / 20 | torch 464.953–475.749 / **470.0085**；cnnl 54.593–56.443 / **56.039** | 双节独立：torch eager vs 单次 cnnlRmsNormForward_v2（axis=1, eps=1e-6, scale=gamma, no bias） |
| `rotary_embedding` | cnnl-cpp / `cnnlRotaryEmbedding_v2`；pytorch-eager / `op_probe.py:rope` | cnnl s64,b1,h4,d128 fp32；torch 4×32×1024×128 fp16 | cnnl atol=1e-4, rtol=1e-4；torch relative=0.05 | 1.085004e-07 / 20 次；0 / 30 次 | cnnl 13.980–24.940 / **14.15**；torch 580.266–591.274 / **585.4035** | cnnl 单次 CNNL_EXTRA 第二输入法 (x1,cos,sin)，TNBC，conj/interleaved=false，rotary_dim=head_size=128，workspace=0 |
| `silu_and_mul` | pytorch-eager / `op_probe.py:silu_mul`；cnnl-cpp / `cnnlActivationForward(SILU)+cnnlOpTensor(MUL)` | torch 4×1024×8192 fp16；cnnl 2048×8192（计时前主机切两半 [2048,4096]）fp32 | torch relative=0.05；cnnl atol=1e-4, rtol=1e-3 | 0.0078125 / 30 次；1.192093e-07 / 20 次 | torch 745.576–768.531 / **750.553**；cnnl 127.388–129.948 / **129.0975** | 2 次 CNNL 调用组合（HIGH_PRECISION SILU+MUL），主机 split 不计时 |
| `softmax` | pytorch-eager / `op_probe.py:softmax`；cnnl-cpp / `cnnlSoftmaxForward` | torch 4×1024×4096 fp16；cnnl 2048×4096 fp32 | torch relative=0.05；cnnl atol=1e-5, rtol=1e-4 | 1.432747e-05 / 30 次；5.613641e-10 / 20 次 | torch 102.736–119.809 / **103.710**；cnnl 63.844–70.604 / **65.434** | cnnl 单次调用需 3D 描述符视图 [1,2048,4096]，ACCURATE+LOW_DIMENSION，alpha=1 beta=0 |
| `swi_glu` | cnnl-cpp / `cnnlActivationForward(SILU)+cnnlOpTensor(MUL)` | 4096×8192（主机切两半 [4096,4096]）fp32 | atol=1e-4, rtol=1e-3 | 1.192093e-07 / 20 次 | 234.914–243.395 / **240.104** | 2 次 CNNL 调用组合；split 不计时 |
| `top_k` | cnnl-cpp / `cnnlTopKTensor_v3` | 4096×8192 fp32；k=8, dim=1 | atol=0, rtol=0 | 0 / 20 次 | 1324.289–1333.919 / **1326.059** | largest=true, sorted=true, lower_index_first=true；values/indices 精确匹配，workspace 见 cnnlGetTopKTensorWorkspaceSize |
| `vector_add` | pytorch-eager / `op_probe.py:add`；cnnl-cpp / `cnnlOpTensor(ADD)` | torch 2×4096×4096 fp16；cnnl 2048×4096 fp32 | torch relative=0.05；cnnl atol=1e-5, rtol=1e-5 | 0.001953125 / 30 次；5.960464e-08 / 20 次 | torch 141.829–161.260 / **144.349**；cnnl 65.094–66.654 / **65.889** | torch eager 原语 vs 单次 cnnlOpTensor ADD（alpha1=alpha2=1, beta=0） |
| `weight_quant_matmul` | cnnl-cpp / 3 次原生 CNNL 调用（cast/dequant + `cnnlMatMul_v2` + per-tensor scale） | 256×512×512 fp32×int8→fp32；per-tensor weight scale | atol=1e-2, rtol=1e-3 | 1.661905e-06 / 20 次 | 51.710–65.040 / **52.681** | weight-only 反量化组合在 device 内完成，非融合 W8A16/FP32 kernel |

- 表中“最大误差 / 采样数”与“采样 min–max / 中位数”来自各探针 `离线核对` 节；中位数保留原始精度，括号内为 20 次或 30 次采样范围。
- 所有探针的编译与正确性均为 passed（pytorch-eager 节编译状态为 not_applicable）；容差、参考与输入不可跨算子或跨 dtype 套用。
- 历史异常项：`dynamic_quant` 最大重建误差 0.03149605 在自适应半步界 `max(1.5*step, 0.05)` 内；`silu_and_mul`/`swi_glu` 的输入主机切分在两段计时之外，不计入耗时。

## 历史记录与复测边界

- **工具链缺口来源**：2026-12-15 批次摘要记录 unified checkout 丢失早期 operator-build 文档，故以 2026-12-15 的 cnnl-cpp 组合与 2026-12-12 的 pytorch-eager 节并列保留；2026-12-16 批次补齐 CNNL-B 原生构建缺口（matmul、mla_prolog、mla、attention、flash_attention、gqa、paged_attention_decode、rotary_embedding、paged_kv_gather、grouped_matmul、moe_grouped_gemm/ragged、quant matmul 系列）。
- **复测要点**：核对收缩维/转置/累加与输出类型（matmul）、归约轴与 epilogue（rms_norm/layernorm/softmax）、head 分组与 head_size 差异（gqa/mla）、block_tables 与变长 cu_seqlens_k（paged_attention_decode）、workspace 尺寸（rmsnorm/layernorm/dynamic_quant/kv_cache_append/top_k）及 Q/K 旋转配对与位置索引（rotary_embedding）。
- **不可推断项**：组合调用不等于融合性能；pytorch-eager 不等价于 MLU 融合算子；没有配对基线，不能推导任何加速比、吞吐或设备验收结论；数值仅适用于原始输入与工具链。
