---
type: Guide
title: vLLM-MetaX trace 三角分析 companion（固定来源静态工具说明）：maca_c500.json 分析器常量、roofline 富化阈值、ModelProfile 锚点与 vllm_metax 归属
description: 基于固定源仓脚本文本与参考文档的静态工具说明（不声明设备支持、实测规格、实测性能或可运行承诺）：源仓分析器自带 hardware_specs/maca_c500.json 的 955MHz/1.2TB/s/16KB shared 等常量（仅分析器配置字面量，不是设备已测/官方规格）与现有 C500 知识卡文本口径差异及 1.54× 分母换算警示；enrich_hotspots 的 bandwidth_utilization/opt_potential/60%-30% 阈值与 40% 上限；dsv4_csa_hca/dsv3_mla/generic ModelProfile 锚点、层的 compress_ratios 分类与 nextn 归一化；Qwen/vllm_metax 推荐 anchor、vllm_metax owning-path 线索与 triage/adjacency 产物消费合同；平台范围 unknown。
tags:
- task.optimization
- task.debugging
- topic.performance
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: hotspot-skill
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/SKILL.md#L1-L160
- key: hotspot-heuristics
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/heuristics.md#L1-L119
- key: maca-c500-spec
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/hardware_specs/maca_c500.json#L1-L49
- key: hotspot-cli
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/analyze_llm_torch_profile.py#L33-L215
- key: enrich-script
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/enrich_hotspots.py#L568-L697
- key: llm-skill-profiles
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/llm-pipeline-analysis/SKILL.md#L62-L110
- key: llm-skill-owning
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/llm-pipeline-analysis/SKILL.md#L243-L340
- key: model-profiles
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/llm-pipeline-analysis/scripts/model_profiles.py#L1-L286
aliases:
- hotspot-triage-pipeline-analysis
- vLLM-MetaX trace 三角分析
- maca_c500.json
- vllm_metax owning path
- dsv4_csa_hca
- Qwen decode anchors
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
claims:
- id: maca-c500-spec-conflict
  kind: config
  section: maca_c500.json 分析器常量与现有 C500 知识卡文本口径对照
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - maca-c500-spec
  - hotspot-skill
  - enrich-script
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/hardware_specs/maca_c500.json#L13-L23
  note: 内置分析器配置 hardware_specs/maca_c500.json（仅配置文件字面量，不是设备实测/官方规格）写 frequency_mhz=955、hbm_bandwidth_theoretical_TBps=1.2、hbm_bandwidth_effective_GBps_low/high=600/800、shared_memory_total_KB=64、shared_memory_max_per_block_KB=16、shared_memory_banks=32、bank width 4B、l1_cache_line_bytes=1024；另有 warp_size=64、max_threads_per_block=1024、peu_per_ap=4、warps_per_peu='2-8'、threads_per_cycle=85、threads_per_6_cycles=512、max_mt_reg_per_warp=256、fp16_tflops_estimated=300（文件自注为估算需更新）。本卡只把该 JSON 当分析器默认配置记录，不声明 C500 或任何设备支持/实测规格；与现有 C500 知识卡文本口径的差异为：该卡文本记录 XCORE 1125MHz（955 为文档口径）、shared 65536B/AP 与 /block、HBM 1843.2GB/s 推算上限与 1558GB/s 历史只读记录。若仅按两份文本做换算，1.2TB/s 分母相对 1843.2GB/s 会把带宽利用率显示放大约 1.54×；shared per-block 16KB 与该知识卡文本 65536B 不同。禁止把该 JSON 的 955MHz/1.2TB/s/16KB 当 C500 硬件事实、设备已测规格或性能结论；只能标注为分析器配置字面量。
