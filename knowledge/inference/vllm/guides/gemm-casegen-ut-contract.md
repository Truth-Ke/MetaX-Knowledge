---
type: Guide
title: vLLM GEMM step2 单测生成契约与原生 MACA 模板：CSV 过滤、mxcc/mcblas 对拍、warp/CuTe 基线与 step3/4 交接
description: vllm_e2e/gemm step2（gemm-gen-case）的输入契约、step02_gen 生成规则、原生 MACA 模板（maca.h/mcblas.h、mxcc Makefile、mcblasGemmEx swap trick、数据域/seed/1e-2 门、us 标签、speedup 方向）、warp 与未接线 CuTe 两套基线、已知缺陷与 step3/step4 交接（kCaseK、入口契约）。
tags:
- task.implementation
- task.validation
- task.testing
- task.optimization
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
- key: template-makefile
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/Makefile#L1-L27
  role: constraint
- key: template-run
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/run.sh#L1-L61
  role: implementation
- key: template-test-cu
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/src/tmp_test.cu#L1-L407
  role: implementation
- key: template-tmp-use
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_use.cuh#L1-L194
  role: example
- key: template-tmp-warp-ori
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_warp_ori.cuh#L1-L194
  role: example
- key: template-tmp-cute-ori
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L1-L630
  role: example
- key: bench-loop-skill
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-bench-loop/SKILL.md#L12-L21
  role: reference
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
- key: optimizer-readme
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/readme.md#L58-L78
  role: reference
aliases:
- gemm-casegen-ut-contract
- gemm-gen-case step2
- step02_gen.py
- profiler CSV 生成 GEMM 单测
- mcblasGemmEx swap trick
- step2 单测契约
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: step02-csv-filter-and-build
  kind: code
  section: step02 CSV 过滤、聚合与目录生成
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - step02-gen
  - gen-case-skill
  - gemm-readme
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/step02_gen.py#L69-L191
  note: step02_gen.py 从 tagged CSV 读取 aten::mm/addmm、backend=mcBLAS、gemm/gemv 行，解析 input_dims 生成 (M,K,N,bias)，按 (kernel,M,N,K,phase) 聚合并建 <slug>__M{m}N{n}K{k}/ 目录与 .meta；详见正文。
- id: native-template-and-mcblas-ref
  kind: code
  section: 原生 MACA 模板与 mcBLAS 参考对拍
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - template-test-cu
  - template-makefile
  - template-tmp-use
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/src/tmp_test.cu#L1-L407
  note: template/src/tmp_test.cu 使用 MACA native 头文件/mcBLAS 参考，按 tn 契约与 KERNEL_B_TRANSPOSE 处理 B 布局，mcblasGemmEx/StridedBatchedEx 以 (N,M,K) swap trick 对拍；精度门为绝对 1e-2，speedup=mcblas/kernel。
- id: template-makefile-and-run
  kind: config
  section: Makefile 编译参数与 run.sh 选卡
  scope:
    platforms:
    - c500
  evidence:
  - template-makefile
  - template-run
  - gen-case-skill
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/Makefile#L1-L27
  note: template/Makefile 以 mxcc -x maca、MACA include 与 -lmcruntime -lmcpti -lmcblas 构建 test_maca；run.sh 默认 100 1000 0，按 mx-smi 忙卡探测自动选卡（最多 60 轮、每 5s）后编译并运行。
- id: warp-and-cute-baselines
  kind: code
  section: warp baseline 与未接线 CuTe baseline
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - template-tmp-use
  - template-tmp-warp-ori
  - template-tmp-cute-ori
  - template-test-cu
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_use.cuh#L1-L194
  note: tmp_use.cuh（与 tmp_warp_ori.cuh 相同）是默认接线的 13 参 warp 模板：128x128x16、kOffset=8、2x2 warps、双缓冲 20992 B、KERNEL_B_TRANSPOSE 0；tmp_cute_ori.cuh 是未接线的 4-stage 128x128x128 CuTe 风格模板，注释与代码有冲突。
- id: precision-domain-and-counterexamples
  kind: code
  section: 数据域、容差与失败/反例
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - template-test-cu
  - gen-case-skill
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/src/tmp_test.cu#L38-L48
  note: 数据域 [-1,1]/seed=100 与绝对 1e-2 门是模板固定约定；exec_mode 0 才比较，1/2 跳过比较并输出 precision=False；NaN/Inf 置 max_diff=1000，use_beta 计时路径不跑 beta_actual。
