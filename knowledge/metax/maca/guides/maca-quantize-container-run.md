---
type: Guide
title: MACA 容器内 LLMC/LightCompress W8A8 量化运行：容器执行、选卡与换卡纪律
description: MetaX/MACA 专属部分：docker exec -d 登录 shell 容器执行（/opt/conda PATH、PYTHONPATH=/workspace/LightCompress、CUDA_VISIBLE_DEVICES）、mx-smi 语义的空闲卡选择与 ioctl create queue block timeout 换卡纪律（先杀进程后清目录、gpu_swap_count≤3）及产物/终态判定的容器侧约定。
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
- key: llmc-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/llmc-quantize-run/SKILL.md#L132-L177
  role: primary
- key: quantize-run-container
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/llmc-quantize-run/references/quantize-run.md#L31-L57
  role: constraint
- key: quantize-run-swap
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/llmc-quantize-run/references/quantize-run.md#L96-L146
  role: constraint
- key: quantize-run-output
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/llmc-quantize-run/references/quantize-run.md#L148-L166
  role: constraint
- key: quantize-run-retry
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/llmc-quantize-run/references/quantize-run.md#L211-L216
  role: constraint
- key: error-kb-note
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/llmc-quantize-run/references/error-kb/收编说明.md#L13-L17
  role: constraint
- key: lightcompress-run-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/lightcompress-w8a8-model-quantization/SKILL.md#L1-L35
  role: reference
aliases:
- MACA 容器量化运行
- LightCompress 容器执行
- llmc 量化换卡
- ioctl create queue block timeout
- gpu_swap_count
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: container-exec-contract
  kind: doc
  section: MACA 容器执行契约
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - quantize-run-container
  - lightcompress-run-skill
  locator: references/quantize-run.md#L31-L57; lightcompress-w8a8-model-quantization/SKILL.md#L1-L35
  note: 容器内命令模板、bash -l 与 exec -d 退出码语义来自收编命令级参考；lightcompress SKILL 要求隔离 MACA GPU、拒绝预量化/非空输出/不可用 GPU。平台范围是 MetaX 栈可移植分类，源文无逐型号实测。
- id: gpu-selection-contract
  kind: doc
  section: 选卡与 GPU 事实边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - llmc-skill
  - quantize-run-container
  locator: llmc-quantize-run/SKILL.md#L132-L177; references/quantize-run.md#L31-L33
  note: 选卡规则：经 remote_host_gpu_readiness 取空闲事实、排除已用卡、取编号最小空闲卡，零空闲 NEEDS_USER；本能力不自行解析 mx-smi 原始输出，源文未给出具体 mx-smi 命令语法。
- id: ioctl-swap-discipline
  kind: doc
  section: 失败匹配与 ioctl 队列超时换卡
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - quantize-run-swap
  - error-kb-note
  - llmc-skill
  locator: references/quantize-run.md#L96-L146; error-kb/收编说明.md#L13-L17; llmc-quantize-run/SKILL.md#L143-L162
  note: ioctl 队列超时特征、换卡顺序（计数→杀进程→确认无残留→清目录→选新卡→重提）、gpu_swap_count≤3 为收编契约要求，词表条目不得绕过计数。
- id: output-and-terminal
  kind: doc
  section: 产物与终态判定的容器侧约定
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - quantize-run-output
  - quantize-run-retry
  - llmc-skill
  locator: references/quantize-run.md#L148-L166; references/quantize-run.md#L211-L216; llmc-quantize-run/SKILL.md#L132-L177
  note: 产物确定性选取、完整性验证、失败/续跑清理与 attempts≤3 来自命令级参考与 skill 契约；未给出实际量化耗时或精度数据。
- id: scope-and-boundary
  kind: doc
  section: 适用范围、失败模式与未决条件
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - lightcompress-run-skill
  - llmc-skill
  locator: lightcompress-w8a8-model-quantization/SKILL.md#L1-L35; llmc-quantize-run/SKILL.md#L132-L177
  note: 平台标为 c500/c550/c600u 是 maca_portable 分类，不是逐 SKU 支持矩阵；源文没有实机吞吐/精度或 mx-smi 具体参数。
