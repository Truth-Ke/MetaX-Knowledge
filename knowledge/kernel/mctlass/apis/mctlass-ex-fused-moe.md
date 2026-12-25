---
type: API
title: MCTlassEx fused MoE GEMM
description: MCTlassEx fused MoE GEMM（mctlassMoeGemm / FusedMoeGEMM）：SDK 3.8.2.6 frontend_op/闭源 libmctlassEx 契约、INT8/W4A16/BF16 分派与 tile 矛盾、consumer 调用合同；核对 manifest 中 frontend_op 文件与本地 vLLM/SGLang 消费者。
tags:
- task.implementation
- task.lookup
- topic.operators
- topic.quantization
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-21'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-ex-fused-moe.md#L1-L756
  locator: wiki/api/mctlass-ex-fused-moe.md
  role: reference
- key: sdk-maca-3-8-2-6
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md
  role: constraint
- key: repo-mcoplib-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcoplib/README.md#L1-L27
  locator: sources/repos/mcoplib/README.md
  role: reference
- key: doc-mcoplib-moe-w4a16
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-moe-w4a16.md#L1-L28
  locator: sources/docs/mcoplib-moe-w4a16.md
  role: reference
- key: commit-mcoplib-f325795aac1e
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/f325795aac1e.md#L1-L654
  locator: sources/commits/mcoplib/f325795aac1e.md
  role: reference
- key: repo-vllm-metax-python-api-ops
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/vllm-metax/python-api-ops.md#L1-L33
  locator: sources/repos/vllm-metax/python-api-ops.md
  role: reference
- key: repo-vllm-metax-fused-moe-utils
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/vllm-metax/fused-moe-utils.md#L1-L21
  locator: sources/repos/vllm-metax/fused-moe-utils.md
  role: reference
- key: repo-vllm-metax-release-notes
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/vllm-metax/release-notes.md#L1-L46
  locator: sources/repos/vllm-metax/release-notes.md
  role: reference
- key: repo-sglang-mctlass
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/sglang/README.md#L1-L84
  locator: sources/repos/sglang/README.md
  role: reference
- key: repo-mctlass-readme-mx
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mctlass/README_MX.md#L1-L101
  locator: sources/repos/mctlass/README_MX.md
  role: reference
- key: sdk-header-manifest
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/header-manifest.sha256#L1-L653
  locator: sources/sdk/3.8.2.6/header-manifest.sha256
  role: header
- key: pub-mctlass-core
  snapshot: kernel-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/mctlass.h#L1-L209
  locator: include/mctlass/mctlass.h
  role: reference
- key: local-vllm-api-ops
  snapshot: kernel-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/quantization/_python_api_ops.py#L1-L1471
  locator: vllm_metax/model_executor/layers/quantization/_python_api_ops.py
  role: implementation
- key: local-sglang-fused-moe
  snapshot: kernel-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py#L1-L1875
  locator: python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py
  role: implementation
aliases:
- api-mctlass-ex-fused-moe
- fp4
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
constraints:
- 'W4A16: pack_factor=2, group_size>=32 and a power of two, K%32==0, N%2==0. In Python this requires is_blockwise=True and an explicit group_size.'
- 'BF16 MoE: K%8==0, N%4==0 and mul_weight=true (mctlassEx 0.1.1 selector). mul_routed_weight=False is rejected by the C++ selector.'
- 'INT8 MoE: K%16==0 and N%2==0. The selector also keys on M_per_group=ceil(M/num_experts) and exact K values (128/192/256/384/768).'
- Activation/weight/output layout for MoE is TNT (A row-major, B column-major, C row-major); the C++ selector rejects every other layout triple.
- num_tokens_post_padded and expert_ids define the valid computation blocks; -1 expert IDs are only allowed in padding or when filter_expert handling is enabled. filter_expert exists only in the C API descriptor, not in the SDK frontend header.
- Kernel-M selection and kernel execution are separate calls; the execution path re-runs selection from the Arguments, so for the vLLM-MetaX consumer the query result is advisory. In SGLang's Triton runner the queried kernel-M is written into both stage configs before `moe_align_block_size`, so there it is load-bearing for routing metadata.
- 'Consumer reachability (SGLang `5e6ce8f9`): live in the Triton MoE runner (`fused_moe_triton_kernels.py:978-1150`) and its kernel-M query (`triton_utils/fused_moe.py:706-847`). `mctlass_output_supported` (`fused_moe_triton_kernels.py:855-867`) is computed but never read: bias is dropped and non-contiguous or fused-output C is copied via `C.view(...).contiguous()` (or the view raises).'
- 'Python dtype gating is wider than the SDK header: int8xquint4x2 and bf16xbf16 with mul_routed_weight=False pass Python but have no reachable mctlassMoeGemm::operator() branch.'
- 'Consumer reachability (vLLM-MetaX `02de88f4`): W4A8 is dispatched as int8 A x quint4x2 B through FusedMoeGEMM (`fused_moe.py:1003-1044`); the 3.8.2.6 header has no int8+4-bit branch, so header-level reachability is unverified on the consumer wheel.'
- 'Consumer MXFP4: `cutlass_moe_mm_mxfp4_w4a16` passes `is_scale_ue8m0=True`, `is_b_e2m1fp4x2=True`, `group_size=32`, with b_scales `[E,K/32,N]` N-major (`_python_api_ops.py:1277-1407`); the generic dispatch has no `MACA_VLLM_ENABLE_MCTLASS_FUSED_MOE` gate (`fused_moe.py:1062-1076`).'
- 'Consumer BF16: the functional path passes `mul_routed_weight=apply_router_weight_on_input` (usually False) at stage 1 (`fused_moe.py:2324`), which the 0.1.1 header selector would reject; re-verify on the pinned 3.10.1.3 wheel.'
- 'Consumer wheel: `mctlassEx==0.1.1+metax3.10.1.3torch2.13` with `torch==2.13.0+metax3.10.1.3` (`requirements/maca_private.txt:25,9`); the import is suppressed at `_python_api_ops.py:21-32`.'
public_api:
- mctlassMoeGemm / FusedMoeGEMM
claims:
- id: manifest-public-match
  kind: doc
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
    sdk: 3.8.2.6
  evidence:
  - wiki
  - sdk-header-manifest
  - pub-mctlass-core
  locator: sources/sdk/3.8.2.6/header-manifest.sha256
  note: manifest 含 mctlass/frontend_op/mctlass_moe_gemm.h 与 maca_fuse_moe_params.h 等 SDK 文件；public 3d125cdd 无 frontend_op 目录，也没有 maca_fuse_moe_params.h 与 MacaLinearCombinationMoe；SDK 专有 headers 未离线提供，仅能核对 manifest 存在性/哈希。
- id: fused-moe-contract
  kind: code
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
    sdk: 3.8.2.6
  evidence:
  - wiki
  - sdk-maca-3-8-2-6
  - sdk-header-manifest
  locator: wiki/api/mctlass-ex-fused-moe.md#L56-L98
  note: mctlassMoeGemm/FusedMoeGEMM 属 MCTlassEx（非 Base）；C++ frontend_op + 闭源 C API/库；selector 约束 INT8 K/N align、W4A16 K%32/N%2/group、BF16 K%8/N%4/mul_weight；仅 TNT 被接受；W4A16 用 float 累加与 ElementAccumulator int32_t 声明不同。
- id: fused-moe-consumers
  kind: code
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - local-vllm-api-ops
  - local-sglang-fused-moe
  - wiki
  locator: vllm_metax/model_executor/layers/quantization/_python_api_ops.py#L20-L35 (2b99eff7)
  note: 本地核对 vLLM-MetaX 2b99eff7 _python_api_ops.py：20-35 导入并构造 FusedMoeGEMM，36+ 封装 get_kernel_m/W4A8/W4A16/BF16，filter_expert 默认 True；SGLang dab23465 fused_moe_triton_kernels.py:58-63,979+ 在 ENABLE_MCTLASS_FUSED_MOE_PYTHON_API 下调用。未运行数值/性能。
---
# MCTlassEx fused MoE GEMM

> **文档版本范围**：SDK 3.8.2.6 / `mctlassEx 0.1.1` wheel 与闭源 `libmctlassEx.so` 的固定旧 Wiki 记录（2026-11-30）；public 2.20.2（3d125cdd）缺少 `frontend_op/mctlass_moe_gemm.h` 及相关 Maca MoE 头文件。本地消费者核对 vLLM-MetaX `2b99eff7` 与 SGLang `dab23465`；旧 Wiki 的 vLLM `02de88f4`/SGLang `5e6ce8f9` 未本地复核。二进制实例化不能直接外推到 vLLM `0.1.1+metax3.10.1.3torch2.13` wheel；C550 family-inherited，C600 未测。路径缩写：`F/` = SDK `include/mctlass/frontend_op/`，`PY/` = wheel `mctlassEx/`。

## 调用契约速查