- id: roofline-enrichment
  kind: code
  section: Roofline 富化公式与源仓默认阈值
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - enrich-script
  - maca-c500-spec
  - hotspot-skill
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/enrich_hotspots.py#L573-L697
  note: enrich() 用 peak_bandwidth_Bps = hbm_bandwidth_theoretical_TBps × 1e12（默认 JSON 即 1.2e12）；按 estimate_bytes_per_call 启发式估计每次调用字节（不匹配返回 None 记 unknown、时间全部作为 opt_potential；black_box 条目置 bottleneck_type=black_box 且 opt_potential=None；calls==0 时带宽与利用率 0、opt_potential=time_ms、unknown）。公式：total_bytes=bytes_per_call×calls；bandwidth_Bps=total_bytes/(time_ms/1000)；bandwidth_GBps=bandwidth_Bps/1e9；bw_util_pct=bandwidth_Bps/peak×100 并截到 100；headroom=max(0,1−bw_util_pct/100)；opt_potential_ms=time_ms×headroom。阈值：bw_util_pct>=60 记 memory_bound；<30 记 compute_bound，且 compute_bound 的 opt_potential 上限为 time_ms×0.4（附 capped at 40% 说明）；其余记 balanced。输出字段含 bytes_per_call、total_bytes_GB、bandwidth_GBps、bandwidth_utilization_pct、optimization_potential_ms、bottleneck_type、desc、black_box，以及 summary_stats 计数。bytes_per_call 是源仓脚本中的启发式估算而非测量；阈值 60%/30% 与 40% 上限只是源仓默认配置值，源仓未提供目标硬件验证记录；本卡只记录脚本公式/默认阈值，不把分析器配置当设备已测规格或性能保证。
- id: model-profiles
  kind: code
  section: ModelProfile、anchor 与层分类规则
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - model-profiles
  - llm-skill-profiles
  - llm-skill-owning
  locator: vllm_opt_skill/skills/llm-pipeline-analysis/scripts/model_profiles.py#L187-L286
  note: 内置 3 个 ModelProfile：dsv4_csa_hca（anchor=mhc_post_tilelang，blocks_per_layer=2，half_labels=[attn,ffn]，default_num_layers=43，config 有非空 compress_ratios 时自动推断）、dsv3_mla（anchor=flash_fwd_mla_combine，blocks_per_layer=1，half_labels=[full]，default_num_layers=61，kv_lora_rank>0 时自动推断）、generic（anchor=None，需自动探测或 --anchor-kernel，blocks_per_layer=1，default_num_layers=1，兜底）。Qwen/vllm_metax decode trace 的 generic 推荐 anchors：reshape_and_cache_flash_kernel、flash_fwd_splitkv_combine_kernel、rms_norm_kernel、rotary_embedding_kernel。层类型按 config.json：compress_ratios 0=FULL_ATTN、4=C4_LIGHT、128=C128_HEAVY；末部 i>=N−num_hash_layers 为 HASH；layer 0 为 FIRST、最后层为 FINAL（脚本间 HASH/FINAL 判定顺序有差异，见通用流水线卡）；normalize_compress_ratios 若 ratios 长度等于 num_hidden_layers+num_nextn_predict_layers 则剔除尾部 nextn ratio，长度不匹配抛 ValueError。分类规则按 profile.category_rules 顺序首命中，未命中落 other；内置规则包含 MLA/MoE/Hadamard/Indexer/Paged MQA/MHC Pre-Fuse-Post/C4-C128 Prefill/MLA Cache Store，以及 universal 的 AllReduce、RMSNorm、FP8 Quant、TopK、GEMM fp8(deep_gemm)/GEMM
    bf16(nvjet)/GEMM f32(sm80_xmma)、Activation、RadixSort 等；contains 规则与 simplify 规则为工作台示例命名，不是 MACA 实测测量。SKILL 中的 Typical Share 表是 ds_v4 示例数据文本而非 MACA 测量，不能当性能阈值或预期占比。
