---
type: Guide
title: 三套 MACA GEMM harness/模板契约对照：标签、时间单位、比值方向、数据域、exec_mode 与已知 bug
description: 对照源仓三套 GEMM 单测 harness（vllm_e2e gemm-gen-case、maca-ut-builder/19_ReLU、gemm_builtin_testgen/64_64_64）的标签与时间单位、speedup vs runtime_ratio 方向、数据域/seed、容差与比较对象、exec_mode 默认值冲突、编译 flags、固定路径/模板限制与已知 bug；含手算换算示例与证据边界。
tags:
- task.validation
- task.testing
- task.optimization
- topic.tooling
- topic.compilation
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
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
- key: vllm-template-test
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/src/tmp_test.cu#L1-L407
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
- key: maca-skill-spec
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/SKILL.md#L1-L103
  role: reference
- key: maca-skill-dir
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/SKILL.md#L115-L231
  role: reference
- key: maca-skill-test
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/SKILL.md#L538-L702
  role: reference
- key: maca-skill-validate
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/SKILL.md#L702-L750
  role: reference
- key: maca-ex-makefile
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/examples/19_ReLU_run/Makefile#L1-L25
  role: constraint
- key: maca-ex-run
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/examples/19_ReLU_run/run.sh#L1-L55
  role: implementation
- key: maca-ex-common
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/examples/19_ReLU_run/inc/common.h#L99-L170
  role: implementation
- key: maca-ex-test
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/examples/19_ReLU_run/src/tmp_test.cu#L1-L177
  role: implementation
- key: maca-ex-trace-env
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/examples/19_ReLU_run/config/trace_report_env.yaml#L1-L15
  role: constraint
- key: testgen-skill
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/SKILL.md#L17-L82
  role: reference
- key: testgen-makefile
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/Makefile#L1-L34
  role: constraint
- key: testgen-run
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/run.sh#L1-L55
  role: implementation
- key: testgen-test
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/src/tmp_test.cu#L1-L174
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
- key: optimizer-readme
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/readme.md#L58-L78
  role: reference
- key: optimizer-skill
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_optimizer/SKILL.md#L104-L119
  role: reference
aliases:
- gemm-kernel-harness-contract
- GEMM harness runtime_ratio speedup 时间单位
- wmma_launch 13 参 vs 6 参
- gemm 单测标签对照
- exec_mode 0 1 2
- checkresult 阈值
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: harness-vllm-casegen
  kind: code
  section: vLLM gemm-gen-case harness 契约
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
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/src/tmp_test.cu#L38-L405
  note: vLLM gemm-gen-case harness：内嵌 mcBLAS 参考，time_cublas/time_macabuiltin 以 us 输出，speedup=mcblas/kernel（>1 更快），数据域 [-1,1]/seed=100，精度门绝对 1e-2，exec_mode 0/1/2 默认 0/1/0；输出与默认冲突见正文。
- id: harness-maca-ut-builder
  kind: code
  section: maca-ut-builder/19_ReLU harness 契约
  scope:
    platforms:
    - c500
  evidence:
  - maca-skill-spec
  - maca-skill-dir
  - maca-skill-test
  - maca-skill-validate
  - maca-ex-test
  - maca-ex-common
  - maca-ex-run
  - maca-ex-makefile
  - maca-ex-trace-env
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/SKILL.md#L538-L750
  note: maca-ut-builder/19_ReLU harness：以同 spec 的 ori 核为参考，time_before_opt/time_after_opt 单位 ms，runtime_ratio=opt/ori（<1 更快），用 spec atol（默认 0.1）或 common.h 硬编码阈值；exec_mode 1/2 下未运行侧时间字段未初始化，比值可能为 0/垃圾/inf/nan，且存在 precision 假阳性。
- id: harness-gemm-builtin-testgen
  kind: code
  section: gemm_builtin_testgen/64_64_64 harness 契约
  scope:
    platforms:
    - c500
  evidence:
  - testgen-skill
  - testgen-test
  - testgen-run
  - testgen-makefile
  - optimizer-readme
  - optimizer-skill
  - example-meta
  - example-tmp-use-head
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/src/tmp_test.cu#L1-L174
  note: gemm_builtin_testgen/64_64_64 harness：内嵌 cublasGemmStridedBatchedEx 参考，time_cublas/time_macabuiltin 无单位（实为 ms），runtime_ratio=wmma/cublas（<1 更快），绝对 1e-2 门；main 默认 0/1/2，直接运行只跑 wmma。