| 符号 / 入口 | 参数 / 形状 | 返回与限制 | 出处 |
|---|---|---|---|
| Python `mctlassEx.FusedMoeGEMM`（`get_kernel_m` / `__call__`） | `get_kernel_m(A,B,C,num_experts,batch_size,N,K,num_valid_tokens,topk,group_size?,mul_weight)`；`__call__` 最终调用 C API `mctlass_fuse_moe_gemm_basic(A,B,C,scale_a,scale_b,bias,topk_weights,token_ids,expert_ids,num_tokens_post_padded,num_experts,batch_size,N,K,num_valid_tokens,EM,topk,mul_routed_weight,group_size,filter_expert,zp_b)`，无 stream 参数；dtype 门接受 `int8 × {int8,quint4x2} × bf16`、`bf16 × bf16 × bf16`、`bf16 × quint4x2 × bf16`；C API/header selector 仅 TNT（Python 不检查 stride） | 未匹配 dtype 返回 `None`（无 else）；`get_kernel_m` 返回 `kernel_size` 并丢弃除 NOT_SUPPORTED 外的 `Status`；query 与 execution 各跑一次 selector，`mul_weight` 默认 false 与调用 `mul_routed_weight` 可不同；blockwise 缺 `group_size` 的 `raise "..."` 会抛 `TypeError` 而非配置错误；`self.config` 每次 `_update_config` 重置；无 fake/custom-op 注册 | 旧 Wiki L56-L155、L652-L672（`FusedMoeGEMM.py`、`mctlassEx.h`） |
| C++ `mctlassMoeGemm<ElementA,LayoutA,ElementB,LayoutB,ElementC,LayoutC,ElementCompute,ArchTag=Sm80>` | `Arguments.problem_size` 为 `BatchedGemmCoord`（`batch()`=专家数）；`epilogueParams{scale_a,scale_b,moe_weights}`；`moeParams{token_ids,expert_ids,num_tokens_post_padded_ptr,EM,topk,mul_weight}`，W4A16 额外 `pack_factor,group_size,scale_b_quant,zp_b`；`ElementAccumulator` typedef 为 `int32_t`，但 `run_w4a16` 实际用 float 累加；`operator()` 按 `bf16×uint8`→`run_w4a16`、`int8×int8`→`run_w8a8`、`bf16×bf16`→`run_bf16` 分派 | `operator()` 返回 `Status`，selector miss 返回 `kErrorNotSupported`，selector miss 或未匹配 dtype 均返回 `kErrorNotSupported`；`can_implement` 与 `get_extra_workspace_size` 在 header 中恒 success/0；无 split-K、SBO 不在此 API；public 2.20.2 无此头文件 | 旧 Wiki L156-L329、L405-L506（`F/mctlass_moe_gemm.h:16-33,46,98-207,2830-2862`、`maca_gemm_moe.h:193-254`） |
| `gemm_kernel_mnk` 查询与 selector | 查询跑与执行相同的 selector：INT8 要求 `K%16==0 && N%2==0`，并将 `M_per_group=ceil(M/num_experts)` 与 `group`、`K`（128/192/256/384/768 等）映射到 16/64/128 系列；W4A16 要求 `K%32==0 && N%2==0`、`pack_factor==2`、`group_size>=32 && is_log2(group_size)`，仅两 kernel；BF16 要求 `K%8==0 && N%4==0 && mul_weight`，仅 `128x128x64` kernel；仅 TNT layout 接受 | `gemm_kernel_mnk` 返回 `Status` 并写 `kernel_size`（NOT_SUPPORTED 之外不细报）；查询不接收 `filter_expert`；枚举里的 `32X128X256`/`32X128X128`/`128X128X128_64` 不被 INT8 selector 返回；`run_w8a8` 的 6 字段 `moeParams` 忽略 `pack_factor/group_size/scale_b_quant/zp_b` | 旧 Wiki L193-L261、L262-L329（`F/mctlass_moe_gemm.h:273-429,431-564`） |
| 闭源 `libmctlassEx.so` 与消费者约束 | 二进制包含比 header 更大的 kernel 集合（含 `int4b_t` B 家族），MoE epilogue 为带 `ScaleBiasKind 111` 与 `MUL_WEIGHTS` 的 7 参数形式（header 为 5 参数、无 `ScaleBiasKind`）；`filter_expert` 仅 Python/C API descriptor；`MacaBaseMoe::get_grid_shape` 把 M tiles 分到 z 维、`batch=num_experts`、无 K split、workspace=0，错误 `EM` 改变 grid | header 不是闭源库的精确源码；`filter_expert` 在 header 无字段；vLLM `2b99eff7` 与 SGLang `dab23465` 本地实现有额外 wrapper（`mctlass_output_supported` 计算但未使用、bias 丢弃/非连续 C 复制等）；旧 Wiki pin `02de88f4`/`5e6ce8f9` 为远端记录；无数值运行/性能数据 | 旧 Wiki L330-L404、L507-L697；本地 `_python_api_ops.py`（2b99eff7）、`fused_moe_triton_kernels.py`（dab23465） |

## 核心结论

- 两套 API 面属于同一 MCTlassEx 特性家族而非 mcTlass Base：C++ `mctlassMoeGemm`（`frontend_op/mctlass_moe_gemm.h`）与 Python `mctlassEx.FusedMoeGEMM`；Python wrapper 通过闭源 C API `mctlassExFuseMoeGemmBasic/GetBlocksizeM` 调用 `libmctlassEx.so`。
- public 3d125cdd 不含 `frontend_op/mctlass_moe_gemm.h`、`maca_fuse_moe_params.h`、`maca_gemm_moe.h` 或 `MacaLinearCombinationMoe`；固定 manifest 含 `mctlass/frontend_op/mctlass_moe_gemm.h` 等条目，但专有 SDK headers 未离线提供。
- 头文件契约含 8 个模板参数（ArchTag_=Sm80，多标签不是芯片）、`ElementAccumulator=int32_t`（但 W4A16 run 用 float 累加）、8-layout 枚举仅 TNT 被下游接受；selector 分别要求 INT8 K/N align、W4A16 K%32/N%2/pack/group、BF16 K%8/N%4/mul_weight。
- 旧 Wiki 记录 kernel tile geometry 与 header 声明存在矛盾，且 C API 层/预编译库的实际实例化大于公开头文件可读部分；闭源符号表与反汇编是 binary 证据，不能视为完整源码契约。
- 本地消费者核对：vLLM-MetaX `2b99eff7` 的 `_python_api_ops.py` 导入 `FusedMoeGEMM` 并封装 `get_kernel_m`、filter_expert、fake impl 与 custom op（含 W4A8/W4A16/W8A8 FP8/BF16 调用）；SGLang `dab23465` `fused_moe_triton_kernels.py:58-63` 在 `ENABLE_MCTLASS_FUSED_MOE_PYTHON_API` 下创建 `FusedMoeGEMM` 并在 979+ 调用。

## 适用条件与反例

- 不要把 `ctx` 中 public mcTlass Base 头文件/行号当 MCTlassEx 实现来源；该家族依赖 SDK-only frontend_op 与闭源 libmctlassEx.so，public 无这些文件。
- 仅 TNT layout 被下游 `gemm_kernel_selector` 接受；INT8/W4A16/BF16 的 K/N/group/pack 对齐条件不同，错配可能返回 unsupported 或落入不同 kernel，不能只按 Python dtype 判断。
- `filter_expert` 语义属于 vLLM-MetaX consumer wrapper：filter_expert=True 处理有效块中 -1 expert ID，False 时参与计算的 expert ID 必须非负否则 kernel 可能崩溃；`-1` tail block 位于 num_tokens_post_padded 之后无需过滤（consumer 文档与本地 2b99eff7 均核对）。
- C550 family-inherited 无测试；C600/xcore1500 编译但未测；无 C500 数值运行或性能数据，不给 preferred。

## 契约与变体核对

- 本卡无 contracts/variants 条目；接口/版本范围见核心结论与证据边界，历史行级引用见下方固定旧 Wiki 技术参考。

## 证据与验证边界

- 固定 manifest 与旧 Wiki `wiki/api/mctlass-ex-fused-moe.md` 记录 SDK 3.8.2.6 frontend_op 头文件、mctlassEx 0.1.1 wheel 与 libmctlassEx.so 符号表的 2026-11-30 核对；本仓不能离线读取 SDK-only headers 或闭源库。
- 本地 vLLM-MetaX `2b99eff7` `_python_api_ops.py` 已通过 git show 核对 import（20-35）、W4A8/W4A16/W8A8/BF16 封装与 `filter_expert` 默认 True；SGLang `dab23465` `fused_moe_triton_kernels.py` 58-63/979+ 已核对。
- 未执行数值测试或性能；旧 Wiki 无 recorded runtime 数值结果。
- 路径约定：文中 `SDK-3.8.2.6/...` 指旧 Wiki 记录的本机 MACA SDK 3.8.2.6 树（专有 headers/binaries 未随仓分发；文件存在性/哈希以固定 header manifest 为准）；`public-mcTlass-3d125cdd/...` 指本地 public mcTlass 3d125cdd；`old-source:` 指本仓本地不可用的旧来源路径；这些不等同于当前设备 MACA 3.10.1.11。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-ex-fused-moe.md#L1-L756)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：SDK 3.8.2.6 frontend_op headers、mctlassEx Python wheel 与 libmctlassEx.so 未随仓分发；tile geometry/selector 行级结论只来自旧 Wiki 与 manifest hash；闭源库实际实例化与 C API 行为无法离线验证；旧 Wiki 记录 header 与 kernel tile 存在矛盾，未消解；未做 C500/C550 数值或性能验证；C600 未测；consumer 证据仅 vLLM 2b99eff7 与 SGLang dab23465，旧 pin 02de88f4/5e6ce8f9 未本地复核。


## 详细技术参考（固定旧 Wiki 摘要与定位）

