---
type: Capability
title: Qwen/ MiMo FlashInfer workspace 预算（0522）
description: FlashInfer backend 对 Qwen2/Qwen3/Qwen3-VL/Qwen3.5/Qwen3.5-MoE 与 MiMo 架构无条件把 SGLANG_FLASHINFER_WORKSPACE_SIZE 设为 512MB；--enable-deterministic-inference 则对所有模型设为 2048MB；默认 env 为 384MB。
tags:
- task.lookup
- topic.memory
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: arch-set
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/flashinfer_backend.py#L402-L416
  locator: python/sglang/srt/layers/attention/flashinfer_backend.py:402-416
  role: implementation
- key: det-set
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/flashinfer_backend.py#L421-L436
  locator: python/sglang/srt/layers/attention/flashinfer_backend.py:421-436
  role: implementation
- key: env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1132
  locator: python/sglang/srt/environ.py:1132
  role: reference
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-qwen-workspace.yaml
  locator: knowledge/metax/capabilities/cap-qwen-workspace.yaml
  role: reference
aliases:
- cap-qwen-workspace
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: internal_only
public_api:
- SGLANG_FLASHINFER_WORKSPACE_SIZE
- --enable-deterministic-inference
constraints:
- env 默认 384MB；命中架构列表无条件 set 512MB，用户环境变量被覆盖
- deterministic 打开后无条件 set 2048MB（覆盖 512/384MB）
- 只影响 FlashInfer attention backend
- 架构列表包含 Qwen2/Qwen3/Qwen3-VL/Qwen3.5/Qwen3.5-MoE 与 MiMo，不只是 Qwen3.5
internal_implementation: FlashInferAttentionBackend.__init__ 检查 model_config.architectures 并 set workspace env；deterministic 分支再 set 2GB 并调整 tile/kv split。
model_support: Qwen2/Qwen3/Qwen3-VL/Qwen3.5/Qwen3.5-MoE 与 MiMo（FlashInfer backend）
hardware_support: MACA C500/C550/C600U（未实机验证）
performance: not measured
tests: []
source_paths:
- python/sglang/srt/layers/attention/flashinfer_backend.py:402-416
- python/sglang/srt/layers/attention/flashinfer_backend.py:421-436
- python/sglang/srt/environ.py:1132
claims:
- id: v0522-arch-workspace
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
  - arch-set
  - env
  note: FlashInferAttentionBackend 初始化时检查模型 architectures：命中 Qwen2ForCausalLM、Qwen3ForCausalLM、MiMoForCausalLM、Qwen3VLForConditionalGeneration、Qwen3VLMoeForConditionalGeneration、Qwen3_5MoeForConditionalGeneration 或 Qwen3_5ForConditionalGeneration 时，无条件 envs.SGLANG_FLASHINFER_WORKSPACE_SIZE.set(512*1024*1024)；其它模型保留默认 384MB。
  locator: python/sglang/srt/layers/attention/flashinfer_backend.py:402-416
- id: v0522-deterministic-workspace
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
  - det-set
  note: 若 --enable-deterministic-inference 打开，backend 置 decode_use_tensor_cores=True、设置 split tile env、disable_cuda_graph_kv_split=True，并 envs.SGLANG_FLASHINFER_WORKSPACE_SIZE.set(2048*1024*1024)，覆盖前面的 512MB 与默认 384MB。
  locator: python/sglang/srt/layers/attention/flashinfer_backend.py:421-436
- id: v0522-env-default
  kind: declaration
  section: 开关、默认值与约束
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - env
  note: SGLANG_FLASHINFER_WORKSPACE_SIZE 默认 384*1024*1024（字节）。
  locator: python/sglang/srt/environ.py:1132
---
## 机制

`FlashInferAttentionBackend` 初始化时按模型架构与 deterministic 开关设置 workspace 预算：

- **架构默认**：模型 architectures 命中 `Qwen2ForCausalLM`、`Qwen3ForCausalLM`、`MiMoForCausalLM`、`Qwen3VLForConditionalGeneration`、`Qwen3VLMoeForConditionalGeneration`、`Qwen3_5MoeForConditionalGeneration`、`Qwen3_5ForConditionalGeneration` 时，直接 `envs.SGLANG_FLASHINFER_WORKSPACE_SIZE.set(512*1024*1024)`；其它模型保持 env 默认 384MB。
- **deterministic 覆盖**：`--enable-deterministic-inference` 为真时，backend 置 `decode_use_tensor_cores=True`，设置 prefill/decode split tile env（4096/2048），`disable_cuda_graph_kv_split=True`，并 `envs.SGLANG_FLASHINFER_WORKSPACE_SIZE.set(2048*1024*1024)`，覆盖上述 512MB 与 384MB。
- 后续 workspace buffer 直接使用 `SGLANG_FLASHINFER_WORKSPACE_SIZE.get()` 分配大小。

## 开关、默认值与约束

- `SGLANG_FLASHINFER_WORKSPACE_SIZE` 默认 `384 * 1024 * 1024` 字节（`environ.py:1132`）。
- 命中架构列表时模型侧无条件 `.set(512MB)`，用户预设的环境变量会被覆盖；没有独立开关。
- `--enable-deterministic-inference` 把所有模型提到 2048MB，且同时改变 split tile/cuda graph kv split 设置。
- 这些逻辑只在 FlashInfer attention backend 初始化时执行；其它 attention backend 不受影响。
- 架构列表除 Qwen2/Qwen3/Qwen3-VL/Qwen3.5/Qwen3.5-MoE 外也包含 MiMo。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未实测 workspace 占用或性能；未在 C500/C550/C600U 实机验证。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-qwen-workspace`（`knowledge/metax/capabilities/cap-qwen-workspace.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-misc`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-qwen-workspace`（`knowledge/metax/capabilities/cap-qwen-workspace.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`internal_only`
- 旧字段 `knowledge_scope`：`mixed`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-attention](../guides/attention.md) (`inference/sglang/guides/attention`)
- [topic-maca-kv-memory](../guides/kv-memory.md) (`inference/sglang/guides/kv-memory`)

### 旧来源

- `upstream-metax-misc`

### 旧 Wiki 结构化字段

```yaml
knowledge_scope: mixed
verified_at: '2026-11-26'
commit_refs:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_pinned:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_corpus: []
```
