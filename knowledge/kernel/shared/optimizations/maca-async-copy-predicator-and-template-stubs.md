---
type: Optimization
title: MACA 异步拷贝 predicator 与模板占位证据：10 参语义、cp_async_fenc 空宏与同步 stub 告警
description: 源仓补充：__builtin_mxc_ldg_b128_bsm_predicator 的 10 参签名与 MACA_ICMP_SLT/EQ 谓词用法；cp_async_fenc 在模板 kernel_utils.h 中是 asm(";--------------") 空占位而非 raw 表所称的 fence；arrive_gvmcnt(64+count)/arrive_bsmcnt(4096+128*count)/ARRIVE_GVM_BSM_BARRIER/LDS_OFS/MMA_STAGE_MNKx2；ptx.h 将 CP_ASYNC 退化为同步 int4 赋值、COMMIT/WAIT 为空宏；raw Example 2 与 tmp_ori 双缓冲是结构占位而非硬件异步拷贝。
tags:
- task.implementation
- task.optimization
- task.debugging
- topic.data_movement
- topic.memory
- topic.compilation
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: raw-predicator
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L62-L90
- key: raw-arrive
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L137-L142
- key: raw-sync-table
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L150-L176
- key: raw-lds-sts
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L271-L283
- key: raw-fence-table
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L306-L311
- key: raw-example2
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L400-L431
- key: testgen-kernel-utils-3-15
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/kernel_utils.h#L3-L15
- key: testgen-kernel-utils
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/kernel_utils.h#L1-L23
- key: testgen-ptx
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/ptx.h#L1-L45
- key: testgen-tmp-ori-mainloop
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/tmp_ori.cuh#L201-L249
- key: testgen-tmp-ori-safeload
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/tmp_ori.cuh#L100-L134
- key: cute-arrive-macros
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L63-L77
- key: cute-pred-a-b
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L80-L92
- key: cute-pred-bool
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L174-L190
- key: vllm-ptx
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/ptx.h#L1-L45
- key: vllm-kernel-utils
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/kernel_utils.h#L1-L23
- key: evidence-manifest
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
aliases:
- maca-async-copy-predicator-and-template-stubs
- ldg_b128_bsm_predicator
- cp_async_fenc empty
- MACA template stub
- arrive-gvmcnt-bsmcnt
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: predicator-ten-params-and-forms
  kind: code
  section: 10 参 predicator 与谓词形式
  scope:
    platforms:
    - c500
  evidence:
  - raw-predicator
  - cute-pred-a-b
  - cute-pred-bool
  locator: metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L62-L90; vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L80-L92; vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L174-L190
  note: raw 页给出 __builtin_mxc_ldg_b128_bsm_predicator 的 10 个参数（注释名）：dst（BSM 目标地址）、src（Global 源地址）、offset、cache_op、evict_op、volatile、bypass、pred_val、pred_limit、pred_cmp；示例（raw:78-89）传 offset=0、cache=true、evict=true、volatile=false、bypass=true、pred_val=ldg_k+stage*kTileK、pred_limit=k_head、pred_cmp=MACA_ICMP_SLT。模板 tmp_cute_ori.cuh:80-84 对 A 用 (row_a, M, MACA_ICMP_SLT)，:86-91 对 B 用 (b_offs_n < col_limit, 1, MACA_ICMP_EQ)；:174-180 用 (ldg_k < k_head) && (row_a < M) 的布尔表达式配合 limit=1、MACA_ICMP_EQ，:185-189 又用 (ldg_k, k_head, MACA_ICMP_SLT)。因此源模板确实同时使用“整数比较 + limit”和“布尔谓词 + limit=1 + EQ”两种形式；参数语义与谓词枚举值来自 raw 页注释/模板用法，未在 SDK 头文件核实，也未编译。
