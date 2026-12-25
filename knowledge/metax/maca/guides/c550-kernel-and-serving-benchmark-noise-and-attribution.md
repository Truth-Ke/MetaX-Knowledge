---
type: Guide
title: 'C550 Kernel 与服务基准的噪声、计时边界与归因口径：host 地板、NUMA/采样窗、profiler 405 与 AIPerf cancelled'
description: 'C550 上内核微基准与 SGLang/vLLM 服务基准的测量卫生与归因方法：tiny-kernel ~50us host 地板与 eager/CUDA-Graph 计时差、fork CUDA 报错与 spawn 导入成本、NUMA/target-sample-us 偏置、gpu_user_annotation trace 匹配、stop_profile 405 与 22–78s 阻塞、AIPerf cancelled token 口径差与 server-normalized 公式、2.1ms/step 端到端上限、Triton 二进制缓存与冷捕获、idle gate 噪声；status draft，C550 实测来自内部经验日志。'
tags:
- task.lookup
- task.validation
- task.optimization
- task.debugging
- topic.performance
- topic.debugging
- topic.tooling
- topic.runtime
- topic.graph_execution
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
local_only: true
platforms:
- c550
vendor: metax
hardware_binding: vendor_specific
aliases:
- c550-kernel-host-floor-50us
- c550-benchmark-noise-attribution
- c550-numa-target-sample-us
- maca-profiler-stop-405
- aiperf-cancelled-token-gap
- c550-eager-vs-cuda-graph-timing
- c550-serving-step-saving-ceiling
- c550-triton-binary-cache-hygiene
sources:
- key: exp01-epilogue
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/01_vllm_moe_sum_shared_epilogue.md#L13-L21
  locator: 01_vllm_moe_sum_shared_epilogue.md
  role: evidence
- key: exp02-gate
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/02_vllm_shared_expert_gate_fusion.md#L11-L19
  locator: 02_vllm_shared_expert_gate_fusion.md
  role: evidence
- key: exp03-p90
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/03_extend_attention_long_p90.md#L16-L16
  locator: 03_extend_attention_long_p90.md
  role: evidence
- key: exp04-splitkv
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/04_verify_splitkv.md#L19-L19
  locator: 04_verify_splitkv.md
  role: evidence
- key: exp05-long
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/05_extend_attention_long_prefix.md#L14-L14
  locator: 05_extend_attention_long_prefix.md
  role: evidence
- key: exp07-weka
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/07_extend_attn_weka_long.md#L13-L13
  locator: 07_extend_attn_weka_long.md
  role: evidence
- key: exp08-mega
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/08_moe_mega_large_t.md#L15-L15
  locator: 08_moe_mega_large_t.md
  role: evidence
- key: exp09-decode
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/09_decode_metadata_fastpath.md#L13-L18
  locator: 09_decode_metadata_fastpath.md
  role: evidence
- key: exp10-gdn
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/10_gdn_prefill_compact_grid.md#L14-L16
  locator: 10_gdn_prefill_compact_grid.md
  role: evidence
- key: exp10-noise
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/10_gdn_prefill_compact_grid.md#L22-L22
  locator: 10_gdn_prefill_compact_grid.md
  role: evidence
- key: exp-summary-noise
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/SUMMARY.md#L40-L42
  locator: SUMMARY.md
  role: reference
- key: exp-summary-gap8
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/SUMMARY.md#L89-L89
  locator: SUMMARY.md
  role: reference
- key: exp-summary-cases
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/SUMMARY.md#L107-L115
  locator: SUMMARY.md
  role: reference
- key: sg-http-profile
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/entrypoints/http_server.py#L1187-L1205
  locator: python/sglang/srt/entrypoints/http_server.py
  role: implementation
- key: sg-profiler-start
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/managers/scheduler_components/profiler_manager.py#L117-L132
  locator: python/sglang/srt/managers/scheduler_components/profiler_manager.py
  role: implementation
- key: sg-profiler-torch
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/managers/scheduler_components/profiler_manager.py#L230-L275
  locator: python/sglang/srt/managers/scheduler_components/profiler_manager.py
  role: implementation
- key: sg-profiler-stop
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/managers/scheduler_components/profiler_manager.py#L318-L368
  locator: python/sglang/srt/managers/scheduler_components/profiler_manager.py
  role: implementation
- key: sg-env-profiler
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/environ.py#L451-L466
  locator: python/sglang/srt/environ.py
  role: reference
- key: sg-env-triton
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/environ.py#L1251-L1253
  locator: python/sglang/srt/environ.py
  role: reference
- key: sg-triton-watch
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/utils/triton_load_watch.py#L1-L30
  locator: python/sglang/srt/utils/triton_load_watch.py
  role: implementation
- key: sg-triton-watch-impl
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/utils/triton_load_watch.py#L80-L121
  locator: python/sglang/srt/utils/triton_load_watch.py
  role: implementation
