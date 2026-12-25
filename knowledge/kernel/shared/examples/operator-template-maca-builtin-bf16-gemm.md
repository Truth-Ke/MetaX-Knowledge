---
type: Example
title: 手写 MACA CuTe/warp BF16 GEMM 模板（tmp_cute_ori / tmp_use / 64_64_64）常量、fragment 映射与反例
description: 三类手写 MACA BF16 GEMM 模板的实例化与手算：vllm_e2e warp 128x128x16（13 参 wmma_launch）、未接线 CuTe 4-stage 128x128x128（64KB shared、arrive_gvmcnt/bsmcnt、XOR swizzle、谓词加载）、gemm_builtin_testgen 64_64_64 32x32x16（ptx.h 同步 CP_ASYNC stub）；包含 64-lane 16x16x16 BF16 fragment 映射、f32x2→bf16x2 RNE 打包与 builtin 习惯，标明手写模板非 mcTlass 库、源仓矛盾与未验证项。
tags:
- task.implementation
- task.optimization
- task.validation
- topic.operators
- topic.architecture
- topic.precision
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: vllm-tmp-cute
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L1-L630
  role: example
- key: vllm-tmp-use
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_use.cuh#L1-L194
  role: example
- key: vllm-tmp-warp-ori
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_warp_ori.cuh#L1-L194
  role: example
- key: vllm-tmp-test
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/src/tmp_test.cu#L1-L407
  role: implementation
- key: vllm-makefile
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/Makefile#L1-L27
  role: constraint
- key: vllm-kernel-utils
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/kernel_utils.h#L1-L23
  role: implementation
- key: testgen-kernel-utils
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/kernel_utils.h#L1-L23
  role: implementation
- key: testgen-tmp-ori
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/tmp_ori.cuh#L5-L94
  role: example
- key: testgen-tmp-ori-kernel
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/tmp_ori.cuh#L140-L289
  role: example
- key: testgen-ptx
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/ptx.h#L17-L32
  role: constraint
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
- key: testgen-tmp-test
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/src/tmp_test.cu#L1-L174
  role: implementation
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
- key: bench-loop-skill
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-bench-loop/SKILL.md#L12-L21
  role: reference
aliases:
- warp64-bf16-mma-fragment-idioms
- operator-template-maca-builtin-bf16-gemm
- tmp_cute_ori 常量
- 手写 MACA CuTe GEMM 4 stage arrive_gvmcnt
- 64-lane bf16 fragment 映射
- CVT_F32X2_TO_BF16X2
- 64_64_64 模板 32x32x16
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: template-landscape
  kind: doc
  section: 三类手写模板的边界与尺寸
  scope:
    platforms:
    - c500
  evidence:
  - vllm-tmp-use
  - vllm-tmp-warp-ori
  - vllm-tmp-cute
  - vllm-tmp-test
  - testgen-tmp-ori-kernel
  - testgen-tmp-test
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_use.cuh#L1-L194
  note: 三类手写 MACA BF16 GEMM 模板的定位：vllm_e2e warp 128x128x16（13 参 wmma_launch）、未接线 4-stage 128x128x128 模板（64KB smem）、64_64_64 32x32x16（ptx.h 同步 stub）；均非 mcTlass 模板库或 API 示例。
- id: cute-constants-smem-stages
  kind: code
  section: CuTe 模板常量、共享内存与 stage 手算
  scope:
    platforms:
    - c500
  evidence:
  - vllm-tmp-cute
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L30-L140
  note: tmp_cute_ori.cuh 代码常量与手算：kTile 128x128x128、kStage=4、kThreadNum=256、kLdgSize=4096 B、kLdgNum=8；smem 总计 65536 B，stage 偏移为 stage*8192 B，完整推导见正文。
- id: arrive-swizzle-predicates
  kind: code
  section: arrive 计数、XOR swizzle 与谓词加载
  scope:
    platforms:
    - c500
  evidence:
  - vllm-tmp-cute
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L63-L225
  note: arrive_gvmcnt(count)=__builtin_mxc_arrive(64+count)、arrive_bsmcnt(count)=__builtin_mxc_arrive(4096+128*count)；LDS_OFS/XOR swizzle 与谓词加载公式及手算例子见正文，谓词宏参数顺序需按源文核对。