- id: cp-async-fenc-empty-macro
  kind: code
  section: cp_async_fenc 空宏与 raw 表误读
  scope:
    platforms:
    - c500
  evidence:
  - testgen-kernel-utils-3-15
  - testgen-kernel-utils
  - vllm-kernel-utils
  - raw-lds-sts
  - raw-fence-table
  - cute-arrive-macros
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/kernel_utils.h#L3-L15; metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L271-L283; metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L306-L311; vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L63-L77; vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/kernel_utils.h#L1-L23
  note: 模板 kernel_utils.h:3 把 cp_async_fenc() 定义为 asm(";--------------")，是空 asm 占位；:5-13 的 LDS/STS 宏只是在这个占位前后做 reinterpret_cast 赋值；tmp_cute_ori.cuh:71-75 的 LDS_OFS 同样用 asm(";--------------") 包裹赋值。raw:271-283 抄的 LDS/STS 宏与模板一致，但 raw:306-311 的对应表把 cp_async_fenc() 解释为对应 fence.proxy.async、声称“确保内存顺序”——与模板中空 asm 定义矛盾；在这两个模板里它不能当作 memory fence，也不能证明异步代理顺序。两套模板目录的 ptx.h 与 kernel_utils.h 内容一致（同一份文件），未编译。
- id: arrive-counters-and-template-macros
  kind: code
  section: arrive 计数编码与模板宏
  scope:
    platforms:
    - c500
  evidence:
  - testgen-kernel-utils-3-15
  - testgen-kernel-utils
  - cute-arrive-macros
  - raw-arrive
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/kernel_utils.h#L15-L15; vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L63-L77; metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L137-L142
  note: kernel_utils.h:15 只定义 arrive_gvmcnt(count) = __builtin_mxc_arrive(64 + count)；tmp_cute_ori.cuh:63-64 同时定义 arrive_gvmcnt(count) = __builtin_mxc_arrive(64 + count) 与 arrive_bsmcnt(count) = __builtin_mxc_arrive(4096 + 128 * count)；:66-69 ARRIVE_GVM_BSM_BARRIER(gvmcnt,bsmcnt) 连续调 arrive_gvmcnt、arrive_bsmcnt、__builtin_mxc_barrier_inst()；:76-77 MMA_STAGE_MNKx2 调用 __builtin_mxc_mma_16x16x16bf16(a[m][k][i], b[n][k][i], accum[m][n])，操作数顺序为 a,b,accum；而 kernel_utils.h:22-23 MMA_STAGE_MNK 用 (b[stage][n][k], a[stage][m][k], accum[m][n]) 的 b,a 顺序（与 KB matrix-compute 记录的手写模板操作数顺序冲突一致，未在目标上验证）。kernel_utils.h:17-20 的 CVT_F32X2_TO_BF16X2 是软件舍入 + __builtin_mxc_byte_perm(0x03020706)。raw:137-142 记录 arrive_gvmcnt 宏定义与 count 示例公式。未编译。
- id: raw-example2-not-canonical
  kind: doc
  section: raw Example 2 与伪代码告警
  scope:
    platforms:
    - c500
  evidence:
  - raw-example2
  - raw-sync-table
  locator: metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L400-L431; metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L150-L176
  note: raw:400-431 的“异步数据加载 + 双缓冲”示例：400-412 预加载 kStages 个 stage；主循环内 :417 调 __syncthreadshared()，:420 把下一 tile 用 __builtin_mxc_ldg_b128_bsm 写到同一个 bsm_ldgA + stage*kSizeA（参数列表含 "..." 省略），:423 才做 MMA_STAGE_MNK 当前 tile，:426-427 才 arrive_gvmcnt(...) + barrier，:429 a_ptr += kTileK。问题：同一 stage 槽位在计算当前 tile 前被下一 tile 覆盖、等待放在 compute 之后，且 :420 省略参数，片段不是完整可执行代码；另外 raw:150-153 与 :176 使用/映射 __syncthreadshared() 到 __syncthreads()，与模板和其他页使用的 __syncthreads 名称不同。不能把 Example 2 当作规范多阶段流水线；需要重写同步顺序并验证。
