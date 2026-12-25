---
type: Concept
title: C550 是否支持 FP4/FP8 数据路径（unsupported legacy conjecture，退役）
description: 退役的 unsupported legacy conjecture：KernelWiki 无 C550 主机/FP4 能力声明，FP8 attention/KV 受限且有负向信号；v0522 代码放行不证明硬件能力，原假设无正证。
tags:
- task.validation
- topic.hardware
- topic.quantization
status: deprecated
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: kw-c550
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/c550.md#L99-L127
  locator: wiki/hardware/c550.md:99-127
  role: reference
- key: kw-c550-matrix
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/matrix-compute.md#L166-L188
  locator: wiki/hardware/matrix-compute.md:166-188
  role: reference
- key: kw-matrix-fp8
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/matrix-compute.md#L135-L151
  locator: wiki/hardware/matrix-compute.md:135-151
  role: reference
- key: kw-migration
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/migration/c500-to-c550.md#L135-L137
  locator: wiki/migration/c500-to-c550.md:135-137
  role: reference
- key: kw-migration2
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/migration/c500-to-c550.md#L173-L203
  locator: wiki/migration/c500-to-c550.md:173-203
  role: reference
- key: kw-c600u
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c600u-profile.md#L12-L18
  locator: sources/docs/metax-c600u-profile.md:12-18
  role: reference
- key: kw-sdk
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L43-L49
  locator: sources/sdk/3.8.2.6/environment.md:43-49
  role: reference
- key: kw-sdk2
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L75-L80
  locator: sources/sdk/3.8.2.6/environment.md:75-80
  role: reference
- key: kw-manifest
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/header-manifest.sha256#L653
  locator: sources/sdk/3.8.2.6/header-manifest.sha256:653
  role: header
- key: code-index
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsv4/index_cache_kind.py#L14-L58
  locator: python/sglang/srt/layers/attention/dsv4/index_cache_kind.py:14-58
  role: implementation
- key: code-overrides
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/overrides.py#L997-L1026
  locator: python/sglang/srt/arg_groups/overrides.py:997-1026
  role: implementation
- key: code-pool
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py#L59-L65
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:59-65
  role: implementation
- key: code-serving
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/serving_hook.py#L443-L449
  locator: python/sglang/srt/arg_groups/serving_hook.py:443-449
  role: constraint
- key: code-field
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/exec_.py#L382-L385
  locator: python/sglang/srt/arg_groups/fields/exec_.py:382-385
  role: reference
- key: code-deepgemm
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/moe_runner/deep_gemm.py#L511-L525
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:511-525
  role: constraint
- key: code-sbo
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/single_batch_overlap.py#L116-L131
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:116-131
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/hypotheses/hyp-c550-fp4.yaml
  locator: knowledge/metax/hypotheses/hyp-c550-fp4.yaml
  role: reference
aliases:
- hyp-c550-fp4
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
support_status: unknown
claims:
- id: kw-c550-fp4-gap
  kind: doc
  section: 一手证据
  scope:
    platforms:
    - c550
    framework: none
  evidence:
  - kw-c550
  - kw-c550-matrix
  - kw-matrix-fp8
  - kw-migration
  - kw-migration2
  - kw-c600u
  - kw-sdk
  - kw-sdk2
  - kw-manifest
  note: KernelWiki 记录：无 C550 主机（c550 页 validation matrix 所有行 no C550 measurement；SDK 环境页明言 C550 was not present on this host）；C550 FP8 GEMM 仅 family-inherit，FP8 attention/KV 受限（DeepSeek-V4.1 sparse-SWA fp8 KV 在 C550 被拒，source-reported 未复测；mcoplib Triton attention 对 C500/C550/C588 跳过 FP8 dot）；FP4 无 C550 能力声明、不可借 C600U FP4；迁移页列 FP4 pending、无 capability statement、Any kernel run on C550 pending、FP8 pending+negative signal；C500 FP8 KV 被 FlashMLA 显式拒绝（FP8 MMA 指令存在不等于 KV 能力）；SDK 实测主机是 C500，include/mctlassEx 仅 1 个专有头文件（mctlassEx.h），proprietary headers 未复制，无法据此审计 C550 kernel 覆盖。
  locator: wiki/hardware/c550.md:99-127
