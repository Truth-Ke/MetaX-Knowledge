---
type: Concept
title: C550 高并发性能劣化的根因与阈值（unsupported legacy conjecture，退役）
description: 退役的 unsupported legacy conjecture：KernelWiki 记录无 C550 主机与任何 C550 测量；旧社区 QPS/利用率口径无可核验一手记录；v0522 代码配置点不是根因或阈值证据。
tags:
- task.validation
- topic.hardware
- topic.performance
status: deprecated
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: kw-c550
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/c550.md#L78-L112
  locator: wiki/hardware/c550.md:78-112
  role: reference
- key: kw-c550-family
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/c550.md#L153-L154
  locator: wiki/hardware/c550.md:153-154
  role: constraint
- key: kw-migration
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/migration/c500-to-c550.md#L190-L203
  locator: wiki/migration/c500-to-c550.md:190-203
  role: reference
- key: kw-c500
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/c500.md#L53-L70
  locator: wiki/hardware/c500.md:53-70
  role: reference
- key: code-sbo
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/single_batch_overlap.py#L29-L55
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:29-55
  role: implementation
- key: code-sbo2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/single_batch_overlap.py#L116-L131
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:116-131
  role: implementation
- key: code-graph
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/cuda_graph_hook.py#L462-L494
  locator: python/sglang/srt/arg_groups/cuda_graph_hook.py:462-494
  role: implementation
- key: code-mrr
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/memory_hook.py#L170-L188
  locator: python/sglang/srt/arg_groups/memory_hook.py:170-188
  role: implementation
- key: code-v4hook
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/deepseek_v4_hook.py#L110-L118
  locator: python/sglang/srt/arg_groups/deepseek_v4_hook.py:110-118
  role: implementation
- key: code-env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L744-L749
  locator: python/sglang/srt/environ.py:744-749
  role: reference
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/hypotheses/hyp-c550-perf.yaml
  locator: knowledge/metax/hypotheses/hyp-c550-perf.yaml
  role: reference
aliases:
- hyp-c550-perf
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
support_status: unknown
claims:
- id: kw-c550-perf-gap
  kind: doc
  section: 一手证据
  scope:
    platforms:
    - c550
    framework: none
  evidence:
  - kw-c550
  - kw-c550-family
  - kw-migration
  - kw-c500
  - code-sbo
  note: KernelWiki 明确：无 C550 主机（validation matrix 所有行 no C550 measurement）；family inheritance 是起点不是测量；迁移页 “There is no C550 measurement in this corpus”；OPS 阈值 int8 584/bf16 292/fp16 292/tf32 146 是 acceptance gates、单位未注明、不是测量峰值；C500 gpuBenchmark/TileLang 数字仅 C500-only；无已知 C500→C550 speedup/regression，任何相关声明均为 pending。C550 仅产品级 source-reported 规格（64GB HBM2e、~1600-1800 GB/s 产品级、450W 等），无实测吞吐/并发曲线。 v0522 侧本卡仅核对到代码门控/配置路径（如 SBO 设备白名单 `single_batch_overlap.py:124-125`），无 C550 性能测量记录。
  locator: wiki/migration/c500-to-c550.md:190-203
- id: v0522-perf-code-lines
  kind: code
  section: 代码线索（非根因证据）
  scope:
    platforms:
    - c550
    framework: sglang
    branch: v0522
  evidence:
  - code-sbo
  - code-sbo2
  - code-graph
  - code-mrr
  - code-v4hook
  - code-env
  note: v0522 中可观测的配置点（不是 C550 性能证据）：SboFlags.enable_combine_down_gemm_two_stream_overlap() 需 is_sbo_enabled() 且（runner=flashinfer_cutedsl 或 deep_gemm 且非 Blackwell）；compute_overlap_args 在非 Blackwell 明确要求设备名 ("MetaX C550","MetaX C500") 并设 MIN_BLOCK_M=128；--enable-single-batch-overlap 默认 False，MX_ENABLE_SBO_OVERLAP_DISPATCH/MX_ENABLE_DSV4_SBO_MOE_SEPARATE_STREAM 默认 False；cuda_graph_hook 生成 decode batch-size 桶；memory_hook 在 decode max_bs 默认且超过 max_running_requests 时下压到 MRR；DSV4 默认 max_running_requests=256。以上只能说明存在可切换/可观测的配置点，不能证明或解释 C550 高并发拐点。
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:29-55
- id: c550-perf-retire
  kind: doc
  section: 退役结论
  scope:
    platforms:
    - c550
    framework: none
  evidence:
  - kw-c550
  - kw-migration
  - wiki
  - code-sbo
  note: 结论：旧 hyp-c550-perf 作为 unsupported legacy conjecture 退役；其旧 Wiki 转述的社区口径（并发 50 后 QPS 不升反降、GPU 利用率约 30%、CPU 约 15%）无一手记录支撑，KernelWiki 一手语料记录无 C550 主机、无任何 C550 测量、无已知 C500→C550 性能回归，OPS 阈值也不是测量值；本卡评估没有 C550 运行或复现，无法验证现象、根因或阈值。SBO/CUDA Graph/MRR/DeepEP/主机调度均只是候选变量，不构成正证；不给出并发上限/性能外推，也不据此改用 C600U。v0522 侧仅有代码门控/配置路径，无 C550 运行或性能数据。
  locator: wiki/migration/c500-to-c550.md:192-203