- id: metax-owning-and-artifacts
  kind: doc
  section: vllm_metax 归属线索与 triage/adjacency 消费合同
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - llm-skill-owning
  - hotspot-skill
  - hotspot-heuristics
  - hotspot-cli
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/SKILL.md#L140-L160
  note: triage 契约产物写入 OUT_DIR：triage_report.md（必需，热点排行+覆盖/重叠表）、adjacency.json（必需，邻接统计+融合候选）、hotspots_enriched.json（推荐，bottleneck_type/带宽利用率/优化潜力）、model_config.json（提取的模型字段）。step3 消费信号：triage_report 中 decode self-CUDA share ≥1% 且非主 GEMM 的 kernel；adjacency.json 中邻接率 ≥90% 且因果类别≠runtime_internal 的 pair（含 memcpy 的 pair 需 correlation-id 反查，可能 memcpy 本身才是真实邻接）；hotspots_enriched.json 的 bottleneck_type 用于区分 source_patch 与 kernel_deep 方向。formal trace 是生产路径的唯一性能证据；mapping trace（graph-off/eager）只用于 kernel 名恢复与源码归属；hidden/headroom/overlap 只信 formal trace，mapping 只做 scope 映射；每项数字可回溯到 formal graph-on trace。vllm_metax 优化场景下，代表层的可编辑归属优先检查 vllm_metax/models、vllm_metax/v1/attention、vllm_metax/patch、vllm_metax/customized 或上游 vLLM 共享逻辑；若归属判断依赖 mapping/eager trace 而非 formal trace 本身，必须明确说明。heuristics 约定映射 trace 负责 kernel→cpu_op→python scope/launch-site 调用链，formal trace 负责 hidden ratio、exclusive ratio、overlap headroom 与时间线。以上为源仓工作流文本约定，本卡仅记录契约，不验证设备支持或性能效果。
- id: hotspot-meta-scope
  kind: doc
  section: 证据与适用边界
  scope:
    platforms: unknown
  evidence:
  - hotspot-skill
  - hotspot-heuristics
  - maca-c500-spec
  - llm-skill-owning
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/SKILL.md#L1-L160
  note: 本卡只整理固定源仓脚本/文档中的 trace 分析工具流程与源码口径（静态说明；claim scope platforms unknown + framework vllm；不声明 C500 或其它设备支持、实测规格、实测性能或可运行承诺）；通用 triage/adjacency/overlap/roofline 算法、阈值细节与层时间线实现见 inference/shared/guides/torch-profiler-hotspot-pipeline-analysis；现有 C500 知识卡文本口径见 metax/hardware/guides/c500 与 memory-hierarchy（仅知识卡文本参照，不是本卡设备验证）。来源为本地源仓，平台范围 unknown；未运行 triage/enrichment/层分析脚本，maca_c500.json 常量未经独立硬件复核。
---

# vLLM-MetaX trace 三角分析 companion

## 核心结论

- 本卡是固定 [torch.profiler trace 三角分析流水线](../../shared/guides/torch-profiler-hotspot-pipeline-analysis.md) 工具脚本/文档的静态 companion：只记录源仓分析器配置常量与现有 C500 知识卡文本口径对照、roofline 富化公式/默认阈值、ModelProfile 锚点、层分类与 vllm_metax 归属线索；不声明 C500 或其它设备支持、实测规格、实测性能或可运行承诺，平台范围 `unknown`。
- **最重要的警示**：内置 `hardware_specs/maca_c500.json` 的 `955 MHz`、`1.2 TB/s`、`shared_memory_max_per_block_KB=16` 等是源仓分析器配置字面量（不是设备已测规格），与现有 C500 知识卡文本口径（该卡记录 1125 MHz、shared 65536 B、HBM 1843.2 GB/s 推算 / 1558 GB/s 历史只读记录）存在差异；不要把它们导入为硬件事实或设备支持。若仅按两份文本做换算，用 1.2 TB/s 当分母会把带宽利用率显示相对 1843.2 GB/s 抬高约 **1.54×**；本卡不据此裁决真实设备规格。
- triage 产物契约为 `triage_report.md`、`adjacency.json`、`hotspots_enriched.json`、`model_config.json`；源仓工作流约定 formal graph-on trace 作为性能分析证据，mapping trace 仅帮助恢复 kernel 名和源码归属（静态流程约定，非本卡实测）。
- ModelProfile 给出层边界锚点与层类型；vllm_metax 优化时把代表层的归属归到 `vllm_metax/models`、`vllm_metax/v1/attention`、`vllm_metax/patch`、`vllm_metax/customized` 或上游 vLLM 共享逻辑，并注明是否依赖 mapping trace。
- 何时跳转：若只需要通用 triage/adjacency/overlap 算法、阈值与层时间线实现，先跳转 [torch.profiler trace 三角分析流水线](../../shared/guides/torch-profiler-hotspot-pipeline-analysis.md)；本卡只在需要分析器配置文本对照、roofline 默认阈值或 vllm_metax 归属文本提示时使用。若要核对现有 C500 知识卡文本口径，跳转 [C500 硬件卡](../../../metax/hardware/guides/c500.md) 与 [存储层次卡](../../../metax/hardware/guides/memory-hierarchy.md)（仅知识卡文本参照）；若要比较两版 trace 回归，跳转 [profiling 回归 diff 诊断](../../shared/guides/profiling-regression-diff-diagnosis.md)。

