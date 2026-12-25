---
type: Concept
title: Recurrent State Pool
description: 循环状态池：Mamba2/GDN/KDA 的每请求固定大小槽位、槽 0 保留、int8 检查点池与写时复制恢复、容量与重算代价；SGLang v0522 MambaPool、MambaCheckpointPool、MambaSlotAllocator 源码定位。
tags:
- task.design
- topic.kv_cache
- topic.memory
- topic.architecture
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-mamba-pool
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/memory_pool.py#L504-L620
  locator: python/sglang/srt/mem_cache/memory_pool.py#L504-L620
  role: primary
- key: sglang-mamba-alloc
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/allocator/mamba.py#L30-L55
  locator: python/sglang/srt/mem_cache/allocator/mamba.py#L30-L55
  role: primary
- key: sglang-mamba-ckpt-doc
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/mamba_checkpoint_pool.py#L16-L35
  locator: python/sglang/srt/mem_cache/mamba_checkpoint_pool.py#L16-L35
  role: primary
- key: sglang-mamba-ckpt-init
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/mamba_checkpoint_pool.py#L187-L230
  locator: python/sglang/srt/mem_cache/mamba_checkpoint_pool.py#L187-L230
  role: primary
- key: sglang-mamba-utils
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/configs/mamba_utils.py#L42-L120
  locator: python/sglang/srt/configs/mamba_utils.py#L42-L120
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/kv_cache.py
  role: evidence
  locator: recurrent_state_pool
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/kv-cache-state/recurrent-state-pool.md
  locator: knowledge/generic/mechanisms/kv-cache-state/recurrent-state-pool.md
  role: reference
aliases:
- mechanism.kv-cache-state.recurrent
- Mamba state pool
- SSM state
- GDN/KDA state
- state checkpoint pool
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: recurrent-model
  kind: doc
  section: 第一性原理与容量模型
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: recurrent_state_pool
  note: 按请求槽位、槽 0 保留、状态/检查点体积与恢复-重算边界；算例由脚本断言。
- id: recurrent-sglang-pool
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-mamba-pool
  - sglang-mamba-alloc
  - sglang-mamba-utils
  locator: memory_pool.py:504-620; allocator/mamba.py:30-55; configs/mamba_utils.py:42-120
  note: MambaPool 状态/ReplaySSM 缓冲、槽位分配器与状态配置可定位。
- id: recurrent-sglang-checkpoint
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-mamba-ckpt-doc
  - sglang-mamba-ckpt-init
  locator: mamba_checkpoint_pool.py:16-35; mamba_checkpoint_pool.py:187-230
  note: int8 检查点池设计说明、槽 0 预留与初始化可定位。
- id: recurrent-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: recurrent_state_pool
  note: 槽位耗尽误判、槽 0 冲突、反复量化、窗口轴布局与检查点容量。
---
## 问题与边界

线性注意力/状态空间模型（Mamba2、Gated DeltaNet、KDA）不保存逐 token 的 KV，而是每个请求维护固定大小的递归状态（SSM 状态 + 卷积窗，部分模型还有 ReplaySSM 等辅助缓冲）。池按请求槽位而非 token 分配：槽位耗尽时即使显存字节尚有余量也无法接纳新请求。前缀缓存命中需要保存/恢复状态，而状态不能按 token 切分，因此要用检查点压缩、槽位预留与写时复制。本卡推导槽位容量、检查点体积/恢复与重算边界，并定位 SGLang v0522 实现。

## 第一性原理与容量模型

- **槽位模型**：池有 \(N\) 个可用槽，外加保留槽 0（用于填充/占位，不分配给真实请求）；可用并发请求数受 \(N\) 限制，可用比例 \(N/(N+1)\)。
- **状态体积**：每槽分层的递归状态与卷积窗。对 Mamba-2，若层数 \(L\)、头数 \(H\)、head_v \(D_v\)、状态维 \(N_s\)、元素字节 \(b\)，主状态约 \(L H D_v N_s b\)；卷积窗约 \(L H d_{conv}(W-1)b\)。不同模型（GDN/KDA）还有各自状态与窗口轴。
- **检查点池**：活跃状态面向内核保持全精度；前缀缓存中的空闲状态用 int8 压缩存储（按头/通道对称量化 + scale），命中时反量化回新活跃槽（写时复制）。压缩比接近 2×，使同样字节可缓存约两倍状态；代价是一次量化/反量化误差。
- **恢复 vs 重算**：命中检查点需搬入/反量化 \(S_{ck}\) 字节；丢失检查点则从更早位置重放 \(d\) token。选择检查点间隔需平衡存储与重放计算。

