---
type: Concept
title: Communication Primitives
description: 集合通信原语表：all-reduce/reduce-scatter/all-gather/broadcast/all-to-all/send-recv 的字节与轮数、时间下界；SGLang v0522 coordinator 分派与 all-to-all/all-gather 实际路径修正。
tags:
- task.design
- topic.parallelism
- topic.architecture
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-ar
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/parallel_state.py#L694-L810
  locator: python/sglang/srt/distributed/parallel_state.py#L694-L810
  role: primary
- key: sglang-comm-op
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/communication_op.py#L23-L26
  locator: python/sglang/srt/distributed/communication_op.py#L23-L26
  role: primary
- key: sglang-a2a-rs
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/parallel_state.py#L1220-L1236
  locator: python/sglang/srt/distributed/parallel_state.py#L1220-L1236
  role: primary
- key: sglang-ag
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/parallel_state.py#L1372-L1415
  locator: python/sglang/srt/distributed/parallel_state.py#L1372-L1415
  role: primary
- key: sglang-ar-gate
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/device_communicators/custom_all_reduce_v2.py#L349-L359
  locator: python/sglang/srt/distributed/device_communicators/custom_all_reduce_v2.py#L349-L359
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/communication.py
  role: evidence
  locator: communication_primitives
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/communication/communication-primitives.md
  locator: knowledge/generic/mechanisms/communication/communication-primitives.md
  role: reference
aliases:
- mechanism.communication.primitives
- collective ops
- NCCL ops
- tensor collectives
- FlashInfer all-reduce
- custom all-reduce v2
- symmetric memory
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: primitives-table
  kind: doc
  section: 第一性原理与原语表
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: communication_primitives
  note: 各原语字节/轮数下界与 RS+AG=AR 恒等式；算例由脚本断言。
- id: primitives-sglang-dispatch
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-ar
  - sglang-comm-op
  - sglang-a2a-rs
  - sglang-ag
  - sglang-ar-gate
  locator: parallel_state.py:694-810,1220-1236,1372-1415; communication_op.py:23-26; custom_all_reduce_v2.py:349-359
  note: 固定树中 all_to_all/all_gather 使用注册 custom op，reduce_scatter 仍 torch.distributed；all_reduce 多后端门控。
- id: primitives-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: communication_primitives
  note: 顺序一致、对齐/连续门控、原地语义与图捕获不透明性是主要失效点。
---
## 问题与边界

张量并行、专家并行、上下文并行与流水并行最终都落到少数通信原语上。理解每个原语的轮数/字节与运行时分派门控，才能判断一个慢步骤是算法选择不当、布局不满足快路径，还是原语本身成为瓶颈。本卡列出原语一阶代价与 SGLang v0522 `GroupCoordinator` 的实际分派路径；不声明性能实测值。

## 第一性原理与原语表

消息 \(S\) 字节、组大小 \(N\)、单链路带宽 \(B\)、延迟 \(\alpha\)：

| 原语 | 每 rank 字节（ring/tree） | 轮数 | 备注 |
|---|---|---|---|
| All-Reduce | \(\frac{2(N-1)}{N}S\) | \(2(N-1)\) | 等价于 reduce-scatter + all-gather |
| Reduce-Scatter | \(\frac{N-1}{N}S\) | \(N-1\) | 输出按 rank 分片 |
| All-Gather | \(\frac{N-1}{N}S\) | \(N-1\) | 输入分片、输出完整 |
| Broadcast | 每层 \(S\) | \(\log_2 N\)（tree） | 一个源到所有 rank |
| Reduce | \(\frac{N-1}{N}S\)（树近似） | \(\log_2 N\) | 归约到单根 |
| All-to-All | \(S\)（每对端 \(S/N\)） | 1 | 满 bisection 网络下 |
| Send/Recv | \(S\) | 1 | 点对点，需配对 |

时间下界 \(T\ge\alpha\cdot rounds+bytes/B\)。减少字节可能增加轮数，减少轮数可能增加字节；运行时按大小/世界大小/拓扑门控多实现。All-reduce 的 ring 分解关系 \(Bytes_{AR}=Bytes_{RS}+Bytes_{AG}\)、\(Rounds_{AR}=Rounds_{RS}+Rounds_{AG}\) 是校验实现是否做冗余通信的快速恒等式。

## 数值算例

取 \(N=8,S=1\text{ MiB},\alpha=2\text{ us},B=200\text{ GB/s}\)（假设值）：

- Ring all-reduce：字节 \(1.75S=1{,}835{,}008\) B、14 轮，时间 37.175 us；
- Reduce-scatter 与 all-gather 各 \(0.875S=917{,}504\) B、7 轮，各 18.5875 us，两者相加的字节与轮数恰等于 ring all-reduce；
- All-to-all：\(S=1{,}048{,}576\) B、1 轮，时间 7.243 us（未计每对端队列/incast 排队）；send/recv 同。
- Tree broadcast（3 层）：按每层发送 \(S\) 计 3S 字节、3 轮，约 21.729 us。