- id: harness-comparison-and-conversions
  kind: doc
  section: 三套 harness 对照与手算换算
  scope:
    platforms:
    - c500
  evidence:
  - vllm-template-test
  - maca-ex-test
  - testgen-test
  - optimizer-readme
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/src/tmp_test.cu#L1-L407; maca_kernel_optimize_assistant/skills/maca-ut-builder/examples/19_ReLU_run/src/tmp_test.cu#L1-L177; gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/src/tmp_test.cu#L1-L174; gemm_kernel_optimize_assistant/readme.md#L58-L78
  note: 三套 harness 对照与换算：A 的 speedup=参考/kernel（>1 快）与 B/C 的 runtime_ratio=kernel/参考（<1 快）方向相反；例 kernel=45ms、基线=52.63ms 时 1.1696 与 0.8550 互为倒数，详见正文表。
- id: harness-defaults-conflicts-and-bugs
  kind: doc
  section: 默认参数冲突与已知 bug
  scope:
    platforms:
    - c500
  evidence:
  - vllm-template-run
  - vllm-template-test
  - maca-skill-dir
  - maca-skill-test
  - maca-ex-test
  - maca-ex-common
  - testgen-run
  - testgen-test
  - testgen-skill
  - example-meta
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/examples/19_ReLU_run/src/tmp_test.cu#L126-L177
  note: 默认参数与静态 bug：三套 main/run.sh 的 exec_mode 默认不一致；A 的 exec_mode 1/2 恒 precision=False；B 的 19_ReLU 在 1/2 下读取未初始化时间并可能假阳性，且 checkresult 与 spec atol 双轨；C 的 load helper 与 LOAD_VEC 不一致。
- id: harness-boundary
  kind: doc
  section: 证据边界
  scope:
    platforms:
    - c500
  evidence:
  - gen-case-skill
  - maca-skill-validate
  - testgen-skill
  - vllm-template-test
  locator: vllm_e2e/gemm/skills/gemm-gen-case/SKILL.md#L1-L48; maca_kernel_optimize_assistant/skills/maca-ut-builder/SKILL.md#L702-L750; gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/SKILL.md#L17-L82; vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/src/tmp_test.cu#L1-L407
  note: 来源为三套 harness 的 SKILL/模板/示例静态切片；未编译或运行，未复测标签、精度或性能，示例 mcblas_us/error_rate 不构成本卡实测。
---
# 三套 MACA GEMM harness/模板契约对照

## 核心结论

- 三套 harness 都输出精度与耗时但口径不同：vLLM gemm-gen-case 用 us 标签且 `speedup=mcblas/kernel`（>1 快）；maca-ut-builder/19_ReLU 用 ms 标签且 `runtime_ratio=opt/ori`（<1 快）；testgen/64_64_64 用无单位 ms 标签且 `runtime_ratio=wmma/cublas`（<1 快）。A 与 B/C 的比值方向相反。
- 默认值与缺陷需先核对：A main 默认 `0/1/0`，B 生成模板 main 默认 `5/1000/0`（19_ReLU `exec_mode 1/2` 读取未初始化时间并可能假阳性），C main 默认 `0/1/2`（直接运行只跑 wmma、`cublas_time=0` 会除零/精度 False）；`run.sh` 与 main 默认值也不同。
- 需要单测生成/模板细节时跳转 [gemm-casegen-ut-contract](../../../inference/vllm/guides/gemm-casegen-ut-contract.md) 与 [operator-template-maca-builtin-bf16-gemm](../../../kernel/shared/examples/operator-template-maca-builtin-bf16-gemm.md)；需要 shape 决策或完整优化流程时跳转 [maca-gemm-shape-patterns](../optimizations/maca-gemm-shape-patterns.md) 与 [vllm-gemm-optimization-loop](vllm-gemm-optimization-loop.md)。

