---
type: Recipe
title: DSV4.1-Flash W4A8 TP8 + PD 推荐部署（v0522 约束）
description: v0522 的 DSV4.1 W4A8 TP8+PD 配置：masked DeepGEMM 门控、BF16/INT8 KV 几何、index 默认、DSpark/PD ring、HiCache/Mooncake 与 Engram host table 布局。
tags:
- task.lookup
- topic.quantization
- topic.deployment
- topic.kv_cache
- topic.speculative_decoding
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: scheme
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w4a8_int8_moe.py#L144-L208
  locator: python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w4a8_int8_moe.py:144-208
  role: implementation
- key: deepgemm
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/moe_runner/deep_gemm.py#L403-L454
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:403-454
  role: implementation
- key: deepgemm2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/moe_runner/deep_gemm.py#L511-L657
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:511-657
  role: implementation
- key: int8-utils
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/int8_utils.py#L10-L31
  locator: python/sglang/srt/layers/quantization/int8_utils.py:10-31
  role: implementation
- key: entry
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py#L57-L61
  locator: python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py:57-61
  role: implementation
- key: choices
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/choices.py#L55
  locator: python/sglang/srt/arg_groups/choices.py:55
  role: reference
- key: v4-defaults
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/overrides.py#L997-L1026
  locator: python/sglang/srt/arg_groups/overrides.py:997-1026
  role: implementation
- key: index-kind
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsv4/index_cache_kind.py#L14-L58
  locator: python/sglang/srt/layers/attention/dsv4/index_cache_kind.py:14-58
  role: implementation
- key: kv-layout
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/kv_layout.py#L95-L114
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:95-114
  role: implementation
- key: kimi
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/kvcache/kimi_k3_int8.py#L12-L41
  locator: python/sglang/kernels/ops/kvcache/kimi_k3_int8.py:12-41
  role: implementation
- key: ring-env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L726-L733
  locator: python/sglang/srt/environ.py:726-733
  role: reference
- key: ring-fn
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py#L68-L178
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:68-178
  role: implementation
- key: spec-hook
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/speculative_hook.py#L606-L663
  locator: python/sglang/srt/arg_groups/speculative_hook.py:606-663
  role: constraint
- key: spec-gamma
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/speculative_hook.py#L722-L780
  locator: python/sglang/srt/arg_groups/speculative_hook.py:722-780
  role: implementation
- key: deepseek-v4-hook
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/deepseek_v4_hook.py#L120-L131
  locator: python/sglang/srt/arg_groups/deepseek_v4_hook.py:120-131
  role: constraint
- key: deepseek-v4-hook2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/deepseek_v4_hook.py#L278-L331
  locator: python/sglang/srt/arg_groups/deepseek_v4_hook.py:278-331
  role: constraint
- key: dspark-vocab
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/deepseek_v4_dspark.py#L854-L866
  locator: python/sglang/srt/models/deepseek_v4_dspark.py:854-866
  role: implementation
- key: fields-memory
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/memory.py#L98-L164
  locator: python/sglang/srt/arg_groups/fields/memory.py:98-164
  role: reference
- key: mooncake-store
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/storage/mooncake_store/mooncake_store.py#L508-L527
  locator: python/sglang/srt/mem_cache/storage/mooncake_store/mooncake_store.py:508-527
  role: implementation
- key: mooncake-conn
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/mooncake/conn.py#L2898-L2909
  locator: python/sglang/srt/disaggregation/mooncake/conn.py:2898-2909
  role: implementation
- key: env-mooncake
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L859-L860
  locator: python/sglang/srt/environ.py:859-860
  role: reference
- key: env-disagg
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L712-L733
  locator: python/sglang/srt/environ.py:712-733
  role: reference
- key: host-pool
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/memory_pool_host.py#L348-L360
  locator: python/sglang/srt/mem_cache/memory_pool_host.py:348-360
  role: constraint
- key: hicache-kernel
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/kvcache/hicache.py#L531-L545
  locator: python/sglang/kernels/ops/kvcache/hicache.py:531-545
  role: constraint
- key: engram-env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1652-L1661
  locator: python/sglang/srt/environ.py:1652-1661
  role: reference
- key: engram
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/engram.py#L667-L742
  locator: python/sglang/srt/layers/engram.py:667-742
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/recipes/recipe-dsv4-w4a8-tp8-pd.yaml
  locator: knowledge/metax/recipes/recipe-dsv4-w4a8-tp8-pd.yaml
  role: reference
aliases:
- recipe-dsv4-w4a8-tp8-pd
platforms:
- c550
vendor: metax
hardware_binding: vendor_specific
scope:
  engine: sglang-maca
  branch: v0522
  model: deepseek-v41-flash
  hardware:
  - c550
