---
type: Example
title: 独立式 BF16 分块 GEMM 与 RMSNorm 反向算子模板
description: 基于 KernelWiki 固定模板的独立 CUDA-C++ 实现，覆盖 BF16 GEMM 与 RMSNorm 反向；仅记录 C500 round-10 回放结果与边界。
tags:
- task.implementation
- task.validation
- topic.performance
- topic.precision
- topic.memory
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/templates/operator-template-standalone-bf16-training.md
  locator: wiki/templates/operator-template-standalone-bf16-training.md
- key: template-readme
  role: primary
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-bf16-training/README.md#L1-L29
  locator: artifacts/templates/standalone-bf16-training/README.md#L1-L29
- key: template-kernels
  role: implementation
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-bf16-training/kernels.cu#L15-L130
  locator: artifacts/templates/standalone-bf16-training/kernels.cu#L15-L130
- key: template-provenance
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-bf16-training/PROVENANCE.yaml#L1-L44
  locator: artifacts/templates/standalone-bf16-training/PROVENANCE.yaml#L1-L44
- key: gemm-results
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-bf16-training/replay-c500/gemm-results.json
  locator: artifacts/templates/standalone-bf16-training/replay-c500/gemm-results.json
- key: gemm-benchmark
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-bf16-training/replay-c500/gemm-benchmark.json
  locator: artifacts/templates/standalone-bf16-training/replay-c500/gemm-benchmark.json
- key: rms-results
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-bf16-training/replay-c500/rms-results.json
  locator: artifacts/templates/standalone-bf16-training/replay-c500/rms-results.json
- key: rms-benchmark
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-bf16-training/replay-c500/rms-benchmark.json
  locator: artifacts/templates/standalone-bf16-training/replay-c500/rms-benchmark.json
- key: kda-checks
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-bf16-training/replay-c500/gemm-kda.json
  locator: artifacts/templates/standalone-bf16-training/replay-c500/gemm-kda.json; rms-kda.json
- key: sdk-env
  role: constraint
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md#L1-L80
aliases:
- template-standalone-bf16-training
- standalone-bf16-training
- bf16-training
- maca
- cuda-cpp
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
source_paths:
- kernels.cu
- build.sh
claims:
- id: gemm-rms-contract
  kind: code
  section: 算子契约与入口
  scope:
    platforms:
    - c500
  evidence:
  - template-readme
  - template-kernels
  locator: artifacts/templates/standalone-bf16-training/README.md#L1-L12; kernels.cu#L104-L130
  note: BF16 行优先 GEMM 与 RMSNorm 反向的缓冲区、入口、控制路径和边界由模板 README 与 kernels.cu 定义；仅该模板实现。
