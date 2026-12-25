---
type: Capability
title: JIT DeepGEMM（0522 自动开启与预编译）
description: 0522 在 MACA + DSV4 fp8 checkpoint 时自动置 SGLANG_ENABLE_JIT_DEEPGEMM=True（用户值优先）；deepseek_v41 额外自动开 SGLANG_OPT_USE_TOPK_V2 并在未显式设置时关 SGLANG_JIT_DEEPGEMM_PRECOMPILE。
tags:
- task.lookup
- topic.compilation
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: env-enable
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1255
  locator: python/sglang/srt/environ.py:1255
  role: reference
- key: env-precompile
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1276
  locator: python/sglang/srt/environ.py:1276
  role: reference
- key: hook
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/deepseek_v4_hook.py#L54-L67
  locator: python/sglang/srt/arg_groups/deepseek_v4_hook.py:54-67
  role: implementation
- key: configurer
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/deep_gemm_wrapper/configurer.py#L36-L60
  locator: python/sglang/srt/layers/deep_gemm_wrapper/configurer.py:36-60
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-jit-deepgemm.yaml
  locator: knowledge/metax/capabilities/cap-jit-deepgemm.yaml
  role: reference
aliases:
- cap-jit-deepgemm
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: supported
public_api:
- SGLANG_ENABLE_JIT_DEEPGEMM
- SGLANG_JIT_DEEPGEMM_PRECOMPILE
- SGLANG_OPT_USE_TOPK_V2
constraints:
- SGLANG_ENABLE_JIT_DEEPGEMM 默认 False；SGLANG_JIT_DEEPGEMM_PRECOMPILE 默认 True
- 自动开启只针对 MACA + DSV4 + quantization_config.quant_method=="fp8"；显式设置优先
- 0522 自动关 PRECOMPILE 仅限 model_type=="deepseek_v41" 且 JIT 开启
- ENABLE_JIT_DEEPGEMM 在 configurer 模块加载期计算，运行期改 env 不生效
internal_implementation: deepseek_v4_hook 在 MACA+fp8 下设置 JIT env，deepseek_v41 另设 TOPK_V2 与 PRECOMPILE；configurer 模块加载时计算有效 ENABLE_JIT_DEEPGEMM。
model_support: DeepSeek-V4/V4.1 fp8 checkpoint 自动开启；其它模型需显式设置
hardware_support: MACA C500/C550/C600U；NVIDIA 路径不走该自动开启逻辑（代码/配置路径，未实机验证）
performance: 提交口径未复核；未测首包延迟或吞吐
tests: []
source_paths:
- python/sglang/srt/environ.py:1255
- python/sglang/srt/environ.py:1276
- python/sglang/srt/arg_groups/deepseek_v4_hook.py:54-67
- python/sglang/srt/layers/deep_gemm_wrapper/configurer.py:36-60
claims:
- id: v0522-auto-enable
  kind: code
  section: 机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - hook
  - env-enable
  - env-precompile
  note: 在 MACA 平台，DSV4 模型 quant_method=="fp8" 且用户未设置 SGLANG_ENABLE_JIT_DEEPGEMM 时，apply_deepseek_v4_defaults 把它置 True；若 model_type=="deepseek_v41"，未设置 SGLANG_OPT_USE_TOPK_V2 时置 True，且在 JIT 开启且用户未设置 SGLANG_JIT_DEEPGEMM_PRECOMPILE 时置 False。显式设置的用户值通过 is_set() 保留。
  locator: python/sglang/srt/arg_groups/deepseek_v4_hook.py:54-67
- id: v0522-env-defaults
  kind: declaration
  section: 开关、默认值与约束
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - env-enable
  - env-precompile
  note: SGLANG_ENABLE_JIT_DEEPGEMM 默认 False；SGLANG_JIT_DEEPGEMM_PRECOMPILE 默认 True。
  locator: python/sglang/srt/environ.py:1255
- id: v0522-effective-toggle
  kind: code
  section: 机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - configurer
  note: 运行时 ENABLE_JIT_DEEPGEMM 在模块加载期计算：需 (cuda/musa/maca) 且 env 为真且 deep_gemm 可导入；move to MACA 不做 SM>=90/SM31 的版本门限，非 MACA 仍检查设备 SM 与 SM120 API。
  locator: python/sglang/srt/layers/deep_gemm_wrapper/configurer.py:36-60
---
## 机制

0522 在 DeepSeek V4 默认值处理中自动开启 JIT DeepGEMM：

- `apply_deepseek_v4_defaults` 在 `get_platform().is_maca` 为真且 `hf_config.quantization_config.quant_method == "fp8"` 时，若用户未显式设置 `SGLANG_ENABLE_JIT_DEEPGEMM`，将其置 `True`。
- 若 `model_type == "deepseek_v41"`：未设置 `SGLANG_OPT_USE_TOPK_V2` 时置 `True`；当 JIT 已开启且用户未设置 `SGLANG_JIT_DEEPGEMM_PRECOMPILE` 时，将其置 `False`（即 0522 的自动关预编译只针对 deepseek_v41）。
- 所有自动写入都用 `is_set()` 保护，显式用户值（包括显式 0）优先。
- 运行时 `ENABLE_JIT_DEEPGEMM` 在 `configurer.py` 模块加载期根据平台、env 与 `import deep_gemm` 计算；MACA 路径不做 SM 版本门限。后续容器/runner 读取的是该模块级结果。

## 开关、默认值与约束

- `SGLANG_ENABLE_JIT_DEEPGEMM` 默认 False；`SGLANG_JIT_DEEPGEMM_PRECOMPILE` 默认 True。
- 自动开启只在 MACA + DSV4 + fp8 checkpoint 的 hook 路径发生；其他模型需显式设置。
- 0522 自动关预编译只在 `model_type=="deepseek_v41"` 且 JIT 开启时发生；非 deepseek_v41 的 fp8 checkpoint 在用户未覆盖时保留 PRECOMPILE=True。
- 运行期修改 env 不会改变已计算的模块常量。
- 关闭 JIT 时相关 runner 会走非 JIT/legacy 或断言路径，部署前应显式确认目标路径的开关矩阵。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未测首包延迟、预编译/首次请求编译延迟及性能。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-jit-deepgemm`（`knowledge/metax/capabilities/cap-jit-deepgemm.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-quant`、`upstream-metax-moe`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-jit-deepgemm`（`knowledge/metax/capabilities/cap-jit-deepgemm.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`supported`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-quant](../guides/quantization.md) (`inference/sglang/guides/quantization`)
- [topic-maca-moe](../guides/maca-moe-dispatch.md) (`inference/sglang/guides/maca-moe-dispatch`)
- [cap-deepep-normal](deepep-normal-contract.md) (`inference/sglang/capabilities/deepep-normal-contract`)；[cap-deepep-normal](normal-int8-flag.md) (`inference/sglang/capabilities/normal-int8-flag`)

### 旧来源

- `upstream-metax-quant`
- `upstream-metax-moe`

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
