---
type: Guide
title: vLLM GEMM 优化四步闭环：profile → gen-case → opt → writeback 的契约、bug 与边界
description: vllm_e2e/gemm 四步闭环（vllm-profiler-csv → gemm-gen-case → gemm-bench-loop/外部 gemm_builtin_optimizer → gemm-writeback）的输入输出交接、核心契约与静态缺陷：compile 开/cudagraph 关铁律、trace→CSV 解析与后端正则 bug、step2 过滤与单测契约、dispatch.json 两级门/custom_op+F.linear patch/kCaseK 陷阱、ON/OFF smoke；明确源仓无验证产物或收益记录，区分手写模板/库/消费者/profiling。
tags:
- task.optimization
- task.integration
- task.validation
- topic.performance
- topic.compilation
- topic.tooling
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
- key: common-env
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/common_env.sh#L1-L90
  role: constraint
- key: tag-backend-main
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/tag_backend.py#L50-L204
  role: implementation
- key: getprofiler-parse
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L298-L660
  role: implementation
- key: processlog
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: profile_gemmshape/ProcessLog_GetSize.py#L24-L198
  role: implementation
- key: profile-gemmshape-run
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: profile_gemmshape/run.sh#L1-L9
  role: constraint
- key: profile-dual
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: profile_gemmshape/run_vllm_profile_dual.sh#L1-L197
  role: implementation
- key: profiler-run-two-csv
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/run_two_csv.sh#L1-L116
  role: implementation
- key: gen-case-skill
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/SKILL.md#L1-L48
  role: reference
- key: step02-gen
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/step02_gen.py#L46-L232
  role: implementation
- key: vllm-template-test
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/src/tmp_test.cu#L1-L407
  role: implementation
- key: vllm-template-makefile
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/Makefile#L1-L27
  role: constraint
- key: vllm-template-run
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/run.sh#L1-L61
  role: implementation
- key: vllm-tmp-use
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_use.cuh#L1-L194
  role: example
- key: vllm-tmp-cute
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L1-L630
  role: example
- key: bench-loop-skill
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-bench-loop/SKILL.md#L12-L21
  role: reference
- key: optimizer-readme
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/readme.md#L58-L78
  role: reference
- key: optimizer-skill
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_optimizer/SKILL.md#L104-L225
  role: reference
- key: writeback-skill
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/SKILL.md#L12-L97
  role: reference
- key: step04-writeback
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/step04_writeback.py#L46-L155
  role: implementation
- key: plugin-py
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/myopt/plugin.py#L31-L139
  role: implementation
- key: dispatch-json
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/myopt/dispatch.json#L1-L17
  role: constraint
- key: fused-ops-cu
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/csrc/fused_ops.cu#L1-L32
  role: implementation
- key: csrc-makefile
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/csrc/Makefile#L1-L33
  role: constraint
- key: pyproject
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/pyproject.toml#L1-L18
  role: constraint
- key: e2e-smoke
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/e2e_smoke.py#L1-L59
  role: implementation
- key: example-meta
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/references/example_gate_up_proj_10_decode/.meta#L1-L11
  role: example
- key: example-tmp-use-head
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/references/example_gate_up_proj_10_decode/inc/tmp_use.cuh#L2-L108
  role: example
- key: example-tmp-use-tail
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/references/example_gate_up_proj_10_decode/inc/tmp_use.cuh#L536-L560
  role: example
aliases:
- vllm-gemm-optimization-loop
- vLLM GEMM 四步闭环
- vLLM GEMM 写回 dispatch.json custom_op F.linear MYOPT_ENABLE
- gemm_opt step1 step2 step3 step4
- profiler CSV 到插件闭环
platforms:
- c500
claims:
- id: four-step-dataflow
  kind: doc
  section: 四步数据流与显式交接路径
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - gemm-readme
  - profiler-skill
  - gen-case-skill
  - bench-loop-skill
  - writeback-skill
  locator: vllm_e2e/gemm/README.md#L5-L44
  note: vLLM GEMM 四步闭环：step1 profiler-csv 产出 tagged CSV，step2 gemm-gen-case 生成单测目录，step3/gemm_builtin_optimizer 只改 inc/tmp_use.cuh 迭代至 precision=True 且 speedup>1，step4 gemm-writeback 生成插件；各步以显式路径/.meta 交接。
