---
type: Guide
title: 服务与启动：warmup、健康检查、加载器、PP logprob 与参数（v0522）
description: v0522 的 warmup/fake-PD、uvicorn/Granian 健康检查、权重加载线程、benchmark p50 TTFT、PP logprob CPU 元数据、CUDA graph 桶与 MRR/SWA 容量约束、废弃 DP attention 拼写。
tags:
- task.lookup
- topic.model_serving
- topic.deployment
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: warmup
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L2259-L2281
  locator: python/sglang/srt/entrypoints/http_server.py:2259-2281
  role: implementation
- key: warmup2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L2421-L2434
  locator: python/sglang/srt/entrypoints/http_server.py:2421-2434
  role: implementation
- key: decode-fake
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/decode.py#L2444-L2457
  locator: python/sglang/srt/disaggregation/decode.py:2444-2457
  role: implementation
- key: decode-handoff
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/decode.py#L2600-L2609
  locator: python/sglang/srt/disaggregation/decode.py:2600-2609
  role: implementation
- key: env-warmup
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L749
  locator: python/sglang/srt/environ.py:749
  role: reference
- key: health-env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L342
  locator: python/sglang/srt/environ.py:342
  role: reference
- key: http-run
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L2825-L2862
  locator: python/sglang/srt/entrypoints/http_server.py:2825-2862
  role: implementation
- key: fields-serving
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/serving.py#L50-L53
  locator: python/sglang/srt/arg_groups/fields/serving.py:50-53
  role: reference
- key: fields-http2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/serving.py#L115-L118
  locator: python/sglang/srt/arg_groups/fields/serving.py:115-118
  role: reference
- key: load-env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L329
  locator: python/sglang/srt/environ.py:329
  role: reference
- key: load-v2v3
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/deepseek_common/deepseek_weight_loader.py#L266-L268
  locator: python/sglang/srt/models/deepseek_common/deepseek_weight_loader.py:266-268
  role: implementation
- key: load-v4
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/deepseek_v4.py#L5302-L5304
  locator: python/sglang/srt/models/deepseek_v4.py:5302-5304
  role: implementation
- key: bench
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/benchmark/serving.py#L1048-L1054
  locator: python/sglang/benchmark/serving.py:1048-1054
  role: implementation
- key: bench2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/benchmark/serving.py#L1275-L1282
  locator: python/sglang/benchmark/serving.py:1275-1282
  role: implementation
- key: ppmeta
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/utils.py#L288-L297
  locator: python/sglang/srt/managers/utils.py:288-297
  role: implementation
- key: ppmeta2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/utils.py#L348-L354
  locator: python/sglang/srt/managers/utils.py:348-354
  role: implementation
- key: cg-buckets
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/cuda_graph_hook.py#L462-L494
  locator: python/sglang/srt/arg_groups/cuda_graph_hook.py:462-494
  role: implementation
- key: cg-mem
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/memory_hook.py#L170-L188
  locator: python/sglang/srt/arg_groups/memory_hook.py:170-188
  role: implementation
- key: v4-hook
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/deepseek_v4_hook.py#L110-L118
  locator: python/sglang/srt/arg_groups/deepseek_v4_hook.py:110-118
  role: implementation
- key: kv-cap
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/kv_cache_configurator.py#L351-L366
  locator: python/sglang/srt/mem_cache/kv_cache_configurator.py:351-366
  role: implementation
- key: swa-prefix
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/pool_configurator.py#L1353-L1363
  locator: python/sglang/srt/model_executor/pool_configurator.py:1353-1363
  role: implementation
- key: dp-deprec
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/parallel_hook.py#L40-L62
  locator: python/sglang/srt/arg_groups/parallel_hook.py:40-62
  role: implementation
- key: server-args
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/server_args.py#L418-L423
  locator: python/sglang/srt/server_args.py:418-423
  role: reference
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/topics/serving.md
  locator: knowledge/metax/topics/serving.md
  role: reference
aliases:
- topic-maca-serving
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
scope:
  knowledge: mixed
  engine: sglang-maca
  backends:
  - maca
  hardware:
  - c500
  - c550
  - c600u
claims:
- id: v0522-warmup
  kind: code
  section: 机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - warmup
  - warmup2
  - decode-fake
  - decode-handoff
  - env-warmup
  note: MX_ENABLE_WARMUP_OUTPUT 默认 True；PD warmup 固定 temperature=0、max_new_tokens=8、ignore_eos=True、bootstrap_host=2.2.2.2、input_ids=[10,11,12,13]；env 为真时打印 warmup 响应文本。fake-transfer handoff 在 env 真时取采样 output_id[0]，否则用 rid 的 blake2b(person="fake-pd") % vocab_size 合成。
  locator: python/sglang/srt/entrypoints/http_server.py:2259-2281
