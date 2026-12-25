---
type: Guide
title: mcTlass arch MMA 操作数顺序的源仓模板补充证据（A-first 与 B-first 并存，仍未裁决）
description: 记录源仓手写 MACA GEMM 模板（64_64_64、vllm_e2e warp/CuTe）按 (a,b,accum) 调 __builtin_mxc_mma_16x16x16bf16，而 raw/wiki 文档与 legacy kernel_utils.h 宏写 (b,a,accum) 的证据冲突（A-first 与 B-first 并存）；只列证据，不裁决顺序，需数值测试确认。
tags:
- task.lookup
- task.validation
- task.implementation
- topic.operators
- topic.compilation
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: raw-a100-order
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L18-L33
  role: reference
- key: quickref-signature
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_kernelopt_wiki/raw/GEMM_Builtin_Quick_Reference.md#L6-L16
  role: reference
- key: wiki-builtins-example
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/maca-builtins.md#L140-L168
  role: reference
- key: t64-mma-hook
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/tmp_ori.cuh#L88-L94
  role: implementation
- key: t64-mma-call
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/tmp_ori.cuh#L226-L246
  role: implementation
- key: t64-use-loads
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/tmp_use.cuh#L201-L210
  role: implementation
- key: vllm-cute-macro
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L76-L77
  role: implementation
- key: vllm-cute-loads
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L207-L214
  role: implementation
- key: vllm-warp-mma
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_use.cuh#L19-L43
  role: implementation
- key: legacy-kernel-utils-64
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/kernel_utils.h#L22-L23
  role: implementation
- key: legacy-kernel-utils-vllm
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/kernel_utils.h#L22-L23
  role: implementation
aliases:
- mctlass-mma-operand-order-source-evidence
- mctlass MMA operand order templates
- __builtin_mxc_mma_16x16x16bf16 b-first a-first
- 64_64_64 MMA 参数顺序
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: doc-b-first-evidence
  kind: doc
  section: 文档侧的 B-first 记录与签名歧义
  scope:
    platforms:
    - c500
  evidence:
  - raw-a100-order
  - quickref-signature
  - wiki-builtins-example
  - legacy-kernel-utils-64
  - legacy-kernel-utils-vllm
  locator: metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L18-L33
  note: raw/wiki 文档与两份 legacy kernel_utils.h 宏写 __builtin_mxc_mma_16x16x16bf16(b, a, accum)（B-first）；Quick Reference 只列 (v4f16 a, v4f16 b, v4f32 c) 的参数名（A-first），文档/签名本身不足以裁决语义顺序。
- id: template-a-first-evidence
  kind: code
  section: 源仓手写模板的 A-first 调用证据
  scope:
    platforms:
    - c500
  evidence:
  - t64-mma-hook
  - t64-mma-call
  - t64-use-loads
  - vllm-cute-macro
  - vllm-cute-loads
  - vllm-warp-mma
  - legacy-kernel-utils-64
  - legacy-kernel-utils-vllm
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/tmp_ori.cuh#L226-L246
  note: 64_64_64 与 vllm_e2e warp/CuTe 手写模板以 (A_frag, B_frag, C) 顺序调用 __builtin_mxc_mma_16x16x16bf16(a, b, c)，片段分别来自 s_a/s_b 或 smem_A/smem_B；legacy B-first 宏在当前模板内未发现调用点。
- id: unresolved-and-verification
  kind: doc
  section: 未裁决边界与最小验证建议
  scope:
    platforms:
    - c500
  evidence:
  - raw-a100-order
  - quickref-signature
  - t64-mma-call
  - vllm-cute-macro
  - vllm-warp-mma
  locator: metax_kernelopt_wiki/raw/maca_vs_a100_mma.md#L18-L33; metax_kernelopt_wiki/raw/GEMM_Builtin_Quick_Reference.md#L6-L16; gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/inc/tmp_ori.cuh#L226-L246; vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L76-L77; vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_use.cuh#L19-L43
  note: 证据维持未裁决：模板侧 A-first，文档/legacy 宏侧 B-first，两侧均无可靠数值测试；最小验证需用非对称 A/B 单步 16x16x16 kernel 对 A*B^T 与 B*A^T 逐元素比对。
