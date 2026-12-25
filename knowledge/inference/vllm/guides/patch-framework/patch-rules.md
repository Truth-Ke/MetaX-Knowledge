---
type: Guide
title: vLLM-MetaX（MACA fork，pin 2b99eff7）运行时补丁规则：模块属性、类方法、模块替换与别名同步
description: 基于 vLLM-MetaX MACA fork 固定提交 2b99eff7 说明 patch 装饰器的三种安装路径、缺失/重复处理、已加载别名重绑、描述符保留与模块替换边界；平台 scope 为 unknown。
tags:
- task.implementation
- task.integration
- topic.runtime
- topic.architecture
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-21'
sources:
- key: patch-meta
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/utils.py#L141-L228
  locator: vllm_metax/patch/utils.py#L141-L228
  role: implementation
- key: patch-alias
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/utils.py#L152-L180
  locator: vllm_metax/patch/utils.py#L152-L180
  role: implementation
- key: patch-attr
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/utils.py#L203-L296
  locator: vllm_metax/patch/utils.py#L203-L296
  role: implementation
- key: patch-module
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/utils.py#L299-L359
  locator: vllm_metax/patch/utils.py#L299-L359
  role: implementation
- key: patch-class
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/utils.py#L362-L466
  locator: vllm_metax/patch/utils.py#L362-L466
  role: implementation
- key: patch-api
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/utils.py#L469-L517
  locator: vllm_metax/patch/utils.py#L469-L517
  role: implementation
- key: patch-template
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/template/class_method.py#L11-L49
  locator: vllm_metax/patch/template/class_method.py#L11-L49
  role: implementation
- key: patch-example
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/device_allocator.py#L1-L18
  locator: vllm_metax/patch/enhancement/device_allocator.py#L1-L18
  role: implementation
aliases:
- vLLM-MetaX 补丁规则
- vllm-metax-patch-framework
- vllm_metax patch decorator
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
claims:
- id: api-modes
  kind: code
  section: 补丁入口与模式
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - patch-api
  - patch-template
  locator: vllm_metax/patch/utils.py#L469-L517; vllm_metax/patch/template/class_method.py#L11-L49
  note: patch(module, attribute=None, allow_missing=False, replace_module=False) 有三种模式：replace_module=True 整模块替换（不接受 attribute）；attribute 含点号走类属性路径保留描述符；否则模块属性路径原样安装对象。模板要求 @patch 放最外层，类可内部解析；目标模块属性路径支持 Triton JIT/autotune 对象。
- id: duplicate-missing
  kind: code
  section: 重复与缺失处理
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - patch-attr
  - patch-module
  - patch-meta
  locator: vllm_metax/patch/utils.py#L141-L148,L182-L228,L203-L215,L264-L275,L299-L325
  note: _read_original_attribute 用 inspect.getattr_static；属性缺失时 allow_missing=False 抛 AttributeError，模块替换且原模块未加载、find_spec 缺失且非 allow_missing 抛 ModuleNotFoundError；同一实现重装或目标已有 PATCH_MARKER 抛 RuntimeError("... is already patched")；替换对象写入 __vllm_metax_patch__ 映射原绑定。
- id: alias-sync
  kind: code
  section: 别名同步
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - patch-alias
  - patch-attr
  - patch-module
  locator: vllm_metax/patch/utils.py#L152-L180,L331-L357
  note: 模块属性安装后 _repoint_loaded_aliases 扫描 sys.modules 中以 "vllm" 开头的模块，仅按对象 identity 把同名引用替换为新对象并记录到 __vllm_metax_patch_aliases__；模块替换另外按 identity 重绑旧模块内非下划线 callable/ModuleType 的已加载 vllm.* 引用；重命名导出、常量与已有实例不自动更新。
- id: class-descriptors
  kind: code
  section: 类描述符保留
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - patch-class
  locator: vllm_metax/patch/utils.py#L362-L466
  note: 类属性路径要求 "TargetClass.method" 形式，目标类在工具内解析；支持 staticmethod/classmethod/property：沿用原描述符类型，property 保留原 fset/fdel/doc；原目标为普通方法却替换为描述符类型时抛 TypeError；类别名共享 owner，不做模块导出扫描。
- id: module-replace
  kind: code
  section: 模块替换语义
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - patch-module
  - patch-example
  locator: vllm_metax/patch/utils.py#L299-L359; vllm_metax/patch/enhancement/device_allocator.py#L1-L18
  note: 模块替换不导入原 leaf 模块，仅在需要缺失检查时 find_spec；替换 sys.modules[path] 与父包属性并同步已存在的同名函数/类/子模块引用。示例把 vllm.device_allocator.cumem 整模块重定向到 vllm_metax.device_allocator.cumem；不自动恢复，弃用条件是上游提供正式 dispatch hook。
---
# vLLM-MetaX（MACA fork，pin 2b99eff7）运行时补丁规则：模块属性、类方法、模块替换与别名同步

