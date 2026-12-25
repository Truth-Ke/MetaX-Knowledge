---
type: Guide
title: Host 端算子 Checklist：预计算、变体门控、16KB 设计预算与源内不一致
description: 从所引来源材料的算子实现与优化页汇总 Host 端 5 条通用模式（scale 预计算、DivModFast、one_scalar 标量预加载、按对齐/大小/dtype 选变体、Block≥512），以及 Concat/Pad/Resize/Pooling/LayerNorm/Softmax 的门控条件、16KB 单 kernel 设计预算与来源内部不一致/反例；不把 16KB 当成 C500 64KB 硬件上限。
tags:
- task.optimization
- topic.operators
- topic.performance
- task.lookup
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: a4k-host-checklist
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operator-optimization.md#L59-L65
- key: a4k-host-divmod
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L386-L428
- key: a4k-host-arithmetic
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-arithmetic.md#L33-L79
- key: a4k-host-arithmetic-host
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-arithmetic.md#L140-L146
- key: a4k-host-concat
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-concat.md#L61-L82
- key: a4k-host-normalization
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-normalization.md#L122-L165
- key: a4k-host-pooling
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L193-L206
- key: a4k-host-pad
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-pad.md#L45-L88
- key: a4k-host-resize
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-resize.md#L57-L124
- key: a4k-host-softmax
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L75-L135
- key: a4k-host-slice
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-slice.md#L36-L50
aliases:
- Host 端算子 Checklist
- host-side-operator-checklist
- Concat opt_8 opt_16
- Pad fast_pad_opt 16KB
- LayerNorm N 阈值
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: host-five-patterns
  kind: doc
  section: Host 端五条通用模式
  scope:
    platforms: c500
  evidence:
  - a4k-host-checklist
  - a4k-host-divmod
  - a4k-host-arithmetic-host
  note: ① Scale 预计算：`s = in_scale / out_scale` 在 Host 计算作为 kernel 参数（arithmetic 用 s0=in_scale0/out_scale、s1=in_scale1/out_scale 消除 kernel 内浮点除法）；② DivModFast 预计算：Host 初始化 `DivModFast(divisor)` 作为 kernel 参数；结构体保存 d_、l_（ceil(log2(d_))）、m_（预计算乘数），设备侧 div 用 `__umulhi(m_, idx)` 后 `(tm+idx)>>l_`，mod/divmod 复用；来源称将约 20 条除法+20 条取模替换为约 5 条指令（一次高位乘+移位），并给精度反例 `110 * rcpf(55) = 1` 而非 2，说明 DivModFast 精确而 rcpf 近似有误差；③ 标量预加载：one_scalar 模式 Host 端 `cudaMemcpy` 取出 `input[0]` 作 kernel 参数，用寄存器替代 global 读；④ 多版本选择：按对齐/大小/数据类型在 Host 端选择最优 kernel 变体；⑤ Grid/Block：Block Size ≥512（C500 Warp=64，需 8+ Warps 填满 4 PEU）。
