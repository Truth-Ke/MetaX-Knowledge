---
type: Capability
title: fused RMSNorm/SiLU 量化（0522）
description: MX_ENABLE_FUSE_RMSNORM_QUANT / MX_ENABLE_FUSE_SILUMUL_QUANT 控制 RMSNorm 与 SiLU+Mul 融合量化；RMSNorm 融合固定输出 int8 + FP32 scale，DeepGEMM W8A8 masked 路径可消费已量化输入。
tags:
- task.lookup
- topic.quantization
- topic.operators
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L744-L746
  locator: python/sglang/srt/environ.py:744-746
  role: constraint
- key: layernorm-import
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/layernorm.py#L50-L52
  locator: python/sglang/srt/layers/layernorm.py:50-52
  role: constraint
- key: layernorm-fused
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/layernorm.py#L595-L620
  locator: python/sglang/srt/layers/layernorm.py:595-620
  role: implementation
- key: deepgemm-fused
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/moe_runner/deep_gemm.py#L380-L390
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:380-390
  role: implementation
- key: w8a8-fused
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/moe_runner/deep_gemm.py#L456-L490
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:456-490
  role: implementation
- key: silumul
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/deepseek_v2.py#L330-L340
  locator: python/sglang/srt/models/deepseek_v2.py:330-340
  role: implementation
- key: models-fused
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/deepseek_v2.py#L700-L710
  locator: python/sglang/srt/models/deepseek_v2.py:700-710
  role: implementation
- key: v4-fused
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/deepseek_v4.py#L940-L950
  locator: python/sglang/srt/models/deepseek_v4.py:940-950
  role: implementation
- key: pack-align
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/deepseek_v2.py#L1517-L1530
  locator: python/sglang/srt/models/deepseek_v2.py:1517-1530
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-fused-quant.yaml
  locator: knowledge/metax/capabilities/cap-fused-quant.yaml
  role: reference
aliases:
- cap-fused-quant
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: partially_supported
public_api:
- MX_ENABLE_FUSE_RMSNORM_QUANT
- MX_ENABLE_FUSE_SILUMUL_QUANT
- MX_DEEPEP_DISPATCH_PACK_ALIGN_SIZE
constraints:
- 两个融合开关默认 False；pack align 默认 256（environ.py:744-746）
- RMSNorm 融合固定 quant_dtype=torch.int8，返回 int8 值与 FP32 scale；与 fp8 权重组合未验证
- layernorm.py:50 无条件 import mcoplib，缺 mcoplib 会在 import 期失败
- DeepGEMM 的 use_fused_quant 读取在 runner 构造期，运行期改 env 不更新
- W8A8 masked INT8 路径在 use_fused_quant 为真时跳过一次 per-token 量化
internal_implementation: RMSNorm 融合经 mcoplib（packed）或 sgl_kernel custom op（非 packed）输出 int8 + FP32 scale；SiLU+Mul 融合由 MX_ENABLE_FUSE_SILUMUL_QUANT 选择；DeepGEMM W8A8 masked 路径直接消费已量化输入。
model_support: 读取 MX_ENABLE_FUSE_RMSNORM_QUANT / MX_ENABLE_FUSE_SILUMUL_QUANT 的 DeepSeek-V2/V4 系模型（W8A8 INT8 专家路径）
hardware_support: MACA C500/C550/C600U（依赖 mcoplib；W8A8 masked 要求 MACA）（代码/配置路径，未实机验证）
performance: not measured
tests: []
source_paths:
- python/sglang/srt/environ.py:744-746
- python/sglang/srt/layers/layernorm.py:50-52
- python/sglang/srt/layers/layernorm.py:595-620
- python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:380-490
- python/sglang/srt/models/deepseek_v2.py:1517-1530
claims:
- id: v0522-rmsnorm-fused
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
  - layernorm-fused
  - layernorm-import
  note: RMSNorm 在 fused_quant=True 时：packed_quant 走 mcoplib 的 fused_add_rms_norm_dynamic_per_token_quant_padding_output，返回 packed_out、out 与 (quant_out, FP32 scale)；非 packed 走 rms_norm_dynamic_per_token_quant_custom，quant_dtype=torch.int8，返回 (quant_out, scale, out)。layernorm.py 无条件 import mcoplib，缺包在 import 期失败。
  locator: python/sglang/srt/layers/layernorm.py:595-620
- id: v0522-silumul-fused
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
  - silumul
  note: MX_ENABLE_FUSE_SILUMUL_QUANT 控制 SiLU+Mul 的 fused_quant 版本（SiluAndMul(fused_quant=...)），DeepSeek-V2 系在读取该开关后启用。
  locator: python/sglang/srt/models/deepseek_v2.py:330-340