- id: warp64-fragment-idioms
  kind: code
  section: 64-lane BF16 fragment 映射、打包与模板习惯
  scope:
    platforms:
    - c500
  evidence:
  - testgen-tmp-ori
  - testgen-kernel-utils
  - vllm-tmp-use
  - vllm-kernel-utils
  - vllm-tmp-cute
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/tmp_ori.cuh#L5-L94
  note: 64-lane 16x16x16 BF16 fragment 惯例：A 行主序 row=lane&0xf,col=(lane>>4)<<2，B 列主序 row=(lane>>4)<<2,col=lane&0xf；配套 CVT_F32X2_TO_BF16X2 的 RNE 偏置与 byte_perm(0x03020706) 打包，详见正文手算。
- id: testgen-64-template-and-ptx
  kind: code
  section: 64_64_64 模板与 ptx.h 同步 stub
  scope:
    platforms:
    - c500
  evidence:
  - testgen-tmp-ori
  - testgen-tmp-ori-kernel
  - testgen-ptx
  - testgen-makefile
  - vllm-makefile
  - testgen-run
  - testgen-tmp-test
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/tmp_ori.cuh#L140-L289
  note: 64_64_64 模板默认 WMMA_M/N/K=16、THREADS_PER_BLOCK=256，派生 BM=BN=32、BK=16，host 以 OFFSET=8 实例化；ptx.h 的 CP_ASYNC 是同步赋值 stub，load helper 固定 4/8 元素与 LOAD_VEC=2 不一致，详见正文。
- id: thin-m-example
  kind: code
  section: 薄 M（kCaseK=1536）适配示例与反例
  scope:
    platforms:
    - c500
  evidence:
  - example-tmp-use-head
  - example-tmp-use-tail
  - vllm-tmp-cute
  - bench-loop-skill
  locator: vllm_e2e/gemm/skills/gemm-writeback/references/example_gate_up_proj_10_decode/inc/tmp_use.cuh#L2-L108
  note: writeback 示例 inc/tmp_use.cuh 只计算 m-tile 0 的前 ≤32 行（if ((m)==0)），仅对 K=1536 且 M<=32 正确；KERNEL_B_TRANSPOSE 0、静态 64KB smem、输出 fp32，换 K 需重编。
- id: contradictions-and-unverified
  kind: doc
  section: 源仓矛盾、失败模式与未验证清单
  scope:
    platforms:
    - c500
  evidence:
  - vllm-tmp-cute
  - testgen-tmp-ori-kernel
  - vllm-tmp-use
  - testgen-tmp-ori
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L11-L61
  note: 源仓矛盾清单：注释 int8/256/16 与代码 bf16/128/8 冲突、ptx.h 同步 stub 无真实异步搬运、load helper 与 LOAD_VEC 不一致、MMA 操作数 A-first/B-first 冲突及无 batched 实现；均需编译与数值测试确认。
- id: template-evidence-boundary
  kind: doc
  section: 证据边界
  scope:
    platforms:
    - c500
  evidence:
  - vllm-tmp-cute
  - vllm-tmp-use
  - testgen-tmp-ori-kernel
  - testgen-ptx
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L1-L630; vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_use.cuh#L1-L194; gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/tmp_ori.cuh#L140-L289; gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/ptx.h#L17-L32
  note: 来源为三套手写模板及其辅助文件静态切片；未编译、加载或运行任何模板，所有手算为源码常量/公式算术示例，不构成数值正确性、性能或占用率结论。
---
# 手写 MACA CuTe/warp BF16 GEMM 模板（tmp_cute_ori / tmp_use / 64_64_64）

## 核心结论

- 本卡整理三套手写 MACA BF16 GEMM 模板（**不是** mcTlass 模板库或 API）：vllm_e2e warp 128×128×16（13 参 `wmma_launch`、`KERNEL_B_TRANSPOSE 0`）、未接线 4-stage CuTe 风格 128×128×128（静态 64 KiB smem、`KERNEL_B_TRANSPOSE 1`）、testgen 64_64_64 32×32×16（`ptx.h` 同步 CP_ASYNC stub）。
- 共有的 64-lane fragment 映射与 `CVT_F32X2_TO_BF16X2` 打包见下文；源仓存在注释/代码冲突、`load_global_*` 与 `LOAD_VEC` 不一致、A-first/B-first 操作数顺序冲突和无 batched 实现，引用前需编译/数值测试确认。
- 需要核对共享内存/硬件预算时跳转 [c500-gemm-hardware-envelope](../../../metax/hardware/guides/c500-gemm-hardware-envelope.md)；需要核对 harness 标签/默认值或写回入口时跳转 [gemm-kernel-harness-contract](../../shared/guides/gemm-kernel-harness-contract.md) 与 [out-of-tree-gemm-plugin-writeback](../../../inference/vllm/guides/out-of-tree-gemm-plugin-writeback.md)。