- id: concat-pad-resize-gates
  kind: doc
  section: Concat、Pad 与 Resize 门控条件
  scope:
    platforms: c500
  evidence:
  - a4k-host-concat
  - a4k-host-pad
  - a4k-host-resize
  note: 'Concat 变体矩阵：opt_1 任意 sizeof(T)/无对齐要求/top_idx 不要求（通用 fallback）；opt_8 要求 sizeof(T)≤8、8 字节对齐、top_idx 4X 对齐；opt_16 要求 sizeof(T)≤16、16 字节对齐、top_idx 4X 对齐（最佳路径）；nhwc16_nopadding_*_int8_opt 要求 int8、NHWC 16ch 对齐；sm_multi_input_padding_opt 任意类型、不对齐、多输入+padding（shared 中转）。调用前 Host 必须判断对齐条件选对应 opt 版本，否则可能负优化。opt_1/8/16 用 `thread_capacity={1,8,16}/sizeof(T)` 控制每线程字节数（int8: opt_16 每线程 16 元素；half: 8 元素；float: 4 元素）。Pad 变体：pad_fast 任意方向无大小限制（每线程 1 像素）；pad_fast_opt 仅右侧（RIGHT_PAD>0）且 `out_w * out_h * 4 < 16KB`（Shared Memory + Warp 行处理，最佳路径）；pad_fast2 任意方向/大图（fallback，当图像超过 Shared Memory 容量）；pad_fast2_int8_opt 仅右侧且 `out_w * out_h < 16KB`（int8 专用双 SM buffer）。Pad fast_pad_opt 声明 `__shared__ T s1[8*1024/sizeof(T)]`、`s2[8*1024/sizeof(T)]` 两个 8KB buffer（合计 16KB），`LINES_PER_WARP=4`（或 16）、`LINE_SIZE=(dst_width+127)/128*128`；先合并拷贝到 s1→Bank Conflict Free 重排 s1→s2 右侧填 0→合并写回。Resize 条件：channels_per_piece 控制线程粗化（与 Occupancy 权衡）；DivModFast 在 Host 预计算 out_width 供 `blocky_fast.divmod(...)` 替代 `%`；transform_mode
    支持 half_pixel / align_corners 等坐标映射；iTileHeight/Width 由 Shared Memory 容量决定；SM Tiling 当 `iTileHeight * iTileWidth * channels * sizeof(T) < 16KB`，大图 fallback 到直接全局内存。Resize 变体矩阵：bilinear NHWC int8 → sm_opt（SM Tiling，16 channels/thread）；bilinear NCHW float → opt（float4）；bilinear NHWC float → sm_opt（float4）；nearest NHWC int8 → opt_8x（8 元素/线程）；nearest NCHW float → opt（float4）；bilinear NCHW int8 → opt_4x（4 元素/线程）。来源示例 `__shared__ float sm_buffer[4096]`（=16KB）。缩放因子 h_scale/w_scale 在 Host 预计算后作常量传入 kernel。'
- id: pooling-layernorm-softmax-gates
  kind: doc
  section: Pooling、LayerNorm 与 Softmax 门控/特化
  scope:
    platforms: c500
  evidence:
  - a4k-host-pooling
  - a4k-host-normalization
  - a4k-host-softmax
  note: Pooling TI（Tiny Image，图片尺寸小，每线程处理一个 Tile，充分利用 Shared Memory）vs TL（Tiny Line，图片尺寸大，每线程一行，减少线程数提高每线程吞吐）；Host 端计算 quad（kernel width/height 是否相同，便于特化）、no_edge（Pooling 核滑动是否出现边缘采样）、restricted（Pooling 核中心是否一定在采样范围内）来选择最优 kernel。Max Pooling 倾向用 Shared Memory 减小相邻像素重复 load 延迟；Average Pooling 倾向提升线程使用效率、不依赖 Shared Memory；来源明确两者优劣未做系统对比实验，需按图片尺寸/参数选择。LayerNorm Host 端伪代码：`if (N <= 256) kernel_opt_fp_256; else if (不需要 mean/rstd) kernel_opt_discard; else if (N < 1024) kernel_opt_wave1; else kernel_opt;` 并有 `kernel_opt_pass1`（2-pass 第一遍算 mean/variance）、`grad_input`（反向）、`grad_input_fp_256`（N<=256 反向）；注意 `if (N <= 256)` 与后续分支优先级/是否需 mean/rstd 的判定依赖未在来源展开（示意逻辑，需核对实际实现）。Softmax 维度特化：dim=32 float32、dim=49 half/bfloat16、dim=64 half、dim=128 float32、任意维度 double；dim=49 用不均匀负载分配（49=17×2+15×1，64 线程处理）避免 2 的幂假设；三步法 max reduction→exp(x-max)+sum reduction→normalize；VPT 线程粗化、warp shuffle 归约、Persistent Block 大 batch 循环处理。
