---
type: Guide
title: MACA C500 独立 C++ 单测工作区与 harness 契约：cucc Makefile、exec_mode 与四标签输出
description: 描述所引来源材料的自包含 C++ 单测工作区：目录结构、cucc Makefile flags 与链接库、run.sh 三 exec_mode 与 mx-smi 自动选空卡（含默认值/容器配置漂移）、四输出标签与计时/精度检查实现（fp32 atol=0.1 等硬阈值）、输入初始化启发式、maca-ut-builder 三种输入模式与五族模板、GEMM testgen harness 与 ratio/时间单位方向差异，以及模板已知缺陷/敏感信息脱敏边界。
tags:
- task.validation
- task.implementation
- topic.tooling
- topic.compilation
- topic.performance
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: a4k-ut-skill-inputs-dir
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/SKILL.md#L10-L230
- key: a4k-ut-skill-templates
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/SKILL.md#L232-L536
- key: a4k-ut-skill-test-protocol
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/SKILL.md#L538-L700
- key: a4k-ut-example-makefile
  role: example
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/examples/19_ReLU_run/Makefile#L1-L25
- key: a4k-ut-example-runsh
  role: example
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/examples/19_ReLU_run/run.sh#L1-L54
- key: a4k-ut-example-common-check
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/examples/19_ReLU_run/inc/common.h#L99-L169
- key: a4k-ut-example-common-cast
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/examples/19_ReLU_run/inc/common.h#L181-L194
- key: a4k-ut-example-common-divmod
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/examples/19_ReLU_run/inc/common.h#L204-L237
- key: a4k-ut-example-common-ptx
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/examples/19_ReLU_run/inc/common.h#L274-L370
- key: a4k-ut-example-common-header
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/examples/19_ReLU_run/inc/common.h#L1-L24
- key: a4k-ut-example-test
  role: example
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/examples/19_ReLU_run/src/tmp_test.cu#L1-L177
- key: a4k-ut-example-ori
  role: example
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/examples/19_ReLU_run/inc/tmp_ori.cuh#L1-L20
- key: a4k-ut-example-use
  role: example
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/examples/19_ReLU_run/inc/tmp_use.cuh#L1-L26
- key: a4k-ut-example-trace-yaml
  role: example
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/examples/19_ReLU_run/config/trace_report_env.yaml#L1-L15
- key: a4k-ut-verification
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/verification.md#L25-L98
- key: a4k-ut-gemm-skill
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/SKILL.md#L1-L82
- key: a4k-ut-gemm-makefile
  role: example
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/Makefile#L1-L34
- key: a4k-ut-gemm-runsh
  role: example
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/run.sh#L1-L54
- key: a4k-ut-gemm-common
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/common.h#L1-L97
- key: a4k-ut-gemm-ptx
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/ptx.h#L1-L45
- key: a4k-ut-gemm-kernel-utils
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/kernel_utils.h#L1-L23
- key: a4k-ut-gemm-ori
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/tmp_ori.cuh#L1-L322
- key: a4k-ut-gemm-test
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/src/tmp_test.cu#L1-L174
- key: a4k-ut-vllm-test
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/src/tmp_test.cu#L143-L171
- key: a4k-ut-vllm-test-output
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/src/tmp_test.cu#L301-L405
- key: a4k-ut-writeback-meta
  role: example
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/references/example_gate_up_proj_10_decode/.meta#L1-L11
aliases:
- maca-standalone-ut-harness
- MACA 独立单测 harness
- maca-ut-builder
- gemm_builtin_testgen
- runtime_ratio speedup
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: ut-input-modes-and-workspace
  kind: code
  section: 输入模式、工作区目录与五族模板
  scope:
    platforms: c500
  evidence:
  - a4k-ut-skill-inputs-dir
  - a4k-ut-skill-templates
  - a4k-ut-verification
  note: maca-ut-builder 支持三种输入并归一化为 YAML spec：A YAML 算子规格；B Torch 实现（从函数名/语义/输入输出/family 提取，dimensions 未提供用默认 B=1024,N=16384，示例 tolerance atol=0.1 rtol=0.001）；C 文字描述（默认 dtype fp32、layout contiguous、dimensions B=1024,N=16384、tolerance atol=0.1 rtol=0.0001）。Schema 含 operator.name/family（elementwise|reduction|softmax|layernorm|matmul）/semantics/params/inputs/outputs/dimensions/tolerance/target.backend=maca_extension；源文档指出 target.backend 写 maca_extension 但生成代码为 CUDA 风格裸源（strategy/contract 不一致）。目录：{op_name}_run/{Makefile,run.sh,config/trace_report_env.yaml,inc/{common.h,tmp_ori.cuh,tmp_check.cuh,tmp_use.cuh},src/tmp_test.cu}；tmp_ori 是规范名 baseline，tmp_check 是 tmp_ori 副本（向后兼容），tmp_use 与 tmp_ori 初始相同仅 `_ori` 替换为 `_opt`，common.h 从示例原样复制。五族模板要点：elementwise block_size=256、`int size`；reduction 一 block 一行、block_size 2 的幂且 ≤256、shared memory float、初值注释 0 for sum、-FLT_MAX for max；softmax 一 block 一行三遍扫描、max 初值 -1e30f、fp32 sdata；layernorm 三输入+eps、两遍 fp32 mean/variance、rsqrtf(variance+eps)；matmul `#define
    TILE 16`、shared float As/Bs[16][16]、grid ((N+15)/16,(M+15)/16)。源文档包含个人工作路径与容器占位，卡片不复制。
