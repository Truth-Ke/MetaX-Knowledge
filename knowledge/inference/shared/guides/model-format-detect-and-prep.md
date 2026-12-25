---
type: Guide
title: 模型权重格式判定与准备：格式回退链、config/权重裁剪与 TP 复制语义
description: 模型进入量化/服务前的准备知识：两套 HF 格式检测规则（BF16/FP16/FP8/BF8/W8A8/AWQ/GPTQ）与三层回退链、模型目录就绪与 manifest 校验、裁剪 config 必须清零 num_nextn_predict_layers、权重裁剪精确 key 规则与 index 生成、vLLM 要求完整张量（TP 复制不预切分）与 config-copy 残留分片清理，以及 TP 整除四键与 vocab 只告警的区别。
tags:
- task.validation
- task.implementation
- topic.quantization
- topic.memory
- task.lookup
- topic.model_serving
- topic.tooling
- topic.model_architecture
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: hf-detect-rules
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/huggingface-model-quantization-format-detection/references/detection-rules.md#L1-L11
  role: constraint
- key: hf-detect-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/huggingface-model-quantization-format-detection/SKILL.md#L10-L43
  role: primary
- key: format-detect-ref
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/model-weight-format-detect/references/model-weight-format-detect.md#L28-L74
  role: constraint
- key: format-detect-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/model-weight-format-detect/SKILL.md#L77-L92
  role: primary
- key: clip-patch-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/model-config-clip-patch/SKILL.md#L66-L89
  role: primary
- key: clip-patch-ref
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/model-config-clip-patch/references/config-clip-patch.md#L5-L52
  role: constraint
- key: config-patch-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/model-config-patch/SKILL.md#L104-L119
  role: primary
- key: config-patch-ref
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/model-config-patch/references/config-patch.md#L11-L54
  role: constraint
- key: weight-clip-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/model-weight-clip/SKILL.md#L104-L121
  role: primary
- key: weight-clip-ref
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/model-weight-clip/references/clip-run.md#L20-L38
  role: constraint
- key: tpshard-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/model-weight-tpshard/SKILL.md#L104-L118
  role: primary
- key: tpshard-ref
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/model-weight-tpshard/references/tpshard-run.md#L7-L34
  role: constraint
- key: config-copy-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/model-config-copy/SKILL.md#L75-L110
  role: primary
- key: config-copy-ref
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/model-config-copy/references/config-copy.md#L11-L42
  role: constraint
- key: readiness-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/model-artifact-readiness-check/SKILL.md#L61-L89
  role: primary
- key: readiness-script
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/model-artifact-readiness-check/scripts/model_artifact_readiness.py#L28-L170
  role: implementation
- key: readiness-ref
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/model-artifact-readiness-check/references/artifact-readiness.md#L1-L41
  role: constraint
- key: clip-script-keys
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/model-weight-clip/scripts/clip_model.py#L23-L27
  role: implementation
- key: clip-script-logic
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/model-weight-clip/scripts/clip_model.py#L64-L152
  role: implementation
- key: patch-script
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/model-config-patch/scripts/patch_config.py#L26-L62
  role: implementation
- key: tpshard-script
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/model-weight-tpshard/scripts/split_model_by_tp.py#L7-L17
  role: implementation
aliases:
- 模型格式检测
- 权重格式判定
- model-weight-format-detect
- model-weight-clip
- model-config-clip-patch
- TP 复制分片
- tpshard
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: format-rules-hf
  kind: doc
  section: 格式判定：两套检测规则与证据冲突
  scope:
    platforms: any
  evidence:
  - hf-detect-rules
  - hf-detect-skill
  locator: huggingface-model-quantization-format-detection/references/detection-rules.md#L1-L11; SKILL.md#L10-L43
  note: 显式配置优先于 weight metadata 与文件名线索；文档只读、不读取权重内容、不在名称上猜测。
- id: format-fallback-chain
  kind: doc
  section: 格式判定：两套检测规则与证据冲突
  scope:
    platforms: any
  evidence:
  - format-detect-ref
  - format-detect-skill
  locator: model-weight-format-detect/references/model-weight-format-detect.md#L28-L74; SKILL.md#L77-L92
  note: L1 quantization_config → L2 dtype → L3 文件名模式的三层回退链、错误分级与 UNKNOWN_FORMAT NEEDS_USER 来自命令级参考。