- id: round10-gemm-rms-record
  kind: doc
  section: C500 round-10 回放记录
  scope:
    platforms:
    - c500
  evidence:
  - gemm-results
  - gemm-benchmark
  - rms-results
  - rms-benchmark
  - kda-checks
  - template-provenance
  locator: replay-c500/*.json
  note: 归档回放记录显示 GEMM 与 RMSNorm 反向各 5 个形状 correct/deterministic，主形状相对同二进制控制路径为 1.75x / 2.00x；对比对象是内置控制路径而非调优库，记录绑定 source/binary SHA256。
- id: standalone-limits
  kind: doc
  section: 适用范围与边界
  scope:
    platforms:
    - c500
  evidence:
  - template-readme
  - template-kernels
  - template-provenance
  note: 仅 BF16 连续缓冲区、固定 eps=1e-5、无 transpose/bias/epilogue；C550/C600U 未运行；模板来自派生任务树，不是 SDK 头或生产库。
gaps: []
---
# 独立式 BF16 分块 GEMM 与 RMSNorm 反向算子模板

本卡对应 KernelWiki 固定快照中的独立任务树 `artifacts/templates/standalone-bf16-training/`（`PROVENANCE.yaml` 记为从 metax-eval round-10 回放导入的派生模板）。它提供两个 furthest 的 CUDA-C++ 设备实现及其 C 入口：BF16 行优先 GEMM 与 BF16 RMSNorm 反向；并附带 round-10 C500 回放的正确性/计时 JSON。模板不是生产库或 SDK 头文件，`cucc` 编译后的动态库由调用方加载。

## 算子契约与入口

- **GEMM**：输入为行优先 BF16 `A[M,K]`、`B[K,N]`，输出 `C[M,N]`；`baseline=1` 为控制路径（每线程一个输出），`baseline=0` 为候选路径（每线程持有 2×2 输出 tile）。控制路径与候选路径都在共享内存 tile 中对输入尾部零填充，以 FP32 累加，只在写回时舍入一次到 BF16。任一维小于 64 时强制走控制路径。
- **RMSNorm 反向**：输入 BF16 `x[T,H]`、`dy[T,H]`、权重 `weight[H]`；调用方需提供输出 BF16 `dx[T,H]`、FP32 `dw[H]`、FP32 `reciprocal[T]` 与 FP32 `parts[ceil(T/128),H]`。`rms_dx` 用 FP32 平方和与加权点积归约；`dw` 按固定顺序合并部分行；行块数少于 8 时走控制路径以避免额外合并 launch。`eps=1e-5`，仅在写回 `dx` 时做 BF16 舍入。
- **入口与同步**：导出的 C 入口接收连续设备缓冲区和调用方 CUDA stream；返回值是 launch 状态，调用方必须同步 stream 检查异步错误。基线选择器 0 运行候选实现，1 运行控制实现。

## 代码位置与结构化字段

| 位置（KernelWiki 快照） | 作用 |
|---|---|
| `README.md:1-29` | 入口、缓冲区所有权、边界条件与 round-10 复放入口 |
| `kernels.cu:15-49` | `gemm_tile` 共享内存 tile 与 BF16→FP32 累加 |
| `kernels.cu:50-103` | `rms_dx`、`rms_dw`、`rms_dw_merge` |
| `kernels.cu:104-130` | C 入口、维度守卫（`m<64/n<64`、`count<8`）与路径选择 |

旧 Wiki 结构化字段（溯源）：`library: standalone`、`language: cuda-cpp`、`dtypes: [bf16]`、`template_path: artifacts/templates/standalone-bf16-training`、`operators: [gemm, rmsnorm-backward]`、`validation: {status: verified, chip: c500}`。

## C500 round-10 回放记录

归档记录位于 `replay-c500/*.json`。PROVENANCE 记录 `retrieved_at: 2026-12-05`，每个 JSON 绑定同一二进制 SHA256（GEMM/RMS 共享 `58e70848…`）；正确性与计时来自同二进制 ABBA 对比（`baseline_class: simt-reference`），计时使用事件窗口。

| 算子 | 记录的主形状 | 候选/控制比 | 其他已记录形状（候选/控制比） |
|---|---|---:|---|
| GEMM | `4096×4096×4096` | 1.75× | `1×4096×4096` 1.00×、`4096×1×4096` 1.00×、`512×512×8192` 1.39×、`33×37×4096` 1.00× |
| RMSNorm 反向 | `8192×4096` | 2.00× | `1×4096` 1.00×、`33×37` 0.99×、`512×7168` 1.00×、`65536×1024` 6.45× |

- 正确性结果文件（`gemm-results.json` / `rms-results.json`）对这 5 个形状给出 `correct: true`、`deterministic: true`，并记录负向对照 margin。
- KDA 记录（`gemm-kda.json` / `rms-kda.json`）对两份 benchmark 记录均 `passed: true`，`window_floor_ms: 2.0`；这是对计时窗口的接受检查，不是新的硬件测量。
- **反例/限制**：主形状比值只是相对模板内置 SIMT 控制路径的 ABBA 结果，既不是对调优库的比较，也不是 C500 峰值吞吐或 roofline 结论；守卫形状大多约 1×，`h=37` 等小形状甚至略慢，说明收益依赖形状。不要把 1.75×/2.00× 外推到其他形状、芯片或生产算子。

## 适用范围与边界

- 仅覆盖 BF16 连续输入、模板给定的 GEMM（`alpha=1, beta=0`，无 bias/activation/转置）与 RMSNorm 反向（`eps=1e-5`）；不覆盖 FP16/FP32 输入、非连续 stride、任意 eps、融合残差或其他布局。
- 只记录 C500 + 归档时的 MACA/cucc 工具链产物；C550/C600U 未运行、不作声明。CUDA-C++ 源码由 `cucc`/MACA 编译；不要把其中 `__syncthreads`、共享内存或 `cudaStream_t` 当作 NVIDIA 硬件行为证据。
- 模板来自派生任务树，`PROVENANCE.yaml` 的 `source_commit` 为空；它不绑定上游 Git 提交，身份由文件 SHA256 和回放记录约束。若移植到新问题，需重新验证形状守卫、所有缓冲区和确定性。

## 参考与旧链接

- 旧 Wiki 页面：[operator-template-standalone-bf16-training](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/templates/operator-template-standalone-bf16-training.md)（`template-standalone-bf16-training`）
- 相关卡：[template-kernel-archetypes](kernel-archetypes.md)
- 旧来源：`sdk-maca-3-8-2-6`（KernelWiki 记录的本机 SDK 3.8.2.6 环境）

## 旧链接保留

- [worked tree](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-bf16-training/README.md)
- [GEMM evidence](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-bf16-training/replay-c500/gemm-benchmark.json)
- [RMSNorm backward evidence](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-bf16-training/replay-c500/rms-benchmark.json)