gaps: []
---
> **直接结论**：MACA 容器内量化通过 `docker exec -d ... bash -l` 后台提交，成功判定必须结合 `job.status.json`/完整日志错误、5 个成功标志和产物完整性验证；ioctl 队列超时按 `gpu_swap_count≤3` 换卡，先精确终止旧进程并确认无残留再清理半成品。需要配置选型/校准/成功标志的通用契约时跳转 [llmc-lightcompress-w8a8-quantization](../../../inference/shared/guides/llmc-lightcompress-w8a8-quantization.md)；按日志错误码分诊跳转 [quantize-failure-triage](../../../inference/shared/guides/quantize-failure-triage.md)；FP8→BF16 转换跳转 [fp8-bf16-conversion-deepseek](../../../inference/shared/guides/fp8-bf16-conversion-deepseek.md)。

## MACA 容器执行契约

在 MACA 容器内运行 LLMC/LightCompress 量化时，容器必须处于 running 状态（`docker inspect -f '{{.State.Running}}'`），注入配置在容器内可见，且注入配置引用的数据集与输入的 calibration 信息一致；不一致时 `CONFIG_DATASET_MISMATCH`（FATAL），不启动量化。首次执行遇到输出父目录非空需要用户确认覆盖，拒绝则 `OUTPUT_DIR_NOT_EMPTY`（FATAL）；同一 attempts 链内的重试/换卡清理不重复触发覆盖确认。（`quantize-run.md#L18-L29`、`llmc-quantize-run/SKILL.md#L145-L150`）

容器内后台启动形态（变量在本地替换后下发，避免远端 shell 空展开）：

```bash
docker exec -d <QUANT_CONTAINER_NAME> bash -l -c '
  export PATH=/opt/conda/bin:$PATH
  export PYTHONPATH=/workspace/LightCompress
  export CUDA_VISIBLE_DEVICES=<GPU_ID>
  cd /workspace/LightCompress/scripts/
  ./run_llmc_opts.sh -c <QUANT_CONFIG_PATH> -d <GPU_ID> > /tmp/quant_startup.log 2>&1
'
```

> 注：以上为源契约的命令形态示意，涉及容器内后台进程与 GPU 占用；仅在已获得容器/GPU 授权，并确认容器名、配置路径与日志路径后使用，不作为可直接复制的执行建议。

关键语义（`quantize-run.md#L49-L52`）：

- `bash -l` 是为了加载登录 shell 的 conda PATH；`docker exec` 默认 PATH 不含 `/opt/conda/bin`。
- `docker exec -d` 的返回码只反映“是否成功发起”，**即使容器内命令不存在也返回 0**；量化真实退出码由任务包装器写入 `job.status.json`。因此不能用 `exec -d` 返回 0 判成功。
- 提交后立即落盘 异步等待态 检查点（远端日志路径、容器、job 元数据），消除重入双启动窗口；启动验证按状态文件 + `/proc` PID 存活，**禁用固定 `sleep 3` 窗口**判定启动成败。
- 终态确定后立即 `cat` 拉取完整日志到本地 attempt 文件（容器可能被回收，不可跳过）；轮询 `tail -n 20` 只作进度观察，不能作为终态依据，因为早期成功标志可能滚出窗口。

环境边界：量化负载占用授权 GPU（敏感动作）；容器内**不安装或升级任何依赖**；不得干预容器外宿主进程或其他任务；`lightcompress-w8a8-model-quantization` 契约还要求拒绝预量化输入（`PREQUANTIZED_INPUT`）、非空输出目录（`OUTPUT_NOT_EMPTY`）与不可安全使用的 GPU（`GPU_UNAVAILABLE`），并且“退出码为零不是成功的充分条件”。（`lightcompress-w8a8-model-quantization/SKILL.md#L1-L35`）

## 选卡与 GPU 事实边界

