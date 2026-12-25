---
type: Guide
title: MACA ONNXRuntime provider 契约：MACAExecutionProvider 改写、provider 证据与算子回退边界
description: MACAExecutionProvider 会话选择与 provider 改写策略（仅 CPU/CUDA/MACA 字面量 list/tuple 替换为 ["MACAExecutionProvider","CPUExecutionProvider"]，all-or-nothing、AST 约束与幂等）、provider 证据/无静默回退（CPU 回退不得报 MACA）、ABI/inspect 前置、PyTorch→ONNX 导出与 PyTorch-ONNX 输出比较的 provider 归属及 REAL_INTEGRATION 缺口。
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
- key: provider-adapt-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-runtime-provider-adapt/SKILL.md#L28-L59
  role: primary
- key: provider-adapt-policy
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-runtime-provider-adapt/references/patch-policy.md#L7-L22
  role: constraint
- key: provider-adapt-script-result
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-runtime-provider-adapt/scripts/provider_adapt.py#L14-L29
  role: implementation
- key: provider-adapt-script-run
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-runtime-provider-adapt/scripts/provider_adapt.py#L168-L224
  role: implementation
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
aliases:
- MACAExecutionProvider
- ONNXRuntime MACA provider
- onnx-runtime-provider-adapt
- provider 改写
- 无静默回退
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: provider-rewrite-policy
  kind: doc
  section: MACAExecutionProvider 与 provider 改写策略
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - provider-adapt-skill
  - provider-adapt-policy
  locator: onnx-runtime-provider-adapt/SKILL.md#L28-L59; references/patch-policy.md#L7-L22
  note: AST 闭包扫描、字面量 provider 判定、规范目标字面量、all-or-nothing 与幂等/回滚来自 skill 与修改策略；真实仓库/MACA 运行时未验证。
- id: provider-script-output
  kind: code
  section: MACAExecutionProvider 与 provider 改写策略
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - provider-adapt-script-result
  - provider-adapt-script-run
  locator: provider_adapt.py#L14-L29; provider_adapt.py#L168-L224
  note: 脚本实际返回字段为 scanned_files/findings/changed/changed_files/diff/errors（SKILL output 写作 files）；adapt_provider 校验 operation/entry/dependency_depth/write_authorized，但不读取也不校验 SKILL 所列的 provider 输入。
- id: provider-evidence-and-compare
  kind: doc
  section: Provider 证据与无静默回退
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - output-compare-skill
  - output-compare-contract
  - pt-onnx-compare-skill
  - pt-onnx-compare-contract
  locator: onnx-model-output-compare/SKILL.md#L29-L58; references/comparison-contract.md#L1-L22; pytorch-onnx-output-compare/SKILL.md#L29-L59; references/comparison-contract.md#L1-L30
  note: provider 请求/可用/选中记录、PROVIDER_UNAVAILABLE、CPU 回退不得报 MACA 与 PyTorch-ONNX provider 归属来自两份对比契约。
- id: abi-inspect-precheck
  kind: doc
  section: ABI 与模型检查前置
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - abi-skill
  - abi-policy
  - inspect-skill
  - inspect-contract
  locator: onnx-model-abi-check/SKILL.md#L28-L47; references/compatibility-policy.md#L1-L13; onnx-model-inspect/SKILL.md#L32-L51; references/inspection-contract.md#L1-L31
  note: inspect 的解析/checker/shape inference 独立事实、ABI strict/batch-compatible 规则与错误码来自源契约；无真实 onnx 包验证。
- id: export-gates
  kind: doc
  section: PyTorch→ONNX 导出与 PyTorch-ONNX 输出比较
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - export-skill
  - export-policy
  locator: pytorch-onnx-export/SKILL.md#L34-L70; references/export-policy.md#L3-L29
  note: 仓库导出器优先、opset 回退、静态形状默认与发布门禁（非空 attempt + inspect PASS + ORT 加载且≥1 provider）来自导出策略。