- id: design-budget-vs-hardware
  kind: doc
  section: 16KB 是设计预算而非硬件上限
  scope:
    platforms: c500
  evidence:
  - a4k-host-pad
  - a4k-host-resize
  note: 多个来源页以 16KB 作为单 kernel 变体的设计预算：Pad fast_pad_opt 两个 shared buffer 各 8KB（合计 16KB，`s1/s2[8*1024/sizeof(T)]`）；Resize SM Tiling 用 `__shared__ float sm_buffer[4096]`（4096×4B=16KB）。这是该 kernel 设计/回退门限（超过则用 pad_fast2 或 fallback 到全局内存），不是 C500 的 64KB 硬件 shared memory 上限；不要把它写成硬件容量或通用不变量。实际硬件边界与资源归属见 [c500](../../../metax/hardware/guides/c500.md)、[memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md) 与 [shared-memory-tiling](../optimizations/shared-memory-tiling.md)。
- id: source-inconsistencies
  kind: doc
  section: 源内不一致与反例
  scope:
    platforms: c500
  evidence:
  - a4k-host-arithmetic
  - a4k-host-slice
  - a4k-host-pad
  - a4k-host-resize
  note: 来源内部存在未完全一致/疑似缺陷的描述，使用前需核对：① arithmetic `one_broadcast` 优化示例参数含 `first_shorter`，但函数体用 `index % inner_dim` 与 `index / outer_stride`，并未使用 DivModFast；② arithmetic 使用条件表写 `first_shorter` 拆分为两个 kernel 分支消除（~2-4×），而示例 kernel 仍带 `const bool first_shorter` 参数，二者关系/是否真拆两核未说明；③ Slice 优化示例 `ppl_cukernel_slice_opt_float2` 参数只有 start_w，`src_idx` 算 `dst_hgt*src_width + dst_wdt + start_w`，未加 `start_h`（对 start_h≠0 的切片会错位），疑似文档示例缺陷；④ Pad/Resize 分别用 `out_w*out_h*4<16KB` 与 `out_w*out_h<16KB`（int8）/`iTileHeight*iTileWidth*channels*sizeof(T)<16KB`，门限条件不同格式不同，不能混成一条“小于16KB”规则。反例：不判断对齐就调用 Concat opt_16（约需 16B 对齐 + top_idx 4X）；把 Pad/Resize 的 16KB 回退条件当成硬件 shared 上限；照搬带 start_h 缺失的 Slice 示例。
- id: host-checklist-boundaries
  kind: doc
  section: 适用边界与相关卡
  scope:
    platforms: c500
  evidence:
  - a4k-host-checklist
  - a4k-host-normalization
  - a4k-host-softmax
  note: 全部为所引来源材料 wiki 算子页的文档摘录，无性能实测、无编译器/硬件验证；kernel 变体名/阈值只代表来源文档记录，不是当前 SDK 保证存在的符号。来源页是 C500 风格实现参考；跨平台迁移或新 SDK 上需核对实际实现、对齐规则与资源预算。与 DivModFast、host-device-geometry-parity、vectorized-loads、thread-coarsening、maca-execution-model 等相关卡互链，但不重复其正文。
---
**直接结论**：先按 Host 五模式检查预计算与变体门控，再核对各算子族的 16KB 设计预算与反例；16KB 是来源单 kernel 的设计/回退预算，不是 C500 共享内存硬件上限。来源自身存在 DivModFast 示例未调用、`one_broadcast`/`first_shorter` 表述矛盾与 Slice 示例缺少 `start_h` 等缺陷，照搬前需按源码验证；查 C500 实际共享内存容量时跳转 [c500](../../../metax/hardware/guides/c500.md) / [memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md)，查精度/验收门禁时跳转 [precision-guard](precision-guard.md) / [kernel-iteration-acceptance-gates](kernel-iteration-acceptance-gates.md)。

## Host 端五条通用模式

本卡汇总所引来源材料算子实现页中的 Host 端设计模式与门控条件。所有阈值/变体名来自 wiki 文档摘录，未在目标工具链实测；它们是排查/实现 checklist，不是通用硬件常数。

