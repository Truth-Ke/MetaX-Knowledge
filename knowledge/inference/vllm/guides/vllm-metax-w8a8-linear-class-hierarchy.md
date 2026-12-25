---
type: Guide
title: vLLM-MetaX W8A8 量化 Linear 类继承链与 monkey-patch 挂点
description: 从源仓参考文档记录 vLLM-MetaX W8A8 量化 Linear 的四类挂点（Layer → quant_method → scheme → scheme.kernel）、MctlassScaledMMLinearKernel 的 apply_weights 调用链、Qwen2MLP forward 与 _POSSIBLE_INT8_KERNELS OOT 注册；仅依据固定源仓文档切片，未核对 vllm_metax 源码或运行。
tags:
- task.integration
- task.optimization
- task.lookup
- topic.quantization
- topic.architecture
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: class-hierarchy
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/vllm-metax-class-hierarchy.md#L1-L70
  role: reference
aliases:
- vllm-metax-w8a8-linear-class-hierarchy
- MctlassScaledMMLinearKernel 挂点
- vLLM-metax W8A8 量化 Linear 继承链
- CompressedTensorsW8A8Int8 monkey patch
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: w8a8-class-chain-and-hooks
  kind: doc
  section: 四层类链与挂点选择
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - class-hierarchy
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/vllm-metax-class-hierarchy.md#L5-L40
  note: 源文档描述 W8A8 量化 Linear 的 Layer → quant_method → scheme → scheme.kernel 四层链与三个挂点；具体类名、调用链及挂点替换粒度见正文，未在 vllm_metax 源码复核。
- id: qwen2mlp-forward-chain
  kind: doc
  section: Qwen2MLP 调用链与中间维陷阱
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - class-hierarchy
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/vllm-metax-class-hierarchy.md#L42-L57
  note: 源文档描述 Qwen2MLP 前向链 gate_up_proj → SiluAndMul(forward_oot) → down_proj；intermediate_size 未保存为实例属性，可由 gate_up.shape[-1] // 2 或 output sizes 推算。
- id: int8-kernel-oot-registration
  kind: doc
  section: W8A8 kernel 的 OOT 注册与选择
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - class-hierarchy
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/vllm-metax-class-hierarchy.md#L59-L70
  note: 源文档记录 scaled_mm.py 将 PlatformEnum.OOT 映射到 MctlassScaledMMLinearKernel，并由 init_int8_linear_kernel() 选首个 can_implement() 为 True 的 kernel；未给文件路径、commit 或判定条件。
---
# vLLM-MetaX W8A8 量化 Linear 类继承链与 monkey-patch 挂点

## 核心结论

- 源仓参考文档把 W8A8 量化 Linear 的调用链拆成四层：**Layer（`RowParallelLinear` / `MergedColumnParallelLinear`）→ `.quant_method`（`CompressedTensorsLinearMethod`）→ `.scheme`（`CompressedTensorsW8A8Int8`）→ `.scheme.kernel`（`MctlassScaledMMLinearKernel`）**。
- 三个可挂点对应三种替换粒度：跳过 `scaled_int8_quant` 挂在 `layer.scheme.kernel`；替换整个 `apply_weights` 挂在 `layer.scheme`；替换 Linear 对外接口挂在 `layer.quant_method`。`layer.quant_method` 上**没有** `kernel` 属性/方法，写成 `layer.quant_method.kernel...` 是文档列出的常见错误。
- 这份卡片只依据 `metax_agent4kernel_all-master` 中 `vllm-metax-class-hierarchy.md` 这 70 行参考文档；它不是固定在某个 Git 提交上的 vllm_metax 源码审计，也没有运行验证。引用 `cutlass_scaled_mm` 名称仅保留源文的调用形态，不据此判断实际 kernel 归属或性能。

## 四层类链与挂点选择

源文档给出的核心链（`:7-22`）：

| 层级 | 对象 | 入口/行为 | 适合的修改 |
|---|---|---|---|
| Layer | `RowParallelLinear` / `MergedColumnParallelLinear`（`nn.Module`） | `forward` 进入量化 Linear 路径 | 不改类内部，只挂外层接口 |
| `.quant_method` | `CompressedTensorsLinearMethod` | `.apply(layer, x, bias)` → `layer.scheme.apply_weights(layer, x, bias)` | 替换整个 Linear 对外接口时挂这里 |
| `.scheme` | `CompressedTensorsW8A8Int8` | `.apply_weights(layer, x, bias)` → `self.kernel.apply_weights(layer, x, bias)` | 替换整个 `apply_weights` 逻辑 |
| `.scheme.kernel` | `MctlassScaledMMLinearKernel` | `.apply_weights(layer, x, bias)` → `ops.scaled_int8_quant(x)` → `cutlass_scaled_mm(...)`；`._get_layer_params(layer)` 返回 `(weight_q, weight_s, input_s, input_zp, azp_adj)` | 跳过 `scaled_int8_quant`、接收已量化 `(int8, scale)` |

源文档的挂点表（`:24-40`）给出的调用示例要点：

