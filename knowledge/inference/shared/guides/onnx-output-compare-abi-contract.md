---
type: Guide
title: ONNX 工件契约：ABI 检查（strict/batch-compatible）、输出数值比较阈值与导出发布门禁
description: 通用部分：ONNX 单模型 inspect（解析/checker/shape inference 独立事实、initializer 排除）、ABI 身份=name 与 strict/batch-compatible 规则、双 ONNX 与 PyTorch-ONNX 输出比较（显式 output_map、shape 完全相等、max_abs_diff<=atol+rtol*ref_max_abs 且 cosine_distance<=threshold、PASS/FAIL/FAILED 区分）、cosine_distance 角点与指标公式、PyTorch→ONNX 导出 opset 回退 13..9 与发布门禁，以及 provider 改写安全模式。
tags:
- task.validation
- task.migration
- topic.precision
- topic.tooling
- task.lookup
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: abi-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-model-abi-check/SKILL.md#L28-L47
  role: primary
- key: abi-policy
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-model-abi-check/references/compatibility-policy.md#L1-L13
  role: constraint
- key: inspect-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-model-inspect/SKILL.md#L32-L51
  role: primary
- key: inspect-contract
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-model-inspect/references/inspection-contract.md#L1-L31
  role: constraint
- key: output-compare-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-model-output-compare/SKILL.md#L29-L58
  role: primary
- key: output-compare-contract
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-model-output-compare/references/comparison-contract.md#L1-L22
  role: constraint
- key: pt-onnx-compare-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/pytorch-onnx-output-compare/SKILL.md#L29-L59
  role: primary
- key: pt-onnx-compare-contract
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/pytorch-onnx-output-compare/references/comparison-contract.md#L1-L30
  role: constraint
- key: provider-adapt-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-runtime-provider-adapt/SKILL.md#L28-L59
  role: reference
- key: provider-adapt-policy
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-runtime-provider-adapt/references/patch-policy.md#L7-L22
  role: constraint
- key: export-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/pytorch-onnx-export/SKILL.md#L34-L70
  role: primary
- key: export-policy
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/pytorch-onnx-export/references/export-policy.md#L3-L29
  role: constraint
- key: compare-models-metrics
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-model-output-compare/scripts/compare_models.py#L92-L110
  role: implementation
- key: compare-models-run
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-model-output-compare/scripts/compare_models.py#L113-L207
  role: implementation
- key: compare-outputs-run
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/pytorch-onnx-output-compare/scripts/compare_outputs.py#L100-L220
  role: implementation
- key: check-abi-script
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-model-abi-check/scripts/check_abi.py#L54-L127
  role: implementation
- key: inspect-script-artifact
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-model-inspect/scripts/inspect_model.py#L49-L98
  role: implementation
- key: inspect-script-run
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-model-inspect/scripts/inspect_model.py#L110-L164
  role: implementation
- key: export-script-attempt
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/pytorch-onnx-export/scripts/export_onnx.py#L62-L63
  role: implementation
- key: export-script-run
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/pytorch-onnx-export/scripts/export_onnx.py#L89-L155
  role: implementation
- key: provider-script-target
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-runtime-provider-adapt/scripts/provider_adapt.py#L11-L11
  role: implementation
- key: provider-script-analyze
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-runtime-provider-adapt/scripts/provider_adapt.py#L103-L145
  role: implementation
- key: provider-script-unsafe
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-runtime-provider-adapt/scripts/provider_adapt.py#L203-L203
  role: implementation
- key: provider-script-result
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-runtime-provider-adapt/scripts/provider_adapt.py#L14-L29
  role: implementation
- key: provider-script-run
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-runtime-provider-adapt/scripts/provider_adapt.py#L198-L224
  role: implementation
aliases:
- ONNX ABI check
- ONNX 输出比较
- cosine_distance
- batch-compatible
- pytorch-onnx-export
- onnx-model-inspect
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: inspect-doc
  kind: doc
  section: 单模型检查：解析、checker 与 shape inference
  scope:
    platforms: any
  evidence:
  - inspect-skill
  - inspect-contract
  locator: onnx-model-inspect/SKILL.md#L32-L51; references/inspection-contract.md#L1-L31
  note: initializer 排除、tensor 字段、解析/checker/形状推断独立事实与错误码来自源契约。