以下为固定旧 Wiki 对 SDK 3.8.2.6 / mctlassEx 0.1.1 与闭源 libmctlassEx.so 的记录摘要；SDK headers 与二进制未随仓分发，本任务未离线重读或运行。

- **Selector 精确条件**：INT8 `gemm_i8_tnt_kernel_selector` 要求 `K%16==0 && N%2==0`，并按 `M_per_group`、`group`、`K` 选 16/64/128 系列（`K` 含 128/192/256/384/768 分支；枚举中的 `32X128X256`/`32X128X128`/`128X128X128_64` 不会被 selector 返回）；W4A16 要求 `K%32==0 && N%2==0`、`pack_factor==2`、`group_size>=32 && is_log2(group_size)`，只有 16x128x128 与 128x128x128 两 kernel；BF16 要求 `K%8==0 && N%4==0 && mul_weight`，只有 128x128x64 kernel。见旧 Wiki `:207-261`。
- **执行分支与参数**：`operator()` 先 selector 再 `if constexpr` 分派 bf16×uint8→`run_w4a16`、int8×int8→`run_w8a8`、bf16×bf16→`run_bf16`；`run_w8a8` 有 12 个分支（两只未选中）+ else 错误；`run_w4a16` 两分支；`run_bf16` 仅一带 `mul_weight` 的 kernel，`mul_weight=false` 的字符串 assert 恒真且 selector 已先拒绝；`run_w8a8` 的 6 参数 `moeParams` 忽略 `pack_factor/group_size/scale_b_quant/zp_b`。见 `:262-329`。
- **头文件与闭源库矛盾**：旧 Wiki 记录 shipped binary 的 MoE kernel 使用 `int4b_t` B 家族而 header `operator()` 拒绝；binary 的 `MacaLinearCombinationMoe` 是带 `ScaleBiasKind 111` 与 `MUL_WEIGHTS` 的 7 参数形式，shipped header 只有 5 参数、无 `ScaleBiasKind`；应以二进制符号/运行时核对，不能把 header 当唯一真源。见 `:330-382`。
- **Grid/split、filter_expert 与参数**：`MacaBaseMoe::get_grid_shape` 把 M tiles 分到 z 维，`batch=num_experts`，`M/batch` 为每 expert token 数，无 K split、workspace=0，错误 `EM` 会改 grid；`filter_expert` 仅存在于 Python/C API descriptor，shipped `moeParams` 无该字段；`zp_b` 仅 W4A16 10 字段 `MoeParams` 携带；`group_size` 只影响 W4A16 selector，不等于 expert 数；`mul_routed_weight` 是 kernel 实际权重开关，而 query 默认 `mul_weight=False` 可能与执行不一致。见 `:362-404`、`:467-483`。
- **Python/mcoplib 边界**：旧 Wiki 列出 `raise "..."` 非异常类、`_update_config` 每次 reset config、无 fake/custom op、legacy 与 internal wrapper 并存等；mcoplib `39511c53` 的 `moe_fused_w4a16_cuda.cu` target 已在 `f325795` 移除（source-only）；manual 对 `group`、M/N 轴标签与代码有冲突，状态检查在 `ef4153a` 改为 `TORCH_CHECK`。见 `:629-697`。
- **消费者**：旧 Wiki pin vLLM `02de88f4`/SGLang `5e6ce8f9` 记录见 `:507-628`；本地卡片已另核对 vLLM `2b99eff7`/SGLang `dab23465`，二者 pin 不同，不可混写。BF16 serving 核验可看 profiler/device event 是否出现 `mctlass::gemm::kernel::MacaGemmMoe`（旧 Wiki `:629-651`）。


<details>
<summary>旧 Wiki 固定快照完整附录（原 stable 内容；点击展开）</summary>

## 详细技术参考（固定旧 Wiki 快照）

Two API surfaces, one feature family:

- C++ frontend `mctlassMoeGemm` in
  `SDK-3.8.2.6/include/mctlass/frontend_op/mctlass_moe_gemm.h`.
- Python `mctlassEx.FusedMoeGEMM` in
  `SDK-3.8.2.6/wheel/site-packages/mctlassEx/FusedMoeGEMM.py`.

They are **MCTlassEx**, not mcTlass Base. Do not document them as a Base example.
The public snapshot `3d125cdd` contains neither file (nor
`maca_fuse_moe_params.h`, `maca_gemm_moe.h`, or `MacaLinearCombinationMoe`);
the installed SDK is the only readable source and the public README
(`repo-mctlass-readme-mx`) is lineage only.
The Python wrapper does not call `mctlassMoeGemm::operator()` directly: it calls
the closed C API `mctlassExFuseMoeGemmBasic` / `mctlassExFuseMoeGemmGetBlocksizeM`
(`mctlassEx.h:333-354`), whose implementation lives in the 126 MB
`SDK-3.8.2.6/lib/libmctlassEx.so`. The header below is the published contract and
the only readable implementation; the binary instantiates a much larger kernel
set (see "Binary evidence").

## Line-level map

| Symbol | Path:line | Tree | Role |
|---|---|---|---|
| `FusedMoeGEMM` | `SDK-3.8.2.6/wheel/site-packages/mctlassEx/FusedMoeGEMM.py:5` | wheel | class |
| `__init__` | `FusedMoeGEMM.py:7-8` | wheel | creates internal handle wrapper |
| `_update_config` | `FusedMoeGEMM.py:10-19` | wheel | creates `self.config`; defaults `mul_weight=False`, `is_blockwise=False`, `zp_b=None` |
| `check_shape` | `FusedMoeGEMM.py:21-23` | wheel | TODO, always `True` |
| helpers | `FusedMoeGEMM.py:25-36` | wheel | unused `check_device`, `get_gemm_type`, `dtype_to_string` |
| `get_kernel_m` | `FusedMoeGEMM.py:38-48` | wheel | query path; `num_valid_tokens=batch_size*topk` |
| `__call__` | `FusedMoeGEMM.py:50-88` | wheel | dispatch; no return, no `else` |
| group-size block | `FusedMoeGEMM.py:73-78` | wheel | only when `is_blockwise`; `raise "..."` is a `TypeError` |
| dtype gate | `FusedMoeGEMM.py:81-83` | wheel | 3 accepted combinations |
| pybind call | `FusedMoeGEMM.py:84-88` | wheel | 21 positional arguments, no stream |
| `mctlassMoeGemm` | `frontend_op/mctlass_moe_gemm.h:16-33` | SDK | 8 template parameters, `ArchTag_=Sm80` |
| `ElementAccumulator` | `mctlass_moe_gemm.h:46` | SDK | class typedef fixed `int32_t`; W8A8 uses it, W4A16's `run_w4a16` accumulates in float |
| `gemmDataType` / `gemmLayoutType` / `gemmKernel` | `mctlass_moe_gemm.h:49-91` | SDK | dtype, 8-layout, 15-kernel enums |
| `epilogueParams` | `mctlass_moe_gemm.h:98-112` | SDK | `scale_a,scale_b,moe_weights` |
| `moeParams` | `mctlass_moe_gemm.h:114-176` | SDK | token/expert ids, topk, mul flag, pack/group/`scale_b_quant`/`zp_b` |
| `Arguments` | `mctlass_moe_gemm.h:178-207` | SDK | `BatchedGemmCoord` carries `batch()=num_experts` |
| `is_log2` | `mctlass_moe_gemm.h:211-213` | SDK | `(n & (n-1)) == 0`; 0 and 1 are "log2" |
| `get_gemm_compute_type` | `mctlass_moe_gemm.h:215-237` | SDK | bf16+uint8→W4A16; int8/bf16/...; else unsupported |
| `get_gemm_layout_type` | `mctlass_moe_gemm.h:239-271` | SDK | 8 triples; only TNT is accepted downstream |
| i8 TNT selector | `mctlass_moe_gemm.h:273-347` | SDK | K/N align, M_per_group bands, exact-K specials |
| W4A16 selector | `mctlass_moe_gemm.h:349-379` | SDK | K%32, N%2, pack, group, M_per_group |
| BF16 selector | `mctlass_moe_gemm.h:381-401` | SDK | K%8, N%4, mul_weight |
| `gemm_kernel_selector` | `mctlass_moe_gemm.h:403-429` | SDK | TNT only for I8/W4A16/BF16 |
| `get_gemm_kernel_tile` | `mctlass_moe_gemm.h:431-483` | SDK | kernel→tile `GemmCoord` for the query |
| `gemm_kernel_mnk` | `mctlass_moe_gemm.h:545-564` | SDK | public kernel-M query; status only on NOT_SUPPORTED |
| `run_w8a8` | `mctlass_moe_gemm.h:570-2402` | SDK | 12 kernel branches × mul_weight × is_log2(topk) |
| `run_w4a16` | `mctlass_moe_gemm.h:2404-2730` | SDK | 2 kernels × mul_weight × is_log2(topk) |
| `run_bf16` | `mctlass_moe_gemm.h:2732-2828` | SDK | 1 kernel; mul_weight=true only |
| `operator()` | `mctlass_moe_gemm.h:2830-2862` | SDK | selector + compile-time dtype dispatch |
| `MacaGemmMoe` kernel | `gemm/kernel/maca_gemm_moe.h:26-255` | SDK | passes `MoeParams` to MMA and epilogue |
| `MoeParams` | `maca_fuse_moe_params.h:3-131` | SDK | 12 fields incl. `topk_bits`, `group_size_bits`, `moe_weights_ptr`, `output` |
| `MacaGemmMoeAdapter` | `gemm/device/maca_gemm_moe_adapter.h:12-101` | SDK | initialize/run; workspace is dispatched to `MacaBaseMoe` |
| `MacaBaseMoe::get_grid_shape` | `gemm/device/maca_base_moe.h:101-115` | SDK | `grid=(min(grid_m,group_bidx), ceil(N/tileN), ceil(grid_m/grid_x))` |
| `MacaBaseMoe::run` | `gemm/device/maca_base_moe.h:181-187` | SDK | launches `Kernel<BaseKernel><<<grid,block,0,stream>>>` |
| `gemmMoeConfig` | `frontend_op/gemm_config.h:232-317` | SDK | `MacaDefaultGemmMoe` + `MacaGemmMoeAdapter` |
| C API FuseMoe desc | `mctlassEx.h:168-178` | SDK | weights/token/expert/num_tokens/EM/topk/mul/filter attributes |
| C API calls | `mctlassEx.h:333-354` | SDK | `GetBlocksizeM` and `Basic` |
| Python→C ABI | `mctlassExIn.cpython-312-x86_64-linux-gnu.so`, symbols `mctlass_fuse_moe_gemm_basic`, `mctlass_fuse_moe_get_kernel_m_basic` | binary | pybind wrappers; embedded build path `wheel-build-path:library/mcTlassEx/python_ex/src/mctlassEx_python_interface.h` |

