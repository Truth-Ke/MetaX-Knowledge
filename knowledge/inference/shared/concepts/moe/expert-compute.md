---
type: Concept
title: Expert Compute
description: MoE 专家计算：分组/掩码 GEMM 布局、门控 FFN 的 FLOPs/权重字节与 roofline 拐点、专家负载偏斜放大；SGLang v0522 MoeRunner/TritonRunnerCore/DeepEPMoE 源码定位。
tags:
- task.design
- topic.operators
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-moe-runner-cfg
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/moe_runner/base.py#L38-L145
  locator: python/sglang/srt/layers/moe/moe_runner/base.py#L38-L145
  role: primary
- key: sglang-moe-runner
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/moe_runner/runner.py#L53-L269
  locator: python/sglang/srt/layers/moe/moe_runner/runner.py#L53-L269
  role: primary
- key: sglang-moe-triton
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/moe_runner/triton.py#L29-L118
  locator: python/sglang/srt/layers/moe/moe_runner/triton.py#L29-L118
  role: primary
- key: sglang-moe-epmoe
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/ep_moe/layer.py#L358-L443
  locator: python/sglang/srt/layers/moe/ep_moe/layer.py#L358-L443
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/moe.py
  role: evidence
  locator: expert_compute
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/moe/expert-compute.md
  locator: knowledge/generic/mechanisms/moe/expert-compute.md
  role: reference
aliases:
- mechanism.moe.expert-compute
- Grouped GEMM
- Fused MoE Kernel
- Expert GEMM
- MoE Backend
- 专家计算
- 分组矩阵乘
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: expert-roofline
  kind: doc
  section: 第一性原理与代价模型
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: expert_compute
  note: 门控 FFN 的 6mHI FLOPs、3HIb 权重、AI=2m/b 与偏斜下界；算例由脚本断言。
- id: expert-sglang-runner
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-moe-runner-cfg
  - sglang-moe-runner
  - sglang-moe-triton
  locator: moe_runner/base.py:38-145; moe_runner/runner.py:53-269; moe_runner/triton.py:29-118
  note: MoeRunnerConfig、后端选择/兼容检查与 Triton runner 输入/量化信息可定位。
- id: expert-sglang-epmoe
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-moe-epmoe
  locator: layers/moe/ep_moe/layer.py:358-443
  note: DeepEPMoE 三阶段、run_moe_core 按格式分派及 LL masked 弃用断言可定位。
- id: expert-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: expert_compute
  note: 小批量内存受限、偏斜、布局/容量、量化错配与被禁用分支。
---
## 问题与边界

分发后每个本地专家拿到不同行数的 token 子批，需执行 \(E_{local}\) 个小 FFN。每专家行数 \(m_e\) 高度偏斜且随批次变化：小 \(m_e\) 时权重读取主导（memory-bound），大 \(m_e\) 时矩阵乘主导（compute-bound）；最慢专家决定整层延迟。实现上还要在 grouped GEMM（排序/对齐行）与 masked GEMM（固定容量 + `masked_m`）布局、多种量化格式和 runner 后端之间选择。本卡推导 roofline 与偏斜下界，并定位 SGLang v0522 的 runner 选择与 Triton/DeepEPMoE 路径。

## 第一性原理与代价模型

门控 FFN（SwiGLU 形式，隐藏维 \(H\)、中间维 \(I\)）：GEMM1 计算 gate 与 up 两个投影（输出 \(2I\)），GEMM2 投影回 \(H\)。对 \(m\) 个 token：

\[
FLOPs = \underbrace{2mH(2I)}_{w13}+\underbrace{2mIH}_{w2}=6mHI
\]

权重元素数 \(2HI+HI=3HI\)，字节 \(W=3HIb\)（忽略激活、临时缓冲与 scale）。算术强度：

\[
AI=\frac{6mHI}{3HIb}=\frac{2m}{b},\qquad
\text{ridge}=\frac{P_{peak}}{BW_{mem}}
\]

当 \(AI<\text{ridge}\) 时受权重加载带宽限制，时间下界约 \(W/BW\)；否则受算力限制，时间下界约 \(6mHI/P_{peak}\)。多个专家并行的总下界受最大专家行数 \(m_{max}\) 支配（在单波内），偏斜比 \(m_{max}/\bar m\) 直接放大有效时间。

## 数值算例