> 本卡覆盖三类手写 MACA BF16 GEMM 模板及其 64-lane fragment 惯例。**注意：这些是手写 MACA builtin/向量模板，不是 mcTlass 模板库，也不是 mcTlass API 示例。**

## 三类手写模板的边界与尺寸

| 模板 | 文件（源仓相对路径） | 线程/布局 | 共享内存/流水 | 入口/转置 | 状态 |
|---|---|---|---|---|---|
| vLLM warp baseline | `vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_use.cuh`（与 `inc/tmp_warp_ori.cuh` 相同） | 256 线程=4 warps，2×2 warps，kTile 128×128×16，kOffset=8，每 warp 4×4 个 16×16×16 MMA | `sA[2][128][24]` + `sB[2][16][136]`；手算 `2*128*24*2 + 2*16*136*2 = 12288 + 8704 = 20992 B`；双缓冲 + `__syncthreads` | 13 参 `__global__ wmma_launch(C,A,B,M,N,K,strideA,strideB,strideC,alpha,beta,trans_a,trans_b)`；`KERNEL_B_TRANSPOSE 0`，B 原生 `[N,K]` | `tmp_test.cu` 默认 include |
| vLLM CuTe 4-stage | `.../template/inc/tmp_cute_ori.cuh` | 256 线程=4 waves（64-lane），kTile 128×128×128，kStage=4，kWaveM=2,kWaveN=2 | 单静态 `__shared__ uint8_t smem[65536]`（64 KiB），A/B 各 32 KiB，stage 以偏移索引 | 同一 13 参签名；`KERNEL_B_TRANSPOSE 1`，要求 host 先转置 B | 默认**未接线**，仅 `kernels/<slug>.cuh` 注入/手动替换生效 |
| testgen 64_64_64 | `gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/{tmp_ori.cuh,tmp_use.cuh}`（两文件字节相同） | 256 线程=4 waves，BLOCK_COL_WARPS=2,BLOCK_ROW_WARPS=2；WMMA_M/N/K=16，WMMA_TILE_M=4/TILE_N=2，WARP_TILE=1×1 → BM=32,BN=32,BK=16，实际 launch OFFSET=8 | `s_a[2][32][16+OFFSET]`、`s_b[2][16][32+OFFSET]`；偏移 0 时 4096 B、OFFSET=8 时 `3072+2560=5632 B` | 6 参 host `wmma_launch(A,B,C,M,N,K)` → `bf16_gemm_kernel<<<grid,block>>>`；`ptx.h` 的 CP_ASYNC 是同步 stub | testgen 模板，`tmp_ori==tmp_use` 作基线/目标起始 |

共性：三者都是手写 MACA 代码，使用 `__builtin_mxc_mma_16x16x16bf16`、`__NATIVE_VECTOR__` 与 64-lane wave（`WARP_SIZE 64`）；源仓无 mcTlass 头文件/实现，不要把本卡内容当作 mcTlass API 规范。

## CuTe 模板常量、共享内存与 stage 手算

`tmp_cute_ori.cuh:30-140` 代码值（以代码为准，注释冲突见后）：

| 常量/派生 | 值 | 手算/说明 |
|---|---|---|
| `T` / `LdgType`/`LdsType` / `ABType` / `AccumType` | `maca_bfloat16`；`__NATIVE_VECTOR__(4,int32_t)`（16 B）；`__NATIVE_VECTOR__(2,uint32_t)`；`__NATIVE_VECTOR__(4,float)` | `kLdsNumPerThread=sizeof(LdsType)/sizeof(T)=16/2=8`（源码注释写 16，为旧口径） |
| `kTileM/N/K` | 128 / 128 / 128 | 文件头注释写 `128x128x256` 与 `int8`，与代码冲突 |
| `kStage` / `kThreadNum` / `kWarpSize` | 4 / 256 / 64 | `kWaveNum=4`，`kWaveM=2,kWaveN=2` |
| `kABSize` | 16384 | `kTileK*kTileN` |
| `kLdgSize` / `kLdgSizePerWave` | 4096 B / 1024 B | `16 B * 256` / `/4` |
| `kLdgNum` / `kLdgNumPerStage` / `kLdgNStride` | 8 / 2 / 64 | `16384*2/4096=8`；`8/4=2`；`128/2=64` |
| `kMmaThreadMN` / `kMmaThreadK` | 16 / 4 | `kLdsNumPerK=128/8/4=4` |
| `kLdsRowStride` / `kLdsColStride` | 32 / 32 | `16*2` |
| `kSmemSize` / 静态数组 | 65536 B | `(16384+16384)*2`；`smem_A` 前 32 KiB、`smem_B` 后 32 KiB |

