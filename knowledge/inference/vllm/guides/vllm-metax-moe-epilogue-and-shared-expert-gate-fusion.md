---
type: Guide
title: 'vLLM-MetaX MoE Epilogue 与 Shared-Expert Gate 融合调用链和数值合约（vLLM 0.35 / C550）'
description: 'vLLM 0.35 MetaX 下 MoE epilogue（moe_sum + shared add）与 Qwen3.5/3.6 shared-expert gate（ReplicatedLinear 2048→1 + sigmoid + mul）的调用链、两次/三次 BF16 舍入契约、custom-op 注册与回退、trace 归因与 C550 实测；纠正 fused_experts_impl/MoERunner._forward_impl 旧入口假设；含 PROMOTE→serving 边界；draft。'
tags:
- task.lookup
- task.implementation
- task.optimization
- task.validation
- topic.operators
- topic.model_architecture
- topic.precision
- topic.compilation
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
local_only: true
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
aliases:
- vllm-metax-moe-epilogue-call-chain
- vllm-metax-moe-sum-shared-add
- qwen3-shared-expert-gate-fusion
- metax-shared-gate-fused
- qwen3-5-shared-silu-patch
- moe-sum-sequential-fp32-bf16
- shared-expert-gate-three-bf16-rounding
- vllm-metax-moe-epilogue-rejected
sources:
- key: exp01-epilogue
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/01_vllm_moe_sum_shared_epilogue.md#L1-L43
  locator: 01_vllm_moe_sum_shared_epilogue.md
  role: evidence
- key: exp02-gate
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/02_vllm_shared_expert_gate_fusion.md#L1-L43
  locator: 02_vllm_shared_expert_gate_fusion.md
  role: evidence
- key: exp-summary-0102
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/SUMMARY.md#L33-L34
  locator: SUMMARY.md
  role: reference
- key: exp-summary-cases
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/SUMMARY.md#L106-L107
  locator: SUMMARY.md
  role: reference
- key: vllm-unquant-method
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/custom_ops/layers/fused_moe/unquantized_fused_moe_method.py#L36-L114
  locator: vllm_metax/registry/custom_ops/layers/fused_moe/unquantized_fused_moe_method.py
  role: implementation
- key: vllm-unquant-oracle
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/oracle/unquantized.py#L157-L205
  locator: vllm_metax/model_executor/layers/fused_moe/oracle/unquantized.py
  role: implementation
- key: vllm-triton-moe-finalize
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py#L196-L214
  locator: vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py
  role: implementation
- key: vllm-triton-moe-sum
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py#L755-L767
  locator: vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py
  role: implementation
- key: vllm-moe-sum-kernel
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/moe_align_sum_kernels.cu#L420-L465
  locator: csrc/libtorch_stable/moe/moe_align_sum_kernels.cu
  role: implementation
- key: vllm-moe-sum-api
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/moe_align_sum_kernels.cu#L829-L900
  locator: csrc/libtorch_stable/moe/moe_align_sum_kernels.cu
  role: implementation
- key: vllm-moe-bindings
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/torch_bindings.cpp#L25-L35
  locator: csrc/libtorch_stable/moe/torch_bindings.cpp
  role: implementation
- key: vllm-fused-moe-sum-call
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/fused_moe.py#L2396-L2406
  locator: vllm_metax/model_executor/layers/fused_moe/fused_moe.py
  role: implementation
- key: vllm-qwen2-moe-mlp
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/qwen2_moe.py#L105-L130
  locator: vllm_metax/models/qwen2_moe.py
  role: implementation
- key: vllm-qwen2-moe-gate
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/qwen2_moe.py#L145-L170
  locator: vllm_metax/models/qwen2_moe.py
  role: implementation
- key: vllm-qwen3-next-gate
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/qwen3_next.py#L204-L235
  locator: vllm_metax/models/qwen3_next.py
  role: implementation
- key: vllm-qwen3-5-alias
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/qwen3_5.py#L79-L79
  locator: vllm_metax/models/qwen3_5.py
  role: implementation
- key: vllm-qwen3-5-loading
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/models/qwen/qwen3_5_moe_loading.py#L27-L63
  locator: vllm_metax/patch/models/qwen/qwen3_5_moe_loading.py
  role: implementation
- key: vllm-custom-op-reg
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/fused_moe.py#L1873-L1980
  locator: vllm_metax/model_executor/layers/fused_moe/fused_moe.py
  role: implementation
- key: vllm-moe-runner-patch
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/performance/packed_moe_adapter.py#L65-L115
  locator: vllm_metax/patch/enhancement/performance/packed_moe_adapter.py
  role: implementation
claims:
- id: moe-epilogue-call-chain
  kind: code
  section: 活跃 MoE Epilogue 调用链：UnquantizedFusedMoEMethod → FusedMoEKernel → TritonExperts.moe_sum → MoERunner.forward add
  scope:
    platforms:
    - c550
  evidence:
  - exp01-epilogue
  - vllm-unquant-method
  - vllm-unquant-oracle
  - vllm-triton-moe-finalize
  - vllm-triton-moe-sum
  - vllm-moe-runner-patch
  - vllm-fused-moe-sum-call
  locator: vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py
  note: '公开源码：UnquantizedFusedMoEMethod(register_oot) 经 select_unquantized_moe_backend/make_unquantized_moe_kernel 构造 mk.FusedMoEKernel；TritonExperts._finalize_expert_output 调 moe_sum，按 expert_map 选 ops.moe_sum 四参或两参。内部 C550：活跃链是 UnquantizedFusedMoEMethod→FusedMoEKernel→TritonExperts.moe_sum（opaque vllm::moe_forward_shared 内），shared add 在 MoERunner.forward 外层；fused_experts_impl/MoERunner._forward_impl 非活跃入口。'
