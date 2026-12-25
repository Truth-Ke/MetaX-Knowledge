---
type: Guide
title: LightCompress / LLMC W8A8 量化流水线：配置库存、配置注入、校准集、执行命令与成功标志
description: 通用部分：LightCompress(llmc) W8A8 量化工具契约——配置命名与 2026-05 库存基线、MODEL_TYPE 解析、三级选型与 NEEDS_USER、model.path/calib.path/save.save_path 受控注入与双禁令、pileval 校准数据集主备链、run_llmc_opts.sh 执行与 5 个成功标志、产物确定性选取与错误词表闭环。
tags:
- task.implementation
- task.validation
- topic.quantization
- topic.tooling
- task.debugging
- topic.debugging
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: select-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/quant-config-select/SKILL.md#L70-L91
  role: primary
- key: select-ref
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/quant-config-select/references/quant-config-select.md#L1-L26
  role: constraint
- key: model-type-rules
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/quant-config-select/references/MODEL_TYPE_PARSE_RULES.md#L1-L101
  role: reference
- key: config-inventory
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/quant-config-select/references/MODEL_CONFIG_INVENTORY.md#L1-L265
  role: reference
- key: patch-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/quant-config-patch/SKILL.md#L89-L110
  role: primary
- key: patch-ref
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/quant-config-patch/references/quant-config-patch.md#L1-L63
  role: constraint
- key: calib-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/calibration-dataset-ready/SKILL.md#L84-L105
  role: primary
- key: calib-ref
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/calibration-dataset-ready/references/calibration-dataset-ready.md#L1-L59
  role: constraint
- key: lc-calib-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/lightcompress-calibration-dataset-readiness/SKILL.md#L1-L37
  role: reference
- key: lc-config-prep
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/lightcompress-quantization-config-preparation/SKILL.md#L1-L33
  role: reference
- key: lc-quant-run
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/lightcompress-w8a8-model-quantization/SKILL.md#L1-L35
  role: reference
- key: llmc-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/llmc-quantize-run/SKILL.md#L132-L177
  role: primary
- key: quantize-run-exec
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/llmc-quantize-run/references/quantize-run.md#L76-L146
  role: constraint
- key: quantize-run-output
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/llmc-quantize-run/references/quantize-run.md#L148-L178
  role: constraint
- key: quantize-run-retry
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/llmc-quantize-run/references/quantize-run.md#L211-L216
  role: constraint
aliases:
- LightCompress W8A8
- LLMC 量化流水线
- quant-config-select
- llmc-quantize-run
- pileval 校准集
- run_llmc_opts.sh
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: config-select-contract
  kind: doc
  section: 配置库命名与三级选型
  scope:
    platforms: any
  evidence:
  - select-skill
  - select-ref
  - model-type-rules
  - config-inventory
  locator: quant-config-select/SKILL.md#L70-L91; references/quant-config-select.md#L1-L26; MODEL_TYPE_PARSE_RULES.md#L1-L101; MODEL_CONFIG_INVENTORY.md#L1-L265
  note: 库存为 LightCompress 1.4.0（截至 2026-05）快照且源文声明以容器实测为准；三级选型与 NEEDS_USER 契约来自 skill/参考，不是永久库存事实。
- id: config-patch-contract
  kind: doc
  section: 配置注入：只改三字段与双禁令
  scope:
    platforms: any
  evidence:
  - patch-skill
  - patch-ref
  locator: quant-config-patch/SKILL.md#L89-L110; references/quant-config-patch.md#L1-L63
  note: 只改 model.path/calib.path/save.save_path；备份前置、回读强校验与禁止 sed/朴素 re.sub 三连来自收编参考。
- id: calibration-dataset-contract
  kind: doc
  section: 校准数据集就绪
  scope:
    platforms: any
  evidence:
  - calib-skill
  - calib-ref
  - lc-calib-skill
  locator: calibration-dataset-ready/SKILL.md#L84-L105; references/calibration-dataset-ready.md#L1-L59; lightcompress-calibration-dataset-readiness/SKILL.md#L1-L37
  note: pileval 主备下载链、成功判定与 /tmp 清理来自校准 skill/参考；数据准入契约默认只读、下载需显式授权。
