---
type: Concept
title: Kernel Dispatch
description: 内核分派：按 dtype/形状/硬件/阶段/量化/模式选择实现的代价与健全性、确定性注册表与缓存解析；SGLang v0522 KernelSpec/registry/selector 源码定位。
tags:
- task.design
- topic.runtime
- topic.operators
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-spec
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/spec.py#L220-L255
  locator: python/sglang/kernels/spec.py#L220-L255
  role: primary
- key: sglang-registry
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/registry.py#L17-L65
  locator: python/sglang/kernels/registry.py#L17-L65
  role: primary
- key: sglang-selector
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/selector.py#L37-L100
  locator: python/sglang/kernels/selector.py#L37-L100
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/graph_kernel.py
  role: evidence
  locator: kernel_dispatch
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/kernel-gpu/kernel-dispatch.md
  locator: knowledge/generic/mechanisms/kernel-gpu/kernel-dispatch.md
  role: reference
aliases:
- mechanism.kernel-gpu.dispatch
- Kernel Selection
- Backend Registry
- Shape-based Dispatch
- Autotuning
- 内核调度
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: dispatch-cost-soundness
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: kernel_dispatch
  note: 分派成本缓存效应与健全性/确定性要求；算例由脚本断言。
- id: dispatch-sglang-registry
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-spec
  - sglang-registry
  - sglang-selector
  locator: spec.py:220-255; registry.py:17-65; selector.py:37-100
  note: KernelSpec 能力元数据、冲突注册拒绝、确定性过滤与 lru_cache 解析可定位。
- id: dispatch-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: kernel_dispatch
  note: 首调用 JIT、谓词开销、歧义/顺序与能力元数据错误是边界。
---
## 问题与边界

内核分派把操作 id 解析到具体实现（AOT/JIT/Triton/CuTeDSL 等）。输入包括 dtype、形状（M/N/K/路由）、硬件（架构/厂商）、阶段（prefill/decode）、量化方案与模式标志（batch-invariant、deterministic、LoRA、CUDA Graph 捕获）。分派成本按调用支付除非缓存：几十微秒的 Python 谓词链对 1 ms prefill GEMM 可接受，对 5 us decode 逐元素核是致命的；静态输入应在启动/首次调用解析缓存。谓词必须健全：接受内核实际不能处理的形状会导致错误结果或崩溃，宁可回退。

## 第一性原理与公式

分派决策函数

\[
b^*=\mathrm{select}(op, dtype, shape, hw, phase, quant, flags)
\]

健全性要求：若 \(b^*\) 被选中，则其能力/格式/整除/空间约束都满足；否则必须显式报错或回退到通用后端。成本模型：

\[
T_{dispatch}=t_{resolve}\quad(\text{首次}) \quad\text{或}\quad t_{cache}\ll t_{resolve}\quad(\text{后续})
\]

若谓词链 \(t_{resolve}=20\) us、核本身 5 us，未缓存会导致 4× 开销；缓存命中约 1 us。多候选时必须有确定性规则（过滤后唯一或要求显式 backend），而不是依赖导入顺序或未记录的隐含性能排序。

## 数值算例

谓词链 20 us 对 5 us 小核 → 开销 4.0×；命中 LRU 缓存约 1 us 后，相对小核仍占 20% 但可接受。若 2 个后端都满足设备能力且调用方未指定 `backend`，确定性选择器抛出歧义错误而不是随便选一个；只有 1 个可用时直接返回。数值由 `graph_kernel.py::kernel_dispatch` 断言核对。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- `KernelSpec` 是不可变结构，含 `op`、`backend`、`target`、`capabilities`（设备能力集合，OR 语义，空=任意设备）、格式签名与描述；`load()` 延迟导入目标 callable，`is_available(platform)` 仅按元数据检查能力：`python/sglang/kernels/spec.py:220-255`。
- `KernelRegistry.register` 拒绝同一 `(op, backend)` 的不同 spec（避免静默覆盖依赖导入顺序），相同 spec 幂等；`get` 返回列表：`python/sglang/kernels/registry.py:17-65`。
- `select_kernel` 确定性选择：单 spec 直接返回；多 spec 先按设备能力过滤，恰好一个可用则返回，零个报错，多于一个且未指定 `backend` 报歧义错误；不包含性能排序：`python/sglang/kernels/selector.py:37-83`。
- `get_kernel` 用无界 `lru_cache` 缓存解析后的 callable（平台在进程内常量），首次导入后端、之后命中缓存：`python/sglang/kernels/selector.py:86-100`。

## 失效模式与反例

- **同一内核在某 GPU 慢而在另一 GPU 正常**：能力谓词接受了架构上不合适的实现；检查选中 spec 与其能力约束（最小/最大 SM 等）以及后端启发式。
- **首次请求慢、后续正常**：首次调用触发 JIT/autotune；服务前预热或捕获，不把首请求延迟当稳态。
- **分派开销吃掉小核收益**：每次调用走 Python 谓词链；改用缓存/静态解析或融合小核。
- **歧义错误/导入顺序敏感**：重复注册冲突被拒是保护；调用方在合法多后端时需显式 `backend=`，不能依赖导入顺序。
- **能力元数据错误**：谓词接受但实际资源/形状不满足 → 运行期崩溃/错误结果；能力约束应与内核实现同步维护并测试覆盖。
- **确定性/图模式下选到异路径**：模式标志未参与分派，导致不确定归约或图捕获失败；将标志纳入选择条件。

## 未验证项与限制

本卡未运行内核基准或覆盖所有后端；分派成本示例为假设值。固定树中的选择器不做性能排名，不能据优先级列表推断某实现更快；实际性能需按形状实测。

## 相关概念

- [Attention Backend Dispatch](../attention/attention-backend-dispatch.md)
- [GEMM and GEMV](gemm-gemv.md)
- [Quantized Compute](../quantization/quantized-compute.md)
- [CUDA Graph](../graph-compile/cuda-graph.md)
- [Quantization Runtime Compatibility](../quantization/quant-runtime-compatibility.md)
- [GPU Kernel Metrics](../observability/gpu-kernel-metrics.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.kernel-gpu.dispatch`（`knowledge/generic/mechanisms/kernel-gpu/kernel-dispatch.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
