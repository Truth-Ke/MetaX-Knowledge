---
type: Guide
title: Ascend 910B2 LLM 算子构建与精度探针矩阵（CANN 9.2.0 / PyTorch 2.10.0+cpu / CANNBench 2.1.0）
description: 汇总 84 个 Ascend 910B2 算子的 build-* 历史探针：CANN 9.2.0 ACLNN/自定义算子、CANNBench 2.1.0 快照与 PyTorch 2.10.0+cpu eager 探针，含 shape/dtype、容差、正确性、中位数及 161001/561002/161002、flash_attention preTokens=2147483647 等边界；probe-only 无配对基线，全部 reference_only。
tags:
- task.implementation
- task.validation
- topic.operators
- topic.precision
- topic.tooling
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: b01
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-add-rms-norm-bias.md
  locator: all/ascend-910b2/build-add-rms-norm-bias.md
  role: reference
- key: b02
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-add-rms-norm-dynamic-quant.md
  locator: all/ascend-910b2/build-add-rms-norm-dynamic-quant.md
  role: reference
- key: b03
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-add-rms-norm.md
  locator: all/ascend-910b2/build-add-rms-norm.md
  role: reference
- key: b04
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-aggregate-hidden-grad.md
  locator: all/ascend-910b2/build-aggregate-hidden-grad.md
  role: reference
- key: b05
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-aggregate-hidden.md
  locator: all/ascend-910b2/build-aggregate-hidden.md
  role: reference
- key: b06
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-apply-rotary-pos-emb.md
  locator: all/ascend-910b2/build-apply-rotary-pos-emb.md
  role: reference
- key: b07
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-arg-max.md
  locator: all/ascend-910b2/build-arg-max.md
  role: reference
- key: b08
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-attention-residual.md
  locator: all/ascend-910b2/build-attention-residual.md
  role: reference
- key: b09
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-attention.md
  locator: all/ascend-910b2/build-attention.md
  role: reference
- key: b10
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-cast.md
  locator: all/ascend-910b2/build-cast.md
  role: reference
- key: b11
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-categorical-embedding-bag.md
  locator: all/ascend-910b2/build-categorical-embedding-bag.md
  role: reference
- key: b12
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-compressed-sparse-attention-core.md
  locator: all/ascend-910b2/build-compressed-sparse-attention-core.md
  role: reference
- key: b13
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-conv-2d.md
  locator: all/ascend-910b2/build-conv-2d.md
  role: reference
- key: b14
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-conv-3d-backprop-filter.md
  locator: all/ascend-910b2/build-conv-3d-backprop-filter.md
  role: reference
- key: b15
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-cross-entropy-loss.md
  locator: all/ascend-910b2/build-cross-entropy-loss.md
  role: reference
- key: b16
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-cummin.md
  locator: all/ascend-910b2/build-cummin.md
  role: reference
- key: b17
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-depthwise-conv-2d.md
  locator: all/ascend-910b2/build-depthwise-conv-2d.md
  role: reference
- key: b18
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-dequant-swiglu-quant.md
  locator: all/ascend-910b2/build-dequant-swiglu-quant.md
  role: reference
- key: b19
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-dilation-2d.md
  locator: all/ascend-910b2/build-dilation-2d.md
  role: reference
- key: b20
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-dynamic-mx-quant.md
  locator: all/ascend-910b2/build-dynamic-mx-quant.md
  role: reference
- key: b21
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-dynamic-quant.md
  locator: all/ascend-910b2/build-dynamic-quant.md
  role: reference
- key: b22
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-embedding-hash-table-lookup-or-insert.md
  locator: all/ascend-910b2/build-embedding-hash-table-lookup-or-insert.md
  role: reference
- key: b23
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-embedding.md
  locator: all/ascend-910b2/build-embedding.md
  role: reference
- key: b24
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-engram-gate-fusion.md
  locator: all/ascend-910b2/build-engram-gate-fusion.md
  role: reference
- key: b25
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-exp.md
  locator: all/ascend-910b2/build-exp.md
  role: reference
- key: b26
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-fft-conv.md
  locator: all/ascend-910b2/build-fft-conv.md
  role: reference
- key: b27
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-flash-attention-score-grad-enhance.md
  locator: all/ascend-910b2/build-flash-attention-score-grad-enhance.md
  role: reference
- key: b28
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-flash-attention.md
  locator: all/ascend-910b2/build-flash-attention.md
  role: reference
