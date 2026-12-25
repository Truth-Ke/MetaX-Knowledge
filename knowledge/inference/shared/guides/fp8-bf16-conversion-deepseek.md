---
type: Guide
title: FP8(e4m3) → BF16 模型反量化：脚本机制、block scale_inv 与完整性门禁
description: FP8 safetensors 权重按 128×128 block scale_inv 反量化为 BF16 的脚本机制与运行契约：逐 shard 加载反量化、index 重写剔除 *_scale_inv、缺 scale_inv 静默保留 FP8 的风险、脚本不拷贝 config、config+index+分片三重完整性校验与重试/清理纪律。
tags:
- task.implementation
- task.migration
- topic.quantization
- topic.precision
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: fp8-skill-run
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/fp8-bf16-convert-run/SKILL.md#L80-L130
  role: primary
- key: fp8-ref-run
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/fp8-bf16-convert-run/references/fp8-convert-run.md#L17-L142
  role: constraint
- key: fp8-script-cast
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/fp8-bf16-convert-run/references/scripts/fp8_cast_bf16.py#L1-L79
  role: implementation
- key: fp8-script-kernel
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/fp8-bf16-convert-run/references/scripts/kernel.py#L13-L57
  role: implementation
- key: hf-convert-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/huggingface-fp8-bf16-model-conversion/SKILL.md#L10-L37
  role: primary
- key: hf-convert-contract
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/huggingface-fp8-bf16-model-conversion/references/conversion-contract.md#L1-L10
  role: constraint
aliases:
- FP8 to BF16 conversion
- fp8_cast_bf16.py
- FP8 模型反量化 BF16
- block scale_inv 反量化
- DeepSeek FP8 权重转换
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: script-dequant-mechanism
  kind: code
  section: 脚本机制：逐 shard 反量化与索引重写
  scope:
    platforms: any
  evidence:
  - fp8-script-cast
  - fp8-script-kernel
  locator: fp8_cast_bf16.py#L1-L79; kernel.py#L13-L57
  note: 脚本头注释标注源自 DeepSeek-V3 推理目录的 fp8_cast_bf16.py 与 kernel.py（注释内 URL 不作为 snapshot）。脚本仅依赖 torch/safetensors/tqdm/triton，无 MetaX 符号，不在任一硬件上实测。
- id: conversion-run-contract
  kind: doc
  section: 运行契约：依赖、执行与完整性门禁
  scope:
    platforms: any
  evidence:
  - fp8-skill-run
  - fp8-ref-run
  locator: fp8-bf16-convert-run/SKILL.md#L80-L130; references/fp8-convert-run.md#L17-L142
  note: 运行契约来自收编 skill 与命令级参考；其中依赖自检补入 torch、输出三重校验与重试清理为收编修正点，非源脚本自身行为。
- id: hf-metadata-contract
  kind: doc
  section: 替代契约：metadata 与输出目录约束
  scope:
    platforms: any
  evidence:
  - hf-convert-skill
  - hf-convert-contract
  locator: huggingface-fp8-bf16-model-conversion/SKILL.md#L10-L37; references/conversion-contract.md#L1-L10
  note: HuggingFace 侧转换契约要求重建 config.json、复制非权重 metadata 并清理预量化配置，与源脚本只写权重+index 的边界不同。
- id: scope-and-counters
  kind: doc
  section: 适用范围、反例与未决条件
  scope:
    platforms: any
  evidence:
  - fp8-ref-run
  - hf-convert-contract
  locator: references/fp8-convert-run.md#L82-L142; references/conversion-contract.md#L1-L10
  note: 风险与反例均来自源脚本逐行核对与契约文档；源仓无转换产物、耗时或精度对比。
