---
type: Guide
title: SGLang KV 预算：mem_fraction_static 余量、token 上限与并发请求数
description: 按固定 0522 源码推导 KV 字节预算、最大 token 数与 max_running_requests 的解析顺序及边界。
tags:
- task.optimization
- task.implementation
- topic.memory
- topic.kv_cache
- topic.model_serving
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-18'
sources:
- key: kv-budget
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/kv_cache_configurator.py#L2706-L2776
  locator: python/sglang/srt/mem_cache/kv_cache_configurator.py#L2706-L2776
  role: implementation
- key: kv-constraints
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/kv_cache_configurator.py#L2806-L2833
  locator: python/sglang/srt/mem_cache/kv_cache_configurator.py#L2806-L2833
  role: implementation
- key: kv-maxreqs
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/kv_cache_configurator.py#L2835-L2888
  locator: python/sglang/srt/mem_cache/kv_cache_configurator.py#L2835-L2888
  role: implementation
- key: kv-resolve
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/kv_cache_configurator.py#L2890-L2943
  locator: python/sglang/srt/mem_cache/kv_cache_configurator.py#L2890-L2943
  role: implementation
- key: kv-hybrid
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/kv_cache_configurator.py#L351-L366
  locator: python/sglang/srt/mem_cache/kv_cache_configurator.py#L351-L366
  role: implementation
- key: kv-mamba-reduce
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/kv_cache_configurator.py#L3113-L3118
  locator: python/sglang/srt/mem_cache/kv_cache_configurator.py#L3113-L3118
  role: implementation
aliases:
- SGLang KV 容量推导
- sglang-kv-budget
- mem_fraction_static slack
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
claims:
- id: slack-formula
  kind: code
  section: 预算公式
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - kv-budget
  - kv-mamba-reduce
  note: KV 字节预算 = 当前可用显存 - slack - 多模态预留；slack 基础为 pre_model_load_memory*(1-mem_fraction_static)，Mamba 混合模型在 post-capture KV 激活且非 capped full-prefill 角色时至少提升到 pre_capture_activation_reserve_mb(device_memory_capacity)/1024；rest_memory 再经 _handle_max_mamba_cache 扣除 mamba_state_memory；若 rest_memory<=0 报错并给出最小可行 mem_fraction_static；返回字节为 int(rest_memory * (1 << 30))。
- id: token-constraints
  kind: code
  section: token 上限与 PP 同步
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - kv-constraints
  - kv-hybrid
  note: max_total_tokens 取 min(profiled, user cap)，若用户值更大只警告；PP>1 时跨 rank 做 MIN all_reduce；统一内存下混合 SWA 容量取 min(allocator.size_full, max_total_tokens)（无用户上限时取 allocator.size_full），非统一内存回退 full_capacity or swa_capacity。
- id: max-num-reqs
  kind: code
  section: 并发请求数推导
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - kv-maxreqs
  note: 默认估算为 clamp(int(token_capacity/context_len*512), 2048, 4096)，再与 token_capacity//2 取小；用户 max_running_requests 先整除 attn_dp_size 分摊并同样受 token_capacity//2 限制；在 mambaish_config 分支中再受 max_mamba_cache_size//ratio 限制，该分支结果<=0 抛 RuntimeError。
- id: resolve-order
  kind: code
  section: 解析顺序与配置边界
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - kv-resolve
  note: 顺序为 profile 字节预算 -> config_from_budget -> 以 max_total_num_tokens 解析 max_running_requests -> finalize_with_max_running_requests；统一内存字节向下按 4096 对齐，token 约束只能降低不能抬高容量。
---
# SGLang KV 预算：mem_fraction_static 余量、token 上限与并发请求数

## 预算公式

