---
type: Concept
title: vLLM-MetaX（MACA fork，pin 2b99eff7）睡眠模式：MacaMemBackend 挂起级别与 CuMemAllocator 内存标记
description: 基于 vLLM-MetaX MACA fork 固定提交 2b99eff7 说明 sleep_mode_backend 改写、allocator 来源与模块重定向、MacaMemBackend suspend/resume/discard 标签策略以及 CuMemAllocator 的 offload/discard/wake_up 语义；平台 scope 为 unknown。
tags:
- task.implementation
- task.optimization
- topic.memory
- topic.runtime
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-21'
sources:
- key: platform-sleep
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L206-L215
  locator: vllm_metax/platform.py#L206-L215
  role: implementation
- key: platform-alike
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L199-L215
  locator: vllm_metax/platform.py#L199-L215
  role: implementation
- key: platform-switch
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L331-L337
  locator: vllm_metax/platform.py#L331-L337
  role: implementation
- key: alloc-init
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/__init__.py#L7-L10
  locator: vllm_metax/device_allocator/__init__.py#L7-L10
  role: implementation
- key: alloc-patch
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/device_allocator.py#L1-L18
  locator: vllm_metax/patch/enhancement/device_allocator.py#L1-L18
  role: implementation
- key: registry-sleep-import
  snapshot: vllm-metax-2b99eff7-extra
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/__init__.py#L1-L10
  locator: vllm_metax/registry/__init__.py#L1-L10
  role: implementation
- key: sleep-backend
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/sleep_mode_backend.py#L29-L78
  locator: vllm_metax/device_allocator/sleep_mode_backend.py#L29-L78
  role: implementation
- key: cumem-setup
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/cumem.py#L36-L118
  locator: vllm_metax/device_allocator/cumem.py#L36-L118
  role: implementation
- key: cumem-sleep
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/cumem.py#L237-L302
  locator: vllm_metax/device_allocator/cumem.py#L237-L302
  role: implementation
- key: cumem-discard
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/cumem.py#L304-L333
  locator: vllm_metax/device_allocator/cumem.py#L304-L333
  role: implementation
- key: cumem-wake
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/cumem.py#L335-L368
  locator: vllm_metax/device_allocator/cumem.py#L335-L368
  role: implementation
- key: cumem-cg
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/cumem.py#L441-L456
  locator: vllm_metax/device_allocator/cumem.py#L441-L456
  role: implementation
- key: cumem-alloc
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/cumem.py#L192-L206
  locator: vllm_metax/device_allocator/cumem.py#L192-L206
  role: implementation
- key: cumem-pool
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/cumem.py#L370-L432
  locator: vllm_metax/device_allocator/cumem.py#L370-L432
  role: implementation
- key: upstream-allocator-dispatch
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/device_allocator/__init__.py#L63-L78
  locator: vllm/device_allocator/__init__.py#L63-L78
  role: primary
- key: upstream-platform-alike
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/platforms/interface.py#L233-L250
  locator: vllm/platforms/interface.py#L233-L250
  role: primary
aliases:
- vLLM-MetaX 睡眠模式
- vllm-metax-sleep-mode
- MacaMemBackend CuMemAllocator
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
claims:
- id: backend-resolution
  kind: code
  section: 后端解析
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - platform-sleep
  - platform-switch
  - alloc-init
  - alloc-patch
  - registry-sleep-import
  locator: vllm_metax/platform.py#L206-L215,L331-L337; vllm_metax/device_allocator/__init__.py#L7-L10; vllm_metax/patch/enhancement/device_allocator.py#L1-L18; vllm_metax/registry/__init__.py#L1-L10
  note: MacaPlatformBase.is_sleep_mode_available 返回 True；check_and_update_config 把 sleep_mode_backend "cumem" 改写为 "macamem"；get_mem_allocator_instance 返回 vllm_metax 的 CuMemAllocator 单例；vllm.device_allocator.cumem 被子模块重定向到 MetaX 实现；vllm_metax.registry.__init__ 导入 device_allocator.sleep_mode_backend 以在模块加载时注册 macamem。
