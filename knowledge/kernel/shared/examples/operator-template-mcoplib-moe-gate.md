---
type: Example
title: mcoplib MoE gate 算子模板
description: mcoplib fused_moe_gate_deepseek 的独立可运行抽取模板；覆盖 sigmoid/softmax 门控选择、分组 top-k、可选重归一化与缩放，记录 C500 单模板验证边界。
tags:
- task.implementation
- task.validation
- topic.operators
- topic.model_architecture
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/templates/operator-template-mcoplib-moe-gate.md
  locator: wiki/templates/operator-template-mcoplib-moe-gate.md
- key: template-readme
  role: primary
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/mcoplib-moe-gate/README.md#L1-L111
  locator: artifacts/templates/mcoplib-moe-gate/README.md#L1-L111
- key: template-results
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/mcoplib-moe-gate/results.txt#L1-L76
  locator: artifacts/templates/mcoplib-moe-gate/results.txt#L1-L76
- key: template-provenance
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/mcoplib-moe-gate/PROVENANCE.yaml#L1-L51
  locator: artifacts/templates/mcoplib-moe-gate/PROVENANCE.yaml#L1-L51
- key: code-host
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_moe_gate_deepseek.cu#L64-L138
  locator: op/fused_moe_gate_deepseek.cu#L64-L138
- key: code-kernel
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/fused_moe_gate_deepseek.cuh#L129-L365
  locator: kernel/fused_moe_gate_deepseek.cuh#L129-L365
- key: code-test
  role: evidence
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/unit_test/test_fused_moe_gate_deepseek.py
  locator: unit_test/test_fused_moe_gate_deepseek.py
- key: code-bench
  role: evidence
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/benchmark/runners/mcoplib_mxbenchmark_fused_moe_gate_deepseek_runners.py
  locator: benchmark/runners/mcoplib_mxbenchmark_fused_moe_gate_deepseek_runners.py
aliases:
- template-mcoplib-moe-gate
- mcoplib-moe-gate
- fused-moe-gate
- maca
- moe
- routing
- topk
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
source_paths:
- op/fused_moe_gate_deepseek.cu
- kernel/fused_moe_gate_deepseek.cuh
- unit_test/test_fused_moe_gate_deepseek.py
- benchmark/runners/mcoplib_mxbenchmark_fused_moe_gate_deepseek_runners.py
claims:
- id: moe-gate-semantics
  kind: code
  section: 算子语义与实现位置
  scope:
    platforms:
    - c500
  evidence:
  - code-kernel
  - code-host
  locator: kernel/fused_moe_gate_deepseek.cuh#L129-L243; L316-L365; op/fused_moe_gate_deepseek.cu#L78-L138
  note: 门控在 fw_sim=sigmoid(w) 上加 correction_bias 仅用于选择，返回权重取无偏 global_score；支持 DEEPSEEK(moe_type=0)/SGLANG(moe_type=1) 两种缩放方向与共享专家布局，host 只接受枚举的 (shared_experts, experts, groups, topk, moe_type) 组合。
- id: c500-template-validation
  kind: doc
  section: C500 验证记录
  scope:
    platforms:
    - c500
  evidence:
  - template-results
  - template-provenance
  - template-readme
  locator: artifacts/templates/mcoplib-moe-gate/results.txt#L1-L76
  note: 2026-12-04 单卡 C500 模板构建成功、8/8 测试通过（16 tokens；experts 256/320/384/448；groups 8/1；FP16/BF16/FP32；scale 1.0-10.5；top-k 7 与 int32 输入被拒）；benchmark 0.121240 ms 与 3.75x 仅相对逐调用分配的 torch reference。
- id: moe-gate-limits
  kind: code
  section: 限制与反例
  scope:
    platforms:
    - c500
  evidence:
  - code-host
  - code-kernel
  - template-results
  locator: op/fused_moe_gate_deepseek.cu#L99-L138; artifacts/templates/mcoplib-moe-gate/results.txt#L70-L76
  note: 仅 gate；float64 进入 dispatch macro 但 kernel 打印 unsupported 后不写输出；top-k 顺序不保证稳定需按行排序比较；DEEPSEEK 复用 routed_scaling_factor，SGLANG 使用 1/routed_scaling_factor 且共享专家占最后一个槽位。
gaps: []
---
# mcoplib MoE gate 算子模板

本模板是 mcoplib `fused_moe_gate_deepseek` 的独立可运行抽取（KernelWiki 固定快照 `artifacts/templates/mcoplib-moe-gate/`，来源于 `MetaX-MACA/mcoplib@39511c53`）。它计算 MoE 路由前的 gate：sigmoid（代码当前路径）分数、用于选择的 correction bias、分组 top-k、可选重归一化、routed scaling 与可选共享专家槽位。模板只保留一个算子的 host dispatch 与 device kernel；专家 GEMM 与 scatter 不在范围内。整体核型导航见 [kernel-archetypes](kernel-archetypes.md)（MoE routing）。

## 算子语义与实现位置

