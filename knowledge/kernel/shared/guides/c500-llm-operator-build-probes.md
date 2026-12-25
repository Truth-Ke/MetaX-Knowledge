---
type: Guide
title: C500 LLM 算子构建与精度探针矩阵（MACA 3.10.2.6 / PyTorch 2.10.0+metax3.10.2.6）
description: 汇总 38 个 C500 LLM/通用算子的 build-* 构建与精度检查历史探针：覆盖 MACA 3.10.2.6 / mxcc 1.0.0 a4e493749b、PyTorch 2.10.0+metax3.10.2.6 与 MACA 2.33.0.12 三类工具链，给出算子、shape/dtype、容差、编译/正确性状态与探针延迟，并严格保留 probe-only 边界（无配对基线不推算加速比，host clock 含 launch 开销）；全部为 reference_only 历史探针。
tags:
- task.implementation
- task.validation
- topic.operators
- topic.tooling
- verify.unverified
status: stable
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: build-add-rms-norm-bias
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-add-rms-norm-bias.md
  locator: all/metax-c500/build-add-rms-norm-bias.md
  role: reference
- key: build-add-rms-norm
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-add-rms-norm.md
  locator: all/metax-c500/build-add-rms-norm.md
  role: reference
- key: build-attention
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-attention.md
  locator: all/metax-c500/build-attention.md
  role: reference
- key: build-bf16-gemm
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-bf16-gemm.md
  locator: all/metax-c500/build-bf16-gemm.md
  role: reference
- key: build-cast
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-cast.md
  locator: all/metax-c500/build-cast.md
  role: reference
- key: build-dynamic-quant
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-dynamic-quant.md
  locator: all/metax-c500/build-dynamic-quant.md
  role: reference
- key: build-embedding
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-embedding.md
  locator: all/metax-c500/build-embedding.md
  role: reference
- key: build-flash-attention
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-flash-attention.md
  locator: all/metax-c500/build-flash-attention.md
  role: reference
- key: build-gelu-and-mul
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-gelu-and-mul.md
  locator: all/metax-c500/build-gelu-and-mul.md
  role: reference
- key: build-gelu
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-gelu.md
  locator: all/metax-c500/build-gelu.md
  role: reference
- key: build-gqa
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-gqa.md
  locator: all/metax-c500/build-gqa.md
  role: reference
- key: build-grouped-matmul
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-grouped-matmul.md
  locator: all/metax-c500/build-grouped-matmul.md
  role: reference
- key: build-kv-cache-append-repeat
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-kv-cache-append-repeat.md
  locator: all/metax-c500/build-kv-cache-append-repeat.md
  role: reference
- key: build-kv-cache-append
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-kv-cache-append.md
  locator: all/metax-c500/build-kv-cache-append.md
  role: reference
- key: build-kv-cache-block-table
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-kv-cache-block-table.md
  locator: all/metax-c500/build-kv-cache-block-table.md
  role: reference
- key: build-layernorm
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-layernorm.md
  locator: all/metax-c500/build-layernorm.md
  role: reference
- key: build-masked-softmax
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-masked-softmax.md
  locator: all/metax-c500/build-masked-softmax.md
  role: reference
- key: build-matmul
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-matmul.md
  locator: all/metax-c500/build-matmul.md
  role: reference
- key: build-mla-prolog
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-mla-prolog.md
  locator: all/metax-c500/build-mla-prolog.md
  role: reference
- key: build-mla-yarn-rope-q
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-mla-yarn-rope-q.md
  locator: all/metax-c500/build-mla-yarn-rope-q.md
  role: reference
- key: build-mla
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-mla.md
  locator: all/metax-c500/build-mla.md
  role: reference
- key: build-moe-grouped-gemm-ragged
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-moe-grouped-gemm-ragged.md
  locator: all/metax-c500/build-moe-grouped-gemm-ragged.md
  role: reference
- key: build-moe-grouped-gemm
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-moe-grouped-gemm.md
  locator: all/metax-c500/build-moe-grouped-gemm.md
  role: reference
- key: build-moe-topk
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-moe-topk.md
  locator: all/metax-c500/build-moe-topk.md
  role: reference
