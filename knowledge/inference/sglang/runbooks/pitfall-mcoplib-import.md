---
type: Runbook
title: 导入即失败：mcoplib 顶层硬依赖（v0522 layernorm.py:50-52）
description: v0522 layernorm.py 顶层无条件 import mcoplib 导致缺包即 ImportError；说明 SGLANG_USE_MCOPLIB 与 AOT 短路并不消除该依赖及排查修复。
tags:
- task.debugging
- topic.tooling
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: layernorm
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/layernorm.py#L45-L55
  locator: python/sglang/srt/layers/layernorm.py:45-55
  role: implementation
- key: env-mcoplib
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1004-L1008
  locator: python/sglang/srt/environ.py:1004-1008
  role: reference
- key: platform
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/aot/python/sgl_kernel/platform.py#L7-L17
  locator: python/sglang/kernels/aot/python/sgl_kernel/platform.py:7-17
  role: implementation
- key: aot
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/aot/setup.py#L35-L49
  locator: python/sglang/kernels/aot/setup.py:35-49
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/pitfalls/pitfall-mcoplib-import.yaml
  locator: knowledge/metax/pitfalls/pitfall-mcoplib-import.yaml
  role: reference
aliases:
- pitfall-mcoplib-import
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
symptoms:
- 未安装 mcoplib 的环境 import sglang/相关模块直接 ModuleNotFoundError/ImportError；报错栈落在 layernorm.py 的 mcoplib 导入。
steps:
- 检查 traceback 是否落在 layernorm.py:50 的 from mcoplib.custom_ops import。
- 确认镜像安装了 mcoplib，且与 torch/MACA/driver ABI 匹配。
- 检查 SGLANG_USE_MCOPLIB（默认 True）但不指望关闭它能跳过 import。
- 若是 flash_mla 导入错误则单独检查 flash_mla 包。
exit_criteria:
- v0522 layernorm.py:50-52 是无条件 import，environ.py:1006 默认 True。
- 目标环境安装并可导入匹配的 mcoplib 后，import 成功。
- AOT setup.py:45-49 的 use_mcoplib 短路行为与镜像约定一致。
rollback: 使用带匹配 mcoplib 的 MetaX 镜像；纯 CPU/非 MACA 调试需先给 import 加守卫。不要只关 SGLANG_USE_MCOPLIB 或删除依赖检查。
claims:
- id: v0522-mcoplib-import
  kind: code
  section: 根因
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - layernorm
  - env-mcoplib
  - platform
  - aot
  note: v0522 python/sglang/srt/layers/layernorm.py:50-52 顶层无条件 from mcoplib.custom_ops import fused_add_rms_norm_dynamic_per_token_quant_padding_output as _mocop_fused_add_rms_norm_quant_pad，没有 SGLANG_USE_MCOPLIB 守卫；SGLANG_USE_MCOPLIB 默认 True（environ.py:1006）；sgl_kernel/platform.py:7-12 is_maca() 判断 torch 版本串含 metax，:15-17 use_mcoplib() 读取该 env；AOT setup.py:46-49 在 use_mcoplib(is_maca 或 torch unknown) 为真时直接 setup(**setup_kwargs); sys.exit(0)，只安装 Python wrappers。因此 mcoplib 缺失在 import 即失败，且该 env 控制使用路径/打包方式而非跳过顶层导入。
  locator: python/sglang/srt/layers/layernorm.py:45-55
- id: v0522-mcoplib-verify
  kind: code
  section: 验证
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - layernorm
  - env-mcoplib
  - platform
  - aot
  note: 验证：layernorm.py:50 是 unconditional import；SGLANG_USE_MCOPLIB 默认 True（environ.py:1006）；AOT use_mcoplib 短路在 setup.py:45-49；想确认报错来自该 import 看栈顶 layernorm.py:50。
  locator: python/sglang/srt/layers/layernorm.py:50-52
---
## 症状

未安装 mcoplib（或 ABI 不匹配）的环境里，`import sglang` 或导入 layernorm 相关模块直接 `ModuleNotFoundError: No module named 'mcoplib'` / ImportError；把本 fork 移植到非 MACA 环境也会触发。