- id: scope-and-boundary
  kind: doc
  section: 适用范围、失败反例与未决条件
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - provider-adapt-skill
  - output-compare-skill
  - export-skill
  locator: onnx-runtime-provider-adapt/SKILL.md#L46-L59; onnx-model-output-compare/SKILL.md#L47-L60; pytorch-onnx-export/SKILL.md#L56-L70
  note: 不安装/不验证 provider、REAL_INTEGRATION 未完成与平台范围口径来自各 skill 的边界/验证段。
gaps: []
---
> **直接结论**：provider 改写只接受 AST 可解析的 CPU/CUDA/MACA 纯字符串字面量 list/tuple，并统一替换为 `["MACAExecutionProvider", "CPUExecutionProvider"]`；任一 session 不安全则整次 patch 拒绝，且改写后仍必须通过运行时 requested/available/selected 证据证明 MACA 实际生效，CPU 回退不得报 MACA。需要完整实现细节、余弦距离/绝对容差公式与两套 compare 脚本差异时跳转 [onnx-output-compare-abi-contract](../../../inference/shared/guides/onnx-output-compare-abi-contract.md)；需要 MACA 转换/量化工具链时跳转 [maca-onnx-converter-quantizer-precision](maca-onnx-converter-quantizer-precision.md)；W8A8/LightCompress 量化流程见 [llmc-lightcompress-w8a8-quantization](../../../inference/shared/guides/llmc-lightcompress-w8a8-quantization.md)。

## MACAExecutionProvider 与 provider 改写策略

`onnx-runtime-provider-adapt` 用于在 Python 入口的**本地导入闭包**中扫描 ONNX Runtime session 创建，并仅在授权且安全的前提下把静态 CPU/CUDA provider 字面量改写为 MACA 优先、CPU 兜底的列表。（`onnx-runtime-provider-adapt/SKILL.md#L28-L59`、`references/patch-policy.md#L7-L22`）

**输入与范围**：

- SKILL 声明必填 `operation`（`scan` | `patch`）、`repo_root`、`entry`、`dependency_depth`、`provider`、`write_authorized`；脚本 `adapt_provider` 实际只读取 `operation`、`repo_root`、`entry`、`dependency_depth`、`write_authorized`，**不读取也不校验 `provider`**（`provider_adapt.py#L168-L183`）。调用方仍需按契约提供 `provider`，但不能依赖脚本校验它。
- 入口解析并限制在 `repo_root` 内；`entry` 必须是存在且位于仓库内的 `.py` 文件，否则 `ENTRY_NOT_FOUND`。`dependency_depth` 非法（无法转成整数或为负数）→ `INVALID_INPUT`。
- 沿 `import` / `from ... import` 跟踪本地依赖模块到声明的深度，只扫描该闭包，不递归整个仓库；所有扫描路径相对仓库根目录报告。
- `scan` 只读返回 `scanned_files/findings/changed/diff/errors`；`patch` 还返回 `changed_files`。脚本实际字段为 `scanned_files`，而 SKILL 文档把输出字段写作 `files`（`provider_adapt.py#L14-L29`）；`patch` 必须 `write_authorized=true`，否则 `WRITE_NOT_AUTHORIZED`。

**可改写模式（AST 约束）**：

- 只识别 `InferenceSession` 调用且包含 `providers=` 关键字；关键字值必须是直接字面量 list/tuple，或通过**简单赋值**解析得到的字面量 list/tuple；元素必须全部是字符串常量。
- 允许的 provider 名集合：`CPUExecutionProvider`、`CUDAExecutionProvider`、`MACAExecutionProvider`；未知字面量项、空列表、函数调用、条件/动态表达式、环境构造的列表、缺少 `providers` 关键字、无法解析的名称都属于**不安全模式**（`UNSAFE_PATTERN`）。
- 规范目标字面量（唯一结果）：

```python
["MACAExecutionProvider", "CPUExecutionProvider"]
```