- id: v0522-fp4-code-not-proof
  kind: code
  section: 代码放行不等于硬件能力
  scope:
    platforms:
    - c550
    framework: sglang
    branch: v0522
  evidence:
  - code-index
  - code-overrides
  - code-pool
  - code-serving
  - code-field
  - code-deepgemm
  - code-sbo
  - kw-manifest
  note: v0522 代码侧：dsv4_index_cache_kind() 仅 fp8→FP8、MACA int8→INT8，其余（含 fp4/bf16/非 MACA int8）→FP4；_deepseek_v4_index_cache_dtype 在 fp8 checkpoint 下 deepseek_v41→fp4、deepseek_v4→fp8（未知 model_type 抛 NotImplementedError）；index 68 B/slot 几何存在（head//2 + head//32）；--enable-deepseek-v4-fp4-indexer 默认 False，开启时 serving_hook 要求 SM100/SM120/gfx95，否则 ValueError；W4A8 masked 路径 from mctlassEx import MaskedGroupedGEMM；SBO 设备名白名单仅 ("MetaX C550","MetaX C500")。这些是配置/门控/代码路径，不能证明 C550 有可用的 FP4 index/FP8 数据路径硬件 kernel；mctlassEx 仅 1 个专有头文件未复制。
  locator: python/sglang/srt/arg_groups/serving_hook.py:443-449
- id: c550-fp4-retire
  kind: doc
  section: 退役结论
  scope:
    platforms:
    - c550
    framework: none
  evidence:
  - kw-c550
  - kw-migration
  - kw-migration2
  - kw-sdk
  - code-serving
  - code-index
  note: 结论：原 hypothesis 作为 unsupported legacy conjecture 退役；现有原始证据不足以对“C550 支持 FP4/FP8 数据路径”给出肯定结论，也没有 C550 实测反证。具体原因：(1) 无 C550 主机/编译/运行记录，KernelWiki 明言 FP4 未知、FP8 attention/KV 受限且唯一 C550 信号是 sparse-SWA fp8 KV 被拒（未复测）；(2) v0522 的 fp4 index dtype 放行与 68 B 布局只是配置路径，显式 --enable-deepseek-v4-fp4-indexer 守卫仅 SM100/SM120/gfx95，且即使绕过也缺底层 kernel 证据；(3) mctlassEx 仅 1 个专有头文件、未复制，无法确认 C550 覆盖。不声称 C550 硬件绝对不支持 FP4/FP8；原假设的最小证伪条件均未执行，记录于正文历史边界。
  locator: wiki/migration/c500-to-c550.md:173-203
---
## 现象与历史假设

旧 Wiki 的 `hyp-c550-fp4` 追问：C550 是否支持 FP4/FP8 数据路径（例如 DSV4.1 的 fp4 index 68 B/slot、FP8 主 KV 584 B/token 及 FP8 attention/GEMM）。历史依据包括 C600U 的 commit message 宣称 native fp8+fp4（未复测）、index cache 选择逻辑可能不按卡型拒绝，以及 C550 规格口径冲突。**本卡结论：该假设作为 unsupported legacy conjecture 退役；以下记录原假设、一手证据边界与未执行的证伪条件。**

## 一手证据