- key: build-pad-routing-map
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-pad-routing-map.md
  locator: all/metax-c500/build-pad-routing-map.md
  role: reference
- key: build-paged-attention-decode
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-paged-attention-decode.md
  locator: all/metax-c500/build-paged-attention-decode.md
  role: reference
- key: build-paged-kv-gather
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-paged-kv-gather.md
  locator: all/metax-c500/build-paged-kv-gather.md
  role: reference
- key: build-per-channel-quant-matmul
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-per-channel-quant-matmul.md
  locator: all/metax-c500/build-per-channel-quant-matmul.md
  role: reference
- key: build-per-group-quant-matmul
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-per-group-quant-matmul.md
  locator: all/metax-c500/build-per-group-quant-matmul.md
  role: reference
- key: build-quant-matmul
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-quant-matmul.md
  locator: all/metax-c500/build-quant-matmul.md
  role: reference
- key: build-rms-norm
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-rms-norm.md
  locator: all/metax-c500/build-rms-norm.md
  role: reference
- key: build-rotary-embedding
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-rotary-embedding.md
  locator: all/metax-c500/build-rotary-embedding.md
  role: reference
- key: build-silu-and-mul
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-silu-and-mul.md
  locator: all/metax-c500/build-silu-and-mul.md
  role: reference
- key: build-softmax
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-softmax.md
  locator: all/metax-c500/build-softmax.md
  role: reference
- key: build-swi-glu
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-swi-glu.md
  locator: all/metax-c500/build-swi-glu.md
  role: reference
- key: build-top-k
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-top-k.md
  locator: all/metax-c500/build-top-k.md
  role: reference
- key: build-vector-add
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-vector-add.md
  locator: all/metax-c500/build-vector-add.md
  role: reference
- key: build-weight-quant-matmul
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/build-weight-quant-matmul.md
  locator: all/metax-c500/build-weight-quant-matmul.md
  role: reference
aliases:
- c500-llm-operator-build-probes
- C500 LLM 算子构建探针
- C500 MACA 3.10.2.6 build probe
- metax-c500 build-* 探针
- C500 operator probe latency table
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: build-probe-toolchain-and-boundary
  kind: doc
  section: 探针工具链与判定边界
  scope:
    platforms:
    - c500
  evidence:
  - build-add-rms-norm
  - build-bf16-gemm
  - build-mla-yarn-rope-q
  locator: all/metax-c500/build-add-rms-norm.md#L1-L60
  note: 38 个算子探针覆盖三类工具链：maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b)（2026-12-15，多数为 5 warmups + 20 timed iterations，host clock around kernel launch plus device synchronize）；pytorch-eager / PyTorch 2.10.0+metax3.10.2.6（2026-12-12，10 warmups then 30 timed iterations，backend synchronize）；maca-cuda / MACA 2.33.0.12（2026-12-09，bf16-gemm historical）。此外 5 个 MACA C++ 探针节（mla-yarn-rope-q、pad-routing-map 各多节）使用 mxcc 1.0.0 (890c70f3aa/a4e493749b) 与 torch.cuda.Event AB/BA 历史记录。探针镜像除 bf16-gemm 为 sha256:33501d03... 外，其余 2026-12-15 记录均为 sha256:672717f7...。严格 probe-only 边界：historical 表示引用旧结果、not_run 表示未运行；无配对基线时不能推算加速比，host clock 包含 launch 开销，probe threshold 仅用于 screening，formal acceptance 使用冻结 gate；本卡不是端到端服务收益或设备验收结论。
