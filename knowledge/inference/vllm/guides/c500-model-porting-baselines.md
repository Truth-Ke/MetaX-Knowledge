---
type: Guide
title: C500 vLLM 模型迁移基线与独立精度核对（Port 快照）
description: 汇总 C500 上 port 历史迁移记录、MetaX vLLM README/Quickstart、Port/OpenAI/Recipes 方法与独立参考核对：覆盖模型迁移矩阵、启动参数与镜像 SHA-256 边界、共享镜像补丁非归因、--generation-config vllm、配方 overlay 差分与 CPU 参考 common_prefix/top5_overlap；全部为 reference_only 历史快照。
tags:
- task.migration
- task.validation
- topic.model_serving
- topic.deployment
- verify.unverified
status: stable
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: port-deepseek-v2-lite-215517
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/port-deepseek-v2-lite-vllm-serving-full-tp1-215517.md
  locator: vllm/metax-c500/port-deepseek-v2-lite-vllm-serving-full-tp1-215517.md
  role: reference
- key: port-deepseek-v2-lite
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/port-deepseek-v2-lite-vllm-serving-full-tp1.md
  locator: vllm/metax-c500/port-deepseek-v2-lite-vllm-serving-full-tp1.md
  role: reference
- key: port-deepseek-v4-1-tp8
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/port-deepseek-v4-1-flash-w4a8-vllm-serving-full-tp8-bf16gather.md
  locator: vllm/metax-c500/port-deepseek-v4-1-flash-w4a8-vllm-serving-full-tp8-bf16gather.md
  role: reference
- key: tune-deepseek-v4-1-context
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/tune-deepseek-v4-1-flash-metax-c500-tp8.md
  locator: vllm/metax-c500/tune-deepseek-v4-1-flash-metax-c500-tp8.md
  role: reference
- key: port-glm-4-5-air-tp4
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/port-glm-4-5-air-vllm-serving-full-tp4-021219.md
  locator: vllm/metax-c500/port-glm-4-5-air-vllm-serving-full-tp4-021219.md
  role: reference
- key: port-glm-45-air-tp8
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/port-glm-45-air-vllm-serving-full-tp8.md
  locator: vllm/metax-c500/port-glm-45-air-vllm-serving-full-tp8.md
  role: reference
- key: port-glm-53-flash-tp8
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/port-glm-53-flash-vllm-serving-full-tp8.md
  locator: vllm/metax-c500/port-glm-53-flash-vllm-serving-full-tp8.md
  role: reference
- key: port-qwen3-4b-tp1
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/port-qwen3-4b-instruct-2507-vllm-serving-tp1.md
  locator: vllm/metax-c500/port-qwen3-4b-instruct-2507-vllm-serving-tp1.md
  role: reference
- key: port-qwen3-8b-031129
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/port-qwen3-8b-vllm-serving-full-tp1-031129.md
  locator: vllm/metax-c500/port-qwen3-8b-vllm-serving-full-tp1-031129.md
  role: reference
- key: port-qwen3-8b-tp1
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/port-qwen3-8b-vllm-serving-full-tp1.md
  locator: vllm/metax-c500/port-qwen3-8b-vllm-serving-full-tp1.md
  role: reference
- key: ref-metax-vllm-readme
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/ref-metax-vllm-readme.md
  locator: vllm/metax-c500/ref-metax-vllm-readme.md
  role: reference
- key: ref-vllm-metax-quickstart
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/ref-vllm-metax-quickstart.md
  locator: vllm/metax-c500/ref-vllm-metax-quickstart.md
  role: reference
- key: guide-port
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/all/guide-port.md
  locator: vllm/all/guide-port.md
  role: reference
- key: ref-vllm-openai-server
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/all/ref-vllm-openai-compatible-server.md
  locator: vllm/all/ref-vllm-openai-compatible-server.md
  role: reference
- key: ref-vllm-recipes
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/all/ref-vllm-recipes.md
  locator: vllm/all/ref-vllm-recipes.md
  role: reference
