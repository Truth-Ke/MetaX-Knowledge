---
type: Guide
title: torch.profiler trace 三角分析静态工具契约
description: vLLM/PyTorch trace 三角分析的固定来源静态源码说明：triage/adjacency/overlap/roofline、融合模式匹配、层时间线与解读限制。产物文件名与 adjacency JSON 字段是硬件无关的 platforms:any 静态声明；其余范围保持 unknown，不声明设备支持或实测性能。
tags:
- task.optimization
- task.debugging
- topic.performance
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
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
- key: maca-spec
  role: example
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
- key: triage-categories
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/triage_kernel_helpers.py#L29-L127
- key: triage-fusion-registry
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/triage_kernel_helpers.py#L350-L594
- key: triage-classify
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/triage_kernel_helpers.py#L624-L700
- key: triage-stage
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/triage_kernel_helpers.py#L823-L957
- key: triage-lookup
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/triage_kernel_helpers.py#L1502-L1562
- key: triage-match
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/triage_kernel_helpers.py#L1925-L2028
- key: overlap-category
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/triage_overlap_helpers.py#L134-L175
- key: overlap-analysis
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/triage_overlap_helpers.py#L562-L690
- key: overlap-scope
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/triage_overlap_helpers.py#L690-L753
- key: overlap-dependency
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/triage_overlap_helpers.py#L1511-L1625
- key: overlap-priority
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/triage_overlap_helpers.py#L1610-L1695
- key: profile-common-consts
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/profile_common.py#L19-L50
- key: profile-common-stage
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/profile_common.py#L384-L470
- key: profile-common-probe
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/profile_common.py#L629-L824
- key: profile-common-run
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/profile_common.py#L824-L892
- key: adjacency-short
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/analyze_trace_adjacency.py#L27-L115
- key: adjacency-stats
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/analyze_trace_adjacency.py#L119-L181
- key: adjacency-detect
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/analyze_trace_adjacency.py#L198-L256
- key: timeline-anchor
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/llm-pipeline-analysis/scripts/layer_timeline_analyzer.py#L59-L173
- key: timeline-layers
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/llm-pipeline-analysis/scripts/layer_timeline_analyzer.py#L237-L276
- key: breakdown-anchor
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/llm-pipeline-analysis/scripts/layer_kernel_breakdown.py#L62-L160
- key: breakdown-flow
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/llm-pipeline-analysis/scripts/layer_kernel_breakdown.py#L261-L349
- key: llm-skill-workflow
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/llm-pipeline-analysis/SKILL.md#L196-L267
- key: llm-skill-profiles
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/llm-pipeline-analysis/SKILL.md#L62-L110
- key: llm-skill-types
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/llm-pipeline-analysis/SKILL.md#L268-L340
- key: model-profiles
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/llm-pipeline-analysis/scripts/model_profiles.py#L1-L286
- key: compile-fusions
  role: reference
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/vllm-torch-compile-fusions.md#L1-L71
aliases:
- torch-profiler-hotspot-pipeline-analysis
- hotspot triage pipeline
- trace adjacency analysis
- overlap headroom analysis
- fusion pattern registry
- layer timeline analyzer
platforms:
- unknown
- any
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: pipeline-artifacts-and-capture
  kind: code
  section: 产物、双 trace 分工与 live capture 默认值
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - hotspot-skill
  - hotspot-cli
  - profile-common-consts
  - profile-common-stage
  - profile-common-probe
  - profile-common-run
  - triage-stage
  - triage-lookup
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/profile_common.py#L19-L50
  note: 产物写 OUT_DIR：triage_report.md、adjacency.json、hotspots_enriched.json、model_config.json；triage CLI 支持单 trace（--input/--url）或双 trace（--mapping-input/--formal-input 等）二选一，不能混用；--framework 仅 auto|vllm，解析不到提示时默认 vllm；--kernel-table-limit/--overlap-table-limit 0 显示全部，--output 默认 <trace_dir>/triage_report.md。live capture 默认：PROFILE_WORKLOAD_CHOICES=(legacy,prefill,decode,both)，默认 both；DEFAULT_PREFILL_INPUT_LEN=4090、DEFAULT_PREFILL_OUTPUT_LEN=1、DEFAULT_DECODE_INPUT_LEN=1、DEFAULT_DECODE_OUTPUT_LEN=2048、DEFAULT_WARMUP_STEPS=10；prefill probe 的 capture_requests=max(probe_requests, num_steps)，decode capture_requests=probe_requests、warmup_requests=1（若 warmup_steps 非 0）；/start_profile 要求服务以 --profiler-config 启动并暴露 POST /start_profile，/stop_profile 超时 300s；both 模式要求输出为目录，抓取后把新 trace 移到 <output>/<stage>/ 下；trace 目录发现按 TRACE_FILE_PATTERNS，忽略 server_args.json/metadata.json/config.json，文件按 mtime 排序。stage 解析：路径名含 -extend/-prefill/_extend/_prefill 或目录段 extend/prefill 记 extend，含 -decode/_decode 或目录段 decode
    记 decode，否则 all；trace 内 annotation 名称含 generation_0/prefill 记 extend、generation_1/decode 记 decode；stage 解析优先按 External id 匹配 annotation，其次用 GPU annotation 窗口，再 CPU annotation 窗口，最近窗口距离 ≤20000us 才采用，否则 all；相邻同 stage 窗口合并。resource lookup 支持放宽匹配：前缀/包含匹配，长度 ≥96 的长名走公共前缀 ≥64 且 ≥较短名 40% 的保守匹配，voidcutlassdevicekernelflash 前缀双方再加 32 分。