- id: readiness-doc
  kind: doc
  section: 格式判定：两套检测规则与证据冲突
  scope:
    platforms: any
  evidence:
  - readiness-skill
  - readiness-ref
  locator: model-artifact-readiness-check/SKILL.md#L61-L89; references/artifact-readiness.md#L1-L41
  note: 远端只读 ls/du 的 path_ok/config_ok/weight_files/size_bytes 事实与 SRC_NOT_FOUND/CONFIG_MISSING/NO_SAFETENSORS。
- id: readiness-script-contract
  kind: code
  section: 格式判定：两套检测规则与证据冲突
  scope:
    platforms: any
  evidence:
  - readiness-script
  locator: model_artifact_readiness.py#L28-L170
  note: 本地脚本的 allowed_root 包含性、index 优先级、weight_map 校验、present/missing 与 extra_required_files 规则；与远端 skill 文档的域不同。
- id: clip-config-doc
  kind: doc
  section: 小模型构造：配置裁剪与权重裁剪
  scope:
    platforms: any
  evidence:
  - clip-patch-skill
  - clip-patch-ref
  locator: model-config-clip-patch/SKILL.md#L66-L89; references/config-clip-patch.md#L5-L52
  note: clip 模式设置 num_hidden_layers 并清零 num_nextn_predict_layers；备份前置、回读校验与错误码来自源文档。
- id: clip-config-code
  kind: code
  section: 小模型构造：配置裁剪与权重裁剪
  scope:
    platforms: any
  evidence:
  - patch-script
  locator: model-config-patch/scripts/patch_config.py#L26-L62
  note: apply_clip 深拷贝后设置 num_hidden_layers 与 num_nextn_predict_layers=0；TP 整除四键与 vocab 仅 warning 的逻辑。
- id: clip-weight-doc
  kind: doc
  section: 小模型构造：配置裁剪与权重裁剪
  scope:
    platforms: any
  evidence:
  - weight-clip-skill
  - weight-clip-ref
  locator: model-weight-clip/SKILL.md#L104-L121; references/clip-run.md#L20-L38
  note: 权重裁剪范围、异步执行与回归检查（禁止层号≥keep_layers）来自 skill/参考。
- id: clip-weight-code
  kind: code
  section: 小模型构造：配置裁剪与权重裁剪
  scope:
    platforms: any
  evidence:
  - clip-script-keys
  - clip-script-logic
  locator: model-weight-clip/scripts/clip_model.py#L23-L27; model-weight-clip/scripts/clip_model.py#L64-L152
  note: 顶层 key 精确集合、带尾点 layers.<i>. 匹配、贪心分片与 model-NNNNN-of-xxxxx 命名、parse_size 单位均来自脚本。
- id: tp-config-doc
  kind: doc
  section: TP 准备：整除性校验、复制模式与目录清理
  scope:
    platforms: any
  evidence:
  - config-patch-skill
  - config-patch-ref
  - tpshard-skill
  - tpshard-ref
  locator: model-config-patch/SKILL.md#L104-L119; references/config-patch.md#L11-L54; model-weight-tpshard/SKILL.md#L104-L118; references/tpshard-run.md#L7-L34
  note: 不在 config 里除以 TP、TP 整除四键/vocab warning 与复制模式依据（vLLM 0.26 文档口径、无 commit pin）。
- id: tp-script-code
  kind: code
  section: TP 准备：整除性校验、复制模式与目录清理
  scope:
    platforms: any
  evidence:
  - patch-script
  - tpshard-script
  locator: model-config-patch/scripts/patch_config.py#L26-L62; model-weight-tpshard/scripts/split_model_by_tp.py#L7-L17
  note: TP 整除四键与 vocab_size 软告警的脚本实现；复制模式理由与 --tp/--rank 仅兼容参数。
- id: config-copy-doc
  kind: doc
  section: TP 准备：整除性校验、复制模式与目录清理
  scope:
    platforms: any
  evidence:
  - config-copy-skill
  - config-copy-ref
  locator: model-config-copy/SKILL.md#L75-L110; references/config-copy.md#L11-L42
  note: 目标目录旧 *.safetensors 残留必须先清理，否则 vLLM 无 index 时 glob 全部加载导致 KeyError；复制文件清单来自参考。
- id: scope-and-counters
  kind: doc
  section: 适用范围、反例与未决条件
  scope:
    platforms: any
  evidence:
  - format-detect-skill
  - readiness-ref
  - weight-clip-skill
  - tpshard-ref
  locator: model-weight-format-detect/SKILL.md#L77-L92; model-artifact-readiness-check/references/artifact-readiness.md#L1-L41; model-weight-clip/SKILL.md#L104-L121; model-weight-tpshard/references/tpshard-run.md#L7-L34
  note: 两套检测器枚举差异、远端/本地就绪域差异与 retire/并存冲突来自源文对照。
