---
type: Concept
title: PyTorch 自定义算子与 register_fake：不透明算子、FakeTensor 元数据与编译边界
description: 基于上游 PyTorch v2.10.0 源码与文档说明 torch.library.custom_op 的不透明边界、mutates_args 契约，以及为何 torch.compile/export/FX 追踪必须通过 register_fake 提供无数据张量的形状与 dtype 元数据。
tags:
- task.implementation
- task.design
- task.lookup
- topic.operators
- topic.compilation
- topic.graph_execution
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: pytorch-custom-op-api
  snapshot: pytorch-v2.10.0-449b1768
  resource: https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/torch/_library/custom_ops.py#L51-L176
  locator: torch/_library/custom_ops.py#L51-L176
  role: implementation
- key: pytorch-custom-op-register-fake
  snapshot: pytorch-v2.10.0-449b1768
  resource: https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/torch/_library/custom_ops.py#L402-L474
  locator: torch/_library/custom_ops.py#L402-L474
  role: implementation
- key: pytorch-custom-op-dispatcher-fake
  snapshot: pytorch-v2.10.0-449b1768
  resource: https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/torch/_library/custom_ops.py#L607-L638
  locator: torch/_library/custom_ops.py#L607-L638
  role: implementation
- key: pytorch-library-register-fake
  snapshot: pytorch-v2.10.0-449b1768
  resource: https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/torch/library.py#L949-L1010
  locator: torch/library.py#L949-L1010
  role: header
- key: pytorch-library-impl-abstract
  snapshot: pytorch-v2.10.0-449b1768
  resource: https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/torch/library.py#L768-L772
  locator: torch/library.py#L768-L772
  role: header
- key: pytorch-fake-tensor-doc
  snapshot: pytorch-v2.10.0-449b1768
  resource: https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/torch.compiler_fake_tensor.md#L5-L28
  locator: docs/source/user_guide/torch_compiler/torch.compiler_fake_tensor.md#L5-L28
  role: primary
- key: pytorch-fake-tensor-meta
  snapshot: pytorch-v2.10.0-449b1768
  resource: https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/torch.compiler_fake_tensor.md#L124-L133
  locator: docs/source/user_guide/torch_compiler/torch.compiler_fake_tensor.md#L124-L133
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
- key: pytorch-library-doc
  snapshot: pytorch-v2.10.0-449b1768
  resource: https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/library.md#L28-L57
  locator: docs/source/library.md#L28-L57
  role: primary
aliases:
- PyTorch custom op register_fake
- torch.library.custom_op
- register_fake
- FakeTensor impl
- meta kernel
- 自定义算子 fake
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: custom-op-opaque
  kind: doc
  section: custom_op 的作用与契约
  scope:
    platforms: any
  evidence:
  - pytorch-custom-op-api
  - pytorch-custom-ops-doc
  - pytorch-library-doc
  locator: torch/_library/custom_ops.py#L51-L176; docs/source/user_guide/torch_compiler/compile/programming_model.custom_ops.md#L1-L12
  note: torch.library.custom_op 把 Python 函数包装为不透明自定义算子，供 torch.compile/export/FX 不窥探内部实现；函数必须带类型注解，默认由注解推断 schema；mutates_args 必须准确或为 "unknown"，device_types 可为 None/str/序列。
- id: register-fake-why
  kind: code
  section: 为什么需要 register_fake
  scope:
    platforms: any
  evidence:
  - pytorch-custom-op-register-fake
  - pytorch-custom-op-dispatcher-fake
  - pytorch-library-register-fake
  - pytorch-fake-tensor-doc
  - pytorch-fake-tensor-meta
  locator: torch/_library/custom_ops.py#L402-L474,L607-L638; torch/library.py#L949-L1010; docs/source/user_guide/torch_compiler/torch.compiler_fake_tensor.md#L5-L28,L124-L133
  note: Dynamo 与编译器 pass 用 FakeTensor（无数据张量）追踪并推断输出尺寸/dtype/device/stride/aliasing；custom op 不透明，编译器无法看内部。custom_op 注册的 fake_impl 在未设 _abstract_fn 且不能生成 trivial fake impl 时抛 RuntimeError，明确要求 register_fake 才能与 torch.compile/export/fx tracing 工作；register_fake 仅以纯 PyTorch 操作描述元数据，不得访问真实数据，数据依赖输出形状用 torch.library.get_ctx().new_dynamic_size()。