- id: moe-sum-numerics
  kind: code
  section: moe_sum 与残差 add 数值契约：顺序 FP32 k 归约 → BF16、FP32 add → BF16、pad-aware 与向量化条件
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - vllm-moe-sum-kernel
  - vllm-moe-sum-api
  - vllm-moe-bindings
  - vllm-triton-moe-sum
  - exp01-epilogue
  locator: csrc/libtorch_stable/moe/moe_align_sum_kernels.cu
  note: '公开 moe_sum_vec_kernel：VEC=16/sizeof(scalar_t)（bf16=8），float acc[VEC] 按 k=0..TOPK-1 顺序加 float(in[k])，末尾一次 cast；TOPK 特化 1/2/4/6/8/9；pad-aware 跳过 topk_ids<0 或 expert_map<0；向量条件为 hidden 连续、hidden_size%VEC==0、行/顶层 stride 与指针 16B 对齐；grid=min(ceil(total/256),65535)。残差 add 为 FP32 相加再 round BF16（合计两次 BF16 舍入）。'
- id: shared-gate-contract
  kind: code
  section: Qwen3.5/3.6 Shared-Expert Gate：ReplicatedLinear 2048→1 + sigmoid + mul 与 3 次 BF16 rounding
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - vllm-qwen2-moe-mlp
  - vllm-qwen2-moe-gate
  - vllm-qwen3-next-gate
  - vllm-qwen3-5-alias
  - exp02-gate
  locator: vllm_metax/models/qwen2_moe.py
  note: '公开源码：Qwen3.5 用 qwen2_moe.Qwen2MoeMLP as Qwen3NextMLP（qwen3_5.py:79）；Qwen2MoeMLP.forward 在 down_proj 后执行 out=F.sigmoid(self.expert_gate(x)[0])*out；shared_expert_gate=ReplicatedLinear(hidden_size,1,bias=False,quant_config=None)（qwen3_next.py:207-214、qwen2_moe.py:151-158）。内部 C550：linear 输出 BF16（①）、sigmoid BF16（②）、mul 写 BF16（③），共 3 次 BF16 舍入。'
- id: shared-gate-profile-perf
  kind: experiment
  section: 基线 trace、候选内核几何与 eager/CUDA-Graph 实测收益
  scope:
    platforms:
    - c550
  evidence:
  - exp02-gate
  - exp-summary-cases
  - exp-summary-0102
  locator: 02_vllm_shared_expert_gate_fusion.md
  note: '内部 C550：基线 b16gemvt 5.94µs、sigmoid 3.31µs、broadcast 2.74–2.88µs，40 target+3 draft=43 calls/decode；候选 grid(M)/BLOCK_K=2048/nw=4；26/26 golden，11 gates PASS，prod wall 1.3707x/event 1.3163x，A/A 0.9954；集成 trace n=5156 med 3.59µs sum 60.78ms，sigmoid/broadcast 归零、b16gemvt 消除，launch -11,314，pure-decode 490.7→141.9µs；M=52 eager wall 1.4008x vs CUDA Graph 10.89→3.86µs（2.82x）。'
- id: custom-op-guards-graph
  kind: code
  section: Custom-Op 注册、双 env 门控、回退矩阵与 fullgraph/CUDA Graph 一致性
  scope:
    platforms:
    - c550
  evidence:
  - exp02-gate
  - exp01-epilogue
  - vllm-custom-op-reg
  - vllm-qwen3-5-loading
  - vllm-moe-runner-patch
  locator: vllm_metax/model_executor/layers/fused_moe/fused_moe.py
  note: '内部 C550：qwen3_5_shared_silu.py 双 env 门控（VLLM_METAX_ENABLE_QWEN3_SHARED_SILU_FASTPATH 与 ..._SHARED_GATE_FASTPATH 默认均 False；activation 仅在 SiLU env 为真时启用）；gate 路径用 direct_register_custom_op(op_name="metax_shared_gate_fused", mutates_args=[], fake_impl=...) 注册，impl/fake 均 torch.empty_like(out)；M=0/quant/LoRA/bias/noncontiguous/FP16/非2D 回退。公开 fused_moe.py:1873-1980 同风格注册；qwen3_5_moe_loading.py 反量化 int8 shared_expert_gate；MoERunner.forward 可 patch。'
---

# vLLM-MetaX MoE Epilogue 与 Shared-Expert Gate 融合调用链和数值合约（vLLM 0.35 / C550）

## 适用边界与核心结论