| # | 模式 | 具体做法 | 注意点 |
|---|---|---|---|
| 1 | Scale 预计算 | Host 计算 `s = in_scale / out_scale`（如 `s0 = in_scale0/out_scale`、`s1 = in_scale1/out_scale`）作为 kernel 参数 | 消除 kernel 内浮点除法；来源称量化计算可从多次除法改为常量乘 |
| 2 | DivModFast 预计算 | Host 初始化 `DivModFast(divisor)` 作为 kernel 参数 | 结构体保存 `d_`、`l_ = ceil(log2(d_))`、`m_`；设备 `div(idx)` 先算 `tm = __umulhi(m_, idx)`，再返回 `(tm + idx) >> l_`（先加后右移，必须保留括号），`mod/divmod` 复用该商 |
| 3 | 标量预加载 | `one_scalar` 模式 Host 端 `cudaMemcpy` 取出 `input[0]` 作 kernel 参数 | 用寄存器替代 global memory 读 |
| 4 | 多版本选择 | Host 按对齐/大小/数据类型选择最优 kernel 变体 | 不满足对齐条件时选错变体可能**负优化**（见 Concat/Pad/Resize） |
| 5 | Grid/Block 维度 | Block Size ≥ 512 | 来源理由：C500 Warp=64，需 8+ Warps 填满 4 PEU |

**DivModFast 效果与精度反例**（来自 `kernel-optimization.md`）：

- 效果：将约 20 条除法和约 20 条取模指令替换为约 5 条指令（一次高位乘 + 移位）。
- 使用方式：Host 端 `DivModFast fm(w)` → kernel 参数 → device 端 `fm.divmod(idx, q, r)`。
- 反例：替代方案 `int oy = i * __builtin_mxc_rcpf(out_width)` 存在精度问题（示例 `110 * rcpf(55) = 1` 而非 2）；DivModFast 在来源中称精确无误差（仍需按输入范围验证 `idx` 位宽与 `d=0` 处理：构造器把 `d==0` 改为 1）。

## Concat、Pad 与 Resize 门控条件

### Concat

| 变体 | `sizeof(T)` | 对齐要求 | top_idx 对齐 | 适用场景 |
|---|---|---|---|---|
| `opt_1` | 任意 | 无 | 不要求 | 通用 fallback |
| `opt_8` | ≤ 8 | 8 字节对齐 | 4X 对齐 | 大部分情况 |
| `opt_16` | ≤ 16 | 16 字节对齐 | 4X 对齐 | **最佳路径** |
| `nhwc16_nopadding_*_int8_opt` | int8 | NHWC 16ch 对齐 | 无 padding | int8 量化推理 |
| `sm_multi_input_padding_opt` | 任意 | 不对齐 | 多输入+padding | Shared Memory 中转 |

- 调用前 Host 必须判断对齐条件并选择对应 `opt` 版本，**否则可能负优化**。
- `thread_capacity = {1, 8, 16} / sizeof(T)` 控制每线程处理字节数：int8 的 `opt_16` 每线程 16 元素、half 为 8 元素、float 为 4 元素。

### Pad

| 变体 | 填充方向 | 图像大小限制 | 说明 |
|---|---|---|---|
| `pad_fast` | 任意方向 | 无限制 | 原版实现，每线程 1 像素 |
| `pad_fast_opt` | 仅右侧（`RIGHT_PAD > 0`） | `out_w * out_h * 4 < 16KB` | Shared Memory + Warp 行处理，**最佳路径** |
| `pad_fast2` | 任意 | 大图 | fallback，当图像超过 Shared Memory 容量 |
| `pad_fast2_int8_opt` | 仅右侧 | `out_w * out_h < 16KB` | int8 量化专用，双 SM buffer |

`fast_pad_opt` 结构要点：声明 `__shared__ T s1[8*1024/sizeof(T)]` 与 `s2[8*1024/sizeof(T)]`（两个 8KB buffer，共 16KB）；`LINES_PER_WARP = 4`（或 16）；`LINE_SIZE = (dst_width + 127) / 128 * 128`；流程为合并拷贝到 s1 → Bank Conflict Free 重排 s1→s2 且右侧填 0 → 合并写回。前提是“输入行数=输出行数（仅填充右侧）”，4X/16X 行连续，一个 Warp 处理多行；8 线程处理一行，使用 uint32/uint64 宽读写。

### Resize

