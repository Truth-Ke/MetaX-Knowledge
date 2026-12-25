---
type: Optimization
title: 不规则工作的负载均衡
description: MoE、ragged attention、grouped GEMM 的 block 工作量差异大，GPU 由最慢 block 决定完成时间；记录静态/工作队列/分段/拆分模式、测量指标与在 C500 的验证要求。
tags:
- task.optimization
- task.design
- topic.performance
- topic.parallelism
- topic.operators
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/load-balancing.md
  locator: wiki/techniques/load-balancing.md
- key: doc-gemm-optimization
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-gemm-optimization.md#L1-L22
  locator: sources/docs/metax-gemm-optimization.md#L1-L22
- key: repo-tileops-readme
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/tileops-metax/README.md#L1-L30
  locator: sources/repos/tileops-metax/README.md#L1-L30
- key: repo-mcoplib-readme
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcoplib/README.md#L1-L27
  locator: sources/repos/mcoplib/README.md#L1-L27
- key: doc-mcoplib-gemm-tn-configure
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-gemm-tn-configure.md#L1-L30
  locator: sources/docs/mcoplib-gemm-tn-configure.md#L1-L30
- key: exp-c500-device-query
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L57-L117
  locator: sources/experiments/exp-c500-device-query.md#L57-L117
aliases:
- technique-load-balancing
- load-balancing
- tile-scheduling
- persistent-kernels
- moe
- tail-effect
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: load-balance-patterns
  kind: doc
  section: 调度模式与 MoE 特点
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - repo-tileops-readme
  - doc-mcoplib-gemm-tn-configure
  - exp-c500-device-query
  note: 不规则工作有静态 tile-per-block、persistent 原子工作队列（如 TileOPs grouped_gemm_persistent_maca 每 tile 对一个 global counter atomic_add，但该 MACA 文件在快照中被标为 orphaned 且未测 C500 原子开销）、按专家排序分段、重 tile 拆分四类；MoE 的 padding（num_tokens_post_padded）是真实工作量，filter_expert/-1 是正确性约束不是负载开关。
- id: load-balance-measure
  kind: doc
  section: 测量与反例
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - repo-mcoplib-readme
  - doc-gemm-optimization
  note: GPU 由最慢 block 决定，平均工作量不是正确指标；测量 per-block 时长分布、last-wave occupancy、最重 block 占比与 tail 占比（<5% 时负载均衡非优先）；atomic 每 tile 而非每 element，但 C500 atomic 部分仿真，须实测；小 kernel-M 产生更多更小 tile 使尾部更细，不保证总时间更短。
gaps: []
---
# 不规则工作的负载均衡

MoE、ragged attention、grouped GEMM 等不规则 kernel 中，不同 block 的工作量可能相差很大；GPU 的完成时间由最慢 block 决定，平均工作量不是正确指标。

## 调度模式与 MoE 特点

- **Static tile-per-block**：实现简单，但一个重 tile 会拖住最后 wave。
- **Persistent work queue**：固定 `104*k`（C500 有 104 AP）个 block 从计数器领取 tile 索引；重 tile 与轻 tile 重叠。KernelWiki 旧 Wiki 引用的历史片段来自 TileOPs `grouped_gemm_persistent_maca.py:125-133`（固定 commit 91622187 记录）：

```python
for _iter in T.serial(max_iters):
    if tx == 0:
        s_tile[0] = T.atomic_add(tile_counter[0], 1, return_prev=True)
    T.sync_threads()
    flat_id = s_tile[0]
    total = s_total[0]
    if flat_id < total:
```

该片段只展示每 tile 领取循环；它**不证明**调度均衡尾部、文件接入 live registry 或在 C500 上测过 atomic 成本。KernelWiki `sources/repos/tileops-metax/README.md` 明确把 `grouped_gemm_persistent` 列为 11 个 orphaned MACA 文件之一（快照中未接线）。
- **Sorted/segmented schedule**：按 token 数排序专家并分配连续段，需要 indptr/元数据预处理。
- **Split heavy tiles**：把 token 很多的专家拆到多个 block 再归约（额外归约流量需计入代价）。

```text
// 概念示意（非逐字）:
for (int tile = atomicAdd(counter, 1); tile < num_tiles; tile = atomicAdd(counter, 1)) {
    process(tile);
}
```

原子操作是 per-tile 而非 per-element，通常成本小于不均衡 tail；但 C500 的 atomic 部分为仿真实现（旧 Wiki 提醒），是否划算必须在 C500 实测，不能从 NVIDIA 经验照搬。

**MoE 具体点：**
- 专家 token 分布数据相关，最坏专家可能主导延迟。
- `num_tokens_post_padded` 含 padding；padding 对 kernel 是真实计算。
- Kernel-M 选择改变 M tile 数量：较小 kernel-M 产生更多更小 tile，尾部更细，但有更多 launch/metadata 开销。
- `filter_expert`/`-1` 专家 ID 是正确性约束（`filter_expert=False` 时参与计算的 ID 必须非负，尾部的 `-1` 在 `num_tokens_post_padded` 之后可能不同，见 KernelWiki `vllm-metax` 记录），不是负载均衡旋钮。

**Grouped/masked GEMM 元数据**：`doc-mcoplib-gemm-tn-configure` 记录 `MacaDefaultMaskedGroupedGemm` 的参考配置 CTA 128×128×256、warp 64×64×256、instruction 16×16×16，只是单个真实配置，非普适最优；对应 `.cu` 在快照中未发现 CMake/setup 构建引用，应标 source-reported/unbuilt。

## 测量与反例

- 测 **per-block 时长分布**，而不只是总时间。
- 记录 last-wave occupancy 与最重 block 占比。
- 计算 tail 时间占总时间比例；若 `< 5%`，负载均衡不是当前优先项。
- 反例：
  - 只看平均工作量/理论 FLOPS，会忽略最慢专家。
  - 把 TileOPs 历史 persistent 代码当已验证 C500 实现；其 MACA 文件在固定快照中是 orphaned，需接线与基准后才能声明。
  - 把 `filter_expert`/padding 当作可选性能开关；它们影响正确性与真实工作量。
  - 把 C500 的 AP=104 与 C600U 或 H200 SM 数混用；当前记录中 C500 运行时查询为 104 AP、wave 64。

## 参考与旧链接

- 旧 Wiki 页面：[load-balancing](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/load-balancing.md)（`technique-load-balancing`）
- 相关卡：[technique-persistent-kernels](persistent-kernels.md)、[technique-tail-effect](tail-effect.md)、[technique-grouped-gemm-persistent](grouped-gemm-persistent.md)、[pattern-moe-expert-imbalance](../runbooks/moe-expert-imbalance.md)
- 旧来源：`doc-metax-gemm-optimization`、`repo-tileops-readme`、`repo-mcoplib-readme`、`doc-mcoplib-gemm-tn-configure`
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`
