---
type: Guide
title: vLLM-MetaX 逐算子 CSV profiling：MACA 后端正则、trace 解析、BLAS 日志路线与 step2 交接
description: vLLM-MetaX（C500）上从 serve+bench --profile 到 profiler_OP_res1_tagged.csv 的规则与缺陷：torch.compile/图捕获铁律、CSV 10 列契约、tag_backend 14 条有序正则、GetProfilerInfo 的合并/phase/FLOPs 公式与多个 bug、gemm-only BLAS 日志路线（MACA_LAUNCH_BLOCKING/MXLOG_LEVEL、ProcessLog_GetSize 22 列）、脚本漂移及 step2 交接契约；均为源仓静态切片，未运行复测。
tags:
- task.optimization
- task.validation
- task.testing
- topic.performance
- topic.tooling
- topic.operators
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: gemm-readme
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/README.md#L1-L102
  role: reference
- key: profiler-skill
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/SKILL.md#L1-L44
  role: reference
- key: profiler-manual
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/references/profiler_manual.md#L1-L88
  role: reference
- key: step01-profile
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/references/step01_profile.md#L1-L25
  role: reference
- key: test-notes
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/references/测试说明文档.md#L1-L95
  role: reference
- key: common-env
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/common_env.sh#L1-L90
  role: constraint
- key: online-serve
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/online_serve.sh#L1-L28
  role: implementation
- key: online-bench
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/online_bench.sh#L1-L30
  role: implementation
- key: offline-sh
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/offline.sh#L1-L34
  role: implementation
- key: allshape-ana
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/ana_shape.sh#L1-L56
  role: implementation
- key: tag-backend-main
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/tag_backend.py#L50-L204
  role: implementation
- key: getprofiler-json
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L148-L296
  role: implementation
- key: getprofiler-merge
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L298-L403
  role: implementation
- key: getprofiler-save
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L405-L513
  role: implementation
- key: getprofiler-extract
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L515-L660
  role: implementation
- key: getprofiler-stream
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L662-L740
  role: implementation
- key: getprofiler-main
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L999-L1028
  role: implementation
- key: example-summary
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/references/example_backend_summary.txt#L1-L46
  role: example
- key: gemmshape-ana
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/gemmshape_script/ana_shape.sh#L1-L35
  role: implementation
- key: gemmshape-readme
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: profile_gemmshape/README.md#L1-L4
  role: reference
- key: gemmshape-run
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: profile_gemmshape/run.sh#L1-L9
  role: constraint
- key: gemmshape-ana-sh
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: profile_gemmshape/ana_shape.sh#L1-L1
  role: implementation
- key: processlog
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: profile_gemmshape/ProcessLog_GetSize.py#L24-L198
  role: implementation
- key: profile-dual
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: profile_gemmshape/run_vllm_profile_dual.sh#L1-L197
  role: implementation
- key: gen-case-skill
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/SKILL.md#L1-L48
  role: reference
- key: step02-gen
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/step02_gen.py#L47-L227
  role: implementation
- key: template-test-cu
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/src/tmp_test.cu#L38-L405
  role: implementation
- key: run-two-csv
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/run_two_csv.sh#L1-L116
  role: implementation
aliases:
- vllm-gemm-op-profiling-csv
- profiler_OP_res1_tagged.csv
- tag_backend 14 条正则
- vLLM MetaX profiling CSV
- ProcessLog_GetSize blasGemmEx
- profile_gemmshape
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: capture-iron-rule-and-env
  kind: config
  section: 采集铁律、在线/离线脚本与默认负载
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - profiler-skill
  - profiler-manual
  - common-env
  - online-serve
  - online-bench
  - offline-sh
  - test-notes
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/common_env.sh#L53-L89
  note: 采集铁律为 torch.compile 开、cudagraph 关（cudagraph_mode=NONE + ENFORCE_EAGER=0），禁用 --enforce-eager；online/offline 脚本共用 common_env 的负载与五个 MACA/TRITON 环境变量，具体参数与脚本漂移见正文。
- id: csv-contract-and-tag-rules
  kind: code
  section: CSV 契约、tag_backend 14 条有序规则与已知缺陷
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - profiler-skill
  - profiler-manual
  - step01-profile
  - allshape-ana
  - tag-backend-main
  - example-summary
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/tag_backend.py#L50-L204
  note: tag_backend.py 以 gpu + cpu 名为 haystack，按 14 条有序正则追加 backend 列并生成 10 列 tagged CSV；规则顺序、summary 文件名差异与默认 phase 启发式见正文。
