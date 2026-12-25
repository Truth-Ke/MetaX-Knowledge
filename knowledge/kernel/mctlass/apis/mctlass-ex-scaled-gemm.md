---
type: API
title: MCTlassEx ScaledGEMM
description: MCTlassEx ScaledGEMM：dense W8A8/W8A16/W4A16/FP8 blockwise 分派、header/闭源 libmctlassEx 实例化差异、死参数与 consumer 约束；保留 scaled-gemm-w8a8-dense 契约并核对 manifest 与本地 vLLM/SGLang。
tags:
- task.lookup
- task.implementation
- topic.operators
- topic.quantization
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-21'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-ex-scaled-gemm.md#L1-L755
  locator: wiki/api/mctlass-ex-scaled-gemm.md
  role: reference
- key: sdk-maca-3-8-2-6
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md
  role: constraint
- key: repo-vllm-metax-python-api-ops
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/vllm-metax/python-api-ops.md#L1-L33
  locator: sources/repos/vllm-metax/python-api-ops.md
  role: reference
- key: doc-mcoplib-gemm-tn-configure
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-gemm-tn-configure.md#L1-L30
  locator: sources/docs/mcoplib-gemm-tn-configure.md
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
- key: repo-mctlass-readme-mx
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mctlass/README_MX.md#L1-L101
  locator: sources/repos/mctlass/README_MX.md
  role: reference
- key: repo-sglang-mctlass
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/sglang/README.md#L1-L84
  locator: sources/repos/sglang/README.md
  role: reference
- key: sdk-header-manifest
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/header-manifest.sha256#L1-L653
  locator: sources/sdk/3.8.2.6/header-manifest.sha256
  role: header
- key: local-vllm-api-ops
  snapshot: kernel-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/quantization/_python_api_ops.py#L1-L1471
  locator: vllm_metax/model_executor/layers/quantization/_python_api_ops.py
  role: implementation
- key: local-sglang-cutlass-mm
  snapshot: kernel-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/aot/python/sgl_kernel/cutlass_mm.py#L1-L95
  locator: python/sglang/kernels/aot/python/sgl_kernel/cutlass_mm.py
  role: implementation
- key: local-sglang-forward-mla
  snapshot: kernel-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/deepseek_common/attention_forward_methods/forward_mla.py#L1-L1063
  locator: python/sglang/srt/models/deepseek_common/attention_forward_methods/forward_mla.py
  role: implementation
aliases:
- api-mctlass-ex-scaled-gemm
- w8a16
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: scaled-gemm-w8a8-dense
  operator: scaled-gemm-w8a8
  match:
    grouping: dense
    layout:
    - TNT
    input_dtype:
    - int8
    - fp8-e4m3
    output_dtype:
    - bf16
    scale_a_axis:
    - M
    scale_b_axis:
    - N
    b_storage:
    - column-major-kxn
  pending:
  - azp
  - batch
  - output_initialization
  boundary: Dense W8A8 only. Masked or contiguous grouped GEMM has different input semantics; use masked-grouped-gemm. The C++ header lists TTT/NNN/TNT/TNN; the shipped libmctlassEx symbol table lists only TNT mctlassGemmScale/executor instantiations, and the C API's descriptor mapping is undocumented, so a header layout listing is not a runtime guarantee. C550 is family-inherited (same xcore1000 target); no C550 test exists.
  semantics: C = (A * scale_a) @ (B * scale_b) + bias; int32 accumulation, fp32 scales, bf16 output
  fields:
    A: (M,K) int8 or fp8_e4m3fn, row-major; scale_a fp32 (M,1) or (group,M,1)
    B: 'logical (K,N) int8 or fp8_e4m3fn. TNT storage: column-major, stride (1,K), B scales (1,N). TTT is header-listed (stored (N,K) row-major, stride (K,1), B scales (N,1)) but has no instantiation in the shipped library. Pairing a storage with the other scale axis is inconsistent; a true (K,N) row-major B is rejected by a size error.'
    C: bf16 (M,N) row-major; overwritten, no alias with A/B
    scale_axes: 'TNT: A scale per row (M,1), B scale per column (1,N). TTT: B scales (N,1). Bias is layout-coupled: TNT (1,N), TTT (N,1).'
    alignment: K%16==0 for the int8 W8A8 selector. The SDK header and Python wrapper check no N divisibility; vLLM-MetaX asserts B dims %16 only in the AZP entry (`_python_api_ops.py:992`), and the plain entry does not. Verify N at each call site
  evidence:
  - sdk-maca-3-8-2-6
  - repo-vllm-metax-python-api-ops
constraints:
- 'W8A8: A/B int8 or fp8_e4m3fn, C bf16, scales fp32; K%16==0 in the C++ rule selector. The Python dtype gate accepts the pair; it does not validate layout. TNT (B stored `(K,N)` stride `(1,K)`, B scales `(1,N)`) is the only layout instantiated in the shipped `libmctlassEx.so`; the C++ header also lists TTT (B stored `(N,K)` stride `(K,1)`, B scales `(N,1)`), but the symbol table contains no TTT instantiation. Pairing a storage with the other scale axis is inconsistent; a true `(K,N)` row-major B is rejected by a size error.'
- 'N: the SDK header and Python wrapper check no N divisibility; vLLM-MetaX checks B dims %16 only in its AZP entry. M is unconstrained.'
- Bias dtype must equal C; the pybind wrapper checks `bias.dtype()==c.dtype()` and the bias size against N (binary strings). The TNT consumer passes `(1,N)`.
- 'W8A16: A bf16, B int8, C bf16, b_scales bf16; TNT only. K%16==0; group_size None/0 = per-channel, else group_size <= 128 and multiple of 16.'
- 'W4A16: A bf16, B quint4x2 (pack_factor=2), C bf16, b_scales bf16; TNT only; same K and group-size rule as W8A16.'
- 'FP8 blockwise: A/B fp8_e4m3fn, C bf16; batch_size only 1; is_scale_a_1d only 1D; B scales 1D or 2D. Scale-layout normalization runs only when torch reports arch 80 or 86.'
- 'AZP: azp/azp_adj are accepted by the Python signature and mapped to descriptor pointers, but the shipped 3.8.2.6 libmctlassEx.so contains no AZP epilogue instantiation (ScaleBiasKind 1100..2111); treat AZP as unavailable in this build. The vLLM-MetaX consumer does call AZP on wheel 0.1.1+metax3.10.1.3torch2.13; that wheel has no local verification here.'
- 'Consumer alignment: vLLM-MetaX asserts `b.shape[0] % 16 == 0 and b.shape[1] % 16 == 0` only in the AZP entry (`_python_api_ops.py:992`); the plain `cutlass_scaled_mm` entry has no alignment assert. The SDK Python and header selectors check K%16 only.'
- 'Consumer output dtype: vLLM-MetaX accepts bf16 or fp16 C (`_python_api_ops.py:961,993`), while the recorded MACA consumers pass bf16; the upstream port record marks FP16 output and asymmetric-without-bias as failures (`tests/upstream_test_ports.toml:295-300`).'
- 'Not an mcoplib consumer: no mcoplib file calls mctlassGemmScale or mctlassEx ScaledGEMM. Its three scale-bearing artifacts use Base MacaDefaultMaskedGroupedGemm, Ex mctlassContiguousGroupedGemm and Ex mctlassMoeGemm; only ScaleBiasKind enum values are shared.'
- Unsupported dtype combinations return None without launching a kernel; use_fp8 is a dead config key and never changes dispatch.
public_api:
- mctlassEx.ScaledGEMM
claims:
- id: contract-scaled-gemm-w8a8-dense
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
    sdk: 3.8.2.6
  evidence:
  - wiki
  - sdk-header-manifest
  - repo-vllm-metax-python-api-ops
  - local-vllm-api-ops
  - local-sglang-cutlass-mm
  locator: wiki/api/mctlass-ex-scaled-gemm.md#L32
  note: 契约 scaled-gemm-w8a8-dense 保留（dense W8A8 TNT、int8/fp8-e4m3、bf16 C、scale_a M、scale_b N、列主序 B、(M,K)/(K,N) 语义、pending azp/batch/output_initialization）；public 无 frontend_op/mctlassEx；vLLM 2b99eff7 与 SGLang dab23465 consumer 已核对，但 FP16 输出接受/拒绝不同。
- id: scaled-dispatch-traps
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
  locator: wiki/api/mctlass-ex-scaled-gemm.md#L72-L82
  note: Python 分派按 dtype/is_blockwise；blockwise 不检查 A/B dtype 且忽略 bias/azp/azp_adj/group_size；use_fp8/layout 为死参数，unmatched dtype 落入无 else 返回 None；TTT 仅 header 列出无 shipped 实例化，AZP/非 blockwise FP8 无匹配实例化；K%16 selector 硬条件。
- id: scaled-consumer-check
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
  - local-sglang-cutlass-mm
  - local-sglang-forward-mla
  locator: vllm_metax/model_executor/layers/quantization/_python_api_ops.py#L953-L1010 (2b99eff7)
  note: 本地核对 vLLM 2b99eff7 _python_api_ops.py:953-977 cutlass_scaled_mm 断言 out_dtype in {bf16,fp16}、:982-1010 AZP 断言 B 两维%16（:992）；SGLang dab23465 cutlass_mm.py:8-13 拒绝 MACA 非 bf16 输出、:55-64 用 ScaledGEMM，forward_mla.py:102-107/915-937 为 MLA int8 BMM。
---
# MCTlassEx ScaledGEMM

