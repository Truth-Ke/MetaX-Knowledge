---
type: Concept
title: Runtime Graph Management
description: 运行时图管理：捕获桶集合选择、命中率/填充权衡、失效键与 shape key；SGLang v0522 分阶段默认、桶过滤与 ShapeKey 源码定位。
tags:
- task.optimization
- topic.graph_execution
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-graph-config
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/cuda_graph_config.py#L28-L100
  locator: python/sglang/srt/model_executor/cuda_graph_config.py#L28-L100
  role: primary
- key: sglang-capture-bs
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/runner/base_cuda_graph_runner.py#L64-L130
  locator: python/sglang/srt/model_executor/runner/base_cuda_graph_runner.py#L64-L130
  role: primary
- key: sglang-shape-key
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/runner/shape_key.py#L17-L30
  locator: python/sglang/srt/model_executor/runner/shape_key.py#L17-L30
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/graph_kernel.py
  role: evidence
  locator: runtime_graph_management
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/graph-compile/runtime-graph-management.md
  locator: knowledge/generic/mechanisms/graph-compile/runtime-graph-management.md
  role: reference
aliases:
- mechanism.graph-compile.runtime-graph
- graph cache
- graph invalidation
- graph recapture
- capture size policy
- graph persistence
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: graphmgmt-bucket-model
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: runtime_graph_management
  note: 桶选择优化、填充浪费与图失效条件；算例由脚本断言。
- id: graphmgmt-sglang-keys
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-graph-config
  - sglang-capture-bs
  - sglang-shape-key
  locator: cuda_graph_config.py:28-100; base_cuda_graph_runner.py:64-130; shape_key.py:17-35
  note: 分阶段图配置、对齐过滤桶与 ShapeKey 变体字段可定位。
- id: graphmgmt-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: runtime_graph_management
  note: 分布失配、拓扑变化、变体未区分与图池冲突是边界。
---
## 问题与边界

CUDA Graph 不是"捕获一个图就完事"：实际到达的批大小/序列长度分布与捕获桶集合决定命中率、填充浪费与启动时间。图的有效性由完整形状键（含并行度、LoRA/前缀变体、注意力稀疏/稠密变体、logits 变体等）决定；世界大小、专家映射、页大小、权重存储、隐藏模式或后端变化都会使旧图失效。本卡讨论桶集合选择、失效条件与运行时调度；捕获机制本身见 CUDA Graph 卡。

## 第一性原理与公式

设可达形状集合 \(S\)、捕获桶集合 \(B\)，每个形状 \(s\) 落入最小 \(b\ge s\) 的桶（无则回退 eager）。目标：

\[
\max_B \sum_{s} P(s)\cdot saved\_launch(s)\quad \text{s.t. } startup(B)+mem(B)\le budget
\]

填充代价：命中桶 \(b\ge s\) 时多算 \((b-s)/b\) 行；若填充代价超过 launch 节省（大形状/重算昂贵），应回退 eager 或增加桶。启动时间通常与桶数×每桶捕获时间成正比；显存与注意力元数据/图池大小也随最大桶增长。对流量分布要据实统计 dispatch 直方图，而不是均匀假设。

**失效条件**（图仅当以下全同才有效）：核拓扑（后端、dtype、量化、LoRA on/off）、张量地址（权重、KV、workspace、输入）、launch 几何（捕获形状决定的 grid/block）、元数据布局（注意力元数据、块表、seq lens）。此外 bucket 对齐约束（attention TP/CP）与请求池上限会过滤掉不可捕获的桶。

## 数值算例

桶集合 \([1,2,4,8,16,32]\)、请求批在 1..16 均匀到达：各请求按最小上界桶执行，平均有效利用率 \(\frac{1}{16}\sum_{s=1}^{16} s/\text{bucket}(s)=0.8281\)（约 17.2% 行被填充浪费）。每桶捕获耗时 0.5 s → 6 桶启动约 3.0 s。增加中间桶（如 12）可减少 9..12 的填充，但要付额外启动/显存并权衡流量占比。数值由 `graph_kernel.py::runtime_graph_management` 断言核对（假设分布）。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- 分阶段配置与允许后端（decode/prefill：full/breakable/disabled）及运行期角色覆盖；prefill 的 full 后端按 token 桶捕获整前向，重放时把 token 数填充到最近桶：`python/sglang/srt/model_executor/cuda_graph_config.py:28-100`。
- `get_batch_sizes_to_capture` 从配置桶列表按 attention TP/CP 对齐过滤、钳制到 `req_to_token_pool.size`、附加对齐后的最大请求数，且 `compile_bs` 受 `torch_compile_max_bs` 限制：`python/sglang/srt/model_executor/runner/base_cuda_graph_runner.py:64-130`。
- `ShapeKey` 字段：`size`（prefill/ragged verify 为 token 数，普通 decode 为请求数）、`stream_idx`（PDMux 流）、`variant_label`（LoRA/prefix 变体）、`attention_variant`（DSA dense/sparse、candidate）等：`python/sglang/srt/model_executor/runner/shape_key.py:17-35`。

## 失效模式与反例

- **启动长、无加速**：桶集合与流量不匹配（长尾形状落回 eager）；对照 dispatch 直方图与捕获列表。
- **高并发回退 eager**：最大捕获请求/token 过低；提高上限或接受回退，注意显存。
- **弹性扩缩后崩溃**：旧世界大小/专家映射图被重放；变更并行拓扑后重新捕获或禁用图。
- **换 LoRA/稀疏模式后复用错图**：`ShapeKey` 的 variant 未被区分或未重新捕获；检查键组成。
- **填充浪费拖慢小批量**：稀疏到达落入大桶；增加细桶或对小批走 eager。
- **图内存池冲突**：多版本/变体共享图池时捕获顺序影响峰值共享存储；按变体顺序捕获并核对峰值。

## 未验证项与限制

本卡未运行图管理基准，数值为假设分布；不同平台/后端默认（CUDA 与其他平台）不同。旧 Wiki 中部分 hook 行号未在本地固定树逐行核验，本卡以已核对的 config/base runner/shape_key 为准。

## 相关概念

- [CUDA Graph](cuda-graph.md)
- [torch.compile](torch-compile.md)
- [Attention Backend Dispatch](../attention/attention-backend-dispatch.md)
- [Paged KV Allocation](../kv-cache-state/paged-kv-allocation.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.graph-compile.runtime-graph`（`knowledge/generic/mechanisms/graph-compile/runtime-graph-management.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
