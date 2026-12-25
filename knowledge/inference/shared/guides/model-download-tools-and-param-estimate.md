---
type: Guide
title: 模型资产获取工具链与参数量估算（固定源仓静态分析）：ModelScope/HF/hfd/git-lfs、镜像缓存环境变量与体积启发式
description: 固定源仓文档与脚本的静态分析：汇总 ModelScope/HuggingFace/hfd/git-lfs 下载渠道与命令参数（--model/--dataset/--local_dir/--revision/--include/--exclude、snapshot_download allow/ignore_patterns、huggingface-cli --resume-download、hfd.sh、GIT_LFS_SKIP_SMUDGE）、镜像与缓存环境变量（HF_ENDPOINT=https://hf-mirror.com、MODELSCOPE_CACHE、MODELSCOPE_DOWNLOAD_THREAD_NUM 默认 4）、私有资产登录与凭据反例、.sha256sum 生成/校验、preflight/网络诊断检查项，以及参数量估算公式（体积 GB / 每参字节数）与精度映射及误差边界；不联网或对真实模型目录执行，不覆盖源仓版本之外的 CLI 行为。
tags:
- task.lookup
- task.integration
- topic.tooling
- topic.model_serving
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: local-manifest
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: manifest.tsv（167 个文件）
  role: evidence
- key: dl-src-ms-cli
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/model_download/references/source-v1.md#L29-L51
  role: primary
- key: dl-src-ms-sdk
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/model_download/references/source-v1.md#L53-L73
  role: primary
- key: dl-src-hf
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/model_download/references/source-v1.md#L75-L89
  role: primary
- key: dl-src-hfd
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/model_download/references/source-v1.md#L91-L106
  role: primary
- key: dl-src-git
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/model_download/references/source-v1.md#L108-L120
  role: primary
- key: dl-src-private
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/model_download/references/source-v1.md#L122-L149
  role: primary
- key: dl-src-env
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/model_download/references/source-v1.md#L163-L193
  role: primary
- key: dl-plan
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/model_download/scripts/plan.py#L7-L60
  role: implementation
- key: dl-wiki-cli
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/modelscope-cli/references/WIKI.md#L70-L96
  role: primary
- key: dl-wiki-sdk
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/modelscope-cli/references/WIKI.md#L100-L152
  role: primary
- key: dl-wiki-env
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/modelscope-cli/references/WIKI.md#L156-L197
  role: primary
- key: dl-wiki-param
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/modelscope-cli/references/WIKI.md#L201-L220
  role: primary
- key: dl-wiki-trouble
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/modelscope-cli/references/WIKI.md#L224-L279
  role: primary
- key: dl-check-sha
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/modelscope-cli/scripts/run_check_sha.sh#L8-L46
  role: implementation
- key: dl-preflight
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/modelscope-cli/scripts/run_preflight_check.sh#L46-L213
  role: implementation
- key: dl-preflight-exit
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/modelscope-cli/scripts/run_preflight_check.sh#L215-L254
  role: implementation
- key: dl-network-env
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/modelscope-cli/scripts/run_network_diagnose.sh#L24-L116
  role: implementation
- key: dl-network-ssl
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/modelscope-cli/scripts/run_network_diagnose.sh#L118-L179
  role: implementation
- key: dl-network-suggest
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/modelscope-cli/scripts/run_network_diagnose.sh#L181-L219
  role: implementation
- key: dl-report-precision
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/modelscope-cli/scripts/run_report_param.sh#L42-L78
  role: implementation
- key: dl-report-analyze
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/modelscope-cli/scripts/run_report_param.sh#L80-L154
  role: implementation
- key: dl-report-loop
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: metax_atomic_skills/skills/modelscope-cli/scripts/run_report_param.sh#L171-L218
  role: implementation
aliases:
- model-download-tools-and-param-estimate
- 模型下载工具链
- ModelScope HF hfd git-lfs 下载
- 参数量估算
- run_report_param
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: dl-overview
  kind: doc
  section: 适用范围与工具链总览
  scope:
    platforms: any
  evidence:
  - local-manifest
  - dl-src-ms-cli
  - dl-src-env
  - dl-plan
  locator: model_download/references/source-v1.md#L29-L51,L163-L193; model_download/scripts/plan.py#L7-L60
  note: 源仓 model_download 技能支持 ModelScope 与 HuggingFace 两个来源、五种方式（modelscope download / huggingface-cli / snapshot_download SDK / git lfs / hfd）；plan.py 的默认 method 映射为 modelscope->modelscope、huggingface->huggingface-cli、hfd->hfd、git->git-lfs；缺 model_id 或不支持的 source 返回 status=NEED_USER、commands=[]，成功返回 READY 及 commands/download_mode/save_dir。
