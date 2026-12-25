---
type: Runbook
title: KV Cache 布局与 dtype 不匹配
description: 缓存写路径与 attention 读路径必须在物理布局（NHD/HND）、dtype（E4M3/E5M2/INT8）、scale 布局和 page 元数据上一致；记录 mcoplib 39511c53 的当前分支、FlashMLA 拒绝 FP8、sV 别名风险与验证矩阵。
tags:
- task.debugging
- task.validation
- topic.kv_cache
- topic.attention
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/cache-layout-mismatch.md
  locator: wiki/patterns/cache-layout-mismatch.md
- key: cache-kernels
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/cache_kernels.cu#L586-L645
  locator: op/vllm/cache_kernels.cu#L268-L292, L586-L645, L1268-L1295
- key: flashmla-api
  role: implementation
  snapshot: practice-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_api/flash_api.cpp#L65-L86
  locator: csrc/flash_api/flash_api.cpp#L70, L85, L122
- key: flashmla-mla
  role: implementation
  snapshot: practice-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_16x16_4waves_stage1_xcore1000.h#L264-L266
  locator: csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_16x16_4waves_stage1_xcore1000.h#L264-L266
- key: infer-assert
  role: implementation
  snapshot: practice-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/prefill_utils.cuh#L283-L314
  locator: include/flashinfer/attention/prefill_utils.cuh#L283, L314
- key: commit-flashmla
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/flashmla/48b347b79493.md#L28-L40
  locator: sources/commits/flashmla/48b347b79493.md#L28-L40
- key: commit-infer
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcflashinfer/4d23f89fab84.md#L1-L40
  locator: sources/commits/mcflashinfer/4d23f89fab84.md#L1-L40
aliases:
- pattern-cache-layout-mismatch
- cache-layout-mismatch
- kv-cache-layout
- nhd
- hnd
- fp8-kv
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- wrong-kv-values
- fp8-misencoded
- ignored-vcache
- paged-oob
steps:
- 对每个 cache 张量断言物理 strides（NHD/HND）而非从单一 stride 猜测；检查 key/value/scale 的 dtype 与形状。
- 通过写→读往返校验 NHD 与 HND、E4M3/E5M2/INT8、per-tensor/per-channel/per-group scale，并覆盖最后半页。
- 传给 attention 独立哨兵 V cache 与独立 scales，确认参数确实被读取。
- 在 wrapper 边界检查 page 索引、position 与 last_page_len；FP8 GEMM 支持不等于 FP8 attention/KV 支持。
exit_criteria:
- 写→读在指定布局、dtype、部分页与 page 边界上与参考一致。
- 不支持的 FP8 KV/布局组合明确拒绝；被忽略的参数若允许别名需在接口文档写明。
rollback: 回退到已验证的布局/dtype 路径或连续 cache；若当前内核硬编码 E4M3，不要用 E5M2 数据运行后只改 scale。
claims:
- id: cache-pinned-behavior
  kind: code
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - cache-kernels
  locator: op/vllm/cache_kernels.cu#L268-L292, L586-L645, L1268-L1295
  note: 本地 mcoplib 39511c53 的 reshape_and_cache_flash_kernel 从 key_cache.stride(2) 得到 head_stride，并以 head_stride==head_size 分支 NHD/HND（L613-645），不再只是单一失败判定；但 CopyWithScaleOp 非 auto/int8 分支仍写 c10::Float8_e4m3fn（L292），而 launcher 注释 DISPATCH_BY_KV_CACHE_DTYPE 路由 auto/fp8_e4m3/fp8_e5m2（L1268-1276），说明 E5M2 存在被当 E4M3 编码的静态路径。
- id: flashmla-fp8-v
  kind: code
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - flashmla-api
  - flashmla-mla
  - commit-flashmla
  locator: csrc/flash_api/flash_api.cpp#L70, L85, L122; stage1_xcore1000.h#L264-L266
  note: 本地 FlashMLA 82c9f1bb 在 flash_api.cpp 明确拒绝 Sparse FP8 MLA、FP8 KV Cache 与 kvcache API fp8；xcore1000 dense kernel 写 Tensor sV = make_tensor(sK.data(), ...)，即 V 布局来自 sK 共享内存。旧 Wiki 记录 48b347b79493 起独立 vcache 被接受但从不读取，本仓未重跑该旧版本。
- id: infer-checks
  kind: doc
  section: 反例与停止条件
  scope:
    platforms:
    - c500
  evidence:
  - infer-assert
  - commit-infer
  - old-wiki
  locator: include/flashinfer/attention/prefill_utils.cuh#L283, L314; wiki/patterns/cache-layout-mismatch.md
  note: 本地 McFlashInfer 4d23f89 的 prefill_utils.cuh 有多处 static_assert("SwizzleMode::k64B is not supported") 字符串字面量消息（L283 等）；C++ 标准要求消息为字符串字面量但该写法在编译器上可能是有效断言，旧 Wiki 的“no-op 守卫”说法未在本仓构建验证。旧 Wiki 还记录 McFlashInfer 未校验位置/页索引、TileOPs 未检查越界池 slot，均需在 wrapper 层验证。
gaps: []
---
# KV Cache 布局与 dtype 不匹配