- 空闲 GPU 清单、进程归属过滤与能力参数**一律经 `remote_host_gpu_readiness` 获取**（对 mx-smi 语义做归一化）；零空闲 → `NEEDS_USER`（`NO_FREE_GPU`），附 GPU 事实等待用户指定或资源释放，不抢占。
- 选卡时排除已用 `GPU_ID`（换卡场景），取编号最小的空闲卡记为 `GPU_ID`。
- 本能力不自行解析 `mx-smi` 原始输出；源文档没有给出具体的 `mx-smi` 命令参数或 JSON 字段，不要把常见用法当成本卡契约。
- 换卡后的新 GPU 仍走同一事实源；无空闲卡不得降级为抢占或强杀其他进程。

（`llmc-quantize-run/SKILL.md#L150-L151`、`references/quantize-run.md#L31-L33`、`#L126-L134`）

## 失败匹配与 ioctl 队列超时换卡

失败匹配顺序固定，首中即止（`quantize-run.md#L96-L112`）：

1. 日志出现 GPU ioctl 队列超时特征 → 进入换卡流程：

   ```text
   [mxkwCreateQueueBlock][Hint]ioctl create queue block timeout, gpu_id:... type:... Retrying.
   ```

2. 否则逐条匹配 `KNOWN_ERRORS.md` 的 `### 错误特征`，按条目处置（FATAL / FAIL / 换卡重试 / 忽略继续 / 跨步骤路由；详见 [quantize-failure-triage](../../../inference/shared/guides/quantize-failure-triage.md)）。
3. 均未命中 → `UNKNOWN_QUANT_ERROR`（NEEDS_AGENT，禁止猜测处置）。

**换卡流程顺序刻死**（`quantize-run.md#L114-L134`、`llmc-quantize-run/SKILL.md#L154-L155`）：

1. `gpu_swap_count += 1`；若 `> 3` → `FATAL GPU_SWAP_LIMIT_EXCEEDED`，停止自动换卡，回传已用 `GPU_ID` 清单、最新 GPU 事实与续跑指引。错误词表里“换卡重试”处置触发的换卡同样计入此上限，条目不得绕过计数。
2. 先确认并终止旧量化进程：契约要求首选按 `job.pid` 精确终止；仅在无法取得 PID 时使用**限定模式** `pkill -f 'LightCompress.*__main__.py.*<QUANT_CONFIG_PATH>'`，且必须确认匹配范围仅限本次任务；禁止裸 `pkill -f '__main__.py'`（会误杀容器内其他 Python 进程）。终止进程属高风险操作，必须先获得授权、确认 PID/命令行归属并保留证据，不把本卡当作可直接执行的建议。
3. 确认无残留（`ps aux | grep '__main__.py' | grep -v grep` 无输出）之后，契约才允许清理本次产生的不完整产物；示例 `rm -rf <QUANT_OUTPUT_PATH>/*` 是破坏性操作，执行前必须断言 `QUANT_OUTPUT_PATH` 是非空具体路径、仅指向本次输出且已获授权（或已备份），不能直接照抄通配删除。**先杀进程后清目录**，反序会导致旧进程复写已清目录。
4. 取最新 GPU 事实并排除所有已用卡，选编号最小空闲卡；无空闲 → `NEEDS_USER NO_FREE_GPU`。
5. 以新 `GPU_ID` 重新提交。换卡不计入整体 `attempts`。

`attempts` 每次进入执行流程 +1，上限 3（含首次），`>3` → `FATAL RETRY_LIMIT_EXCEEDED`；`FAIL` 重试前同样必须先确认旧进程停止并清理半成品，禁止双进程并发写输出目录。（`quantize-run.md#L211-L216`）

## 产物与终态判定的容器侧约定

**终态判定顺序**（基于完整 raw 日志，不是 tail 窗口；`quantize-run.md#L76-L94`）：

1. 先查错误特征：`job.status.json` 为 FAIL（真实退出码非零）；或完整日志含 `Error` / `Exception` / `Traceback`（大小写敏感），**无论出现在 5 个成功标志之前还是之后**均判失败；仅词表“忽略继续”条目显式覆盖的清理/barrier 警告不阻断。日志中断且未出现 `--- llmc finished ---` 同样判失败。
2. 再确认 5 个成功标志全部出现（原文匹配）：

   ```text
   -- deploy_vllm_quant_model done --
   save model done --
   copy tokenizer done --
   copy qconfig done --
   --- llmc finished ---
   ```