- id: dl-commands
  kind: doc
  section: 下载命令与参数
  scope:
    platforms: any
  evidence:
  - dl-src-ms-cli
  - dl-wiki-cli
  - dl-src-ms-sdk
  - dl-wiki-sdk
  - dl-src-hf
  - dl-src-hfd
  - dl-src-git
  locator: model_download/references/source-v1.md#L29-L73,L75-L120; modelscope-cli/references/WIKI.md#L70-L96,L100-L152
  note: ModelScope CLI：modelscope download --model '<id>'，可选 --local_dir、--revision（如 v1.0.0）、--include '*.safetensors'、--exclude '*.onnx,*.onnx_data'，位置参数可列具体文件名；数据集用 --dataset '<id>'；SDK 为 snapshot_download(id, local_dir=, cache_dir=, allow_patterns=[...], ignore_patterns=[...], dataset=True)。HF 需 pip install -U huggingface_hub 并 export HF_ENDPOINT=https://hf-mirror.com；huggingface-cli download --resume-download <id> [--repo-type dataset] --local-dir <dir>。hfd.sh：wget https://hf-mirror.com/hfd/hfd.sh、chmod a+x、./hfd.sh <id> [--dataset] --local-dir <dir>。Git LFS：git lfs install 后 git clone，公开模型可选 modelscope.cn 或 huggingface.co 地址；GIT_LFS_SKIP_SMUDGE=1 只取 LFS 指针。
- id: dl-auth
  kind: doc
  section: 私有模型认证与凭据反例
  scope:
    platforms: any
  evidence:
  - dl-src-private
  - dl-plan
  locator: model_download/references/source-v1.md#L122-L149; model_download/scripts/plan.py#L20-L47
  note: 私有模型：ModelScope 用 modelscope login --token <TOKEN> 或 HubApi().login(<TOKEN>) 后 snapshot_download；HuggingFace gated 模型用 huggingface-cli download --token <TOKEN>，hfd 用 --hf_username 与 --hf_token。反例：plan.py 会把 access_token 直接拼进生成的命令行（modelscope login --token ...、--token ...、--hf_token ...），source-v1 示例同样把 token 放 argv；实际使用应避免 token 进入 shell history、进程列表、日志或生成物，优先使用交互登录/环境变量/凭据文件，并对输出脱敏。
- id: dl-env
  kind: doc
  section: 镜像、缓存、代理与线程环境变量
  scope:
    platforms: any
  evidence:
  - dl-src-env
  - dl-wiki-env
  - dl-wiki-trouble
  - dl-network-env
  locator: model_download/references/source-v1.md#L163-L193; modelscope-cli/references/WIKI.md#L156-L197,L224-L253; modelscope-cli/scripts/run_network_diagnose.sh#L24-L31
  note: 环境变量：HF_ENDPOINT（国内建议 https://hf-mirror.com）、MODELSCOPE_CACHE（source-v1 写默认 ~/.cache/modelscope/hub；WIKI 写 /path/to/cache 示例）、MODELSCOPE_DOWNLOAD_THREAD_NUM（WIKI 故障排查写默认 4，可增到 8）；代理用 HTTP_PROXY/HTTPS_PROXY/http_proxy/https_proxy/NO_PROXY；WIKI 示例包含 setup_proxy.sh 持久化到 ~/.bashrc，并给出内网禁用 SSL 验证的 Python 片段。注意安全边界：禁用 SSL 验证仅限受控内网临时使用，不应写入通用脚本或长期配置。
- id: dl-preflight
  kind: doc
  section: 下载前置检查与网络诊断脚本
  scope:
    platforms: any
  evidence:
  - dl-preflight
  - dl-preflight-exit
  - dl-network-env
  - dl-network-ssl
  - dl-network-suggest
  locator: modelscope-cli/scripts/run_preflight_check.sh#L46-L213,L215-L254; modelscope-cli/scripts/run_network_diagnose.sh#L24-L219
  note: run_preflight_check.sh 检查：Python >= 3.7；import modelscope；代理变量（HTTPS_PROXY/https_proxy/HTTP_PROXY/http_proxy）；timeout 15 curl -k 访问 https://www.modelscope.cn 要求 HTTP 200/301/302；默认 SSL context 连接 443；当前分区可用磁盘阈值 100GB pass / 50GB warn / 10GB warn / <10GB fail；缓存目录 ${MODELSCOPE_CACHE:-$HOME/.cache/modelscope}。退出逻辑：FAIL>0 退出 1；WARN>0 时交互 read -p 要求输入 yes，否则退出 1（非交互环境可能阻塞/失败）；提示可用 SKIP_PREFLIGHT=1 跳过（仅作应急）。run_network_diagnose.sh 检查代理环境变量、DNS（host/nslookup）、ICMP ping、TCP 443（nc 或 /dev/tcp）、直连与代理 curl、响应时间、openssl 证书颁发者/有效期/验证码、Python SSL 默认验证与禁用验证测试；建议包括配置代理、安装 CA 或 PYTHONSSLVERIFY=0、MODELSCOPE_DOWNLOAD_THREAD_NUM=8。注意 preflight 与 diagnose 的 curl 使用 -k，HTTP 200 不证明 TLS 校验通过；preflight 展示代理前 50 字符未脱敏，diagnose 则用 sed 将 //user:pass@ 替换为 //***@。