aliases:
- c500-model-porting-baselines
- C500 vLLM 模型迁移基线
- deepseek-v2-lite C500 TP1
- deepseek-v4-1-flash-w4a8 C500 TP8
- glm-4.5-air C500 port
- qwen3-8b C500 port TP1
- CPU FP32 参考 top5_overlap
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: porting-matrix-c500
  kind: doc
  section: 迁移矩阵与镜像边界
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - port-deepseek-v2-lite-215517
  - port-deepseek-v2-lite
  - port-deepseek-v4-1-tp8
  - tune-deepseek-v4-1-context
  - port-glm-4-5-air-tp4
  - port-glm-45-air-tp8
  - port-glm-53-flash-tp8
  - port-qwen3-4b-tp1
  - port-qwen3-8b-031129
  - port-qwen3-8b-tp1
  locator: vllm/metax-c500/port-deepseek-v4-1-flash-w4a8-vllm-serving-full-tp8-bf16gather.md#L1-L48
  note: C500 迁移矩阵（reference_only 历史快照，直接/打包与独立参考分别核对）。deepseek-v2-lite TP1 vLLM 0.30.0、PyTorch 2.10.0+metax3.9.0.8、Python 3.12.11、DeepseekV2ForCausalLM BF16，上下文 4096、显存 0.9、强制 eager，下载 d174ca84ff4d，镜像 local 02c5c0f75a150691b600967bcffae26cc19cbf481cc0e226611b23898e7436b5（另一份为 local c3d7fff9...、base 02c5c0f7...），独立 cpu-bf16 参考 2/2 前缀 4 token、Top-5 重合 5/5。deepseek-v4.1-flash-w4a8 TP8 bf16gather vLLM 0.30.0、DeepseekV41ForCausalLM BF16/W4A8、上下文 2048、序列上限 1、显存 0.85，下载 60339a0923da；六项补丁（放宽 Hadamard 搜索超时、固定已验证 TileLang 配置、允许 sparse MLA 使用 BF16 KV、按缓存类型选布局、写入补齐 Q 填充、预填充 gather 改直接分页拷贝）须按构建顺序一起检查；沿用 W4A8 权重、BF16 计算、TP8、2048 上下文与 Engram CPU 卸载、54 项模型清单 sha256 91dddd608368f1daa57d3183eedc1c9c9858d3c5b2773ae74f88bbe17cf2a383，镜像 local 901d7a8d...、base 02c5c0f7...，运行环境 MACA 3.9.0.31/vllm-metax 0.30.0；仅验证服务探针（HTTP 200），无独立参考，HTTP 成功不能推导精度。glm-4.5-air TP4/TP8 为 vLLM 0.30.0、Glm4MoeForCausalLM BF16、上下文 4096、显存 0.9、强制 eager，下载 0876fc4bacf0，TP4 镜像 02c5c0f7...、TP8 镜像 local c3d7fff9.../base 02c5c0f7...，独立 cpu-fp32 参考均 2/2 前缀 4、Top-5 5。glm-5.3-flash TP8 为 vLLM 0.30.0、Glm5NextForConditionalGeneration BF16/W8A8、上下文 2048、序列上限 8、显存 0.9、强制 eager，下载 6df7a9b0309e，文本路径显式 BF16 索引缓存但权重仍 W8A8，镜像 c3d7fff9.../base 02c5c0f7...，独立 cpu-fp32-w8a8 参考 2/2 前缀 4、Top-5 5。qwen3-4b-instruct-2507 TP1 vLLM 0.27.0、Python 3.10.10、PyTorch 2.10.0+metax3.8.2.2、MACA 3.8.2.302、transformers 5.17.0、BF16、上下文 4096、强制 eager，下载 2de2439ea21b，镜像 aa62d2e6...，cpu-fp32 参考 2/2 前缀 4、Top-5 5。qwen3-8b TP1 vLLM 0.30.0、PyTorch 2.10.0+metax3.9.0.8、BF16、上下文 4096、显存 0.9、强制 eager，下载 26028140be3e，两份镜像分别 02c5c0f7... 与 local c3d7fff9.../base 02c5c0f7...，cpu-fp32 参考均 2/2 前缀 4、Top-5 5。显式启动选项均为 --trust-remote-code --dtype bfloat16 --enforce-eager --max-model-len 4096（glm-4.5-air 加 --tensor-parallel-size 4/8、--gpu-memory-utilization 0.9；glm-5.3-flash 加 --max-model-len 2048 --tensor-parallel-size 8 --max-num-seqs 8 --gpu-memory-utilization 0.9；deepseek-v4.1-flash 加 --gpu-memory-utilization 0.85 --max-model-len 2048 --max-num-seqs 1 --tensor-parallel-size 8），未列出的默认值需按运行环境核查。