本卡覆盖 vLLM 0.35 MetaX 路径上两处高频小算子融合：① MoE 的 **epilogue**（`moe_sum` 行内归约 + shared expert 残差 add）；② Qwen3.5/3.6 的 **shared-expert gate**（`ReplicatedLinear 2048→1` + `sigmoid` + 广播乘）。公开源码锚点来自固定快照 `vLLM-metax@2b99eff7`；vLLM 0.35 集成期 trace、C550 实测倍率与 `qwen3_5_shared_silu.py` 细节来自受限经验材料（`local_only`、`verify.unverified`）。相关卡：[vllm-metax-python-platform-attention-moe-and-quant-dispatch](vllm-metax-python-platform-attention-moe-and-quant-dispatch.md)、[torch-custom-op-contract](../../shared/guides/torch-custom-op-contract.md)、[serving-benchmark-methodology](../../shared/guides/serving-benchmark-methodology.md)。

- **先纠正入口假设**：活跃链不是 `fused_experts_impl` 或 `MoERunner._forward_impl`，而是 **`UnquantizedFusedMoEMethod → FusedMoEKernel → TritonExperts.moe_sum`（opaque `vllm::moe_forward_shared` 内），shared add 在 `MoERunner.forward` 外层**；公开源码可交叉确认 `register_oot`、`mk.FusedMoEKernel`、`TritonExperts.moe_sum` 与 `MoERunner.forward` 可 patch。
- **`moe_sum` 数值契约 = 顺序 FP32 k 归约 → 单次 BF16 cast**：`moe_sum_vec_kernel` 每 lane 维护 `float acc[8]`（BF16 时 16B/2B），按 `k=0..TOPK-1` 顺序加 `float(in[k])` 后 cast；残差 add 在 FP32 做 `bf16(fp32(routed_bf)+fp32(shared_bf))`，合计**两次 BF16 舍入**。
- **shared gate = 3 次 BF16 舍入**：`gate_out=linear(x)` 落 BF16（①），`sigmoid(gate_out)` 落 BF16（②），乘 `shared_mlp_out` 落 BF16（③）；`shared_expert_gate` 是无 bias、`quant_config=None` 的 `ReplicatedLinear(hidden_size,1)`；公开 `qwen2_moe.py` 的 `F.sigmoid(self.expert_gate(x)[0]) * out` 与 `qwen3_next.py` 构造即此契约。
- **小 M 下 eager ABI 严重低估收益**：M=52 eager wall 仅 `1.4008x`（event 1.3480x），CUDA Graph 下 `10.89 → 3.86µs`（**2.82x**）；M=2440 31.16→24.20、M=7616 76.91→68.04µs。~50µs Python/ATen + launch binder 盖住小内核差（见 [c550-kernel-and-serving-benchmark-noise-and-attribution](../../../metax/maca/guides/c550-kernel-and-serving-benchmark-noise-and-attribution.md)）。
- **standalone PROMOTE ≠ serving 收益**：MoE epilogue standalone 11 gates PASS（wall 1.2181/1.2585、traffic 1.2712、q7616 trace 1.25x），集成后跨容器单次 C13 无稳定提升被回滚（`rejected_no_gain`），因 q7616 仅省 ~2.1ms/step，对 ~650ms step 上限 0.3–0.5%。shared gate standalone prod wall 1.3707x、集成 trace 三 kernel→一 kernel，但只跑一次 clean C13。
- 内部 C550 证据：MoE epilogue golden **28/28**、A/A 0.9958、AB1/AB2 wall 1.2181/1.2585；shared gate golden **26/26**、A/A 0.9954、prod wall 1.3707/event 1.3163、11 prod rows 1.286–1.550x、集成 trace n=5156/sum 60.78ms、pure-decode 490.7→141.9µs。

## 活跃 MoE Epilogue 调用链：UnquantizedFusedMoEMethod → FusedMoEKernel → TritonExperts.moe_sum → MoERunner.forward add

公开 `vLLM-metax@2b99eff7` 给出的可验证链接：

| 层 | 公开源码锚点 | 行为 |
|---|---|---|
| 量化方法注册 | `vLLM-metax/vllm_metax/registry/custom_ops/layers/fused_moe/unquantized_fused_moe_method.py:36-114` | `@register_oot`；`__init__` 调 `select_unquantized_moe_backend`；`_init_moe_kernel` 调 `make_unquantized_moe_kernel`；`forward_oot` 转 `forward_native` |
| backend 选择/内核构造 | `vLLM-metax/vllm_metax/model_executor/layers/fused_moe/oracle/unquantized.py:157-205` | `select_unquantized_moe_backend` 优先 TRITON/BATCHED_TRITON，LoRA 强制 TRITON；`make_unquantized_moe_kernel` 返回 `mk.FusedMoEKernel(prepare_finalize, experts)` |
| 专家 finalize | `vLLM-metax/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py:196-214` | `_finalize_expert_output` → `self.moe_sum(expert_output, output, topk_ids, expert_map)` |
| `moe_sum` 包装 | `vLLM-metax/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py:755-767` | `expert_map is not None` 时 `ops.moe_sum(input, output, topk_ids, expert_map)`，否则 `ops.moe_sum(input, output)` |
| 旧路径（兼容参考） | `vLLM-metax/vllm_metax/model_executor/layers/fused_moe/fused_moe.py:2396-2406` | 非模块化 `fused_experts_impl` 也调用 `ops.moe_sum(intermediate_cache3.view(...), out_hidden_states)` |
| MoERunner 外层 | `vLLM-metax/vllm_metax/patch/enhancement/performance/packed_moe_adapter.py:65-115` | `@patch(_MOE_RUNNER, "MoERunner.forward")` 可包装；shared add 在 `forward` 外层而非 `TritonExperts` 内 |