- id: prep-and-execution-contract
  kind: doc
  section: 配置准备、执行命令与成功标志
  scope:
    platforms: any
  evidence:
  - lc-config-prep
  - lc-quant-run
  - llmc-skill
  - quantize-run-exec
  - quantize-run-output
  - quantize-run-retry
  locator: lightcompress-quantization-config-preparation/SKILL.md#L1-L33; lightcompress-w8a8-model-quantization/SKILL.md#L1-L35; llmc-quantize-run/SKILL.md#L132-L177; references/quantize-run.md#L76-L146; references/quantize-run.md#L148-L178; references/quantize-run.md#L211-L216
  note: 5 个成功标志、错误特征优先级、产物确定性选取、时长记账与 attempts 上限来自收编命令级参考；无实测吞吐/精度数字。
- id: scope-and-counters
  kind: doc
  section: 适用范围、反例与未决条件
  scope:
    platforms: any
  evidence:
  - config-inventory
  - quantize-run-exec
  - lc-quant-run
  locator: MODEL_CONFIG_INVENTORY.md#L1-L265; references/quantize-run.md#L76-L146; lightcompress-w8a8-model-quantization/SKILL.md#L1-L35
  note: 范围与反例来自源文清单/契约边界；库存与错误词表均可能随镜像升级漂移。
gaps: []
---
> **直接结论**：LightCompress/LLMC 的 W8A8 量化必须按容器内真实配置库选型、只做受控字段注入、先备好 pileval 校准集，并以“错误特征 → 5 个成功标志 → 产物完整性”三者全过判成功；0 退出码或单个标志都不算成功。若要在 MACA 容器里执行与选卡/换卡，跳转 [maca-quantize-container-run](../../../metax/maca/guides/maca-quantize-container-run.md)；量化失败按日志分诊，跳转 [quantize-failure-triage](quantize-failure-triage.md)；需要模型格式判定或预处理转换，跳转 [model-format-detect-and-prep](model-format-detect-and-prep.md) / [fp8-bf16-conversion-deepseek](fp8-bf16-conversion-deepseek.md)。

## 配置库命名与三级选型

LightCompress 的配置库存位于容器 `/workspace/LightCompress/configs/modelzoo/`，按模型系列组织。源仓记录的是 **LightCompress 1.4.0（截至 2026-05）** 的库存快照，并明确声明：清单仅作参考，**实际匹配以容器内 `find` 列出的真实文件为准**——`find /workspace/LightCompress/configs/modelzoo/ -type f \( -name "*.yaml" -o -name "*.yml" \) | sort`；清单与实测不一致时以容器实测为准并更新清单。（`MODEL_CONFIG_INVENTORY.md#L1-L8`、`#L259-L265`）

**命名规范**：`[llmc_qconfig_ | qconfig_]<model_id>_<algorithm>[-]<precision>[_variant].{yml|yaml}`。前缀 `llmc_qconfig_`（旧版/官方标准）或 `qconfig_`；`algorithm` 可见 `smq`、`awq`、`gptq`、`rtn`、`QuaRot`、`flexsmq`、`flexsmq-awq`；`precision` 可见 `W8A8`、`W4A8`、`W48A8`、`bf16_W8A8`（仅 Kimi）；`variant` 如 `_PerChannel`、`_PerGroup_64`/`_PerGroup_128`、`_PCPT_FlexSMQ`、`_FlexSMQ`、`-MTP_W<n>A<n>`。注意版本号的**两种写法**：`qwen3_5_smq` 用下划线，`step3.5_smq` 用点号；`dsv32` 表示 DeepSeek-V3.2。GLM 系列文件名多数不含算法关键词（默认 smq + MTP 组合），需要结合变体后缀判断精度细节；`gpt_oss`、`longcat`、`MiMo_V2` 等文件名未带精度，需要读 yaml 内容确认。（`MODEL_CONFIG_INVENTORY.md#L11-L27`、`#L95-L126`、`#L140-L188`、`#L226-L256`）

