---
type: Guide
title: C500 异构 PD KV-Cache 传输与物理页重映射（Cross 快照）
description: 汇总 6 份 C500 case-cross 记录、MetaX→Biren/Iluvatar 两个方向、跨芯片复测方法与 PagedAttention 论文边界：覆盖昇腾/Iluvatar↔MetaX 与 MetaX→Biren/Iluvatar 传输对、有效 KV 字节公式、连接器基线/补丁与控制面校验、Mooncake/ABI 依赖、回读结果及传输一致性/独立准确率分离；全部为 reference_only 历史快照。
tags:
- task.migration
- task.validation
- topic.kv_cache
- topic.data_movement
- verify.unverified
status: stable
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: case-cross-llama-3-1-8b-iluvatar-to-metax
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/case-cross-llama-3-1-8b-instruct-iluvatar-to-metax.md
  locator: vllm/metax-c500/case-cross-llama-3-1-8b-instruct-iluvatar-to-metax.md
  role: reference
- key: case-cross-qwen3-0-6b-ascend-to-metax
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/case-cross-qwen3-0-6b-ascend-to-metax.md
  locator: vllm/metax-c500/case-cross-qwen3-0-6b-ascend-to-metax.md
  role: reference
- key: case-cross-qwen3-0-6b-iluvatar-to-metax
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/case-cross-qwen3-0-6b-iluvatar-to-metax.md
  locator: vllm/metax-c500/case-cross-qwen3-0-6b-iluvatar-to-metax.md
  role: reference
- key: case-cross-qwen3-4b-ascend-to-metax
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/case-cross-qwen3-4b-instruct-2507-ascend-to-metax.md
  locator: vllm/metax-c500/case-cross-qwen3-4b-instruct-2507-ascend-to-metax.md
  role: reference
- key: case-cross-qwen3-8b-ascend-to-metax
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/case-cross-qwen3-8b-ascend-to-metax.md
  locator: vllm/metax-c500/case-cross-qwen3-8b-ascend-to-metax.md
  role: reference
- key: case-cross-qwen4b-diagnostic
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/case-cross-qwen4b-diagnostic.md
  locator: vllm/metax-c500/case-cross-qwen4b-diagnostic.md
  role: reference
- key: case-cross-qwen3-0-6b-metax-to-biren
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/case-cross-qwen3-0-6b-metax-to-biren.md
  locator: vllm/biren-br106m/case-cross-qwen3-0-6b-metax-to-biren.md
  role: reference
- key: case-cross-qwen3-8b-metax-to-iluvatar
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/iluvatar-bi-v150/case-cross-qwen3-8b-metax-to-iluvatar.md
  locator: vllm/iluvatar-bi-v150/case-cross-qwen3-8b-metax-to-iluvatar.md
  role: reference
- key: guide-cross
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/all/guide-cross.md
  locator: vllm/all/guide-cross.md
  role: reference
- key: ref-pagedattention-paper
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/all/ref-pagedattention-paper.md
  locator: all/all/ref-pagedattention-paper.md
  role: reference
