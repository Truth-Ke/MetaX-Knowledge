---
type: Concept
title: CUDA Graph
description: CUDA Graph 捕获/重放：launch 开销节省公式、静态地址/形状约束与 padding 浪费；SGLang v0522 分阶段 graph 配置、桶捕获与 ShapeKey 源码定位。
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
- key: sglang-graph-args
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/exec_.py#L552-L590
  locator: python/sglang/srt/arg_groups/fields/exec_.py#L552-L590
  role: primary
- key: sglang-compile-args
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/exec_.py#L634-L645
  locator: python/sglang/srt/arg_groups/fields/exec_.py#L634-L645
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/graph_kernel.py
  role: evidence
  locator: cuda_graph
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/graph-compile/cuda-graph.md
  locator: knowledge/generic/mechanisms/graph-compile/cuda-graph.md
  role: reference
aliases:
- mechanism.graph-compile.cuda-graph
- CUDA graph capture
- graph replay
- full graph
- piecewise graph
- breakable CUDA graph
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: cudagraph-launch-model
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: cuda_graph
  note: launch 节省公式、重放条件与桶填充浪费；算例由脚本断言。
- id: cudagraph-sglang-config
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
  - sglang-graph-args
  - sglang-compile-args
  locator: cuda_graph_config.py:28-100; base_cuda_graph_runner.py:64-130; shape_key.py:17-35; fields/exec_.py:552-590,634-645
  note: 分阶段配置、桶过滤/对齐、ShapeKey 与编译桶阈值可定位。
- id: cudagraph-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: cuda_graph
  note: 静态地址、桶上限、并行度/世界大小变化与 padding 是边界。
---
## 问题与边界

普通 eager 执行每次前向发射 \(K\) 个核，每个核有固定 CPU launch 开销；解码小批时 GPU 工作很短，launch 开销可占主导。CUDA Graph 捕获一次执行序列后重放，把 \(K\) 次 launch 换成一次 graph launch，并消除 CPU 抖动。代价是强约束：重放复用记录下来的地址与 grid 维度，所有张量必须保持地址与形状；需要静态输入缓冲、固定批形状（或填充到已捕获桶）、稳定元数据布局。GPU 已饱和的大预填充收益很小，捕获过多桶还会增加启动时间与显存。

## 第一性原理与公式

设每步 \(K\) 个核，单核 launch 开销 \(t_l\)、GPU 工作量 \(t_k\)、graph 启动开销 \(t_g\)：

\[
T_{eager}\approx \sum_k(t_k+t_l),\qquad T_{replay}\approx \sum_k t_k+t_g
\]

节省 \(K t_l-t_g\)。当 \(t_k\ll t_l\)（小 batch decode）时收益显著；当 GPU 工作已达毫秒级（大 prefill）时相对占比小。重放有效条件还包含：核拓扑（后端/dtype/量化/LoRA 开关）相同、权重/KV/workspace/输入地址相同、launch 几何（由捕获形状决定）相同、注意力/块表/seq_len 等元数据布局相同。填充到捕获桶会做额外无用行计算：若实际批 \(b\)、桶 \(B\)，浪费比例约 \((B-b)/B\)。

## 数值算例

解码：\(K=200\) 个核、\(t_l=3\) us、\(t_k=1\) us、\(t_g=10\) us → eager \(200\times(1+3)=800\) us，replay \(200\times1+10=210\) us，约 3.81×加速。大预填充：GPU 工作 20 ms、launch 总 600 us，launch 仅占约 2.91%，图重放收益有限。批 5 填充到桶 8 → 浪费 \(3/8=37.5\%\) 行计算。数值由 `graph_kernel.py::cuda_graph` 断言核对（假设参数）。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- 分阶段配置 `Phase`（decode/prefill）与 `Backend`（full/breakable/disabled）；每阶段允许键（decode：backend/max_bs/bs；prefill 还有 max_context_size/full_prefill_max_req 等）；JSON 每阶段配置优先于便捷开关：`python/sglang/srt/model_executor/cuda_graph_config.py:28-100`。
- 桶生成与过滤 `get_batch_sizes_to_capture`：从配置的 decode bs 列表按 attention TP/CP 对齐约束过滤、钳制到 `req_to_token_pool.size`、裁剪到最大请求数；`compile_bs` 仅取 ≤`torch_compile_max_bs` 的桶：`python/sglang/srt/model_executor/runner/base_cuda_graph_runner.py:64-130`。
- `ShapeKey` 以 `size`、`stream_idx`、`variant_label`（LoRA/prefix）、`attention_variant`（DSA dense/sparse/candidate）等作为完整捕获键：`python/sglang/srt/model_executor/runner/shape_key.py:17-35`。
- 参数开关（每阶段 JSON、decode/prefill 最大批与桶列表、`enable_torch_compile`、`torch_compile_max_bs`）：`python/sglang/srt/arg_groups/fields/exec_.py:552-590`、`python/sglang/srt/arg_groups/fields/exec_.py:634-645`。

## 失效模式与反例

- **重放返回陈旧 logits**：输入未拷入静态缓冲；比较输入 `data_ptr` 与捕获时地址。
- **启动 OOM**：桶过多/过宽或池未共享；减少捕获桶、检查捕获顺序与共享池。
- **高并发回退 eager**：超过最大捕获桶；查 dispatch 直方图与捕获列表，适当提高上限或接受回退。
- **弹性扩缩/并行度变化后崩溃**：世界大小、专家映射、页大小或后端改变使旧图失效；需重新捕获或禁用图。
- **padding 浪费**：稀疏到达形状落到大桶；增加细桶或降低 max_bs 权衡启动/显存。
- **图内动态 split/形状 guard**：注意力 split 数或元数据若随形状变，需固定或禁用图内变体（如 `disable_cuda_graph_kv_split`）。

## 未验证项与限制

本卡未运行捕获/重放基准，数值为假设参数推导；不同平台/后端（full/breakable/disabled）支持矩阵不同，不能把 CUDA 路径结论外推到其他平台。旧 Wiki 引用的部分 runner 文件行号有漂移，以本卡固定提交定位为准。

## 相关概念

- [Runtime Graph Management](runtime-graph-management.md)
- [torch.compile](torch-compile.md)
- [Communication/Compute Overlap](../communication/communication-overlap.md)
- [Decode Context Parallelism](../parallelism/decode-context-parallelism.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.graph-compile.cuda-graph`（`knowledge/generic/mechanisms/graph-compile/cuda-graph.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
