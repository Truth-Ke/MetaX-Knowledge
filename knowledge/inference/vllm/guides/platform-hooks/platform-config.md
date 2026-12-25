---
type: Guide
title: vLLM-MetaX（MACA fork，pin 2b99eff7）平台钩子：MacaPlatform 能力声明、配置改写与默认环境覆盖
description: 基于 vLLM-MetaX MACA fork 固定提交 2b99eff7 说明 MacaPlatform 的身份与量化列表、check_and_update_config 的强制改写、导入时环境默认覆盖及 maybe_override_vllm_env 优先级规则；平台 scope 为 unknown。
tags:
- task.implementation
- task.integration
- topic.runtime
- topic.architecture
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-21'
sources:
- key: platform-base
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L138-L227
  locator: vllm_metax/platform.py#L138-L227
  role: implementation
- key: check-config
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L297-L394
  locator: vllm_metax/platform.py#L297-L394
  role: implementation
- key: env-overrides
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L1080-L1125
  locator: vllm_metax/platform.py#L1080-L1125
  role: implementation
- key: env-helper
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/envs.py#L138-L200
  locator: vllm_metax/envs.py#L138-L200
  role: implementation
- key: env-defs
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/envs.py#L16-L134
  locator: vllm_metax/envs.py#L16-L134
  role: implementation
aliases:
- vLLM-MetaX 平台配置钩子
- vllm-metax-platform-hooks
- MacaPlatform check_and_update_config
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
claims:
- id: platform-identity
  kind: code
  section: 平台身份与能力
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - platform-base
  locator: vllm_metax/platform.py#L138-L227
  note: MacaPlatformBase 继承 Platform，_enum=OOT，device_name=maca，device_type=cuda，dispatch_key=CUDA，dist_backend=nccl，device_control_env_var=CUDA_VISIBLE_DEVICES；is_sleep_mode_available 返回 True，is_pin_memory_available 返回 True，is_cumem_allocator_available 查询 cumem_available；MACA fork pin 源码事实，platform scope unknown。
- id: config-rewrites
  kind: code
  section: 配置改写
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - check-config
  locator: vllm_metax/platform.py#L297-L394
  note: check_and_update_config 拒绝 PCP>1 与 DP>1 同时启用；worker_cls=auto 时解析自定义 worker；gemma4 强制关闭 is_mm_prefix_lm；sleep_mode_backend 从 cumem 改为 macamem；追加 4 个稀疏/DSA attention op、disable_cascade_attn=True、mla_prefill_backend=FLASH_ATTN；按 hidden_size 设置 VLLM_TUNED_CONFIG_FOLDER；enable_jit_warmup=True，cutedsl/flashinfer warmup=False。
- id: env-defaults
  kind: code
  section: 环境默认覆盖
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - env-overrides
  - env-defs
  locator: vllm_metax/platform.py#L1080-L1125; vllm_metax/envs.py#L16-L134
  note: 模块导入时用 maybe_override_vllm_env 设置 VLLM_USE_FLASHINFER_SAMPLER（跟随 VLLM_METAX_USE_FLASHINFER_SAMPLER，默认关闭）、VLLM_ENGINE_READY_TIMEOUT_S=7200、VLLM_FLOAT32_MATMUL_PRECISION=high、VLLM_USE_DEEP_GEMM_E8M0=False、VLLM_DEEP_GEMM_WARMUP=skip、VLLM_DISABLE_SHARED_EXPERTS_STREAM=True、VLLM_MEMORY_PROFILER_ESTIMATE_CUDAGRAPHS=False、VLLM_TRITON_USE_TD=False；envs.py 声明多个默认开启/关闭的 MetaX 开关。
- id: override-priority
  kind: code
  section: 覆盖优先级边界
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - env-helper
  locator: vllm_metax/envs.py#L138-L200
  note: maybe_override_vllm_env 仅接受已登记 env 名；若 os.environ 已设置同名非空值，非 forced 只告警并返回保留用户值，forced=True 才覆盖；覆盖时替换 vllm envs.environment_variables 解析器并同步写 os.environ（bool 写 1/0，None 删除变量）。
---
# vLLM-MetaX（MACA fork，pin 2b99eff7）平台钩子：MacaPlatform 能力声明、配置改写与默认环境覆盖

本卡固定 `vLLM-MetaX` MACA fork 提交 `2b99eff74caa80616ad5b9afd20502b34b194ed1`（`master` / `v0.19.1rc0-414-g2b99eff7`）；平台 scope 记为 `unknown`：源码 pin 说明 MACA 插件行为，不按 SKU 声明硬件支持，也不以 `c500` 或 `any` 穿过平台过滤。

## 平台身份与能力

`MacaPlatformBase` 设置 `_enum = PlatformEnum.OOT`、`device_name = "maca"`、`device_type = "cuda"`、`dispatch_key = "CUDA"`、`ray_device_key = "GPU"`、`dist_backend = "nccl"`、`device_control_env_var = "CUDA_VISIBLE_DEVICES"`，并在 `ray_noset_device_env_vars` 中列出 `RAY_EXPERIMENTAL_NOSET_CUDA_VISIBLE_DEVICES`；`is_cuda_alike()` 与 `is_maca()` 返回 True，`is_sleep_mode_available()` 与 `is_pin_memory_available()` 返回 True，`is_cumem_allocator_available()` 通过导入 `cumem_available` 判断（[platform.py:138-227](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L138-L227)）。`device_type=cuda` 与 `device_name=maca` 并存的原因（上游 `Platform` 字段契约）见 [插件入口点](../plugin-registration/entrypoints.md)。