- id: v0522-server-workers
  kind: code
  section: 机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - health-env
  - http-run
  - fields-serving
  - fields-http2
  note: SGLANG_UVICORN_WORKER_HEALTHCHECK_TIMEOUT 默认 60s，作为 uvicorn timeout_worker_healthcheck；--tokenizer-worker-num 默认 1；--enable-http2 默认 False，开启后多 worker 走 Granian，否则 uvicorn workers=tokenizer_worker_num。
  locator: python/sglang/srt/entrypoints/http_server.py:2825-2862
- id: v0522-loaders-bench-pp
  kind: code
  section: 机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - load-env
  - load-v2v3
  - load-v4
  - bench
  - bench2
  - ppmeta
  - ppmeta2
  note: SGLANG_LOAD_MODEL_WORKERS 默认 4，DeepSeek 公共 loader 与 V4 loader 均在 >0 时作为 ThreadPoolExecutor max_workers，<=0 传 None。benchmark serving metrics 含 p50_ttft_ms（np.percentile(...,50)）与 median_ttft_ms（np.median），控制台与 JSON 都输出。PP 元数据序列化前把嵌套非顶层 tensor 同步移动到 CPU，顶层 tensor 走 PP tensor 传输。
  locator: python/sglang/srt/models/deepseek_v4.py:5302-5304
- id: v0522-pool-graph
  kind: code
  section: 机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - cg-buckets
  - cg-mem
  - v4-hook
  - kv-cap
  - swa-prefix
  - dp-deprec
  - server-args
  note: generate_decode_cuda_graph_batch_sizes 按 max_bs 生成捕获桶（非投机 [1,2,4,8,12]+16..；投机 1..8/10..32），过滤 <=max_bs 并确保包含 max_bs。memory_hook 在 decode max_bs 为默认且超过 --max-running-requests 时下压到 MRR；DSV4 默认 max_running_requests=256。unified memory 下 hybrid SWA token capacity 取 min(allocator.size_full, max_total_tokens)。SWA prefix tails 未显式设置时 4*MRR（disable_radix_cache 时 0）。--enable-dp-attention 旧写法被 handle_deprecated_dp_attention 翻译为 --attn-dp-size N 并复位 dp_size=1、enable_dp_attention=False。
  locator: python/sglang/srt/arg_groups/cuda_graph_hook.py:462-494
---
## 机制

1. **warmup 与 fake-PD**：`MX_ENABLE_WARMUP_OUTPUT` 默认 True。PD warmup 按 DP rank 构造 `/generate` 请求：`temperature=0.0`、`max_new_tokens=8`、`ignore_eos=True`、`bootstrap_host=FAKE_BOOTSTRAP_HOST("2.2.2.2")`、`bootstrap_room=dp_rank`、`input_ids=[10,11,12,13]`；env 为真时记录响应文本（单机 warmup 也记录 `res.text`）。fake-transfer handoff：`_generate_fake_prefill_handoff_output_id` 用 `rid` 的 `blake2b(digest_size=8, person=b"fake-pd") % vocab_size` 生成合成 token；decode 在 env 为真时提交真实采样 `output_id[0]`，否则提交合成 token。
2. **健康检查与 HTTP server**：`SGLANG_UVICORN_WORKER_HEALTHCHECK_TIMEOUT` 默认 60s（`environ.py:342`），传给 uvicorn `timeout_worker_healthcheck`；`--tokenizer-worker-num` 默认 1；`--enable-http2` 默认 False，开启时启动 Granian，否则 uvicorn 以 `workers=tokenizer_worker_num` 运行。
3. **权重加载**：`SGLANG_LOAD_MODEL_WORKERS` 默认 4；DeepSeek 公共 loader（`deepseek_weight_loader.py:266-268`）与 V4 loader（`deepseek_v4.py:5302-5304`）都使用 `max_workers = value if value > 0 else None`。0/负数回退执行器默认并发，不是串行。
4. **benchmark 与 PP logprob**：`benchmark/serving.py` 新增 `p50_ttft_ms`，值等于 `np.percentile(ttft,50)*1000`，与 `median_ttft_ms` 的 `np.median` 数值等价；控制台与 JSON 都输出。PP 输出 logprob 时，`_pp_metadata_to_cpu()` 把嵌套 list/tuple/dict 中的非顶层 tensor 同步 `.cpu()` 后再序列化，顶层 tensor 仍走 PP tensor 传输，避免接收 rank 在反序列化时打开发送 rank 的 CUDA 设备。
5. **启动参数/资源**：`generate_decode_cuda_graph_batch_sizes()` 按 `speculative_algorithm` 选桶序列并过滤 <=max_bs；`memory_hook` 在 decode max_bs 为默认且大于 `--max-running-requests` 时下压到 MRR；DeepSeek-V4 默认 `max_running_requests=256`（`deepseek_v4_hook.py:110-118`）。unified memory 下 `hybrid_swa_token_capacity` 取 `min(allocator.size_full, max_total_tokens)`。SWA prefix tails 默认 4×MRR（禁用 radix cache 时 0）。
6. **DP attention 拼写**：`--enable-dp-attention` 已废弃；`handle_deprecated_dp_attention()` 把 `--dp-size N --enable-dp-attention` 翻译成 `--attn-dp-size N`，把 `dp_size` 复位为 1 并将 `enable_dp_attention` 声明为 False；`server_args.py:418-423` 给出 deprecation 提示。

