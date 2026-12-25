---
type: Concept
title: torch.compile
description: torch.compile 通用机制：Dynamo 图捕获、graph break、guard 与重编译、动态形状与编译缓存成本模型（绑定上游 PyTorch v2.10.0）；自定义算子 fake/meta 边界与框架实现链接。
tags:
- task.optimization
- task.design
- topic.compilation
- topic.runtime
- topic.graph_execution
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-21'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/general/scripts/graph_kernel.py
  locator: torch_compile
- key: pytorch-dynamo-doc
  snapshot: pytorch-v2.10.0-449b1768
  resource: https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/compile/programming_model.dynamo_core_concepts.md#L18-L124
  locator: docs/source/user_guide/torch_compiler/compile/programming_model.dynamo_core_concepts.md#L18-L124
  role: primary
- key: pytorch-recompile-doc
  snapshot: pytorch-v2.10.0-449b1768
  resource: https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/compile/programming_model.recompilation.md#L20-L114
  locator: docs/source/user_guide/torch_compiler/compile/programming_model.recompilation.md#L20-L114
  role: primary
- key: pytorch-dynamic-doc
  snapshot: pytorch-v2.10.0-449b1768
  resource: https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/torch.compiler_dynamic_shapes.md#L19-L167
  locator: docs/source/user_guide/torch_compiler/torch.compiler_dynamic_shapes.md#L19-L167
  role: primary
- key: pytorch-dynamic-core
  snapshot: pytorch-v2.10.0-449b1768
  resource: https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/compile/dynamic_shapes_core_concepts.md#L56-L78
  locator: docs/source/user_guide/torch_compiler/compile/dynamic_shapes_core_concepts.md#L56-L78
  role: primary
- key: pytorch-dynamic-backed
  snapshot: pytorch-v2.10.0-449b1768
  resource: https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/compile/dynamic_shapes_backed_unbacked.md#L1-L45
  locator: docs/source/user_guide/torch_compiler/compile/dynamic_shapes_backed_unbacked.md#L1-L45
  role: primary
- key: pytorch-custom-ops-doc
  snapshot: pytorch-v2.10.0-449b1768
  resource: https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/compile/programming_model.custom_ops.md#L1-L12
  locator: docs/source/user_guide/torch_compiler/compile/programming_model.custom_ops.md#L1-L12
  role: primary
- key: pytorch-fullgraph-doc
  snapshot: pytorch-v2.10.0-449b1768
  resource: https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/compile/programming_model.fullgraph_true.md#L69-L196
  locator: docs/source/user_guide/torch_compiler/compile/programming_model.fullgraph_true.md#L69-L196
  role: primary
- key: pytorch-custom-op-source
  snapshot: pytorch-v2.10.0-449b1768
  resource: https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/torch/_library/custom_ops.py#L607-L638
  locator: torch/_library/custom_ops.py#L607-L638
  role: implementation
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/graph-compile/torch-compile.md
  locator: knowledge/generic/mechanisms/graph-compile/torch-compile.md
  role: reference
aliases:
- mechanism.graph-compile.torch-compile
- Dynamo
- Inductor
- FX graph
- graph break
- piecewise compilation
- compilation cache
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: compile-cost-model
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms: any
  evidence:
  - derivation
  locator: torch_compile
  note: graph break/融合节省与编译成本摊薄公式；算例由脚本断言。
- id: compile-frontend-trace
  kind: doc
  section: PyTorch 前端与 graph break
  scope:
    platforms: any
  evidence:
  - pytorch-dynamo-doc
  locator: docs/source/user_guide/torch_compiler/compile/programming_model.dynamo_core_concepts.md#L18-L124
  note: 上游 PyTorch v2.10.0 文档：Dynamo 追踪 Python 字节码生成 FX 图、替代字节码与 guards；无法追踪的 Python 特性触发 graph break，默认编译已捕获子图、在普通 Python 执行不支持代码后继续追踪；guard 在后续调用检查是否可复用；默认按输入张量形状特化。
- id: compile-dynamic-recompile
  kind: doc
  section: 动态形状、重编译与编译缓存
  scope:
    platforms: any
  evidence:
  - pytorch-dynamic-doc
  - pytorch-dynamic-core
  - pytorch-dynamic-backed
  - pytorch-recompile-doc
  locator: docs/source/user_guide/torch_compiler/torch.compiler_dynamic_shapes.md#L19-L167; compile/dynamic_shapes_core_concepts.md#L56-L78; compile/dynamic_shapes_backed_unbacked.md#L1-L45; compile/programming_model.recompilation.md#L20-L114
  note: 默认 static 形状；automatic dynamic 在第二次形状变化时尝试动态；可显式 mark_dynamic/torch.compile(dynamic=True)（后者文档不建议作为常规方式）；specialization 与 guard 失败触发重编译；backed SymInt 有 hint 可参与控制流，unbacked 无 hint 需特殊处理；cache_size_limit/accumulated_cache_size_limit 控制重编译上限（文档示例默认 8），超限后跳过编译并按 eager 运行。
