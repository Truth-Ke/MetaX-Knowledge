---
type: Concept
title: Distributed Adapter Serving
description: 分布式 LoRA 适配器放置：列/行并行切分规则、完全切分与副本的内存/通信折中、SGLang v0522 按有效 TP 组切分与 DP attention 限制源码定位。
tags:
- task.design
- topic.parallelism
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-mempool-groups
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/mem_pool.py#L161-L203
  locator: python/sglang/srt/lora/mem_pool.py#L161-L203
  role: primary
- key: sglang-mempool-qkv
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/mem_pool.py#L502-L583
  locator: python/sglang/srt/lora/mem_pool.py#L502-L583
  role: primary
- key: sglang-lora-dp
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/lora_manager.py#L95-L145
  locator: python/sglang/srt/lora/lora_manager.py#L95-L145
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/adapter.py
  role: evidence
  locator: distributed_adapters
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/adapter-serving/distributed-adapters.md
  locator: knowledge/generic/mechanisms/adapter-serving/distributed-adapters.md
  role: reference
aliases:
- mechanism.adapter-serving.distributed
- LoRA tensor parallelism
- sharded adapters
- adapter placement
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: dist-lora-sharding-math
  kind: doc
  section: 第一性原理与切分规则
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: distributed_adapters
  note: 列/行并行与完全切分的切分规则、MACs/显存与通信折中；数值由脚本断言。
- id: dist-lora-sglang-groups
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-mempool-groups
  - sglang-mempool-qkv
  locator: mem_pool.py:161-203,502-583
  note: 按 moe_tp/attn_tp/外层 tp 分组切分；qkv_proj 在 TP>KV heads 时采用 KV 复制规则。
- id: dist-lora-sglang-dpa
  kind: code
  section: 失效模式与反例
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-lora-dp
  - derivation
  locator: lora_manager.py:95-145
  note: DP attention 与重叠加载受显式启动期约束；不满足时拒绝配置。
---
## 问题与边界

基座模型按张量并行（TP）或专家并行（EP）切分后，适配器必须与各 rank 上基座层的实际分片对齐。两种错误形态常见：每个 rank 保存完整适配器副本（显存随 TP 线性增长），或适配器切分与基座不一致（形状错配或各 rank 输出不一致）。EP 还引入额外约束：MoE 适配器必须按本地专家归属切分，远程专家权重在加载时丢弃。本卡给出切分数学与折中边界。

## 第一性原理与切分规则

LoRA 增量：\(y=xW+s\cdot(xA)B\)，其中 \(A\in\mathbb{R}^{r\times d_{in}}\)、\(B\in\mathbb{R}^{d_{out}\times r}\)。

- 若基座层为**列并行**（权重按输出维切分），\(x\) 在各 rank 相同/复制，增量输出维也应按输出切分：\(A\) 复制或按输入切分，\(B\) 按输出维切分。部分切分常见做法是 \(A\) 复制、\(B\) 输出切分。
- 若基座层为**行并行**（权重按输入维切分），\(x\) 已按输入切分，则 \(A\) 按输入维切分、\(B\) 保持复制；前向各 rank 产生部分和，再由基座层现有的 all-reduce 汇总。
- **完全切分**：\(A\) 按输入切分、\(B\) 按输出切分；二者之间需插入 all-reduce 或 all-gather 把 \(xA\) 的 rank 内部分和组合到完整 rank 维 \(r\)。

对单 token、单层，每 rank 的增量 MACs：

\[
MACs_{full}=r(d_{in}+d_{out}),\qquad MACs_{full\_shard}=\frac{r(d_{in}+d_{out})}{p}
\]

每 rank 显存同理按 \(p\) 缩减，但引入一次长度 \(T\) 的集合通信（负载约 \(T\cdot d_{out}\) 或 \(T\cdot r\) 元素，取决于通信位置）。切分盈亏平衡：只有当节省的计算/显存超过集合通信延迟与 SM 争用代价时才值得完全切分。解码小 \(T\) 时通信启动延迟固定，往往主导；大 rank、大 TP、显存紧张时切分才划算。

**规则推导**：适配器的切片必须使 `slice(A)` 与 `slice(B)` 与基座 `W` 的切片满足 \(x_{local}W_{local}+s(x_{local}A_{local})B_{local}\) 的数学等价。一个容易漏的例外是 KV 头复制：当 \(p>H_{kv}\) 时，QKV 并行基座会复制 KV 头而不是继续切分，因此 LoRA \(B\) 的 KV 输出维必须按"每 rank 每头整份"计算，而不是简单 \(total/p\)，否则形状不匹配。

## 数值算例

取 \(d_{in}=d_{out}=4096,r=16,\text{bf16},p=4\)：