## 开关与默认值

| 开关 | 默认 | 位置（v0522） |
|---|---|---|
| `MX_ENABLE_WARMUP_OUTPUT` | True | `environ.py:749` |
| `SGLANG_UVICORN_WORKER_HEALTHCHECK_TIMEOUT` | 60 | `environ.py:342` |
| `SGLANG_LOAD_MODEL_WORKERS` | 4 | `environ.py:329` |
| `--tokenizer-worker-num` | 1 | `fields/serving.py:50-53` |
| `--enable-http2` | False | `fields/serving.py:115-118` |
| `--max-running-requests` | DSV4 为 256 | `deepseek_v4_hook.py:110-118` |
| `--swa-prefix-tails` | 未设为 4×MRR | `pool_configurator.py:1353-1363` |
| `--cuda-graph-max-bs-decode` | 按显存/模型推导，受 MRR 下压 | `memory_hook.py:170-188` |
| `--max-total-tokens` | None | `kv_cache_configurator.py:351-366` |

## 限制与坑

- warmup 默认开：日志会包含 warmup 响应文本；fake-transfer 首 token 语义也从合成值变为真实采样值，两者共用同一 env，无法单独关闭。
- 健康检查 60s 只作用于 uvicorn supervisor（多 worker）；单 worker 无 supervisor 不受影响；HTTP/2+Granian 下该 env 不生效。
- `SGLANG_LOAD_MODEL_WORKERS=0` 不是串行；每个 rank 各建线程池。
- PP logprob 的 CPU 拷贝只针对嵌套 metadata；不改变顶层 tensor 的 PP 传输。
- `--mem-fraction-static` 不是硬上限：unified memory 下容量取 min(size_full, max_total_tokens)。
- 旧写法 `--enable-dp-attention` 虽可启动，但新部署应直接用 `--attn-dp-size`。
- 未实测服务吞吐/延迟。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 迁移溯源

- 旧 Wiki 卡：`serving`（`knowledge/metax/topics/serving.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-server`、`upstream-metax-build`、`upstream-metax-misc`、`src-metax-docs`、`doc-main-guide`
- 旧字段 `type`：`Guide`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`topic-maca-serving`（`knowledge/metax/topics/serving.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`topic`
- 旧字段 `verified_at`：`2026-11-26`
- 旧字段 `confidence`：`verified`

### 相关卡

- [topic-maca-overview](overview.md) (`inference/sglang/guides/overview`)
- [topic-maca-deploy-checklist](deploy-checklist.md) (`inference/sglang/guides/deploy-checklist`)
- [topic-maca-pd-hicache](pd-hicache.md) (`inference/sglang/guides/pd-hicache`)
- [pitfall-warmup-output-change](../runbooks/pitfall-warmup-output-change.md) (`inference/sglang/runbooks/pitfall-warmup-output-change`)

### 旧来源

- `upstream-metax-server`
- `upstream-metax-build`
- `upstream-metax-misc`
- `src-metax-docs`
- `doc-main-guide`

### 旧 Wiki 结构化字段

```yaml
scope:
  knowledge: mixed
  engine: sglang-maca
  backends:
  - maca
  hardware:
  - c500
  - c550
  - c600u
confidence: verified
evidence_level: source_verified
verified_at: '2026-11-26'
```

## 配套查阅（草稿）

- 当你要在 MetaX/MACA 上启动或验证 SGLang 量化测试 serve（W8A8 硬闸、`--tp-size` 优先、TP 非单调、`mx-smi` 选卡、双可见性变量、300s/1800s 与容器 OOM 归因）时，查阅配套卡 [MACA 服务就绪与健康检查](../../../metax/maca/guides/maca-serving-readiness-and-health.md)。
- 当你需要通用探针端点、双探活裁决或超时契约，或需要核对启动计划、`ServiceSpec`/`config_digest` 绑定与 argv 重建时，分别查阅配套卡 [服务就绪判定与健康检查](../../shared/guides/serving-readiness-and-health.md) 与 [启动规划与配置绑定](../../shared/guides/service-config-binding-and-launch-contract.md)。