- id: v0522-deepgemm-accept-quant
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
  - deepgemm-fused
  - w8a8-fused
  note: DeepGEMMRunnerCore 在 __init__ 缓存 use_fused_quant=envs.MX_ENABLE_FUSE_RMSNORM_QUANT；W8A8 masked INT8 路径在 use_fused_quant 时直接把接收到的 hidden_states 送入 grouped_gemm_nt_int8int8bf16_masked，否则逐 token 量化。
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:380-490
- id: v0522-pack-align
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
  - pack-align
  note: packed 输入的空 batch 宽度按 MX_DEEPEP_DISPATCH_PACK_ALIGN_SIZE 对齐（deepseek_v2 forward_deepep 的空 hidden 路径）。
  locator: python/sglang/srt/models/deepseek_v2.py:1517-1530
- id: v0522-env-defaults
  kind: declaration
  section: 开关、默认值与约束
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - env
  note: MX_ENABLE_FUSE_RMSNORM_QUANT 与 MX_ENABLE_FUSE_SILUMUL_QUANT 默认均为 False；MX_DEEPEP_DISPATCH_PACK_ALIGN_SIZE 默认 256。
  locator: python/sglang/srt/environ.py:744-746
---
## 机制

0522 的 fused quant 是进程级开关驱动的两条融合路径：

- **RMSNorm + INT8 量化**：`RMSNorm.forward` 在 `self.fused_quant` 为真时分两路。`packed_quant` 为真调用 mcoplib 的 `fused_add_rms_norm_dynamic_per_token_quant_padding_output`，同时产出 packed bf16 载体、普通输出以及 `(quant_out, gref/scale)`；非 packed 调用 `rms_norm_dynamic_per_token_quant_custom`，固定 `quant_dtype=torch.int8`，返回 `(quant_out, quant_scale, out)`。
- **SiLU + Mul 量化**：`MX_ENABLE_FUSE_SILUMUL_QUANT` 在 DeepSeek-V2 系模型构造时读取，传给 `SiluAndMul(fused_quant=...)`。
- **MoE 接收已量化输入**：`DeepGemmRunnerCore.__init__` 读取 `MX_ENABLE_FUSE_RMSNORM_QUANT` 到 `self.use_fused_quant`；W8A8 masked INT8 路径据此决定直接使用输入的 INT8 bytes，还是先调用 `per_token_quant_int8`。
- **packed dispatch 对齐**：空 batch 的 packed hidden 宽度用 `MX_DEEPEP_DISPATCH_PACK_ALIGN_SIZE` 对齐。

## 开关、默认值与约束

- 两个融合开关默认 False；pack align 默认 256（`environ.py:744-746`）。
- `layernorm.py` 顶层无条件 `from mcoplib.custom_ops import ...`，所以即使 `SGLANG_USE_MCOPLIB` 关闭或只做 CPU 调试，缺 mcoplib 也会在 import 期 `ImportError`。
- RMSNorm 融合目前固定量化到 `torch.int8`；按代码语义应与 W8A8 INT8 专家匹配，和 fp8/其它权重量化组合未在本仓库验证。
- DeepGEMM 使用 `use_fused_quant` 的前提是启用 W8A8 masked INT8 路径（MACA + SiLU，且走 `--moe-runner-backend deep_gemm` 的 low_latency 条件）；非 masked/normal 路径不是这套输入契约。
- env 在模块构造/初始化时读取，运行期修改不会自动更新已构造对象。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在 C500/C550/C600U 实机运行；融合收益与数值误差未测。
- fp8 checkpoint 与 INT8 融合激活的组合未验证。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-fused-quant`（`knowledge/metax/capabilities/cap-fused-quant.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-moe`、`upstream-metax-quant`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-fused-quant`（`knowledge/metax/capabilities/cap-fused-quant.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`partially_supported`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-quant](../guides/quantization.md) (`inference/sglang/guides/quantization`)
- [topic-maca-moe](../guides/maca-moe-dispatch.md) (`inference/sglang/guides/maca-moe-dispatch`)
- [cap-w8a8-ll](cap-w8a8-ll.md) (`inference/sglang/capabilities/cap-w8a8-ll`)
- [cap-sbo-overlap](cap-sbo-overlap.md) (`inference/sglang/capabilities/cap-sbo-overlap`)

### 旧来源

- `upstream-metax-moe`
- `upstream-metax-quant`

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