- 变体矩阵：bilinear + NHWC int8 → `sm_opt`（SM Tiling，16 channels/thread）；bilinear + NCHW float → `opt`（float4）；bilinear + NHWC float → `sm_opt`（float4）；nearest + NHWC int8 → `opt_8x`（8 元素/线程）；nearest + NCHW float → `opt`（float4）；bilinear + NCHW int8 → `opt_4x`（4 元素/线程）。
- 参数/门控：
  - `channels_per_piece` 控制线程粗化（与 Occupancy 权衡，channel 越多粗化越多）。
  - `DivModFast` Host 端预计算 `out_width`，kernel 用 `blocky_fast.divmod(...)` 替代 `%`。
  - `transform_mode` 支持 `half_pixel` / `align_corners` 等坐标映射策略。
  - `iTileHeight/Width` 由 Shared Memory 容量决定；SM Tiling 条件 `iTileHeight * iTileWidth * channels * sizeof(T) < 16KB`，大图无法用 SM Tiling 时 fallback 到直接全局内存。
  - 缩放因子 `h_scale = float(in_height)/out_height`、`w_scale = float(in_width)/out_width` 在 Host 预计算后作常量传入。
  - 来源示例使用 `__shared__ float sm_buffer[4096]`（4096×4B=16KB）并给出 `cudaComputeSourceIndex(h_scale, start_y, transform_mode)` 双线性权重计算与 16 channels 线程粗化。

## Pooling、LayerNorm 与 Softmax 门控/特化

### Pooling

- **TI（Tiny Image）**：图片尺寸小；每线程处理一个 Tile，充分利用 Shared Memory。
- **TL（Tiny Line）**：图片尺寸大；每线程处理一行，减少线程数，提高每线程吞吐量。
- Host 端计算三个条件选择最优 kernel：
  - `quad`：kernel width/height 是否相同（便于特化）。
  - `no_edge`：Pooling 核滑动是否会出现边缘采样。
  - `restricted`：Pooling 核中心是否一定在采样范围内。
- Max Pooling 倾向用 Shared Memory 减小相邻像素重复 Load 延迟；Average Pooling 倾向极致提升线程使用效率、不依赖 Shared Memory；来源明确“两种方法优劣未做系统对比实验”，需按具体图片尺寸与参数选择。

### LayerNorm（Torch LayerNorm 12 Kernels）

```cpp
// Host 端选择逻辑（来源示意）
if (N <= 256)
    kernel = vectorized_layer_norm_kernel_opt_fp_256;
else if (不需要 mean/rstd)
    kernel = vectorized_layer_norm_kernel_opt_discard;
else if (N < 1024)
    kernel = vectorized_layer_norm_kernel_opt_wave1;
else
    kernel = vectorized_layer_norm_kernel_opt;
```

| Kernel | 条件 | 说明 |
|---|---|---|
| `vectorized_layer_norm_kernel_opt` | N ≥ 1024 | 通用优化，多 Wave |
| `vectorized_layer_norm_kernel_opt_wave1` | N < 1024 | 单 Wave 完成，减少同步开销 |
| `vectorized_layer_norm_kernel_opt_pass1` | 2-pass 算法 | 第一遍计算 mean/variance |
| `vectorized_layer_norm_kernel_opt_discard` | 不需要 mean/rstd | 省略统计量存储 |
| `vectorized_layer_norm_grad_input_kernel` | 反向传播 | 计算 dX |
| `vectorized_layer_norm_grad_input_kernel_fp_256` | N ≤ 256，反向 | 小 N 专用 |

注意：`if (N <= 256)` 分支与“不需要 mean/rstd”的优先级、以及 discard 分支的具体条件在来源伪代码中未展开（示意逻辑）；实现前需核对真实 kernel 选择代码。共性模式：VPT 循环展开、block 内 shared 归约、融合 Add+LayerNorm/InstanceNorm+ReLU、discard 跳过中间统计量、小 N 单 Wave 特化。

### Softmax

- 维度特化表：

| Kernel | 维度 | 精度 |
|---|---|---|
| `softmax_warp_forward_dim_32_float32` | dim=32 | float32 |
| `softmax_warp_forward_dim_49_half_bhalf` | dim=49 | half / bfloat16 |
| `softmax_warp_forward_dim_64_half` | dim=64 | half |
| `softmax_warp_forward_dim_128_float32` | dim=128 | float32 |
| `softmax_warp_forward_double` | 任意维度 | double |