gaps: []
---
> **直接结论**：`fp8_cast_bf16.py` 按 128×128 block 的 `*_scale_inv` 把 FP8(e4m3) safetensors 反量化为 BF16 并重写 index；缺 `scale_inv` 会静默保留 FP8，且脚本不复制 `config.json`，因此必须做 config/index/分片一致性校验。若先要判断模型格式或目录就绪，跳转 [model-format-detect-and-prep](model-format-detect-and-prep.md)；转换后要做 W8A8 量化，跳转 [llmc-lightcompress-w8a8-quantization](llmc-lightcompress-w8a8-quantization.md)；转换失败或预量化路由，跳转 [quantize-failure-triage](quantize-failure-triage.md)。

## 脚本机制：逐 shard 反量化与索引重写

源脚本 `fp8_cast_bf16.py` 是面向 FP8(e4m3) safetensors 的离线反量化工具，输入输出路径通过两个必填参数给出：`--input-fp8-hf-path` 与 `--output-bf16-hf-path`。核心流程如下（`fp8_cast_bf16.py#L1-L79`）：

1. `torch.set_default_dtype(torch.bfloat16)`，创建输出目录；先读取源 `model.safetensors.index.json` 的 `weight_map`，缺少该文件会在启动时直接失败（`fp8_cast_bf16.py:18-21`）。
2. 对源目录 `*.safetensors` 按文件名排序，逐文件 `load_file(..., device="cuda")` 载入；遍历张量时跳过所有以 `_scale_inv` 结尾的键。仅当 `weight.element_size() == 1` 时按 FP8 权重处理：查找同 shard 或 `weight_map` 指向分片中的 `f"{name}_scale_inv"`，调用 `weight_dequant(weight, scale_inv)`；其余张量原样写回。写出的分片沿用源文件名。
3. 全部分片写完后，才对**反量化成功**的权重名从 `weight_map` 中 `pop` 掉对应的 `{name}_scale_inv` 条目，最后写出 `model.safetensors.index.json`（`{"metadata": {}, "weight_map": ...}`）。
4. 内存管理只保留最近载入的 2 个文件：`if len(loaded_files) > 2: oldest_file = next(iter(loaded_files)); del loaded_files[oldest_file]; torch.cuda.empty_cache()`（`fp8_cast_bf16.py#L59-L63`）。注释写“2 most recently used”，但 `get_tensor()` 命中缓存时**不刷新 dict 插入顺序**，实际是 FIFO 淘汰而非 LRU——依赖“最近访问文件常驻”的假设不成立。
5. 转换过程逐 shard 把权重加载到 `device="cuda"`，会占用 GPU 显存；授权与资源计划必须显式考虑。

反量化 kernel 契约（`kernel.py#L13-L57`）：

- `weight_dequant(x, s, block_size=128)` 要求 `x` 与 `s` 均连续且为 2D；`y = torch.empty_like(x, dtype=torch.get_default_dtype())`，grid 为 `(cdiv(M,128), cdiv(N,128))`；Triton kernel 将 `x` 转 float32 后乘 `s[pid_m * n + pid_n]` 存为默认 dtype（即 BF16）。因此 `s` 是二维的**分块** scale，粒度是 128×128 block；脚本第 2 行注释写的是 “per-tensor scale_inv factors”，**注释与实现不一致**，引用 scale 语义时应以 kernel 的二维索引为准。
- 同文件的 `act_quant(x, block_size=128)` 用 `s = tl.max(tl.abs(x)) / 448.` 对每个 128 元素块求最大值并缩放，输出 `float8_e4m3fn`；`assert x.is_contiguous()` 且 `x.size(-1) % block_size == 0`。本卡转换路径实际只调用 `weight_dequant`，`act_quant`/`fp8_gemm` 是源文件附带的 FP8 量化/矩阵乘 kernel，未被转换脚本使用。