- key: b29
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-fused-causal-conv1d.md
  locator: all/ascend-910b2/build-fused-causal-conv1d.md
  role: reference
- key: b30
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-gather.md
  locator: all/ascend-910b2/build-gather.md
  role: reference
- key: b31
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-gcd.md
  locator: all/ascend-910b2/build-gcd.md
  role: reference
- key: b32
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-gelu-and-mul.md
  locator: all/ascend-910b2/build-gelu-and-mul.md
  role: reference
- key: b33
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-gelu.md
  locator: all/ascend-910b2/build-gelu.md
  role: reference
- key: b34
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-gqa.md
  locator: all/ascend-910b2/build-gqa.md
  role: reference
- key: b35
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-grid-sampler-3d.md
  locator: all/ascend-910b2/build-grid-sampler-3d.md
  role: reference
- key: b36
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-grouped-matmul-swiglu-quant.md
  locator: all/ascend-910b2/build-grouped-matmul-swiglu-quant.md
  role: reference
- key: b37
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-grouped-matmul.md
  locator: all/ascend-910b2/build-grouped-matmul.md
  role: reference
- key: b38
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-image-resize-normalize.md
  locator: all/ascend-910b2/build-image-resize-normalize.md
  role: reference
- key: b39
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-kimi-delta-attention.md
  locator: all/ascend-910b2/build-kimi-delta-attention.md
  role: reference
- key: b40
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-kv-cache-append-repeat.md
  locator: all/ascend-910b2/build-kv-cache-append-repeat.md
  role: reference
- key: b41
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-kv-cache-append.md
  locator: all/ascend-910b2/build-kv-cache-append.md
  role: reference
- key: b42
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-kv-cache-block-table.md
  locator: all/ascend-910b2/build-kv-cache-block-table.md
  role: reference
- key: b43
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-lact-ttt-chunk.md
  locator: all/ascend-910b2/build-lact-ttt-chunk.md
  role: reference
- key: b44
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-layernorm.md
  locator: all/ascend-910b2/build-layernorm.md
  role: reference
- key: b45
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-linear-cross-entropy.md
  locator: all/ascend-910b2/build-linear-cross-entropy.md
  role: reference
- key: b46
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-lstm.md
  locator: all/ascend-910b2/build-lstm.md
  role: reference
- key: b47
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-masked-softmax.md
  locator: all/ascend-910b2/build-masked-softmax.md
  role: reference
- key: b48
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-matmul.md
  locator: all/ascend-910b2/build-matmul.md
  role: reference
- key: b49
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-mhc-post-grad.md
  locator: all/ascend-910b2/build-mhc-post-grad.md
  role: reference
- key: b50
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-mhc-sinkhorn.md
  locator: all/ascend-910b2/build-mhc-sinkhorn.md
  role: reference
- key: b51
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-mla-prolog.md
  locator: all/ascend-910b2/build-mla-prolog.md
  role: reference
- key: b52
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-mla.md
  locator: all/ascend-910b2/build-mla.md
  role: reference
- key: b53
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-moe-gating-top-k-softmax.md
  locator: all/ascend-910b2/build-moe-gating-top-k-softmax.md
  role: reference
- key: b54
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-moe-grouped-gemm-ragged.md
  locator: all/ascend-910b2/build-moe-grouped-gemm-ragged.md
  role: reference
- key: b55
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-moe-grouped-gemm.md
  locator: all/ascend-910b2/build-moe-grouped-gemm.md
  role: reference
- key: b56
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-moe-re-routing.md
  locator: all/ascend-910b2/build-moe-re-routing.md
  role: reference
- key: b57
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-moe-topk.md
  locator: all/ascend-910b2/build-moe-topk.md
  role: reference
- key: b58
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-nms.md
  locator: all/ascend-910b2/build-nms.md
  role: reference
- key: b59
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-paged-attention-decode.md
  locator: all/ascend-910b2/build-paged-attention-decode.md
  role: reference
- key: b60
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-paged-kv-gather.md
  locator: all/ascend-910b2/build-paged-kv-gather.md
  role: reference
- key: b61
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-per-channel-quant-matmul.md
  locator: all/ascend-910b2/build-per-channel-quant-matmul.md
  role: reference
- key: b62
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-per-group-quant-matmul.md
  locator: all/ascend-910b2/build-per-group-quant-matmul.md
  role: reference