> **文档版本范围**：SDK 3.8.2.6 / `mctlassEx 0.1.1` wheel 与闭源 `libmctlassEx.so` 的固定旧 Wiki 记录（2026-11-30）；public 2.20.2（3d125cdd）缺少 `frontend_op/` 与 `mctlassEx/`。本地消费者核对 vLLM-MetaX `2b99eff7` 与 SGLang `dab23465`；旧 Wiki 的 vLLM `02de88f4`/SGLang `5e6ce8f9` 未本地复核。二进制实例化结论不等同于 vLLM 的 `mctlassEx 0.1.1+metax3.10.1.3torch2.13` wheel；C550 family-inherited，C600 有 Sm86 编译产物但未测。路径缩写：`F/` = SDK `include/mctlass/frontend_op/`，`PY/` = wheel `mctlassEx/`。

## 调用契约速查

| 符号 / 入口 | 参数 / 形状 | 返回与限制 | 出处 |
|---|---|---|---|
| Python `mctlassEx.ScaledGEMM.__call__` | `([M,N,K], A, B, C, scale_a, scale_b, bias, group_size=None, is_blockwise=False, use_fp8=False, is_scale_a_1d=False, is_scale_b_1d=False, scale_a_layout="k-major", scale_b_layout="k-major", azp=None, azp_adj=None)`；建议先 `import torch` 再 `from mctlassEx import ScaledGEMM`。W8A8 TNT：A/B int8 或 fp8_e4m3fn、C bf16、scale_a fp32 `(M,1)`、scale_b fp32 `(1,N)`；W8A16：A bf16/B int8/C bf16、`group_size` 为 None/0 或 ≤128 且 16 倍数；W4A16：A bf16/B quint4x2/C bf16（pack 2）；FP8 blockwise：A/B fp8_e4m3fn/C bf16、batch=1、1D A scale | 命中 dtype 分支才下发；无匹配分支（如 BF16×BF16）无异常返回 `None`；`bias` dtype 必须等于 C；C 不可与 A/B 别名；`use_fp8`、layout 字符串不生效；`azp/azp_adj` 在 3.8.2.6 `libmctlassEx.so` 无 AZP 实例化；非 blockwise FP8 无匹配 kernel；`is_blockwise` 未校验 A/B dtype；W8A8 int8/W8A16/W4A16 要求 `K%16==0`，W4A16 打包轴 B 维为 K/2，N 无 SDK 对齐检查 | 旧 Wiki L72-L256、L507-L572（`PY/ScaledGEMM.py`） |
| C++ `mctlassGemmScale<ElementA,LayoutA,ElementB,LayoutB,ElementC,LayoutC,ElementCompute,ArchTag=Sm80,FuseScale=NoScaleAsBs,NormalScale=Nothing>` | `ElementAccumulator` 固定 `int32_t`；`NormalScale` 不转发（死参数）；类型门：`ElementA!=ElementB` 仅 `bf16 × {int8,uint8}`（`pack_factor=1`→W8A16、`2`→W4A16），相等类型支持 int8/half/bf16/float/double；`is_gemm_supported` 仅接受 `GEMM_I8` 与 `TTT/NNN/TNT/TNN`；rule selector 针对 TTT/TNT/NNN/TNN，W8A16/W4A16 使用 `16x64x128`/`4x64x128`/`16x16x16`、2 stages、align 16；`operator()` 分支见 `:2407-2426` | `operator()` 返回 `Status`：不支持 dtype 返回 `kErrorInvalidDataType`；`run_w8a8` rule-selector miss 返回 `kErrorInvalidProblem`，末尾 else 返回 `kErrorNotSupported`；`get_workspace_size` header 路径返回 0；无 bf16×bf16、无 FP8 element 分支；定义 `ENABLE_TABLE_SELECTOR` 且表命中时 rule selector 被跳过 | 旧 Wiki L257-L417（`F/mctlass_gemm_scale.h:19-39,220-294,297-653,853-1070,1072-2405,2407-2426`） |
| 已编译 `libmctlassEx.so`（旧 Wiki 符号表） | `mctlassGemmScale` 36 个实例化全部 TNT（int8×int8、bf16×int8、bf16×bf16 等，Sm80/Sm86，`NormalScale=Nothing(4)`；其中 bf16×bf16 只经闭源 executor，不经 `mctlassGemmScale::operator()`）；W8A8 executors 2368 个符号无 AZP；W8A16 executor 内部 B 为反量化后的 bf16；W4A16 使用 `uint4b_t`/16x64x128/4x64x128；FP8 仅有 blockwise 系列；`ScaleBiasKind` 1100/1101/1110/1111/2100/2101/2110/2111 零实例化 | 无 TTT/TNN 的 `mctlassGemmScale` 实例化；无 4-bit B（`mctlassGemmScale`）与 `float_e4m3_t`；C API `get_arch()` 将 major*100+minor 映射为 1000-1099→枚举0、1500-1599→枚举1（1520→2）、1600-1699→3、1700-1799→4、其余→5；C API 仅枚举0→Dispatch<0>、枚举1/2→Dispatch<1>，≥3 返回 NOT_SUPPORTED；SDK 仅带 xcore1000/xcore1500 fatbin，C550 家族继承、C600 未测；这些是 3.8.2.6 二进制记录，不能直接外推 consumer wheel | 旧 Wiki L418-L487（`libmctlassEx.so` 符号扫描、`mctlassGemmScale`、`get_arch`） |
| 消费者 `cutlass_scaled_mm` / `ScaledGEMM` 调用面 | vLLM-MetaX `2b99eff7` `_python_api_ops.py:953-1010`：`cutlass_scaled_mm` 接受 bf16 或 fp16 输出，AZP 入口 `:992` 断言 B 两维为 16 倍数，plain 入口无该断言；SGLang `dab23465` `cutlass_mm.py:8-65` 在 MACA 拒绝非 bf16 输出（抛 `NotImplementedError`）并用 `ScaledGEMM`；`forward_mla.py:102-107,915-937` 为 MLA int8 BMM consumer | 消费者 pin 不同（本地核对 vLLM `2b99eff7`、SGLang `dab23465`；旧 Wiki 记录 `02de88f4`、`5e6ce8f9`）；实际 wheel 类型/输出语义须按部署版本验证；未做数值运行或性能测试 | 旧 Wiki L573-L656；本地 `vllm_metax/.../_python_api_ops.py`（2b99eff7）、SGLang `cutlass_mm.py`/`forward_mla.py`（dab23465） |

## 核心结论

- `mctlassEx.ScaledGEMM` 是闭源 `libmctlassEx.so` C API 的薄 Python dispatcher；header/binary 记录的主路径是 dense W8A8 TNT（A row-major (M,K) int8、B column-major (K,N) stride (1,K)、A scale (M,1)、B scale (1,N)、C bf16）；header 另列 TTT（B (N,K) stride (K,1)、B scale (N,1)），但 shipped symbol table 无 TTT 实例化。
- 分派仅按 dtype 名称与 `is_blockwise`：blockwise 分支只看 C==bfloat16，不检查 A/B dtype，忽略 bias/azp/azp_adj/group_size；W8A8 分支接受 int8/int8 或 fp8_e4m3/fp8_e4m3；W8A16=bf16/int8/bf16；W4A16=bf16/quint4x2/bf16；其它组合无 else，返回 None。
- 死参数/未验证路径：`use_fp8` 仅默认赋值从不读取，`layout*` 计算后未传；`NormalScale` 为 dead；非 blockwise FP8、AZP（azp/azp_adj 接受但 shipped 3.8.2.6 libmctlassEx.so 无 AZP epilogue 实例化）不能当作可用路径。
- 本地 consumer 核对：vLLM-MetaX `2b99eff7` `_python_api_ops.py:953-1010` 的 `cutlass_scaled_mm` 允许 bf16/fp16 输出，`cutlass_scaled_mm_azp` 在 :992 仅对 B 两维 %16 断言（plain entry 无此断言）；SGLang `dab23465` `cutlass_mm.py:8-13` 在 MACA 上拒绝非 bf16 输出（抛 NotImplementedError），:55-64 用 `ScaledGEMM`；`forward_mla.py:102-107,915-937` 是 MLA int8 BMM consumer。
- header manifest 确认 `mctlass/frontend_op/mctlass_gemm_scale.h` 与 `mctlassEx/mctlassEx.h` 存在；public 3d125cdd 两者都不存在（public 无 frontend_op 与 mctlassEx）。

## 适用条件与反例

- 调用前核对 layout/dtype/scale 轴与 B stride：TNT 需要 B 存储 (K,N) stride (1,K)、A scale (M,1)、B scale (1,N)；TTT 仅 header 列出、无 shipped 实例化，不能假设可用；真正的 (K,N) row-major B 会触发 size error。
- K%16==0 是 SDK C++ selector 硬条件；N 无 SDK 级 divisibility 检查，只有 vLLM AZP 入口在 :992 断言 B dims %16；每个调用点需自行保证 N 对齐。
- FP16 输出语义因 consumer 而异：vLLM 2b99eff7 的 `cutlass_scaled_mm` 断言允许 fp16，而 SGLang `dab23465` 的 `cutlass_mm.py` 在 MACA 上显式拒绝 fp16 输出（仅 bf16）；实际 wheel 能力需按安装版本验证。
- blockwise 分支不检查 A/B dtype，传入任意 A/B（如 bf16/int32）都会进入 `mctlass_fp8_blockwise_gemm`；bias/azp/azp_adj/group_size 被忽略。非 blockwise FP8 与 AZP 在 3.8.2.6 wheel 无匹配实例化，应检查报错/无操作而不是假定正确。
- C550 family-inherited 无测试；C600/xcore1500 有编译代码但无测试；无 C500 数值/性能结果，不给 preferred。

## 契约与变体核对