```text
vLLM 0.35 MetaX BF16 MoE（每层）
  MoERunner.forward
    ├─ prepare/finalize + experts（FusedMoEKernel）
    │    └─ TritonExperts.forward → _finalize_expert_output → TritonExperts.moe_sum
    │         └─ ops.moe_sum([T,K,H]→[T,H], topk_ids?, expert_map?) → 顺序 FP32 k → 1×BF16
    └─ shared expert 路径
         └─ MoERunner.forward 外层 add: bf16(fp32(routed_bf)+fp32(shared_bf))  ← 第 2 次 BF16
  （MTP fixed3 另有 draft 层；add 可能被 Inductor 融成 triton_poi_fused_add_all_reduce_*）
```

- **为什么旧入口会误导**：`FusedMoEKernel` 把 prepare/finalize 与 experts 包在同一 opaque 自定义 op（`vllm::moe_forward_shared`）里；hook 挂在 `fused_experts_impl` 或 `MoERunner._forward_impl` 会错过真实调用点。正确可插拔点是 `TritonExperts.moe_sum`（输出 `[T,H]`）与外层 `MoERunner.forward`（shared add）。
- **集成实测 hook（内部 C550）**：env `VLLM_METAX_ENABLE_MOE_SHARED_EPILOGUE`（默认 0）；patch `MoERunner.forward`/`_apply_quant_method`、上游 `SharedExperts.forward` 与 `TritonExperts.moe_sum`；`_moe_sum_shared_epilogue_kernel` 写调用方输出；ContextVar 在 eager 与 CUDA Graph 捕获间传 handoff；静态 eligibility 排除 transforms/scaling/DBO/aux stream/DP-PCP-EP-SP/`skip_final_all_reduce`/pre-reduced output；运行时不合格回退 `ops.moe_sum` + op 内 BF16 add。standalone 28/28、graph-safe，最终未保留（见集成消融）。
- **公开 `direct_register_custom_op` 风格**：`fused_moe.py:1873-1881` 注册 `maca_inplace_fused_experts`（`mutates_args=["hidden_states"]`），`:1971-1980` 注册 `maca_outplace_fused_experts`（`mutates_args=[]`，fake 返回 `torch.empty_like(hidden_states)`）——与 `metax_shared_gate_fused` 同一范式。

## moe_sum 与残差 add 数值契约：顺序 FP32 k 归约 → BF16、FP32 add → BF16、pad-aware 与向量化条件

公开 C++ 实现（`vLLM-metax` libtorch stable `_moe_C`）给出可逐行核对的数学与分派：

| 项 | 公开源码行为（`csrc/libtorch_stable/moe/moe_align_sum_kernels.cu`） |
|---|---|
| 绑定/形状 | `torch_bindings.cpp:25-35`：`moe_sum(Tensor input, Tensor! output, Tensor? topk_ids=None, Tensor? expert_map=None) -> ()`；`:143-160` CUDA 绑定。`input [T,topk,H]`、`output [T,H]` contiguous；`input` 按 stride 读，仅 hidden 连续走向量路径 |
| 累加顺序 | `moe_sum_vec_kernel`（`:420-465`）：`MOE_SUM_VEC=16/sizeof(scalar_t)`（bf16=8）；`float acc[VEC]` 初始 0；`for k in 0..TOPK-1: acc[j]+=float(packed.val[j])`；末尾 `cast<scalar_t>`。顺序 k + 单次 BF16 cast |
| TOPK/pad-aware | TOPK 编译期特化 {1,2,4,6,8,9}，其余 dynamic；传 `topk_ids` 时 `PAD_AWARE=true`，`moe_sum_pad_aware_skip` 跳过 `topk_ids[idx]<0` 或 `expert_map[expert_id]<0` 的槽 |
| 向量化/几何 | `stride_hidden==1 && hidden_size%VEC==0 && stride_token%VEC==0 && stride_topk%VEC==0 && in/out_ptr%16==0`；否则 `moe_sum_scalar_kernel`。向量 grid=`min(ceil(T*(H/VEC)/256),65535)`、block=256；标量 grid=T、block=min(H,1024) |
| 残差 add | IO 层 FP32 相加再 round BF16：`bf16(fp32(routed_bf)+fp32(shared_bf))`；Inductor 在 prefill 可能熔成 `triton_poi_fused_add_all_reduce_*`，算术/舍入点不变 |

**两次舍入的等价 oracle**：

```text
routed_bf = bf16( sum_{k=0..K-1} fp32(routed_bf16[k]) )   # 顺序 k，1 次舍入（moe_sum）
out_bf    = bf16( fp32(routed_bf) + fp32(shared_bf16) )   # 1 次舍入（残差 add）
融合单 CTA：acc=0; for k: acc += float(routed[row,k,col]); r=bf16(acc);
            out[row,col] = bf16(float(r) + float(shared[row,col]))
```

