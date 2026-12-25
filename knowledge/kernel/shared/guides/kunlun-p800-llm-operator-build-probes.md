---
type: Guide
title: Kunlun 昆仑芯 P800 LLM 算子构建与精度探针矩阵（PyTorch 2.9.0+cu128，6 算子）
description: 汇总昆仑芯 P800 的 6 篇 build-* 历史探针（matmul、rms_norm、rotary_embedding、silu_and_mul、softmax、vector_add）：pytorch 2.9.0+cu128 eager 路径、10 warmups+30 timed iterations、CPU float32 参考与 5% mean-scaled 容差，给出采样 min/median/max、最大误差、镜像与复核要点；全部为 reference_only 历史探针。
tags:
- task.implementation
- task.validation
- topic.operators
- topic.tooling
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: build-matmul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/kunlun-p800/build-matmul.md
  locator: all/kunlun-p800/build-matmul.md
  role: reference
- key: build-rms-norm
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/kunlun-p800/build-rms-norm.md
  locator: all/kunlun-p800/build-rms-norm.md
  role: reference
- key: build-rotary-embedding
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/kunlun-p800/build-rotary-embedding.md
  locator: all/kunlun-p800/build-rotary-embedding.md
  role: reference
- key: build-silu-and-mul
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/kunlun-p800/build-silu-and-mul.md
  locator: all/kunlun-p800/build-silu-and-mul.md
  role: reference
- key: build-softmax
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/kunlun-p800/build-softmax.md
  locator: all/kunlun-p800/build-softmax.md
  role: reference
- key: build-vector-add
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/kunlun-p800/build-vector-add.md
  locator: all/kunlun-p800/build-vector-add.md
  role: reference
aliases:
- kunlun-p800-llm-operator-build-probes
- Kunlun P800 operator build probes
- 昆仑芯 P800 算子探针
- P800 build-* 探针
- Kunlun
- Kunlunxin
- P800
- 昆仑芯
platforms:
- kunlun-p800
vendor: kunlun
hardware_binding: vendor_specific
claims:
- id: p800-probe-toolchain
  kind: doc
  section: 探针工具链与判定边界
  scope:
    platforms:
    - kunlun-p800
    vendor: kunlun
  evidence:
  - build-matmul
  - build-rms-norm
  - build-rotary-embedding
  - build-silu-and-mul
  - build-softmax
  - build-vector-add
  note: pytorch-eager · pytorch 2.9.0+cu128 · 2026-12-12T05:20:35Z；10 warmups+30 timed iterations、backend synchronize、median；CPU float32 参考、mean-scaled relative 0.05；镜像 sha256:571375cb...；原结果 SHA 1b032520...；无配对基线、eager 原语非融合 kernel、reference_only 历史探针。
- id: p800-probe-matrix
  kind: doc
  section: 6 算子构建与精度探针矩阵
  scope:
    platforms:
    - kunlun-p800
    vendor: kunlun
  evidence:
  - build-matmul
  - build-rms-norm
  - build-rotary-embedding
  - build-silu-and-mul
  - build-softmax
  - build-vector-add
  note: 6 算子均 compile not_applicable / correctness passed（明确正确 1/1）：matmul 2048×2048 fp16 maxerr 0.06253052 med 101.825222；rms_norm 4×1024×4096 maxerr 0.001953125 med 489.349477；rotary_embedding 4×32×1024×128 maxerr 0 med 574.061647；silu_and_mul 4×1024×8192 maxerr 0.001953125 med 981.426798；softmax 4×1024×4096 maxerr 1.433864e-05 med 202.425756（max 1207.141 离群）；vector_add 2×4096×4096 maxerr 0.001953125 med 131.811947。
- id: p800-historical-boundary
  kind: doc
  section: 历史探针复测边界
  scope:
    platforms:
    - kunlun-p800
    vendor: kunlun
  evidence:
  - build-matmul
  - build-softmax
  note: 原始探针只列结果与调用记录未绑定 Python 函数正文；softmax max 1207.141 离群需保留离散事实；无配对基线不能推算加速比/吞吐/验收；复测按表内输入契约与 10 warmups+30 timed iterations 流程。
gaps:
- 6 篇 build-* 均为固定快照 47faf935 的 reference_only 历史探针，未在 P800 目标机独立复验，也没有配对基线，不能推算加速比或写成设备验收结论。
- 所有节为 pytorch-eager 原语（compile not_applicable），不是 vendor 融合 kernel；原始探针只列结果与调用记录，没有绑定 Python 函数正文。
- softmax 原探针最大值 1207.141 us 显著偏离中位数 202.426 us，本卡保留样本离散度，不报告为稳态延迟。
---
# Kunlun 昆仑芯 P800 LLM 算子构建与精度探针矩阵（PyTorch 2.9.0+cu128，6 算子）

