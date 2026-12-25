---
type: Concept
title: 张量并行（Tensor Parallelism）
description: 把每层矩阵按 TP 宽度切到多卡，权重显存与单层计算按 TP 降，但每层引入 all-reduce/all-gather 通信与同步。
tags:
- task.design
- topic.parallelism
- topic.data_movement
- topic.memory
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_tensor-parallelism
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] tensor-parallelism
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### tensor-parallelism
- key: sg-parallel-tp
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/parallel.py#L43-L57
  locator: python/sglang/srt/arg_groups/fields/parallel.py:L43-L57
- key: sg-parallel-state
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/parallel_state.py#L252-L284
  locator: python/sglang/srt/distributed/parallel_state.py:L252-L284
- key: sg-tp-allreduce
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/parallel_state.py#L184-L214
  locator: python/sglang/srt/distributed/parallel_state.py:L184-L214
- key: vllm-patch-parallel-state
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/parallel_state.py#L17-L28
  locator: vllm_metax/patch/bugfix/parallel_state.py:L17-L28
- key: vllm-all2all
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/distributed/device_communicators/all2all.py#L18-L48
  locator: vllm_metax/distributed/device_communicators/all2all.py:L18-L48
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/parallelism/tensor-parallelism.md
  locator: knowledge/generic/mechanisms/parallelism/tensor-parallelism.md
aliases:
- mechanism.parallelism.tp
- TP
- Tensor Parallelism
- 张量并行
- TP 张量并行
- 张量并行（Tensor Parallelism）
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: principle
  kind: doc
  section: 第一性原理与推导
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_tensor-parallelism
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_tensor-parallelism
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-parallel-tp
  - sg-parallel-state
  - sg-tp-allreduce
  locator: python/sglang/srt/arg_groups/fields/parallel.py:L43-L57; python/sglang/srt/distributed/parallel_state.py:L252-L284; python/sglang/srt/distributed/parallel_state.py:L184-L214
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-patch-parallel-state
  - vllm-all2all
  - pin-audit
  locator: vllm_metax/patch/bugfix/parallel_state.py:L17-L28; vllm_metax/distributed/device_communicators/all2all.py:L18-L48
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

TP 对线性层做列/行切分：权重按 TP 分片，每卡只存 `1/TP` 权重；前向在行并行层后需要 all-reduce（或 all-gather）合并部分和。

- 权重算例（与 `derive_checks.py` 一致）：单层 MLP 可取 3 个矩阵 `d=8192, d_ff=28672, bf16`，权重字节 `3×8192×28672×2 = 1.3125 GiB`；`TP=8` 时每 rank 约 `168 MiB/层`（未计 attention/norm/嵌入）。
- 激活通信算例：`T=512, d=8192, bf16` 单张激活 `8 MiB`；ring all-reduce 每 rank 收发 `2×(7/8)×8 = 14 MiB`；若假设 100 GB/s，仅体积项约 `0.147 ms`（假设值）。TP 越大，权重分片越细，但每层 collective 频率/字节或小消息延迟成为约束。
- 临界条件：当单卡放不下权重/单层算力不足时 TP 必要；当 TP 增大到每卡矩阵 M/N 很小、all-reduce 固定延迟占主导时，继续加 TP 的边际收益下降。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang `tp_size` 是张量并行度字段；`GroupCoordinator` 统一管理 TP/world 等进程组的 all-reduce/all-gather 等通信入口 （SGLang pin，`python/sglang/srt/arg_groups/fields/parallel.py:L43-L57`） （SGLang pin，`python/sglang/srt/distributed/parallel_state.py:L252-L284`）。
- **假设 [已核对-源码]**：SGLang 提供 `inplace_all_reduce` 等自定义/注册通信入口（group_name 选择通信组），说明 TP 通信可按组/后端走不同实现 （SGLang pin，`python/sglang/srt/distributed/parallel_state.py:L184-L214`）。
- **反例（TP 不是越大越好）**：每层多次 all-reduce 的延迟、跨节点链路变慢、以及 attention/KV 头被切得过细（GQA KV 头少于 TP 时复制/浪费）会让 TP 扩展饱和甚至变差；需要配合 DPA/CP 等机制。
- **反例（框架补丁边界）**：vLLM-metax 的 `parallel_state.py` patch 关闭了 PP 路径的 send/recv all-gather 优化以规避 MACA 陷阱，说明某些 TP/PP 通信优化在特定平台会被禁用；不能假设所有组通信都走最快路径 （vLLM-metax pin，`vllm_metax/patch/bugfix/parallel_state.py:L17-L28`）。
- **未验证边界**：未测 MetaX 卡上 TP 扩展效率；14 MiB/0.147 ms 只是算术示例，实际还受 ring 步数、延迟、拓扑、并发与其他维度影响。

## 机制与数据流

