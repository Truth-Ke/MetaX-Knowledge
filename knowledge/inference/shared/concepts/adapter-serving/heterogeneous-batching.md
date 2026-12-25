---
type: Concept
title: Heterogeneous Adapter Batching
description: 多 LoRA 异构批处理：分段 SGMV/CSGMV 的 token 重排、CSR 段边界与启动开销模型；SGLang v0522 批描述符、置换、分块分段实现定位。
tags:
- task.optimization
- topic.operators
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-lora-utils
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/utils.py#L36-L105
  locator: python/sglang/srt/lora/utils.py#L36-L105
  role: primary
- key: sglang-chunked-prepare
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/backend/chunked_backend.py#L276-L380
  locator: python/sglang/srt/lora/backend/chunked_backend.py#L276-L380
  role: primary
- key: sglang-chunked-segments
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/backend/chunked_backend.py#L448-L573
  locator: python/sglang/srt/lora/backend/chunked_backend.py#L448-L573
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/adapter.py
  role: evidence
  locator: heterogeneous_batching
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/adapter-serving/heterogeneous-batching.md
  locator: knowledge/generic/mechanisms/adapter-serving/heterogeneous-batching.md
  role: reference
aliases:
- mechanism.adapter-serving.batching
- multi-LoRA batching
- SGMV
- CSGMV
- adapter mixing
- triton_v2
- MoeLoraRunner
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: hetbatch-segment-model
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: heterogeneous_batching
  note: 增量工作量、排序+分段启动代价与分块段数公式；数值由脚本断言。
- id: hetbatch-sglang-csr
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-lora-utils
  - sglang-chunked-prepare
  - sglang-chunked-segments
  locator: lora/utils.py:36-105; chunked_backend.py:276-380,448-575
  note: 批描述符为 CSR 段指针+置换；按 unique_consecutive 合并并按 chunk 上限切分。
- id: hetbatch-failure-boundary
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: heterogeneous_batching
  note: 每 token 不同适配器、rsLoRA 缩放、哨兵与图捕获档位为边界。
---
## 问题与边界

一个连续批里同时存在使用不同适配器的请求。若逐请求分别算增量小 GEMM，启动开销在解码小 token 数下占主导；若整批只用一个适配器则结果错误。目标是把适配器身份变成**逐 token 属性**，通过按适配器分组/分段在一个或少数核函数调用内完成 \(xA\) 与 \((xA)B\)。本卡讨论分段算法、数据布局与启动/排序开销边界；适配器显存驻留由适配器显存卡解释。

## 第一性原理与公式

线性层 \(y=xW+s\cdot(xA)B\)，基座项共享，只有增量依赖适配器。设批内 \(T\) 个 token，token \(t\) 的适配器为 \(l(t)\)、rank 为 \(r_{l}\)，则增量矩阵乘工作量：

\[
Work_{delta}=\sum_{t=1}^{T}\left(d_{in}\cdot r_{l(t)}+r_{l(t)}\cdot d_{out}\right)
\]