- id: getprofilerinfo-parse-metrics-and-bugs
  kind: code
  section: GetProfilerInfo 合并键、phase/维度/FLOPs 公式与静态缺陷
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - getprofiler-json
  - getprofiler-merge
  - getprofiler-save
  - getprofiler-extract
  - getprofiler-stream
  - getprofiler-main
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L298-L660
  note: GetProfilerInfo_FromLargeFile_opt.py 按 5 元组键合并 kernel 事件并输出 phase、维度、FLOPs/TFLOPS 与带宽；output dtype 分支使 output_data_size 未定义、第二遍历复用 name、回退函数引用未定义名称等静态缺陷见正文。
- id: blas-log-route-and-processlog
  kind: code
  section: gemm-only BLAS 日志路线与 ProcessLog_GetSize
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - test-notes
  - gemmshape-run
  - gemmshape-readme
  - gemmshape-ana-sh
  - processlog
  - gemmshape-ana
  locator: profile_gemmshape/ProcessLog_GetSize.py#L24-L198
  note: gemm-only 路线在采集时开 MACA_LAUNCH_BLOCKING=1 与 MXLOG_LEVEL=err,MCBLAS=info,MCBLASLT=info，由 ProcessLog_GetSize.py 解析 BLAS 日志为 22 列 CSV；marlin 空段、grep 缺 (LT)?、-re/-wb 边界见正文。
- id: wrapper-scripts-and-drift
  kind: code
  section: run_vllm_profile_dual 与 run_two_csv 的默认值/漂移
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - profile-dual
  - run-two-csv
  - profiler-manual
  - online-bench
  locator: profile_gemmshape/run_vllm_profile_dual.sh#L1-L197
  note: run_vllm_profile_dual.sh 默认负载为 1024/512/16/gpu-mem 0.6，--cuda-graph off 会追加 --enforce-eager；run_two_csv.sh 跑 OFF/ON 两遍并把 trace 解析成 tagged CSV，online_bench.sh 仍调用旧 vendored benchmark。
- id: step2-handoff-summary
  kind: code
  section: 与 step2（gemm-gen-case）的交接摘要
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - gen-case-skill
  - step02-gen
  - template-test-cu
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/step02_gen.py#L69-L191
  note: step02_gen.py 从 tagged CSV 过滤 aten::mm/addmm、backend=mcBLAS、gemm/gemv 行，按 (kernel,M,N,K,phase) 聚合并生成单测目录与 .meta；LAYER_BY_KN、MxKxN 解析及与 step4 的字段缺口见正文。
- id: profiling-boundary
  kind: doc
  section: 证据边界与未验证事项
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - gemm-readme
  - profiler-manual
  - example-summary
  - processlog
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/references/profiler_manual.md#L1-L88
  note: 来源为 vllm-profiler-csv、profile_gemmshape 与 step02_gen 的源仓文档/脚本切片，未运行采集、解析或端到端对比；示例数值与源文“实测”措辞不构成本卡实测。
---
# vLLM-MetaX 逐算子 CSV profiling：MACA 后端正则、trace 解析、BLAS 日志路线与 step2 交接

## 核心结论

- step1 的硬约束是 torch.compile 开、cudagraph 关且禁用 `--enforce-eager`；日志/trace 产物经 `allshape_script/ana_shape.sh` 解析为 9 列 `profiler_OP_res1.csv`，再由 `tag_backend.py` 追加 `backend` 成为 10 列 `profiler_OP_res1_tagged.csv`。
- `tag_backend` 是 14 条有序正则（haystack=`gpu + cpu`）；`GetProfilerInfo` 存在 output dtype 分支、第二遍历复用 `name` 与回退函数引用未定义变量等静态缺陷；gemm-only BLAS 日志只作 `aten::mm/addmm` 行的交叉验证。
- 下游 step2 只消费 `aten::mm/addmm` + `backend=mcBLAS` 的 GEMM 行；排查采集/CSV/类别/trace-report 门时跳转 [profiler-gemm-shape-and-trace-gates](../../../kernel/shared/runbooks/profiler-gemm-shape-and-trace-gates.md)，流程闭环见 [vllm-gemm-optimization-loop](../../../kernel/shared/guides/vllm-gemm-optimization-loop.md)。

## 采集铁律、在线/离线脚本与默认负载

源仓 step1 `vllm-profiler-csv` 的目标是产出一份逐算子 CSV `profiler_OP_res1_tagged.csv`，再交给 step2 `gemm-gen-case`。

**铁律**（`profiler_manual.md:35-40`、`common_env.sh:53-62`、`SKILL.md:12-14`）：

- **torch.compile 开、cudagraph 关**：`COMPILATION_CONFIG='{"cudagraph_mode":"NONE"}'`、`ENFORCE_EAGER=0`。
- **绝不能用 `--enforce-eager` 关图**：它会连编译一起砍掉，导致 profiler 看到原生 `_C::` 核，而不是上线一致的 triton 融合核（rms/silu/rope），挑出来的 shape 就会错。只有上线本身也是 eager 时才设 `ENFORCE_EAGER=1`。
- 主采集时 `MACA_LAUNCH_BLOCKING` 与 `MXLOG_LEVEL` 保持关闭（`common_env.sh:35-36` 设置为 0/注释），它们只用于 gemm-shape 交叉验证路线；开着会串行化 launch 或打 BLAS 日志、扭曲计时。