- 完整副本单层：\(A=16\times4096\times2=131072\) B，\(B=131072\) B，合计 262144 B（256 KiB）；
- 部分切分（A 复制、B 输出 1/4）：\(131072+32768=163840\) B；
- 完全切分：\(32768+32768=65536\) B（每 rank 为完整副本的 1/4）。
- 每 token 每 rank MACs：完整 131072，完全切分 32768，节省 98304 MACs/token。
- 解码 \(T=16\)：完全切分节省算力 \(16\times98304\times2=3.1457\times10^6\) FLOPs；在假设 100 TFLOP/s 有效算力下仅 0.0315 us，而一次集合通信启动延迟示例取 \(\alpha=2\) us，远大于节省；交叉点 \(T^*=\alpha F/[2(131072-32768)]\approx1017\) 个 token。因此中小批量解码下完全切分的通信延迟通常吃掉计算收益，除非显存是主要约束或批量足够大。
- 若完全切分额外通信负载为 \(T\cdot d_{out}\cdot2=16\times4096\times2=131072\) B。

以上由 `adapter.py::distributed_adapters` 断言核对；\(\alpha,F\) 为假设值。

## 机制与实现要点

- **按模块的有效并行组切分**：MoE 路由专家的权重并行度通常不是外层 `tp_size`；注意上下文 DP/EP 后，路由专家用 `moe_tp_size`，注意力投影用 `attn_tp_size`，其余用外层 `tp_size`。使用错误组的维度会导致缓冲过窄/过宽，在加载期或前向形状断言失败。
- **EP 本地专家**：专家只存在于拥有该专家的 rank。适配器加载时按本地专家块切分/丢弃远程专家键；同时 router 的 `topk_ids` 可能是全局 id（需在 kernel 前重映射为本地 id）或已是本地 id，取决于 MoE runner。缓冲键必须与之匹配，否则路由到错误专家。
- **DP attention 限制**：注意力 DP 会把 token 分散到不同 DP rank；LoRA 路由若只理解 DP-local 与 TP-global 布局，会要求约束（例如 attention TP/CP 组不能跨 DP 拆分），且某些内存池不支持跨 DP 的槽位协调与异步重叠加载，启动时直接拒绝配置。
- **跨 rank 一致性**：适配器 id 到槽位索引的映射必须所有 rank 一致；这与适配器显存卡的确定性槽位分配相耦合。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- `LoRAMemoryPool` 初始化时分别记录 `moe_tp_size/moe_tp_rank`、`attn_tp_size`、外层 `tp_size`；注释说明路由专家按 `moe_tp_size` 而非外层 `tp_size` 切分，并处理 EP 下本地专家 id 与全局 id 的差异（仅对使用本地 id 的 runner 且专家数可被 EP 整除时按本地切分）：`python/sglang/srt/lora/mem_pool.py:161-203`。
- `get_lora_B_shape`/`_dense_local_dim` 按有效 TP 组计算输出维；对 `qkv_proj` 在 `effective_tp_size > num_kv_heads` 时实现 KV 头复制规则：Q 分片加每 rank 两端 `head_dim` 的 K/V：`python/sglang/srt/lora/mem_pool.py:502-583`。
- `LoRAManager` 启动时校验 DP attention：若启用 LoRA 重叠加载且内存池不支持跨 DP 协调则报错；DP attention 要求 `attn_tp_size == 1` 且 `attn_cp_size == 1`（即 `--attn-dp-size == --tp-size`），并要求所选 LoRA 后端 `supports_dp_attention`：`python/sglang/srt/lora/lora_manager.py:95-145`。

## 失效模式与反例

- **各 rank 输出不一致**：槽位映射或适配器 id 在各 rank 不同；检查每 rank 的 uid→buffer 映射与批量排序逻辑。
- **加载期形状断言**：MoE 用了外层 TP 而非 `moe_tp_size`，或 `qkv_proj` 忽略 KV 头复制规则。
- **高 TP 下显存 OOM**：每 rank 复制完整适配器；需要完全切分（若实现支持）或降低 rank/减少并发适配器。
- **EP 下适配器静默缺失**：checkpoint 的专家命名与本地专家块不匹配，或远程专家键被丢弃后本地为空；验证加载日志与专家命名。
- **DP attention 组合启动失败**：不满足 TP/CP 约束或后端不支持 DP attention；这是显式拒绝而非可忽略警告。
- **小批量解码完全切分更慢**：算术节省远小于集合通信启动延迟；不能仅凭显存节省宣称性能提升。

## 未验证项与限制

本卡未测跨 TP/EP 的适配器性能，也不声明任何加速比；数值为参数化推导。SGLang 固定树没有 vLLM 式 `--fully-sharded-loras` 参数（旧 Wiki 的 vLLM 对照未在本地核验），因此不把"完全切分开关"归给 SGLang。不同 MoE runner/后端对全局/本地专家 id 的行为需按实际配置核对。

## 相关概念

- [Adapter Memory](adapter-memory.md)
- [Heterogeneous Adapter Batching](heterogeneous-batching.md)
- [Tensor Parallelism](../parallelism/tensor-parallelism.md)
- [Expert Parallelism](../parallelism/expert-parallelism.md)
- [Communication Metrics](../observability/communication-metrics.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.adapter-serving.distributed`（`knowledge/generic/mechanisms/adapter-serving/distributed-adapters.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