| contract | operator | match / pending / boundary | 说明 |
|---|---|---|---|
| `scaled-gemm-w8a8-dense` | `scaled-gemm-w8a8` | `match={"b_storage": ["column-major-kxn"], "grouping": "dense", "input_dtype": ["int8", "fp8-e4m3"], "layout": ["TNT"], "output_dtype": ["bf16"], "scale_a_axis": ["M"], "scale_b_axis": ["N"]}`; `pending=['azp', 'batch', 'output_initialization']`; boundary=Dense W8A8 only. Masked or contiguous grouped GEMM has different input semantics; use masked-grouped-gemm. The C++ header lists TTT/NNN/TNT/TNN; the shipped libmctlassEx symbol table lists only TNT mctlassGemmScale/executor instantiations, and the C API's descriptor mapping is undocumented, so a header layout listing is not a runtime guarantee. C550 is family-inherited (same xcore1000 target); no C550 test exists. | C = (A * scale_a) @ (B * scale_b) + bias; int32 accumulation, fp32 scales, bf16 output |

## 证据与验证边界

- 固定 manifest 确认 `mctlass/frontend_op/mctlass_gemm_scale.h` 与 `mctlassEx/mctlassEx.h` 存在；public 3d125cdd 本地确认无 frontend_op 与 mctlassEx。
- 旧 Wiki `wiki/api/mctlass-ex-scaled-gemm.md` 记录 SDK 3.8.2.6 Python wrapper、C API header、libmctlassEx.so 符号表/反汇编（2026-11-30）；SDK/闭源库未随仓分发。
- 本地 vLLM-MetaX 2b99eff7 `_python_api_ops.py:953-1010` 与 SGLang dab23465 `cutlass_mm.py:8-65`、`forward_mla.py:102-107,915-937` 已核对；cr1 5e6ce8f9 本地缺提交。
- 未做数值运行或性能测试；旧 Wiki 未记录 runtime 结果。
- 路径约定：文中 `SDK-3.8.2.6/...` 指旧 Wiki 记录的本机 MACA SDK 3.8.2.6 树（专有 headers/binaries 未随仓分发；文件存在性/哈希以固定 header manifest 为准）；`public-mcTlass-3d125cdd/...` 指本地 public mcTlass 3d125cdd；`old-source:` 指本仓本地不可用的旧来源路径；这些不等同于当前设备 MACA 3.10.1.11。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-ex-scaled-gemm.md#L1-L755)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：SDK 3.8.2.6 专有 headers 与闭源 libmctlassEx.so 未离线提供；symbol/反汇编结论来自旧 Wiki 记录，未在本仓重做二进制扫描；未做 C500/C550 数值测试；TNT positive/negative、TTT 缺实例化、AZP/FP8 non-blockwise 无实例化、K/N 对齐边界均未上机验证；本地 consumer 核对使用 vLLM 2b99eff7 与 SGLang dab23465；旧 Wiki pin 02de88f4/5e6ce8f9 未本地复核，且 vLLM 与 SGLang 对 fp16 输出的处理不同；C550/C600 未验证；无性能数据，不给 preferred。


## 详细技术参考（固定旧 Wiki 摘要与定位）

以下为固定旧 Wiki 对 SDK 3.8.2.6 / mctlassEx 0.1.1 的记录摘要；SDK 专有 headers 与闭源 libmctlassEx.so 未随仓分发，symbol/反汇编结论来自旧 Wiki，不能直接外推到 vLLM-MetaX 的 `0.1.1+metax3.10.1.3torch2.13` wheel。

- **调用与导入**：旧 Wiki 签名记录 `import torch` 后 `from mctlassEx import ScaledGEMM`（先导 torch，避免 libtorch 搜索路径错误）；`__call__` 无匹配 dtype 分支时返回 `None`；默认 `use_fp8` 等参数仅为死参数。见 `:83-152`。
- **已编译实例化**：旧 Wiki 的 `libmctlassEx.so` 符号表记录 `mctlassGemmScale` 36 个实例化，全部 `RowMajor,ColumnMajor,RowMajor`（TNT）、`NormalScale=Nothing(4)`，无 4-bit B、无 `float_e4m3_t`；W8A8 executors 2368 个符号无 AZP；W8A16 executor 内部 B 为反量化后的 bf16；W4A16 为 `uint4b_t`/16x64x128/4x64x128；FP8 仅有 blockwise 系列；列出的 `ScaleBiasKind` 1100/1101/1110/1111/2100/2101/2110/2111 零实例化，故 AZP 在本 build 不可用。见 `:418-463`。
- **架构边界**：Python blockwise 仅在 torch arch 80/86 时做 scale 转置；C API `get_arch()` 映射 `major*100+minor`：1000-1099→0（C500 家族含 C550/xcore1008/1089），1500-1599→1（1520→2），1600-1699→3 返回 `NOT_SUPPORTED`；SDK 只带 `xcore1000`/`xcore1500` fatbin，C550 按 family-inherited、C600 编了 Sm86 但无测试。见 `:464-487`。
- **Split-K/SBO**：`ScaledGEMM` 无 split-K 参数；2D 调用 batchsize=1 不做 split；SBO 不在 ScaledGEMM 中；独立的 `mctlass_splitk_parallel_gemm.h` frontend 不是 ScaledGEMM 的文档/实现。见 `:488-506`。
- **失败模式与布局**：旧 Wiki 列出了 `None` 返回、真 `(K,N)` row-major B 触发 size error、`is_blockwise=True`+非 bf16 C 可能落到后面 dtype 分支、`use_fp8` 无效、layout 计算后丢弃、AZP/非 blockwise FP8 无实例化、`get_gemm_type` 读未设 layout、`check_shape` 恒 true 等；W8A8 TNT 需要 B 逻辑 `(K,N)` stride `(1,K)`、A scale `(M,1)`、B scale `(1,N)`；TTT 仅 header 列出但 shipped binary 无实例化。见 `:507-572`、`:707-744`。


<details>
<summary>旧 Wiki 固定快照完整附录（原 stable 内容；点击展开）</summary>

## 详细技术参考（固定旧 Wiki 快照）

> **Verdict.** `mctlassEx.ScaledGEMM` is a thin Python dispatcher over the closed
> `libmctlassEx.so` C API. The header- and binary-documented path is dense W8A8
> TNT (A row-major `(M,K)` int8, B column-major `(K,N)` with stride `(1,K)`, A
> scale `(M,1)`, B scale `(1,N)`, C bf16); the header also lists TTT (B `(N,K)`
> stride `(K,1)` with B scale `(N,1)`), but the shipped symbol table has no TTT
> instantiation, so TTT is not a runtime-verified path. The dispatched-but-unbacked
> combinations (non-blockwise FP8,
> AZP) and the dead knobs (`use_fp8`, `layout`) are listed below. C550 is
> family-inherited; C600 has compiled Sm86/xcore1500 code but no test.

The machine-readable contract is `scaled-gemm-w8a8-dense` in the frontmatter.
`query.py --operator scaled-gemm-w8a8 --contract layout=TNT` returns this page.

## Contract routing

| Caller has | Use | Do not use |
|---|---|---|
| dense int8 A/B, C bf16, TNT, per-row A scale and per-column B scale | this API, W8A8 branch; B stores `(K,N)` with stride `(1,K)` | grouped/masked GEMM; BF16×BF16; TTT (header-listed, not instantiated) |
| dense int8 B, bf16 A, W8A16 | this API, W8A16 branch (`is_blockwise=False`) | W8A8 scale shapes |
| quint4x2 B, bf16 A, W4A16 | this API, W4A16 branch (`is_blockwise=False`) | W8A8/TTT |
| fp8 blockwise scales, batch 1 | this API, FP8 blockwise (`is_blockwise=True`) | W8A8 per-tensor path |
| fixed-tile masked/grouped experts | `api-mctlass-ex-masked-grouped-gemm` | this dense API |
| BF16×BF16 | `kernel-dense-gemm` candidates | this API (returns `None`) |

## Signature

```python
# Import torch first: mctlassEx loads libtorch, which is not on the default
# loader path in this environment. `import mctlassEx, torch` can fail with
# "libtorch.so not found"; `import torch; import mctlassEx` works.
import torch
from mctlassEx import ScaledGEMM

gemm = ScaledGEMM()
gemm(
    [M, N, K], A, B, C,
    scale_a, scale_b, bias,
    group_size=None, is_blockwise=False, use_fp8=False,
    is_scale_a_1d=False, is_scale_b_1d=False,
    scale_a_layout="k-major", scale_b_layout="k-major",
    azp=None, azp_adj=None,
)
```

`C` is usually bf16. `bias` may be `None`. For W8A16/W4A16, pass `scale_a=None`
and `scale_b` as bf16. `__call__` has no final `else` and no `return` on a
matched path except the blockwise branch: unmatched dtypes return `None`.

## Line-level map

