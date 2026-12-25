---
type: Guide
title: 服务启动前显存容量与 TP 整除性预检：阈值、mx-smi 解析与受检维度
description: 部署前两道准入预检：vram-capacity-check 以权重文件字节优先（*.safetensors/*.bin/*.pt/*.pth 总和/1024^3），否则从模型名正则提取 params_b 并按 params_b*2.0*1.2 估算；mx-smi --show-memory 按 GPU 行切卡、只认 ^vram free/total/used（忽略 vis_vram/xtt）、free 优先否则 total-used；按前 min(tp,n) 卡最小可用显存与 sglang_mem_fraction 算预算，weight_ratio>1.0 FAIL、>=0.85 WARN、否则 PASS（PASS/WARN rc0，FAIL/NEEDS_AGENT rc2）；tensor-parallel-divisibility-check 对 num_attention_heads/num_key_value_heads/intermediate_size/moe_intermediate_size 不可整除硬失败（TP_NOT_DIVISIBLE），vocab_size 仅软告警（VOCAB_NOT_DIVISIBLE），缺失键跳过、不得把 config 除以 TP、多模态需先解包 text_config。来源为本地内部 workflow 文档/脚本清单，阈值为启发式而非硬件实测。
tags:
- task.validation
- task.lookup
- topic.memory
- topic.parallelism
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: vram-skill
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/vram-capacity-check/SKILL.md#L71-L155
- key: vram-ref
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/vram-capacity-check/references/vram-capacity-check.md#L1-L60
- key: vram-const
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/vram-capacity-check/scripts/run_vram_capacity_check.py#L27-L32
- key: vram-parse
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/vram-capacity-check/scripts/run_vram_capacity_check.py#L82-L85
- key: vram-decide
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/vram-capacity-check/scripts/run_vram_capacity_check.py#L146-L169
- key: tp-skill
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/tensor-parallel-divisibility-check/SKILL.md#L68-L86
- key: tp-ref
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/tensor-parallel-divisibility-check/references/tp-divisibility.md#L1-L40
- key: tp-code
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/tensor-parallel-divisibility-check/scripts/tp_divisibility.py#L13-L75
- key: manifest-obs
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
aliases:
- 显存容量预检查
- vram-capacity-check
- 权重显存估算
- 0.85 1.0 weight_ratio
- mx-smi --show-memory 解析
- TP 整除性
- VOCAB_NOT_DIVISIBLE
- TP_NOT_DIVISIBLE
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
claims:
- id: weight-estimate-thresholds
  kind: code
  section: 权重估算、阈值与退出码
  scope:
    platforms: any
  evidence:
  - vram-skill
  - vram-ref
  - vram-const
  - vram-decide
  locator: metax_atomic_skills/skills/vram-capacity-check/SKILL.md#L71-L155; metax_atomic_skills/skills/vram-capacity-check/references/vram-capacity-check.md#L1-L60; metax_atomic_skills/skills/vram-capacity-check/scripts/run_vram_capacity_check.py#L27-L32; metax_atomic_skills/skills/vram-capacity-check/scripts/run_vram_capacity_check.py#L146-L169
  note: 输入为环境变量 MODEL_ID、MODEL_DIR、SERVING_BACKEND（vllm/sglang）、TENSOR_PARALLEL_SIZE（正整数）、SGLANG_MEM_FRACTION（0~1，默认 1.0）。权重估算优先权重文件字节：rglob 累加 MODEL_DIR 下 *.safetensors/*.bin/*.pt/*.pth 的 st_size，weight_vram_gb=weight_bytes/1024^3，precision=weight_file_size；无权重文件时从 MODEL_ID + 目录名 (原文 MODEL_ID + " " + MODE_DIR.name) 正则 (?i)(\d+(?:\.\d+)?)\s*b 提取 params_b，weight_vram_gb=params_b*2.0*1.2（FP16×1.2 开销估算系数），precision=param_count_estimate；两者皆缺 CANNOT_ESTIMATE_MODEL_PARAMETERS（NEEDS_AGENT）。per_gpu_weight_gb=weight_vram_gb/tp；FAIL_RATIO=1.0、WARN_RATIO=0.85：weight_ratio>1.0 → FAIL/weight_estimate_exceeds_available_vram；>=0.85 → WARN/weight_estimate_near_available_vram；否则 PASS/weight_estimate_within_budget。PASS/WARN 退出码 0，FAIL/NEEDS_AGENT 退出码 2；NEEDS_AGENT 表示输入/环境不足以判定而非显存不够；只读评估，不改显存、不部署/探活/推理。权重估算与阈值是工作流启发式，不是硬件实测值或 vLLM/SGLang 源码行为。
- id: mx-smi-parse
  kind: code
  section: mx-smi 显存解析与预算口径
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vram-ref
  - vram-parse
  - vram-decide
  locator: metax_atomic_skills/skills/vram-capacity-check/references/vram-capacity-check.md#L24-L52; metax_atomic_skills/skills/vram-capacity-check/scripts/run_vram_capacity_check.py#L82-L85; metax_atomic_skills/skills/vram-capacity-check/scripts/run_vram_capacity_check.py#L146-L169
  note: parse_gpu_available 解析 mx-smi --show-memory 文本：命中 \bGPU[#\s:]*\d+\b 行作为 GPU 边界（flush 当前卡并开启新卡上下文）；用 ^vram free/total/used 前缀匹配 label <n> <unit>，单位 KiB/Kib/KB/MiB/Mib/MB/GiB/Gib/GB 折算 GiB（KiB/KB→/(1024^2)，MiB/MB→/1024，GiB/GB 原样）；每卡可用显存优先 vram free，否则仅当 total>used 用 vram total - vram used；只识别 vram 键，忽略 vis_vram/xtt；无法区分 GPU 时返回空列表（NEEDS_AGENT/cannot_parse_gpu_available_memory_from_mx_smi）。判定：gpu_count_for_tp=min(tp,len(gpu_available))，per_gpu_available_gb=min(gpu_available[:gpu_count_for_tp])（取前 tp 卡最低可用，保守）；预算仅当 serving_backend=="sglang" 且 0<sglang_mem_fraction<=1 时 budget=available*fraction，否则整卡 available；weight_ratio=per_gpu_weight_gb/budget（budget<=0 得 inf）。mx-smi 是 MetaX 工具，字段/输出形态按目标环境复核，不声明在任一 C5xx 机型上的实测。
- id: tp-divisibility
  kind: code
  section: TP 整除性四键与软告警
  scope:
    platforms: any
  evidence:
  - tp-skill
  - tp-ref
  - tp-code
  locator: metax_atomic_skills/skills/tensor-parallel-divisibility-check/SKILL.md#L68-L86; metax_atomic_skills/skills/tensor-parallel-divisibility-check/references/tp-divisibility.md#L1-L40; metax_atomic_skills/skills/tensor-parallel-divisibility-check/scripts/tp_divisibility.py#L13-L75
  note: 受检维度硬失败四键 num_attention_heads、num_key_value_heads、intermediate_size、moe_intermediate_size：键存在且为整数且 value % tp != 0 → hard_failures 元素 {"code":"TP_NOT_DIVISIBLE","key":...,"value":...,"tp":...} 且 passed=false；vocab_size 不可整除只产生 warnings 元素 {"code":"VOCAB_NOT_DIVISIBLE",...}、不影响 passed（vLLM 按 TP 对 vocab padding）；键缺失跳过且不出现在 checked_dimensions；四个受检键与 vocab_size 全部缺失 → SkillError INVALID_CONFIG；tp 为 bool/非 int/<1 → INVALID_TP；维度值非 int（含 bool）→ INVALID_CONFIG；纯只读不改 config。不得在 config 中除以 TP（vLLM 含 vllm_metax 的 TP 切分发生在各并行层内部，config 保持源完整数值）。多模态模型配置的维度键常嵌在 text_config、顶层缺失，调用方应先取 text_config 子对象再传入，本检查不做解包。输出 JSON 含 passed/hard_failures/warnings/checked_dimensions。
- id: scope-boundary
  kind: doc
  section: 证据与适用范围
  scope:
    platforms: any
  evidence:
  - manifest-obs
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
  note: 来源为本地只读工作区 metax_agent4kernel_all-master 的内部 workflow 文档/脚本；manifest.tsv 只记录相对路径、原字节 SHA256 与行数。阈值 0.85/1.0 与 params_b*2.0*1.2 是工作流启发式经验规则，不是硬件实测或保证；TP 整除性只做配置预检，不证明显存足够、模型可加载或性能；与运行时 KV 显存规划见 inference/shared/concepts/weight-memory/gpu-memory-planning 与 inference/shared/concepts/reliability-capacity/capacity-planning，TP 切分机制见 inference/shared/concepts/parallelism/tensor-parallelism，启动参数推导见 inference/shared/guides/vllm-serve-params-planning。
---
## 结论速览

- **先做两道预检再启动**：`vram-capacity-check` 优先按权重文件字节估算，否则才用模型名参数量 × 2.0 × 1.2 回退；`mx-smi` 解析只认 `^vram free/total/used`，取前 `tp` 张卡中最小可用显存算比例，`>1.0` FAIL、`>=0.85` WARN。
- **TP 整除性看四键**：`num_attention_heads`、`num_key_value_heads`、`intermediate_size`、`moe_intermediate_size` 不整除是硬失败，`vocab_size` 只软告警；缺失键跳过，多模态先解包 `text_config`，不要把 config 除以 TP。
- **预检不是运行保证**：阈值/系数是启发式而非实测；`FAIL`/`NEEDS_AGENT` 退出码 2 中 `NEEDS_AGENT` 表示输入不足而非显存不足，不能据此自动改 TP。
- **何时跳转**：要理解运行时 KV 预算与显存规划看 [GPU 显存规划](../concepts/weight-memory/gpu-memory-planning.md)；要推导启动参数与默认值看 [vLLM 服务参数推导](vllm-serve-params-planning.md) 与 [MetaX companion](../../vllm/guides/serve-params-proposal.md)。

## 权重估算、阈值与退出码

`vram-capacity-check` 在把模型权重加载到 GPU 之前预估权重显存，与 `mx-smi --show-memory` 解析出的可用显存比较，给出容量准入判定，避免因显存不足导致加载失败/推理 OOM。

- **输入**（均经环境变量传入）：

  | 变量 | 语义 | 缺省 |
  | --- | --- | --- |
  | `MODEL_ID` | 模型标识，用于正则提取参数量 | 空 |
  | `MODEL_DIR` | 权重目录，`rglob` 统计权重字节 | 空 |
  | `SERVING_BACKEND` | `vllm` / `sglang`；仅 `sglang` 走显存预算分数 | 空 |
  | `TENSOR_PARALLEL_SIZE` | 张量并行卡数（正整数） | 空（0） |
  | `SGLANG_MEM_FRACTION` | sglang 显存预算比例（0~1） | 1.0 |

- **权重估算（两条路径）**：
  1. **权重文件字节（首选）**：递归统计 `MODEL_DIR` 下 `*.safetensors / *.bin / *.pt / *.pth` 的 `st_size` 总和；`weight_vram_gb = weight_bytes / 1024^3`；`precision = weight_file_size`。
  2. **参数量回退**：目录无权重文件时，从 `MODEL_ID` 加目录名（参考文档写作 `MODEL_ID + " " + MODE_DIR.name`）用正则 `(?i)(\d+(?:\.\d+)?)\s*b` 提取 `params_b`；`weight_vram_gb = params_b * 2.0 * 1.2`（源码常量 `_PARAM_ESTIMATE_BYTES_PER_B = 2.0 * 1.2`，FP16 权重 × 1.2 估算开销系数）；`precision = param_count_estimate`。
  3. 两条路径都无法估算 → `CANNOT_ESTIMATE_MODEL_PARAMETERS`（`NEEDS_AGENT`）。
- **计算与阈值**：
  - `tensor_parallel_size` 必须为正整数，否则 `NEEDS_AGENT`（`invalid_tensor_parallel_size`；失败模式表写 `INVALID_TENSOR_PARALLEL_SIZE`）；
  - `per_gpu_weight_gb = weight_vram_gb / tp`；
  - `weight_ratio = per_gpu_weight_gb / per_gpu_budget_gb`（预算 ≤ 0 时为 `inf`）；
  - `weight_ratio > 1.0` → `FAIL / weight_estimate_exceeds_available_vram`；
  - `weight_ratio >= 0.85` → `WARN / weight_estimate_near_available_vram`；
  - 否则 → `PASS / weight_estimate_within_budget`。
- **退出码与状态语义**：`PASS`/`WARN` 退出码 0；`FAIL`/`NEEDS_AGENT` 退出码 2。`NEEDS_AGENT` 表示输入或环境不足以做出可信判定（tp 非法、无法估算、mx-smi 失败、无法解析），不是显存不足；`MX_SMI_SHOW_MEMORY_FAILED` 归为 `NEEDS_AGENT`。
- **只读边界**：只读评估，不做显存变更/释放/碎片整理，不部署、不探活、不推理；vLLM 场景按整卡可用显存，仅 sglang 场景按 `sglang_mem_fraction` 折算预算。阈值与系数是启发式，不是硬件实测。

运行示例：

```bash
MODEL_ID="Qwen/Qwen3-14B" \
MODEL_DIR="<MODEL_DIR>" \
SERVING_BACKEND="vllm" \
TENSOR_PARALLEL_SIZE="2" \
SGLANG_MEM_FRACTION="1.0" \
  python scripts/run_vram_capacity_check.py
```

**反例**：把 `NEEDS_AGENT` 当作显存不足并自动减小 TP；用 `weight_ratio > 1.0` 之外的阈值（0.85）判 FAIL；无权重文件时凭模型名猜参数量（正则无匹配应报 NEEDS_AGENT）。

## mx-smi 显存解析与预算口径

`parse_gpu_available(mem_text)` 解析 `mx-smi --show-memory` 文本，返回各 GPU 可用显存（GiB）列表：

- 逐行扫描：命中 `\bGPU[#\s:]*\d+\b` 的行视为 **GPU 边界**（flush 当前卡，开启新的卡上下文）。
- 用 `find_labeled_value` 匹配 `^vram free/total/used` 前缀，命中 `label <n> <unit>`；支持单位 `KiB/Kib/KB/MiB/Mib/MB/GiB/Gib/GB`，按 `to_gb` 折算 GiB：`KiB/KB → 数值 / 1024^2`，`MiB/MB → 数值 / 1024`，`GiB/GB` 及无匹配原样。
- **每卡可用显存优先级**：`vram free`；否则用 `vram total - vram used`（仅当 `total > used`）。
- **只识别 `vram` 键**，忽略 `vis_vram` 与 `xtt`；无法区分任意 GPU 时返回空列表（上层 `NEEDS_AGENT / cannot_parse_gpu_available_memory_from_mx_smi`）。

判定（`decide`）：

- `gpu_count_for_tp = min(tp, len(gpu_available))`；
- `per_gpu_available_gb = min(gpu_available[:gpu_count_for_tp])`（取前 `tp` 张卡中最低可用显存，保守）；
- 预算：`serving_backend == "sglang" and 0 < mem_fraction <= 1` 时 `per_gpu_budget_gb = per_gpu_available_gb * mem_fraction`，否则 `per_gpu_budget_gb = per_gpu_available_gb`；
- `per_gpu_weight_gb = weight_vram_gb / tp`；`weight_ratio = per_gpu_weight_gb / per_gpu_budget_gb`（预算 ≤ 0 → `inf`）；
- 阈值同前：`> 1.0` FAIL、`>= 0.85` WARN、否则 PASS。

**反例**：把 `vis_vram` 或 `xtt` 行当成可用显存；用 `total` 或 `free` 混算跨卡总和；忽略 `vram free` 直接 `total-used`；GPU 分段识别失败仍强行取第一张卡。

## TP 整除性四键与软告警

`tensor-parallel-divisibility-check` 对模型 config 与候选 TP 做纯逻辑整除性判定：

| 键 | 判定 | 语义 |
| --- | --- | --- |
| `num_attention_heads` | 必须被 TP 整除 | 注意力头切分 |
| `num_key_value_heads` | 必须被 TP 整除 | KV 头切分（GQA） |
| `intermediate_size` | 必须被 TP 整除 | FFN 中间维切分 |
| `moe_intermediate_size` | 必须被 TP 整除 | MoE 专家中间维切分 |
| `vocab_size` | 不可整除仅告警 | vLLM 按 TP 对 vocab padding，不硬失败 |

- **硬失败**：受检四键存在且 `value % tp != 0` → `hard_failures` 元素 `{"code": "TP_NOT_DIVISIBLE", "key": ..., "value": ..., "tp": ...}`，`passed=false`（vLLM 按并行层内部切分会加载失败）。
- **软告警**：`vocab_size % tp != 0` → `warnings` 元素 `{"code": "VOCAB_NOT_DIVISIBLE", ...}`，不影响 `passed`，如实上报供上层权衡。
- **缺失与错误**：受检键缺失时跳过，不出现在 `checked_dimensions`；四个受检键与 `vocab_size` 全部缺失 → `INVALID_CONFIG`；`tp` 为 bool/非整数/<1 → `INVALID_TP`；config 非对象或维度值非整数（含 bool）→ `INVALID_CONFIG`；判定纯只读，不修改输入 config。
- **禁止把 config 除以 TP**：vLLM（含 `vllm_metax`）的 TP 切分发生在各并行层内部，config 必须保持源模型完整数值；本检查只判定整除性，不执行数值修改。
- **多模态 config**：多模态模型的受检维度键常嵌在 `text_config` 内、顶层缺失；由编排层先取 `text_config` 子对象作为 config 传入，本检查不做解包（传入顶层原生 config 会命中 `INVALID_CONFIG`）。
- **输出结构**：

```json
{
  "passed": true,
  "hard_failures": [],
  "warnings": [{"code": "VOCAB_NOT_DIVISIBLE", "key": "vocab_size", "value": 129280, "tp": 8}],
  "checked_dimensions": {"num_attention_heads": 128, "num_key_value_heads": 128, "vocab_size": 129280}
}
```

**反例**：把 `vocab_size` 不可整除当硬失败；受检键缺失时误报失败；把 `hard_failures` 非空仍判 `passed=true`；直接用多模态原生 config 判定后误以为模型不支持任意 TP。

## 证据与适用范围

- 来源为本地只读工作区 `metax_agent4kernel_all-master` 的内部 workflow 文档与脚本；`sources/evidence/agent4kernel-serve/manifest.tsv` 只记录相对路径、原字节 SHA-256 与行数，不复制原文源码或大表。
- `SKILL.md`、`vram-capacity-check.md`、`tp-divisibility.md` 为内部流程规范（`doc`）；`run_vram_capacity_check.py`、`tp_divisibility.py` 为脚本实现事实（`code`）。
- 阈值 `0.85`/`1.0` 与 `params_b * 2.0 * 1.2` 是经验启发式，不是任何硬件的实测值或保证；`mx-smi --show-memory` 输出解析是 MetaX 工具口径，需按目标环境固件/版本复核；不声明具体模型在具体卡型上的可运行性或性能。
- 相关卡片：需要理解运行时显存规划与 KV 池边界时跳转到公开卡 [GPU 显存规划](../concepts/weight-memory/gpu-memory-planning.md)；需要评估并发/容量时跳转到[容量规划](../concepts/reliability-capacity/capacity-planning.md)；需要 TP 切分机制见[张量并行](../concepts/parallelism/tensor-parallelism.md)；需要推导 `gpu_memory_utilization` 与 TP/PP/DP 候选时跳转到[vLLM 服务参数推导](vllm-serve-params-planning.md)（MetaX 具体常量/单位规则见 [MetaX companion](../../vllm/guides/serve-params-proposal.md)）。
