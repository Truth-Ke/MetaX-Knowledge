---
type: Guide
title: vLLM 服务参数推导（通用）：gpu_memory_utilization 公式、TP/PP/DP 候选与 max_model_len 约束
description: vLLM serve 参数推导通用工作流规则：符号化 gpu_memory_utilization 公式（变量含义、floor 与上下限判定）、TP/PP/DP 候选约束、max_model_len margin/对齐口径、自然语言选组、最终 5 键与 SKIPPED 复验、脚本 exit 码与 result JSON 判读。MetaX 工作流默认常量、单位归一化、du/heads 输入与具体算例集中维护在 companion serve-params-proposal（本卡只做单向引用，避免双份漂移）；来源为本地源仓的内部 workflow 规范清单，公式是启动前启发式而非 vLLM 源码行为或实测。
tags:
- task.optimization
- task.validation
- topic.model_serving
- topic.memory
- topic.parallelism
- task.lookup
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: propose-skill
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/serve-params-propose/SKILL.md#L115-L133
- key: rules-formula
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/serve-params-propose/references/serve-params-rules.md#L5-L57
- key: rules-rest
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/serve-params-propose/references/serve-params-rules.md#L59-L132
- key: dataset-validate
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/benchmark-model-dataset-validate/references/model-dataset-validate.md#L60-L115
- key: tp-skill
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/tensor-parallel-divisibility-check/SKILL.md#L28-L40
- key: manifest-obs
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
aliases:
- vllm-serve-params-planning
- vLLM 服务参数推导
- gpu_memory_utilization 公式
- TP PP DP 候选
- max_model_len margin 与对齐
- serve_params.json 五键
- SKIPPED 复验
- exit 码 2 10 20 30 40
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: formula-and-constants
  kind: doc
  section: gpu_memory_utilization 符号化公式与判定
  scope:
    platforms: any
  evidence:
  - propose-skill
  - rules-formula
  locator: metax_atomic_skills/skills/serve-params-propose/SKILL.md#L115-L119; metax_atomic_skills/skills/serve-params-propose/references/serve-params-rules.md#L13-L36
  note: 符号化公式：adjusted_free_gb = free_basis_gb - runtime_overhead_gb - headroom_gb - cudagraph_headroom_gb；raw_utilization = adjusted_free_gb / total_memory_gb；safe_utilization = floor((raw_utilization + epsilon) / step) * step；selected = round(min(target_utilization, safe_utilization), 4)。free_basis_gb 取空闲卡中最小 free 值（保守基准），total_memory_gb = per_card_memory_gb 单卡物理总显存（非空闲显存、非多卡总和）；selected < minimum_utilization → NO_FEASIBLE_CANDIDATE（NEEDS_USER）；前置校验 total>0、free>0、开销>=0、0<target<=1、0<minimum<=1 否则 MISSING_INPUT。本卡只保留符号化结构与判定语义；MetaX 工作流默认数值（固定开销、step、target、minimum）与算例统一在 companion inference/vllm/guides/serve-params-proposal 维护，不在此重复，避免双份漂移。公式属启动前保守启发式，不是 vLLM 源码调度行为或实测；gpu_memory_utilization 最终作为 vLLM serve 参数写入候选与最终文件。
- id: units-and-overrides
  kind: doc
  section: 覆盖文件、单位输入与约束分工
  scope:
    platforms: any
  evidence:
  - propose-skill
  - rules-formula
  - rules-rest
  - dataset-validate
  locator: metax_atomic_skills/skills/serve-params-propose/SKILL.md#L116-L118; metax_atomic_skills/skills/serve-params-propose/references/serve-params-rules.md#L5-L11; metax_atomic_skills/skills/serve-params-propose/references/serve-params-rules.md#L59-L67; metax_atomic_skills/skills/benchmark-model-dataset-validate/references/model-dataset-validate.md#L60-L88
  note: 覆盖文件、单位输入与复制前校验属于同一工作流的输入边界：自动生成、用户覆盖与 SKIPPED 复验共享同一候选约束（见本卡 tp-pp-dp-candidates / selection-and-final-keys）；覆盖文件复制前后校验、显存单位归一化、MODEL_WEIGHT_SIZE_GB 的 du 字节换算、ATTENTION_HEADS 回退链及完整复制前双硬约束清单与 sha256 记录统一在 companion inference/vllm/guides/serve-params-proposal，本卡只做单向引用，不重复具体规则、清单与数值。