- id: inspect-code
  kind: code
  section: 单模型检查：解析、checker 与 shape inference
  scope:
    platforms: any
  evidence:
  - inspect-script-artifact
  - inspect-script-run
  locator: inspect_model.py#L49-L98; inspect_model.py#L110-L164
  note: sha256/size、维度表示、initializer 排除、graph facts、checker/shape inference 流程与返回结构来自脚本。
- id: abi-doc
  kind: doc
  section: ABI 检查：strict 与 batch-compatible
  scope:
    platforms: any
  evidence:
  - abi-skill
  - abi-policy
  locator: onnx-model-abi-check/SKILL.md#L28-L47; references/compatibility-policy.md#L1-L13
  note: 身份=name、显式映射、strict 与 batch-compatible 第 0 维动态条件、兼容性边界来自 skill 与策略。
- id: abi-code
  kind: code
  section: ABI 检查：strict 与 batch-compatible
  scope:
    platforms: any
  evidence:
  - check-abi-script
  locator: check_abi.py#L54-L127
  note: _shape_equal 的 batch-compatible 判定、存在性/dtype/shape 差异结构、extra tensor、resolved_mapping 与错误码来自脚本。
- id: compare-doc
  kind: doc
  section: 输出比较：度量公式、形状门禁与 PASS/FAIL/FAILED
  scope:
    platforms: any
  evidence:
  - output-compare-skill
  - output-compare-contract
  - pt-onnx-compare-skill
  - pt-onnx-compare-contract
  locator: onnx-model-output-compare/SKILL.md#L29-L58; references/comparison-contract.md#L1-L22; pytorch-onnx-output-compare/SKILL.md#L29-L59; references/comparison-contract.md#L1-L30
  note: 输出映射、shape 完全相等、通过规则 max_abs_diff<=atol+rtol*reference_max_abs 且 cosine_distance<=threshold、PASS/FAIL/FAILED 与 provider 失败归因来自对比契约。
- id: compare-code
  kind: code
  section: 输出比较：度量公式、形状门禁与 PASS/FAIL/FAILED
  scope:
    platforms: any
  evidence:
  - compare-models-metrics
  - compare-models-run
  - compare-outputs-run
  locator: compare_models.py#L92-L110; compare_models.py#L113-L207; compare_outputs.py#L100-L220
  note: 指标角点（双零/单零/负值截断）、相对差分母 1e-12、thresholds 校验、ABI/presence 检查、输出 shape 校验与 effective_abs_tolerance 来自脚本。
- id: export-doc
  kind: doc
  section: PyTorch→ONNX 导出与 provider 改写（工具边界）
  scope:
    platforms: any
  evidence:
  - export-skill
  - export-policy
  locator: pytorch-onnx-export/SKILL.md#L34-L70; references/export-policy.md#L3-L29
  note: 仓库导出器优先、opset 链 13..9、静态形状默认、发布门禁与失败 attempt 保留来自导出策略。
- id: export-code
  kind: code
  section: PyTorch→ONNX 导出与 provider 改写（工具边界）
  scope:
    platforms: any
  evidence:
  - export-script-attempt
  - export-script-run
  locator: export_onnx.py#L62-L63; export_onnx.py#L89-L155
  note: attempt 命名 .<stem>.attempt-NN-opsetN 与默认 opset_chain=[13,12,11,10,9]、每 method/opset 独立路径来自脚本；脚本把请求中的 repository_args 全部作为 explicit_args 传给仓库导出器，并仅记录 explicit_export_args/export_arg_sources，不校验或过滤来源（与文档“只传有来源证据参数”的要求存在实现差距）。
