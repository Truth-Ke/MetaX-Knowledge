---
type: Guide
title: MACA attention、indexer 与稀疏解码（v0522）
description: v0522 的 DSV4 index cache 类型/打分分派、DSV4.1 v41 indexer DeepGEMM 门控、mHC pre/post 的 MX_OPT_* 开关与 MACA 线程参数，以及 MiniMax decode topk 的 64-lane 分支。
tags:
- task.lookup
- topic.attention
- topic.kv_cache
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: env-mx
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L744-L754
  locator: python/sglang/srt/environ.py:744-754
  role: reference
- key: env-attn
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1668-L1684
  locator: python/sglang/srt/environ.py:1668-1684
  role: reference
- key: env-index
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1719-L1722
  locator: python/sglang/srt/environ.py:1719-1722
  role: reference
- key: index-kind
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsv4/index_cache_kind.py#L14-L58
  locator: python/sglang/srt/layers/attention/dsv4/index_cache_kind.py:14-58
  role: implementation
- key: v41-init
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsv4/v41_indexer/__init__.py#L29-L98
  locator: python/sglang/srt/layers/attention/dsv4/v41_indexer/__init__.py:29-98
  role: implementation
- key: indexer-paged
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsv4/indexer.py#L807-L856
  locator: python/sglang/srt/layers/attention/dsv4/indexer.py:807-856
  role: implementation
- key: indexer-q
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsv4/indexer.py#L1235-L1260
  locator: python/sglang/srt/layers/attention/dsv4/indexer.py:1235-1260
  role: implementation
- key: dsa-kpool
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsa/dsa_indexer_kpool.py#L72-L78
  locator: python/sglang/srt/layers/attention/dsa/dsa_indexer_kpool.py:72-78
  role: implementation
- key: dsa-kpool-dtype
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsa/dsa_indexer_kpool.py#L247-L265
  locator: python/sglang/srt/layers/attention/dsa/dsa_indexer_kpool.py:247-265
  role: implementation
- key: mhc-branches
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/layernorm/mhc.py#L229-L235
  locator: python/sglang/kernels/ops/layernorm/mhc.py:229-235
  role: implementation
- key: mhc-pre
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/layernorm/mhc.py#L1131-L1145
  locator: python/sglang/kernels/ops/layernorm/mhc.py:1131-1145
  role: implementation
- key: mhc-post
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/layernorm/mhc.py#L1404-L1406
  locator: python/sglang/kernels/ops/layernorm/mhc.py:1404-1406
  role: implementation
- key: mhc-thread
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/layernorm/mhc.py#L510-L512
  locator: python/sglang/kernels/ops/layernorm/mhc.py:510-512
  role: implementation
- key: mhc-vllm
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/layernorm/mhc_vllm.py#L252-L269
  locator: python/sglang/kernels/ops/layernorm/mhc_vllm.py:252-269
  role: implementation
- key: v4-prefill
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/deepseek_v4_backend.py#L4130-L4136
  locator: python/sglang/srt/layers/attention/deepseek_v4_backend.py:4130-4136
  role: implementation
- key: paged-logits
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsv4/indexer.py#L1094-L1096
  locator: python/sglang/srt/layers/attention/dsv4/indexer.py:1094-1096
  role: implementation
- key: minimax-topk
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/jit/csrc/minimax/minimax_decode_topk.cuh#L594-L652
  locator: python/sglang/kernels/jit/csrc/minimax/minimax_decode_topk.cuh:594-652
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/topics/attention.md
  locator: knowledge/metax/topics/attention.md
  role: reference
aliases:
- topic-maca-attention
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
scope:
  knowledge: mixed
  engine: sglang-maca
  backends:
  - maca
  hardware:
  - c500
  - c550
  - c600u
claims:
- id: v0522-index-dtype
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
  - env-mx
  - env-index
  - index-kind
  - indexer-paged
  - indexer-q
  - dsa-kpool
  - dsa-kpool-dtype
  note: SGLANG_DSV4_INDEX_CACHE_TYPE 默认 int8；get_dsv4_index_cache_type() 非 MACA 恒 fp8，MACA 接受 int8/fp8/bf16/fp4；dsv4_index_cache_kind() 将 fp8 映射 FP8、MACA int8 映射 INT8，其余落 FP4。索引打分按 kind 选择 kernel：MACA 上 fp8 走 fp8_paged_mqa_logits，非 fp8 走 int8_paged_mqa_logits（bf16 走 bf16_paged_mqa_logits），fp4 走 fp8_fp4_paged_mqa_logits；q 侧量化输出 dtype 与 index cache type 对齐（fp8/int8/bf16，其他抛 NotImplementedError）。DSA IndexerKPool 只接受 fp8/int8。
  locator: python/sglang/srt/layers/attention/dsv4/indexer.py:807-856
