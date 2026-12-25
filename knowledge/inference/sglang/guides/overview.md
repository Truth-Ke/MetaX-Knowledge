---
type: Guide
title: MetaX MACA SGLang 总览（v0522 固定基线 + KernelWiki 硬件口径）
description: SGLang v0522 知识域的范围、基线、证据分级、阅读路径与硬件证据边界。
tags:
- task.lookup
- topic.terminology
- topic.deployment
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: pyproject
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/pyproject.toml#L1-L9
  locator: python/pyproject.toml:1-9
  role: reference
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
- key: platform
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/aot/python/sgl_kernel/platform.py#L7-L17
  locator: python/sglang/kernels/aot/python/sgl_kernel/platform.py:7-17
  role: implementation
- key: sbo
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/single_batch_overlap.py#L124-L125
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:124-125
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/topics/overview.md
  locator: knowledge/metax/topics/overview.md
  role: reference
aliases:
- topic-maca-overview
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
scope:
  knowledge: branch
  engine: sglang-maca
  backends:
  - maca
  hardware:
  - c500
  - c550
  - c600u
claims:
- id: v0522-scope
  kind: code
  section: 范围与基线
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - pyproject
  - env-mx
  - index
  - platform
  - sbo
  note: 本域 SGLang 卡片的技术断言以固定提交 dab234654b0630d30c7041d0239154188b20c35c（release/v0.5.22）为准，build torch==2.14.1；MACA 判据 is_maca() 看 torch 版本串含 metax；v0522 含 MX_* env 块、dsv4_index_cache_kind() 与 SBO 设备名白名单 C550/C500。本卡只对 v0522 固定提交断言；旧 Wiki 的 cr1（5e6ce8f9）历史记载未在本地核验，仅作迁移溯源。
  locator: python/sglang/srt/environ.py:744-754
- id: v0522-reading-map
  kind: doc
  section: 阅读路径
  scope:
    platforms:
    - unknown
    framework: sglang
  evidence:
  - pyproject
  - index
  - sbo
  note: 入口按任务分：部署前看 deploy-checklist 与 build；硬件看 hardware-c500/c550/c600u（KernelWiki）；子系统看 attention/kv-memory/quantization/distributed/speculative/pd-hicache/serving；症状看 pitfall-* runbook。证据分三类：v0522 源码行、KernelWiki runtime-verified/source-reported/family-inherited、以及标记为未验证的旧 Wiki 记载。
  locator: python/sglang/srt/layers/attention/dsv4/index_cache_kind.py:14-58
---
## 范围与基线

- 本知识域覆盖 `MetaX-MACA/sglang` 的 MACA 适配、部署与排障。**本域卡片的可执行技术断言按 0522 固定提交 `dab234654b0630d30c7041d0239154188b20c35c`（`release/v0.5.22`）核对**；build torch 版本为 `==2.14.1`。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载保留在迁移溯源，本卡不对 cr1 作断言；本地浅克隆没有该提交，不能从 v0522 反推 cr1。
- 硬件能力以 KernelWiki MIT 快照（`738a1268`）为准，严格区分 `runtime-verified`（仅 C500 单机）、`source-reported`（C550 产品级）与 `family-inherited`（C550 从 C500 外推）；C600U 仅有相邻范围记录。

## 阅读路径

1. **硬件与平台**：[hardware-c500.md](hardware-c500.md)、[hardware-c550.md](hardware-c550.md)、[hardware-c600u.md](hardware-c600u.md)、[platform.md](platform.md)。
2. **部署前**：[deploy-checklist.md](deploy-checklist.md)、[build.md](build.md)、[differences.md](differences.md)。
3. **按子系统**：
   - Attention / KV：[attention.md](attention.md)、[kv-memory.md](kv-memory.md)
   - 量化 / 内核 / MoE / 分布式：[quantization.md](quantization.md)、[kernels.md](kernels.md)、[distributed.md](distributed.md)、[maca-moe-dispatch.md](maca-moe-dispatch.md)
   - 投机：[speculative.md](speculative.md)
   - PD / HiCache：[pd-hicache.md](pd-hicache.md)
   - 服务：[serving.md](serving.md)
4. **按症状**：`runbooks/pitfall-*.md`（mcoplib import、HiCache group bytes、Mooncake 共享目录、PD SWA mismatch、SBO 设备白名单、warmup 输出变化、branch capability mismatch、DSpark deepep_v2、Engram 共享内存、HiSparse、INT8 KV 不省内存）。

## 证据口径

| 证据类型 | 含义 | 示例 |
|---|---|---|
| v0522 源码 | 固定 commit 的具体 `path:line`；每条 claim 附 locator | `environ.py:744-754`、`single_batch_overlap.py:124-125` |
| KernelWiki runtime-verified | 单台 C500 主机 2026-11-30 实测 | 104 AP、wave 64、64 KiB shared |
| KernelWiki source-reported / family-inherited | 产品文档/微基准转述、或从 C500 外推给 C550 | C550 280 TFLOPS、C550 AP=104 family-inherited |
| 旧 Wiki 记载（未验证） | 仅保留迁移溯源，不作为本卡技术断言 | 旧分支历史记录 |

- 除特别标注的卡片外，本域卡片均依据上述原始一手材料重新综合，旧 Wiki 仅作为溯源链接保留。
- 性能数字只在来源有明确协议时引用；未实测的收益/回归一律不写。缺证据、别名歧义或 scope 不匹配时停止推断。

## 限制

- C550/C600U 无实测主机；本卡未在 C500/C550/C600U 实机运行或进行性能/精度复测。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`overview`（`knowledge/metax/topics/overview.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-build`、`upstream-metax-attn`、`upstream-metax-quant`、`upstream-metax-misc`、`src-metax-docs`
- 旧字段 `type`：`Guide`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`topic-maca-overview`（`knowledge/metax/topics/overview.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`topic`
- 旧字段 `verified_at`：`2026-11-26`
- 旧字段 `confidence`：`verified`

### 相关卡

- [topic-maca-differences](differences.md) (`inference/sglang/guides/differences`)
- [topic-maca-build](build.md) (`inference/sglang/guides/build`)
- [topic-maca-platform](platform.md) (`inference/sglang/guides/platform`)
- [topic-maca-deploy-checklist](deploy-checklist.md) (`inference/sglang/guides/deploy-checklist`)
- [cap-jit-deepgemm](../capabilities/cap-jit-deepgemm.md) (`inference/sglang/capabilities/cap-jit-deepgemm`)
- [cap-index-cache](../capabilities/cap-index-cache.md) (`inference/sglang/capabilities/cap-index-cache`)
- [cap-pd-peer-draft](../capabilities/cap-pd-peer-draft.md) (`inference/sglang/capabilities/cap-pd-peer-draft`)

### 旧来源

- `upstream-metax-build`
- `upstream-metax-attn`
- `upstream-metax-quant`
- `upstream-metax-misc`
- `src-metax-docs`

### 旧 Wiki 结构化字段

```yaml
scope:
  knowledge: branch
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