本卡固定 `vLLM-MetaX` MACA fork 提交 `2b99eff74caa80616ad5b9afd20502b34b194ed1`；平台 scope 记为 `unknown`：补丁框架是 fork pin 源码行为，不按 SKU 声明硬件支持，也不以 `c500` 或 `any` 穿过平台过滤。上游 vLLM 的编译/平台机制另见 [上游 vLLM 的 torch.compile 集成](../torch-compile.md)。

## 补丁入口与模式

`patch(target_module_path, target_attribute_name=None, *, allow_missing=False, replace_module=False)` 是统一装饰器工厂（[utils.py:469-517](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/utils.py#L469-L517)）：

- `replace_module=True`：走 `_patch_module`，不接受 `target_attribute_name`，整模块重定向。
- `target_attribute_name` 含点号（如 `"TargetClass.method"`）：走 `_patch_class_method`，解析类并保留方法/属性描述符。
- 其余（直接名或从替换对象 `__name__` 推断）：走 `_patch_module_attribute`，把装饰器返回对象原样安装到模块属性；这一路径不做类描述符处理，因此模板要求 `@patch` 放在最外层，以便支持 Triton JIT/autotune 对象（[template/class_method.py:11-49](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/template/class_method.py#L11-L49)）。

## 重复与缺失处理

读取原对象使用 `inspect.getattr_static`，不触发描述符或用户查找钩子；属性不存在时 `allow_missing=False` 直接抛 `AttributeError`，为真则返回内部 `_MISSING` 哨兵（[utils.py:203-215](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/utils.py#L203-L215)）。模块替换要求路径是带父包的限定子模块；若原模块未加载、`allow_missing=False` 且 `find_spec` 为 None，抛 `ModuleNotFoundError`，且检查 spec 而不导入原 leaf（[utils.py:299-325](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/utils.py#L299-L325)）。`_raise_if_already_patched` 在“原实现就是替换对象”或原实现已带 `PATCH_MARKER` 时抛 `RuntimeError("<target> is already patched")`；每次安装把原绑定记入替换对象上的 `__vllm_metax_patch__` 字典，仅用于委派/检查/防重复，不自动恢复（[utils.py:141-148](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/utils.py#L141-L148)、[utils.py:182-228](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/utils.py#L182-L228)）。嵌套装饰时，自动别名若被显式同名目标再次 patch，会提升为显式目标且保留原记录一次；再来一次显式安装仍报重复（[utils.py:264-275](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/utils.py#L264-L275)）。

## 别名同步

模块属性安装后调用 `_repoint_loaded_aliases`：遍历 `sys.modules` 中名字以 `"vllm"` 开头的模块（包括 `vllm_metax`），直接检查模块字典，若同名属性按 `is` 恰好引用原对象就替换成新对象，并把绑定名加入替换对象的 `__vllm_metax_patch_aliases__` 集合；不触发懒加载属性钩子，也不碰同名但非同一对象的导出（[utils.py:152-180](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/utils.py#L152-L180)）。整模块替换额外扫描旧模块 `vars(original)` 中非下划线、callable 或 ModuleType 的成员，对 `vllm.*` 已加载模块按 identity 重绑（常量与重命名导出无法按 identity 归属，故不处理）（[utils.py:331-357](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/utils.py#L331-L357)）。

## 类描述符保留

类属性 patch 把 `staticmethod`/`classmethod` 解包为 `__func__`、`property` 解包为 `fget` 作为替换实现；重建属性时沿用原描述符类型，原为 `property` 则保留原来的 `fset`、`fdel` 与 `__doc__`。若原目标是普通方法而替换给了 `staticmethod/classmethod/property`，抛 `TypeError("Replacement descriptor does not match ...")`；目标类解析要求最终对象确实是类（[utils.py:362-408](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/utils.py#L362-L408)、[utils.py:411-466](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/utils.py#L411-L466)）。

## 模块替换语义

`_patch_module` 记录原模块（未加载时为 `_MISSING`）到替换模块，然后设置 `sys.modules[target_module_path]` 与父包属性，并同步同名引用；已有实例不会被改写（[utils.py:299-359](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/utils.py#L299-L359)）。`vllm.device_allocator.cumem` 的重定向就是此模式：注释说明只换父包属性无法拦截子模块导入，且先导入上游 allocator 会初始化仅 CUDA 的绑定，因此用 `patch("vllm.device_allocator.cumem", replace_module=True)(cumem)`（[device_allocator.py:1-18](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/device_allocator.py#L1-L18)）。

## 边界

- 仅静态核对 `vLLM-MetaX@2b99eff7`；未逐一运行补丁安装/冲突用例，也未验证所有 patch 包与 vLLM 版本差异。
- 未覆盖 patch/models 与 patch/bugfix 业务补丁本身的行为正确性。
- 平台 scope 为 `unknown`：不声明任何 SKU 上的补丁生效结果。

## 相关卡

- [上游 vLLM 的 torch.compile 集成](../torch-compile.md)
- [插件入口点](../plugin-registration/entrypoints.md)
- [睡眠模式与显存分配器](../../concepts/sleep-mode-memory/sleep-and-wake.md)
- [平台配置钩子](../platform-hooks/platform-config.md)