## Python dispatch and config

`_update_config` (`:10-19`) creates `self.config` itself (unlike
`ScaledGEMM._update_config`), copies kwargs, then defaults `mul_weight=False`,
`is_blockwise=False`, `zp_b=None`. It does **not** default `group_size` or
`filter_expert`; `group_size` is checked by membership and `filter_expert` uses
`.get("filter_expert", False)` at `:71`.

`get_kernel_m` (`:38-48`):

```python
num_valid_tokens = batch_size * topk
group_size = None
if self.config["is_blockwise"]:
    if "group_size" in self.config:
        group_size = self.config['group_size']
    else:
        raise "group_size must be configured in blockwise mode."
return self._mctlass_op.mctlass_fuse_moe_get_kernel_m_basic(
    A, B, C, num_experts, batch_size, N, K, num_valid_tokens, topk,
    group_size, self.config["mul_weight"])
```

The `raise "string"` statement raises `TypeError: exceptions must derive from
BaseException`, not a useful configuration error. The ABI signature is
`(A, B, C, long num_experts, int batch_size, int N, int K, int num_valid_tokens,
long topk, optional<int> group_size, bool mul_weight) -> int`; the C++ side
returns `kernel_size` from `gemm_kernel_mnk` and drops the `Status` except on
NOT_SUPPORTED.

`__call__` (`:50-88`) computes the same `num_valid_tokens`, calls
`_update_config(**kwargs)` at `:60` (so call-time kwargs override the query
defaults), derives dead `layout_*` strings at `:62-65`, converts dtype names at
`:67-69`, reads `filter_expert` at `:71`, and repeats the blockwise
`group_size` requirement at `:73-78`. The dtype gate is:

```python
if ((type_b == "int8" or type_b == "quint4x2") and type_a == "int8" and type_c == "bfloat16") or\
   (type_a == "bfloat16" and type_b == "bfloat16" and type_c == "bfloat16") or\
   (type_b == "quint4x2" and type_a == "bfloat16" and type_c == "bfloat16"):
```

Accepted: A int8 × B {int8,quint4x2} × C bf16; A bf16 × B bf16 × C bf16; A bf16
× B quint4x2 × C bf16. Everything else returns `None` silently (no `else`, no
return at `:88`). Note that `quint4x2` with A int8 is accepted although the
shipped header's `get_gemm_compute_type` has no int8+4-bit branch and
`operator()` has no int8+uint4b_t branch.

The final call is `mctlass_fuse_moe_gemm_basic(A, B, C, scale_a, scale_b, bias,
topk_weights, token_ids, expert_ids, num_tokens_post_padded, num_experts,
batch_size, N, K, num_valid_tokens, EM, topk, mul_routed_weight, group_size,
filter_expert, zp_b)`. The pybind signature has three `optional<Tensor>` slots
for `scale_a`, `scale_b`, `bias`, an `optional<int>` for `group_size`, and an
`optional<Tensor>` for `zp_b`; there is **no stream parameter**, so the wrapper
uses the library/default stream. `self.config["mul_weight"]` is **not** the value
sent to the GEMM: the call passes the explicit `mul_routed_weight` argument.

## C++ template, Arguments, and device-side parameters

```cpp
template <typename ElementA_, typename LayoutA_,
          typename ElementB_, typename LayoutB_,
          typename ElementC_, typename LayoutC_,
          typename ElementCompute_, typename ArchTag_ = mctlass::arch::Sm80>
class mctlassMoeGemm;
```

`ElementAccumulator` is fixed to `int32_t` (`:46`); `ElementCompute` is a free
template parameter. That typedef is not the W4A16 execution path: `run_w4a16`
instantiates `gemmMoeConfig<..., float, ...>` with
`MacaLinearCombinationMoe<float,2,...>` (`:2404-2520`), so W4A16 accumulates in
float; only W8A8 runs int32. `epilogueParams` holds `scale_a`, `scale_b`, `moe_weights`
(fragment type `ElementCompute`). The nested `moeParams` (`:114-176`) holds
`token_ids`, `expert_ids`, `num_tokens_post_padded_ptr`, `EM`, `topk`,
`mul_weight`, and the W4A16 fields `pack_factor`, `group_size`,
`ElementA const *scale_b_quant`, `ElementB const *zp_b`. Its three constructors
zero the fields not supplied. `Arguments.problem_size` is a
`BatchedGemmCoord`; its `batch()` is the number of experts, so
`M_per_group = ceil(M / num_experts)` below is tokens-per-expert, not the
quantization group size.

The kernel-side `MoeParams` (`maca_fuse_moe_params.h:3-131`) is a different,
layout-compatible carrier. Its constructors compute `topk_bits`
(`while (num >>= 1) topk_bits++`, `:60-64`) and `group_size_bits` (`:95-99`);
it also holds `moe_weights_ptr` and `output`, used only by the fused BF16 path.
`maca_quant_scale_params.h:3-29` is the dense-scale equivalent and is not
included by `mctlass_moe_gemm.h`.

`maca_gemm_moe.h:204-254` is the actual kernel body: it calls the MMA with
`params.moe_params` and receives `num_tokens_post_padded` and `group_idx`
back, then calls the epilogue with `topk_bits`, `topk`, that padded count and
the row metadata. `can_implement` and `get_extra_workspace_size` always return
success/0 (`:193-200`).

## Type and layout gates

`get_gemm_compute_type` (`:215-237`):

- `ElementA != ElementB`: only `ElementA == maca_bfloat16 && ElementB ==
  uint8_t` → `GEMM_W4A16`; everything else unsupported. There is no
  int8+4-bit or bf16+int4 element branch.
- equal types: int8→I8, half→FP16, bf16→BF16, float→FP32, double→FP64.

`get_gemm_layout_type` (`:239-271`) produces the 8 triples; `gemm_kernel_selector`
(`:403-429`) accepts **TNT only** for I8, W4A16 and BF16 and returns
`GEMM_NOT_SUPPORTED` otherwise. There is no transpose fallback in this
frontend (unlike `mctlassGemmScale`).

## Selectors (exact conditions)

### INT8 (`gemm_i8_tnt_kernel_selector`, `:273-347`)

- Reject if `K % 16 != 0 || N % 2 != 0` (`:284-286`).
- `M_per_group = (BM + group - 1)/group`, `valid_group = min(BM, group)`
  (`:288-289`); block counts multiply `valid_group` (`:293-294`).
- `M_per_group <= 16` (`:298-320`):
  - `group==128 && 16<=BM<=32 && K==192` → `16X256X64` (`:299-300`);
  - `group==128 && BM<=8 && K==192` → `16X128X128` (`:301-302`);
  - `group==128 && BM<=8 && K==384` → `16X128X256` (`:303-304`);
  - `K<=128 || K==384` → `16X128X128` (`:305-306`);
  - `K<=256 || K==768` → `16X128X256` (`:307-308`);
  - else compare AP-util efficiencies for 16x64x256-2stage vs 16x128x256
    (`:310-318`).
- `M_per_group < 64` (`:321-326`): `K<=384`→`64X128X128`, else
  `64X128X256`.
- `M_per_group < 128` (`:327-336`): `K<=64 || K==192`→`128X128X64`;
  `K<=384`→`128X128X128`; `K<=2048`→`128X128X128_2STAGE`; else
  `128X128X256_M4`.
- else (`M_per_group >= 128`, `:337-345`): `K<=384`→`128X128X128`;
  `K<=2048`→`128X128X128_2STAGE`; else `128X128X256_M4`.

The `gemmKernel` enum also declares `GEMM_I8_TN_32X128X256`,
`GEMM_I8_TN_32X128X128` and `GEMM_I8_TN_128X128X128_64` (`:74-91`), but this
selector never returns them. `run_w8a8` has branches for the first two and no
branch for `..._128X128X128_64`.

### W4A16 (`gemm_w4a16_tnt_kernel_selector`, `:349-379`)

