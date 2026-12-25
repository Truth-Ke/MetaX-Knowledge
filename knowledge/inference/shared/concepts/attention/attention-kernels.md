---
type: Concept
title: Attention Kernel Families
description: 注意力内核家族：阶段/寻址/并行切分/dtype 四维决策、prefill tile 与 decode split 几何、部分输出与 page 约束；SGLang v0522 Triton/FlashAttention/FlashInfer/FlashMLA/DSA/合并工具源码定位。
tags:
- task.design
- topic.operators
- topic.attention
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
- key: sglang-fa-class
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/flashattention_backend.py#L132-L180
  locator: python/sglang/srt/layers/attention/flashattention_backend.py#L132-L180
  role: primary
- key: sglang-fa-calls
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/flashattention_backend.py#L1620-L1710
  locator: python/sglang/srt/layers/attention/flashattention_backend.py#L1620-L1710
  role: primary
- key: sglang-fi-split
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/flashinfer_backend.py#L426-L440
  locator: python/sglang/srt/layers/attention/flashinfer_backend.py#L426-L440
  role: primary
- key: sglang-flashmla
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/flashmla_backend.py#L37-L110
  locator: python/sglang/srt/layers/attention/flashmla_backend.py#L37-L110
  role: primary
- key: sglang-dsa-topk
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsa/dsa_indexer.py#L1313-L1345
  locator: python/sglang/srt/layers/attention/dsa/dsa_indexer.py#L1313-L1345
  role: primary
- key: sglang-dsa-backend
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsa_backend.py#L505-L530
  locator: python/sglang/srt/layers/attention/dsa_backend.py#L505-L530
  role: primary
- key: sglang-merge
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/merge_state.py#L1-L48
  locator: python/sglang/srt/layers/attention/merge_state.py#L1-L48
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/attention.py
  role: evidence
  locator: attention_kernels
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/attention/attention-kernels.md
  locator: knowledge/generic/mechanisms/attention/attention-kernels.md
  role: reference
aliases:
- mechanism.attention.kernels
- prefill kernel
- decode kernel
- FlashAttention kernel
- FlashMLA kernel
- split-KV kernel
- sparse attention kernel
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: kernels-geometry
  kind: doc
  section: 第一性原理与几何模型
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: attention_kernels
  note: 阶段/寻址/并行/dtype 四维决策与 prefill tile/ decode split 几何；算例由脚本断言。
- id: kernels-sglang-families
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
  - sglang-fa-class
  - sglang-fa-calls
  - sglang-fi-split
  - sglang-flashmla
  - sglang-dsa-topk
  - sglang-dsa-backend
  - sglang-merge
  locator: extend_attention.py:925-960; decode_attention.py:1050-1180; flashattention_backend.py:132-180,1620-1710; flashinfer_backend.py:426-440; flashmla_backend.py:37-110; dsa_indexer.py:1313-1345; dsa_backend.py:505-530; merge_state.py:1-50
  note: 各内核家族入口、page/dtype 约束、split 禁用与合并门控可定位。
- id: kernels-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: attention_kernels
  note: split 越界、单行 query 假设、page 64 约束、稀疏索引开销与状态检查点是主要失效点。
---
## 问题与边界

注意力内核家族的选择由四个维度决定：**阶段**（prefill/extend 读长 query 与增长 KV，decode 读 1 或 \(1+k\) 行 query 与整段 KV）、**寻址**（分页 block table、连续变长 `cu_seqlens`、固定图缓冲）、**并行切分**（query tile、头、KV 分块、序列/批）、**数据类型**（输入/KV dtype、per-tensor/per-token-head/block scale）。几何与阶段不匹配会浪费算力（prefill tile 跑单行 decode）或并行不足（decode 单 split 长上下文）；只返回 \(O\) 而不返回 LSE 的内核无法参与级联合并/上下文并行。本卡给出几何与边界并定位 SGLang v0522 各家族入口。

## 第一性原理与几何模型

- **Prefill/extend**：读取 \(L_q\) 行 query 与已有（可能分页）KV，计算 \(O(L_q\times(L_{kv}+L_q))\) 注意力。用 \(B_q\times d\) 与 \(B_k\times d\) 的 SRAM tile 流式扫描 KV；若 query 行数远小于 \(B_q\)（如 decode 1 行却用 \(B_q=128\)），有效行比例 \(L_q/B_q\)，浪费 \((B_q-L_q)/B_q\)。
- **Decode**：每请求仅少量 query 行，瓶颈在 KV 读取与并行度。将 KV 切成 \(S\) 段并行得到部分 \((O_s,m_s,\ell_s)\) 再合并；每层部分输出内存约 \(S\cdot n_h\cdot d\cdot b\)（或按批大小乘），合并二次开销相对 KV 主读取通常很小，但受分配上限与图捕获约束。
- **寻址与图**：paged kernel 需 block table + slot 映射；varlen kernel 需前缀和 `cu_seqlens`/`query_start_loc`；CUDA Graph 需固定形状与预分配部分缓冲，动态 split 可能被禁用或固定档位。
- **数据类型/布局**：KV dtype 决定内核入口与反量化；某些内核只支持特定 dtype/head dim/page size（例如 FlashMLA INT8 要求 BF16 Q 且 page=64；DSA indexer 在 CUDA 上要求 index page=64）。