- id: profiling-stage-contract
  kind: code
  section: step1 profile→CSV 契约、铁律与静态缺陷
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - profiler-skill
  - profiler-manual
  - common-env
  - tag-backend-main
  - getprofiler-parse
  - processlog
  - profile-gemmshape-run
  - profile-dual
  - profiler-run-two-csv
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/common_env.sh#L53-L89
  note: step1 采集铁律为 torch.compile 开、cudagraph 关；common_env 统一负载与五个 MACA/TRITON 变量；tag_backend、GetProfilerInfo 与 ProcessLog 的规则和静态缺陷见正文。
- id: step2-ut-contract
  kind: code
  section: step2 单测生成与 step3/4 交接契约
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - step02-gen
  - gen-case-skill
  - vllm-template-test
  - vllm-template-makefile
  - vllm-template-run
  - vllm-tmp-use
  - vllm-tmp-cute
  - bench-loop-skill
  - optimizer-readme
  - example-meta
  - example-tmp-use-head
  - example-tmp-use-tail
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/step02_gen.py#L69-L191
  note: step2 step02_gen.py 过滤 aten::mm/addmm 且 backend=mcBLAS 的行并生成单测模板；warp/CuTe baseline、13 参入口与 kCaseK、数据域/精度门、Makefile/run.sh 默认值及 .meta 字段缺口见正文。
- id: writeback-stage-contract
  kind: code
  section: step4 写回、plugin 路由与 kCaseK/输出转换
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - writeback-skill
  - step04-writeback
  - plugin-py
  - dispatch-json
  - fused-ops-cu
  - csrc-makefile
  - pyproject
  - e2e-smoke
  - example-meta
  - example-tmp-use-tail
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/myopt/plugin.py#L31-L139
  note: step4 step04_writeback.py 生成插件目录、dispatch.json 与 fused_ops.cu launcher，插件通过 myopt::gemm 不透明 op 和 F.linear 静态 (K,N,dtype) 表路由；kCaseK 单 K 与 fp32→bf16 输出转换边界见正文。
- id: loop-result-gates-and-conflicts
  kind: doc
  section: 闭环证据门、结果口径与冲突
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - gemm-readme
  - bench-loop-skill
  - optimizer-readme
  - optimizer-skill
  - writeback-skill
  - profile-dual
  locator: vllm_e2e/gemm/README.md#L82-L102
  note: 结果门：step2 输出 precision=True 且 speedup=mcblas/kernel>1，而 gemm_builtin_optimizer 用 runtime_ratio=MACA Builtin/基线<1；两者方向相反，且源文没有 benchmark/ON-OFF 产物，零回归是 fallback 设计目标而非实测。
- id: component-boundaries
  kind: doc
  section: 组件归属：手写模板、mcTlass 库、消费者与 profiling 正则
  scope:
    platforms:
    - c500
  evidence:
  - gemm-readme
  - profiler-manual
  - tag-backend-main
  - getprofiler-parse
  - gen-case-skill
  - vllm-tmp-use
  - vllm-tmp-cute
  - writeback-skill
  locator: vllm_e2e/gemm/README.md#L1-L23
  note: 分清四层：手写 MACA 模板（非 mcTlass 库）、消费者（W8A8 类链与 OOT plugin）、profiling 正则/类别（只按名称分类）与 mcTlass 库线索；源仓 step 文件不 include mcTlass 头文件。
- id: loop-boundary
  kind: doc
  section: 证据边界与未验证项
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - gemm-readme
  - writeback-skill
  - profiler-manual
  - example-meta
  locator: vllm_e2e/gemm/README.md#L1-L102; vllm_e2e/gemm/skills/gemm-writeback/SKILL.md#L12-L97; vllm_e2e/gemm/skills/vllm-profiler-csv/references/profiler_manual.md#L1-L88; vllm_e2e/gemm/skills/gemm-writeback/references/example_gate_up_proj_10_decode/.meta#L1-L11
  note: 来源为 vllm_e2e/gemm、profile_gemmshape 与 gemm_kernel_optimize_assistant 静态切片；未运行 step1-step4 脚本、未采集 trace/编译插件/跑 ON-OFF，源文路径、容器、账号信息未复制。
---
# vLLM GEMM 优化四步闭环：profile → gen-case → opt → writeback

## 核心结论