- id: handoff-step3-step4
  kind: doc
  section: step3/step4 交接与已知口径冲突
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - bench-loop-skill
  - gemm-readme
  - example-meta
  - example-tmp-use-head
  - example-tmp-use-tail
  - optimizer-readme
  locator: vllm_e2e/gemm/skills/gemm-bench-loop/SKILL.md#L12-L21
  note: step3 只改 inc/tmp_use.cuh、不动入口签名/grid/block/kCaseK，以 precision=True 且 speedup>1 为停止判据；step4 从同一目录读 .meta 的 layer/rival_kernel 并生成 launcher；kCaseK 为编译期常量，换 K 会静默算错。
- id: casegen-boundary
  kind: doc
  section: 证据边界与未验证项
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - gen-case-skill
  - template-run
  - template-test-cu
  - example-meta
  locator: vllm_e2e/gemm/skills/gemm-gen-case/SKILL.md#L1-L48
  note: 来源为 vllm_e2e/gemm step2 脚本/模板/示例的静态切片，未编译或运行模板、未跑 step02_gen；示例值与源文注释不构成本卡实测，模板头文件与敏感路径需在目标环境确认。
---
# vLLM GEMM step2 单测生成契约与原生 MACA 模板

## 核心结论

- `step02_gen.py` 只把 `aten::mm/addmm`、`backend=mcBLAS` 的 GEMM 行变成 `work/<slug>__M{M}N{N}K{K}/` 单测目录；`.meta` 只写 `kernel/slug/M/N/K/baseline`，交给 step4 前必须补 `layer`/`rival_kernel`。
- 默认模板用 `mxcc -x maca` + mcBLAS 对拍，默认接线 `tmp_use.cuh` 是 13 参 warp baseline（128×128×16、`KERNEL_B_TRANSPOSE 0`）；`tmp_cute_ori.cuh` 是未接线 4-stage 模板且注释/代码冲突。
- 精度门是绝对 `1e-2`（仅 `exec_mode=0` 比较），速度口径 `speedup=mcblas/kernel>1`；`exec_mode 1/2` 跳过比较并恒 `precision=False`，`kCaseK` 为编译期常量，换 K 会静默算错。
- 需要对照三套 harness 的标签/方向或写回插件契约时，分别跳转 [gemm-kernel-harness-contract](../../../kernel/shared/guides/gemm-kernel-harness-contract.md) 与 [out-of-tree-gemm-plugin-writeback](out-of-tree-gemm-plugin-writeback.md)。

## step02 CSV 过滤、聚合与目录生成

step2 `gemm-gen-case` 的输入是 step1 的 `profiler_OP_res1_tagged.csv`（或人工给核名+shape），输出 `scripts/work/<slug>__M{M}N{N}K{K}/` 单测目录（`SKILL.md:14-38`、`step02_gen.py:69-191`）。

### 过滤与解析（`step02_gen.py:69-123`）

- 只接受 `cpu_kernel_name` 恰为 `aten::mm` 或 `aten::addmm` 的行。
- `backend` 必须恰为 `mcBLAS`（由 tag_backend 打出）。
- `gpu_kernel_name` 小写后必须含 `gemm` 或 `gemv`，且不得含 `elementwiseadd`/`elementwise_add`（排除 `mcblas::DevDstElementwiseAdd` 之类）。
- `input_dims` 用 `ast.literal_eval` 解析；解析失败跳过。
- 维度取法（`_parse_mkn`）：
  - `aten::mm`：`dims[0]=(M,K)`、`dims[1]=(K,N)`；
  - `aten::addmm`：`dims[1]=(M,K)`、`dims[2]=(K,N)`，且要求两个 K 相等；`bias=True`；
  - 其他或 K 不相等返回 None（跳过）。

### 聚合与排序（`:125-140`）