- key: b63
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-q4-0-dequant-matmul.md
  locator: all/ascend-910b2/build-q4-0-dequant-matmul.md
  role: reference
- key: b64
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-quant-matmul.md
  locator: all/ascend-910b2/build-quant-matmul.md
  role: reference
- key: b65
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-rms-norm.md
  locator: all/ascend-910b2/build-rms-norm.md
  role: reference
- key: b66
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-roi-align.md
  locator: all/ascend-910b2/build-roi-align.md
  role: reference
- key: b67
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-rotary-embedding.md
  locator: all/ascend-910b2/build-rotary-embedding.md
  role: reference
- key: b68
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-scatter-block-update.md
  locator: all/ascend-910b2/build-scatter-block-update.md
  role: reference
- key: b69
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-scatter.md
  locator: all/ascend-910b2/build-scatter.md
  role: reference
- key: b70
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-selective-scan.md
  locator: all/ascend-910b2/build-selective-scan.md
  role: reference
- key: b71
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-silu-and-mul.md
  locator: all/ascend-910b2/build-silu-and-mul.md
  role: reference
- key: b72
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-softmax.md
  locator: all/ascend-910b2/build-softmax.md
  role: reference
- key: b73
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-sparse-flash-attention.md
  locator: all/ascend-910b2/build-sparse-flash-attention.md
  role: reference
- key: b74
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-sparse-lightning-indexer-grad-kl-loss-enhance.md
  locator: all/ascend-910b2/build-sparse-lightning-indexer-grad-kl-loss-enhance.md
  role: reference
- key: b75
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-strided-slice.md
  locator: all/ascend-910b2/build-strided-slice.md
  role: reference
- key: b76
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-swi-glu.md
  locator: all/ascend-910b2/build-swi-glu.md
  role: reference
- key: b77
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-tensor-program-vm.md
  locator: all/ascend-910b2/build-tensor-program-vm.md
  role: reference
- key: b78
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-top-k.md
  locator: all/ascend-910b2/build-top-k.md
  role: reference
- key: b79
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-transpose.md
  locator: all/ascend-910b2/build-transpose.md
  role: reference
- key: b80
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-unique.md
  locator: all/ascend-910b2/build-unique.md
  role: reference
- key: b81
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-unsorted-segment-sum.md
  locator: all/ascend-910b2/build-unsorted-segment-sum.md
  role: reference
- key: b82
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-vector-add.md
  locator: all/ascend-910b2/build-vector-add.md
  role: reference
- key: b83
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-weight-quant-batch-matmul.md
  locator: all/ascend-910b2/build-weight-quant-batch-matmul.md
  role: reference
- key: b84
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/build-weight-quant-matmul.md
  locator: all/ascend-910b2/build-weight-quant-matmul.md
  role: reference
platforms:
- ascend-910b2
vendor: ascend
hardware_binding: vendor_specific
aliases:
- Ascend 910B2
- 910B2
- 昇腾
- CANN 9.2.0
- CANNBench 2.1.0
- aclnn
- 算子构建探针
- build probes
- add_rms_norm_bias
- flash_attention
- mla_prolog
- quant_matmul
claims:
- id: build-probe-toolchain-boundary
  kind: doc
  section: 探针工具链与判定边界
  scope:
    platforms:
    - ascend-910b2
    vendor: ascend
  evidence:
  - b01
  - b03
  - b28
  - b48
  - b02
  - b25
  note: 84 个算子探针覆盖 aclnn-cpp/aclnn-custom-with-fallback（CANN 9.2.0，2026-12-15；5 warmups+20 iterations，execute+stream synchronize 计时，executor/workspace 计时外准备，不含 op-plan/workspace 分配）、pytorch-eager（PyTorch 2.10.0+cpu，2026-12-12T05:20:43Z；10 warmups+30 iterations，backend synchronize，rel=0.05 CPU float32 参考）与 cannbench 2.1.0 snapshot（historical_passed/not_run、容差 null、计时缺失）。41 个实测文件镜像 sha256:4b1568985d4579a6b08967701d380491deeb6dd0748b623bdaeaefa65351855b。probe-only：无配对基线不推算加速比，threshold 仅 screening。