- id: ptx-sync-stub-and-tmp-ori-double-buffer
  kind: code
  section: ptx.h 同步 stub 与 tmp_ori 双缓冲
  scope:
    platforms:
    - c500
  evidence:
  - testgen-ptx
  - vllm-ptx
  - testgen-kernel-utils
  - vllm-kernel-utils
  - testgen-tmp-ori-mainloop
  - testgen-tmp-ori-safeload
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/ptx.h#L1-L45; gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/tmp_ori.cuh#L201-L249; gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/tmp_ori.cuh#L100-L134; vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/ptx.h#L1-L45; gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/kernel_utils.h#L1-L23; vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/kernel_utils.h#L1-L23
  note: ptx.h（testgen 与 vllm_e2e 两处内容一致）:11 把 __cvta_generic_to_shared(ptr) 退化为 ptr；:17-27 把 CP_ASYNC_CG/CP_ASYNC_CA 重写为同步 int4 赋值 *d = *s（注释称“同步拷贝”）；:29-32 CP_ASYNC_COMMIT_GROUP/CP_ASYNC_WAIT_GROUP(N)/CP_ASYNC_WAIT_ALL 均为空宏；:42-45 LDMATRIX_X1/X2/X4 与 HMMA16816 仍是原 PTX asm（需硬件支持才可用）。tmp_ori.cuh:100-134 的 load_global_a_safe_bf16/load_global_b_safe_bf16 是显式边界检查的标量/int4 同步写 shared；主循环 :201-249 在 prologue（:206-207）与主循环（:222-223）调用它们，其间 CP_ASYNC_COMMIT_GROUP/CP_ASYNC_WAIT_GROUP(0) 是空宏（:209-210、225、247），仅靠 __syncthreads()（:212、248）同步。因此该“双缓冲”模板没有硬件异步传输，只是结构占位；不能据此推断 MACA 异步拷贝生效或性能。真实 MACA 异步路径见公开卡 [async-copy-maca](async-copy-maca.md)。
- id: scope-and-evidence-boundary
  kind: doc
  section: 证据边界与未决问题
  scope:
    platforms:
    - c500
  evidence:
  - raw-predicator
  - testgen-ptx
  - cute-pred-bool
  - evidence-manifest
  locator: metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L62-L90; gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/ptx.h#L1-L45; vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L174-L190; sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
  note: 本卡只绑定本地源仓的 raw Markdown 与手写/测试模板源码；没有 SDK builtin 头文件、编译日志或设备运行。未决项：(1) predicator 各参数（cache_op/evict_op/volatile/bypass）的准确语义需回查 SDK 头文件；(2) MACA_ICMP_* 枚举值与其他比较操作未在本卡范围；(3) raw 的 __syncthreadshared/__syncthreads 拼写与实际编译器接受的 intrinsic 需核对；(4) 模板双缓冲/同步 stub 未编译，不能证明可运行或等价异步；(5) 芯片范围：模板与 raw 未标注具体 C5xx 型号，本卡按 C500 上下文记录，C550/C600U 未验证。
---
# MACA 异步拷贝 predicator 与模板占位证据：10 参语义、cp_async_fenc 空宏与同步 stub 告警

**直接结论：raw 页 10 参 predicator 示例与 gemm 模板中的 `cp_async_fenc` 空宏、同步 int4 stub 和空 wait 宏说明这些模板/片段不能当作 MACA 硬件异步拷贝已生效的证据；实现或评估异步拷贝先看公开卡 [async-copy-maca](async-copy-maca.md)，模板仅在确认宏展开与编译器支持后参考。**

本卡是公开卡 [async-copy-maca](async-copy-maca.md) 的补充：主卡保留公开来源的 `_vmov_cp_async`/mcoplib/SDK 路径；本卡记录本地源仓 `metax_kernelopt_wiki/raw/maca_vs_a100_mma.md` 与 gemm 模板中的 predicator、占位宏和同步 stub 证据，全部是静态源码/文档，未编译未运行。