- id: fake-boundary-mutates
  kind: doc
  section: 边界与常见误用
  scope:
    platforms: any
  evidence:
  - pytorch-custom-op-api
  - pytorch-library-register-fake
  - pytorch-library-impl-abstract
  - pytorch-fullgraph-doc
  - pytorch-fake-tensor-doc
  locator: torch/_library/custom_ops.py#L78-L85; torch/library.py#L958-L975,L768-L772; docs/source/user_guide/torch_compiler/compile/programming_model.fullgraph_true.md#L69-L97,L181-L196
  note: fake impl 只描述输出元数据，不执行真实内核，也不校验数值；原地写入参数必须准确列入 mutates_args，否则行为未定义且编译可能消掉副作用；fullgraph 示例用 custom_op + @square.register_fake 避免 graph break。register_fake 不是真实 kernel 注册，也不代替 autograd 公式；旧名 impl_abstract 已在源码中标记更名。
---
## 问题与边界

`torch.compile` 的 Dynamo 前端追踪 Python 代码时，遇到无法内联的 Python/C++/CUDA 调用会 graph break。自定义算子提供“逃生舱”：让 `torch.compile` 把函数当作不透明算子（不在内部追踪，交由后端原样执行），同时需要另一份“无数据执行”的元数据实现，让编译器在真正内核运行前知道输出张量的形状、dtype、device 与别名关系。本卡只讨论上游 PyTorch v2.10.0 的 API 契约（`torch.library.custom_op` 与 `register_fake`），框架接入、MACA 插件与具体实现见相关卡片。固定来源为上游 `pytorch/pytorch` tag `v2.10.0`（commit `449b1768410104d3ed79d3bcfe4ba1d65c7f22c0`），不含 MetaX 私有修改。

## custom_op 的作用与契约