gaps: []
---
> **直接结论**：先用配置/元数据/文件名三层证据判定模型格式与就绪性；两套检测器枚举不同、readiness 有远端与本地两域，不能混用。判定后要真正做 FP8→BF16 转换跳转 [fp8-bf16-conversion-deepseek](fp8-bf16-conversion-deepseek.md)，做 W8A8 量化跳转 [llmc-lightcompress-w8a8-quantization](llmc-lightcompress-w8a8-quantization.md)，量化失败分诊跳转 [quantize-failure-triage](quantize-failure-triage.md)。

## 格式判定：两套检测规则与证据冲突

源仓有两套并行的只读格式检测资产，**输出枚举与判定流程不同，不能混用结果**。

**检测器 A：`huggingface-model-quantization-format-detection`**（`references/detection-rules.md#L1-L11`、`SKILL.md#L10-L43`）：

- 优先级：**显式配置 > 权重 metadata > 文件名线索**；单一弱线索不能覆盖显式配置。
- 规则：`awq`/`gptq` 从 `quantization_config.quant_method` 等显式字段识别，返回 `UNSUPPORTED`；`w8a8`、`int8_w8a8` 或等价权重/激活配置 → `W8A8` + `DIRECT_TEST`；`fp8`/`bf8` 预量化权重 → 对应格式 + `CONVERSION_REQUIRED`；无量化配置且 dtype 为 BF16/FP16 → `DIRECT_QUANTIZATION`；`compression_config`、`quantization_config`、index metadata 互相冲突 → `EVIDENCE_CONFLICT`。
- 输出：`status`（`succeeded|failed|inconclusive`）、`format`（`BF16|FP16|FP8|BF8|W8A8|AWQ|GPTQ|UNKNOWN`）、`compatibility`（`DIRECT_QUANTIZATION|CONVERSION_REQUIRED|DIRECT_TEST|UNSUPPORTED|INCONCLUSIVE`）、`evidence`、`confidence`（high/medium/low）、`errors`；错误码 `INVALID_INPUT`、`MODEL_CONFIG_MISSING`、`EVIDENCE_CONFLICT`、`UNSUPPORTED_FORMAT`。
- 只读、不读取权重内容、不修改/移动/删除模型文件；evidence 必须给出字段路径或文件名及脱敏值摘要；证据不足或冲突返回 `INCONCLUSIVE`，**不得用模型名称猜测格式**。

**检测器 B：`model-weight-format-detect`**（`references/model-weight-format-detect.md#L28-L74`、`SKILL.md#L77-L92`）：

- 前置事实由 `model-artifact-readiness-check` 提供（`path_ok=true` 且 `config_ok=true` 才进入判定）；只执行 `cat config.json` 与 `ls` 文件名两类只读命令；不读权重内容、不 `du`、不递归其他目录。
- 三层回退链顺序固定 **L1 → L2 → L3**，逐层穷尽：
  - **L1 `quantization_config`**：块内任一字段值为 `"fp8"`（常见键 `quant_method`/`quant_type` 等）→ `fp8`；`fmt` 值为 `"e4m3"` 或 `"e5m2"` → `fp8`；其他明确表明权重以 FP8 存储的字段 → `fp8`。块存在但未命中上述标识时不得定性，继续 L2/L3；**禁止用 L2 dtype 覆盖量化模型**。
  - **L2 dtype**（仅当无 `quantization_config` 块时生效）：顶层 `torch_dtype`/`dtype` 为 `"bfloat16"` 或 `"bf16"` → `bf16`；其他 dtype（如 `"float16"`）在本版枚举外，不映射、不猜测，进入 L3。
  - **L3 文件名模式**（输入为 readiness 的 `weight_files`）：对 `*.safetensors` 文件名大小写不敏感匹配 `*fp8*`（含 `fp8_e4m3`/`fp8_e5m2` 变体）→ `fp8`；`*bf16*`/`*bfloat16*` → `bf16`；两类同时命中（冲突）→ `unknown` 并附冲突文件名样本。