## maca_c500.json 分析器常量与现有 C500 知识卡文本口径对照

分析器内置 `vllm-baseline-hotspot-analysis/scripts/hardware_specs/maca_c500.json` 的配置常量（源文件 L1–L49；仅字面量，非设备实测规格）：

| 字段 | JSON 值 | 说明/文本对照 |
|---|---|---|
| `gpu` / `compute_ip` / `hierarchy` | MACA C500 (MetaX) / XCore / DPC-AP-PEU | 命名与层级描述 |
| `frequency_mhz` | 955 | 现有 C500 知识卡文本：1125 MHz 为运行时观察记录，955 MHz 为文档口径 |
| `hbm_bandwidth_theoretical_TBps` | 1.2 | 现有 C500 知识卡文本：1843.2 GB/s 为时钟/位宽推算上限，1558 GB/s 为历史只读记录 |
| `hbm_bandwidth_effective_GBps_low/high` | 600 / 800 | 配置字面量/经验表述，不是实测上限 |
| `shared_memory_total_KB` / `max_per_block_KB` | 64 / 16 | 现有 C500 知识卡文本：shared 65536 B/AP 与 /block 为运行时观察记录；16 KB/block 与之不同 |
| `shared_memory_banks` / `bank_width_bytes` | 32 / 4 | 供 bank 规则使用 |
| `l1_cache_line_bytes` | 1024 | 分析器配置字面量 |
| `warp_size` / `max_threads_per_block` | 64 / 1024 | 与现有卡一致（wave 64、block 上限 1024） |
| `peu_per_ap` / `warps_per_peu` | 4 / `2-8` | 微架构常量 |
| `threads_per_cycle` / `threads_per_6_cycles` | 85 / 512 | 配置近似值 |
| `max_mt_reg_per_warp` / spill penalty | 256 / private memory 延迟高 | 寄存器/spill 描述 |
| `fp16_tflops_estimated` | 300 | 文件自注为估算，需用真实规格更新 |
| `optimization_guidelines` | 推荐 block 512、warp 说明、thread ≥32B、L1 line 1024B、unroll/forceinline 等 | 配置建议文本，不是实测结论 |

文本口径差异与使用规则：

- **不得把 JSON 的 955 MHz / 1.2 TB/s / 16 KB per-block 当作 C500 硬件事实、设备已测规格或支持证明**；现有 [C500 硬件卡](../../../metax/hardware/guides/c500.md) 与 [存储层次卡](../../../metax/hardware/guides/memory-hierarchy.md) 文本记录了与配置字面量不同的口径，本卡只做文本对照。
- `enrich_hotspots.py` 直接用 `hbm_bandwidth_theoretical_TBps × 1e12` 作带宽利用率分母；若按现有 C500 知识卡文本的 1843.2 GB/s 上限做文本换算，1.2 TB/s 分母会把 `bw_util` 显示放大 `1843.2 / 1200 ≈ 1.54×`，从而把更多 kernel 判为 memory_bound。60%/30% 阈值只是源仓默认配置值，不是硬件验证阈值。
- 分析器配置将 `shared_memory_total_KB` 记为 64、`max_per_block_KB` 记为 16，与现有 C500 知识卡文本记录的 65536 B/AP 与 65536 B/block 不同；不能据此推断每 block 只有 16KB，也不能把配置建议（如推荐 block 512、L1 1024B）当作实测结论。

## Roofline 富化公式与源仓默认阈值