aliases:
- c500-cross-chip-kv-transfer
- C500 异构 PD KV 传输
- 异构 KV 传输
- 昇腾到 MetaX KV 传输
- Iluvatar to MetaX KV transfer
- MetaX to Biren KV
- Mooncake TCP KV readback
- 跨芯片 KV 有效字节数
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: cross-chip-pairs-and-byte-formula
  kind: doc
  section: 传输对端、布局与字节公式
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - case-cross-qwen3-0-6b-ascend-to-metax
  - case-cross-qwen3-4b-ascend-to-metax
  - case-cross-qwen3-8b-ascend-to-metax
  - case-cross-qwen3-0-6b-iluvatar-to-metax
  - case-cross-llama-3-1-8b-iluvatar-to-metax
  - case-cross-qwen3-0-6b-metax-to-biren
  - case-cross-qwen3-8b-metax-to-iluvatar
  - guide-cross
  locator: vllm/all/guide-cross.md#L1-L12
  note: 有效 KV 字节公式为 valid_tokens × layers × kv_heads × head_dim × 2 × elem_bytes，2 代表 K 与 V，不将分页 padding 混入有效负载；量化/压缩/分层异构布局须按各层实际存储与附加元数据分别计数。bfloat16、head_dim=128、kv_heads=8 时：昇腾→MetaX 的 qwen3-0.6b（28 层，40 有效 token）为 40×28×8×128×2×2=4,587,520 B，qwen3-4b-instruct-2507 与 qwen3-8b（36 层，40 token）均 5,898,240 B；Iluvatar→MetaX 的 qwen3-0.6b 为 4,587,520 B，llama-3.1-8b-instruct（32 层，41 token）为 41×32×8×128×2×2=5,373,952 B；MetaX→Biren 的 qwen3-0.6b 为 4,587,520 B；MetaX→Iluvatar 的 qwen3-8b 为 5,898,240 B。传输只适用于标题方向并按解码端检索；harness 记录均 token_count=16、dtype=bfloat16、transport=mooncake_tcp、readback=true，且直接与打包输出对各自预期 16/16 一致。
- id: connector-patch-and-control-plane
  kind: doc
  section: 连接器补丁、依赖与端到端核对
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - case-cross-llama-3-1-8b-iluvatar-to-metax
  - case-cross-qwen3-0-6b-ascend-to-metax
  - case-cross-qwen3-0-6b-iluvatar-to-metax
  - case-cross-qwen3-4b-ascend-to-metax
  - case-cross-qwen3-8b-ascend-to-metax
  - case-cross-qwen3-0-6b-metax-to-biren
  - case-cross-qwen3-8b-metax-to-iluvatar
  locator: vllm/metax-c500/case-cross-qwen3-0-6b-ascend-to-metax.md#L1-L51
  note: 连接器基线均为 809ad1666bf21677b55421cfa5e13538a8cb31c0，两端与控制服务需要同一套补丁；按方向归档的补丁 SHA-256：昇腾→MetaX（qwen3-0.6b/qwen3-4b/qwen3-8b）c99073503f403287b155e6f426f2eaf52f4d1fa3e40c0ee95e857fa92e11a0dd；Iluvatar→MetaX（llama-3.1-8b/qwen3-0.6b）1679a1f77dfaac234545a8fae70a2655c6ad37fb69e2a4bc9847c24928a17cd5；MetaX→Biren（qwen3-0.6b）13e810cea4336a172d695c75a06b2f46b9c4c118f4a9252655114171f5b54bc6；MetaX→Iluvatar（qwen3-8b）15f02874a9217e583d308dcdf83b7e84eb2936c750ed364282fbfb8895e00ce3。预填充/解码运行时：昇腾端 vLLM 0.30.0、Python 3.12.13、异构参考栈 9.2.0、vllm_ascend 0.30.0rc2、torch 2.10.0+cpu、transformers 5.14.1，镜像 4d683043...，额外 mooncake 为 image_path（来源镜像 b39b4a90...）；Iluvatar 端 vLLM 0.24.0+empty、Python 3.10.18、torch 2.7.1+corex.4.4.0、transformers 5.20.2、flag_gems 5.0.2、corex/cuda_compat/driver/ix_ml 4.4.0、tokenizers 0.23.3、vllm_plugin_fl 0.3.0，镜像 base f1d9141d.../local 56ec0b0a...，额外依赖 mooncake_transfer_engine-0.3.14-cp310-cp310-manylinux_2_28_x86_64.whl（wheel_site，sha256 e9a2b3c5f823c8e4047268e9b13c85769de30571d66f30cd6728ad97e237dced）；Biren 端 vLLM 0.16.0、Python 3.10.12、torch 2.9.0+cpu、torch_br 1.8.7.20900+br1xx、transformers 4.57.1、triton 3.1.0、birensupa_sdk 1.10.0.0-24387.lkg、brsmi 1.11.0、driver 1.11.1.0.rc1、vllm_br 0.16.0+br1xx，镜像 46a9f927...，额外 mooncake-biren-cp310.tar.gz（tar，sha256 1f3369adc30cb058b3927a532da426f8b19065ae3cb57986843fc22490e91ca0）；MetaX 端统一 vLLM 0.30.0、Python 3.12.11、MACA 3.9.0、torch 2.10.0+metax3.9.0.8，镜像 02c5c0f75a150691b600967bcffae26cc19cbf481cc0e226611b23898e7436b5。加载连接器前先核对 Python ABI、机器架构、wheel/设备后端，避免把导入失败混同为 KV 校验失败。控制面 strict_pair 写入前检查对端、代次和自连接：target.endpoint_epoch 必须等于 owner.target_epoch + ':rank0'、远端 host 必须匹配且 target.endpoint 不得等于 transport.endpoint，否则抛 ControlError('Unexpected Qwen3 remote endpoint or epoch')；strict_pair 在昇腾→MetaX 案例为 false，在 Iluvatar↔MetaX 与 MetaX→Biren 为 true。文件身份与补丁正确仍不能证明传输成功，需比对消费端设备缓冲回读和后续生成。