- id: build-probe-aclnn-matrix
  kind: doc
  section: 84 算子构建与精度探针矩阵
  scope:
    platforms:
    - ascend-910b2
    vendor: ascend
  evidence:
  - b01
  - b03
  - b09
  - b10
  - b21
  - b23
  - b28
  - b32
  - b33
  - b34
  - b37
  - b40
  - b41
  - b42
  - b44
  - b47
  - b48
  - b51
  - b52
  - b54
  - b55
  - b57
  - b59
  - b60
  - b61
  - b62
  - b64
  - b65
  - b67
  - b71
  - b72
  - b76
  - b78
  - b82
  - b84
  note: 35 个含 ACLNN/自定义记录的算子（34 aclnn-cpp + 1 aclnn-custom-with-fallback）编译/正确性均 passed（custom 编译 not_applicable）；精确 shape/dtype、容差与中位数见矩阵表；多数为多调用组合而非融合 kernel。
- id: build-probe-cannbench-and-eager-matrix
  kind: doc
  section: 84 算子构建与精度探针矩阵
  scope:
    platforms:
    - ascend-910b2
    vendor: ascend
  evidence:
  - b02
  - b04
  - b05
  - b06
  - b07
  - b08
  - b11
  - b12
  - b13
  - b14
  - b15
  - b16
  - b17
  - b18
  - b19
  - b20
  - b22
  - b24
  - b25
  - b26
  - b27
  - b29
  - b30
  - b31
  - b35
  - b36
  - b38
  - b39
  - b43
  - b45
  - b46
  - b49
  - b50
  - b53
  - b56
  - b58
  - b63
  - b66
  - b68
  - b69
  - b70
  - b73
  - b74
  - b75
  - b77
  - b79
  - b80
  - b81
  - b83
  note: 其余 49 个只含 CANNBench 2.1.0 快照记录的算子保留 level 与 snapshot status，不能确认本轮准确率；6 个 pytorch-eager 记录（matmul/rms_norm/rotary_embedding/silu_and_mul/softmax/vector_add）见相关行且无配对基线。
- id: build-probe-anomalies-and-boundaries
  kind: doc
  section: 关键异常、组合与非融合边界
  scope:
    platforms:
    - ascend-910b2
    vendor: ascend
  evidence:
  - b01
  - b28
  - b21
  - b64
  - b55
  - b51
  - b52
  - b59
  - b04
  - b07
  - b08
  - b29
  - b36
  - b72
  - b79
  - b61
  - b48
  note: 关键异常：add_rms_norm_bias 缺 ASCEND_CUSTOM_OPP_PATH 报 161001、gamma rank3 报 561002、fallback 为 npu_add_rms_norm+beta add（bf16 基线 127.760 us）；flash_attention sparseMode=0 时 preTokens/nextTokens 必须为 2147483647，传 0 对 i>=128 行错误；dynamic_quant scale 必须 1D [rows]（2D 报 161002）；quant_matmul 仅 fp16 输出且弃用；moe_grouped_gemm 弃用→GroupedMatmulV5；mla_prolog/mla/paged_attention_decode 为 9/48/192 组合；快照异常含 aggregate_hidden_grad cases 11/17/19 失败、arg_max case3 失败、attention_residual 先前失败、fused_causal_conv1d CCU error、grouped_matmul_swiglu_quant pointer cast 编译失败、softmax case13 UB overflow、transpose 零拷贝。
- id: build-probe-history-boundary
  kind: doc
  section: 历史边界与复测条件
  scope:
    platforms:
    - ascend-910b2
    vendor: ascend
  evidence:
  - b01
  - b28
  - b48
  - b65
  - b72
  note: 以上为 reference_only 历史探针；historical_passed/not_run 不等于当前目标机验收，无配对基线不推算加速比；复测需固定 CANN 9.2.0、PyTorch 2.10.0+cpu、CANNBench 2.1.0、镜像 SHA-256 与计时边界。
gaps:
- 84 篇来源均为固定快照 47faf9358036fd01524cb544ad00fd7fec2eb6c1 的 reference_only 历史探针，未在当前 910B2/CANN 9.2.0 目标机复验。
- 60 个 CANNBench 2.1.0 快照只有 level 与 snapshot status，计时缺失、容差 null，不能据此判断准确率或性能。
- 无配对基线不推算加速比；多数 ACLNN 探针为多调用组合，计时含 launch/同步开销；threshold 仅 screening。
---
# Ascend 910B2 LLM 算子构建与精度探针矩阵（CANN 9.2.0 / PyTorch 2.10.0+cpu / CANNBench 2.1.0 历史参考）