以上由 `communication.py::communication_primitives` 断言核对。

## 机制与实现要点

- **字节数不是唯一成本**：小消息时 \(\alpha\cdot rounds\) 主导，tree/one-shot 优于 ring；大消息时 ring/two-shot 的字节效率胜出。每个原语都应按原语选择算法表而非复用 all-reduce 选择。
- **CPU/加速器/图形后端分派**：world_size=1 短路；CPU 走共享内存或 Gloo/torch.distributed；GPU 可能走 FlashInfer/custom AR/MSCCL++/对称内存/PyNCCL；编译跟踪态需不透明 custom op 防止按符号形状重编译。
- **P2P 配对与 in-group rank**：`send`/`recv` 需要同一组内 rank 映射与配对顺序；一方跳过或顺序不一致会死锁。
- **原地 vs 异地语义**：部分后端原地归约（如 pymscclpp），部分返回新张量；调用者若假设原地或异地语义错误会读写旧值。
- **CUDA Graph 可捕获性**：部分路径（如由 PyNCCL 执行、或注册为 custom op 的原语）可保持图捕获；直接调用 torch.distributed 可能被 Dynamo 改写为会触发图形事件等待的算子。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- `GroupCoordinator.all_reduce` 的分派顺序（CPU 共享内存/Gloo → HPU/XPU/NPU → 编译态 → PyMscclpp/custom AR/对称内存 → FlashInfer → outplace/inplace）：`python/sglang/srt/distributed/parallel_state.py:694-810`。
- 对外薄封装 `tensor_model_parallel_all_reduce`：`python/sglang/srt/distributed/communication_op.py:23-26`。
- `all_to_all_single`：world_size=1 直接 `copy_`，否则调用 `reg_all_to_all_single` 注册 custom op；`reduce_scatter` 仍走 `torch.distributed.reduce_scatter`：`python/sglang/srt/distributed/parallel_state.py:1220-1236`。
- `all_gather_into_tensor`：NPU/CPU 走内部 `_all_gather_into_tensor`；XPU/CUDA 通过 `reg_all_gather_into_tensor` custom op 保持对 Dynamo 不透明，避免被改写为破坏图捕获的 `_c10d_functional`：`python/sglang/srt/distributed/parallel_state.py:1372-1381`；`all_gather` 的 world_size=1 短路与输出列表分支：`python/sglang/srt/distributed/parallel_state.py:1383-1415`。
- 自定义 all-reduce 门控（对齐/连续/世界大小/大小上限）：`python/sglang/srt/distributed/device_communicators/custom_all_reduce_v2.py:349-359`；MSCCL++ 门控：`python/sglang/srt/distributed/device_communicators/pymscclpp.py:1139-1158`。

**勘误说明**：旧 Wiki 草稿称 `all_to_all_single` 优先 PyNCCL、`all_gather_into_tensor` 优先 AITER/MSCClPP/PyNCCL；在固定 dab23465 提交中这两处已改为通用 custom op/coordinator 路径（`reg_all_to_all_single`、`reg_all_gather_into_tensor`），`reduce_scatter` 仍为 plain torch.distributed。应用时以固定源码为准。

## 失效模式与反例

- **某 rank 卡死**：原语调用顺序或次数不一致（例如数据相关的 world_size=1 短路只在部分 rank 触发，或某 rank 跳过 collective）；所有 rank 必须以相同顺序进入同一原语。
- **自定义 all-reduce 静默未用**：disabled 标志、world size、dtype、16 字节对齐、弱连续或大小上限不满足均会回退；检查 guard 与实际选择日志。
- **all-to-all 慢于预期**：网络非满 bisection 或 incast 排队；单轮公式只给出乐观下界。
- **图捕获失败/重编译**：路径含直接 torch.distributed 调用或不透明性不足，被 Dynamo 展开为图不兼容算子；需走注册 custom op 路径或禁用该优化。
- **原地语义误用**：pymscclpp 等原地归约后调用者继续使用输入旧值；核对接口约定。

## 未验证项与限制

本卡不声明实际设备上各原语延迟/带宽，也未验证所有后端组合；数值为假设参数推导。旧 Wiki 中 vLLM 行号未在本地固定源码核验；SGLang 路径以固定提交为准，其他分支/版本可能不同。

## 相关概念

- [Collective Algorithms](collective-algorithms.md)
- [Tensor Parallelism](../parallelism/tensor-parallelism.md)
- [Expert Parallelism](../parallelism/expert-parallelism.md)
- [Decode Context Parallelism](../parallelism/decode-context-parallelism.md)
- [Interconnect and Network](interconnect-network.md)
- [Communication Metrics](../observability/communication-metrics.md)
- [Communication/Compute Overlap](communication-overlap.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.communication.primitives`（`knowledge/generic/mechanisms/communication/communication-primitives.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合，并修正与固定树不一致的旧调用路径描述）。