- id: cross-chip-diagnostic-boundary
  kind: doc
  section: 跨芯片诊断与有效负载边界
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - case-cross-qwen4b-diagnostic
  - case-cross-qwen3-0-6b-metax-to-biren
  - guide-cross
  locator: vllm/metax-c500/case-cross-qwen4b-diagnostic.md#L1-L36
  note: Qwen3-4B 昇腾→MetaX 扩展诊断：相同问题集分别以纯昇腾、纯沐曦、异构路径运行，三组首答均 15/24，按固定 16 token 全文严格匹配均 0/24；异构输出与纯昇腾相同 384/384 token、与纯沐曦相同 355/384 token；短输入延迟中位数依次 2207.63、568.20、1091.15 ms，混推在该批输入未超过较快单端。排查重复时同时查看原始序列与首个 EOS 前的显示序列，保留原协议计分、该诊断与其他模型跨端回读分开计分；该卡只列同方向主线环境，不能证明扩展诊断采用相同版本。有效负载边界：只写有效行/有效 token；若字节数一致而输出分歧，继续核对层序、缓存布局与单端输出；固定长度保留全部输出，不据首答计算开放域准确率。Biren SUPA 注意力缓存按连续块组织：先核对逻辑页数与块内 token 数，再将物理布局映射为原生页视图，拒绝存储重叠或无法证明连续的切片。所有结果均为 reference_only 历史快照，未在本仓复跑。
- id: paged-remap-and-transfer-vs-accuracy
  kind: doc
  section: 物理页重映射与传输/精度分离
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - ref-pagedattention-paper
  - guide-cross
  locator: all/all/ref-pagedattention-paper.md#L1-L12
  note: PagedAttention（arXiv:2309.06180v1 快照）把每个序列连续逻辑 KV 块映射到离散物理块，按需增长并共享，写共享块前隔离可变部分；块长为 B 时逻辑位置 t 对应块号 t//B、块内偏移 t%B（B=16 时位置 15 与 16 横跨两块）；复测须覆盖部分尾块、共享前缀分叉、取消与块复用。跨设备交接必须重建目标映射，不能直接复用源端物理块号。传输一致性与独立答案准确率分别报告：先确认两端检查点、分词、层数、KV 头数、头维、元素宽度与布局，先跑两侧独立贪心，再测传输与回读；分别核对设备同步、页边界、消费端回读、首答、后续 token 与重复输出；相同输出仍可能两边都答错。
---
# C500 异构 PD KV-Cache 传输与物理页重映射（Cross 快照）

本卡汇总 C500 作为预填充端或解码端的异构 PD KV 传输历史记录、跨芯片复测方法与 PagedAttention 映射边界。所有案例为固定提交 `47faf9358036fd01524cb544ad00fd7fec2eb6c1` 中的 **reference_only 历史快照**，字节与回读结论仅适用于记录中的模型、布局、环境与方向。