## 配置改写

`check_and_update_config(vllm_config)` 执行以下强制改写（[platform.py:297-394](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L297-L394)）：

- `prefill_context_parallel_size > 1` 且 `data_parallel_size > 1` 时抛 `ValueError("PCP does not support data parallelism on CUDA yet.")`。
- `parallel_config.worker_cls == "auto"` 时用 `resolve_worker_cls(additional_config, enforce_eager)` 覆盖。
- `model_config.is_mm_prefix_lm` 且 `model_type == "gemma4"` 时告警并强制设为 False。
- `sleep_mode_backend == "cumem"` 时改为 `"macamem"`。
- `compilation_config._attention_ops` 追加 `vllm::mx_sparse_attn_indexer`、`vllm::mx_sparse_attn_indexer_bf16`、`vllm::mx_sparse_attn_indexer_int8`、`vllm::mx_deepseek_v4_attention`。
- `model_config.disable_cascade_attn = True`；`attention_config.mla_prefill_backend = MLAPrefillBackendEnum.FLASH_ATTN`。
- 用 `model_config.get_hidden_size()` 组装 `configs/H=<hidden_size>` 目录并经 `maybe_override_vllm_env` 设为 `VLLM_TUNED_CONFIG_FOLDER`。
- `kernel_config` 设置 `enable_jit_warmup=True`、`enable_cutedsl_warmup=False`、`enable_flashinfer_autotune=False`。

## 环境默认覆盖

平台模块导入时调用 `maybe_override_vllm_env` 设置一组默认值：`VLLM_USE_FLASHINFER_SAMPLER` 跟随 `VLLM_METAX_USE_FLASHINFER_SAMPLER`（默认 0）、`VLLM_ENGINE_READY_TIMEOUT_S=7200`、`VLLM_FLOAT32_MATMUL_PRECISION="high"`、`VLLM_USE_DEEP_GEMM_E8M0=False`、`VLLM_DEEP_GEMM_WARMUP="skip"`、`VLLM_DISABLE_SHARED_EXPERTS_STREAM=True`、`VLLM_MEMORY_PROFILER_ESTIMATE_CUDAGRAPHS=False`、`VLLM_TRITON_USE_TD=False`（[platform.py:1080-1125](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L1080-L1125)）。`envs.py` 还声明了 `USE_PRECOMPILED_KERNEL`（默认 True）、`VLLM_METAX_OPTIMIZED_DP_ALL2ALL`（默认 True）、`MACA_VLLM_ENABLE_MCTLASS_FUSED_MOE`（默认 True）、`VLLM_METAX_USE_FLASHINFER_SAMPLER`（默认 False）、`VLLM_METAX_MASKED_INT8_MOE`（默认 True）、`VLLM_METAX_SOURCE_PACKED_MOE`（默认 False，兼容旧别名 `VLLM_METAX_W4A8_SOURCE_PACKED_MOE`）、`VLLM_METAX_NATIVE_MASKED_ACT`（默认 False）、`VLLM_METAX_MOONCAKE_EARLY_READY`（默认 True）等开关（[envs.py:16-134](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/envs.py#L16-L134)）。

## 覆盖优先级边界

`maybe_override_vllm_env(env_name, value, reason, forced=False)` 先校验变量名已登记在 vllm 或 MetaX `environment_variables` 中，否则 `KeyError`；若 `os.environ.get(env_name)` 为非空值且未设 `forced=True`，只记录警告并保留用户设置；`forced=True` 才覆盖。覆盖时把 `vllm.envs.environment_variables[env_name]` 替换成返回固定值的 lambda，并同步 `os.environ`：bool 写成 `"1"/"0"`，`None` 删除该变量（[envs.py:138-200](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/envs.py#L138-L200)）。因此用户显式设置的环境变量优先于平台默认覆盖，除非调用方显式 `forced=True`（本卡引用的平台导入覆盖均未传 forced）。

## 边界

- 仅静态核对 `vLLM-MetaX@2b99eff7`；未启动 vLLM 验证参数解析、配置生成或环境变量生效顺序。
- worker_cls 解析函数与 kernel warmup 的上游消费路径未逐一追踪；上游 vLLM 编译配置本身见 [上游 vLLM 的 torch.compile 集成](../torch-compile.md)。
- 平台 scope 为 `unknown`：不声明任何 SKU 上这些改写或环境覆盖的运行结果。

## 相关卡

- [插件入口点](../plugin-registration/entrypoints.md)
- [注意力后端优先级](../attention-backend-selection/backend-priority.md)
- [睡眠模式与显存分配器](../../concepts/sleep-mode-memory/sleep-and-wake.md)
- [W4A8 masked MoE](../w4a8-moe/w4a8-masked-moe.md)
- [上游 vLLM 的 torch.compile 集成](../torch-compile.md)