claims:
- id: host-floor-graph-timing
  kind: experiment
  section: Tiny-Kernel Host 地板与 Eager/CUDA-Graph 计时差
  scope:
    platforms:
    - c550
  evidence:
  - exp10-gdn
  - exp02-gate
  - exp09-decode
  - exp01-epilogue
  - exp-summary-noise
  locator: 10_gdn_prefill_compact_grid.md
  note: '内部 C550：tiny GDN base 50.39us/cand 51.35us（~50us Python host 主导）；AB1 pure_p1024 wall 1.1096x；graph-replay 纯 kernel 1.000（65.5→65.6us），mixed_p1024_d15 2.1759x 含 host。Eager M=52 wall 1.4008/event 1.3480 vs CUDA graph 10.89→3.86us（2.82x），M=2440 31.16→24.20、M=7616 76.91→68.04us。Triton binder 21–33us/call；标准 JIT wall 0.816x/event 0.793x（dispatch ~32.5us vs baseline ~26.7us），缓存 CompiledKernel.run 后 1.1827x/1.1589x。'
- id: subprocess-numa-sampling
  kind: experiment
  section: 子进程隔离与 NUMA/采样窗：fork 报错、spawn 导入成本与 wall/event 偏置
  scope:
    platforms:
    - c550
  evidence:
  - exp07-weka
  - exp08-mega
  - exp09-decode
  - exp04-splitkv
  - exp-summary-noise
  locator: 08_moe_mega_large_t.md
  note: '内部 C550：fork/forkserver 在 CUDA 初始化后预加载 adapter 报 RuntimeError: Cannot re-initialize CUDA in forked subprocess；spawn 每行 import torch 17.6–18.536s，单行隔离 57.5s vs 非隔离 30.7s，2 行 isolated 86.6s，73 行 formal ~35min/run。默认 target-sample-us=1000+未绑 NUMA 同码 front_prefill_t16384 wall 0.9718 vs event 1.0029；numactl 绑 node0 + target-sample-us 100000 后 probe 0.9966/0.9994。'
- id: profiler-trace-attribution
  kind: code
  section: Profiler 控制与 trace 归因：gpu_user_annotation 匹配、405 与 stop 后 22–78s 阻塞
  scope:
    platforms:
    - c550
  evidence:
  - exp01-epilogue
  - exp02-gate
  - sg-http-profile
  - sg-profiler-start
  - sg-profiler-torch
  - sg-profiler-stop
  - sg-env-profiler
  locator: python/sglang/srt/entrypoints/http_server.py
  note: '内部 C550：01 add kernel 在 gdnout 混合 trace 4.403ms vs matched MTP trace 2.660ms，moe_sum 7.660 vs 7.982ms，仅按 gpu_user_annotation 排除 draft/mixed 才得 q7616 1.25x（8.226 vs 10.320ms）；02 prompt 期望 43 calls/step，实测 pure-decode 120→40 calls（median 490.7→141.9us），整段 n=5156/sum60.78ms，launch 155,343→144,029；stop_profile 出现 HTTP 405 与 stop/export 22–78s 阻塞、collection.cpp:664 Warning 被误判 kernel bug。公开 sglang GET/POST /start_profile、/stop_profile，stop 响应 "Stop profiling. This will take some time."，torch_profiler.stop+export_chrome_trace+barrier；env SGLANG_PROFILE_WITH_STACK/RECORD_SHAPES=True、PROFILE_V2=False、TORCH_PROFILER_DIR=/tmp。'
- id: aiperf-cancelled-gap
  kind: experiment
  section: AIPerf 吞吐归因：cancelled token 口径差与 server-normalized 公式
  scope:
    platforms:
    - c550
  evidence:
  - exp02-gate
  - exp01-epilogue
  - exp-summary-gap8
  - exp-summary-cases
  locator: 02_vllm_shared_expert_gate_fusion.md
  note: '内部 C550：clean C13 190 completed+3 cancelled at grace timeout、0 errors、329.944s；server delta gen 176,753 = warmup 5,774 + profiling 170,979 → 170,979/329.944 = 518.21 tok/s；AIPerf completed 164,807/329.944 = 499.50 tok/s，差 6,172 tokens 来自 3 个 cancelled 已生成未入 completed；siluact 191/0 → 518.51 AIPerf / 518.52 server；--no-fixed-schedule 使完成集不同（190/3 vs 191/0），good 138/190=0.7263、goodput 0.4182、TTFT p95 3201.8ms、ITL p95 39.95ms，不能归因 gate kernel。'