- **选择与权重分离**：kernel phase 1 计算 `fw = sigmoid(w)`（`fw_sim = rcp(1+exp(-fw))`），把 `fw_sim + bias`（`fw_bf16`）作为排序/分组掩码的分数，但把无偏的 `fw_sim` 写入 `global_score`；phase 2 取 `global_score[idx]` 作为输出权重。若 `renormalize` 则对选中权重求和并归一化，再乘以 `scale_factor`。不要误以为 correction bias 参与输出权重。
- **DeepSeek 与 SGLang 方向相反**：host 端 `moe_type==0 (DEEPSEEK)` 时 `scale_factor = *routed_scaling_factor`；`moe_type==1 (SGLANG)` 时 `scale_factor = 1.0f / (*routed_scaling_factor)`（`op/fused_moe_gate_deepseek.cu:88-93`）。SGLang 路径在 `NUM_SHARED_EXPERTS>0` 时把最后一个选中槽位替换为附加共享专家索引，并将该槽权重设为 `top_k_sum * scale_factor`（`kernel/fused_moe_gate_deepseek.cuh:334-365`）。
- **输出与调用约定**：`gating_outputs` 形状 `[bs, num_experts]`，`correction_bias` 形状 `[num_experts]`，输出 `out_routing_weights` 为 FP32 `[bs, num_selected_experts]`，`out_selected_experts` 为 INT32 `[bs, num_selected_experts]`，均由调用方预分配。
- **Host 枚举表**：`LAUNCH_MOE_GATE` 只列出 `experts ∈ {256, 320, 384, 448}`、`groups=8/1`、`topk=8`（无共享专家）或 `9`（有共享专家）的固定组合（`op/fused_moe_gate_deepseek.cu:99-136`）；其他组合触发 `TORCH_CHECK(false, "Invalid arguments ...")`。`num_shared_experts==0` 要求 `topk==8`，`>0` 要求 `topk>=9`（第 94-97 行）。

## 模板文件与构建

`artifacts/templates/mcoplib-moe-gate/` 的落地映射：

| 模板文件 | mcoplib 来源 | 作用 |
|---|---|---|
| `src/fused_moe_gate.cu` | `op/fused_moe_gate_deepseek.cu` | host dispatch 与 pybind 函数 |
| `src/fused_moe_gate_kernel.cuh` | `kernel/fused_moe_gate_deepseek.cuh` | device kernel（数学与 launch 表不变） |
| `src/pybind.cpp` | `op/pybind.cpp` 的 `fused_moe_gate_deepseek` 注册 | 独立模块绑定 |
| `tests/test_fused_moe_gate.py` | `unit_test/test_fused_moe_gate_deepseek.py` | 正确性与拒绝测试 |
| `bench/bench_fused_moe_gate.py` | `benchmark/runners/mcoplib_mxbenchmark_fused_moe_gate_deepseek_runners.py` | burst 事件计时 |

模板去掉了 debug trace/dump plumbing，用 pytest + torch events 重写测试与 benchmark；构建用 `cucc -x maca` 与 torch 头文件，不重编 mcoplib 包。

```bash
bash build.sh
python3 -m pytest tests/test_fused_moe_gate.py -q
python3 bench/bench_fused_moe_gate.py --json bench/bench_result.json
```

## C500 验证记录

归档记录（2026-12-04，物理 GPU 4，`CUDA_VISIBLE_DEVICES=4` 重编号为 logical 0；MACA 3.8.2.6、cucc 1.0.0 (890c70f3aa)、torch 2.10.0+metax3.8.2.2）：

- 构建退出码 0，模块可导入。
- 正确性 8/8 通过：16 tokens；experts 256/320/384/448；top-k 8；groups 8/1；top-k groups 4/1；FP16/BF16/FP32；scale 1.0/1.5/3.0/5.5/10.5；不支持的 top-k=7 与 int32 输入被拒绝。
- benchmark 条件：4096 tokens × 256 experts，top-k 8，8 groups，4 top-k groups，BF16，scale 1.0，burst 32，rep 20；kernel 中位 `0.121240 ms`，A/A 中位 `0.121268 ms`（差 0.000028 ms，低于 1%），torch reference 中位 `0.454976 ms`。
- **反例/边界**：reference 每次调用重新分配输出且不是调优库，因此 `3.75x` 只是本模板的说明性比值；它不是生产路由性能或芯片峰值。A/A 仅验证短时重复稳定性。

## 限制与反例

- 仅覆盖 gate；不包含 expert GEMM、combine/scatter 或完整 MoE 层。输出排序不保证稳定（top-k 顺序可能变化，测试应逐行排序比较集合）。
- `float64` 会被 `AT_DISPATCH_FLOATING_TYPES_AND2` 宏接受进入 dispatch，但 kernel 打印 `fused_moegate_topk unsupported double type.` 后直接返回、不写输出；因此只应使用 FP16/BF16/FP32，且负向测试用 int32 覆盖宏外拒绝路径。
- 模板只记录 C500 单机结果；C550 同属 xcore1000 家族但未运行，C600U 是不同目标，均不作支持或性能声明。
- 共享专家的随机槽位使用 `clock64()` 作为种子（`kernel/fused_moe_gate_deepseek.cuh:342-353`），不同 block/运行可能得到不同共享专家索引；不要假设两次运行共享槽位一致。

## 参考与旧链接

- 旧 Wiki 页面：[operator-template-mcoplib-moe-gate](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/templates/operator-template-mcoplib-moe-gate.md)（`template-mcoplib-moe-gate`）
- 相关卡：[template-kernel-archetypes](kernel-archetypes.md)、[kernel-moe](../operators/moe.md)、[pattern-moe-routing-corruption](../runbooks/moe-routing-corruption.md)
- 旧来源：`repo-mcoplib-readme`、`sdk-maca-3-8-2-6`
- 结构化字段（溯源）：`library: mcoplib`、`language: cuda-cpp`、`template_path: artifacts/templates/mcoplib-moe-gate`、`source_repo: mcoplib`、`source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de`、`validation: {status: verified, chip: c500}`、`confidence: verified`