## 数值算例

- Prefill tile 浪费：\(B_q=128\) 用于 1 行 query，浪费 \(127/128=99.2188\%\) 的行计算；因此 decode 必须使用 decode 专用内核或变长行压缩。
- Split-KV 部分内存：\(n_h=32,n_{kv}=8,d=128,b=2,L=32,\text{ctx}=32768,S=8\)：主 KV 读取 \(2\times8\times128\times2\times32\times32768=4\) GiB；部分输出 \(S\times n_h\times d\times b\times L=8\times32\times128\times2\times32=2\) MiB，占主读取的 0.0488%；每 split 上下文 4096。可见部分输出不是主要带宽成本，限制 split 的通常是并行收益递减、合并延迟与缓冲上限。
- 页约束反例：\(page\_size=16\) 会把要求 64 的 FlashMLA/DSA 路径挡在启动断言；必须把池 page size 与内核要求一起校验。

以上由 `attention.py::attention_kernels` 断言核对。

## 机制与实现要点

- **FlashAttention 包装**：extend 用 varlen 接口（含变长/树/级联扩展），decode 用 KV-cache 接口；按层可覆盖 FA 版本；部分路径跳过 KV 写直接用原始 K/V。
- **FlashInfer 包装**：按批与模式构建 wrapper，计划阶段接收固定 split 或 `disable_split_kv`；确定性推理与图解码可能关闭 KV split。
- **Triton 通用回退**：extend 支持 paged/extend 统一路径；decode 为 normal/grouped 两阶段 split-KV，按序列长度计算 split 数。
- **稀疏 DSA 内核**：索引器计算 top-k（paged/ragged 路径），主后端 gather/反量化选中 KV；索引与主注意力应分别 profile。
- **合并与融合**：`merge_state` 优先原生 `sgl_kernel.merge_state_v2`（dtype/head dim 满足），否则 Triton；级联/CP/DCP 共用。
- **循环层内核**：causal conv1d/Mamba 等有独立内核族，与注意力后端共同组成混合模型执行路径。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- Triton extend 入口 `extend_attention_fwd`：`python/sglang/kernels/ops/attention/extend_attention.py:925-960`；decode 两阶段入口 `decode_attention_fwd`（normal/grouped）：`python/sglang/kernels/ops/attention/decode_attention.py:1050-1180`。
- FlashAttention 包装导入并使用 `flash_attn_varlen_func` 与 `flash_attn_with_kvcache`，`FlashAttentionBackend` 类起于 `python/sglang/srt/layers/attention/flashattention_backend.py:132`；extend/decode 调用分支见 `python/sglang/srt/layers/attention/flashattention_backend.py:1620-1710`。
- FlashInfer 由图/确定性设置控制 `disable_cuda_graph_kv_split` 并传入 `disable_split_kv`：`python/sglang/srt/layers/attention/flashinfer_backend.py:426-440`、`python/sglang/srt/layers/attention/flashinfer_backend.py:764`。
- FlashMLA 定义 `PAGE_SIZE=64`，INT8 路径要求 BF16 Q 且 page_size=64：`python/sglang/srt/layers/attention/flashmla_backend.py:37-110`。
- DSA 索引器 `_get_topk_paged` 在 CUDA 要求 `page_size == 64`（HIP/AITER/XPU 有各自分支）：`python/sglang/srt/layers/attention/dsa/dsa_indexer.py:1313-1345`；稀疏后端类与 gather 路径：`python/sglang/srt/layers/attention/dsa_backend.py:505-530`。
- 合并工具 `merge_state` 门控与回退：`python/sglang/srt/layers/attention/merge_state.py:1-50`。

## 失效模式与反例

- **长上下文输出零/垃圾**：split 数超过部分缓冲形状、图 split 上限或布局尺寸；比较 \(S\) 与缓冲容量并关闭图内变 split 复测。
- **prefill 正常、投机解码 decode 崩溃**：decode 内核假设单 query 行；检查变长 decode 路径与 `max_query_len`。
- **FlashMLA 启动报错**：page size 非 64、Q dtype 不满足或 head 布局不符；打印解析后的 page size 与维度。
- **稀疏模型延迟接近稠密**：索引器/gather 未融合或 top-k 过大；分别 profile 索引器与主注意力，检查 top-k 共享层的收益。
- **循环/线性层抢占后错误**：状态检查点/回滚缺失；检查状态池与检查点元数据。
- **级联无加速**：前缀未共享或 SWA 强制级联/非级联路径不匹配；检查共享前缀查询数与后端条件。

## 未验证项与限制

本卡未运行任何内核性能测试，所有数值均为解析算例；不同后端在特定 GPU 代际上的支持矩阵（dtype/head dim/page size/图）需以固定版本源码与实际设备为准，不能据旧 Wiki 的描述推断新版本支持。

## 相关概念

- [Attention Algorithms](attention-algorithms.md)
- [Attention Architectures](attention-architectures.md)
- [Attention Backend Dispatch](attention-backend-dispatch.md)
- [Attention Data Layout](attention-data-layout.md)
- [Speculative Verification](../speculative-decoding/verification-acceptance.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.attention.kernels`（`knowledge/generic/mechanisms/attention/attention-kernels.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
