---
type: Guide
title: vLLM-MetaX SDK 融合算子直连：mcoplib INT8 norm/activation/quant 算子域与 vllm_metax OOT pass-through 缺口
description: 源文记录的 MetaX SDK mcoplib INT8 融合算子家族（10 个算子名与库路径）、vllm_metax OOT 包装仍 forward_cuda 透传的缺口、从 trace 分裂症状到 env-gated/fallback-safe sdk_fused_op_dispatch source_patch 的决策，以及 nm/rg 复核命令与证据边界（仅文档行，无符号 dump/源码 hunk/实测）。
tags:
- task.optimization
- task.lookup
- topic.precision
- topic.quantization
- topic.operators
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: fuse-metax-row
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L238-L238
- key: fuse-commands
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L366-L370
- key: step3-sdk-check
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step3-shortlist-gate-and-templates.md#L34-L43
- key: step3-dispatch
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step3-shortlist-gate-and-templates.md#L65-L79
- key: evidence-manifest
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
aliases:
- mcoplib-fused-op-dispatch
- mcoplib INT8 fused ops
- sdk_fused_op_dispatch
- vllm_metax pass-through
platforms:
- unknown
claims:
- id: mcoplib-int8-fused-op-family
  kind: doc
  section: 源文记录的 mcoplib INT8 融合算子家族
  scope:
    platforms:
    - unknown
  evidence:
  - fuse-metax-row
  - fuse-commands
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L238-L238; vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L366-L370
  note: fuse-overlap-catalog.md:238 的 MetaX 行列出 10 个 SDK 融合算子名：silu_and_mul_quant、fused_silu_mul_dq_quant_interface、fused_silu_mul_dq_mask_quant_pack、rms_norm_dynamic_per_token_quant、rms_norm_dynamic_per_token_quant_custom、add_rms_norm_dynamic_per_token_quant_padding_output、fused_add_rms_norm_dynamic_per_token_quant_padding_output、moe_swiglu_dynamic_quantize、moe_scatter_dynamic_quant、head_rms_norm；文列库/包装位置为 mcoplib/custom_ops.py、mcoplib/op.cpython-*.so、mcoplib/_C.abi3.so，并在 vllm_metax/platform.py 通过 import mcoplib._C 引入；源文将其描述为 MetaX SDK 内置的完整 INT8 fused-activation / norm / quant 家族（SiLU+Mul+dynamic_int8_quant、RMSNorm+dynamic_per_token_int8_quant 及 residual-add 变体），并称其对应 vLLM upstream 的 FP8/FP4 fusion 家族但专用于 INT8。以上全部是源文档陈述；本地 manifest 不含 mcoplib 或 vllm_metax 源码/符号，本仓未运行 nm 或读取符号表。
- id: pass-through-gap-and-source-patch-decision
  kind: doc
  section: W8A8 分裂症状、OOT 透传缺口与 source_patch 决策
  scope:
    platforms:
    - unknown
  evidence:
  - fuse-metax-row
  - step3-sdk-check
  - step3-dispatch
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L238-L238; vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step3-shortlist-gate-and-templates.md#L34-L43; vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step3-shortlist-gate-and-templates.md#L65-L79
  note: 源文称在 MetaX W8A8 trace 里若看到 silu→quant_opt 或 rms_norm→quant_sreg 分裂为独立 kernel，vllm_metax/customized/ops/{layernorm,activation}.py 的 OOT wrapper 仍 pass-through 到 forward_cuda（SDK fused INT8 op 已 ship 但 vllm_metax dispatch 未切过去）；在此之前应先怀疑“已有 SDK fused op 未接”而不是直接新写 kernel。step3 文档（:34-43）要求 shortlist 至少检查 mcoplib/op.cpython-*.so 导出符号、mcoplib/custom_ops.py、mctlassEx.mctlassExHandleWrapper() 与 vllm_metax/.../_python_api_ops.py 的 direct_register_custom_op，并对每个 target 标一句 sdk_op_hit（命中哪个 fused op 或无），作为 evidence_and_shortlist.md §C 的一列记录，不写独立文档。决策规则（fuse:238、step3:65-79 的 dispatch 表）：命中 SDK fused op 时优先 env-gated、fallback-safe 的 sdk_fused_op_dispatch source_patch，挂在 MacaRMSNorm / MacaSiluAndMul 上，而不是新写 kernel；只有 mcoplib/vllm 都没有现成可用 kernel 时才走 kernel_deep；source_patch 是几十行级既有接入改动，不是重写 kernel。