取 \(H=4096\)、\(I=14336\)、bf16（\(b=2\)）：每 token 每专家 \(6HI=352{,}321{,}536\) FLOPs，权重字节 \(3HIb=352{,}321{,}536\) B = 336 MiB。设峰值 300 TFLOP/s、显存带宽 2 TB/s，则 ridge=150 FLOP/B。\(m=16\) 时 \(AI=16<150\)，受带宽限制，roofline 时间约 \(336\text{ MiB}/2\text{ TB/s}=176.16\ \mu s\)；\(m=512\) 时 \(AI=512>150\)，受算力限制。若 8 个本地专家平均 16 行但最热专家 48 行（偏斜 3×），整层有效步长时间按 48 行计。由 `moe.py::expert_compute` 断言核对；实际还受权重并行切分、激活与 scale 流量、kernel 效率影响。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- **Runner 配置**：`python/sglang/srt/layers/moe/moe_runner/base.py:38-70` 的 `MoeRunnerConfig` 包含 `num_experts`/`num_local_experts`、激活与 gated 设置、`apply_router_weight_on_input`、`inplace`、`no_combine`、`routed_scaling_factor`、`gemm1_alpha/beta/clamp_limit`、`swiglu_limit`、`gate_up_interleaved`、`silu_mul_keep_fp32` 等；`:102-145` 定义 `RunnerInput`/`RunnerOutput`/`MoeQuantInfo`/`MoeRunnerCore` 协议。
- **后端选择与兼容检查**：`moe_runner/runner.py:53-125` 的 `MoeRunner.__init__` 按 `runner_backend` 选择 Triton、TritonKernels、DeepGEMM、Humming、AITER、Marlin LoRA 或注册的自定义工厂，并对如 `silu_mul_keep_fp32` 仅 DeepGEMM、`deepep_v2` 必须配 DeepGEMM 等组合做启动期检查；`:195-269` 的 `run` 将 dispatch 输出转为对应 runner input，执行 core 并生成 combine 输入。
- **Triton 路径**：`moe_runner/triton.py:29-77` 定义 `TritonRunnerInput` 与 `TritonMoeQuantInfo`（`w13_weight`、`w2_weight`、各类 scale/zero-point、`block_shape`、`fuse_swiglu_interleaved`、`is_fp4_experts` 等）；`:80-118` 的 `TritonRunnerCore.run` 将 `no_combine`、`inplace`、`apply_router_weight_on_input`、`routed_scaling_factor`、激活/钳位参数传入 fused experts，并在专家并行时启用非本地 topk id 清理。
- **DeepEPMoE 核心**：`layers/moe/ep_moe/layer.py:358-443` 的 `forward_impl` 串接 `dispatcher.dispatch` → `run_moe_core` → `dispatcher.combine`；`run_moe_core` 按 dispatch 输出格式进入 `forward_normal`，并将输出包装成对应 `DeepEPNormalCombineInput`/`DeepEPLLCombineInput`。注意固定提交中 LL masked 分支有 `assert False, "forward_deepgemm_masked is deprecated"`（:412-417），而 normal 分支调用 `forward_normal`。

## 失效模式与反例

- **小批量专家过多**：\(m_e\) 远小于 ridge 对应值，逐专家权重加载无法吃满算力；需合批、增大 top-k 批次或减少 EP 切分。
- **专家偏斜**：少数专家行数远超均值，其他专家空闲等待；EPLB/冗余专家或容量受限路由可缓解，但无法消除数据依赖。
- **错误布局/容量**：grouped 布局行偏移错位、masked 容量小于 `masked_m`、padding 行未屏蔽，产生错误输出或越界。
- **量化与 kernel 不匹配**：权重 dtype/scale 布局（block shape、per-channel 等）与所选 runner 不匹配，或 runner/后端组合未通过启动检查。
- **非本地 id 进入本地专家 kernel**：未在 Triton/DeepGEMM 路径清理 `-1`/远端 id，读到错误权重或越界。
- **过度依赖已被禁用的分支**：固定提交中 DeepEP LL masked 路径直接断言失败；按旧文档启用该组合会在运行时报错。

## 未验证项与限制

本卡未运行任何专家 GEMM 或对比后端性能；roofline 算例使用假设峰值与带宽，未含实测 kernel 效率、激活/量化流量与多卡同步，不能外推为硬件性能承诺。roofline 与具体 SGLang runner 支持范围以固定提交源码与部署配置为准。

## 相关概念

- [Token Dispatch](token-dispatch.md)
- [Combine](combine.md)
- [Router and Expert Selection](router-expert-selection.md)
- [Expert Load Balance](expert-load-balance.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.moe.expert-compute`（`knowledge/generic/mechanisms/moe/expert-compute.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
