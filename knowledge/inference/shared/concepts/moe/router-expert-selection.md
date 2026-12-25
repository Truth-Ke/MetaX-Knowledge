---
type: Concept
title: Router and Expert Selection
description: MoE 路由与专家选择：softmax/sigmoid、分组 top-k、correction bias 仅用于选择、重归一化与共享专家列，TopKConfig 与 Standard/Bypassed/Packed 输出格式；SGLang v0522 topk.py 源码定位。
tags:
- task.design
- topic.architecture
- topic.operators
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-topk-config
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/topk.py#L254-L301
  locator: python/sglang/srt/layers/moe/topk.py#L254-L301
  role: primary
- key: sglang-topk-output
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/topk.py#L329-L425
  locator: python/sglang/srt/layers/moe/topk.py#L329-L425
  role: primary
- key: sglang-topk-grouped
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/topk.py#L1211-L1284
  locator: python/sglang/srt/layers/moe/topk.py#L1211-L1284
  role: primary
- key: sglang-topk-biased
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/topk.py#L1607-L1779
  locator: python/sglang/srt/layers/moe/topk.py#L1607-L1779
  role: primary
- key: sglang-topk-select
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/topk.py#L2548-L2810
  locator: python/sglang/srt/layers/moe/topk.py#L2548-L2810
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/moe.py
  role: evidence
  locator: router_expert_selection
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/moe/router-expert-selection.md
  locator: knowledge/generic/mechanisms/moe/router-expert-selection.md
  role: reference
aliases:
- mechanism.moe.router
- MoE Router
- Top-k Gating
- Expert Selection
- 路由
- 专家选择
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: router-math
  kind: doc
  section: 第一性原理与路由语义
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: router_expert_selection
  note: softmax/sigmoid、分组 top-k、correction bias 仅用于选择、重归一化与输出布局；算例由脚本断言。
- id: router-sglang-config
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-topk-config
  - sglang-topk-output
  locator: topk.py:254-301; topk.py:329-425
  note: TopKConfig 字段、TopKOutputFormat 与 Standard/Bypassed/Packed 输出类型可定位。
- id: router-sglang-selection
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-topk-grouped
  - sglang-topk-biased
  - sglang-topk-select
  locator: topk.py:1211-1284; topk.py:1607-1779; topk.py:2548-2810
  note: grouped_topk_gpu、biased_grouped_topk_impl 和 select_experts 分派可定位。
- id: router-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: router_expert_selection
  note: bias 入权重、缩放错配、分组参数、输出布局与共享槽/编号范围。
---
## 问题与边界

稀疏 MoE 层用 \(E\) 个专家替代单个稠密 FFN，每个 token 只路由到 \(k\) 个专家。路由器需同时产出专家编号与权重，并处理：softmax 或 sigmoid 打分、DeepSeek 式分组 top-k、训练得到的 correction bias、重归一化、routed scaling factor 以及融合共享专家列。选择分数与加权分数可以不同（bias 只影响选谁，不直接进入权重）；分组/共享专家列改变 top-k 的计数字段与输出布局。本卡推导路由打分与选择流程，并定位 SGLang v0522 `topk.py`。

## 第一性原理与路由语义

给定 token 隐状态 \(x\in\mathbb{R}^{H}\)，门控 logits \(z=W_g x\in\mathbb{R}^{E}\)：

- **softmax 打分** \(s_i=e^{z_i}/\sum_j e^{z_j}\)；**sigmoid 打分** \(s_i=1/(1+e^{-z_i})\)。
- **普通 top-k**：按 \(s_i\)（或选择分数）取前 \(k\)，权重为对应 \(s_i\)；若 `renormalize`，则 \(w_i=s_i/\sum_{j\in topk}s_j\)（实现加极小 \(\epsilon\) 防除零）。
- **分组 top-k**：将 \(E\) 个专家分成 \(G\) 组，每组取分数最高的 \(K_g\) 个求和作为组分数，选组分数最高的 \(topk\_group\) 组，再在选中组内取 top-k；组外专家被掩成 \(-\infty\)。
- **correction bias**：DeepSeek 类路由计算选择分数 \(c_i=s_i+b_i\) 用于分组与 top-k 选择，而权重仍从原始 \(s_i\) gather，再按需重归一化。bias 不应进入权重，否则改变输出尺度。
- **共享专家列**：`num_fused_shared_experts>0` 时 top-k 最后一列可被替换为共享专家槽位，路由专家权重与共享列权重的缩放/归一化需按实现约定（例如 `routed_scaling_factor` 只作用于路由列）。