support_status: unknown
constraints:
- W4A8 DeepGEMM 必须 --moe-runner-backend deep_gemm + --moe-a2a-backend deepep + --deepep-mode low_latency；非 masked 布局抛 NotImplementedError；依赖 mctlassEx。
- C550 无主机验证且 KernelWiki 记录 FP8 attention/KV 受限；本配方用 bfloat16 KV（1024 B/token），改 FP8（584 B）前需 C550 正确性运行。
- MACA W4A8 checkpoint 默认 index cache int8=132 B/slot（不会走 fp8 checkpoint 的 fp4 推断）；主 KV INT8 608 B > FP8 584 B，不能按 INT8 更省预算。
- DSV4.1 v0522 拒绝 HiSparse、unified KV、two-batch overlap、PP>1、非 DSpark 投机；DSpark PD 需 static verify、Mooncake/NIXL、DCP=1、decode CP=1。
- PD 预填端 SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS 默认 5 与 gamma+1 不匹配，必须显式设成 decode 的 --speculative-num-draft-tokens；非投机设 0。
- Mooncake SSD 只在 ssd_offload_path 非空且 storage_config 非 None 时自动拼 rank 子目录；共享叶子目录会静默截断 bucket。
- MACA HiCache page-first + 非默认 HostTensorAllocator 要求 group_bytes(item_bytes) 16 字节对齐，否则启动期 RuntimeError。
- Engram host table 默认关闭；v0522 shared 布局要求共享 PID namespace（跨 TP memfd），per_rank 为每 rank 私有匿名映射并 all-reduce。
- 本配方未实测，checkpoint 参数（hidden/层数/block_size=5）与性能未核验；support_status 为 unknown。
claims:
- id: v0522-w4a8-runner
  kind: code
  section: 配置
  scope:
    platforms:
    - c550
    framework: sglang
    branch: v0522
  evidence:
  - scheme
  - deepgemm
  - deepgemm2
  - int8-utils
  - entry
  - choices
  note: W4A8 compressed-tensors scheme：requested backend 是 deep_gemm 才选 DEEP_GEMM（否则 TRITON）；DEEP_GEMM 强制 moe_a2a=deepep 且 deepep_mode=low_latency，否则 create_moe_runner ValueError。DeepGemmRunnerCore 在 use_int4_w4a8 且非 masked 时抛 NotImplementedError；masked W4A8 _run_masked_int8_int4_gemm 要求 activation silu/situ、is_maca()、mctlassEx.MaskedGroupedGEMM、BF16 激活；SBO 设 block_m=128 且 num_blocks=down_gemm_overlap_args.num_sms，无 MX_MASKED_INT8_INT4_GEMM_NUM_BLOCKS。W8A8 masked 也要求 MACA+deepep+low_latency 且 activation 仅 silu。CLI --quantization 拼写 compressed-tensors。
  locator: python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w4a8_int8_moe.py:144-208
- id: v0522-kv-index-spec
  kind: code
  section: 配置
  scope:
    platforms:
    - c550
    framework: sglang
    branch: v0522
  evidence:
  - v4-defaults
  - index-kind
  - kv-layout
  - kimi
  - ring-env
  - ring-fn
  - spec-hook
  - spec-gamma
  - deepseek-v4-hook
  - deepseek-v4-hook2
  - dspark-vocab
  note: KV/index 几何：DSV4 FP8 584 B、INT8 608 B、BF16 1024 B/token；DSA packed INT8 656 B；Kimi-K3 INT8 nope 528 B+rope 128 B。index SGLANG_DSV4_INDEX_CACHE_TYPE 默认 int8（132 B/slot）；_deepseek_v4_index_cache_dtype 只对 DeepSeekV4ForCausalLM 且未显式设置时推断：无 quantization_config+int-quantized→int8，quant_method==fp8→deepseek_v41 fp4/deepseek_v4 fp8（未知 model_type 抛 NotImplementedError）；W4A8 compressed-tensors checkpoint 不触发 fp8 分支，保持默认 int8。DSV4 只接受 EAGLE(topk=1) 或 DSPARK；DSV4.1 拒绝非 DSpark 投机、HiSparse、unified KV、two-batch overlap、PP>1；DSV4.1 DSpark PD 需 static verify、Mooncake/NIXL、DCP=1、decode CP=1。peer draft env 默认 5；P 端必须设 decode 的 num-draft-tokens（示例 gamma=5→6），非投机设 0。独立词表权重需 SGLANG_DSPARK_SEPARATE_EMBED_AND_LMHEAD=1。
  locator: python/sglang/srt/arg_groups/overrides.py:997-1026
