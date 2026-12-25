---
type: Example
title: 独立式掩码 softmax 与包含式 cumprod 行算子模板
description: 独立 CUDA-C++ 行算子模板：FP32 掩码行 softmax 与包含式 cumprod；仅记录 C500 round-10 回放结果与契约边界。
tags:
- task.implementation
- task.validation
- topic.operators
- topic.precision
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/templates/operator-template-standalone-row-ops.md
  locator: wiki/templates/operator-template-standalone-row-ops.md
- key: template-readme
  role: primary
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-row-ops/README.md#L1-L29
  locator: artifacts/templates/standalone-row-ops/README.md#L1-L29
- key: template-kernels
  role: implementation
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-row-ops/kernels.cu#L1-L128
  locator: artifacts/templates/standalone-row-ops/kernels.cu#L1-L128
- key: template-provenance
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-row-ops/PROVENANCE.yaml#L1-L44
  locator: artifacts/templates/standalone-row-ops/PROVENANCE.yaml#L1-L44
- key: softmax-results
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-row-ops/replay-c500/softmax-results.json
  locator: artifacts/templates/standalone-row-ops/replay-c500/softmax-results.json
- key: softmax-benchmark
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-row-ops/replay-c500/softmax-benchmark.json
  locator: artifacts/templates/standalone-row-ops/replay-c500/softmax-benchmark.json
- key: cumprod-results
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-row-ops/replay-c500/cumprod-results.json
  locator: artifacts/templates/standalone-row-ops/replay-c500/cumprod-results.json
- key: cumprod-benchmark
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-row-ops/replay-c500/cumprod-benchmark.json
  locator: artifacts/templates/standalone-row-ops/replay-c500/cumprod-benchmark.json
- key: kda-checks
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-row-ops/replay-c500/softmax-kda.json
  locator: artifacts/templates/standalone-row-ops/replay-c500/softmax-kda.json; cumprod-kda.json
aliases:
- template-standalone-row-ops
- standalone-row-ops
- masked-softmax
- cumprod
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
- id: row-ops-contract
  kind: code
  section: 算子契约与入口
  scope:
    platforms:
    - c500
  evidence:
  - template-readme
  - template-kernels
  locator: artifacts/templates/standalone-row-ops/README.md#L1-L12; kernels.cu#L24-L127
  note: 掩码行 softmax 要求 FP32 logits + uint8 keep mask 且每行至少一个保留 lane；cumprod 为 FP32 包含式前缀积、尾部恒等元 1；cols<=128 走串行控制路径。