> 本卡只比较源仓 `metax_agent4kernel_all-master` 中三套 GEMM 单测 harness 的**接口与契约**（标签、单位、方向、数据域、容差、exec_mode、编译参数、已知 bug），不声明某套更好或已实测；实现细节分见 [gemm-casegen-ut-contract](../../../inference/vllm/guides/gemm-casegen-ut-contract.md) 与 [operator-template-maca-builtin-bf16-gemm](../../../kernel/shared/examples/operator-template-maca-builtin-bf16-gemm.md)。

## vLLM gemm-gen-case harness 契约

来源：`vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/{src/tmp_test.cu,Makefile,run.sh}`、`step02_gen.py`、`SKILL.md`、`gemm-bench-loop/SKILL.md`。

- **输入/产物**：`step02_gen.py` 产出 `work/<slug>__M{M}N{N}K{K}/`，含 `inc/tmp_use.cuh`（template 自带或 `scripts/kernels/<slug>.cuh`）、`src/tmp_test.cu`（`__M__/__N__/__K__` 已替换）、`Makefile`、`run.sh`、`.meta`（`kernel/slug/M/N/K/baseline`）。
- **模板头与宏**：`tmp_test.cu:8-14` 注释“MACA native headers — NO cu-bridge”，包含 `maca.h`/`mc_library_types.h`/`maca_bfloat16.h`/`mcblas.h`、`WARP_SIZE 64`，默认 `#include "tmp_use.cuh"`（`tmp_ori` 注释）。`KERNEL_B_TRANSPOSE` 由 `tmp_use.cuh` 定义：warp 基线 0，CuTe 原始模板 1 并在 host 把 B `[K,N]` 转置为 `[N,K]`。
- **数据域/seed**：`init_bf16_data` 固定 `seed=100`、`std::mt19937`、`uniform_real_distribution<float>(-1.0f, 1.0f)`。源注释解释不用模板原生 `[-10,10]`：生产 shape K 大（1536~8960）时 C 量级随 K 增大，`[-10,10]` 会使 C~1e3、bf16 舍入使 `max_diff` 越 `1e-2` 绝对门产生假 `precision=False`。
- **参考调用**：`batch==1` 用 `mcblasGemmEx`，`batch>1` 用 `mcblasGemmStridedBatchedEx`；参数顺序 `(trans_b, trans_a, N, M, K, &alpha, d_B, ..., d_A, ..., C_blas, ...)` 为 B-first swap 风格；`ldB_mc=trans_b?K:N`、`ldA_mc=trans_a?M:K`、`ldC_mc=N`；batch stride 互换。计时循环 `beta_zero=0.0f`，`use_beta=true` 只在计时后用 `beta_actual` 重跑一次做精度比对。
- **精度/容差**：仅 `exec_mode==0` 比较；每元素 `diff=|C_blas-C_wmma|`，`kThreshold=0.01` 绝对门；遍历 `sizeC` 个元素，NaN/Inf 置 `max_diff=1000` 并 `break`；超阈值统计 `error_count`/`max_error_diff` 并打印 `error_rate=100*error_count/sizeC`；`result_is_right=(max_diff<0.01)`；`exec_mode 1/2` 跳过比较并令 `result_is_right=false`。
- **比值方向**：`time_rate = cublas_time / wmma_time`，输出标签 `<speedup>`，注释明确 `speedup = mcblas/kernel > 1` 表示 kernel 更快；任一时间为非正时输出 0。
- **标签与单位**：
  - 3 个信息标签：`<warm_up_count>`、`<test_count>`、`<exec_mode>`；
  - `<params>M=%d,N=%d,K=%d,batch=%d,trans_a=%d,trans_b=%d,a_type=%s,b_type=%s,c_type=%s,alpha=%.4f,beta=%.4f,use_beta=%d</params>`；
  - `<time_cublas>%.6f us</time_cublas>`、`<time_macabuiltin>%.6f us</time_macabuiltin>`：内部 `mcEventElapsedTime` 得毫秒平均值，打印时 `*1000.0f` 并带字面 `" us"`；
  - `<speedup>%f</speedup>`、`<precision>True|False</precision>`。
