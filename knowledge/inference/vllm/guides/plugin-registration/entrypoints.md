---
type: Guide
title: vLLM-MetaX（MACA fork，pin 2b99eff7）插件入口点：platform/general 插件与惰性全局补丁
description: 基于 vLLM-MetaX MACA fork 固定提交 2b99eff7 与上游 vLLM 提交 a19af6de，说明 pyproject 入口点、平台类返回、general 插件首次调用时的全局补丁与注册表导入顺序；包含 MacaPlatformBase 的 device_type=cuda、device_name=maca 等类常量与 vllm.device_allocator.cumem allocator 重定向的静态接口定义（platforms:any，仅源码声明），以及 MACA 插件实现/设备支持范围（unknown，不声明可运行性）。
tags:
- task.integration
- task.implementation
- topic.architecture
- topic.runtime
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-21'
sources:
- key: pyproject-entry
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/pyproject.toml#L38-L47
  locator: pyproject.toml#L38-L47
  role: implementation
- key: init-globals
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/__init__.py#L13-L59
  locator: vllm_metax/__init__.py#L13-L59
  role: implementation
- key: enhancement-init
  snapshot: vllm-metax-2b99eff7-extra
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/__init__.py#L14-L29
  locator: vllm_metax/patch/enhancement/__init__.py#L14-L29
  role: implementation
- key: platform-head
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L138-L215
  locator: vllm_metax/platform.py#L138-L215
  role: implementation
- key: platform-alias
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L1062-L1077
  locator: vllm_metax/platform.py#L1062-L1077
  role: implementation
- key: patch-example
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/device_allocator.py#L1-L18
  locator: vllm_metax/patch/enhancement/device_allocator.py#L1-L18
  role: implementation
- key: upstream-plugin-loader
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/plugins/__init__.py#L18-L90
  locator: vllm/plugins/__init__.py#L18-L90
  role: primary
- key: upstream-platform-resolve
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/platforms/__init__.py#L231-L292
  locator: vllm/platforms/__init__.py#L231-L292
  role: primary
- key: upstream-platform-interface
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/platforms/interface.py#L138-L250
  locator: vllm/platforms/interface.py#L138-L250
  role: primary
- key: upstream-allocator-dispatch
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/device_allocator/__init__.py#L63-L78
  locator: vllm/device_allocator/__init__.py#L63-L78
  role: primary
aliases:
- vLLM-MetaX 插件入口
- vllm-metax-plugin-entrypoints
- vllm platform plugin metax
- MacaPlatformBase
- device_type=cuda
- device_name=maca
- vLLM-MetaX device_type cuda allocator
- vllm_metax.device_allocator.cumem
- vLLM-MetaX allocator 重定向
- platform_plugins metax
platforms:
- unknown
- any
vendor: metax
hardware_binding: vendor_specific
claims:
- id: entrypoints
  kind: code
  section: 入口点
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - pyproject-entry
  locator: pyproject.toml#L38-L47
  note: vLLM-MetaX pin 2b99eff7 的 pyproject 声明 vllm.platform_plugins 的 metax 指向 vllm_metax:register；vllm.general_plugins 声明 metax_attn_backends→register_attn_backends、metax_out_of_tree→register_out_of_tree、metax_enhanced_model→register_model 三个入口；脚本入口 vllm_collect_env→collect_env。仅 fork pin 源码事实，platform scope unknown。
- id: registration-order
  kind: code
  section: 注册顺序与惰性补丁
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - init-globals
  - enhancement-init
  locator: vllm_metax/__init__.py#L13-L59; vllm_metax/patch/enhancement/__init__.py#L14-L29
  note: register 只返回类路径字符串 vllm_metax.platform.MacaPlatform；register_out_of_tree 与 register_attn_backends 首次调用共享 _ensure_global_patch（依次导入 torch_fix、patch.bugfix、patch.enhancement、patch.models, 其中 patch.enhancement.__init__ 导入 device_allocator 等子模块），随后分别导入 registry 或 attention.registry；register_model 不调用 _ensure_global_patch，直接调用 models.register_model。