## 10 参 predicator 与谓词形式

raw 页 `:62-73` 列出 `__builtin_mxc_ldg_b128_bsm_predicator` 的 10 个参数（按注释名）：

`dst, src, offset, cache_op, evict_op, volatile, bypass, pred_val, pred_limit, pred_cmp`

示例（`raw:78-89`）传 `offset=0`、`cache_op=true`、`evict_op=true`、`volatile=false`、`bypass=true`、`pred_val=ldg_k+stage*kTileK`、`pred_limit=k_head`、`pred_cmp=MACA_ICMP_SLT`。

手写模板 `tmp_cute_ori.cuh` 出现两类谓词：

| 位置 | 形式 | 谓词参数 |
|---|---|---|
| `tmp_cute_ori.cuh:80-84`（A 加载） | 整数比较 | `row_a[stage][i]`、`M`、`MACA_ICMP_SLT` |
| `:86-91`（B 加载） | 布尔表达式 | `(b_offs_n < col_limit)`、`1`、`MACA_ICMP_EQ` |
| `:174-180`（A 最后 tile） | 布尔表达式 && mask | `(ldg_k < k_head) && (row_a < M)`、`1`、`MACA_ICMP_EQ` |
| `:185-189`（B 最后 tile） | 整数比较 | `ldg_k`、`k_head`、`MACA_ICMP_SLT` |

也就是说模板同时使用“整数比较 + limit”与“布尔结果 + limit=1 + MACA_ICMP_EQ”两种形式。参数语义和枚举值目前只有 raw 注释与模板用法，未回查 SDK builtin 头文件，未编译。

## cp_async_fenc 空宏与 raw 表误读

模板 `kernel_utils.h:3`（testgen 与 vllm_e2e 两份相同）定义：

`#define cp_async_fenc() asm(";--------------");`

它只是一个空 asm 占位符。`:5-13` 的 LDS/STS 宏在 `reinterpret_cast` 赋值前后各调一次 `cp_async_fenc()`；`tmp_cute_ori.cuh:71-75` 的 `LDS_OFS` 也在赋值前后插 `asm(";--------------")`。

raw 页 `:271-283` 抄的 LDS/STS 与模板一致，但 `:306-311` 的对应表把 `cp_async_fenc()` 写成对应 `fence.proxy.async`、作用是“确保内存顺序”。**这两份模板中它并不是 fence**：空 asm 占位不提供任何内存屏障语义。引用时不要用 raw 表来论证模板具备异步代理 fence。

## arrive 计数编码与模板宏

- `kernel_utils.h:15`：`arrive_gvmcnt(count)` → `__builtin_mxc_arrive(64 + count)`（注意这里没有 `arrive_bsmcnt`）。
- `tmp_cute_ori.cuh:63-64`：`arrive_gvmcnt(count)` → `__builtin_mxc_arrive(64 + count)`；`arrive_bsmcnt(count)` → `__builtin_mxc_arrive(4096 + 128 * count)`。
- `tmp_cute_ori.cuh:66-69`：`ARRIVE_GVM_BSM_BARRIER(gvmcnt,bsmcnt)` 依次调 `arrive_gvmcnt(gvmcnt)`、`arrive_bsmcnt(bsmcnt)`、`__builtin_mxc_barrier_inst()`。
- `tmp_cute_ori.cuh:76-77`：`MMA_STAGE_MNKx2` 调 `__builtin_mxc_mma_16x16x16bf16(a[m][k][i], b[n][k][i], accum[m][n])`（a,b,accum 顺序）；`kernel_utils.h:22-23` 的 `MMA_STAGE_MNK` 则是 `(b[stage][n][k], a[stage][m][k], accum[m][n])`（b,a,accum 顺序），与 KB `matrix-compute` 卡记录的模板操作数顺序冲突同源，未在设备验证。
- `kernel_utils.h:17-20`：`CVT_F32X2_TO_BF16X2` 用软件舍入（`(((x >> 16) & 1) + x + 0x7fff)`）再 `__builtin_mxc_byte_perm(..., 0x03020706)`。
- raw `:137-142` 记录 `arrive_gvmcnt(count) = __builtin_mxc_arrive(64 + count)` 及示例计数 `(kStages-1)*(kLdgNumA+kLdgNumB)+kStages*kLdgScaleBNum`。