- 内部 C550：独立 probe 确认 `_moe_C.moe_sum == 顺序 FP32 k-order sum 后 round BF16`（M={1,4,7,52,440,1242,7616}），BF16 add == FP32-add-round-BF16；golden **28/28**（含 fallback/nonfinite/graph）。
- launch 优化：标准 JIT screen 在 `M=52,K=8,H=2048` 仅 wall **0.816x**（event 0.793x，JIT dispatch ~32.5µs vs baseline ~26.7µs）；缓存 `CompiledKernel.run` 后 wall **1.1827x** / event 1.1589x（26.756→23.088µs）。block buckets `BLOCK_H=256`(H≤512)/`512`(≤2048)/`1024`，`num_warps=4`（block≤512）或 8。
- eligibility：routed 3D `[M,K,H]` 且 `K∈{1,2,4,8,16}`，shared/out 2D `[M,H]`；CUDA BF16、末维连续、`M/K/H>0`、`M>1` 时 `out.stride(0)>=H`、外层 stride 非负且 `routed.stride(1)>0`；否则回退 `_moe_C.moe_sum`+BF16 add closure（fallback 行因分配临时 tensor 只有 0.60–0.64x，parity-only，不计分）。
- `TritonExperts.moe_sum` 两路径：`expert_map is not None` 传 `topk_ids, expert_map` 触发 pad-aware skip；否则两参不跳槽；融合必须按此决定是否跳过 padded/unowned 槽，否则 EP 下重复累加脏数据。

## Qwen3.5/3.6 Shared-Expert Gate：ReplicatedLinear 2048→1 + sigmoid + mul 与 3 次 BF16 rounding

**公开代码链**（vLLM-MetaX 快照与 vLLM 0.35 路径一致）：

- `vLLM-metax/vllm_metax/models/qwen3_5.py:79`：`from vllm_metax.models.qwen2_moe import Qwen2MoeMLP as Qwen3NextMLP`——Qwen3.5 的 `Qwen3NextMLP` 实际就是 `Qwen2MoeMLP`。
- `vLLM-metax/vllm_metax/models/qwen2_moe.py:145-170` 与 `qwen3_next.py:204-235`：构造 `shared_expert_gate = ReplicatedLinear(config.hidden_size, 1, bias=False, quant_config=None)`，作为 `expert_gate` 传给 `Qwen3NextMLP`/`Qwen2MoeMLP`；生产 `hidden_size=2048` 即 `ReplicatedLinear 2048→1`，输出 BF16 `[M,1]`。
- `vLLM-metax/vllm_metax/models/qwen2_moe.py:105-126`（`Qwen2MoeMLP.forward`）：`gate_up_proj → maybe_fused_act_quant → down_proj` 后执行 `if self.expert_gate is not None: out = F.sigmoid(self.expert_gate(x)[0]) * out`。
- `vLLM-metax/vllm_metax/patch/models/qwen/qwen3_5_moe_loading.py:27-63`：加载期对“配置声明忽略却被 checkpoint 量化成 int8”的 MTP `mlp.shared_expert_gate.weight` 做 `(quantized.float()*scale.float()).to(scale.dtype)` 反量化；融合 guard 必须检查 `bias is None`、BF16、无量化。

**3 次 BF16 rounding 契约**：

```text
x_bf16[M,2048] ─┬─> shared MLP: gate_up → silu_and_mul → down_proj → out_bf16[M,2048]
                └─> expert_gate ReplicatedLinear(2048→1, bias=False) → g_bf16[M,1]  # ①
                       ├─ sigmoid(g_bf16) → s_bf16[M,1]                           # ②
                       └─ s_bf16 * out_bf16 → final_bf16[M,2048]                  # ③
融合单 CTA/行：g=sum_k fp32(x)*fp32(w); g_bf=bf16(g)①; s_bf=bf16(sigmoid(float(g_bf)))②;
               out[j]=bf16(float(s_bf)*float(out_bf16[j]))③
```

- ①必须先把线性输出舍入 BF16 再做 sigmoid；直接用 FP32 `g` 算 sigmoid 会在部分输入偏离 1 ULP；② sigmoid 结果落 BF16 再乘；③乘完写回 BF16。三者缺一都过不了逐位 golden。`qwen3_5_moe_loading.py` 的 MTP 反量化可改变 `shared_expert_gate.weight` 的存储 dtype（通常 BF16）；若权重仍 int8/FP16 或有 `_scale`，融合 guard 应拒绝并回退原表达式。

## 基线 trace、候选内核几何与 eager/CUDA-Graph 实测收益

**基线 trace（MetaX C550-PL，TP2，MTP fixed3 + decode FULL graph + L2 offload ON）**：

| kernel / 注解 | 形状 / 网格 | 时间 | 调用数 |
|---|---|---|---|
| `b16gemvt_kernel`（shared gate 投影） | decode grid `(7,1,1)` block256 | median 5.94µs | 每 decode step 40 target + 3 draft |
| `sigmoid_kernel_cuda`（BF16） | decode grid `(1,1,1)` block256；mixed `(2,1,1)` | median 3.31µs（mixed ~3.58µs） | 43 / decode step |
| `broadcast_uncontiguous<512,8,BFloat16,MulFunctor>` | decode `(4,52)`/`(4,48)`/`(4,44)`/`(4,13)`/`(4,12)`/`(4,11)` block64 | median 2.74–2.88µs；mixed `(4,440)`/`(4,1242)`/`(4,1276)` 13.8–17.7µs | 43 / decode step |
| 合计 | 三 kernel 串联 | ~11–12µs/layer（43 calls/decode） | mixed 40 层/chunk，broadcast ~0.51–1.33ms/chunk |