- **手算 shared 与 stage 偏移**：`kStage=4` 不新增数组维度；`LDS_OFS` 用 `stage * kLdsRowStride * kTileK` 作为元素偏移 = `stage*32*128 = stage*4096` 个 bf16 元素 = `stage*8192 B`。因此 A/B 各 stage 起点相对各自基址为 `0, 8192, 16384, 24576 B`，位于各自 32768 B 半区内；`smem` 总大小始终 65536 B，不是 4×64 KiB。该检查只验证起点落在数组内，不证明每次访问不越界（完整推导与假设见 [c500-gemm-hardware-envelope](../../../metax/hardware/guides/c500-gemm-hardware-envelope.md)）。
- **K 尾块与 batch**：`k_head = (K - 1) % kTileK + 1`（`K=128`→128，`K=129`→1），`num_tile_k = (K + kTileK - 1) / kTileK`；batch 偏移用 `blockIdx.z * strideA/B/C`（A/B typed 指针加偏移，C 在输出处用 strideC）。文件尾仅有 `// batched variant (batch>1)` 注释，**未实现**。
- **类型/维度事实**：`gB` 用 `make_tensor(make_gmem_ptr(Bptr_typed), make_shape(N,K), make_stride(K, Int<1>{}))` 建 ColumnMajor B 视图，故 `KERNEL_B_TRANSPOSE=1` 要求 host 把 B 转成 `[N,K]` 行主序（见 [gemm-casegen-ut-contract](../../../inference/vllm/guides/gemm-casegen-ut-contract.md) 的 host 转置分支）。

## arrive 计数、XOR swizzle 与谓词加载

宏定义（`tmp_cute_ori.cuh:63-91`）：

- `arrive_gvmcnt(count) = __builtin_mxc_arrive(64 + count)`
- `arrive_bsmcnt(count) = __builtin_mxc_arrive(4096 + 128 * count)`
- `ARRIVE_GVM_BSM_BARRIER(g,b)` 顺序发 `arrive_gvmcnt(g)`、`arrive_bsmcnt(b)`、`__builtin_mxc_barrier_inst()`
- `MMA_STAGE_MNKx2(m,n,k,i)`：`accum[m][n] = __builtin_mxc_mma_16x16x16bf16(a[m][k][i], b[n][k][i], accum[m][n])`
- `LDG_BSM_A_TILE_STAGE_I(stage,i)` 用 `__builtin_mxc_ldg_b128_bsm_predicator(bsm_ldgA + kLdgSize*(stage*kLdgNumPerStage+i), Aaddr + a_offs[stage][i], 0, true, true, false, true, row_a[stage][i], M, MACA_ICMP_SLT)`；B 版用 `&gB(b_offs_n[stage][i], ldg_k, tilek)` 与 `(b_offs_n < col_limit), 1, MACA_ICMP_EQ`。

**手算 arrive 例子**：

- 初始 `arrive_gvmcnt(2 * kLdgNumPerStage * (kStage - 1))` = `2*2*3 = 12` → 实际 `__builtin_mxc_arrive(64+12=76)`。
- 主循环首组 `ARRIVE_GVM_BSM_BARRIER(2*2*(4-2)=8, 0)` → `arrive(64+8=72)` 与 `arrive(4096+128*0=4096)`。
- 若某处 `bsmcnt=2` → `arrive(4096+256=4352)`；`bsmcnt=12` → `arrive(5632)`。源式后续组合（如 `...*(kStage-3)+2` 等）按同样 `64+count` 换算即可，注意宏带尾分号（`#define ... ;`）在表达式上下文中会引入空语句，属源文习惯。
- 初始 A/B 预取：仅 `lane_id==0` 的 `ldg_b16_bsm_predicator` 预取首段，再用 `ldg_b128_bsm_predicator` 处理 `Aaddr_last = Aptr_typed + (num_tile_k-1)*kTileK` 与 B 尾块；这些谓词只保护传入的边界条件，不替代逐地址验证。

**XOR swizzle 手算**（`:193-213`）：

- `lds_mn = tidx % 16`；`lds_m_base = lds_mn + (wave_id/2)*16`；`lds_n_base = lds_mn + (wave_id%2)*16`；
- `lds_k[i] = ((4*i + (tidx%64)/16) ^ lds_mn) * kLdsNumPerThread`（`kLdsNumPerThread=8`）；`asld[i]=lds_m_base*kTileK+lds_k[i]`、`bsld[i]=lds_n_base*kTileK+lds_k[i]`。
- 例子：