## 数值算例

设 64 个可用槽 + 保留槽 0，每槽 bf16 16 MiB：总占用 65×16=1040 MiB，可用比例 64/65≈98.46%。若其中时间状态 15 MiB、卷积窗 1 MiB，int8 检查点每槽为 15/2+1=8.5 MiB，相同字节可容纳 \(\lfloor 65\times16/8.5\rfloor=122\) 份检查点。8.5 MiB 经 20 GB/s 恢复约 0.446 ms；而从零重算 1024 token（14B FLOPs/token、300 TFLOP/s）约 95.57 ms。由 `kv_cache.py::recurrent_state_pool` 断言核对；真实模型状态形状需按配置重算。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- 活跃池：`python/sglang/srt/mem_cache/memory_pool.py:504-620` 定义 `MambaPool`，内部 `State` 持卷积状态等张量，注释列出 GDN ReplaySSM 环形缓冲（`replayssm_d/k/g/rawv/rawk/beta`）及其形状与按层访问方法；子类/推测状态另含 `intermediate_conv_window`。
- 槽位分配器：`python/sglang/srt/mem_cache/allocator/mamba.py:30-55` 的 `MambaSlotAllocator` 是每请求槽位空闲表，明确不是按 token 的 `BaseTokenToKVPoolAllocator` 子类；提供 `alloc`、`alloc_group_begin/end`、`available_size`、`schedulable_available_size` 等接口。
- 检查点池：`python/sglang/srt/mem_cache/mamba_checkpoint_pool.py:16-35` 说明 `MambaCheckpointPool` 用 int8 保存 KDA/GDN/Mamba2 缓存状态、卷积窗保持原生精度，并解释为何选 int8 而非 fp8（单次量化/反量化、时间状态近似均匀分布）；`:187-230` 初始化 `Int8CheckpointStore` 与每卷积张量缓冲，槽位数 `num_slots + 1` 以保留槽 0。
- 状态配置：`python/sglang/srt/configs/mamba_utils.py:42-120` 定义 `Mamba2StateDType` 与 `BaseLinearStateParams`、`mamba_cache_per_req` 等状态形状/精度描述。

## 失效模式与反例

- **槽位耗尽而非字节耗尽**：监控只看显存空闲会误判；调度需看 `schedulable_available_size` 或槽位余量，否则新请求无槽可分配。
- **保留槽被分配**：忽略槽 0 保留约定导致填充 token 写到真实请求状态上；分配器与缓冲尺寸需一致地预留槽 0。
- **检查点反复量化**：若命中检查点后继续在 int8 上递推或重复量化-反量化，误差累积；正确路径是单次反量化到全精度后继续。
- **错误的窗口轴/状态布局**：卷积窗维度布局因模型族不同，按 stride 猜轴或错误切片会破坏状态；代码用 `conv_window_axis` 与检测逻辑处理。
- **检查点占用挤爆池**：检查点按槽数倍增可能耗尽主机/设备内存；需限制检查点容量或按前缀树驱逐。
- **分支共享原地写**：同一前缀节点检查点被多个请求恢复后若共享同一活跃槽，后续更新互相污染；必须复制到独立活跃槽。

## 未验证项与限制

本卡未运行 Mamba/GDN/KDA 推理或数值精度测试；int8 检查点精度影响未在本卡测量，仅引用源码说明。池只覆盖固定提交 `dab23465` 的实现，不同模型/插件的状态形状与辅助缓冲可能不同。

## 相关概念

- [Hybrid State](hybrid-state.md)
- [Prefix Cache and Radix Tree](prefix-cache.md)
- [KV Lifecycle](kv-lifecycle.md)
- [Paged KV Allocation](paged-kv-allocation.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.kv-cache-state.recurrent-state-pool`（`knowledge/generic/mechanisms/kv-cache-state/recurrent-state-pool.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