- id: compile-custom-op-fake
  kind: doc
  section: 自定义算子与 fake/meta 边界
  scope:
    platforms: any
  evidence:
  - pytorch-custom-ops-doc
  - pytorch-fullgraph-doc
  - pytorch-custom-op-source
  locator: docs/source/user_guide/torch_compiler/compile/programming_model.custom_ops.md#L1-L12; compile/programming_model.fullgraph_true.md#L69-L196; torch/_library/custom_ops.py#L607-L638
  note: 自定义算子是 torch.compile 不透明逃生舱；不透明函数需用 custom_op + register_fake 提供输出元数据，缺少 fake impl 时 custom_op 的 dispatcher fake 包装抛 RuntimeError；fullgraph 示例以 custom_op + register_fake 避免 graph break。细节归自定义算子通用卡。
- id: compile-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms: any
  evidence:
  - derivation
  - pytorch-dynamo-doc
  - pytorch-recompile-doc
  locator: torch_compile; docs/source/user_guide/torch_compiler/compile/programming_model.dynamo_core_concepts.md#L18-L124; compile/programming_model.recompilation.md#L20-L114
  note: graph break、重编译启动、低调用量不划算与数值差异是边界；触发重编译的条件与 cache 上限来自上游文档。
---
## 问题与边界

torch.compile 通过 Dynamo 把 Python 字节码追踪为 FX 图，再由后端（常用 Inductor）融合并生成专用内核。收益来自 elementwise 融合、norm+RoPE/量化融合与减少 launch；风险来自 graph break（数据依赖控制流、无 fake/meta 的 custom op、不支持的副作用）与重编译（每个新符号形状/guard 失败触发重新编译）。编译本身成本高（数秒至数十秒/图），对小请求量或形状频繁变化的负载可能得不偿失。本卡只保留跨框架成立的机制与成本模型，PyTorch 版本限定事实绑定到上游 PyTorch v2.10.0（commit `449b1768410104d3ed79d3bcfe4ba1d65c7f22c0`）；SGLang v0522、上游 vLLM 与 MetaX fork 的实现见“框架实现入口”链接。

## 第一性原理与公式

单步时间分解：

\[
T_{step}=\sum T_{fused\_kernel}+\sum T_{graph\_break\_eager}+T_{launch}
\]

若原本 \(K\) 个可融合逐元素/归一化算子，融合后省 \((K-1)t_l\) 启动与中间张量读写；但每个新形状的编译成本 \(C_{compile}\) 需由调用次数 \(N\) 摊薄：

\[
N\cdot saved > C_{compile}+N\cdot guard/recompile\_overhead
\]

动态维标注（dynamic dims）把符号维度提升为动态，避免每个批/长度重新编译；未标注或 guard 失败会导致编译次数随形状增长。分段编译（piecewise）按配置把图切成可分别编译/捕获的段，允许在不支持整图编译的算子边界处分段，同时保留其余部分由 Inductor 融合。

## 数值算例

若融合 20 个逐元素算子为 1 个，单核 launch 3 us：每次前向省 \(19\times3=57\) us。若每形状编译 20 s，仅从启动开销看需 \(20/57e-6\approx350{,}877\) 次调用才回本；未标注动态维且有 10 种形状 → 启动编译可达 200 s，远超单次收益。实际还需计融合带来的 HBM 流量减少（见 Kernel Fusion 卡），但长启动/重编译是主要反例。数值由 `graph_kernel.py::torch_compile` 断言核对（假设参数）。

## PyTorch 前端与 graph break