## 传输对端、布局与字节公式

- **有效 KV 字节公式**：`valid_tokens × layers × kv_heads × head_dim × 2 × elem_bytes`；`2` 表示 K 与 V 两份，**不把分页 padding 混入有效负载**。量化、压缩或分层异构布局须按各层实际存储与附加元数据分别计数。

| 方向 | 模型 | 层数 | boundary/有效 token | 有效 KV 字节 | strict_pair |
|---|---|---:|---:|---:|---|
| 昇腾→MetaX | qwen3-0.6b | 28 | 40 | 4,587,520 | false |
| 昇腾→MetaX | qwen3-4b-instruct-2507 | 36 | 40 | 5,898,240 | false |
| 昇腾→MetaX | qwen3-8b | 36 | 40 | 5,898,240 | false |
| Iluvatar→MetaX | qwen3-0.6b | 28 | 40 | 4,587,520 | true |
| Iluvatar→MetaX | llama-3.1-8b-instruct | 32 | 41 | 5,373,952 | true |
| MetaX→Biren | qwen3-0.6b | 28 | 40 | 4,587,520 | true |
| MetaX→Iluvatar | qwen3-8b | 36 | 40 | 5,898,240 | true |

- 公共布局：`element_bytes=2`（bfloat16）、`head_dim=128`、`num_kv_heads=8`；所有案例的 harness 记录 `token_count=16`、`transport=mooncake_tcp`、`readback=true`、`dtype=bfloat16`。直接与打包运行输出对各自预期均为 16/16 一致，consumer 单端与 producer 单端输出也一致。
- 只适用于标题给定的传输方向，按解码端检索；若字节数一致而输出分歧，应继续核对层序、缓存布局与单端输出。固定长度下保留全部输出，不据首答计算开放域任务准确率。

## 连接器补丁、依赖与端到端核对

- **连接器与补丁**：所有方向连接器基线 `809ad1666bf21677b55421cfa5e13538a8cb31c0`，两端与控制服务需要同一套补丁。

| 方向 | 归档补丁 SHA-256 | 端侧额外依赖 |
|---|---|---|
| 昇腾→MetaX | `c99073503f403287b155e6f426f2eaf52f4d1fa3e40c0ee95e857fa92e11a0dd` | 预填充端 `mooncake`（image_path，来源镜像 `b39b4a905a087f5cd4fdbb391b21540ed2c50c21c9a744a621aedc0e1f40b880`） |
| Iluvatar→MetaX | `1679a1f77dfaac234545a8fae70a2655c6ad37fb69e2a4bc9847c24928a17cd5` | 预填充端 `mooncake_transfer_engine-0.3.14-cp310-cp310-manylinux_2_28_x86_64.whl`（wheel_site，sha256 `e9a2b3c5f823c8e4047268e9b13c85769de30571d66f30cd6728ad97e237dced`） |
| MetaX→Biren | `13e810cea4336a172d695c75a06b2f46b9c4c118f4a9252655114171f5b54bc6` | 解码端 `mooncake-biren-cp310.tar.gz`（tar，sha256 `1f3369adc30cb058b3927a532da426f8b19065ae3cb57986843fc22490e91ca0`） |
| MetaX→Iluvatar | `15f02874a9217e583d308dcdf83b7e84eb2936c750ed364282fbfb8895e00ce3` | 解码端 `mooncake_transfer_engine-0.3.14-cp310-cp310-manylinux_2_28_x86_64.whl`（sha256 同上） |