当前快照覆盖的系列目录包括 Qwen、DeepSeek、GLM、ERNIE、GPT、Kimi、Longcat、MiMo、MiniMAX、Step；典型条目例如 `llmc_qconfig_qwen3_smq_W8A8.yml`、`qconfig_qwen3_5moe_smq_W8A8.yml`、`qconfig_dsvr1_smq-W48A8_PerChannel.yml`、`GLM50_MTP_W48A8_PCPT_FlexSMQ.yml`、`Kimi-K2-Thinking_bf16_W8A8.yml`、`qconfig_step3.5_smq-W8A8.yml`。DeepSeek-R1 允许 `-MTP_W<bits>A<bits>` 独立指定 MTP 头精度（如 `W48A8-MTP_W4A8`），启用 MTP 时必须在 `PRECISION` 中明确写出。（`MODEL_CONFIG_INVENTORY.md#L31-L103`、`#L150-L222`）

**MODEL_TYPE 解析规则**（`MODEL_TYPE_PARSE_RULES.md#L1-L101`）：

- 系列代码：`qwen`、`ds`、`glm`、`miniMax`、`step`、`mimo` 等；版本标准化示例：`Qwen3.5`→`qwen3_5`，`DeepSeek-V3.2`→`dsv32`，`DeepSeek-R1`→`dsvr1`，`GLM-4.7`→`glm47`，`GLM-5`→`glm50`，`MiniMax-M2.5`→`miniMax-m2_5`，`Step-3.5-Flash`→`step3.5`，`MiMo-V2-Flash`→`mimo_v2`。
- 架构标记：模型名含 `MoE`（大小写不限）**或**含 `A<数字>B`（如 `A3B`、`A22B`，表示稀疏激活参数量）→ `_moe`；含 `VL` 且明确为视觉-语言多模态 → `_vl`；同时满足标 `_vlmoe`。
- 服务级后缀 `-Flash`/`-Turbo`/`-Instruct`/`-Base`/`-Chat` 不影响类型；日期后缀（如 `-0528`）通常不影响基础类型，但若存在专属配置（如 `dsvr1_0528`）要单独标记。
- 自动推断只作默认值，必须展示给用户确认；未知系列请用户手动输入，不得猜系列。
- 匹配侧约定：`_moe` 与同名无下划线形式视为等价（不区分大小写与分隔符）。

**三级选型流程**（`quant-config-select/SKILL.md#L70-L91`、`references/quant-config-select.md#L1-L26`）：

1. 解析：按 MODEL_TYPE 规则把输入规格串解析为结构化规格（系列、版本、参数规模等）；用户显式提供的 `model_spec` 与解析结果互核，冲突以用户值为准并记录。
2. 检索：以 `target_precision` 为一级过滤条件，在库存中查找可与 `model_spec` 比对的条目。
3. 降级链顺序刻死：**精确 → 规范化名 → 近规格**；规范化名把两侧型号/版本书写统一后再比对；近规格仅在前两级全空时按收编资产口径放宽一档（细则以源资产原文为准，不得自行虚构放宽幅度）；逐级记录，首个产生命中的层级即停止推进，禁跳级、禁事后重排。
4. 三级判定（无第四态，禁自造“疑似匹配”等中间态）：
   - 唯一匹配 → 免询问直用，`matched_config_path` 为该路径、`candidates` 单元素；
   - 多候选 → `MULTIPLE_CANDIDATES`（NEEDS_USER），列出全部候选（路径 + 匹配依据 + 命中层级）；
   - 降级链穷尽仍无匹配 → `NO_MATCHED_CONFIG`（NEEDS_USER），回报逐级结果，请用户提供路径或修正输入；**禁猜测最接近配置、禁私自放宽匹配口径**。