- 三层均未命中或冲突 → `format=unknown`、`detection_layer=exhausted`、错误码 `UNKNOWN_FORMAT`（NEEDS_USER）：附三层原始证据（quantization_config 块原文或“无该键”、dtype 值、文件名样本）请求人工判定，禁猜测、禁默认值。
- 错误分级（取消旧版“任意非零退出即 FATAL”）：SSH 不可达 `REMOTE_UNREACHABLE`（FAIL 可重试）；`config.json` 存在但读失败（权限/IO/传输中断）`CONFIG_UNREADABLE`（FAIL 可重试）；文件不存在视为前置事实过期，复核路径后重跑 readiness（由其出 `CONFIG_MISSING`），本能力不自行判死。输出仅 `format/evidence/detection_layer`，不写 `.workflow_env`/不激活步骤（`DO_CONVERT` 归编排）。

**模型目录就绪检查（两套域）**：

- 远端 skill 文档（`model-artifact-readiness-check/SKILL.md#L61-L89`、`references/artifact-readiness.md#L1-L41`）：只读 `ls <src>/config.json`、`ls <src>/*.safetensors`、`du -sb <src>`；返回 `path_ok`、`config_ok`、`weight_files`、`size_bytes`；错误码 `SRC_NOT_FOUND`、`CONFIG_MISSING`、`NO_SAFETENSORS`；不得补文件或顺手清目录。
- 本地脚本 `model_artifact_readiness.py#L28-L170`（schema `ModelArtifactReadiness` v1，`path_domain: LOCAL_CONTROL`）：要求 `model_path` 位于 `allowed_root` 内（`ensure_within_root`，逃逸抛 `PATH_OUTSIDE_ALLOWED_ROOT`；该函数在脚本前部，本卡 source locator 从 L28 起覆盖 `load_weight_map` 之后逻辑）；`model_path` 非目录 → `MODEL_PATH_MISSING`；`config.json` 必须为普通文件且 size>0；index 优先 `model.safetensors.index.json`（`SAFETENSORS_SHARDED`）→ `pytorch_model.bin.index.json`（`PYTORCH_BIN_SHARDED`）；`weight_map` 必须为非空字典、每个 value 为非空字符串且 `resolve()` 后仍在模型目录内，否则 `MODEL_MANIFEST_INVALID`；无 index 时 `model.safetensors` → `SAFETENSORS_SINGLE`、`pytorch_model.bin` → `PYTORCH_BIN_SINGLE`，否则 `UNKNOWN`。
- 脚本还校验：`referenced_files` 中每个文件必须存在且非空（否则 `present/missing` 列表与 `MODEL_WEIGHTS_INCOMPLETE`）；`extra_required_files` 每项必须不逃出模型目录（否则 `PATH_OUTSIDE_ALLOWED_ROOT`）且存在非空（否则 `EXTRA_REQUIRED_FILES_MISSING`）；issue 码含 `MODEL_CONFIG_MISSING`、`UNSUPPORTED_WEIGHT_FORMAT`；`ready = config_readable and weight_format != UNKNOWN and not missing_files and not extra_missing`，`status` 为 `READY` 或 `NOT_READY`。

## 小模型构造：配置裁剪与权重裁剪

构造同构小模型必须**配置裁剪与权重裁剪配套**，否则加载阶段报错。

**配置裁剪（`model-config-clip-patch` / `model-config-patch`）**（`model-config-clip-patch/SKILL.md#L66-L89`、`references/config-clip-patch.md#L5-L52`、`model-config-patch/SKILL.md#L104-L119`、`references/config-patch.md#L11-L54`、`scripts/patch_config.py#L26-L62`）：

- clip 模式：`num_hidden_layers = keep_layers`（`keep_layers >= 1`，默认 4），并**必须**把 `num_nextn_predict_layers` 清零。原因：裁剪移除了 nextn/MTP 层（如 DeepSeek 的 `layers.61`，其自带 `embed_tokens`）；不同步清零时 vLLM 会按配置创建 MTP 权重并查找不存在的参数，报 `KeyError`。
- 修改前先备份为 `config.json.bak`（默认 true；幂等，重跑以“当前版本”为备份基准，不保留最初版本）；备份失败 `BACKUP_FAILED` 中止；复杂 Python 经 base64 内联远端执行；修改后回读确认仍是合法 JSON；错误码 `INVALID_KEEP_LAYERS`、`CONFIG_MISSING`/`CONFIG_NOT_FOUND`、`INVALID_JSON`、`BACKUP_FAILED`。
- `apply_clip` 在深拷贝上设置 `num_hidden_layers` 与 `num_nextn_predict_layers=0`，不修改原对象。