脚本结构（`common_env.sh`、`online_serve.sh`、`online_bench.sh`、`offline.sh`）：

| 路径 | 命令 | 产物/说明 |
|---|---|---|
| 在线（默认） | `online_serve.sh`（终端 A） | `vllm serve`，带 `--compilation-config`、`--profiler-config`，stdout tee 到 `output_<tag>_online/profile_stdout.txt` |
| 在线压测 | `online_bench.sh`（终端 B） | 调用 vendored `benchmark_serving.py --profile`，`MAX_CONCURRENCY` 默认等于 `NUM_PROMPTS`（想复现小 batch decode 改回 4） |
| 离线（补充） | `offline.sh` | `vllm bench throughput --profile`，走同一份 `common_env.sh` 变量 |
| 解析 | `allshape_script/ana_shape.sh` | 阶段1 `GetProfilerInfo_FromLargeFile_opt.py` → `profiler_OP_res1.csv`；阶段2 `tag_backend.py` → `profiler_OP_res1_tagged.csv` + summary |

- `online_serve.sh` 的 `vllm serve` 参数包含 `--trust-remote-code`、`--max-model-len`、`--max_num_batched_tokens`、`--port`、`--gpu_memory_utilization`、`--no-enable-prefix-caching`、`eager_flag`/`attn_flag`（由 `common_env.sh` 按 `ENFORCE_EAGER`/`ATTENTION_BACKEND` 生成）以及 `--compilation-config`、`--profiler-config`；`common_env.sh` 的 `profiler_config_json()` 组合 `torch_profiler_dir`、`torch_profiler_use_gzip`、`torch_profiler_record_shapes`。

默认负载与开关（`common_env.sh:40-78`、`online_bench.sh:16`）：`INPUT_LEN=128`、`OUTPUT_LEN=256`、`NUM_PROMPTS=10`、`MAX_CONCURRENCY=NUM_PROMPTS`、`MAX_MODEL_LEN=16384`、`MAX_NUM_BATCHED_TOKENS=8192`、`GPU_MEM_UTIL=0.92`、`PORT=7013`、`PROFILER_RECORD_SHAPES=true`、`PROFILER_USE_GZIP=false`；五个必须与上线一致的 MACA/TRITON 环境变量：`MACA_SMALL_PAGESIZE_ENABLE=1`、`MACA_DIRECT_DISPATCH=1`、`TRITON_DISABLE_MACA_OPT_MMA_PREFETCH=1`、`TRITON_ENABLE_MACA_COMPILER_INT8_OPT=True`、`TRITON_ENABLE_ELEMENTWISE_PK_FMA_OPT=True`。

模板/注释注意：

- `common_env.sh:24-34` 的 `MODEL`/`MODEL_TAG`/`MACA_LAUNCH_BLOCKING`/`MXLOG_LEVEL` 使用占位或注释示例；模型路径是环境相关占位，本卡未复制任何本地路径。`common_env.sh:30-33` 注释称新版 vLLM 改用 `--attention-backend`，并称当前 MetaX 构建强制 `FLASHINFER` 会因缺 `do_kv_cache_update` 崩（且注释有 `⚠️` 警告）；这是源文注释，本卡未复测。
- `测试说明文档.md` 顶部 `<!-- ... -->` 注释块（1-59 行）内第 1-18 行的测试要求：抓 shape 时跑 random batch-size/输入长度、output 固定为 10（与默认 `OUTPUT_LEN=256` 不同）。第 61-95 行的正式 Markdown 正文只说明在线/离线流程与 gemm-only 环境变量（`MACA_LAUNCH_BLOCKING=1` 与 `MXLOG_LEVEL=err,MCBLAS=info,MCBLASLT=info`），未把注释要求写成启用默认值。

**反例（脚本漂移）**：`profile_gemmshape/run_vllm_profile_dual.sh` 在 `--cuda-graph off` 时追加 `--enforce-eager`（`:162-164`），`--cuda-graph on` 时反而保留编译；这与 step1 的“绝不用 --enforce-eager、只关 cudagraph_mode”铁律字面冲突。若拿该脚本的 off 模式 trace 做 mapping，要明确它关掉了编译，不是 step1 的目标配置。该脚本还自带默认负载（`INPUT_LEN=1024`、`OUTPUT_LEN=512`、`NUM_PROMPTS=16`、`MAX_MODEL_LEN=4096`、`GPU_MEM_UTIL=0.6`），与 `common_env.sh` 不同。

