---
type: Guide
title: 共性 / 沐曦特有 / 分支知识地图（v0522 判据）
description: 区分 common、metax、branch、mixed 四类知识的代码判据，列出 v0522 特有实现点与各子系统卡片入口。
tags:
- task.lookup
- topic.terminology
- topic.architecture
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: platform
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/aot/python/sgl_kernel/platform.py#L7-L17
  locator: python/sglang/kernels/aot/python/sgl_kernel/platform.py:7-17
  role: implementation
- key: sbo
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/single_batch_overlap.py#L116-L126
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:116-126
  role: implementation
- key: layernorm
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/layernorm.py#L45-L55
  locator: python/sglang/srt/layers/layernorm.py:45-55
  role: implementation
- key: entry
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py#L57-L61
  locator: python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py:57-61
  role: implementation
- key: env-mx
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L744-L754
  locator: python/sglang/srt/environ.py:744-754
  role: reference
- key: index
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsv4/index_cache_kind.py#L14-L58
  locator: python/sglang/srt/layers/attention/dsv4/index_cache_kind.py:14-58
  role: implementation
- key: kimi
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/kvcache/kimi_k3_int8.py#L12-L41
  locator: python/sglang/kernels/ops/kvcache/kimi_k3_int8.py:12-41
  role: implementation
- key: dsa-layout
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsa/kv_cache_layout.py#L20-L42
  locator: python/sglang/kernels/ops/attention/dsa/kv_cache_layout.py:20-42
  role: implementation
- key: env-online
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1676-L1679
  locator: python/sglang/srt/environ.py:1676-1679
  role: reference
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/topics/common-vs-metax.md
  locator: knowledge/metax/topics/common-vs-metax.md
  role: reference
aliases:
- topic-common-vs-metax
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
scope:
  engine: sglang-maca
  backends:
  - maca
  hardware:
  - c500
  - c550
  - c600u
  knowledge: mixed
claims:
- id: v0522-taxonomy
  kind: code
  section: 分类判据
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - platform
  - sbo
  - layernorm
  - entry
  - env-mx
  note: 本仓以 v0522 代码判据分类：common=算法/机制层未被 fork 替换（本卡不引用 upstream 仓库，不做逐行 upstream 等价声明）；metax=依赖 is_maca()（torch 版本串含 metax）或 SGLANG_USE_MCOPLIB/MX_*/mcoplib/mctlassEx/设备名白名单；branch=仅在某一分支成立（当前只对 0522 固定源码作断言，cr1 历史记载未本地核验，不据此证明）；mixed=同卡两种成分需分节。v0522 metax 判据实例：is_maca() 检测 torch.__version__ 含 metax；use_mcoplib() 读 SGLANG_USE_MCOPLIB（手写解析，独立 wheel 不导入 sglang）；MACA DeepGEMM backend=mctlassEx；layernorm.py 顶层无条件 import mcoplib；SBO 设备名白名单 ("MetaX C550","MetaX C500")；MX_* env 块。
  locator: python/sglang/srt/environ.py:744-754
- id: v0522-branch-examples
  kind: code
  section: v0522 特有实现点（branch 类）
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - index
  - kimi
  - dsa-layout
  - env-online
  note: v0522 中存在而需作为 branch 知识标注的实现：dsv4_index_cache_kind()（functools.cache，fp8→FP8、MACA int8→INT8、其余→FP4）；kimi_k3_int8.py 的 INT8 nope 528 B/rope 128 B、group_size=128；DSA packed INT8 KV 656 B/token；SGLANG_OPT_USE_ONLINE_COMPRESS/EXPERIMENTAL_ONLINE_C128_MTP/DSPARK 与 SGLANG_DSV4_COMPRESS_STATE_DTYPE 默认值。旧 Wiki 的 cr1 历史记载未在本地 5e6ce8f9 核验，仅保留在迁移溯源。
  locator: python/sglang/srt/layers/attention/dsv4/index_cache_kind.py:14-58
---
## 分类判据

这份知识库的卡片混有三类内容，回答前先确认属于哪一类：

| 标签 | 含义 | 在 v0522 源码中的判据 |
|---|---|---|
| `common` | 算法/机制层通用知识，未被 fork 替换 | 改机制描述（如 KV 字节几何、MoE dispatch 语义）时不依赖 MACA 条件；本仓不引用 upstream 仓库，因此不把“与 upstream 完全一致”当本卡断言 |
| `metax` | 仅在 MACA 成立的代码路径/开关/硬件依赖 | 出现 `is_maca()`、`SGLANG_USE_MCOPLIB`、`MX_*`、`mcoplib`/`mctlassEx`、设备名白名单 `MetaX C550/C500`，或 MACA 分支替换了上游逻辑 |
| `branch` | 只在 cr1 或 0522 之一成立，或页面主体是两分支差异 | 同问题在另一分支行为不同；本卡只对 0522（`dab23465`）做断言，cr1（`5e6ce8f9`）历史记载未本地核验 |
| `mixed` | 同页同时含实质 common 与 metax/branch | 如通用 workspace 预算 + Qwen3.5 架构行（`cap-qwen-workspace`） |

判据落地（v0522）：