上游 PyTorch v2.10.0 文档（[dynamo_core_concepts.md:18-124](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/compile/programming_model.dynamo_core_concepts.md#L18-L124)）描述：

- `torch.compile` 前端 Dynamo 是 Python 字节码解释器，把函数及其嵌套调用追踪为 1 个或多个 FX 图，同时生成可替代原函数的 Python 字节码与 **guards**；guards 是后续调用复用图的前提条件（常量、类型、对象 ID、张量 shape/dtype/device 等）。
- 遇到无法追踪的代码发生 **graph break**：默认行为是编译已捕获的 FX 子图，用普通 Python 执行不支持代码，再恢复追踪生成新图。数据依赖 if、许多 Python 内建函数与 C 函数都可能触发。
- graph break 保留任意 Python 代码的语义，但会阻止跨断裂点的后端优化并带来额外开销；文档建议排查不达预期的加速先检查 graph breaks。

## 动态形状、重编译与编译缓存

- **默认静态与 automatic dynamic**：PyTorch 默认把所有输入形状视为静态；automatic dynamic 先按静态编译并记录首次输入尺寸，触发重编译时把变化的维度标成动态（[torch.compiler_dynamic_shapes.md:19-167](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/torch.compiler_dynamic_shapes.md#L19-L167)）。文档建议用 `torch._dynamo.mark_dynamic` 等用户标注方式；`torch.compile(dynamic=True)` 示例标注为测试用途、不推荐作为常规做法（[dynamic_shapes_core_concepts.md:56-78](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/compile/dynamic_shapes_core_concepts.md#L56-L78)）。
- **specialization 与 guard**：如果分支依赖尺寸条件，Dynamo 会为满足条件的 shape 特化并生成 guard；新输入破坏 guard 即重编译。`TORCH_LOGS=dynamic` 可观察 guard/eval；`torch._check` 可提供运行期断言提示（同上与 [dynamic_shapes_core_concepts.md:22-49](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/compile/dynamic_shapes_core_concepts.md#L56-L78)）。
- **backed vs unbacked SymInt**：backed SymInt 带具体 hint，可参与控制流；unbacked SymInt 无 hint（如数据依赖的 `.nonzero()`/`.item()`），不能用于控制流决策，否则需 graph break，可通过 `mark_unbacked` 管理（[dynamic_shapes_backed_unbacked.md:1-45](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/compile/dynamic_shapes_backed_unbacked.md#L1-L45)）。
- **重编译与缓存上限**：`dynamic=None` 首次编译后才尝试动态；`dynamic=False` 每个新形状重编译；`int`/`float` 常量默认按精确值 guard，可包成 tensor 避免重编译。重编译上限由 `torch._dynamo.config.cache_size_limit` 与 `accumulated_cache_size_limit` 控制（文档示例中缓存上限默认为 8）；命中上限后未来编译尝试被跳过并按 eager 运行，嵌套函数也会被跳过（[programming_model.recompilation.md:20-114](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/compile/programming_model.recompilation.md#L20-L114)）。

## 自定义算子与 fake/meta 边界

`torch.compile` 把自定义算子当作不透明函数、不在内部追踪，Inductor 原样运行它；这是 C/C++/CUDA 调用或 Dynamo 无法追踪函数的标准逃生舱（[programming_model.custom_ops.md:1-12](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/compile/programming_model.custom_ops.md#L1-L12)）。要让不透明算子进入编译图，必须提供 fake/meta 实现描述输出元数据（shape/dtype/device 等）：上游 fullgraph 示例用 `torch.library.custom_op` + `@square.register_fake` 避免 graph break（[programming_model.fullgraph_true.md:69-97,181-196](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/compile/programming_model.fullgraph_true.md#L69-L196)）；若 `custom_op` 未注册 fake impl 且不能生成 trivial fake impl，其 dispatcher 注册的 fake 包装会抛 `RuntimeError`，明确指向 `register_fake`（[custom_ops.py:607-638](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/torch/_library/custom_ops.py#L607-L638)）。完整契约（`mutates_args`、`register_fake` 写法与数据依赖输出）见 [PyTorch 自定义算子与 register_fake](custom-op-fake.md)。

## 失效模式与反例

- **启动数分钟/编译次数多**：动态维未标或 guard 失败；检查编译计数/缓存命中并显式标注动态维或合并形状档位；关注 `cache_size_limit` 命中后回退 eager。
- **custom op 处 graph break**：缺 fake/meta 实现或数据依赖控制流；用 `TORCH_LOGS=graph_breaks` 定位，补 fake 实现或加入分段策略。
- **小请求量下编译不划算**：\(N\cdot saved<C_{compile}\)；对短生命周期/低 QPS 部署关闭编译或只编译热点路径。
- **数值差异**：编译融合改变归约顺序/舍入；确定性/精度敏感场景需对比 eager/forward_native。
- **分段边界遗漏**：不支持算子被静默放进图导致捕获失败或图断裂；检查 split_ops 与分段日志。
- **编译与 CUDA Graph 桶错配**：compile_bs 仅覆盖 ≤ 编译桶上限的桶，更大桶走 eager 或未编译路径；核对两套桶。

## 未验证项与限制

本卡未运行 torch.compile 基准，编译时间与节省为假设参数；未在 PyTorch v2.10.0 之外版本或 MetaX 硬件上验证文档行为。不同 PyTorch/Inductor 版本行为差异大，需按固定环境核对。旧 Wiki 中 vLLM 编译行号未在本地固定源码核验，不纳入证据。

## 框架实现入口

框架如何调用 PyTorch、分支/fork 的实际配置与约束不在本卡展开：

- [SGLang v0522 编译入口与分段后端](../../../sglang/guides/torch-compile.md)：MetaX fork `dab23465` 的两条编译入口、动态维标注、`SGLangBackend` 分段与 `CUDAPiecewiseBackend` CUDA Graph 捕获。
- [上游 vLLM 的 torch.compile 集成](../../../vllm/guides/torch-compile.md)：上游 vLLM 固定 checkout 的编译模式、`@support_torch_compile`、`splitting_ops` 与分段 CUDA Graph。
- [PyTorch 自定义算子与 register_fake](custom-op-fake.md)：`custom_op` 不透明契约、FakeTensor 元数据要求与常见误用。

## 相关概念

- [CUDA Graph](cuda-graph.md)
- [Runtime Graph Management](runtime-graph-management.md)
- [Kernel Fusion](../kernel-gpu/kernel-fusion.md)
- [Kernel Dispatch](../kernel-gpu/kernel-dispatch.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.graph-compile.torch-compile`（`knowledge/generic/mechanisms/graph-compile/torch-compile.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于上游 PyTorch v2.10.0 文档/源码与推导的新写综合；原 SGLang v0522 实现段已移到 `inference/sglang/guides/torch-compile`）。