以上宏都只来自静态模板/文档，未编译。

## raw Example 2 与伪代码告警

raw `:400-431` 的“异步数据加载 + 双缓冲”示例：

1. `:405-412` 预加载 `kStages` 个 stage；
2. 主循环中 `:417` 调 `__syncthreadshared()`；
3. `:420` 用 `__builtin_mxc_ldg_b128_bsm` 把下一 tile 加载到 `bsm_ldgA + stage * kSizeA`（同一 stage 槽位），且实参列表带 `...` 省略；
4. `:423` 做当前 tile 的 `MMA_STAGE_MNK`；
5. `:426-427` 才 `arrive_gvmcnt((kStages-1)*kLdgNum)` + `__builtin_mxc_barrier_inst()`；
6. `:429` `a_ptr += kTileK`。

该顺序把下一 tile 写入与当前 compute 相同的 stage 槽位，等待又放在 compute 之后，且省略了关键参数，不能当作可运行或规范的 double-buffer pipeline。另外 raw `:150-153` 使用 `__syncthreadshared()`，`:176` 对应表又把它等同于 `__syncthreads()`；实际编译器接受的 intrinsic 名称需核对。

## ptx.h 同步 stub 与 tmp_ori 双缓冲

`ptx.h`（testgen 与 vllm_e2e 两处内容相同）：

- `:11` `#define __cvta_generic_to_shared(ptr) (ptr)`：退化为普通指针；
- `:17-27` `CP_ASYNC_CG` / `CP_ASYNC_CA` 实现为 `do { int4* d = (int4*)dst; const int4* s = (const int4*)src; *d = *s; } while(0)`，即**同步 int4 赋值**；
- `:29-32` `CP_ASYNC_COMMIT_GROUP()`、`CP_ASYNC_WAIT_GROUP(N)`、`CP_ASYNC_WAIT_ALL()` 全是空宏；
- `:42-45` `LDMATRIX_X1/X2/X4` 与 `HMMA16816` 仍是原 PTX asm 字符串（需硬件支持才可用）。

`tmp_ori.cuh:100-134` 的 `load_global_a_safe_bf16`/`load_global_b_safe_bf16` 是带边界判断的同步标量/int4 写 shared；主循环 `:201-249` 在 prologue（`:206-207`）和主循环（`:222-223`）调用它们，`CP_ASYNC_COMMIT_GROUP`/`CP_ASYNC_WAIT_GROUP(0)`（`:209-210`、`:225`、`:247`）都是空宏，同步只靠 `__syncthreads()`（`:212`、`:248`）。因此模板所谓双缓冲没有硬件异步传输，只是结构占位，不能据此推断 MACA 异步拷贝生效或性能。

## 证据边界与未决问题

- 本卡仅绑定本地源仓 raw Markdown 与模板源码，没有 SDK builtin 头文件、编译产物或设备运行。
- 未决问题：predicator 参数 `cache_op/evict_op/volatile/bypass` 的准确语义、`MACA_ICMP_*` 枚举全集、`__syncthreadshared`/`__syncthreads` 的真实 intrinsic 名称、模板同步 stub 能否编译运行，以及这些模板对应的具体 C5xx 型号，均需回查 SDK/编译器。本卡按 C500 上下文记录，C550/C600U 未验证。
- 真实 MACA 异步路径与消费者证据见公开卡 [async-copy-maca](async-copy-maca.md)；相关公开卡还有 [double-buffering](double-buffering.md)、[software-pipeline](software-pipeline.md)。