- 说明：`qwen3_5_shared_silu.py` 已替换 shared activation（SiLU）路径；本任务针对 `Qwen3MoeMLP.forward` 里剩余的 `expert_gate + sigmoid + broadcast` 链。trace 的 40+3 条调用来自“target 40 层 + draft 3 层”，不是单层 43 次。

**候选内核几何与正式结果（内部 C550）**：

| 项 | 值 |
|---|---|
| 内核 | `_shared_gate_fused_kernel`：grid `(M,)`、`BLOCK_K=2048`、`num_warps=4`，按 `BLOCK_K` 循环 K 并 mask；任意 M/K，无精确形状 allowlist |
| 小 M 行为 | 每行一个 CTA；C550 104 AP 在 `M>=~104` 才饱和；更小 M 为 launch/latency-bound（~3.8µs vs 部署 ~9–11µs） |
| 内存/ABI | 返回 `torch.empty_like(out)` 新张量（匹配部署 return-new-tensor ABI）；无内部 scratch、无额外 D2D copy、无 host sync、当前 stream |
| golden / 11 gates | 26/26 逐位 exact；nonfinite parity；graph capture/replay parity；custom-op standalone 与 `torch.compile(fullgraph=True)` exact；11 gates PASS（A/A wall 0.9954x） |
| 生产行（11 行） | wall geomean 1.3707x（取 AB1/AB2 低者）、event 1.3163x；traffic 1.3740/1.3777x（327 calls 省 5,631.8µs）；最差 wall 1.286x；代表 M=52 1.550/1.350x、M=40 1.324/1.379x、M=1276 1.395/1.399x |
| edge/fallback | M=1/4/128/392/2440/7616 1.247–1.439x；K=1024/1536/4096 1.281–1.418x；FP16 fallback 0.952/0.963x、noncontig 0.946/0.942x（parity-only） |
| 集成 trace（49219） | `_shared_gate_fused_kernel` n=5156、median 3.59µs、sum 60.78ms；`sigmoid_kernel_cuda`=0、`broadcast_uncontiguous`=0；shared-gate `b16gemvt` 消除（另 ~18 非 gate 调用残留）；launches 155,343→144,029（-11,314）；pure-decode annotation 490.7→141.9µs（-348.8µs/step，120→40 calls） |
| eager vs CUDA Graph（M=52） | eager wall 1.4008x / event 1.3480x；CUDA Graph **10.89 → 3.86µs = 2.82x**；M=2440 31.16→24.20µs；M=7616 76.91→68.04µs |

- **为什么 eager 只 1.4x**：small-M 的 Python/ATen 与 Triton launch binder（~50µs 量级）盖住 5–8µs 设备差；CUDA Graph 去掉 host 路径后才见 2.82x。评估 tiny kernel 必须同时报 eager wall、event 与 graph-replay（见 Card 5）。
- **launch 计数口径**：n=5156/sum 60.78ms 是整段 5s 捕获总量；pure-decode annotation 是 490.7→141.9µs/step（120→40 calls，每 target step 40 层 × 3 kernel → 40 个 fused）；两者不可混用。

## Custom-Op 注册、双 env 门控、回退矩阵与 fullgraph/CUDA Graph 一致性

**集成 patch 契约（内部 C550，vLLM 0.35 Sage-A1.5 TP2）**：

- 文件/入口：`vllm_metax/patch/models/qwen/qwen3_5_shared_silu.py`（patch `Qwen3MoeMLP.forward`）。原有 shared SiLU env 保留为 `VLLM_METAX_ENABLE_QWEN3_SHARED_SILU_FASTPATH`（默认 False）；新增 `VLLM_METAX_ENABLE_QWEN3_SHARED_GATE_FASTPATH`（默认 False，加在 `vllm_metax/envs.py`）。
- 双 env 门控：patch 模块在任一 env 为真时激活 `Qwen3MoeMLP.forward`；**activation 快速路径仅在 SiLU env 为真时启用**；gate 路径则把 `out = F.sigmoid(self.expert_gate(x)[0]) * out` 替换为 `out = torch.ops.vllm.metax_shared_gate_fused(x, self.expert_gate.weight, out)`，前提 `_can_use_shared_gate` 通过；否则执行原表达式。
- 注册方式：`direct_register_custom_op(op_name="metax_shared_gate_fused", op_func=_shared_gate_fused_impl, mutates_args=[], fake_impl=_shared_gate_fused_fake)`。`_shared_gate_fused_impl` 分配 `torch.empty_like(out)` 并在当前 stream 发射 mcTriton 内核；`mutates_args=[]` 让 Inductor 视为 opaque functional op；fake 返回 `torch.empty_like(out)`。公开 `fused_moe.py:1873-1980` 的 `maca_inplace_fused_experts`/`maca_outplace_fused_experts` 为同一范式（前者 `mutates_args=["hidden_states"]`，后者 `[]` + fake）。验证：standalone/fullgraph exact、CUDA Graph parity、golden 26/26；env 不设即回滚。

