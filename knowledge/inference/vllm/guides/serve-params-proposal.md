---
type: Guide
title: vLLM-MetaX 服务参数推导 companion：mx-smi 空闲显存输入、保守常量与复制前硬约束
description: MetaX/MACA 工作流中 vLLM serve 参数推导的专属输入与约束：mx-smi 空闲卡最小 free 显存减 runtime_overhead 5.0 GB、headroom 0.5 GB、cudagraph_headroom 2.0 GB 后除以单卡物理总显存，floor 到 0.05、截断上限 0.95、低于 0.70 判废；显存输入归一化（带 MiB/MB ÷1024，裸值 >1024 按 MiB 折 GB，≤1024 按 GB）；MODEL_WEIGHT_SIZE_GB 用 du -sb 字节向上取整 GiB，ATTENTION_HEADS 按 config 键回退链提取；用户覆盖文件复制前双硬约束（TP×PP×DP≤空闲卡数、TP 整除 ATTENTION_HEADS）并记录 source_sha256/serve_params_sha256；另含 TP/PP/DP 默认值（safety_factor=1.2、max_pp=4）与 max_model_len margin/对齐默认值（margin=max(128, ceil(max_context_len×0.05))，向上对齐 128）及 4352 算例。来源为本地源仓的内部 workflow 规范清单，是启动前启发式而非 vLLM 源码行为或硬件实测；platforms 标 c500/c550/c600u 是栈可移植分类，非逐 SKU 验证。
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
- serve-params-proposal
- vLLM-MetaX 服务参数
- 保守 gpu_memory_utilization
- mx-smi 空闲显存 5.0 0.5 2.0
- 0.95 0.70 floor 0.05
- 1024 MiB GB 阈值
- 复制前双硬约束
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: constants-and-formula
  kind: doc
  section: MetaX 保守利用率常量与公式
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - propose-skill
  - rules-formula
  locator: metax_atomic_skills/skills/serve-params-propose/SKILL.md#L115-L119; metax_atomic_skills/skills/serve-params-propose/references/serve-params-rules.md#L13-L36
  note: 公式 adjusted_free_gb = mx_smi_free_gb - runtime_overhead_gb(5.0) - headroom_gb(0.5) - cudagraph_headroom_gb(2.0)；raw_utilization = adjusted_free_gb / total_memory_gb；safe_utilization = floor((raw_utilization + 1e-12)/step(0.05))*step；selected = round(min(target_utilization(0.95), safe_utilization), 4)。分母 total_memory_gb = per_card_memory_gb（单卡物理总显存），不是空闲显存也不是多卡总和；分子基数是空闲卡中 free memory 最小那张卡的实测值（来自 remote-host-gpu-readiness 的 mx-smi 事实，本 skill 不自行远端探测）。前置校验 total>0、free>0、各开销项>=0、0<target<=1、0<minimum<=1，任一违反 MISSING_INPUT；selected<0.70（minimum）→ 无可行利用率按 NO_FEASIBLE_CANDIDATE（NEEDS_USER）处置。决策留痕字段：mx_smi_free_gb、runtime_overhead_gb、headroom_gb、cudagraph_headroom_gb、adjusted_free_gb、raw_utilization、safe_utilization、target_utilization、step、minimum、selected。这是 MetaX 工作流启动前保守启发式 doc 规范，不是 vLLM 源码行为，也不是 SGLang mem_fraction_static。
- id: parallel-and-context-defaults
  kind: doc
  section: TP/PP/DP 与 max_model_len 的 MetaX 默认值
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - rules-formula
  locator: metax_atomic_skills/skills/serve-params-propose/references/serve-params-rules.md#L38-L57
  note: MetaX 工作流默认值：safety_factor=1.2（need_mem=B×1.2）；max_pp=4；max_model_len 的 margin=max(128, ceil(max_context_len×0.05))，并按 128 向上对齐：max_model_len=ceil((max_context_len+margin)/128)×128。算例（算术演示，非卡型实测）：input=3072、output=1024、prefix=0 → max_context_len=4096；margin=max(128, ceil(204.8)=205)=205；4096+205=4301；ceil(4301/128)=34 → max_model_len=4352。候选生成/合并算法见 inference/shared/guides/vllm-serve-params-planning，本卡只维护 MetaX 默认值与算例，供 generic 卡单向引用。
