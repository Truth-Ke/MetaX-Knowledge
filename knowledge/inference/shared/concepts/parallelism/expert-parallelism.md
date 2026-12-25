---
type: Concept
title: 专家并行（Expert Parallelism）
description: MoE 权重按专家分片到 EP rank，token 经 dispatch/combine 去往专家所在 rank；均衡路由与负载分布决定显存、通信与长尾。
tags:
- task.design
- task.optimization
- topic.parallelism
- topic.model_architecture
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_expert-parallelism
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] expert-parallelism
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### expert-parallelism
- key: sg-ep-args
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/exec_.py#L854-L911
  locator: python/sglang/srt/arg_groups/fields/exec_.py:L854-L911
- key: sg-ep-layer
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/ep_moe/layer.py#L354-L388
  locator: python/sglang/srt/layers/moe/ep_moe/layer.py:L354-L388
- key: sg-elastic-ep
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/elastic_ep/elastic_ep.py#L59-L96
  locator: python/sglang/srt/elastic_ep/elastic_ep.py:L59-L96
- key: vllm-int8-moe
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/oracle/int8.py#L35-L92
  locator: vllm_metax/model_executor/layers/fused_moe/oracle/int8.py:L35-L92
- key: vllm-static-eplb
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/static_eplb/placement.py#L80-L110
  locator: vllm_metax/patch/enhancement/static_eplb/placement.py:L80-L110
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/parallelism/expert-parallelism.md
  locator: knowledge/generic/mechanisms/parallelism/expert-parallelism.md
aliases:
- mechanism.parallelism.ep
- EP
- Expert Parallelism
- 专家并行
- Wide EP
- EP 专家并行
- MoE 专家并行
- 专家并行（Expert Parallelism）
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
  locator: derive_checks.py:check_expert-parallelism
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_expert-parallelism
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-ep-args
  - sg-ep-layer
  - sg-elastic-ep
  locator: python/sglang/srt/arg_groups/fields/exec_.py:L854-L911; python/sglang/srt/layers/moe/ep_moe/layer.py:L354-L388; python/sglang/srt/elastic_ep/elastic_ep.py:L59-L96
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-int8-moe
  - vllm-static-eplb
  - pin-audit
  locator: vllm_metax/model_executor/layers/fused_moe/oracle/int8.py:L35-L92; vllm_metax/patch/enhancement/static_eplb/placement.py:L80-L110
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

MoE 每 token 只激活 `top_k` 个专家，因此按专家切分权重（EP）比把每个专家矩阵做 TP 更省显存/计算。若共有 `E` 个逻辑专家、EP 度 `EP`，每 rank 持有约 `E/EP` 个专家权重；每层路由后平均每专家收到 `T·top_k/E` 个 token（T 为本步 token 数）。

- 推导算例（与 `derive_checks.py` 一致）：`E=256, EP=32` → 每 rank 8 个专家；`T=4096, top_k=8` → 平均每专家 `4096×8/256=128` token。若某热门专家收到 2 倍均值（256 token），负载偏斜变为 `max/mean=2`。
- 通信：dispatch 阶段需要搬运 `T·top_k` 份 token（每份 `h·b` 字节）。取 `h=7168, bf16`，得 `4096×8×7168×2 = 448 MiB` 总 token 副本量（分到各 rank 的接口不同，但总搬运量级如此）。若每专家权重 100 MB（假设），每 rank 权重约 0.781 GB。
- 量化提示：上述只是 token 副本量；真实还含 scale、topk 权重、combine 回传与 padding/容量因子。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang 提供 `ep_num_redundant_experts`（冗余专家槽位）、`enable_eplb` 与 EPLB 算法参数、`elastic_ep_backend`（mooncake/nixl）等；说明 EP 不是静态均匀分片，还要处理热点专家与弹性扩缩 （SGLang pin，`python/sglang/srt/arg_groups/fields/exec_.py:L854-L911`）。
- **假设 [已核对-源码]**：`DeepEPMoE` 的前向按 `dispatch -> run_moe_core -> combine` 组织，MoE 计算在本地专家完成后必须 combine 回原 token 顺序 （SGLang pin，`python/sglang/srt/layers/moe/ep_moe/layer.py:L354-L388`）。
- **反例（均衡假设失效）**：真实路由分布常长尾；热门专家所在 rank 计算/排队变慢，其他 rank 等它完成，整体步时由最慢专家决定。仅按 `E/EP` 算显存不够，需看每专家 token 分布与容量因子。
- **反例（弹性/冗余不是免费的）**：`ElasticEPState` 跟踪 active ranks、`effective_ep_size`、`pending_ep_size` 与 scale phase；扩缩期间需重排专家位置与权重，通信/权重迁移有成本 （SGLang pin，`python/sglang/srt/elastic_ep/elastic_ep.py:L59-L96`）。
- **反例（后端/格式约束）**：vLLM-metax 的 int8 MoE 后端只接受映射表中的 `triton/batched_triton/batched_deepgemm`；未知后端名直接 `ValueError`，不能假设任意量化格式都走同一专家 kernel （vLLM-metax pin，`vllm_metax/model_executor/layers/fused_moe/oracle/int8.py:L35-L92`）。
- **未验证边界**：未测 MetaX 上 EP 通信/吞吐；不声明任何 EP 度在本地卡上的效率。

## 机制与数据流