- id: v0522-v41-deepgemm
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
  - v41-init
  - env-attn
  note: SGLANG_DSV41_FORCE_DEEPGEMM_INDEXER 默认 True，与 is_maca() 相与得到 ENABLE_DEEPGEMM_INDEXER。_use_deep_gemm_prefill：FP4 kind 检查 has_dense_fp4_indexer；INT8+MACA 检查 has_dense_int8_indexer；需要 (is_sm100_or_newer() 或 ENABLE_DEEPGEMM_INDEXER) 且能力函数存在且 (attn_cp_size>1 或未设 SGLANG_DSV41_TORCH_PREFILL_INDEXER)。decode 侧直接用 is_sm100_or_newer() 或 ENABLE_DEEPGEMM_INDEXER。is_sm100_or_newer() 要求 is_cuda() 且 device_capability major>=10。
  locator: python/sglang/srt/layers/attention/dsv4/v41_indexer/__init__.py:29-98
- id: v0522-mhc-switches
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
  - mhc-branches
  - mhc-pre
  - mhc-post
  - mhc-thread
  - mhc-vllm
  note: MX_OPT_MHC_PRE 与 MX_OPT_MHC_POST 默认 True；mHC pre 在 norm_weight is None 时进入 mhc_pre_vllm，其内部按 MX_OPT_MHC_PRE 选 mcoplib.tilelang_mhc_pre，否则回落 _mhc_pre_big_fuse；mHC post 按 MX_OPT_MHC_POST 选 mcoplib.tilelang_mhc_post。tilelang MHC prenorm 线程参数在 MACA 上取 MHC_PRE_THREAD_NUM=128、MHC_PRE_THREAD_BOUND=64。
  locator: python/sglang/kernels/ops/layernorm/mhc.py:1131-1406
- id: v0522-mx-hot-switches
  kind: code
  section: 开关与默认值
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - env-mx
  - v4-prefill
  - paged-logits
  note: 0522 MX_OPT_DSV4_PREFILL_ATTN、MX_OPT_TOPK_TRANSFORM、MX_OPT_MHC_PRE、MX_OPT_MHC_POST 默认均 True；MX_DSV4_PAGED_MQA_LOGITS_BACKEND 默认 "maca_c" 并作为 backend 参数传给 paged logits 函数。BF16 SWA prefill 仅在 MX_OPT_DSV4_PREFILL_ATTN 为真时走 v2（带 extra_kv）。
  locator: python/sglang/srt/environ.py:744-754
- id: v0522-minimax-topk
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
  - minimax-topk
  note: MiniMax decode topk 在 v0522 的排序分支：USE_ROCM 走 64-lane ballot；__MACACC__ 走独立 64-lane 分支，并在编译期断言 kMaxTopK<=64、kCTASize%64==0；其它走通用分支。注释明确输出必须升序（MSA consumer 假设）。
  locator: python/sglang/kernels/jit/csrc/minimax/minimax_decode_topk.cuh:594-652
---
## 机制

- **index cache 类型与打分**：`SGLANG_DSV4_INDEX_CACHE_TYPE` 默认 `int8`。`get_dsv4_index_cache_type()` 在非 MACA 上恒返回 `fp8`，MACA 上接受 `int8`/`fp8`/`bf16`/`fp4`；`dsv4_index_cache_kind()`（`functools.cache`）把 `fp8` 映射 FP8、MACA+`int8` 映射 INT8，其余（包括非 MACA int8、bf16、fp4）落到 FP4。
  - paged 打分：MACA 上 `fp8` 走 `deep_gemm.fp8_paged_mqa_logits`，非 fp8 走 `int8_paged_mqa_logits`；`use_bf16_indexer` 走 `deep_gemm.bf16_paged_mqa_logits`；FP4 indexer 走 `deep_gemm.fp8_fp4_paged_mqa_logits`。
  - q 侧量化：`index_cache_type` 为 fp8/int8/bf16 时输出对应 dtype，其他值抛 `NotImplementedError`。
  - DSA 侧 `IndexerKPool` 只有 fp8（raw uint8 / real float8_e4m3fn）与 int8（raw/real int8）两种，`_assert_index_k_buf_dtype` 校验 buffer dtype。