- id: mx-smi-input-and-units
  kind: doc
  section: mx-smi 空闲显存输入与 1024 单位阈值
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - propose-skill
  - rules-formula
  - dataset-validate
  - tp-skill
  locator: metax_atomic_skills/skills/serve-params-propose/SKILL.md#L116-L131; metax_atomic_skills/skills/serve-params-propose/references/serve-params-rules.md#L5-L11; metax_atomic_skills/skills/benchmark-model-dataset-validate/references/model-dataset-validate.md#L60-L88; metax_atomic_skills/skills/tensor-parallel-divisibility-check/SKILL.md#L28-L40
  note: 显存值（per_card_memory_gb、per_card_free_memory_gb）必须归一化为 GB 纯数字：带后缀 MiB/MB → 数值÷1024；GB/GiB → 原数值；其他后缀归一化失败 MISSING_INPUT；裸数值 >1024 一律按 MiB 解释并 ÷1024（如 65536→64），<=1024 按 GB 解释（1024 本身按 GB）；1024 是精确判定边界；env/记录最终值保持 GB 纯数字（如 PER_CARD_MEMORY=64）。卡数 G=idle_card_count（空闲卡数），禁止用物理总卡数。MODEL_WEIGHT_SIZE_GB 在远端 du -sb '<MODEL_PATH>' 采集，禁用 2>/dev/null 吞错误；退出码非 0/输出空/首列非正整数 → SIZE_COLLECTION_FAILED（NEEDS_AGENT）；GiB 向上取整 (bytes+1073741824-1)/1073741824（例 230209001724 bytes → 215），不得写 MiB。ATTENTION_HEADS 从远端 <MODEL_PATH>/config.json 按 num_attention_heads→n_head→num_heads→n_heads 回退链取第一个存在且为真的键并校验正整数；缺失/不可读/非正 → HEADS_EXTRACTION_FAILED（NEEDS_AGENT），不得从模型名猜测。
- id: copy-before-constraints
  kind: doc
  section: 复制前硬约束与 sha256 记录
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - propose-skill
  - rules-rest
  locator: metax_atomic_skills/skills/serve-params-propose/SKILL.md#L118-L118; metax_atomic_skills/skills/serve-params-propose/references/serve-params-rules.md#L59-L67
  note: 用户覆盖文件只读 user-inputs/serve_params.json（不读 template/serve_params.json）；复制为 output_dir/params/serve_params.json 前必须全部通过：JSON 可解析且为非空 list、每个元素为非空 object；不含 workflow-owned 的 host/port/model，不含当前 vllm serve 不支持的参数（禁止静默删除）；双硬约束与自动生成/SKIPPED 复验对称——每组 TP×PP×DP <= 空闲卡数，且每组 TP 整除 ATTENTION_HEADS（消费 tensor_parallel_divisibility_check）；任一失败 → 复制前拦截（USER_PARAMS_FORBIDDEN / USER_PARAMS_OUT_OF_BOUNDS），不产生复制产物/半途产物；通过后记录 source_sha256（用户源文件）与 serve_params_sha256（复制产物），source_type=user_override；用户源文件只读，不修改、不移动。常见错误：先复制后复验会陷入复制→SUCCESS→复验失败→重跑循环。
- id: scope-boundary
  kind: doc
  section: 证据与适用范围
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - manifest-obs
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
  note: 来源为本地源仓 metax_agent4kernel_all-master 的内部 workflow 规范 doc（本卡所引来源仅含规范文档，未收录上游实现脚本，不得标注为代码或实测）；manifest.tsv 只记录相对路径、原字节 SHA256 与行数；README 仅为证据清单辅助说明，不作为 source 原文或技术依据。公式、常量、1024 单位规则与 max_model_len/并行默认值属于 MetaX 工作流启动前保守估计，不是 vLLM 源码调度行为，也不是 SGLang mem_fraction_static，更不是运行时实测 KV 池预算；platforms 标 c500/c550/c600u 是栈可移植分类，不是逐 SKU 实测或支持声明；与 gpu-memory-planning/kv-budget/capacity-planning 区分并互链；通用公式结构、TP/PP/DP 候选流程、max_model_len 流程、选组与 exit 码见 inference/shared/guides/vllm-serve-params-planning。