- id: ut-makefile-and-ptx-stubs
  kind: code
  section: cucc Makefile、链接库与 PTX/同步 stub
  scope:
    platforms: c500
  evidence:
  - a4k-ut-skill-inputs-dir
  - a4k-ut-example-makefile
  - a4k-ut-gemm-makefile
  - a4k-ut-gemm-ptx
  - a4k-ut-gemm-kernel-utils
  - a4k-ut-gemm-common
  note: ut-builder 模板与 19_ReLU 示例 Makefile：`maca_cc=$(MACA_PATH)tools/cu-bridge/bin/cucc`；CFLAG `-D_MACACC_RTC__ -D__FAST_HALF_CVT__ -O3 -arch=sm_80 -use-dim-intrinsic -mllvm -metaxgpu-new-streg-abi=true --fast-bfloat16-math rz -DUSE_MACA`；LIBS `-lmcruntime -lmxc-runtime64 -lcurand -lmcToolsExt`；asm 目标 `$(maca_cc) $(CFLAG) $(include) $^ -maca-device-only $(LIBS) -aop -S -o test.asm`；test_maca 加 `--kernel-probe 0`。GEMM testgen 模板 Makefile：LIBS `-lcurand -lcublas -lcudart`，无 --kernel-probe 0、无 asm 目标。`-arch=sm_80` 是模板的 cu-bridge 标志而非 MACA 设备目标（见 [compiler-targets](../../../metax/hardware/guides/compiler-targets.md)）。GEMM 模板 ptx.h：CP_ASYNC_CG(dst,src,Bytes) 实际做同步 `int4` 强转赋值 `*d=*s`（不是真正异步），CP_ASYNC_COMMIT_GROUP/WAIT_GROUP/WAIT_ALL 为空宏，仍保留 ldmatrix/HMMA 的 CUDA asm 宏；kernel_utils.h：`cp_async_fenc()` 为空 `asm(";--------------")`，arrive_gvmcnt(count) 映射 `__builtin_mxc_arrive(64 + count)`，CVT_F32X2_TO_BF16X2 用 `((src>>16)&1)+src+0x7fff` 与 `__builtin_mxc_byte_perm(...,0x03020706)`，MMA_STAGE_MNK 以
    `b[stage][n][k], a[stage][m][k]`（b 在前）调用 `__builtin_mxc_mma_16x16x16bf16`。gemm common.h 定义 `make_block_swizzle_stride(N,K)`（N<=4096→0.5、否则 0.25、N>=14848&&K>8192&&N%8==0→0.125、结果<256 则 1）但模板中未发现调用方（死代码）。
- id: ut-runsh-exec-mode-and-config
  kind: config
  section: run.sh 选卡、exec_mode 与配置漂移
  scope:
    platforms: c500
  evidence:
  - a4k-ut-skill-inputs-dir
  - a4k-ut-example-runsh
  - a4k-ut-gemm-runsh
  - a4k-ut-example-trace-yaml
  - a4k-ut-verification
  note: exec_mode 语义：0=双跑（ori+opt）并做精度对比（默认）；1=仅 ori baseline；2=仅 opt（用于 trace profiling 只采集优化 kernel）。参数 `[warm_up] [test_count] [exec_mode]` 默认值在来源多处不一致：ut-builder 生成模板 run.sh 默认 5 1000 0（第 176-178 行），verification.md 说 `bash run.sh` 等价 5 1000 0，19_ReLU_run/run.sh 与 gemm testgen run.sh 默认 100 1000 0；gemm testgen SKILL 要求验证 `bash run.sh 10 100 0`，gemm 模板 tmp_test main 默认 warm_up=0,test_count=1,exec_mode=2。选卡：生成模板直接把 `MACA_VISIBLE_DEVICES=0` 写死并 make clean/make test_maca/run；示例与 gemm run.sh 无参数时用 pick_free_gpu：mx-smi 取 `Attached GPUs` 总数（空则默认 8），忙卡判定结合 `mx-smi --show-process` 与 `--show-memory` 的 `vram usage` 超过 `MACA_MEM_BUSY_PCT`（默认 3.0）的 GPU，从空闲 id 中 shuf 随机选一张；全忙 sleep 5 重试（无锁探测），设置 `MACA_VISIBLE_DEVICES` 则用指定卡。trace_report_env.yaml 字段：CONTAINER_NAME、SERVER_USER、SERVER_HOST、LOCAL_WORKDIR、REMOTE_WORKDIR、OP_EXEC_CMD=./test_maca、BOUND_MODE=coarse、MACA_VISIBLE_DEVICES="0"、CYCLE_TRACE_TARGET_PEU="1"、CYCLE_TRACE_DPG_PAGE_NUM="32"、CYCLE_TRACE_TARGET_AP="0"、CYCLE_TRACE_DPC_ID="2,3"、MC_TRACER_BIN=/opt/maca/bin/mcTracer、CYCLE_TRACE_BIN=/opt/maca-20250727/bin/cycle-trace-ng、MC_PROFILER_BIN=/opt/mcProfiler-linux/mcProfiler；SKILL
    示例默认容器名与配置文件/其他注释不一致（本卡不复制个人容器名与路径）。