`enrich_hotspots.py` 的 `enrich()` 逐 hotspot 计算（源文件 L568–L697）：

1. 读取 `peak_bandwidth_Bps = hw_spec["memory"]["hbm_bandwidth_theoretical_TBps"] * 1e12`（默认即 `1.2e12`）。
2. 对每个 kernel 调 `estimate_bytes_per_call(name, model_sizes)`：
   - 返回 `None` → `bytes_per_call=None`、带宽/利用率/ `optimization_potential_ms=time_ms`、`bottleneck_type="unknown"`、`desc="no estimation rule"`；
   - `is_black_box` → `bytes_per_call=None`、`optimization_potential_ms=None`、`bottleneck_type="black_box"`；
   - `calls == 0` → 带宽与利用率 0、`optimization_potential_ms=time_ms`、`unknown`。
3. 正常路径公式：
   - `total_bytes = bytes_per_call × calls`
   - `bandwidth_Bps = total_bytes / (time_ms / 1000)`
   - `bandwidth_GBps = bandwidth_Bps / 1e9`
   - `bw_util_pct = min(bandwidth_Bps / peak_bandwidth_Bps × 100, 100)`
   - `headroom = max(0, 1 − bw_util_pct/100)`
   - `opt_potential_ms = time_ms × headroom`
4. 阈值分类：
   - `bw_util_pct >= 60` → `memory_bound`；
   - `bw_util_pct < 30` → `compute_bound`，且 `opt_potential_ms` 若超过 `time_ms × 0.4` 会被截到 40%，并附注说明：compute-bound kernel 的融合只能隐藏延迟、不能消除归约计算本身，故上限设为 CUDA 时间的 40%；
   - `30 <= bw_util_pct < 60` → `balanced`。
5. 输出字段：`bytes_per_call`、`total_bytes_GB`、`bandwidth_GBps`、`bandwidth_utilization_pct`、`optimization_potential_ms`、`bottleneck_type`、`desc`、`black_box`，以及可选 `potential_note`；汇总 `summary_stats`（total_kernels、unmatched、black_box_excluded、memory_bound、compute_bound、peak_bandwidth_TBps、hidden_size、intermediate_size、elem_bytes）。
6. 模型尺寸来自 `model_config.json` 的 `hidden_size`、`intermediate_size`、`torch_dtype`（元素字节：float16/bfloat16/half→2、float32/float→4、int8→1，其余默认 2）；`--hardware-spec` 可指向其它规格文件，`--top` 默认 30，支持 `--table`。

局限/反例：

- `bytes_per_call` 是启发式估算而非实测字节数；不匹配规则或标为 black-box 的 kernel 不给带宽结论。
- 阈值 60%/30% 与 40% 上限是源仓默认配置值，源仓未给出硬件验证；且默认分母存在上述分析器配置 1.2 TB/s 文本差异。
- 富化结果是候选分流信号（memory_bound 偏向量化/带宽 kernel_deep，否则可能是 launch/scheduling 的 source_patch），不是性能保证。

## ModelProfile、anchor 与层分类规则

- 内置 `ModelProfile`（`model_profiles.py`）：

| Profile | Anchor kernel | blocks/layer | half labels | 默认层数 | 自动推断 |
|---|---|---|---|---|---|
| `dsv4_csa_hca` | `mhc_post_tilelang` | 2 | attn / ffn | 43 | `compress_ratios` 非空 |
| `dsv3_mla` | `flash_fwd_mla_combine` | 1 | full | 61 | `kv_lora_rank > 0` |
| `generic` | None（自动探测或 `--anchor-kernel`） | 1 | full | 1 | 兜底 |