- id: serving-ceiling-cache-hygiene
  kind: experiment
  section: 单步节省到端到端上限、Triton 二进制缓存与空闲门禁噪声
  scope:
    platforms:
    - c550
  evidence:
  - exp01-epilogue
  - exp02-gate
  - exp03-p90
  - exp04-splitkv
  - exp05-long
  - exp08-mega
  - exp10-gdn
  - exp-summary-noise
  - sg-triton-watch
  - sg-triton-watch-impl
  - sg-env-triton
  locator: SUMMARY.md
  note: '内部 C550：q7616 trace 省 ~2.1ms/step（8.226 vs 10.320ms；target span ~650ms）→理论吞吐上限 0.3–0.5%；C13 arms 531.52/544.16/539.94/533.11/528.30、completed 190–195、跨容器，单次 noisy run 无法归因 1–2% 差异。空闲门禁误杀：10 AA 94/94 后 utilization 36.0% > 5.0% 致 SystemExit/无 summary/set -e 阻断 AB1/AB2，重跑 58m25s；08 64/64 后 utilization 21.0% > 5.0%，10×2s 重试改 hash、重跑 35–40min；03 A/A [0.9402,1.1056]、AB spread 5.96%、48 floor problems；04 jitter 0.9118 vs paired median 1.018；05 AB2 5 次重试 tiny 0.94–0.98 >3h。Triton 缓存：smoke 仅清 host cache 时 triton_binary_cold=false；加 _V2_WARMED_KEYS+is_current_stream_capturing() 后冷捕获 raise RuntimeError；公开 triton_load_watch.py 在 mark_serving_started 后对 >=1s 编译或 <1GiB 空闲设备加载告警，SGLANG_CRASH_ON_TRITON_LOAD_AFTER_READY=1 可改为抛错。'
---

# C550 Kernel 与服务基准的噪声、计时边界与归因口径

## 适用边界与核心结论

本卡只讨论 **C550 上 GPU kernel 微基准与 serving 基准的测量机制和归因口径**：host 派发地板、eager vs CUDA Graph 计时、子进程与 NUMA/采样窗、profiler/trace 匹配、AIPerf 取消口径、单步节省到端到端上限、Triton 二进制缓存与空闲门禁噪声。任务编排账本、状态机 schema、任务卡模板与审批/消息流程不在本卡范围（也不应进入 MetaX-Knowledge 技术卡）。相关卡：[c550-decode-metadata-kv-indices-and-frozen-graph](../../../kernel/shared/optimizations/c550-decode-metadata-kv-indices-and-frozen-graph.md)、[c550-gdn-prefill-fused-preproc-and-compact-grid](../../../kernel/shared/operators/c550-gdn-prefill-fused-preproc-and-compact-grid.md)、[vllm-metax-moe-epilogue-and-shared-expert-gate-fusion](../../../inference/vllm/guides/vllm-metax-moe-epilogue-and-shared-expert-gate-fusion.md)。

- **tiny kernel 的 wall 首先量到的是 host，不是 GPU**：C550 上 Triton binder/ATen 派发约 21–33µs/call；tiny GDN base 50.39µs/cand 51.35µs 中 ~50µs 是 Python host。必须同时报 **eager wall、eager event、CUDA Graph / cached-launcher wall、graph-replay 纯 kernel**；否则会把 2.82x 的图内收益记成 1.40x，或把 1.000 的纯 kernel 误当 1.11x wall 的提速。
- **NUMA 与采样窗会制造 wall/event 方向相反的假回归**：默认 `target-sample-us=1000` + 未绑 NUMA 时同码 `front_prefill_t16384` wall 0.9718 vs event 1.0029；`numactl --cpunodebind=0 --membind=0` + `--target-sample-us 100000` 后 probe 0.9966/0.9994。C550 容器上常见的等价写法是 `numactl --cpunodebind=2 --membind=2,0`（按本机 GPU 拓扑替换 node）。
- **fork 后 CUDA 不可重初始化**：`fork`/`forkserver` 预加载过 CUDA 的 adapter 会报 `RuntimeError: Cannot re-initialize CUDA in forked subprocess`；`spawn` 可用但每行付 17.6–18.536s 的 `import torch`，单行隔离 57.5s vs 非隔离 30.7s，73 行 formal ~35min/run——先 35s screen 再 formal。
- **trace 必须按 `gpu_user_annotation` 分 phase 核对**：混合 batch 与 pure decode 中同一 add kernel 可差 4.403 vs 2.660ms；prompt 期望 43 calls/step（40 target + 3 draft），实际 pure-decode 是 120→40 calls，整段 trace 却是 n=5156/sum60.78ms。Profiler 的 `stop_profile` 可能报 `HTTP 405`，且 stop/export 可阻塞 22–78s 并打印 `collection.cpp:664 Warning`，这不是 kernel 回归。
- **AIPerf 与 server 口径差 3.7%**：clean C13 190 completed + 3 cancelled，server-normalized 518.21 tok/s vs AIPerf completed 499.50 tok/s，差 6,172 tokens 来自 3 个 cancelled 请求已生成但未计 completed；siluact 191/0 为 518.51/518.52。看 AIPerf 像回退、看 server 持平。
- **2.1ms/step 的 kernel 节省只对应 0.3–0.5% 吞吐上限**：q7616 trace 8.226→10.320ms 的节省相对 ~650ms target span 仅约 2.1ms/step；C13 各臂 190–195 completed、跨容器、`--no-fixed-schedule`，单次 noisy run 无法归因 1–2% 差异，必须 paired same-host repeats。
- 所有 C550 数字来自受限内部经验材料（`local_only`、`verify.unverified`），未由本知识仓独立重跑；公开 `sglang@1c1ca8ba` 锚点仅交叉核对 API/env/机制语义。

## Tiny-Kernel Host 地板与 Eager/CUDA-Graph 计时差