- id: verification-commands-and-evidence-boundary
  kind: doc
  section: 复核命令与证据边界
  scope:
    platforms:
    - unknown
  evidence:
  - fuse-commands
  - step3-sdk-check
  - evidence-manifest
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L366-L370; vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step3-shortlist-gate-and-templates.md#L34-L43; sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
  note: 源页给的复核命令（需在固定环境执行，本仓未运行）：对 mcoplib/op.cpython-*.so 执行 nm -D --defined-only，经 c++filt 后 grep 导出 T 符号并 rg -i 匹配 “silu|rms|quant|int8|fp8|fused_add|reshape_and_cache|rotary|head_rms_norm|moe_swiglu|moe_scatter”；对 mcoplib 目录 rg 上述算子名；对 $VLLM_METAX_SRC rg 这些算子名与 MctlassScaledMMLinearKernel；step3 用较短 nm 管道并 grep 含 “rms_norm|silu|mul|quant|fp8|int8|fused_add|reshape_and_cache|rotary|moe”，同时查 mcoplib/custom_ops.py、mctlassEx.mctlassExHandleWrapper() 与 _python_api_ops.py 的 direct_register_custom_op。证据边界：本卡只有源文档行（catalog:238、catalog:366-370、step3:34-43、step3:65-79），没有 mcoplib/vllm_metax 固定源码、符号 dump、PR/commit 或 Hunk；源文是给 vllm 优化 skill 的线索而非已验证结论；未做收益测量，也不得写“已实测收益”。晋升前需在固定版本容器/代码树运行上述命令并记录命令输出与版本哈希。源文只写 MetaX/mcoplib，未限定 C500/C550/C600U，因此本卡 `platforms` 设为 `unknown`，不声明特定芯片支持。本卡来源为本地源仓 Markdown，仅路径、SHA-256 与行段。
---
# vLLM-MetaX SDK 融合算子直连：mcoplib INT8 norm/activation/quant 算子域与 vllm_metax OOT pass-through 缺口

**直接结论：若 MetaX W8A8 trace 出现 `silu → quant_opt` 或 `rms_norm → quant_sreg` 分裂，先核查 mcoplib 导出符号与 `vllm_metax` OOT wrapper 是否仍透传；命中 SDK fused op 时优先采用几十行、env-gated 且 fallback-safe 的 `source_patch`，不要先写新 kernel。**

本卡只记录本地源仓 `vllm_opt_skill` 中关于 MetaX `mcoplib` SDK 融合算子的**文档线索**与分派决策，不含符号 dump、源码 hunk 或实测收益。源证据是 `fuse-overlap-catalog.md` 的 MetaX 行（`:238`）、SDK inventory 命令（`:366-370`）与 `step3-shortlist-gate-and-templates.md:34-43`。

## 源文记录的 mcoplib INT8 融合算子家族

源文列出 10 个 `mcoplib` INT8 融合算子名：

- **activation/quant**：`silu_and_mul_quant`、`fused_silu_mul_dq_quant_interface`、`fused_silu_mul_dq_mask_quant_pack`、`moe_swiglu_dynamic_quantize`、`moe_scatter_dynamic_quant`
- **norm/quant 与 residual**：`rms_norm_dynamic_per_token_quant`、`rms_norm_dynamic_per_token_quant_custom`、`add_rms_norm_dynamic_per_token_quant_padding_output`、`fused_add_rms_norm_dynamic_per_token_quant_padding_output`
- **head norm**：`head_rms_norm`

源文记录的库/包装位置：`mcoplib/custom_ops.py`、`mcoplib/op.cpython-*.so`、`mcoplib/_C.abi3.so`，并在 `vllm_metax/platform.py` 通过 `import mcoplib._C` 引入。源文称这是一个完整的 INT8 fused-activation / norm / quant 家族（覆盖 SiLU+Mul+dynamic_int8_quant、RMSNorm+dynamic_per_token_int8_quant 与 residual-add 变体），是 upstream vLLM 的 FP8/FP4 融合家族在 MetaX 上的 INT8 对应物（upstream vLLM 本身不覆盖 INT8）。

**证据状态**：这 10 个名字与路径均为源文档陈述；本地证据清单没有 `mcoplib` 或 `vllm_metax` 的源码/库文件，也没有运行 `nm` 或 `rg`，所以既不能确认符号存在/签名，也不能确认在目标版本中可调用。

## W8A8 分裂症状、OOT 透传缺口与 source_patch 决策

源文给出的排障线索与决策：