- 源仓把 vLLM GEMM 优化拆成四步：step1 profiler-csv 产 tagged CSV → step2 gemm-gen-case 生成单测目录 → step3/外部 gemm_builtin_optimizer 只改 `inc/tmp_use.cuh` 迭代 → step4 gemm-writeback 生成最小 vLLM 插件并用 `run_two_csv.sh` 做 OFF/ON 验证。
- 关键契约：采集时 compile 开、cudagraph 关且禁用 `--enforce-eager`；step2 只取 `aten::mm/addmm` + `backend=mcBLAS`；写入采用 `myopt::gemm` 静态 `(K,N,dtype)` 门与 `m_range` 回落；`kCaseK` 为编译期常量，换 K 必须重编。
- `speedup=mcblas/kernel`（>1 快）与外部 `runtime_ratio=MACA Builtin/基线`（<1 快）方向相反；源仓没有 benchmark/ON-OFF/精度产物，示例值不能当实测收益。需要单卡细节时跳转 [vllm-gemm-op-profiling-csv](../../../inference/vllm/guides/vllm-gemm-op-profiling-csv.md)、[gemm-casegen-ut-contract](../../../inference/vllm/guides/gemm-casegen-ut-contract.md)、[out-of-tree-gemm-plugin-writeback](../../../inference/vllm/guides/out-of-tree-gemm-plugin-writeback.md)。

## 四步数据流与显式交接路径

源仓 `vllm_e2e/gemm/README.md:5-44` 定义的四步（MACA C500）：

```
模型名/路径
  │ step1 vllm-profiler-csv
  ▼
profiler_OP_res1_tagged.csv  (phase, cpu/gpu kernel, input_dims, count, dur_avg, backend)
  │ step2 gemm-gen-case（按 count 挑 GEMM 或直接给核名+shape）
  ▼
work/<slug>__M{M}N{N}K{K}/  (inc/tmp_use.cuh · src/tmp_test.cu 已填 MNK · run.sh · Makefile · .meta)
  │ step3 gemm-bench-loop 占位（外部 gemm_builtin_optimizer：只改 inc/tmp_use.cuh 到收敛）
  ▼
收敛目录 (inc/tmp_use.cuh + .meta)
  │ step4 gemm-writeback
  ▼
plugin_out/<layer>_K<K>N<N>/  (plugin.py + dispatch.json + .so + entry point)
  │ MYOPT_ENABLE=1 上线；run_two_csv.sh 跑 OFF/ON 对拍
  ▼
端到端提速数（需自行测量，源仓无结果）
```

- 跨 skill 交接靠**显式路径**：上一步产物目录/文件路径作为下一步 `--dir`/输入参数；各 SKILL.md 写明输入契约与输出。
- 本仓库 `gemm-bench-loop` 只留占位指针（`SKILL.md:12-21`），step3 实际实现在另一个项目的 `gemm_builtin_optimizer`；README 同时说明 step2 现在是单一 template，后续演进为按 GEMM 类别/dtype/tn/tile 选择模板，但保持 `.meta`/产物目录与下游契约不变。

## step1 profile→CSV 契约、铁律与静态缺陷

### 铁律与脚本

- **torch.compile 开、cudagraph 关**：`COMPILATION_CONFIG='{"cudagraph_mode":"NONE"}'`、`ENFORCE_EAGER=0`；**绝不** `--enforce-eager`（那会连编译一起关掉，profiler 看到原生 `_C::` 核而非上线的 triton 融合核）。
- online（默认）`online_serve.sh` + `online_bench.sh`（vendored `benchmark_serving.py --profile`），offline `offline.sh`（`vllm bench throughput --profile`）；三者共同 source `common_env.sh`。
- `common_env.sh:40-78` 默认：`INPUT_LEN=128`、`OUTPUT_LEN=256`、`NUM_PROMPTS=10`、`MAX_MODEL_LEN=16384`、`MAX_NUM_BATCHED_TOKENS=8192`、`GPU_MEM_UTIL=0.92`、`PORT=7013`、`PROFILER_RECORD_SHAPES=true`、`PROFILER_USE_GZIP=false`；导出五个 `MACA_*`/`TRITON_*` 环境变量（与上线保持一致）。`MACA_LAUNCH_BLOCKING=0`/`MXLOG_LEVEL` 注释掉，只在 gemm-only 路线开启。
- `run_vllm_profile_dual.sh`（`profile_gemmshape` 副本）：默认 `TP=1,MAX_MODEL_LEN=4096,INPUT_LEN=1024,OUTPUT_LEN=512,NUM_PROMPTS=16,GPU_MEM_UTIL=0.6`；`--cuda-graph off` 追加 `--enforce-eager`（与 step1 铁律字面冲突），`on` 不加；用 `mx-smi` 按 used MiB 选卡。

### CSV 契约与后端正则