```text
eager wall  = Python/ATen 派发 (~21-33us) + kernel launch + GPU 执行 + 同步/计时噪声
eager event = 文档化 timer event 环绕 kernel，但仍含 host 入队/串行空洞
CUDA Graph  = capture 后 replay：host 只付一次 graph launch；M=52 时 10.89 -> 3.86us (2.82x)
graph-replay pure kernel = 只测设备执行：tiny GDN 65.5 -> 65.6us (1.000x)
```

| 观测 | eager wall | eager event | CUDA Graph / cached launcher | 结论 |
|---|---:|---:|---|---|
| tiny GDN（T=1024） | base 50.39µs / cand 51.35µs | — | graph-replay 65.5→65.6µs（1.000x） | ~50µs host 主导；pure_p1024 wall 1.1096x 不可归因 kernel |
| mixed_p1024_d15 | wall 2.1759x | — | — | 含 host；需 graph-replay 对照 |
| 三 kernel 融合（M=52） | 1.4008x | 1.3480x | 10.89→3.86µs（2.82x） | eager ABI 把 2.8x 写成 1.4x |
| 同融合 M=2440 | — | — | 31.16→24.20µs | — |
| 同融合 M=7616 | — | — | 76.91→68.04µs | — |
| moe_sum+add 候选（标准 JIT） | 0.816x | 0.793x | cached `CompiledKernel.run` 1.1827x / 1.1589x | JIT dispatch ~32.5µs vs baseline ~26.7µs；缓存后恢复 |

- **Triton binder 成本**：C550 Triton JIT 入队 21–33µs/call；baseline split 入队 25.3µs vs 零 constexpr 固定内核 20.97µs；候选设备 4.17µs 而 wall ~27.9µs；chain wall 只有 1.11–1.13x（设备省 40.4µs/step@bs15、86.8µs/step@long B1 被共享 `torch.cumsum` 与 binder 稀释）。用零 constexpr 固定内核、slice 跳过、warm memo、`CompiledKernel.run` 当前 stream 缓存后 wall 才到 1.60/1.94x。
- **小 M/小 T 的行级噪声**：10 的 A/A `fb_row_major`（非生产 fallback、两侧同 baseline）0.9463、`pure1024` max 1.0707；03 的 A/A wall `[0.9402,1.1056]`、AB spread 5.96%、48 floor problems（`covered_floor=0.995`，227 行/33 violations），未改路径也破 floor；04 的 jitter 将 `short_cap_bs10_p0` 打到 0.9118（paired median 1.018、A/A 1.001、AB2 1.052）仍按 floor 0.98 保留 attempt 并重跑 AB1 ~30min；05 的 AB2 retry #1–5 多次被 20µs tiny 行 0.94–0.98 否决（`prefill_seq128_bf16` 0.9504/0.9464、`edge_seq64_pref1` 0.9659/0.9756 等，load 27–44 / inner64 / 21–31µs 尖峰），#6 才干净（最低 hard 0.9842/0.9854），arm ~38min×5 >3h。
- **操作结论**：tiny 行先做离散度/重复测量与早停；报告必须区分 production 与 edge 行（09 的非 production `kv_edge_req_pool_padded` 0.9781 被初版误报 PARTIAL，实际 production 最小 1.0197x）；fallback 行因分配 tmp 仅 0.60–0.64x 且被 gate 排除——fallback parity 与 timed path 分开报告，timed call 内不得分配。
- **命令骨架**（按实际入口替换）：
  ```bash
  # 先 screen 再 formal；tiny 行挂 graph-replay 与 cached-launcher 对照
  python3 bench/run.py --workloads workloads_screen.json --trials 3 --warmup 5
  python3 bench/run.py --workloads workloads_formal.json --trials 7 --warmup 10 \
      --target-sample-us 100000 --graph-replay-rows <tiny_rows>
  ```

## 子进程隔离与 NUMA/采样窗：fork 报错、spawn 导入成本与 wall/event 偏置

