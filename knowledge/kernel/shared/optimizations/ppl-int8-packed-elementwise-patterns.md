---
type: Optimization
title: PPL int8 打包逐元素量化模式：8×/16×int8 向量化、zero_point 特化与 MACA builtin
description: 源仓补充：PPL 激活/Reformat/Arithmetic 页的 uint64 一次读写 8×int8（float 用 float4）模式、GELU float4 读 16×int8、_int82float/_float2int8 公式与 clamp、zero_point==0 特化（源称 ~6x）、Swish 的 __builtin_expf/__builtin_mxc_rcpf（源称 ~50%/误差 ~1e-8）、LeakyReLU 主/尾块、Host scale/DivModFast 预计算；均为文档陈述、无产物。
tags:
- task.optimization
- topic.performance
- topic.quantization
- topic.operators
- task.implementation
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: act-int8-framework
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-activations.md#L11-L33
- key: act-swish
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-activations.md#L55-L96
- key: act-swish-short
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-activations.md#L58-L96
- key: act-relu-quant
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-activations.md#L110-L168
- key: act-leakyrelu
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-activations.md#L181-L201
- key: act-leakyrelu-conditions
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-activations.md#L204-L210
- key: act-gelu-int8
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-activations.md#L221-L250
- key: reformat-uint64-convert
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-reformat.md#L124-L138
- key: arithmetic-scale-float4
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-arithmetic.md#L33-L79
- key: evidence-manifest
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
aliases:
- ppl-int8-packed-elementwise-patterns
- int8 uint64 8x
- Packed int8 activation
- PPL 量化逐元素
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: uint64-8x-int8-pattern
  kind: doc
  section: 通用模式：uint64 8×int8 与 float4
  scope:
    platforms:
    - c500
  evidence:
  - act-int8-framework
  - reformat-uint64-convert
  locator: metax_kernelopt_wiki/wiki/operators/operator-activations.md#L11-L33; metax_kernelopt_wiki/wiki/operators/operator-reformat.md#L124-L138
  note: '源页把 int8 一元激活的通用模式写为：每线程用 uint64_t 一次读 8 个 int8，循环 #pragma unroll 8 逐字节 unpack，调用 _int82float(data, inScale, 0.0)、activation_func、_float2int8(out, outScale, 0.0)，再移位拼回 uint64 一次写 8 个 int8；float 版本用 float4（4×float = 16 B）。Reformat 的类型转换页用同样的 uint64 解包 8×int8 → 转换 → 打包模式（reformat:124-138）。这是内联代码/文档描述，没有编译验证或实测；地址需 8 B/16 B 对齐且向量主体要求元素数为 8 的倍数，尾部需另行处理（源片段未展开尾部）。'
- id: quant-formula-and-zero-point-fastpath
  kind: doc
  section: 量化转换与 zero_point 特化
  scope:
    platforms:
    - c500
  evidence:
  - act-relu-quant
  locator: metax_kernelopt_wiki/wiki/operators/operator-activations.md#L110-L168
  note: 源页给出去量化/量化公式 `_int82float = (data_in - zeroPoint) * step` 与 `_float2int8 = data_in / step + zeroPoint`（含 clamp -128..127，activations:113-114）。当 zero_point 为 0 时，源页称 float 转换不影响 ReLU 判断，可跳过 int8↔float 转换、用符号位直接判断（<0 输出 0，>=0 按 step 比例缩放），并称 ReLU 效率提升约 6 倍（:119-127）；这是文档声明且标注为未验证/无 artifact，不可当实测。另源页称 `_int82float` 中的除法可替换为 __builtin_mxc_rcpf 倒数乘且“目前未发现精度问题”（:161-168），同样是来源陈述；与 kernel-optimization 页记录的 rcpf 整数除法反例不同用途，需要按实际数值范围验证。
- id: packed-16-int8-and-tail-patterns
  kind: doc
  section: 16×int8 与尾块模式（Swish / GELU / LeakyReLU）
  scope:
    platforms:
    - c500
  evidence:
  - act-swish
  - act-swish-short
  - act-gelu-int8
  - act-leakyrelu
  - act-leakyrelu-conditions
  locator: metax_kernelopt_wiki/wiki/operators/operator-activations.md#L55-L96; metax_kernelopt_wiki/wiki/operators/operator-activations.md#L181-L201; metax_kernelopt_wiki/wiki/operators/operator-activations.md#L204-L210; metax_kernelopt_wiki/wiki/operators/operator-activations.md#L221-L250
  note: SwishQuant_int8_opt_16 每线程 16 个 int8（index *= 16，读 ip[0]、ip[1] 两个 uint64），out_val_f = __builtin_mxc_rcpf(__builtin_expf(-x) + 1.0) * x；源页称性能提升约 50%、达到其对比基线约 50%，并称内建误差 ~1e-8、int8 转换后误差消失（:58-96，文档声明未验证）。GELU int8 使用 block_size = block_dim_x << 4（16 元素/线程）、thread_offset = threadIdx.x << 4、用 float4 寄存器一次读 16×int8（int8_t* 重解释）、#pragma unroll 16、div_scale = 1/out_scale、round 后 clamp 到 [-128,127]；非最后一个 block 走主路径，blockIdx.x == gridDim_x - 1 的最后一个 block 用 strided 循环处理余数（:221-250）。LeakyReLU 用 float4 主路径处理 disc = num_elems/4 个向量，remainder = num_elems%4 走逐元素尾路径，另有 FP16 专用版本（:181-201、204-210）。