- `allshape_script/ana_shape.sh`：阶段1 选 `*rank0*.pt.trace.json` 跑 `GetProfilerInfo_FromLargeFile_opt.py` 产 `profiler_OP_res1.csv`（已存在跳过），阶段2 跑 `tag_backend.py` 追加 `backend`，产 `profiler_OP_res1_tagged.csv`；默认 summary 实际写 `*_tagged_backend_summary.txt`（与文档/ana_shape 文案 `_backend_summary.txt` 不一致）。
- 10 列：`phase, cpu_kernel_name, gpu_kernel_name, input_dims, input_type, count, dur_avg (us), tflops, bandwidth_gbs, backend`；下游 step2 只用 `phase, cpu_kernel_name, gpu_kernel_name, input_dims, count, dur_avg, backend`。
- `tag_backend.py` 14 条有序规则（完整表见 [vllm-gemm-op-profiling-csv](../../../inference/vllm/guides/vllm-gemm-op-profiling-csv.md)）：`mcBLAS` → `mctlassEx` → `quant_gemm` → `moe` → `linear_attn(GDN)` → `flash_mla` → `flash_attn` → `flashinfer` → `triton` → `mcoplib(_C)` → `Memcpy` → `comm` → `torch/aten` → `其他`；haystack = gpu 名 + cpu 名。
  - `flash_mla` 必须在 `flash_attn` 前（否则 `flash_fwd_splitkv_mla` 被 `flash_fwd_splitkv` 抢先命中）；
  - `flashinfer` 的真实 kernel 名不含 `"flashinfer"` 字样，按 BatchDecode/PrefillWithKVCache、AppendPagedKV、MergeStates、PersistentVariableLength 等匹配；
  - `mcblas__` 排最前，同时含 `mcblas__` 与 `mctlass` 的名字先归 `mcBLAS`；
  - summary 耗时 = `count × dur_avg(us)`，按总体与 phase 拆分；`phase` 由 GetProfilerInfo 首输入 `M>1024` 启发式决定，`M=1024` 误记 decode。
- **GetProfilerInfo 公式与 bug**（`GetProfilerInfo_FromLargeFile_opt.py:298-660`）：
  - 合并键 5 元组 `(cpu,gpu,dims_tuple,type_tuple,kernel_type_tuple)`；`count=len(kernels)`，`duration_avg=round(Σdur/len,3)`；`gpu_kernel_name` 恒为前 88 字符 + `"..."`。
  - `phase`：`input_dims[0]` 为空→`"prefill or decode"`，否则 `input_dims[0][0]>1024`→prefill 否则 decode。
  - GEMM 维度分支：`aten::mm` `[0],[1]`；`_C::cutlass_scaled_mm`/`mctlassEx_w8a8_scaled_mm` `[1],[2]`（input_type[1], output_type[0]）；`aten::addmm` `[1],[2]`（output_type[5]）；`aten::bmm` `[0],[1]`；default `[0],[1]`。
  - `flops=2*B*M*N*K`；`bytes=B*((M*K+K*N)*in_bytes+M*N*out_bytes)`；`tflops=flops/(dur_us*1e6)`；`bandwidth_gbs=bytes/(dur_us*1000)`。
  - **bug**：output dtype 分支对 `signed char`/`float64` 误写 `input_data_size`，`output_data_size` 可能未定义（`UnboundLocalError`）；第二遍历匹配 kernel_type 的正则用上一循环遗留的 `name` 而非 `gpu_kernel_name`；流式回退 `process_kernel_object` 第 716 行引用未定义 `name`（NameError）；`gpu_name[:88]+"..."` 恒加省略号；`external_id>0` 查 `cpu_op_list` 缺键会 KeyError。
- **gemm-only BLAS 日志路线**：需采集时开 `MACA_LAUNCH_BLOCKING=1` + `MXLOG_LEVEL=err,MCBLAS=info,MCBLASLT=info`（`profile_gemmshape/run.sh:1-2` 实际导出；`MCTLASS_LOG_ENABLE`/`MCTLASSEX=debug` 仅注释）。`ProcessLog_GetSize.py` 解析 `blasGemmEx` 15 字段与 `blasGemmStridedBatchedEx` 19 字段，`uniq -c` 聚合，非 batched 插 `ofcalls` + `batch=1` + 3 空 Stride 对齐 22 列头；缺陷：`marlin_gptq_gemm` 从未 append、`blasGemmEx` 计数 grep 不含 `(LT)?`（MCBLASLT 可能漏计）、`-re` 只合并相邻且无表头/仅 gemmEx、`-wb` argparse `type=bool` 字符串恒真。
- **run_two_csv.sh**：默认 OFF→ON 两遍只翻 `MYOPT_ENABLE`；`fuser` 清端口（会终止占用该端口的进程）、`setsid` 起在线服务、最多 900s 等 `Application startup complete`、用内建 `vllm bench serve --profile`（源文注释旧 vendored `benchmark_serving.py` 与 vllm 0.17.0 `ImportError: AnyTokenizer`）、按端口停服务、解析 rank0 trace、`TARGET_N=17920` 对比；`online_bench.sh` 仍用旧 vendored 脚本（漂移）。