**权重裁剪（`model-weight-clip`）**（`model-weight-clip/SKILL.md#L104-L121`、`references/clip-run.md#L20-L38`、`scripts/clip_model.py#L23-L27`、`#L64-L152`）：

- 保留规则：任一层号 `i ∈ [0, keep_layers)` 命中 `layers.<i>.`（**带尾点**子串匹配，避免 `layers.3` 与 `layers.30` 前缀歧义）；以及**精确等于**顶层 `model.embed_tokens.weight`、`model.lm_head.weight`、`model.norm.weight`。绝不能对顶层 key 用子串匹配，否则 `model.layers.61.embed_tokens.weight` 这类 nextn/MTP 层 embed 会泄漏进裁剪产物，导致 vLLM 加载 `KeyError`（`LEAKED_LAYER_KEY` 回归检查会失败）。
- 分片：`parse_size` 支持 `KB/MB/GB/TB`（按 1e3/1e6/1e9/1e12 十进制换算）或纯字节数（支持浮点字符串），必须 > 0；`plan_shards` 按输入顺序贪心填满（当前分片追加会超过上限且非空时先落库再开新片；单个超大 tensor 独占一片）；分片名先为 `model-<idx:05d>-of-xxxxx.safetensors`，`finalize_shard_names` 把 `xxxxx` 替换为实际总数 `{shard_count:05d}`；输出 `model.safetensors.index.json`。
- 执行：大模型可能耗时数十分钟，必须异步启动 + 轮询，禁止长时间保持前台 SSH；`keep_layers>=1`、`max_shard_size` 默认 4GB；默认参数/错误码 `INVALID_KEEP_LAYERS`、`INVALID_SHARD_SIZE`、`NO_SAFETENSORS`、`SRC_NOT_FOUND`、`LEAKED_LAYER_KEY`。
- 边界：本 Skill 只保证自己的产物（分片 + index）；`config.json` 是否就位与包级完整性归编排/配置步骤；失败尝试与历史分片不得静默当成成功。

## TP 准备：整除性校验、复制模式与目录清理

**配置侧（`model-config-patch` tpshard/full 模式）**（`model-config-patch/SKILL.md#L104-L119`、`references/config-patch.md#L11-L54`、`scripts/patch_config.py#L26-L62`）：

- **不要在 config 里除以 `TP_SIZE`**：vLLM（含 `vllm_metax`）的 TP 切分在各并行层内部完成，config 保持源模型完整数值；在 config 中做除法会导致权重 shape 失配与运行时尺寸错误。
- 仅校验四个键能否被 TP 整除（仅当键存在）：`num_attention_heads`、`num_key_value_heads`、`intermediate_size`、`moe_intermediate_size`；任一 `value % tp != 0` → 硬失败 `TP_NOT_DIVISIBLE`（vLLM 加载失败）；`vocab_size % tp != 0` 只产生 `VOCAB_NOT_DIVISIBLE` 告警（vLLM 会按 TP 对 vocab padding，不硬失败，但分片脚本要求整除）。`tp < 1` → `INVALID_TP`。full 模式 = clip 修改 + tpshard 校验。

**权重侧（`model-weight-tpshard` 复制模式）**（`model-weight-tpshard/SKILL.md#L104-L118`、`references/tpshard-run.md#L7-L34`、`scripts/split_model_by_tp.py#L7-L17`）：

- `split_model_by_tp.py` 是**复制模式，不做张量切分**。依据（源文档称 vLLM 0.26 含 `vllm_metax`，文档级、无源码 commit pin）：`vocab_parallel_embedding.py` 无条件断言 `loaded_weight.shape[output_dim] == org_vocab_size`，预切分 vocab 在任何 TP 下都失败；`ColumnParallelLinear`/`RowParallelLinear` 仅在 `is_sharded_weight=True` 时接受预切分，而部署加载路径从不设置该标志；因此每个 rank 读取同一份完整权重目录，加载时按 `tp_rank * shard_size` 内部切分。
- `--tp`/`--rank` 仅为兼容调用方的信息性参数；校验 `tp >= 1`、`rank ∈ [0, tp)`（`INVALID_TP`/`INVALID_RANK`），源目录不存在 `SRC_NOT_FOUND`、无 safetensors `NO_SAFETENSORS`。
- 常见错误：误以为 TP 分片需要预切分张量（rank≥1 越界崩溃）；在 config 里除以 TP_SIZE；忘记提前暴露上游 TP 维度整除性。

**配置复制（`model-config-copy`）**（`model-config-copy/SKILL.md#L75-L110`、`references/config-copy.md#L11-L42`）：