| 回退条件 | 快速路径要求 | 不满足时 |
|---|---|---|
| gate / 量化 / LoRA | `expert_gate` 存在、`bias is None`、权重 BF16 contiguous `[1,K]` 或 `[K]`；`quant_config=None`、无 LoRA/adapter | 原 `F.sigmoid(self.expert_gate(x)[0]) * out` |
| `x` / `out` / `M=0` | 2D 同形 `[M,K]`、contiguous BF16、`M>0`、`K>0`、权重维度匹配；`M=0` 拒绝 | 原路径；FP16/非 2D/非连续/空 batch 均回退 |
| 布局 / 环境 | `x`/`out` 连续；任意 K 由 kernel 循环 `BLOCK_K=2048`；对应 env 为真且 `_can_use_shared_gate` 通过 | 原路径 |

- **`mutates_args=[]` 与 `fake_impl` 不能省**：返回新张量的实现若声明 mutates 输入会改变 Inductor alias 分析与图捕获；缺 fake 会在 `torch.compile` 追踪期无 shape 信息而 graph break。**M=0 guard 重要**：CUDA Graph/compile 的 dummy 空批可能以 `M=0` 调 `forward`；回退原表达式最稳。integrated trace 中 `sigmoid`/`broadcast` 归零、shared-gate `b16gemvt` 消除、launch -11,314，证明三 kernel→一 kernel；但 `b16gemvt` 仍有 ~18 个非 gate 调用，别把“b16gemvt=0”当全局判据。

## 集成消融边界：standalone PROMOTE 不承诺 serving 收益

**MoE epilogue（任务 01）**：standalone 11 gates PASS（A/A 0.9958x；AB1/AB2 wall 1.2181/1.2585x；traffic 1.2712x；生产行 1.1265–1.4516x；M=7616 1.2514x）。集成到 49219（MTP3 + decode graph + L2 offload ON）：

| 证据 | 数值 |
|---|---|
| 集成 trace | `_moe_sum_shared_epilogue_kernel` **426 calls / 85.876 ms**；`moe_sum_vec_*` 0、`triton_poi_fused_add_all_reduce_*` 0、BF16 add 0 |
| 匹配 q7616 | 40 fused calls **8.226ms**（205.7µs/call）vs 7.660ms `moe_sum_vec_kernel` + 2.660ms shared-add = **10.320ms**（258.0µs/call，**1.25x**），match standalone M=7616 219.73 vs 274.97µs（1.2514x） |
| GSM8K fixed200 | pg2560 baseline 195/200（bad `{12,89,119,163,182}`）；MoE-only 49525 195/200 同一 bad set；MTP-only 193/200；MTP+MoE 193/200（多出失败属 MTP 方差） |
| Clean C13 300s（server-normalized tok/s） | pg2560 531.52；MTP-only 544.16；MTP+MoE r1 539.94 / r2 533.11；MoE-only 528.30（各 arm completed 190–195） |
| 结论 | 去掉 ~2.1ms/step（q7616），但跨容器单次 C13 无稳定提升，对 ~650ms step 理论上限仅 **0.3–0.5%**（欠功率）；按“无提升不留代码”回滚，`integration.status=rejected_no_gain` |

**Shared gate（任务 02）**：standalone prod wall 1.3707x；集成 49219（env silu+gate=1，fresh cache）trace 证明 kernel 替换与 -11,314 launches、-348.8µs/target decode step；GSM8K val 10/10、full 193/200（wrong `[12,87,89,138,163,182]`+truncated119；对照 siluact 194/200，≤1% 协议带内）；clean C13 单次 run：190 completed + 3 cancelled、0 errors，server-normalized **518.21 tok/s**（`(gen_delta - warmup)/329.944s`，`176,753=5,774+170,979`），AIPerf completed-token **499.50 tok/s**（3 cancelled 的 6,172 tokens 未计入），对照 siluact 191/0 518.52。`--no-fixed-schedule` 使完成集与 tail 不可比，不能归因 goodput/TTFT/ITL；终态 `validated_single_run`，需 paired same-host repeats（详见 [c550-kernel-and-serving-benchmark-noise-and-attribution](../../../metax/maca/guides/c550-kernel-and-serving-benchmark-noise-and-attribution.md)）。

## 源码与实践证据