## step2 单测生成与 step3/4 交接契约

- **过滤**：`step02_gen.py` 只取 `cpu_kernel_name` 为 `aten::mm`/`aten::addmm`、`backend=="mcBLAS"`、`gpu_kernel_name` 含 `gemm` 或 `gemv` 且不含 `elementwiseadd` 的行；`aten::mm` 取 `dims[0],dims[1]`，`aten::addmm` 取 `dims[1],dims[2]`（要求 K 相等、标 bias）。
- **聚合/排序**：键 `(kernel,M,N,K,phase)`，`count` 累加、`mcblas_us` 取最大 `dur_avg`，按 `(-count,K,N,M)` 排序；`LAYER_BY_KN` 硬编码 Qwen2.5-1.5B 五组（`(1536,2048)qkv_proj`, `(1536,1536)o_proj`, `(1536,17920)gate_up_proj`, `(8960,1536)down_proj`, `(1536,151936)lm_head`，未知 `gemm_{K}x{N}`）。
- **生成**：`--shape` 记法 `MxKxN`；目录 `<slug>__M{m}N{n}K{k}`；拷贝 `scripts/template/`；`scripts/kernels/<slug>.cuh` 命中则覆盖 `inc/tmp_use.cuh`；替换 `src/tmp_test.cu` 的 `__M__/__N__/__K__`；`.meta` 写 `kernel/slug/M/N/K/baseline`（**不含** `layer`/`rival_kernel`，step4 前需补齐）。
- **单测模板契约**：`tn`（`trans_a=N`、`trans_b=T`，B 当原生 weight `[N,K]`、`ld=K`）、`batch=1`、数据域 uniform `[-1,1]` seed=100、绝对 `1e-2` 门（`max_diff<0.01`，NaN/Inf→`max_diff=1000` 并打印 `error_rate`）、`speedup=mcblas/kernel > 1`；模板 `tmp_test.cu` 用 `maca.h`/`mc_library_types.h`/`maca_bfloat16.h`/`mcblas.h`（NO cu-bridge）、`WARP_SIZE 64`；`batch==1` 用 `mcblasGemmEx`，否则 `mcblasGemmStridedBatchedEx`（B-first swap 风格）。`exec_mode`：0=both 比较，1=仅基线，2=仅 kernel；main 默认 `0/1/0`，`run.sh` 默认 `100/1000/0`；exec_mode 1/2 下 `precision` 恒 False（跳过比较设 false）。模板 `Makefile` 用 `mxcc -x maca` + `-lmcruntime -lmcpti -lmcblas` 构建；`run.sh` 用 `mx-smi` 自动选卡（最多 60 轮、每 5s）后编译运行。
- **两套 baseline**：`tmp_use.cuh`（= `tmp_warp_ori.cuh`）为默认接线的 warp 模板（13 参 C-first `wmma_launch`、128×128×16、kOffset=8、2×2 warps、双缓冲 20992 B，`KERNEL_B_TRANSPOSE 0`）；`tmp_cute_ori.cuh` 为未接线 CuTe 模板（`KERNEL_B_TRANSPOSE 1`、128×128×128、4-stage、64KB smem，头注释 int8/256 与代码冲突，无 batched 实现）。完整常量/手算见 [operator-template-maca-builtin-bf16-gemm](../../../kernel/shared/examples/operator-template-maca-builtin-bf16-gemm.md)。
- **step3 交接**：只改 `inc/tmp_use.cuh`，保持 `wmma_launch` 符号、13 参签名、`WMMA_TILE_SIZE 128` grid、`block(256)`、`kCaseK`；收敛 `precision=True && speedup>1`；K 是编译期常量 `kCaseK`，换 shape 必换目录重编（K=1536 body 跑 K=8960 静默算错）。
- **口径冲突**：README 把 step3 指向另一项目的 `gemm_builtin_optimizer`，其 `readme.md:58-78` 定义 `runtime_ratio = MACA Builtin 耗时 / 参考基线耗时`（<1 更快，越低越好），与本模板 [`speedup`]（>1 更快，越高越好）方向相反，自动迭代器需适配（详见 [gemm-kernel-harness-contract](gemm-kernel-harness-contract.md)）。
- **示例收敛目录**：`.meta` 为 `layer=gate_up_proj,K=1536,N=17920,M=10,phase=decode,batch=1,trans_a=0,trans_b=1,kernel_variant=cute_thin_k1536,rival_kernel=mcblas__Mck_bf16gemm_tn_128x64x256_2m1n8k_256t_bf16_bf16_fp32_sb_0_0,mcblas_us=52.63`（无日志）；`tmp_use.cuh` 仅 m-tile 0、M<=32、`kCaseK=1536`、`KERNEL_B_TRANSPOSE 0`、64KB smem、输出 fp32；注释称原 bf16 输出写进 float 槽导致 `error_rate≈99.95%`（源文自述，未重跑）。