- 要接管“已量化 `(int8, scale)` 进入 GEMM”这一层，调用 `layer.scheme.kernel.xxx(layer, q, scales)`。
- 要替换整个 `apply_weights` 行为，调用 `layer.scheme.xxx(layer, x, bias)`。
- 要替换 Linear 的对外调用，调用 `layer.quant_method.xxx(layer, x, bias)`。

**反例（源文档 `:32-40`）**：`layer.quant_method.apply_weights_with_precomputed_quant(...)` 是错误写法，因为 `quant_method` 是 `CompressedTensorsLinearMethod`，其上没有 kernel 方法；应通过 `layer.scheme.kernel.apply_weights_with_precomputed_quant(...)` 访问。

**读法限制**：上述 `.xxx(...)` 是文档对方法挂点的示意，并不是已核验的完整 Python 签名或基类定义。落地前需回到目标 vllm_metax 版本源码确认方法名、参数顺序、是否 `@staticmethod`、以及是否还有 wrapper 层。

## Qwen2MLP 调用链与中间维陷阱

源文档（`:42-57`）给出的 `Qwen2MLP.forward` 链：

1. `gate_up_proj`（`MergedColumnParallelLinear`）→ `quant_method.apply` → `scheme.apply_weights` → `kernel.apply_weights`。
2. `act_fn(gate_up)` 是 `SiluAndMul` CustomOp，走 `forward_oot`（由 vLLM-Metax 注册）。
3. `down_proj`（`RowParallelLinear`）→ 同一套量化 Linear 链。

**手算/查表例子**：假设模型层 `gate_up_proj` 输出最后一维为 `2 * intermediate_size`（Gate 与 Up 拼接），例如 `gate_up.shape[-1] = 17920` 时 `intermediate_size = 17920 // 2 = 8960`。源文档指出 `Qwen2MLP.__init__` 接收 `intermediate_size` 参数但不保存为实例属性，因此 monkey-patch 里不要读 `self.intermediate_size`，应从 `gate_up.shape[-1] // 2` 或 `gate_up_proj` 的 output sizes 推算。这个例子是算术示意，不是某个模型的实测配置。

## W8A8 kernel 的 OOT 注册与选择

源文档（`:59-70`）展示的注册形态：

- vLLM-metax 在 `scaled_mm.py` 中定义 `_POSSIBLE_INT8_KERNELS: dict[PlatformEnum, list[type[ScaledMMLinearKernel]]]` 并把 `PlatformEnum.OOT` 映射到 `[MctlassScaledMMLinearKernel]`。
- 随后把该字典赋给 `vllm.model_executor.kernels.linear._POSSIBLE_INT8_KERNELS`。
- `init_int8_linear_kernel()` 遍历该映射，选择**第一个** `can_implement()` 返回 `True` 的 kernel。

**边界与未决条件**：源文档没有给出 `scaled_mm.py` 的相对路径、Git 修订、`can_implement()` 的平台/数据条件，也没有展示 `MctlassScaledMMLinearKernel` 的类定义；因此不能根据这 70 行推断“C550/C600U 也走 OOT 列表”“任意 dtype/shape 都会被选择”或“walk 顺序对性能无影响”。检索/引用时请按上述边界看待本卡的源仓证据。

## 证据与验证边界

- 唯一来源：`sources/evidence/agent4kernel-gemm/manifest.tsv` 登记的 `vllm_opt_skill/skills/vllm-custom-op-integration/references/vllm-metax-class-hierarchy.md`（70 行，`#L1-L70`，SHA-256 见 manifest）。本卡引用的 `#L5-L40`、`#L42-L57`、`#L59-L70` 三段均在同一文件中。
- 未核对：vllm_metax 仓库源码/提交、`SiluAndMul` 的 `forward_oot` 实现、`scaled_mm.py` 实际文件、`can_implement()` 条件、`MctlassScaledMMLinearKernel` 内部实现与本机运行。源仓没有 mcTlass 头文件/实现，因此本卡不声明 mcTlass API、精度或性能。
- 与既有 vLLM 插件/补丁卡的关系：本卡只回答“W8A8 量化 Linear 的类链挂点在哪”。若要从挂点进入插件写回与 `F.linear` patch 流程，跳转 [out-of-tree-gemm-plugin-writeback](out-of-tree-gemm-plugin-writeback.md)；若要核对平台/补丁规则，跳转 [patch-rules](patch-framework/patch-rules.md) 与 [entrypoints](plugin-registration/entrypoints.md)。

## 相关卡与参考

- [out-of-tree-gemm-plugin-writeback](out-of-tree-gemm-plugin-writeback.md)
- [patch-rules](patch-framework/patch-rules.md)
- [entrypoints](plugin-registration/entrypoints.md)
- [mctlass-ex-scaled-gemm](../../../kernel/mctlass/apis/mctlass-ex-scaled-gemm.md)
- [mctlass-observable-names-in-consumers-and-profilers](../../../kernel/mctlass/guides/mctlass-observable-names-in-consumers-and-profilers.md)
- [maca-torch-profiler-category-patterns](../../../metax/maca/guides/maca-torch-profiler-category-patterns.md)
- 辅助说明（非源仓原文、未被 manifest 观测，不作为技术依据）：[sources/evidence/agent4kernel-gemm/README.md](../../../../sources/evidence/agent4kernel-gemm/README.md)