- id: kernel-categories-and-fusion
  kind: code
  section: Kernel 关键词分类与融合模式匹配
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - triage-categories
  - triage-fusion-registry
  - triage-classify
  - triage-match
  - compile-fusions
  - hotspot-skill
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/triage_kernel_helpers.py#L350-L594
  note: '13 类 CATEGORY_PATTERNS 按序关键词匹配（小写子串）：hybrid_linear(gdn/gated_delta/mamba/selective_scan/ssd/causal_conv/ssm)、attention(flash_attn/flashattention/fmha/attention/mla/paged_attention/decode_attention)、moe(fused_moe/grouped_mm/groupgemm/group_gemm/moe/expert/groupproblemshape)、gemm(gemm/gemv/matmul/cublas/cutlass/wgmma/mma/bmm/nvjet)、norm(rmsnorm/layernorm/_norm_/ norm/normkernel)、rope(rotary/rope/mrope)、softmax、activation(silu/gelu/relu/act_and_mul/sigmoid)、quantize(quant/fp8/mxfp/nvfp4/dequant/cvt)、reduce_topk(topk/reduce/argmax/argtopk/sampling/multinomial)、sampling_io(prepare_inputs/write_req_to/catarraybatched/prepare_next/copy_next)、elementwise(elementwise/vectorized_elementwise_kernel/unrolled_elementwise_kernel/gpu_kernel_impl/binary_internal/unaryfunctor/add_kernel/sub_kernel/mul_kernel/div_/floor_kernel/log_kernel/neg_kernel)。classify_kernel 顺序：强通信关键词→强内存关键词→compute-like 判定→弱内存（若非 compute-like）→13 类类别表→弱通信（若非 compute-like）→other。source_location_priority：vllm/ 285（low-signal
    扣 80）、python/ 180（扣 80）、torch/ 20、.py: 120（扣 80），其余 0，空/unresolved -100。FUSION_PATTERN_REGISTRY 共 11 条 FusionPatternSpec，字段 pattern/candidate_path/active_keywords/split_groups/rationale_hint/origin(upstream|inflight)/model_include/model_exclude/min_tp_size/require_tp/min_share(默认 0.25)/likely_share(默认 3.0)/priority/subsumes：Attention+Quantization、DSV3.2 fused indexer projections、RMSNorm+Quantization、SiLU+Mul+Quantization、DSV3 router GEMM、GPT-OSS router GEMM、DeepSeek min-latency fused QKV-A projection、PR #38621 fused QK norm+RoPE+cache+quant（origin=inflight、priority=100、subsumes Attention+Quantization、min_share 0.4/likely_share 2.0）、MiniMax allreduce_rms kernels、fused residual add+RMSNorm、fused activation-and-mul。匹配：active_keywords 命中→Confirmed；否则 split_groups 每组都需命中才算候选；无 active 时 related_share < min_share 跳过；confidence Confirmed（有 active 或 share>=likely_share）否则 Candidate；status upstream direct/upstream split 或 pending direct/pending split；按 fusion_priority_key=(priority, pattern_span,
    len(covered_row_keys), related_us) 降序，消费行并屏蔽 subsumes 的 pattern。compile-fusions 参考（vLLM torch.compile 融合 precedents）列出 pass 开关与模式：SequenceParallelismPass(enable_sp)、AsyncTPPass(fuse_gemm_comms)、AllReduceFusionPass(fuse_allreduce_rms)、RMSNormQuantFusionPass(fuse_norm_quant)、ActivationQuantFusionPass(fuse_act_quant)、RopeKVCacheFusionPass、MLARoPEKVCacheCatFusionPass(fuse_rope_kvcache_cat_mla)、AttnQuantFusionPass/MLAAttnQuantFusionPass、QKNormRoPEFusionPass(enable_qk_norm_rope_fusion)、MiniMaxQKNormPass、MLADualRMSNormFusionPass 等；提出 fusion 前先对照 pass 是否已覆盖；缺少 compile fusion 可能是因为 graph range/backend support/dtype/token 数等 guard 不满足，属有意行为。'
- id: adjacency-analysis
  kind: code
  section: Adjacency 邻接因果与融合候选
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - adjacency-short
  - adjacency-stats
  - adjacency-detect
  - hotspot-skill
  - hotspot-heuristics
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/analyze_trace_adjacency.py#L27-L256
  note: extract_events 只取 traceEvents 中 cat∈{kernel,gpu_memcpy} 且含 ts/name 的事件并按 ts 排序。short(name) 将核名映射为短标签（量化变体 quant_sreg/quant_opt/quant_generic、融合核 fused_silu_quant/fused_add_rms_quant/my_vllm_*、rms 变体、silu、memcpy_htoa/dtoh/htod/dtod、kv_cache(reshape_and_cache_flash)、attn_out(unified_attention)、rotary_emb、embedding、softmax、elem_add、fused_cat 等）；黑盒边界标签以下划线前缀：_mctlass_(含 mctlass/MacaGemm)、_flash_combine_(flash_fwd_splitkv_combine)、_flash_splitkv_、_flash_、_cuda_graph_(execute_context_)、_mcblas_(mcblas_)、_flash_attn_wrapper_(FlashAttnVarlenFunc)；其余取 name[:60]。DEFAULT_TARGETS 共 22 个目标标签（silu、quant_opt/sreg/generic、rms_nr_rsqrt/rms_wr_red/rms_wr_elem、memcpy_htoa/dtod/htod/dtoh、kv_cache、attn_out、rotary_emb、embedding、fused_silu_quant、fused_add_rms_quant、my_vllm_silu_quant、my_vllm_rms_quant、softmax、elem_add、fused_cat）。adjacency_stats 为每个目标统计前驱/后继分布（最多显示 top10 原始，prev_visible/next_visible 过滤下划线黑盒与 <start>/<end> 后 top5）。detect_fusion_candidates：A 的可见后继 B 的 rate=next_count/count_a ≥ FUSION_ADJACENCY_THRESHOLD=0.90，排除自环与
    B 不在结果集；has_memcpy=任一侧标签以 memcpy 开头；候选按 (count_a+count_b)×rate 降序并按 pair 排序去重，输出 pair/adjacency_rate/rate/count_a/count_b/has_memcpy/desc。memcpy 目标不单独提拔为候选，但可作为桥接进入 pair；has_memcpy=true 的 pair 在渲染中风险升级为 medium（否则 low），SKILL 要求含 memcpy 的 pair 用 correlation-id 反查，可能 memcpy 才是真实邻接。window_analysis 跳过黑盒标签并取前 window_size=120；SKILL 默认 --window-start 取 trace 中点（跳过 prefill 与图捕获，度量稳态 decode adjacency），--targets 可覆盖目标表。
