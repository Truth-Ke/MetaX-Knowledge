---
type: Optimization
title: 实测驱动的 dispatch 与 split-K 代价模型
description: decode 与 split-K 是 dispatch 问题，合适程序取决于形状而非“小 M 就 split”；用包含 wave 数与归约流量的实测代价模型选择候选并报告选择器 regret，且需在目标芯片重测。
tags:
- task.optimization
- task.validation
- topic.performance
- topic.attention
- topic.operators
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/dispatch-cost-model.md
  locator: wiki/techniques/dispatch-cost-model.md
- key: commit-decode-selector
  role: implementation
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/tileops-metax/60437414d718.md#L1-L30
  locator: sources/commits/tileops-metax/60437414d718.md#L1-L30
- key: commit-varlen-packing
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/tileops-metax/f4b5d3e1e566.md#L1-L30
  locator: sources/commits/tileops-metax/f4b5d3e1e566.md#L1-L30
- key: commit-flashmla-small-bs
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/flashmla/30f7561775f7.md#L1-L30
  locator: sources/commits/flashmla/30f7561775f7.md#L1-L30
- key: tileops-local-decode
  role: reference
  snapshot: practice-tileops-86be53a7
  resource: https://gitee.com/metax-maca/TileOPs-Metax/blob/86be53a72c12b8dedf31edee53683194bd7deaf2/src/tileops/_kernels/attention/gqa/decode.py#L546-L553
  locator: src/tileops/_kernels/attention/gqa/decode.py#L546-L553
- key: sdk-env
  role: constraint
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md#L1-L80
aliases:
- technique-dispatch-cost-model
- dispatch-cost-model
- split-k
- kernel-selection
- roofline
- tile-scheduling
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: dispatch-rule
  kind: doc
  section: 代价模型与选择规则
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - commit-decode-selector
  - sdk-env
  note: 选择器以 q_len/kv_len/batch/GQA group/head_dim/dtype/RoPE/AP 数/掩码为特征，候选含 dense/paged decode、split-KV 与 tile 变体；代价估计含 waves 与 reduce_bytes，并在 shape grid 校准后报告 held-out regret；旧 Wiki 记录 H200 收益与 regret 不自动迁移到 C500/C550。
- id: dispatch-pitfalls
  kind: doc
  section: 证据、反例与边界
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - commit-flashmla-small-bs
  - commit-varlen-packing
  - tileops-local-decode
  note: FlashMLA 30f75617 的 num-splits 启发式与 dispatch 使用不同 block_m（32 vs 16）暴露选择器漂移；大 split 可能输给更大 tile 单 wave；空行需 scale-aware sink 而非 0；更新程序可能回退（记录 bf16 softmax 回归）。本地 TileOPs 86be53a7 decode.py 已有 effective_num_split 按运行时 KV 缩短 split 上限（L546-553），与历史 commit 文件不同。
gaps: []
---
# 实测驱动的 dispatch 与 split-K 代价模型

decode 与 split-K 属于程序选择（dispatch）问题：合适的程序取决于形状，而不是一条“小 M 就 split”规则。应使用包含 wave 数与归约流量的实测代价模型来选择候选，并明确其校准数据来源与适用范围。旧 Wiki 中 H200/SM90 的测量只用于验证模型结构，**不迁移到 C500/C550**。

## 代价模型与选择规则

1. **特征向量**：q 长度、kv 长度、batch、GQA group size、head dim、dtype、RoPE/位置模式、SM/AP 数量、mask 类型。
2. **候选程序**：dense decode、paged decode、split-KV（split 数 `s`）、prefill 及 [technique-wave-filling-tiles](wave-filling-tiles.md) 的 tile 变体。
3. **代价估计**：`waves = grid / (waves_per_ap * APs)`，并加入 `reduce_bytes = splits * partitions * head_dim * dtype`；选择估计 cycle 最小者，而非最大 tile。
4. **校准**：在 shape grid 上实测并拟合，报告 selector regret `(chosen_time - best_time)/best_time`（在 held-out 形状上）。
5. **目标芯片重测**：在 C500/C550 上重新测量后再用于生产 dispatch。