- 键：`(kernel, M, N, K, phase)`，其中 `kernel` 是去掉尾部 `.`/`...` 截断后的 `gpu_kernel_name`。
- 同键：`count` 累加；`mcblas_us` 取到当前为止**较大**的 `dur_avg`（不是加权平均）。
- 排序：`(-count, K, N, M)`，即按调用次数降序、再按 K/N/M 升序。
- `layer` 标注来自 `LAYER_BY_KN`（硬编码 Qwen2.5-1.5B 五组）：

| (K, N) | layer |
|---|---|
| (1536, 2048) | `qkv_proj` |
| (1536, 1536) | `o_proj` |
| (1536, 17920) | `gate_up_proj` |
| (8960, 1536) | `down_proj` |
| (1536, 151936) | `lm_head` |
| 其他 | `gemm_{K}x{N}` |

未知回落只是可读标注，不影响正确性；换模型后层名可能误导，应按 K/N 核对。

### 生成规则（`:56-65, 166-191`）

- `--shape` 的记法是 **MxKxN**（`1024x8960x1536` → `m=1024,k=8960,n=1536`）；`gen --from <shapes.json>` 直接用每个条目的 `kernel,M,N,K`。
- 目录名：`<slug>__M{m}N{n}K{k}`；`slugify` 先 `strip().rstrip(".").replace("...","")`，再把非字母数字替换为 `_`、去首尾 `_`，空则 `"kernel"`。
- 拷贝 `scripts/template/` 整目录；若 `scripts/kernels/<slug>.cuh` 存在，复制为 `inc/tmp_use.cuh` 并记 `baseline=kernels/<slug>.cuh`，否则用模板自带核并记 `baseline=template`。
- 只对 `src/tmp_test.cu` 做文本替换 `__M__`/`__N__`/`__K__`（batch 恒 1、tn 默认在模板里）。
- 写 `.meta`：`kernel=<name>`、`slug=<slug>`、`M`、`N`、`K`、`baseline`。**注意**：`.meta` 不含 `layer`/`rival_kernel`；step4 writeback 需要这两个字段，交接前要按示例补齐（见下文）。
- 手算目录例子：`--kernel mcblas__Mck_bf16gemm_tn_128x64x256_2m1n8k_256t_bf16_bf16_fp32_sb_0_0 --shape 10x1536x17920`：
  - 解析 `M=10, K=1536, N=17920`；
  - `slugify` 后 `slug=mcblas__Mck_bf16gemm_tn_128x64x256_2m1n8k_256t_bf16_bf16_fp32_sb_0_0`（下划线连续保留）；
  - 目录 `work/<slug>__M10N17920K1536/`，`tmp_test.cu` 中 `M=10,N=17920,K=1536`，`.meta` 记 baseline=template（若无 `kernels/<slug>.cuh`）。

## 原生 MACA 模板与 mcBLAS 参考对拍

来源：`template/src/tmp_test.cu`（407 行）。

### 头文件与宏

- 源文件注释标注“MACA native headers — NO cu-bridge”，包含 `maca.h`、`mc_library_types.h`、`maca_bfloat16.h`、`mcblas.h`（`:8-14`）；定义 `WARP_SIZE 64`，`#include "tmp_use.cuh"`，`tmp_ori.cuh` 被注释（`:13-16`）。
- `KERNEL_B_TRANSPOSE` 由 `tmp_use.cuh` 提供（默认 warp 基线为 0；CuTe 原始模板为 1）。

### 数据域、seed 与 B 转置

- `init_bf16_data`（`:38-48`）：固定 `seed=100`、`std::mt19937`、`uniform_real_distribution<float>(-1.0f, 1.0f)`，`__float2bfloat16` 存储。注释说明必须用 `[-1,1]` 而非原生模板的 `[-10,10]`：生产 shape K 大（1536~8960），C 量级随 K 涨；`[-10,10]` 会让 C~1e3，bf16 舍入使 `max_diff` 越过 `1e-2` 绝对门 → 假 `precision=False`。
- B 布局（`:86-100, 131-135`）：`#if KERNEL_B_TRANSPOSE` 时在 host 构造 `h_B_bf16_T[batch_off + n*K + k] = h_B_bf16[batch_off + k*N + n]`，设备侧拷贝转置后的缓冲并把 `d_B_kernel` 指向它；否则 `d_B_kernel = d_B_bf16`。这是 CuTe 原始 baseline 要求 ColumnMajor B 的兼容路径；warp 基线 `KERNEL_B_TRANSPOSE 0` 直接读原生 `[N,K]`。