---
## 结论速览

- **本卡是 MetaX 数值 companion**：集中维护 `gpu_memory_utilization` 保守常量（扣 5.0/0.5/2.0 GB，floor 0.05，上限 0.95，下限 0.70）、1024 单位阈值、`du`/`heads` 输入、复制前硬约束，以及 `safety_factor=1.2`、`max_pp=4` 与 `max_model_len` 默认值和算例；通用算法流程见 [vLLM 服务参数推导](../../shared/guides/vllm-serve-params-planning.md)，避免两卡双份维护。
- **所有数值都是启动前启发式**：不是 vLLM 源码行为、不是 SGLang `mem_fraction_static`、也不是卡型实测；`platforms: c500/c550/c600u` 只表示栈可移植分类，非逐 SKU 验证。
- **使用时先校验再复制**：覆盖文件复制前必须过结构、禁参与双硬约束；算例只作算术演示，不能当作任何卡型的推荐值。

## MetaX 保守利用率常量与公式

本卡是 `inference/shared/guides/vllm-serve-params-planning` 的 MetaX 工作流 companion：描述该内部工作流为 vLLM serve 推导 `gpu_memory_utilization` 时使用的固定常量、输入来源与复制前约束。公式与常量来自收编规范文档（`doc`），**不是 vLLM 源码行为，也不是 SGLang `mem_fraction_static`**。

```text
adjusted_free_gb = mx_smi_free_gb - runtime_overhead_gb - headroom_gb - cudagraph_headroom_gb
raw_utilization  = adjusted_free_gb / total_memory_gb
safe_utilization = floor((raw_utilization + 1e-12) / step) * step
selected         = round(min(target_utilization, safe_utilization), 4)
```

| 项 | 取值 | 口径 |
| --- | --- | --- |
| `mx_smi_free_gb`（分子基数） | 实测输入 | 空闲卡中 free memory 最小那张卡的空闲显存（保守基准）；来自 `remote-host-gpu-readiness` 的 `mx-smi` 事实，本 skill 不自行远端探测；单位 GB |
| `runtime_overhead_gb` | 5.0 GB | 直接扣除 |
| `headroom_gb` | 0.5 GB | 直接扣除 |
| `cudagraph_headroom_gb` | 2.0 GB | 直接扣除 |
| `total_memory_gb`（分母，公式中的 `vllm_total_gb`） | = `per_card_memory_gb` | **单卡物理总显存**（归一化后的 GB 值，即 `PER_CARD_MEMORY`），不是空闲显存、不是多卡总和 |
| `step` | 0.05 | 向下 floor（只降不升），含 `1e-12` 浮点容差 |
| `target_utilization` | 0.95 | 截断上限 `selected = min(0.95, safe_utilization)`，只截断不上调、不做分母调整 |
| `minimum` | 0.70 | 判废下限：`selected < 0.70` → 无可行利用率，按 `NO_FEASIBLE_CANDIDATE`（`NEEDS_USER`）处置 |

- **前置校验**：`total > 0`、`free > 0`、各开销项 `>= 0`、`0 < target <= 1`、`0 < minimum <= 1`；任一违反 → 输入非法（`MISSING_INPUT`）。
- **决策留痕**：utilization result JSON 记录 `mx_smi_free_gb`、`runtime_overhead_gb`、`headroom_gb`、`cudagraph_headroom_gb`、`adjusted_free_gb`、`raw_utilization`、`safe_utilization`、`target_utilization`、`step`、`minimum`、`selected`。

**假设算例（仅为算术演示，不是任何卡型实测）**：