`_profile_available_bytes` 先 `gc.collect()` 再读取可用显存，`slack_gb = pre_model_load_memory * (1 - mem_fraction_static)`，再减去多模态运行时预留；因此 `mem_fraction_static` 在这里表现为“非静态运行时余量”旋钮，而不是 KV 池硬上限（[kv_cache_configurator.py:2706-2754](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/kv_cache_configurator.py#L2706-L2754)）。若模型含 Mamba/线性注意力等状态缓存（`mambaish_config`）且 post-capture KV sizing 生效、又不是 capped full-prefill 角色，`slack_gb` 还会至少提升到 `pre_capture_activation_reserve_mb(device_memory_capacity)/1024`，随后 `rest_memory` 会经 `_handle_max_mamba_cache` 扣除 `mamba_state_memory`（[kv_cache_configurator.py:2723-2756](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/kv_cache_configurator.py#L2723-L2756)、[kv_cache_configurator.py:3113-3118](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/kv_cache_configurator.py#L3113-L3118)）。若 `rest_memory <= 0`，抛错给出 `minimum_mem_fraction_static = 1 - available/pre` 与向上取整到三位小数的建议值；否则返回 `int(rest_memory * (1 << 30))` 字节（[kv_cache_configurator.py:2758-2776](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/kv_cache_configurator.py#L2758-L2776)）。

## token 上限与 PP 同步

`_apply_token_constraints` 把 `max_total_tokens` 作为上限与推导值取小；用户给得更大时只记警告并仍用推导值。`pp_size > 1` 时对 token 容量做 `ReduceOp.MIN` 的 all-reduce，使各流水级采用最小容量（[kv_cache_configurator.py:2806-2833](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/kv_cache_configurator.py#L2806-L2833)）。统一内存模式下混合 SWA 的容量直接取 `min(allocator.size_full, max_total_tokens)`（未设置上限则用 `allocator.size_full`），非统一内存才回退 `full_capacity or swa_capacity`（[kv_cache_configurator.py:351-366](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/kv_cache_configurator.py#L351-L366)）。

## 并发请求数推导

`resolve_max_num_reqs` 先用 `estimated = int(token_capacity / context_len * 512)` 并夹在 `[2048, 4096]`。用户指定 `max_running_requests` 时先整除 `attn_dp_size` 得到每 worker 请求数，再与 `token_capacity // 2` 取小；未指定时用 `min(estimated, token_capacity // 2)`（[kv_cache_configurator.py:2835-2849](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/kv_cache_configurator.py#L2835-L2849)）。在 `mambaish_config` 分支中，Mamba/线性注意力混合模型再用 `max_mamba_cache_size // ratio` 收紧；该分支结果为 0 或负数时抛 `RuntimeError` 并列出降低请求数、提高 `mem_fraction_static` 或换更大显存的自检建议（[kv_cache_configurator.py:2850-2888](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/kv_cache_configurator.py#L2850-L2888)）。

## 解析顺序与配置边界

`_resolve_memory_pool_config` 的顺序固定为：profile 字节预算 → `config_from_budget` → 用 `config.max_total_num_tokens` 调 `resolve_max_num_reqs` → `finalize_with_max_running_requests` → 记录 `mem_fraction_static`（[kv_cache_configurator.py:2890-2906](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/kv_cache_configurator.py#L2890-L2906)）。`config_from_budget` 在统一内存下把总字节向下按 4096 对齐，并把 `max_total_tokens`/可选 `cap_tokens` 作为只能下调的上限；若容量被改小会重新按 token 数推导池大小（[kv_cache_configurator.py:2908-2943](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/kv_cache_configurator.py#L2908-L2943)）。

## 边界

- 仅静态核对 dab23465；未在硬件上分配实际显存，数值依赖运行时模型权重与可用显存。
- 未覆盖所有 pool 家族（Mamba/SWA/DSA/MLA 专用池）最终折算，可能需结合具体配置复核。

## 相关卡

- [SGLang KV 显存指南](../../guides/kv-memory.md)
- [分页 KV 分配](../../../shared/concepts/kv-cache-state/paged-kv-allocation.md)
- [预填充准入](../prefill-admission/admission-gates.md)