### mcBLAS 参考调用（swap trick）

`test_bf16gemm`（`:52-366`）创建 `mcStream_t` 与 `mcblasHandle_t`，`mcblasSetMathMode(handle, MCBLAS_TENSOR_OP_MATH)`；beta 计时固定 `beta_zero=0`，`use_beta` 只影响计时后的精度重跑。

- 调用的都带 `(trans_b, trans_a, N, M, K, &alpha, d_B, MACA_R_16BF, ldB_mc, ..., d_A, MACA_R_16BF, ldA_mc, &beta_zero, C_blas, MACA_R_32F, ldC_mc, ..., MCBLAS_COMPUTE_32F, MCBLAS_GEMM_DEFAULT_TENSOR_OP)`——注意 B 作为第一个矩阵、维度顺序为 N,M,K（源文称 swap trick）。
- `batch == 1` 用 `mcblasGemmEx`，`batch > 1` 用 `mcblasGemmStridedBatchedEx`，后者多传 `strideA_mc=per_batch_B`、`strideB_mc=per_batch_A`、`strideC_mc=per_batch_C` 与 `batch`。
- leading dim：`ldB_mc = do_trans_b ? K : N`、`ldA_mc = do_trans_a ? M : K`、`ldC_mc = N`；`do_trans_a/b` 由 `trans_a == MCBLAS_OP_T` 得出。
- 计时：`mcEventCreate/Record/StreamSynchronize/ElapsedTime`，`wmma_time`/`cublas_time` 存的是毫秒平均值。`use_beta=true` 时计时结束后分别 memset C 再用 `beta_actual` 各跑一次用于比对。
- 变量/输出名：`ResultStruct` 字段叫 `wmma_time`/`cublas_time`/`time_rate`/`result_is_right`，但参考实现是 mcBLAS；`cublas` 是源文保留的字段/标签名，不代表调用另一厂商库。

### 精度比较与输出

- 比较仅在 `exec_mode == 0`（`:294-338`）：
  - `memcpy` 回 host 后遍历 `sizeC` 个元素，`diff = |double(C_blas) - double(C_wmma)|`；
  - `max_diff = max(max_diff, diff)`；遇到 inf/nan 置 `max_diff=1000`、`error_count++` 并打印 `[ERROR]` 后 `break`（后续元素不再检查）；
  - `diff > 1e-2` 时更新 `max_error_diff` 并按前 20 条打印 `[MISMATCH]`、累加 `error_count`；
  - 打印 `max_diff (all N elems)`、`errors_above_1e-02` 与 `error_rate: %.4f%%`；
  - `result.result_is_right = (max_diff < 1e-2)`（绝对门，全元素最大差）。
- `exec_mode != 0`（1=仅基线、2=仅 kernel）跳过比较并把 `result_is_right=false`，打印 `[INFO] ... skipping comparison`；因此 `exec_mode 1/2` 下 `<precision>` 恒为 `False`，不是精度失败。
- 速度口径（`:344-349`）：`if wmma_time>0 && cublas_time>0: time_rate = cublas_time / wmma_time else 0`；注释明确 `speedup = mcblas/kernel > 1` 表示 kernel 更快（方向与另一个 `gemm_builtin_optimizer` 的 `runtime_ratio` 相反）。
- `main`（`:368-407`）：
  - 三个 CLI 参数默认 `warm_up_count=0`、`test_count=1`、`exec_mode=0`；
  - `M=__M__, N=__N__, K=__K__, batch=1`；`trans_a` 默认 `MCBLAS_OP_N`、`trans_b` 默认 `MCBLAS_OP_T`，可被 `argv[4]/[5]` 覆盖；`a_type="bf16"`、`b_type="bf16"`、`c_type="bf16"`（注释写默认 `fp32`，文案不一致，实际仅打印不参与计算）；`alpha=1.0, beta=0.0, use_beta=false`；
  - 打印 `<warm_up_count>`、`<test_count>`、`<exec_mode>`、`<params>` 与结果标签：
    - `<time_cublas>%.6f us`、`<time_macabuiltin>%.6f us`：把内部毫秒结果 `*1000.0f` 后带字面 `" us"` 输出（即真实单位是微秒，字段名保留 `cublas`）；
    - `<speedup>%f` = `result.time_rate`（mcblas/kernel）；
    - `<precision>True|False` = `result.result_is_right`。