| Symbol | Path:line | Tree | Role |
|---|---|---|---|
| `ScaledGEMM` | `SDK-3.8.2.6/wheel/site-packages/mctlassEx/ScaledGEMM.py:5` | wheel | class |
| docstring contract | `ScaledGEMM.py:6-138` | wheel | W8A8/W8A16/W4A16/FP8 tensor shapes and formulas |
| `__init__` | `ScaledGEMM.py:140-141` | wheel | creates `mctlassExInternalHandleWrapper` |
| `_update_config` | `ScaledGEMM.py:143-163` | wheel | copies kwargs; sets 9 defaults; uses `self.config` before it exists |
| `check_shape` | `ScaledGEMM.py:165-167` | wheel | TODO, always `True` |
| `check_device` / `get_gemm_type` | `ScaledGEMM.py:169-175` | wheel | unused; `get_gemm_type` reads an unset `self.layout` |
| `dtype_to_string` | `ScaledGEMM.py:177-180` | wheel | `str(dtype).split('.')[-1]`; maps `torch.quint4x2`→`quint4x2` |
| `__call__` | `ScaledGEMM.py:182-236` | wheel | dispatch; returns `None` on all non-blockwise hits and all misses |
| blockwise branch | `ScaledGEMM.py:207-221` | wheel | `is_blockwise` + C bf16 only; ignores A/B dtype and bias |
| arch guard | `ScaledGEMM.py:209-210` | wheel | `major*10+minor`; transpose scales only for 80/86 |
| W8A8 branch | `ScaledGEMM.py:222-226` | wheel | int8/int8 or fp8/fp8, C bf16 |
| W8A16 branch | `ScaledGEMM.py:228-231` | wheel | bf16/int8/bf16, scales from `scale_b` |
| W4A16 branch | `ScaledGEMM.py:233-236` | wheel | bf16/quint4x2/bf16, scales from `scale_b` |
| `mctlassGemmScale` | `SDK-3.8.2.6/include/mctlass/frontend_op/mctlass_gemm_scale.h:19-39` | SDK | C++ frontend class |
| template defaults | `mctlass_gemm_scale.h:35-37` | SDK | `Sm80`; `FuseScale=NoScaleAsBs`; `NormalScale=Nothing` (dead) |
| `kApNum` | `mctlass_gemm_scale.h:41` | SDK | 104-AP wave constant used by every rule selector |
| `ElementAccumulator` | `mctlass_gemm_scale.h:54` | SDK | fixed `int32_t` (`// TODO`) |
| `gemmDataType` / `gemmLayoutType` / `gemmKernel` | `mctlass_gemm_scale.h:58-120` | SDK | dtype, layout, and 34-kernel enums |
| `epilogueParams` | `mctlass_gemm_scale.h:127-151` | SDK | `scale_a,scale_b,bias,azp_adj,azp` pointers |
| `quantscaleParams` | `mctlass_gemm_scale.h:153-164` | SDK | `pack_factor,group_size,scale_b_quant` |
| `Arguments` | `mctlass_gemm_scale.h:166-216` | SDK | universal-mode/batched-strided argument carrier |
| `get_gemm_compute_type` | `mctlass_gemm_scale.h:220-249` | SDK | int8→I8; bf16+int8/uint8 with pack 1/2→WQUANT8/4; else unsupported |
| `get_gemm_layout_type` | `mctlass_gemm_scale.h:251-283` | SDK | 8 layout triples; `TTT/TNN/TNT/TTN/NNN/NNT/NTN/NTT` |
| `is_gemm_supported` | `mctlass_gemm_scale.h:285-294` | SDK | only `GEMM_I8`; layouts TTT/NNN/TNT/TNN |
| i8 TTT selector | `mctlass_gemm_scale.h:297-394` | SDK | K/N alignment + AP-util kernel choice |
| i8 NNN selector | `mctlass_gemm_scale.h:396-399` | SDK | transposes M/N, reuses TTT |
| i8 TNT selector | `mctlass_gemm_scale.h:401-648` | SDK | K%16 + 5 fast bands + normal + two-tile |
| i8 TNN selector | `mctlass_gemm_scale.h:650-653` | SDK | transposes M/N, reuses TNT |
| W8A16 selectors | `mctlass_gemm_scale.h:655-683` | SDK | K%16; group rule; one kernel each |
| W4A16 selectors | `mctlass_gemm_scale.h:685-713` | SDK | K%16; group rule; one kernel each |
| `gemm_kernel_selector` | `mctlass_gemm_scale.h:715-757` | SDK | I8 by 4 layouts; WQUANT8/4 TNT only |
| `run_w8a16` | `mctlass_gemm_scale.h:853-959` | SDK | `gemmConfig<bf16,int8,...>`; 16x64x128 block |
| `run_w4a16` | `mctlass_gemm_scale.h:961-1070` | SDK | `gemmConfig<bf16,uint4b_t,...>`; 16x64x128 block |
| `run_w8a8` | `mctlass_gemm_scale.h:1072-2405` | SDK | table selector then 34 rule-selected branches |
| `operator()` | `mctlass_gemm_scale.h:2407-2426` | SDK | compile-time dispatch; rejects FP8 element types |
| C API status/order/dtype enums | `SDK-3.8.2.6/include/mctlassEx/mctlassEx.h:9-92` | SDK | status 0-10; order; `INT8=1,BF16=2,FP32=3,FP8=5` |
| C API epilogue enum | `mctlassEx.h:100-124` | SDK | `DEFAULT..BIAS_PERGROUP=18`, blockwise `100/101` |
| C API desc attributes | `mctlassEx.h:141-166` | SDK | compute/scale pointers/orders/epilogue/azp/group/split-K |
| `mctlassExUniversalGemmBasic` | `mctlassEx.h:284-295` | SDK | C entry point used by all three ScaledGEMM dtype paths |
| Python→C ABI | `mctlassExIn.cpython-312-x86_64-linux-gnu.so`, symbols `mctlass_w8a8_scaled_mm_azp`, `mctlass_w8a16_scaled_mm`, `mctlass_w4a16_scaled_mm`, `mctlass_fp8_blockwise_gemm` | binary | pybind wrappers; build path `wheel-build-path:library/mcTlassEx/python_ex/src/mctlassEx_python_interface.h` is embedded but not shipped |
| `GemmUniversalDispatch<0/1>` | `libmctlassEx.so`, `libmctlassEx.so` symbols | binary | C API arch dispatch; no source shipped |

## Python dispatch mechanism

`__call__` resets `self.config = {}` on every call (`:188`), then
`_update_config(**kwargs)` copies the call's kwargs and fills defaults
(`:146-163`). `_update_config` writes through `self.config[k] = v` at `:145`,
which means calling it directly before `__call__` raises `AttributeError`;
only `FusedMoeGEMM._update_config` creates the dict itself.

The selector order is a single `if/elif` chain, and the branch predicate is
only dtype names plus `is_blockwise`:

1. `if self.config["is_blockwise"]:` (`:207`) and `type_c == "bfloat16"`
   (`:208`). There is **no check of `type_a` or `type_b`**. Any A/B dtype,
   including bf16/int8/int32 tensors, is passed to
   `mctlass_fp8_blockwise_gemm` when C is bf16. `bias`, `azp`, `azp_adj` and
   `group_size` are ignored on this branch.
2. `elif (type_b=="int8" and type_a=="int8" and type_c=="bfloat16") or
   (type_a=="float8_e4m3fn" and type_b=="float8_e4m3fn" and type_c=="bfloat16")`
   (`:222-223`). Note the operand order differs between the two halves of the
   `or`; the predicate is still symmetric in A/B. The same C function
   `mctlass_w8a8_scaled_mm_azp` is called for int8 and fp8.
3. `elif type_b=="int8" and type_a=="bfloat16" and type_c=="bfloat16"`
   (`:228`).
4. `elif type_b=="quint4x2" and type_a=="bfloat16" and type_c=="bfloat16"`
   (`:233`).
5. No `else`. Every miss returns `None` (`:236`). `is_blockwise=True` with
   `type_c != "bfloat16"` also falls through the chain and normally returns
   `None`; if A/B happen to match a later branch it takes that branch instead.

`use_fp8` is dead: it is defaulted at `:152-153` and never read again. FP8 is
selected only by dtype (`float8_e4m3fn`) and by `is_blockwise`. `layout_a`,
`layout_b`, `layout_c`, and the concatenated `layout` (`:191-194`) are computed
and never passed anywhere; the C ABI receives tensors and derives descriptors
from shape/stride. `batchsize = 1 if B.dim()==2 else B.shape[0]` (`:195`) is
used only by the blockwise call.

`stream = torch.cuda.current_stream().cuda_stream` (`:187`) is computed for
every call, but the blockwise pybind symbol
`mctlass_fp8_blockwise_gemm(at::Tensor,at::Tensor,at::Tensor&,at::Tensor,at::Tensor,
int,int,int,int,bool,bool,bool,bool)` has no stream parameter; the wrapper
fetches `c10::cuda::getCurrentCUDAStream(device)` itself (binary). The
W8A8/W8A16/W4A16 symbols take a trailing `unsigned long stream` and receive the
Python current-stream value.

There is no dtype, device, K-alignment or shape validation in Python beyond
`check_shape` (`:204-205`, always `True`). Validation is in the pybind layer
and the C API selector.

## FP8 blockwise branch (Python + wrapper)

- Requires `is_blockwise=True` and C bf16; A/B are not checked in Python.
- `arch = torch.cuda.get_device_properties(0).major*10 +
  torch.cuda.get_device_properties(0).minor` (`:209`) always queries device 0,
  not the tensors' device.
- If `arch == 80 or arch == 86` (`:210`) and `scale_a_layout`/`scale_b_layout`
  are not `"k-major"`, the Python layer transposes the last two dims and makes
  the scale contiguous (`:211-216`); this is a real data copy and cost.
- Arguments to the C ABI: `A,B,C,scale_a,scale_b,M,N,K,batchsize,
  is_scale_a_1d,is_scale_b_1d,is_scale_a_k_major,is_scale_b_k_major`
  (`:217-220`). `is_scale_a_1d` is documented 1D-only; `is_scale_b_1d`
  selects 1D1D vs 1D2D.
- Binary: the pybind wrapper builds A/B/C layout descriptors (FP8 for A/B,
  BF16 for C), sets `A_SCALE_TYPE`/`B_SCALE_TYPE = FP32`,
  `A_SCALE_ORDER`/`B_SCALE_ORDER` from the two k-major flags, and
  `EPILOGUE_TYPE` = 0 when `is_scale_a_1d` is false, 100 when
  `is_scale_a_1d && is_scale_b_1d`, 101 when `is_scale_a_1d && !is_scale_b_1d`
  (`mctlassEx.h:121-122`). A 2D A scale is silently sent as epilogue type 0,
  not rejected.
- Binary kernel set: `mctlassBlockwiseGemm<float_e4m3_t,RowMajor,
  float_e4m3_t,ColumnMajor,bf16,RowMajor,float,Sm80|Sm86,ScaleBlockwiseKind
  0|10>`. No per-tensor FP8 `mctlassGemmScale` is instantiated.

## W8A8 / W8A16 / W4A16 branch semantics

