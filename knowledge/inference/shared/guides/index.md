# 通用推理指南

<!-- BEGIN MANAGED NAVIGATION -->
本目录按任务入口汇总跨框架通用方法与工程接入指南（部分条目为 SGLang/vLLM/LMCache 等适配 companion）：先选优化循环、模型/格式与量化准备，再查精度验证与 Profiling 分析，最后进入自定义算子、测试、产物等工程契约以及服务压测运维；引用前核对适用边界与未决条件。

> 状态（含子目录）：稳定版（stable）31 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 优化循环与证据方法

#### 稳定版（stable）
- [证据驱动的推理优化循环方法学：输入合同、邻接因果、shortlist gate、source_patch/kernel_deep 分流与三条可机检 AC](evidence-driven-optimization-loop.md)

### 模型资产、格式与量化准备

#### 稳定版（stable）
- [模型资产获取工具链与参数量估算（固定源仓静态分析）：ModelScope/HF/hfd/git-lfs、镜像缓存环境变量与体积启发式](model-download-tools-and-param-estimate.md)
- [模型权重格式判定与准备：格式回退链、config/权重裁剪与 TP 复制语义](model-format-detect-and-prep.md)
- [FP8(e4m3) → BF16 模型反量化：脚本机制、block scale_inv 与完整性门禁](fp8-bf16-conversion-deepseek.md)
- [LightCompress / LLMC W8A8 量化流水线：配置库存、配置注入、校准集、执行命令与成功标志](llmc-lightcompress-w8a8-quantization.md)
- [LLMC / LightCompress 量化失败 triage：预量化输入、架构不支持与 OOM(SIGKILL) 特征](quantize-failure-triage.md)

### 正确性验证与精度回归

#### 稳定版（stable）
- [模型正确性验证阶梯：冒烟问答 / 语义判分 / CEval / 固定问答 sanity](accuracy-verification-ladder.md)
- [msprobe 精度对比与 problem dump 工具契约（PrecisionDebugger / compare / CSV / RCA 配置冻结）](msprobe-dump-compare-contract.md)
- [精度回归排查：从输出异常到 problem dump、msprobe compare 与 verdict](precision-regression-msprobe-triage.md)
- [ONNX 工件契约：ABI 检查（strict/batch-compatible）、输出数值比较阈值与导出发布门禁](onnx-output-compare-abi-contract.md)
- [AISBench 评测运行与结果契约：版本钉死 runtime_profile、模板实例化、隔离输出与结果 schema 校验](ais-bench-evaluate-profile.md)

### 自定义算子、测试与产物契约

#### 稳定版（stable）
- [PyTorch 自定义算子接入契约：torch.library.custom_op、register_fake、ctypes 与 Dynamo 编译安全分发](torch-custom-op-contract.md)
- [SGLang 测试执行契约：run_suite 输出锚点、validated CPU 子集、UT_DONE 协议与单测 bundle 发布](sglang-test-execution-contracts.md)
- [LMCache 的 MetaX 适配与构建验证：7 类源码适配规则、env.sh/+maca 版本、wheel 与 c_ops 溯源检查](lmcache-metax-adaptation-and-build.md)
- [Python wheel 产物与加载溯源校验：版本期望、原生扩展摘要与同目录一致性（通用）](wheel-artifact-provenance-checks.md)

### Profiling 采集、Trace 分析与回归

#### 稳定版（stable）
- [vLLM / SGLang Torch Profiler 采集静态契约](torch-profiler-capture-vllm-sglang.md)
- [vLLM 性能采集与 shape capture 静态契约](vllm-profiling-and-shape-capture.md)
- [torch.profiler Chrome trace 离线分析静态契约](torch-profiler-trace-analysis.md)
- [torch.profiler trace 三角分析静态工具契约](torch-profiler-hotspot-pipeline-analysis.md)
- [torch.profiler trace 到逐算子 CSV 聚合静态契约](torch-profiler-op-csv-aggregation.md)
- [vLLM 逐算子 CSV profiling 静态采集契约](vllm-op-profiling-csv.md)
- [Profiling 回归 diff 与诊断报告静态契约](profiling-regression-diff-diagnosis.md)