- id: v0522-hicache-mooncake-engram
  kind: code
  section: 配置
  scope:
    platforms:
    - c550
    framework: sglang
    branch: v0522
  evidence:
  - fields-memory
  - mooncake-store
  - mooncake-conn
  - env-mooncake
  - env-disagg
  - host-pool
  - hicache-kernel
  - engram-env
  - engram
  note: HiCache 开关：--enable-hierarchical-cache 默认 False；--hicache-mem-layout 默认 page_first；--hicache-storage-backend 可选 mooncake；--hicache-size 覆盖 --hicache-ratio；host memory mode 默认 cache，hicache_host_memory_fraction 默认 0.8（受 cgroup 限制）。Mooncake SSD：MOONCAKE_ENABLE_SSD_OFFLOAD 默认 False，路径默认 None；ssd_offload_path 非空且 storage_config 非 None 时追加 rank_{dp}_{tp}_{pp}_{attn_cp}；room TTL 默认 60/600、MAX_PENDING 4096（裸 os.environ），bootstrap timeout 默认 300s。MACA 非默认 HostTensorAllocator + page-first 要求 group_bytes(item_bytes) 16 字节对齐，否则池构造 RuntimeError。Engram host table 默认关闭；v0522 shared 布局用一个跨 TP memfd 共享（要求共享 PID namespace、无 lookup all-reduce），per_rank 每 rank 匿名映射只放本 rank 行并走 all-reduce；SGLANG_DSV41_ENGRAM_HOST_TABLE_LAYOUT 默认 shared。
  locator: python/sglang/srt/arg_groups/fields/memory.py:98-164
- id: v0522-recipe-limits
  kind: code
  section: 限制
  scope:
    platforms:
    - c550
    framework: sglang
    branch: v0522
  evidence:
  - deepgemm2
  - scheme
  - engram-env
  - env-disagg
  - host-pool
  note: 限制：W4A8/W8A8 masked DeepGEMM 仅 masked low_latency，非 masked 抛 NotImplementedError；需 mctlassEx；C550 无主机验证且 KernelWiki 记录 FP8 attention/KV 受限（本配方用 bfloat16 KV，FP8 需 C550 正确性运行）；Mooncake 共享 SSD 叶子目录会静默损坏；HiCache group_bytes 不对齐启动即 RuntimeError；Engram shared 需共享 PID namespace；DSV4.1 不支持 HiSparse；未实测，support_status unknown。
  locator: python/sglang/srt/mem_cache/memory_pool_host.py:348-360
---
## 工作负载

长上下文前缀复用的 PD 分离 + W4A8 量化 + DSpark 投机示例（TP8）。P 端承担前缀预填，D 端加载 draft 并 verify；本例使用 `bfloat16` 主 KV 以避开 C550 FP8 attention/KV 未验证路径。**本配方未在实机验证**；C550 规格为 KernelWiki family-inherited。

## 拓扑

- `pd`：prefill 与 decode 各一组 TP8 实例；P 端不加载 draft 权重，但按 peer draft 数加宽 SWA 与 compress-state ring。
- `gpus_per_instance`：8；`tp`：8；`pp`：1；`dp`：1。
- `hardware`：C550（KernelWiki 记录 64 GB HBM2e source-reported、无 C550 主机验证；本配方未实机验证）。

## 配置