**手算示例**：`M=10, N=17920, K=1536, batch=1`，若内部 `wmma_time=45.0 ms`、`cublas_time=52.63 ms`，输出 `<time_macabuiltin>45000.000000 us`、`<time_cublas>52630.000000 us`、`<speedup>1.169556`；precision 需 `max_diff < 0.01` 才 True。这只是算术示例，不是实测数值。

## Makefile 编译参数与 run.sh 选卡

### Makefile（`template/Makefile:1-27`）

- `MACA_PATH` 默认容器内 MACA 安装前缀；`maca_cc=$(MACA_PATH)mxgpu_llvm/bin/mxcc`（源文使用变量拼接，本卡不写死宿主机路径）。
- `include`：`-I ./inc/ -I $(MACA_PATH)include/ -I $(MACA_PATH)include/common/ -I $(MACA_PATH)include/mcblas/ -I $(MACA_PATH)include/mcr/`。
- `LIBS`：`-L$(MACA_PATH)lib -lmcruntime -lmcpti -lmcblas`。
- `CFLAG=-O2 -x maca -mllvm -metaxgpu-disable-bsm-offset=0 -mllvm -structurizecfg-skip-uniform-regions=true -mllvm -metaxgpu-igroup=true -mllvm -misched-postra=true -use-dim-intrinsic -mllvm -metaxgpu-new-streg-abi=true -std=c++17`。
- 默认 `test_maca: ./src/tmp_test.cu` 用 `$(maca_cc)` 编译；`Makefile` 还保留一个非 MACA 的备用目标和 `clean`，不在本卡范围。
- 与 `64_64_64` 模板差异见 [gemm-kernel-harness-contract](../../../kernel/shared/guides/gemm-kernel-harness-contract.md)（后者用 cucc + `-arch=sm_80` 风格 flags 与不同 LIBS）。

### run.sh（`template/run.sh:1-61`）

- `export MACA_PATH`；参数 `warm_up_count=${1:-100}`、`test_count=${2:-1000}`、`exec_mode=${3:-0}`。
- `pick_free_gpu()`：
  - `mx-smi | awk` 取 `Attached GPUs` 数量，取不到回落 8；
  - 忙卡 = `mx-smi --show-process` 输出中匹配进程行第 2 列 GPU 号，或 `mx-smi --show-memory` 中 `GPU#<id>` 段下 `vram usage` 的百分比（awk 中 `u=$(NF-1)+0`）> `${MACA_MEM_BUSY_PCT:-3.0}` 的卡；
  - 遍历 0..total-1 找空闲卡，`shuf | head -n1` 随机返回；全忙则每 5s 重试，`max_retry=60`（约 5 分钟）后打印放弃并 `return 1`；调用处 `MACA_VISIBLE_DEVICES=$(pick_free_gpu) || exit 1`。
- 先打印使用指定或自动选的 `MACA_VISIBLE_DEVICES` 并 export；随后 `make clean`、`make test_maca`、`./test_maca ${warm_up_count} ${test_count} ${exec_mode}`。注意 `run.sh` 默认 `100/1000/0`，而直接运行 `test_maca` 默认 `0/1/0`；两者都默认 `exec_mode=0`，但热身/重复次数不同。

## warp baseline 与未接线 CuTe baseline

### 默认接线：`template/inc/tmp_use.cuh`（与 `tmp_warp_ori.cuh` 相同）

- 宏：`WMMA_TILE_SIZE 128`、`KERNEL_B_TRANSPOSE 0`（注释 “WMMA uses RowMajor B natively”）。
- 类型：`v4f32 = __NATIVE_VECTOR__(4,float)`、`v4bf16_as_u32 = __NATIVE_VECTOR__(2,uint32_t)`；`mma_bf16` 调 `__builtin_mxc_mma_16x16x16bf16(a,b,c)`。
- Fragment 加载与存储（`load_A_frag`、`load_B_frag`、`store_fp32`）：
  - A：`row=lane&0xf`、`col=(lane>>4)<<2`，直接按 `v4bf16_as_u32` 读 `ptr[row*Stride+col]`；
  - B：`row=(lane>>4)<<2`、`col=lane&0xf`，标量读 `base[0], base[Stride], base[2*Stride], base[3*Stride]` 再打包成 `v4bf16_as_u32`；
  - store：`row=(lane>>4)<<2`、`col=lane&0xf`，对 4 行做 `start_m+row+i<M && start_n+col<N` guard，写 `alpha*frag[i]+beta*base[i*stride]`。