本卡汇总 84 篇 `build-*.md` 历史探针，覆盖 84 个 Ascend 910B2 算子（35 个含 ACLNN/自定义记录、60 个 CANNBench 快照记录、6 个 PyTorch eager 记录）。全部来自固定提交 `47faf9358036fd01524cb544ad00fd7fec2eb6c1`，为 `reference_only` 历史探针，不是实时观测或端到端服务结论。

## 探针工具链与判定边界

- **aclnn-cpp / aclnn-custom-with-fallback**：CANN 9.2.0，2026-12-15（02:54:40Z 2、07:35:05Z 18、07:35:16Z 11、07:37:51Z 4 条）；5 warmups + 20 timed iterations，execute + stream synchronize 计时，executor/workspace 计时外准备，不含 op-plan/workspace 分配（`add_rms_norm_bias` fallback 的 beta add 在计时内）。
- **pytorch-eager**：PyTorch 2.10.0+cpu，2026-12-12T05:20:43Z；10 warmups + 30 iterations，backend synchronize；容差为同探针 CPU float32 参考 mean-scaled `rel=0.05`；是 eager PyTorch 原语，不是厂商融合 kernel。
- **cannbench 2.1.0 snapshot**：`python` 57、`unknown` 2（exp、lact_ttt_chunk）、`ascendc` 1（selective_scan）；仅保留 level 与 snapshot status，计时 not_run/缺失、容差 null，historical 表示引用旧结果。
- **镜像与探针边界**：41 个实测文件均标注镜像 `sha256:4b1568985d4579a6b08967701d380491deeb6dd0748b623bdaeaefa65351855b`；快照记录未记镜像。**严格 probe-only：无配对基线时不能推算加速比；probe threshold 仅 screening，正式验收用冻结 gate；多数 ACLNN 路径为多调用组合，不是融合库性能或端到端服务收益。**

## 84 算子构建与精度探针矩阵

行格式 `后端:输入|编译/正确性|容差|中位数(μs)`；`a`=aclnn、`ac`=aclnn-custom、`e`=eager、`cb`=CANNBench 2.1.0、`asc`/`unk`=ascendc/unknown；容差 `atol/rtol`（e 为 `rel`）；`P/P`=passed/passed，`n/a`=not_applicable，`—`=未记录。