- **默认值**：`main` 默认 `warm_up=0,test_count=1,exec_mode=0`；`trans_a=MCBLAS_OP_N`、`trans_b=MCBLAS_OP_T`（argv[4]/[5] 可覆盖）；`batch=1`；`c_type` 变量值是 `"bf16"` 而注释写默认 `"fp32"`（仅打印、不驱动计算，文案冲突）；`alpha=1.0,beta=0.0,use_beta=false`。`run.sh` 默认 `(100,1000,0)`，`mx-smi` 选空闲卡 `max_retry=60`（约 5 分钟）后 exit 1。
- **编译**：Makefile 用 `$(MACA_PATH)mxgpu_llvm/bin/mxcc`；`CFLAG=-O2 -x maca -mllvm -metaxgpu-disable-bsm-offset=0 -mllvm -structurizecfg-skip-uniform-regions=true -mllvm -metaxgpu-igroup=true -mllvm -misched-postra=true -use-dim-intrinsic -mllvm -metaxgpu-new-streg-abi=true -std=c++17`；`LIBS=-L$(MACA_PATH)lib -lmcruntime -lmcpti -lmcblas`。
- **交接**：step3 只改 `inc/tmp_use.cuh`，保持 `wmma_launch` 13 参入口、`WMMA_TILE_SIZE 128`、`block(256)`、`kCaseK`；收敛判据 `precision=True && speedup>1`。

## maca-ut-builder/19_ReLU harness 契约

来源：`maca_kernel_optimize_assistant/skills/maca-ut-builder/SKILL.md` 与 `examples/19_ReLU_run/**`。

- **输入/schema**：支持 YAML 算子规格、Torch 实现、文字描述三种输入，归一化为 YAML `operator`（`name/family/semantics/params/inputs/outputs/dimensions/tolerance/target`）；family 为 `elementwise | reduction | softmax | layernorm | matmul`；默认值：dtype `fp32`、layout `contiguous`、dimensions `B=1024,N=16384`、tolerance `atol=0.1`（`rtol=0.0001` 保留字段，`checkresult` 以 atol 为主）、默认容器名/输出根为环境特定值（本卡不复制）。
- **目录协议**（`:115-231`）：`{op_name}_run/` 含 `Makefile`、`run.sh`、`config/trace_report_env.yaml`、`inc/{common.h,tmp_ori.cuh,tmp_check.cuh,tmp_use.cuh}`、`src/tmp_test.cu`；`tmp_check.cuh` 是 `tmp_ori.cuh` 的副本（向后兼容）；`tmp_use.cuh` 初始与 `tmp_ori.cuh` 相同但 `_ori` 后缀改为 `_opt`。
- **编译**：Makefile 用 `$(MACA_PATH)tools/cu-bridge/bin/cucc`；`LIBS=-lmcruntime -lmxc-runtime64 -lcurand -lmcToolsExt`；`CFLAG=-D_MACACC_RTC__ -D__FAST_HALF_CVT__ -O3 -arch=sm_80 -use-dim-intrinsic -mllvm -metaxgpu-new-streg-abi=true --fast-bfloat16-math rz -DUSE_MACA`；`test_maca` 链接加 `--kernel-probe 0`；`asm` 目标用于 `-maca-device-only -aop -S -o test.asm`。
- **run.sh / 默认参数**：SKILL 的 `run.sh` 模板默认 `warm_up_count=5`、`test_count=1000`、`exec_mode=0` 且固定 `MACA_VISIBLE_DEVICES=0`；19_ReLU 示例 `run.sh` 默认 `100/1000/0`，未设 `MACA_VISIBLE_DEVICES` 时用 `mx-smi` 自动选卡（全忙每 5s 无限重试）。
- **tmp_test 生成协议**（`:538-702`）：
  - main 默认 `warm_up_count=5, test_count=1000, exec_mode=0`；
  - `exec_mode`：`0` 双跑 ori+opt 精度对比；`1` 仅 ori（baseline 单独基准）；`2` 仅 opt（trace profiling）；
  - 计时：每轮 `cudaEventRecord(start,0)` → kernel → `cudaEventRecord(stop,0)` → `Synchronize` → `cudaEventElapsedTime`，`total/time_count` 得 **ms** 平均，打印 `origin fprop average time: %f ms` / `opt fprop average time: %f ms`；
  - 数据初始化：数据张量 `(i*7)%127`；名含 `gamma/weight/scale` 的张量 `1.0f+0.01f*((i*7)%127)`；名含 `beta/bias` 的 `0.01f*((i*7)%127)`；
  - 精度：`check_result_custom<T>(ref, test, n, atol, name)` 统计 `fabsf(test-ref) > atol` 个数，前 10 个打印 mismatch，返回 bool；多输出全部通过才 `is_right`；默认 `atol=0.1`；
  - 输出标签：**7 个**——`<warm_up_count>`、`<test_count>`、`<exec_mode>` + `<time_before_opt>%f ms</time_before_opt>`、`<time_after_opt>%f ms</time_after_opt>`、`<runtime_ratio> %f</runtime_ratio>`（注意 `>` 后有空格）、`<precision>%s</precision>`；`runtime_ratio = opt_time / ori_time`，**<1 更快**（越小越好）；
  - 验证标准：编译/运行通过、四标签可解析、`precision=True`、初始 ori==opt 时 `runtime_ratio≈1.0`；失败最多重试 3 次。