## CSV 契约、tag_backend 14 条有序规则与已知缺陷

### 输入与输出契约

- `allshape_script/ana_shape.sh`（`:28-54`）遍历 `BASE_DIR` 下匹配目录：阶段1 若已有 `profiler_OP_res1.csv` 就跳过，否则选 `*rank0*.pt.trace.json`（跳过另一个 trace）运行 `GetProfilerInfo_FromLargeFile_opt.py --json-path ... --save-path ...`；阶段2 运行 `tag_backend.py "$save_path"`。
- `GetProfilerInfo_FromLargeFile_opt.py` 产出 9 列 `profiler_OP_res1.csv`：`phase, cpu_kernel_name, gpu_kernel_name, input_dims, input_type, count, dur_avg (us), tflops, bandwidth_gbs`。
- `tag_backend.py` 追加 `backend` 列，固定 10 列头：`phase, cpu_kernel_name, gpu_kernel_name, input_dims, input_type, count, dur_avg (us), tflops, bandwidth_gbs, backend`。下游 step2 只用 `phase, cpu_kernel_name, gpu_kernel_name, input_dims, count, dur_avg, backend`（`profiler_manual.md:19`、`SKILL.md:30-32`）。
- `tag_backend.py:123-138`：输入 CSV 若首行含 `dur_avg` 或同时含 `count`/`phase` 就当表头跳过，否则按固定列位 `C_PHASE=0, C_CPU=1, C_GPU=2, C_CNT=5, C_DUR=6` 解析；不足 7 列（`len <= 6`）的行跳过并补写表头。

### 14 条有序正则（`tag_backend.py:50-95`）

按顺序匹配，命中即返回；haystack 是 `gpu_kernel_name + " " + cpu_kernel_name`，未命中为 `其他`：

1. `mcBLAS`：`mcblas__|mcblas::DevDstElementwiseAdd|b16gemv`
2. `mctlassEx`：`mctlass::Kernel|mctlassEx|MacaGemm`
3. `quant_gemm`：`Marlin|awq|gptq`
4. `moe`：`fused_moe_kernel|moe_align|count_and_sort_expert|vllm::moe::|moe_forward|moe_sum|_moe_C|group_gemm|grouped_gemm|__get_group_gemm`
5. `linear_attn(GDN)`：`gated_delta|GatedDeltaRule|FusedRecurrent|gdn_attention|gdn_gating|causal_conv1d`
6. `flash_mla`：`flash_fwd_splitkv_mla|flash_fwd\w*mla|flashmla|get_mla_metadata|mla_combine|sparse_attn_global_fwd`（必须排在 `flash_attn` 前，否则 `flash_fwd_splitkv_mla` 会被 `flash_fwd_splitkv` 抢先命中）
7. `flash_attn`：`flash_fwd_splitkv|flash_fwd_kernel|FlashAttnVarlen|flash_attn|masked_multihead_attention`
8. `flashinfer`：`Batch(Decode|Prefill)With\w*KVCache|SingleDecodeWithKVCache|AppendPagedKV\w*Cache|MergeStates?\w*Kernel|PersistentVariableLength`（注释明确真实 kernel 名**不含** `flashinfer` 字样，故按 McFlashInfer 源码实际 attention 名匹配；只挑独有 attention 名避免与 mcoplib 撞名）
9. `triton`：`\btriton_`
10. `mcoplib(_C)`：`reshape_and_cache|rms_norm|act_and_mul|silu_and_mul|rotary_embedding|scaled_int8_quant|fused_add_rms|::rms_norm|vllm::\w+_kernel`
11. `Memcpy`：`Memcpy|mcMemcpy`
12. `comm`：`nccl|all_reduce|allreduce|all_gather|allgather|reduce_scatter`
13. `torch/aten`：`at::native|at_cuda_detail::cub|thrust::|elementwise_kernel`
14. （无命中）返回 `其他`

**反例/陷阱**：

- `flash_fwd_splitkv_mla` 若没有 `flash_mla` 规则在前，会被 `flash_attn` 的 `flash_fwd_splitkv` 命中；`mctlass`/`MacaGemm` 若同时含 `mcblas__`，会先归 `mcBLAS`。
- `tag_backend.py:120-121` 默认输出 `*_tagged_backend_summary.txt`，而 `ana_shape.sh:56` 的完成提示和文档写作 `_backend_summary.txt`；下游若按文档名取文件会找不到，按实际生成名或显式 `--txt` 指定。
- summary 的耗时口径是 `count × dur_avg(us)`（`:155-170`），按后端汇总并再按 `phase` 拆分；只统计能成功转为正浮点 `count*dur` 的行。
- `tag_backend.py:191-192` 自己写明 phase 是 GetProfilerInfo 按“首输入 `M>1024` 记 prefill，否则 decode”的启发式，`M=1024` 的 prefill 步会误记 decode。
- `example_backend_summary.txt` 展示一份单模型样例（总体 mcBLAS 370.38 ms 69.8%、flash_attn 67.84 ms 12.8%、triton 65.88 ms 12.4%、mcoplib(_C) 14.69 ms 2.8%、torch/aten 11.81 ms 2.2%；decode/prefill 分表亦给出）；源文未附运行日志，它只能证明输出格式，不是本卡实测或所有模型的占比基准。