- **DSV4.1 v41 indexer**：`ENABLE_DEEPGEMM_INDEXER = SGLANG_DSV41_FORCE_DEEPGEMM_INDEXER(默认 True) and is_maca()`。`_use_deep_gemm_prefill` 按 `dsv4_index_cache_kind()` 选 `has_dense_fp4_indexer` 或（MACA）`has_dense_int8_indexer`，并要求 `(is_sm100_or_newer() or ENABLE_DEEPGEMM_INDEXER)`、能力函数存在以及 `attn_cp_size>1` 或未开启 `SGLANG_DSV41_TORCH_PREFILL_INDEXER`。`is_sm100_or_newer()` 判据是 `is_cuda()` 且 `get_device_capability()[0] >= 10`。
- **mHC pre/post 与 MX 开关**：四个 `MX_OPT_*` 默认均 True（`MX_OPT_DSV4_PREFILL_ATTN`、`MX_OPT_TOPK_TRANSFORM`、`MX_OPT_MHC_PRE`、`MX_OPT_MHC_POST`）。`mhc_pre` 在 `norm_weight is None` 时进入 `mhc_pre_vllm`，按 `MX_OPT_MHC_PRE` 选 `mcoplib.tilelang_mhc_pre` 或 `_mhc_pre_big_fuse`；`mhc_post` 按 `MX_OPT_MHC_POST` 选 `mcoplib.tilelang_mhc_post`。MACA 上 tilelang MHC prenorm 线程参数为 128/64（线程数/边界）。
- **其它开关**：`MX_DSV4_PAGED_MQA_LOGITS_BACKEND` 默认 `maca_c`，作为 `backend=` 传给 paged logits 调度；`MX_OPT_DSV4_PREFILL_ATTN` 控制 bf16 SWA prefill 是否走 v2（带 `extra_kv`）。
- **MiniMax decode topk 排序**：v0522 源码含 `USE_ROCM` 64-lane、`__MACACC__` 64-lane（断言 `kMaxTopK<=64`、`kCTASize%64==0`）与通用分支；注释要求输出升序。

## 开关与默认值

| 开关 | 默认 | 位置（v0522） |
|---|---|---|
| `MX_OPT_TOPK_TRANSFORM` | True | `environ.py:752` |
| `MX_OPT_MHC_PRE` | True | `environ.py:753` |
| `MX_OPT_MHC_POST` | True | `environ.py:754` |
| `MX_OPT_DSV4_PREFILL_ATTN` | True | `environ.py:751` |
| `MX_DSV4_PAGED_MQA_LOGITS_BACKEND` | `maca_c` | `environ.py:750` |
| `SGLANG_DSV4_INDEX_CACHE_TYPE` | `int8` | `environ.py:1721` |
| `SGLANG_DSA_INDEX_CACHE_TYPE` | `int8` | `environ.py:1722` |
| `SGLANG_DSV41_FORCE_DEEPGEMM_INDEXER` | True | `environ.py:1684` |
| `SGLANG_OPT_FUSE_MHC_POST_PRE` | False | `environ.py:1668` |
| `SGLANG_OPT_USE_JIT_INDEXER_METADATA` | False | `environ.py:1674` |
| `SGLANG_DSA_MQA_LOGITS_FREE_MEM_FRACTION` | 0.2 | `environ.py:1802` |

## 限制与坑

- `MX_OPT_MHC_PRE` 只在 `mhc_vllm` 内部生效，外层前提仍是 `norm_weight is None`；单独开开关不会切换外层入口。
- 四个 `MX_OPT_*` 默认即开启；做 A/B 必须显式设 0，且 env 是进程级，启动后改无效。
- `SGLANG_DSV4_INDEX_CACHE_TYPE` 与 `SGLANG_DSA_INDEX_CACHE_TYPE` 并存，设错变量不会作用于另一条路径。
- `dsv4_index_cache_kind()` 带缓存，运行期改 env 不会生效；与字符串解析器对 bf16/非 MACA int8 的解析不一致。
- `__MACACC__` 64-lane 分支的 `static_assert(kMaxTopK<=64)` 与 `kCTASize%64==0` 是编译期约束。
- 未在 MACA 实机运行；性能未测。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 迁移溯源

- 旧 Wiki 卡：`attention`（`knowledge/metax/topics/attention.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-attn`、`src-metax-docs`
- 旧字段 `type`：`Guide`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`topic-maca-attention`（`knowledge/metax/topics/attention.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`topic`
- 旧字段 `verified_at`：`2026-11-26`
- 旧字段 `confidence`：`verified`

### 相关卡

- [topic-maca-overview](overview.md) (`inference/sglang/guides/overview`)
- [topic-maca-kv-memory](kv-memory.md) (`inference/sglang/guides/kv-memory`)
- [topic-maca-quant](quantization.md) (`inference/sglang/guides/quantization`)
- [topic-maca-moe](maca-moe-dispatch.md) (`inference/sglang/guides/maca-moe-dispatch`)
- [pitfall-mcoplib-import](../runbooks/pitfall-mcoplib-import.md) (`inference/sglang/runbooks/pitfall-mcoplib-import`)
- [cap-index-cache](../capabilities/cap-index-cache.md) (`inference/sglang/capabilities/cap-index-cache`)
- [cap-jit-deepgemm](../capabilities/cap-jit-deepgemm.md) (`inference/sglang/capabilities/cap-jit-deepgemm`)

### 旧来源

- `upstream-metax-attn`
- `src-metax-docs`

### 旧 Wiki 结构化字段

```yaml
scope:
  knowledge: mixed
  engine: sglang-maca
  backends:
  - maca
  hardware:
  - c500
  - c550
  - c600u
confidence: verified
evidence_level: source_verified
verified_at: '2026-11-26'
```
