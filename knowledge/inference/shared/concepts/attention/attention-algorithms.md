---
type: Concept
title: Attention Algorithms
description: 注意力算法：online softmax 递推与 LSE 合并推导、decode 访存下界与 split-KV 部分输出权衡；SGLang v0522 Triton extend/decode 分块、split 计数与 merge_state 源码定位。
tags:
- task.design
- topic.attention
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-extend
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/extend_attention.py#L925-L960
  locator: python/sglang/kernels/ops/attention/extend_attention.py#L925-L960
  role: primary
- key: sglang-decode
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/decode_attention.py#L1050-L1180
  locator: python/sglang/kernels/ops/attention/decode_attention.py#L1050-L1180
  role: primary
- key: sglang-mla-splits
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/decode_attention.py#L144-L230
  locator: python/sglang/kernels/ops/attention/decode_attention.py#L144-L230
  role: primary
- key: sglang-metadata
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/metadata.py#L12-L75
  locator: python/sglang/kernels/ops/attention/metadata.py#L12-L75
  role: primary
- key: sglang-merge
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/merge_state.py#L1-L48
  locator: python/sglang/srt/layers/attention/merge_state.py#L1-L48
  role: primary
- key: sglang-fi-split
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/flashinfer_backend.py#L426-L440
  locator: python/sglang/srt/layers/attention/flashinfer_backend.py#L426-L440
  role: primary
- key: sglang-graph-variants
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/graph_variants.py#L1-L55
  locator: python/sglang/srt/layers/attention/graph_variants.py#L1-L55
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/attention.py
  role: evidence
  locator: attention_algorithms
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/attention/attention-algorithms.md
  locator: knowledge/generic/mechanisms/attention/attention-algorithms.md
  role: reference
aliases:
- mechanism.attention.algorithms
- online softmax
- FlashAttention
- FlashDecoding
- split-KV
- cascade attention
- paged attention
- LSE merge
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: attn-algo-online-softmax
  kind: doc
  section: 第一性原理与公式推导
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: attention_algorithms
  note: online softmax 递推、LSE 合并与 split-KV 部分输出代价推导；数值算例由脚本断言。
- id: attn-algo-sglang-split
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-extend
  - sglang-decode
  - sglang-mla-splits
  - sglang-metadata
  locator: extend_attention.py:925-960; decode_attention.py:144-230,1050-1180; metadata.py:12-75
  note: Triton extend/decode 为 paged/变长与 split-KV 两阶段实现，split 计数按长度/设备推导。
- id: attn-algo-sglang-merge
  kind: code
  section: 失效模式与反例
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-merge
  - sglang-fi-split
  - sglang-graph-variants
  - derivation
  locator: merge_state.py:1-50; flashinfer_backend.py:426-440; graph_variants.py:1-55
  note: 合并按 dtype/head dim 门控并可回退 Triton；图路径可禁 split；稀疏图变体按 index_topk 选择。
---
## 问题与边界

注意力算法既要在 prefill 长查询、增长 KV 下避免物化完整 score 矩阵，又要在 decode 单行查询、长上下文下让足够多 SM 并行读取 KV，并能在 split-KV、级联注意力或上下文并行后正确合并部分结果。本卡给出 online softmax/LSE 合并推导、分块 I/O 与 split 代价模型，并定位 SGLang v0522 的 Triton 回退与 merge_state 实现；不声明具体设备吞吐。

## 第一性原理与公式推导

对 query tile \(Q\in\mathbb{R}^{B_q\times d}\) 与 key/value tile \(K,V\in\mathbb{R}^{B_k\times d}\)，在线 softmax 逐块更新：

\[
S=QK^\top\cdot scale,\quad m_{new}=\max(m_{old},\mathrm{rowmax}(S))
\]
\[
P=\exp(S-m_{new}),\quad \ell_{new}=\ell_{old}e^{m_{old}-m_{new}}+\mathrm{rowsum}(P)
\]
\[
O_{new}=\frac{O_{old}\ell_{old}e^{m_{old}-m_{new}}+PV}{\ell_{new}}
\]

不变量：\(m\) 是当前已见键的最大 logit，\(\ell\) 是相对 \(m\) 的指数和，\(O\) 是归一化输出。分块只要求保留 \((O,m,\ell)\) 状态，中间不写完整 \(B_q\times L\) score 矩阵，因此 HBM 读写量从 \(O(B_q L)\) 降为 \(O(B_q d)\) 加输出。

**Split-KV 合并**：把 KV 范围切成 \(S\) 块并行计算得到 \((O_s,m_s,\ell_s)\)，按下式合并（等价于上文两块递推）：

\[
M=\max_s m_s,\quad \ell=\sum_s \ell_s e^{m_s-M},\quad O=\frac{\sum_s O_s\ell_s e^{m_s-M}}{\ell}
\]

合并部分状态内存约为 \(O(S\cdot n_h\cdot d)\)（每 query 行/批），远小于重读 KV，但随 \(S\) 与头数线性增长；split 过大会受部分缓冲与二次归约限制。**decode 访存下界**：每步读取 KV 字节约 \(2L n_{kv} d b\) 乘上下文长度，算术强度随 \(n_{kv}\) 增大而下降；GQA/MLA 通过缩小 \(n_{kv}\) 或压缩 KV 维度直接降低读取项。

## 数值算例