- Kernel 签名：`__global__ void wmma_launch(void *Cptr, const void *Aptr, const void *Bptr, int M, int N, int K, int strideA, int strideB, int strideC, float alpha, float beta, int trans_a, int trans_b)`（13 参、C-first；与 `64_64_64` 的 6 参 host `wmma_launch(A,B,C,M,N,K)` 不同）。
- 配置：`kTileM=128, kTileN=128, kTileK=16, kOffset=8`、`kWarpM=2, kWarpN=2`（4 warps = 256 线程，每 warp 64×64 输出，`kMmaPerWarpM=kMmaPerWarpN=4`，即每 warp 4×4 个 16×16 MMA tile）。
- shared 布局：`sA[2][kTileM][kTileK+kOffset]` = `sA[2][128][24]`，`sB[2][kTileK][kTileN+kOffset]` = `sB[2][16][136]`；**手算**：`2*128*24*2 B = 12288 B`、`2*16*136*2 B = 8704 B`，静态 shared 合计 `20992 B`（约 20.5 KiB），远小于 CuTe 模板的 64 KiB；kOffset=8 是为 B/A 访问加的 padding（不是 stage 维度）。
- 布局约定：`trans_a` 为真时 A 视为 `[K,M]` row（`lda=M`），否则 `[M,K]` row（`lda=K`）；`trans_b` 为真时 B 视为 `[N,K]` row（`ldb=K`），否则 `[K,N]` row（`ldb=N`）。默认 step2 传给 kernel 的是 `trans_a=0, trans_b=1` 且 `KERNEL_B_TRANSPOSE=0`，与 mcblas 的 `(N,M,K)` swap trick 对齐。
- 主循环：prologue 载入 k=0 tile 并 `__syncthreads`；循环 `kt=1..num_k-1` 中先载入下一 tile（同一访问模式，带边界补 0），在 sel=上一 stage 上对每 warp 4×4 MMA，然后 `__syncthreads`；epilogue 用最后 tile 再算一次并 store。

### 未接线替代：`template/inc/tmp_cute_ori.cuh`

- `tmp_test.cu` 默认只 include `tmp_use.cuh`；`tmp_cute_ori.cuh` 不会自动生效，只有 `kernels/<slug>.cuh` 注入或手动替换才参与编译。它是 CuTe Tensor 风格的 4-stage 手写模板（`KERNEL_B_TRANSPOSE 1`，要求 host 转置 B）：`kTileM=128,kTileN=128,kTileK=128,kStage=4,kThreadNum=256,kWarpSize=64`，静态 `__shared__ uint8_t smem[(kABSize+kABSize)*sizeof(T)]`（`kABSize=16384, sizeof(T)=2` → 65536 B = 64 KiB），`ARRIVE_GVM_BSM_BARRIER` 与 `ldg_b128_bsm_predicator`、`LDS_OFS`、`MMA_STAGE_MNKx2`；输出用 rowC strided 映射。
- 文件头注释（`:11-16`）与代码冲突：注释写 A/B `int8`、Tile `128x128x256`、C float；代码 `using T = maca_bfloat16`、`kTileK = 128`。`kLdsNumPerThread = sizeof(LdsType)/sizeof(T) = 16/2 = 8`，注释写 `// 16`（int8 口径残留）；`kLdsNumPerK = 128/8/4 = 4`。这些冲突与完整 64 KiB/stage 推导见 [operator-template-maca-builtin-bf16-gemm](../../../kernel/shared/examples/operator-template-maca-builtin-bf16-gemm.md)。
- 文件尾 `:627-630` 只有 `// batched variant (batch>1)` 注释，没有实现；不要以为 AOT 模板支持 batch>1，`tmp_test.cu` 对 CuTe 的 batch 调用在 grid.z 上会多次执行但模板内部未实现 batch stride 逻辑（仅按 `strideA/B/C` 偏移读取，需自行检查）。

