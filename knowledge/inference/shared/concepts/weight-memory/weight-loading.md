---
type: Concept
title: 权重加载（Weight Loading）
description: 启动/恢复时把 checkpoint 权重读入设备并分配/初始化；耗时取决于参数量、精度、存储/网络带宽、分片/并行与加载方式，并影响冷启动和显存规划。
tags:
- task.implementation
- task.optimization
- topic.memory
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_weight-loading
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] weight-loading
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### weight-loading
- key: sg-startup-weight
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/model_runner_components/startup_weight_load.py#L52-L124
  locator: python/sglang/srt/model_executor/model_runner_components/startup_weight_load.py:L52-L124
- key: sg-remote-weight
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/model_runner_components/load_model_utils.py#L92-L129
  locator: python/sglang/srt/model_executor/model_runner_components/load_model_utils.py:L92-L129
- key: sg-weight-mem
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/model_runner.py#L1330-L1354
  locator: python/sglang/srt/model_executor/model_runner.py:L1330-L1354
- key: vllm-mixed-load
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/minimax_m3/metax/weight_loading.py#L48-L205
  locator: vllm_metax/models/minimax_m3/metax/weight_loading.py:L48-L205
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/weight-memory/weight-loading.md
  locator: knowledge/generic/mechanisms/weight-memory/weight-loading.md
aliases:
- mechanism.weight-memory.loading
- model loading
- checkpoint loading
- cold start
- weight preload
- 权重加载
- Weight Loading
- 权重加载（Weight Loading）
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: principle
  kind: doc
  section: 第一性原理与推导
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_weight-loading
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_weight-loading
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-startup-weight
  - sg-remote-weight
  - sg-weight-mem
  locator: python/sglang/srt/model_executor/model_runner_components/startup_weight_load.py:L52-L124; python/sglang/srt/model_executor/model_runner_components/load_model_utils.py:L92-L129; python/sglang/srt/model_executor/model_runner.py:L1330-L1354
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-mixed-load
  - pin-audit
  locator: vllm_metax/models/minimax_m3/metax/weight_loading.py:L48-L205
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

权重字节约 `P × bytes_per_param`（再乘量化/元数据系数）；加载时间下限约 `bytes / 有效存储带宽`。若各 rank 只读自己的分片（sharded read），每 rank 字节约为总字节/并行度；但多副本可能竞争同一存储带宽。

- 推导算例（与 `derive_checks.py` 一致）：100B 参数 BF16（2B）→ `200 GB` 权重；假设 5 GB/s 存储带宽 → 单副本串行加载 `40 s`。TP=8 若分片读取 → 每 rank `25 GB`；16 副本共 `3200 GB`，若线性串行共用 5 GB/s → `640 s`（说明冷启动/扩容可能受存储/网络瓶颈，而非仅 GPU）。实际可并行读/页缓存/去重/权重分发会改变数值。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang `startup_weight_load.py` 提供启动权重加载状态机与选项（mmap、prefetch、offload 等） （SGLang pin，`python/sglang/srt/model_executor/model_runner_components/startup_weight_load.py:L52-L124`）；`load_model_utils.py` 支持从远端实例加载权重（NCCL/transport bootstrap） （SGLang pin，`python/sglang/srt/model_executor/model_runner_components/load_model_utils.py:L92-L129`）；`model_runner.py` 通过加载前后可用显存差测量权重加载占用 （SGLang pin，`python/sglang/srt/model_executor/model_runner.py:L1330-L1354`）。
- **假设 [已核对-源码]**：vLLM-metax `minimax_m3` 权重加载器处理 MXFP8/NVFP4 混合 checkpoint、融合 shard 跟踪与缺失权重检测 （vLLM-metax pin，`vllm_metax/models/minimax_m3/metax/weight_loading.py:L48-L205`）。
- **反例（存储带宽线性假设）**：共享存储/对象存储/网络拥塞、随机小读、checkpoint 分片格式、解压/反量化/布局重排、CPython 加载开销会使有效加载慢于标称带宽；多副本同时启动可能竞争。
- **反例（每 rank 一定只读 1/TP）**：若未分片读取或需要聚合/重排、PP/EP/复制副本/vision tower 等额外权重，实际字节不同；TP 分片也不保证存储端并发线性扩展。
- **反例（加载时间可忽略）**：大模型冷启动/自动扩缩时加载可主导恢复时间（见 failure-recovery 卡）；权重加载期间 GPU 不可服务，且加载后还需图捕获/预热。
- **未验证边界**：5 GB/s、100B 与线性集群加载均为假设；未测 MetaX 存储/网络/加载器性能；不声明具体冷启动时间。

## 机制与数据流

