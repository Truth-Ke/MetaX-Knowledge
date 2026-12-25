---
type: Concept
title: Attention Backend Dispatch
description: 注意力后端分派：约束满足+优先级排序模型、校验维度与 head-dim 门控；SGLang v0522 注册表、MLA/非 MLA 类分叉、默认启发式与 prefill/decode 分离源码定位。
tags:
- task.design
- topic.runtime
- topic.attention
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-registry
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/attention_registry.py#L41-L132
  locator: python/sglang/srt/layers/attention/attention_registry.py#L41-L132
  role: primary
- key: sglang-resolve
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/model_override_base.py#L138-L185
  locator: python/sglang/srt/arg_groups/model_override_base.py#L138-L185
  role: primary
- key: sglang-heuristic
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/model_override_base.py#L268-L335
  locator: python/sglang/srt/arg_groups/model_override_base.py#L268-L335
  role: primary
- key: sglang-setup
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/model_runner_components/attention_backend_setup.py#L90-L200
  locator: python/sglang/srt/model_executor/model_runner_components/attention_backend_setup.py#L90-L200
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/attention.py
  role: evidence
  locator: attention_backend_dispatch
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/attention/attention-backend-dispatch.md
  locator: knowledge/generic/mechanisms/attention/attention-backend-dispatch.md
  role: reference
aliases:
- mechanism.attention.backend-dispatch
- attention backend selection
- backend registry
- prefill/decode backend split
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: dispatch-model
  kind: doc
  section: 第一性原理与选择模型
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: attention_backend_dispatch
  note: 约束过滤+优先级排序模型与 head-dim 门控示例；用例由脚本断言。
- id: dispatch-sglang-registry
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-registry
  - sglang-resolve
  locator: attention_registry.py:41-132; model_override_base.py:138-185
  note: 注册表按名分叉 MHA/MLA；MLA 专用后端对非 MLA 与 DCP+投机显式拒绝；prefill/decode 可分离。
- id: dispatch-sglang-default
  kind: code
  section: 失效模式与反例
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-heuristic
  - sglang-setup
  - derivation
  locator: model_override_base.py:268-335; attention_backend_setup.py:90-200
  note: 默认选择按平台/模型/投机条件分支；草稿后端覆盖两阶段；回退与拒绝需可诊断。
---
## 问题与边界

同一个模型在不同硬件、dtype、page size、投机解码/DCP/稀疏/滑动窗口/注意力 sink 组合下，可用注意力后端不同。后端选择不是简单"按名字取最快"，而是先按约束过滤全部候选，再按硬件/模型/阶段优先级排序；选错或静默回退会导致启动报错、错误仅出现在投机解码、或升级后 decode 变慢。本卡给出选择模型、校验维度与 SGLang v0522 注册表/启发式/阶段分离实现。

## 第一性原理与选择模型

\[
Candidates=\{b:\mathrm{validate}(b,config)=\varnothing\},\qquad b^*=\arg\min_{b\in Candidates} priority(b)
\]

若 \(Candidates=\varnothing\) 应报出每个后端的拒绝原因，而非静默选默认。`validate` 必须覆盖内核实际依赖的每个维度：先看数学/内存契约（MLA vs 非 MLA、稀疏/稠密、滑窗/sink、q/k/v head dim、dtype 与 KV 量化、page size/布局、注意力类型），再看执行契约（设备能力/平台、PCP/DCP、KV 连接器、自适应验证、CUDA Graph 支持、批不变性、设备端 query len 查询等）。排序是硬件、模型与阶段相关的：prefill 胜者在 decode 未必胜，支持前缀缓存的 prefill 后端可能不支持图捕获；唯一可靠比较是在目标形状与批下的实测延迟/吞吐。

**严格门控示例（FlashInfer FA2 head dim）**：要求 `qk % 64 == 0`、`vo % 64 == 0`，且 `vo > 256` 时 `vo % 256 == 0`；不满足时记录原因并回退到其他后端（如 Triton），不能强制调用。

## 数值算例

- 门控检查：`(qk,vo)=(192,192)` 通过（均被 64 整除且 ≤256）；`(80,80)` 失败（80%64≠0）；`(192,320)` 失败（vo>256 且 320%256=64）。因此同样的模型改 head dim 或价值头维后会改变候选集。
- 候选过滤：设 4 个候选均通过基础校验，但若 `page_size=16` 则将仅支持 page_size=1 的 FA3/TRT-LLM 路径剔除；若模型不对称 K/V 行宽，SM100 上 `trtllm_mha` 让位于 `fa4`；若开启 attention sinks，FlashInfer 被剔除回退 Triton。过滤后若为空，错误信息应列出每个后端原因表。
- 阶段分离：prefill 与 decode 可选不同后端（例如 prefill 用 FA3、decode 用另一后端），组合通过 `HybridAttnBackend` 包装，避免用单一优先级覆盖两阶段不同瓶颈。