| 来源 | 事实 |
|---|---|
| KernelWiki C550 profile（`wiki/hardware/c550.md:99-127`） | 无 C550 主机；现场验证项包括 AP/wave/shared/regs/L2/HBM/MMA/编译目标/FP8/FP4/SDK。FP8：C500-class FP8 GEMM 仅 family-inherited，FP8 attention/KV 受限——DeepSeek-V4.1 sparse-SWA fp8 KV 在 C550 被拒（source-reported，未复测），mcoplib Triton attention 测试对 C500/C550/C588 跳过 FP8 dot。FP4：**no C550 capability statement**，不可借 C600U 声明。 |
| KernelWiki matrix-compute（`:135-151,166-188`） | 存在 FP8 MMA 指令不等于 FP8 KV 能力：FlashMLA 对 C500 显式拒绝 `Sparse fp8 MLA`/`FP8 KV Cache`。C550 FP4 为 unknown；C600U 的 Native FP8+FP4 是 claimed/not retested，属相邻产品证据，不转移给 C550。 |
| KernelWiki migration（`:135-137,173-203`） | 明确 “no C550 measurement in this corpus”；FP4 on C550 pending/无 capability statement；FP8 on C550 pending + negative signal（sparse-SWA rejection，未复测）；Any kernel run/compiled on C550 pending；FP4 code paths must not be enabled by family assumption。 |
| KernelWiki SDK（`environment.md:43-49,75-80`；`header-manifest.sha256:653`） | 实测环境是 C500（MACA 3.8.2.6、torch 2.10.0+metax）；C550 不在该主机；include/mctlassEx 仅 1 个文件，manifest 仅列 `/opt/maca/include/mctlassEx/mctlassEx.h`，并注明专有 SDK headers 未复制到 wiki。 |
| KernelWiki C600U profile（`:12-18`） | 相邻产品，材料无显存/互联/微架构表；commit message 宣称 native fp8+fp4 未复测；明确不得把 C600U FP4/FP8 声明当 C550 证据。 |

## 代码放行不等于硬件能力

v0522（`dab23465`）源码中可见的只是配置/门控路径：

- `dsv4_index_cache_kind()`（`index_cache_kind.py:14-58`）：仅 `fp8`→FP8、MACA `int8`→INT8，其余（including `fp4`、`bf16`、非 MACA int8）→FP4；68 B/slot 几何在 `deepseek_v4_memory_pool.py:59-65`（`head//2 + head//32`）。
- `_deepseek_v4_index_cache_dtype`（`overrides.py:997-1026`）：对 DeepSeekV4ForCausalLM 且未显式设置时，fp8 checkpoint 下 `deepseek_v41→fp4`、`deepseek_v4→fp8`，未知 model_type 抛 NotImplementedError；无 quantization_config 且 int-quantized→int8。这会让 fp4 值进入配置，但不检查 C550 硬件。
- 显式 FP4 indexer 开关 `--enable-deepseek-v4-fp4-indexer` 默认 False（`fields/exec_.py:382-385`）；`serving_hook.py:443-449` 在开启时要求 `is_sm100 or is_sm120 or is_gfx95_supported()`，否则 `ValueError("--enable-deepseek-v4-fp4-indexer requires SM100, SM120, or gfx95 GPUs with FP4 indexer support.")`。KernelWiki C500 runtime-verified compute capability 为 8.0，C550 仅 family-inherited 8.0；该显式开关不是 MACA 的 C550 放行条件（C550 上的平台判定未实测）。
- W4A8 masked 路径 `from mctlassEx import MaskedGroupedGEMM`（`deep_gemm.py:511-525`）；mctlassEx 在 KernelWiki SDK manifest 中仅 1 个专有头且未复制，无法确认其 C550 kernel 编译/分派覆盖。SBO 白名单含 `MetaX C550/C500`（`single_batch_overlap.py:124-125`）也只是代码路径白名单，不是 FP4/FP8 能力证明。

**不能混淆**：`SGLANG_DSV4_INDEX_CACHE_TYPE=fp4` 被配置解析接受 / `dsv4_index_cache_kind()` 返回 FP4，只说明代码允许该 dtype；不等于 C550 存在可用的 writer/gather kernel、能通过正确性运行或性能可用。反过来，显式 fp4 indexer 守卫拒绝也不是对底层 kernel 能力的反证，而是另一个需要区分的门控。

## 退役结论

**本卡作为 unsupported legacy conjecture 退役；上述证据只支持“无肯定结论”，不声称 C550 硬件绝对不支持 FP4/FP8，也不支持任何 C550 FP4/FP8 可用性或性能推断。**

理由：