- **19_ReLU 示例差异/缺陷**：
  - `inc/common.h:99-170` 的 `checkresult` 阈值是硬编码：`sizeof(T)==4`（float）→ `0.1`；`sizeof(T)==1` → `1e-7`；其他（含 half/bf16）→ `1e-4`；`int32_t` 特化要求精确相等。它**不读** spec 的 `tolerance.atol/rtol`，与 SKILL 生成的 `check_result_custom` 契约不同。
  - `src/tmp_test.cu:9-14,126-177` 的 `ResultStruct` 字段无默认初值。`main` 无论 `exec_mode` 是什么都打印 `<runtime_ratio> %f` = `result1.opt_time / result1.ori_time`：`exec_mode 1`（仅 ori）时 `opt_time` 未赋值、`exec_mode 2`（仅 opt）时 `ori_time` 未赋值；未初始化值可能是 0/垃圾/NaN，输出可能为垃圾比值、0 或 inf/nan，不能按固定值预期。且 `exec_mode != 0` 分支把 `result_is_right=true`（没做比较却输出 `<precision>True</precision>`，假阳性）。
  - 示例 `run.sh` 默认 `100/1000/0`，而示例 `tmp_test.cu` main 默认 `5/1000/0`；SKILL 文档文字与代码也有 5 vs 100 的漂移。
  - `config/trace_report_env.yaml` 给出 trace-report 所需的 `CONTAINER_NAME/SERVER_USER/SERVER_HOST/LOCAL_WORKDIR/REMOTE_WORKDIR/OP_EXEC_CMD/MACA_VISIBLE_DEVICES` 等键（示例值含环境特定路径/容器，本卡未复制）。

## gemm_builtin_testgen/64_64_64 harness 契约

来源：`gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/{SKILL.md,reference/template/64_64_64/**}`、`gemm_builtin_optimizer/{SKILL.md,readme.md}`、`gemm-writeback/references/example_.../.meta` 与 `tmp_use.cuh`。