---
# mcTlass arch MMA 操作数顺序的源仓模板补充证据

> 本卡只记录源仓手写模板与文档中关于 `__builtin_mxc_mma_16x16x16bf16` 操作数顺序的证据，不改变 [mctlass-arch-mma](../apis/mctlass-arch-mma.md) 的既有结论（header 站点互相矛盾，需数值测试），也不新增 mcTlass API 断言。

## 文档侧的 B-first 记录与签名歧义

- `metax_kernelopt_wiki/raw/maca_vs_a100_mma.md:18-33`：
  - 写法：`__builtin_mxc_mma_16x16x16bf16(b, a, accum)`；
  - 参数说明：`b` 是 B 矩阵片段、`a` 是 A 矩阵片段、`accum` 是 float32 累加器；
  - 引用 `kernel_utils.h:23` 的 `MMA_STAGE_MNK` 宏：`accum[m][n] = __builtin_mxc_mma_16x16x16bf16(b[stage][n][k], a[stage][m][k], accum[m][n])`（**B-first**）。
- `metax_kernelopt_wiki/wiki/ref/maca-builtins.md:157-158` 的双缓冲 GEMM 典型代码结构同样写 `(b[stage][n][k], a[stage][m][k], accum[m][n])`。
- 两份 `kernel_utils.h`（`gemm_builtin_testgen/.../64_64_64/inc/kernel_utils.h:22-23` 与 `vllm_e2e/.../template/inc/kernel_utils.h:22-23`）中 `MMA_STAGE_MNK` 宏文本相同，均 **B-first**。
- 对照 `metax_kernelopt_wiki/raw/GEMM_Builtin_Quick_Reference.md:6-16`：只给函数形态 `__builtin_mxc_mma_16x16x16f16/bf16(v4f16 a, v4f16 b, v4f32 c) -> v4f32`（参数名为 a,b,c），与 raw 正文的 `(b,a,accum)` 叙述内部不一致。仅凭文档/签名参数名无法判定 builtin 的真实语义顺序。

## 源仓手写模板的 A-first 调用证据

| 模板/位置 | 调用形态 | 片段来源 |
|---|---|---|
| `64_64_64/inc/tmp_ori.cuh:92-93`（与 `tmp_use.cuh` 字节相同） | `my_mma_sync_bf16(d,a,b,c)` → `__builtin_mxc_mma_16x16x16bf16(a, b, c)` | 调用点 `:243` 传 `(C_frag[i][j], A_frag[i], B_frag[j], C_frag[i][j])`；`:230` A_frag 从 `s_a` 读、`:236` B_frag 从 `s_b` 读 |
| `64_64_64/inc/tmp_use.cuh:201-210` | 加载函数写 `s_a` 来自全局 `A`、`s_b` 来自全局 `B` | `load_global_a_safe_bf16(&s_a..., A...)` / `load_global_b_safe_bf16(&s_b..., B...)` |
| `vllm_e2e/.../inc/tmp_cute_ori.cuh:76-77` | `MMA_STAGE_MNKx2` → `__builtin_mxc_mma_16x16x16bf16(a[m][k][i], b[n][k][i], accum[m][n])` | `:207-214` `LDS_OFS(a[0][k], smem_A[asld[k]], ...)`、`LDS_OFS(b[0][k], smem_B[bsld[k]], ...)` |
| `vllm_e2e/.../inc/tmp_use.cuh:19-21` | `mma_bf16(d,a,b,c)` → `__builtin_mxc_mma_16x16x16bf16(a, b, c)` | `load_A_frag`/`load_B_frag`（`:24-43`）分别从 A/B 片段读；调用点按 `(C_frag, A_frag, B_frag, C_frag)` |