- id: ut-four-tags-timing-tolerance-defects
  kind: code
  section: 四标签、计时、容差与示例/模板缺陷
  scope:
    platforms: c500
  evidence:
  - a4k-ut-skill-test-protocol
  - a4k-ut-example-test
  - a4k-ut-example-common-check
  - a4k-ut-example-common-cast
  - a4k-ut-example-common-divmod
  - a4k-ut-example-common-ptx
  - a4k-ut-example-common-header
  - a4k-ut-example-ori
  - a4k-ut-example-use
  - a4k-ut-verification
  note: '四输出标签：`<time_before_opt>%f ms</time_before_opt>`、`<time_after_opt>%f ms</time_after_opt>`、`<runtime_ratio> %f</runtime_ratio>`（注意格式串中 ratio 前有空格）、`<precision>True/False</precision>`；另有 3 个信息标签 `<warm_up_count>`、`<test_count>`、`<exec_mode>`。计时由 ut-builder 生成代码和 19_ReLU 示例采用每迭代 `cudaEventRecord(start)`→launch→`cudaEventRecord(stop)`→`cudaEventSynchronize(stop)`→`cudaEventElapsedTime` 累加后除以 test_count，print `origin fprop average time: %f ms` / `opt fprop average time: %f ms`。精度：生成协议 `check_result_custom<T>(ref,test,n,atol,name)` 只用 atol（差 >atol 计数，前 10 条打印 mismatch，全过 true）；common.h `checkresult<T>` 按 `sizeof(T)` 硬编码：4B（float）>0.1、1B >1e-7、其余 2B（half）>0.0001，int32 特化要求完全相等；无 atol/rtol 参数，会忽略 spec 的 rtol。输入初始化 `(i*7)%127`，名字含 gamma/weight/scale 用 `1+0.01*((i*7)%127)`，含 beta/bias 用 `0.01*((i*7)%127)`；多输出 AND。19_ReLU 示例问题：main 直接打印 `result1.opt_time/result1.ori_time`（line 168），而 exec_mode=1 或 2 时未运行分支的 time 字段未初始化（ResultStruct 无默认初始化）→ 可能除 0/NaN/垃圾；test_tmp 内当 exec_mode!=0 时把 result_is_right
    设为 true，跳过比较。common.h 其他问题：`ppl_cukernel_cast_any` 用 `uint16_t index`（>65535 元素溢出）；`half_to_float`/add 等含 “PTX Rejuvenate Failed/Success” 标记（来自转换工具痕迹）；`DivModFast` 定义 d_/l_/m_；`GArray<T,7>`、`__FLOAT16__` typedef（USE_MACA 下 `_Float16`，否则 `half`）、CUDA_INIT 创建 stream、add/sum/Float4_/PRINT_BANDWIDTH 辅助。19_ReLU tmp_use 使用 float4 与 `__ldg`（block=512、每线程 4 元素）但未在目标工具链编译验证，且与部分案例记录的 `__ldg` 编译问题存在不一致风险。'
- id: gemm-harness-contract-and-ratio-direction
  kind: code
  section: GEMM testgen harness 与 ratio/时间单位方向差异
  scope:
    platforms: c500
  evidence:
  - a4k-ut-gemm-skill
  - a4k-ut-gemm-test
  - a4k-ut-gemm-ori
  - a4k-ut-gemm-ptx
  - a4k-ut-gemm-kernel-utils
  - a4k-ut-vllm-test
  - a4k-ut-vllm-test-output
  - a4k-ut-writeback-meta
  note: gemm_builtin_testgen 只复制 64_64_64 模板到目标 M_N_K 目录并修改 src/tmp_test.cu main 里的 `test_bf16gemm(64,64,64,...)` 三个整数；不要改 run.sh/Makefile/tmp_use/tmp_ori（除路径修正）。模板 tmp_test.cu `#include "tmp_use.cuh"` 且 `//#include "tmp_ori.cuh"`（ori 注释掉）；wmma_launch 来自 tmp_use；bf16 输入用 cudaMallocManaged 分配，A/B 用 `sin(i*0.001)`/`sin(i*0.002+1.0)`（幅值 ±1）；exec_mode 0/2 跑 WMMA、0/1 跑参考 BLAS 库，但精度比较段在三种 mode 都执行（C_blas vs C_wmma，若某一边未跑则可能为 0/未算）；NaN/Inf 将 max_diff 置 1000；`result_is_right = max_diff < 1e-2`；`time_rate = wmma_time / cublas_time`（runtime_ratio 方向：越小说明 wmma 相对参考 BLAS 库越快）。输出标签 `<time_cublas>%f</time_cublas>`、`<time_macabuiltin>%f</time_macabuiltin>`、`<runtime_ratio>%f</runtime_ratio>`、`<precision>True/False</precision>`（模板打印的是 cudaEventElapsedTime 原值 ms，无单位后缀）。vllm_e2e 模板不同：M/N/K/batch/trans_a/trans_b/a_type/b_type/c_type/alpha/beta/use_beta 参数以 `<params>` 输出；计时用一对 mcEvent 包住 repeat 循环再 `mcEventElapsedTime/repeat`；`time_rate = cublas_time / wmma_time` 作为 `<speedup>`（>1 表示 kernel 比 mcBLAS 快，方向与 gemm
    testgen 的 runtime_ratio 相反），并把 ms×1000 打印为 `<time_cublas>%.6f us</time_cublas>`/`<time_macabuiltin>%.6f us</time_macabuiltin>`；exec_mode!=0 时跳过比较并把 result_is_right=false；speedup 仅当两个 time>0 才计算否则 0。`.meta` 示例字段：layer=gate_up_proj,K=1536,N=17920,M=10,phase=decode,batch=1,trans_a=0,trans_b=1,kernel_variant=cute_thin_k1536,rival_kernel=mcblas__...,mcblas_us=52.63（仅样例元数据，非实际测量）。GEMM 64_64_64 模板 tmp_ori.cuh：WARP_SIZE=64；16x16x16 bf16 MMA 用 `v4bf16_as_u32`（2×uint32）；bf16_gemm_kernel 默认 THREADS_PER_BLOCK=256、NUM_WARPS=4、BLOCK_COL_WARPS=2、BLOCK_ROW_WARPS=2→BM=32、BN=32、BK=16，THREADS_PER_ROW_A=8 → LOAD_VEC_A=2，THREADS_PER_ROW_B=16 → LOAD_VEC_B=2；安全 loader A 写 4 个 bf16、B 检查 `((uint64_t)src_ptr % 16)==0` 后 int4 写 8 个 bf16（否则标量 8 次）；wmma_launch 实例化模板时硬传 OFFSET=8；s_a[2][BM][BK+OFFSET]、s_b[2][BK][BN+OFFSET] 为双缓冲；来源注释/loader 可能存在越写/边界疑点，未在目标工具链验证；kernel_utils.h 的 MMA_STAGE_MNK 为 b-first，与其他模板 a-first 顺序冲突需数值测试裁决。
