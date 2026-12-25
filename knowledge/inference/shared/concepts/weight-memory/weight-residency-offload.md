---
type: Concept
title: 权重驻留与卸载（Weight Residency & Offload）
description: 空闲时释放/卸载权重、KV 或运行时缓冲到主机或丢弃，唤醒时恢复；节省显存/腾出 KV 的代价是传输时间与主机内存，适合长空闲且链路带宽足够的场景。框架实现入口指向 SGLang v0522 字段卡与 vLLM-MetaX allocator/sleep 卡。
tags:
- task.optimization
- task.design
- topic.memory
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-21'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_weight-residency-offload
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] weight-residency-offload
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/weight-memory/weight-residency-offload.md
  locator: knowledge/generic/mechanisms/weight-memory/weight-residency-offload.md
aliases:
- mechanism.weight-memory.residency
- CPU offload
- expert offload
- weight paging
- sleep mode
- memory saver
- 权重卸载与休眠
- Sleep/Offload
- Weight Residency and Offload
- 权重驻留与卸载（Weight Residency & Offload）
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
  locator: derive_checks.py:check_weight-residency-offload
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_weight-residency-offload
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
gaps: []
---
## 第一性原理与推导

卸载/恢复权重的传输时间约 `weight_bytes / link_BW`（往返乘 2）；释放的空间可换成 KV token 数 `freed_bytes / KV_bytes_per_token`。只有当空闲/休眠时间足以摊薄往返传输或需要为其他任务腾出显存时，卸载才划算。

- 推导算例（与 `derive_checks.py` 一致）：14 GB 权重、假设 25 GB/s 主机链路 → 单程 `0.56 s`，往返 `1.12 s`；若空闲 1h，占比约 `0.00031`（0.031%）。释放 14 GiB 空间按 256 KiB/token 计约 `57,344` 个 KV token 容量（注意 GB/GiB 换算，算例按 GiB 字节数计算）。若链路慢/频繁切换或主机内存不足，传输与换页成本会放大。

## 适用条件、反例与假设核验

- **适用条件**：请求可等待恢复时间（空闲/维护/扩缩容/多租户切换），且主机内存与链路带宽足以承担权重或状态的往返传输；释放的显存能换来足够的 KV 容量或同卡另一任务空间。
- **反例（卸载总是更省）**：卸载后请求不能立即服务；唤醒需传回权重（延迟尖峰）；若空闲短或切换频繁，传输开销超过收益。权重卸载释放 KV 空间不等于可立即恢复活跃服务。
- **反例（释放显存=释放全部状态）**：不同实现/级别可能保留运行时、图池或通信器身份；不能假设“sleep”会彻底销毁所有状态或所有分配都被备份，需核对对应实现卡的标签/级别语义。
- **反例（主机内存无限/链路独占）**：CPU offload 需要足够 host RAM/带宽；多进程/多副本同时卸载会争抢 PCIe/主机内存带宽；GPU 侧 KV 被换出/重算还涉及调度。
- **未验证边界**：14GB/25GB/s/1h 均假设；未测 MetaX 主机链路唤醒延迟、具体 allocator sleep 行为或各 level 的显存释放量；不声明具体吞吐/恢复时间。

## 机制与数据流

1. 空闲/维护/扩缩容触发 sleep/offload 或释放占用：按配置的 level/tags 选择卸载（权重、runtime、cudagraph、KV 等）到 CPU 或 discard。
2. 传输/分配：以 tagged allocator（如 cumem）把设备分配标记并按 tag 睡眠；可选 CPU backup 保存主/草稿权重；保留通信器身份/拓扑。
3. 唤醒/恢复：`wake_up`/resume 将权重/状态传回并重建/恢复分配；恢复后可能需预热/图重放；服务重新接纳请求。
4. 与调度/容量协同：释放显存可让其他任务/更多 KV 使用，但重新分配需避开碎片与头部预留；若使用 CPU offload 分层权重，前向时还需按 group/prefetch 传回热点层。
5. 观测：sleep/wake 耗时、释放/恢复的显存与 tag、host 内存占用、链路带宽、请求不可用窗口/尾延迟。

## 框架实现入口

本卡只保留跨框架成立的机制与推导；具体框架/分支/fork 的字段与 allocator 语义已移入对应技术路径卡片：

- **SGLang v0522（MetaX fork，pin `dab23465`）**：CPU offload 与 memory saver / 权重 CPU 备份字段声明见 [SGLang v0522 卸载与内存占位释放字段](../../../sglang/guides/offload-memory-saver.md)。
- **vLLM-MetaX（pin `2b99eff7`）**：`MacaMemBackend` 挂起级别、`CuMemAllocator` 标签/offload/discard/wake 语义与 allocator 重定向链路见 [vLLM-MetaX 睡眠模式与 allocator](../../../vllm/concepts/sleep-mode-memory/sleep-and-wake.md)；插件入口见 [vLLM-MetaX 插件入口点](../../../vllm/guides/plugin-registration/entrypoints.md)。

原卡中的 `sglang-pin`、`vllm-pin` 实现 claim 已分别归属上述卡片；通用推导与适用条件仍在当前卡。

## 诊断与限制

- 症状：唤醒后首请求延迟很高 → 查权重传回/分配恢复/预热与链路带宽；确认是否 level/配置仅保留部分状态。
- 症状：显存释放不如预期 → 查 level/tag 语义（runtime/cudagraph/weights 保留策略）与 allocator tag 覆盖。
- 限制：算例为假设链路与权重大小；不声明 MetaX 卸载/恢复性能、主机内存需求或最佳 sleep level；不把上游调度行为当本 pin 证据。

## 相关卡片

- [vLLM-MetaX 睡眠模式与 allocator](../../../vllm/concepts/sleep-mode-memory/sleep-and-wake.md)
- [SGLang v0522 卸载与内存占位释放字段](../../../sglang/guides/offload-memory-saver.md)
- [KV Cache 与状态管理](../kv-cache-state/index.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.weight-memory.residency`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/weight-memory/weight-residency-offload.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `weight` / `memory` / `residency`
- 旧结构化字段（历史）：`domain=weight-memory`；`family=weight-residency`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/6831650c40ac3a34f049e285d9ad6b87daddbe00>
- <https://github.com/vllm-project/vllm/commit/5e56e9af2aaede223a5f723cba88fa35999ac813>
- <https://github.com/vllm-project/vllm/commit/afb35f85e7e25720a9acb656d0b20b20d33ffcd0>
- <https://github.com/sgl-project/sglang/commit/2600fc0d47c97c2152678e23cb53d5077acd1585>
- <https://github.com/sgl-project/sglang/commit/8e7601ae4a48c1127afd1bcdccf0a0ad61dbf043>
- <https://github.com/sgl-project/sglang/commit/8a0edcf799d06bdee8832356d382495e7fb50f22>
- <https://github.com/sgl-project/sglang/commit/88a44c1adb333412db119647c3da72079f8db5ff>
- <https://github.com/sgl-project/sglang/commit/b6e1401f2fb6ac7e5c4f611a462491b0fea8453b>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `weight-residency-offload` 与 `results.txt`。框架实现证据已移至 [vLLM-MetaX 睡眠模式与 allocator](../../../vllm/concepts/sleep-mode-memory/sleep-and-wake.md) 与 [SGLang v0522 卸载与内存占位释放字段](../../../sglang/guides/offload-memory-saver.md)。