输出布局决定后续 dispatcher/kernel 是否需要显式 ids：`StandardTopKOutput` 给出 `topk_weights`、`topk_ids`、`router_logits`；`BypassedTopKOutput` 只带 hidden states、logits 与 `TopKConfig`，由下游 kernel 内部路由，需要时可调用 `to_standard()` 物化；`PackedTopKOutput` 把 expert id 与 bf16 权重打包进 int32；`TritonKernelTopKOutput` 携带 ragged/gather/scatter 元数据供 Triton kernel 使用。

## 数值算例

8 专家分 2 组（每组 4），sigmoid 打分，取 `topk_group=1`、组内 top-2。logits 为 `[0.2,-0.5,1.0,0.1, 2.0,0.5,-1.0,0.3]`，correction bias 为 `[0,0,0.1,0, -0.1,0,0,0.2]`。原始 sigmoid 分数后两组选择分数 top-2 和为 1.3809 与 1.5552，选中第 2 组；组内按选择分数选专家 4 与 7（原始分数 0.8808 与 0.5744），归一化权重为 0.6053 与 0.3947。另一个 softmax 例子 `[1,2,0,-1]` 取 top-2 归一化后权重和为 1，top-1 占 0.7311。由 `moe.py::router_expert_selection` 断言核对。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- **配置**：`python/sglang/srt/layers/moe/topk.py:254-301` 的 `TopKConfig` 包含 `top_k`、`use_grouped_topk`、`topk_group`、`num_expert_group`、`renormalize`、`num_fused_shared_experts`、`custom_routing_function`、`correction_bias`、`torch_native`、`routed_scaling_factor`、`scoring_func`（默认 `softmax`）、`sqrtsoftplus_log1p`、`fused_gate_packed_ids` 等，并提供按 dtype 缓存 correction bias 转换的 `correction_bias_for_dtype`。
- **输出格式**：`topk.py:329-425` 定义 `TopKOutputFormat`（STANDARD/TRITON_KERNEL/BYPASSED/PACKED）与对应 NamedTuple；`StandardTopKOutput` 含 `topk_weights/topk_ids/router_logits`，`StandardTopKOutputPacked` 多一个 `packed_topk_ids`，`BypassedTopKOutput.to_standard()` 调 `select_experts` 物化，`PackedTopKOutput` 注释说明 int32 高 16 位为 expert id、低 16 位为 bf16 权重位。
- **分组与带 bias 路由**：`topk.py:1211-1284` 的 `grouped_topk_gpu` 处理 softmax 等评分与分组选择；`topk.py:1607-1779` 的 `biased_grouped_topk_impl` 先 `sigmoid`，用 `scores + correction_bias` 选组与 top-k，再从 `scores` gather 权重；`num_fused_shared_experts` 时替换最后一列并处理 `routed_scaling_factor`，`renormalize` 用 FP32 求和加 epsilon 归一。
- **统一入口**：`topk.py:2548-2810` 的 `select_experts` 解析 `TopKConfig` 与动态 expert bias，按 `use_grouped_topk`/`correction_bias`/`torch_native`/`custom_routing_function` 分派到 grouped/biased grouped/native/custom/JIT/FlashInfer 等路径，并处理共享专家列与 padded token。

## 失效模式与反例

- **bias 误入权重**：把 `scores+bias` 当权重会导致输出尺度偏移；应只用于选择，权重从原始 score 取。
- **未归一化/重复缩放**：开启 `renormalize` 后又乘 `routed_scaling_factor`，或共享专家列也参与 routed 权重求和，会改变有效输出幅度。
- **分组参数不一致**：`num_expert_group` 必须整除专家数且 `topk_group`/组内 top-k 合理；否则掩码或 topk 维度错误。
- **输出布局不匹配**：下游需要显式 ids 却收到 `BypassedTopKOutput`，或需要 packed ids 但未启用对应 fused gate 条件；`to_standard()` 会多一次物化开销。
- **共享专家槽与专家编号范围**：共享列 id 落在 `[num_experts, num_experts+num_shared)`，若 dispatcher/runner 仍按逻辑路由专家数处理会越界或算错。
- **padded token 泄漏**：DP padding 行的 topk id 未掩成 `-1` 或填充策略错误，会在后续专家计算/通信中产生无效路由。

## 未验证项与限制

本卡未运行 SGLang 路由 kernel 或对比数值精度；算例为解析推导。旧 Wiki 引用的 `python/sglang/srt/layers/moe/mega_gate.py` 在固定提交 `dab23465` 不存在，本卡不引用该文件。工作区中的 `vllm-metax` 仅为插件 overlay，不含上游 vLLM 核心，因此本卡未对旧 Wiki 的 vLLM 行号做源码核验，仅保留 SGLang 固定提交证据。

## 相关概念

- [Token Dispatch](token-dispatch.md)
- [Expert Compute](expert-compute.md)
- [Combine](combine.md)
- [MoE Pipeline](moe-pipeline.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.moe.router-expert-selection`（`knowledge/generic/mechanisms/moe/router-expert-selection.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