- id: independent-reference-check
  kind: doc
  section: 独立参考与前缀核对
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - guide-port
  - port-deepseek-v2-lite
  - port-glm-53-flash-tp8
  - port-qwen3-4b-tp1
  locator: vllm/all/guide-port.md#L1-L12
  note: 迁移前核对检查点分片、层数、量化方式、分词器与模型类，记录原生启动的框架版本和实际加载路径，先查依赖与模型识别再考虑定向补丁；补丁绑定输入摘要，区分已安装与真正执行。独立参考从第一个 token 起逐位比较，首次不等即停止累计前缀（common_prefix）；首步 Top-5 取两个集合交集大小（top5_overlap）。直接与打包模式各验一次；服务普通/流式响应成功只证明服务路径，缺少参考时不填写精度通过，减层实验不能代替完整模型。本批 Port 记录 direct 与 packed 均达到 common_prefix 4、top5_overlap 5，2/2 条覆盖完整参考序列；参考 dtype 因模型而异（deepseek-v2-lite 为 cpu-bf16，glm-5.3 为 cpu-fp32-w8a8，其余为 cpu-fp32），均未给通用阈值时只列观测。
- id: runtime-stack-and-shared-patch
  kind: doc
  section: 运行栈、共享镜像与配方叠加规则
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - ref-metax-vllm-readme
  - ref-vllm-metax-quickstart
  - port-deepseek-v2-lite
  - port-glm-45-air-tp8
  - port-glm-53-flash-tp8
  - port-qwen3-8b-tp1
  locator: vllm/metax-c500/ref-metax-vllm-readme.md#L1-L12
  note: MetaX vLLM README（2026-12-17 master 快照）开发环境列 Python ≥3.12 且要求 vLLM 与 vllm-metax 版本对应；master 跟随上游，开发/发布分支分开记录，不能反向推断旧镜像 Python（如 v0.27.0 qwen3-4b 镜像为 Python 3.10.10，0.30.0 镜像为 3.12.11）。复核已安装 vllm、vllm-metax、mcoplib、Torch 构建后缀与 MACA 运行时；先查插件发现与扩展导入再跑单请求/小批对照，PyTorch 可用不能证明插件接管执行。Quickstart 发布组合（2026-12-17 latest 快照）：vllm-metax 0.27.0/MACA 3.8.2.x/mcoplib 0.4.12；0.29.0/3.9.0.x/0.4.14；0.30.0/3.9.0.x/0.4.15；0.32.0/3.10.1.x/0.4.16；v0.11.2 后原 _C/_moe_C 移入独立 mcoplib，仓库 csrc 可能不同步。共享镜像补丁非归因：先检查构建配方是否改变 Transformers，再看模型实际执行路径；部分镜像含为其他模型准备的兼容补丁（如 Qwen4 压缩掩码补丁，需校验输入哈希），镜像存在某文件不能单独证明当前模型调用它，不得把共享镜像补丁计作当前模型的算子加速。
- id: recipes-overlay-diff
  kind: doc
  section: 运行栈、共享镜像与配方叠加规则
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - ref-vllm-recipes
  locator: vllm/all/ref-vllm-recipes.md#L1-L12
  note: vLLM Recipes 路径格式 models/<hf_org>/<hf_repo>.yaml；主来源提供基础配置，其他项目可用 overlay 加入设备配置、变体或覆盖项，最终取值取决于覆盖顺序。复用时按模型和变体读取基础值，再列出设备覆盖、运行环境与显式启动参数；记录同名键最终取值及命令行是否识别，重点核对并行度、精度、图策略、批次预算与 KV 缓存；将合并后的配置与已验证基线逐项差分。快照基于 2026-12-17 main 资料，迁移前核对实际版本。
- id: openai-server-generation-config
  kind: doc
  section: 服务接口与生成配置隔离
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - ref-vllm-openai-server
  locator: vllm/all/ref-vllm-openai-compatible-server.md#L1-L12
  note: OpenAI 兼容服务先 GET /v1/models 核对对外模型名；文本补全 POST /v1/completions，聊天 POST /v1/chat/completions（需与分词器适配的聊天模板）；OpenAI 客户端可用 extra_body 传递 top_k 等扩展参数。模型目录 generation_config.json 可能改变默认采样值，隔离影响须在服务端使用 --generation-config vllm 并显式传递温度与长度；比较两次请求时保存模板展开后的 token、停止原因、输出长度与流式拼接结果，避免把采样差异误判为内核误差。基于 2026-12-17 latest 快照。
---
# C500 vLLM 模型迁移基线与独立精度核对（Port 快照）