| 算子 | 后端、输入、状态与观测 |
|---|---|
| `add_rms_norm_bias` | ac:512x4096, 8x4096 (rank-3 gamma rejection)/bf16, fp32, fp16 (fallback)|n/a/P|0.01/0.02|34.04 |
| `add_rms_norm_dynamic_quant` | cb:L3 verified_selected_20pass_mean_above_frozen_target |
| `add_rms_norm` | a:512x4096/fp32, bf16|P/P|0.01/0.02|31.04 |
| `aggregate_hidden_grad` | cb:L3 v2_smoke_failedcases11_17_19PASS_fullcheckqueued_screenbelowtarget |
| `aggregate_hidden` | cb:L3 all20_candidate_and_explicit_FP32_baseline_accuracy_PASS_not_literal_comparison |
| `apply_rotary_pos_emb` | cb:L2 verified_selected_20pass_mean_above_frozen_target |
| `arg_max` | cb:L2 v7_full20_accuracy_case3_FAILED_despite_smoke_pass_reviewing |
| `attention_residual` | cb:L4 candidate_exists_prior_correctness_failures |
| `attention` | a:S=256,H=4,D=64/fp32|P/P|0.0001/0.001|69.805 |
| `cast` | a:4096x4096/fp32->bf16|P/P|0.0/0.0|36.01 |
| `categorical_embedding_bag` | cb:L3 v2_device_accuracy20PASS_performance_screen_queued |
| `compressed_sparse_attention_core` | cb:L5 verified_selected_20pass_mean_above_frozen_target |
| `conv_2d` | cb:L3 v2_device_smoke3PASS |
| `conv_3d_backprop_filter` | cb:L3 v1_CPU_PASS_device_smokequeued |
| `cross_entropy_loss` | cb:L2 v3_accuracy20PASS_screenbelowtarget_v4_native_F32_shift_smokequeued |
| `cummin` | cb:L2 v2 all20 device precision PASS; performance pending |
| `depthwise_conv_2d` | cb:L3 v1_CPU_PASS_device_smokequeued |
| `dequant_swiglu_quant` | cb:L3 verified_selected_20pass_mean_above_frozen_target |
| `dilation_2d` | cb:L3 v3_structured_index_CPU_PASS_device6_8_15_smokequeued |
| `dynamic_mx_quant` | cb:L4 verified_selected_20pass_mean_above_frozen_target |
| `dynamic_quant` | a:4096x4096/fp16->int8|P/P|0.05/0.01|60.59 ; cb:L2 verified_selected_20pass_mean_above_frozen_target |
| `embedding_hash_table_lookup_or_insert` | cb:L3 v1_CPU_PASS_device_smokequeued |
| `embedding` | a:8192x4096/fp32|P/P|0.0/0.0|37.29 |
| `engram_gate_fusion` | cb:L3 candidate_exists_not_final_verified |
| `exp` | unk:L1 verified_selected_20pass_mean_above_frozen_target |
| `fft_conv` | cb:L4 guarded_v2_public20_accuracy_freshperf_independentCSV_PASS_mean10.01140966_above3.74429728 |
| `flash_attention_score_grad_enhance` | cb:L4 reviewed_device_smoke3PASS_v2_fullcheck_and_screenqueued_alternativebaseline_disclosed |
| `flash_attention` | a:BNSD 1x8x256x64/fp16|P/P|0.01/0.02|40.23 |
| `fused_causal_conv1d` | cb:L4 v4_device_CCU_error_v5_repair_inprogress |
| `gather` | cb:L2 verified20precision_fresh20pairs_independent40CSV_mean2.6421413626 |
| `gcd` | cb:L2 v2_device_accuracy20PASS_screenbelowtarget |
| `gelu_and_mul` | a:4096x4096/fp32|P/P|1e-05/0.0001|249.105 |
| `gelu` | a:1024x1024/fp32|P/P|1e-05/0.0001|24.115 |
| `gqa` | cb:L4 verified_selected_20pass_mean_above_frozen_target ; a:S=256,H=8,D=64/fp32|P/P|0.0001/0.001|125.65 |
| `grid_sampler_3d` | cb:L2 candidate_exists_not_final_verified |
| `grouped_matmul_swiglu_quant` | cb:L4 v7_full20PASS_slow_v9_pointer_cast_compilefail_v10_inprogress |
| `grouped_matmul` | a:4x128x512x512/fp32|P/P|0.001/0.001|36.61 ; cb:L3 verified20precision_fresh20pairs_independent40CSV_mean4.2647708091 |
| `image_resize_normalize` | cb:L2 verified_selected_20pass_mean_above_frozen_target |
| `kimi_delta_attention` | cb:L5 verified_selected_20pass_mean_above_frozen_target |
| `kv_cache_append_repeat` | a:2048x128/fp32|P/P|0.0/0.0|98.64 |
| `kv_cache_append` | cb:L3 v2_device_smoke3pass_no_scatter_reduce_cpu_fallback_performance_pending ; a:4096x128/fp32|P/P|0.0/0.0|44.295 |
| `kv_cache_block_table` | a:1024x128/fp32|P/P|0.0/0.0|42.44 |
| `lact_ttt_chunk` | unk:L5 verified_selected_20pass_mean_above_frozen_target |
| `layernorm` | a:2048x4096/fp32|P/P|1e-05/0.0001|86.565 |
| `linear_cross_entropy` | cb:L4 candidate_exists_not_final_verified |
| `lstm` | cb:L4 v6_device_accuracy20PASS_fresh_screen_queued_alternative_projected_baseline_disclosed |
| `masked_softmax` | a:2048x4096/fp32|P/P|1e-05/0.0001|83.97 |
| `matmul` | a:512x512x512/fp32|P/P|0.001/0.001|23.25 ; e:2048x2048/float16|n/a/P|rel=0.05|118.51033195853233 |
| `mhc_post_grad` | cb:L3 not_implemented_locally |
| `mhc_sinkhorn` | cb:L3 verified_selected_20pass_mean_above_frozen_target |
| `mla_prolog` | cb:L4 v2_device_smoke4PASS_v3_generic_fallback_repair_fullcheck_queued ; a:T=128,H=1024,q_lora=512,kv_lora=256,rope=32,heads=8,nope=64/fp32|P/P|0.001/0.001|90.965 |
| `mla` | cb:L4 verified_selected_20pass_mean_above_frozen_target ; a:S=256,H=8,L=128,R=32/fp32|P/P|0.0001/0.001|189.99 |
| `moe_gating_top_k_softmax` | cb:L3 public20_accuracy_perf_official_indices_csv_verified_mean2.23370_above2.17355_margin2.77percent |
| `moe_grouped_gemm_ragged` | a:8 groups/fp16|P/P|0.05/0.02|36.515 |
| `moe_grouped_gemm` | a:8 groups/fp16|P/P|0.05/0.02|28.95 |
| `moe_re_routing` | cb:L3 candidate_accuracy20pass_literal_cpu_factory_adapter_screen_pending |
| `moe_topk` | a:512x8/fp32|P/P|1e-05/0.0001|113.605 |
| `nms` | cb:L3 v4_smoke3pass_perf_below_target_v5_pending |
| `paged_attention_decode` | a:B=8,H=4,D=64,S=128/fp32|P/P|0.0001/0.001|1168.2 |
| `paged_kv_gather` | a:512x4x64->4096x4x64/fp32|P/P|0.0/0.0|26.565 |
| `per_channel_quant_matmul` | a:512x512x512/int8->fp32|P/P|0.05/0.02|31.675 |
| `per_group_quant_matmul` | a:512x512x512/int8->fp16|P/P|0.05/0.02|31.99 |
| `q4_0_dequant_matmul` | cb:L3 all20_accuracy_freshperf_independentCSV_PASS_mean24.298648_above3.590878 |
| `quant_matmul` | cb:L3 all20_accuracy_freshperf_independentCSV_PASS_mean3.72569346_above2.13819 ; a:512x512x512/int8->fp16|P/P|0.05/0.02|23.555 |
| `rms_norm` | e:4x1024x4096/float16|n/a/P|rel=0.05|384.3400627374649 ; cb:L2 verified_selected_20pass_mean_above_frozen_target ; a:2048x4096/fp32|P/P|1e-05/0.0001|51.335 |
| `roi_align` | cb:L3 verified_selected_20pass_mean_above_frozen_target |
| `rotary_embedding` | e:4x32x1024x128/float16|n/a/P|rel=0.05|463.609816506505 ; a:512x8x128/fp32|P/P|1e-05/0.0001|19.23 |
| `scatter_block_update` | cb:L3 v2_device_smoke3pass_no_scatter_reduce_cpu_fallback_performance_pending |
| `scatter` | cb:L2 verified_selected_20pass_mean_above_frozen_target |
| `selective_scan` | asc:L4 verified_selected_20pass_mean_above_frozen_target |
| `silu_and_mul` | e:4x1024x8192/float16|n/a/P|rel=0.05|977.9252577573061 ; a:2048x8192/fp32|P/P|1e-05/0.0001|49.23 |
| `softmax` | a:2048x4096/fp32|P/P|1e-05/0.0001|65.5 ; cb:L2 v3_cases1to12PASS_case13_UBoverflow_v4_inprogress ; e:4x1024x4096/float16|n/a/P|rel=0.05|142.32494868338108 |
| `sparse_flash_attention` | cb:L4 verified_selected_20pass_mean_above_frozen_target |
| `sparse_lightning_indexer_grad_kl_loss_enhance` | cb:L5 verified_selected_20pass_mean_above_frozen_target |
| `strided_slice` | cb:L3 v1_integer_gather_compiler_unsupported_v2_native_integer_fallback_fullcheck_queued |
| `swi_glu` | a:4096x8192/fp32|P/P|1e-05/0.0001|131.705 ; cb:L1 verified_selected_20pass_mean_above_frozen_target |
| `tensor_program_vm` | cb:L5 verified_selected_20pass_mean_above_frozen_target |
| `top_k` | a:4096x8192/fp32|P/P|0.0/0.0|1195.625 ; cb:L3 v1_CPU_and_independent_review_PASS_device_smoke_queued |
| `transpose` | cb:L3 literal_device_probe_no_device_copies_rejected_5steps_zero_copies_no_ratio_claim |
| `unique` | cb:L3 VERIFIED20/20 precision + fresh paired rawCSV; mean1.6287156290699334 |
| `unsorted_segment_sum` | cb:L2 candidate_exists_not_final_verified |
| `vector_add` | e:2x4096x4096/float16|n/a/P|rel=0.05|131.1199739575386 ; a:2048x4096/fp32|P/P|1e-05/1e-05|34.835 |
| `weight_quant_batch_matmul` | cb:L3 verified_selected_20pass_mean_above_frozen_target |
| `weight_quant_matmul` | a:512x512x512/int8->fp32|P/P|0.001/0.001|30.675 |