## step4 写回、plugin 路由与 kCaseK/输出转换

- **step04 生成**（`step04_writeback.py:46-155`）：读收敛目录 `.meta` 的 K/N（缺则退出）、layer、rival_kernel；拷贝 `plugin_template` 到 `<out>/<layer>_K<K>N<N>/`；把 `inc/tmp_use.cuh` 拷成 `csrc/kernels/<rival>_<K>.cuh`；替换 `dispatch.json`/`fused_ops.cu` 的 `__LAYER__/__K__/__N__/__M_LO__/__M_HI__/__KERNEL_FILE__/__RIVAL__`；`--m-range` 默认 `[1,32]`；`--rebuild` 跑 `make -f csrc/Makefile`；`--e2e` 跑 `pip install -e . --no-build-isolation` 后以 `MYOPT_ENABLE=1 MYOPT_STATS=1` 跑 `e2e_smoke.py`。
- **入口与开关**：`pyproject.toml` 的 `[project.entry-points."vllm.general_plugins"] myopt="myopt.plugin:register"`；`plugin.py` 的 `_DONE` 幂等；`MYOPT_ENABLE` 属于 `{1,true,yes,on}` 才启用，否则 log 并保持原生 `F.linear`；缺 `.so` 时 warning 并返回；`register()` 读一次 `dispatch.json`，改路由需重启；`MYOPT_STATS` 使能时 atexit 在 stderr 打 kernel/fallback 计数。
- **两级门与 custom_op**：
  - `_load_table` 把 entries 转为 `{(K,N,dtype): [(lo,hi),...]}`（跳过 `enabled=false`）；`keys=frozenset(table)` 是静态 `(K,N,dtype)` 集合；
  - `@torch.library.custom_op("myopt::gemm", mutates_args=())` 内运行期查 `m_range`：命中分配 fp32 `out` 并调 `ctypes` `launch_gemm(A,B,C,M,N,K,stream)`，否则 `torch.matmul(a,b.t()).to(float32)` 回落；
  - `@gemm.register_fake` 返回 `torch.empty(a.shape[0], b.shape[0], dtype=float32)`，让 M 保持符号，`torch.compile` 不 per-M 重编；
  - `patched F.linear` 仅 `x.dtype==bf16 && x.is_cuda && (K,N,"bfloat16") in keys` 时路由（`reshape(-1,K)`、`weight.contiguous()`、`.to(x.dtype)`、加 bias、`view`），异常 log 后回落 `orig`；**未检查 `weight.dtype`**；输出 `.to(x.dtype)` 在 op 返回 fp32 时多一次转换/拷贝（源文提醒 `aten::copy_` 可能吃掉收益）。
