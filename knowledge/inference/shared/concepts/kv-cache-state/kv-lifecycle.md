---
type: Concept
title: Request KV Lifecycle
description: 请求 KV 生命周期：页引用计数/容量守恒/先写后读与复用不变量、抢占重算与主机恢复代价；SGLang v0522 ReqKvInfo、release_kv_cache、请求槽池与批量释放源码定位。
tags:
- task.design
- topic.kv_cache
- topic.memory
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-reqkv
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_batch.py#L926-L1000
  locator: python/sglang/srt/managers/schedule_batch.py#L926-L1000
  role: primary
- key: sglang-reqpool
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/memory_pool.py#L375-L470
  locator: python/sglang/srt/mem_cache/memory_pool.py#L375-L470
  role: primary
- key: sglang-release
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/common.py#L378-L420
  locator: python/sglang/srt/mem_cache/common.py#L378-L420
  role: primary
- key: sglang-free-group
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/allocator/base.py#L202-L225
  locator: python/sglang/srt/mem_cache/allocator/base.py#L202-L225
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/kv_cache.py
  role: evidence
  locator: kv_lifecycle
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/kv-cache-state/kv-lifecycle.md
  locator: knowledge/generic/mechanisms/kv-cache-state/kv-lifecycle.md
  role: reference
aliases:
- mechanism.kv-cache-state.lifecycle
- KV ownership
- KV append/release
- preemption and recompute
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: kvlife-invariants
  kind: doc
  section: 第一性原理与不变量
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: kv_lifecycle
  note: 引用计数/容量守恒/先写后读与抢占重算恢复界；算例由脚本断言。
- id: kvlife-sglang-release
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-reqkv
  - sglang-reqpool
  - sglang-release
  - sglang-free-group
  locator: schedule_batch.py:926-1000; memory_pool.py:375-470; common.py:378-420; allocator/base.py:202-225
  note: ReqKvInfo、请求槽池、统一释放与批量 free group 可定位。
- id: kvlife-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: kv_lifecycle
  note: use-after-free、漏释放、重复释放与抢占抖动是边界。
---
## 问题与边界

KV 页在请求预填充/解码追加、前缀缓存共享、抢占重算、abort/完成释放与传输在途期间反复转移所有权。若释放过早（读者仍在用）、释放漏掉（页泄漏）或重复释放，会出现负载下输出垃圾、空闲请求却 "No free blocks"、容量与活跃请求不一致。本卡给出行级所有权/容量不变量、先写后读顺序、抢占重算 vs 恢复边界，并定位 SGLang v0522 生命周期源码。

## 第一性原理与不变量

- **所有权/引用计数**：页有效当 `ref_cnt = active readers + prefix-cache refs + in-flight transfer refs`；每个持有者释放恰好一次，归零后才可回收/重用。
- **容量守恒**：`free = total - active - prefix_cached - reserved - in_flight_transfer`。连接器/传输在请求结束后仍可能持页，故"请求完成"不等于"页可立即释放"。
- **追加与可见性**：token 槽位必须先分配并在前向计算 KV 前写入映射；KV 写完成（或事件同步）后读者才能读该槽。抢占时若在途前向仍读旧槽，释放必须先等待或延后。
- **复用与保护**：被前缀缓存/在途请求引用的页不可驱逐；释放请求槽与释放 token 页必须同时完成，否则出现悬空映射。

**抢占代价**：重算 \(T\) token 预填充约 \(2P_{model}T/F\)；从主机恢复 KV 约 \(T\cdot KV_{token}/BW_{H2D}\)。当 \(BW\) 高且 \(T\) 大时恢复更省，但需主机备份与传输缓冲；否则重算。

## 数值算例

容量：总页 1000，活跃 400、前缀缓存 300、预留 50、传输在途 20 → 空闲 \(1000-400-300-50-20=230\) 页。引用计数 2 → 释放两次到 0；第三次即下溢/错误。抢占一个 2048 token 请求（7B 模型、假设 300 TFLOP/s、KV 128 KiB/token）：重算 \(2\times7e9\times2048/300e12=95.57\) ms；主机恢复 256 MiB 经 25 GB/s 约 10.74 ms（不含同步/重排）。数值由 `kv_cache.py::kv_lifecycle` 断言核对。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- `ReqKvInfo` 封装请求 KV 长度/分配/提交/截断/保护状态（allocate/commit/truncate/protect 等字段与方法）：`python/sglang/srt/managers/schedule_batch.py:926-1000`。
- 请求槽池 `ReqToTokenPool` 提供 `alloc`/`free` 与请求到 token 槽映射；第 0 行保留给图填充：`python/sglang/srt/mem_cache/memory_pool.py:375-470`。
- 统一释放入口 `release_kv_cache(req, tree_cache, checkpoint=...)` 供完成/中止路径共用：`python/sglang/srt/mem_cache/common.py:378-420`。
- 批量释放 `free_group_begin`/`free_group_end` 在调度 pass 内合并/延后真正归还空闲页：`python/sglang/srt/mem_cache/allocator/base.py:202-225`。

## 失效模式与反例

- **负载下输出垃圾**：释放后仍被在途前向读取（use-after-free）；核对释放时机是否等前向/事件完成，以及抢占时是否等待在途步。
- **空闲请求却无空页**：请求完成漏释放行或连接器未确认释放；比较活跃请求行数与池使用量。
- **重复释放/下溢**：同一页由多个引用者各自释放或释放次数不匹配；检查引用计数与所有权。
- **abort 后显存不降**：终态清理漏掉请求槽或页；检查完成/断连统一释放路径。
- **抢占抖动**：高并发下频繁抢占重算使 TPOT/TTFT 抖动；需扩 KV 池、降并发或启用主机备份/前缀缓存复用。
- **释放顺序错误**：先归还空闲页后被仍在途传输/前缀树引用；需 deferred/free group 延迟释放。

## 未验证项与限制

本卡未运行调度/释放压力测试，数值为解析推导；不同存储层（HiCache/连接器）的在途引用规则需按实际配置核对。旧 Wiki 引用的 `managers/req.py` 在固定树不存在（`ReqKvInfo` 实际在 `schedule_batch.py` 与 `Req` 同文件），以本卡定位为准。

## 相关概念

- [Paged KV Allocation](paged-kv-allocation.md)
- [Request KV Lifecycle](kv-lifecycle.md)
- [Prefix Cache and Radix Tree](prefix-cache.md)
- [KV Offload and Tiering](cache-offload-tiering.md)
- [Eviction and Admission](eviction-admission.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.kv-cache-state.lifecycle`（`knowledge/generic/mechanisms/kv-cache-state/kv-lifecycle.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