1. **症状**：在 MetaX W8A8 trace 中若看到 `silu → quant_opt` 或 `rms_norm → quant_sreg` 作为独立 kernel 分裂，先怀疑 SDK 融合算子未被 dispatch，而不是立即新写 kernel。
2. **疑似缺口**：`vllm_metax/customized/ops/{layernorm,activation}.py` 的 OOT wrapper 据源文称仍是 pass-through 到 `forward_cuda`——即 SDK fused INT8 op 已 ship 但 vllm_metax 未切到它。需要先看这些 wrapper 是否直接转调。
3. **先查 SDK 现状（step3:34-43）**：至少检查
   - `mcoplib/op.cpython-*.so` 导出符号；
   - `mcoplib/custom_ops.py`；
   - `mctlassEx.mctlassExHandleWrapper()`；
   - `vllm_metax/.../_python_api_ops.py` 的 `direct_register_custom_op`。
   并给每个 shortlist target 标一句 `sdk_op_hit`（命中的 fused op 名称或无），作为 `evidence_and_shortlist.md` §C 的一列记录，不写独立文档。
4. **分派决策**：
   - 命中 SDK fused op → 选择 **`source_patch`**：在 `MacaRMSNorm` / `MacaSiluAndMul` 上做 env-gated、fallback-safe 的 `sdk_fused_op_dispatch`（几十行接入/开关 patch），零新写 kernel。
   - 只有 SDK 与 vllm 都没有现成可用 kernel、热点足够大时，才走 **`kernel_deep`**（新写/扩展 kernel + 按 dominant shape 优化）。
   - 如果唯一动作只是翻 flag 而 SDK 无对应 op（落回 PyTorch fallback）、写不出 git diff，则不算 target，放 watchlist 标 `dispatch_only`。

## 复核命令与证据边界

源页提供的检查命令（**本仓未执行**，只作为固定环境下的复核步骤）：

- 对 `mcoplib/op.cpython-*.so` 做 `nm -D --defined-only`，经 `c++filt` 过滤 ` T ` 导出符号，再 `rg -i "silu|rms|quant|int8|fp8|fused_add|reshape_and_cache|rotary|head_rms_norm|moe_swiglu|moe_scatter"`；
- 对 `mcoplib` 所在目录 `rg` 这些算子名；
- 对 `$VLLM_METAX_SRC` `rg` 互补算子名与 `MctlassScaledMMLinearKernel`；
- 按 step3 的短版：`nm -D --defined-only <so> | c++filt | grep -E "rms_norm|silu|mul|quant|fp8|int8|fused_add|reshape_and_cache|rotary|moe"`，并检查 `mcoplib/custom_ops.py`、`mctlassEx.mctlassExHandleWrapper()` 与 `_python_api_ops.py` 的 `direct_register_custom_op`。

**证据边界与未决：**

- 只有 3 处源文档行；没有 mcoplib/vllm_metax 固定源码、符号 dump、PR/commit 或 performance 数据。源文是给 vllm 优化 skill 的“先查 SDK”线索，不是已验证结论。
- 不能据此声称“符号一定存在”“wrapper 一定是 pass-through”“切换后一定有加速”；晋升 stable 前需在固定版本容器/代码树运行上述命令并记录版本哈希与输出。
- 未验证 INT8 数值/精度行为与 fallback 路径；实现 patch 时必须保证 `fallback-safe`（SDK op 不满足条件时回退到原 `forward_cuda`），并先补正确性对比。
- 仅保存路径、SHA-256 与行段。

## 相关卡

**何时跳转**：若问题是“该 MetaX 行在跨框架融合/重叠目录中如何判定与刷新”，跳到 [fuse-overlap-catalog](../../shared/concepts/kernel-gpu/fuse-overlap-catalog.md)；若需 SGLang 侧已有 fused quant 能力对照，跳到 [cap-fused-quant](../../sglang/capabilities/cap-fused-quant.md)；若需通用向量化或 int8 打包模式，跳到 [vectorized-loads](../../../kernel/shared/optimizations/vectorized-loads.md) 与 [ppl-int8-packed-elementwise-patterns](../../../kernel/shared/optimizations/ppl-int8-packed-elementwise-patterns.md)。

- [fuse-overlap-catalog](../../shared/concepts/kernel-gpu/fuse-overlap-catalog.md)：该 MetaX 行所属的跨框架查表与判定流程。
- [cap-fused-quant](../../sglang/capabilities/cap-fused-quant.md)：SGLang 侧 mcoplib fused quant 能力的已有卡（不同框架/来源）。
- [vectorized-loads](../../../kernel/shared/optimizations/vectorized-loads.md)、[ppl-int8-packed-elementwise-patterns](../../../kernel/shared/optimizations/ppl-int8-packed-elementwise-patterns.md)。
