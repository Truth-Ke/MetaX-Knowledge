---
type: Optimization
title: C500 整模型与 MLP 核融合：grid_barrier 上限与分阶段单流发射
description: 汇总 Qwen3-8B 单核融合与 4 个 MLP 小批量融合历史案例：单核全局 grid_barrier 标志数组仅 64 项，无法直接扩到 512 块；分阶段单流 291 次发射保留 QKV/gate-up 融合并把投影与 lm_head 由 32 扩到 512 块（4.23× direct / 4.19× packed，FP64 acc 最大绝对误差 6.57e-14），以及 MLP 融合表格与小批量收益不可外推长序列服务的边界；全部为 reference_only 历史快照。
tags:
- task.optimization
- task.validation
- topic.operators
- topic.performance
- verify.unverified
status: stable
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: case-fusion-qwen3-8b
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/case-fusion-qwen3-8b.md
  locator: vllm/metax-c500/case-fusion-qwen3-8b.md
  role: reference
- key: case-fusion-breast-cancer-mlp
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/case-fusion-breast-cancer-mlp.md
  locator: vllm/metax-c500/case-fusion-breast-cancer-mlp.md
  role: reference
- key: case-fusion-digits-mlp
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/case-fusion-digits-mlp.md
  locator: vllm/metax-c500/case-fusion-digits-mlp.md
  role: reference
- key: case-fusion-iris-mlp
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/case-fusion-iris-mlp.md
  locator: vllm/metax-c500/case-fusion-iris-mlp.md
  role: reference
- key: case-fusion-wine-mlp
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/case-fusion-wine-mlp.md
  locator: vllm/metax-c500/case-fusion-wine-mlp.md
  role: reference
- key: guide-fusion
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/all/guide-fusion.md
  locator: vllm/all/guide-fusion.md
  role: reference
aliases:
- c500-whole-model-kernel-fusion
- C500 整模型融合
- Qwen3-8B 单核融合
- C500 MLP 融合小批量
- grid_barrier 64 blocks staged launch
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: qwen3-8b-staged-single-stream-fusion
  kind: doc
  section: Qwen3-8B 分阶段单流融合
  scope:
    platforms:
    - c500
  evidence:
  - case-fusion-qwen3-8b
  locator: vllm/metax-c500/case-fusion-qwen3-8b.md#L1-L40
  note: 固定输入 Hello world，两个位置共 303,872 个 logits；36 层沿用 BF16 权重、FP64 累加。原单核依赖所有块同时驻留的全局 grid_barrier，其标志数组只有 64 项，直接扩到 512 块会违反约束。分阶段实现用同一流上 291 次发射保证先后关系，保留 QKV 与 gate/up 融合，把投影和词表输出从 32 扩到 512 块；32 块直接运行约 202.2 ms，说明单纯拆分收益很小。单核基线直接 205.587 ms→优化 48.564 ms（4.23×），打包 205.579 ms→49.073 ms（4.19×），独立单核验收最大绝对误差 6.57e-14；该表比较单核与 512 块，不能换算逐 token 服务吞吐。环境 compile_flags=-x maca -std=c++17 -O3 -shared -fPIC、Python 3.12.11、safetensors 0.8.0、host_driver 2.15.9、maca 3.9.0.1010、mxcc 1.0.0、torch 2.10.0+metax3.9.0.8、transformers 5.23.0、镜像 02c5c0f7...。
- id: mlp-batch-fusion-cases
  kind: doc
  section: 四个 MLP 小批量融合案例
  scope:
    platforms:
    - c500
  evidence:
  - case-fusion-breast-cancer-mlp
  - case-fusion-digits-mlp
  - case-fusion-iris-mlp
  - case-fusion-wine-mlp
  locator: vllm/metax-c500/case-fusion-breast-cancer-mlp.md#L1-L40
  note: 四个固定 MLP 均采用每样本一个线程块、线程分担输出神经元、隐藏层激活写入共享内存、块内同步交给下一层、最后仅写分类分数；检查全部输出误差与 argmax，结论仅限各批次。每个块内层间生产/同步/消费结构相同。breast-cancer：30→64→32→16→2，每批 113 样本，直接 40.960→18.944 μs（2.16×）、打包 65.536→25.344 μs（2.59×），独立单核验收最大绝对误差 2.41e-06。digits：64→32→10，每批 256 样本，直接 26.624→19.968 μs（1.33×）、打包 38.656→25.600 μs（1.51×），误差 5.76e-06。iris：4→16→3，每批 30 样本，直接 16.896→10.752 μs（1.57×）、打包 20.480→13.056 μs（1.57×），误差 6.95e-06。wine：13→32→16→3，每批 36 样本，直接 22.528→11.776 μs（1.91×）、打包 30.720→14.336 μs（2.14×），误差 1.41e-06。环境 compile_flags=-x maca -O3 -ffp-contract=off -shared -fPIC、Python 3.12.11、host_driver 2.15.9、maca 3.9.0.1010、mxcc 1.0.0 (568b911cc9)、镜像 02c5c0f7...。
