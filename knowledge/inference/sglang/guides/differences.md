---
type: Guide
title: 版本与仓库差异对照：v0522、旧 Wiki cr1、vLLM-MetaX
description: v0522 固定源码基线与可核对实现点、旧 Wiki 对 cr1 分支的历史记录（未核验）、以及与 vLLM-MetaX 固定提交的变量/构建对照。
tags:
- task.lookup
- task.migration
- topic.terminology
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: pyproject
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/pyproject.toml#L1-L9
  locator: python/pyproject.toml:1-9
  role: reference
- key: cargo
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/rust/sglang-radix-tree/Cargo.toml#L23-L28
  locator: rust/sglang-radix-tree/Cargo.toml:23-28
  role: reference
- key: rust-toolchain
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/rust/rust-toolchain.toml#L1-L4
  locator: rust/rust-toolchain.toml:1-4
  role: reference
- key: torch-build
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/rust_extensions/torch_build.py#L15-L16
  locator: python/sglang/srt/rust_extensions/torch_build.py:15-16
  role: reference
- key: hook
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/deepseek_v4_hook.py#L54-L67
  locator: python/sglang/srt/arg_groups/deepseek_v4_hook.py:54-67
  role: implementation
- key: env-mx
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L744-L754
  locator: python/sglang/srt/environ.py:744-754
  role: reference
- key: env-normal
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1077
  locator: python/sglang/srt/environ.py:1077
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
- key: env-k3
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1920-L1922
  locator: python/sglang/srt/environ.py:1920-1922
  role: reference
- key: sbo
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/single_batch_overlap.py#L116-L126
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:116-126
  role: implementation
- key: layernorm
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/layernorm.py#L50-L52
  locator: python/sglang/srt/layers/layernorm.py:50-52
  role: implementation
- key: envs
  snapshot: framework-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/envs.py#L8-L63
  locator: vllm_metax/envs.py:8-63
  role: implementation
- key: visible
  snapshot: framework-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/chores/maca_visible_device.py#L18-L31
  locator: vllm_metax/patch/enhancement/chores/maca_visible_device.py:18-31
  role: implementation
- key: uvdocs
  snapshot: framework-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/docs/getting_started/installation/uv.inc.md#L70-L80
  locator: docs/getting_started/installation/uv.inc.md:70-80
  role: reference
- key: deploydocs
  snapshot: framework-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/docs/getting_started/deployment/en.md#L124-L132
  locator: docs/getting_started/deployment/en.md:124-132
  role: reference
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/topics/differences.md
  locator: knowledge/metax/topics/differences.md
  role: reference
aliases:
- topic-maca-differences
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
- id: v0522-baseline
  kind: code
  section: v0522 固定基线
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - pyproject
  - cargo
  - rust-toolchain
  - torch-build
  - hook
  note: v0522 基线：build torch==2.14.1、Rust tch="=0.24.0"、rust toolchain 1.92、torch_build 支持 (2,11)..(2,14)；deepseek_v4_hook 在 MACA+DSV4 fp8 且未显式设置时自动开 JIT DeepGEMM，deepseek_v41 额外开 TOPK_V2 且未设 PRECOMPILE 时关预编译。
  locator: python/pyproject.toml:1-9
- id: v0522-only-implementations
  kind: code
  section: v0522 固定基线
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - env-mx
  - env-normal
  - index
  - kimi
  - dsa-layout
  - env-k3
  - sbo
  - layernorm
  note: v0522 源码中可核对的点：MX_* env 块（FUSE_RMSNORM/SILUMUL 默认 False，PACK_ALIGN=256，SBO 两个默认 False，WARMUP 默认 True，DSV4 OPT_* 默认 True）；SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT 默认 False；dsv4_index_cache_kind()；Kimi-K3 INT8 KV 528+128 B；DSA packed INT8 656 B；K3 TP shard env 默认 True；SBO 设备名白名单 C550/C500；layernorm 顶层 import mcoplib。未发现 MX_MASKED_INT8_INT4_GEMM_NUM_BLOCKS。
  locator: python/sglang/srt/environ.py:744-754
- id: vllm-metax-compare
  kind: code
  section: 与 vLLM-MetaX 的对照（另一仓库）
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
  evidence:
  - envs
  - visible
  - uvdocs
  - deploydocs
  note: vLLM-MetaX 固定提交 2b99eff7：USE_PRECOMPILED_KERNEL 默认 1，为真时 vllm-metax kernels 从 mcoplib 导入且不在构建期编译；WorkerWrapperBase.update_environment_variables 补丁在存在 CUDA_VISIBLE_DEVICES 时 setdefault MACA_VISIBLE_DEVICES（已有时不覆盖）；安装文档用 VLLM_TARGET_DEVICE=empty 构建 vLLM 插件。变量名、开关与算子包与 sglang 不能混用。
  locator: vllm_metax/envs.py:59-63
---
## v0522 固定基线

