---
type: Concept
title: 基于延迟模型的动态分块大小（二次拟合）
description: 用实测 prefill 延迟拟合 f(l)=a*l^2+b*l+c，按目标延迟求下一步 chunk 大小并做平滑、页对齐与上下界约束；附 SGLang 实现。
tags:
- task.design
- task.optimization
- topic.model_serving
- topic.performance
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-18'
sources:
- key: dcs-profile
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler_components/dynamic_chunk_sizer.py#L67-L131
  locator: python/sglang/srt/managers/scheduler_components/dynamic_chunk_sizer.py#L67-L131
  role: implementation
- key: dcs-sampling
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler_components/dynamic_chunk_sizer.py#L133-L258
  locator: python/sglang/srt/managers/scheduler_components/dynamic_chunk_sizer.py#L133-L258
  role: implementation
- key: dcs-fit
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler_components/dynamic_chunk_sizer.py#L261-L343
  locator: python/sglang/srt/managers/scheduler_components/dynamic_chunk_sizer.py#L261-L343
  role: implementation
- key: dcs-predict
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler_components/dynamic_chunk_sizer.py#L345-L414
  locator: python/sglang/srt/managers/scheduler_components/dynamic_chunk_sizer.py#L345-L414
  role: implementation
- key: dcs-sched
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4025-L4031
  locator: python/sglang/srt/managers/scheduler.py#L4025-L4031
  role: implementation
- key: dcs-env
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L600-L607
  locator: python/sglang/srt/environ.py#L600-L607
  role: implementation
- key: dcs-init
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L1343-L1361
  locator: python/sglang/srt/managers/scheduler.py#L1343-L1361
  role: implementation
aliases:
- 动态分块二次延迟模型
- dynamic-chunk-sizing-quadratic
- latency model chunk size
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: generic-model
  kind: code
  section: 延迟模型思想
  scope:
    framework: none
    platforms: any
  evidence:
  - dcs-fit
  - dcs-predict
  note: 以 f(l)=a*l^2+b*l+c 近似 prefill 总延迟，a>0 反映注意力二次项；先按静态基准 chunk 定义目标增量 T=f(B)-f(0)，再由 f(L+x)-f(L)=T 解一元二次方程得到下一步 x，无法求解时退回静态 chunk。
- id: fit
  kind: code
  section: 拟合约束
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - dcs-fit
  note: 拟合跳过首个样本（无 warmup 偏慢），剔除首样本后至少需要 8 个样本；最小二乘解出 a,b,c；a<=0 抛 ValueError（依据注意力 O(n^2)），b<0 告警并置 0；目标延迟<=0 抛 ValueError。