- id: harness-source-boundaries
  kind: code
  section: 来源边界、敏感信息与反例
  scope:
    platforms: c500
  evidence:
  - a4k-ut-skill-inputs-dir
  - a4k-ut-skill-test-protocol
  - a4k-ut-skill-templates
  - a4k-ut-example-test
  - a4k-ut-example-trace-yaml
  - a4k-ut-gemm-skill
  - a4k-ut-vllm-test-output
  note: 源文档含个人工作目录、默认服务器/容器名（且多处不一致）及配置字段，卡内以占位符表示个人路径与主机/容器字段，不记录任何凭据/主机/容器具体值；来源未在目标环境编译/运行，所有“最佳/失败/收益”均为文档/代码静态事实。模板/示例不是可直接发布的通用测试框架：不同 harness 的默认 warm/test/exec_mode、比较是否跳过、ratio 方向、时间单位、容差阈值均不一致，必须记录实际使用的 harness 与口径。反例：跨 harness 比较 runtime_ratio（opt/ori vs wmma/参考库 vs 参考库/wmma（源码变量名保留 blas 字面量））；把 `<time_cublas>` 的 ms 与 us 混用；exec_mode=1/2 下仍信 precision/ratio；用 fp32 >0.1/half >0.0001 当推荐容差；把 PTX 同步 stub/CP_ASYNC 空宏当成真实异步流水；把 `-arch=sm_80` 当 MACA 设备目标；把 `make_block_swizzle_stride` 当有调用方的优化路径。
---
**直接结论**：这些模板是静态参考而非可直接发布的通用测试框架：不同 harness 的 warm_up/test_count/exec_mode 默认值、ratio 方向、时间单位、精度比较与容差阈值均不一致，实验报告必须记录实际 harness 与命令行参数。使用前先按 [mxcc](mxcc.md) 与 [compiler-targets](../../../metax/hardware/guides/compiler-targets.md) 核对编译目标，按 [kernel-test-tolerance-and-data-domain](kernel-test-tolerance-and-data-domain.md) 与 [kernel-iteration-acceptance-gates](kernel-iteration-acceptance-gates.md) 设计容差/验收口径。

## 输入模式、工作区目录与五族模板

`maca-ut-builder` 从三类输入生成 MACA C500 算子单测工作区，全部归一化为 YAML 算子规格：

| 模式 | 输入 | 处理 |
|---|---|---|
| A | YAML 算子规格 | 直接解析 → 生成目录 |
| B | PyTorch 代码片段 | 提取算子名/语义/输入输出/family/dimensions → YAML spec → 生成目录 |
| C | 自然语言描述 | 理解语义 → YAML spec → 生成目录 |

默认值（模式 C/未提供时）：`dtype=fp32`、`layout=contiguous`、`dimensions B=1024,N=16384`、`tolerance atol=0.1, rtol=0.0001`；模式 B 示例给出 `tolerance: {atol: 0.1, rtol: 0.001}`（与默认 rtol 不一致）。`operator.family` 五类：elementwise、reduction、softmax、layernorm、matmul；schema 写 `target.backend: maca_extension`，但来源文档说明实际生成的是裸 CUDA 风格代码（契约文字与产物需核对）。

### 目录结构

```text
{op_name}_run/
├── Makefile
├── run.sh
├── config/
│   └── trace_report_env.yaml
├── inc/
│   ├── common.h
│   ├── tmp_ori.cuh       # baseline kernel（规范名）
│   ├── tmp_check.cuh     # tmp_ori.cuh 的副本（向后兼容）
│   └── tmp_use.cuh       # 优化目标（初始与 tmp_ori 仅 _ori→_opt 替换）
└── src/
    └── tmp_test.cu
```

- `common.h` 从示例 `examples/19_ReLU_run/inc/common.h` 原样复制，不改。
- `tmp_ori.cuh` 按 family 模板生成，函数用 `_ori` 后缀；`tmp_check.cuh` 是 `tmp_ori.cuh` 完全相同副本；`tmp_use.cuh` 初始与 `tmp_ori.cuh` 相同，仅 `_ori` → `_opt`。
- 源文档包含个人工作根路径与容器占位（且 SKILL 默认容器名、示例配置与其他注释不一致），本卡不复制这些值。

### 五族模板要点

- **elementwise**：`<op>_kernel_ori(const T* input, T* output, int size)`，block_size=256，num_blocks=ceil(size/256)；带标量参数（如 leaky_relu alpha）直接作为 kernel 参数。
- **reduction**：输入 `[B,N]` 输出 `[B]`，一 block 一行（`grid=outer_size`），`extern __shared__ float sdata[]`，`val` 初值注释 `0 for sum, -FLT_MAX for max`，block_size 为 2 的幂且最大 256，shared memory 用 float 做 fp32 accumulation。
- **softmax**：`[B,N]` 行级三遍扫描（max → exp-sum → normalize），一 block 一行，`max_val=-1e30f`，`sdata` 为 float，block_size 2 的幂 ≤256。
- **layernorm**：三输入 X/gamma/beta + eps，两遍扫描 fp32 mean/variance、`rsqrtf(variance + eps)`，最后写回 `normed*gamma+beta`。
- **matmul**：`TILE 16`，`__shared__ float As[TILE][TILE], Bs[TILE][TILE]`，grid `((N+15)/16,(M+15)/16)`，block `(16,16)`，tile 内 fp32 累加。