| 项目 | v0522（`dab23465`）证据 |
|---|---|
| build torch | `torch==2.14.1`（`pyproject.toml:6`） |
| Rust `tch` | `=0.24.0`（`rust/sglang-radix-tree/Cargo.toml:27`） |
| Rust toolchain | `1.92`（`rust/rust-toolchain.toml:2`） |
| Rust torch 门限 | `(2,11)`..`(2,14)`（`torch_build.py:15-16`） |
| 性能/量化 env | `MX_ENABLE_FUSE_RMSNORM_QUANT`/`MX_ENABLE_FUSE_SILUMUL_QUANT` 默认 False；`MX_DEEPEP_DISPATCH_PACK_ALIGN_SIZE=256`；`MX_ENABLE_SBO_OVERLAP_DISPATCH`/`MX_ENABLE_DSV4_SBO_MOE_SEPARATE_STREAM` 默认 False；`MX_ENABLE_WARMUP_OUTPUT=True`；4 个 `MX_OPT_*` 默认 True（`environ.py:744-754`） |
| normal dispatch INT8 | `SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT` 默认 False（`environ.py:1077`） |
| DeepGEMM hook | MACA+DSV4 fp8 未显式设置时自动开 JIT DeepGEMM；`deepseek_v41` 额外设 TOPK_V2 并默认关 PRECOMPILE（`deepseek_v4_hook.py:54-67`） |
| index cache | `dsv4_index_cache_kind()` 仅 fp8→FP8、MACA int8→INT8、其余→FP4（`index_cache_kind.py:14-58`） |
| Kimi-K3 INT8 KV | nope 528 B + rope 128 B，group_size 128（`kimi_k3_int8.py:12-41`） |
| DSA packed INT8 | 656 B/token（`kv_cache_layout.py:20-42`） |
| K3 TP 切分 | `SGLANG_K3_ATTN_TP_SHARDED_SHARED_EXPERTS=True`、`..._LATENT_PROJ=True`（`environ.py:1920-1922`） |
| SBO 设备白名单 | `("MetaX C550","MetaX C500")`（`single_batch_overlap.py:124-125`） |
| mcoplib 依赖 | `layernorm.py:50-52` 顶层无条件 import |

**未发现**：v0522 树中不存在 `MX_MASKED_INT8_INT4_GEMM_NUM_BLOCKS`。

## 两分支历史记录（cr1 未核验）

旧 Wiki 记录过 `release/v0.5.22-cr1`（`5e6ce8f9`）与 `release/v0.5.22` 存在分支差异。本地 `metax_sglang` 是浅克隆且不含 `5e6ce8f9`；`release/v0.5.22-cr1-v1` 的 blob 不同，不能替代。因此：

- 本卡只把 v0522 可核对事实写成断言；cr1 历史记录仅保留在迁移溯源，不当作已证事实。
- cr1 分支记录需要在具备 `5e6ce8f9` 的完整仓库上复核；本卡不重复旧 Wiki 的具体技术主张。

## 与 vLLM-MetaX 的对照（另一仓库）

固定提交 `2b99eff74caa80616ad5b9afd20502b34b194ed1`：

| 主题 | vLLM-MetaX 事实 | 证据 |
|---|---|---|
| 预编译 kernels | `USE_PRECOMPILED_KERNEL` 默认 1；为真时 kernels 从 mcoplib 导入且构建期不编译 | `vllm_metax/envs.py:59-63` |
| 设备可见性 | `WorkerWrapperBase.update_environment_variables` 补丁：env 含 `CUDA_VISIBLE_DEVICES` 时 `setdefault("MACA_VISIBLE_DEVICES", ...)`，已有 `MACA_VISIBLE_DEVICES` 不覆盖 | `maca_visible_device.py:18-31` |
| 安装 | 文档使用 `VLLM_TARGET_DEVICE=empty` 构建 vLLM，再安装插件 | `docs/getting_started/installation/uv.inc.md:73`、`deployment/en.md:128` |
| 环境变量 | 两项目有各自开关（如 vLLM 的 `VLLM_METAX_*`/`MACA_VLLM_*` vs sglang 的 `SGLANG_*`/`MX_*`），名称与语义不能互换 | `envs.py:8-30` |

> 与 upstream SGLang 的逐行差异本卡未拉取 upstream 仓库核对；本卡不做“与 upstream 完全相同/不同”的泛化断言，只给 v0522 可核对的实现点。

## 限制

- 未拉取 upstream sglang 仓库做逐行差异审计。
- 本卡结论基于固定源码/快照核对，未在 C500/C550/C600U 实机运行或进行性能/精度复测。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`differences`（`knowledge/metax/topics/differences.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`src-metax-docs`、`doc-main-guide`、`upstream-metax-build`、`upstream-metax-dist`、`upstream-metax-misc`
- 旧字段 `type`：`Guide`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`topic-maca-differences`（`knowledge/metax/topics/differences.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`topic`
- 旧字段 `verified_at`：`2026-11-26`
- 旧字段 `confidence`：`verified`

### 相关卡

- [topic-maca-overview](overview.md) (`inference/sglang/guides/overview`)
- [topic-maca-platform](platform.md) (`inference/sglang/guides/platform`)
- [topic-maca-build](build.md) (`inference/sglang/guides/build`)
- [topic-maca-kernels](kernels.md) (`inference/sglang/guides/kernels`)
- [hw-c500](hardware-c500.md) (`inference/sglang/guides/hardware-c500`)
- [hw-c550](hardware-c550.md) (`inference/sglang/guides/hardware-c550`)
- [hw-c600u](hardware-c600u.md) (`inference/sglang/guides/hardware-c600u`)

### 旧来源

- `src-metax-docs`
- `doc-main-guide`
- `upstream-metax-build`
- `upstream-metax-dist`
- `upstream-metax-misc`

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