- **事务语义**：全有或全无（all-or-nothing）——发现的任一 session 存在不安全模式时不写入任何文件，返回 `UNSAFE_PATTERN` 并给出 `patterns`；写入前先解析所有拟议结果并构造 unified diff；只写入实际发生变化的文件；已是规范状态的文件不改写，重复执行返回 `changed=false`（幂等），不得重复 helper/provider 条目。
- 文件系统写入失败时尝试把每个计划文件恢复为原内容，并返回 `PATCH_FAILED`。
- 边界：本 Skill 不安装 ONNX Runtime、不验证 provider 是否可用、不运行推理、不修改依赖闭包外文件；运行时 provider 校验由对比/基准测试 Skill 负责。`CONTROLLED_EXECUTION` 使用 fixture 仓库验证发现、只读扫描、精确修改范围、语法有效性、幂等与不安全拒绝；**真实模型仓库和 MACA 运行时的 `REAL_INTEGRATION` 仍未完成**，接收前必须审查生成的 diff、运行仓库测试，并证明修改后的 session 确实选中 `MACAExecutionProvider`。（`SKILL.md#L46-L59`）

## Provider 证据与无静默回退

ONNX 输出比较（双 ONNX 与 PyTorch-ONNX）把 provider 选择作为**显式证据**而非隐式行为：

- 每个 session 记录 `requested` / `available` / `selected` provider；请求的 provider 必须存在且被该 session 选中，否则返回 `PROVIDER_UNAVAILABLE` 并附观测到的 `available_providers`；**不存在静默 provider 回退**，且 **CPU 回退不得报告为 MACA 执行**。（`onnx-model-output-compare/references/comparison-contract.md#L7-L10`、`pytorch-onnx-output-compare/references/comparison-contract.md#L24-L30`）
- `onnx-model-output-compare`：推理前先跑公共 ABI 检查，输入/输出映射必须与 ABI 校验所用一致；提供的参考输入名称集合必须等于规范化参考 ABI 输入名（否则 `INPUT_MISMATCH`）；两 session 分别按各自 provider 列表创建；按显式 `output_map` 一对一解析输出并要求运行时 shape 完全相等，然后计算指标；所有输出通过绝对与余弦阈值才算 `PASS`，有效比较超阈值 `FAIL`，契约/provider/运行时失败 `FAILED`。（`onnx-model-output-compare/SKILL.md#L29-L58`、`references/comparison-contract.md#L1-L22`）
- `pytorch-onnx-output-compare`：`providers` 是有序 ONNX Runtime provider 列表，默认仅 `CPUExecutionProvider`；PyTorch 适配器必须接收**全部命名输入**（不得只喂第一个输入）；`output_map` 将每个 PyTorch 参考名映射到唯一的 ONNX 候选名；两侧返回命名输出对象，按映射解析，展平前要求 shape 完全相等（元素总数相同不算兼容）；空/参差/非数值/非有限/缺失输出归 `OUTPUT_MISMATCH` 或 `FAILED`；失败来源区分 `ADAPTER_REQUIRED`、`ADAPTER_FAILED`、`ONNX_SESSION`、`ONNX_INFERENCE`、`PROVIDER_UNAVAILABLE`（后者附 `available_providers`）。（`pytorch-onnx-output-compare/SKILL.md#L29-L59`、`references/comparison-contract.md#L1-L30`）
- 完整实现细节、余弦距离/绝对容差公式与两套 compare 脚本差异见通用卡 [onnx-output-compare-abi-contract](../../../inference/shared/guides/onnx-output-compare-abi-contract.md)。

## ABI 与模型检查前置

**`onnx-model-inspect`**（`SKILL.md#L32-L55`、`references/inspection-contract.md#L1-L31`）：