- `dsv4_csa_hca` 每层产生 2 个 anchor block（attention half 与 ffn half）；前向 pass `P` 从 block 索引 `P * (N * blocks_per_layer)` 开始。
- Qwen/vllm_metax decode trace 的 generic 推荐 anchors（按序尝试）：`reshape_and_cache_flash_kernel`、`flash_fwd_splitkv_combine_kernel`、`rms_norm_kernel`、`rotary_embedding_kernel`；仍无法识别时显式传 `--profile generic --anchor-kernel YOUR_KERNEL`。
- 层类型与 compress_ratios：
  - `compress_ratios[i] == 0` → `FULL_ATTN`；
  - `== 4` → `C4_LIGHT`；
  - `== 128` → `C128_HEAVY`；
  - 末部 `i >= N - num_hash_layers` → `HASH`；
  - `i == 0` → `FIRST`；`i == N-1` → `FINAL`。
  - 注意源码中 `layer_timeline_analyzer.layer_type_label` 的顺序是 FIRST→HASH→FINAL→cr，而 `layer_kernel_breakdown._layer_type_label` 是 FIRST→FINAL→HASH→cr；当最后一层同时是 hash 层时两者标签不同，阅读报告时需注明所用脚本。
- `normalize_compress_ratios(config)`：
  - 无 ratios 返回空；
  - length == num_hidden_layers → 原样返回；
  - 若配置有 `num_nextn_predict_layers` 且 length == num_hidden_layers + nextn → 返回 `ratios[:num_hidden_layers]`（剔除尾部 nextn ratio）；
  - 其它长度不匹配抛 `ValueError`。
- 分类规则（`category_rules`，顺序首命中，未命中 `other`）：profile 专属规则在 universal 前；dsv4 包含 MLA Attention(`flash_fwd_splitkv_mla`)、MoE Fused(`fused_moe_kernel`)、Hadamard、Indexer Cache、Paged MQA(`paged_mqa_logits`)、C4/C128 Prefill、RoPE、MHC Pre GEMM/Fuse/Post、MoE Gate/Align/Sort、MLA Cache Store、Indexer Store 等；dsv3 类似；universal 包含 AllReduce、RMSNorm(`RMSNorm`/`rms_normalize`)、FP8 Quant(`quant`/`Quant`)、TopK、GEMM fp8(`deep_gemm`)、GEMM bf16(`nvjet`)、GEMM f32(`sm80_xmma`)、Activation(`silu_mul_clamp`/`act_and_mul`)、RadixSort。
- **反例/警示**：内置分类关键词与 SKILL 的 Typical Share 表（如 MLA 21–33%、MoE 11–17%、GEMM fp8 12–25% 等）是源仓示例环境/模型的命名与示例份额文本，**不是 MACA/C500 测量结果**；不得把它们当作 C500 预期占比、设备规格或硬阈值。遇到 MACA 核名不在规则中时，源仓文本建议按目标环境核名补充映射或用映射 trace 辅助恢复；本卡未执行验证。

## vllm_metax 归属线索与 triage/adjacency 消费合同

- 产物与用途（`vllm-baseline-hotspot-analysis/SKILL.md`）：
  - `triage_report.md`（必需）：热点排行、kernel 表、overlap 表；来自 `analyze_llm_torch_profile.py`，通过 `--input` 或 `--formal-input`/`--mapping-input` 接受单 trace 或目录，`--kernel-table-limit 0`/`--overlap-table-limit 0` 表示显示全部，默认输出 `<trace_dir>/triage_report.md`；
  - `adjacency.json`（必需）：`analyze_trace_adjacency.py --window 120`，默认 `--window-start` 为 trace 中点（跳过 prefill 与图捕获，关注稳态 decode），可用 `--targets` 覆盖内置目标；候选含 `pair`、`adjacency_rate`、`has_memcpy`、`desc`；
  - `hotspots_enriched.json`（推荐）：`enrich_hotspots.py --model-config ... --hardware-spec ... --top 30 --table`；可消费 formal trace、`--profiler-table`（旧 profiler_out_0.txt）或 `--hotspots` JSON；
  - `model_config.json`：由 `inspect_model_config.py` 从模型 `config.json` 提取 `architectures`、`model_type`、`hidden_size`、`intermediate_size`、`num_hidden_layers`、`num_attention_heads`、`num_key_value_heads`、`torch_dtype`、`quantization_config` 等。