| key | value | note（v0522） |
|---|---|---|
| `--model-path` | `<checkpoint_dir>` | W4A8 checkpoint；具体 hidden/层数/expert 数/draft stage 等参数未核验，请读取实际 `config.json`。 |
| `--tp-size` | `8` | 单实例 8 卡 TP8。 |
| `--quantization` | `compressed-tensors` | CLI 连字符；内部名 `compressed_tensors`（`choices.py:55`、`compressed_tensors.py:998-1017`）。 |
| `--moe-a2a-backend` | `deepep` | W4A8 DeepGEMM 必须 deepep + low_latency（`compressed_tensors_w4a8_int8_moe.py:154-161`）。 |
| `--deepep-mode` | `low_latency` | 非 masked 布局在 `DeepGemmRunnerCore.run` 抛 `NotImplementedError`（`deep_gemm.py:415-423`）。 |
| `--moe-runner-backend` | `deep_gemm` | 非 deep_gemm 落到 TRITON；W4A8 masked runner 不启用。 |
| `--kv-cache-dtype` | `bfloat16` | DSV4 KV 几何：BF16 1024 B/token，FP8 584 B，INT8 608 B（INT8 不比 FP8 省）。C550 KernelWiki 记录 FP8 attention/KV 受限（sparse-SWA fp8 KV 被拒，source-reported，未复测）；启用 FP8 前必须做 C550 正确性运行。 |
| `SGLANG_DSV4_INDEX_CACHE_TYPE` | `int8`（默认） | MACA int8 index 132 B/slot；W4A8 checkpoint 的 quantization_config 非 fp8，不会自动切 fp4（`overrides.py:1008-1026`）；`dsv4_index_cache_kind()` 对 MACA int8 返回 INT8。 |
| `--speculative-algorithm` | `DSPARK` | DSV4 只接受 EAGLE（topk==1）或 DSPARK（`deepseek_v4_hook.py:120-130`）。 |
| `--speculative-dspark-block-size` | `按 checkpoint` | 示例取 5（假设 checkpoint block_size=5，未核验）；gamma 解析见 `speculative_hook.py:722-780`。 |
| `--speculative-num-draft-tokens` | `6`（示例） | 必须等于 gamma+1 且 `>=2`；不一致直接 ValueError。 |
| `SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS` | `6`（示例） | P 端必须等于 decode 的 num-draft-tokens；默认 5 会少 1 个 draft 槽并报 `swa item length mismatch`；非投机 PD 设 0。 |
| `SGLANG_DSPARK_SEPARATE_EMBED_AND_LMHEAD` | `按 checkpoint 词表决定` | checkpoint 含独立 `mtp.0.emb.tok_emb`/`mtp.<last>.head` 权重时必须设 1；否则加载期 ValueError。 |
| `SGLANG_RAGGED_VERIFY_MODE` | `static` | DSV4.1 DSpark PD 强制 static（`deepseek_v4_hook.py:316-324`）。 |
| `--disaggregation-transfer-backend` | `mooncake` | DSV4.1 DSpark PD 只允许 mooncake 或 nixl；bootstrap timeout 默认 300s。 |
| `--disaggregation-mode` | `prefill / decode` | 两端分别取值；同一 block size 与 target/draft KV 布局。 |
| `--enable-hierarchical-cache` | `True`（如启用 HiCache） | 默认 False；无需 HiCache 时删掉 Mooncake/hicache 项。 |
| `--hicache-storage-backend` | `mooncake` | 内置后端见 `fields/memory.py:145-164`；Mooncake 作为 HiCache L3 落盘入口。 |
| `--hicache-mem-layout` | `page_first` | 默认值；MACA 非默认 HostTensorAllocator + page-first 需 item_bytes（group_bytes）满足 16 字节对齐，否则池构造 RuntimeError（`memory_pool_host.py:351-360`、`hicache.py:531-539`）。 |
| `--hicache-size` / `--hicache-ratio` | 按 host 容量 | `--hicache-size` 覆盖 ratio；默认 host memory mode=cache，PD decode 预留下限按一次 retract+接收页评估（本页未实测）；host memory fraction 默认 0.8，受 cgroup 限制。 |
| `MOONCAKE_ENABLE_SSD_OFFLOAD` | `1` | 默认 False（`environ.py:859`）；启用 SSD 落盘。 |
| `MOONCAKE_OFFLOAD_FILE_STORAGE_PATH` | `/data/mooncake_ssd` | 默认 None；`ssd_offload_path` 非空且 storage_config 非 None 时自动拼 `rank_{dp}_{tp}_{pp}_{attn_cp}`（`mooncake_store.py:511-526`）。跨节点共享需外层隔离，不能让两个 rank 落到同一叶子目录。 |
| `SGLANG_DISAGGREGATION_ROOM_TTL` / `ORPHAN_ROOM_TTL` / `MAX_PENDING_ROOMS` | `60` / `600` / `4096` | 裸 `os.environ`，未登记 environ.py，不能用 runtime override（`mooncake/conn.py:2902-2909`）；超 4096 在建 room 拒绝新房间并 warning。 |
| `SGLANG_DSV41_ENGRAM_HOST_TABLE_LAYOUT` | `per_rank`（如启用 Engram host table） | 仅当 `SGLANG_ENABLE_DSV41_ENGRAM_HOST_TABLE=1` 需要（默认 False）；v0522 默认 shared 需要一个跨 TP 共享 memfd，要求共享 PID namespace；per_rank 每 rank 匿名映射本 rank 行并 all-reduce，且注释说明它是唯一无需 shmem THP 即可获大页的布局（`environ.py:1652-1661`）。 |

## 基线

未实测基线：本页只记录 v0522 配置约束与代码门控，不作为性能或容量结论。

## 结果

未实测；仅为配置记录。C550 上未运行；`support_status: unknown`。