- Reject if `K % 32 != 0 || N % 2 != 0` (`:362-364`).
- Reject if `pack_factor != 2 || group_size < 32 || !is_log2(group_size)`
  (`:365-367`). `is_log2(0)` is true, but the `group_size < 32` check catches
  it; `group_size=32,64,128,...` pass.
- `M_per_group <= 16` → `GEMM_W4A16_TN_16x128x128` (`:373-374`); otherwise
  `GEMM_W4A16_TN_128x128x128` (`:375-376`). Only two kernels exist.

### BF16 (`gemm_bf16_tnt_kernel_selector`, `:381-401`)

- Reject if `K % 8 != 0 || N % 4 != 0 || !mul_weight` (`:393-395`).
- Exactly one kernel: `GEMM_BF16_TN_128X128X64_N4` (`:398`). The `TODO:
  Support mul weight == false` is at `:392`.

### Query and status

`gemm_kernel_mnk` (`:545-564`) runs the same selector, writes
`get_gemm_kernel_tile(kernel)` into `kernel_size`, and returns
`Status::kErrorNotSupported` only when the selector says `GEMM_NOT_SUPPORTED`.
`get_gemm_kernel_tile` (`:431-483`) maps each kernel to its block shape; the
three 128x128x128 variants all report 128x128x128, and `_M4` reports
128x128x256. The query does not pass `filter_expert`, and the execution call
re-runs selection from the Arguments, so a query result can differ only through
`pack_factor`/`group_size`/`mul_weight` or problem size differing between the
two calls.

## Execution branches

`operator()` (`:2830-2862`) selects first, logs when `MCTLASS_LOG_ENABLE=ON`,
returns `Status::kErrorNotSupported` on a miss, then dispatches by `if
constexpr`:

- bf16 A + `uint8_t` B → `run_w4a16`
- int8 A + int8 B → `run_w8a8`
- bf16 A + bf16 B → `run_bf16`
- else `Status::kErrorNotSupported`.

Every `run_*` branch is split on `args.moe_params.mul_weight` and then on
`is_log2(args.moe_params.topk)`. The latter is a **compile-time boolean**
template argument (`IsTopkLog2` in `gemmMoeConfig`, `gemm_config.h:264-312`), so
each kernel exists in log2 and non-log2 forms. `topk_bits` is computed at
runtime in `MoeParams`; the two mechanisms are separate.

### `run_w8a8` branch table (`:570-2402`)

| Kernel | Line | Block / Warp | Stages | Align A/B | Extra |
|---|---|---|---|---|---|
| `16X64X256_2STAGE` | 575 | 16,64,256 / 16,64,64 | 2 | 16/128 | 2-stage |
| `16X128X128` | 726 | 16,128,128 / 16,32,128 | 1 | 16/128 | |
| `16X128X256` | 878 | 16,128,256 / 16,32,256 | 1 | 16/128 | |
| `32X128X256` | 1029 | 32,128,256 / 32,32,256 | 1 | 16/128 | never selected |
| `32X128X128` | 1180 | 32,128,128 / 32,32,128 | 1 | 16/128 | never selected |
| `16X256X64` | 1331 | 16,256,64 / 16,64,64 | 1 | 16/128 | |
| `64X128X256` | 1482 | 64,128,256 / 64,32,256 | 1 | 16/128 | |
| `64X128X128` | 1633 | 64,128,128 / 64,32,128 | 1 | 16/128 | |
| `128X128X128_2STAGE` | 1784 | 128,128,128 / 32,128,128 | 2 | 16/128 | 2-stage |
| `128X128X128` | 1937 | 128,128,128 / 32,128,128 | 1 | 16/128 | |
| `128X128X256_M4` | 2089 | 128,128,256 / 32,128,256 | 1 | 16/128 | `StagesM=4` |
| `128X128X64` | 2246 | 128,128,64 / 32,128,64 | 1 | 16/128 | |
| else | 2398 | — | — | — | `kErrorNotSupported` |

All W8A8 branches use `MacaLinearCombinationMoe<int32_t, 2, ElementCompute,
ElementOutput[, true]>` in the mul-weight variants and the no-bool form
otherwise. `scale_a`, `scale_b`, `moe_weights` come from `epilogueParams`;
`token_ids/expert_ids/num_tokens_post_padded/EM/topk/mul_weight` go into
`moeParams`. The six-argument `moeParams` brace-init means W8A8 **ignores**
`pack_factor`, `group_size`, `scale_b_quant` and `zp_b` even though Python
passes them.

### `run_w4a16` (`:2404-2730`)

Only `GEMM_W4A16_TN_16x128x128` (`:2408`) and `GEMM_W4A16_TN_128x128x128`
(`:2567`) are handled; else `kErrorNotSupported` (`:2726-2728`). Both build
`gemmMoeConfig<maca_bfloat16, LayoutA, ElementB, LayoutB, ElementC, LayoutC,
float, ArchTag, Block, Warp, 16x16x16, MacaLinearCombinationMoe<float,2,
ElementCompute,ElementOutput[,true]>, 1, 32, 128, IsTopkLog2>` and pass the
10-field `MoeParams` (including `pack_factor`, `group_size`,
`scale_b_quant`, `zp_b`). Tiles: 16x128x128 with warp 16x32x128; 128x128x128
with warp 128x32x128. `AlignmentA=32`, `AlignmentB=128`, one stage.

### `run_bf16` (`:2732-2828`)

Only `GEMM_BF16_TN_128X128X64_N4`, only when `mul_weight` is true. Block
128x128x64, warp 32x128x64, `Stages=1`, `AlignmentA=32`, `AlignmentB=128`.
It passes the 8-field `MoeParams` variant whose extra fields are
`reinterpret_cast<const void*>(moe_weights)` and
`reinterpret_cast<void*>(ptr_C)` (`:2776-2777`, `:2818-2819`), i.e. the fused
MMA+epilogue path writes/weights from those pointers. If `mul_weight` is false
the code executes `assert("GEMM_BF16_TN_128X128X64_N4 Not Supported
mul_weight==false!")` (`:2824`) — a non-null string literal is always true and
`assert` is compiled out under `NDEBUG`, so this is a silent success/no-launch,
not a check. In practice the selector already rejected `mul_weight=false` at
`:393`, so `operator()` returns an error before `run_bf16`.

## Kernel tile geometry contradicts the header

The header's `run_w4a16` uses `ElementB` from the class template. The shipped
binary's MoE kernels use:
`mctlass::gemm::threadblock::MacaMoeMmaMultistage<GemmShape<...>,
GemmShape<...>, __maca_bfloat16, RowMajor, integer_subbyte<4,true> (int4b_t),
ColumnMajor, int, RowMajor, ...>` for W4A16, and `unsigned char` for another
W4A16 family, plus int8 and bf16. The Python `quint4x2` dtype is an unsigned
nibble container, while `integer_subbyte<4,true>` in this SDK is `int4b_t`
(`integer_subbyte.h:170`; `uint4b_t` is `<4,false>` at `:173`). Verify nibble
values ≥8 if you rely on the int4b_t family.

## Binary evidence (closed `libmctlassEx.so`)

- `mctlassMoeGemm` instantiations: five dtype pairs (int8×int8, int8×uint4b_t,
  bf16×uint8, bf16×uint4b_t, bf16×bf16), each for Sm80 and Sm86; all
  `RowMajor, ColumnMajor, RowMajor`, `ElementCompute=float`.
- Device `MacaGemmMoe` kernels exist for tile shapes including
  128x128x128/128x128x256/128x128x64, 128x64x256/384, 64x128x256/128, 16x128x128,
  32x128x128/256, with `MacaLinearCombinationMoe<float,2,float,bf16,
  ScaleBiasKind 111 (ScaleAvBvBias), MUL_WEIGHTS=false|true>`, Sm80 and Sm86.
  This is a much larger set than the 15-entry header enum and includes the
  `int4b_t` B family that the header's `operator()` rejects.
- The binary's MoE epilogue is a **different** `MacaLinearCombinationMoe`
  signature from the shipped header: it carries a `ScaleBiasKind` (111) and a
  separate MUL_WEIGHTS flag, while `epilogue/thread/maca_linear_combination_moe.h`
  in the SDK has only 5 template parameters and no ScaleBiasKind. Treat the
  shipped header as an older/parallel source, not the exact binary source.
- `MacaGemmMoeAdapter` -> `MacaBaseMoe` uses `workspace=0`
  (`maca_base_moe.h:96-98`) and `get_extra_workspace_size` is 0
  (`maca_gemm_moe.h:200`). There is no split-K workspace in this path.

## Grid and "split" semantics

`MacaBaseMoe::get_grid_shape` (`:101-115`):

```cpp
int grid_m     = (EM + kTileM - 1) / kTileM;
int group_bidx = max(1, min(8, (M / batch + kTileM - 1) / kTileM));
int grid_x     = min(grid_m, group_bidx);
int grid_z     = (grid_m + grid_x - 1) / grid_x;
int grid_y     = (N + kTileN - 1) / kTileN;
return dim3(grid_x, grid_y, grid_z);
```

Here `batch` is `num_experts`, so `M/batch` is tokens per expert. The
z-dimension distributes M tiles, not K; there is no K split. `EM` (the padded
max GEMM M) determines `grid_m`. Python passes `EM` as an explicit argument; a
wrong `EM` changes the grid and can drop or overrun blocks.

`MacaBaseMoe::run` launches with dynamic shared memory 0 and the user stream
(`:181-187`).

## filter_expert, zp_b, group_size, mul_weight