- id: arithmetic-scale-host-precompute
  kind: doc
  section: Host 端 scale 预计算与 Arithmetic 反例
  scope:
    platforms:
    - c500
  evidence:
  - arithmetic-scale-float4
  locator: metax_kernelopt_wiki/wiki/operators/operator-arithmetic.md#L33-L79
  note: Arithmetic 页把量化缩放因子在 Host 端预计算为 s0 = in_scale0 / out_scale（及 s1），作为 kernel 参数传入以消除 kernel 内浮点除法（:35-38），并列出 one_scalar 模式 Host 用 cudaMemcpy 取 input[0]、first_shorter 拆两个 kernel 消除分支（称 ~2-4× 提升，文档声明无 artifact）、Host 初始化 DivModFast（:69-79）。反例/不一致：优化后 one_broadcast_float4_opt 的片段仍在 kernel 内用 `%` 和 `/` 计算 inner_idx/outer_idx（:49-50），且签名带 first_shorter 布尔参数但片段未展示拆分逻辑（:44）；float4 读写要求对齐，尾部未在片段展示。Host 预计算本身只是文档模式，未在本仓编译或测量。
- id: evidence-boundary-and-snippets
  kind: doc
  section: 证据边界、片段缺陷与验证建议
  scope:
    platforms:
    - c500
  evidence:
  - act-gelu-int8
  - act-swish
  - act-int8-framework
  - evidence-manifest
  locator: metax_kernelopt_wiki/wiki/operators/operator-activations.md#L11-L33; metax_kernelopt_wiki/wiki/operators/operator-activations.md#L221-L250; metax_kernelopt_wiki/wiki/operators/operator-activations.md#L55-L96; sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
  note: 所有性能/精度数字（~6×、~50%、对比基线 50%、~1e-8、2~4×）都是源 wiki 的文档陈述，无 profiler、测试或产物；源片段是节选而非可编译文件：GELU 片段引用了未定义的 block_offset、未给出尾块循环体（activations:227、248），Swish 片段省略 out1 部分，LeakyReLU 尾部只有注释。因此不能直接照抄成 kernel；应补齐向量对齐/尾部、zero_point 非零与全部取值范围的数值回归，并在目标平台用编译产物验证。本补充卡来自本地源仓 Markdown，未在 C500 上运行。
---
# PPL int8 打包逐元素量化模式：8×/16×int8 向量化、zero_point 特化与 MACA builtin

**直接结论：int8 逐元素量化的主模式是 uint64 8×int8 / float4 16×int8 打包读写、Host 预计算 scale 与 `zero_point==0` 快路，尾部逐元素处理；源页的 ~6×/50% 等是未复测文档声明，且 `__builtin_mxc_rcpf` 在浮点量化缩放与精确整数坐标除法中的风险不能互套。**

本卡是公开卡 [vectorized-loads](vectorized-loads.md) 的补充：前者保留公开来源与通用向量化规则，本卡记录本地源仓 `metax_kernelopt_wiki` 中 PPL 激活/Reformat/Arithmetic 页的 int8 打包逐元素量化模式。源证据全部是 Markdown 内联片段与文档文字，未编译、未运行。

## 通用模式：uint64 8×int8 与 float4

源页的 int8 一元激活框架（`operator-activations.md:11-33`）把模式拆成三步：

1. **读入与展开**：每线程对 `uint64_t` 做一次 load，得到 8 个 int8；用 `#pragma unroll 8` 在循环中逐字节 `in_val & 0xFF` 抽出，随后右移 8 位。
2. **量化反量化与激活**：每个 int8 先做 `_int82float(in_int8, inScale, 0.0)` 得到 float，执行激活函数，再做 `_float2int8(out_f, outScale, 0.0)`；结果按 `i*8` 位移 OR 回 packed uint64，最后 `uint64_t` 一次写回 8 个 int8。
3. **float 版本**：用 `float4`（4×float = 16 B）读写并展开 4 次。

Reformat 的 CvtType 页使用同一解包循环：一次读 8 个 int8，循环内取低字节、转换、写回 `out_val |= (...) << (i*8)`，一次写回 uint64（`operator-reformat.md:124-138`）。

**约束**：uint64 访问要求 8 B 对齐，float4 要求 16 B 对齐；主路径处理 `num_elems / 8` 或 `/16` 的整除部分，尾部必须走标量/掩码路径，但源片段没有给出完整尾部实现。