| 方式 | 现象/成本 | 根因 | 做法 |
|---|---|---|---|
| `fork` / `forkserver` 预加载 adapter | `RuntimeError: Cannot re-initialize CUDA in forked subprocess`（07 轨迹 638 同类；08 预加载 adapter 同错） | CUDA 在父进程初始化后不可在子进程重初始化；adapter import 访问 `triton.runtime.driver.active` | 只预加载 `["torch","triton"]`，**不要**预加载会在 import 时初始化 CUDA 的 adapter/deployed 模块；失败则回退 `spawn` |
| `spawn` 隔离 | 每行 `import torch` 17.6–18.536s；单行 57.5s vs 非隔离 30.7s；2 行 isolated 86.6s；73 行 formal ~35min/run（三轮 ~104min）；09 AA 末 host load1=42.53 | 每行重付 import/teardown/编译 | 先 35s screen 筛掉差候选；正式跑前评估 `--no-isolated` 例外或持久 worker；总写 summary、arm 失败继续/`--resume` |
| 默认采样窗 + 未绑 NUMA | 同码 `front_prefill_t16384` wall **0.9718** vs event **1.0029**（方向相反） | `target-sample-us=1000` 采样窗短 + 跨 NUMA 访存/调度抖动；wall 对 host 噪声更敏感 | `numactl --cpunodebind=0 --membind=0` + `--target-sample-us 100000` 后 probe 0.9966/0.9994（spread ~0.8%）；04 容器用 `numactl --cpunodebind=2 --membind=2,0`（GPU3） |
| 空闲门禁瞬态 | 10 AA 94/94 PASSED 后 `GPU 3 not idle at end: utilization 36.0% > 5.0%` → benchmark `SystemExit`、无 summary、rc=1、`set -e` 阻断 AB1/AB2，重跑 58m25s；08 首轮 AB1 64/64 后 `GPU 0 not idle at end: utilization 21.0% > 5.0%`、summary 未写、加 10×2s 重试且 hash `bb87b0d8→1ad0a489`、两轮作废 35–40min；07 自身 GPU 占用被 `assert_idle` 判忙 `idle_end:false`；03 正确性末 `GPU 2 not idle ... memory 2099.0 MiB > 2048.0 MiB`（cache 未释放） | `mx-smi` 瞬时窗口 + 无 settle/retry；自身进程/缓存未退；失败不写 summary | 终检 settle + `10×2s` 重试；退出前 `gc/empty_cache` 并确认自有进程归零；总写 summary；arm 失败不阻断其余 arm；auto `assert_idle` 排除自有 PID/占用 |

- **NUMA 验证记录**：08 在 23:29–23:44 首轮 AB1 64/64 PASSED 后 idle gate 杀；默认进程 AB2 被 kill（同 GPU2 有另一 benchmark 进程）；改 `numactl` node0 + `--target-sample-us 100000` 后 probe 0.9966/0.9994。这说明 **wall/event 背离先查绑定与采样窗**，不要先怀疑 kernel。
- **共享宿主噪声**：10 初始 GPU0/1 各 61GB 占用、运行期 GPU0/1/2 有他任务、host load1=21.74/256 核、残留 core 文件 19.2GB/20.3GB；这些会污染 tiny wall/A/A 离群。09 73 行 formal 每轮 ~35min、AA min 0.9784/max 1.0291；05 改 gate 归属即改 hash 并触发全量重跑——计时前先冻结代码与运行环境（host cache/进程/绑定）。
- **命令示例**：
  ```bash
  # 共享 C550 容器上按 GPU 所在 NUMA 绑定（node 号按本机拓扑确认）
  numactl --cpunodebind=0 --membind=0 -- \
    python3 bench/run.py --workloads workloads_formal.json \
      --target-sample-us 100000 --trials 7 --warmup 10
  ```

## Profiler 控制与 trace 归因：gpu_user_annotation 匹配、405 与 stop 后 22–78s 阻塞

**公开 SGLang 控制面（`sglang@1c1ca8ba`）**：

- `http_server.py:1187-1205`：`/start_profile` 与 `/stop_profile` 都是 `GET`/`POST` 路由（`methods=["GET","POST"]`），`stop_profile` 返回 `"Stop profiling. This will take some time.\n"`——stop 本就是阻塞/慢操作。
- `profiler_manager.py:117-132`：已在进行时返回 `"Profiling is already in progress. Call /stop_profile first."`；`230-275` 创建 `torch.profiler.profile(activities=..., with_stack=..., record_shapes=...)` 并 `start()`；`318-368` `stop()` → `export_chrome_trace(...-TP-<rank>-<stage>.trace.json.gz)` → `torch.distributed.barrier(...)`。
- `environ.py:451-466`：`SGLANG_PROFILE_WITH_STACK=True`、`SGLANG_PROFILE_RECORD_SHAPES=True`、`SGLANG_PROFILE_V2=False`、`SGLANG_PROFILE_BY_STAGE_DECODE_MIN_BS=0`、`SGLANG_ENABLE_NVTX_SCHEDULER/OPERATIONS=False`、`SGLANG_TORCH_PROFILER_DIR="/tmp"`。
- **注意**：公开路由同时接受 GET/POST；内部观测到的 `stop_profile err HTTP Error 405: Method Not Allowed TRACE_DONE` 可能来自客户端调用了错误的 URL/method（或 vLLM 侧不同 endpoint）。先核对实际 URL、method 与文件是否已写出，不要按 405 断定服务故障。

**内部 C550 trace 坑（01/02）**：