5. NEEDS_USER 中断恢复：中断前把用户已给答案写入检查点；恢复时不重问已答项。全程只读，不写/删/改任何配置；NEEDS_USER 不走重试。

## 配置注入：只改三字段与双禁令

量化配置必须把模板中的路径指向本次任务的真实位置，且**唯一改写面**只有三个字段（`quant-config-patch/references/quant-config-patch.md#L5-L13`）：

| 节 | 字段 | 注入值 |
| --- | --- | --- |
| `model` | `path` | 模型路径 |
| `calib` | `path` | 校准集路径 |
| `save` | `save_path`（不是 `path`） | 量化输出路径 |

执行顺序与硬约束（`quant-config-patch/SKILL.md#L89-L103`、`references/quant-config-patch.md#L15-L63`）：

1. 先 `cat` 配置确认 `model/calib/save` 三节点与字段存在；缺失 → `PATCH_TARGET_KEY_NOT_FOUND`（NEEDS_USER，禁自造字段、禁跳过）。
2. **备份前置**：`cp <config_path> <config_path>.bak.<ISO时间戳>`；备份失败即中止（`BACKUP_WRITE_FAILED`），不进入改写。
3. 改写必须用**节感知的逐行扫描**：以顶层节名为作用域（`model`→`path`、`calib`→`path`、`save`→`save_path`），本地构造脚本后 base64 注入容器执行。两条实测禁令：
   - **严禁 `sed`**：多行替换中的 `\n` 在 bash 中是字面量，写进 YAML 会损坏格式；且 `sed` 替换失败时退出码仍可能为 0，属静默失败。
   - **严禁朴素 `re.sub` 三连**：`model` 节与 `calib` 节都有同名字段 `path:`，第二次替换会命中已被第一次改过的行，导致 `model.path` 被 `calib` 路径覆盖。
4. **回读强校验**：`cat` 改后配置，三字段逐项与期望值精确比对（必须完整路径、无多余斜杠/空格/截断）。任一不符 → `PATCH_VERIFY_FAILED`：先从备份回滚再报告 `expected/actual` 差异；两次失败转 `NEEDS_AGENT`。
5. 校验通过后记录 `QUANT_CONFIG_PATCHED=1` 与 `result.json`（含三字段 `{expected, actual, match}`）；检查点复验时参数未变返回 `SKIPPED`，参数变更则重新执行。下游量化只能消费 verified 配置。

## 校准数据集就绪

LightCompress 量化默认使用 **pileval** 校准集，完成标志为 `<dataset_path>/dataset_info.json` 存在且**非零字节**；检查脚本退出码 + 产物存在性双验，禁止用日志中文关键词（如“转换完成”）判定成功。（`calibration-dataset-ready/SKILL.md#L84-L92`、`references/calibration-dataset-ready.md#L33-L37`）

- 就绪检查：`docker exec <container> ls <DATASET_PATH>/dataset_info.json`；存在即 `downloaded=false` 直接验证复用；检查点复验同命令，若被清理则重新下载。
- 依赖安装：容器内 `pip install modelscope addict -q`。失败分级：依赖解析/包不存在/导入冲突类（如 `Could not find a version`、`ResolutionImpossible`）→ `PIP_DEPENDENCY_UNRESOLVED`（FATAL，零重试）；网络超时/源不可达类（如 `ReadTimeoutError`、`ConnectionError`）→ `PIP_NETWORK_FAILURE`（FAIL），降级走 fallback 链。（`references/calibration-dataset-ready.md#L39-L43`）
- 主链（MsDataset）：base64 注入 `/tmp/download_pileval.py`，核心为 `MsDataset.load('mit-han-lab/pile-val-backup', split='validation')` 后 `save_to_disk("<DATASET_PATH>")`；同步等待单链上限 600 秒，日志拉回本地。
- Fallback 链：先检查 `/workspace/LightCompress/tools/download_calib_dataset.py` 是否存在，不存在 → `FALLBACK_UNAVAILABLE`（FATAL）；存在则执行 `python3 /workspace/LightCompress/tools/download_calib_dataset.py --dataset_name pileval --save_path <DATASET_PATH>`（上限 600 秒）。
- **清理条款**：无论成败，退出前必删 `/tmp/download_pileval.py`、`/tmp/download_pileval.log` 与（如产生）`/tmp/download_fallback.log`；清理失败记入 attempt 日志但不阻断返回。
- 结果字段：`dataset_ready`、`downloaded`、`method`（`msdataset|lightcompress|skipped`）与留档日志；总超时 7,200,000 ms；`DATASET_INCOMPLETE`（FAIL，两次失败转 NEEDS_AGENT）。