- id: platform-select
  kind: code
  section: 平台类与能力声明
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - platform-head
  - platform-alias
  - patch-example
  locator: vllm_metax/platform.py#L138-L170,L1062-L1077; vllm_metax/patch/enhancement/device_allocator.py#L1-L18
  note: MacaPlatformBase 声明 _enum=OOT、device_name=maca、device_type=cuda、dispatch_key=CUDA、dist_backend=nccl、device_control_env_var=CUDA_VISIBLE_DEVICES；导入时按 pymxsml nvmlInit 是否可用选择 MxsmlMacaPlatform 或 NonMxsmlMacaPlatform；MACA allocator 通过 patch("vllm.device_allocator.cumem", replace_module=True)(cumem) 把上游子模块重定向到 MetaX 实现。
- id: upstream-platform-contract
  kind: code
  section: 上游平台插件机制与为何仍显示 cuda
  scope:
    framework: vllm
    commit: a19af6de9bc25bc2128e8c0e687e44fc28f329b4
    platforms: unknown
  evidence:
  - upstream-plugin-loader
  - upstream-platform-resolve
  - upstream-platform-interface
  - upstream-allocator-dispatch
  locator: vllm/plugins/__init__.py#L18-L90; vllm/platforms/__init__.py#L231-L292; vllm/platforms/interface.py#L138-L250; vllm/device_allocator/__init__.py#L63-L78
  note: 上游 vLLM a19af6de 通过 importlib.metadata 读取 vllm.platform_plugins 入口点并调用 plugin 函数获取平台类限定名；Platform 基类声明 device_name、device_type、dispatch_key（默认 CPU）、device_control_env_var，is_cuda_alike 默认仅在 _enum 为 CUDA/ROCM 时为真；general_plugins 组在进程启动时执行插件函数；get_mem_allocator_instance 在 is_cuda_alike 为真时导入 vllm.device_allocator.cumem.CuMemAllocator。该机制说明 vLLM-MetaX 的声明如何被上游消费，但行为细节以各自 pin 为准。
- id: maca-device-type-cuda
  kind: code
  section: 上游平台插件机制与为何仍显示 cuda
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - platform-head
  - upstream-platform-interface
  locator: vllm_metax/platform.py#L138-L215; vllm/platforms/interface.py#L138-L250
  note: MacaPlatformBase 继承 Platform，设置 _enum=PlatformEnum.OOT、device_name=maca、device_type=cuda、dispatch_key=CUDA、device_control_env_var=CUDA_VISIBLE_DEVICES、dist_backend=nccl，并覆盖 is_cuda_alike() 返回 True、is_maca() 返回 True；因此上游按 device_type/dispatch_key 或 is_cuda_alike 分支时仍走 cuda/CUDA 路径，而平台自我标识 device_name 为 maca。platform scope unknown：仅 MACA fork pin 代码声明，未按 SKU 核实支持矩阵。
- id: maca-platform-static-definition
  kind: declaration
  section: 静态接口定义：MacaPlatformBase 常量与 allocator 重定向声明
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: any
  evidence:
  - platform-head
  - platform-alias
  - patch-example
  locator: vllm_metax/platform.py#L138-L152,L1062-L1077; vllm_metax/patch/enhancement/device_allocator.py#L1-L18
  note: 静态源码定义：class MacaPlatformBase(Platform) 声明类属性 _enum = PlatformEnum.OOT、device_name = "maca"、device_type = "cuda"、dispatch_key = "CUDA"、ray_device_key = "GPU"、dist_backend = "nccl"、device_control_env_var = "CUDA_VISIBLE_DEVICES" 与 ray_noset_device_env_vars；模块末尾按 mxsml_available 选择 MacaPlatform = MxsmlMacaPlatform if mxsml_available else NonMxsmlMacaPlatform；模块级调用 patch("vllm.device_allocator.cumem", replace_module=True)(cumem) 声明 allocator 子模块名重定向。本 claim 只覆盖固定 pin 2b99eff7 的源码常量与声明文本，与硬件/设备能力/可运行性/性能无关，不扩大其他 claim 的 unknown 实现与设备支持范围。
---
# vLLM-MetaX（MACA fork，pin 2b99eff7）插件入口点：platform/general 插件与惰性全局补丁