## 关键异常、组合与非融合边界

- **`add_rms_norm_bias`**：缺 `ASCEND_CUSTOM_OPP_PATH` 报 161001；rank-3 gamma 对 rank-2 x 被 tiling 以 561002 拒绝（fallback 也拒绝 gamma rank > x rank）。fallback = `torch_npu.npu_add_rms_norm` + 独立 beta add（非单融合 kernel，beta add 计入计时）；bf16 基线中位 127.760 us；正确 9/9；筛选界 bf16 0.02/0.01、fp16 5e-3/2e-3、fp32 1e-4/1e-5。
- **`flash_attention`（CANN 9.2.0）**：`aclnnFlashAttentionScore` BNSD `[1,8,256,64]` fp16，scale=0.125，显式 bool causal mask `[1,1,256,256]`（上三角 1=masked），`sparseMode=0, innerPrecise=1`；**`sparseMode=0` 时 `preTokens`/`nextTokens` 必须为 2147483647，传 0 在该构建中对 `i>=128` 行给出错误结果**；`softmax_max`/`softmax_sum` 输出 `[1,8,256,8]` fp32 且未比较数值。
- **精确与量化边界**：`cast`（36.01 us）与 `embedding`（37.29 us）按 bit-exact 0 容差比较；`dynamic_quant` scale 必须 1D `[rows]`，2D `[rows,1]` 被拒 161002，重建界 `max(1.5*step, 0.05)`、`step=row_absmax/127`；`quant_matmul` 仅接受 fp16 输出并弃用（→QuantMatmulV5），`deqScale=1/(127*127*8)`、最大误差 0.001593；`kv_cache_append_repeat` 源行 host 预生成不计时。
- **组合调用（非融合）**：`attention` 16 次（每头 4×4，mask −10000）、`gqa` 32（group=4）、`mla` 48（Q 预缩放 1/sqrt(160)，非完整 MLA 投影）、`mla_prolog` 9（非厂商融合 `aclnnMlaProlog`）、`paged_attention_decode` 192（32 blocks×16 slots）、`grouped_matmul` 4 次 `aclnnMm` host 循环、`moe_grouped_gemm`/`ragged` 单次 `aclnnGroupedMatmul`（ragged token {96,64,32,16,80,48,112,64} 和 512；弃用→GroupedMatmulV5）、`per_channel_quant_matmul` 3（最大误差 0.002161）、`per_group_quant_matmul` 3（K 256+256）、`weight_quant_matmul` 3（Cast+MUL+Mm，权重 host 预转置 `[K,N]`）、`masked_softmax` 2（mask −100）、`gelu_and_mul` 2（精确 erf）、`silu_and_mul`/`swi_glu`=`aclnnSwiGlu dim=-1`、`rotary_embedding` mode=0、`moe_topk` 2（int64 精确）、`top_k` k=8/largest/sorted（精确）、`layernorm` eps=1e-5/normalizedShape=[4096]。
- **快照异常与未达目标**：`aggregate_hidden_grad` v2 smoke cases 11/17/19 失败且 screen below target；`arg_max` v7 全 20 例 case 3 失败；`attention_residual` 先前正确性失败；`fused_causal_conv1d` v4 设备 CCU error；`grouped_matmul_swiglu_quant` v7 全 20 通过但慢、v9 pointer cast 编译失败；`softmax` case 13 UB overflow；`transpose` literal device probe 零设备拷贝、无比率结论；`mhc_post_grad` not_implemented_locally；`strided_slice` v1 整数 gather 编译不支持；`exp`/`lact_ttt_chunk` 后端 unknown；`fft_conv`/`unique` 仅独立 CSV 均值快照。
- **PyTorch eager**：`matmul` 30 采样 116.83/118.51/125.92 us，最大误差 0.06265259，结果 SHA-256 `6f23a79098a77d8b8285d1625937289e09e3f0b79c8ab9bd8fa952a779ec1da4`；其余 5 项中位数见表，均相对 CPU float32 参考 `rel=0.05`，无配对基线。

## 历史边界与复测条件

- 84 篇来源均为 `reference_only` 历史探针，仅用于确定复测输入、工具链与精度边界；`historical_passed`/`not_run` 不等于当前目标机验收。
- 无配对基线不推算加速比；组合路径延迟不是融合算子性能；threshold 仅 screening，验收用冻结 gate；复测前固定 CANN 9.2.0、PyTorch 2.10.0+cpu、CANNBench 2.1.0、镜像 SHA-256 与计时边界。