以上门控用例由 `attention.py::attention_backend_dispatch` 断言核对。

## 机制与实现要点

- **注册表按名到工厂**：工厂接收 runner，在同一名字下根据 `use_mla_backend`、平台、DCP/投机模式与草稿覆盖返回不同类；例如 FlashInfer 对 MHA 与 MLA 返回不同类，MLA 专用名对非 MLA 模型直接报错。
- **自动选择是启发式而非性能证明**：按文档化规则（Hopper/Blackwell/ROCm/MPS 等）选默认；注释记录过特定 FlashInfer 版本在 Hopper 上性能回退因此选 FA3，这类版本相关权衡应随快照固定。
- **草稿模型覆盖**：存在草稿 worker 时，草稿 runner 使用自己的 `draft_attention_backend` 对 prefill/decode 两阶段统一覆盖，并记录告警；不能假定草稿沿用 target 后端。
- **组合约束**：MLA 专用后端可能明确拒绝 DCP+投机解码（缺循环 DCP 元数据或无 rank-local LSE 供跨 rank 合并），并指向可用替代；此约束应在选择期报错。
- **平台扩展**：树外平台可提供自己的默认后端，不被通用启发式覆盖。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- 注册表 `ATTENTION_BACKENDS` 与装饰器 `register_attention_backend`；`flashinfer` 工厂按 `runner.use_mla_backend` 分叉 MHA/MLA，`trtllm_mla` 对非 MLA 抛错并拒绝 DCP+投机解码：`python/sglang/srt/layers/attention/attention_registry.py:41-132`。
- `attention_backends_of` 解析 `(prefill, decode)`，split 字段为空时回退到统一 `attention_backend`；`is_attention_backend_not_set` 判断三者皆空：`python/sglang/srt/arg_groups/model_override_base.py:138-185`。
- 默认启发式 `get_default_attn_backend`：树外平台自定；Whisper 强制 flashinfer；非 MLA 下 Hopper(无 topk>1/page>1)→fa3，SM100（非对称 KV→fa4）→trtllm_mha，HIP→aiter，MPS→torch_native，否则有 flashinfer 且无 attention sinks 时→flashinfer，否则 triton；MLA 下 Hopper→fa3、SM100→flashinfer、HIP 仅 16/128 KV 头用 aiter 否则 triton、其余 triton：`python/sglang/srt/arg_groups/model_override_base.py:268-335`。
- 草稿/解析与后端构建：`resolve_attention_backend_strs` 在草稿 worker 且有 `draft_attention_backend` 时对两阶段统一覆盖并告警；构建按 resolve 结果创建（TBO/pdmux 另有包装）：`python/sglang/srt/model_executor/model_runner_components/attention_backend_setup.py:90-200`。

## 失效模式与反例

- **"No valid attention backend found"**：所有候选被拒；读取每后端 reasons，逐项对照 dtype/head dim/page size/MLA/稀疏/图/投机约束。
- **启动通过但仅投机解码错**：后端缺设备端 query len 查询能力或图支持不匹配；检查 draft override 与后端能力标志。
- **升级后 decode 变慢**：自动启发式回退到 Triton 或其他后端；打印实际选中后端、优先级列表与回退原因。
- **`--block-size` 警告**：用户强制 page size 与首选 kernel 冲突；移除显式 block size 或接受回退，并在容量计算中反映。
- **强制组合失败**：如 `trtllm_mla` + DCP + 投机解码被显式拒绝，应改选 cutedsl_mla/tokenspeed_mla，而非绕过检查。
- **非 MLA 模型指定 MLA 专用名**：工厂直接抛错；MLA 判定需与模型配置/压缩头维一致。

## 未验证项与限制

本卡未实测各后端在具体形状下的性能，启发式选择只代表源码作者的优先级与已知回退条件，不是本卡验证的性能结论；平台/版本差异会改变默认规则。固定快照外的新后端或旧 Wiki 中 vLLM 行号不纳入证据。

## 相关概念

- [Attention Architectures](attention-architectures.md)
- [Attention Kernel Families](attention-kernels.md)
- [Attention Data Layout](attention-data-layout.md)
- [CUDA Graph](../graph-compile/cuda-graph.md)
- [Runtime Graph Management](../graph-compile/runtime-graph-management.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.attention.backend-dispatch`（`knowledge/generic/mechanisms/attention/attention-backend-dispatch.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