**关键反例（缺 scale_inv 静默保留 FP8）**：`get_tensor` 抛 `KeyError` 时，脚本只打印 `Warning: Missing scale_inv tensor for <name>, skipping conversion`，并执行 `new_state_dict[weight_name] = weight`，把仍是 FP8 的张量原样落盘且不报错。此类语义性残缺不会被“分片数一致 / index 可解析”发现，只能靠完整告警日志人工核对；若批量转换后直接送入下游量化或推理，可能得到错误权重或加载失败。

## 运行契约：依赖、执行与完整性门禁

`fp8-bf16-convert-run` 把上述脚本包装为容器内/远端长任务，命令级参考在 `references/fp8-convert-run.md`（收编修订点已在文中标注）：

- **前置预检**：确认容器 running 且 `docker exec` 可达（不可达区分瞬时失败与容器不存在）；源目录须存在且含 `model.safetensors.index.json` 与 `*.safetensors`，否则 `INPUT_MODEL_INVALID`（FATAL）。（`fp8-convert-run.md#L17-L30`）
- **依赖自检（提交前门禁）**：`torch`、`safetensors`、`tqdm`、`triton` 四项必须可导入。`torch` 缺失判 `PYTHON_ENV_BROKEN`（FATAL，换镜像或修容器）；其余三项缺失可经依赖安装补装并复验，补装失败区分网络不可达（FAIL，可重试）与包源/版本冲突（FATAL）。不得把 torch 缺失推迟到后台转换才暴露。（`fp8-convert-run.md#L32-L38`）
- **脚本注入**：`kernel.py` 与 `fp8_cast_bf16.py` 必须以 base64 内联注入到容器同一目录（默认 `/tmp`），并验证 `from kernel import weight_dequant` 可导入后才提交；否则属环境/注入问题，不得带病提交。（`fp8-convert-run.md#L40-L59`）
- **转换命令模板**：在 `/tmp` 下后台执行 `python fp8_cast_bf16.py --input-fp8-hf-path <SRC_MODEL_PATH> --output-bf16-hf-path <OUTPUT_PATH>`，日志/pid 写到容器 `/tmp`；外层超时 `28800000 ms`（8 小时），轮询/卡死/硬超时/退出码由统一长任务契约承载。卡死、OOM、超时或进程意外退出归 `LONG_JOB_ABNORMAL_TERMINAL`（NEEDS_AGENT），不自动重试。（`fp8-bf16-convert-run/SKILL.md#L110-L120`、`fp8-convert-run.md#L69-L89`）
- **输出完整性（成功必要条件）**：脚本只写权重与 index，不复制 `config.json`。正常终态后须先从源目录复制 `config.json`（源目录只读不改），再校验：`config_ok`（存在）、`index_ok`（存在且 JSON 可解析）、`weight_map` 声明的全部分片实测存在且非零字节、实测 `*.safetensors` 集合与声明集合一致（`missing` 与 `extra` 均为空）。任一项不满足 → `OUTPUT_INCOMPLETE`（FATAL），禁止报 `ready=true`。（`fp8-convert-run.md#L61-L124`）
- **重试与清理纪律**：只有 FAIL 轴错误可重试；重试硬性前置是旧转换任务已确认停止，且 `OUTPUT_PATH` 内半成品已显式清理（清理范围仅限该目录）或改用新目录。禁止双进程并发写同一输出目录，禁止未确认旧任务停止就重复提交。历次 attempt 的转换/错误日志按编号保留不覆盖。（`fp8-bf16-convert-run/SKILL.md#L119-L130`、`fp8-convert-run.md#L126-L132`）

## 替代契约：metadata 与输出目录约束

同一批源仓还给出更严格的 HuggingFace 侧转换契约（`huggingface-fp8-bf16-model-conversion`），可与上述“脚本 + 手工补 config”路径对照：