- 在线递推核验：logits `[1,2,3,4]`、value 二维向量，两块流式合并结果与一次性 softmax 加权结果在 \(10^{-12}\) 内一致。
- GQA-8、\(d=128\)、\(L=32\)、bf16、上下文 32768、\(n_h=32\)：每 token 每层 KV 字节 \(2\times8\times128\times2=4096\) B；整步读取 \(4096\times32\times32768=4\) GiB，假设 2 TB/s 需约 2.147 ms。拆 \(S=8\) 后每 split 读 512 MiB；每层部分输出 \(S\cdot n_h\cdot d\cdot b=65536\) B=64 KiB，仅占该层 KV 读取的 0.0488%，但跨层累计为 2 MiB。split 换来并行度，代价主要是部分缓冲占用与 merge 归约，而非读字节。
- 分块 I/O：\(B_q=128,d=64,B_k=64\) 时 Q/K/V tile 可驻留 SRAM，写回仅 \(O(B_q d)\) 与 \((m,\ell)\)；若物化完整 score，则 HBM 流量随上下文线性增长。

以上由 `attention.py::attention_algorithms` 断言核对。

## 机制与实现要点

- **阶段决定几何**：prefill/extend 使用多行 query tile 与变长/paged KV；decode 使用少量 query 行并对 KV 维切分，再由第二阶段归并。
- **split 数量由设备/长度决定**：split 随序列长度增长以填满并行资源，但受图捕获上限、确定性约束与部分缓冲上限控制；图重放需固定 split 或禁用图内 split。
- **合并函数有硬件/精度门控**：原生 `merge_state_v2` 对 dtype（fp32/fp16/bf16）与 head dim 对齐（fp32 需 4 的倍数，其余需 8 的倍数）有要求，不满足时回退 Triton 合并。
- **级联复用 LSE**：共享前缀用非因果注意力 + 返回 LSE，后缀/树部分再合并；若前缀未共享或 SWA 强制走另一路径，级联无收益。
- **图变体**：稀疏/稠密注意力可能共享图内存池，按序列长度与 `index_topk` 选择捕获标签，捕获顺序影响峰值共享存储。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- Triton extend（通用回退 prefill）支持分页 KV 与 extend，入口 `extend_attention_fwd`：`python/sglang/kernels/ops/attention/extend_attention.py:925-960`。
- Triton decode 为 split-KV：normal/grouped 两路 stage 1 与归并入口 `decode_attention_fwd`：`python/sglang/kernels/ops/attention/decode_attention.py:1050-1180`；MLA gfx950 路径的 split 预算函数 `_mla_kv_splits`：`python/sglang/kernels/ops/attention/decode_attention.py:144-230`；按序列长度分配 split 的 `get_num_kv_splits_triton`：`python/sglang/kernels/ops/attention/metadata.py:12-75`。
- 合并工具 `merge_state`：CUDA 上当 dtype 属 fp32/fp16/bf16 且 head dim 对齐满足条件时用 `merge_state_v2`，否则回退 Triton：`python/sglang/srt/layers/attention/merge_state.py:1-50`。
- FlashInfer 在图解码/确定性路径可设 `disable_cuda_graph_kv_split` 并把 `disable_split_kv` 传入 decode plan：`python/sglang/srt/layers/attention/flashinfer_backend.py:426-440`、`python/sglang/srt/layers/attention/flashinfer_backend.py:764`。
- DSA 图变体按 `index_topk` 在 dense/sparse 捕获标签间选择，缺长度信息时保守选 sparse：`python/sglang/srt/layers/attention/graph_variants.py:1-55`。

## 失效模式与反例

- **上下文翻倍但 decode 延迟不变**：split-KV 被禁用、split 数被钳到 1 或序列太短未触发；检查每请求实际 `num_kv_splits` 与图 split 上限。
- **启用 split-KV 后图捕获 OOM**：部分缓冲按无界 split 预分配；需设置图 split 上限并核对预分配大小。
- **合并后精度漂移**：LSE 布局/广播维度或张量别名错误；与未切分 kernel 在同一批上对比，检查 \(m,\ell\) 的 dtype 与形状。
- **级联无加速**：前缀未共享、SWA 强制非级联或查询数不足以摊薄合并；检查共享前缀统计。
- **ragged 批读到别请求 KV**：`query_start_loc`/block table 前缀与最大值不匹配；校验前缀和与最大块表长度。
- **原生合并未用**：head dim 非 4/8 对齐或 dtype 不在支持集，静默走 Triton；若性能依赖原生实现需检查形状。

## 未验证项与限制

本卡未实测任何 kernel 延迟或吞吐，示例参数为假设值；不同后端的 split 策略、合并精度与图捕获约束不同，不能把 Triton 行为的结论外推到 FlashAttention/FlashInfer/FlashMLA 等后端。旧 Wiki 引用的部分行号在固定提交已漂移，以本卡定位为准。

## 相关概念

- [Attention Architectures](attention-architectures.md)
- [Attention Kernel Families](attention-kernels.md)
- [Paged KV Allocation](../kv-cache-state/paged-kv-allocation.md)
- [Decode Context Parallelism](../parallelism/decode-context-parallelism.md)
- [Speculative Verification](../speculative-decoding/verification-acceptance.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.attention.algorithms`（`knowledge/generic/mechanisms/attention/attention-algorithms.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