## 数据域、容差与失败/反例

- **固定约定**：数据域 `[-1,1]`、seed=100、绝对门 `1e-2`（不是 rtol）、batch=1、tn 契约（`trans_a=N/trans_b=T`，B 当原生 weight `[N,K]`、`ld=K`）。改数据域/门限/布局前先读上文的“为什么 [-1,1]”注释，否则会把精度门调成假阴性/假阳性。
- **exec_mode 语义**（`tmp_test.cu:143-183, 186-292, 294-342`）：
  - `0`：跑 kernel + mcblas，比较精度（`result_is_right` 按 max_diff<0.01）；
  - `1`：只跑 mcblas（计时），跳过比较并 `precision=False`；
  - `2`：只跑 kernel（计时），跳过比较并 `precision=False`。
  因此 `precision=True` 只能在 `exec_mode 0` 得到；脚本若拿 `exec_mode 2` 的 trace 做 profiling 又用同一输出判精度，会得到恒 False。
- **手算比较例子**：`sizeC=10*17920=179200`；若 50 个元素 `diff > 0.01`，`error_rate=100*50/179200≈0.0279%`；只要最大差 `max_diff ≥ 0.01` 则 `result_is_right=False`，与多数元素是否精确无关。NaN/Inf 直接令 `max_diff=1000` 并中止后续比较，不会被 `error_rate` 低估——但注意 break 后后续元素不再检查。
- **beta 反例**：`use_beta=true` 时计时循环仍传 `beta_zero`，只在计时后做一次 `beta_actual` 精度调用；用 `use_beta=true` 的计时结果不能代表 beta≠0 路径性能。
- **模板文案冲突**：`main` 中 `c_type="bf16"` 而注释写默认 `fp32`，且 `a_type/b_type/c_type` 仅用于打印、不驱动模板类型；不要改这些字符串来指望改变 dtype。
- **`run_vllm_profile_dual` 对比**：本模板 `speedup=mcblas/kernel`（越大越好）；[vllm-gemm-optimization-loop](../../../kernel/shared/guides/vllm-gemm-optimization-loop.md) 与 `gemm_builtin_optimizer` 的 `runtime_ratio=kernel/基线`（越小越好），方向相反，见下节。

## step3/step4 交接与已知口径冲突

- **step3 交接契约**（`gemm-bench-loop/SKILL.md:12-21`）：
  - 输入：step2 产出的 `work/<slug>__M{M}N{N}K{K}/`（`run.sh`/`Makefile`/`src/tmp_test.cu`/`inc/tmp_use.cuh`/`.meta`）。
  - 约束：只改 `inc/tmp_use.cuh`；不要动入口符号 `wmma_launch`、13 参签名、`WMMA_TILE_SIZE 128` 的 grid、`block(256)`、编译期常量 `kCaseK`（这套已烤进 step2 模板，step4 launcher 也硬编码它，动了写回对不上）。
  - 收敛判据：`precision=True`（绝对 1e-2 门）且 `speedup=mcblas/kernel > 1`。
  - 输出：同一目录的收敛 `inc/tmp_use.cuh` + `.meta`，路径喂给 `gemm-writeback --dir`。
  - K 陷阱：K 是编译期常量 `kCaseK`，K=1536 的 body 跑 K=8960 数据会静默算错；换 shape 必须换目录重编。
  - step4 的 `fused_ops.cu` launcher 以 `grid=(ceil(M/128),ceil(N/128),1)`、`block(256)` 调 13 参 `wmma_launch`，硬编码该入口契约（详见 [out-of-tree-gemm-plugin-writeback](out-of-tree-gemm-plugin-writeback.md)）。