- id: overlap-and-dependency
  kind: code
  section: Overlap sweep-line、hidden/headroom 与依赖信号
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - overlap-category
  - overlap-analysis
  - overlap-scope
  - overlap-dependency
  - overlap-priority
  - hotspot-heuristics
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/triage_overlap_helpers.py#L562-L690
  note: analyze_overlap 对全部 kernel 起止时间做 sweep-line：每段活跃区间累加 total_busy；活跃事件来自 ≥2 个不同 stream 时累加 total_overlap 并记录 max_concurrent_streams；每个活跃事件若存在其它 stream 的重叠事件则累加 hidden_us（其中重叠事件含 compute 类别再累加 hidden_by_compute_us 并记录 overlap_with 主导重叠名），否则累加 exclusive_us。aggregate_events 按 (canonical_name, category) 聚合 count/total_us/hidden_us/exclusive_us/hidden_by_compute_us/overlap_with，并取 hidden+exclusive 最大的事件作 representative。top_hidden_low_roi：category∈{elementwise,memory}、total_us>=5.0、hidden_ratio>=0.65，按 hidden_us×(1+hidden_by_compute_us/max(hidden_us,1)) 与 hidden_ratio 降序取 top5。top_overlap_opportunities：total_us>=5.0、exclusive_ratio>=0.45，类别权重 communication=1.3、memory=1.15、elementwise=1.0、compute=0.35、other=0.8，按 exclusive_us×权重降序，先非 compute 后 compute，取 top5。依赖信号 classify_dependency_signal：tight_gap_threshold=max(2.0, min(20.0, current.dur×0.15))（微秒）；前/后 gap<=阈值时，若当前与邻居同 scope family、或 launch op 相同、或邻居看起来像依赖，则对应侧 risk；若 tight 但 scope 任一侧 unmapped 则 unclear；输出 both-side serial risk / prev-side
    serial risk / next-side serial risk / adjacency unclear / serial risk low，再映射为 high/high/high/unclear/low。优先级与建议：share_pct<1.0 → P5 skip；headroom 且 dep low → communication 为 P1 try overlap，否则 P1 try fusion；headroom 且 dep 非 low → P2 check deps；low-roi-hidden → P4 skip；exclusive_ratio>=0.85 且 dep low → P3 defer；hidden_ratio>=0.7 → P5 skip；dep high → P4 check deps；dep unclear → P4 inspect；其余 P4 defer。heuristics 的 hidden 定义：某 kernel 在段落活跃且至少有另一个流上的 kernel 同时活跃即 hidden，若重叠为 compute-like 另记 hidden under compute；类别（compute/communication/elementwise/memory/other）仅用于优先级。
- id: layer-pipeline
  kind: code
  section: 层时间线、compute-flow 与 Perfetto 时间映射
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - timeline-anchor
  - timeline-layers
  - breakdown-anchor
  - breakdown-flow
  - llm-skill-workflow
  - llm-skill-profiles
  - llm-skill-types
  - model-profiles
  locator: vllm_opt_skill/skills/llm-pipeline-analysis/scripts/layer_timeline_analyzer.py#L59-L173
  note: 'anchor 候选（layer_timeline_analyzer 与 layer_kernel_breakdown 同表）：mhc_post_tilelang、flash_fwd_mla_combine、reshape_and_cache_flash_kernel、unified_attention_with_output、rotary_embedding_kernel、fused_add_rms_norm_kernel、rms_norm_kernel、flash_fwd_splitkv_combine_kernel、AllReduce；出现次数 <4 过滤；若 count 能被 expected_num_layers 整除且 multiplier=count/expected 在 1..512，score=count+1_000_000−multiplier，否则 score=count；降序取 top5 供 auto anchor 或错误提示。detect_num_layers：取前 n=min(200, len(anchor_indices)−1) 个 anchor block，n<4 返回 default；block 时长=相邻 anchor 间 kernel dur 之和；period 从 blocks_per_layer 到 min(120,n) 且 period×2<=n，score=Σ min(d_i,d_{i+period})/max(d_i,d_{i+period})（i<min(period,n−period)）；若 best_score>best_period×0.7 返回 best_period//blocks_per_layer，否则 default。layer_type_label 见 MetaX companion 卡关于 FIRST/HASH/FINAL 顺序差异的提示。ModelProfile：dsv4_csa_hca(mhc_post_tilelang, blocks 2, attn/ffn, 43)、dsv3_mla(flash_fwd_mla_combine, 1, full, 61)、generic(auto/--anchor-kernel, 1, full, 1)。SKILL 脚本：layer_timeline_analyzer
    --show-all-passes 输出各前向 pass 的 Start/End/Duration/Avg Layer/First Layer/Notes（识别 cold-start→稳态，稳态通常第 3–5 pass）；--fwd-pass N 输出每层 Wall/SumDur 与 MLA/MoE/GEMM/通信/MHC 等分类及按层类型聚类；layer_kernel_breakdown --fwd-pass N --layer L 支持 --format text/compute-flow/json，--compare-layer 对比两层 unique kernels；simplify_name 应用 profile.simplify_rules 后，名字 >80 截为前 77 字符加 ''...''；compute-flow 列：Model Architecture Summary 后输出 # | Half | Category | Simplified Name | dur(us) | % | ts_rel(ms) | Input Dims，按 dur 降序；perfetto_time_mapper 输出 forward pass 相对秒时间范围与每层 start/end 及 compress_ratio 标签。SKILL 的 Typical Share 与内置分类关键词（如 deep_gemm/nvjet 等示例命名）是源仓工作台示例数据，不是 MACA 测量，不能当性能阈值。'