| Python branch | Python predicate | C ABI call | C++ header dispatch |
|---|---|---|---|
| W8A8 | B int8, A int8, C bf16 | `mctlass_w8a8_scaled_mm_azp(A,B,C,scale_a,scale_b,bias,azp_adj,azp,stream)` | `mctlassGemmScale::operator()` int8+int8 → `run_w8a8` |
| W8A8 FP8 | A fp8, B fp8, C bf16 | same C function | none: `get_gemm_compute_type` has no float_e4m3 branch; `operator()` has no FP8 element branch |
| W8A16 | B int8, A bf16, C bf16 | `mctlass_w8a16_scaled_mm(A,B,C,scale_b,bias,group_size,stream)` | bf16+int8 pack_factor=1 → `run_w8a16` |
| W4A16 | B quint4x2, A bf16, C bf16 | `mctlass_w4a16_scaled_mm(A,B,C,scale_b,bias,group_size,stream)` | bf16+int8/uint8 pack_factor=2 → `run_w4a16` |

`scale_a` is ignored by the W8A16/W4A16 branches (the C ABI has no scale_a
parameter). `pack_factor` is carried in `quantscaleParams` and is the only
switch between W8A16 and W4A16 inside the C++ header. Bias is optional; the
pybind wrappers type-check `bias->size(0)==N` (2D) or the per-expert/batch
dimension and `bias.dtype()==c.dtype()`.

### W8A16/W4A16 group-size rule

Both C++ selectors use identical conditions
(`mctlass_gemm_scale.h:668-683` and `:698-713`):

```cpp
if (K % 16) return GEMM_NOT_SUPPORTED;
if (group_size > 128 || group_size % 16) return GEMM_NOT_SUPPORTED;
```

`gemm_kernel_selector` (`:731-755`) treats `group_size <= 0` as per-channel
and a positive value as group-wise, then requires `GEMM_TNT`. Thus
`group_size=None` (optional nullopt) and `group_size=0` are per-channel;
`group_size=128` is group-wise; `group_size=16` is accepted although the
docstring only advertises 128; `group_size=24` is rejected. Per-channel and
group-wise each map to a single 16x64x128 kernel in the header.

## C++ header contract (`mctlassGemmScale`)

### Template and compile-time state

```cpp
template<typename ElementA_, typename LayoutA_,
         typename ElementB_, typename LayoutB_,
         typename ElementC_, typename LayoutC_,
         typename ElementCompute_,
         typename ArchTag_ = mctlass::arch::Sm80,
         scaleType::ScaleBiasKind FuseScale = scaleType::NoScaleAsBs,
         scaleType::Kind NormalScale = scaleType::Nothing>  // (not use now)
class mctlassGemmScale;
```

`NormalScale` is never forwarded (`:37`, `epilogue_output_op_config.h:16`).
`ElementAccumulator` is fixed to `int32_t` (`:54`). The class supports only
the code paths in `operator()`; the bf16/bf16 instantiations discussed below
are reachable only through the closed C API executor, not through
`mctlassGemmScale::operator()`.

### Type and layout gates

`get_gemm_compute_type` (`:220-249`):

- `ElementA != ElementB`: only `ElementA == maca_bfloat16 && ElementB in
  {int8_t,uint8_t}` is considered; `pack_factor==1` → `GEMM_WQUANT8_ABF16`,
  `pack_factor==2` → `GEMM_WQUANT4_ABF16`, anything else unsupported.
- equal types: int8→I8, half→FP16, bf16→BF16, float→FP32, double→FP64; all
  other types unsupported.

`get_gemm_layout_type` (`:251-283`) maps the 2×2×2 enum to
`TTT/TTN/TNT/TNN/NTT/NTN/NNT/NNN`; a non-Row/Column layout is unsupported.
`is_gemm_supported` (`:285-294`) rejects every compute type except `GEMM_I8`
and every layout except `TTT/NNN/TNT/TNN`. Therefore the header's W8A8 entry
accepts TTT and TNN, but the installed binary lists no TTT/TNN instantiations.
The C API's descriptor mapping is not documented, so a missing symbol is not a
Python-level rejection and a header layout listing is not a runtime guarantee.

### Rule selectors (used when the table selector misses or is absent)

- `gemm_i8_ttt_kernel_selector` (`:297-394`): `K%16==0` and `N%16==0` enables
  the 32x64/32x128/32x512/128x256 candidates; `K%16==0 && N%8==0` enables
  32x128; `K%16==0 && N%4==0 && N%8!=0` returns `GEMM_I8_TT_128X256X128`;
  `K%8==0 && K%16!=0` requires `N%8==0` and returns 32x128; all other K/N
  return unsupported. It then computes AP-util ratios with `kApNum=104`
  (`:332-345`) and selects by fixed thresholds (`:347-392`).
- `gemm_i8_nnn_kernel_selector` (`:396-399`) swaps M/N and reuses TTT.
- `gemm_i8_tnt_kernel_selector` (`:401-648`): only `K%16==0` is required; N
  has no alignment predicate. Fast bands in order (`:454-534`):
  `ap_utils_16x32==1→16X32X256`, `32x32==1→32X32X256`,
  `16x64==1→16X64X256`, `32x64==1→32X64X256`,
  `16x128==1` (if `blk_16x128>104` then 32x96/64x64/32x128/64x96 in that
  order, else 16x128; else 16x96 if it fits), `64x64==1→64X64X256`,
  `32x128==1` (64x96 → 64x128 two-role → 32x128; else 32x96/32x128),
  `blk_64x96<=104→64x96`, `64x128==1` with `K>=4096`→
  `128X128X256`, `K>=1024`→`64X128X256_64X32X256`, else
  `64X128X256_32X64X256`; `128x128x128==1` with `K>=2560`→
  `128X128X256` else `128X128X128`.
  Normal selector (`:537-594`): `M<=16`/`M<=32`/`M<64`/`M==64`/else. The
  `M<=16` and `M<=32` ratio comparisons (`:539`, `:546`) are dead: the
  following unconditional assignments (`:543-544`, `:550-551`) overwrite them
  with 16x128/32x128. Post-fixes: 128x128x128→128x128x256 when `K>=2560`
  (`:578-583`); 64x64→64x128 when `ap_utils_64x128<=ap_utils_64x64`, with
  `K>=1024` selecting `64X128X256_64X32X256` else
  `64X128X256_32X64X256` (`:584-593`).
  Two-tile selector (`:596-645`): only when `batchsize==1` and the tail block
  count leaves `tail_ratio>1`. `tail_blk_num = selected_blk_num % 104`,
  `execute_times = ceil(selected_blk_num/104)`. Large M with
  `M>=1280 && execute_times>=10` keeps the big kernel (`:605-606`,
  `:616-617`). Otherwise 128x128x128/128x128x256 pair with 64/32/16 x128x256
  small tiles by `tail_ratio` 4/8; 64x128 two-role kernels become
  `..._AND_16X128X256` or `..._AND_32X128X256`; 64x64x256 becomes
  `..._AND_16X64X256` or `..._AND_32X64X256`.
- `gemm_i8_tnn_kernel_selector` (`:650-653`) swaps M/N and reuses TNT.
- The `gemmKernel` enum has 4 TT, 14 TN single-tile, 12 two-tile and 4 quant
  kernels (`:82-120`). `GEMM_I8_TN_32X128X256`, `GEMM_I8_TN_32X128X128` and
  `GEMM_I8_TN_128X128X128_64` are declared but never selected by the rule
  selectors; `run_w8a8` has branches for the first two and no branch for the
  last.

### `run_w8a8` branch table

`run_w8a8` (`:1072-2405`) first calls `is_gemm_supported`, then optionally
uses the table selector:

```cpp
#ifdef ENABLE_TABLE_SELECTOR
  auto gemm_op = SelectorType::get_gemm_op(args.problem_size, args.batch_count);
  ...
  if (find_kernelkey) return Status::kSuccess;
#endif
```

(`:1081-1108`). If the table returns `std::monostate`, it falls through to the
rule selector; if a table kernel is found, the rule selector below is skipped.
The shipped `libmctlassEx.so` contains `table_selector.cpp`/`rule_selector.cpp`
symbols, so the table path exists in the built library.

On a rule-selector miss, `run_w8a8` returns `Status::kErrorInvalidProblem`
(`:1120-1122`). Every single-tile branch builds
`gemmConfig<ElementA,LayoutA,ElementB,LayoutB,ElementC,LayoutC,int32_t,ArchTag,
Block,Warp,16x16x16,LinearCombinationScaleConfig<int32_t,ElementCompute,
ElementOutput,4,kScale>,Stages,AlignA,AlignB>`; every two-tile branch builds
`gemmTwoTileConfig` with big/small block+warp. `kScale` is the template
`FuseScale` and every branch uses `Count=4`.

| Kernel | Line | Block (M,N,K) | Warp | Stages | Align A/B |
|---|---|---|---|---|---|
| `TT_32X64X128` | 1123 | 32,64,128 | 16,64,128 | 4 | 16/16 |
| `TT_32X128X128` | 1164 | 32,128,128 | 8,128,128 | 2 | 8/8 |
| `TT_32X512X128` | 1205 | 32,512,128 | 32,128,128 | 2 | 16/16 |
| `TT_128X256X128` | 1246 | 128,256,128 | 128,64,128 | 8 | 16/4 |
| `TN_16X32X256` | 1287 | 16,32,256 | 4,32,256 | 2 | 16/16 |
| `TN_32X32X256` | 1328 | 32,32,256 | 8,32,256 | 2 | 16/16 |
| `TN_16X64X256` | 1369 | 16,64,256 | 4,64,256 | 2 | 16/16 |
| `TN_16X96X256` | 1410 | 16,96,256 | 4,96,256 | 2 | 16/16 |
| `TN_32X96X256` | 1451 | 32,96,256 | 8,96,256 | 2 | 16/16 |
| `TN_64X96X256` | 1492 | 64,96,256 | 16,96,256 | 2 | 16/16 |
| `TN_16X128X256` | 1533 | 16,128,256 | 16,32,256 | 2 | 16/16 |
| `TN_32X64X256` | 1574 | 32,64,256 | 8,64,256 | 2 | 16/16 |
| `TN_32X128X256` | 1615 | 32,128,256 | 32,32,256 | 2 | 16/16 |
| `TN_64X64X256` | 1656 | 64,64,256 | 16,64,256 | 2 | 16/16 |
| `TN_64X128X256_32X64X256` | 1697 | 64,128,256 | 32,64,256 | 2 | 16/16 |
| `TN_64X128X256_64X32X256` | 1738 | 64,128,256 | 64,32,256 | 2 | 16/16 |
| `TN_128X128X128` | 1779 | 128,128,128 | 64,64,128 | 2 | 16/16 |
| `TN_128X128X256` | 1820 | 128,128,256 | 64,64,256 | 4 | 16/16 |
| 12 two-tile kernels | 1861-2400 | big/small shapes in source | — | 2 | 16/16 |