| 陷阱 | 观测 | 根因 | 正确做法 |
|---|---|---|---|
| 混合 batch 与 pure decode 混算 | 01 baseline add kernel 在 gdnout trace 4.403ms（q7616）vs matched MTP trace 2.660ms；moe_sum 7.660 vs 7.982ms | draft/mixed 批与 pure decode 的 kernel 时长/call 数不同 | 按 `gpu_user_annotation` 匹配 target decode 范围；排除 draft/mixed 后才得 q7616 8.226 vs 10.320ms（1.25x） |
| prompt 期望 calls 与实测不同 | 02 prompt 以 43 calls/step（40 target + 3 draft）要求 trace；实际 pure-decode 120→40 calls（median 490.7→141.9µs），整段 trace n=5156/sum60.78ms | 整段 trace 含 prefill/非 decode/非 gate 调用；`b16gemvt` 仍残留 ~18 个非-gate 调用 | 分 phase 报 calls/median/sum/总 launch（155,343→144,029，-11,314）；annotation 内计数与整段计数分开写 |
| Inductor add fusion 命名 | add 常被融合为 `triton_poi_fused_add_all_reduce_0/1`（或随 capture 变名的 fused add） | 按字面 "add" 匹配会漏或混入其他 shape | 用 annotation 内 kernel 名清单+同一 workload/同一 capture 形态比较；记录 calls/总时/median |
| stop_profile 405 与阻塞 | 脚本打印 `HTTP Error 405: Method Not Allowed TRACE_DONE`，文件可能已写出；stop/export 阻塞 22–78s，并出现 `collection.cpp:664 Warning`（先 `moe_sum_vec_kernel` 后 `FusedAddRMSNormKernelOpt`） | stop 触发的 stop+export+barrier 阻塞；并发 benchmark/启动时 Warning 被误读成 ops 回归 | 等待服务稳定/文件落盘（size/mtime）；用正确 method（GET 或 POST）并确认 200；不要在 stop 后立即跑判定；把 Warning 与 kernel 回归分开 |
| profiler 与正式 benchmark 并发 | 49525 在跑 benchmark/启动时两次 stop 后短时无进展 | 资源竞争与 profiler 自身的导出停顿 | 先停 profiler/导出完成再启动正式 bench；记录 trace 的稳定窗口与环境 |

- **trace 证据模板**：每个对比同时给出 `annotation`、`n_calls`、`sum_ms`、`median_us`、`total_launches`、`baseline→candidate` 的变化；仅当 kernel 替换（moe_sum/add 归零）与同 phase 计数同时成立才宣称 kernel-level 证明。02 的集成证据即：`metax_shared_gate_fused` 替换三 kernel、sigmoid/broadcast 归零、b16gemvt 消除、pure-decode 490.7→141.9µs、launch -11,314；但 E2E 仍只是单次 run。

## AIPerf 吞吐归因：cancelled token 口径差与 server-normalized 公式

```text
server /metrics delta:  gen_total = warmup_gen + profiling_gen
server-normalized rate = (gen_total - warmup_gen) / duration_s
AIPerf completed rate  = completed_tokens / duration_s
token gap              = profiling_gen - completed_tokens  (cancelled/未完成请求已生成部分)
```

| clean C13（02，300s AIPerf，fresh cache） | 数值 | 推导 |
|---|---:|---|
| completed / cancelled / errors | 190 / 3 at grace timeout / 0 | cancelled 请求已生成但未入 completed |
| duration | 329.944s | 301.504s 301s AIPerf |
| server gen delta | 176,753 = 5,774 warmup + 170,979 profiling | 5,774 为 warmup |
| server-normalized | **518.21 tok/s** | 170,979 / 329.944 |
| AIPerf completed | **499.50 tok/s** | 164,807 / 329.944 |
| 口径差 | **6,172 tokens（3.7%）** | 170,979 − 164,807 = 6,172 |
| siluact 对照（191 completed / 0 cancelled） | 518.51 AIPerf / 518.52 server | 无 cancelled 时两口径一致 |

- **误判场景**：只看 AIPerf completed 会把 499.50 当成相对 518.5 的回退；只看 server 则是持平。正确做法是同时报 `sent/completed/cancelled/error`、warmup、server delta、duration、两种 rate 与差值 tokens；cancelled 在 grace timeout 下的计入规则必须写明。
- **`--no-fixed-schedule` 的完成集漂移**：sgate clean 190 completed+3 cancelled vs siluact 191 completed+0；good 138/190=0.7263、goodput 0.4182、TTFT p50/p95/p99 877.2/3201.8/6177.5ms、ITL avg/p95 23.49/39.95ms（siluact good 135/191=0.7068、goodput 0.411、TTFT p95 7135.5ms、ITL p95 38.79ms）。完成集/OSL/ISL 不同，TTFT 分布受调度影响；goodput 改善不能归因 gate kernel。
- **fixed-schedule 与 paired repeats**：单次 clean run 只足以证明 kernel 替换（-11,314 launches、pure-decode 490.7→141.9µs、-348.8µs/decode step）；要宣称 E2E 提升/回退或归因 goodput/TTFT/ITL，必须 paired same-host A/B repeats（固定 schedule 或同 workload 配对），并预先给出最小可检测效应。
- **报告字段建议**（模板）：
  ```text
  arm, server, flags, schedule(fixed|no_fixed), repeats,
  sent, completed, cancelled, errors, duration_s,
  warmup_gen, server_gen_delta, profiling_gen,
  server_normalized_tok_s, aiperf_completed_tok_s, token_gap,
  good, goodput, ttft_p50/p95/p99_ms, itl_avg/p95_ms, isl_avg, osl_stats
  ```

## 单步节省到端到端上限、Triton 二进制缓存与空闲门禁噪声