- id: hotspot-failures
  kind: doc
  section: 失败模式、反例与解读限制
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - hotspot-heuristics
  - hotspot-skill
  - adjacency-detect
  - overlap-analysis
  - triage-match
  - compile-fusions
  - enrich-script
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/heuristics.md#L114-L119
  note: 重要限制：trace 只说明实际发生了什么重叠，不证明哪些能合法重叠；不同 stream 上的两个 kernel 不证明彼此无依赖；映射到的 Python scope 只是 launch-site 线索，不是唯一相关代码位置；一个 hidden kernel 仍可能因 occupancy、launch 次数或周边调度影响端到端。adjacency 的 tight gap/同 scope 是强启发式而非数据流证明；memcpy 桥接 pair 需 correlation-id 反查。roofline 的 bytes_per_call 是启发式估算，硬件分母在本卡中不作设备规格结论；默认分析器配置 maca_c500.json 的 955MHz/1.2TB/s 与现有 C500 知识卡文本口径存在冲突（详见 MetaX companion），60%/30%/40% 阈值只是源仓默认配置值、不是硬件验证值，本卡不把分析器配置当设备已测规格。compile fusion 缺失可能是 guard 不满足的有意结果；提出融合前先查上游已有 pass/pattern，避免重复发明。所有性能数字/热点只能表达为有证据候选，formal trace 才是生产证据；mapping trace 只做名称/归属辅助；首迭代/层 0 的 warmup 与 profiler 时间膨胀同样适用（见 trace 分析卡）。
- id: hotspot-scope
  kind: doc
  section: 证据与适用范围
  scope:
    platforms: unknown
  evidence:
  - hotspot-skill
  - hotspot-heuristics
  - hotspot-cli
  - llm-skill-workflow
  - maca-spec
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/SKILL.md#L1-L160
  note: '本卡只整理固定源仓脚本/文档中的 vLLM/PyTorch trace 三角分析工具流程与源码口径（静态分析，不声明设备支持、实测性能或可运行承诺）；默认内置 ModelProfile 与分类关键词面向 vLLM/PyTorch 工作台文本，claim scope 的 platforms 保持 unknown + framework: vllm（源仓硬件规格 JSON maca_c500.json 只是分析器配置默认输入，不作为设备已测规格或通用硬件事实）。源仓工作台配置口径差异、vllm_metax 归属路径与 Qwen anchor 提示见 inference/vllm/guides/hotspot-triage-pipeline-analysis。来源为本地源仓，平台范围 unknown；本卡未运行 triage/adjacency/overlap/层分析脚本，所有阈值和默认值来自静态阅读。 新增静态声明 claim（static-artifact-schema-interface）为 platforms:any，仅复述 SKILL 产物文件名与 JSON 字段名；本 scope claim 及其余 claim/来源范围保持 unknown。'
- id: static-artifact-schema-interface
  kind: declaration
  section: 静态声明：产物与 adjacency 字段
  scope:
    platforms: any
    framework: vllm
  evidence:
  - hotspot-skill
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/SKILL.md#L39-L48,L105-L110
  note: 源仓 vllm-baseline-hotspot-analysis SKILL 文档的静态产物/字段约定：固定输出文件名 triage_report.md、adjacency.json、hotspots_enriched.json、model_config.json；adjacency.json 的 fusion_candidates 项携带 pair、adjacency_rate、has_memcpy、desc 字段。本 claim 仅复述固定文档中的静态文件名与 JSON 字段名，与硬件型号、设备能力、流程执行结果或性能无关。
---

# torch.profiler trace 三角分析流水线（通用）

## 核心结论

- 三角分析 = **hotspot 排行**（self-CUDA 占比/调用数）+ **adjacency**（邻接率与融合候选）+ **roofline/overlap 富化**（bandwidth_utilization、bottleneck_type、hidden/exclusive/headroom），再加一层的层时间线与 compute-flow 分析。
- 输入 trace 要分清：**formal trace**（graph-on）是生产路径的性能证据，用于 hidden/exclusive/overlap/headroom 与所有结论数字；**mapping trace**（graph-off）只用于 kernel→cpu_op→Python scope/launch-site 映射与 kernel 名恢复。
- 这套流水线是**证据生成器**，不是自动优化器：脚本产出候选、标签、阈值分流与限制说明；最终结论需结合 trace 语义和依赖检查，不能把脚本标签当根因证明。
- 本卡为固定源仓脚本/文档的静态源码口径；源仓工作台分析器配置的口径差异与 vllm_metax 归属线索见 [vLLM-MetaX trace 三角分析 companion](../../vllm/guides/hotspot-triage-pipeline-analysis.md)（仅静态说明，非设备规格/支持证明）。
- 何时跳转：若要判断某个融合想法是否已被上游 `torch.compile` pass/pattern 覆盖，跳转 [vLLM torch.compile 融合 pass 与模式清单](../concepts/graph-compile/vllm-compile-fusion-passes.md)；若需要源仓工作台分析器配置口径差异、roofline 分母警示与 vllm_metax 归属线索，跳转 [vLLM-MetaX trace 三角分析 companion](../../vllm/guides/hotspot-triage-pipeline-analysis.md)；若尚未把 trace 聚合成类别/busy-idle，先读 [torch.profiler Chrome trace 离线分析](../../shared/guides/torch-profiler-trace-analysis.md)；若要对比两版 trace 的差异，跳转 [Profiling 回归 diff 与诊断报告契约](../../shared/guides/profiling-regression-diff-diagnosis.md)。

## 产物、双 trace 分工与 live capture 默认值

- 产物（`vllm-baseline-hotspot-analysis`）：
  - `triage_report.md`：必需；热点排行、kernel 表、overlap 表；
  - `adjacency.json`：必需；邻接统计与 fusion candidates；
  - `hotspots_enriched.json`：推荐；每 hotspot 的 `bandwidth_utilization_pct`、`optimization_potential_ms`、`bottleneck_type`（memory_bound / compute_bound / balanced / unknown / black_box）；
  - `model_config.json`：从模型 `config.json` 提取的 `architectures`、`model_type`、`hidden_size`、`intermediate_size`、`num_hidden_layers`、`num_attention_heads`、`num_key_value_heads`、`torch_dtype`、`quantization_config` 等。