- **template 复制与改 shape**：SKILL 输入记法为 `M_N_K`，要求把 `64_64_64/` 整目录复制到目标工作区，只改 `src/tmp_test.cu` 中 `main()` 的 `ResultStruct result = test_bf16gemm(M,N,K, warm_up_count, test_count, exec_mode);` 三个整数；不改 `run.sh`、`Makefile`、`inc/tmp_use.cuh`、`inc/tmp_ori.cuh`（除非为新目录必须修路径）；在容器执行 `bash run.sh 10 100 0`，编译并输出 `<time_cublas>`、`<time_macabuiltin>`、`<runtime_ratio>`、`<precision>` 才算完成。固定模板/目标路径与容器名是环境特定值，本卡不复制。
- **头文件与宏**：`tmp_test.cu` include `cuda.h`/`cuda_bf16.h`/`cublas_v2.h`、`common.h`、`ptx.h`，定义 `WARP_SIZE 64`，并 include `tmp_use.cuh`（`tmp_ori` 注释）。
- **数据**：`A[i]=__float2bfloat16(std::sin(i*0.001f))`、`B[i]=__float2bfloat16(std::sin(i*0.002f+1.0f))`、`C_wmma/C_blas` 初始 0；不是随机 seed，也没有 `[-1,1]` uniform。
- **计时与参考**：`cudaEventRecord/ElapsedTime` 得 ms 平均；参考调用 `cublasGemmStridedBatchedEx(handle, OP_N, OP_N, N, M, K, &alpha, B, CUDA_R_16BF, N, K*N, A, CUDA_R_16BF, K, M*K, &beta, C_blas, CUDA_R_32F, N, M*N, batchCount=1, CUBLAS_COMPUTE_32F, CUBLAS_GEMM_DEFAULT_TENSOR_OP)`（B-first swap 风格，batch 恒 1）。
- **比较/容差**：遍历全部 `M*N` 元素 `diff=|C_blas-C_wmma|`，`max_diff` 取最大，inf/nan 时置 `max_diff=1000`（但**不 break**，继续循环），打印前 3 个 `C_blas`/`C_wmma`；`result_is_right=(max_diff<1e-2)`；`time_rate = wmma_time / cublas_time` 无条件计算（方向 **<1 更快**，即 runtime_ratio）。
- **输出标签**：`<warm_up_count>`、`<test_count>`、`<exec_mode>`、`<time_cublas>%f</time_cublas>`、`<time_macabuiltin>%f</time_macabuiltin>`（**无单位**，实为 ms，未乘 1000）、`<runtime_ratio>%f</runtime_ratio>`、`<precision>True|False</precision>`。
- **默认值冲突**：`main` 默认 `warm_up=0,test_count=1,exec_mode=2`；`run.sh` 默认 `100 1000 0`。直接运行 `./test_maca`（无参数）会走 `exec_mode=2`：只跑 wmma、`cublas_time=0` → `time_rate=wmma/0` 为 inf/nan，且未运行的 `C_blas` 保持 0 使 `max_diff` 很可能超 1e-2 而 `precision=False`。**要用 baseline 对比必须传 exec_mode=0（例如 `bash run.sh 500 500 0` 或 `run.sh 10 100 0`）**。
- **run.sh 选卡**：导出 `MACA_PATH`，未设 `MACA_VISIBLE_DEVICES` 时用 `mx-smi` 解析忙卡并随机挑空闲卡，全忙每 5s 重试（无 max_retry 上限）；`make clean && make test_maca && ./test_maca warm test exec`。
- **编译**：Makefile `maca_cc=$(MACA_PATH)tools/cu-bridge/bin/cucc`，`LIBS=-lcurand -lcublas -lcudart`，`CFLAG=-D_MACACC_RTC__ -D__FAST_HALF_CVT__ -O3 -arch=sm_80 -use-dim-intrinsic -mllvm -metaxgpu-new-streg-abi=true --fast-bfloat16-math rz -DUSE_MACA`。
- **外围优化器口径**：`gemm_builtin_optimizer/SKILL.md:104-119` 从 `run.sh` 输出解析 `<time_cublas>`、`<time_macabuiltin>`、`<runtime_ratio>`、`<precision>`；`readme.md:58-78` 定义 `runtime_ratio = MACA Builtin 耗时 / 参考基线耗时`，**<1 表示快于基线**，列 11 个 shape 的 ratio 0.66–1.98（最小为 5000_128_32=0.66；无日志，source-reported）。另一套 vLLM step2 输出 `<speedup>=基线/kernel`（>1 更快），方向相反，不能混用解析器。
- **示例薄 M 核**：`writeback/references/example_gate_up_proj_10_decode/.meta` 与 `tmp_use.cuh` 显示 `kCaseK=1536`、仅 M<=32、静态 64KB smem、输出 fp32；源文注释记录原 bf16 输出写进 float 槽导致 `error_rate≈99.95%`（未重跑）。

## 三套 harness 对照与手算换算