- **运行时边界**：昇腾端 vLLM 0.30.0、Python 3.12.13、异构参考栈 9.2.0、vllm_ascend 0.30.0rc2、torch 2.10.0+cpu、transformers 5.14.1，镜像 `4d683043...`；Iluvatar 端 vLLM 0.24.0+empty、Python 3.10.18、torch 2.7.1+corex.4.4.0、transformers 5.20.2、flag_gems 5.0.2、corex/cuda_compat/driver/ix_ml 4.4.0、tokenizers 0.23.3、vllm_plugin_fl 0.3.0，镜像 base `f1d9141d...` / local `56ec0b0a...`；Biren 端 vLLM 0.16.0、Python 3.10.12、torch 2.9.0+cpu、torch_br 1.8.7.20900+br1xx、transformers 4.57.1、triton 3.1.0、birensupa_sdk 1.10.0.0-24387.lkg、brsmi 1.11.0、driver 1.11.1.0.rc1、vllm_br 0.16.0+br1xx，镜像 `46a9f927...`；MetaX 端统一 vLLM 0.30.0、Python 3.12.11、MACA 3.9.0、torch 2.10.0+metax3.9.0.8，镜像 `02c5c0f75a150691b600967bcffae26cc19cbf481cc0e226611b23898e7436b5`（完整镜像 SHA 见各来源）。
- **控制面 strict_pair 校验**：写入前检查对端、代次与自连接，仅 `strict_pair` 开启时执行：

```diff
+ if getattr(self.owner.model, "strict_pair", None) and (
+     target.endpoint_epoch != self.owner.model.target_epoch + ":rank0"
+     or target.endpoint.rpartition(":")[0] != self.owner.model.remote_host
+     or target.endpoint == self.owner.transport.endpoint
+ ):
+     raise ControlError("Unexpected Qwen3 remote endpoint or epoch")
```

- 加载连接器前先验证 Python ABI 与机器架构，再确认覆盖后的模块实际被加载；文件身份和连接器补丁正确仍不能证明传输成功，必须比对消费端设备缓冲回读和后续生成。

## 跨芯片诊断与有效负载边界

- **Qwen3-4B 昇腾→MetaX 扩展诊断**：相同问题集分别以纯昇腾、纯沐曦、异构路径运行；三组首答均 15/24，按固定 16 token 全文严格匹配均 0/24。异构输出与纯昇腾相同 384/384 token，与纯沐曦相同 355/384 token；短输入延迟中位数依次为 2207.63、568.20、1091.15 ms，混推在此批输入上没有超过较快的单端。排查重复时同时查看原始序列与首个 EOS 前的显示序列，保留原协议计分；该诊断与其他模型的跨端回读测试分开计分。该卡只列同方向主线环境，不能证明扩展诊断采用相同版本。
- **有效负载与布局**：只写有效行；Biren SUPA 注意力缓存按连续块组织，先核对逻辑页数与块内 token 数，再将物理布局映射为原生页视图，拒绝存储重叠或无法证明连续的切片。
- 所有结果为历史快照，未在本仓复跑。

## 物理页重映射与传输/精度分离

- **PagedAttention 映射**（arXiv:2309.06180v1 快照）：每个序列连续逻辑 KV 块映射到可离散分配的物理块，按需增长并允许共享；写共享块前隔离可变部分。块长为 `B` 时逻辑位置 `t` 对应块号 `t // B`、块内偏移 `t % B`（`B=16` 时位置 15 与 16 横跨两块）。复测须覆盖部分尾块、共享前缀后分叉、取消与块复用。
- **跨设备交接必须重建目标映射**，不能直接使用源端物理块号。
- **分离两项结论**：先确认两端检查点、分词、层数、KV 头数、头维、元素宽度与布局；先跑两侧独立贪心，再测传输与回读；分别核对设备同步、页边界、消费端回读、首答、后续 token 与重复输出。相同输出仍可能两边都答错，传输一致性与独立答案准确率必须分别报告。

## 相关卡

- [c500-model-porting-baselines](c500-model-porting-baselines.md)
- [c500-serving-tuning-recipes](c500-serving-tuning-recipes.md)
- [kv-transfer-connector](../../shared/concepts/kv-cache-state/kv-transfer-connector.md)
- [lmcache-metax-adaptation-and-build](../../shared/guides/lmcache-metax-adaptation-and-build.md)