1. gate/top-k 为每 token 选出专家并计算权重；若启用冗余专家/EPLB，物理专家位置可多于逻辑专家数。
2. dispatch：按目标 rank 交换 token（DeepEP 等 all-to-all），可能带激活量化。
3. 本地专家分组 GEMM 计算（每个专家处理其分到的 token 桶），共享专家可能另路计算。
4. combine：按权重合并回 token 原位置与顺序；随后进入下一层。
5. 周期/外部触发的 EPLB 重排或 elastic EP 增删 rank 会移动专家权重与位置映射。

## SGLang 实现证据（pin dab23465）

- EP 相关参数包括冗余专家数、EP 派发算法、EPLB 开关/迭代/利用率阈值、elastic EP 后端与 join mode 等 （SGLang pin，`python/sglang/srt/arg_groups/fields/exec_.py:L854-L911`）。
- `DeepEPMoE` 实现以 dispatcher 执行 dispatch/combine，并在 `run_moe_core` 中按派发格式分派 normal/low-latency 等路径 （SGLang pin，`python/sglang/srt/layers/moe/ep_moe/layer.py:L354-L388`）。
- `ElasticEPState`/`ElasticEPStateManager` 保存 active ranks、effective/pending EP 大小与 scale phase 状态 （SGLang pin，`python/sglang/srt/elastic_ep/elastic_ep.py:L59-L96`）。
- 以上为 pin 源码；未运行 MoE 模型。

## vLLM-metax 实现证据（pin 2b99eff7）

- int8 MoE oracle 定义 `Int8MoeBackend`（TRITON/BATCHED_TRITON/BATCHED_DEEPGEMM 等）与用户 `moe_backend` 到内部后端的映射，未支持的后端名会抛错 （vLLM-metax pin，`vllm_metax/model_executor/layers/fused_moe/oracle/int8.py:L35-L92`）。
- 静态 EPLB placement 校验 `physical_to_logical_map` 的维度、专家 ID 范围、每个逻辑专家必须有物理槽位；无冗余时每个专家只能出现一次 （vLLM-metax pin，`vllm_metax/patch/enhancement/static_eplb/placement.py:L80-L110`）。
- 插件还提供 DeepEP chunking 等适配，但上游 vLLM MoE 调度/EPLB core 不在本 pin；不对其行号断言。

## 配置与对照

- SGLang：`ep_num_redundant_experts`、`ep_dispatch_algorithm`、`enable_eplb`、`eplb_algorithm`、`eplb_rebalance_num_iterations`、`eplb_min_rebalancing_utilization_threshold`、`elastic_ep_backend`、`elastic_ep_scale_timeout` 等 （SGLang pin，`python/sglang/srt/arg_groups/fields/exec_.py:L854-L911`）。
- 对照：TP 切分每个专家内部矩阵（所有 token 参与每 rank 的部分矩阵）；EP 切分专家集合（token 只去部分 rank）；EP 常与 TP/DP 组合，需满足框架约束（如 ep_size 与 tp/moe_dp 的整除关系，见 parallelism-composition 卡）。
- 监控重点：每 rank/专家 token 分布、dispatch/combine 时延、冗余专家利用率、弹性扩缩状态。

## 诊断与限制

- 症状：某些 rank 等待长或吞吐低 → 检查专家热点与 EPLB 是否开启/重排；症状：启动报后端或 EP 约束 → 检查 `moe_backend` 映射、ep_size 与 TP/DP 整除以及模型支持。
- 限制：448 MiB/128 token 等均为示例参数推导；未包含激活量化/反量化、容量因子、脏 token 丢弃与通信协议开销；不给出 MetaX 实测结论。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.parallelism.ep`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/parallelism/expert-parallelism.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `parallelism` / `ep`
- 旧结构化字段（历史）：`domain=parallelism`；`family=expert-parallel`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-02'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/781096e385112f799c2b12a9aa2660b85efaf983>
- <https://github.com/vllm-project/vllm/commit/72c62eae5f010e45e027f51593d68798f84ee789>
- <https://github.com/vllm-project/vllm/commit/8ad82dae1db5418b6f96d882d64721d13d68d7a8>
- <https://github.com/vllm-project/vllm/commit/e9fd658a736a4d30f7a367c317506c87ad7f5359>
- <https://github.com/sgl-project/sglang/commit/23c764b18aeb37c42ddedd7468f1a5753df1f232>
- <https://github.com/sgl-project/sglang/commit/2c2c4e446b99c529896b3377b24e1b48b6a52e61>
- <https://github.com/sgl-project/sglang/commit/7a80f56513752e2ed63beed542daaf28119cd89a>
- <https://github.com/sgl-project/sglang/commit/0fde0356cc44bca9a7727a3a2e2c2d10cd5bd30f>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `expert-parallelism` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-ep-args`：SGLang `python/sglang/srt/arg_groups/fields/exec_.py:L854-L911`（EP redundant experts, EPLB, elastic EP backend args）。
- `sg-ep-layer`：SGLang `python/sglang/srt/layers/moe/ep_moe/layer.py:L354-L388`（DeepEPMoE dispatch -> run_moe_core -> combine）。
- `sg-elastic-ep`：SGLang `python/sglang/srt/elastic_ep/elastic_ep.py:L59-L96`（elastic EP active ranks, effective_ep_size, scale phase）。
- `vllm-int8-moe`：vLLM-metax `vllm_metax/model_executor/layers/fused_moe/oracle/int8.py:L35-L92`（plugin maps MoE backend names to Triton/batched/DeepGEMM expert classes）。
- `vllm-static-eplb`：vLLM-metax `vllm_metax/patch/enhancement/static_eplb/placement.py:L80-L110`（static EPLB placement validation and coverage）。