- 输入必需 `model_path`；`check_model` 默认 true、`infer_shapes` 默认 true；不执行推理、不修改模型。先禁用外部数据加载读取模型、提取解析事实，再执行 `onnx.checker.check_model`，最后形状推断。
- ABI 表示：运行时输入**排除图初始化器（initializer）**；输入输出保留图顺序作为证据，消费者按 `name` 比较（除非显式映射）；每个 tensor 记录 `name/dtype/shape/rank/dynamic_dims`，维度为整数 `dim_value`、字符串 `dim_param` 或 `null`（两者皆无），`dynamic_dims` 列出所有非静态位置；不推断默认 batch/channel/height/width/序列长度。
- 独立结论：加载/解析、checker、形状推断是独立事实；`CHECKER_FAILED` 使整体 `FAILED`；形状推断不完整只是警告（`SHAPE_INFERENCE_INCOMPLETE`/`SHAPE_INFERENCE_FAILED`）；`DEPENDENCY_MISSING` 表示未执行检查，**不得视为模型失败**；错误码 `MODEL_NOT_FOUND`、`DEPENDENCY_MISSING`、`ONNX_PARSE_FAILED`、`CHECKER_FAILED`、`INVALID_INPUT`。外部 tensor 数据不加载也不计算哈希。

**`onnx-model-abi-check`**（`SKILL.md#L28-L47`、`references/compatibility-policy.md#L1-L13`）：

- 每侧可由规范化 ABI 对象、已有检查报告或模型路径解析（模型路径依赖 `onnx-model-inspect`）；拒绝缺失或重复的 tensor 名字。
- 身份是 **name**，序列化顺序不是身份；重命名只有在提供从 reference 到 candidate 的显式映射时才视为兼容；不做隐式位置匹配、模糊匹配、大小写不敏感匹配或按形状匹配。
- `strict`（默认）：dtype、rank 与每个维度完全相等，包括 `"batch"`、`null` 与 `1` 是不同声明。
- `batch-compatible`：除第 0 维外全部应用严格规则；只有**至少一侧为动态维度（符号字符串或 `null`）**时才接受第 0 维不匹配；两个不同的固定整数 batch 仍不兼容；rank/dtype/name 规则不变。该策略只描述 ABI 可替代性，不授权批处理、不证明模型支持所选 batch、不比较数值输出。
- 缺失与意外张量都算差异；任一输入差异加 `INPUT_MISMATCH`，任一输出差异加 `OUTPUT_MISMATCH`，无法解析 ABI/策略非法为 `ABI_MISSING`；输出 `status/compatible/policy/resolved_mapping/differences/errors`。兼容性不代表 checker 有效、运行时能加载、数值等价或任务精度/性能达标。

## PyTorch→ONNX 导出与 PyTorch-ONNX 输出比较

**`pytorch-onnx-export`**（`SKILL.md#L34-L70`、`references/export-policy.md#L3-L29`）：

- 输入 `output_path`、明确的仓库导出器或适配器、`inputs`、`opset_chain`；`repository_args` 只传递有调用方源码证据的参数，其余保持**仓库默认值**不变；优先仓库自带导出器（含仓库特定加载/导出行为），只有调用方明确选择时才回退到单独适配器；无法确认模型构造/checkpoint/样例输入/名称/动态轴/导出参数时返回 `ADAPTER_REQUIRED` 或 `INVALID_INPUT`，不得猜测。
- opset 回退链默认 **`[13, 12, 11, 10, 9]`**，调用方可提供不同的非空整数列表；每个 method/opset 对写入独立 attempt 路径；重试只改变 opset，不静默修改输入、名称、动态轴、精度或模型配置。
- 形状策略：默认静态导出；只有显式 `dynamic_batch=true` 且提供映射时才使用 `dynamic_axes`；不得从示例张量推断动态维度。
- 发布门禁（全部满足才把 attempt 复制到 `output_path`）：① 导出器创建了非空 attempt 文件；② `onnx-model-inspect` 返回 `PASS`（含解析/checker）；③ ONNX Runtime 加载 attempt 并报告至少一个 provider。已有最终输出需要 `overwrite_authorized=true`（否则 `OUTPUT_EXISTS`）；失败/未通过的 attempt 继续作为证据保留，不得成为最终工件。
- 错误码：`INVALID_INPUT`、`OUTPUT_EXISTS`、`ADAPTER_REQUIRED`、`EXPORT_FAILED`、`ONNX_INVALID`、`ORT_LOAD_FAILED`；执行归属（SSH/Docker/设备/依赖安装/checkout）由调用方负责；生产批准前需完成真实 Torch/ONNX/ORT 环境的 `REAL_INTEGRATION` 并归档请求、尝试历史、ABI、provider、依赖版本与工件哈希。