- `filter_expert` exists in the Python call and the C API descriptor
  (`MCTLASS_EX_FUSE_MOE_DESC_FILTER_EXPERT = 7`, `mctlassEx.h:176`), but the
  shipped `mctlassMoeGemm::moeParams` has no such field and no branch reads it.
  The header cannot implement `-1` expert IDs; the closed C API/kernel does.
  Do not claim header-level support.
- `zp_b` is passed by Python for every accepted dtype, but only the 10-field
  `MoeParams` used by `run_w4a16` carries it; W8A8 and BF16 use the shorter
  constructors and zero it.
- `group_size` affects the W4A16 selector only. `group_size` is not the
  per-expert group (`problem_size.batch()`); in mcoplib the quantization group
  is hardcoded to 64 while the selector's `group` is the expert count.
- `mul_routed_weight` (the call argument) is what the kernel applies; the
  config default `mul_weight=False` only feeds `get_kernel_m`. A query with
  `mul_weight=False` followed by an execution with `mul_routed_weight=True`
  can select different kernels (BF16: query fails, execution succeeds; W8A8:
  different epilogue template).
- The epilogue `moe_weights` is `topk_weights` in the Python call; the
  weight shape is `(batch_size, topk)` fp32. `token_ids`/`expert_ids`/
  `num_tokens_post_padded` are int32.

## Invariants

1. Layout is TNT for all three dtypes: A row-major `(M,K)`, B column-major
   `(num_experts,N,K)` with stride `(N*K,1,K)`, C row-major
   `(batch_size*topk,N)`. The Python gate does not check strides; the C API
   builds descriptors, and the header selector accepts only TNT.
2. Int8: `K%16==0`, `N%2==0`. W4A16: `K%32==0`, `N%2==0`, pack 2,
   `group_size>=32` and power of two (Python must pass `is_blockwise=True` and
   an explicit `group_size`). BF16: `K%8==0`, `N%4==0`, `mul_routed_weight=True`.
3. A is int8 or bf16; B is int8/quint4x2/bf16 per the gate; C is bf16.
   `scale_a` is per-token fp32, `scale_b` per-expert-column fp32; the docstring
   also documents group-wise `(batch,K/128)` and `(num_experts,K/128,N)` forms,
   but the shipped header's W4A16 epilogue uses `scale_b_quant` through the
   executor, not `epilogueParams.scale_b`.
4. `expert_ids` range is `[0,num_experts)` except padding/-1 with
   `filter_expert`; `num_tokens_post_padded` is a single int32 device scalar;
   `EM` must be the padded max M.
5. `topk` must be a positive power of two for the log2 template path to be the
   semantically intended one; `is_log2(0)` and `is_log2(1)` both return true.
6. Do not expect the Python query's kernel-M to be honored: execution re-runs
   the selector.
7. `bias` may be None; when present its dtype must equal C and its size must
   match B's N/expert dims (pybind checks).

## Failure modes

| Symptom | Cause | Evidence |
|---|---|---|
| `None`, no kernel | dtype gate miss; no `else`/return | `FusedMoeGEMM.py:81-88` |
| `TypeError: exceptions must derive from BaseException` | blockwise without `group_size` | `FusedMoeGEMM.py:46`, `:78` |
| C++ status ignored by Python | pybind returns/throws per closed wrapper; Python does not inspect any status | `FusedMoeGEMM.py:84-88` |
| int8×quint4x2 passes Python, header rejects | `get_gemm_compute_type` has no int8+4-bit branch; `operator()` has no int8+uint4b_t branch | `mctlass_moe_gemm.h:215-237`, `:2830-2862` |
| bf16×bf16 with `mul_routed_weight=False` passes Python, header rejects | BF16 selector requires `mul_weight` | `mctlass_moe_gemm.h:393` |
| Wrong output / dropped blocks | wrong `EM`, `num_tokens_post_padded`, or expert_id padding semantics | `maca_base_moe.h:101-115`; C API contract |
| Silent no-op | `run_bf16` mul_weight=false hits `assert("string")` which is always true | `mctlass_moe_gemm.h:2824` |
| `check_shape` never raises | TODO `return True` | `FusedMoeGEMM.py:21-23`, `:56-57` |
| Query/execution mismatch | two independent selector runs; config vs call argument `mul_weight` | `FusedMoeGEMM.py:38-48`, `:84-88`; `mctlass_moe_gemm.h:545-564`, `:2830-2840` |
| Non-TNT rejected | selector only TNT | `mctlass_moe_gemm.h:403-429` |
| `filter_expert` has no header implementation | field absent from `moeParams` | `mctlass_moe_gemm.h:114-176`; `mctlassEx.h:176` |

The pybind dtype checks embedded in the wrapper (binary strings, no shipped
source line) require A int8 or bf16; B int8 or `kQUInt4x2`; C bf16; A/B/C
3-dimensional; A/C unit last stride and B unit stride in one axis; A last dim
equals B's K (or `2*K/2` for packed 4-bit); `topk_weights`, `token_ids`,
`expert_ids` and `num_tokens_post_padded` present as tensors. The C API also
documents group-wise `a_scales (batch,K/128)` and `b_scales
(num_experts,K/128,N)`.

## C550/C600 boundary

- Python has no arch check in this class.
- The C API entry `mctlassExFuseMoeGemmBasic` uses the same raw-MACA gate as
  ScaledGEMM: `get_arch()` maps `major*100+minor` 1000-1099→0,
  1500-1599→1 except 1520→2, 1600-1699→3, 1700-1799→4, else 5. Enum 0 runs
  `GemmFuseMoeDispatch<0>` (Sm80), enums 1/2 run `<1>` (Sm86), enum ≥3 returns
  `MCTLASS_EX_STATUS_NOT_SUPPORTED` (5). C500/C550 are the xcore1000 family;
  xcore1500/1520 is the C600 family; xcore1600+ is rejected.
- The package ships only `mctlassEx_xcore1000.mcfb` and
  `mctlassEx_xcore1500.mcfb` device fatbins. There is no C550-specific target
  and no C600 lab on this page.
- Device kernels are instantiated for Sm80 and Sm86 in the binary.

## Split-K and SBO

- The MoE frontend exposes **no split-K slice count**. `Arguments` has no
  `split_k_slices`, `MacaBaseMoe` reports zero workspace, and the z-dimension
  splits M tiles (`maca_base_moe.h:106-114`).
- `SplitKSerial` is `true` when `DefaultMoeGemm` is instantiated
  (`maca_default_gemm_moe.h:185`) and is threaded into the intermediate
  `kernel::MacaGemm` type (`maca_default_moe_gemm.h:215`). But
  `MacaDefaultGemmMoe` discards that kernel and reuses only
  `DefaultGemmKernel::Mma` and `::Epilogue` in `kernel::MacaGemmMoe`
  (`maca_default_gemm_moe.h:194-196`), whose `operator()` has no serial
  reduction/workspace path. Treat `SplitKSerial=true` as dead in this
  composition.
- SBO is not exposed here. `MCTLASS_EX_DESC_SINGLE_BATCH_OVERLAP = 16` is a
  descriptor attribute for the masked-grouped API; no MoE Python argument or
  `moeParams` field maps to it.

## MACA vs public/CUTLASS boundary

- `frontend_op/mctlass_moe_gemm.h`, `maca_fuse_moe_params.h`,
  `maca_quant_scale_params.h`, `gemm/kernel/maca_default_gemm_moe.h`,
  `gemm/kernel/maca_gemm_moe.h`, `gemm/device/maca_base_moe.h`,
  `gemm/device/maca_gemm_moe_adapter.h` and
  `epilogue/thread/maca_linear_combination_moe.h` are all absent from public
  commit `3d125cdd` (`git cat-file -e` returns absent). They are SDK
  extensions, not upstream CUTLASS files.
- What is inherited: the CUTLASS-style `GemmUniversalMode`, `GemmCoord`/
  `BatchedGemmCoord`, `Status`, `LayoutA/B/C` tag vocabulary, `GemmShape`,
  `MoeParams` brace-initialization style, and the `kernel::MacaGemm`
  reduction skeleton referenced through `DefaultMoeGemm`.
- What is MACA-specific: `MacaMoeMmaMultistage`, `MacaMoeGemmEpilogueDirectStore`,
  device-side padding/token routing (`num_tokens_post_padded`, `group_idx`,
  `topk_bits`), `MacaBaseMoe` grid shape, and the `filter_expert` descriptor.
  None of these are in the public tree.
- Header vs binary: the shipped `maca_linear_combination_moe.h` is a 5-parameter
  holder with no `ScaleBiasKind`; the binary's kernels instantiate a
  7-parameter form with `ScaleBiasKind 111` and a MUL_WEIGHTS flag. Do not use
  the header's functor signature to reason about the produced kernel; use the
  binary symbol table or a profiler symbol.

## Consumer reachability (vLLM-MetaX, pinned `02de88f4`)

Two surfaces exist at this pin and must not be merged: the Python wheel
`mctlassEx` (the only import site is `_python_api_ops.py:21-32`, under
`contextlib.suppress(ImportError)`) and an SDK C++ copy of
`mctlassMoeGemm`, which no vLLM code calls. All MoE traffic below goes through
the wheel.