- **单步节省上限**：01 的 q7616 trace 中 add/moe_sum 融合把 10.320ms 降到 8.226ms（省 ~2.1ms/step），但 target span ~650ms/step，理论吞吐上限只有 **0.3–0.5%**。C13 单 arm 结果：baseline 531.52、MTP-only 544.16、MTP+MoE r1 539.94 / r2 533.11、MoE-only 528.30，completed 190/195/194/193/192，且后两者跨容器；据此判“无一致 E2E 收益”本身欠功率，不能区分“证据不足”和“确认无提升”。02 的 shared gate 集成 trace 改善明确（pure-decode 490.7→141.9µs、-11,314 launches、-348.8µs/decode step），但单次 C13 server-normalized 518.21 vs siluact 518.52 仍在噪声内。
- **判据**：先由 trace 算 `step_saving / target_step_span` 得到吞吐上限；若上限 < 1–2%，单次 noisy serving run 不得用于归因；要 paired repeats（同 host、同 flags、同 schedule，至少 2 轮）并报告方差与 MDE。数学上：`theoretical_rate_gain ≈ saving_ms / (span_ms - saving_ms)`；2.1ms / 648ms ≈ 0.32%，与 0.3–0.5% 一致。
- **Triton 二进制缓存与冷 CUDA Graph 捕获**：
  - 05 的 smoke **只清了 host cache**（`triton_binary_cold=false`），旧候选在空 `TRITON_CACHE_DIR` 冷进程下 cold capture 仍成功；加 `_V2_WARMED_KEYS` + `is_current_stream_capturing()` 后主动 `raise RuntimeError("cold CUDA Graph capture rejected...")`。复现冷启动必须用**空 host cache + 新进程**，并断言 `triton_binary_cold=true`；正式运行前 prewarm 全部 key（warm capture/replay、零分配）。
  - 公开 `triton_load_watch.py:1-30` 说明：Triton 在首次 launch 时经 `CompiledKernel._init_handles -> cuModuleLoadData` 把 cubin 载入设备，需在 torch caching allocator 之外的空闲显存；服务早期高水位后，服务中新特化（如新 draft 长度、罕见 batch bucket）可能在 `cuModuleLoadData` 处 OOM。`mark_serving_started()` 之后，`80-125` 在编译耗时 ≥1s 或设备加载时空闲显存 <1GiB 告警；`SGLANG_CRASH_ON_TRITON_LOAD_AFTER_READY=1` 改为抛错（CI 断言全量 warmup 覆盖）。
  - 公开 env 默认（`environ.py:1251-1253`）：`SGLANG_CRASH_ON_TRITON_LOAD_AFTER_READY=False`、`SGLANG_TRITON_SLOW_COMPILE_THRESHOLD_SECS=1.0`、`SGLANG_TRITON_LOAD_WARNING_THRESHOLD_GB=1.0`。服务端冷编译尖峰与 CI 冷捕获假阳性是同一类问题：**预热覆盖 + 冷启动断言 + 服务期 late-load 监控**三件套。
- **空闲门禁与噪声预算**：10 的 AA 94/94 后 `utilization 36.0% > 5.0%` 让 benchmark `SystemExit`、丢 summary、`set -e` 阻断 AB1/AB2，重跑 58m25s；08 的 64/64 后 `utilization 21.0% > 5.0%` 加 10×2s 重试且 hash 变化重跑 35–40min；07 自身占用被判 `idle_end:false`。工程化做法：终检 settle/retry、总写 summary、arm 失败继续/`--resume`、退出前清进程/缓存并检查 `mx-smi --show-process`、正式前清理残留 core 文件并检查 host load。
- **成本预算**：09 的 73 行 formal 每轮 ~35min（AA/AB1/AB2 总计 ~104min），09 的 2 行 isolated 86.6s、CPU-only `import torch` 17.6s；07 spawn 单行 57.5s vs 非隔离 30.7s。先 35s screen 再 formal；formal 前完成 source/hash 冻结与环境锁定（改 bench 或 helper 会改源码 hash 并触发全量重跑）。

## 源码与实践证据