**PyTorch-ONNX 输出比较在 MACA 语境下的要点**（`pytorch-onnx-output-compare/SKILL.md#L47-L59`、`references/comparison-contract.md#L1-L30`）：

- 用相同具名输入运行 PyTorch 适配器与 ONNX 模型；只有所有映射输出同时满足绝对容差（`atol + rtol * reference_max_abs`）和余弦距离容差才整体通过；有效比较超阈值返回 `FAIL`，执行/契约/provider 失败返回 `FAILED`，不得伪造性能或精度值。
- provider 不可用时保留 `INFERENCE_FAILED` + `source=PROVIDER_UNAVAILABLE` 与可用 provider 列表；任何 CPU 回退都不能被记成 MACA provider 命中。
- 本 Skill 不推断输出顺序、不选择 tuple 成员、不做后处理；预处理、设备放置、checkpoint 加载与原始输出命名归适配器；推理授权与远程/容器编排归调用方。
- `REAL_INTEGRATION` 需真实 PyTorch 适配器、导出的 ONNX 工件、真实 ONNX Runtime 环境、代表性命名输入与批准阈值；在此之前仅 `CONTROLLED_EXECUTION`/`CONTRACT_ONLY`。

## 适用范围、失败反例与未决条件

- **适用**：ONNX Runtime（Python 入口与本地导入闭包）中需要把静态 CPU/CUDA provider 字面量切到 MACA provider 优先，同时要求可审查 diff、全有或全无与幂等；以及在模型导出/转换/量化后做 ABI 与数值输出门禁。**不适用**：安装 ONNX Runtime/MACA provider、验证 provider 真可用、自动修复动态 provider 表达式、或把 ABI 兼容当作精度通过。
- **平台范围说明**：`platforms` 标为 `c500/c550/c600u` 是按 MetaX 栈可移植分类（`MACAExecutionProvider` 名称契约），源文没有逐 SKU 矩阵、ORT-MACA wheel 安装说明或实机 provider 日志；不得据此声称各型号已验证。
- **失败/反例清单**：
  1. 对 `providers=[...]` 做宽泛正则替换或处理动态表达式——本策略只接受 AST 可解析的纯字符串字面量 list/tuple（直接或简单赋值），其余整次 patch 拒绝。
  2. 任一 session 不安全却写入部分文件；或把 `--patch` 在无 `write_authorized=true` 时执行；或重复运行产生重复 provider 条目。
  3. 只看 `InferenceSession` 创建成功就宣称 MACA 生效——必须检查 session 的 requested/available/selected，CPU 回退不得报 MACA。
  4. 修改 provider 后未审查 diff/未运行仓库测试；或跳过 `onnx-model-inspect`/ORT 加载门禁直接发布导出工件。
  5. ABI 比较按位置或大小写匹配；在 `batch-compatible` 下接受两个不同固定整数 batch；把“兼容”当 checker 通过或数值一致。
  6. 导出时把仓库默认参数擅自覆盖、在默认静态形状下自行推断动态 batch、或只改 opset 之外的东西重试。
- **未决条件**：全部为契约级 doc 证据；源仓没有 ORT-MACA 包、provider C++ 实现或真实仓库会话日志，验证状态均标注 `REAL_INTEGRATION` 未完成/`ACCEPTED_WITH_REAL_INTEGRATION_GAPS`。
- 相关卡：[onnx-output-compare-abi-contract](../../../inference/shared/guides/onnx-output-compare-abi-contract.md)、[maca-onnx-converter-quantizer-precision](maca-onnx-converter-quantizer-precision.md)、[llmc-lightcompress-w8a8-quantization](../../../inference/shared/guides/llmc-lightcompress-w8a8-quantization.md)、[数值质量](../../../inference/shared/concepts/quantization/numerical-quality.md)。