## cucc Makefile、链接库与 PTX/同步 stub

### Makefile（ut-builder 模板 / 19_ReLU 示例）

```makefile
maca_cc=$(MACA_PATH)tools/cu-bridge/bin/cucc
include= -I $(MACA_PATH)tools/cu-bridge/include/ -I ./inc/
LIBS=-lmcruntime -lmxc-runtime64 -lcurand -lmcToolsExt
CFLAG=-D_MACACC_RTC__ -D__FAST_HALF_CVT__ -O3 -arch=sm_80 -use-dim-intrinsic \
      -mllvm -metaxgpu-new-streg-abi=true --fast-bfloat16-math rz -DUSE_MACA
asm: $(objs)
    $(maca_cc) $(CFLAG) $(include) $^ -maca-device-only $(LIBS) -aop -S -o test.asm
test_maca: $(objs)
    $(maca_cc) $(CFLAG) $(include) $^ -o test_maca $(LIBS) --kernel-probe 0
```

- GEMM testgen 模板 Makefile 的 LIBS 是 `-lcurand -lcublas -lcudart`，没有 `--kernel-probe 0`，也没有 asm 目标。
- `-arch=sm_80` 只是模板中的 cu-bridge 标志；不要把其当作 MACA 设备目标，设备目标与 `__MACA_ARCH__` 核对见 [compiler-targets](../../../metax/hardware/guides/compiler-targets.md) 与 [mxcc](mxcc.md)。

### GEMM 模板 ptx.h / kernel_utils.h

- `ptx.h` 是“纯 C++ 模拟补丁”：
  - `#define __cvta_generic_to_shared(ptr) (ptr)`。
  - `CP_ASYNC_CG(dst_ptr, src_ptr, Bytes)` 实际把 `dst_ptr` 强转 `int4*` 后做同步赋值 `*d = *s`（不是异步拷贝）；`CP_ASYNC_CA` 是别名。
  - `CP_ASYNC_COMMIT_GROUP()` / `CP_ASYNC_WAIT_GROUP(N)` / `CP_ASYNC_WAIT_ALL()` 全是空操作宏。
  - 保留 `LDMATRIX_X1/X2/X4` 与 `HMMA16816` 的 CUDA asm 宏（注释说“如果你的硬件支持”）。
- `kernel_utils.h`：
  - `#define cp_async_fenc() asm(";--------------")`（空语句）；`LDS`/`STS` 内嵌它。
  - `#define arrive_gvmcnt(count) __builtin_mxc_arrive(64 + count);`
  - `CVT_F32X2_TO_BF16X2` 做 RNE 修正 `((src>>16)&1)+src+0x7fff` 再 `byte_perm(...,0x03020706)`。
  - `MMA_STAGE_MNK(stage,m,n,k)` 调 `__builtin_mxc_mma_16x16x16bf16(b[stage][n][k], a[stage][m][k], accum[m][n])`（**b-first**）。
- `gemm common.h` 定义 `make_block_swizzle_stride(int N,int K)`（`N<=4096`→0.5，否则 0.25；`N>=14848 && K>8192 && N%8==0`→0.125；结果 `<256` 则 1），但模板中未发现调用方（死代码）；`as_matrix_copy` 等辅助宏也在此文件。

## run.sh 选卡、exec_mode 与配置漂移

### exec_mode 三模式

- `0`：双跑（ori+opt），精度对比（默认，用于正确性和性能验证）。
- `1`：仅运行 ori baseline（单基准测试）。
- `2`：仅运行 opt kernel（用于 trace profiling，只采集优化 kernel 数据）。

### 参数默认值漂移

| 来源 | `warm_up` | `test_count` | `exec_mode` |
|---|---:|---:|---:|
| ut-builder 生成模板 `run.sh` | 5 | 1000 | 0 |
| verification.md 声称 `bash run.sh` | 5 | 1000 | 0 |
| 19_ReLU_run/run.sh | 100 | 1000 | 0 |
| gemm testgen run.sh | 100 | 1000 | 0 |
| gemm testgen SKILL 验证命令 | 10 | 100 | 0 |
| gemm 模板 `tmp_test.cu` main 缺省 | 0 | 1 | 2 |
| 19_ReLU 示例 `tmp_test.cu` main 缺省 | 5 | 1000 | 0 |

**结论**：记录实验结果时必须写实际命令行参数；不要假设无参数 `bash run.sh` 在不同工作区等价。

### 选卡逻辑

- ut-builder 生成模板：`MACA_VISIBLE_DEVICES=0 make clean` / `make test_maca` / `./test_maca...` 写死设备 0。
- 19_ReLU 与 gemm testgen 的 `run.sh`：若未设置 `MACA_VISIBLE_DEVICES`，用 `pick_free_gpu()`：
  - `mx-smi` 解析 `Attached GPUs` 数量（解析失败/空则默认 8）。
  - 忙卡判定：`mx-smi --show-process` 的进程 GPU 列表，加上 `mx-smi --show-memory` 中 `vram usage` 超过 `MACA_MEM_BUSY_PCT`（默认 3.0%）的 GPU id。
  - 从空闲 id 中 `shuf` 随机选一张；全忙则 `sleep 5` 后重试（无锁实时探测；脚本注释提示可手动 `MACA_VISIBLE_DEVICES=... bash run.sh`）。