本卡汇总 C500 上 `port-*` 历史迁移记录、MetaX vLLM README/Quickstart 与 Port/OpenAI/Recipes 方法。所有结果为固定提交 `47faf9358036fd01524cb544ad00fd7fec2eb6c1` 中的 **reference_only 历史快照**，不是本仓设备观测；复用启动参数前须核对模型、并行度、显存、镜像与框架版本。

## 迁移矩阵与镜像边界

| 模型 | 框架/参考 | 并行/上下文/显存 | 下载版本 | 镜像边界（local / base，完整 SHA-256 见来源） | 独立参考与 direct/packed |
|---|---|---|---|---|---|
| deepseek-v2-lite | vLLM 0.30.0；PyTorch 2.10.0+metax3.9.0.8；CPU BF16 | TP1 / 4096 / 0.9 / eager | `d174ca84ff4d` | `02c5c0f7...`；另一份 local `c3d7fff9...` / base `02c5c0f7...` | cpu-bf16；2/2 `common_prefix=4`、`top5_overlap=5` |
| deepseek-v4.1-flash-w4a8 | vLLM 0.30.0；MACA 3.9.0.31 / vllm-metax 0.30.0；BF16 计算 + W4A8 权重 | TP8 / 2048 / 0.85 / 序列上限 1 | `60339a0923da` | local `901d7a8d...` / base `02c5c0f7...` | **仅服务探针 HTTP 200，无独立参考** |
| glm-4.5-air | vLLM 0.30.0；PyTorch 2.10.0+metax3.9.0.8；CPU FP32 | TP4 或 TP8 / 4096 / 0.9 / eager | `0876fc4bacf0` | TP4 `02c5c0f7...`；TP8 local `c3d7fff9...` / base `02c5c0f7...` | cpu-fp32；2/2 `4`、`5` |
| glm-5.3-flash | vLLM 0.30.0；PyTorch 2.10.0+metax3.9.0.8；CPU FP32 W8A8 | TP8 / 2048 / 0.9 / eager / 序列上限 8 | `6df7a9b0309e` | local `c3d7fff9...` / base `02c5c0f7...` | cpu-fp32-w8a8；2/2 `4`、`5` |
| qwen3-4b-instruct-2507 | vLLM 0.27.0；Python 3.10.10；PyTorch 2.10.0+metax3.8.2.2；MACA 3.8.2.302；transformers 5.17.0；CPU FP32 | TP1 / 4096 / eager | `2de2439ea21b` | local `aa62d2e6...` | cpu-fp32；2/2 `4`、`5` |
| qwen3-8b | vLLM 0.30.0；PyTorch 2.10.0+metax3.9.0.8；CPU FP32 | TP1 / 4096 / 0.9 / eager | `26028140be3e` | `02c5c0f7...`；另一份 local `c3d7fff9...` / base `02c5c0f7...` | cpu-fp32；2/2 `4`、`5` |

- 显式启动选项均为 `--trust-remote-code --dtype bfloat16 --enforce-eager --max-model-len 4096`；glm-4.5-air 加 `--tensor-parallel-size 4/8 --gpu-memory-utilization 0.9`；glm-5.3-flash 加 `--max-model-len 2048 --tensor-parallel-size 8 --max-num-seqs 8 --gpu-memory-utilization 0.9`；deepseek-v4.1-flash 加 `--gpu-memory-utilization 0.85 --max-model-len 2048 --max-num-seqs 1 --tensor-parallel-size 8`。未列出的默认值需按运行环境核查。
- 镜像 SHA-256 边界（复用前按 `local_id`/`base_local_id` 核对）：统一/base 镜像 `02c5c0f75a150691b600967bcffae26cc19cbf481cc0e226611b23898e7436b5`；共享补丁镜像 `c3d7fff9c078737cebd719102cf98e97cc3b2e78400d119a8887b675bfad2945`；deepseek-v4.1-flash bf16gather 镜像 `901d7a8dde9373527658c112a70fdb25fd8948727434156154d72039cddd6b3f`；v0.27.0 qwen3-4b 镜像 `aa62d2e67251ef14b4e3434e68fe12a6ca6f512e6b2d1ae6fa93b6189ad8bcb2`。其余记为 `base_local_id` 的行使用统一/base 镜像。
- deepseek-v4.1-flash-w4a8 TP8 bf16gather：六项补丁为放宽 Hadamard 搜索超时、固定已验证 TileLang 配置、允许 sparse MLA 使用 BF16 KV、按缓存类型选布局、写入补齐 Q 填充、预填充 gather 改直接分页拷贝；须按构建顺序一起检查，尤其区分缓存类型与 W4A8 权重。三份 Tune 快照沿用同 54 项模型清单（SHA-256 `91dddd608368f1daa57d3183eedc1c9c9858d3c5b2773ae74f88bbe17cf2a383`）、六项补丁、W4A8 权重、BF16 计算、TP8、2048 上下文与 **Engram CPU 卸载**。该迁移仅验证服务探针（健康、就绪、模型枚举、普通与流式请求 HTTP 200），没有独立参考，HTTP 成功不能推导模型精度。