- id: provider-doc
  kind: doc
  section: PyTorch→ONNX 导出与 provider 改写（工具边界）
  scope:
    platforms: any
  evidence:
  - provider-adapt-skill
  - provider-adapt-policy
  locator: onnx-runtime-provider-adapt/SKILL.md#L28-L59; references/patch-policy.md#L7-L22
  note: 仅字面量 list/tuple 可改、缺 providers/动态表达式/不支持项 unsafe、all-or-nothing 与幂等来自改写策略；MACA provider 细节见 maca-onnxruntime-provider-contract。
- id: provider-code
  kind: code
  section: PyTorch→ONNX 导出与 provider 改写（工具边界）
  scope:
    platforms: any
  evidence:
  - provider-script-target
  - provider-script-analyze
  - provider-script-unsafe
  - provider-script-result
  - provider-script-run
  locator: provider_adapt.py#L11-L11; provider_adapt.py#L103-L145; provider_adapt.py#L203-L203; provider_adapt.py#L14-L29; provider_adapt.py#L198-L224
  note: TARGET_LITERAL、allowed provider 集合、简单赋值解析、unsafe 判定、UNSAFE_PATTERN 返回与实际结果字段（scanned_files/findings/changed/changed_files/diff/errors；SKILL 文档写 files）来自脚本。
- id: scope-and-boundary
  kind: doc
  section: 适用范围、反例与未决条件
  scope:
    platforms: any
  evidence:
  - output-compare-skill
  - pt-onnx-compare-skill
  - export-skill
  - provider-adapt-skill
  locator: onnx-model-output-compare/SKILL.md#L29-L58; pytorch-onnx-output-compare/SKILL.md#L29-L59; pytorch-onnx-export/SKILL.md#L34-L70; onnx-runtime-provider-adapt/SKILL.md#L28-L59
  note: 不推断输入/动态维、provider 不静默回退、REAL_INTEGRATION 缺口与验证状态来自源 skill 边界段。
gaps: []
---
> **直接结论**：ONNX 工件先过 inspect/ABI 检查，再做输出数值门禁：`strict` 要求 dtype/rank/每维完全相等，`batch-compatible` 仅允许第 0 维在至少一侧为动态时不同；数值比较需显式一对一 `output_map`、运行时 shape 完全相等，并同时满足 `max_abs_diff <= atol + rtol * reference_max_abs` 与 `cosine_distance <= threshold`。需要 MACA provider 改写与运行时证据边界时跳转 [maca-onnxruntime-provider-contract](../../../metax/maca/guides/maca-onnxruntime-provider-contract.md)；需要 MACA 转换/量化工具链时跳转 [maca-onnx-converter-quantizer-precision](../../../metax/maca/guides/maca-onnx-converter-quantizer-precision.md)；精度回归排查跳转 [precision-regression-msprobe-triage](precision-regression-msprobe-triage.md)。

## 单模型检查：解析、checker 与 shape inference

`onnx-model-inspect` 对单个 ONNX 文件做只读事实提取，不执行推理、不改写模型（`onnx-model-inspect/SKILL.md#L32-L51`、`references/inspection-contract.md#L1-L31`）：