## 症状与触发条件

- NHD 正确而 HND 视图错误（或相反）；只有第一个 head/page 正确，后续 page 读到陈旧数据。
- FP8 E5M2 cache 数值按 E4M3 解码，出现范围/scale 异常。
- 传入单独分配的 V cache 结果完全不变（参数被忽略）。
- 只在最后部分页、越界 slot、非默认 stride/切片或混合 dtype 时失败；kernel 返回成功。

## 诊断证据与机制

| 机制 | 固定源码/记录 | 边界 |
|---|---|---|
| HND/NHD 分支 | 本地 mcoplib `op/vllm/cache_kernels.cu:586-645`：`head_stride = key_cache.stride(2)`，`is_contiguous_heads = (head_stride == head_size)`；true 走 NHD 连续向量拷贝，false 走 HND 按 head 跨步循环 | 这是当前固定提交 `39511c53` 的实现；旧 Wiki 记录的“用 stride(2)==head_size 猜布局导致 HND 失败”已不足以描述当前源码。仍应在 wrapper 断言物理布局，因为其他 cache kernel/模型路径不一定共享此分支 |
| E5M2 vs E4M3 | 本地 `cache_kernels.cu:268-292` 的 `CopyWithScaleOp`：`kAuto` 直接转、`kInt8` 舍入饱和到 [-127,127]，其余分支一律 `c10::Float8_e4m3fn`；launcher 注释（`L1268-1276`）称 `DISPATCH_BY_KV_CACHE_DTYPE` 路由 auto/fp8_e4m3/fp8_e5m2 | **静态推断**：若 E5M2 实例化进入此 kernel，其写出会被编码为 E4M3；本仓未做运行时往返测试 |
| V cache 别名 | 本地 FlashMLA `82c9f1bb` `xcore1000/...stage1_xcore1000.h:264-266`：`Tensor sV = make_tensor(sK.data(), ...)`；`flash_api.cpp:70,85,122` 拒绝 FP8 KV/稀疏 FP8/kvcache fp8 | MLA 的 V 与 K 共享/别名存储；旧 Wiki 记录 48b347b79493 起独立 vcache 被接受但不读，需用哨兵张量验证 |
| 类型/页边界校验 | 旧 Wiki 记录 McFlashInfer `4d23f89` 不检查 position/page index/last_page_len 及 v_cache dtype/FP8 scale；TileOPs 不检查越界池 slot | 来源报告；本地 McFlashInfer `prefill_utils.cuh:283` 等有 `static_assert("...")` 字符串消息，需在编译器/构建中核实，不把静态推断当运行结果 |

## 处置步骤

1. 在入口断言布局：打印并校验 `key_cache/value_cache` 的 shape/strides（NHD 为 `[num_blocks, block_size, num_heads, head_size]` 且 head 连续？HND 为 `[num_blocks, num_heads, block_size, head_size]` 且 head 跨步），不要仅从单一 stride 条件推断。
2. 对每种 dtype（auto、int8、fp8_e4m3、fp8_e5m2）执行写→读往返，比对量化前后值；若 E5M2 路径未实现，明确拒绝。
3. 给 V cache 与 scales 填独立哨兵值，调用后确认输出随哨兵变化，验证参数未被别名忽略。
4. 检查 page 元数据：slot_mapping 边界、block_table 索引、position、last_page_len，并覆盖最后半页与最大页号。
5. 区分 FP8 GEMM 支持与 FP8 attention/KV 支持；后者按 `flash_api.cpp` 的拒绝条件测试。

## 退出条件与回滚

- 退出条件：NHD 与 HND、所有支持 dtype/scale 布局、最后部分页与边界 page 元数据均通过写→读往返；不支持组合有明确错误，哨兵参数确实被读取。
- 回滚：回退到已验证的 cache 写/读路径；不要把 E5M2 当 E4M3 运行后只调 scale，也不要接受被忽略的独立 V cache 而无声继续。

## 反例与停止条件

- **反例：只测 NHD 连续首 head。** 覆盖不到 HND、跨页和最后部分页。
- **反例：类型断言只看缓存 dtype。** E5M2/E4M3 的位宽相同，错误编码表现为数值范围问题，必须做量化往返。
- **反例：认为 FP8 不支持是 kernel bug。** FlashMLA 源码明确在 API 层拒绝 FP8 KV；这是接口约束，需按支持矩阵处理。
- **停止条件：** 未在目标布局+dtype 上完成写→读往返（含最后部分页）之前，不把 cache kernel 标为正确。

## 参考与旧链接

- 旧 Wiki 页面：[cache-layout-mismatch](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/cache-layout-mismatch.md)（`pattern-cache-layout-mismatch`，`confidence: source-reported`）
- 相关卡：[silent-wrong-answer](silent-wrong-answer.md)、[fine-grained-quantization](../optimizations/fine-grained-quantization.md)、[vectorized-loads](../optimizations/vectorized-loads.md)、[kernel-kv-cache](../operators/kv-cache.md)、[kernel-paged-attention](../operators/paged-attention.md)、[kernel-flashmla](../operators/flashmla.md)、[kernel-flash-attention](../operators/flash-attention.md)