另一份更通用的数据准入契约（`lightcompress-calibration-dataset-readiness`）补充：默认分支完全只读；`download_authorized` 默认 `false`，数据缺失且未授权返回 `DOWNLOAD_NOT_AUTHORIZED`；数据集存在但对目标量化环境不可见返回 `PATH_NOT_MOUNTED`；状态为 `READY`/`NOT_READY`/`FAILED`；网络临时失败最多重试一次且须确认未把不完整数据误判有效；下载分支只允许写 `target_path`，不得覆盖预存非目标数据。（`lightcompress-calibration-dataset-readiness/SKILL.md#L1-L37`）

## 配置准备、执行命令与成功标志

`lightcompress-quantization-config-preparation` 契约要求在隔离工作区为本次运行创建配置副本：输入 `inventory`、`model_type`、`algorithm`、`precision`、`model_path`、`dataset_path`、`output_path`、`workspace`；公共库存与镜像模板只读，禁止原地修改公共模板；失败码 `NO_MATCH`、`AMBIGUOUS_MATCH`、`TEMPLATE_INVALID`、`WORKSPACE_NOT_WRITABLE`、`PATCH_VALIDATION_FAILED`；输出包含模板/副本摘要与修改前后快照。（`lightcompress-quantization-config-preparation/SKILL.md#L1-L33`）

执行前的通用核对与命令（容器/选卡细节见 [maca-quantize-container-run](../../../metax/maca/guides/maca-quantize-container-run.md)）：

- 注入配置存在且其 `save` 输出路径与 `quant_output_path` 一致；配置引用的数据集与输入 dataset 一致，不一致 → `CONFIG_DATASET_MISMATCH`（FATAL，不启动）。
- 首次执行输出父目录非空需用户确认覆盖，拒绝 → `OUTPUT_DIR_NOT_EMPTY`（FATAL）；同一 attempts 链内的重试/换卡清理不重复确认。
- 后台启动脚本命令域形态为 `./run_llmc_opts.sh -c <QUANT_CONFIG_PATH> -d <GPU_ID> > /tmp/quant_startup.log 2>&1`（经 `docker exec -d bash -l` 包装；详见 MACA 容器卡）。
- 量化镜像内不安装/升级任何依赖；`lightcompress-w8a8-model-quantization` 契约要求拒绝预量化输入、非空输出目录与不可安全使用的 GPU，允许在隔离环境内对已知运行时兼容问题做受控最小修复并留证；**零退出码不是成功充分条件**，不自动重跑完整量化。（`lightcompress-w8a8-model-quantization/SKILL.md#L1-L35`）

**成功标志（5 行全中，原文匹配）**：

```text
-- deploy_vllm_quant_model done --
save model done --
copy tokenizer done --
copy qconfig done --
--- llmc finished ---
```

**失败判定与判定顺序**（`llmc-quantize-run/SKILL.md#L146-L156`、`quantize-run.md#L76-L94`）：