- 输入必需 `model_path`；`check_model` 默认 true、`infer_shapes` 默认 true。加载时禁用外部数据加载（不加载/不哈希外部 tensor 数据）；先提取解析事实，再运行 `onnx.checker.check_model`，最后形状推断；输出 `status/onnx_artifact/abi/graph/checks/warnings/errors`。
- ABI 表示：运行时输入**排除图初始化器**；输入/输出保留图顺序作为证据，消费者按 `name` 比较（除非显式映射）；每个 tensor 为 `{name, dtype, shape, rank, dynamic_dims}`；维度是正整数 `dim_value` → 整数、`dim_param` → 精确字符串、两者皆无 → `null`；`dynamic_dims` 列出所有非静态位置（带 `index` 与 `symbol`）。本 Skill 不推断默认 batch/channel/height/width/序列长度。
- 独立事实：解析失败 `ONNX_PARSE_FAILED`；`CHECKER_FAILED` 使整体 `FAILED` 但保留已解析事实；形状推断不完整属警告（`SHAPE_INFERENCE_INCOMPLETE` / `SHAPE_INFERENCE_FAILED`），因为合法 ONNX 图可保留符号或未知维度；`DEPENDENCY_MISSING` 表示未执行检查（非模型失败）；`MODEL_NOT_FOUND`、`INVALID_INPUT`。形状推断成功不代表 checker 成功、ORT 可加载、provider 兼容或数值行为正确。
- 脚本实现（`inspect_model.py#L49-L98`、`#L110-L164`）：`_artifact` 以 1 MiB 分块算 sha256、记录 resolved path 与 `size_bytes`；`_dimension` 按 `HasField("dim_value")` → int、`HasField("dim_param")` → str、否则 `None`；`_tensor` 生成 `dynamic_dims`（非 int 维度，str 作 symbol，None 记 `null`）；`_facts` 从 `graph.initializer` 建立名字集合，`inputs` 过滤掉 initializer 名，`outputs` 全取，记录 `ir_version`、`producer_name`、`node_count`、`initializer_count`、`value_info_count`、`opsets`（domain 缺省 `ai.onnx`）；`inspect_model` 校验 `model_path` 为非空可读文件（否则 `MODEL_NOT_FOUND`），无 `onnx` 包返回 `DEPENDENCY_MISSING`，加载/解析异常 `ONNX_PARSE_FAILED`，可选 checker 失败追加 `CHECKER_FAILED`，可选形状推断用 `strict_mode=False, data_prop=False`，推断报错则回退解析 ABI 并告警，存在 `None` 维度记 `SHAPE_INFERENCE_INCOMPLETE`；最终 `status = FAILED if errors else PASS`。

## ABI 检查：strict 与 batch-compatible

`onnx-model-abi-check` 比较两个 ONNX 工件的命名输入输出契约（`onnx-model-abi-check/SKILL.md#L28-L47`、`references/compatibility-policy.md#L1-L13`、`scripts/check_abi.py#L54-L127`）：

- 每侧可由规范化 ABI 对象、已有检查报告（读取 `document["abi"]`）或模型路径解析（依赖 `onnx-model-inspect` 且要求其 `status=PASS`）；任何一侧无法解析、策略非法、ABI 结构非法（inputs/outputs 非数组、tensor 缺 name/dtype/shape、重复名）→ `ABI_MISSING`。
- 身份与映射：输入/输出是带名称的接口值集合，**序列化顺序只是证据、不是身份**；每个参考名默认解析到同名候选，重命名只有在提供显式 `mapping.inputs`/`mapping.outputs`（reference 名 → candidate 名）时才视为兼容；映射后仍需 dtype 与 shape 兼容。禁止隐式位置匹配、模糊匹配、大小写不敏感匹配或按形状匹配名字。
- 形状比较：
  - `strict`（默认）：rank 必须相等，dtype 必须相等，每个维度必须完全相等——`"batch"`、`null`、`1` 是不同声明。
  - `batch-compatible`：仅当 `index == 0` 且至少一侧不是整数（即动态符号字符串或 `null`）时允许第 0 维不相等；**两个不同的固定整数 batch 仍不兼容**；第 0 维之后的所有维度、rank 与 dtype 仍按 strict 规则；该策略只描述 ABI 可替代性，不授权批处理、不证明模型支持所选 batch、不比较数值输出。
- 差异结构：逐参考 tensor 检查 candidate 是否存在（缺失 → `field: presence`）、dtype、shape；candidate 中未被匹配的多余 tensor 记为反向 presence 差异；输出 `status PASS if not differences else FAILED`、`compatible` 布尔、`policy`、`resolved_mapping`（reference 名 → 实际 candidate 名）、`differences`、`errors`（存在输入差异附 `INPUT_MISMATCH`，输出差异附 `OUTPUT_MISMATCH`）；CLI 退出码 0 当且仅当 `compatible`。
- 兼容性不代表 checker 有效、运行时能加载、数值等价、任务精度或性能达标；本 Skill 只读，不改写任一模型。