- id: profiling
  kind: code
  section: 启动剖析
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - dcs-profile
  - dcs-sampling
  - dcs-init
  note: 仅当 enable_dynamic_chunking 且 pp_size>1 时创建 DynamicChunkSizer，并仅当 profile_and_fit() 返回 True 时启用；PP0 生成最多 128 个长度按 int(B*1.25 - i*(B*1.25//128)) 计算（<=0 即停）的合成 prefill 请求，按匹配/锁定/KV 分配生命周期执行并设备同步计时，结束后在 req.kv.holds_kv 为真时释放 KV；样本经 world broadcast 发给所有 rank；仅 PP0 的 profiling 异常被捕获告警并使样本为 None（其它 rank 收到 None 时静默返回 False），fit 异常告警并返回 False；set_target_latency 异常不在 try 内会传播。
- id: constraints
  kind: code
  section: 平滑与边界
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - dcs-predict
  - dcs-env
  note: 预测值按 SGLANG_DYNAMIC_CHUNKING_SMOOTH_FACTOR（默认 0.75）在 base 与计算值间平滑，下限 base//4；向下对齐到 max(page_size,64)，不足一个对齐单位则提升为一个单位；再受 context_len-history_len-100 与 max_prefill_tokens 限制并再次向下对齐；小于对齐单位返回 None 保持静态大小；判别式为负或根<=0 也返回 None。
- id: scheduler-hook
  kind: code
  section: 调度接入
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - dcs-sched
  note: Scheduler 只在已有 chunked_req 且 dynamic_chunk_sizer 存在时，用 chunked_req.prefix_len 调 predict；返回非 None 时覆盖本步 chunked_prefill_size，否则沿用静态 self.chunked_prefill_size。
---
# 基于延迟模型的动态分块大小（二次拟合）

## 延迟模型思想

思路是把 prefill 计算时间近似为输入长度 `l` 的二次函数 `f(l) = a*l^2 + b*l + c`，其中二次项对应注意力随上下文长度增长的代价。先用静态基准 chunk 大小 `B` 定义目标增量延迟 `T = f(B) - f(0)`，然后在当前历史长度 `L` 下求满足 `f(L+x) - f(L) = T` 的下一步 chunk `x`。展开得到 `a*x^2 + (2*a*L + b)*x - T = 0`，取正根；当模型未就绪、判别式为负或根非正时，返回 `None`，调用方继续使用静态 chunk 大小。这样长前缀时自动缩小 chunk 以维持近似固定的单步 prefill 延迟，短前缀时允许更大 chunk。

## 拟合约束

SGLang 的 `ChunkSizePredictor.fit` 跳过第一个样本（注释：首次运行无 warmup 偏慢），其余样本至少 8 个才允许拟合；用 `np.linalg.lstsq` 解 `[l^2, l, 1]` 的系数。若二次系数 `a <= 0` 抛 `ValueError`（代码依据注意力 O(n²) 假设 `a` 必须为正），若线性系数 `b < 0` 则告警并置 0；`set_target_latency` 计算 `f(base_chunk_size)-f(0)`，若 `<= 0` 抛 `ValueError`（[dynamic_chunk_sizer.py:261-343](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler_components/dynamic_chunk_sizer.py#L261-L343)）。

## 启动剖析

`Scheduler.maybe_init_dynamic_chunk_sizer` 仅在 `enable_dynamic_chunking` 且 `pp_size > 1` 时创建 `DynamicChunkSizer`，且只有 `profile_and_fit()` 返回 True 才挂到 `self.dynamic_chunk_sizer`（[scheduler.py:1343-1361](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L1343-L1361)）。`DynamicChunkSizer.profile_and_fit` 只在 PP0 执行 `_profile_prefill_latency`：构造最多 128 个长度按 `int(B*1.25 - i*(B*1.25//128))` 计算（<=0 即停）的合成 token 序列，用 `SamplingParams(temperature=0, max_new_tokens=1)` 走 `init_next_round_input -> lock -> ScheduleBatch -> prepare_for_extend -> model_runner.forward` 并做设备同步计时，结束后在 `req.kv.holds_kv` 为真时调用 `release_kv_cache` 释放 KV 缓存（[dynamic_chunk_sizer.py:133-258](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler_components/dynamic_chunk_sizer.py#L133-L258)）。样本通过 `broadcast_pyobj(..., src=0)` 广播给全 world；仅 PP0 的 profiling 异常被捕获告警并使 samples 为 None，其它 rank 收到 None 时静默返回 False；fit 异常会告警并返回 False；`set_target_latency` 在 try 外，其异常会向上传播（[dynamic_chunk_sizer.py:67-131](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler_components/dynamic_chunk_sizer.py#L67-L131)）。

## 平滑与边界

`predict_next_chunk_size` 求出根后先做平滑：`smoothed = base + smooth_coeff * (calculated - base)`，`SGLANG_DYNAMIC_CHUNKING_SMOOTH_FACTOR` 默认 0.75（[environ.py:600-607](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L600-L607)），并把结果下限设为 `base_chunk_size // 4`，避免骤降。随后按 `alignment_size = max(page_size, 64)` 向下对齐；若不足一个对齐单位则提升为一个对齐单位，再与 `context_len - history_len - 100` 和可选 `max_chunk_size` 取 min；再次向下对齐后若小于对齐单位则返回 `None`。判别式为负或计算根 `<= 0` 时同样返回 `None`（[dynamic_chunk_sizer.py:345-414](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler_components/dynamic_chunk_sizer.py#L345-L414)）。

## 调度接入

SGLang scheduler 仅在“已有 chunked 请求正在续跑”且 `dynamic_chunk_sizer is not None` 时，取 `history_len = chunked_req.prefix_len` 调 `predict`；预测结果为非 None 就覆盖本步的 `chunked_prefill_size`，供随后 `PrefillAdder` 使用，否则保留静态 `self.chunked_prefill_size`（[scheduler.py:4025-4031](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4025-L4031)）。该设计把“chunk 大小”变成基于运行时延迟标定的自适应值，而不是纯静态配置；代价是启动时需要额外 profiling 样本并依赖拟合质量。

## 边界

- 仅静态核对 SGLang dab23465；二次模型是经验近似，未实测不同模型/长度下的误差、收益或硬件差异。
- 老实现/其他框架是否采用同类模型未在本卡核实；该机制假定 prefill 延迟可稳定拟合为二次函数。

## 相关卡

- [分块预填充](../../../shared/concepts/scheduling/chunked-prefill.md)
- [SGLang 预填充准入](../../../sglang/guides/prefill-admission/admission-gates.md)
- [SGLang KV 预算](../../../sglang/guides/kv-capacity/kv-budget.md)