### trace_report_env.yaml

```yaml
CONTAINER_NAME: <placeholder>
SERVER_USER: ""
SERVER_HOST: ""
LOCAL_WORKDIR: <operator_path>
REMOTE_WORKDIR: <operator_path>
OP_EXEC_CMD: ./test_maca
BOUND_MODE: coarse
MACA_VISIBLE_DEVICES: "0"
CYCLE_TRACE_TARGET_PEU: "1"
CYCLE_TRACE_DPG_PAGE_NUM: "32"
CYCLE_TRACE_TARGET_AP: "0"
CYCLE_TRACE_DPC_ID: "2,3"
MC_TRACER_BIN: /opt/maca/bin/mcTracer
CYCLE_TRACE_BIN: /opt/maca-20250727/bin/cycle-trace-ng
MC_PROFILER_BIN: /opt/mcProfiler-linux/mcProfiler
```

来源配置/文档中容器名与路径字段存在多处不一致（且含个人目录），本卡使用占位符；这些默认二进制路径是来源记录的示例，不代表目标机实际安装路径。

## 四标签、计时、容差与示例/模板缺陷

### 四个必需输出标签（精确格式）

```text
<time_before_opt>%f ms</time_before_opt>
<time_after_opt>%f ms</time_after_opt>
<runtime_ratio> %f</runtime_ratio>
<precision>True</precision> | <precision>False</precision>
```

- 格式串中 `<runtime_ratio>` 后有一个空格（`"<runtime_ratio> %f</runtime_ratio>\n"`）。
- 另有 3 个信息标签：`<warm_up_count>%d</warm_up_count>`、`<test_count>%d</test_count>`、`<exec_mode>%d</exec_mode>`。
- verification.md 的判定：`precision` 必须为 True 否则本轮无效；`runtime_ratio` 为 `time_after_opt / time_before_opt`（越低越好）；来源给出分档（<0.8 明确达标、0.8–0.9 有效、0.9–1.0 提升不明显、1.0–1.2 轻微变差、>1.5 严重变差应回退）以及 9 轮迭代规则——这些是来源项目的流程约定，不是通用性能阈值或本卡实测结论。

### 计时实现

ut-builder 生成协议与 19_ReLU 示例采用 **每迭代同步**：

```cpp
cudaEventRecord(start, 0);
test_tmp_kernel_ori(..., stream);
cudaEventRecord(stop, 0);
cudaEventSynchronize(stop);
cudaEventElapsedTime(&elapsed, start, stop);
total_time += elapsed;
// ori_time = total_time / test_count
printf("origin fprop average time: %f ms\n", ori_time);
```

来源另在 vLLM 模板使用 **一对 event 包整个 repeat 循环**（见下节 GEMM harness），两种计时方式对每迭代同步开销/launch gap 的敏感度不同，报告应注明。

### 精度检查与输入初始化

```cpp
template<typename T>
bool check_result_custom(T* ref, T* test, int num_elements, float atol, const char* name) {
    // 逐元素差 > atol 计数；前 10 条打印 mismatch；全过返回 true
}
```

- 生成协议 `check_result_custom` 只使用 `atol`（YAML 的 `rtol` 是保留字段，不会被检查使用）。
- `common.h` 的 `checkresult<T>` 按 `sizeof(T)` 硬编码阈值，**没有 atol/rtol 参数**：
  - `sizeof(T)==4`（float）：`abs(float(dst)-float(origin)) > 0.1` 才算错。
  - `sizeof(T)==1`：`abs(int(dst)-int(origin)) > 0.0000001`（对整型基本等价精确）。
  - 其余（2B half）：`abs(float(dst)-float(origin)) > 0.0001`。
  - `int32_t` 特化：`abs(dst-origin)>0` 即错。
- 输入初始化启发式：
  - 数据张量：`input_cpu[i] = (T)((i * 7) % 127);`
  - 名字含 `gamma`/`weight`/`scale`：`(T)(1.0f + 0.01f * ((i * 7) % 127));`
  - 名字含 `beta`/`bias`：`(T)(0.01f * ((i * 7) % 127));`
  - 多输出：`is_right = y_ok && mean_ok && rstd_ok`（全部 AND）。
- 这些是来源测试脚手架约定：fp32 0.1 阈值偏宽、参数名启发式只覆盖正数且不覆盖负数/大值/零/NaN；不应直接推荐为通用精度标准。

### 19_ReLU 示例的缺陷与边界

- `main()` 直接打印 `result1.opt_time / result1.ori_time`（第 168 行）；当 `exec_mode=1`（只跑 ori）或 `2`（只跑 opt）时，未运行分支的 `ResultStruct` 字段未初始化/未赋值（struct 无默认成员初值）→ 可能除 0、NaN 或垃圾比；`test_tmp` 中 `exec_mode != 0` 时把 `result_is_right` 设为 true 并跳过比较。
- `common.h` 的 `ppl_cukernel_cast_any` 使用 `uint16_t index = blockIdx.x * blockDim.x + threadIdx.x`；元素数 >65535 时 index 回绕/溢出（来源代码问题，不应在大张量 cast 路径复用）。
- `common.h` 含 “PTX Rejuvenate Failed/Success” 注释标记、`__FLOAT16__` typedef（`USE_MACA` 下 `_Float16`，否则 `half`）、`CUDA_INIT()`（cudaSetDevice(0)+创建 stream）、`GArray<T,7>`、`DivModFast`、`add/sum/Float4_/PRINT_BANDWIDTH` 辅助；说明该文件来自旧代码迁移。
- 示例 `tmp_use.cuh` 使用 float4、`__ldg`、block=512、每线程 4 元素（尾部标量 fallback）；来源另处记录 `__ldg` 编译失败案例，二者关系/是否在目标工具链可编译未在目标工具链验证。
- 示例 `tmp_ori.cuh` 的 `test_tmp_kernel_ori` 忽略传入 stream 参数（`relu_kernel_ori<<<num_blocks, block_size>>>` 未用 stream），也不处理 `in_elems` 与 `out_elems` 不同/多维广播；仅适合作为单输入同 shape elementwise 模板。