**legacy B-first 宏的调用点**：对 `64_64_64` 与 vllm step2 模板目录做静态检索，`MMA_STAGE_MNK` 只出现在两份 `kernel_utils.h:22` 的定义处，未发现调用点；vllm 模板主路径调用的是不同的宏名 `MMA_STAGE_MNKx2`（A-first）。不要把 `MMA_STAGE_MNK` 宏定义当作模板正在使用的调用证据。

## 未裁决边界与最小验证建议

- **结论维持未裁决**：源仓同时存在 A-first 的手写模板（64_64_64、vllm warp/CuTe）与 B-first 的 raw/wiki 文档和未被当前模板调用的 legacy `kernel_utils.h` 宏；两侧都没有可靠数值测试记录。不要凭头文件、文档或宏名选边，也不要单方面修改一侧。
- **与公开卡的关系**：[mctlass-arch-mma](../apis/mctlass-arch-mma.md) 的 “Operand order is contradictory” 节结论（public/SDK header 内 16x16x16 与 16x8 站点也互相矛盾；需数值测试）保持不变；本卡只增加“源仓手写模板侧同样是混合证据”的事实，不替代 header 证据，也不声称 mcTlass 库调用该 builtin 的正确顺序。若需要 header 级证据、ABI 风险与旧 Wiki 行号映射，跳转 [mctlass-arch-mma](../apis/mctlass-arch-mma.md)。
- **最小验证建议（未执行）**：在目标 C500 上编译一个单步 16x16x16 BF16 MMA kernel，构造非对称唯一值输入（例如让 `A` 只有 `A[0][0]=1`，`B` 只有 `B[1][0]=1`，其余为 0），分别按 `(A,B)` 与 `(B,A)` 两种参数顺序调用 builtin，与 CPU 参考（`A*B^T` 或按实际布局计算）逐元素比较；按 `C=A*B^T` 时前者仅 `C[0][1]=1`，互换后 `B*A^T` 仅 `C[1][0]=1`，非对称输入下两种顺序应产生不同输出。该测试需要目标编译器/device，本卡未运行，也不造 commit、实测或平台支持。

## 证据与边界

- 来源文件与行段均登记于 `sources/evidence/agent4kernel-gemm/manifest.tsv`：`metax_kernelopt_wiki/raw/{maca_vs_a100_mma.md,GEMM_Builtin_Quick_Reference.md}`、`metax_kernelopt_wiki/wiki/ref/maca-builtins.md`、`gemm_kernel_optimize_assistant/.../64_64_64/inc/{tmp_ori.cuh,tmp_use.cuh,kernel_utils.h}`、`vllm_e2e/.../template/inc/{tmp_cute_ori.cuh,tmp_use.cuh,kernel_utils.h}`。
- 不复制源码正文或大表，只记录定位、调用形态与片段来源。
- 未编译/运行任何模板或 MMA 指令；不声明 mcTlass API、精度或性能；本卡不改变原卡既有的技术结论。

## 相关卡与参考

- [mctlass-arch-mma](../apis/mctlass-arch-mma.md)
- [operator-template-maca-builtin-bf16-gemm](../../shared/examples/operator-template-maca-builtin-bf16-gemm.md)
- [64-lane fragment 惯用法（模板卡）](../../shared/examples/operator-template-maca-builtin-bf16-gemm.md)
- [gemm-casegen-ut-contract](../../../inference/vllm/guides/gemm-casegen-ut-contract.md)
- [mctlass-observable-names-in-consumers-and-profilers](mctlass-observable-names-in-consumers-and-profilers.md)
- 辅助说明（非源仓原文、未被 manifest 观测，不作为技术依据）：[sources/evidence/agent4kernel-gemm/README.md](../../../../sources/evidence/agent4kernel-gemm/README.md)