## GetProfilerInfo 合并键、phase/维度/FLOPs 公式与静态缺陷

### JSON 读取链与回退（`:148-296, 662-740, 999-1028`）

`main`（`:999-1028`）先调用 `load_json_with_error_handling`：

1. 标准 `json.load`；
2. 失败后 `fix_json_common_issues`（逐行修正奇数引号——在行尾补 `"`；把 `: "True"`/`: "False"`/`: "None"`/`: "null"` 改成 JSON 字面量）再 `json.loads`；
3. 尝试可选 `json5`；
4. 尝试 `load_ndjson`（每行一个 JSON 对象，失败行跳过，键为 `kernel_#`）；
5. 返回 `None` 时走 `extract_kernels_from_large_file` 逐字符花括号流式解析（`:662-740`）。

**静态风险**：`fix_json_common_issues` 的行级补引号是启发式，可能破坏包含奇数个引号的合法行；`extract_kernels_from_large_file` 调用的 `process_kernel_object` 在第 716 行引用未定义的 `name`（应先有 `kernel_name`），若真正走到该回退会 NameError。主路径 `enhanced_extract_gemm_info` 的 `data = datas["traceEvents"]` 假设字典格式（`:531`）。

### 合并与统计（`:298-403`）

- `merge_similar_kernels` 的分组键为 5 元组：`(cpu_name, gpu_name, input_dims_nested_tuple, type_tuple, kernel_type_tuple)`（`:347-354`；注释写“4 个条件”是旧文案）。
- 标准化：`input_dims` 转为二维整数列表（空列表合法，一维转二维），`input_type`/`kernel_type` 转字符串列表；无法标准化的记录跳过。
- 合并结果：`count = len(kernels)`，`duration_sum = round(Σ duration, 3)`，`duration_avg = round(duration_sum / len(duration), 3)`；保留 `external_ids` 列表。
- **手算例子**：同一 key 下 3 条事件 duration 为 `12.5, 13.0, 12.0` us → `count=3`、`duration_sum=37.5`、`duration_avg=12.5`。若某条 duration 缺失，`len(duration)` 只按有值条数计，而 `count` 仍为 `len(kernels)`，二者可能不一致（源代码未做校验）。

### 输出与公式（`:405-513`）

- `save_results` 写 9 列（见上）；`gpu_kernel_name = res['gpu_kernel_name'][:88] + "..."`，**恒加省略号**，即使名字短于 88 字符（`:416`）；打印长名时才会判断是否超过 89 字符（`:425-428`）。
- `phase`：`len(input_dims[0]) == 0` → `"prefill or decode"`；否则 `input_dims[0][0] > 1024` → `prefill`，否则 `decode`（`:434-440`）。这里用首输入的 M 维做启发式，batch 维度/多输入场景可能误判；`M==1024` 正好落在 decode 侧（同 tag_backend 注释）。
- GEMM 分类：`if "gemm" in kernel_type`（`:441`）。维度取法：
  - `aten::mm`：`input_dims[0]` 为 MK、`input_dims[1]` 为 KN、`input_type[0]` 为输入；`len(input_type) > 2` 时 `output_type = input_type[2]`，否则复用输入类型。
  - `_C::cutlass_scaled_mm` 或 `mctlassEx_w8a8_scaled_mm`：`input_dims[1]`、`input_dims[2]`、`input_type[1]`、`output_type = input_type[0]`。
  - `aten::addmm`：`input_dims[1]`、`input_dims[2]`、`input_type[1]`、`output_type = input_type[5]`。
  - `aten::bmm`：`input_dims[0]`、`input_dims[1]`、`input_type[1]`、`output_type = input_type[0]`。
  - 其他：`input_dims[0]`、`input_dims[1]`、`input_type[1]`、`output_type = input_type[0]`。