旧 Wiki 记录的历史 anchor（TileOPs `60437414d718` 的 `src/tileops/_kernels/attention/gqa/decode.py:737-745`，见 KernelWiki commit 记录与 old-wiki）：

```python
def _launched_program(self, config: dict, num_split: int) -> tuple[str, dict]:
    if num_split == 1:
        return "no_split", {key: value for key, value in config.items() if key != "num_split"}
    if self.use_ws_rope:
        params = {"block_M": 64, "block_N": config["block_N"], "ctx_splits": num_split}
        return "ws_rope", {**params, "threads": 160}
    return "split", {**config, "num_split": num_split}
```

该片段只展示程序选择面；`config` 背后的调优常数来自 H200/SM90 测量规则（commit 记录明确为 SM90 measurement rule，并提到该提交把 GQADecodeLongContextKernel 的 supported_archs 收窄到 [90]、移除 C500 long-context split）。本地 TileOPs 固定 clone `86be53a7` 的 `decode.py:546-553` 已有不同的 `effective_num_split`（按运行时 `real_seqlen_kv // block_N` 缩短 split 上限），说明历史 commit 行号不适用于当前 clone。

## 证据、反例与边界

**旧 Wiki 记录的 source-reported 证据（带原始 pin/范围）：**
- TileOPs GQADense 单一测量规则（q/kv 长度、batch、GQA、head dim、RoPE、SM 数）在 H200 上把 decode 行从 435 us 降到 133.5 us、434 us 降到 82.6 us；不合 C500 性能结论。
- TileOPs split-K 代价重拟合：selector regret `5.79% -> 0.48%`（manifest）与 `14.18% -> 1.79%`（held-out `m<=8`）。
- TileOPs varlen packing：9% overhead 代价模型与 3.0×/3.6× 报告；commit `f4b5d3e1e566` 记录为 SM90-only packed-warp/workspace 路径，无 C500 gap。
- FlashMLA commit `30f7561775f7`：为 `s_q<32` 增加 16×16/4-wave tile，但 num-splits 启发式在 `s_q` 17..31 仍按 `block_m=32`，而 dispatch 选 16——启发式与 dispatch 不一致，是选择器漂移反例。

**反例/陷阱：**
- 大 `s` 的 split-K 计入 reduce 流量后可能输给单 wave 的大 tile；不要只按 M 大小机械 split。
- 空行需要 scale-aware sink（如 `-1e38 / max(1, scale)`）而非 0，否则 softmax 行出错。
- 新程序不自动更好：旧 Wiki 记录一次 TileOPs 更新使 bf16 Softmax(32768,4096) 回退，规则应按 operand/shape 限定。
- 上述所有历史收益与 regret 都只在原记录环境（H200/SM90）成立；在 C500/C550 上仅能参考方法论，不能引用为本地性能。

**最小记录模板**：

```text
shape: {M,N,K,batch,heads,q_len,kv_len,dtype}
candidates: [{program, block_m, block_n, splits}]
estimated: {waves, reduce_bytes, cycles}
measured: {median_ms, p95_ms}
regret: (chosen - best)/best
```

## 参考与旧链接

- 旧 Wiki 页面：[dispatch-cost-model](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/dispatch-cost-model.md)（`technique-dispatch-cost-model`）
- 相关卡：[technique-split-k](split-k.md)、[technique-wave-filling-tiles](wave-filling-tiles.md)、[pattern-silent-wrong-answer](../runbooks/silent-wrong-answer.md)
- 旧来源：`commit-tileops-metax-60437414d718`、`commit-tileops-metax-f4b5d3e1e566`、`commit-flashmla-30f7561775f7`
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`

## 旧链接保留

- [technique-persistent-kernels](persistent-kernels.md)
- [kernel-dense-gemm](../operators/dense-gemm.md)
- [kernel-flash-attention](../operators/flash-attention.md)