## 输出比较：度量公式、形状门禁与 PASS/FAIL/FAILED

**公共契约**（`onnx-model-output-compare/SKILL.md#L29-L58`、`references/comparison-contract.md#L1-L22`、`pytorch-onnx-output-compare/SKILL.md#L29-L59`、`references/comparison-contract.md#L1-L30`）：

- 推理前门禁：双 ONNX 比较先用输入/输出映射运行 ABI 检查，接口不兼容时在推理前停止（`ABI_MISMATCH`）；执行使用的输入/输出映射必须与 ABI 校验过的映射相同；提供的参考输入名集合必须与规范化参考 ABI 输入名完全一致（否则 `INPUT_MISMATCH`）。
- `output_map` 是必需的**一对一**映射（reference 名 → candidate 名），candidate 名必须唯一，不得为空；未提供或非一对一 → `OUTPUT_MISMATCH`。
- 输出按名称解析映射对，**数值比较前要求运行时 shape 完全相等**；元素总数相同但 shape 不同不兼容；不得拼接无关输出；空/参差/非数值/非有限/缺失输出均属 `OUTPUT_MISMATCH` 或失败。
- 度量与通过规则（两工具统一）：

```text
max_abs_diff <= atol + rtol * reference_max_abs
cosine_distance <= cosine_distance_threshold
```

  所有映射输出同时满足两个条件 → 整体 `PASS`；**有效比较但超出阈值 → `FAIL` 并保留指标**；契约、provider、运行时失败 → `FAILED`，不得包含虚构的性能或精度值。
- `thresholds` 必须声明 `atol`、`rtol`、`cosine_distance` 三个键，且均为有限非负数；否则 `INVALID_INPUT`。
- PyTorch-ONNX 比较额外要求：PyTorch 适配器在一个对象中接收**全部命名输入**（不得只喂第一个输入），两侧运行器使用相同准备值；两个运行器都返回命名输出对象；失败归因区分 `ADAPTER_REQUIRED`（适配器未加载）、`INFERENCE_FAILED` + `source=ADAPTER_FAILED|ONNX_SESSION|ONNX_INFERENCE|PROVIDER_UNAVAILABLE`（后者附可用 provider 列表）。`providers` 是有序列表，默认仅 `CPUExecutionProvider`。

**脚本实现细节**（`compare_models.py#L92-L110`、`#L113-L207`、`compare_outputs.py#L100-L220`）：

- `_metrics(reference, candidate)`：
  - `diffs[i] = |ref - cand|`；
  - `rel[i] = diff / max(|ref|, 1e-12)`（分母下限防止除零）；
  - `cosine_distance`：两向量范数都为 0 → `0.0`；恰有一侧范数为 0 → `1.0`；否则 `max(0.0, 1 - dot / (norm_ref * norm_cand))`（`compare_outputs.py` 先算 `1 - dot/(...)` 再 `max(0.0, ...)`，效果相同）；
  - 返回 `max_abs_diff`、`mean_abs_diff`、`max_rel_diff`、`mean_rel_diff`、`cosine_distance`、`reference_max_abs`（参考向量绝对值最大值）。
  - **量纲提醒**：这里的 `cosine_distance` 是**距离**（完全相同为 0，越小越好，通过条件是 `<=` 上限）；它与算子/数值卡常见的 `cos_sim`（相似度，越大越好、常见判据 `cos_sim >= 0.9999`）不是同一量纲，**不能互换阈值方向或数值**。