| Consumer entry | API surface | Gate | Reachability / caveat | Locator |
|---|---|---|---|---|
| INT8 W8A8 MoE | `FusedMoeGEMM` via `cutlass_moe_mm_w8a8` | env switch | Triton fallback when env=0 | `fused_moe.py:986-1002` |
| W4A8 MoE, per-channel | `FusedMoeGEMM`, int8 x `quint4x2` | env mandatory | env=0 raises; no Triton W4A8 fallback | `fused_moe.py:922-926,1003-1022` |
| W4A8 MoE, block/group | `FusedMoeGEMM`, group32 iff `group_size==32` | env mandatory | same; packed int32 viewed as `quint4x2` | `fused_moe.py:1023-1044`; `_python_api_ops.py:544-742` |
| FP8 MoE | `FusedMoeGEMM` | env switch | FP8 oracle can pick DeepGEMM first, bypassing this branch | `fused_moe.py:1045-1061` |
| MXFP4 W4A16 | `FusedMoeGEMM` via `cutlass_moe_mm_mxfp4_w4a16` | **no env gate** in generic dispatch | N-major scales `[E,K/32,N]`; reachable where `supports_fp8()` holds (ISA>=16); MiniMax M3 gates at construction | `fused_moe.py:1062-1076`; `oracle/mxfp4.py:115-141`; `triton_moe.py:160-168`; `minimax_m3_mxfp4.py:40-52` |
| W4A16 MoE | `FusedMoeGEMM` via `cutlass_moe_mm_w4a16` | env + bf16 + block shape | Triton wna16 fallback | `fused_moe.py:1268-1292`; `triton_moe.py:907-1018` |
| BF16 MoE | `FusedMoeGEMM` via `cutlass_moe_mm_bf16` | env switch | `mul_routed_weight` passed through; stage 1 usually False | `fused_moe.py:1077-1104,2324` |

Consequences:

- **W4A8 is Python-reachable but header-unproven.** The consumer gate accepts
  int8 A x `quint4x2` B (`fused_moe.py:1003-1044`; wrapper
  `_python_api_ops.py:1091-1160`), while the shipped 3.8.2.6 header's
  `get_gemm_compute_type` has no int8+4-bit branch. The closed C API may have
  a separate executor; this is unverified, not a documented capability.
- **MXFP4 bypasses the env switch.** `fused_moe.py:1062-1076` has no
  `MACA_VLLM_ENABLE_MCTLASS_FUSED_MOE` check; the generic MXFP4 path always
  calls the wheel. `oracle/mxfp4.py:115-141` pre-transposes the block scales to
  N-major once at load, and the wrapper asserts `b_scales.dim()==3`,
  `[E,K/group_size,N]` and N-contiguity (`_python_api_ops.py:1331-1341`).
- **Opt-out is not a uniform fallback.** W4A8 raises with env=0
  (`fused_moe.py:922-926`), MXFP4 ignores the switch, and W8A8/FP8/BF16 fall
  back to Triton only inside their supported envelope.
- **Kernel-M is advisory for this consumer, and its token count is not
  consistent across schemes.** `utils.py:99-216` queries
  `FusedMoeGEMM.get_kernel_m` per scheme and writes one `BLOCK_SIZE_M` into both
  stages; execution re-runs the selector. W4A8 blockwise queries with
  `num_valid_tokens=M` (`utils.py:137`, where `num_tokens=M` from
  `fused_moe.py:2182`) but executes with `M*topk` (`fused_moe.py:966`, passed
  at `:1038`). W4A16 and W4A8 per-channel callers pass `M*topk`
  (`utils.py:125,169`) into wrappers that accept and then drop the parameter
  (`_python_api_ops.py:1096,1106-1115` and `:1213,1220-1230`); the W4A8
  blockwise wrapper does forward it (`_python_api_ops.py:544-569`, `:566`).
  Every call site checks only `kernel_m > 0` (`utils.py:114,141,155,173,187,212`;
  the last two are the MXFP4-W4A16 and BF16 queries). The
  local 3.8.2.2 wheel recomputes `num_valid_tokens=batch_size*topk` in
  `get_kernel_m` (`FusedMoeGEMM.py:38-48`) and ignores the argument, so the
  mismatch may be inert there; the pinned 3.10.1.3 wheel was not installed, so
  its behavior is unverified. Impact inferred and wheel-dependent. This is the
  vLLM-MetaX contract; SGLang's Triton runner instead uses the query result to
  build routing metadata (see below).
- **The consumer pin differs from the API lab.** The wheel is
  `0.1.1+metax3.10.1.3torch2.13`
  (`requirements/maca_private.txt:25`), while this page's header/binary
  evidence is 3.8.2.6 / 0.1.1. Re-check the BF16 `mul_weight=true` rule, the
  W4A8 int8xquint4x2 branch and the MXFP4 kwargs on that wheel before treating
  them as supported.

## Consumer call contract (SGLang, pinned `5e6ce8f9`)

SGLang has two `FusedMoeGEMM` call sites: the Triton MoE runner executes expert
GEMMs (`fused_moe_triton_kernels.py:978-1150`) and
`triton_utils/fused_moe.py:706-847` queries kernel-M. The fixed positional
contract is the clearest published example of the Python ABI:

```text
gemm(M, N, K, E, EM, top_k, A, B, C, A_scale, B_scale, None,
     topk_weights, sorted_ids, expert_ids, num_tokens_post_padded,
     mul_routed_weight, filter_expert=True)
```

- INT8 W8A8 passes a contiguous `C.view(-1, N)` (`:981-982`).
- FP8 W8A8 adds `use_fp8=True`; blockwise mode transposes
  `A_scale.T.contiguous()` and `B_scale.transpose(1,2).contiguous()` and passes
  `is_blockwise, group_size, is_scale_a_1d=True, is_scale_b_1d=False,
  scale_a_layout="m-major", scale_b_layout="n-major"` (`:983-1019`).
- INT4 W4A8 views the weight as `torch.quint4x2` and keeps the same 17
  positional arguments, but passes `C` directly (not the flattened copy) and
  omits the `filter_expert` keyword (`:1020-1041`).
- INT4 W4A16 asserts only `block_shape[1] > 0`, requires `B_zp is None`, and
  hardcodes `group_size=32` (`:1042-1049`), so a caller with a different block
  shape is not rejected.
- MXFP4 W4A8 passes a float8 A, `A_scale.T`, weight `quint4x2`, `scale_b`,
  `is_blockwise=True, group_size=128, filter_expert, use_fp8=True,
  is_scale_a_1d=True, is_scale_b_1d=False`, m/n-major scale layouts,
  `scale_t`, `is_b_e2m1fp4x2=True, use_hier_scale=True` (`:1050-1083`).
- MXFP4 W4A16 asserts bf16 A and passes `group_size=32, use_fp8=True,
  is_scale_a_1d=True, is_scale_b_1d=True, scale_b_layout="n-major",
  is_scale_ue8m0=True, is_b_e2m1fp4x2=True, filter_expert` (`:1084-1114`).
- BF16 requires bf16 A, no quantization/fusion flags, `bias is None` and
  `filter_expert` (`:1115-1148`); otherwise the branch asserts.

**The output-flavor guard is dead.** `mctlass_output_supported` is computed at
`:855-867` and never read; the dispatch at `:978` is not gated. Every quantized
branch passes bias positionally as `None`, and C is flattened with
`C.view(-1, C.size(-1)).contiguous()`. Bias is therefore dropped, and writes to
a non-contiguous or fused-output C land in a throwaway copy (or the `.view`
raises); INT4 W4A8 passes C directly. The manual test
`test_maca_fp8_moe.py:30-115` exercises exactly the strided and bias modes that
the dead guard claims to exclude. Source impact verified; runtime impact
inferred.

**Kernel-M is load-bearing here, not advisory.**
`triton_utils/fused_moe.py:706-847` calls `get_kernel_m` in seven modes (int8,
fp8, int4_w4a8, int4_w4a16, fp4 w4a8, fp4 w4a16, bf16), then overwrites both
`stage1_config["BLOCK_SIZE_M"]` and `stage2_config["BLOCK_SIZE_M"]` (for
example `:722-723` for int8 through `:846-847` for bf16).
`moe_align_block_size` is called with the overridden stage-1 tile at
`:849-851`. The source comment at `:751-756` states that a stale config makes
the kernel read past `expert_ids`/`sorted_token_ids`, so the query result
defines the routing metadata, not just a tuning hint. The BF16 query is
`get_kernel_m(hidden, w1, cache1, E, M, N, K, topk)`; fp8 builds an
`empty_strided` fp8 carrier and deletes it afterward (`:724-757`).

**Wheel caveat (inferred/open).** The local lab wheel
`0.1.1+metax3.8.2.2torch2.10` gates `FusedMoeGEMM.__call__` on A/B/C dtype
only (`FusedMoeGEMM.py:81-84`): A int8 or bf16, B int8/quint4x2/bf16, C bf16.
There is no fp8-A branch and the FP4 kwargs are not dispatched by this wheel,
so SGLang's `use_fp8_w8a8` and MXFP4-W4A8 calls fall through and return `None`
silently. Do not treat those branches as supported until the deployed wheel is
identified and checked; SGLang does not pin a mctlassEx version in-tree.

## Verify serving activation

A vendor SGLang checkout can keep the `triton` MoE runner and route
eligible expert GEMMs to the mctlassEx Python API. Where the checkout
supports `ENABLE_MCTLASS_FUSED_MOE_PYTHON_API`, check its effective
value, the loaded package version, and the call site's dtype, bias,
routing and fusion conditions. Check the launch call as well as the
kernel-M selector.