| 维度 | A. vLLM gemm-gen-case | B. maca-ut-builder / 19_ReLU | C. gemm_builtin_testgen / 64_64_64 |
|---|---|---|---|
| 参考实现 | 内嵌 `mcblasGemmEx`/`mcblasGemmStridedBatchedEx` | 同 spec 的 `ori` kernel（不是外部库） | 内嵌 `cublasGemmStridedBatchedEx` |
| 时间标签/单位 | `<time_cublas>`/`<time_macabuiltin>`，带 `" us"`（内部 ms×1000） | `<time_before_opt>`/`<time_after_opt>`，带 `" ms"` | `<time_cublas>`/`<time_macabuiltin>`，无单位（实为 ms） |
| 比值标签/方向 | `<speedup>` = 基线/kernel，**>1 更快** | `<runtime_ratio> %f` = opt/ori，**<1 更快**（标签 `>` 后有空格） | `<runtime_ratio>%f` = wmma/基线，**<1 更快** |
| 精度比较对象 | kernel vs mcblas（float64 cast diff） | ori vs opt（同输入两 kernel） | wmma vs 内嵌基线（double diff） |
| 容差/门限 | 绝对 `max_diff<0.01`；NaN/Inf→1000 且 break；打印 error_rate | SKILL `check_result_custom(atol=0.1 默认，rtol 保留)`；19_ReLU `checkresult` 硬编码 0.1/1e-7/1e-4/int32 精确 | 绝对 `max_diff<0.01`；NaN/Inf→1000 不 break |
| 数据域/种子 | uniform `[-1,1]`，seed=100 mt19937 | 整数派生 `(i*7)%127`（gamma/weight/scale 与 beta/bias 变体） | 确定性 `sin(i*0.001)` / `sin(i*0.002+1)` |
| exec_mode | 0=both、1=仅基线、2=仅 kernel；main 默认 0/1/0；run.sh 默认 100/1000/0 | 0=both、1=ori、2=opt；生成模板 main 默认 5/1000/0；SKILL run.sh 5/1000/0；19_ReLU run.sh 100/1000/0 | 0=both、1=基线、2=kernel；main 默认 0/1/2；run.sh 默认 100/1000/0 |
| 入口/模板 | 13 参 C-first `wmma_launch`（warp 模板 2-stage 128×128×16；CuTe 4-stage 128×128×128 未接线） | 按 family 生成 `test_tmp_kernel_{ori,opt}`；elementwise/reduction/softmax/layernorm/matmul | 6 参 host `wmma_launch(A,B,C,M,N,K)`；64_64_64 32×32×16 |
| 编译 | mxcc `-x maca` + `-lmcruntime -lmcpti -lmcblas` | cucc `-arch=sm_80 ...` + `-lmcruntime -lmxc-runtime64 -lcurand -lmcToolsExt`（test_maca 加 `--kernel-probe 0`） | cucc 同风格 + `-lcurand -lcublas -lcudart` |
| 初始验证 | precision True、speedup>1（与基线比） | ori==opt 时 precision True、runtime_ratio≈1.0 | `tmp_ori==tmp_use` 时 precision True、ratio≈1.0（需 exec_mode 0） |

**手算换算例子**（假设 kernel=45.0 ms，基线=52.63 ms；仅为算术示例）：

- A：输出 `<time_macabuiltin>45000.000000 us`、`<time_cublas>52630.000000 us`、`<speedup>=52630/45000=1.169555…`（>1 更快）。
- B：输出 `<time_after_opt>45.000000 ms`、`<time_before_opt>52.630000 ms`、`<runtime_ratio> 0.855025…`（45/52.63，<1 更快）。
- C：输出 `<time_macabuiltin>45.000000`、`<time_cublas>52.630000`（按 ms 理解）、`<runtime_ratio>0.855025…`（45/52.63，<1 更快）。
- 同一个 speedup 与 runtime_ratio 互为倒数：`1 / 1.169555 ≈ 0.855025`；解析器若把两者当同一方向会判反。
- 单位换算：A 的 45000 us = 45 ms；若误把 A 的时间当 ms 会放大 1000 倍；C 的时间无单位但数值是 ms，不是 us。

## 默认参数冲突与已知 bug