- `analyze_llm_torch_profile.py` 参数要点：
  - 单 trace 模式：`--input` 或 `--url` 二选一；双 trace 模式：`--mapping-input`/`--mapping-url` 加 `--formal-input`/`--formal-url`，四种参数不能与单 trace 模式混用；
  - `--framework` 只有 `auto` 或 `vllm`，解析不到提示时默认 `vllm`；
  - `--kernel-table-limit 0 --overlap-table-limit 0` 输出全部 kernel/overlap 行；
  - `--output` 缺省为 `<trace_dir>/triage_report.md`；
  - 接受单 trace 文件或目录；文件发现模式包含 `*.trace.json`、`*.trace.json.gz`、`*.pt.trace.json`、`*.pt.trace.json.gz`、`*.json`、`*.json.gz`，忽略 `server_args.json`、`metadata.json`、`config.json`，并按 mtime 排序。
- live capture 探针默认值（`profile_common.py`）：
  - `PROFILE_WORKLOAD_CHOICES = (legacy, prefill, decode, both)`，默认 `both`；
  - `DEFAULT_PREFILL_INPUT_LEN=4090`、`DEFAULT_PREFILL_OUTPUT_LEN=1`；
  - `DEFAULT_DECODE_INPUT_LEN=1`、`DEFAULT_DECODE_OUTPUT_LEN=2048`；
  - `DEFAULT_WARMUP_STEPS=10`；
  - `build_probe_plan`：prefill 的 `capture_requests=max(probe_requests, num_steps)`、`warmup_requests=warmup_steps`；decode 的 `capture_requests=probe_requests`、`warmup_max_new_tokens=max(1, warmup_steps)`、`warmup_requests=1`（若 warmup_steps 非 0）；legacy 沿用 `probe_prompt` 行为；
  - `/start_profile` 通过 `POST <url>/start_profile`，失败时提示服务须以 `--profiler-config '{"profiler":"torch","torch_profiler_dir":"..."}'` 启动并暴露 POST `/start_profile`；`/stop_profile` 超时 300s；
  - `both` 阶段要求输出路径为目录，抓取后把新增 trace 移到 `<output>/<stage>/`；`run_profiler` 对 vLLM 固定 `resolved_framework="vllm"`，并提示 vLLM 忽略 `--profile-prefix`。
- stage 解析与 annotation：
  - `parse_stage(path)`：最近 6 段路径小写拼接后，命中 `-extend`/`-prefill`/`_extend`/`_prefill` 或目录段 `extend`/`prefill` → `extend`；命中 `-decode`/`_decode` 或目录段 `decode` → `decode`；否则 `all`；
  - `infer_stage_from_annotation_name(name)`：含 `generation_1` 或 `decode` → `decode`；含 `generation_0` 或 `prefill` → `extend`；只看 `user_annotation`/`gpu_user_annotation` 的完整时长事件；
  - `resolve_kernel_stage`：优先用 `External id` 匹配 annotation；否则看 `kernel_ts + 1e-3` 是否落在 GPU/CPU annotation 窗口内；都不在时取最近窗口，距离 ≤20000us 才采用，否则 `all`；相邻同 stage 窗口在 1e-3 容差内合并。
- resource lookup 容错：`relaxed_kernel_entry_lookup` 精确名未命中时，先按前缀/包含关系评分；对长度 ≥96 的长自动生成 kernel 名（CUTLASS/FlashAttention 模板类）回退到公共前缀匹配（公共前缀 ≥64 且 ≥较短名 40%），若双方都以 `voidcutlassdevicekernelflash` 开头再加 32 分；仍失败再走 alias 查找。

## Kernel 关键词分类与融合模式匹配

- 12 类 `CATEGORY_PATTERNS`（按序小写子串匹配，命中即停）：
  1. `hybrid_linear`：gdn、gated_delta、mamba、selective_scan、ssd、causal_conv、ssm；
  2. `attention`：flash_attn、flashattention、flash_attention、fmha、attention、mla、paged_attention、decode_attention；
  3. `moe`：fused_moe、grouped_mm、groupgemm、group_gemm、moe、expert、groupproblemshape；
  4. `gemm`：gemm、gemv、matmul、cublas、cutlass、wgmma、mma、bmm、nvjet；
  5. `norm`：rmsnorm、layernorm、`_norm_`、` norm`、normkernel；
  6. `rope`：rotary、rope、mrope；
  7. `softmax`：softmax；
  8. `activation`：silu、gelu、relu、act_and_mul、sigmoid；
  9. `quantize`：quant、fp8、mxfp、nvfp4、dequant、cvt；
  10. `reduce_topk`：topk、reduce、argmax、argtopk、sampling、multinomial；
  11. `sampling_io`：prepare_inputs、write_req_to、catarraybatched、prepare_next、copy_next；
  12. `elementwise`：elementwise、vectorized_elementwise_kernel、unrolled_elementwise_kernel、gpu_kernel_impl、binary_internal、unaryfunctor、add_kernel、sub_kernel、mul_kernel、div_、floor_kernel、log_kernel、neg_kernel。
- `classify_kernel` 优先级顺序：强通信关键词 → 强内存关键词 → 若含弱内存且非 compute-like → 弱内存 → 按序匹配 12 类 → 若含弱通信且非 compute-like → 通信 → `other`；类别仅用于优先级，不是语义证明。
- `FUSION_PATTERN_REGISTRY`（11 条 `FusionPatternSpec`）字段：`pattern`、`candidate_path`、`active_keywords`、`split_groups`、`rationale_hint`、`origin`（upstream/inflight）、`model_include`/`model_exclude`、`min_tp_size`、`require_tp`、`min_share`（默认 0.25）、`likely_share`（默认 3.0）、`priority`、`subsumes`。
  1. Attention + Quantization（min_share 0.3 / likely 1.5）
  2. DSV3.2 fused indexer projections（0.2 / 1.0）
  3. RMSNorm + Quantization（0.3 / 1.5）
  4. SiLU+Mul + Quantization（0.3 / 1.5）
  5. DSV3 router GEMM（0.3 / 1.5）
  6. GPT-OSS router GEMM（0.3 / 1.5，model_include gpt-oss/gpt_oss）
  7. DeepSeek min-latency fused QKV-A projection（0.3 / 1.5，model_include deepseek/glm）
  8. PR #38621 fused QK norm + RoPE + cache + quant（origin=inflight，min_share 0.4 / likely 2.0 / priority=100 / subsumes Attention+Quantization）
  9. MiniMax allreduce_rms kernels（0.3 / 1.5，model_include minimax）
  10. fused residual add + RMSNorm（0.1 / 1.0）
  11. fused activation-and-mul（0.1 / 1.0）