## GEMM testgen harness 与 ratio/时间单位方向差异

### gemm_builtin_testgen 模板

- 输入为 `M_N_K`（可解析为 3 个整数）；复制整目录 `reference/template/64_64_64/` 到目标工作区 `<M_N_K>/`（源文档使用固定个人路径，本卡不外泄）；只修改 `src/tmp_test.cu` `main()` 中的 `test_bf16gemm(64,64,64,...)` 三个整数；不要改 `run.sh`、`Makefile`、`inc/tmp_use.cuh`、`inc/tmp_ori.cuh`（除路径修正）。
- 完成标准：`bash run.sh 10 100 0` 编译通过并输出 `<time_cublas>`、`<time_macabuiltin>`、`<runtime_ratio>`、`<precision>` 四标签。
- 模板 `tmp_test.cu` 只 `#include "tmp_use.cuh"`（`//#include "tmp_ori.cuh"` 被注释）；bf16 输入用 `cudaMallocManaged`，A/B 初始化为 `sin(i*0.001)` 和 `sin(i*0.002+1.0)`（幅值 ±1）；`C_wmma`/`C_blas` 为 float。
- exec_mode 在 gemm 模板里的映射：`exec_mode==0 || 2` 运行 `wmma_launch`（来自 `tmp_use.cuh`）；`exec_mode==0 || 1` 运行参考 BLAS 库（模板调用 `cublasGemmStridedBatchedEx`，batchCount=1，`CUBLAS_OP_N/N` 交换 A/B 以匹配 row-major 内存）。**注意**精度比较段无条件执行（读取 C_blas 与 C_wmma），在 `exec_mode=1` 或 `2` 时另一输出可能仍是初值 0 → `precision` 可能误报 false；这与 vLLM 模板在非 0 模式显式跳过比较不同。
- 精度：`max_diff = max(abs(C_blas[i]-C_wmma[i]))`，NaN/Inf 将 max_diff 置 1000；`result_is_right = (max_diff < 1e-2)`。
- ratio 方向：`time_rate = wmma_time / cublas_time`，打印为 `<runtime_ratio>`，**越小表示 wmma（优化 kernel）相对参考 BLAS 库越快**；时间值来自 `cudaEventElapsedTime`（ms，模板 `printf("<time_cublas>%f</time_cublas>")` 未标单位）。

### vllm_e2e GEMM 模板对比

- 参数：`M/N/K` 由文本替换占位（`__M__`/`__N__`/`__K__`），`batch=1` 默认，`trans_a=MCBLAS_OP_N`、`trans_b=MCBLAS_OP_T` 可由 argv[4]/[5] 覆盖；`a_type/b_type/c_type` 默认 bf16/bf16/bf16（注释写 c_type 可选默认 fp32），`alpha=1.0`、`beta=0.0`、`use_beta=false`；打印 `<params>M=...,N=...,K=...,batch=...,trans_a=...,trans_b=...,a_type=...,b_type=...,c_type=...,alpha=...,beta=...,use_beta=...</params>`。
- 计时：warmup 后 `mcStreamSynchronize(stream)`，`mcEventRecord(start,stream)` 包住 repeat 循环的 `wmma_launch`，`mcEventRecord(stop,stream)` 后同步再 elapsed/repeat；参考 BLAS 库分支同样一对 event 包循环（batch==1 用 `mcblasGemmEx`，batch>1 用 `mcblasGemmStridedBatchedEx`）。如果 `use_beta=true`，计时用 `beta_zero=0`，计时后再用 `beta_actual` 跑一次做精度比对（避免 beta 混合影响计时）。
- ratio 方向与单位：`if (wmma_time > 0 && cublas_time > 0) time_rate = cublas_time / wmma_time; else 0`，打印 `<speedup>%f</speedup>`——**>1 表示 kernel 比 mcBLAS 快**，方向与 gemm testgen 的 `<runtime_ratio>` 相反；输出 `<time_cublas>%.6f us</time_cublas>`、`<time_macabuiltin>%.6f us</time_macabuiltin>` 是把 `result.*_time * 1000.0f` 输出为 us（源内部变量仍是 ms）。exec_mode!=0 时打印 `[INFO] exec_mode=..., skipping comparison` 并把 `result_is_right=false`。
- 精度比较：只在 `exec_mode==0` 时执行；`kThreshold=1e-2`；NaN/Inf 置 max_diff=1000、error_count++、打印后 break；diff>threshold 计 error_count、打印前 20 个 mismatch、统计 max_error_diff；打印 `max_diff (all N elems)`, `errors_above_1e-02`, `error_rate: %.4f%%`；`result.result_is_right = (max_diff < kThreshold)`（注意即使 errors_above_threshold>0，只要 max_diff<1e-2 仍判 true；本例 threshold 相同所以等价，但统计/判定分离）。数据初始化 `init_bf16_data` 用 `std::mt19937 seed=100`、`uniform_real_distribution(-1,1)`（数据域选择的理由见 [kernel-test-tolerance-and-data-domain](kernel-test-tolerance-and-data-domain.md)）。