- id: allocator-origin
  kind: code
  section: allocator 来源与重定向链路
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - platform-alike
  - alloc-patch
  - alloc-init
  - registry-sleep-import
  - sleep-backend
  locator: vllm_metax/platform.py#L199-L215; vllm_metax/patch/enhancement/device_allocator.py#L1-L18; vllm_metax/device_allocator/__init__.py#L7-L10; vllm_metax/registry/__init__.py#L1-L10; vllm_metax/device_allocator/sleep_mode_backend.py#L29-L78
  note: vLLM-MetaX 侧：MacaPlatformBase.is_cuda_alike() 返回 True；全局补丁用 replace_module=True 把 vllm.device_allocator.cumem 重定向到 vllm_metax.device_allocator.cumem；MacaMemBackend.suspend/resume/discard 从 vllm_metax.device_allocator.get_mem_allocator_instance() 取 MetaX CuMemAllocator 单例；模块末尾把 "macamem" 注册进 SleepModeBackendFactory。该链路说明 allocator 不是上游 CUDA 实现，而是插件重定向后的 MACA 实现。
- id: upstream-allocator-dispatch
  kind: code
  section: allocator 来源与重定向链路
  scope:
    framework: vllm
    commit: a19af6de9bc25bc2128e8c0e687e44fc28f329b4
    platforms: unknown
  evidence:
  - upstream-allocator-dispatch
  - upstream-platform-alike
  locator: vllm/device_allocator/__init__.py#L63-L78; vllm/platforms/interface.py#L233-L250
  note: 上游 vLLM a19af6de 的 get_mem_allocator_instance() 在 current_platform.is_cuda_alike() 为真时延迟导入 vllm.device_allocator.cumem.CuMemAllocator 并调用 get_instance()；Platform.is_cuda_alike() 默认仅对 CUDA/ROCM 枚举为真。该上游行为解释为何 MacaPlatformBase 覆盖 is_cuda_alike()=True 并替换 cumem 子模块即可接管 allocator。上游 checkout a19af6de 与 MetaX pin 2b99eff7 不是同一版本关系。
- id: level-tags
  kind: code
  section: 挂起级别
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - sleep-backend
  locator: vllm_metax/device_allocator/sleep_mode_backend.py#L29-L78
  note: MacaMemBackend 注册名 macamem；suspend(level=1) 状态置 SUSPENDED，offload_tags=("weights","runtime","cudagraph")；level!=1 时仅 ("runtime","cudagraph")，因此 weights 不在 offload 集合而被丢弃；resume 调 wake_up(tags) 并置 RUNNING；discard 调 allocator.discard(tags)；preserves_communicators 返回 True。
- id: sleep-behavior
  kind: code
  section: 睡眠语义
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - cumem-setup
  - cumem-sleep
  - cumem-alloc
  - cumem-pool
  locator: vllm_metax/device_allocator/cumem.py#L36-L118,L192-L206,L237-L302,L370-L432
  note: CuMemAllocator 是单例，基于 C extension 全局回调；use_memory_pool(tag) 内的分配记录 tag/handle；sleep(offload_tags) 对 tag 在 offload_tags 的已映射分配分配 pinned CPU uint8 备份并 cudaMemcpy，随后对所有已映射分配 unmap_and_release 并置 is_asleep；未在 offload_tags 的分配无备份直接丢弃；已睡眠分配的 offload 策略冲突只告警保持原策略。
- id: discard-wake
  kind: code
  section: 丢弃与唤醒
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - cumem-discard
  - cumem-wake
  locator: vllm_metax/device_allocator/cumem.py#L304-L333,L335-L368
  note: discard(tags) 对匹配 tag 且未睡眠的分配先 synchronize 再 unmap_and_release、置 is_asleep，不建 CPU 备份；对已睡眠且有备份的分配记录策略冲突并跳过。wake_up(tags) 遍历 is_asleep 分配：tags=None 或 tag 属于 tags 或 tag 不属于 DEFERRABLE_TAGS 时 create_and_map 并恢复 CPU 备份，否则保持未映射；ROCm 无备份路径执行 cudaMemset。
- id: tag-pool
  kind: code
  section: 标记与图池
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - cumem-cg
  locator: vllm_metax/device_allocator/cumem.py#L441-L456
  note: cudagraph_pool 上下文创建/复用 "cudagraph" 专用 pluggable allocator MemPool，把 current_tag 置为 "cudagraph" 并 yield 其 pool id，用于 capture 期分配归入该池；退出恢复原 tag。