- 单卡物理总显存 64 GB、空闲卡中最小 free = 58 GB：`adjusted = 58 - 5.0 - 0.5 - 2.0 = 50.5`；`raw = 50.5/64 ≈ 0.78906`；`safe = floor(0.78906/0.05)*0.05 = 0.75`；`selected = min(0.95, 0.75) = 0.75`（≥ 0.70，可用）。
- 同样 64 GB 总显存、最小 free = 45 GB：`adjusted = 37.5`；`raw ≈ 0.58594`；`safe = 0.55`；`selected = 0.55 < 0.70` → `NO_FEASIBLE_CANDIDATE`（不降约束硬凑）。

**反例**：用空闲显存做分母（会高估利用率）；把多卡总显存加总做分母；对 `target=0.95` 做四舍五入上浮；忽略 0.70 下限继续生成候选。

## TP/PP/DP 与 max_model_len 的 MetaX 默认值

本卡作为 MetaX companion，集中维护 generic 卡只做符号化引用的默认数值：

- **并行候选默认值**：`safety_factor = 1.2`（`need_mem = model_weight_size_gb × 1.2`）；`max_pp = 4`；筛选/枚举流程（`TP` 取空闲卡数正因子且整除 `ATTENTION_HEADS`、`shard=TP×PP` 等）见 [vLLM 服务参数推导](../../shared/guides/vllm-serve-params-planning.md)。
- **`max_model_len` 默认值**：`margin = max(128, ceil(max_context_len × 0.05))`；`max_model_len = ceil((max_context_len + margin) / 128) × 128`（向上对齐 128 token）。
- **算例（算术演示，非卡型实测）**：`input=3072`、`output=1024`、`prefix=0` → `max_context_len=4096`；`margin=max(128, ceil(204.8)=205)=205`；`4096+205=4301`；`ceil(4301/128)=34` → `max_model_len=4352`。

**反例**：在本卡之外再维护一份默认值导致漂移；把 4352 当任何模型/负载的推荐值而非该输入组合的算术结果；忽略 `prefix_len` 或不做对齐。

## mx-smi 空闲显存输入与 1024 单位阈值

- **显存输入归一化**（`per_card_memory_gb`、`per_card_free_memory_gb`）：
  - 带单位后缀：`MiB/MB → 数值 ÷ 1024`；`GB/GiB → 取原数值`；其他后缀 → 归一化失败（`MISSING_INPUT`）。
  - 裸数值：`> 1024` → 一律按 MiB 解释并 `÷ 1024` 折算 GB（如 `65536 → 64`）；`<= 1024` → 按 GB 解释（`1024` 本身按 GB）。
  - 阈值 `1024` 是精确判定边界，不得凭"较大/较小 MiB 形式"主观判断；env 与记录中的最终值必须保持 GB 纯数字（如 `PER_CARD_MEMORY=64`）。
- **卡数输入**：`G = idle_card_count`（空闲卡数），**禁止用物理总卡数**；TP/PP/DP 候选生成同样以 G 为边界（详见 generic 卡）。
- **`MODEL_WEIGHT_SIZE_GB`**：不从用户输入获取、不内联 Python 计算；模型就绪事实成立后在远端执行 `du -sb '<MODEL_PATH>'`，**禁用 `2>/dev/null` 吞错误**，必须显式检查退出码与输出：
  - 退出码非 0、输出为空或第一列不是纯正整数 bytes → `SIZE_COLLECTION_FAILED`（`NEEDS_AGENT`），stderr 作为证据采集；
  - 换算为 GiB 向上取整：`MODEL_WEIGHT_SIZE_GB = (bytes + 1073741824 - 1) / 1073741824`（例：`230209001724` bytes → `215`）；单位必须是 GiB，不允许写入 MiB 数值。
- **`ATTENTION_HEADS`**：从远端 `<MODEL_PATH>/config.json` 按固定回退链 `num_attention_heads → n_head → num_heads → n_heads` 取第一个存在且值为真的键，并通过正整数校验；config 缺失/不可读/四键全缺/值非正整数 → `HEADS_EXTRACTION_FAILED`（`NEEDS_AGENT`）；不得从模型名猜测 attention heads 数量。
- **归一化输出**：`resolved_tokenizer_path`（空时回填 `MODEL_PATH`）、`resolved_dataset`（空时回填 `random`）、`model_weight_size_gb`、`attention_heads`；不写 `*_VALIDATED` 派生 flag。