- id: tp-pp-dp-candidates
  kind: doc
  section: TP/PP/DP 候选生成与约束
  scope:
    platforms: any
  evidence:
  - rules-formula
  - tp-skill
  locator: metax_atomic_skills/skills/serve-params-propose/references/serve-params-rules.md#L38-L49; metax_atomic_skills/skills/tensor-parallel-divisibility-check/SKILL.md#L28-L40
  note: 记 G=idle_card_count（禁止用物理总卡数）、M=per_card_memory_gb、B=model_weight_size_gb、U=selected：usable_mem=M×U；need_mem=B×safety_factor；min_shard=ceil(need_mem/usable_mem)（单副本最少承载卡数）。TP 取 G 的正因子且 ATTENTION_HEADS % TP == 0；PP 取 G 的正因子且 PP<=max_pp（safety_factor 与 max_pp 的 MetaX 默认值见 companion）；每组合 shard=TP×PP 须 min_shard<=shard<=G；use_all_gpus=true 时 shard 必须整除 G，DP=G/shard、used_gpus=G；used_gpus>G 的组合不得生成；estimated_mem_per_gpu_gb=need_mem/shard（保留 2 位小数）；候选按推荐度排序并从 1 起编号 config_id，展示列至少 config_id、TP、PP、DP、gpu_memory_utilization、max_model_len、used_gpus、estimated_mem_per_gpu_gb、recommend_reason；任何 used_gpus>空闲卡数或 ATTENTION_HEADS%TP!=0 的组合既不得展示也不得写入最终 SERVE_PARAMS；无组合存活 → NO_FEASIBLE_CANDIDATE（NEEDS_USER，不降约束硬凑）。
- id: max-model-len
  kind: doc
  section: max_model_len 计算口径
  scope:
    platforms: any
  evidence:
  - rules-formula
  locator: metax_atomic_skills/skills/serve-params-propose/references/serve-params-rules.md#L51-L57
  note: 对 bench_params（非空 JSON list，元素为 object）逐组取 input_len=random_input_len（缺省回退 input_len）；output_len=random_output_len（缺省回退 output_len）；prefix_len=random_prefix_len 或 random-prefix-len（缺省 0）；input/output 两组别名都缺失 → MISSING_INPUT；max_context_len=max(各组 input_len+output_len+prefix_len)；margin=max(margin_min, ceil(max_context_len×margin_ratio))；max_model_len=ceil((max_context_len+margin)/alignment_unit)×alignment_unit（向上对齐）。该值写入每组候选与最终 SERVE_PARAMS：避免沿用过大模型默认 max_model_len 浪费 KV cache，同时覆盖本次压测最大 input/output 场景。MetaX 默认 margin_min、margin_ratio、alignment_unit 与完整算例集中在 companion inference/vllm/guides/serve-params-proposal，本卡不重复数值与算例。
- id: selection-and-final-keys
  kind: doc
  section: 选组、最终五键与 SKIPPED 复验
  scope:
    platforms: any
  evidence:
  - propose-skill
  - rules-rest
  locator: metax_atomic_skills/skills/serve-params-propose/SKILL.md#L117-L120; metax_atomic_skills/skills/serve-params-propose/references/serve-params-rules.md#L69-L85
  note: 候选展示后进入 NEEDS_USER；用户自然语言由 agent 先转换为 config id 集合（形如 {1,2,3}）再传选择脚本：示例 "1,4,7 组合"→{1,4,7}；"1-3"→{1,2,3}；"全部 PP=1 的"→读候选表提取 PP=1 的 config_id；无法唯一转换继续询问不猜测。最终 serve_params.json 每组只保留 tensor_parallel_size、pipeline_parallel_size、data_parallel_size、gpu_memory_utilization、max_model_len 5 键；config_id、recommend_reason、used_gpus、estimated_mem_per_gpu_gb、usable_mem_per_gpu_gb 等只在候选文件与 result JSON（否则会被压测 runner 误当 vLLM CLI 参数）。SKIPPED 复用须逐项复验 7 步：result JSON 存在且含 serve_params_arg/serve_param_set_count/serve_param_keys；serve_params.json 存在可读且与记录路径同一文件；非空 list 且每项非空 object；重算 serve_params.json sha256 与 serve_params_sha256 比对（user_override 另重算源文件 sha256 与 source_sha256 比对）；空闲卡数仍为正整数且每组 TP×PP×DP<=空闲卡数；ATTENTION_HEADS 正整数且每组 TP 整除（复用路径同用 tensor_parallel_divisibility_check）；SKIPPED 只复用校验，不重写 result JSON 与 serve_params.json；任一失败重新生成（不重试复验、不重写既有 result JSON）。