## 量化转换与 zero_point 特化

源页给出量化转换公式（`operator-activations.md:113-114`）：

- `_int82float(data_in, step, zeroPoint) = (data_in - zeroPoint) * step`
- `_float2int8(data_in, step, zeroPoint) = data_in / step + zeroPoint`，并 clamp 到 `[-128, 127]`

当 `zero_point == 0` 时，源页称 float 转换不影响 ReLU 的判断结果，可特化为符号位判断：int8 < 0 输出 0，>= 0 按 step 比例缩放。源页称这消除了 int8↔float 转换开销，ReLU 效率提升约 **6 倍**（`:119-127`）。这是文档声明且无产物，不可当实测结论。

`_int82float` 中的除法源页提到可换成 `__builtin_mxc_rcpf` 倒数乘，并称“目前未发现精度问题”（`:161-168`）。这与 `kernel-optimization.md:427` 记录的 `__builtin_mxc_rcpf` 整数坐标反例（`110 * rcpf(55) = 1` 而非 2）用途不同：量化缩放是浮点近似且最终转 int8，坐标解码要求精确整数商；不要把一边的结论套到另一边，需按取值域回归。

## 16×int8 与尾块模式（Swish / GELU / LeakyReLU）

- **Swish（`operator-activations.md:55-96`）**：`SwishQuant_int8_opt_16` 让 `index *= 16`，每线程读 `ip[0]`、`ip[1]` 两个 uint64（16 个 int8）；每元素执行 `out = __builtin_mxc_rcpf(__builtin_expf(-x) + 1.0) * x`，再把两个 uint64 写回。源页称性能提升约 50%、达到其对比基线的约 50%，并称 `__builtin_expf`/`__builtin_mxc_rcpf` 误差约 `1e-8`、int8 转换后误差消失；均为文档声明、未复测。
- **GELU（`:221-250`）**：`block_size = block_dim_x << 4` 表示每线程 16 个元素；`thread_offset = threadIdx.x << 4`，用 `float4` 寄存器一次读入 16 个 int8（`int8_t*` 重解释），`#pragma unroll 16` 逐元素算 `x*0.5*(1+erf(x/sqrt(2)))`，除以 `out_scale`（`div_scale = 1.0/out_scale`，源注释说 Host 预计算）、`round` 后 clamp `[-128,127]`，再 `float4` 一次写出。非最后一个 block（`blockIdx.x != gridDim_x - 1`）走主路径；最后一个 block 用 `for (i = threadIdx.x; i < block_size; i += block_dim_x)` 的 strided 尾循环（片段未写出循环体）。
- **LeakyReLU（`:181-201,204-210`）**：主路径按 `disc = num_elems / 4`、`remainder = num_elems % 4` 切分，前 `disc` 个 float4 走向量路径，尾部逐元素处理；另有 FP16 专用 `leakyrelu_opt_fp16`。源片段 `if (index > disc) return;` 与尾部处理为节选，需按完整 kernel 核对边界。

## Host 端 scale 预计算与 Arithmetic 反例

Arithmetic 页（`operator-arithmetic.md:33-79`）的建议是：

- Host 端预计算量化缩放因子 `s0 = in_scale0 / out_scale`、`s1 = in_scale1 / out_scale` 并作为 kernel 参数传入，消除 kernel 内除法。
- `one_scalar` 模式 Host 用 `cudaMemcpy` 取 `input[0]` 当标量参数，减少全局读；`first_shorter` 拆成两个 kernel 消除方向分支（源页称 ~2-4×，文档声明无 artifact）；Host 初始化 `DivModFast`。
- 反例/不一致：优化后 `one_broadcast_float4_opt` 片段仍用 `%` 与 `/` 计算 `inner_idx`/`outer_idx`（`:49-50`），且带有 `first_shorter` 参数但片段未展示拆分；若改为内核常见 shape，可按 [divmodfast](divmodfast.md) 评估替换。

## 证据边界、片段缺陷与验证建议

- 本卡来源是本地源仓的 Markdown 文档，无产物；源仓没有 PPL `.cu` 源码文件，只有节选片段。
- **片段缺陷**：GELU 片段里的 `block_offset` 未在可见代码中定义、尾块循环体只有 `...`；Swish 片段省略 `out1` 部分；LeakyReLU 尾部只有注释。因此这些片段不能当作可直接编译的完整 kernel。
- **未验证数字**：~6×、~50%、对比基线 50%、误差 ~1e-8、2~4× 都是文档陈述；不得在检索答案中当作实测性能。
- **验证建议**：按对齐偏移 0/4/8/12、长度 `8w-1/8w/8w+1`、`zero_point` 非零/零、正负饱和边界构造参考对比；`__builtin_mxc_rcpf` 路径单独覆盖大值/小值；同时检查 packed int8 端序与 clamp 行为。