1. 先查错误特征：`job.status.json` 为 FAIL（真实退出码非零）；完整日志含 `Error` / `Exception` / `Traceback`（大小写敏感，**出现在成功标志之后同样失败**；仅词表“忽略继续”条目显式覆盖的特征不阻断）；或日志中断且未出现 `--- llmc finished ---`。
2. 再确认 5 个成功标志齐全。
3. 最后过输出完整性验证：`config.json` 可读、`*.safetensors` 分片数 ≥1、总体积 >0、分片命名含 `-*-of-*` 时编号连续不缺号；通过者按 `config.json` mtime 最新、同 mtime 取字典序最小选定，候选全列并标 `selected`。无有效候选 → `QUANT_OUTPUT_INVALID`（FAIL，计入 attempts）。三者全过才 `SUCCESS`。
4. 时长结构化解析 `llmc_duration_time`（非负有限数字；失败回退 wall-clock 并标 `duration_source`；两者皆无记 `null`，禁用 `-1`）。续跑时仅当既有候选过完整性验证才 `SKIPPED`。（`quantize-run.md#L148-L178`）

**错误词表闭环**（`quantize-run.md#L136-L146`、`#L211-L216`）：匹配顺序为 ① 设备 ioctl 队列超时 → 换卡；② `KNOWN_ERRORS.md` 逐条错误特征，命中即止；③ 未命中 → `UNKNOWN_QUANT_ERROR`（NEEDS_AGENT，登记 PENDING 条目，禁猜处置）。四处置：FATAL 按条目流程后返回 FATAL；FAIL 记 `QUANT_FAILED` 并计入 attempts（≤3，>3 为 `RETRY_LIMIT_EXCEEDED`）；换卡重试走换卡流程且必经 `gpu_swap_count≤3` 记账；忽略继续只豁免条目显式列出的特征；含跨步骤路由的处置（如 ERR-002 FP8→BF16）返回 NEEDS_USER 并附条目号与路由建议（转 [fp8-bf16-conversion-deepseek](fp8-bf16-conversion-deepseek.md)），不在本流程内自动跨步骤。失败分诊细则见 [quantize-failure-triage](quantize-failure-triage.md)。

## 适用范围、反例与未决条件

- **适用**：在 LightCompress/LLMC 镜像中把 FP8/FP16/BF16 浮点模型量化为 W8A8/W4A8/W48A8 等配置，需要确定性选型、配置注入、校准集准备与产物验收的流程。**不适用**：预量化输入（AWQ/GPTQ 直接拒绝；FP8 先转换）、性能吞吐评测或模型质量裁决。
- **反例清单**：
  1. 把 2026-05 的配置清单当永久事实——LightCompress 升级后新增/删除配置必须以容器内 `find` 结果为准。
  2. 唯一匹配仍询问用户；或降级链无匹配时挑“最接近”的配置继续；或在首个命中层之后重新排序。
  3. 用 `sed` 或三次 `re.sub` 注入路径——前者可静默损坏 YAML，后者会互相覆盖 `model.path` 与 `calib.path`。
  4. 不备份直接改、校验失败不回滚，或把 `save` 节字段误当 `path`。
  5. 只用日志中文关键词判校准集成功，或成功/失败路径漏清 `/tmp` 临时文件。
  6. 5 个成功标志齐全就判成功而不查标志后的错误；用 `find | head -1` 在多候选时选中半成品；只查 `config.json` 忽略分片/体积/连续性。
  7. 把精度 FAIL 与执行 status 混用，或把 `SKIPPED` 当成“目录非空即可跳过”。
- **未决条件**：源仓无量化后的精度/性能实测数字，库存与错误日志特征均与镜像版本相关（示例含具体模型与 transformers 版本）。平台无关部分标 `unknown` + claims `any`；MACA 容器执行与选卡/换卡纪律单列在 [maca-quantize-container-run](../../../metax/maca/guides/maca-quantize-container-run.md)。
- 相关卡：[数值质量](../concepts/quantization/numerical-quality.md)、[quant-runtime-compatibility](../concepts/quantization/quant-runtime-compatibility.md)、[weight-quantization](../concepts/quantization/weight-quantization.md)、[model-format-detect-and-prep](model-format-detect-and-prep.md)、[accuracy-verification-ladder](accuracy-verification-ladder.md)。