---
## 现象与历史假设

旧 Wiki `hyp-c550-perf` 声称：C550 小模型高并发在并发 50 后 QPS 不升反降，GPU 利用率约 30%、CPU 约 15%；推测根因可能涉及 MoE/attention kernel、SBO 双流重叠、CUDA Graph decode batch size、DeepEP buffer/主机调度等，并试图给出并发阈值。**这些均为旧 Wiki 转述的社区口径与猜测，未在 KernelWiki 一手语料或本卡评估中出现可核验的 C550 测量。本卡结论：该假设作为 unsupported legacy conjecture 退役。**

## 一手证据

| 来源 | 事实 |
|---|---|
| KernelWiki C550（`wiki/hardware/c550.md:78-112,153-154`） | Validation matrix 明言 **No row is a C550 measurement**；C550 仅产品级 source-reported（64GB HBM2e、~1600–1800 GB/s 产品级、450W/250W 冲突、896 GB/s 8卡聚合）；family inheritance 是起点不是测量；精确 AP/wave/shared/regs/L2/HBM 实测/MMA/编译目标/SDK 仍需 C550 主机确认。 |
| KernelWiki migration（`wiki/migration/c500-to-c550.md:190-203`） | **There is no C550 measurement in this corpus.** OPS 阈值（int8 584、bf16 292、fp16 292、tf32 146）是验收门槛、单位未注明，不能当实测峰值；C500 gpuBenchmark/TileLang 结果仅 C500-only；No C500-to-C550 speedup or regression is known；任何声明均为 pending。 |
| KernelWiki C500（`wiki/hardware/c500.md:53-70`） | C500 runtime profile 与 gpuBenchmark 是 C500 单机数据（104 AP、wave64、只读 1558 GB/s 等），不可外推到 C550；且其带宽口径本身分离线推断上限与单次未锁频实测。 |
| 旧 Wiki 卡（仅溯源） | 社区“并发 50 后 QPS 下降/GPU 30%/CPU 15%”仅在旧 Wiki 文本中，非 KernelWiki 一手记录，无可核验原始协议、模型、上下文长度或机器日志。 |

## 代码线索（非根因证据）

v0522（`dab23465`）中可观测到的配置点只是配置/门控路径，**不能证明 C550 存在性能拐点或解释其根因**：

- SBO combine-down-GEMM 双流重叠：`SboFlags.enable_combine_down_gemm_two_stream_overlap()`（`single_batch_overlap.py:29-55`）要求 `is_sbo_enabled()` 且（runner `flashinfer_cutedsl` 或 `deep_gemm` 且非 Blackwell）；非 Blackwell 路径在 `:124-125` 要求设备名 `("MetaX C550","MetaX C500")` 并设 `MIN_BLOCK_M=128`。`--enable-single-batch-overlap` 默认 False（`fields/exec_.py:976-978`）；`MX_ENABLE_SBO_OVERLAP_DISPATCH`/`MX_ENABLE_DSV4_SBO_MOE_SEPARATE_STREAM` 默认 False（`environ.py:747-748`）。
- CUDA Graph 与请求上限：`cuda_graph_hook.py:462-494` 生成 decode batch-size 桶；`memory_hook.py:170-188` 在 decode max_bs 默认且超过 `--max-running-requests` 时下压到 MRR；DSV4 默认 `max_running_requests=256`（`deepseek_v4_hook.py:110-118`）。
- 这些仅说明存在可切换/可观测配置；没有 C550 上的 kernel occupancy、L2/带宽、SBO 资源竞争或 DeepEP buffer 测量数据，无法把旧社区现象归因到其中之一。

