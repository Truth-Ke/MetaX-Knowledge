---
type: Guide
title: Biren BR106M vLLM 服务调优与拓扑约束（MoE rank 序 / TP4 设备映射 / GLM 调优）
description: 整理 Biren BR106M（壁仞，BirenSUPA 1.10）3 篇 vLLM 0.16.0 reference_only 历史记录：Qwen3-30B-A3B MoE 设备端路由还原与固定顺序累加（旧实现 0.125→0.25 偏差）、Qwen3-32B TP4 设备映射与 near-tie 0.1875 判定、GLM-4-9B-0414 rejected 调优进展；全部未在当前目标机复验，状态与阈值仅作历史参考。
tags:
- task.optimization
- task.validation
- topic.parallelism
- topic.model_serving
- topic.precision
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: qwen3-30b-a3b-moe-rank-order
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/qwen3-30b-a3b-moe-rank-order.md
  locator: vllm/biren-br106m/qwen3-30b-a3b-moe-rank-order.md
  role: reference
- key: qwen3-32b-tp4-device-mapping
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/qwen3-32b-tp4-device-mapping.md
  locator: vllm/biren-br106m/qwen3-32b-tp4-device-mapping.md
  role: reference
- key: tune-glm-4-9b-0414-biren-br106m-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/tune-glm-4-9b-0414-biren-br106m-tp1.md
  locator: vllm/biren-br106m/tune-glm-4-9b-0414-biren-br106m-tp1.md
  role: reference
aliases:
- Biren
- BR106M
- BirenSUPA
- supa-cpp
- brcc
- 壁仞
- biren-br106m-serving-tuning-and-topology
- BR106M MoE rank 序
- BR106M TP4 设备映射
platforms:
- biren-br106m
vendor: biren
hardware_binding: vendor_specific
claims:
- id: biren-topology-common-env
  kind: doc
  section: 公共运行环境与判定边界
  scope:
    platforms:
    - biren-br106m
    vendor: biren
    framework: vllm
  evidence:
  - qwen3-30b-a3b-moe-rank-order
  - qwen3-32b-tp4-device-mapping
  - tune-glm-4-9b-0414-biren-br106m-tp1
- id: biren-topology-moe-rank-order
  kind: code
  section: Qwen3-30B-A3B MoE 路由还原
  scope:
    platforms:
    - biren-br106m
    vendor: biren
    framework: vllm
  evidence:
  - qwen3-30b-a3b-moe-rank-order
- id: biren-topology-tp4-device-mapping
  kind: doc
  section: Qwen3-32B TP4 设备映射与近似判定
  scope:
    platforms:
    - biren-br106m
    vendor: biren
    framework: vllm
  evidence:
  - qwen3-32b-tp4-device-mapping
- id: biren-topology-glm-tuning
  kind: doc
  section: GLM-4-9B-0414 调优进展记录
  scope:
    platforms:
    - biren-br106m
    vendor: biren
    framework: vllm
  evidence:
  - tune-glm-4-9b-0414-biren-br106m-tp1
- id: biren-topology-gaps
  kind: doc
  section: 复测缺口
  scope:
    platforms:
    - biren-br106m
    vendor: biren
    framework: vllm
  evidence:
  - qwen3-30b-a3b-moe-rank-order
  - qwen3-32b-tp4-device-mapping
  - tune-glm-4-9b-0414-biren-br106m-tp1
gaps:
- 全部 3 篇为 reference_only 历史记录，尚未在当前目标机复验；MoE 与 TP4 两篇未测吞吐收益或图模式，GLM 调优为 rejected 进展记录。
- Qwen3-30B-A3B 新实现多处同时变化未隔离单一根因；固定归约顺序只约束该分支，最大组长仍有标量同步；单次精确一致不保证长期确定性。
- Qwen3-32B 原容器仅映射 /dev/biren-m；修正配置后只核对离线计划、未重新占卡实跑；near-tie 阈值 0.20 不调宽，其他输入不满足时保留失败。
- GLM-4-9B-0414 基线 15.2769 tok/s 明显偏低，第二级准确率 0.48→0.44 超过 0.02 上限回退；仅 2 次尝试、无终验配对。
- 镜像摘要仅标识配置；冻结 CPU FP32 参考在目标执行之外计算，跨 cold start 的确定性需多次复验。
---

# Biren BR106M vLLM 服务调优与拓扑约束（MoE rank 序 / TP4 设备映射 / GLM 调优）

