---
type: Recipe
title: DSpark 投机 + PD 分离推荐部署（v0522 约束）
description: v0522 的 DSpark+PD 配置：DSV4.1 特性门控、gamma/num-draft-tokens 与 peer draft 对齐、SWA/compress ring 公式、独立词表、online C128 与 HiSparse 边界。
tags:
- task.lookup
- topic.speculative_decoding
- topic.deployment
- topic.parallelism
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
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
- key: dspark-config
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/speculative/dspark_components/dspark_config.py#L21
  locator: python/sglang/srt/speculative/dspark_components/dspark_config.py:21
  role: reference
- key: moe-hook
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/moe_hook.py#L548-L562
  locator: python/sglang/srt/arg_groups/moe_hook.py:548-562
  role: constraint
- key: deepseek-v4-hook
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/deepseek_v4_hook.py#L110-L131
  locator: python/sglang/srt/arg_groups/deepseek_v4_hook.py:110-131
  role: constraint
- key: deepseek-v4-hook2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/deepseek_v4_hook.py#L278-L331
  locator: python/sglang/srt/arg_groups/deepseek_v4_hook.py:278-331
  role: constraint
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
- key: dspark-vocab
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/deepseek_v4_dspark.py#L854-L866
  locator: python/sglang/srt/models/deepseek_v4_dspark.py:854-866
  role: implementation
- key: dspark-assert
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/deepseek_v4_dspark.py#L1150-L1266
  locator: python/sglang/srt/models/deepseek_v4_dspark.py:1150-1266
  role: constraint
- key: env-dspark
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L548-L557
  locator: python/sglang/srt/environ.py:548-557
  role: reference
- key: env-online
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1676-L1679
  locator: python/sglang/srt/environ.py:1676-1679
  role: reference
- key: online-enable
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/online_c128_mtp.py#L19
  locator: python/sglang/kernels/ops/attention/dsv4/online_c128_mtp.py:19
  role: reference
- key: online-pool
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/pool_configurator.py#L1278-L1316
  locator: python/sglang/srt/model_executor/pool_configurator.py:1278-1316
  role: constraint
- key: hisparse-hook
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/hisparse_hook.py#L87-L163
  locator: python/sglang/srt/arg_groups/hisparse_hook.py:87-163
  role: constraint
- key: env-disagg
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L712
  locator: python/sglang/srt/environ.py:712
  role: reference
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/recipes/recipe-dspark-pd.yaml
  locator: knowledge/metax/recipes/recipe-dspark-pd.yaml
  role: reference
aliases:
- recipe-dspark-pd
platforms:
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
scope:
  engine: sglang-maca
  branch: v0522
  model: deepseek-v41
  hardware:
  - c550
  - c600u
support_status: unknown
constraints:
- SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS 默认 5；非投机 PD 预填端必须显式设 0，投机 PD 必须设成 decode 的 --speculative-num-draft-tokens（gamma=5→6，默认 gamma=7→8），否则 ring 不匹配并报 swa item length mismatch。
- gamma 解析顺序为 --speculative-dspark-block-size → checkpoint block_size → 仅当 num-draft-tokens 未设时默认 7；--speculative-num-draft-tokens 必须等于 gamma+1 且 >=2。
- DSV4.1 v0522 拒绝 HiSparse、unified KV 布局、two-batch overlap、PP>1 及非 DSpark 投机；DSV4.1 DSpark PD 要求 static verify、Mooncake/NIXL、DCP=1、decode CP=1，prefill CP 仅 interleave。
- DSpark attn_dp_size>1 要求 --enable-dp-lm-head、target a2a backend 属于 none/deepep/megamoe/mori；显式 draft a2a 必须等于 target，deepep_v2 被拒。
- checkpoint 含独立 mtp embed/lm_head 权重时必须设 SGLANG_DSPARK_SEPARATE_EMBED_AND_LMHEAD=1，否则加载期 ValueError；默认 False。
- online C128 上限为 8 verify tokens，需 SGLANG_OPT_USE_ONLINE_COMPRESS 与对应 experimental env 同时开启；DSpark block_size>7 触发 pool 断言。
claims:
- id: v0522-dspark-pd-gates
  kind: code
  section: 配置
  scope:
    platforms:
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - deepseek-v4-hook
  - deepseek-v4-hook2
  - spec-hook
  - spec-gamma
  - moe-hook
  - env-dspark
  note: DSV4/DSV4.1 只接受 EAGLE（topk==1）或 DSPARK；DSV4.1 拒绝非 DSpark 投机、HiSparse、unified KV 布局、two-batch overlap 与 PP>1。DSV4.1 DSpark PD 要求 static verify、transfer backend mooncake/nixl、dcp_size==1、decode CP=1；prefill CP 仅 enable_prefill_cp+interleave；DP attention 允许但两端需相同 block size 与 target/draft KV layout。DSpark attn_dp_size>1 需 --enable-dp-lm-head，target a2a 仅 none/deepep/megamoe/mori；target backend 非 none 或开启 prefill coordination 时要求 SGLANG_RAGGED_VERIFY_MODE=static；deepep_v2 不能作 draft backend；gamma=block-size/checkpoint/仅未设 draft-tokens 时默认7；num-draft-tokens 必须=gamma+1 且>=2。
  locator: python/sglang/srt/arg_groups/deepseek_v4_hook.py:278-331