- `compare_onnx_models`：校验 `output_map` 非空且 value 唯一、`inputs` 非空命名对象、`input_map` 为对象、`thresholds` 三键有限非负；构造 ABI 请求（`policy` 默认 `"strict"`，`mapping={inputs: input_map, outputs: output_map}`），不兼容直接返回 `ABI_MISMATCH`（附 `differences`）；若提供 `reference_abi`，`set(inputs)` 必须等于参考 ABI 输入名集合；candidate 输入名按 `input_map.get(name, name)` 映射；provider 请求默认 `["CPUExecutionProvider"]`，记录 `requested/available/selected`；session 创建异常区分 `PROVIDER_UNAVAILABLE`（附 `available_providers`）与 `INFERENCE_FAILED(stage=session_creation)`；运行异常区分 `PROVIDER_UNAVAILABLE` 与 `INFERENCE_FAILED(stage=run)`；两侧输出必须是命名 dict；按 `sorted(output_map)` 逐个映射输出，缺失/形状不等/空 flat 列表 → `OUTPUT_MISMATCH`；计算 `effective_abs_tolerance = atol + rtol * reference_max_abs`，输出条目记录 `reference_name/candidate_name/reference_shape/candidate_shape/numel/metrics/thresholds/effective_abs_tolerance/pass`；aggregate 汇总 `pass/output_count/max_abs_diff/max_cosine_distance`；结果 `PASS`/`FAIL`。
- `compare_pytorch_onnx`：校验 `inputs` 非空命名、`output_map` 显式且 candidate 唯一、`thresholds`；加载适配器失败 `ADAPTER_REQUIRED`；默认 ONNX runner 失败区分 `INFERENCE_FAILED(source=PROVIDER_UNAVAILABLE)` 与 `source=ONNX_SESSION`；PyTorch 调用异常 `source=ADAPTER_FAILED`；ONNX 调用异常 `source=PROVIDER_UNAVAILABLE|ONNX_INFERENCE`；输出非命名 dict `OUTPUT_MISMATCH`；映射输出缺失、shape 不等、空输出 → `OUTPUT_MISMATCH`；指标与通过条件同上；`input_evidence={names, count}`；aggregate 同上。

## PyTorch→ONNX 导出与 provider 改写（工具边界）

**`pytorch-onnx-export`**（`SKILL.md#L34-L70`、`references/export-policy.md#L3-L29`、`export_onnx.py#L62-L63`、`#L89-L155`）：

- 优先使用仓库自带导出器（权威的仓库特定加载/导出行为），显式适配器仅作回退；文档要求 `repository_args` 只传递值及来源已知的参数（需记录 `repository_arg_sources`），其余保持仓库默认值；但脚本实现 `export_onnx.py#L113` 会把请求中的 `repository_args` **全部**作为 `explicit_args` 传给仓库导出器，`#L153-L154` 只记录 `explicit_export_args` 与 `export_arg_sources`，**并未过滤或校验来源**。因此调用方必须自行保证只提供有来源证据的参数并填写来源映射，不能假设脚本会剔除无来源项。缺少模型构造/checkpoint/样例输入/命名/动态轴/导出参数事实时返回 `ADAPTER_REQUIRED` 或 `INVALID_INPUT`，不得猜测。
- 默认 opset 回退链 `[13, 12, 11, 10, 9]`，调用方可提供不同的非空整数列表；默认静态导出，只有 `dynamic_batch=true` 且提供映射时才使用 `dynamic_axes`；重试只改变 opset。脚本中每次尝试路径为 `.<output.stem>.attempt-<attempt_id:02d>-opset<opset><suffix>`（`_attempt_path`），`attempt_id = len(attempts) + 1`，先仓库方法后适配器、按 opset 顺序尝试。
- 发布门禁：非空 attempt + `onnx-model-inspect` 返回 `PASS` + ONNX Runtime 加载并报告至少一个 provider；仅首个通过的尝试复制到 `output_path`；已有最终输出需 `overwrite_authorized=true`（否则 `OUTPUT_EXISTS`）；失败 attempt 保留为证据；错误码 `INVALID_INPUT`、`OUTPUT_EXISTS`、`ADAPTER_REQUIRED`、`EXPORT_FAILED`、`ONNX_INVALID`、`ORT_LOAD_FAILED`。
- 生产批准前须完成真实 Torch/ONNX/ORT 环境的 `REAL_INTEGRATION`，归档请求、尝试历史、最终 ABI、provider、依赖版本与工件哈希；执行环境（SSH/Docker/设备/安装/checkout）归调用方。