- id: exit-codes-and-result
  kind: doc
  section: 脚本 exit 码映射与 result JSON 判读
  scope:
    platforms: any
  evidence:
  - propose-skill
  - rules-rest
  locator: metax_atomic_skills/skills/serve-params-propose/SKILL.md#L121-L131; metax_atomic_skills/skills/serve-params-propose/references/serve-params-rules.md#L87-L132
  note: 每脚本独立 exit 码语义（禁止跨脚本裸码判读）：所有脚本 0=成功按 result JSON status 继续；1=未预期异常 SCRIPT_FAILED（瞬时可重试一次，连续失败升级 FATAL）；resolve_serve_params.py 2=NOT_CONFIGURED 无用户覆盖转自动生成；resolve_serve_params.py 10=USER_PARAMS_INVALID 复制前拦截为 USER_PARAMS_FORBIDDEN/USER_PARAMS_OUT_OF_BOUNDS（NEEDS_USER）；select_gpu_memory_utilization.py 20=UTILIZATION_BELOW_MINIMUM（selected 低于 minimum_utilization）→ NO_FEASIBLE_CANDIDATE；get_parallel_config.py 30=NO_FEASIBLE_CANDIDATE → 同状态；select_serve_params.py 40=INVALID_SELECTION → NEEDS_USER 重新询问。exit 码必须绑定脚本身份查表，表外非零一律 SCRIPT_FAILED；result JSON 的 status 为权威交叉验证，与查表矛盾按更严重一侧处置并留痕；失败已写 result JSON 保留不覆盖，脚本异常未写只记错误日志不得补写；成功 result JSON 字段含 status、source_type、source_serve_params、source_sha256（覆盖时）、serve_params_arg、serve_params_candidates_arg、selection_expression、selected_config_ids、serve_param_set_count、serve_param_keys、inputs、serve_params_sha256、parallel_configs、selected_parallel_configs；agent 不在成功后重写同一 result JSON。产物只落本地 output_dir，不写远端，不把 serve params JSON 全文写入 env 或日志。
- id: scope-boundary
  kind: doc
  section: 证据与适用范围
  scope:
    platforms: any
  evidence:
  - manifest-obs
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
  note: 来源为本地源仓 metax_agent4kernel_all-master 的内部 workflow 规范 doc（本卡所引来源仅含规范文档，未收录上游实现脚本；本卡 claim 均为 doc，不写成代码实现或实测）；manifest.tsv 只记录相对路径、原字节 SHA256 与行数。本卡只保留符号化公式结构、候选约束、选组/复验与 exit 码流程；具体默认数值、单位归一化、du/heads 输入、复制前清单与算例统一在 companion inference/vllm/guides/serve-params-proposal 维护（单向引用，避免双份漂移）。公式与常量是 MetaX 工作流启动前保守启发式，不是 vLLM 源码行为，也不是 SGLang mem_fraction_static；不声明任何卡型实测性能或支持；与 gpu-memory-planning/kv-budget/capacity-planning 区分并互链。
---
## 结论速览

- **本卡只讲通用流程**：`gpu_memory_utilization` 按符号化公式向下取整并受上下限约束；TP/PP/DP 候选必须满足空闲卡数与 attention heads 整除；`max_model_len` 覆盖最大上下文并向上对齐。MetaX 默认常量、单位归一化与算例统一在 [MetaX companion](../../vllm/guides/serve-params-proposal.md)，本卡不复制数值。
- **最终产物只留 5 个键**：`tensor_parallel_size/pipeline_parallel_size/data_parallel_size/gpu_memory_utilization/max_model_len`；候选展示字段只留在候选文件与 result JSON，避免被压测 runner 当成 vLLM CLI 参数。
- **复用前复验**：SKIPPED 必须逐项重算 sha256、核对空闲卡与 TP 整除；脚本 exit 码按脚本身份查表并与 result JSON 交叉验证，禁止裸码套用。
- **何时跳转**：查 MetaX 具体数值/复制前硬约束跳 companion；查 KV/显存预算与运行时机制跳[GPU 显存规划](../concepts/weight-memory/gpu-memory-planning.md)；只做部署前容量预检跳[显存与 TP 预检](serving-vram-tp-precheck.md)。