3. 最后过输出完整性验证；三者全过才是 `SUCCESS`。

**产物定位的确定性规则**（`quantize-run.md#L148-L166`、`llmc-quantize-run/SKILL.md#L155-L157`）：

- 若 `QUANT_OUTPUT_PATH` 直含 `config.json` 则取父目录为候选；否则全子树枚举所有含 `config.json` 的目录（不设 `maxdepth=2` 硬截断）。
- 逐候选验证：`config.json` 可读；`*.safetensors` 分片数 ≥ 1；总体积 > 0；分片命名含 `-*-of-*` 模式时编号连续不缺号。
- 通过验证的候选按 `config.json` mtime 最新优先，mtime 相同取路径字典序最小；禁止 `find | head -1`。所有候选以 `{path, mtime, integrity_ok, selected}` 全列回传。
- 无候选或全部未过验证 → `QUANT_OUTPUT_INVALID`（FAIL，计入 attempts）；5 个标志齐全也不例外，不得判 `SUCCESS`。

**时长与续跑**：优先从完整日志结构化解析 `llmc_duration_time`（容忍冒号全半角、空白、整数/小数、`s`/`秒` 变体，取值须为非负有限数）→ `duration_source=llmc_log`；失败回退 `job` 元数据的 `started_at→completed_at` 差值并标 `wall_clock`；两者皆无则 `null`，禁用 `-1` 哨兵。续跑见 异步等待态 检查点则跳过启动直接终态判定；仅当输出目录下存在通过完整性验证的候选才返回 `SKIPPED`（目录非空 ≠ 可跳过）。（`quantize-run.md#L168-L178`、`#L211-L216`）

## 适用范围、失败模式与未决条件

- **适用**：已在 MACA 容器镜像中完成校准集与配置注入、需要后台执行 LightCompress/LLMC 量化并可靠判定成败的流程。**不适用**：选配置/改配置/准备校准集（见 [llmc-lightcompress-w8a8-quantization](../../../inference/shared/guides/llmc-lightcompress-w8a8-quantization.md)）、FP8→BF16 转换（见 [fp8-bf16-conversion-deepseek](../../../inference/shared/guides/fp8-bf16-conversion-deepseek.md)）、纯模型目录就绪检查。
- **平台范围说明**：`platforms` 标为 `c500/c550/c600u` 是 MetaX 栈可移植分类（同一套容器/工具链契约），源文没有逐型号支持矩阵、实机吞吐或精度数据；不得据此声称已在各型号验证。
- **路径与镜像假设**：`/opt/conda/bin`、`/workspace/LightCompress` 是镜像内约定路径（不是宿主本地路径）；镜像版本变化时需按容器内真实目录复核。
- **典型失败/反例**：
  1. 用 `docker exec -d` 返回 0 当量化成功，或只看 5 个成功标志而不查标志之后的错误特征。
  2. 换卡时先清目录后杀进程，或未经授权/未确认归属就用裸 `pkill` 误杀其他进程；词表“换卡重试”绕过 `gpu_swap_count` 计数。
  3. 在 `tail` 窗口上判成功标志导致漏判；用 `sleep 3` 判启动失败后未经确认就重提，造成双进程竞争。
  4. 只看 `config.json` 即认定产物完整，或用 `find | head -1` 在多候选时选中半成品。
  5. 把 ioctl 队列超时直接当硬件损坏而不按流程换卡留证；或把 `UNKNOWN_QUANT_ERROR` 猜成某种已知故障继续执行。
- 相关卡：[llmc-lightcompress-w8a8-quantization](../../../inference/shared/guides/llmc-lightcompress-w8a8-quantization.md)、[quantize-failure-triage](../../../inference/shared/guides/quantize-failure-triage.md)、[fp8-bf16-conversion-deepseek](../../../inference/shared/guides/fp8-bf16-conversion-deepseek.md)。