## 限制

- W4A8/W8A8 DeepGEMM masked 路径要求 `--moe-a2a-backend deepep` + `--deepep-mode low_latency`，非 masked 布局直接 `NotImplementedError`；W8A8 masked 也只支持 SiLU（W4A8 支持 SiLU/SiTU），且依赖 `mctlassEx`。
- W4A8 量化路由要求 `--moe-runner-backend deep_gemm`；默认 auto/非 deep_gemm 会选 TRITON 或普通路径，不启用 masked W4A8 runner。
- C550 的 FP8 attention/KV 在 KernelWiki 中受限且无 C550 主机验证；本配方使用 bfloat16 KV。若要改 FP8，必须先做 C550 正确性运行，不能仅凭 C500 或 v0522 代码开关。
- DSV4.1 在 v0522 拒绝 HiSparse、unified KV、two-batch overlap、PP>1。
- Mooncake 共享 SSD 叶子目录会静默数据损坏（bucket id 进程内生成、重启扫描、`O_CREAT|O_TRUNC`）；room TTL/上限为裸 env；超过 4096 在建 room 会拒绝新房间，decode 端仍需等 bootstrap timeout。
- HiCache page-first + MACA 非默认 HostTensorAllocator 要求 `group_bytes(item_bytes) % 16 == 0`，不对齐在启动期 RuntimeError；DSV4 强制 page_size=256 时实际项目前需以运行时日志确认为准。
- Engram shared 布局要求 TP ranks 共享 PID namespace；不满足时用 per_rank。Host table 默认关闭。
- 本卡未引用 `PD + W4A8 + DSpark` 的专门集成测试记录；未实测，support_status unknown。
- `platforms` 沿用历史范围 c550；C550 硬件为 KernelWiki family-inherited/source-reported，无主机验证；本卡未在 C550 或任何 MACA 主机实测，性能、容量与稳定性未测。
- 示例 checkpoint 参数未核验，以实际 config.json 为准。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。

## 备注

- 自检顺序：确认 `mctlassEx`/mcoplib 可导入 → 确认配置进入 W4A8 deep_gemm masked low_latency 路径 → 确认 P/D peer draft 数一致 → 确认 SSD 路径按 rank 隔离 → 确认 HiCache item 对齐与 Engram 布局。
- 排障指向：[pitfall-int8-kv-not-smaller.md](../runbooks/pitfall-int8-kv-not-smaller.md)、[pitfall-pd-swa-mismatch.md](../runbooks/pitfall-pd-swa-mismatch.md)、[pitfall-mooncake-shared-dir.md](../runbooks/pitfall-mooncake-shared-dir.md)、[pitfall-hicache-group-bytes.md](../runbooks/pitfall-hicache-group-bytes.md)。


## 迁移溯源

- 旧 Wiki `scope`（迁移前）：`branch=cr1`、`model=deepseek-v41-flash`、`hardware=['c550']`、`engine=sglang-maca`；本卡 `scope.branch` 已更新为 `v0522`，旧 cr1 分支记录未在本地 `5e6ce8f9` 核验。
- 旧 Wiki 卡：`recipe-dsv4-w4a8-tp8-pd`（`knowledge/metax/recipes/recipe-dsv4-w4a8-tp8-pd.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-dspark`、`upstream-metax-pd`、`upstream-metax-memory`、`upstream-metax-quant`、`doc-main-guide`
- 旧字段 `type`：`Recipe`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`recipe-dsv4-w4a8-tp8-pd`（`knowledge/metax/recipes/recipe-dsv4-w4a8-tp8-pd.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`recipe`
- 旧字段 `status`：`recommended`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [recipe-dspark-pd](recipe-dspark-pd.md) (`inference/sglang/recipes/recipe-dspark-pd`)
- [recipe-hicache-mooncake](recipe-hicache-mooncake.md) (`inference/sglang/recipes/recipe-hicache-mooncake`)
- [topic-maca-pd-hicache](../guides/pd-hicache.md) (`inference/sglang/guides/pd-hicache`)
- [topic-maca-kv-memory](../guides/kv-memory.md) (`inference/sglang/guides/kv-memory`)
- [topic-maca-quant](../guides/quantization.md) (`inference/sglang/guides/quantization`)
- [pitfall-mcoplib-import](../runbooks/pitfall-mcoplib-import.md) (`inference/sglang/runbooks/pitfall-mcoplib-import`)

### 旧来源

- `upstream-metax-dspark`
- `upstream-metax-pd`
- `upstream-metax-memory`
- `upstream-metax-quant`
- `doc-main-guide`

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