## gpu_memory_utilization 符号化公式与判定

```text
adjusted_free_gb = free_basis_gb - runtime_overhead_gb - headroom_gb - cudagraph_headroom_gb
raw_utilization  = adjusted_free_gb / total_memory_gb
safe_utilization = floor((raw_utilization + epsilon) / step) * step
selected         = round(min(target_utilization, safe_utilization), 4)
```

- `free_basis_gb` 取空闲卡中 free memory 最小那张卡（保守基准）；`total_memory_gb` = `per_card_memory_gb`（**单卡物理总显存**，不是空闲显存、不是多卡总和）。
- `step` 向下 floor（只降不升，含容差 `epsilon`）；`target_utilization` 只截断不上调；`selected < minimum_utilization` → 无可行利用率，按 `NO_FEASIBLE_CANDIDATE`（`NEEDS_USER`）处置。
- 前置校验：`total > 0`、`free > 0`、各开销项 `>= 0`、`0 < target <= 1`、`0 < minimum <= 1`，任一违反 → `MISSING_INPUT`。
- 公式来自内部 workflow 规范（`doc`），是启动前为运行时/CUDA graph 留余量的保守启发式：**不是 vLLM 源码行为，也不是 SGLang `mem_fraction_static`，更不是硬件实测**。
- **默认值与算例的去向**：MetaX 工作流使用的固定开销、`step`、上下限坐标及算术算例只在 [MetaX 服务参数推导 companion](../../vllm/guides/serve-params-proposal.md) 维护；换到其他工作流时替换这些参数即可，本卡不复制具体数值，避免两卡漂移。

**反例**：分母用空闲显存；把 `target_utilization` 当起点上调；`selected < minimum_utilization` 时仍输出候选；把该利用率当作运行时实测 KV 池比例。

## 覆盖文件、单位输入与约束分工

- **约束由候选生成节定义**：自动生成、用户覆盖与 SKIPPED 复验都必须满足下节 TP/PP/DP 候选约束（空闲卡数、TP 整除等）；本卡不再另列一份重复的“双硬约束”清单。
- **覆盖文件与单位输入统一引用 companion**：用户覆盖文件只读 `user-inputs/serve_params.json`（模板永不参与执行）；结构校验、禁用/不支持参数、复制前拦截与 `source_sha256`/`serve_params_sha256` 记录，以及显存单位归一化阈值、`MODEL_WEIGHT_SIZE_GB` 的字节→GiB 换算、`ATTENTION_HEADS` 回退链和失败码，全部由 [MetaX companion](../../vllm/guides/serve-params-proposal.md) 维护（单向引用）。本卡接收的是已归一化并校验的 `M`/`B`/`ATTENTION_HEADS`，避免两卡双份维护导致漂移。

**反例**：先复制后复验；在覆盖文件里静默删除不支持的参数；把单位换算、默认阈值或复制前清单在本卡另抄一份导致与 companion 漂移；覆盖组合用物理总卡数而非空闲卡数做上界。

## TP/PP/DP 候选生成与约束

记 `G = idle_card_count`（空闲卡数，**禁止用物理总卡数**）、`M = per_card_memory_gb`、`B = model_weight_size_gb`、`U = selected`：

1. `usable_mem = M × U`；`need_mem = B × safety_factor`；`min_shard = ceil(need_mem / usable_mem)`（单模型副本最少承载卡数）。
2. `TP` 取 `G` 的正因子，且 `ATTENTION_HEADS % TP == 0`（整除判定消费 `tensor_parallel_divisibility_check`）。
3. `PP` 取 `G` 的正因子，且 `PP <= max_pp`（`safety_factor` 与 `max_pp` 的 MetaX 默认值见 companion）。
4. 每组合 `shard = TP × PP` 须满足 `min_shard <= shard <= G`；`use_all_gpus=true` 时 `shard` 必须整除 `G`，`DP = G / shard`、`used_gpus = G`。
5. `used_gpus > G` 的组合不得生成；`estimated_mem_per_gpu_gb = need_mem / shard`（保留 2 位小数）。
6. 候选按推荐度排序后从 1 起编号 `config_id`；展示列至少：`config_id`、`TP`、`PP`、`DP`、`gpu_memory_utilization`、`max_model_len`、`used_gpus`、`estimated_mem_per_gpu_gb`、`recommend_reason`。
7. **展示与写入双禁**：任何 `used_gpus > 空闲卡数` 或 `ATTENTION_HEADS % TP != 0` 的组合，不得展示给用户，也不得写入最终 `SERVE_PARAMS`。
8. 无任何组合存活 → `NO_FEASIBLE_CANDIDATE`（`NEEDS_USER`），不降约束硬凑。