**分组/分段**：把 token 按适配器 id 稳定排序（stable argsort），得到连续段 \(g_1,\dots,g_S\)，每段使用同一适配器权重与缩放。段数 \(S\le\min(T,\#adapters)\)；若相同适配器在批内相邻可先合并请求边界再排序。分组核按 CSR 段指针遍历段，对每段执行 shrink/expand grouped GEMM，无需逐 token 启动。

**开销模型**：
\[
T_{layer}\approx T_{sort}(T)+T_{kernel}(S,T)+S\cdot t_{launch},\qquad T_{sort}=O(T\log T)
\]
与逐请求循环 \(O(N_{req})\) 次启动相比，解码时 \(T=N_{req}\)（每请求 1 token）且启动延迟固定，分组把启动次数从 \(N_{req}\) 降到 \(S\)。但若每个 token 都来自不同适配器，\(S=T\)，分组只能省去请求边界与复用元数据，不能减少段数；若整批同适配器，\(S=1\) 最优。

**分块（chunked）**：大段会被拆成固定上限的块（如 `max_lora_chunk_size` 或 kernel 档位），使中间张量与寄存器工作集有界、提高并行填充；块数与段长满足 \(n_{segs}=\sum_g \lceil len(g)/c\rceil\)。分块不改变字节/计算总量，只改变调度粒度。

**MoE 异构批**：增加专家维后，适配器张量含专家子块，路径可能是虚拟专家或专用 runner；需与路由输出的全局/本地专家 id 对齐。

## 数值算例

- \(T=256\) token、rank=16、\(d_{in}=d_{out}=4096\) → 每 token 增量 MACs \(16\times8192=131072\)，总计 \(256\times131072=33{,}554{,}432\) MACs（约 67.1 MFLOPs 若按每个 MAC 计 2 FLOPs）。增量工作量与适配器种类无关，取决 rank 与 token 数。
- 解码批：32 个请求各 1 token，来自 4 个适配器（各 8 个）→ 逐请求每层 32 次启动，分组后 4 次；设每次启动 5 us，每层节省 \((32-4)\times5=140\) us；32 层累计量级可观（线性外推仅示意启动项）。
- 排序代理代价 \(T\log_2 T=256\times8=2048\) 次比较，按段执行后摊薄到每 token。
- 源码头注释示例：适配器序列 `[0,0,0,0,0,1]`、chunk=3 → 段长 `[3,2,1]`、适配器 `[0,0,1]`、CSR 指针 `[0,3,5,6]`。

以上由 `adapter.py::heterogeneous_batching` 断言核对。

## 机制与数据布局

- **批描述符**：CSR 风格 `seg_indptr`（段边界，长度 \(S+1\)）、`weight_indices`（每段适配器槽位）、`lora_ranks`、`scalings`、`max_len`、可选 `seg_lens`，以及 token 级 `permutation`（逻辑重排）；MoE 还需每请求的段指针与 `token_lora_mapping`（无适配器为 -1）。
- **无适配器 token 的哨兵**：基座 token 通常映射为 -1 并在核内跳过或走共享基座路径；必须确保不参与 LoRA 计算、不被错误缩放。
- **缩放语义**：标准 LoRA 与 rsLoRA 的 alpha 缩放不同（rsLoRA 按 \(\alpha/\sqrt{r}\)），分段元数据 `scalings` 必须与适配器配置一致；scaling=0 或掩码错误会静默输出基座或错误强度值。
- **CUDA Graph 兼容性**：图捕获要求静态形状/元数据；段数或活跃适配器数超过捕获键时需回退或额外捕获档位，否则重放使用陈旧槽位。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- `LoRABatchInfo` 定义 `seg_indptr`、`weight_indices`、`lora_ranks`、`scalings`、`max_len`、`seg_lens`、`permutation`、`has_active_lora`、`req_seg_indptr`/`req_weight_indices`、MoE 子结构等；`MoELoRABatchInfo` 含每请求段指针、`req_to_lora`、`adapter_enabled`、`token_lora_mapping`（无适配器 -1）：`python/sglang/srt/lora/utils.py:36-105`。
- `ChunkedSgmvLoRABackend.prepare_lora_batch` 构建 CSR `seg_indptr`/`weight_indices`，填充图捕获所需的最大段数尾随，并构建每请求段指针：`python/sglang/srt/lora/backend/chunked_backend.py:276-380`。
- `_get_permutation` 由每请求适配器权重生成逐 token 映射并稳定重排；`_get_segments_info` 用 `torch.unique_consecutive(..., return_counts=True)` 合并相邻同适配器段，再按 chunk 上限切分并计算 CSR 指针：`python/sglang/srt/lora/backend/chunked_backend.py:448-575`。
- chunk 上限来自配置 `max_lora_chunk_size`：`python/sglang/srt/lora/backend/chunked_backend.py:50`。

## 失效模式与反例

- **适配器多样性升高吞吐骤降**：段数趋近 token 数，启动/小段低效；按适配器路由或提高 `max_loras_per_batch` 减少混杂，而不是盲目调大 chunk。
- **输出缩放错误**：rsLoRA/标准 LoRA 缩放公式与 per-adapter scaling 不匹配；检查适配器配置与 `scalings` 映射。
- **基座 token 输出异常**：`-1` 哨兵未跳过或置换后索引错位；对照 `token_lora_mapping` 与 `permutation`。
- **CUDA Graph 重放用错适配器**：段数/活跃数超图捕获档位或静态元数据未刷新；增加捕获档位或禁用该路径。
- **MoE 形状/路径不匹配**：rank 超过专用 runner 阈值、EP 下本地/全局专家 id 未对齐，或 `experts_shared_outer_loras` 等共享布局与缓冲假设冲突。
- **同适配器全批反例**：整批同一适配器时分段/排序只是额外元数据开销，分组核不一定比单适配器路径快；应识别并走简并路径（若实现存在）。

## 未验证项与限制

本卡未实测 SGLang CSGMV/Triton 等后端吞吐或启动延迟，也不引用旧文档中无硬件/模型/批形状条件的百分比；启动延迟 5 us 与算例均为示意参数。旧 Wiki 引用的 `python/sglang/srt/lora/moe/runner.py`、`triton_v2_backend.py` 等路径在固定 dab23465 树中不存在（已合并/改名或为其他版本），故不作为证据。

## 相关概念

- [Adapter Memory](adapter-memory.md)
- [Distributed Adapter Serving](distributed-adapters.md)
- [GEMM and GEMV](../kernel-gpu/gemm-gemv.md)
- [CUDA Graph](../graph-compile/cuda-graph.md)
- [GPU Kernel Metrics](../observability/gpu-kernel-metrics.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.adapter-serving.batching`（`knowledge/generic/mechanisms/adapter-serving/heterogeneous-batching.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