- **`dispatch.json`**：字段 `layer,K,N,m_range,dtype=bfloat16,kernel(仅注解),op=myopt::gemm,enabled,rival_kernel,note`。静态门 `(K,N,dtype)` 在 `F.linear` 查；运行期门 `m_range` 在 op 内查；改 `m_range`/`enabled` 只需重启，不需重编。
- **launcher/build**：`fused_ops.cu` 只 include 一个核、定义 `WARP_SIZE 64`、`extern "C" launch_gemm(A,B,C,M,N,K,stream)` 用 `block(256)`、`grid((M+127)/128,(N+127)/128,1)` 调 13 参 `wmma_launch(C,A,B,M,N,K,M*K,N*K,M*N,1.0f,0.0f,0,1)`；注释契约 tn、B 原生 `[N,K]`、`KERNEL_B_TRANSPOSE 0`；B 布局由 converge 核决定，不能把 `KERNEL_B_TRANSPOSE 1` 的 CuTe 原模板直接套用。`csrc/Makefile`：`CUCC?` 默认容器 cu-bridge cucc，`CXXFLAGS=-std=c++17 -O3 -fPIC -ffast-math`，`CUFLAGS=-DUSE_MACA -DMACA_C500 -use-dim-intrinsic -mllvm -metaxgpu-new-streg-abi=true`，`LDFLAGS=-shared`，目标 `myopt/libfused_ops.so`。
- **kCaseK 单 K 静默算错**：`fused_ops.cu` 只 include 一个核、只导出一个 `launch_gemm`；`dispatch.json` 列多条 entry 都会路由到同一个按单一 `kCaseK` 编译的核——不同 K 会被送进错误 K 的核而静默算错。多 shape 需为每个收敛核生成独立插件（或改用支持多核隔离的插件）；换 shape 必换目录重编。
- **安装与 smoke**：`make -f csrc/Makefile` → `pip install -e . --no-build-isolation`（容器 root + 宿主 git 仓库可能遇 setuptools dubious ownership，源文提到容器内 `safe.directory` 豁免；该设置放宽 git 仓库所有权校验，需理解挂载/权限风险后决定，不作为通用推荐步骤）；`e2e_smoke.py` 在 `import vllm` 前 `setdefault("VLLM_ENABLE_V1_MULTIPROCESSING","0")`，`LLM(dtype="bfloat16", enforce_eager=False, gpu_memory_utilization=..., compilation_config={"cudagraph_mode":"NONE"})`，`SamplingParams(temperature=0.0,max_tokens=...)` + `llm.chat`；`MYOPT_ENABLE=1 MYOPT_STATS=1` 应看到 `F.linear 已 patch` 与 `kernel=N`（N>0），`MYOPT_ENABLE=0` 对照文本。
- **ON/OFF 提速**：`run_two_csv.sh` 默认 `ONLY=both`、`TARGET_N=17920`：OFF→ON 两遍只翻 `MYOPT_ENABLE`，内建 `vllm bench serve --profile`，解析后 grep `TARGET_N` 行；提示 ON 核 backend 可能是 `其他`（`myopt::gemm`/`wmma_launch` 不在 tag_backend 正则），OFF 为 `mcBLAS`。step4 自述只保证“正确注册 + 正确路由”，速度必须用 OFF/ON 实测（本卡未运行）。

## 闭环证据门、结果口径与冲突

- **结果标签对照**：
  - step2 模板：`<time_cublas>... us`（内部 ms×1000）、`<time_macabuiltin>... us`、`<speedup>=mcblas/kernel`（>1 快）、`<precision>True|False`（绝对 1e-2）。
  - 外部 `gemm_builtin_optimizer` / 64_64_64：`<time_cublas>`/`<time_macabuiltin>` 无单位（ms）、`<runtime_ratio>=wmma/cublas`（<1 快）。readme 列 11 个 shape ratio 0.66–1.98（最小 5000_128_32=0.66；无日志）。
  - 外部 `maca-ut-builder`：`<time_before_opt>... ms`、`<time_after_opt>... ms`、`<runtime_ratio> opt/ori`（<1 快）。
  - 完整对照/手算见 [gemm-kernel-harness-contract](gemm-kernel-harness-contract.md)。
- **迭代/停止口径**：`gemm_builtin_optimizer` SKILL 要求每轮改 `inc/tmp_use.cuh` → 跑 `run.sh 500 500 0` → 解析 time_macabuiltin/runtime_ratio → 追加 ITERATIONS.md → git commit；连续 3 次改进 <5% 重新 trace-report；停止条件：`runtime_ratio ≤ 0.5`（原文括注“在 cuBLAS 10%以内”，字面不一致，保留冲突）、30 次无改进且达物理极限、30+ 方向；readme 写“连续改进<5%”与 SKILL 的“连续 3 次”不一致。这些是源文档流程，源仓无对应运行记录。
- **已知冲突**：
  - `run_vllm_profile_dual.sh` 的 `--cuda-graph off` 加 `--enforce-eager` 与闭环铁律（绝不 --enforce-eager）冲突；
  - step2 `speedup` 与 step3 外部 `runtime_ratio` 方向相反；
  - `step02_gen.py` 生成 `.meta` 缺 `layer`/`rival_kernel`，step4 会回落默认值；
  - 模板内部矛盾（`tmp_cute_ori` 头注释 int8/256 vs 代码 bf16/128；`kLdsNumPerThread` 注释 16 vs 8；64_64_64 load helper 与 `LOAD_VEC` 不一致；`MMA_STAGE_MNK` B-first vs 模板 A-first）见模板卡；
  - 源文档/配置中的固定路径/容器名/账号/密码/本地路径均为环境特定或敏感信息，本卡未复制。