**反例**：把 `65536` 当 65536 GB；`du` 失败被 `2>/dev/null` 吞掉后用空值参与 `min_shard` 计算；从模型名猜 heads；用物理总卡数（含已被占用的卡）生成候选。

## 复制前硬约束与 sha256 记录

- **覆盖文件位置**：用户文件只读 `user-inputs/serve_params.json`，不读 `template/serve_params.json`（模板永不参与执行）。
- **复制前校验清单**（任一失败 → `USER_PARAMS_FORBIDDEN` / `USER_PARAMS_OUT_OF_BOUNDS`，**复制前拦截**，不产生任何半途产物）：
  1. JSON 可解析且为非空 list，每个元素为非空 object；
  2. 不含 workflow-owned 参数 `host`/`port`/`model`；不含当前 `vllm serve` 不支持的参数（**禁止静默删除或猜测替代**）；
  3. 双硬约束（与自动生成、SKIPPED 复验对称）：每组 `TP × PP × DP <= 空闲卡数`；每组 `TP` 整除 `ATTENTION_HEADS`（经 `tensor_parallel_divisibility_check`）。
- **通过后记录**：复制为 `output_dir/params/serve_params.json`，记录 `source_sha256`（用户源文件）与 `serve_params_sha256`（复制产物），`source_type=user_override`；用户源文件只读，不修改、不移动。
- **常见错误**：先复制后复验导致"复制→SUCCESS→复验失败→重跑"死循环；用户覆盖文件绕过 TP 整除检查；忽略最终文件键白名单（只保留 `tensor_parallel_size`、`pipeline_parallel_size`、`data_parallel_size`、`gpu_memory_utilization`、`max_model_len`，展示字段写进最终文件会被压测 runner 误当 vLLM CLI 参数，详见 generic 卡）。

**反例**：在覆盖文件中写 `host`/`port`/`model` 或当前版本不支持参数后静默删除；用户组合 `TP=1` 且空闲卡数不足仍复制产物；只校验 TP×PP×DP 数量而漏掉 TP 整除 `ATTENTION_HEADS`。

## 证据与适用范围

- 本卡内容来自本地源仓 `metax_agent4kernel_all-master` 的内部 workflow 规范文档；`sources/evidence/agent4kernel-serve/manifest.tsv` 只记录相对路径、原字节 SHA-256 与行数，不复制原文源码/大表。本卡所引证据仅为规范文档（`doc`），不把未列入观测清单的脚本当作代码实现或硬件实测。
- 公式与常量是 MetaX 工作流启动前的**保守启发式**（为 CUDA graph/运行时开销留余量），不是 vLLM 源码调度逻辑，也不是 SGLang `mem_fraction_static`；不能据此推断运行时实际 KV 池大小或吞吐/延迟。
- **平台边界**：`platforms: [c500, c550, c600u]` 是栈可移植分类（MACA 上的 vLLM serve 工作流），非逐 SKU 验证；来源规范未给出具体卡型的实测性能或支持声明，实际使用前须按目标硬件/版本复核。
- 通用算法与流程（符号化公式、TP/PP/DP 候选生成、`max_model_len` 流程、最终 5 键、SKIPPED 复验、exit 码映射）见 [vLLM 服务参数推导](../../shared/guides/vllm-serve-params-planning.md)；需要运行时显存/KV 规划概念时跳转到公开卡 [GPU 显存规划](../../shared/concepts/weight-memory/gpu-memory-planning.md)与[容量规划](../../shared/concepts/reliability-capacity/capacity-planning.md)；SGLang KV 预算见 [KV 预算](../../sglang/guides/kv-capacity/kv-budget.md)；只做部署前权重显存/TP 整除预检时跳转到[显存与 TP 预检](../../shared/guides/serving-vram-tp-precheck.md)。
