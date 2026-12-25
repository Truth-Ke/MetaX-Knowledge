---
type: Concept
title: Token Dispatch
description: MoE token 分发：扩展路由布局、对齐上界、EP 跨 rank all-to-all 流量、-1 丢弃哨兵与本地专家映射；SGLang v0522 StandardDispatcher/DeepEP 输出与 BaseDispatcher 源码定位。
tags:
- task.design
- topic.parallelism
- topic.data_movement
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-dispatch-base
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/base.py#L273-L315
  locator: python/sglang/srt/layers/moe/token_dispatcher/base.py#L273-L315
  role: primary
- key: sglang-dispatch-base-cls
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/base.py#L327-L380
  locator: python/sglang/srt/layers/moe/token_dispatcher/base.py#L327-L380
  role: primary
- key: sglang-dispatch-standard
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/standard.py#L66-L263
  locator: python/sglang/srt/layers/moe/token_dispatcher/standard.py#L66-L263
  role: primary
- key: sglang-dispatch-deepep
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/deepep.py#L140-L200
  locator: python/sglang/srt/layers/moe/token_dispatcher/deepep.py#L140-L200
  role: primary
- key: sglang-dispatch-deepep-cls
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/deepep.py#L1148-L1309
  locator: python/sglang/srt/layers/moe/token_dispatcher/deepep.py#L1148-L1309
  role: primary
- key: sglang-moe-args
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/exec_.py#L778-L850
  locator: python/sglang/srt/arg_groups/fields/exec_.py#L778-L850
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/moe.py
  role: evidence
  locator: token_dispatch
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/moe/token-dispatch.md
  locator: knowledge/generic/mechanisms/moe/token-dispatch.md
  role: reference
aliases:
- mechanism.moe.dispatch
- MoE Dispatch
- Token Permutation
- All-to-All Dispatch
- DeepEP
- Allgather ReduceScatter
- Token 分发
- 令牌分发
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: dispatch-layout-model
  kind: doc
  section: 第一性原理与数据布局
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: token_dispatch
  note: 扩展行、对齐上界、跨 rank 流量与 TOKEN_TOPK/EXPANDED 布局；算例由脚本断言。
- id: dispatch-sglang-api
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-dispatch-base
  - sglang-dispatch-base-cls
  - sglang-dispatch-standard
  - sglang-dispatch-deepep
  - sglang-dispatch-deepep-cls
  - sglang-moe-args
  locator: token_dispatcher/base.py:273-315,327-380; standard.py:66-263; deepep.py:140-200,1148-1309; fields/exec_.py:778-850
  note: 分发/组合协议、Standard 本地映射与 -1 哨兵、DeepEP 输出与状态机、A2A 参数可定位。
- id: dispatch-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: token_dispatch
  note: 全局/本地 id 混用、-1 泄漏、容量/scale 不匹配与流量低估。
---
## 问题与边界

路由后每个 token 有 \(k\) 条专家路由。若专家分散在多个 EP rank，必须把 token 隐状态（或量化后的激活）发送到拥有目标专家的 rank，并把每 rank 收到的行整理成组 GEMM 可用布局。开销来自：扩展行数 \(T\cdot k\)、跨 rank 网络流量、对齐/填充、量化与 scale 传递，以及本地专家编号映射。若后端支持全局专家编号可直接跳过本地映射，否则越界/错误专家会成为静默错误。本卡推导分发布局与流量，并定位 SGLang v0522 分发器。

## 第一性原理与数据布局

- **扩展行**：\(T\) token 路由到 \(k\) 专家产生 \(R=T\cdot k\) 条路由行（含可能的 padding/drop 行）。每条有效路由携带 \(H\) 维激活（bf16 为 \(2H\) 字节，量化后按 dtype+scale 减少）。
- **对齐填充**：分组 GEMM 通常要求每个专家行块按 block size 对齐，经典上界为 \(T k + E_{local}(B-1)\)；masked 布局按容量 \(M_{cap}\) 分配并携带 `masked_m`/`expected_m`。
- **跨 rank 流量**：若各 rank 持有大致均匀的专家，一条路由命中远端 rank 的概率近似 \((EP-1)/EP\)，网络载荷约 \(\frac{EP-1}{EP}\cdot T k H b\)（未计协议头、scale 与重排）。每 rank 平均收到 \(Tk/EP\) 行。
- **布局类型**：`RoutewiseLayout.TOKEN_TOPK` 保持每个接收 token 的 \([T,K,H]\) 与权重 \([T,K]\)，由模型层归约到 \([T,H]\) 后再 combine；`EXPANDED` 为 \([R,H]\) 与每行权重，模型层保持行位置，由 combine 映射回原 token 求和。二者决定 combine 前是否已经按 token 规约。
- **丢弃哨兵**：无效/非本地路由用 `-1` 标记，后续 runner 必须跳过或清零；`-1` 不能流进期望本地 id 的 kernel。