---
# vLLM-MetaX（MACA fork，pin 2b99eff7）睡眠模式：MacaMemBackend 挂起级别与 CuMemAllocator 内存标记

本卡固定 `vLLM-MetaX` MACA fork 提交 `2b99eff74caa80616ad5b9afd20502b34b194ed1`；上游 allocator 分发机制引用上游 vLLM 本地只读 checkout 提交 `a19af6de9bc25bc2128e8c0e687e44fc28f329b4`（两者不是同一版本关系，仅用于解释上游钩子形状）。平台 scope 记为 `unknown`：不按 SKU 声明支持或显存行为，不以 `c500` 或 `any` 穿过平台过滤。

## 后端解析

`MacaPlatformBase.is_sleep_mode_available()` 返回 True，`is_cumem_allocator_available()` 尝试导入 `vllm_metax.device_allocator.cumem.cumem_available`（[platform.py:206-215](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L206-L215)）。`check_and_update_config` 发现 `model_config.sleep_mode_backend == "cumem"` 时改为 `"macamem"`（[platform.py:331-337](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L331-L337)）。`vllm_metax.registry.__init__` 导入 `vllm_metax.device_allocator.sleep_mode_backend`，从而在模块加载时执行 `SleepModeBackendFactory.register_backend("macamem", ...)`（[registry/__init__.py:1-10](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/__init__.py#L1-L10)、[sleep_mode_backend.py:74-78](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/sleep_mode_backend.py#L29-L78)）。`vllm_metax.device_allocator.get_mem_allocator_instance()` 返回 `vllm_metax.device_allocator.cumem.CuMemAllocator.get_instance()`（[device_allocator/__init__.py:7-10](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/__init__.py#L7-L10)），而模块导入时 `patch("vllm.device_allocator.cumem", replace_module=True)(cumem)` 把上游 cumem 模块重定向到 MetaX 实现（[device_allocator.py:15-18](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/device_allocator.py#L15-L18)）。

## allocator 来源与重定向链路

**为什么显示 `cuda` 但 allocator 来自 MACA 插件。** 上游 vLLM 的 `get_mem_allocator_instance()` 在 `current_platform.is_cuda_alike()` 为真时延迟导入 `vllm.device_allocator.cumem.CuMemAllocator`；`Platform.is_cuda_alike()` 默认只对 CUDA/ROCM 枚举为真（[vllm/device_allocator/__init__.py:63-78](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/device_allocator/__init__.py#L63-L78)、[platforms/interface.py:233-250](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/platforms/interface.py#L233-L250)）。vLLM-MetaX 侧：`MacaPlatformBase.is_cuda_alike()` 返回 `True`（[platform.py:199-200](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L199-L215)）；全局补丁用 `patch("vllm.device_allocator.cumem", replace_module=True)(cumem)` 把上游子模块替换为 `vllm_metax.device_allocator.cumem`（[device_allocator.py:1-18](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/device_allocator.py#L1-L18)）；同时 `MacaMemBackend` 自己从 `vllm_metax.device_allocator.get_mem_allocator_instance()` 取 MetaX `CuMemAllocator` 单例（[device_allocator/__init__.py:7-10](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/__init__.py#L7-L10)）。因此上游按 CUDA-alike 分支看到的是 `device_type=cuda` / `dispatch_key=CUDA`，实际分配的 `CuMemAllocator` 来自 `vllm_metax` 插件。插件入口与 `device_type=cuda` 的完整原因见 [插件入口点](../../guides/plugin-registration/entrypoints.md)。

## 挂起级别

`MacaMemBackend.suspend(level=1)` 先把状态置 `SUSPENDED`，默认 `offload_tags=("runtime","cudagraph")`；当 `level == 1` 时扩展为 `("weights","runtime","cudagraph")`，然后调用 `allocator.sleep(offload_tags=...)`。注释明确“Runtime state and graph pools are kept at every level; weights only at level 1”，结合 `sleep` 对不在 offload_tags 的分配直接丢弃的语义，level≠1 时 weights 不会备份到 CPU。`resume(tags)` 调 `allocator.wake_up(tags)` 并在完成后把状态置 `RUNNING`；`discard(tags)` 转发给 `allocator.discard(tags)` 并置 `SUSPENDED`；`preserves_communicators()` 返回 True，注释说明通信器身份/拓扑在内存挂起后保留、无需重建（[sleep_mode_backend.py:29-78](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/sleep_mode_backend.py#L29-L78)）。

## 睡眠语义

`CuMemAllocator` 通过 C extension 的 pluggable allocator 管理内存，必须是单例（C extension 用全局变量保存实例回调）；`use_memory_pool(tag)` 内创建的张量带有指定 tag（默认 tag `"default"`），malloc 回调把 handle/tag 存入 `pointer_to_data`（[cumem.py:36-118](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/cumem.py#L36-L118)、[cumem.py:192-206](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/cumem.py#L192-L206)、[cumem.py:370-432](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/cumem.py#L370-L432)）。`sleep(offload_tags)` 规则（[cumem.py:237-302](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/cumem.py#L237-L302)）：

- `offload_tags=None` 默认为 `(default_tag,)`；字符串会包装成 tuple。
- 对已处于 asleep 的分配：若新请求是否 offload 与 `cpu_backup_tensor is not None` 不一致，只置 `has_policy_conflict` 并在末尾告警“不能改变已睡眠分配的策略”，不重新处理。
- 对仍映射的分配：累计 `total_bytes`；若 `data.tag in offload_tags`，分配 `pin_memory=PIN_MEMORY` 的 CPU uint8 备份张量并 `libcudart.cudaMemcpy(cpu_ptr, ptr, size)` 保存内容；无论是否备份，都 `unmap_and_release(handle)` 并置 `is_asleep=True`。最后 `gc.collect()` 与 `torch.accelerator.empty_cache()`。

## 丢弃与唤醒

`discard(tags)` 对 tag 命中且未睡眠的分配先 `torch.accelerator.synchronize(data.handle[0])`，再 `unmap_and_release` 并置 `is_asleep=True`，不建立 CPU 备份；若命中的分配已睡眠且带 CPU 备份，记录策略冲突并跳过（[cumem.py:304-333](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/cumem.py#L304-L333)）。`wake_up(tags)` 先回收缓存，再只处理 `is_asleep` 的分配：当 `tags is None`、或 `data.tag in tags`、或 `data.tag not in DEFERRABLE_TAGS` 时 `create_and_map(handle)` 并置 `is_asleep=False`；若存在 CPU 备份则 `cudaMemcpy` 回设备并释放备份；否则在 ROCm 平台执行 `cudaMemset(ptr, 0, size)` 清零（[cumem.py:335-368](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/cumem.py#L335-L368)）。

## 标记与图池

`cudagraph_pool()` 上下文管理器为 `"cudagraph"` 单独创建/复用 pluggable allocator 的 `torch.cuda.memory.MemPool`，把 `current_tag` 改为 `"cudagraph"` 并 yield 该 MemPool 的 id，退出时恢复旧 tag；分配在该上下文捕获时带 `"cudagraph"` 标记，从而可在 suspend 时按标签整组处理（[cumem.py:441-456](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/cumem.py#L441-L456)）。

## 边界

- 仅静态核对 `vLLM-MetaX@2b99eff7`；未在硬件上验证睡眠后显存释放量、权重恢复正确性或 NCCL 通信器存活。
- 未检查 vllm_metax.cumem_allocator C 扩展与 ROCm 双分支在本仓的可用性；上游引用固定 `vllm@a19af6de`，其 SleepModeBackend API 与 MetaX pin 可能存在版本差异，不声明跨版本兼容。
- 平台 scope 为 `unknown`：不声明 C500/C550/C600-U 的显存释放或恢复结果。

## 相关卡

- [上游 vLLM 的 torch.compile 集成](../../guides/torch-compile.md)
- [平台配置钩子](../../guides/platform-hooks/platform-config.md)
- [插件入口点](../../guides/plugin-registration/entrypoints.md)
- [运行时补丁规则](../../guides/patch-framework/patch-rules.md)
- [权重驻留与卸载](../../../shared/concepts/weight-memory/weight-residency-offload.md)
- [SGLang v0522 卸载与内存占位释放字段](../../../sglang/guides/offload-memory-saver.md)
