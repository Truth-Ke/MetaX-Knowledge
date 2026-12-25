---
type: Guide
title: SGLang v0522 卸载与内存占位释放字段（MetaX fork）
description: 基于 MetaX-MACA/sglang 固定提交 dab23465（release/v0.5.22）列出 ExecOffload 的 CPU offload 字段默认值与 memory saver / 权重 CPU 备份开关；仅字段声明，不含运行时实现或性能。
tags:
- task.lookup
- task.implementation
- topic.memory
- topic.runtime
- topic.model_serving
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: sg-offload-fields
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/exec_.py#L985-L1019
  locator: python/sglang/srt/arg_groups/fields/exec_.py#L985-L1019
  role: constraint
- key: sg-memory-saver-fields
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/exec_.py#L54-L68
  locator: python/sglang/srt/arg_groups/fields/exec_.py#L54-L68
  role: constraint
aliases:
- SGLang CPU offload
- SGLang memory saver
- release_memory_occupation
- enable_weights_cpu_backup
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
claims:
- id: offload-fields
  kind: code
  section: CPU offload 字段
  scope:
    framework: sglang
    branch: v0522
    commit: dab234654b0630d30c7041d0239154188b20c35c
    platforms: unknown
  evidence:
  - sg-offload-fields
  locator: python/sglang/srt/arg_groups/fields/exec_.py#L985-L1019
  note: ExecOffload（命名空间 exec.offload）声明 cpu_offload_gb 默认 0（为 CPU offload 预留多少 GB 内存）、offload_group_size 默认 -1、offload_num_in_group 默认 1、offload_prefetch_step 默认 1、offload_mode 默认 "cpu"；另有 ple_offload_embedding 默认 None 与 ple_offload_backend 帮助文本（本卡不展开 PLE）。
- id: memory-saver-flags
  kind: code
  section: 内存占位释放与权重 CPU 备份开关
  scope:
    framework: sglang
    branch: v0522
    commit: dab234654b0630d30c7041d0239154188b20c35c
    platforms: unknown
  evidence:
  - sg-memory-saver-fields
  locator: python/sglang/srt/arg_groups/fields/exec_.py#L54-L68
  note: enable_memory_saver 默认 False，字段文档为允许通过 release_memory_occupation / resume_memory_occupation 释放/恢复内存占位；enable_weights_cpu_backup 默认 False，文档为在 release_weights_occupation / resume_weights_occupation 期间把主模型与可选 draft 模型权重保存到 CPU；enable_draft_weights_cpu_backup 默认 False，文档为保存 draft 模型权重到 CPU。
- id: v0522-offload-boundary
  kind: code
  section: 适用范围与边界
  scope:
    framework: sglang
    branch: v0522
    commit: dab234654b0630d30c7041d0239154188b20c35c
    platforms: unknown
  evidence:
  - sg-offload-fields
  - sg-memory-saver-fields
  locator: python/sglang/srt/arg_groups/fields/exec_.py#L54-L68,L985-L1019
  note: 仅固定 MetaX-MACA/sglang 提交 dab23465 的参数字段声明与默认值；未追踪底层显存释放/恢复实现、权重传回路径或性能，不声明任何 SKU 上实测结果；平台 scope 为 unknown。
---
## CPU offload 字段

固定来源为 `MetaX-MACA/sglang` 提交 `dab234654b0630d30c7041d0239154188b20c35c`（`release/v0.5.22` / `v0.5.22-rc1`）。`ExecOffload`（命名空间 `exec.offload`）声明（[exec_.py:985-1019](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/exec_.py#L985-L1019)）：

| 字段 | 默认 | 文档说明 |
| --- | --- | --- |
| `cpu_offload_gb` | `0` | 为 CPU offloading 预留的 RAM GB 数 |
| `offload_group_size` | `-1` | offloading 中每组层数 |
| `offload_num_in_group` | `1` | 每组内卸载的层数 |
| `offload_prefetch_step` | `1` | offloading 预取步数 |
| `offload_mode` | `"cpu"` | offloading 模式 |


## 内存占位释放与权重 CPU 备份开关

`Exec` 的 Misc runtime features 段声明（[exec_.py:54-68](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/exec_.py#L54-L68)）：

| 字段 | 默认 | 字段文档说明 |
| --- | --- | --- |
| `enable_memory_saver` | `False` | 允许使用 `release_memory_occupation` 与 `resume_memory_occupation` 节省内存 |
| `enable_weights_cpu_backup` | `False` | 在 `release_weights_occupation`/`resume_weights_occupation` 期间将模型权重（含可选 draft 模型）保存到 CPU 内存 |
| `enable_draft_weights_cpu_backup` | `False` | 在权重释放/恢复期间将 draft 模型权重保存到 CPU 内存 |

## 适用范围与边界

- 本卡仅陈述固定提交 `dab23465` 的参数字段声明与默认值；未追踪底层显存释放/恢复实现、权重传回路径或运行时性能。
- 平台范围 `unknown`：源码 pin 不证明任何 SKU 上的功能可用性或性能；未在本卡运行服务或测试。
- 通用卸载/驻留的传输时间与容量权衡见 [权重驻留与卸载](../../shared/concepts/weight-memory/weight-residency-offload.md)；vLLM-MetaX 的 allocator/sleep 实现见 [vLLM-MetaX 睡眠模式与 allocator](../../vllm/concepts/sleep-mode-memory/sleep-and-wake.md)。

## 相关卡片

- [权重驻留与卸载](../../shared/concepts/weight-memory/weight-residency-offload.md)
- [vLLM-MetaX 睡眠模式与 allocator](../../vllm/concepts/sleep-mode-memory/sleep-and-wake.md)
- [SGLang v0522 编译入口与分段后端](torch-compile.md)
- [请求取消与 /release_memory_occupation 转发](generate-stream-abort/generate-cancel.md)