- id: dl-sha
  kind: doc
  section: SHA256 校验脚本与边界
  scope:
    platforms: any
  evidence:
  - dl-check-sha
  - dl-preflight-exit
  locator: modelscope-cli/scripts/run_check_sha.sh#L8-L46
  note: run_check_sha.sh <DIR>：缺参数/目录不存在直接 exit 1；若 ${DIR}/.sha256sum 不存在则用 sha256sum "$DIR"/* 生成，只匹配该目录下一层的非隐藏条目（普通文件与子目录都会进入 glob；若顶层存在子目录，GNU sha256sum 会报目录错误并可能因 set -e 中断）；随后 sha256sum -c 校验，全部通过 exit 0，否则 exit 1。边界：不递归、不包含隐藏条目、不会自动跳过顶层目录；记录行包含调用时传入的 DIR 前缀，移动目录或换 cwd 校验会找不到路径；首次生成时若目录内容本身不完整，后续校验只会“自洽”而不等于源站完整；不验证远端签名，只证本地文件一致。
- id: dl-param-formula
  kind: doc
  section: 参数量估算：公式、精度映射与脚本实现
  scope:
    platforms: any
  evidence:
  - dl-wiki-param
  - dl-report-precision
  - dl-report-analyze
  - dl-report-loop
  locator: modelscope-cli/references/WIKI.md#L201-L220; modelscope-cli/scripts/run_report_param.sh#L42-L78,L80-L154,L171-L218
  note: 公式：参数量(B) = 模型权重文件总大小(GB) / 每参数字节数。WIKI 精度表：FP32 4.0、BF16/FP16 2.0、W8A8Z/W8A8 1.0、W4A8/Q4 0.5。run_report_param.sh 实现：find 仅匹配 *-of-*.safetensors、model*.safetensors、pytorch_model*.bin、*.gguf；精度由第一个权重文件名（basename 大写匹配 *FP32*、*BF16*/*FP16*、*W8A8Z*/*W8A8*、*FP8*/*INT8*/*Q8*、*W4A8*/*Q4*/*Q4_8*/*4BIT*/*INT4*）决定，其余默认 2.0/“BF16/FP16 (Default)”；累加字节数后以 GiB 计（/1024^3），PARAMS_B = TOTAL_SIZE_BYTES / 1024^3 / BPP；参数量分档 <1B、1-7B、7-13B、13-34B、34-70B、>70B；脚本遍历 BASE_DIR 下一级子目录，若 MODEL_COUNT=0 则把 BASE_DIR 当单个模型，若 >1 则汇总表。示例：14 GiB BF16 权重 -> 14/2 = 7B；32 GiB Q4 -> 32/0.5 = 64B（仅按文件名判定）；397 GiB W8A8 -> 397/1 ≈ 397B。
- id: dl-param-counterexamples
  kind: doc
  section: 参数量估算的反例与误差来源
  scope:
    platforms: any
  evidence:
  - dl-report-precision
  - dl-report-analyze
  - dl-wiki-param
  - dl-preflight
  locator: modelscope-cli/scripts/run_report_param.sh#L42-L154; modelscope-cli/references/WIKI.md#L201-L220; modelscope-cli/scripts/run_preflight_check.sh#L199-L213
  note: 误差与反例：(1) 只按体积估算，不扣 safetensors header/metadata、index、config/tokenizer 等非权重文件（脚本未纳入这些小文件，但权重文件头本身仍计入）；(2) 只读第一个权重文件名判精度，混合精度模型（如 embedding/lm_head BF16 + linear FP8）会被误判，且分片名若含不同精度标记则忽略后续文件；(3) 共享/绑定权重（tied embeddings）、共享专家、量化 scales/zero-points 与 padding 会改变“真实参数量”与文件大小的关系；W8A8 权重真实字节可能大于 1 byte/param（scale 等），W4A8 也可能有 scale；(4) 文件名无精度标识时默认 2.0，可能把 FP32 或量化模型算错；(5) 名称匹配大小写不敏感且按子串匹配：`Q4_K_M`、`IQ4_XS` 都含 `Q4` 子串，会命中 `*Q4*` 按 0.5 计；`Q5_K_M`、`Q6_K` 等不含任何模式的命名才落到默认 2.0，可能低估或误判；(6) 缓存目录约定不一致：source-v1 写 ~/.cache/modelscope/hub，preflight 用 ${MODELSCOPE_CACHE:-$HOME/.cache/modelscope}，核对磁盘占用时要按实际 env 与目录。以上均来自 doc 级脚本/文档，未经本地运行实测。
- id: dl-failures
  kind: doc
  section: 失败模式、安全注意与证据边界
  scope:
    platforms: unknown
  evidence:
  - dl-src-env
  - dl-plan
  - dl-preflight
  - dl-network-ssl
  - dl-network-suggest
  - dl-check-sha
  - dl-wiki-env
  locator: model_download/references/source-v1.md#L163-L193; model_download/scripts/plan.py#L7-L60; modelscope-cli/scripts/run_preflight_check.sh#L46-L254; modelscope-cli/scripts/run_network_diagnose.sh#L118-L219; modelscope-cli/scripts/run_check_sha.sh#L8-L46; modelscope-cli/references/WIKI.md#L156-L197
  note: 失败模式：模型不存在/网络超时/权限不足/磁盘不足/下载中断（source-v1 异常表建议重试或 --resume）；常见原因为缺模型 ID、来源拼写、网络代理、证书、空间、线程数。安全注意：token 不应进入 argv/生成命令/日志；preflight 截断显示代理可能暴露 user:pass；curl -k 与 Python 禁用 SSL 验证会绕过证书校验；下载脚本可能含 Dockerfile 安装与示例外链，仅作参考不联网执行。证据边界：全部为源仓 skill 文档与脚本的静态阅读，未在离线环境中联网或对真实模型目录运行验证；参数量只是体积启发式，不代表真实架构参数量或显存占用。
---
## 适用范围与工具链总览

> **结论**：本文给出固定源仓下载命令、环境变量、预检/校验/参数估算行为与反例；所有命令与公式仅按文档/脚本静态核对，未联网执行。脚本的文件名精度启发式、`sha256sum "$DIR"/*` 的目录项行为以及 `curl -k`/token 传入 argv 等限制需按正文风险提示处理。

本文整理源仓 `metax_atomic_skills/skills` 下的模型下载与模型资产估算工具：`model_download`（渠道与命令规划）和 `modelscope-cli`（WIKI、preflight、网络诊断、SHA256 校验、参数量报告脚本）。它是离线文档/脚本的静态说明，不联网执行下载，也不代表最新 CLI 的完整行为。下载后若要核对固定来源中可核查的模型 override、源码线索或权重变体边界，跳转 [vLLM-MetaX 模型级 override 与源码判读速查](../../vllm/guides/model-support-and-overrides.md) 与 [Qwen3.5 与 Qwen3-8B 固定版本静态分析](../../models/guides/qwen3-5-vllm-metax.md)；本文只负责取得与校验资产、估算体积，不判断设备支持或性能。

| 组件 | 作用 | 关键入口 |
|---|---|---|
| `model_download` | 按来源生成下载命令（ModelScope / HuggingFace / hfd / git-lfs） | `references/source-v1.md`、`scripts/plan.py` |
| `modelscope-cli` | CLI/SDK 用法、故障排查、前置检查、网络诊断、校验与参数量报告 | `references/WIKI.md`、`scripts/run_*.sh` |

`plan.py` 的 contract：输入 `source`、`model_id`，可选 `--save-dir`、`--method`、`--access-token`；默认 method 映射 `modelscope -> modelscope`、`huggingface -> huggingface-cli`、`hfd -> hfd`、`git -> git-lfs`。缺 `model_id` 或 source 不支持时返回 `{"status": "NEED_USER", ...}` 且 `commands: []`；否则返回 `READY`、`commands`、`download_mode`、`save_dir`。

## 下载命令与参数

### ModelScope CLI

```bash
pip install modelscope

# 默认缓存目录（source-v1 记为 ~/.cache/modelscope/hub）
modelscope download --model '<org/model>'

# 指定目录 / 版本 / 文件过滤
modelscope download --model '<org/model>' --local_dir ./models/<name>
modelscope download --model '<org/model>' --revision v1.0.0
modelscope download --model '<org/model>' --include '*.safetensors'
modelscope download --model '<org/model>' --exclude '*.onnx,*.onnx_data'
modelscope download --model '<org/model>' tokenizer.json config.json

# 数据集
modelscope download --dataset '<org/dataset>' --local_dir ./datasets
```

- `--include`/`--exclude` 可用 glob；`--exclude` 支持逗号分隔多个模式（WIKI 示例 `'*.onnx,*.onnx_data'`）。
- 下载前可用 `modelscope search --model 'qwen' [--limit 10]` 确认模型 ID。

### ModelScope Python SDK

```python
from modelscope import snapshot_download

model_dir = snapshot_download('<org/model>', local_dir='./models/<name>')
model_dir = snapshot_download(
    '<org/model>',
    allow_patterns=['*.safetensors', 'config.json'],
    ignore_patterns=['*.onnx', '*.onnx_data'],
)
dataset_dir = snapshot_download('<org/dataset>', dataset=True)
```

- 支持 `cache_dir`、`allow_patterns`、`ignore_patterns`、`dataset=True`；批量下载可循环调用并逐项捕获异常。

### HuggingFace CLI（镜像）

```bash
pip install -U huggingface_hub
export HF_ENDPOINT=https://hf-mirror.com

huggingface-cli download --resume-download <org/model> --local-dir ./models/<name>
huggingface-cli download --repo-type dataset --resume-download <org/dataset> --local-dir ./data/<name>
```

- `--resume-download` 用于断点续传；数据集用 `--repo-type dataset`。

### hfd 工具

```bash
wget https://hf-mirror.com/hfd/hfd.sh
chmod a+x hfd.sh
export HF_ENDPOINT=https://hf-mirror.com

./hfd.sh <org/model> --local-dir ./models/<name>
./hfd.sh <org/dataset> --dataset --local-dir ./data/<name>
```

- 私有/gated：`./hfd.sh <org/model> --hf_username <user> --hf_token <token>`（凭据风险见下节）。
- `hfd.sh` 来自远端 URL，下载后应先审阅内容再决定是否赋予执行权限；不要把未审阅脚本直接执行。

### Git LFS

```bash
git lfs install
git clone https://www.modelscope.cn/<owner>/<model>.git     # ModelScope 公开模型
git clone https://huggingface.co/<owner>/<model>            # HuggingFace 公开模型
GIT_LFS_SKIP_SMUDGE=1 git clone https://huggingface.co/<owner>/<model>  # 只取 LFS 指针
```

- `GIT_LFS_SKIP_SMUDGE=1` 适合先拉取仓库结构/小文件；后续再 `git lfs pull` 取大文件。注意 `plan.py` 的 git 分支用 `model_id.startswith("meta-")` 决定用 huggingface.co 还是 modelscope.cn 地址，这是一个启发式，非 `meta-` 前缀的 HF 模型会被拼成 modelscope 地址，需人工核对。
- 快速选择参考（source-v1）：小模型（<1GB）可用 CLI；大模型（>1GB）可用 git clone + LFS；国内网络用 ModelScope 或 HF 镜像站；追求稳定高速用 hfd；需要程序化处理用 Python SDK。

## 私有模型认证与凭据反例

- ModelScope 私有模型：`modelscope login --token <TOKEN>`，或 SDK `api = HubApi(); api.login('<TOKEN>')`，再 `snapshot_download(model_id='<org/model>')`。
- HuggingFace gated 模型：`huggingface-cli download --token <TOKEN> --resume-download <org/model> --local-dir <dir>`，或 hfd 的 `--hf_username`/`--hf_token`。

> **反例（凭据泄露风险）**：`plan.py` 直接把 `access_token` 拼进命令字符串（`modelscope login --token ...`、`huggingface-cli ... --token ...`、`./hfd.sh ... --hf_token ...`），source-v1 的示例也把 token 写在命令行参数里。把 token 放 argv 会进入 shell history、进程列表、CI 日志或生成计划 JSON；不要把 `plan.py` 的输出原样写入日志/制品库。实际使用优先交互式登录、环境变量或受保护凭据文件，并在任何输出中脱敏（例如仅显示前缀/掩码）。

## 镜像、缓存、代理与线程环境变量

| 变量 | 来源与语义 |
|---|---|
| `HF_ENDPOINT` | HuggingFace 端点，国内建议 `https://hf-mirror.com` |
| `MODELSCOPE_CACHE` | ModelScope 缓存目录；source-v1 写默认 `~/.cache/modelscope/hub`，WIKI 示例 `<cache_dir>`，preflight 脚本则用 `${MODELSCOPE_CACHE:-$HOME/.cache/modelscope}` |
| `MODELSCOPE_DOWNLOAD_THREAD_NUM` | 下载线程数，WIKI 故障排查写默认 4，建议调到 8 |
| `HTTP_PROXY` / `HTTPS_PROXY` / `http_proxy` / `https_proxy` | 代理配置；preflight 按大写优先、再小写依次检查 |
| `NO_PROXY` | 不代理列表（网络诊断脚本会打印） |

- WIKI 的代理章节提供交互式 `scripts/setup_proxy.sh`（会持久化到 `~/.bashrc` 并支持 pip 镜像源）以及 Python 内设置 `HTTP_PROXY`/`HTTPS_PROXY` 的片段。
- WIKI 的 SSL 章节给出内网禁用验证的 Python 片段（`ssl._create_unverified_context` + `urllib3.disable_warnings`）。这只能作为受控内网临时排障手段，不要写入通用下载脚本或长期凭据环境。
- 缓存路径在来源材料间存在不一致：source-v1 记录默认 `~/.cache/modelscope/hub`，preflight 检查的是 `$HOME/.cache/modelscope`（没有 `/hub`）。清理/统计磁盘前先确认实际 `MODELSCOPE_CACHE` 与安装版本。

## 下载前置检查与网络诊断脚本

### `run_preflight_check.sh`

检查项与判定：

1. **Python 环境**：要求 Python 3.7+（解析主/次版本）。
2. **ModelScope 安装**：`python3 -c "import modelscope"`；缺失提示 `pip install modelscope`。
3. **代理配置**：检查 `HTTPS_PROXY`、`https_proxy`、`HTTP_PROXY`、`http_proxy`；未配置为 WARN。
4. **网络连接**：`timeout 15 curl -k -s -o /dev/null -w "%{http_code}" https://www.modelscope.cn`，HTTP 200/301/302 为 PASS；`000` 判连接超时 FAIL；其他状态 FAIL。
5. **SSL 证书**：Python `ssl.create_default_context()` 连接 `www.modelscope.cn:443`；`OK` PASS，`CERT_FAIL`/`TIMEOUT`/异常为 WARN。
6. **磁盘空间**：取当前目录分区可用空间（KB 转 GB）；>=100GB PASS，50–99GB WARN，10–49GB WARN，<10GB FAIL。
7. **缓存目录**：`${MODELSCOPE_CACHE:-$HOME/.cache/modelscope}`；存在则显示 `du -sh` 大小，不存在提示将创建。

退出逻辑（L215–L254）：FAIL>0 打印修复建议并 exit 1（提示可 `SKIP_PREFLIGHT=1` 跳过，仅应急）；WARN>0 时用 `read -p "是否继续下载？(yes/no): "` 等待输入，非 yes 则 exit 1——**在非交互 CI/脚本里会阻塞或读到 EOF**；全部通过 exit 0。

### `run_network_diagnose.sh`

诊断顺序：

1. 打印 `HTTP_PROXY`/`HTTPS_PROXY`/`http_proxy`/`https_proxy`/`NO_PROXY`/`PYTHONPATH`。
2. DNS：优先 `host www.modelscope.cn`，否则 `nslookup`。
3. 连通性：ICMP `ping -c 2 -W 3`、TCP 443（`nc -zv` 或 bash `/dev/tcp`）。
4. HTTP：直连 `curl -k` 与代理 `curl -k --proxy` 的 HTTP 码，以及 `curl -k` 响应时间（>15s 超时）。代理展示使用 `sed 's|//[^@]*@|//***@|'` 脱敏并截断 60 字符。
5. SSL 证书：`openssl s_client -connect ...:443 -servername ...` 提取 issuer、notAfter、Verify return code。
6. Python SSL：打印 `ssl.OPENSSL_VERSION`，分别测试默认验证（失败打印 `SSLCertVerificationError` 原因）和禁用验证（`ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE`）。
7. 诊断建议：无代理且直连非 200 时提示配置代理；证书验证失败提示安装 CA 或 `export PYTHONSSLVERIFY=0`；网络不通提示防火墙；下载速度建议 `MODELSCOPE_DOWNLOAD_THREAD_NUM=8`。

> **安全注意**：preflight 与 diagnose 的 HTTP 探测均使用 `curl -k`，HTTP 200/301/302 只代表应用层可达，**不代表 TLS 证书验证通过**；preflight 展示代理变量时只截断前 50 字符而未脱敏 `user:pass@`（diagnose 有脱敏），共享屏幕/日志时注意。

## SHA256 校验脚本与边界

`run_check_sha.sh <DIR>`：

- 参数校验：缺 `DIR` 或目录不存在 → exit 1。
- 校验文件：`${DIR}/.sha256sum`；若不存在则运行 `sha256sum "$DIR"/* > "$SHA256_FILE"` 生成（输出“包含 N 个文件的校验值”）。该 glob 只匹配顶层非隐藏条目，普通文件与子目录都会进入；若顶层有子目录，GNU `sha256sum` 会对目录报错并可能因 `set -e` 中断。
- 执行 `sha256sum -c "$SHA256_FILE"`，全部通过 exit 0，否则打印部分文件校验失败并 exit 1；`set -e` 生效。

边界与反例：

- 只 glob 顶层 `"$DIR"/*`：不递归、不包含点文件；但顶层条目不限于普通文件，子目录也会被 glob 匹配，GNU `sha256sum` 会报目录错误并可能因 `set -e` 中断。
- `.sha256sum` 内路径包含调用时传入的 `DIR` 前缀（相对或绝对）：换工作目录或移动目录后 `sha256sum -c` 会找不到文件；应固定从同一相对位置校验或重新生成。
- 首次生成时若下载本身不完整/被截断，后续校验只能证明“本地自洽”，无法证明与远端仓库一致；需要源站/上游哈希或签名做根信任。
- 脚本不校验 `.sha256sum` 自身真实性。

## 参数量估算：公式、精度映射与脚本实现

### 公式与精度映射（WIKI.md）

```
参数量(B) = 模型文件总大小(GB) / 每参数字节数
```

| 精度 | 字节/参数 | 文件标识 | 说明 |
|---|---:|---|---|
| FP32 | 4.0 | `*FP32*` | 全精度 |
| BF16/FP16 | 2.0 | `*BF16*`, `*FP16*` | 半精度 |
| W8A8Z/W8A8 | 1.0 | `*W8A8*` | 8 位权重/激活 |
| W4A8/Q4 | 0.5 | `*W4A8*`, `*Q4*` | 4 位权重/8 位激活 |

示例（按公式）：BF16 14 GiB 权重 → 14/2 = 7B；BF16 27 GiB → ≈13.5B；W8A8 397 GiB → ≈397B；Q4 16 GiB → 32B。

### `run_report_param.sh` 的实现细节

- **权重文件匹配**：`find "$MODEL_DIR" -type f \( -name "*-of-*.safetensors" -o -name "model*.safetensors" -o -name "pytorch_model*.bin" -o -name "*.gguf" \)`（递归查找）。
- **精度识别**：只取遍历到的**第一个权重文件**的 basename，转大写后匹配：
  1. `*FP32*` → 4.0 / FP32
  2. `*BF16*` 或 `*FP16*` → 2.0 / BF16/FP16
  3. `*W8A8Z*` 或 `*W8A8*` → 1.0 / W8A8Z/W8A8
  4. `*FP8*`、`*INT8*`、`*Q8*` → 1.0 / FP8/INT8
  5. `*W4A8*`、`*Q4*`、`*Q4_8*`、`*4BIT*`、`*INT4*` → 0.5 / W4A8/Q4
  6. 其余 → 默认 2.0 / “BF16/FP16 (Default)”
- **计算**：对每个匹配文件取字节大小（macOS 用 `stat -f%z`，Linux 用 `stat -c%s`），累加后 `SIZE_GB = bytes / 1024^3`（GiB，保留 2 位小数）、`SIZE_TB = bytes / 1024^4`，`PARAMS_B = bytes / 1024^3 / BPP`。
- **输出分档**：`<1B`、`1-7B`、`7-13B`、`13-34B`、`34-70B`、`>70B`；输出“权重文件数量/模型总大小/数据精度/推测参数量”。
- **目录遍历**：遍历 `"$BASE_DIR"/*/` 下一级子目录；`MODEL_COUNT=1` 时只打印该模型报告；`MODEL_COUNT=0` 时把 `BASE_DIR` 当单个模型；`>1` 时打印汇总表（总计只汇总大小，不汇总参数量）。

## 参数量估算的反例与误差来源

- **混合精度误判**：精度只由第一个权重文件名决定。若模型分片为 `model-00001-of-00010.safetensors`（无精度标识）但实际是 FP8，或者 embed/lm_head 为 BF16 而线性层为 FP8，会被统一按第一个文件（常见为默认 2.0）估算，结果可差 2 倍。
- **量化 scale 与 padding**：W8A8 实际权重字节通常大于 1 byte/param（还需 scale/zero-point、对齐 padding）；W4A8/Q4 同理。`bytes / BPP` 得到的参数量会受这些开销影响，并非真实可训练参数量。
- **文件名约定依赖**：匹配是大小写不敏感的子串匹配。GGUF 的 `Q4_K_M` 与 `IQ4_XS` 都含 `Q4` 子串，会命中 `*Q4*` 按 0.5 计；`Q5_K_M`、`Q6_K` 等不含任何模式的命名才落到默认 2.0，可能误判。`model*.safetensors` 也可能把带 `model` 前缀的适配器权重计入，需确认目录内容。
- **未纳入文件**：config、tokenizer、processor、chat template、index JSON 等不计入总大小；这与“模型文件总大小”公式一致，但和磁盘实际占用不同。
- **共享权重/tied embeddings**：文件里只保存一份共享权重，按体积/字节数换算得到的是“存储参数”，不是架构概念上（如 embedding 与 lm_head 各算一份）的参数量。
- **GiB vs GB**：脚本用 1024^3 且界面标 GB（实际是 GiB），与十进制 GB 换算相差约 7.4%；跨工具对比时注意单位。
- **缓存目录不一致**：source-v1 写 `~/.cache/modelscope/hub`，preflight 用 `$HOME/.cache/modelscope`；脚本统计的是传入目录，不读缓存约定。

## 失败模式、安全注意与证据边界

- **下载失败常见原因**（source-v1 异常表 + WIKI 故障排查）：模型 ID 不存在（确认 `组织/模型名`、大小写）；网络超时（检查代理、DNS、防火墙，跑 `run_network_diagnose.sh`）；权限不足（需要 token，注意凭据泄漏禁令）；磁盘空间不足（`df -h`、清理缓存或换 `--local_dir`）；下载中断（重新运行续传、检查日志 `grep -i "error\|fail"`，大模型可用循环重试脚本）。
- **非交互阻塞**：preflight 在 WARN 时 `read -p` 等待输入，自动化任务应预先消除 WARN 或在受控环境下显式处理，不要默默期待它自行结束；`SKIP_PREFLIGHT=1` 只是绕过检查，不解决根本问题。
- **TLS 降级风险**：preflight/diagnose 的 `curl -k`、Python 禁用证书验证、`PYTHONSSLVERIFY=0` 都会关闭证书校验；仅在确认内网代理/自签 CA 场景下临时用，长期方案是安装可信 CA。
- **凭据输出**：不要把 token 写进命令行、JSON 计划、日志或卡内容；preflight 代理展示未脱敏，分享终端输出前手动清理。
- **校验边界**：`run_check_sha.sh` 只证明本地 `.sha256sum` 与当前文件一致；首次生成不完整会导致“自洽但残缺”。需要远端完整性时使用模型仓库提供的哈希/签名或重新下载比对。
- **证据边界**：本文全部来自源仓 skill 文档与脚本的静态阅读（doc/code 级），未在离线环境中联网执行下载、校验或参数报告，也未绑定任何硬件平台或性能结论；脚本行为可能随版本变化，使用前先读当前仓库版本。

### 固定来源边界与未核实项（正文显式保留）

- **未联网且未实测**：未在真实模型目录上执行下载、校验或参数量脚本；所有命令、脚本行为与示例数值均为固定源仓文档/脚本的静态事实与示例计算，无真实运行输出。
- **缓存路径记载不一致**：preflight 的默认路径 `${MODELSCOPE_CACHE:-$HOME/.cache/modelscope}` 与 source-v1 记载的 `~/.cache/modelscope/hub` 不一致，需按实际安装版本确认。
- **参数量启发式未处理项**：估算未处理混合精度、tied/shared weights、量化 scales/zero-points、safetensors 元数据与 GGUF 量化类型细分，且只取第一个权重文件名判定精度；结果只是体积启发式，不代表真实架构参数量或显存占用。
- **固定源仓版本边界**：本卡只覆盖固定源仓 `metax_atomic_skills` 的文档与脚本版本，未验证源仓之外 ModelScope/HF CLI 的不同版本行为或认证机制变化，也不绑定任何硬件平台。

## 相关卡

- [vLLM-MetaX 模型级 override 与源码判读速查](../../vllm/guides/model-support-and-overrides.md)
- [模型 PR 优化历史知识库总览](../../models/concepts/model-pr-optimization-history.md)
- [Qwen3.5 与 Qwen3-8B 固定版本静态分析](../../models/guides/qwen3-5-vllm-metax.md)
- [GLM-5.3-Flash（Glm5Next）固定版本规格约束与支持边界](../../models/guides/glm-5-3-flash-vllm-metax.md)
- [Kimi-K3 / K3.1 固定版本源码接口、兼容补丁与支持边界](../../models/guides/kimi-k3-vllm-metax-sglang.md)