`run_w8a8` ends with `else return Status::kErrorNotSupported` (`:2401-2403`).

### W8A16/W4A16 execution

`run_w8a16` (`:853-959`) and `run_w4a16` (`:961-1070`) select first, check
`gemm_compute_type` and `gemm_kernel != NOT_SUPPORTED`, then build
`gemmConfig<maca_bfloat16, LayoutA, int8_t|uint4b_t, LayoutB, ElementC,
LayoutC, float, ArchTag, GemmShape<16,64,128>,
GemmShape<4,64,128>, GemmShape<16,16,16>,
LinearCombinationScaleConfig<float,ElementCompute,ElementOutput,4,kScale>,
2,16,16[,true]>`. The final `true` is `IsGroupWiseQuant` for group-wise
(`:936`, `:1044`); per-channel omits it. The epilogue params passed to the
kernel are `{nullptr,nullptr,bias}` and the quant params
`{pack_factor,group_size,scale_b_quant}` (`:894-912`, `:937-955`,
`:1002-1020`, `:1045-1063`). W4A16 always uses `uint4b_t` for B in this
header, independent of the `ElementB` template parameter.

`operator()` (`:2407-2426`):

```cpp
if constexpr (is_same<ElementA,bf16> && (is_same<ElementB,int8_t> || is_same<ElementB,uint8_t>)) {
    if (pack_factor==1) return run_w8a16(...);
    else if (pack_factor==2) return run_w4a16(...);
    else return Status::kErrorInvalidDataType;
} else if constexpr (is_same<ElementA,int8_t> && is_same<ElementB,int8_t>) {
    return run_w8a8(...);
} else return Status::kErrorInvalidDataType;
```

There is no `float_e4m3_t` branch and no bf16×bf16 branch. `get_workspace_size`
returns 0 (`:849-851`) on the header path.

## What the shipped binary actually instantiates

The closed 3.8.2.6 `libmctlassEx.so` (needed by the extension; C API entry
`mctlassExUniversalGemmBasic`) is the implementation behind the Python call.
Its symbol table exposes the concrete template sets. This is the installed-SDK
binary, not the vLLM-MetaX consumer wheel `0.1.1+metax3.10.1.3torch2.13`; do
not transfer these instantiations to that wheel without a symbol scan:

- `mctlassGemmScale` — exactly 36 instantiations:
  - int8×int8, `FuseScale` ∈ {0,1,10,11,100,101,110,111}, Sm80 and Sm86 (16);
  - bf16×int8, `FuseScale` ∈ {-1,122}, Sm80 and Sm86 (4);
  - bf16×bf16, the same 8 codes, Sm80 and Sm86 (16).
  All use `RowMajor, ColumnMajor, RowMajor` (TNT) and `NormalScale=Nothing(4)`.
  There is **no** `mctlassGemmScale` with a 4-bit B element and **no**
  `float_e4m3_t` element.
- Dense W8A8 executors:
  `mctlassUniversalGemmW8A8ScaleExcutorOp<GemmUniversalOperator<int8,RowMajor,
  int8,ColumnMajor,bf16,RowMajor,int,Sm80|Sm86,Block,Warp,16x16x16,
  MacaLinearCombinationScale<int,4,float,bf16,kind,...>,Swizzle,Stages,16,16,
  false>>`, with the same 8 non-AZP scale codes. 2368 symbols (tile/stage
  variants), no AZP code.
- W8A16 executors: `mctlassUniversalGemmW16A16ScaleExcutorOp<
  GemmUniversalOperator<bf16,RowMajor,bf16,ColumnMajor,bf16,RowMajor,float,
  Sm80|Sm86,128x128x64,64x64x64,16x16x16,
  MacaLinearCombinationScale<float,4,float,bf16,kind,...>,Swizzle,2,16,16,
  false|true>>` — the B operand inside this executor is bf16 (dequantized),
  and the `true/false` tail is the group-wise flag.
- W4A16 executors: `mctlassUniversalGemmWQuantA8ScaleExcutorOp<
  GemmUniversalOperator<bf16,RowMajor,uint4b_t,ColumnMajor,bf16,RowMajor,
  float,Sm80|Sm86,16x64x128,4x64x128,16x16x16,
  MacaLinearCombinationScale<float,4,float,bf16,(-1|122),...>,Swizzle,
  2,16,16,false|true>>`.
- FP8: only `mctlassBlockwiseGemm<float_e4m3_t,...,ScaleBlockwiseKind 0|10>`,
  `mctlassBlockwiseContiguousGroupedGemm`, and
  `mctlassBlockwiseMaskedGroupedGemm`. No non-blockwise FP8 GEMM.
- AZP: zero instantiations with `ScaleBiasKind` 1100, 1101, 1110, 1111, 2100,
  2101, 2110 or 2111 anywhere in the library; even the enum-name strings are
  present only as type names. Passing `azp`/`azp_adj` therefore cannot reach a
  built AZP epilogue in this SDK.

Consequence: a non-blockwise FP8 call (A/B `float8_e4m3fn`, C bf16,
`is_blockwise=False`) is accepted by Python at `:222-223` and by the pybind
dtype check, but has no matching kernel family; and `bias` on the W8A16/W4A16
executor path is the `122`/`ScaleOnlyBias` epilogue, while the quant scaling is
applied by the executor, not by `MacaLinearCombinationScale`.

## C550/C600 and architecture boundaries

- Python blockwise normalization uses torch properties
  `major*10+minor`: on this C500 host torch reports `major=8, minor=0`, so
  `arch=80` and the transpose branch is taken. The source comment at `:210`
  labels 86 as C600. This is the only Python arch branch; every other path is
  arch-agnostic at the Python level.
- The C API implementation (`libmctlassEx.so`, `get_arch()`) uses raw MACA
  `mcGetDeviceProperties`: `major*100+minor` is mapped to an internal enum:
  1000-1099→0 (C500 family, includes C550 and xcore1008/1089),
  1500-1599→1 except 1520→2, 1600-1699→3, 1700-1799→4, else 5.
- `mctlassExUniversalGemmBasic`, `mctlassExFuseMoeGemmBasic` and
  `mctlassExHcPrenormGemmBasic` share the same gate: enum 0 →
  `Dispatch<0>` (Sm80 instantiations); enum 1 or 2 → `Dispatch<1>` (Sm86
  instantiations); enum ≥3 → `MCTLASS_EX_STATUS_NOT_SUPPORTED` (5). Thus the
  ScaledGEMM C API rejects xcore1600 and later but accepts xcore1000 and
  xcore1500/1520.
- The package ships device fatbins
  `SDK-3.8.2.6/lib/mctlassEx_xcore1000.mcfb` and
  `SDK-3.8.2.6/lib/mctlassEx_xcore1500.mcfb` only; there is no xcore1008,
  xcore1089 or xcore1600 mctlassEx fatbin. C550 has no separate target/blob;
  treat it as xcore1000 family-inherited. C600 code is compiled (Sm86) but has
  no local test.

## Split-K, SBO, and modes

- `ScaledGEMM` exposes **no split-K knob**. The C++ header has no
  `split_k_slices` in `Arguments`. The device `MacaGemmUniversalBase` does use
  `args.batch_count` as a K-split count when `mode == kGemm`
  (`maca_gemm_universal_base.h:91-99`): `gemm_k_size =
  round_up(ceil_div(K,batch_count), kAlignK)`. Python passes `batchsize` (1 for
  2D) into the C ABI, so 2D calls have no split; 3D calls use batched mode.
  Do not infer a performance split-K policy from this.
- `SBO` (single batch overlap) is not part of ScaledGEMM. The only SBO surface
  in the SDK is `MCTLASS_EX_DESC_SINGLE_BATCH_OVERLAP = 16`
  (`mctlassEx.h:158`) and the masked-grouped kernel-M docstring; no Python
  ScaledGEMM argument maps to it.
- `mctlass_splitk_parallel_gemm.h` is a separate Ex frontend
  (`macaMctlassGemmSplitkParallel`) that computes `split_k_slices` from a
  104-AP wave heuristic (`:363-400`) and only implements FP16/BF16
  TT/TN/NT/NN. It is not referenced by `ScaledGEMM.py` and does not document
  ScaledGEMM.

## Invariants

1. Match one Python dtype branch exactly; otherwise the call is a silent
   no-op (`None`). In particular BF16×BF16 always returns `None` even though
   bf16/bf16 `mctlassGemmScale` instantiations exist for the W16A16 executor.
2. In the header, W8A8 lists TNT and TTT, and each storage pairs with its own
   scale axis: TNT is logical `(K,N)` with stride `(1,K)` and B scales `(1,N)`;
   TTT is stored `(N,K)` with stride `(K,1)` and B scales `(N,1)`. Only TNT is
   instantiated in the shipped library. The Python `layout` string is not used;
   the pybind derives layout from strides. A true `(K,N)` row-major B raises a
   size error. K%16 is a hard rule; M is free; the SDK checks no N divisibility.