1. 解析 checkpoint 配置/分片（safetensors/量化混合等），确定各 rank 负责的权重。
2. 读取（本地磁盘/网络/远端实例传输），可能使用 mmap/prefetch/异步/多线程；执行反量化/重排到目标格式。
3. 拷贝到设备/分配显存；加载器检查缺失/多余/形状不匹配（如混合精度 shard 跟踪与缺失检测）并报错/回退。
4. 统计加载时间/显存增量（用于显存规划）；随后初始化 KV 池、捕获图、预热。
5. 可选 CPU offload/远端加载路径用于扩展/内存权衡（见 weight-residency-offload 卡）。

## SGLang 实现证据（pin dab23465）

- `startup_weight_load.py` 启动加载状态机与 mmap/prefetch/offload 选项 （SGLang pin，`python/sglang/srt/model_executor/model_runner_components/startup_weight_load.py:L52-L124`）。
- 远端实例权重加载路径 （SGLang pin，`python/sglang/srt/model_executor/model_runner_components/load_model_utils.py:L92-L129`）；加载前后显存差测量 （SGLang pin，`python/sglang/srt/model_executor/model_runner.py:L1330-L1354`）。
- 以上为 pin 源码；未跑加载基准。

## vLLM-metax 实现证据（pin 2b99eff7）

- `models/minimax_m3/metax/weight_loading.py` 覆盖 MXFP8/NVFP4 混合 checkpoint、融合 shard 跟踪与缺失权重检测 （vLLM-metax pin，`vllm_metax/models/minimax_m3/metax/weight_loading.py:L48-L205`）。
- 上游 vLLM 通用权重加载器/分片读取不在本 pin；不声明其行为。

## 配置与对照

- 影响加载的因素：checkpoint 精度/量化格式、分片布局、并行度（TP/PP/EP）、加载方式（mmap/prefetch/remote/offload）、存储与网络带宽、页面缓存；插件侧模型特定加载器（如混合精度）需匹配 checkpoint。
- 对照：串行冷加载 vs 分布式预分发/缓存镜像；加载时间与显存占用一起纳入容量/恢复规划（见 capacity-planning、failure-recovery 卡）。
- 观测：加载各阶段耗时/带宽、每 rank 字节、显存增量、缺失/形状错误、图捕获/预热时间。

## 诊断与限制

- 症状：启动/扩容慢 → 测实际存储/网络带宽与读取量、分片方式、多副本竞争、mmap/prefetch 是否生效；区分加载 vs 图捕获/初始化。
- 症状：加载失败/权重缺失 → 核对 checkpoint 格式/分片/量化配置与加载器支持；看缺失检测错误。
- 限制：算例为假设带宽/线性集群；不声明 MetaX 上加载速度或具体模型冷启动时间。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.weight-memory.loading`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/weight-memory/weight-loading.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `weight` / `memory` / `loading`
- 旧结构化字段（历史）：`domain=weight-memory`；`family=weight-loading`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/a93a53f8a1302c992ad185e70c6ab4affe43c4d7>
- <https://github.com/vllm-project/vllm/commit/43d9ad03ba8584547537da71aee3e1810a0abbfd>
- <https://github.com/vllm-project/vllm/commit/821eb80c0d9c3eec0201fda21dbeead83b6ac1fc>
- <https://github.com/vllm-project/vllm/commit/2f8c840032c6f72c195113f8e37eaf99e428d682>
- <https://github.com/vllm-project/vllm/commit/8c29042bb98e79546576ff1a46c9def863046258>
- <https://github.com/sgl-project/sglang/commit/2e7bdf77a2df45cab8fdede7d67930b07748c750>
- <https://github.com/sgl-project/sglang/commit/04a53955b98ec0d50f90fb5ad216cf3df4a45ee9>
- <https://github.com/sgl-project/sglang/commit/659d349b61724f8eb368df2b96c8adce0f6396c6>
- <https://github.com/sgl-project/sglang/commit/f9c14e6bd4e17653ed2727c94010aa02ee84d794>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `weight-loading` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-startup-weight`：SGLang `python/sglang/srt/model_executor/model_runner_components/startup_weight_load.py:L52-L124`（startup weight load state machine and options (mmap, prefetch, offload)）。
- `sg-remote-weight`：SGLang `python/sglang/srt/model_executor/model_runner_components/load_model_utils.py:L92-L129`（remote instance weight loading via NCCL/transport bootstrap）。
- `sg-weight-mem`：SGLang `python/sglang/srt/model_executor/model_runner.py:L1330-L1354`（measures weight load memory delta from available GPU memory）。
- `vllm-mixed-load`：vLLM-metax `vllm_metax/models/minimax_m3/metax/weight_loading.py:L48-L205`（mixed MXFP8/NVFP4 checkpoint coverage, fused shard tracking, missing-weight detection）。