### 服务、压测与运维

#### 稳定版（stable）
- [推理服务就绪判定与健康检查：端点口径、双探活、致命日志与超时契约](serving-readiness-and-health.md)
- [推理服务启动规划与配置绑定契约：extra_args/ServiceSpec digest、argv 重建与端口归属证明](service-config-binding-and-launch-contract.md)
- [服务启动前显存容量与 TP 整除性预检：阈值、mx-smi 解析与受检维度](serving-vram-tp-precheck.md)
- [vLLM 服务参数推导（通用）：gpu_memory_utilization 公式、TP/PP/DP 候选与 max_model_len 约束](vllm-serve-params-planning.md)
- [推理服务生命周期与清理：供给型/闭环验证、进程组停止、白名单 teardown 与所有权六条件](serving-lifecycle-and-teardown.md)
- [Serving 运行时故障排查：失败签名、阶段判定、显存趋势与修复验收](serving-runtime-failure-triage.md)
- [服务基准压测方法学：warmup/measurement、资格过滤、场景主指标与报告对账](serving-benchmark-methodology.md)
- [Serving 压测命令矩阵与参数预设：sglang.bench_serving / vllm bench serve 与 12/16 组负载网格](serving-benchmark-commands-and-params.md)
- [参数扫描压测受控执行：run/poll 双 JSON、24/21 列 CSV、首组健康门禁与四项核查](benchmark-sweep-operations.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [模型正确性验证阶梯：冒烟问答 / 语义判分 / CEval / 固定问答 sanity](accuracy-verification-ladder.md) — 区分四种输出正确性验证口径的定位、输入输出、判分协议与误用边界：accuracy-smoke-collect 只采集并固化 agent 判定、accuracy-test-run 固定 6 题语义比对、ceval-accuracy-run 选择题正则提取与 accuracy 汇总、sglang-fixed-question-sanity-check 显式 rubric；同时记录 status 与 conclusion 分离、检查点续跑、禁止关键词判分，以及源内默认值/命名冲突。 (`inference/shared/guides/accuracy-verification-ladder`, stable)
- [AISBench 评测运行与结果契约：版本钉死 runtime_profile、模板实例化、隔离输出与结果 schema 校验](ais-bench-evaluate-profile.md) — 依据匹配版本的 AISBench 配置执行一次精度/性能评测或收集已有结果：runtime_profile 八键与 importlib.metadata 版本相等、evidence_refs 可读、accuracy=all/performance=perf 双模式、config_template {{token}} repr 替换与必需映射、argv_template {config_path}/{work_dir}/{mode} 必须含 --mode 与隔离输出目录、run_id 正则与 RUN_EXISTS、结果 glob 相对路径/防 symlink 逃逸、identity_columns 过滤、指标单位方向校验、completeness 与 RESULT_MISSING/RESULT_MISMATCH。 (`inference/shared/guides/ais-bench-evaluate-profile`, stable)
- [参数扫描压测受控执行：run/poll 双 JSON、24/21 列 CSV、首组健康门禁与四项核查](benchmark-sweep-operations.md) — 批量参数扫描压测的可靠执行契约：启动命令本地 timeout 必须 ≥600000ms 以防双状态窗口，启动必须带 --remote；run plan JSON 由启动脚本唯一写入（六必需字段 runner/remote_output_dir/remote_log_file/remote_exit_code_file/remote_summary_csv/remote_aggregate_summary_csv），poll JSON 独立文件禁止覆盖 run plan；--once 幂等快照轮询全量镜像重写详细 24 列 progress CSV 与 21 列聚合 CSV；每 case 默认 1 warmup + 3 measurement 共 4 行，仅成功 measurement 聚合，warmup 失败停 case，无成功行 NO_QUALIFIED_MEASUREMENTS；首组 serve 重试失败全局中止（FIRST_SERVE_GATE_FAILED，stage=first_serve_startup 只收证据），非首组仅记失败行；状态判定 exitcode→FATAL_PATTERNS→ERROR，退出码 0=SUCCESS/RUNNING、1=ERROR/TIMEOUT；重试前四项核查与检查点远端四类产物复验。来源为本地内部 workflow 文档/脚本清单。 (`inference/shared/guides/benchmark-sweep-operations`, stable)
- [证据驱动的推理优化循环方法学：输入合同、邻接因果、shortlist gate、source_patch/kernel_deep 分流与三条可机检 AC](evidence-driven-optimization-loop.md) — 从所引来源材料的单模型优化流程抽取可脱离特定插件/容器复用的通用方法：输入合同与 workload 合法性检查、候选三来源与 adjacency 因果三分类、shortlist 三 gate、source_patch/kernel_deep 分流规则、三条独立可机检 AC（micro-bench、graph-on op 耗时、logit 等价）、dominant shape ≥80% 与 sanity check <10%、两套基线口径、scaffold 4 项 hard exit 与只汇总事实原则；不要求特定插件存在，不含实测结果。 (`inference/shared/guides/evidence-driven-optimization-loop`, stable)
- [FP8(e4m3) → BF16 模型反量化：脚本机制、block scale_inv 与完整性门禁](fp8-bf16-conversion-deepseek.md) — FP8 safetensors 权重按 128×128 block scale_inv 反量化为 BF16 的脚本机制与运行契约：逐 shard 加载反量化、index 重写剔除 *_scale_inv、缺 scale_inv 静默保留 FP8 的风险、脚本不拷贝 config、config+index+分片三重完整性校验与重试/清理纪律。 (`inference/shared/guides/fp8-bf16-conversion-deepseek`, stable)
- [LightCompress / LLMC W8A8 量化流水线：配置库存、配置注入、校准集、执行命令与成功标志](llmc-lightcompress-w8a8-quantization.md) — 通用部分：LightCompress(llmc) W8A8 量化工具契约——配置命名与 2026-05 库存基线、MODEL_TYPE 解析、三级选型与 NEEDS_USER、model.path/calib.path/save.save_path 受控注入与双禁令、pileval 校准数据集主备链、run_llmc_opts.sh 执行与 5 个成功标志、产物确定性选取与错误词表闭环。 (`inference/shared/guides/llmc-lightcompress-w8a8-quantization`, stable)
- [LMCache 的 MetaX 适配与构建验证：7 类源码适配规则、env.sh/+maca 版本、wheel 与 c_ops 溯源检查](lmcache-metax-adaptation-and-build.md) — 整理 lmcache-source-adapt 与 lmcache-build-verify 两个 skill：7 类适配规则（csrc __CUDA_ARCH__ guard 剥离保留 #else、env.sh 模板、requirements 按表注释、setup.py base_version+MACA_AI_VERSION 生成 +maca 版本、CUDAExtension cxx/nvcc 追加 -U__CUDA_NO_HALF_* flags、受管路径与 history/NEEDS_USER 机制），plan/apply 绑定与历史参考 diff，以及构建验证六阶段（env.sh 环境、mx-smi -L、torch cuda 断言、pip wheel --no-deps --no-build-isolation、METADATA Version、lmcache/c_ops 扩展摘要与同目录校验）。 (`inference/shared/guides/lmcache-metax-adaptation-and-build`, stable)
- [模型资产获取工具链与参数量估算（固定源仓静态分析）：ModelScope/HF/hfd/git-lfs、镜像缓存环境变量与体积启发式](model-download-tools-and-param-estimate.md) — 固定源仓文档与脚本的静态分析：汇总 ModelScope/HuggingFace/hfd/git-lfs 下载渠道与命令参数（--model/--dataset/--local_dir/--revision/--include/--exclude、snapshot_download allow/ignore_patterns、huggingface-cli --resume-download、hfd.sh、GIT_LFS_SKIP_SMUDGE）、镜像与缓存环境变量（HF_ENDPOINT=https://hf-mirror.com、MODELSCOPE_CACHE、MODELSCOPE_DOWNLOAD_THREAD_NUM 默认 4）、私有资产登录与凭据反例、.sha256sum 生成/校验、preflight/网络诊断检查项，以及参数量估算公式（体积 GB / 每参字节数）与精度映射及误差边界；不联网或对真实模型目录执行，不覆盖源仓版本之外的 CLI 行为。 (`inference/shared/guides/model-download-tools-and-param-estimate`, stable)
- [模型权重格式判定与准备：格式回退链、config/权重裁剪与 TP 复制语义](model-format-detect-and-prep.md) — 模型进入量化/服务前的准备知识：两套 HF 格式检测规则（BF16/FP16/FP8/BF8/W8A8/AWQ/GPTQ）与三层回退链、模型目录就绪与 manifest 校验、裁剪 config 必须清零 num_nextn_predict_layers、权重裁剪精确 key 规则与 index 生成、vLLM 要求完整张量（TP 复制不预切分）与 config-copy 残留分片清理，以及 TP 整除四键与 vocab 只告警的区别。 (`inference/shared/guides/model-format-detect-and-prep`, stable)
- [msprobe 精度对比与 problem dump 工具契约（PrecisionDebugger / compare / CSV / RCA 配置冻结）](msprobe-dump-compare-contract.md) — 把模型级精度 RCA 的数值证据链固化为契约：vLLM v1 离线推理如何用 msprobe PrecisionDebugger 生成 problem dump、SGLang online dump 的有限请求与回收、msprobe compare 的 -tp/-gp/-o 与 auto step 父目录语义、两套 compare 实现分叉、xlsx→CSV 与 Result 摘要字段、RCA 配置冻结 schema v2 与四类 verdict 优先级、证据归一化与保密边界。 (`inference/shared/guides/msprobe-dump-compare-contract`, stable)
- [ONNX 工件契约：ABI 检查（strict/batch-compatible）、输出数值比较阈值与导出发布门禁](onnx-output-compare-abi-contract.md) — 通用部分：ONNX 单模型 inspect（解析/checker/shape inference 独立事实、initializer 排除）、ABI 身份=name 与 strict/batch-compatible 规则、双 ONNX 与 PyTorch-ONNX 输出比较（显式 output_map、shape 完全相等、max_abs_diff<=atol+rtol*ref_max_abs 且 cosine_distance<=threshold、PASS/FAIL/FAILED 区分）、cosine_distance 角点与指标公式、PyTorch→ONNX 导出 opset 回退 13..9 与发布门禁，以及 provider 改写安全模式。 (`inference/shared/guides/onnx-output-compare-abi-contract`, stable)
- [精度回归排查：从输出异常到 problem dump、msprobe compare 与 verdict](precision-regression-msprobe-triage.md) — 以症状为入口的模型级精度回归排查顺序：固定问答/CEval 口径与 status/conclusion 分离 → 配置冻结与证据归一化 → golden 元数据校验与 problem dump（离线/在线）及工件回收 → msprobe compare 与 CSV 摘要 → 保守 verdict、rank coverage 与有界摘要；含退出标准、回滚和实现分叉反例。 (`inference/shared/guides/precision-regression-msprobe-triage`, stable)
- [Profiling 回归 diff 与诊断报告静态契约](profiling-regression-diff-diagnosis.md) — 两版 trace 类别/keyline diff、n=1 噪声反例、SGLang 可比性/诊断/报告与采集状态机的固定来源静态契约。报告 schema 与固定章节名称是硬件无关的 platforms:any 静态声明；其余范围保持 unknown，不声明设备支持或实测性能。 (`inference/shared/guides/profiling-regression-diff-diagnosis`, stable)
- [LLMC / LightCompress 量化失败 triage：预量化输入、架构不支持与 OOM(SIGKILL) 特征](quantize-failure-triage.md) — 通用部分：LightCompress/transformers 量化失败分诊——错误词表与 PENDING 登记契约、ERR-001 架构不支持（FATAL，禁容器内升级 transformers）、ERR-002 预量化输入（FP8 转 BF16 后重入；AWQ/GPTQ FATAL）、ERR-003 exitcode -9/SIGKILL 或 rendezvous 60s 超时=内存耗尽、未知错误转人工；含处置闭环与反例。 (`inference/shared/guides/quantize-failure-triage`, stable)
- [推理服务启动规划与配置绑定契约：extra_args/ServiceSpec digest、argv 重建与端口归属证明](service-config-binding-and-launch-contract.md) — 汇总 vllm-serve run.py 与 vllm/sglang plan.py 的启动/停止计划规则（action start/stop、launch_mode background/foreground、extra_args 禁覆盖基础旗标且不得重复、runtime_profile 需 engine/tool_version/supported_flags、served_model_id 解析、same-shell nohup/setsid 与进程组 stop）、model-service-ready 的 ServiceSpec/LaunchSpec 配置绑定（5 字段 engine/model_identity/endpoint/served_model_id/configuration 规范 JSON SHA-256、configuration 至少含 6 键（实现只检查存在性，不拒绝额外键）、ensure 重建 argv 比对与 reserved keys、/v1/models data[].id 含 expected_model 否则 MODEL_MISMATCH、/proc socket inode ∩ /proc/net/tcp{,6} LISTEN(0A) 端口归属证明、日志 domain+sha256+bytes 引用完整性、http/https 禁 userinfo、timeout 有限正数前置拒绝、超时保留 handle），以及 t-step3 SGLang 参考的通用端口选择 30000..30005 ss -ltnH、poller 状态机、300s possibly_stalled/1800s 决策、exit 137/-9+oom_kill_delta>0→CONTAINER_MEMORY_OOM 与原子 exitcode。来源为本地内部 workflow 文档/脚本清单。 (`inference/shared/guides/service-config-binding-and-launch-contract`, stable)
- [Serving 压测命令矩阵与参数预设：sglang.bench_serving / vllm bench serve 与 12/16 组负载网格](serving-benchmark-commands-and-params.md) — 两引擎压测命令形态与参数口径：SGLang 矩阵 skill 用 python3 -m sglang.bench_serving --backend sglang + --dataset-name random-ids（避免会隐式下载 ShareGPT 的 random），plan 默认 --request-rate 5；bench-serving-run 脚本则用 --dataset-name random + 显式 --dataset-path，二者差异单独标注；vLLM 用 vllm bench serve --backend openai --ignore-eos --metric-percentiles 95,99；单配置必填字段与 tp_size<=可见卡数校验、visible_devices 逗号分隔；bench_default 12 组/bench_high 16 组（高并发 128/128，num_prompts=max_concurrency×5）与 106 模型映射快照（91 default/15 high，内部快照非规范）；匹配链 exact→去组织前缀→NEEDS_USER，默认预设不自动回退；CLI capability scan（--help=all 解析 options/option_names/aliases 三要素非空）；三个覆盖文件与 command_patch set/unset/unset-all 语义、FORBIDDEN={host,port,model} 双向拦截、served-model-name 允许、补丁 sha256 指纹与 PATCH_FINGERPRINT_MISMATCH、canonical 参数归一化。来源为本地内部 workflow 文档/脚本/JSON 清单。 (`inference/shared/guides/serving-benchmark-commands-and-params`, stable)
- [服务基准压测方法学：warmup/measurement、资格过滤、场景主指标与报告对账](serving-benchmark-methodology.md) — 整理 SGLang/vLLM serving benchmark 的测量与判定口径：默认 1 次 warmup + 3 次 measurement（warmup 不入聚合、失败即停该 case）；仅 bench_status=SUCCESS 的 measurement 行参与聚合；资格门槛 request_success_rate>=min_success_rate（默认 0.60，按实参渲染）；7 场景固定主指标且禁止跨场景全局最优；报告按远端 Serving Benchmark Result 块数对账（期望 3×batch-count、幽灵候选/缺真值/空日志 FAIL、PARTIAL 退出码 3）；结果比较固定维度、单位/方向一致、零分母 null+gap；ONNX 预热/同步/partial samples 与吞吐公式；回归报告隔离单 run 后跑 parse_all_tasks.py 且 report.csv 权威；batched_test 证据分级、ModelZoo 对账/规范化/完整性、统一报告 verdict 与量化报告终态。来源为本地内部 workflow 规范/脚本清单。 (`inference/shared/guides/serving-benchmark-methodology`, stable)
- [推理服务生命周期与清理：供给型/闭环验证、进程组停止、白名单 teardown 与所有权六条件](serving-lifecycle-and-teardown.md) — 说明测试服务三类生命周期（供给型保持运行、闭环验证启动→验证→停止、profiling 一次性会话）及 teardown 语义：vLLM teardown 六动作（auto/status-only/kill-serve-only/stop/remove/force-remove）与残留复查命令、auto 成功删容器/中止保留容器仅 kill serve；benchmark-teardown 删除白名单（仅 <REMOTE_RUN_ROOT>/logs，禁删本地输出与 bench-sweep 输出，容器名取自当前 env，内联非空断言且不吞错，残留按 workflow 归属过滤）；sglang-owned-resource-cleanup 六条件（run_id、created_by_this_call、创建时间/类型/不可变 ID/证据、当前 ID 一致、allowed actions、remove_owned 且 removal_authorized）与禁止通配/模糊/前缀批量清理；sglang-service-control 用 pid/pgid/start_time/command_digest 校验归属，SIGTERM→2s→SIGKILL 进程组停止与 STOP_OWNERSHIP_UNPROVEN；docker inspect 五态健康判定与 OOM/异常退出保留现场不 rm/restart；远程 docker/ssh 执行陷阱、容器能力三态与清理结果分类。来源为本地源仓的内部 workflow 文档/脚本清单。 (`inference/shared/guides/serving-lifecycle-and-teardown`, stable)
- [推理服务就绪判定与健康检查：端点口径、双探活、致命日志与超时契约](serving-readiness-and-health.md) — 汇总 vLLM/SGLang 推理服务的就绪与健康判定通用协议：/v1/models（含 model_path 匹配）与 /health、POST /v1/completions 冒烟按引擎×目的分工；host 直连+容器内双探活与裁决 SUCCESS/NEEDS_AGENT/FAILED（rc 0/10/11/12）；致命日志 8 词与代码 tail -120（参考文档“前 120 行”冲突，以代码为准）；300s 日志静止/1800s 阶段/2h 墙钟超时与轮询节奏；SGLang 进程组 SIGTERM→30s→SIGKILL 与 vLLM 单 PID 停止差异；model-serve-verify 启动/进程匹配/冒烟/清理；extra_args 禁覆盖基础旗标与 served_model_id 解析。来源为本地内部 workflow 规范/脚本清单。 (`inference/shared/guides/serving-readiness-and-health`, stable)
- [Serving 运行时故障排查：失败签名、阶段判定、显存趋势与修复验收](serving-runtime-failure-triage.md) — 面向 SGLang/vLLM 服务启动/推理/OOM/hang 故障的证据化排查流程：冻结镜像/模型/env/参数/workload 后在独立干净容器复现（单次执行，聚合最多三次）；从完整日志提取首个可信主失败（不取最后一行），按规则归一化时间戳/PID/端口/地址/UUID 并区分级联标签（注意 `extract_failure_signature.py` 的 pid/rank/port 归一化只去末位数字，签名可能碰撞或不稳定）；两套阶段枚举（14 阶段/7 阶段）与 watchdog 预算（MODEL_LOAD 1800s、其它 300s，严格大于或 >= 以对应脚本为准）；显存每 10s 采样，≥5 样本、去前 1/3 后单调且净增>1GiB 且>5% 基线才 SUSPECTED_LEAK；前后故障关系 SAME/MOVED_FORWARD/RELATED/DIFFERENT/UNSTABLE；配置修复 A/B/A/B 单变量因果实验 + 独立干净验收与回归 workload；热补丁仅改 candidate site-packages/sglang，FIXED 需目标签名消失+无新 fatal+两组 workload PASS+证据完整。来源为本地内部 workflow 契约清单。 (`inference/shared/guides/serving-runtime-failure-triage`, stable)
- [服务启动前显存容量与 TP 整除性预检：阈值、mx-smi 解析与受检维度](serving-vram-tp-precheck.md) — 部署前两道准入预检：vram-capacity-check 以权重文件字节优先（*.safetensors/*.bin/*.pt/*.pth 总和/1024^3），否则从模型名正则提取 params_b 并按 params_b*2.0*1.2 估算；mx-smi --show-memory 按 GPU 行切卡、只认 ^vram free/total/used（忽略 vis_vram/xtt）、free 优先否则 total-used；按前 min(tp,n) 卡最小可用显存与 sglang_mem_fraction 算预算，weight_ratio>1.0 FAIL、>=0.85 WARN、否则 PASS（PASS/WARN rc0，FAIL/NEEDS_AGENT rc2）；tensor-parallel-divisibility-check 对 num_attention_heads/num_key_value_heads/intermediate_size/moe_intermediate_size 不可整除硬失败（TP_NOT_DIVISIBLE），vocab_size 仅软告警（VOCAB_NOT_DIVISIBLE），缺失键跳过、不得把 config 除以 TP、多模态需先解包 text_config。来源为本地内部 workflow 文档/脚本清单，阈值为启发式而非硬件实测。 (`inference/shared/guides/serving-vram-tp-precheck`, stable)
- [SGLang 测试执行契约：run_suite 输出锚点、validated CPU 子集、UT_DONE 协议与单测 bundle 发布](sglang-test-execution-contracts.md) — 整理 SGLang CPU 测试套件与算子单测的结构化结论契约：parse_run_suite 的 Test Summary 与 FAILED/PASSED 块解析、内置 76 个已验证 CPU 测试文件与上游 76/82 记录、容器守卫与 submit/status 后台状态机、单测 bundle 的必需文件/manifest.json/SHA256SUMS 与原子发布、run_all.py --no-report 与 [UT_DONE] name/op status=PASS|FAIL 分类、结果分析标记与失败分类优先级；只解析既有输出契约，不执行任何测试。 (`inference/shared/guides/sglang-test-execution-contracts`, stable)
- [PyTorch 自定义算子接入契约：torch.library.custom_op、register_fake、ctypes 与 Dynamo 编译安全分发](torch-custom-op-contract.md) — 从 vllm_opt_skill 插件模板与编译安全分发示例抽取的通用 PyTorch 工程契约：torch.library.custom_op/register_fake/mutates_args、ctypes argtypes 与 extern "C" launcher 对齐、TORCH_LIBRARY/PYBIND11_MODULE/CUDAExtension 构建、Dynamo 透明与 disable 策略及报错定位、静态编译期门与运行期回落的两级路由、幂等注册与环境开关、ctypes 直载单测与 us/call 微基准契约。 (`inference/shared/guides/torch-custom-op-contract`, stable)
- [vLLM / SGLang Torch Profiler 采集静态契约](torch-profiler-capture-vllm-sglang.md) — vLLM/SGLang Torch Profiler 采集与离线分析入口的固定来源静态契约：vLLM profiler-config、prefix caching、HTTP 触发与 trace 产物命名，SGLang 环境变量/bench --profile 与 statistic_exp.sh。HTTP 触发协议与 trace 文件命名是硬件无关的 platforms:any 静态声明；其余范围保持 unknown，不声明设备支持或实测性能。 (`inference/shared/guides/torch-profiler-capture-vllm-sglang`, stable)
- [torch.profiler trace 三角分析静态工具契约](torch-profiler-hotspot-pipeline-analysis.md) — vLLM/PyTorch trace 三角分析的固定来源静态源码说明：triage/adjacency/overlap/roofline、融合模式匹配、层时间线与解读限制。产物文件名与 adjacency JSON 字段是硬件无关的 platforms:any 静态声明；其余范围保持 unknown，不声明设备支持或实测性能。 (`inference/shared/guides/torch-profiler-hotspot-pipeline-analysis`, stable)
- [torch.profiler trace 到逐算子 CSV 聚合静态契约](torch-profiler-op-csv-aggregation.md) — torch.profiler trace→逐算子 CSV 聚合的固定来源静态源码契约与反例：cpu_op/kernel 关联、合并键、phase 启发式、GEMM 公式/dtype bug、13 条后端正则+其他兜底与大 trace fallback 缺陷。traceEvents 字段与 9 列 CSV schema 是硬件无关的 platforms:any 静态声明；其余范围保持 unknown，不声明设备支持或实测性能。 (`inference/shared/guides/torch-profiler-op-csv-aggregation`, stable)
- [torch.profiler Chrome trace 离线分析静态契约](torch-profiler-trace-analysis.md) — Chrome/Kineto trace 离线分析的固定来源静态源码契约：GPU 事件判定、类别聚合、busy/idle 区间并、gap/输出字段与 SGLangTraceAggregate v2 证据规则。trace 输入格式与 busy/idle 区间并公式是硬件无关的 platforms:any 静态声明；其余范围保持 unknown，不声明设备支持或实测性能。 (`inference/shared/guides/torch-profiler-trace-analysis`, stable)
- [vLLM 逐算子 CSV profiling 静态采集契约](vllm-op-profiling-csv.md) — vLLM 逐算子 CSV 采集的固定来源静态契约：compile 开/cudagraph 关、online/offline 对齐、profiler-config、9/10 列 CSV 与流水线陷阱。CSV 字段契约是硬件无关的 platforms:any 静态声明；其余范围保持 unknown，不声明设备支持或实测性能。 (`inference/shared/guides/vllm-op-profiling-csv`, stable)
- [vLLM 性能采集与 shape capture 静态契约](vllm-profiling-and-shape-capture.md) — vLLM 双 trace、kernel printf shape capture 与 profile verdict 的固定来源静态脚本契约。内核 printf 日志行格式与解析正则是硬件无关的 platforms:any 静态声明；其余范围保持 unknown，不声明设备支持或实测性能。 (`inference/shared/guides/vllm-profiling-and-shape-capture`, stable)
- [vLLM 服务参数推导（通用）：gpu_memory_utilization 公式、TP/PP/DP 候选与 max_model_len 约束](vllm-serve-params-planning.md) — vLLM serve 参数推导通用工作流规则：符号化 gpu_memory_utilization 公式（变量含义、floor 与上下限判定）、TP/PP/DP 候选约束、max_model_len margin/对齐口径、自然语言选组、最终 5 键与 SKIPPED 复验、脚本 exit 码与 result JSON 判读。MetaX 工作流默认常量、单位归一化、du/heads 输入与具体算例集中维护在 companion serve-params-proposal（本卡只做单向引用，避免双份漂移）；来源为本地源仓的内部 workflow 规范清单，公式是启动前启发式而非 vLLM 源码行为或实测。 (`inference/shared/guides/vllm-serve-params-planning`, stable)
- [Python wheel 产物与加载溯源校验：版本期望、原生扩展摘要与同目录一致性（通用）](wheel-artifact-provenance-checks.md) — 从 lmcache-build-verify 抽出的通用 Python 打包验证规则：pip wheel --no-deps --no-build-isolation 构建、恰一个 wheel、从 .dist-info/METADATA 读取 Version 并与显式期望或规则（如 base+后缀）比对、wheel 内原生扩展（示例 lmcache/c_ops*.so|.pyd）存在性与 sha256、pip install --no-deps --force-reinstall 后 import 校验实际加载扩展摘要与 wheel 一致且包与扩展同目录；构建产物与日志必须在源码树外。适用于任何 Python 原生扩展发布/加载排查。 (`inference/shared/guides/wheel-artifact-provenance-checks`, stable)
<!-- END GENERATED INDEX -->