1. 线性层权重按输出维（列并行）或输入维（行并行）切成 TP 份，每 rank 只加载对应分片；词表/嵌入可能另有并行方式。
2. 前向时各 rank 计算本地部分结果；行并行输出需 all-reduce 合并，序列并行/特定布局可能用 all-gather/reduce-scatter 替代。
3. 采样/logits 与输出通常在特定 rank 汇总或通过 TP 通信完成；KV 头也按 TP 切分（或复制）以配合注意力。
4. 通信与计算可被 microbatch/overlap 调度部分隐藏，但依赖/同步仍需满足。

## SGLang 实现证据（pin dab23465）

- `tp_size` 字段定义于并行配置 （SGLang pin，`python/sglang/srt/arg_groups/fields/parallel.py:L43-L57`）；`GroupCoordinator` 承载 TP/world 等进程组 （SGLang pin，`python/sglang/srt/distributed/parallel_state.py:L252-L284`）；`inplace_all_reduce` 等提供按组通信入口 （SGLang pin，`python/sglang/srt/distributed/parallel_state.py:L184-L214`）。
- 具体层切分与 MLA/attention 后端随模型不同；本卡不展开所有模型实现。
- 以上为 pin 源码结构，未运行 TP 基准。

## vLLM-metax 实现证据（pin 2b99eff7）

- 插件 patch 对 `GroupCoordinator._should_use_all_gather` 返回 False，注释说明为规避 MACA 上记录的 PP send/recv all-gather 陷阱，且该替换对所有使用该路径的模型生效 （vLLM-metax pin，`vllm_metax/patch/bugfix/parallel_state.py:L17-L28`）。
- 插件 `MacaAgRsAll2AllManager` 等替代部分 all2all 管理路径（见 data-parallelism/communication-metrics 卡） （vLLM-metax pin，`vllm_metax/distributed/device_communicators/all2all.py:L18-L48`）。
- 上游 vLLM TP 配置/切分核心不在本 pin；不对其行号断言。

## 配置与对照

- SGLang：`tp_size`（`--tensor-parallel-size`）及并行约束（`tp_size % (attn_dp×attn_cp)==0` 等，见 parallelism-composition）（SGLang pin，`python/sglang/srt/arg_groups/fields/parallel.py:L43-L57`）。
- 对照：TP 切单层权重/头，带每层 collective；PP 切层集合，带点对点激活；DP 复制副本；EP 切专家；CP/DCP 切序列。
- 选择建议：优先保证单层权重能放下且 TP 通信域在同一高速拓扑域；若 attention 头数成为瓶颈，考虑 DPA/CP 而非单纯加 TP。

## 诊断与限制

- 症状：增大 TP 后 TPOT 升高 → 检查每层 all-reduce 次数/字节、小消息延迟、TP 是否跨节点、是否与 DPA/CP/PP 组合产生额外同步。
- 限制：不声明任何 MetaX 卡上的 TP 性能或可用 TP 值；权重/通信算例未包含 attention/norm/嵌入、padding 与 kernel 利用率。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.parallelism.tp`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/parallelism/tensor-parallelism.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `parallelism` / `tp`
- 旧结构化字段（历史）：`domain=parallelism`；`family=tensor-parallel`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-02'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/380170038e05cf81953c29d7e8ed789e048b6434>
- <https://github.com/vllm-project/vllm/commit/5e51c0ca1041168de7aa9e096982aebaeebabd38>
- <https://github.com/vllm-project/vllm/commit/1077638523987ce80e468b1017dc9fb054b735fc>
- <https://github.com/sgl-project/sglang/commit/4c5130ac5ab9ff8446cddd9fbaddfa4b45153206>
- <https://github.com/sgl-project/sglang/commit/25c83fff6a80d9e3d2749f2ead122f96fdc127e9>
- <https://github.com/sgl-project/sglang/commit/562b661e0e7bd1d255a114a3fa09022538c1e352>
- <https://github.com/sgl-project/sglang/commit/009b167f109a396edaf6af801034b99f5010afca>
- <https://github.com/vllm-project/vllm/commit/5c91039c41bc0b6a4a4ab2dc5f62115946e38a30>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `tensor-parallelism` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-parallel-tp`：SGLang `python/sglang/srt/arg_groups/fields/parallel.py:L43-L57`（tensor parallelism size）。
- `sg-parallel-state`：SGLang `python/sglang/srt/distributed/parallel_state.py:L252-L284`（process group coordinator for TP/world collectives）。
- `sg-tp-allreduce`：SGLang `python/sglang/srt/distributed/parallel_state.py:L184-L214`（custom/allreduce entry points used by TP groups）。
- `vllm-patch-parallel-state`：vLLM-metax `vllm_metax/patch/bugfix/parallel_state.py:L17-L28`（MACA GroupCoordinator override for PP all-gather workaround）。
- `vllm-all2all`：vLLM-metax `vllm_metax/distributed/device_communicators/all2all.py:L18-L48`（MetaX specialized all-gather/reduce-scatter path）。