1. **main 默认 vs run.sh 默认**：A main `0/1/0` vs run.sh `100/1000/0`；B 生成模板 main `5/1000/0`、SKILL run.sh `5/1000/0`，但 19_ReLU run.sh `100/1000/0`（SKILL 注释还写默认 100 1000 0）；C main `0/1/2` vs run.sh `100/1000/0`。
2. **C 直接运行默认只跑 wmma**：`exec_mode=2` 下 `cublas_time=0` → `<runtime_ratio>` 除零（inf/nan），且 `C_blas` 保持 0 导致 precision 通常 False；必须传 `exec_mode=0` 或经 run.sh 默认 0。
3. **A exec_mode 1/2 精度恒 False**：跳过比较时源码显式 `result_is_right=false`，不要误判为数值错误。
4. **B 19_ReLU exec_mode 1/2 比值与精度 bug**：`ResultStruct` 字段无默认初值，main 无条件 `opt_time/ori_time`；未运行侧未初始化（可能为 0/垃圾），输出可能为垃圾比值、0 或 inf/nan；未比较却把 `result_is_right=true`（假阳性 precision）。
5. **B 容差双轨**：SKILL 的 `check_result_custom` 用 spec `atol`（默认 0.1，rtol 未用）；19_ReLU `common.h` 的 `checkresult` 硬编码 float 0.1、1 字节 1e-7、其他 1e-4、int32 精确；两者与 spec 的关系不同。
6. **C 模板 load helper 与 LOAD_VEC 不一致**：64_64_64 派生 `LOAD_VEC_A/B=2`，但 `load_global_a/b_safe_bf16` 固定写 4/8 元素，会重叠/写入 OFFSET padding，正确性未验证（详见 [operator-template-maca-builtin-bf16-gemm](../../../kernel/shared/examples/operator-template-maca-builtin-bf16-gemm.md)）。
7. **A c_type 文案冲突**：变量 `"bf16"` 与注释“默认 fp32”不一致，且 `a_type/b_type/c_type` 仅打印、不改变模板类型。
8. **固定路径/环境值**：三套都含硬编码路径/容器名/模型路径示例（testgen 固定模板/目标根/容器、maca-ut-builder 输出根/默认容器、A 的示例模型路径与 `common_env` 占位）；本卡未复制具体值，也不假定这些路径在其他环境存在。
9. **敏感信息**：源 `gemm_builtin_optimizer/SKILL.md` 与 readme 含服务器账号/密码/主机/本地路径；`maca-ut-builder` spec 与 `trace_report_env.yaml` 含容器/路径示例；本卡全部省略，只保留契约。

## 证据边界

- 全部来自 `metax_agent4kernel_all-master` 的 SKILL/模板/脚本/示例静态切片（`sources/evidence/agent4kernel-gemm/manifest.tsv`；源仓无 `.git`）。
- 未在本仓编译或运行任何 harness，未复测标签输出、精度门或性能；手算例子只是算术换算；源文的 `mcblas_us`/`error_rate`/ratio 表没有配套日志，不作为本卡实测。
- 未复制源码正文或大表；与卡片 [gemm-casegen-ut-contract](../../../inference/vllm/guides/gemm-casegen-ut-contract.md)、[operator-template-maca-builtin-bf16-gemm](../../../kernel/shared/examples/operator-template-maca-builtin-bf16-gemm.md)、[maca-gemm-shape-patterns](../optimizations/maca-gemm-shape-patterns.md)、[vllm-gemm-optimization-loop](vllm-gemm-optimization-loop.md) 配合阅读。

## 相关卡与参考

- [gemm-casegen-ut-contract](../../../inference/vllm/guides/gemm-casegen-ut-contract.md)
- [operator-template-maca-builtin-bf16-gemm](../../../kernel/shared/examples/operator-template-maca-builtin-bf16-gemm.md)
- [maca-gemm-shape-patterns](../optimizations/maca-gemm-shape-patterns.md)
- [vllm-gemm-optimization-loop](vllm-gemm-optimization-loop.md)
- [out-of-tree-gemm-plugin-writeback](../../../inference/vllm/guides/out-of-tree-gemm-plugin-writeback.md)
- [vllm-gemm-op-profiling-csv](../../../inference/vllm/guides/vllm-gemm-op-profiling-csv.md)
- 辅助说明（非源仓原文、未被 manifest 观测，不作为技术依据）：[sources/evidence/agent4kernel-gemm/README.md](../../../../sources/evidence/agent4kernel-gemm/README.md)