## 独立参考与前缀核对

- 核对顺序：权重分片与摘要 → 模型类与分词器 → 框架及插件版本 → 直接运行 → 打包运行 → 独立参考；启动成功但只有服务响应时标记为**服务可用**，缺少参考时不填写精度通过；减层实验不能代替完整模型。
- 独立参考规则：从第一个 token 起逐位比较，首次不等即停止并累计 `common_prefix`；首步 Top-5 取参考与目标集合交集大小 `top5_overlap`；直接与打包模式各验一次。没有给出阈值的批次只列观测。
- 本批所有有参考的模型在直接与打包运行均达到 `common_prefix=4`、`top5_overlap=5`（2/2 条覆盖完整参考序列）；`deepseek-v2-lite` 参考为 `cpu-bf16`，`glm-5.3-flash` 为 `cpu-fp32-w8a8`，其余为 `cpu-fp32`，不可互换参考 dtype。

## 运行栈、共享镜像与配方叠加规则

- **Python 与运行栈**：MetaX vLLM README（2026-12-17 master 快照）列开发环境 Python ≥3.12，并要求 vLLM 与 `vllm-metax` 版本对应；master 跟随上游，开发分支与已测试发布分支分开记录。该要求不能反向推断旧镜像的 Python 版本（v0.27.0 的 qwen3-4b 镜像为 Python 3.10.10，v0.30.0 镜像为 3.12.11）。复核已安装的 `vllm`、`vllm-metax`、`mcoplib`、Torch 构建后缀和 MACA 运行时；先查插件发现及扩展导入，再跑单请求和小批对照；只看到 PyTorch 可用不能证明插件接管执行。
- **Quickstart 版本组合**（2026-12-17 latest 快照）：vllm-metax 0.27.0 / MACA 3.8.2.x / mcoplib 0.4.12；0.29.0 / 3.9.0.x / 0.4.14；0.30.0 / 3.9.0.x / 0.4.15；0.32.0 / 3.10.1.x / 0.4.16。v0.11.2 后原 `_C`/`_moe_C` 内核移入独立发布的 mcoplib，仓库内 csrc 可能不同步；符号缺失或 MoE 加载失败先核对三个版本再考虑源码补丁。
- **共享镜像补丁非归因**：先检查构建配方是否改变 Transformers，再检查模型实际执行路径。部分镜像包含为其他模型准备的兼容补丁（如 Qwen4 压缩掩码补丁，需校验输入哈希）；镜像中存在某文件不能单独证明当前模型调用过它，不得把共享镜像补丁计作当前模型的算子加速。
- **配方 overlay 差分**：路径格式 `models/<hf_org>/<hf_repo>.yaml`；基础配置可由其他项目 overlay 叠加设备配置、变体或覆盖项，最终值取决于覆盖顺序。复用时按模型和变体读基础值，再列设备覆盖、运行环境与显式启动参数；记录同名键最终取值及命令行是否识别，重点核对并行度、精度、图策略、批次预算与 KV 缓存，并与已验证基线逐项差分。

## 服务接口与生成配置隔离

- 先 `GET /v1/models` 核对对外模型名；文本补全走 `POST /v1/completions`，聊天走 `POST /v1/chat/completions`（需与分词器适配的聊天模板）；OpenAI 客户端可用 `extra_body` 传递 `top_k` 等扩展参数。
- 模型目录的 `generation_config.json` 可能改变默认采样值；隔离影响须在服务端使用 `--generation-config vllm`，同时显式传递温度和长度。比较请求时保存模板展开后的 token、停止原因、输出长度与流式拼接结果，避免把采样差异误判为内核误差（快照基于 2026-12-17 latest）。

## 相关卡

- [c500-serving-tuning-recipes](c500-serving-tuning-recipes.md)
- [model-support-and-overrides](model-support-and-overrides.md)
- [accuracy-verification-ladder](../../shared/guides/accuracy-verification-ladder.md)