| tidx | wave | lds_mn | (tidx%64)/16 | `lds_k[0..3]` |
|---:|---:|---:|---:|---|
| 0 | 0 | 0 | 0 | 0, 32, 64, 96 |
| 1 | 0 | 1 | 0 | 8, 40, 72, 104 |
| 15 | 0 | 15 | 0 | 120, 88, 56, 24 |
| 16 | 0 | 0 | 1 | 8, 40, 72, 104 |
| 63 | 0 | 15 | 3 | 96, 64, 32, 0 |

- 源文公式对 `lds_k` 乘 8 后再作为元素索引传给 `LDS_OFS(a[0][k], smem_A[asld[k]], ...)`；是否把 bf16 元素索引与向量 load 宽度对应正确、以及异或后是否覆盖全部 128 列，需要编译/数值检查，本卡只复算公式值。

**输出映射手算**（`:567-624`）：`row_base = row_start + ((tidx%64)/16)*4 + (wave_id/2)*16`，`col_base = col_start + 4*(tidx%16) + (wave_id%2*64)`；`rowC[16]` 行组为 `row_base+{0,1,2,3}`, `+32..35`, `+64..67`, `+96..99`。例：tidx=0 wave0 → row_base=0, col_base=0；tidx=63 wave0 → row_base=12, col_base=60；tidx=0 wave1 → row_base=0, col_base=64（`wave_id%2*64` 在 C 运算符优先级下为 `(wave_id%2)*64`）。`accum[4][4]` 展开到 `output[16]`，再按 `Cout[rowC[r]*N + col_base + j] = alpha*val[j] + beta*Cout[idx]` 写入；`alpha/beta` 在模板内实际被使用（传给 fused_ops 的 `1.0/0.0` 才能得到 `C=A*B^T` 且不读旧 C）。

## 64-lane BF16 fragment 映射、打包与模板习惯


### Fragment 映射（64_64_64 `tmp_ori.cuh:5-94` 与 vllm `tmp_use.cuh:12-56`）

- 类型：`WARP_SIZE=64`；`typedef __NATIVE_VECTOR__(4,float) v4f32; typedef __NATIVE_VECTOR__(2,uint32_t) v4bf16_as_u32;`（16×16×16 bf16 MMA 的每个 fragment 是 4 个 bf16 = 64 bit = 2×uint32）。
- **A（行主序）**：`row = lane & 0xf`，`col = (lane >> 4) << 2`；直接 `*reinterpret_cast<v4bf16_as_u32*>(&ptr[row*Stride+col])` 向量读 4 个 bf16。
- **B（列主序）**：`row = (lane >> 4) << 2`，`col = lane & 0xf`；`base = &ptr[row*Stride+col]`；标量读 `vals[0]=base[0], vals[1]=base[Stride], vals[2]=base[2*Stride], vals[3]=base[3*Stride]` 再复制到 `v4bf16_as_u32`（4 次标量读，不是向量）。
- **FP32 输出**：`row = (lane >> 4) << 2`，`col = lane & 0xf`；`base=&ptr[row*stride+col]`；4 行分别 `base[0], base[stride], base[2*stride], base[3*stride]`，每个都做 `start_m+row+i<M && start_n+col<N` guard；vllm warp 版写 `alpha*frag[i]+beta*base[i*stride]`。
- **手算 lane→元素**：

| lane | A (row,col) | B (row,col) | C (row,col) |
|---:|---|---|---|
| 0 | (0,0) | (0,0) | (0,0) |
| 1 | (1,0) | (0,1) | (0,1) |
| 15 | (15,0) | (0,15) | (0,15) |
| 16 | (0,4) | (4,0) | (4,0) |
| 32 | (0,8) | (8,0) | (8,0) |
| 63 | (15,12) | (12,15) | (12,15) |