- dtype 字节映射（`:472-494`）：输入类型含 `float16`（含 bfloat16）→2，`signed char`→1，`float64`→8，`float32`/`float`→4，未知→4（打印 `input_type_1=... is unknown`）。**输出分支有 bug**：`signed char` 与 `float64` 分支写的是 `input_data_size = 1/8` 而不是 `output_data_size`，随后 `total_bytes` 使用 `output_data_size` 会触发 `UnboundLocalError`（仅当 output_type 先命中这些分支且之前未赋过 output_data_size；float16/float32 分支正常赋 `output_data_size`）。例如 `output_type="signed char"` 时走到 `:486-487` 只改 `input_data_size`，`output_data_size` 未定义。
- shape/FLOPs/带宽（`:496-508`）：`input_shape_MK` 长度 3 时 `B,M,K = ...`、`input_shape_KN` 解出 `N`；长度 2 时 `M,K` 且 `B=1`。`flops = 2*B*M*N*K`；`total_bytes = B*((M*K + K*N)*input_data_size + M*N*output_data_size)`；`tflops = round(flops / (dur_us * 10**6), 3)`；`bandwidth_gbs = round(total_bytes / (dur_us * 1000), 3)`。
- **手算例子**：BF16 GEMM（input/output 均 2B）、`M=10, N=17920, K=1536, B=1, dur_avg=52.63 us`：
  - FLOPs = `2*1*10*17920*1536 = 550,502,400`；TFLOPS = `550502400 / (52.63 * 1e6) ≈ 10.46`。
  - bytes = `1*((10*1536 + 1536*17920)*2 + (10*17920)*2) = (15360+27525120+179200)*2 = 55,439,360` B；GB/s = `55439360 / (52.63*1000) ≈ 1053.38` GB/s。这些只是按源公式的算术示例，不是实测吞吐。
- 跳过 `skip_kernel_list = ["aten::view","aten::empty","aten::flatten","aten::lift_fresh","aten::as_strided","aten::slice"]` 的 cpu_op；`kerneltype_list` 按 `fusemoe` 先、`gemm` 后匹配（`:542-546`）：`fusemoe`: `.*mctlass.*Kernel.*gemm.*MacaGemmMoe`；`gemm`: `mcblas__.*gemm.*`、`mcblas__.*gemv.*`、`.*mctlass.*Kernel.*gemm.*MacaGemmUniversal`。
- 关联（`:601-649`）：kernel 事件用 `args.queued` 作为 `queued_idx`，cpu_op 用 `args["External id"]`；`external_id > 0` 时查 `cpu_op_list[str(external_id)]`（缺键会 KeyError，未保护）；否则若有 `last_cpu_op_info`，`cpu_kernel_name = "Unknown_" + last_cpu_op_name` 并复用其 dims/type；若连 last 都没有则保持 `"Unknow"`（源文拼写）。
- **静态缺陷**：第二遍历中 `re.findall(ker_pat, name, ...)`（`:628`）里的 `name` 是前一循环（`:554-595`）最后处理的事件名，不是当前 `gpu_kernel_name`，因此 kernel_type 可能误判；使用该 CSV 做 gemm/fusemoe 过滤时要抽检。

## gemm-only BLAS 日志路线与 ProcessLog_GetSize

- 触发方式（`测试说明文档.md:82-92`、`profile_gemmshape/run.sh:1-2`、`profiler_manual.md:80`）：采集时在 `common_env.sh` 或 wrapper 导出 `MACA_LAUNCH_BLOCKING=1`、`MXLOG_LEVEL=err,MCBLAS=info,MCBLASLT=info`；该路线只解析 BLAS 日志得到 `config_profile_stdout.csv`，作为对 `aten::mm/addmm` 行的独立交叉验证，不替代全算子 trace CSV。
- `profile_gemmshape/run.sh` 调用 `run_vllm_profile_dual.sh --model <占位> --cuda-graph on --out-dir ./formal_graph2`；`profile_gemmshape/README.md` 说明先执行 `run.sh` 在 vLLM 离线启动前加环境变量输出 `profile_stdout.txt`，再执行 `ana_shape.sh` 解析。`profile_gemmshape/ana_shape.sh` 是单行调用 `ProcessLog_GetSize.py -src ./formal_graph2/profile_stdout.txt -mp "1_1024_512" -tp 1 -tmpdir ./tmp -rdir ./output`；vendored `gemmshape_script/ana_shape.sh` 遍历 `output_*/profile_stdout.txt` 并硬编码 `MP="1_1024_512"`、`TP="1"`。
- `ProcessLog_GetSize.py`（`profile_gemmshape` 与 vendored `gemmshape_script/ProcessLog_GetSize.py` 内容相同）关键行为：
  - `-wb` 时 flag 改为 HC，否则 MC；默认 grep 表达式匹配 `[MCBLAS(LT)?][I]mcblas` 或 `[MARLIN][I]`，用 sed 去掉时间戳前缀（`:33-38`）。
  - `blasGemmEx`：要求日志行包含 `blasGemmEx`，awk 取 15 字段后 `uniq -c`；读 `ofcalls` 与 15 字段，`res_info` 插入 `ofcalls` 到第 2 列，再在 `-2` 位置插入 `'1'` 与三个空串（对应 header 的 `batch=1` 与 3 个空 `StrideA/B/C`），首插 `model_params`、尾附 `tp_size`，得到 22 列（`:46-76`）。
  - `blasGemmStridedBatchedEx`：awk 取 19 字段（raw 已含 batch/StrideA/B/C），同样加 `ofcalls`/`model_params`/`tp_size`，不再插空 Stride（`:78-104`）。
  - 22 列头：`model_params,gemm_type,ofcalls,Atype,Btype,Ctype,computeType,transa,transb,m,n,k,lda,ldb,ldc,batch,StrideA,StrideB,StrideC,alpha,beta,tp_size`；输出移到临时目录后 `mv` 到 `tmp_dir`（`:107-117`）。
  - **缺陷/边界**：`marlin_gptq_gemm` 声明（`:45`）且写入（`:115-116`）但从未 `append`，该段永远为空；grep 预统计 `blasGemmEx` 的计数用的是 `\[MCBLAS\]\[I\]` 而不含 `(LT)?`（`:46`），若只有 MCBLASLT 前缀的日志可能统计为 0 或漏行，而 `blasGemmStridedBatchedEx` 的 grep 用了 `(LT)?`（`:78`）；默认（无 `-re`）按首次出现顺序全局合并相同 shape（`existOp` 查重并把 ofcalls 累加到第 3 列，`:195-196`）；`-re` 走 `handleLog_ori` 只合并相邻相同行、只处理 `blasGemmEx`、写 `config_ori_<name>.csv` 且**不写表头**（`:120-165`）；`-wb` argparse `type=bool` 对任何非空字符串都为 True（`:174`）；`-re`/`-wb` 路径与主路径逻辑不一致，使用前需按源文“待验证”对待。