- id: build-probe-38-operator-matrix
  kind: doc
  section: 38 算子构建与精度探针矩阵
  scope:
    platforms:
    - c500
  evidence:
  - build-add-rms-norm-bias
  - build-add-rms-norm
  - build-attention
  - build-bf16-gemm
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
  - build-mla-yarn-rope-q
  - build-mla
  - build-moe-grouped-gemm-ragged
  - build-moe-grouped-gemm
  - build-moe-topk
  - build-pad-routing-map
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
  locator: all/metax-c500/build-*.md
  note: 38 个算子探针均记录编译与正确性 passed（历史节为 historical_passed，pytorch-eager 为 not_applicable/passed），覆盖 add_rms_norm_bias、add_rms_norm、attention、bf16_gemm、cast、dynamic_quant、embedding、flash_attention、gelu_and_mul、gelu、gqa、grouped_matmul、kv_cache_append_repeat、kv_cache_append、kv_cache_block_table、layernorm、masked_softmax、matmul、mla_prolog、mla_yarn_rope_q、mla、moe_grouped_gemm_ragged、moe_grouped_gemm、moe_topk、pad_routing_map、paged_attention_decode、paged_kv_gather、per_channel_quant_matmul、per_group_quant_matmul、quant_matmul、rms_norm、rotary_embedding、silu_and_mul、softmax、swi_glu、top_k、vector_add、weight_quant_matmul。大多数探针为自定义 CUDA-compatible kernel（非 vendor 库）；matmul/mla_prolog/grouped_matmul/mla/attention/flash_attention/gqa/paged_attention_decode/top_k 明确为 probe 自研或非融合组合；精确 dtype/shape/容差与中位数见下表，各探针延迟仅限其输入与实现。
- id: build-probe-historical-exceptions
  kind: doc
  section: 历史记录与异常边界
  scope:
    platforms:
    - c500
  evidence:
  - build-bf16-gemm
  - build-mla-yarn-rope-q
  - build-pad-routing-map
  locator: all/metax-c500/build-bf16-gemm.md#L1-L60
  note: 例外记录：bf16_gemm 为 MACA 2.33.0.12 历史结果，仅测冻结 fixture M=1024,N=16,K=4096，historical median 24.474 us，历史 paired 基线 existing vendor fixture inc/tmp_use.cuh 108.995 us（3 paired trials、每实现每 trial 50 warmups+100 timed calls），ingest 不重跑；mla_yarn_rope_q 的 4 个 MACA C++ 节（含 a4e493749b 与 890c70f3aa）均未记录 shape/dtype，historical median 约 284.34–285.36 us，基线 torch-eager-reference，本地暂存未正式验收；pad_routing_map 3 个 MACA C++ 节均未记录 shape/dtype，historical median 约 10.035–10.573 us，基线 torch-eager-reference，本地暂存未正式验收。三者也都不代表当前主线或本仓实机复跑。
---
# C500 LLM 算子构建与精度探针矩阵（MACA 3.10.2.6 / PyTorch 2.10.0+metax3.10.2.6）

本卡汇总 38 个 C500 LLM/通用算子 `build-*` 历史探针，用于确定复测输入、工具链与精度边界。所有记录均为固定提交 `47faf9358036fd01524cb544ad00fd7fec2eb6c1` 中的历史探针（`reference_only`），不是本仓实时观测或端到端服务结论。

## 探针工具链与判定边界

- **工具链**：`maca-cuda-cpp` / MACA 3.10.2.6（mxcc 1.0.0 a4e493749b，2026-12-15，5 warmups + 20 timed iterations，host clock around kernel launch plus device synchronize）；`pytorch-eager` / PyTorch 2.10.0+metax3.10.2.6（2026-12-12，10 warmups then 30 timed iterations，backend synchronize）；`maca-cuda` / MACA 2.33.0.12（2026-12-09，bf16-gemm 历史结果）；`MACA C++` 历史节使用 mxcc 1.0.0（890c70f3aa/a4e493749b）与 torch.cuda.Event AB/BA。
- **镜像**：除 bf16-gemm 为 `sha256:33501d033702f156a96f6744a693714a24f8d8198992440ab6d9e7bad107e285` 外，其余 2026-12-15 探针镜像均为 `sha256:672717f7b62119512face8e90bfd831983d276f9fa6850600f418794a82ef15a`。
- **严格 probe-only 边界**：`historical` 表示引用旧结果，`not_run` 表示未运行。**无配对基线时不能推算加速比；host clock 包含 launch 开销；探针阈值仅用于 screening，formal acceptance 使用冻结 gate。** 多数探针为自定义 CUDA-compatible kernel，不是 vendor 库；不能把这里的延迟当作库性能或端到端服务吞吐。