- **口径冲突（README 洞）**：`README.md:9-15` 把 step3 指向另一个项目的 skill `gemm_builtin_optimizer`（本仓库 `gemm-bench-loop` 只是占位指针）。该项目 `readme.md:58-78` 定义的 `runtime_ratio = MACA Builtin 耗时 / 参考基线耗时`，**<1 表示快于基线**；而本模板输出 `<speedup> = 参考基线/kernel`，**>1 表示更快**。两者方向相反、标签名不同、时间单位/输出格式也不同（详见 [gemm-kernel-harness-contract](../../../kernel/shared/guides/gemm-kernel-harness-contract.md)）；直接让自动迭代器消费本模板会判反或解析失败，接入前需适配。
- **示例收敛目录**（`gemm-writeback/references/example_gate_up_proj_10_decode/`）：
  - `.meta`：`layer=gate_up_proj`、`K=1536`、`N=17920`、`M=10`、`phase=decode`、`batch=1`、`trans_a=0`、`trans_b=1`、`kernel_variant=cute_thin_k1536`、`rival_kernel=mcblas__Mck_bf16gemm_tn_128x64x256_2m1n8k_256t_bf16_bf16_fp32_sb_0_0`、`mcblas_us=52.63`（源仓未附日志，数值不可当本卡实测）。
  - `tmp_use.cuh` 注释说明：仅 m-tile 0 的前 ≤32 行有效（`if ((m)==0)` 把其余 m 编译掉，输出只写 rowC<32），只对 `K=1536 且 M<=32` 正确，M>32 漏算 32..M-1；`KERNEL_B_TRANSPOSE 0`，静态 64KB smem，`kCaseK=1536`；输出 fp32，因为原核 bf16 写进 float 槽会导致 `error_rate≈99.95%`、`precision=False`（源文自述修复原因，本卡未重跑）。
  - 与 step2 生成的 `.meta` 差异：示例多了 `layer/rival_kernel/phase/batch/trans_a/trans_b/kernel_variant/mcblas_us`；step02_gen 只写 `kernel/slug/M/N/K/baseline`。把 step2 目录交给 step4 前需补 `layer`、`rival_kernel`，否则 step04 会回落 `layer=gemm`、`rival=kernel`（见 [out-of-tree-gemm-plugin-writeback](out-of-tree-gemm-plugin-writeback.md)）。
- **模板演进方向**（`SKILL.md:12`、`README.md:15`）：当前 step2 只有单一 `scripts/template/` 骨架；后续计划按 GEMM 类别/dtype/tn 布局/tile 形态维护模板库并按特征选择，但保持 `.meta`/产物目录结构与下游 step3/step4 交接契约不变。

## 证据边界与未验证项

- 来源均为 `metax_agent4kernel_all-master` 的 `vllm_e2e/gemm` step2 脚本/模板/示例与 `gemm_kernel_optimize_assistant/readme.md` 切片，登记于 `sources/evidence/agent4kernel-gemm/manifest.tsv`。
- 未在本仓执行 `step02_gen.py`、编译/运行模板、生成或验证任何收敛核；模板中的 `mcblas_us=52.63`、`error_rate≈99.95%`、`run_cases` 等均是源文示例/注释，不代表本卡实测。
- 未复制模板/文档中的容器名、模型路径、账号、密码或绝对路径；源文 “NO cu-bridge” 与头文件可用性需在目标 MACA 容器确认。
- trace/CSV 生产端见 [vllm-gemm-op-profiling-csv](vllm-gemm-op-profiling-csv.md)；四步闭环见 [vllm-gemm-optimization-loop](../../../kernel/shared/guides/vllm-gemm-optimization-loop.md)；三套 harness 的差异见 [gemm-kernel-harness-contract](../../../kernel/shared/guides/gemm-kernel-harness-contract.md)。

## 相关卡与参考

- [vllm-gemm-op-profiling-csv](vllm-gemm-op-profiling-csv.md)
- [out-of-tree-gemm-plugin-writeback](out-of-tree-gemm-plugin-writeback.md)
- [vllm-gemm-optimization-loop](../../../kernel/shared/guides/vllm-gemm-optimization-loop.md)
- [gemm-kernel-harness-contract](../../../kernel/shared/guides/gemm-kernel-harness-contract.md)
- [operator-template-maca-builtin-bf16-gemm](../../../kernel/shared/examples/operator-template-maca-builtin-bf16-gemm.md)
- [maca-gemm-shape-patterns](../../../kernel/shared/optimizations/maca-gemm-shape-patterns.md)
- [double-buffering](../../../kernel/shared/optimizations/double-buffering.md)
- 辅助说明（非源仓原文、未被 manifest 观测，不作为技术依据）：[sources/evidence/agent4kernel-gemm/README.md](../../../../sources/evidence/agent4kernel-gemm/README.md)
