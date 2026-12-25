---
type: Concept
title: Hybrid KV and Recurrent State
description: 混合模型缓存状态：全注意力 KV、滑动窗口 SWA 与 Mamba/线性注意力状态在统一前缀树中的组件化存储、按组件驱逐与写时复制；SGLang v0522 UnifiedRadixCache 与树组件源码定位。
tags:
- task.design
- topic.kv_cache
- topic.model_architecture
- topic.architecture
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-unified-radix
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/unified_radix_cache.py#L175-L230
  locator: python/sglang/srt/mem_cache/unified_radix_cache.py#L175-L230
  role: primary
- key: sglang-component-type
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/unified_cache/component_type.py#L10-L31
  locator: python/sglang/srt/mem_cache/unified_cache/component_type.py#L10-L31
  role: primary
- key: sglang-component-base
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/unified_cache/components/base.py#L68-L95
  locator: python/sglang/srt/mem_cache/unified_cache/components/base.py#L68-L95
  role: primary
- key: sglang-unified-readme
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/unified_cache/components/README.md#L1-L80
  locator: python/sglang/srt/mem_cache/unified_cache/components/README.md#L1-L80
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/kv_cache.py
  role: evidence
  locator: hybrid_state
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/kv-cache-state/hybrid-state.md
  locator: knowledge/generic/mechanisms/kv-cache-state/hybrid-state.md
  role: reference
aliases:
- mechanism.kv-cache-state.hybrid-state
- Hybrid cache
- multi-group KV
- unified radix tree
- mixed attention
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: hybrid-model
  kind: doc
  section: 第一性原理与结构约束
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: hybrid_state
  note: 全注意力/SWA/递归状态组件化、按组件驱逐、SWA 窗口与检查点间隔公式；算例由脚本断言。
- id: hybrid-sglang-components
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-unified-radix
  - sglang-component-type
  - sglang-component-base
  - sglang-unified-readme
  locator: unified_radix_cache.py:175-230; component_type.py:10-31; components/base.py:68-95; components/README.md:1-80
  note: UnifiedRadixCache 组件构建、ComponentType、ComponentData 与组件说明可定位。
- id: hybrid-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: hybrid_state
  note: 递归状态按 token 切分、共享原地写、窗口错位、混合驱逐失衡与 tombstone 混淆。
---
## 问题与边界

现代模型常混合全注意力层、滑动窗口注意力（SWA）层与线性/循环层（Mamba2、Gated DeltaNet、KDA）。三者的缓存单位不同：全注意力按 token 保存 KV；SWA 只保留最近窗口，前缀可截断；线性注意力按请求保存固定大小递归状态，不能按 token 切分。若强行用单一按 token 的 radix 树管理，会出现状态无法定位、共享分支互相覆写或窗口外 KV 仍占容量的问题。本卡给出组件化缓存模型、截断/检查点边界与写时复制语义，并定位 SGLang v0522 的 UnifiedRadixCache 组件架构。

## 第一性原理与结构约束

- **组件身份**：每个节点按组件类型保存独立载荷：Full（全注意力 KV）、SWA（窗口内 KV）、Mamba（递归状态）等。节点可以拥有某些组件而没有另一些；缺失用空/tombstone 表示，不能把缺失当成零状态。
- **可组合寻址**：统一前缀树按 token 键共享结构，但每个组件决定自己在该节点上的有效载荷。全注意力可以从共同前缀任意分叉；SWA 只依赖最近 \(W\) 个 token，因此可跨越窗口边界复用；Mamba 状态是整段前缀的函数，共享节点上的状态只能只读共享，分叉后必须复制（copy-on-write）或从检查点重放。
- **按组件驱逐**：不同组件占用不同池（设备 KV 页 vs 递归槽位），驱逐必须按组件分别释放并可独立选择层；一个组件释放不代表整节点消失。
- **存储分层标记**：组件数据可同时有设备值与主机备份（host value）、锁引用与会话引用，驱逐层可选 DEVICE/HOST/ALL。