- 输入门禁：`source_model_path`、`output_model_path`、`execution_target` 与隔离 GPU 授权必须实际提供；缺输入返回 `INVALID_INPUT`，已提供目标但缺运行依赖返回 `DEPENDENCY_MISSING`，列出 `missing_inputs` 后停止（`conversion=NOT_RUN`、`side_effects=[]`）；不得遍历宿主目录寻找模型或修复宿主运行时。（`conversion-contract.md#L1-L3`）
- 输出目录必须为**全新或已验证为空**且不与源目录重叠；仅读取源模型，禁止覆盖或删除预存内容（`OUTPUT_NOT_EMPTY`）。（`conversion-contract.md#L5-L8`）
- 逐 shard 反量化并生成新的 `model.safetensors.index.json`；复制非权重 metadata 时**重建 `config.json`**——移除原 FP8/BF8 预量化配置并设置 BF16 dtype；禁止把源 `.safetensors`/`.bin` 复制覆盖转换权重。成功至少要求：索引可解析、所有映射 shard 存在、`config.json` 不含原 FP8/BF8 量化配置、tokenizer 入口存在；任何部分产物必须标记失败，不得当作可交付模型。（`conversion-contract.md#L5-L10`）
- 错误码集合：`INVALID_INPUT`、`FORMAT_NOT_SUPPORTED`、`OUTPUT_NOT_EMPTY`、`DEPENDENCY_MISSING`、`CONVERSION_FAILED`、`METADATA_INCOMPLETE`；`retry_policy: none`，超时 8 小时。（`huggingface-fp8-bf16-model-conversion/SKILL.md#L10-L37`）

**与脚本路径的差异（不要混用判据）**：源脚本路径不写 `config.json`、也不清理 `quantization_config`；若直接把源 `config.json` 原样复制进输出目录，模型配置仍可能声明 FP8 预量化，与“输出是自足 BF16 目录”的目标冲突。按 HuggingFace 契约执行时必须重建/清洗 config 并确认 tokenizer 入口；按脚本路径执行时至少复制 config 并由人工确认预量化字段已处理。

## 适用范围、反例与未决条件

- **适用**：目标栈只接受 BF16/FP16、而源模型为受支持的 FP8/BF8 safetensors，且已有隔离 GPU 环境执行反量化。**不适用**：源模型已是 BF16/FP16（直接进入后续环节）、需要容器生命周期管理、或只需格式判定/模型目录就绪事实（分别见 [model-format-detect-and-prep](model-format-detect-and-prep.md) 与就绪检查契约）。
- **证据边界**：源仓无转换产物、耗时日志、精度/困惑度对比或 MetaX 设备实测；脚本注释中的来源 URL 只作溯源说明，未固定为 snapshot，也不能据此联网。上述证据边界不代表结论未经核对。
- **反例清单**：
  1. 把“index 文件存在”当成功——可能缺 config、分片计数不一致或存在零字节分片；必须三项一致性全过才可交给下游。
  2. 忽略缺 `scale_inv` 告警——输出目录里会混入未反量化的 FP8 张量，完整性校验看不出来。
  3. 把注释里的 per-tensor scale 当契约——kernel 实际按 128×128 二维 block 读 `s`。
  4. 重试前不终止旧进程、不清理输出目录——双进程并发写会产出混合态；反之，卸载/清理超出 `OUTPUT_PATH` 属越权。
  5. 未做依赖自检就提交——torch 缺失或脚本导入失败会被拖成长任务异常，难以区分镜像问题与转换失败。
- **未决条件**：不同精度/规模的 FP8 模型显存峰值与转换耗时未测；`act_quant` 的 448 缩放常数与 FP8 e4m3 最大可表示值有关，但脚本未解释来源；下游量化/推理对 block scale 的接受条件需另行验证。
- 相关卡：[llmc-lightcompress-w8a8-quantization](llmc-lightcompress-w8a8-quantization.md)、[quantize-failure-triage](quantize-failure-triage.md)、[数值质量](../concepts/quantization/numerical-quality.md)、[quant-runtime-compatibility](../concepts/quantization/quant-runtime-compatibility.md)。