- id: v0522-peer-draft
  kind: code
  section: 配置
  scope:
    platforms:
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - ring-env
  - ring-fn
  - spec-gamma
  note: SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS 默认 5；_pd_peer_num_draft_tokens 在 declared<=0 或非 prefill 返回0，否则返回 declared；_effective=max(local, declared)。PD prefill 未显式设置时默认5会按投机环分配（compress c4 16、c128 256；SWA peer=4），与 decode 端非投机（local=0、peer=0）不匹配；因此非投机 PD 预填端必须设 0，投机 PD 预填端必须设 decode 的 --speculative-num-draft-tokens（gamma=5→6，默认 gamma=7→8）。ring 公式：c4 非投机8/投机16，c128 非online 128/256、online 1；SWA=sliding_window+max(local(draft-1 if spec), peer-1, 0)。
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:68-178
- id: v0522-vocab-online-hisparse
  kind: code
  section: 配置
  scope:
    platforms:
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - dspark-vocab
  - dspark-assert
  - env-dspark
  - env-online
  - online-enable
  - online-pool
  - hisparse-hook
  note: SGLANG_DSPARK_SEPARATE_EMBED_AND_LMHEAD 默认 False；为 True 时 draft 用自有 mtp.0.emb.tok_emb 与 mtp.<last>.head 并断言权重加载；checkpoint 含独立词表而 env 未开会 ValueError。SGLANG_DSPARK_KERNEL_SOFTMAX_TEMP 默认 triton。online C128 上限 ONLINE_C128_MAX_VERIFY_TOKENS=8；SGLANG_OPT_USE_ONLINE_COMPRESS 默认 False，投机仅支持 EAGLE+MTP（SGLANG_EXPERIMENTAL_ONLINE_C128_MTP）或 DSpark（SGLANG_EXPERIMENTAL_ONLINE_C128_DSPARK），draft tokens 1..8（DSpark block_size<=7）。HiSparse 在 DSV4.1 被 validate_deepseek_v41_features 拒绝；一般 HiSparse 需 EAGLE/EAGLE3（V4 可加 DSPARK）、topk=1、非 adaptive、static verify、V4 投机需 CUDA 且 page_size=256、--disable-radix-cache。
  locator: python/sglang/srt/models/deepseek_v4_dspark.py:854-1266
- id: v0522-dspark-pd-limits
  kind: code
  section: 限制
  scope:
    platforms:
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - deepseek-v4-hook2
  - env-disagg
  - spec-gamma
  - ring-fn
  note: 限制：PD 预填端不加载 draft，但仍按 peer 声明分配 ring；默认5是陷阱（非投机需0，投机需 gamma+1）；DSV4.1 不允许 HiSparse/PP>1/two-batch overlap/unified KV；bootstrap timeout 默认300s；未在真实 PD 集群测试，support_status unknown。
  locator: python/sglang/srt/arg_groups/deepseek_v4_hook.py:278-331