`torch.library.custom_op(name, mutates_args=..., device_types=..., schema=..., tags=...)` 是装饰器工厂，用于把函数包装为 `CustomOpDef`（[custom_ops.py:25-176](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/torch/_library/custom_ops.py#L51-L176)）：

- **不透明边界**：上游文档明确 custom operator 让 `torch.compile` 把函数当作不透明对象，Dynamo 不会追踪函数内部，Inductor 原样运行该函数（[custom_ops.md:1-12](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/compile/programming_model.custom_ops.md#L1-L12)）。
- **类型注解与 schema**：被包装函数必须有类型注解；未显式传 `schema` 时由 `torch.library.infer_schema(fn, mutates_args=...)` 推断。显式 schema 时还会校验写别名参数集合与 `mutates_args` 一致（[custom_ops.py:68-169](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/torch/_library/custom_ops.py#L51-L176)）。
- **`mutates_args`**：列出函数会原地写入的参数名；值必须准确，否则行为未定义；`"unknown"` 表示悲观假定所有输入都可能被修改。`device_types` 指定实现适用设备类型，未给时作为所有设备的默认实现（[custom_ops.py:72-91](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/torch/_library/custom_ops.py#L51-L176)）。
- **注册关系**：`custom_op` 创建后完成 dispatcher 定义与 kernel 注册；`register_fake`（或独立的 `torch.library.register_fake("ns::op")`）另加 fake/meta 实现；`torch.library` 文档把 `custom_op` 与 `register_fake` 并列为新算子创建与元数据注册入口（[library.md:28-57](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/library.md#L28-L57)）。

## 为什么需要 register_fake

**编译器要在不运行真实内核的前提下知道输出元数据。** FakeTensor 是“没有数据、但拥有 size/stride/storage_offset/device 等元信息”的张量；Dynamo 符号求值、编译器 pass 和裁剪都要用它在不分配显存、不读写数据的情况下回答中间结果的形状与类型问题（[fake_tensor.md:5-28](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/torch.compiler_fake_tensor.md#L5-L28)）。

**自定义算子不透明，编译器无法自己推导。** `register_fake`（旧名 `impl_abstract`）注册的函数又称 fake impl、meta kernel 或 abstract impl：给定输入张量的尺寸/strides/storage_offset/device 等属性，返回输出张量的属性；它对 FakeTensor 与 meta 张量都运行，必须只由 PyTorch 操作组成，不能直接访问输入或中间张量的 storage/data（[library.py:949-975](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/torch/library.py#L949-L1010)）。

**缺少 fake impl 会报错。** `custom_op` 在 dispatcher 注册时挂接 `fake_impl` 包装：若未调用 `register_fake`（`_abstract_fn is None`），且该算子不能自动生成 trivial fake impl，则抛出 `RuntimeError("There was no fake impl registered for ... This is necessary for torch.compile/export/fx tracing to work ...")`；调用 `register_fake` 后包装函数转调 `_abstract_fn`（[custom_ops.py:626-638](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/torch/_library/custom_ops.py#L607-L638)）。`CustomOpDef.register_fake` 的 docstring 也直接写明这是让算子高效配合 `torch.compile` 所必需（[custom_ops.py:402-413](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/torch/_library/custom_ops.py#L402-L474)）。

**数据依赖输出形状的处理。** fake impl 不能读取数据，因此输出形状依赖数据的算子（例如 `nonzero`）要用 `torch.library.get_ctx().new_dynamic_size()` 构造表示数据依赖尺寸的新 `SymInt`（[custom_ops.py:447-470](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/torch/_library/custom_ops.py#L402-L474)）。FakeTensorMode 持有 ShapeEnv，可管理这类 unbacked SymInt 与符号尺寸（[fake_tensor.md:124-133](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/torch.compiler_fake_tensor.md#L124-L133)）。

## 边界与常见误用

- **fake impl ≠ 真实执行**：它只返回元数据，不运行 CUDA/C++ 内核、不检查数值正确性，也不验证输入值域；真实执行仍由注册的 kernel 完成。FakeTensor 文档特别指出，对没有 meta 实现的自定义算子默认不会真跑算子来猜结果，因为访问数据可能段错误（[fake_tensor.md:124-133](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/torch.compiler_fake_tensor.md#L124-L133)）。
- **`mutates_args` 写错会破坏编译语义**：上游说明必须准确否则行为未定义；编译优化依赖该契约判断副作用（[custom_ops.py:78-85](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/torch/_library/custom_ops.py#L51-L176)）。内联示例中，原地 `numpy_sin_inplace` 的装饰器传入 `mutates_args={"x"}`（[custom_ops.py:129-133](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/torch/_library/custom_ops.py#L51-L176)）。
- **fullgraph 场景**：不透明 C/C++ 函数若直接调用会造成 graph break；用 `custom_op` 定义后还需 `register_fake` 返回输出元数据（示例 `return x.new_empty(x.size())`），才能在 `torch.compile(fullgraph=True)` 下无 graph break 运行（[fullgraph_true.md:69-97,181-196](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/docs/source/user_guide/torch_compiler/compile/programming_model.fullgraph_true.md#L69-L196)）。
- **版本边界**：以上条款来自上游 PyTorch v2.10.0 文档与源码；其他 PyTorch 版本或 MetaX 私有补丁可能改变细节，引用前需按实际版本核对。`torch.library.impl_abstract` 在源码中标记为已更名为 `register_fake`，新卡不再使用旧名（[library.py:768-772](https://github.com/pytorch/pytorch/blob/449b1768410104d3ed79d3bcfe4ba1d65c7f22c0/torch/library.py#L768-L772)）。
- **与框架卡片的边界**：本卡不涉及 vLLM/SGLang 如何配置编译模式或插件入口；这些属于框架实现与 MetaX fork 归属卡，见下方链接。

## 相关卡片

- [torch.compile 通用机制](torch-compile.md)
- [上游 vLLM 的 torch.compile 集成](../../../vllm/guides/torch-compile.md)
- [SGLang v0522 编译入口与分段后端](../../../sglang/guides/torch-compile.md)
- [vLLM-MetaX 运行时补丁规则](../../../vllm/guides/patch-framework/patch-rules.md)