3. `K % 16 == 0` for W8A8 int8, W8A16 and W4A16. No N divisibility is checked
   by the SDK Python or header selectors. The vLLM-MetaX AZP entry asserts
   `b.shape[0] % 16 == 0 and b.shape[1] % 16 == 0`
   (`_python_api_ops.py:992`); the plain `cutlass_scaled_mm` entry has no
   alignment assert. W4A16's `pack_factor` must be 2 and the packed K axis
   must be `K/2`.
4. Scales: W8A8 `scale_a` fp32 per-row `(M,1)`, `scale_b` fp32 per-column
   `(1,N)` (or the documented batched/`(N,1)` equivalents); W8A16/W4A16
   `scale_b` bf16 per-channel `(N,)` or group-wise `(N,K/group_size)`.
5. `bias` dtype must equal `C.dtype()`; the pybind wrapper checks the size and
   dtype but not device or stride.
6. Do not rely on `azp`/`azp_adj` or non-blockwise FP8 in this build; neither
   has a kernel instantiation.
7. The blockwise branch requires batch 1 and a 1D A scale; a 2D A scale is
   silently mapped to epilogue type 0.
8. `C` must not alias A/B and is overwritten; there is no beta/source input in
   these paths.
9. Import `torch` before `mctlassEx` (libtorch load order).

## Failure modes

| Symptom | Cause | Evidence |
|---|---|---|
| `None` returned, no kernel | dtype combination not matched by `:222/:228/:233`; `is_blockwise` false with C not bf16 | `ScaledGEMM.py:222-236`; no `else` |
| Size error from pybind | true `(K,N)` row-major B: `Expected c.size(1)==b.size(0)` | pybind check (binary strings) |
| `None` or silent wrong path | `is_blockwise=True` with C not bf16 falls out of the first `if` and may match a later dtype branch | `ScaledGEMM.py:207-236` |
| No effect | `use_fp8` never read after default | `ScaledGEMM.py:152-153` |
| Wrong pointer interpretation | `layout` computed and dropped; scale layouts only normalized for arch 80/86 | `ScaledGEMM.py:191-194`, `:209-216` |
| AZP silently unused/error | no `ScaleBiasKind` 1100..2111 instantiation in `libmctlassEx.so` | binary symbol scan |
| FP8 per-tensor error/no kernel | only blockwise FP8 kernels exist | binary `mctlassBlockwiseGemm` only |
| Wrong device stream | blockwise wrapper uses the tensor device's current stream, ignoring Python's `stream` local; other branches use Python's current stream | pybind symbol signature; `ScaledGEMM.py:187` |
| `AttributeError` on `self.config` | calling `_update_config` directly before `__call__` | `ScaledGEMM.py:143-145` |
| `get_gemm_type` fails | reads unset `self.layout` | `ScaledGEMM.py:174-175` |
| `ValueError("Error input shape")` never raised | `check_shape` is `return True` | `ScaledGEMM.py:165-167`, `:204-205` |
| Compile-time mismatch on C++ direct use | bf16×bf16, FP8 or AZP element/scale kind has no `operator()` branch | `mctlass_gemm_scale.h:2407-2426` |
| Uninitialized `azp_adj`/`azp` | the bias-only `epilogueParams` ctor (`:149-150`) leaves both pointers unset | `mctlass_gemm_scale.h:149-150` |
| Table selector hides rule changes | if `ENABLE_TABLE_SELECTOR` is defined and the table hits, the rule selector is bypassed | `mctlass_gemm_scale.h:1081-1108`; binary `table_selector.cpp` |

pybind-level checks that do exist (binary strings from the wrapper, no shipped
source line): A/B must both be int8 or both `float8_e4m3fn`; `a_scales` and
`b_scales` must be `float32`; dims must be 2 or 3; A/C must have unit
last-stride and B must have unit stride in one of its two axes; `azp` size 0
must equal M; `azp_adj` sizes must match B. W8A16 additionally requires
A bf16, B int8, `b_scales` bf16; W4A16 requires A bf16, B `kQUInt4x2`,
`b_scales` bf16, and A's K equal to `2*B.size(2)`.

## W8A8 layout contract (header-derived)

The C++ header lists TTT/NNN/TNT/TNN for W8A8, and the Python wrapper does not
validate the layout. TNT expects B logical `(K,N)` with stride `(1,K)` and B
scales `(1,N)`; TTT expects B stored `(N,K)` with stride `(K,1)` and B scales
`(N,1)`. A true `(K,N)` row-major B is rejected by pybind with
`Expected c.size(1)==b.size(0) && a.size(1)==b.size(1)`. These are header and
binary facts; no runtime probe is retained in this wiki.

## Consumer use (vLLM-MetaX, pinned `02de88f4`)

Call chain on `PlatformEnum.OOT`: `init_int8_linear_kernel` ->
`MctlassScaledMMLinearKernel` (`registry/linear_kernels/int8.py:27-32,69-73`,
asserted in `tests/kernels/quantization/test_cutlass_scaled_mm.py:27-33`) ->
`apply_weights` (`int8.py:40-66`) -> `_python_api_ops.cutlass_scaled_mm` /
`cutlass_scaled_mm_azp` (`_python_api_ops.py:953-1006`) ->
`torch.ops.vllm.mctlassEx_w8a8_scaled_mm_azp` (`:342-400`) ->
`mctlassEx.ScaledGEMM` (`:21-32`).

| Element | Consumer value | Locator |
|---|---|---|
| A | `x_q` int8 `(M,K)` row-major from `ops.scaled_int8_quant` | `int8.py:46-48` |
| B | post-load weight `(K,N)` stride `(1,K)`; `b.T.contiguous().T` at the call site is view-only and keeps TNT storage | `_python_api_ops.py:366` |
| scales | A 1D -> `(M,1)`; B `(N,1)` -> `.T` `(1,N)` | `_python_api_ops.py:359-362` |
| bias | `(N,)` -> `(1,N)`; dtype must equal output | `:353-354,:962` |
| output | `(M,N)` bf16 or fp16 | `:352,:961,:993` |

Consumer corrections and risks:

1. **N alignment is AZP-only in the consumer.** `_python_api_ops.py:992`
   asserts both B dims are multiples of 16 in `cutlass_scaled_mm_azp`; the
   plain `cutlass_scaled_mm` entry has no alignment assert. The SDK selects on
   K%16 only, so a caller that relies on N alignment must enforce it.
2. **FP16 is accepted but not exercised by the recorded consumers.** The
   consumer admits bf16 or fp16 output (`:961,:993`), while the MACA call sites
   in this snapshot pass bf16. The upstream
   port record marks FP16 output and asymmetric-without-bias as failures
   (`tests/upstream_test_ports.toml:295-300`).
3. **AZP is used but unproven on the consumer wheel.** The consumer pin is
   `mctlassEx==0.1.1+metax3.10.1.3torch2.13` (`requirements/maca_private.txt:25`)
   with `torch==2.13.0+metax3.10.1.3` (`:9`), not the 3.8.2.6 evidence line.
   The 3.8.2.6 binary has no AZP epilogue instantiation; whether the 3.10.1.3
   wheel does is unverified and must be re-tested before calling AZP
   supported.
4. **Import failure is not fail-fast.** `_python_api_ops.py:21-32` suppresses
   `ImportError`; a missing or ABI-mismatched wheel imports cleanly and fails
   at the first real call on an `assert`.

**Not an mcoplib consumer (deep2 c06).** No file under mcoplib at `39511c53`
calls `mctlassGemmScale` or `mctlassEx.ScaledGEMM`. Its three scale-bearing
artifacts use other surfaces: `op/sglang/include/gemm_tn_configure.h:68-95`
uses Base `MacaDefaultMaskedGroupedGemm` +
`MacaMaskedGroupedGemmAdapter` with
`MacaLinearCombinationScale<int32_t,4,float,bf16,ScaleAvBv>`;
`op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu:33-43` uses Ex
`mctlassContiguousGroupedGemm<...,ScaleAvBv>`; and
`op/sglang/csrc/moe/moe_fused_w4a16_cuda.cu:26-35` uses Ex `mctlassMoeGemm`.
Only the `ScaleBiasKind` enum values are shared. The commented `Scale*Bias`
alternatives in `gemm_tn_configure.h:50-66` are not instantiations and are not
ScaledGEMM evidence. Both mcoplib mctlass targets were removed in `f325795`.

## Consumer use (SGLang, pinned `5e6ce8f9`)

SGLang has two live ScaledGEMM consumers at this pin:

- **`sgl_kernel` AOT W8A8 linear/batched GEMM**
  (`kernels/aot/python/sgl_kernel/cutlass_mm.py:7-64`). On MACA, `_scaled_mm`
  raises `NotImplementedError` for any non-bf16 output before allocation
  (`:9-12`); non-MACA calls `torch.ops.sgl_kernel.cutlass_scaled_mm.default`
  (`:15-19`). MACA scales are reshaped to `(*a.shape[:-1],1)` and
  `(*b.shape[:-2],1,b.shape[-1])`, scalar scales are expanded, bias is reshaped
  to the B-scale shape, and all are made contiguous (`:21-34`); an empty output
  returns before the wheel import (`:36-37`). 2-D calls
  `mctlassExHandleWrapper().mctlass_w8a8_scaled_mm_azp(A,B,C,scale_a,scale_b,bias,None,None,stream)`
  (9 args, explicit stream) (`:38-52`). 3-D creates a fresh `ScaledGEMM()` and
  loops per group when bias is present because the batch API shares bias across
  groups; without bias it makes one 3-D call with no stream argument
  (`:54-63`). The public wrappers still assert `out_dtype in (bf16, fp16)`
  (`:78`, `:92`), so FP16 is a runtime raise, not a type reject.