## run_vllm_profile_dual 与 run_two_csv 的默认值/漂移

- 日志抓取提示（`profile_gemmshape/run_vllm_profile_dual.sh`）：默认 `TP=1`、`MAX_MODEL_LEN=4096`、`INPUT_LEN=1024`、`OUTPUT_LEN=512`、`NUM_PROMPTS=16`、`GPU_MEM_UTIL=0.6`；未指定 `--gpu` 时解析 `mx-smi` 输出按 used MiB 升序选第一张卡（失败回落 0）；导出与 `common_env.sh` 相同的 5 个 MACA/TRITON 环境变量；`bench_args` 使用 `vllm bench throughput --profile`，`--profiler-config` 额外带 `torch_profiler_with_stack:false`；`--cuda-graph off` 时追加 `--enforce-eager`（与 step1 铁律冲突，见上）；结束后 grep `Sampling input_len ... output_len`、`Capturing CUDA graphs|Cudagraph is disabled under eager mode|enforce_eager`、`Self CUDA time total`。输出目录默认由模型 basename、TP、graph/eager 标签拼出（本卡不复制源文中的绝对路径）。

**`run_two_csv.sh` 的 ON/OFF 对比（profiler-csv 与 writeback 副本内容相同）**：

- 默认 `ONLY=both`、`TARGET_N=17920`、`TAG=basename(MODEL)`；每遍：`fuser -k PORT/tcp` 清端口（会终止占用该端口的进程）→ 删除旧输出目录（会丢弃旧输出，仅在隔离 run 目录使用）→ `MYOPT_ENABLE=<0|1> setsid bash online_serve.sh` 后台起服务 → 最多 900 次每秒检查日志中 `Application startup complete`（超时 return 2）→ 调 `vllm bench serve --profile`（注释说明旧 vendored `benchmark_serving.py` 在 vllm 0.17.0 会 `ImportError: AnyTokenizer`，故改用内建命令）→ `fuser -k PORT/tcp` 停服务等 6s → 找 `*rank0*.pt.trace.json`（找不到 return 3）→ 进 `allshape_script` 跑 `ana_shape.sh` → 打印 CSV 路径。
- 末尾 `compare()` 用 `grep "${TARGET_N}"` 从 OFF/ON 两份 tagged CSV 抽行；提示说 decode 行按 M 对齐比较 `dur_avg`，ON 命中核的 backend 可能是 `其他`（`myopt::gemm`/`wmma_launch` 未在 tag_backend 正则中），OFF 是 `mcBLAS`（`aten::mm`/`mcblas`）。
- `online_bench.sh` 仍调用 vendored `benchmark_serving.py`（写有硬编码路径示例，本卡不复制），与 `run_two_csv.sh` 已切换内建命令存在漂移。

## 与 step2（gemm-gen-case）的交接摘要

`step02_gen.py`（`shapes` 子命令）：