- **MMA 调用**：两份 warp/64 模板的 `my_mma_sync_bf16` / `mma_bf16` 都是 `d = __builtin_mxc_mma_16x16x16bf16(a, b, c)`，调用点 `(C_frag, A_frag, B_frag, C_frag)`（A-first）；`kernel_utils.h:22-23` 的宏 `MMA_STAGE_MNK(stage,m,n,k)` 却是 `accum[m][n] = __builtin_mxc_mma_16x16x16bf16(b[stage][n][k], a[stage][m][k], accum[m][n])`（B-first）。**两者的操作数顺序冲突未裁决**，需数值测试；见 [mctlass-arch-mma](../../mctlass/apis/mctlass-arch-mma.md) 的 Operand order 节与源仓证据 [mctlass-mma-operand-order-source-evidence](../../mctlass/guides/mctlass-mma-operand-order-source-evidence.md)。不要把 mctlass 的 `Maca*` 64-lane 迭代器/rowC strided 布局与这里的手写映射混用。
- **f32x2→bf16x2 打包**（`kernel_utils.h:17-20`，两份文件文本相同）：`CVT_F32X2_TO_BF16X2(dst,src0,src1)` 对每个源先执行 `(src) = (((src >> 16) & 1) + (src) + 0x7fff)`，再 `dst = __builtin_mxc_byte_perm(src0, src1, 0x03020706)`。源文说明这是 RNE（Round to Nearest Even）舍入 + byte_perm 重排。手算舍入偏置：fp32 bits 低 16 位 = `0x8000`（正好半途）时，若 bit16=0（偶数），加 `0x7fff` 得 `0xffff` 不进位 → 截断取高 16 位仍是偶数；若 bit16=1（奇数），加 `0x8000` 进位到高位 → 向上取到偶数。`byte_perm` 选择子 `0x03020706` 在两个 `kernel_utils.h` 与 `maca_vs_a100_mma.md` 中一致，本卡未验证 MACA builtin 的 selector 位编号到具体字节序的映射，需目标环境/单元测试确认。
- **同步与占位宏**：`cp_async_fenc() = asm(";--------------")`；`LDS(dst,src,type)`/`STS(dst,src,type)` 在强转赋值前后调用 `cp_async_fenc()`；`arrive_gvmcnt(count)=__builtin_mxc_arrive(64+count)`；CuTe 模板另定义 `arrive_bsmcnt(count)=__builtin_mxc_arrive(4096+128*count)` 与 `ARRIVE_GVM_BSM_BARRIER`。这些是源文占位/编码习惯，不代表已实现的硬件同步语义。

## 64_64_64 模板与 ptx.h 同步 stub

- 派生尺寸（`64_64_64/inc/tmp_ori.cuh:140-167,295-322`）：`THREADS_PER_BLOCK=256`，`NUM_WARPS=256/64=4`，`BLOCK_COL_WARPS=2` → `BLOCK_ROW_WARPS=2`；`BM=2*(16*1)=32`，`BN=2*(16*1)=32`，`BK=16`；`THREADS_PER_ROW_A=256/32=8` → `LOAD_VEC_A=16/8=2`；`THREADS_PER_ROW_B=256/16=16` → `LOAD_VEC_B=32/16=2`。模板形参默认 `OFFSET=0`，但 host `wmma_launch` 实例化 `<..., WARP_TILE_M=1, WARP_TILE_N=1, 8>`，即实际 `OFFSET=8`。
- shared 大小手算：`s_a[2][BM][BK+OFFSET]`、`s_b[2][BK][BN+OFFSET]`（bf16 2B）：OFFSET=0 → `2*32*16*2*2 = 4096 B`；OFFSET=8 → `s_a: 2*32*24*2=3072 B` + `s_b: 2*16*40*2=2560 B` = `5632 B`。
- host 入口：`void wmma_launch(nv_bfloat16*A, nv_bfloat16*B, float*C, int M, int N, int K)`，`grid(div_ceil(N,BN), div_ceil(M,BM))`、`block(256)`；与 vllm warp 模板的 13 参 C-first 签名不同，彼此不能直接互换。
- `tmp_test.cu` include `tmp_use.cuh`（与 `tmp_ori` 相同）、`common.h`/`ptx.h`，并定义 `WARP_SIZE 64`；`exec_mode` 默认与行为见 [gemm-kernel-harness-contract](../../shared/guides/gemm-kernel-harness-contract.md)。
- `ptx.h:17-32` 是“纯 C++ 模拟补丁”：
  - `#define __cvta_generic_to_shared(ptr) (ptr)`
  - `CP_ASYNC_CG(dst_ptr, src_ptr, Bytes)` 把两侧强转 `int4*` 后执行同步 `*d = *s`（**忽略 Bytes**）；`CP_ASYNC_CA` 是别名；
  - `CP_ASYNC_COMMIT_GROUP()`、`CP_ASYNC_WAIT_GROUP(N)`、`CP_ASYNC_WAIT_ALL()` 都是空宏；
  - 文件另有 `LDMATRIX_X1/X2/X4` 与 `HMMA16816` 的 asm 宏，但 64 模板主路径使用 `__builtin_mxc_mma_16x16x16bf16` 与上述 `CP_ASYNC_*` stub（主循环只调用 commit/wait 宏，实际加载由 `load_global_a/b_safe_bf16` 同步完成）。