## 38 算子构建与精度探针矩阵

| 算子 | backend / 工具链 | shape / dtype | 容差 | 编译 / 正确性 | 探针中位数与边界 |
|---|---|---|---|---|---|
| `add_rms_norm_bias` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 2048×4096 ND contiguous fp32 | atol=1e-5, rtol=1e-4 | passed / passed | 163.7345 us；融合 beta，eps=1e-6 |
| `add_rms_norm` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 2048×4096 ND contiguous fp32 | atol=1e-5, rtol=1e-4 | passed / passed | 163.429 us；融合 x1+x2 与 RMSNorm，eps=1e-6 |
| `attention` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | S=256,H=4,D=64 ND contiguous fp32 | atol=1e-4, rtol=1e-3 | passed / passed | 505.643 us；causal online softmax 32-key tiles，Q host 预缩放 |
| `bf16_gemm` | maca-cuda / MACA 2.33.0.12 | M=1024,N=16,K=4096 row-major；bf16 输入/FP32 累加/FP32 输出 | atol=0.01 | historical_passed / historical_passed | historical 24.474 us；历史 paired 基线 vendor fixture 108.995 us（3 paired trials） |
| `cast` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 4096×4096 ND contiguous fp32→bf16 | exact atol=0, rtol=0 | passed / passed | 257.571 us；手工 RNE 位完全一致 |
| `dynamic_quant` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 4096×4096 ND contiguous fp32→int8 | atol=0.05, rtol=0.01 | passed / passed | 148.5725 us；per-row 对称 int8+scale；重建界 max(1.5*step,0.05) |
| `embedding` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | vocab=8192,dim=4096,4096 int32 indices→[4096,4096] fp32 | exact atol=0, rtol=0 | passed / passed | 252.0025 us；行查表精确拷贝 |
| `flash_attention` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | S=256,H=8,D=64 ND contiguous fp32 | atol=1e-4, rtol=1e-3 | passed / passed | 526.007 us；probe 自研 tiled online-softmax，非生产库 |
| `gelu_and_mul` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 4096×4096 双输入 ND contiguous fp32 | atol=1e-5, rtol=1e-4 | passed / passed | 248.5705 us；精确 erf GELU(x1)*x2 |
| `gelu` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 1024×1024 ND contiguous fp32 | atol=1e-5, rtol=1e-4 | passed / passed | 30.036 us；精确 erff，非 tanh 近似 |
| `gqa` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | S=256,H=8,kv_heads=2(group=4),D=64 fp32 | atol=1e-4, rtol=1e-3 | passed / passed | 528.249 us；causal online softmax，Q host 预缩放 |
| `grouped_matmul` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 4×128×512×512 ND contiguous fp32 | atol=1e-3, rtol=1e-3 | passed / passed | 175.2045 us；4 次顺序 GEMM 发射，非融合 grouped |
| `kv_cache_append_repeat` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 2048×128 ND contiguous fp32；512 行重复 4× | exact atol=0, rtol=0 | passed / passed | 18.6015 us；重复源行 host 预生成，不计入计时 |
| `kv_cache_append` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | cache 4096×128, int64 idx[512], src 512×128 fp32 | exact atol=0, rtol=0 | passed / passed | 17.419 us；按随机 slot 散射 |
| `kv_cache_block_table` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 64 blocks×16 slots=[1024,128] fp32；512 tokens | exact atol=0, rtol=0 | passed / passed | 17.412 us；slot=block_table[t/16]*16+t%16 |
| `layernorm` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 2048×4096 ND contiguous fp32 | atol=1e-5, rtol=1e-4 | passed / passed | 135.4635 us；每行一 block，eps=1e-5，独立 weight/bias[4096] |
| `masked_softmax` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 2048×4096 ND contiguous fp32 | atol=1e-5, rtol=1e-4 | passed / passed | 188.3115 us；additive mask=-100 |
| `matmul` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b)；pytorch-eager / PyTorch 2.10.0+metax3.10.2.6 | maca: 512×512×512 fp32 row-major；torch: 2048×2048 contiguous float16 | maca atol=1e-3, rtol=1e-3；torch relative=0.05 | passed / passed；passed (compile not_applicable) | maca 324.5845 us（16×16 shared SGEMM，非 cuBLAS/mcBLAS）；torch 144.1278 us |
| `mla_prolog` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | T=128,H=1024,q_lora=512,kv_lora=256,rope=32,heads=8,nope=64 fp32 | atol=1e-3, rtol=1e-3 | passed / passed | 364.855 us；9 次发射组合（3 GEMM+2 RMSNorm eps=1e-6+2 GEMM+2 RoPE dim=32），非融合 |
| `mla_yarn_rope_q` | MACA C++ / mxcc 1.0.0 (890c70f3aa)（另见 a4e493749b） | 未记录 | atol=1e-5, rtol=1e-4 | historical_passed / historical_passed | historical 中位数约 284.34–285.36 us（4 节），基线 torch-eager-reference；本地暂存未正式验收 |
| `mla` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | S=256,H=8,L=128,R=32 ND contiguous fp32 | atol=1e-4, rtol=1e-3 | passed / passed | 796.7325 us；每 (head,query) 一 block 128 线程，Q host 预缩放 1/sqrt(160)，非完整投影管线 |
| `moe_grouped_gemm_ragged` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 8 ragged groups，token counts {96,64,32,16,80,48,112,64}（sum 512），K=N=512 fp32 | atol=1e-3, rtol=1e-3 | passed / passed | 195.4855 us；单次发射 grid.z=8，offsets[9] |
| `moe_grouped_gemm` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 8 groups，各 [64,512]×[512,512]→[64,512] fp32 | atol=1e-3, rtol=1e-3 | passed / passed | 129.9 us；单次发射 grid.z=8，tiled 16×16 shared GEMM |
| `moe_topk` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 512×8 ND contiguous fp32 | atol=1e-5, rtol=1e-4 | passed / passed | 22.018 us；softmax 后 top-2，较小索引 tie-break |
| `pad_routing_map` | MACA C++ / mxcc 1.0.0 (890c70f3aa) | 未记录 | atol=1e-5, rtol=1e-4 | historical_passed / historical_passed | historical 中位数约 10.035–10.573 us（3 节），基线 torch-eager-reference；本地暂存未正式验收 |
| `paged_attention_decode` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | B=8,H=4,D=64,S=128 ND contiguous fp32 | atol=1e-4, rtol=1e-3 | passed / passed | 287.3915 us；每 (batch,head) 64 线程，32 blocks×16 slots，probe 自研 decode |
| `paged_kv_gather` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 512×4×64→4096×4×64 ND contiguous fp32；int32 index[4096] | exact atol=0, rtol=0 | passed / passed | 30.236 us；8 序列×512 slots，32 blocks×16 slots |
| `per_channel_quant_matmul` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 512×512×512 ND contiguous int8→fp32 | atol=0.05, rtol=0.02 | passed / passed | 401.2315 us；int8 matmul + scalar base scale + per-column[512] residual scale（device 内） |
| `per_group_quant_matmul` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 512×512×512 ND contiguous int8→fp32 | atol=0.05, rtol=0.02 | passed / passed | 372.9335 us；2 K-groups 256+256，各带独立 scalar scale |
| `quant_matmul` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 512×512×512 ND contiguous int8→fp32 | atol=0.05, rtol=0.02 | passed / passed | 399.361 us；naive 每线程一输出，int32 累加，scalar deqScale=1/(127*127*8) |
| `rms_norm` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b)；pytorch-eager / PyTorch 2.10.0+metax3.10.2.6 | maca: 2048×4096 fp32；torch: 4×1024×4096 contiguous float16 | maca atol=1e-5, rtol=1e-4；torch relative=0.05 | passed / passed；passed (compile not_applicable) | maca 100.7275 us（每行一 block，eps=1e-6）；torch 659.2758 us |
| `rotary_embedding` | pytorch-eager / PyTorch 2.10.0+metax3.10.2.6；maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | torch: 4×32×1024×128 contiguous float16；maca: 512×8×128 fp32 | torch relative=0.05；maca atol=1e-5, rtol=1e-4 | passed (compile not_applicable) / passed；passed / passed | torch 809.6620 us；maca 23.03 us（half rotate_half，full-width cos/sin 复制两半） |
| `silu_and_mul` | pytorch-eager / PyTorch 2.10.0+metax3.10.2.6；maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | torch: 4×1024×8192 contiguous float16；maca: 2048×8192 fp32→[2048,4096] | torch relative=0.05；maca atol=1e-5, rtol=1e-4 | passed (compile not_applicable) / passed；passed / passed | torch 936.3927 us；maca 98.919 us |
| `softmax` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b)；pytorch-eager / PyTorch 2.10.0+metax3.10.2.6 | maca: 2048×4096 fp32；torch: 4×1024×4096 contiguous float16 | maca atol=1e-5, rtol=1e-4；torch relative=0.05 | passed / passed；passed (compile not_applicable) | maca 149.445 us（每行一 block 256 线程 shared 归约）；torch 74.2860 us |
| `swi_glu` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 4096×8192 ND contiguous fp32→[4096,4096] | atol=1e-5, rtol=1e-4 | passed / passed | 172.711 us；单 kernel 拼接输入 silu(x[:,:D])*x[:,D:] |
| `top_k` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 4096×8192 ND contiguous fp32；k=8,dim=1 | exact atol=0, rtol=0 | passed / passed | 16393.372 us；probe 自研 per-row block top-8（每线程局部 top-8 + 256 线程 merge tree），非 vendor 基准 |
| `vector_add` | pytorch-eager / PyTorch 2.10.0+metax3.10.2.6；maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | torch: 2×4096×4096 contiguous float16；maca: 2048×4096 fp32 | torch relative=0.05；maca atol=1e-5, rtol=1e-5 | passed (compile not_applicable) / passed；passed / passed | torch 152.3905 us；maca 345.844 us（x+1*y） |
| `weight_quant_matmul` | maca-cuda-cpp / MACA 3.10.2.6 (mxcc 1.0.0 a4e493749b) | 512×512×512 ND contiguous int8→fp32；weight [K,N] | atol=1e-3, rtol=1e-3 | passed / passed | 168.548 us；fp32 激活×int8 权重+per-column fp32 scale，反量化在 device 内 |