**反例**：用物理卡数（含占用中卡）当 G；忽略 `min_shard` 只按 G 因子枚举；`use_all_gpus=true` 时允许不整除的 DP；把被禁止组合留在候选表里让用户选择。

## max_model_len 计算口径

- 对 `bench_params`（非空 JSON list，元素为 object）逐组取：
  - `input_len = random_input_len`（缺失回退 `input_len`）；
  - `output_len = random_output_len`（缺失回退 `output_len`）；
  - `prefix_len = random_prefix_len` 或 `random-prefix-len`（均可缺失，取 0）。
  - 斜杠表示字段别名回退而非除法；input/output 两组别名都缺失 → `MISSING_INPUT`。
- `max_context_len = max(各组 input_len + output_len + prefix_len)`；
- `margin = max(margin_min, ceil(max_context_len × margin_ratio))`；
- `max_model_len = ceil((max_context_len + margin) / alignment_unit) × alignment_unit`（向上对齐）。
- 该值写入每组候选与最终 `SERVE_PARAMS`：避免沿用过大模型默认 `max_model_len` 浪费 KV cache，同时覆盖本次压测最大 input/output 场景；MetaX 默认 `margin_min`/`margin_ratio`/`alignment_unit` 与算例见 [companion](../../vllm/guides/serve-params-proposal.md)。

**反例**：对 `max_context_len` 直接加固定 margin 而不是取 max(margin_min, 比例 margin)；不做对齐；忽略 prefix；用旧版默认 `max_model_len` 导致 KV cache 浪费。

## 选组、最终五键与 SKIPPED 复验

- **自然语言选组**：候选展示后进入 `NEEDS_USER` 中断；agent 先把用户自然语言转换为 config id 集合（形如 `{1,2,3}`）再传选择脚本：
  - `"1,4,7 组合"` → `{1,4,7}`；
  - `"1-3"` → `{1,2,3}`；
  - `"全部 PP=1 的"` → 读候选表提取 `PP=1` 的 `config_id`；
  - 无法唯一转换 → 继续询问，不猜测、不替用户默认选"全部"。
- **最终 `serve_params.json` 仅 5 键**：每组只保留 `tensor_parallel_size`、`pipeline_parallel_size`、`data_parallel_size`、`gpu_memory_utilization`、`max_model_len`；`config_id`、`recommend_reason`、`used_gpus`、`estimated_mem_per_gpu_gb`、`usable_mem_per_gpu_gb` 等展示字段只保留在候选文件与 result JSON（写入最终文件会被压测 runner 误当 vLLM CLI 参数）。写入后计算 `serve_params_sha256` 记入 result JSON。
- **SKIPPED 复用复验 7 步**（全过 → SKIPPED；任一失败 → 重新生成，不重试复验、不重写既有 result JSON）：
  1. result JSON 存在且至少含 `serve_params_arg`、`serve_param_set_count`、`serve_param_keys`；
  2. `serve_params_arg` 指向的 `serve_params.json` 存在可读，与记录的 `SERVE_PARAMS` 路径同一文件；
  3. `serve_params.json` 为非空 JSON list 且每元素非空 object；
  4. 重算 `serve_params.json` 的 sha256 与 result JSON `serve_params_sha256` 比对；`source_type=user_override` 时另重算用户源文件 sha256 与 `source_sha256` 比对；不一致 → 复验失败；
  5. 空闲卡数仍为正整数，且每组 `TP×PP×DP <= 空闲卡数`；
  6. `ATTENTION_HEADS` 仍为正整数，且每组 `TP` 整除 `ATTENTION_HEADS`（复用路径同用 `tensor_parallel_divisibility_check`）；
  7. SKIPPED 只复用并校验既有文件，不重写 result JSON 与 `serve_params.json`。

**反例**：把展示字段写进最终 `serve_params.json`；SKIPPED 只看"文件仍可用"不重算 sha256/不复查 TP 整除；模糊语句直接传给选组脚本。

## 脚本 exit 码映射与 result JSON 判读