**`onnx-runtime-provider-adapt` 安全模式**（`SKILL.md#L28-L59`、`references/patch-policy.md#L7-L22`、`provider_adapt.py#L11-L11`、`#L103-L145`、`#L203-L203`）：

- 规范目标字面量 `TARGET_LITERAL = ["MACAExecutionProvider", "CPUExecutionProvider"]`；只扫描入口的本地 Python 导入闭包，识别带 `providers=` 关键字的 `InferenceSession` 调用；允许的原子 provider 名集合为 `CPUExecutionProvider`、`CUDAExecutionProvider`、`MACAExecutionProvider`。
- `providers=` 的值必须是纯字符串字面量 list/tuple，或通过简单赋值（`ast.Assign` 目标为 `ast.Name`）解析到字面量 list/tuple；缺失 `providers` 关键字、非 list/tuple、元素非字符串常量、动态/条件/函数调用表达式、空列表或含集合外名称都判 `unsafe`；任一 unsafe 存在时整次 `patch` 返回 `FAILED` + `UNSAFE_PATTERN`（附 `patterns`），**不写入任何文件**。
- 已是规范字面量的 session 标记 `desired=true`、不修改；patch 仅替换 AST 节点文本，替换后重新 `ast.parse` 校验；写入失败时尝试恢复已写文件并返回 `PATCH_FAILED`；返回 `scanned_files/findings/changed/changed_files/diff/errors`（SKILL 文档把字段写作 `files`，脚本 `_result` 实际为 `scanned_files`，见 `provider_adapt.py#L14-L29`）。该工具不安装 ORT、不验证 provider 可用性、不运行推理；MACA provider 运行时证据与边界见 [maca-onnxruntime-provider-contract](../../../metax/maca/guides/maca-onnxruntime-provider-contract.md)。

## 适用范围、反例与未决条件

- **适用**：ONNX 导出/转换/量化/图改写后的工件检查与 ABI 对比、双 ONNX 或 PyTorch-ONNX 数值输出门禁、静态 provider 字面量改写；不适用：准备输入/预处理（调用方负责）、推断输出顺序或动态轴、执行基准测试/任务级质量指标、安装或修复运行环境。
- **反例清单**：
  1. 把输出迭代顺序、元素总数相同或位置对应当作兼容；或只比较部分输出而不使用一对一 `output_map`。
  2. 未要求运行时 shape 完全相等就展平比较；把 NaN/Inf/参差输出当数值误差而非契约失败。
  3. 把 `FAIL`（有效比较但超阈值）与 `FAILED`（契约/provider/运行时失败）混为一谈，或失败时输出虚构指标。
  4. 把 `cosine_distance` 当相似度使用下限阈值，或与 `cos_sim` 混用阈值；忽略 `thresholds` 必须同时声明三键且有限非负。
  5. ABI 比较按位置或大小写匹配；`batch-compatible` 接受两个不同固定整数 batch；把 ABI 兼容当成 checker 通过/可加载/数值等价。
  6. 导出时覆盖仓库默认参数、擅自推断 dynamic batch，或跳过 inspect/ORT 门禁发布 attempt；provider 改写对动态表达式做宽泛正则替换或部分写入。
- **未决条件**：这些 Skill 在源仓均标注契约/受控夹具验证，真实 ONNX 包加载、protobuf/checker/形状推断、真实 ONNX Runtime、代表性输入与目标 provider 的 `REAL_INTEGRATION` 尚未完成（源仓环境未安装 `onnx` 包）；接口、数值阈值和 provider 行为需在真实工件上复核。源仓无实测精度/性能数字。
- 相关卡：[maca-onnxruntime-provider-contract](../../../metax/maca/guides/maca-onnxruntime-provider-contract.md)、[maca-onnx-converter-quantizer-precision](../../../metax/maca/guides/maca-onnx-converter-quantizer-precision.md)、[数值质量](../concepts/quantization/numerical-quality.md)、[precision-regression-msprobe-triage](precision-regression-msprobe-triage.md)。