For BF16 serving on C500, a device event containing
`mctlass::gemm::kernel::MacaGemmMoe` identifies an active mctlass MoE
kernel. Capture and compare warm prefill and decode by TP rank. Check
that the alternative path ran in the reference and record the mctlass
symbols in the candidate. A matched serving benchmark with correctness
and memory measurements determines whether enabling the backend helps.

If greedy sequences diverge, repeat the same requests within each arm.
Replay their shared token prefix at the first differing position and
compare the next-token rankings. Isolate speculative decoding as a
separate variable. This shows whether to investigate numerical rank
changes in the expert kernel or the serving path that verifies draft
tokens. Keep the original serving correctness gate for promotion.

## Python defects to know

- `ContinuousGroupedGEMM` has a separate `self.config` initialization bug; not this
  page, but the same package.
- The package has no fake implementation and no custom-op registration; consumers
  call the class directly.
- `mctlassExHandleWrapper` (legacy ABI) and `mctlassExInternalHandleWrapper` coexist;
  the legacy wrapper lacks `filter_expert`/`zp_b` and some newer entry points.
- `raise "..."` in `get_kernel_m`/`__call__` is not an exception class.
- `_update_config` resets `self.config` on every `get_kernel_m`/`__call__`
  invocation, so config does not persist across calls.
- **Build reality:** mcoplib HEAD does not build `moe_fused_w4a16_cuda.cu`. At
  `04c43a8`, `setup.py:632-636` registered `mcoplib.sgl_moe_fused_w4a16` (and
  the contiguous INT8 extension), and `CMakeLists.txt:608-636` defined the
  target inside `BUILD_SGLANG_SUBMODULE`. Unlike `sgl_kernel`
  (`CMakeLists.txt:565,569`), that target added neither `$MACA_PATH/include`
  nor the `mctlassEx` link, so it may never have compiled. Commit `f325795`
  (2026-10-08) removed both target names; at HEAD `setup.py`/`CMakeLists.txt`
  contain no "mctlass" string. Treat this path as source-reported/unbuilt, not
  a working local API.

## mcoplib source/manual boundary (HEAD `39511c53`)

- **Status handling changed.** `op/sglang/csrc/moe/moe_fused_w4a16_cuda.cu:41-46`
  converts a non-success `gemm_kernel_mnk` status into `TORCH_CHECK(false, ...)`
  (commit `ef4153a`, 2026-07-10; diff re-read; the root `04c43a8` had the
  printf guard). The op-100 manual page still says a miss prints an error and
  the return depends on `kernel_size.m()` (`:544`); that text is stale.
- **`group` is the expert/batch count, not a K split.** The same manual page
  defines `group` as a K split at `:530` and as the BatchedGemm batch/expert
  count at `:540`; the source passes `BatchedGemmCoord(num_valid_tokens, N, K,
  group)` at `:37` and `num_experts` at `:90`, so the batch/expert reading is
  correct.
- **Manual math uses the opposite axis labels.** Page `:521-525` labels token
  rows `N` and the output feature dim `M`, opposite to the parameter text at
  `:537` (`num_valid_tokens` is the GEMM M dim).
- **Unbuilt at HEAD.** Both mcoplib mcTlass extension targets
  (`sgl_grouped_gemm_mctlass_int8`, `sgl_moe_fused_w4a16`) were removed by
  `f325795` (commit attribution source-reported); `39511c53` retains the sources
  but has no target, `$MACA_PATH/include` or `mctlassEx` link (re-read at HEAD). The manual page and the C500
  statistics row (`benchmark/statistics/mcoplib_ops_performance_C500.csv:56`)
  still advertise the op.

Manual page path: `docs/mcoplib Operator Manual (Web Version)/operators/100-mctlass_moe_w4a16_gemm_kernel_mnk.html`.
Source: `op/sglang/csrc/moe/moe_fused_w4a16_cuda.cu`.

## Code locators

- Header: `SDK-3.8.2.6/include/mctlass/frontend_op/mctlass_moe_gemm.h:34` (class),
  `:284-286` (INT8 K/N), `:362-367` (W4A16 K/N/pack/group), `:393-395` (BF16),
  `:403-429` (TNT-only), `:545-564` (`gemm_kernel_mnk`), `:570-2402` (`run_w8a8`),
  `:2404-2730` (`run_w4a16`), `:2732-2828` (`run_bf16`), `:2830-2862`
  (`operator()`).
- Kernel: `SDK-3.8.2.6/include/mctlass/gemm/kernel/maca_gemm_moe.h:26-255`;
  `gemm/kernel/maca_default_gemm_moe.h:139-197`;
  `gemm/device/maca_base_moe.h:101-115`.
- Python: `SDK-3.8.2.6/wheel/site-packages/mctlassEx/FusedMoeGEMM.py:50`
  (`__call__`), `:38` (`get_kernel_m`), `:81-88` (dispatch).
- C API: `SDK-3.8.2.6/include/mctlassEx/mctlassEx.h:168-178`, `:333-354`.
- mcoplib consumer:
  `https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/moe/moe_fused_w4a16_cuda.cu`
- vLLM-MetaX consumer:
  `https://github.com/MetaX-MACA/vLLM-metax/blob/02de88f4cbfa8904c411b3835b37b363afebe405/vllm_metax/model_executor/layers/quantization/_python_api_ops.py`

## Verbatim anchor

`FusedMoeGEMM.py:81-88`:

```python
        if ((type_b == "int8" or type_b == "quint4x2") and type_a == "int8" and type_c == "bfloat16") or\
           (type_a == "bfloat16" and type_b == "bfloat16" and type_c == "bfloat16") or\
           (type_b == "quint4x2" and type_a == "bfloat16" and type_c == "bfloat16"):
            self._mctlass_op.mctlass_fuse_moe_gemm_basic(A, B, C, scale_a, scale_b, bias,
                                                  topk_weights, token_ids, expert_ids, num_tokens_post_padded,
                                                  num_experts, batch_size, N, K, num_valid_tokens,
                                                  EM, topk, mul_routed_weight, group_size, filter_expert,
                                                  self.config["zp_b"])
```

## Evidence

- `sdk-maca-3-8-2-6` — installed header and package versions.
- `doc-mcoplib-moe-w4a16` — real template instantiation and hardcoded pack/group;
  mcoplib HEAD `39511c53` `moe_fused_w4a16_cuda.cu:37-47` and the op-100 manual
  page `:521-544` (group/return text contradicts the source).
- `repo-vllm-metax-python-api-ops` — consumer constraints.
- `repo-sglang-mctlass` — second runtime consumer: the fixed 17-argument call
  and its quant/BF16/MXFP4 branches, plus the second call site that queries
  `get_kernel_m` and rewrites both stage tiles. FP8 scale transposes, quint4x2
  views, the INT4-W4A16 group-size mismatch, and the dead
  `mctlass_output_supported` guard.
- `repo-vllm-metax-release-notes` — pinned notes record 0.24.0 (mctlassEx W4A16
  BF16 path) and 0.29.0 (`filter_expert`); they do not contain a 3.7/3.8/3.10
  feature map. An announcement is not shape-level validation.
- `repo-mctlass-readme-mx` — public README lineage only; the public tree has no
  `frontend_op` or `maca_*moe*` headers.
- Binary evidence: `SDK-3.8.2.6/lib/libmctlassEx.so` (symbol table,
  `get_arch`/`mctlassExFuseMoeGemmBasic` disassembly) and the two device
  fatbins `SDK-3.8.2.6/lib/mctlassEx_xcore1000.mcfb`,
  `mctlassEx_xcore1500.mcfb`. Read-only scan; no source line exists for these.

## Related

`kernel-moe`, `api-mctlass-ex-scaled-gemm`, `api-mctlass-ex-masked-grouped-gemm`,
`technique-fine-grained-quantization`, `pattern-moe-expert-imbalance`.

## 相关卡与参考

- [kernel-moe](../../shared/operators/moe.md)
- [kernel-grouped-gemm](../../shared/operators/grouped-gemm.md)
- [kernel-quantization](../../shared/operators/quantization.md)
- [api-mctlass-ex-masked-grouped-gemm](mctlass-ex-masked-grouped-gemm.md)
- [api-mctlass-ex-linear-combination-scale](mctlass-ex-linear-combination-scale.md)
- [kernel-mctlass-integration](../../shared/operators/mctlass-integration.md)
- [technique-fine-grained-quantization](../../shared/optimizations/fine-grained-quantization.md)
- [lang-mctlass](../../shared/guides/mctlass.md)
- 旧 Wiki 固定来源：`wiki/api/mctlass-ex-fused-moe.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：mctlass, mctlass-ex, moe, w4a16, w8a8, int8, fp4, quantization, kernel-selection, api-contract。

</details>

## 相关卡与回链

- [mcTlass 接口选取、构建版本与特化核验](../guides/interface-selection-build.md)
- [mcTlass grouped GEMM 元数据指南](../guides/grouped-metadata.md)
- [MCTlassEx ScaledGEMM](mctlass-ex-scaled-gemm.md)
- [MCTlassEx contiguous grouped GEMM](contiguous-grouped-gemm.md)
- [Grouped GEMM 算子契约](../../shared/operators/grouped-gemm.md)
- [MoE 算子参考](../../shared/operators/moe.md)
- 旧 Wiki 固定来源：`wiki/api/mctlass-ex-fused-moe.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（快照 `kernel-kernelwiki-738a1268`）。