- `sgl_kernel/platform.py:7-12`：`is_maca()` 判断 `torch.__version__` 是否含 `"metax"`；`:15-17` `use_mcoplib()` 读 `SGLANG_USE_MCOPLIB`（不导入 sglang，供独立 wheel 复用）。
- `layernorm.py:50-52`：顶层无条件 `from mcoplib.custom_ops import ...`，即使没开某个 MX 开关也依赖 mcoplib。
- `deep_gemm_wrapper/entrypoint.py:57-61`：MACA 下 DeepGEMM backend 优先 `mctlassEx`。
- `single_batch_overlap.py:124-125`：SBO 双流重叠的设备名白名单仅 `("MetaX C550","MetaX C500")`。
- `environ.py:744-754`：`MX_ENABLE_FUSE_RMSNORM_QUANT`/`MX_ENABLE_FUSE_SILUMUL_QUANT`/`MX_DEEPEP_DISPATCH_PACK_ALIGN_SIZE`/`MX_ENABLE_SBO_OVERLAP_DISPATCH`/`MX_ENABLE_DSV4_SBO_MOE_SEPARATE_STREAM`/`MX_ENABLE_WARMUP_OUTPUT`/`MX_DSV4_PAGED_MQA_LOGITS_BACKEND`/`MX_OPT_DSV4_PREFILL_ATTN`/`MX_OPT_TOPK_TRANSFORM`/`MX_OPT_MHC_PRE`/`MX_OPT_MHC_POST` 为沐曦专属开关。

## v0522 特有实现点（branch 类）

- `dsv4_index_cache_kind()`（`layers/attention/dsv4/index_cache_kind.py:14-58`）：只有 fp8→FP8、MACA int8→INT8，其余（含非 MACA int8、bf16、fp4）→FP4。
- Kimi-K3 INT8 KV（`kernels/ops/kvcache/kimi_k3_int8.py:12-41`）：nope 528 B + rope 128 B，group_size 128。
- DSA packed INT8（`kernels/ops/attention/dsa/kv_cache_layout.py:20-42`）：656 B/token。
- online compress 开关组（`environ.py:1676-1679`）：`SGLANG_OPT_USE_ONLINE_COMPRESS`、`SGLANG_EXPERIMENTAL_ONLINE_C128_MTP`、`SGLANG_EXPERIMENTAL_ONLINE_C128_DSPARK` 默认 False，`SGLANG_DSV4_COMPRESS_STATE_DTYPE` 默认 `float32`。


## 按子系统看页面

| 领域 | 卡片 |
|---|---|
| 平台/构建 | [platform.md](platform.md)、[build.md](build.md)、[differences.md](differences.md) |
| 硬件 | [hardware-c500.md](hardware-c500.md)、[hardware-c550.md](hardware-c550.md)、[hardware-c600u.md](hardware-c600u.md) |
| Attention / KV / KV 几何 | [attention.md](attention.md)、[kv-memory.md](kv-memory.md)、[cap-kv-geometry.md](../capabilities/cap-kv-geometry.md)、[cap-int8-kv.md](../capabilities/cap-int8-kv.md) |
| PD / HiCache | [pd-hicache.md](pd-hicache.md)、[cap-hicache-maca.md](../capabilities/cap-hicache-maca.md)、[cap-mooncake-ssd.md](../capabilities/cap-mooncake-ssd.md) |
| 量化 / MoE / 分布式 | [quantization.md](quantization.md)、[distributed.md](distributed.md)、[kernels.md](kernels.md)、[maca-moe-dispatch.md](maca-moe-dispatch.md) |
| 投机 | [speculative.md](speculative.md)、[cap-dspark.md](../capabilities/cap-dspark.md)、[cap-online-c128.md](../capabilities/cap-online-c128.md) |
| 服务/部署 | [serving.md](serving.md)、[deploy-checklist.md](deploy-checklist.md) |

## 使用规则

- 回答时标注卡片 `status`、`platforms`、适用范围（`branch: v0522` 或非分支硬件事实）与限制条件。
- 不要把 `metax` 结论外推到 CUDA/ROCm；不要把 `branch` 结论外推到 cr1；不要把 family-inherited 硬件值说成 C550 实测。
- 缺证据、别名歧义或 scope 不匹配时停止推断。

## 限制

- 本卡不引用 upstream 仓库，未做与 upstream 逐行等价审计。
- 本卡结论基于固定源码/快照核对，未在 C500/C550/C600U 实机运行或进行性能/精度复测。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`common-vs-metax`（`knowledge/metax/topics/common-vs-metax.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`src-metax-docs`、`doc-main-guide`、`upstream-metax-misc`
- 旧字段 `type`：`Guide`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`topic-common-vs-metax`（`knowledge/metax/topics/common-vs-metax.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`topic`
- 旧字段 `verified_at`：`2026-11-27`
- 旧字段 `confidence`：`verified`

### 相关卡

- [topic-maca-overview](overview.md) (`inference/sglang/guides/overview`)
- [topic-maca-differences](differences.md) (`inference/sglang/guides/differences`)
- [topic-maca-platform](platform.md) (`inference/sglang/guides/platform`)
- [topic-maca-deploy-checklist](deploy-checklist.md) (`inference/sglang/guides/deploy-checklist`)

### 旧来源

- `src-metax-docs`
- `doc-main-guide`
- `upstream-metax-misc`

### 旧 Wiki 结构化字段

```yaml
scope:
  engine: sglang-maca
  backends:
  - maca
  hardware:
  - c500
  - c550
  - c600u
  knowledge: mixed
confidence: verified
evidence_level: synthesized
verified_at: '2026-11-27'
```