- id: fusion-verification-boundary
  kind: doc
  section: 验收边界与反例外推
  scope:
    platforms:
    - c500
  evidence:
  - guide-fusion
  - case-fusion-qwen3-8b
  locator: vllm/all/guide-fusion.md#L1-L12
  note: 融合复测先固定模型、权重、输入与完整输出，用独立高精度参考校验所有元素，尤其关注归约顺序和累加类型（Qwen3-8B 用 FP64 累加，最大绝对误差 6.57e-14；MLP 用独立单核验收误差 1.41e-06–6.95e-06）。逐层基线与融合实现需相同同步、预热和采样规则，分开记录中间张量写回、发射次数与资源占用，防止用微基准推断整模收益；区分单核验收与单独性能对照，直接和打包两条路径分别报告。**小批量 MLP 的发射节省不能直接外推到长序列 LLM 服务**；Qwen3-8B 的 291 次发射与 32→512 块表也不能换算逐 token 服务吞吐。全部为 reference_only 历史快照，未在本仓复跑。
---
# C500 整模型与 MLP 核融合：grid_barrier 上限与分阶段单流发射

本卡汇总 C500 上 `case-fusion-*` 的 Qwen3-8B 单核融合与 4 个 MLP 小批量融合历史案例，以及跨芯片融合复测方法。所有数字为固定提交 `47faf9358036fd01524cb544ad00fd7fec2eb6c1` 中的 **reference_only 历史快照**，不是本仓设备观测；结论不能外推到未测模型、序列长度或服务负载。

## Qwen3-8B 分阶段单流融合

- **约束**：原单核依赖所有块同时驻留的全局 `grid_barrier`，标志数组只有 **64 项**，直接扩到 **512 块**会违反约束。固定输入 `Hello world`，两个位置共 303,872 个 logits；36 层沿用 BF16 权重、FP64 累加。
- **分阶段实现**：用同一流上 **291 次发射**保证先后关系，保留 QKV 与 gate/up 融合，把投影和词表输出从 **32 扩到 512 块**；32 块直接运行约 202.2 ms，说明单纯拆分收益很小。
- **结果**：

| 路径 | 基线 ms | 优化 ms | 加速 | 独立单核验收最大绝对误差 |
|---|---:|---:|---:|---:|
| 直接 | 205.587 | 48.564 | 4.23× | 6.57e-14 |
| 打包 | 205.579 | 49.073 | 4.19× | 6.57e-14 |

- 环境：`compile_flags=-x maca -std=c++17 -O3 -shared -fPIC`、Python 3.12.11、safetensors 0.8.0、host_driver 2.15.9、maca 3.9.0.1010、mxcc 1.0.0、torch 2.10.0+metax3.9.0.8、transformers 5.23.0、镜像 `02c5c0f7...`。
- **边界**：该表比较单核与 512 块，不能据此换算逐 token 服务吞吐。

## 四个 MLP 小批量融合案例

四者均采用每样本一个线程块、线程分担输出神经元、隐藏层激活写入共享内存、块内同步交给下一层、最后仅写分类分数；检查全部输出误差与 argmax，结论仅限各固定批次。环境为 `compile_flags=-x maca -O3 -ffp-contract=off -shared -fPIC`、Python 3.12.11、host_driver 2.15.9、maca 3.9.0.1010、mxcc 1.0.0 (568b911cc9)、镜像 `02c5c0f7...`。

| 案例 | 网络 | 每批样本 | 直接基线→优化 μs | 直接加速 | 打包基线→优化 μs | 打包加速 | 独立单核验收最大绝对误差 |
|---|---|---:|---:|---:|---:|---:|---:|
| breast-cancer | 30→64→32→16→2 | 113 | 40.960 → 18.944 | 2.16× | 65.536 → 25.344 | 2.59× | 2.41e-06 |
| digits | 64→32→10 | 256 | 26.624 → 19.968 | 1.33× | 38.656 → 25.600 | 1.51× | 5.76e-06 |
| iris | 4→16→3 | 30 | 16.896 → 10.752 | 1.57× | 20.480 → 13.056 | 1.57× | 6.95e-06 |
| wine | 13→32→16→3 | 36 | 22.528 → 11.776 | 1.91× | 30.720 → 14.336 | 2.14× | 1.41e-06 |

- 每个融合核内层间结构为：线程计算隐藏层输出并写入共享内存 → `__syncthreads()` → 下一层读取共享内存；最后只写分类分数。

## 验收边界与反例外推

- 融合复测先固定模型、权重、输入与完整输出，用独立高精度参考校验所有元素，尤其关注归约顺序和累加类型；逐层基线与融合实现需相同同步、预热和采样规则。
- 分开记录中间张量写回、发射次数与资源占用，防止用微基准推断整模收益；区分单核验收与单独性能对照，直接和打包两条路径分别报告。
- **反例**：小批量 MLP 的发射节省不能直接外推到长序列 LLM 服务；Qwen3-8B 的 291 次发射与 32→512 块表也不能换算逐 token 服务吞吐。全部为历史快照，未在本仓复跑。

## 相关卡

- [kernel-fusion](kernel-fusion.md)
- [elementwise-fusion](elementwise-fusion.md)
- [launch-bound](../runbooks/launch-bound.md)