1. **无 C550 主机/编译/运行原始记录**：KernelWiki 明确 C550 无主机、无测量；SDK 环境是 C500；C600U 证据不可转移。
2. **FP4 无正证**：KernelWiki 对 C550 没有 FP4 capability statement，FP4 pending；mctlassEx 只有 1 个专有头未复制，无法审计 kernel 覆盖；v0522 代码只提供配置路径与 68 B 槽位几何。
3. **FP8 attention/KV 有负向信号且受限**：唯一 C550 具体信号是 sparse-SWA fp8 KV 被拒（source-reported，未复测），另有 mcoplib Triton attention 对 C500/C550/C588 跳过 FP8 dot；没有 C550 FP8 attention/KV 正确性运行。
4. **显式 FP4 indexer 守卫与 C550 架构不符**：`--enable-deepseek-v4-fp4-indexer` 仅 SM100/SM120/gfx95；即使想绕过，也仍需底层 kernel 与正确性证据。
5. **旧说法的可证伪条件从未执行**：旧 hypothesis 的 A/B 启动对照从未在 C550 运行，社区/提交口径不是实测。

## 未执行的证伪条件（历史记录）

以下为原假设提出但从未在 C550 执行的最小证伪条件，仅用于说明退役结论的证据边界：

1. A 组基线（未执行）：`SGLANG_DSV4_INDEX_CACHE_TYPE=int8`、`--kv-cache-dtype bfloat16`，固定短 prompt；记录项为 index/KV 行宽、首 forward、logprob。
2. B 组（未执行）：显式 `SGLANG_DSV4_INDEX_CACHE_TYPE=fp4`（或 fp8 checkpoint 触发 deepseek_v41 默认 fp4）；观察项为是否启动、首 forward 是否报 kernel not found/非法指令/回退、与 A 的 logprob 差异。
3. 显式 FP4 indexer 门控（未执行）：单独观察 `--enable-deepseek-v4-fp4-indexer` 是否被 SM100/SM120/gfx95 守卫拒绝，与底层 kernel 缺失分开记录。
4. FP8 主 KV（未执行）：重复 A/B 并把 `--kv-cache-dtype` 设为 `fp8_e4m3`，观察 C550 上 sparse-SWA/attention 路径是否接受并正确。
5. 判据：只有 C550 上能启动、无算子缺失/NaN 且输出/logprob 与基线一致，才能得出“C550 支持该路径”的正结论；否则保持不支持/未知，不能从 C500 或 C600U 外推。

## 影响

由于 C550 无实测证据，C550 的 W4A8 部署不能把 68 B fp4 index 或 584 B FP8 主 KV 当作已支持能力；现有证据边界仅覆盖 int8 index（132 B/slot）与 bfloat16 KV（1024 B/token，或实际 C550 验证通过的 dtype）。本卡 `support_status: unknown`；该假设已退役。

## 限制

- 退役依据与边界：作为 unsupported legacy conjecture 退役；无 C550 主机/编译/运行证据，FP4 无 capability statement，FP8 attention/KV 有负向信号（未复测），mctlassEx 专有头未复制无法审计覆盖；旧 Wiki 来源仅作迁移溯源。


## 迁移溯源

- 旧 Wiki `status`：`open`；旧基线处置：`defer`（历史记录）；本卡处置：退役（unsupported legacy conjecture）。
- 旧 Wiki 卡：`hyp-c550-fp4`（`knowledge/metax/hypotheses/hyp-c550-fp4.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-quant`、`upstream-metax-memory`、`doc-main-guide`、`src-metax-docs`
- 旧字段 `type`：`Concept`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`hyp-c550-fp4`（`knowledge/metax/hypotheses/hyp-c550-fp4.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`hypothesis`
- 旧字段 `status`：`open`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`
- 旧基线处置：`defer`（旧 Wiki 历史记录，非已证实结论）

### 相关卡

- [topic-maca-quant](../../../inference/sglang/guides/quantization.md) (`inference/sglang/guides/quantization`)
- [topic-maca-kv-memory](../../../inference/sglang/guides/kv-memory.md) (`inference/sglang/guides/kv-memory`)
- [cap-index-cache](../../../inference/sglang/capabilities/cap-index-cache.md) (`inference/sglang/capabilities/cap-index-cache`)
- [hw-c550](../../../inference/sglang/guides/hardware-c550.md) (`inference/sglang/guides/hardware-c550`)

### 旧来源

- `upstream-metax-quant`
- `upstream-metax-memory`
- `doc-main-guide`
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