- `Makefile` 差异：`64_64_64/Makefile:1-34` 使用 `MACA_PATH`（默认指向 MACA 安装根，源文写系统绝对路径，本卡不复制）、`maca_cc=$(MACA_PATH)tools/cu-bridge/bin/cucc`，`LIBS=-lcurand -lcublas -lcudart`，`CFLAG=-D_MACACC_RTC__ -D__FAST_HALF_CVT__ -O3 -arch=sm_80 -use-dim-intrinsic -mllvm -metaxgpu-new-streg-abi=true --fast-bfloat16-math rz -DUSE_MACA`，目标 `test_maca`；与 vllm 模板的 `mxcc -x maca` + `-lmcruntime -lmcpti -lmcblas` 不同。`run.sh:1-55` 默认 `100 1000 0`，`MACA_VISIBLE_DEVICES` 未设置时用 `mx-smi` 选卡（全忙每 5s 重试，无 max_retry 上限）；`tmp_test.cu` 见 [gemm-kernel-harness-contract](../../../kernel/shared/guides/gemm-kernel-harness-contract.md)。

**反例/静态疑点**：64_64_64 的 `load_global_a_safe_bf16`（`:100-114`）固定循环 4 个 bf16、`load_global_b_safe_bf16`（`:116-134`）固定 8 个 bf16（16B 对齐时 1 条 `int4` 赋值），而派生 `LOAD_VEC_A=LOAD_VEC_B=2`，`load_smem_a_k=(tid%8)*2`、`load_smem_b_n=(tid%16)*2` 会使相邻线程写入区间重叠并落入 `OFFSET=8` padding（例：A 线程 k=14 写 14..17，覆盖本 row 的 14/15 并写 padding 16/17；B 线程 n=30 写 30..37，覆盖 30/31 并写 padding 32..37）。源仓未说明这是有意依赖 padding/重复覆盖还是缺陷；首尾元素都可能被后续线程覆盖，在编译与数值测试前不要把该模板当已验证的正确参考。另 `kernel_utils.h` 的 B-first 宏与模板 A-first 调用冲突同前。

## 薄 M（kCaseK=1536）适配示例与反例

`vllm_e2e/gemm/skills/gemm-writeback/references/example_gate_up_proj_10_decode/inc/tmp_use.cuh` 是把专家 CuTe 瘦矩阵核适配到 vllm harness 的版本：

- 常量：`kTileM=kTileN=kTileK=128`、`kCaseK=1536`、`kCaseTileKNum=1536/128=12`、`kStage=4`、`kThreadNum=256`、`kWarpSize=64`、`kWaveM=2,kWaveN=2`、`kABSize=16384`、静态 `smem` 64 KiB。
- **裁剪**：`MMA_STAGE_MNKx2(m,n,k,i)` 用 `if ((m) == 0)` 只保留 m=0 的 MMA 并写 `accum[n]`；输出只有 `rowC[4]`（`row_base+0..3`）并写 fp32。因此只计算 128 行 tile 中前 32 行（`M<=32`），且 `kCaseK=1536` 硬编码；`M>32` 会漏算 32..M-1，`K≠1536` 会静默算错（源文注释明确）。
- **转置/布局**：`KERNEL_B_TRANSPOSE 0`（B 原生 `[N,K]`），`WMMA_TILE_SIZE 128`，`__launch_bounds__(256)`；输出 `float* Cout` 按 `rowC[j]*N + col_base` 写 `accum[0..3][j]`。与原始 `tmp_cute_ori.cuh` 差异明显：原模板 4×4 累加、`rowC[16]` strided 输出、`KERNEL_B_TRANSPOSE 1`、无 launch_bounds，且 m 方向不裁剪；不要把两个版本的输出布局/转置宏混合。
- **源文自述修复**：注释记录原专家核输出 bf16 写进 harness 的 float 槽导致 `error_rate≈99.95%`、`precision=False`，修复只把输出改为 fp32（计算/布局/KERNEL_B_TRANSPOSE 不变），并称已与 mcblas 逐元素一致；这是源文注释结论，本卡未重跑验证。
- **入口契约**：step3 只改 `inc/tmp_use.cuh`，保持 `wmma_launch` 符号、13 参签名、`WMMA_TILE_SIZE 128` grid、block 256、`kCaseK`；写回插件 launcher 也硬编码 (grid=ceil(M/128),ceil(N/128),1, block 256)，详见 [out-of-tree-gemm-plugin-writeback](../../../inference/vllm/guides/out-of-tree-gemm-plugin-writeback.md)。