- 所有探针的编译与正确性状态均为 passed（历史节为 `historical_passed`，pytorch-eager 为 `not_applicable` / `passed`）；容差与参考实现按表内记录，不可跨 dtype 套用。
- 参考类型以各探针 `离线核对` 为准：多数为 CPU float64，`matmul`/`rms_norm`/`softmax`/`vector_add` 等 pytorch-eager 节为同探针内 CPU float32 均值缩放 5% 容差；`cast`、`embedding`、KV cache/ gather 类要求 bit-exact 0 容差；int8 量化类使用各自重建/反量化参考。

## 历史记录与异常边界

- `bf16_gemm`：MACA 2.33.0.12 历史结果，仅测冻结 fixture `M=1024,N=16,K=4096`；historical median **24.474 us**，历史 paired 基线 existing vendor fixture `inc/tmp_use.cuh` **108.995 us**（3 paired trials，每实现每 trial 50 warmups + 100 timed calls）；ingest 不重跑，不能作为当前主线加速比。
- `mla_yarn_rope_q`：4 个 MACA C++ 节均未记录 shape/dtype，historical median 约 **284.34–285.36 us**，基线 `torch-eager-reference`；本地暂存，仅适用原回执配置与输入，未正式验收。
- `pad_routing_map`：3 个 MACA C++ 节均未记录 shape/dtype，historical median 约 **10.035–10.573 us**，基线 `torch-eager-reference`；本地暂存，仅适用原回执配置与输入，未正式验收。

## 相关卡

- [c500-operator-micro-patterns](../optimizations/c500-operator-micro-patterns.md)
- [c500-whole-model-kernel-fusion](../optimizations/c500-whole-model-kernel-fusion.md)
- [gpu-microbenchmark-methodology](gpu-microbenchmark-methodology.md)
- [kernel-test-tolerance-and-data-domain](kernel-test-tolerance-and-data-domain.md)