- 目标目录残留检查（所有模式）：`ls <dst>/*.safetensors 2>/dev/null | wc -l`；若 >0，存在历史分片。**vLLM 在目录无 `model.safetensors.index.json` 时按 glob 加载全部 `*.safetensors`，残留旧分片会导致加载 `KeyError`**。源契约要求清理前必须与用户确认目标路径并取得授权，且只处理该具体目录；示例中的 `rm -rf <dst>` 是破坏性操作，不能直接照抄执行——应先确认路径确为本次目标、做好备份或改用全新空目录，再按授权流程清理并复验输出为 0。
- 复制内容：`config.json`、`tokenizer*.json`、`tokenizer_config.json`、`*.py`、`*.txt`、`*.jinja`、`generation_config.json`、`preprocessor_config.json`（可选文件缺失用 `|| true` 容忍）；最后 `ls <dst>/config.json` 校验；错误码 `SRC_NOT_FOUND`、`RESIDUAL_SHARDS`、`COPY_FAILED`、`VERIFY_FAILED`、`INVALID_MODE`。
- 远端高速盘上直接 `cp`，不要让大文件经本机中转；full 模式的中间 clip 产物目录是“仅权重”目录，不应放入 `config.json`。

## 适用范围、反例与未决条件

- **适用**：拿到陌生模型目录后判断能否直接量化/服务、决定是否先转换格式；为调试/冒烟/profiling 构造小模型；按 TP 部署前检查整除性与权重目录。**不适用**：真正执行模型转换/量化（另见 [fp8-bf16-conversion-deepseek](fp8-bf16-conversion-deepseek.md)、[llmc-lightcompress-w8a8-quantization](llmc-lightcompress-w8a8-quantization.md)）、性能评测。
- **源内冲突与措辞边界**：
  1. 检测器 A 与检测器 B 的格式/兼容性枚举不同（A 有 `W8A8/AWQ/GPTQ/DIRECT_TEST/UNSUPPORTED` 等；B 只输出 `fp8/bf16/unknown` 与 `detection_layer`），且 B 会对 `float16` 进入 L3 文件名层，A 把无量化配置的 BF16/FP16 直接判 `DIRECT_QUANTIZATION`；按任务选用并记录所用检测器。
  2. readiness 的远端 skill 文档使用 `ssh_remote_compat.sh <SERVER_NAME>`（远端域），脚本实现接受 `--allowed-root --model-path`（本地域、schema `LOCAL_CONTROL`）；两者不是同一运行域，不能把脚本输出当远端事实。
  3. `model-config-clip-patch/SKILL.md` 与 `model-weight-clip/SKILL.md` 提到 `model-config-copy`、`model-weight-tpshard` 已被 retire 并入 Workflow 内联步骤，但源仓仍保留两者独立 SKILL/脚本/参考；本卡按可读到的契约记录，不据此推断当前 Workflow 是否仍调用它们。
  4. vLLM 0.26 的 `org_vocab_size`/`is_sharded_weight` 断言仅来自文档描述，无对应源码 pin；不同 vLLM 版本可能需要复核。
- **反例清单**：
  1. 用模型名猜格式；量化块存在却用顶层 `dtype=bfloat16` 判成 bf16；判 `UNKNOWN_FORMAT` 时不附三层原始证据。
  2. 裁剪 config 漏清零 `num_nextn_predict_layers`；顶层 key 用子串匹配把 `model.layers.61.embed_tokens.weight` 带入产物。
  3. 把 `config.json` 就位当作权重裁剪 Skill 的成功条件；漏做 `LEAKED_LAYER_KEY` 回归检查。
  4. 在 config 中除以 TP_SIZE；把 `vocab_size` 不整除当硬失败而漏报真正不可整除的四个维度；预切分张量导致 vocab/线性层加载失败。
  5. 目标目录旧 `*.safetensors` 未清理就复制 config 或启动加载，导致 vLLM glob 到残留分片报 `KeyError`。
- **未决条件**：源仓无实际转换/裁剪产物或加载运行记录；`float16` 在检测器 B 中不在枚举内；权重格式冲突或元数据缺失时只能转人工。
- 相关卡：[fp8-bf16-conversion-deepseek](fp8-bf16-conversion-deepseek.md)、[llmc-lightcompress-w8a8-quantization](llmc-lightcompress-w8a8-quantization.md)、[quantize-failure-triage](quantize-failure-triage.md)、[weight-quantization](../concepts/quantization/weight-quantization.md)。