- 读取 CSV 列 `cpu_kernel_name`、`gpu_kernel_name`、`input_dims`、`backend`、`count`、`dur_avg*`。
- 过滤：`cpu_kernel_name` 必须为 `aten::mm` 或 `aten::addmm`；`backend` 必须为 `mcBLAS`；`gpu_kernel_name` 含 `gemm` 或 `gemv` 且不含 `elementwiseadd`/`elementwise_add`；`input_dims` 用 `ast.literal_eval` 解析。
- 维度：`aten::mm` 取 `dims[0]=(M,K)`、`dims[1]=(K,N)`；`aten::addmm` 取 `dims[1]=(M,K)`、`dims[2]=(K,N)`，要求两个 K 相等，`bias=True`。
- 聚合键 `(kernel, M, N, K, phase)`：`count` 累加，`mcblas_us` 取较大的 `dur_avg`；按 `(-count, K, N, M)` 排序。
- `LAYER_BY_KN` 硬编码 Qwen2.5-1.5B 五组映射：`(1536,2048)=qkv_proj`、`(1536,1536)=o_proj`、`(1536,17920)=gate_up_proj`、`(8960,1536)=down_proj`、`(1536,151936)=lm_head`；未知回落 `gemm_{K}x{N}`（只作可读标注，不影响正确性）。
- `slugify` 去掉尾部 `.` 与 `...` 后把非字母数字替换为 `_`；`--shape` 输入记法为 **MxKxN**（`_parse_shape` 返回 `m,k,n`），而 `gen` 目录名是 `<slug>__M{m}N{n}K{k}`，`build(kernel,m,n,k)` 参数顺序为 M,N,K；`src/tmp_test.cu` 占位替换 `__M__/__N__/__K__`；若 `scripts/kernels/<slug>.cuh` 存在则复制为 `inc/tmp_use.cuh` 并记 baseline，否则用 template 自带核；`.meta` 写 `kernel,slug,M,N,K,baseline`。
- 单测模板契约（详细见 [gemm-casegen-ut-contract](gemm-casegen-ut-contract.md)）：数据域 `[-1,1]`、seed=100、tn 契约（`trans_a=N`、`trans_b=T`，B 当原生 weight `[N,K]`、`ld=K`）、batch 恒 1、比较门限绝对 `1e-2`、输出 `speedup = mcblas/kernel`（>1 表示核更快）与 `precision`；`tmp_test.cu` 默认 `exec_mode=0`。`step02_gen.py` 生成的 `.meta` 只有上述 6 个字段，而 writeback 示例 `.meta` 还含 `layer`/`rival_kernel`/`phase`/kernel variant 等，step3→step4 交接前需补齐（见 writeback 卡）。

## 证据边界与未验证事项

- 全部结论来自 `metax_agent4kernel_all-master` 中的 `vllm_e2e/gemm`、`profile_gemmshape` 文件切片（路径/行段/SHA-256 见 `sources/evidence/agent4kernel-gemm/manifest.tsv`）。
- 未运行采集、trace 解析、CSV 解析或端到端 ON/OFF；`example_backend_summary.txt` 只是格式样例，源文未附运行日志；配置/脚本中的路径、容器名、主机/账号信息一概未复制。
- 引用源文“实测中踩到”的措辞（如 `fp32 输出多 aten::copy_`、`M=1024 误判`、`vllm 0.17.0 ImportError`）时应保留其源文边界，不当作本卡重新实测的结果。
- 与其它卡：profiling 报告/trace gates 的运行手册见 [profiler-gemm-shape-and-trace-gates](../../../kernel/shared/runbooks/profiler-gemm-shape-and-trace-gates.md)；流程闭环见 [vllm-gemm-optimization-loop](../../../kernel/shared/guides/vllm-gemm-optimization-loop.md)；四步写回见 [out-of-tree-gemm-plugin-writeback](out-of-tree-gemm-plugin-writeback.md)；trace 类别见 [maca-torch-profiler-category-patterns](../../../metax/maca/guides/maca-torch-profiler-category-patterns.md)。

## 相关卡与参考

- [out-of-tree-gemm-plugin-writeback](out-of-tree-gemm-plugin-writeback.md)
- [gemm-casegen-ut-contract](gemm-casegen-ut-contract.md)
- [vllm-gemm-optimization-loop](../../../kernel/shared/guides/vllm-gemm-optimization-loop.md)
- [profiler-gemm-shape-and-trace-gates](../../../kernel/shared/runbooks/profiler-gemm-shape-and-trace-gates.md)
- [maca-torch-profiler-category-patterns](../../../metax/maca/guides/maca-torch-profiler-category-patterns.md)
- [mctlass-observable-names-in-consumers-and-profilers](../../../kernel/mctlass/guides/mctlass-observable-names-in-consumers-and-profilers.md)
- 辅助说明（非源仓原文、未被 manifest 观测，不作为技术依据）：[sources/evidence/agent4kernel-gemm/README.md](../../../../sources/evidence/agent4kernel-gemm/README.md)