### `.meta` 样例

`vllm_e2e/.../gemm-writeback/references/example_gate_up_proj_10_decode/.meta` 记录：

```text
layer=gate_up_proj
K=1536
N=17920
M=10
phase=decode
batch=1
trans_a=0
trans_b=1
kernel_variant=cute_thin_k1536
rival_kernel=mcblas__Mck_bf16gemm_tn_128x64x256_2m1n8k_256t_bf16_bf16_fp32_sb_0_0
mcblas_us=52.63
```

这是来源样例的元数据/对照值（非实际测量），说明 decode gate_up_proj 的 M=10/K=1536/N=17920 用例以及 cuTe thin-K1536 变体与 mcBLAS 对手记录方式。

### GEMM 64_64_64 模板细节

- `WARP_SIZE` 默认 64；`v4f16`/`v4f32` 用 `__NATIVE_VECTOR__(4,...)`；bf16 fragment 使用 `v4bf16_as_u32`（2×uint32）。
- `bf16_gemm_kernel` 默认 THREADS_PER_BLOCK=256、NUM_WARPS=256/64=4、BLOCK_COL_WARPS=2、BLOCK_ROW_WARPS=2 → BM=32、BN=32、BK=16；`THREADS_PER_ROW_A=256/32=8` → `LOAD_VEC_A=16/8=2`；`THREADS_PER_ROW_B=256/16=16` → `LOAD_VEC_B=32/16=2`。
- 安全 loader：`load_global_a_safe_bf16` 每次写 4 个 bf16（边界外补 0）；`load_global_b_safe_bf16` 当 `k<K && n+8<=N` 且 `(uint64_t)src_ptr % 16 == 0` 时用 `int4` 一次写 8 个 bf16，否则标量循环 8 次，边界补 0。
- `wmma_launch` 实例化 `bf16_gemm_kernel<..., OFFSET=8>`（硬传 OFFSET=8）；shared 声明 `s_a[2][BM][BK+OFFSET]`、`s_b[2][BK][BN+OFFSET]`（双缓冲 + padding）。来源注释/loader 存在越写疑点（例如 padding/OFFSET 与加载宽度边界未在目标工具链验证），不要直接当作已验证可复用模板。
- `kernel_utils.h` 的 MMA 调用参数顺序是 b-first（`b, a, accum`），与其它模板/卡中可能出现的 a-first 顺序冲突；必须通过数值/布局测试确认，不能两边都当规范。

## 来源边界、敏感信息与反例

- **敏感信息/本地路径**：源文档包含个人工作目录、默认服务器/容器名与配置；本卡全部省略/占位，不复制任何密码、令牌、主机或容器名。`trace_report_env.yaml` 中 `SERVER_USER`/`SERVER_HOST` 在来源里为空字符串，但其他文档可能另有默认值，使用前按环境配置。
- **未在目标环境执行**：本卡所有内容来自所引来源材料文档/模板/示例的静态阅读；没有编译或运行这些模板，也没有验证 `-arch=sm_80`、PTX stub、float4/__ldg、cuTe 模板或 参考 BLAS 库对照结果。
- **不能跨 harness 比较**：
  - ut-builder/19_ReLU：`<runtime_ratio> = opt_time / ori_time`（越低越好，打印 ms）。
  - gemm testgen：`<runtime_ratio> = wmma_time / cublas_time`（越低越好，打印 ms 无单位）。
  - vllm_e2e：`<speedup> = cublas_time / wmma_time`（越高越好，打印 `us` 时间标签）。
- **反例：exec_mode=1/2 仍信 precision/ratio**：19_ReLU 示例未运行 mode 的 time 字段未初始化导致除 0/NaN；gemm 模板无条件比较可能把未运行输出当 0 比较；vllm 模板在非 0 模式把 precision 置 false。做单 kernel trace profiling 时不应引用 precision=True 或 ratio 作为结论。
- **反例：把硬阈值当推荐容差**：common.h 的 fp32>0.1、half>0.0001、int32 精确是旧脚手架约定，偏宽且忽略 rtol；应改为按算子/dtype/输入幅值设置（见 [kernel-test-tolerance-and-data-domain](kernel-test-tolerance-and-data-domain.md) 与 [kernel-iteration-acceptance-gates](kernel-iteration-acceptance-gates.md)）。
- **反例：把同步 stub 当真实异步**：ptx.h 的 `CP_ASYNC_CG` 是同步 int4 赋值、commit/wait 空宏；kernel_utils 的 `cp_async_fenc` 是空 asm；不要据此声称已经实现异步流水线或测量出流水收益。
- **反例：把死代码/注释当功能**：`make_block_swizzle_stride` 在模板中未见调用；`tmp_ori.cuh` 被注释掉；`19_ReLU` 的 `tmp_ori` 忽略 stream 参数；使用前需核对实际编译/调用路径。
- 相关卡：[mxcc](mxcc.md)、[mxcc-cli-options-and-device-link](mxcc-cli-options-and-device-link.md)、[compiler-targets](../../../metax/hardware/guides/compiler-targets.md)、[build-reproducibility](../runbooks/build-reproducibility.md)、[kernel-test-tolerance-and-data-domain](kernel-test-tolerance-and-data-domain.md)、[kernel-iteration-acceptance-gates](kernel-iteration-acceptance-gates.md)、[async-copy-maca](../optimizations/async-copy-maca.md)。
- **来源**：本卡通过 `sources/evidence/agent4kernel-kernel/manifest.tsv` 记录相对路径/SHA256/行数，不复制源仓大表或源码。