- **无验证产物/收益记录**：源仓 `vllm_e2e/gemm` 等没有 benchmark/精度/ON-OFF 日志或结果文件；示例 `.meta` 的 `mcblas_us=52.63`、示例注释的 `error_rate≈99.95%` 都没有配套日志，不能当本卡实测；“端到端提速数”是流程末端占位，需要目标环境测量；“零回归”是 fallback 设计目标，不是实测。

## 组件归属：手写模板、mcTlass 库、消费者与 profiling 正则

- **手写模板**：vllm step2 的 `tmp_use.cuh`（warp）与 `tmp_cute_ori.cuh`（CuTe）及薄 M `example/inc/tmp_use.cuh`，还有另一项目的 `64_64_64` 模板——使用 MACA builtin/向量与 mcblas 对拍，**不是 mcTlass 库**。
- **mcTlass 库**：源仓这些 step 文件不 include mcTlass 头文件；mcTlass 只在消费者类名（`MctlassScaledMMLinearKernel`）、profiler 正则（`tag_backend`/`GetProfilerInfo`）、trace 类别与日志注释中以名称出现——只能写“可观测名称/识别”，不能声明 API/精度/性能，见 [mctlass-observable-names-in-consumers-and-profilers](../../../kernel/mctlass/guides/mctlass-observable-names-in-consumers-and-profilers.md)。
- **消费者**：vLLM-MetaX W8A8 类链（`quant_method → scheme → scheme.kernel`）与自写 OOT plugin（`F.linear` patch / `myopt::gemm`）分别见 [vllm-metax-w8a8-linear-class-hierarchy](../../../inference/vllm/guides/vllm-metax-w8a8-linear-class-hierarchy.md) 与 [out-of-tree-gemm-plugin-writeback](../../../inference/vllm/guides/out-of-tree-gemm-plugin-writeback.md)。
- **profiling 正则**：`tag_backend`/`GetProfilerInfo`/trace-category 只按名称分类，不能证明真实 kernel 归属或性能；MACA 语义类别见 [maca-torch-profiler-category-patterns](../../../metax/maca/guides/maca-torch-profiler-category-patterns.md)。

## 证据边界与未验证项

- 全部来源为 `metax_agent4kernel_all-master` 的 `vllm_e2e/gemm`（及 `profile_gemmshape`、`gemm_kernel_optimize_assistant`）切片，登记于 `sources/evidence/agent4kernel-gemm/manifest.tsv`。
- 未在本仓运行任何 step1–step4 脚本、未采集 trace、未跑单测/编译插件/跑 e2e 或 ON-OFF；所有缺陷是源码静态阅读，未复现；不声明平台/精度/性能支持；源文中的路径/容器/账号/凭据未复制。
- 细分卡：[vllm-gemm-op-profiling-csv](../../../inference/vllm/guides/vllm-gemm-op-profiling-csv.md)、[gemm-casegen-ut-contract](../../../inference/vllm/guides/gemm-casegen-ut-contract.md)、[out-of-tree-gemm-plugin-writeback](../../../inference/vllm/guides/out-of-tree-gemm-plugin-writeback.md)、[gemm-kernel-harness-contract](gemm-kernel-harness-contract.md)、[operator-template-maca-builtin-bf16-gemm](../../../kernel/shared/examples/operator-template-maca-builtin-bf16-gemm.md)。

## 相关卡与参考

- [vllm-gemm-op-profiling-csv](../../../inference/vllm/guides/vllm-gemm-op-profiling-csv.md)
- [gemm-casegen-ut-contract](../../../inference/vllm/guides/gemm-casegen-ut-contract.md)
- [out-of-tree-gemm-plugin-writeback](../../../inference/vllm/guides/out-of-tree-gemm-plugin-writeback.md)
- [gemm-kernel-harness-contract](gemm-kernel-harness-contract.md)
- [operator-template-maca-builtin-bf16-gemm](../../../kernel/shared/examples/operator-template-maca-builtin-bf16-gemm.md)
- [maca-gemm-shape-patterns](../optimizations/maca-gemm-shape-patterns.md)
- [profiler-gemm-shape-and-trace-gates](../../../kernel/shared/runbooks/profiler-gemm-shape-and-trace-gates.md)
- [mctlass-observable-names-in-consumers-and-profilers](../../../kernel/mctlass/guides/mctlass-observable-names-in-consumers-and-profilers.md)
- [vllm-metax-w8a8-linear-class-hierarchy](../../../inference/vllm/guides/vllm-metax-w8a8-linear-class-hierarchy.md)
- 辅助说明（非源仓原文、未被 manifest 观测，不作为技术依据）：[sources/evidence/agent4kernel-gemm/README.md](../../../../sources/evidence/agent4kernel-gemm/README.md)