- 匹配与置信（`detect_pattern_match`/`detect_fusion_opportunities`）：
  - 先检查 framework 支持、TP 条件、model include/exclude；
  - `active_keywords` 命中 → `has_active_match=True`；否则要求所有 `split_groups` 每组都有命中；
  - 合并 active 与 split 行计算 `related_us` 与占比；无 active 且占比 < `min_share` 跳过；
  - `status`：upstream 为 `upstream direct`（有 active）或 `upstream split`；非 upstream 为 `pending direct`/`pending split`；
  - `confidence`：有 active 或占比 ≥ `likely_share` → `Confirmed`，否则 `Candidate`；
  - 按 `(priority, pattern_span, len(covered_row_keys), related_us)` 降序；已消费的 kernel 行不重复归入后续 pattern，并屏蔽被 `subsumes` 的 pattern。
- 上游 torch.compile 融合先例（源仓参考 `references/vllm-torch-compile-fusions.md`，完整上游 pass/pattern 清单见 [vLLM torch.compile 融合 pass 与模式清单](../concepts/graph-compile/vllm-compile-fusion-passes.md)）：提出融合前先查是否已有 pass/pattern，包括 `SequenceParallelismPass`（`enable_sp`：allreduce+norm 变 reduce-scatter+local+all-gather）、`AsyncTPPass`（`fuse_gemm_comms`：GEMM 与集合通信重叠）、`AllReduceFusionPass`（`fuse_allreduce_rms`）、`RMSNormQuantFusionPass`（`fuse_norm_quant`）、`ActivationQuantFusionPass`（`fuse_act_quant`）、`RopeKVCacheFusionPass`（`fuse_rope_kvcache`）、`MLARoPEKVCacheCatFusionPass`（`fuse_rope_kvcache_cat_mla`）、`AttnQuantFusionPass`/`MLAAttnQuantFusionPass`（`fuse_attn_quant`）、`QKNormRoPEFusionPass`（`enable_qk_norm_rope_fusion`）、`MiniMaxQKNormPass`、`MLADualRMSNormFusionPass` 等。缺少 compile fusion 可能是有意行为（graph range、backend 支持检查、dtype、token 数、相关后端可用性等 guard 不满足），不要一律当遗漏。

## Adjacency 邻接因果与融合候选

- 事件提取：`traceEvents` 中 `cat ∈ {"kernel", "gpu_memcpy"}` 且含 `ts` 与 `name` 的事件，按 `ts` 升序。`short(name)` 映射：
  - 量化变体：`quant_sreg`、`quant_opt`、`quant_generic`；
  - 融合核：`fused_silu_quant`、`fused_add_rms_quant`、`my_vllm_silu_quant`、`my_vllm_rms_quant`；
  - RMSNorm：`rms_nr_rsqrt`、`rms_wr_red`、`rms_wr_elem`；SiLU：`silu`；
  - Memcpy：`memcpy_htoa`、`memcpy_dtoh`、`memcpy_htod`、`memcpy_dtod`；
  - 其它：`kv_cache`(reshape_and_cache_flash)、`attn_out`(unified_attention)、`rotary_emb`、`embedding`、`softmax`、`elem_add`、`fused_cat`；
  - 黑盒边界（下划线前缀，自动排除出目标/显示）：`_mctlass_`（含 mctlass/MacaGemm）、`_flash_combine_`（flash_fwd_splitkv_combine）、`_flash_splitkv_`、`_flash_`、`_cuda_graph_`（execute_context_）、`_mcblas_`（mcblas_）、`_flash_attn_wrapper_`（FlashAttnVarlenFunc）；未知名取 `name[:60]`。
- 默认目标：`DEFAULT_TARGETS` 共 22 个标签（silu、quant_opt、quant_sreg、quant_generic、rms_nr_rsqrt、rms_wr_red、rms_wr_elem、memcpy_htoa、memcpy_dtod、memcpy_htod、memcpy_dtoh、kv_cache、attn_out、rotary_emb、embedding、fused_silu_quant、fused_add_rms_quant、my_vllm_silu_quant、my_vllm_rms_quant、softmax、elem_add、fused_cat）。
- 统计与候选：
  - 对每个目标统计前驱/后继计数；原始 top10 保留黑盒与边界标签，`prev_visible`/`next_visible` 过滤下划线黑盒和 `<start>`/`<end>` 后取 top5；
  - 候选条件：目标 A 的可见后继 B 满足 `rate = next_count / count_a >= 0.90`（`FUSION_ADJACENCY_THRESHOLD = 0.90`），排除自环且 B 必须在结果集（即 B 也是目标）；
  - `has_memcpy = A 或 B 标签以 memcpy 开头`；memcpy 目标不被单独提拔为候选，但可桥接两个非 memcpy 核；渲染时 `has_memcpy=true` 风险标 `MEDIUM`，否则 `LOW`；
  - 排序：(count_a + count_b) × rate 降序；按排序后的 pair 去重。
- `--window 120` 与 `--window-start`：SKILL 默认 window-start 是 trace 中点（跳过 prefill 与 CUDA Graph capture，度量稳态 decode 邻接），`--targets` 可覆盖内置目标表。
- 反例：`has_memcpy=true` 的 pair 需用 correlation-id 反查，可能 memcpy 才是真正的邻接对而非可融合计算对；邻接率高只是时序证据，不是可融合性证明。

## Overlap sweep-line、hidden/headroom 与依赖信号