| 事实 | 公开源码锚点（vLLM-metax@2b99eff7） | 内部经验锚点 | 级别 |
|---|---|---|---|
| `UnquantizedFusedMoEMethod` OOT 注册与内核构造 | `vLLM-metax/vllm_metax/registry/custom_ops/layers/fused_moe/unquantized_fused_moe_method.py:36-114`、`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/oracle/unquantized.py:157-205` | `01` §1/§2-1 | 公开源码 + C550 集成 |
| `TritonExperts._finalize_expert_output → moe_sum` | `vLLM-metax/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py:196-214`、`:755-767` | `01` §1/§2-1 | 公开源码 + C550 集成 |
| `moe_sum` 顺序 FP32 累加与 pad-aware | `vLLM-metax/csrc/libtorch_stable/moe/moe_align_sum_kernels.cu:420-465`、`:829-900`、`vLLM-metax/csrc/libtorch_stable/moe/torch_bindings.cpp:25-35` | `01` §1/§2-4/§3 | 公开源码 + C550 实测 |
| 旧 `fused_experts_impl` 调用点 | `vLLM-metax/vllm_metax/model_executor/layers/fused_moe/fused_moe.py:2396-2406` | `01` §2-1（入口写错的纠正） | 公开源码 + C550 集成 |
| `MoERunner.forward` 可 patch | `vLLM-metax/vllm_metax/patch/enhancement/performance/packed_moe_adapter.py:65-115` | `01` §2-1/§2-6 | 公开源码 + C550 集成 |
| `Qwen2MoeMLP.expert_gate` 与三次舍入 | `vLLM-metax/vllm_metax/models/qwen2_moe.py:105-130`、`:145-170`、`vLLM-metax/vllm_metax/models/qwen3_next.py:204-235`、`vLLM-metax/vllm_metax/models/qwen3_5.py:79-79` | `02` §1/§4.1 | 公开源码 + C550 实测 |
| shared-expert gate 加载/量化边界 | `vLLM-metax/vllm_metax/patch/models/qwen/qwen3_5_moe_loading.py:27-63` | `02` §2-6/§4.1 | 公开源码 |
| trace/性能/集成数字 | —（vLLM 0.35 服务端 trace） | `01`/`02` §1/§2、`SUMMARY` §3.1-7/§4 | 内部 C550 实测（待复测） |

## 陷阱与 Trick 五问

| 问题 | 现象 | 根因 | 修复 / Trick | 验证 |
|---|---|---|---|---|
| 为什么 patch `fused_experts_impl` / `MoERunner._forward_impl` 不生效？ | hook 不触发或重复 add | vLLM 0.35 活跃链是 `FusedMoEKernel` 内的 `TritonExperts.moe_sum` + `MoERunner.forward` 外层 add | 以 `TritonExperts.moe_sum` 与外层 `MoERunner.forward` 为挂点；用 trace 的 `vllm::moe_forward_shared`/kernel 名验证 | golden 28/28，trace 426 calls/85.876ms |
| 融合 `moe_sum + add` 为什么会差 1 ULP？ | 与部署 baseline 逐位不等 | 把 k 累加拆成 BF16 部分和，或把 add 放 FP32 只舍入一次 | 顺序 `float acc[VEC]` 累加 → cast BF16 → FP32 add shared → cast BF16；严格两次舍入 | 28/28 bitwise；独立 FP32 顺序 oracle |
| shared gate 为什么必须 3 次 BF16 舍入？ | 与 `F.sigmoid(F.linear(...)) * out` 不逐位 | 用 FP32 gate 直接算 sigmoid，或省略 sigmoid 后 BF16 舍入 | 先 `bf16(linear)` → `bf16(sigmoid)` → `bf16(mul)`；用 FP64 oracle 仅做误差包络，逐位以部署 PyTorch 表达式为准 | golden 26/26 exact；fullgraph exact |
| 小 M 为什么 eager 只有 1.4x？ | eager wall 1.4008x，但设备只省几 µs | ~50µs Python/ATen + Triton binder 主导；M=52 时 kernel ~10.89µs | 报 eager wall、event 与 CUDA Graph replay 三组；graph 下 10.89→3.86µs（2.82x） | 集成 trace pure-decode 490.7→141.9µs |
| 为什么 standalone PROMOTE 集成后回滚？ | C13 单次无稳定提升 | q7616 仅省 2.1ms/step，对 650ms step 上限 0.3–0.5%，单次跨容器 C13 欠功率 | 集成前算理论上限并做 paired same-host repeats；区分“证据不足”与“确认无提升” | 01 集成表；02 单次 run caveat |

## 未决问题与验证边界

- C550 实测、vLLM 0.35 trace、`qwen3_5_shared_silu.py` 双 env 与 `VLLM_METAX_ENABLE_MOE_SHARED_EPILOGUE` 来自内部经验（`c550-operator-experience-20261224`），**未由本知识仓在物理 C550 上独立复跑**；接入前需复测 golden、trace 调用数与 graph 回放。
- 公开快照 `vLLM-metax@2b99eff7` 不包含上游 `vllm::moe_forward_shared` 自定义 op 与 vLLM 0.35 的 `moe_runner.py` 源码；本卡用同仓 `UnquantizedFusedMoEMethod`/`FusedMoEKernel`/`TritonExperts.moe_sum`/`MoERunner.forward` patch 点与 `moe_align_sum_kernels.cu` 交叉核对，upstream 自定义 op 的逐行实现未独立审计。
- `moe_sum` 融合候选的 fallback 行因分配临时输出只有 0.60–0.64x（parity-only，不计分）；若生产集成不能保持调用方自有缓冲，需要重估 fallback 成本。
- shared gate 仅跑了一次 clean C13（190 completed + 3 cancelled），AIPerf `--no-fixed-schedule` 导致完成集与 tail 不可比；paired same-host repeats、gate-only 与 env 回滚 E2E 未测，不能宣称吞吐/尾延迟收益。
- MoE epilogue 集成被拒是“无一致 E2E 提升”，非 kernel 错误；未来有 paired E2E 数据或更大 M 占比时重估 2.1ms/step 影响。
- 公开源码中 `ReplicatedLinear` 对量化/LoRA/bias 的分支未展开；融合 guard 须覆盖这些回退，MTP 量化 gate 权重混合 dtype 需单独回归。