## 环境

```yaml
frameworks:
- sglang-maca
hardware:
- maca
branches:
- v0522
```

## 根因

- `python/sglang/srt/layers/layernorm.py:50-52` 顶层无条件执行：
  ```python
  from mcoplib.custom_ops import (
      fused_add_rms_norm_dynamic_per_token_quant_padding_output as _mocop_fused_add_rms_norm_quant_pad,
  )
  ```
  该 import 没有 `SGLANG_USE_MCOPLIB` 或 `is_maca()` 守卫。
- `SGLANG_USE_MCOPLIB` 默认 True（`environ.py:1006`），只控制 MACA sgl_kernel / FP8 quant / AWQ dequant 的使用路径；`sgl_kernel/platform.py:15-17` 的 `use_mcoplib()` 也只读这个 env，不会阻止 layernorm 顶层导入。
- `kernels/aot/setup.py:46-49` 在 `use_mcoplib(is_maca(...) or torch_version=="unknown")` 为真时只装 Python wrappers 并 `sys.exit(0)`，不会把 native 算子打进 wheel；因此 mcoplib 必须由镜像/环境提供。
- 类似地，`sgl_kernel/flash_mla.py:10-24` 在 MACA 导入 `flash_mla`，缺失另报 `Failed to load the MACA flash_mla package`，不要与本错误混淆。

## 诊断步骤

1. 查看 traceback 最内层是否落在 `python/sglang/srt/layers/layernorm.py:50` 的 `from mcoplib.custom_ops import`。
2. 检查镜像/环境是否安装 mcoplib，`python -c "import torch, mcoplib"` 是否成功；核对 mcoplib 与 torch/MACA/driver 的版本/ABI 匹配。
3. 确认 `SGLANG_USE_MCOPLIB` 值（默认 True）；不要指望设为 0 能跳过该 import（它只改使用路径）。
4. 若报错是 `Failed to load the MACA flash_mla package`，转而检查 flash_mla 包与 `LD_LIBRARY_PATH`。

## 修复

- 使用包含 mcoplib 的 MetaX 镜像与匹配的 MACA/torch 环境；确认动态库路径（如 `/opt/maca` / cu-bridge）可见。
- 不要把缺少 mcoplib 的 fork 直接搬到纯 CPU/非 MACA 环境；需要调试时先在代码中给该 import 加平台守卫（本地修改，不在本卡范围），而不是只关 `SGLANG_USE_MCOPLIB`。
- 打包 wheel 时确认 `use_mcoplib()` 分支与镜像提供 mcoplib 的约定一致（见 [recipe-build-wheel.md](../recipes/recipe-build-wheel.md)）。

## 验证

- v0522 源码核对：`layernorm.py:50-52` 无条件导入；`environ.py:1006` 默认 True；`sgl_kernel/platform.py:7-17` 的 `is_maca/use_mcoplib`；`kernels/aot/setup.py:45-49` 短路。
- 在目标镜像 `python -c "from sglang.srt.layers.layernorm import *"` 不再 ImportError。

## 影响版本

- v0522（`dab23465`）

## 限制

- 未在实机复现 ImportError；ABI 版本组合未实测。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`pitfall-mcoplib-import`（`knowledge/metax/pitfalls/pitfall-mcoplib-import.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-misc`
- 旧字段 `type`：`Runbook`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`pitfall-mcoplib-import`（`knowledge/metax/pitfalls/pitfall-mcoplib-import.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`pitfall`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-build](../guides/build.md) (`inference/sglang/guides/build`)
- [topic-maca-kernels](../guides/kernels.md) (`inference/sglang/guides/kernels`)
- [cap-fused-quant](../capabilities/cap-fused-quant.md) (`inference/sglang/capabilities/cap-fused-quant`)

### 旧来源

- `upstream-metax-misc`

### 旧 Wiki 结构化字段

```yaml
knowledge_scope: metax
verified_at: '2026-11-26'
commit_refs:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_pinned:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_corpus: []
```