> 边界声明：本卡整理 3 篇 reference_only 历史记录（源快照 `wopeizl/knowledge@47faf935`），包含 MoE 路由还原与精度复验、TP4 设备映射与 near-tie 判定、以及一篇 rejected 调优进展；尚未在当前目标机独立复验，未测吞吐收益或图模式，状态不能替代当前验收。

## 公共运行环境与判定边界

- 公共栈（`qwen3-30b-a3b-moe-rank-order` 与 `qwen3-32b-tp4-device-mapping`）：单机壁仞 Biren BR106M 四卡，TP4、PP1、DP1，全量 BF16，eager，最大上下文 4096；Biren 26.06.01，vLLM 与 vllm_br 0.16.0，`torch 2.9.0+cpu` 配 `torch_br 1.8.7`，Transformers 4.57.1；设备为 SUPA，冻结的 CPU FP32 参考在目标执行之外计算。
- 评估范围：两篇均为预置适配代码的服务复验，未测吞吐收益或图模式；启动配置只能证明指定了入口，逐 worker 加载路径、权重布局、forward 签名与不支持形状的拒绝行为需额外核实。
- 调优记录（`tune-glm-4-9b-0414-biren-br106m-tp1`）：Biren BR106M TP1，vLLM 0.16.0，PyTorch 2.9.0+cpu，镜像 `sha256:46a9f927f42d743c52b5348a10dbe8861845606f91ad3189ecd64863886e421b`；GLM-4-9B-0414；128 个随机请求、并发 32、输入 1024/输出 128、seed 127，准确率 0.48（24/50）；状态 rejected（仅 2 次尝试、无终验配对）。
- 判定口径：精度判定使用冻结 CPU FP32 参考与贪心对比；近似并列（near-tie）只在原始判据下接受（见下），不满足时保留失败、不调宽阈值；调优判定记录噪声阈值 0.1433 与准确率下降上限 0.02。

## Qwen3-30B-A3B MoE 路由还原

- 模型配置：Qwen3-30B-A3B-Instruct-2507，48 层、隐藏维 2048、128 个专家、每 token 选 8 个、无共享专家；批处理上限 32 序列 / 512 token，显存利用率 0.90；TP4、PP1、DP1、全量 BF16、eager、最大上下文 4096。
- 精度偏差：旧实现把专家编号复制到主机并按专家循环。相同实现两次执行第二题时，第二个 token 的目标首选与参考 token 的对数概率差由 **0.125** 变为 **0.25**，越过严格小于 0.20 的判据；后一次目标首选为逗号、参考为句号。不能只保留第一次成功。
- 设备端路由与固定顺序累加：新实现把门控与专家计算留在设备。输入按 token 展平，用 FP32 线性层、softmax、top-k 计算路由并按模型要求归一化；设分配数 `N = token 数 × k`，原分配位置 `i` 对应 token `i // k`、排名 `i % k`；以 `expert_id × (N+1) + i` 为整数键排序，同一专家内按 `i` 唯一排序；按专家计数、以该专家起始偏移计算组内行号，再以最大组长补齐；紧凑权重预转为 `[专家, 输入, 输出]`，两次 FP32 bmm 中间执行 `SiLU(gate) × up`；用唯一写入位置的 `index_copy_` 还原槽位，按原排名依次加权相加，最后转回 BF16。
- 通信与契约：保留原生 QKV，关闭融合 allreduce，启用 FP32 allreduce；空输入返回空结果；其他路由契约或非 softmax 评分显式报错；最大组长读取仍有标量同步，路由偏斜时需核对补齐内存；固定归约顺序只约束此分支，无法消除 top-k 并列、设备矩阵乘或跨卡通信中的全部差异；多处实现同时变化，**未隔离出单一根因**。
- 缩例与真机复验：独立构造的两专家缩例中，按 token/排名排列的专家编号 `[1,0,0,1]`、各组补齐长度 2，排序后槽位输出 `[10,20,30,40]`；逆映射 `inverse == [2,0,1,3]`，按原排名加权结果 `[0.75*v0+0.25*v1, 0.5*v2+0.5*v3] == [25,30]`；若直接按排序位置加权，第一项会出错。真机贪心输入 `The capital of France is` 的目标与参考前四项均为 `[12095,13,576,6722]`；`The largest planet in our solar system is` 前四项均为 `[49689,13,1084,702]`；两题首步 Top-5 各重叠 5 项，无需近似判定；健康、就绪、模型 ID、普通请求、流式结束和参考比对均通过。再次迁移时用同一参考多次冷启动，逐次记录首个分歧位置和概率差；单次精确一致不能保证长期确定性。