- **DeepSeek MLA absorbed int8 BMM**
  (`srt/models/deepseek_common/attention_forward_methods/forward_mla.py:101-106,914-934`).
  On MACA, import creates a module-global `scaled_gemm_int8 = ScaledGEMM()`
  (`:101-106`). The live branch fires when `self.w_vc.dtype == torch.int8`
  (`:914`): per-token int8 quant of `[H,T,kv_lora]`, out bf16
  `[H,T,v_head_dim]`, A scale reshaped `(H,T,1)`, weight scale
  `self.w_vc_scale`, bias `None`, and no stream argument; the return value is
  unused (`:915-934`).

FP16 is rejected at runtime, and the rejection is tested:
`kernels/aot/tests/test_int8_gemm.py:101-113` builds CPU int8 tensors and
expects `NotImplementedError` matching "BF16 output" (the gate fires before
device use), and accuracy skips fp16 on metax at `:50-51`.

## Evidence locators

| Claim | Locator | Status |
|---|---|---|
| `use_fp8` selector and dtype dispatch | `SDK-3.8.2.6/wheel/site-packages/mctlassEx/ScaledGEMM.py:201-236` | installed wheel, read |
| `use_fp8` dead | `ScaledGEMM.py:152-153` (only occurrence) | installed wheel, read |
| `layout` dead; stream for blockwise unused | `ScaledGEMM.py:187`, `:191-195`; pybind blockwise signature | wheel + binary |
| W8A8/W8A16/W4A16 C++ selector rules | `frontend_op/mctlass_gemm_scale.h:297-757` | SDK header, read |
| Header accepts TTT/NNN/TNT/TNN but only int8 passes `is_gemm_supported` | `mctlass_gemm_scale.h:285-294` | SDK header |
| Header kernel branches and tiles | `mctlass_gemm_scale.h:1123-2400` | SDK header |
| Binary instantiations and absence of AZP/FP8 per-tensor | `SDK-3.8.2.6/lib/libmctlassEx.so` symbol table (`mctlassGemmScale`, `mctlassUniversalGemmW8A8ScaleExcutorOp`, `mctlassBlockwiseGemm`) | binary, read-only scan |
| C API arch gate and `get_arch` mapping | `libmctlassEx.so` disassembly of `mctlassExUniversalGemmBasic` and `get_arch` | binary |
| Package fatbins | `SDK-3.8.2.6/lib/mctlassEx_xcore1000.mcfb`, `mctlassEx_xcore1500.mcfb` | installed SDK |
| C API desc attributes/enums | `SDK-3.8.2.6/include/mctlassEx/mctlassEx.h:100-166`, `:284-295` | SDK header |
| K%16 hard | SDK header/selector `K % 16 == 0`; vLLM-MetaX AZP asserts B dims %16 (`_python_api_ops.py:992`), plain entry does not | header-verified |
| SGLang W8A8 AOT and MLA consumers | `kernels/aot/python/sgl_kernel/cutlass_mm.py:7-64`; `forward_mla.py:101-106,914-934` | SGLang @5e6ce8f9, read |
| FP16 rejection | `cutlass_mm.py:9-12`; `test_int8_gemm.py:50-51,101-113` | SGLang @5e6ce8f9, read |
| C550 family inheritance | `notes` in this page; `SDK-3.8.2.6/lib/mctlassEx_xcore1000.mcfb`; no C550 host | unmeasured |
| Public tree lacks this surface | `git cat-file -e 3d125cdd:include/mctlass/frontend_op/mctlass_gemm_scale.h` → absent; `include/mctlassEx/mctlassEx.h` absent | public snapshot |

## Verbatim anchor

`ScaledGEMM.py:207-226`:

```python
        if self.config["is_blockwise"]:
            if type_c == "bfloat16":
                arch = torch.cuda.get_device_properties(0).major * 10 + torch.cuda.get_device_properties(0).minor
                if arch == 80 or arch == 86:  # c500 or c600
                    if is_scale_a_k_major == False:
                        scale_a = scale_a.transpose(-1, -2).contiguous()
                        is_scale_a_k_major = True
                    if is_scale_b_k_major == False:
                        scale_b = scale_b.transpose(-1, -2).contiguous()
                        is_scale_b_k_major = True
                self._mctlass_op.mctlass_fp8_blockwise_gemm(A, B, C, scale_a, scale_b,
                                                            M, N, K, batchsize, self.config["is_scale_a_1d"],
                                                            self.config["is_scale_b_1d"], is_scale_a_k_major,
                                                            is_scale_b_k_major)
                return
        elif (type_b == "int8" and type_a == "int8" and type_c == "bfloat16") or\
            (type_a == "float8_e4m3fn" and type_b == "float8_e4m3fn" and type_c == "bfloat16"):
            self._mctlass_op.mctlass_w8a8_scaled_mm_azp(A, B, C, scale_a, scale_b, bias,
                                                       self.config["azp_adj"], self.config["azp"], stream)
            return
```

`mctlass_gemm_scale.h:2410-2425` shows the matching C++ gate (bf16+int8/uint8
with `pack_factor` 1/2, or int8+int8; no FP8/bf16×bf16/AZP element branch).

## Re-verification checklist

1. Record the wheel identity (`mctlassEx 0.1.1+...`) and import order
   (`import torch` before `import mctlassEx`).
2. Pre-fill C with a sentinel; run the TNT positive case with an independent
   INT32 accumulation reference. Check finite values, per-element error and
   RMSE at the frozen thresholds.
3. Keep two negative cases: (a) TNT with `(N,1)` B scales (scale-axis
   mismatch), and (b) a true `(K,N)` row-major B (size error). Treat TTT as a
   separate case and do not assume it is supported merely because the header
   lists it.
4. Vary K/N alignment, B stride, scale axes and a boundary shape; confirm that
   unsupported shapes raise rather than corrupt. Only contract-conforming
   inputs may enter a performance comparison.
5. Add a non-blockwise FP8 case and an AZP case to confirm the expected
   error/no-op, since this package has no matching instantiation.
6. Repeat on C550 when a host exists; keep the product name and the actual
   compile target separately. A C600/xcore1500 host exercises the Sm86
   instantiations, which no page has tested.

## Code locators

SDK-only C++ backing: `frontend_op/mctlass_gemm_scale.h` is absent from public
commit `3d125cdd`; the installed `SDK-3.8.2.6` header is the only source
evidence. The Python implementation is the closed `libmctlassEx.so`; its
embedded build paths include
`wheel-build-path:library/mcTlassEx/csrc/include/api/gemm_universal/gemm_scale_frontend_op.h`
and `.../src/kernel/mctlass_universal_gemm/gemm_universal_selector.h`, neither
shipped.

- Python: `SDK-3.8.2.6/wheel/site-packages/mctlassEx/ScaledGEMM.py:182`
  (`__call__`), `:207-236` (dispatch), `:6-138` (docstring contract).
- C++ header: `mctlassGemmScale` in
  `SDK-3.8.2.6/include/mctlass/frontend_op/mctlass_gemm_scale.h:39`.
- C API: `SDK-3.8.2.6/include/mctlassEx/mctlassEx.h:284-295`.
- vLLM-MetaX:
  `https://github.com/MetaX-MACA/vLLM-metax/blob/02de88f4cbfa8904c411b3835b37b363afebe405/vllm_metax/model_executor/layers/quantization/_python_api_ops.py`

## Evidence

- `sdk-maca-3-8-2-6` — installed package and headers.
- `repo-vllm-metax-python-api-ops` — consumer call sites and constraints at
  vLLM-MetaX `02de88f4`; consumer wheel pin 0.1.1+metax3.10.1.3torch2.13.
- `doc-mcoplib-gemm-tn-configure` — one INT8 masked-grouped configuration, not
  the ScaledGEMM path; mcoplib is not a ScaledGEMM consumer.
- `doc-mcoplib-moe-w4a16`, `commit-mcoplib-f325795aac1e` — the other two
  mcoplib mctlass surfaces and their target removal.
- `repo-sglang-mctlass` — two live consumers: the `sgl_kernel` AOT W8A8 wrapper
  (`cutlass_mm.py:7-64`) and the DeepSeek MLA int8 BMM (`forward_mla.py:101-106,914-934`).

## 相关卡与参考

- [kernel-quantization](../../shared/operators/quantization.md)
- [kernel-grouped-gemm](../../shared/operators/grouped-gemm.md)
- [api-mctlass-ex-contiguous-grouped-gemm](contiguous-grouped-gemm.md)
- [api-mctlass-ex-fused-moe](mctlass-ex-fused-moe.md)
- [api-mctlass-ex-linear-combination-scale](mctlass-ex-linear-combination-scale.md)
- [kernel-mctlass-integration](../../shared/operators/mctlass-integration.md)
- [technique-fine-grained-quantization](../../shared/optimizations/fine-grained-quantization.md)
- [lang-mctlass](../../shared/guides/mctlass.md)
- 旧 Wiki 固定来源：`wiki/api/mctlass-ex-scaled-gemm.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：mctlass, mctlass-ex, scaled-gemm, w8a8, w8a16, w4a16, fp8, quantization, api-contract。

</details>

## 相关卡与回链

- [mcTlass 接口选取、构建版本与特化核验](../guides/interface-selection-build.md)
- [mcTlass 返回成功却输出没变与精度检查](../guides/success-but-wrong-output.md)
- [MCTlassEx fused MoE GEMM](mctlass-ex-fused-moe.md)
- [MCTlassEx masked grouped GEMM](mctlass-ex-masked-grouped-gemm.md)
- [Dense GEMM 算子契约](../../shared/operators/dense-gemm.md)
- 旧 Wiki 固定来源：`wiki/api/mctlass-ex-scaled-gemm.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（快照 `kernel-kernelwiki-738a1268`）。