本卡汇总昆仑芯 P800 的 6 个 LLM 算子 `build-*` 历史探针，用于确定复测输入、工具链与精度边界。所有记录为固定快照的 **reference_only 历史探针**，不是本仓实时观测或端到端服务结论。

## 探针工具链与判定边界

- **工具链**：`pytorch-eager` · **pytorch 2.9.0+cu128** · `2026-12-12T05:20:35Z`；6 个算子均为 eager PyTorch primitive，入口 `op_probe.py:*`。
- **计时约定**：10 warmups then 30 timed iterations，backend synchronize，取 median；正确性参考为 **同探针内 CPU float32 reference**，mean-scaled 容差 `{"relative": 0.05}`；probe threshold 5% mean-scaled，formal acceptance 使用冻结 gate。
- **镜像与基线**：探针镜像 `sha256:571375cb01d77a3beebca6d43eefb4a4d0705d06df9b6f60b0405e96ce6d4fa9`；原结果 SHA-256 `1b0325204d9adcaf14e8ccf43e0c5aeb1569f3c0b0ae7bd236ce84076be8538c`；全部 `baseline none: latency probe without a paired baseline`。
- **严格 probe-only 边界**：`historical` 表示引用旧结果、`not_run` 表示未运行；无配对基线不能推算加速比；本卡不是端到端服务收益或设备验收结论，仅用于选择候选与排除明显错误路径。

## 6 算子构建与精度探针矩阵

| 算子（入口） | shape / dtype | 编译 / 正确性 | 容差 | 最大误差 | 30 次采样 min / median / max (us) | 复核要点 |
|---|---|---|---|---|---|---|
| `matmul` (`op_probe.py:matmul`) | 2048×2048 contiguous float16 | not_applicable / passed | relative 0.05 | 0.06253052 | 100.32 / **101.825** / 105.368（原报告中位数 101.825222） | 核对收缩维、转置、累加类型与输出类型 |
| `rms_norm` (`op_probe.py:rms_norm`) | 4×1024×4096 contiguous float16 | not_applicable / passed | relative 0.05 | 0.001953125 | 487.242 / **489.3495**（489.349477）/ 493.327 | 按最后一维算均方，加 epsilon 求逆平方根，再逐元素应用权重 |
| `rotary_embedding` (`op_probe.py:rope`) | 4×32×1024×128 contiguous float16 | not_applicable / passed | relative 0.05 | 0 | 572.08 / **574.062**（574.061647）/ 577.632 | 按旋转配对约定组合 sin/cos 与原向量，核对位置索引与通道配对 |
| `silu_and_mul` (`op_probe.py:silu_mul`) | 4×1024×8192 contiguous float16 | not_applicable / passed | relative 0.05 | 0.001953125 | 979.34 / **981.4265**（981.426798）/ 987.647 | SiLU 门值与值分支逐元素相乘，核对两半切分次序 |
| `softmax` (`op_probe.py:softmax`) | 4×1024×4096 contiguous float16 | not_applicable / passed | relative 0.05 | 1.433864e-05 | 200.484 / **202.426**（202.425756）/ **1207.141** | 减去行最大值后指数归一化，核对归约轴与全掩码分支；注意 max 离群 |
| `vector_add` (`op_probe.py:add`) | 2×4096×4096 contiguous float16 | not_applicable / passed | relative 0.05 | 0.001953125 | 130.89 / **131.8115**（131.811947）/ 135.18 | 同形状逐元素相加，检查广播与输出类型 |
- 6 个算子均记录“原始用例中明确正确 1/1”；所有结果仅对应表中输入与 pytorch 2.9.0+cu128 镜像。

## 历史探针复测边界

- **探针来源与形态**：原始探针只列出运行结果和调用记录，没有绑定 Python 函数正文；复核时必须同时核对调用签名与工具链，不能仅复用耗时数字。
- **样本离散与异常**：`softmax` 的 30 次采样出现 1207.141 us 最大值（中位数 202.426 us），应保留离群事实，不能把最大值当稳态；其余算子的 min–max 相对集中。
- **不可推断项**：无配对基线、无 vendor 融合 kernel、非端到端 serving 测量，不能推算加速比、吞吐或设备验收结论；正式验收使用冻结 gate，探针阈值仅用于 screening。
- **复测建议**：以表内 shape/dtype 与镜像为输入契约，先复核每个算子的容差、参考类型与归约/切分语义，再在 P800 目标机重跑同样的 10 warmups + 30 timed iterations 流程。