## 数值算例

\(T=64\)、\(k=2\)、\(H=4096\)、bf16（2 字节）：扩展行 \(R=128\)，扩展激活 \(128\times4096\times2=1\) MiB。设本 rank 有 8 个本地专家、对齐块 16，则对齐上界 \(128+8\times15=248\) 槽。8 个 EP rank 均匀时每 rank 平均收 16 行，跨 rank 流量约 \(1\text{ MiB}\times7/8=0.875\) MiB（即 917504 B）。若 2 条路由被标 `-1`，有效行为 126。由 `moe.py::token_dispatch` 断言核对。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- **分发器基类与布局**：`python/sglang/srt/layers/moe/token_dispatcher/base.py:273-315` 定义 `CombineInputFormat`、`RoutewiseLayout`（TOKEN_TOPK 与 EXPANDED 语义）与 `RoutewiseCombineInput`；`:327-380` 的 `BaseDispatcher` 抽象 `dispatch(hidden_states, topk_output)`/`combine(combine_input)` 并提供 pre/post hooks 与 `overlap_args` 设置。
- **本地/无 A2A 路径**：`token_dispatcher/standard.py:66-95` 定义 `StandardDispatchOutput`/`StandardCombineInput`；`:136-249` 的 `StandardDispatcher.dispatch` 在 FP4 all-gather 路径先量化再做 `all_gatherv`，EP>1 且后端不自行处理全局 id 时构建 `local_expert_mapping`（本地路由专家映射到本地 id，非本地为 -1，共享专家列单独映射），并把 DP padding 行掩成 `-1`；`skip_local_expert_mapping` 列出内部处理 EP 的后端。`:251-263` 的 `combine` 对 FP4 all-gather 路径做 `reduce_scatterv`。
- **DeepEP 布局**：`token_dispatcher/deepep.py:140-200` 定义 `DeepEPNormalDispatchOutput`（含 `num_recv_tokens_per_expert`、`reorder_topk_ids`、`seg_indptr`）与 `DeepEPLLDispatchOutput`（`masked_m`、`expected_m`）以及对应 combine 输入；`:1148-1309` 的 `DeepEPDispatcher` 用 `dispatch_a/dispatch_b`、`combine_a/combine_b` 与 `_Stage` 状态机组织正常/低延迟实现，并按 extend 批选择实现模式。
- **配置入口**：`python/sglang/srt/arg_groups/fields/exec_.py:778-825` 列出 `--moe-a2a-backend` 可选值（none、deepep、mooncake、nixl、mori、deepep_v2 等）及 `deepep_v2_mode`；`:840-850` 给出 `deepep_mode`（auto/normal/low_latency）与输出 dtype 选项。

## 失效模式与反例

- **全局/本地 id 混用**：已做本地映射又传本地 id 给接受全局 id 的 kernel（或反之）会读错专家权重。
- **`-1` 哨兵泄漏**：padding/drop 行未跳过，进入 GEMM 或 combine 后污染输出或越界。
- **对齐容量不足**：按 \(Tk\) 精确分配而忽略 \(E_{local}(B-1)\) 或 masked 容量，写入越界或丢行；容量过大则浪费计算与显存。
- **量化 scale 与激活不同步**：只在发送端量化但接收端缺 scale 或 block 布局不一致，导致数值错误。
- **跨 rank 流量被低估**：用本地扩展大小估算带宽而忽略 \((EP-1)/EP\) 倍网络流量，高 EP 下 dispatch 成为瓶颈。
- **DP all-gather 与序列并行假设冲突**：把本地 token 数当作全局 token 数，或 padding 行未掩码导致额外计算。

## 未验证项与限制

本卡未运行 EP all-to-all 或 DeepEP 实验；带宽数值为均匀路由假设下的解析推导，真实分布、量化 dtype、网络拓扑与协议头会改变结果。DeepEP 具体实现依赖外部库与硬件，不作 MetaX 支持声明。

## 相关概念

- [Router and Expert Selection](router-expert-selection.md)
- [Expert Compute](expert-compute.md)
- [Combine](combine.md)
- [MoE Pipeline](moe-pipeline.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.moe.token-dispatch`（`knowledge/generic/mechanisms/moe/token-dispatch.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