SWA 有效窗口：若节点前缀长度 \(p\)，分叉后新序列只需保留最后 \(W\) 个 token 的 KV，前 \(p-W\) 个 token 的 SWA 载荷可丢弃；但全注意力仍可能需要全部前缀，故不能对整节点一刀切。

递归状态检查点：设状态体积 \(S\)、检查点间隔 \(d\) token，则 \(T\) token 前缀需 \(\lceil T/d\rceil+1\) 份状态；间隔越小恢复重放越短、存储越大。若从最近检查点恢复，最多重放 \(d\) 个 token。

## 数值算例

设 8 层全注意力（32 头、d=128、bf16）与 24 层 Mamba-2（32 头、head_v=64、state=128、卷积窗 4、卷积维 4）：全注意力每 token \(8\times2\times32\times128\times2=131072\) B = 128 KiB；每 Mamba 槽位 bf16 状态 \(24\times32\times64\times128\times2=12582912\) B = 12 MiB，int8 为 6 MiB，卷积窗 24576 B（24 KiB）。4096 token 的全注意力 KV 为 512 MiB；若每 64 token 存一份 int8 检查点，需 65 份 × (6 MiB + 24 KiB) ≈ 391.5 MiB。由 `kv_cache.py::hybrid_state` 断言核对；真实模型层配置不同，需按实际形状重算。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- 统一入口：`python/sglang/srt/mem_cache/unified_radix_cache.py:175-230` 的 `UnifiedRadixCache` 根据参数构建 `components: dict[ComponentType, TreeComponent]`，记录 `is_swa_enabled`、`is_mamba_enabled`、窗口大小与额外 Mamba 缓冲开关，并把树结构与 LRU/大小/可驱逐叶管理交给 `TreeCore`。
- 组件类型：`python/sglang/srt/mem_cache/unified_cache/component_type.py:10-31` 定义 `ComponentType`（FULL、SWA、MAMBA、C128、AUXILIARY_SWA）；整数枚举便于按组件下标存储。
- 组件载荷与驱逐层：`unified_cache/components/base.py:68-95` 的 `ComponentData` 含 `value`、`lock_ref`、`metadata`、`host_value`、`host_lock_ref`、`session_ref` 等字段；`EvictLayer` 支持 DEVICE/HOST/ALL 位组合。
- 组件语义说明：`unified_cache/components/README.md:1-80` 说明 Full/SWA/Mamba 组件、空/tombstone 语义与写时复制等设计；具体组件类见 `components/full.py`、`swa.py`、`mamba.py`，树核心在 `unified_cache/unified_tree_core.py`。

## 失效模式与反例

- **把 Mamba 状态当按 token KV**：试图按 token 切片/部分驱逐递归状态会破坏状态语义；只能整槽保存、检查点重放或复制。
- **共享节点原地修改**：多个请求共享同一前缀节点状态时，在没有 COW/锁的情况下原地写入导致另一请求输出错误。
- **跨窗口错误复用**：SWA 分叉处若保留超过窗口或窗口错位（未考虑窗口轴布局）会读到已滑出的位置。
- **混合驱逐失衡**：只回收全注意力 KV 而不释放 Mamba 槽位，空闲字节看似够但请求仍因无槽阻塞；容量统计需按组件分别核对。
- **tombstone 当零值**：组件缺失与真实零状态混淆，导致前缀匹配错误或加载无效状态。

## 未验证项与限制

本卡未运行混合模型推理或统一树正确性测试；算例采用假设层配置。统一缓存后续重构可能改变具体组件实现与行号，本卡仅固定到提交 `dab23465`；不声称某硬件组合已验证。

## 相关概念

- [Recurrent State Pool](recurrent-state-pool.md)
- [Prefix Cache and Radix Tree](prefix-cache.md)
- [Eviction and Admission](eviction-admission.md)
- [KV Layout and Addressing](kv-layout-addressing.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.kv-cache-state.hybrid-state`（`knowledge/generic/mechanisms/kv-cache-state/hybrid-state.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