---
## 工作负载

DSpark 投机解码叠加 PD 分离：decode 端加载 DSpark draft 并 verify，prefill 端不加载 draft；示例按 DSV4.1 形态给出 gamma=5（verify 6），仅作参数一致性演示。**本配方未在集群实测**；is_model/checkpoint 参数需以实际 checkpoint config 为准。

## 拓扑

- `pd`：P、D 各一组实例；两端必须使用相同 block size 与 target/draft KV 布局。
- `gpus_per_instance`：按模型显存决定（本页不固定 TP）。
- `pp`：1（DSV4.1 拒绝 ppl>1）。
- `dcp`：1（DSV4.1 DSpark PD 强制）。
- `cp`：decode CP=1；prefill CP 仅在 `--enable-prefill-cp --cp-strategy interleave` 时允许。

## 配置

| key | value | note（v0522） |
|---|---|---|
| `--speculative-algorithm` | `DSPARK` | DSV4 家族只接受 EAGLE（topk==1）或 DSPARK（`deepseek_v4_hook.py:120-130`）。 |
| `--speculative-dspark-block-size` | `5` | 示例值（非实测 checkpoint 元数据）；gamma 解析顺序：显式 block-size → checkpoint block_size → 仅未设 num-draft-tokens 时默认 7（`speculative_hook.py:722-780`）。 |
| `--speculative-num-draft-tokens` | `6` | 必须等于 gamma+1 且 `>=2`；显式值不等于 gamma+1 会 ValueError。 |
| `SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS`（gamma=5） | `6` | P 端默认值为 5（`environ.py:733`），会与 decode=6 的 SWA ring 差 1（peer slack 5-1=4 vs 6-1=5）并被拒 `swa item length mismatch`；必须显式设 6。 |
| `SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS`（gamma=7 / 默认） | `8` | 若 checkpoint 无 block_size 且未设 block-size/num-draft-tokens，DSpark 回落 DEFAULT_DSPARK_GAMMA=7（`dspark_config.py:21`），verify=8，peer 必须设 8。 |
| `SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS`（非投机 PD） | `0` | 非投机 PD 预填端必须显式 0；否则默认 5 使 P 端按投机环（c4=16/c128=256、SWA peer=4）分配，与 decode 不匹配。 |
| `--moe-a2a-backend` | `deepep` | DSpark target 后端可选 none/deepep/megamoe/mori（DP attention 下）；draft 默认继承 target（`flashinfer_megamoe` 例外映射到 runner flashinfer_trtllm/a2a none）。 |
| `--speculative-moe-a2a-backend` | `与 target 相同` | DP attention 下显式值必须等于 target；`deepep_v2` 被拒（`moe_hook.py:548-562`）。 |
| `--enable-dp-lm-head` | `DP attention 时启用` | `attn_dp_size>1` 的 DSpark 必需项；同时要求 `SGLANG_RAGGED_VERIFY_MODE=static`（当 target backend 非 none 或开启 DP_SPEC_PREFILL_COORDINATION）。 |
| `SGLANG_RAGGED_VERIFY_MODE` | `static` | DSV4.1 DSpark PD 强制（`deepseek_v4_hook.py:316-324`）。 |
| `--disaggregation-transfer-backend` | `mooncake` | DSV4.1 DSpark PD 只允许 `mooncake` 或 `nixl`；`SGLANG_DISAGGREGATION_BOOTSTRAP_TIMEOUT` 默认 300s（`environ.py:712`）。 |
| `SGLANG_DSPARK_SEPARATE_EMBED_AND_LMHEAD` | `按 checkpoint 词表决定` | v0522 默认 False；checkpoint 含独立 `mtp.0.emb.tok_emb`/`mtp.<last>.head` 权重时必须设 1，否则 vocab remap 抛 ValueError。 |
| `SGLANG_DSPARK_KERNEL_SOFTMAX_TEMP` | `triton` | 默认 triton；不要用 FlashInfer temp（注释说明当前路径不支持）。 |
| `--enable-hisparse` | **不要在 DSV4.1 启用** | v0522 `validate_deepseek_v41_features` 明确拒绝 DeepSeek-V4.1 的 HiSparse；一般 HiSparse 约束见 `hisparse_hook.py:87-163`。 |
| `SGLANG_OPT_USE_ONLINE_COMPRESS` / `SGLANG_EXPERIMENTAL_ONLINE_C128_DSPARK` | 默认均关闭 | 两者为 1 且 `--speculative-dspark-block-size<=7`、draft tokens<=8 才启用 online C128（`ONLINE_C128_MAX_VERIFY_TOKENS=8`，`pool_configurator.py:1278-1316`）。 |