- id: round10-row-ops-record
  kind: doc
  section: C500 round-10 回放记录
  scope:
    platforms:
    - c500
  evidence:
  - softmax-results
  - softmax-benchmark
  - cumprod-results
  - cumprod-benchmark
  - kda-checks
  - template-provenance
  locator: replay-c500/*.json
  note: 归档回放记录显示两算子各 5 个形状 correct/deterministic，主形状相对同二进制行串行控制路径为 11.84x / 10.27x；对比不是生产库或硬件峰值，记录绑定 source/binary SHA256。
- id: row-ops-limits
  kind: doc
  section: 适用范围与边界
  scope:
    platforms:
    - c500
  evidence:
  - template-readme
  - template-kernels
  - template-provenance
  note: 仅 FP32 连续行缓冲、固定 mask 语义和包含式 cumprod；不覆盖其他 dtype/非连续输入/反向；C550/C600U 未运行。
gaps: []
---
# 独立式掩码 softmax 与包含式 cumprod 行算子模板

本卡对应 KernelWiki 固定快照中的 `artifacts/templates/standalone-row-ops/`（`PROVENANCE.yaml` 记为从 metax-eval round-10 回放导入的派生模板）。它把两个按行计算的算子打包为同一 CUDA-C++ 编译单元：带 keep mask 的 FP32 行 softmax，以及 FP32 包含式 cumprod；并附带 round-10 C500 回放的正确性/计时 JSON。

## 算子契约与入口

- **掩码行 softmax**：输入 FP32 logits 与 `uint8` keep mask，最后一维归约；**每行至少保留一个 lane**（全掩码行不在契约内）。块实现先在保留 lane 上求最大值，再对平移后的指数求和，被掩码 lane 输出 0。调用方提供连续设备缓冲区与 CUDA stream；入口返回 launch 状态，调用方负责同步检查异步错误。
- **包含式 cumprod**：FP32 输入，按行计算包含当前位置的前缀积，尾部恒等元为 1；每个 block 扫描一行，并把上一 tile 的乘积带入下一 tile。`baseline=1` 为行串行控制路径，`baseline=0` 为块扫描候选路径；对行宽不超过 128 的两个行算子均改用串行路径以避免 block 级开销。
- **Round-10 测试输入**：cumprod 使用接近 1 的有限输入；覆盖非 2 的幂高度、单行、宽行与主形状。

## 代码位置与结构化字段

| 位置（KernelWiki 快照） | 作用 |
|---|---|
| `README.md:1-29` | 缓冲区所有权、入口、mask/cumprod 边界与复放命令 |
| `kernels.cu:24-59` | `softmax_scalar` / `softmax_block` |
| `kernels.cu:60-109` | `product_scalar` / `product_block` |
| `kernels.cu:110-128` | `row_softmax` / `row_cumprod` C 入口与 `cols<=128` 路径切换 |

旧 Wiki 结构化字段（溯源）：`library: standalone`、`language: cuda-cpp`、`dtypes: [fp32]`、`template_path: artifacts/templates/standalone-row-ops`、`operators: [masked-softmax, cumprod]`、`validation: {status: verified, chip: c500}`。掩码 softmax 的稳定契约条目另见 [kernel-archetypes](kernel-archetypes.md) 的 `masked-softmax-row-fp32`。

## C500 round-10 回放记录

归档记录位于 `replay-c500/*.json`（PROVENANCE `retrieved_at: 2026-12-05`；softmax 与 cumprod 共享二进制 SHA256 `fef89bef…`）。正确性与计时来自同二进制 ABBA 对比（`baseline_class: simt-reference`），计时使用事件窗口。

| 算子 | 记录的主形状 | 候选/控制比 | 其他已记录形状（候选/控制比） |
|---|---|---:|---|
| 掩码 softmax | `8192×4096` | 11.84× | `1×4096` 66.5×、`33×37` 1.00×、`512×7168` 75.2×、`65536×1024` 144.9× |
| 包含式 cumprod | `8192×4096` | 10.27× | `1×4096` 43.3×、`33×37` 1.00×、`512×7168` 114.1×、`65536×1024` 205.8× |

- 结果文件记录 5 个形状 `correct: true`、`deterministic: true`，并给出负向对照 margin（例如错轴 softmax、错误分母、exclusive cumprod、反向 cumprod 等）。
- KDA 记录对两份 benchmark 均 `passed: true`、`window_floor_ms: 2.0`。这是对计时窗口的接受阈值，不是新测量。
- **反例/限制**：这些比值的分母是模板内置的行串行控制路径，不是生产库或 GPU 峰值；`33×37` 小行宽因走串行路径比值约 1×。不能用 11.84×/10.27× 推导一般性能或跨芯片结论。softmax 的 mask 语义是 keep=1，别把 `uint8` 当布尔真值以外的编码；全掩码行未定义。

## 适用范围与边界

- 仅覆盖 FP32 连续行缓冲、上述 mask 语义、包含式 cumprod 和给定 eps/容差；不覆盖 FP16/BF16、非连续行、反向传播、其他 axis 或全掩码 softmax。
- 回放记录只绑定 C500 上该归档二进制（`fef89bef…`）与 round-10 输入；C550/C600U 未运行，不构成支持声明。源码虽是 CUDA-C++ 形态，编译产物由 MACA 工具链生成，不能外推 NVIDIA 行为。
- 模板来自派生任务树，`source_commit` 为空，不自称上游提交；移植时需重测 mask 边界、行宽阈值 128 和缓冲区所有权。

## 参考与旧链接

- 旧 Wiki 页面：[operator-template-standalone-row-ops](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/templates/operator-template-standalone-row-ops.md)（`template-standalone-row-ops`）
- 相关卡：[template-kernel-archetypes](kernel-archetypes.md)
- 旧来源：`sdk-maca-3-8-2-6`

## 旧链接保留

- [worked tree](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-row-ops/README.md)
- [Softmax evidence](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-row-ops/replay-c500/softmax-benchmark.json)
- [Cumprod evidence](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-row-ops/replay-c500/cumprod-benchmark.json)