- dim=49 的不均匀负载分配示例：49 = 17×2 + 15×1（64 线程中部分线程 load 2 个、其余 1 个），避免把非 2 的幂维度硬当成 64/2 的幂处理。
- 共性模式：三步法（max reduction → exp(x-max)+sum reduction → normalize）；VPT 线程粗化；Warp Shuffle 归约；不均匀负载分配；Persistent Block 大 batch 循环处理；反向有空间 softmax 与通用 softmax backward。

## 16KB 是设计预算而非硬件上限

来源中多处出现 16KB，但它们都是**单 kernel 变体的设计/回退预算**，不是 C500 的 shared memory 硬件容量：

- Pad `fast_pad_opt`：两个 shared buffer `s1[8*1024/sizeof(T)]`、`s2[8*1024/sizeof(T)]` 各 8KB，合计 16KB；条件写 `out_w * out_h * 4 < 16KB`（int8 专用写 `out_w * out_h < 16KB`）。
- Resize SM Tiling：条件写 `iTileHeight * iTileWidth * channels * sizeof(T) < 16KB`，示例 `__shared__ float sm_buffer[4096]` 恰为 16KB。

C500 硬件 shared 容量、block/AP 归属与资源预算见 [c500](../../../metax/hardware/guides/c500.md)、[memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md)、[shared-memory-tiling](../optimizations/shared-memory-tiling.md)；不要把这里的 16KB 回退门限或某个 kernel 的 buffer 大小写成硬件上限。

## 源内不一致与反例

- **Arithmetic `one_broadcast` 与 DivModFast 不一致**：`one_broadcast` 优化示例带 `first_shorter` 参数，但函数体直接写 `int inner_idx = index % inner_dim; int outer_idx = index / outer_stride;`，没有使用 Host 端 DivModFast；若按 Host checklist 声称应预计算，需在源码层核对到底哪条路径被实际使用。
- **`first_shorter` 表述矛盾**：使用条件表写 `first_shorter` “拆分为两个 Kernel 分别处理，分支消除，~2-4× 提升”，而示例 kernel 仍保留 `const bool first_shorter` 参数；是文档示例未更新还是只在特定 wrapper 拆核，来源未说明。
- **Slice 优化示例缺少 `start_h`**：`ppl_cukernel_slice_opt_float2` 参数只有 `start_w`，`src_idx = b_idx*src_height*src_width + dst_hgt*src_width + dst_wdt + start_w`；与 naive 版的 `src_hgt = dst_hgt + start_h` 对比，`start_h` 非 0 时会读错行。引用该示例时必须补上 `start_h` 或确认只支持 start_h=0。
- **16KB 条件不能一概而论**：Pad 的 fp/int8 版分别用 `out_w*out_h*4` 与 `out_w*out_h`，Resize 用 `iTileHeight*iTileWidth*channels*sizeof(T)`；不同格式/元素大小不能混成一条规则。
- **反例：不对齐也走最优变体**：Concat 的 `opt_16` 需要 `sizeof(T)≤16`、16 字节对齐、`top_idx` 4X 对齐；不满足时强行调用会负优化或错位。
- **反例：把来源文档当已测性能**：本卡没有性能数字或设备实测；所有“最佳路径/效果”均是来源页记录，需在目标实现与输入上做正确性+性能 A/B。

## 适用边界与相关卡

- 全部为所引来源材料 wiki 算子页文档摘录，**无实测、无 SDK/硬件核对**；变体名与阈值不是当前 SDK 的符号保证，跨平台/新版本需复核。
- 相关卡：[host-device-geometry-parity](../optimizations/host-device-geometry-parity.md)、[vectorized-loads](../optimizations/vectorized-loads.md)、[thread-coarsening](../optimizations/thread-coarsening.md)、[maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)、[shared-memory-pressure](../runbooks/shared-memory-pressure.md)。
- **来源**：本卡通过 `sources/evidence/agent4kernel-kernel/manifest.tsv` 记录相对路径/SHA256/行数，不复制源仓大表或源码。