## 基线

未实测基线：没有同配置的接受率、吞吐、TTFT、TPOT 实测；gamma/peer 数来自 v0522 代码约束，不是性能结论。

## 结果

未实测；仅为 v0522 配置与门控记录。

## 限制

- `SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS` 默认 5 与实际所需（非投机 0、gamma=5→6、gamma=7→8）都不匹配；P 端必须显式设置，P/D 两端 ring 形状一致。
- 显式 `--speculative-num-draft-tokens` 与 gamma+1 不等会直接 ValueError；`DSpark` 的 gamma 解析依赖 checkpoint 的 `block_size`，不要假设总是 5。
- DSV4.1 不支持 HiSparse、unified KV、two-batch overlap、PP>1、非 DSpark 投机（`deepseek_v4_hook.py:278-302`）。
- DSV4.1 DSpark PD 还要求 static verify、Mooncake/NIXL、DCP=1、decode CP=1；DP attention 需两端 block size 与 target/draft KV 布局一致。
- draft 独立词表权重必须配合 `SGLANG_DSPARK_SEPARATE_EMBED_AND_LMHEAD=1`；否则加载期 ValueError。
- online C128 上限为 8（Python/内核共享常量），不要按 128 预算 draft；DSpark block_size>7 会触发 pool_configurator 断言。
- 示例 gamma=5/num-draft=6 来自旧 Wiki 配置演示，未核验实际 checkpoint 元数据。
- 未在真实 PD 集群实测；接受率、吞吐、延迟未测；support_status 为 unknown。
- `platforms` 沿用历史范围 c550/c600u，C550/C600U 均无主机验证。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。

## 备注

- 自检：P 端 `SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS` 必须等于 decode 端 `--speculative-num-draft-tokens`；非投机 PD 设为 0。
- 日志中见到 `swa item length mismatch` 时先核对 peer draft 数与两端 KV 布局，先看 [pitfall-pd-swa-mismatch.md](../runbooks/pitfall-pd-swa-mismatch.md)。


## 迁移溯源

- 旧 Wiki `scope`（迁移前）：`branch=cr1`、`model=deepseek-v41`、`hardware=['c550', 'c600u']`、`engine=sglang-maca`；本卡 `scope.branch` 已更新为 `v0522`，旧 cr1 分支记录未在本地 `5e6ce8f9` 核验。
- 旧 Wiki 卡：`recipe-dspark-pd`（`knowledge/metax/recipes/recipe-dspark-pd.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-dspark`、`upstream-metax-pd`、`upstream-metax-memory`、`doc-main-guide`
- 旧字段 `type`：`Recipe`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`recipe-dspark-pd`（`knowledge/metax/recipes/recipe-dspark-pd.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`recipe`
- 旧字段 `status`：`recommended`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [recipe-dsv4-w4a8-tp8-pd](recipe-dsv4-w4a8-tp8-pd.md) (`inference/sglang/recipes/recipe-dsv4-w4a8-tp8-pd`)
- [recipe-hicache-mooncake](recipe-hicache-mooncake.md) (`inference/sglang/recipes/recipe-hicache-mooncake`)
- [topic-maca-spec](../guides/speculative.md) (`inference/sglang/guides/speculative`)
- [topic-maca-pd-hicache](../guides/pd-hicache.md) (`inference/sglang/guides/pd-hicache`)
- [cap-pd-peer-draft](../capabilities/cap-pd-peer-draft.md) (`inference/sglang/capabilities/cap-pd-peer-draft`)

### 旧来源

- `upstream-metax-dspark`
- `upstream-metax-pd`
- `upstream-metax-memory`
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