| 脚本 | exit 码 | 语义 | skill 动作 |
| --- | --- | --- | --- |
| 全部 | 0 | 成功，各脚本产物已写入 | 按 result JSON status 继续 |
| 全部 | 1 | 未预期异常（崩溃/IO/JSON 写入失败） | `SCRIPT_FAILED`（瞬时可重试一次，连续失败升级 `FATAL`） |
| `resolve_serve_params.py` | 2 | `NOT_CONFIGURED`：无用户覆盖文件 | 转自动生成路径 |
| `resolve_serve_params.py` | 10 | `USER_PARAMS_INVALID`：用户文件结构/禁参/越界校验未过 | 复制前拦截 → `USER_PARAMS_FORBIDDEN` / `USER_PARAMS_OUT_OF_BOUNDS`（`NEEDS_USER`） |
| `select_gpu_memory_utilization.py` | 20 | `UTILIZATION_BELOW_MINIMUM`：`selected < minimum_utilization` | `NO_FEASIBLE_CANDIDATE`（`NEEDS_USER`） |
| `get_parallel_config.py` | 30 | `NO_FEASIBLE_CANDIDATE`：无满足显存与 TP 整除约束的组合 | `NO_FEASIBLE_CANDIDATE`（`NEEDS_USER`） |
| `select_serve_params.py` | 40 | `INVALID_SELECTION`：selection set 非法/无法匹配候选 | `INVALID_SELECTION`（`NEEDS_USER`，重新询问） |

- **判读规则**：exit 码必须绑定脚本身份查表（源实现 exit 2 在多个脚本重载，禁止裸码跨脚本判读）；表外非零码一律按 `SCRIPT_FAILED` 处置；result JSON 的 `status` 是权威交叉验证，与查表结果矛盾时按更严重一侧处置并留痕；脚本失败已写入的 result JSON 保留不覆盖；脚本异常退出未写 result JSON 时只记错误日志，不得补写成功或失败 result JSON；agent 不在脚本成功后重写同一 result JSON。
- **成功 result JSON 结构**：`status`、`source_type`（`generated`/`user_override`）、`source_serve_params`、`source_sha256`（覆盖时）、`serve_params_arg`、`serve_params_candidates_arg`、`selection_expression`、`selected_config_ids`、`serve_param_set_count`、`serve_param_keys`、`inputs`（`gpus`、`per_card_memory_gb`、`model_size_gb`、`attention_heads`、`gpu_memory_utilization`、`max_model_len` 及 margin/ratio/align/safety_factor/max_pp 等口径参数）、`serve_params_sha256`、`parallel_configs`、`selected_parallel_configs`。
- **产物边界**：只落本地 `output_dir`，不写远端；不把 serve params JSON 全文写入 env 或日志；超时只计本地计算耗时，不计 `NEEDS_USER` 等待时长。

**反例**：看到 exit 2 就一律当"未配置"（可能是别的脚本重载）；result JSON 写 `status=SUCCESS` 但 exit 码表外非零仍继续；失败后覆盖/补写 result JSON；把选区结果中的 config id 集合直接当文件名。

## 证据与适用范围

- 来源为本地源仓 `metax_agent4kernel_all-master` 的内部 workflow 规范文档；`sources/evidence/agent4kernel-serve/manifest.tsv` 只记录相对路径、原字节 SHA-256 与行数，不复制原文源码或大表。本卡所引来源仅含规范文档，未收录上游实现脚本；本卡所有 claim 为 `doc`，不得标注为代码实现或实测。
- 本卡只保留符号化公式与流程；MetaX 默认常量、单位归一化、du/heads 输入、复制前清单与算例统一在 [MetaX 服务参数推导 companion](../../vllm/guides/serve-params-proposal.md) 维护（本卡单向引用，不双份维护数值）；这些规则是启动前保守启发式，不是 vLLM 源码调度行为，也不是 SGLang `mem_fraction_static`；不能推断运行时实际 KV 池大小或性能。
- 需要对照显存预算/运行时 KV 池概念时跳转到公开卡[GPU 显存规划](../concepts/weight-memory/gpu-memory-planning.md)与[容量规划](../concepts/reliability-capacity/capacity-planning.md)；需要 SGLang KV 池估算时跳转到 [KV 预算](../../sglang/guides/kv-capacity/kv-budget.md)；需要先做权重显存/TP 整除预检时跳转到[显存与 TP 预检](serving-vram-tp-precheck.md)。