## Qwen3-32B TP4 设备映射与近似判定

- 模型与容器约束：Qwen3-32B 全量 64 层稠密模型；原容器只传入管理节点 `/dev/biren-m`，即使 `SUPA_VISIBLE_DEVICES` 中有四个编号，也不能由此推定容器可访问四个计算节点。每个选中的物理卡都要有独立的 `--device` 映射，同时保留管理节点和只读驱动挂载；直接运行和打包配置都要检查实际生成的参数。
- 模型适配与验证边界：模型适配通过 `PYTHONPATH` 加载，保留原生 QKV 与 embedding，非 QKV 线性层、输出头和门控 MLP 使用 FP32 计算；启动配置只能证明指定了入口，逐 worker 加载路径、权重布局、forward 签名及不支持形状的拒绝行为需额外核实。原始真机服务六项检查通过；修正启动配置后仅核对了离线计划，没有在该轮重新占卡实跑，不能把原输出标成修订后独立启动的观测。
- 设备映射断言：对卡号 `[0,2,4,6]`，生成的参数应含五个节点 `/dev/biren-m` 与 `/dev/biren/card_{0,2,4,6}`，不能把 2、4、6 重编号为 1、2、3；映射测试与精度测试分别判定。
- 近似判定（Qwen3-32B）：输入 `The capital of France is`，CPU 参考前四项 `[12095,13,3555,374]`，目标 `[12095,13,220,3007]`，从零开始的第 2 位发生分歧；目标首选 220 的对数概率为 `-1.807228446006775`，参考 3555 在目标 top-5 内、对数概率为 `-1.994728446006775`，差值 `0.1875` 符合原 near-tie 判据（`0.1875 < 0.20` 且非 `0.20 < 0.20`）；此题不能记作四项完全一致。输入 `The largest planet in our solar system is`，两端前四项均为 `[49689,13,1084,374]`；不满足原近似条件时保留失败，不调宽阈值。

## GLM-4-9B-0414 调优进展记录

- 负载与基线：GLM-4-9B-0414，在 Biren BR106M TP1 上以 vLLM 0.16.0 / PyTorch 2.9.0+cpu、镜像 `sha256:46a9f927f42d743c52b5348a10dbe8861845606f91ad3189ecd64863886e421b` 运行；128 个随机请求、并发 32、输入 1024/输出 128、seed 127，基线中位数仅 **15.2769 tok/s**，准确率 0.48（24/50）。
- 候选与结果：候选 `max-num-seqs=32` 中位数 **187.6620 tok/s**（约 12.28× 基线，记录增益 1128%），准确率保持 0.48；噪声阈值记录为 0.1433。再叠加 `max-num-batched-tokens=8192` 时中位数 **201.3460 tok/s**，但准确率降到 0.44（下降 0.04，超过 0.02 上限），判定 `accuracy_gate` 并回退。
- 状态与复测：该轮只有 2 次尝试、无终验配对，状态 rejected；基线吞吐异常低，复测前须核对基线默认序列上限与模型加载配置，不能直接外推。187.6620 / 15.2769 ≈ 12.284 虽高于 0.1433 噪声阈值，但第二级准确率下降使整轮不可作为 accepted 收益。

## 复测缺口

- 全部 3 篇为 reference_only 历史记录，尚未在当前目标机复验；MoE rank 序与 TP4 设备映射两篇为服务复验，未测吞吐收益或图模式；GLM 调优为 rejected 进展记录。
- Qwen3-30B-A3B 新实现多处同时变化，未隔离单一根因；固定归约顺序只约束该分支；最大组长仍有标量同步，路由偏斜时需核对补齐内存；单次精确一致不能保证长期确定性。
- Qwen3-32B 原容器仅映射管理节点 `/dev/biren-m` 的问题需在每卡 `--device` 映射、管理节点与只读驱动挂载下重验；修正配置后只做了离线计划核对，未重新占卡实跑。
- Qwen3-32B 的 near-tie 判定严格保留 `0.20` 阈值与对数概率差 0.1875 的记录方式，不调宽阈值；其他输入不满足条件时保留失败。
- GLM-4-9B-0414 基线 15.2769 tok/s 明显偏低，需先核对基线服务参数与模型加载配置；第二级准确率从 0.48 降到 0.44 超过 0.02 上限必须回退；无终验配对，不能外推。