| 事实 | 公开源码锚点（固定快照） | 内部经验锚点 | 级别 |
|---|---|---|---|
| `/start_profile`、`/stop_profile` GET/POST 与慢 stop 提示 | `sglang/python/sglang/srt/entrypoints/http_server.py:1187-1205` | `01` §2-5/§2-6、`02` §2-5 | 公开源码 + 内部实测 |
| profiler 进行中拒绝/start/torch.profiler/stop+export+barrier | `sglang/python/sglang/srt/managers/scheduler_components/profiler_manager.py:117-132`、`:230-275`、`:318-368` | `01` §2-5/§2-6、`02` §2-5 | 公开源码 |
| profiler 相关 env 默认 | `sglang/python/sglang/srt/environ.py:451-466` | `01`/`02` §2-5 | 公开源码 |
| trace annotation/phase 匹配、405、22–78s 阻塞 | — | `01` §2-5/§2-6、`02` §2-5、`10` | 内部 C550 实测 |
| eager vs CUDA Graph、host 地板、binder | — | `02` §4.1、`09` §2-2、`10` §2-3 | 内部 C550 实测 |
| spawn/fork 与 NUMA/target-sample-us | — | `07` §2-①、`08` §2-2、`09` §2-5、`04` §2-4、`SUMMARY` §2.2 | 内部 C550 实测 |
| AIPerf cancelled 与 server-normalized | — | `02` §2-3、`01` §2-2、`SUMMARY` §3.1-8/§4-107 | 内部 C550 实测 |
| 2.1ms/step 上限与 C13 单次欠功率 | — | `01` §2-2、`02` §4.1、`SUMMARY` §2.2 | 内部 C550 实测 |
| Triton late-load 监控与 crash 开关 | `sglang/python/sglang/srt/utils/triton_load_watch.py:1-30`、`:80-125`、`sglang/python/sglang/srt/environ.py:1251-1253` | `05` §2-6 | 公开源码 + 内部实测 |
| idle gate 误杀与重跑成本 | — | `10` §2-2、`08` §2-2、`07` §2-2、`03` §2-2 | 内部 C550 实测 |

## 陷阱与 Trick 五问

| 问题 | 现象 | 根因 | 修复 / Trick | 验证 |
|---|---|---|---|---|
| tiny 行 wall 1.11x 是提速吗？ | pure_p1024 wall 1.1096x；graph-replay 纯 kernel 1.000（65.5→65.6µs） | ~50µs Python host；Triton binder 21–33µs | 同时报 eager wall/event、CUDA Graph/cached launcher、graph-replay；tiny 行不算设备收益 | `02` §4.1；`10` §2-3 |
| 为什么 wall 0.9718 而 event 1.0029？ | 同码同 workload 两指标反向 | 默认 `target-sample-us=1000` + 未绑 NUMA | `numactl --cpunodebind=0 --membind=0` + `--target-sample-us 100000`（probe 0.9966/0.9994） | `08` §2-2 |
| 为什么 fork 子进程崩 CUDA？ | `RuntimeError: Cannot re-initialize CUDA in forked subprocess` | CUDA 初始化早于 fork；adapter import 触发 driver | 只预加载 torch/triton，不预加载 adapter；回退 spawn 并预算 17.6–18.5s/行 import | `07` §2-1、`08` §2-4 |
| trace 里 add 为什么 2.66 vs 4.40ms？ | 同一 add kernel 在不同 trace 差 1.7x | mixed/draft 批 vs pure decode；annotation 未对齐 | 按 `gpu_user_annotation` 匹配 target decode；分 phase 报 calls/median/sum；whole-trace 只作总量 | `01` §2-5、`02` §2-5 |
| 为什么 server 518.21 而 AIPerf 499.50？ | 看 AIPerf 像回退 3.7% | 3 个 cancelled 请求生成 6,172 tokens 未入 completed；grace timeout | 报 sent/completed/cancelled/error + warmup + server delta；用 `(gen_delta-warmup)/duration` 双口径并列；paired repeats 才归因 E2E | `02` §2-3、§4-1 |

## 未决问题与验证边界

- 本卡全部 C550 数字来自受限内部经验材料（`c550-operator-experience-20261224`，`local_only: true`），**未在本知识仓物理 C550 上独立复跑**；复测需覆盖 host 地板、eager vs CUDA Graph、NUMA/采样窗 probe、profiler 控制面、AIPerf 口径与 idle-gate 重试。
- 公开 `sglang@1c1ca8ba` 的 profiler/triton_load_watch 锚点证明路由、torch profiler stop/export/barrier 与 late-load 告警语义；vLLM 侧的 `stop_profile` 405 与 22–78s 阻塞来自内部观测（含推断成分），本仓未复现该 endpoint 行为，接入时需核对实际 URL/method 与 vLLM 版本。
- `405` 的具体触发路径未定；公开 SGLang `/stop_profile` 同时支持 GET/POST，若脚本得到 `Method Not Allowed` 应先确认请求路由而非服务端缺路由。
- AIPerf cancelled 计数规则（grace timeout 后已生成 token 是否计入）依赖 AIPerf 版本与 server `/metrics` 口径；本卡给出的是单次 190+3 案例的公式与 6,172 token 差额，未验证其他参数/版本。
- 03/04/05/07/08/09/10 的 A/A、floor、jitter、idle-gate 数字均来自单任务日志，任务间 GPU/宿主状态不同；仅用于说明失败模式与操作顺序，不能当可复现的实验基线。
- 2.1ms/step → 0.3–0.5% 上限基于 q7616 trace 的 target span ~650ms 与单项融合节省的算术外推；真实 E2E 还受调度、MTP 接受率、KV/allocator、批组成影响，须 paired repeats 实测。
- “Triton 二进制缓存清空”只验证了 host `TRITON_CACHE_DIR`/冷进程路径；设备端 cubin 缓存与 `cuModuleLoadData` 的 free-memory 阈值（1 GiB）来自公开 `triton_load_watch.py` 注释/默认，未在 C550 上独立测量 OOM 边界。