## 退役结论

**本卡作为 unsupported legacy conjecture 退役；不据此给出任何 C550 性能结论、并发上限或替代硬件结论。**

理由：

1. **现象本身无可核验一手记录**：KernelWiki 无 C550 主机、无 C550 测量；旧社区报告缺协议、模型、输入输出长度、软件/驱动版本、功耗/带宽读数，不能作为可复现实验。
2. **根因均为未验证猜测**：SBO、CUDA Graph bucket、MRR、DeepEP LL buffer、主机调度只是候选变量；没有任何 C550 对照实验（如 SBO 开关、CUDA Graph 关闭、MRR 调整）结果。
3. **阈值无依据**：并发 50、GPU 30%/CPU 15% 未在 KernelWiki 或本卡评估中复现；C550 的产品级规格与 family-inherited 微架构不足以推导 QPS 拐点。
4. **性能外推风险**：不能据此设定生产并发上限、不能据此改用 C600U，也不把 OPS 验收阈值当 C550 峰值。

## 未执行的证伪条件（历史记录）

以下为原假设的最小复测协议，均未在 C550 执行；仅作为退役结论的证据边界记录：

1. 固定配置并发扫描（未执行；原计划覆盖 1/2/4/8/16/32/50 及更高）：记录项为 QPS、TTFT、TPOT、P50/P99 延迟、错误率，以及 `mx-smi` GPU 利用率、功耗、HBM 带宽与 CPU/内存/调度指标；先确认是否复现“QPS 不升反降”。
2. 单变量对照（未执行）：若现象复现，A/B 开关 `--enable-single-batch-overlap`；关闭或降低 `--cuda-graph-max-bs-decode` / 改用 eager；调整 `--max-running-requests`（DSV4 默认 256）；观察拐点是否移动。
3. 通信与布局变量（未执行）：记录 DeepEP/通信后端、buffer、长上下文与 SWA/compress ring 配置，区分 GPU kernel 饱和、互连/通信、主机调度与 PD 传输瓶颈。
4. 判据：只有 C550 上可重复的吞吐/延迟曲线与单变量对照才能支持根因/阈值结论；没有这些数据时保持“无 C550 测量”，不写性能外推。

## 影响

在无 C550 实测证据的情况下，C550 的生产并发上限、CUDA Graph 档位与是否需要改用 C600U 均无性能依据；旧卡中“决定并发上限/改用 C600U”的影响描述属于未验证猜测。本卡 `support_status: unknown`；该假设已退役。

## 限制

- 退役依据与边界：作为 unsupported legacy conjecture 退役；无 C550 主机/测量，旧社区报告无可核验一手记录，根因/阈值未验证；不给出并发上限或性能外推。


## 迁移溯源

- 旧 Wiki `status`：`open`；旧基线处置：`defer`（历史记录）；本卡处置：退役（unsupported legacy conjecture）。
- 旧 Wiki 卡：`hyp-c550-perf`（`knowledge/metax/hypotheses/hyp-c550-perf.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`doc-main-guide`、`upstream-metax-misc`、`src-metax-docs`
- 旧字段 `type`：`Concept`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`hyp-c550-perf`（`knowledge/metax/hypotheses/hyp-c550-perf.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`hypothesis`
- 旧字段 `status`：`open`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`
- 旧基线处置：`defer`（旧 Wiki 历史记录，非已证实结论）

### 相关卡

- [recipe-dspark-pd](../../../inference/sglang/recipes/recipe-dspark-pd.md) (`inference/sglang/recipes/recipe-dspark-pd`)
- [hw-c550](../../../inference/sglang/guides/hardware-c550.md) (`inference/sglang/guides/hardware-c550`)
- [topic-maca-serving](../../../inference/sglang/guides/serving.md) (`inference/sglang/guides/serving`)

### 旧来源

- `doc-main-guide`
- `upstream-metax-misc`
- `src-metax-docs`

### 旧 Wiki 结构化字段

```yaml
knowledge_scope: metax
verified_at: '2026-11-26'
commit_refs:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_pinned:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_corpus: []
```