- `analyze_overlap`（sweep-line）：
  - 事件变为 `(ts, start)` 与 `(end, end)` 点并排序（同时间点 end 先处理）；
  - 活跃区间每段：`total_busy += segment`；活跃事件来自 ≥2 个不同 stream 时 `total_overlap += segment` 并更新 `max_concurrent_streams`；
  - 对每个活跃事件：若存在其它 stream 的重叠事件 → `hidden_us += segment`；若重叠事件含 `category == compute` → `hidden_by_compute_us += segment` 并记录主导重叠名 `overlap_with`；否则 `exclusive_us += segment`。
- 聚合（`aggregate_events`）：按 `(canonical_name, category)` 累计 count、total_us、hidden_us、exclusive_us、hidden_by_compute_us、overlap_with；`representative_idx` 取 hidden+exclusive 最大的事件。
- 两类动作表：
  - `top_hidden_low_roi`：category ∈ {elementwise, memory}、total_us ≥ 5.0、hidden_ratio ≥ 0.65；按 `hidden_us × (1 + hidden_by_compute_us / max(hidden_us, 1))`、hidden_ratio 降序取 top5；含义是“已被其它流大部分隐藏，单独优化它不太可能改善端到端，优先看融合/launch 减少/调度”；
  - `top_overlap_opportunities`：total_us ≥ 5.0、exclusive_ratio ≥ 0.45；类别权重 `communication=1.3`、`memory=1.15`、`elementwise=1.0`、`compute=0.35`、`other=0.8`；按 `exclusive_us × 权重` 降序，先非 compute 行再 compute 行，取 top5；`headroom` 表示该 kernel 在 formal trace 仍暴露明显时间（若 share<1% 会在表内被 P5 剪枝），映射的 Python scope 可查调度/融合机会，但仍需检查依赖。
- 依赖信号（`classify_dependency_signal`）：
  - 定义 `tight_gap_threshold = max(2.0, min(20.0, current.dur × 0.15))`（微秒）；
  - 前/后 gap ≤ 阈值时：若 current 与邻居属于同一 scope family、或 launch op 相同、或邻居像依赖（如同类通信/内存邻居），则该侧有 serial risk；若 tight 但任一侧 scope 为 unmapped，则 unclear；
  - 输出：`both-side serial risk` / `prev-side serial risk` / `next-side serial risk` / `adjacency unclear` / `serial risk low`；映射为 `high` / `high` / `high` / `unclear` / `low`。
- 优先级与推荐（`build_priority_and_recommendation`）：
  - `share_pct < 1.0` → `P5` + `skip`；
  - `headroom` 且 dep `low`：communication → `P1` + `try overlap`，其它 → `P1` + `try fusion`；dep 非 low → `P2` + `check deps`；
  - `low-roi-hidden` → `P4` + `skip`；
  - `exclusive_ratio >= 0.85` 且 dep `low` → `P3` + `defer`；
  - `hidden_ratio >= 0.7` → `P5` + `skip`；
  - dep `high` → `P4` + `check deps`；dep `unclear` → `P4` + `inspect`；其余 → `P4` + `defer`。
- `heuristics.md` 约定：mapping trace 负责 kernel→cpu_op→python scope 与调用链；formal trace 负责 hidden ratio、exclusive ratio、overlap headroom 与 ASCII 时间线；hidden 定义是“在该段活跃且另一流上至少有 kernel 活跃”，重叠为 compute-like 时另记 hidden under compute。

## 层时间线、compute-flow 与 Perfetto 时间映射

- Anchor 与层数探测（`layer_timeline_analyzer.py` / `layer_kernel_breakdown.py`）：
  - 候选 anchor 表（9 个）：`mhc_post_tilelang`、`flash_fwd_mla_combine`、`reshape_and_cache_flash_kernel`、`unified_attention_with_output`、`rotary_embedding_kernel`、`fused_add_rms_norm_kernel`、`rms_norm_kernel`、`flash_fwd_splitkv_combine_kernel`、`AllReduce`；
  - `suggest_anchor_candidates`：统计每个候选出现次数，`count < 4` 过滤；若 count 能被 `expected_num_layers` 整除且 `multiplier = count / expected` 在 1..512，`score = count + 1_000_000 − multiplier`，否则 `score = count`；按 score 降序取前 5；
  - `find_anchor_kernel`：profile 有 `anchor_kernel` 直接用；否则取最高分候选；否则抛错并提示 `--anchor-kernel`；
  - `detect_num_layers`：取前 `n = min(200, len(anchor_indices) − 1)` 个 anchor block，`n < 4` 返回默认层数；block 时长为相邻 anchor 间 kernel `dur` 之和；在 `period ∈ [blocks_per_layer, min(120, n)]` 且 `period * 2 <= n` 内计算 `score = Σ min(d_i, d_{i+period}) / max(d_i, d_{i+period})`；若 `best_score > best_period * 0.7` 返回 `best_period // blocks_per_layer`，否则 `default_num_layers`。
- ModelProfile 摘要（详见 `model_profiles.py`）：
  - `dsv4_csa_hca`：anchor `mhc_post_tilelang`，blocks/layer=2，half labels `attn/ffn`，默认层数 43，`compress_ratios` 非空时推断；
  - `dsv3_mla`：anchor `flash_fwd_mla_combine`，blocks/layer=1，`full`，默认 61，`kv_lora_rank > 0` 时推断；
  - `generic`：anchor 自动探测或 `--anchor-kernel`，blocks/layer=1，默认 1。
- `layer_timeline_analyzer.py`：
  - `--show-all-passes` 输出每个前向 pass 的 Start/End/Duration/Avg Layer/First Layer/Notes，用于识别 cold-start 与稳态（通常第 3–5 pass 的 layer-0 wall-clock 稳定）；
  - `--fwd-pass N` 输出每层 wall-clock、sum-duration 与分类占比、按层类型聚类的 stats；
  - 层类型来自 compress_ratios 与 num_hash_layers；`layer_timeline_analyzer` 与 `layer_kernel_breakdown` 的 FIRST/HASH/FINAL 判定顺序不同（见 MetaX companion 卡），最后一层兼 hash 时要注意。