本卡固定 `vLLM-MetaX` MACA fork 提交 `2b99eff74caa80616ad5b9afd20502b34b194ed1`（`master` / `v0.19.1rc0-414-g2b99eff7`）；上游平台插件机制引用上游 vLLM 本地只读 checkout 提交 `a19af6de9bc25bc2128e8c0e687e44fc28f329b4`。平台范围分两层：`MacaPlatformBase` 类常量与 allocator 重定向声明属于与硬件无关的静态接口定义，对应 claim 为 `platforms: any`；其余插件实现/设备支持结论保持 `platforms: unknown`，不按 SKU 声明支持、可运行性或性能。

## 入口点

`pyproject.toml` 声明 `[project.entry-points."vllm.platform_plugins"]` 下的 `metax = "vllm_metax:register"`，以及 `[project.entry-points."vllm.general_plugins"]` 下的 `metax_attn_backends = "vllm_metax:register_attn_backends"`、`metax_out_of_tree = "vllm_metax:register_out_of_tree"`、`metax_enhanced_model = "vllm_metax:register_model"`；脚本入口为 `vllm_collect_env = "vllm_metax:collect_env"`（[pyproject.toml:38-47](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/pyproject.toml#L38-L47)）。上游 vLLM 通过 `vllm.platform_plugins` 与 `vllm.general_plugins` 入口点组发现插件（[plugins/__init__.py:18-23,36-90](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/plugins/__init__.py#L18-L90)）。

## 注册顺序与惰性补丁

`register()` 不导入平台模块，只返回字符串 `"vllm_metax.platform.MacaPlatform"`，由 vLLM 平台加载流程导入并实例化（[__init__.py:37-40](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/__init__.py#L37-L40)）。`register_out_of_tree()` 与 `register_attn_backends()` 共享一次性 `_ensure_global_patch()`：首次调用依次导入 `vllm_metax.patch.torch_fix`、`patch.bugfix`、`patch.enhancement`、`patch.models`，随后置 `_GLOBAL_PATCH_APPLIED=True` 避免重复导入；`patch.enhancement` 包初始化再导入 `device_allocator` 等子模块（[patch/enhancement/__init__.py:14-29](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/__init__.py#L14-L29)）。之后 `register_out_of_tree()` 导入 `vllm_metax.registry`，`register_attn_backends()` 导入 `vllm_metax.v1.attention.registry`。`register_model()` 不调用 `_ensure_global_patch()`，直接导入 `models` 并调用 `models.register_model()`（[__init__.py:13-59](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/__init__.py#L13-L59)）。因此补丁副作用发生在 `register_out_of_tree`/`register_attn_backends` 首次触发时，而不是 `register()` 返回平台类时。

## 平台类与能力声明

`MacaPlatformBase` 声明 `_enum = PlatformEnum.OOT`、`device_name = "maca"`、`device_type = "cuda"`、`dispatch_key = "CUDA"`、`ray_device_key = "GPU"`、`dist_backend = "nccl"`、`device_control_env_var = "CUDA_VISIBLE_DEVICES"`；`supported_quantization` 列出 auto_awq/awq/auto_gptq/gptq/compressed-tensors/compressed_tensors/moe_wna16/gguf/mxfp8/modelopt_mxfp8/fp8/deepseek_v4_fp8/mxfp4（[platform.py:138-170](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L138-L215)）。模块末尾在导入时尝试 `pymxsml.nvmlInit()`，成功则 `MacaPlatform = MxsmlMacaPlatform`，否则 `NonMxsmlMacaPlatform`（[platform.py:1062-1077](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L1062-L1077)）。设备分配器重定向使用 `patch("vllm.device_allocator.cumem", replace_module=True)(cumem)`，注释说明只替换父包属性不会重定向子模块导入，且先导入上游 allocator 会初始化仅 CUDA 的绑定（[device_allocator.py:1-18](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/device_allocator.py#L1-L18)）。

## 静态接口定义：MacaPlatformBase 常量与 allocator 重定向声明

- **类与类常量**：`class MacaPlatformBase(Platform)` 在 `vllm_metax/platform.py:138-152` 声明 `_enum = PlatformEnum.OOT`、`device_name: str = "maca"`、`device_type: str = "cuda"`、`dispatch_key: str = "CUDA"`、`ray_device_key: str = "GPU"`、`dist_backend: str = "nccl"`、`device_control_env_var: str = "CUDA_VISIBLE_DEVICES"` 与 `ray_noset_device_env_vars`；模块末尾按 `mxsml_available` 选择 `MacaPlatform = MxsmlMacaPlatform` 或 `NonMxsmlMacaPlatform`（[platform.py:138-152](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L138-L152)、[platform.py:1062-1077](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L1062-L1077)）。
- **allocator 重定向声明**：`vllm_metax/patch/enhancement/device_allocator.py:1-18` 的模块级调用声明 `patch("vllm.device_allocator.cumem", replace_module=True)(cumem)`，把上游 `vllm.device_allocator.cumem` 子模块名重定向到 `vllm_metax.device_allocator.cumem`（[device_allocator.py:1-18](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/device_allocator.py#L1-L18)）。
- **边界**：上述 claim 只覆盖固定提交 `2b99eff7` 的源码常量与声明文本，与硬件型号、设备能力、可运行性或性能无关；不改变其他 claim 的 `unknown` 实现/设备支持范围，也不证明在 C500/C550/C600-U 上可用或运行。

## 上游平台插件机制与为何仍显示 cuda

- **上游机制**：上游 vLLM 的 `load_plugins_by_group` 从 `importlib.metadata.entry_points` 读取指定组（`vllm.platform_plugins` / `vllm.general_plugins`）入口点并加载函数；`resolve_current_platform_cls_qualname` 遍历内置与 `platform_plugins` 返回的类限定名，只允许激活一个 OOT 插件，最终实例化为 `current_platform`（[plugins/__init__.py:18-23,36-90](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/plugins/__init__.py#L18-L90)、[platforms/__init__.py:231-292](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/platforms/__init__.py#L231-L292)）。
- **为什么仍显示 `cuda`**：上游 `Platform` 声明 `device_name`、`device_type`、`dispatch_key`（默认 `"CPU"`）与 `device_control_env_var`，并让 `is_cuda_alike()` 默认只对 `CUDA/ROCM` 枚举为真（[interface.py:138-250](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/platforms/interface.py#L138-L250)）。`MacaPlatformBase` 把 `_enum` 设为 `OOT`、`device_name` 设为 `"maca"`，但保留 `device_type = "cuda"`、`dispatch_key = "CUDA"`、`device_control_env_var = "CUDA_VISIBLE_DEVICES"`，并覆盖 `is_cuda_alike()` 返回 `True`、`is_maca()` 返回 `True`（[platform.py:138-205](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L138-L215)）。因此上游按 `device_type`/`dispatch_key` 或 `is_cuda_alike()` 分支时走 CUDA 兼容路径，日志/设备名则可见 `maca` 与 `device_type=cuda` 并存。
- **allocator 来自哪里**：上游 `vllm.device_allocator.get_mem_allocator_instance()` 在 `is_cuda_alike()` 为真时导入 `vllm.device_allocator.cumem.CuMemAllocator`（[vllm/device_allocator/__init__.py:63-78](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/device_allocator/__init__.py#L63-L78)）；vLLM-MetaX 在全局补丁阶段把 `vllm.device_allocator.cumem` 整模块替换为 `vllm_metax.device_allocator.cumem`（[device_allocator.py:1-18](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/device_allocator.py#L1-L18)），所以上游懒导入落到 MetaX 的 `CuMemAllocator`。睡眠模式的具体后端与标签语义见 [睡眠模式与显存分配器](../../concepts/sleep-mode-memory/sleep-and-wake.md)。

## 边界

- 仅静态核对 `vLLM-MetaX@2b99eff7` 与上游 `vllm@a19af6de`；两者不是同一版本关系，未验证跨版本兼容，也未在真实 vLLM 进程中验证插件发现、入口加载顺序或打包安装。
- 未逐一检查 `patch.bugfix`/`patch.enhancement`/`patch.models` 包内的全部补丁副作用。
- 平台 scope 分层：上述 `MacaPlatformBase` 静态常量与 allocator 重定向声明 claim 为 `any`（仅源码声明）；插件实现/设备支持结论保持 `unknown`，不声明 C500/C550/C600-U 支持矩阵、可运行性或性能。

## 相关卡片

- [上游 vLLM 的 torch.compile 集成](../torch-compile.md)
- [平台配置钩子与默认覆盖](../platform-hooks/platform-config.md)
- [注意力后端优先级](../attention-backend-selection/backend-priority.md)
- [运行时补丁规则](../patch-framework/patch-rules.md)
- [睡眠模式与显存分配器](../../concepts/sleep-mode-memory/sleep-and-wake.md)