- step3 消费信号：
  - `triage_report.md` 中 decode self-CUDA share **≥1%** 且**非主 GEMM** 的 kernel；
  - `adjacency.json` 中邻接率 **≥90%** 且因果类别 **≠ `runtime_internal`** 的 pair；含 memcpy 的 pair 需用 correlation-id 反查，memcpy 可能才是真实邻接而非可融合计算对；
  - `hotspots_enriched.json` 的 `bottleneck_type` 用于 seed `source_patch` vs `kernel_deep` 分流；
  - step1 ideas 与 trace hotspot 去重；`llm-pipeline-analysis` 只在该 skill 之后用于确认候选链是跨层稳态 decode 模式还是局部窗口伪影。
- formal vs mapping：
  - formal trace（graph-on `rank*.pt.trace.json`）是生产路径，**所有数字必须可回溯到 formal trace**；
  - mapping trace（graph-off/`--enforce-eager`）只用于 collapsed-kernel 名恢复、op→kernel ownership，以及 kernel→cpu_op→python scope/launch-site 调用链；
  - hidden ratio、exclusive ratio、overlap headroom 与时间线只信 formal trace；mapping 只做 scope 映射。
- `heuristics.md` 提醒：类别（compute/communication/elementwise/memory/other）只用于优先级；`headroom` 表示 kernel 在 formal trace 仍暴露明显时间、映射的 Python scope 是可查调度/融合机会，但需检查依赖信号；`low-roi-hidden` 表示 kernel 已被其它流大部分隐藏，单独优化它不太可能改善端到端，更适合看融合/减少 launch/调整调度；依赖标签（serial risk low/prev-side/next-side/both-side/adjacency unclear）是强启发式而非数据流证明。
- vllm_metax owning-path 线索：
  - 对每个代表层记录一个简短归属注记：优先检查 `vllm_metax/models`、`vllm_metax/v1/attention`、`vllm_metax/patch`、`vllm_metax/customized` 或上游 vLLM 共享逻辑；
  - 若归属猜测依赖 mapping/eager trace 而非 formal trace 本身，必须明确说明，不能假装来自 formal trace。

## 证据与适用边界

- 本卡只整理固定源仓脚本/文档中的 trace 分析工具流程与源码口径（静态说明；claim scope platforms 保持 `unknown` + `framework: vllm`；不声明 C500 或其它设备支持、实测规格、实测性能或可运行承诺）；通用算法与阈值细节见 [torch.profiler trace 三角分析流水线](../../shared/guides/torch-profiler-hotspot-pipeline-analysis.md)，现有 C500 知识卡文本口径见 [C500 硬件卡](../../../metax/hardware/guides/c500.md)（仅知识卡文本参照，不是本卡设备验证）。
- 来源为本地源仓 `metax_agent4kernel_all-master`，哈希与路径见 `sources/evidence/agent4kernel-perf/manifest.tsv`；不复制源码或大表，不带本地绝对路径。
- 本卡未运行 triage/enrichment/层分析脚本；`maca_c500.json` 只是分析器配置字面量，与现有 C500 知识卡文本口径差异未通过硬件实测裁决，保持并列警示；`bytes_per_call` 启发式、ModelProfile 规则和 Qwen anchor 均无源仓目标 trace 验证结果。

### 静态分析边界与未验证项

- 口径：本卡只静态阅读固定源仓脚本/文档（工具流程与源码口径），未运行 triage/enrichment/层分析脚本或采集；平台范围保持 `unknown`；不声明 C500 或其它设备支持、实测规格、实测性能或可运行承诺。
- `maca_c500.json` 是源仓分析器自带配置字面量，不是设备已测规格；其中 955MHz/1.2TB/s/16KB per-block 与现有 C500 知识卡文本口径不同，源仓未提供裁决或测量依据；本卡只作并列文本对照，不能作为硬件事实推广。
- `enrich_hotspots` 的 `bytes_per_call` 是启发式估算；60%/30% 阈值与 40% 上限是源仓默认配置值，源仓未提供目标硬件验证记录；本卡未把阈值当硬件验证结论。
- ModelProfile 内置规则与 Typical Share 是源仓工作台/示例模型命名与示例份额，不代表 MACA 测量；源仓未提供 Qwen/vllm_metax anchors 的真实 trace 验证结果。
- 所有数值仅作源文件 locator 级文本引用，未执行或复现。