- `layer_kernel_breakdown.py`：
  - 输出格式 `--format text`（默认，分组摘要 + top hot kernels）、`compute-flow`（模型架构摘要 + 热 kernel 表）、`json`（机器可读）；
  - `simplify_name`：按 profile `simplify_rules` 替换前缀，替换后长度 >80 截为前 77 字符加 `...`；
  - `--compare-layer` 展示两层之间的 unique kernel 差异；
  - compute-flow 列：`# | Half | Category | Simplified Name | dur(us) | % | ts_rel(ms) | Input Dims`，默认按 `dur(us)` 降序；模型架构摘要来自 `config.json`（层数、hidden、heads、KV heads、head_dim、attention type、Q/O LoRA、MoE、MHC、NSA 配置、compress_ratios 分布）；
  - `get_layer_kernels` 的块索引：`base = fwd_pass * num_layers * blocks_per_layer`，层块 `base + layer_id * blocks_per_layer + i`。
- `perfetto_time_mapper.py`：输出前向 pass 在 Perfetto 的相对秒时间范围，以及指定层 start/end 时间与 compress_ratio 标签，用于在 Perfetto UI 直接跳转。
- **警告**：SKILL 中的 `Kernel Categories` 典型占比表（如 MLA 21–33%、MoE 11–17%、GEMM fp8 12–25% 等）与内置分类关键词（如 `deep_gemm`、`nvjet` 等示例命名）是源仓工作台示例数据/示例环境命名，**不是 MACA/C500 测量**，不得当性能阈值或预期份额。

## 失败模式、反例与解读限制

- trace 只显示**实际重叠了什么**，不证明哪些 kernel 合法可重叠；不同 stream 的两个 kernel 不证明无依赖；映射的 Python scope 是 launch-site 线索，不是唯一代码位置；hidden kernel 仍可能通过改变 occupancy、launch 次数或周边调度影响端到端。
- adjacency 的 tight gap 与同 scope 是强启发式，不是数据流证明；`has_memcpy=true` 的 pair 需用 correlation-id 反查，防止把 memcpy 误当可融合计算。
- roofline 的 `bytes_per_call` 是启发式估算；硬件分母在本卡中不作设备规格结论，默认分析器配置 `maca_c500.json` 的 955MHz/1.2TB/s 与现有 C500 知识卡文本口径不同（详见 MetaX companion）；60%/30%/40% 上限只是源仓默认配置值，不是硬件验证值。
- 提出融合前先对照上游 `torch.compile` 已有 pass/pattern；缺少 compile fusion 可能是有意 guard 不满足，不要一律当遗漏。
- formal trace 是生产性能证据；mapping trace 只做名称/归属辅助；首迭代/layer0 warmup 与 profiler 时间膨胀同样适用于本流水线的解读（见 trace 分析卡）。
- 单点半窗口、单 pass 或单次 trace 不足以证明稳态 decode 模式；用 all-passes、层聚类与重复采集交叉验证。

## 静态声明：产物与 adjacency 字段

源仓 `vllm-baseline-hotspot-analysis/SKILL.md` 固定输出文件名 `triage_report.md`、`adjacency.json`、`hotspots_enriched.json`、`model_config.json`（L39-48）；`adjacency.json` 的 `fusion_candidates` 项携带 `pair`、`adjacency_rate`、`has_memcpy`、`desc` 字段（L105-110）。该声明仅复述文档静态产物与字段名，不代表流程已执行、结果有效或任何硬件/性能支持。

## 证据与适用范围

- 平台范围分层：静态声明 claim static-artifact-schema-interface 为 platforms:any（仅复述 SKILL 文档的产物文件名与 adjacency JSON 字段名，与硬件无关）；本卡其余 claim 与来源范围保持 platforms:unknown，不声明设备支持、实测结果或可运行性。


- 本卡只整理固定源仓脚本/文档中的三角分析工具流程与源码口径（静态分析，不声明设备支持、实测性能或可运行承诺；claim scope platforms 为 `unknown` + `framework: vllm`；脚本内置的硬件规格 JSON 只是分析器配置默认输入示例，不作为设备已测规格或通用硬件事实）。
- 源仓工作台配置的文本口径差异、roofline 分母警示、vllm_metax 归属路径与 Qwen anchor 见 [vLLM-MetaX trace 三角分析 companion](../../vllm/guides/hotspot-triage-pipeline-analysis.md)（仅静态说明，非设备规格/支持证明）；离线类别/busy-idle 分析见 [torch.profiler Chrome trace 离线分析](../../shared/guides/torch-profiler-trace-analysis.md)；回归 diff/诊断见 [Profiling 回归 diff 与诊断报告契约](../../shared/guides/profiling-regression-diff-diagnosis.md)。
- 来源为本地源仓 `metax_agent4kernel_all-master`，文件哈希与路径见 `sources/evidence/agent4kernel-perf/manifest.tsv`；未复制源码或大表，不带本地绝对路径。
- 本卡仅静态阅读源脚本关键区间，未在真实 trace 上执行 triage/adjacency/overlap/层分析；所有阈值、默认值和输出列来自源码与 SKILL 文档，源仓未提供运行或复核记录。

### 静态分析边界与未验证项

- 口径：本卡只静态阅读固定源仓脚本关键区间，未在真实 trace 上执行 triage/adjacency/overlap/层分析；所有阈值、默认值和输出列来自源码与 SKILL 文档文本，未提供运行或复核记录；平台适用范围保持 `unknown`，不声明设备支持、实测性能或可运行承诺。
- 源仓分析脚本体量大（triage_kernel_helpers/triage_overlap_helpers/层分析脚本数千行），本卡只覆盖已读关键区间，未全量审计全部边界条件。
- 内置 ModelProfile 分类关键词与 Typical Share 是源仓工作台示例环境命名/示例份额，不是 MACA 测量；源仓未提供目标 trace 校准结果，不能当性能阈值或预期占比。
- roofline 默认硬件规格文件 `maca_c500.json` 只是分析器配置默认输入，与现有 C500 知识卡文本口径存在冲突；源仓未提供字节估算或阈值的目标硬件测量记录，本卡不把它当设备已测规格。
- 格式化输出列/排序按源码静态阅读确认，未运行验证。