## 源仓矛盾、失败模式与未验证清单

1. **注释 vs 代码**：`tmp_cute_ori.cuh` 头注释写 A/B `int8`、Tile `128x128x256`，代码是 `T=maca_bfloat16`、`kTileK=128`；`kLdsNumPerThread` 注释 `// 16`，代码算出 `16/2=8`。按代码值并标冲突，不要把注释当 int8 模板。
2. **未实现 batched**：`tmp_cute_ori.cuh:627-630` 只有 batched variant 注释，无实现；`batch>1` 下不要假设支持。
3. **操作数顺序冲突**：`kernel_utils.h` 的 `MMA_STAGE_MNK` 为 `(b,a,accum)`，warp/CuTe 模板的 `my_mma_sync_bf16`/`mma_bf16`/`MMA_STAGE_MNKx2` 为 `(a,b,accum)`；源仓未裁决，需数值测试（与 mctlass header 冲突一并保留）。
4. **LOAD_VEC vs 固定加载数**：64_64_64 派生 `LOAD_VEC_A/B=2`，但加载函数固定 4/8 元素，写入重叠/进入 padding，正确性未验证。
5. **64_64_64 `tmp_ori` 与 `tmp_use` 相同**：符合 testgen 初始或基线双跑验证预期（`exec_mode 0` 下 precision True、runtime_ratio≈1.0），但 `exec_mode 2` 下 precision 恒 False（见 harness 卡）；`tmp_test.cu` 里 `time_rate = wmma_time/cublas_time` 在只跑一侧时可能除 0/超界。
6. **同步 stub**：`ptx.h` 的 `CP_ASYNC_CG` 是同步 `int4` 拷贝且忽略 `Bytes`，commit/wait 空宏；`kernel_utils.h` 的 `cp_async_fenc` 是空汇编分隔符；不要把它当异步流水已实现。
7. **标量 B 加载**：vllm warp 模板 B fragment 是 4 次标量读，不是 `int4`/向量读；若性能分析显示 load 瓶颈，这是源模板事实。
8. **不是 mcTlass 库**：以上模板都不 include mcTlass 头文件；`rowC` 映射、`Maca*` 64-lane 迭代器、mctlass 布局不能与此手写映射互换。
9. **批处理/边角**：`tmp_cute_ori` 的 `k_head`/谓词只覆盖部分尾块条件；逐元素访问越界、对齐、K=1/129 等边界未在本卡验证。

## 证据边界

- 全部来源为 `metax_agent4kernel_all-master` 的手写模板/脚本/注释切片，登记于 `sources/evidence/agent4kernel-gemm/manifest.tsv`。
- 未在本仓编译、加载或运行任何模板，未测数值正确性、性能、占用率或寄存器/spill；所有手算均为对源码常量/公式的算术示例；64 KiB/共享、192 个 32-bit 名义数组、至多 1 block/AP 等预算属于既有 envelope 卡的静态推导边界，不是本卡实测。
- 未复制源码正文或大表；源文中的模型/容器路径、凭据等敏感信息未写入。

## 相关卡与参考

- [c500-gemm-hardware-envelope](../../../metax/hardware/guides/c500-gemm-hardware-envelope.md)
- [gemm-casegen-ut-contract](../../../inference/vllm/guides/gemm-casegen-ut-contract.md)
- [gemm-kernel-harness-contract](../../../kernel/shared/guides/gemm-kernel-harness-contract.md)
- [out-of-tree-gemm-plugin-writeback](../../../inference/vllm/guides/out-of-tree-gemm-plugin-writeback.md)
- [maca-gemm-shape-patterns](../optimizations/maca-gemm-shape-patterns.md)
- [mctlass-arch-mma](../../mctlass/apis/mctlass-arch-mma.md)
- [mctlass-mma-operand-order-source-evidence](../../mctlass/guides/mctlass-mma-operand-order-source-evidence.md)
- [mctlass-observable-names-in-consumers-and-profilers](../../mctlass/guides/mctlass-observable-names-in-consumers-and-profilers.md)
- 辅助说明（非源仓原文、未被 manifest 观测，不作为技术依据）：[sources/evidence/agent4kernel-gemm/README.md](../../../../sources/evidence/agent4kernel-gemm/README.md)
