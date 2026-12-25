---
type: Optimization
title: Hygon DCU BW200 MoE 与稀疏 MLA 优化记录（GLM5.3 / DSV4.1，gfx936 / DTK 25.04）
description: 汇总海光 DCU BW200 上 5 篇历史算子优化笔记：GLM5.3 与 DSV4.1 合成维度、MegaMoE 分组合并行数与独立校验、SwiGLU 二维网格、稀疏 MLA 打分与归约、GDN 单步状态更新；给出历史耗时/吞吐/正确性门槛，并保留 reference_only 与未在目标机复验的边界。
tags:
- task.optimization
- task.validation
- topic.operators
- topic.performance
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: bw200-megamoe
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw200/bw200-megamoe.md
  locator: all/dcu-bw200/bw200-megamoe.md
  role: reference
- key: bw200-moe-silu
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw200/bw200-moe-silu.md
  locator: all/dcu-bw200/bw200-moe-silu.md
  role: reference
- key: bw200-shapes
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw200/bw200-shapes.md
  locator: all/dcu-bw200/bw200-shapes.md
  role: reference
- key: bw200-sparse-mla
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw200/bw200-sparse-mla.md
  locator: all/dcu-bw200/bw200-sparse-mla.md
  role: reference
- key: bw200-state
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw200/bw200-state.md
  locator: all/dcu-bw200/bw200-state.md
  role: reference
aliases:
- dcu-bw200-moe-and-mla
- Hygon BW200 MoE MLA
- BW200 MegaMoE
- BW200 SwiGLU
- BW200 sparse MLA
- BW200 GDN state
- Hygon
- DCU
- BW200
- hipprof
- BoltOPs
- 海光
platforms:
- dcu-bw200
vendor: hygon
hardware_binding: vendor_specific
claims:
- id: bw200-shapes
  kind: doc
  section: DSV4.1 与 GLM5.3 合成负载维度
  scope:
    platforms:
    - dcu-bw200
    vendor: hygon
  evidence:
  - bw200-shapes
  note: prefill 4096 token；每 token topk 稀疏专家对+共享专家另算；W8A8 结构测试可用 FP32 核对索引，不能推定量化误差/吞吐；DSV4.1 与 GLM5.3 完整维度与离线核对 56623104/67108864 中间元素、34+11=45 层。
- id: bw200-megamoe
  kind: doc
  section: MegaMoE 分组合并行数与独立校验
  scope:
    platforms:
    - dcu-bw200
    vendor: hygon
  evidence:
  - bw200-megamoe
  note: 预热 2 次、HIP 事件 5 次启动；GLM5.3 25.931900→16.853603 ms（23.850→36.697 TFLOPS），DSV4.1 4.481454→3.999795 ms（32.346→36.241 TFLOPS）；GLM 224×114+64×113=32768 有效行补至 36864；DSV 3072/6144 有效行；组地址 512+384+2=898；误差界 0.001/0.01。
- id: bw200-swiglu
  kind: doc
  section: SwiGLU 门控乘法二维网格
  scope:
    platforms:
    - dcu-bw200
    vendor: hygon
  evidence:
  - bw200-moe-silu
  note: 预热 5 次、20 次启动；4096×6×2304 与 4096×8×2048；扁平 float4 1.45956×/1.45773× 被拒，2D float4 0.49285×/0.49596× 接受，最大绝对误差 3.814697266e-6；blockIdx.y=token×expert 对，x 每线程 4 项连续。
- id: bw200-sparse-mla
  kind: doc
  section: 稀疏 MLA 打分与加权归约
  scope:
    platforms:
    - dcu-bw200
    vendor: hygon
  evidence:
  - bw200-sparse-mla
  note: 预热 3 次、10 次启动；每组 64 头；DSV4.1 topk=512（K/V 512）、GLM5.3 topk=2048（K 512/V 256）；v1 仅并行加权输出，v2 增加块级分数与指数和归约；四组 v2/serial 0.024647/0.146456/0.029546/0.198102；屏蔽高分不入最大值/分母。
- id: bw200-gdn-state
  kind: doc
  section: GDN 单步状态更新
  scope:
    platforms:
    - dcu-bw200
    vendor: hygon
  evidence:
  - bw200-state
  note: 预热 5 次、20 次启动；GLM5.3 64 头、状态维 128、短卷积 4；o=Sᵀq、delta=v−Sᵀk、S′=beta S+k deltaᵀ；Batch1/8/64 Block128 相对 scalar 0.005455/0.013116/0.020615；单步解码不代表分块 prefill。
gaps:
- 5 篇源文档均为固定快照 47faf935 的 reference_only 历史汇总，环境记作 BW200、gfx936、DTK 25.04、HIP 6.1.25085，未在目标机独立复验。
- 各基准表缺少逐次时长，无法重算波动或置信区间；MegaMoE/SwiGLU/稀疏 MLA/GDN 的收益仅适用于原负载与实现。
- bw200-shapes 的 W8A8 结构测试可用 FP32 核对索引，不能据此推定量化误差或推理吞吐；合成输入为结构验证用途。
---
# Hygon DCU BW200 MoE 与稀疏 MLA 优化记录（GLM5.3 / DSV4.1，gfx936 / DTK 25.04）

本卡蒸馏 DCU BW200 上 MoE 与稀疏 MLA 相关 5 篇 **reference_only 历史优化记录**（BW200、gfx936、DTK 25.04、HIP 6.1.25085）。基准表保留历史汇总（缺逐次时长，不能重算波动），用于复测选型与正确性门槛，不是目标机验收结论。

## DSV4.1 与 GLM5.3 合成负载维度

- prefill 取 **4096 token**；每 token 产生 `topk` 个稀疏专家对，共享专家另算；W8A8 结构测试可用 FP32 核对索引，不能据此类推量化误差或吞吐。
- **DSV4.1-flash**：hidden 5120、layers 40、heads 64、head_dim 512、rope_head_dim 64、q_lora 1280、o_lora 1024、index_heads 32、index_head_dim 128、index_topk 512、experts 384、topk 6、shared_experts 1、moe_intermediate 2304。
- **GLM5.3-flash-w8a8**：hidden 4096、layers 45（34 线性注意力 + 11 稀疏注意力）、linear_heads 64、linear_head_dim 128、short_conv_kernel 4、q_lora 1536、kv_lora 512、v_head_dim 256、index_heads 32、index_head_dim 128、index_topk 2048、experts 288、topk 8、shared_experts 1、moe_intermediate 2048。
- **离线核对**：DSV `4096×6=24576` 个稀疏对 ×2304 = **56623104** 个中间元素；GLM `4096×8=32768` 对 ×2048 = **67108864**；34+11=45 层。

## MegaMoE 分组合并行数与独立校验

- 基准配置：预热 2 次、HIP 事件计 5 次启动；历史汇总缺逐次时长。FP32 结构实验：GLM5.3 H=4096、I=2048、288 专家、32768 有效行补至 36864，合并为两个连续等步长批次；DSV4.1 H=5120、I=2304、384 专家分到 8 分区，本地 48 专家各 64 行补至 128。按专家遍历作基线。
- **GLM5.3 结果**：per-expert `hipblasSgemm` loop 25.931900 ms / 23.850 TFLOPS（baseline）→ two contiguous strided-batched groups 16.853603 ms / 36.697 TFLOPS（accepted）。**DSV4.1 结果**：per-expert 4.481454 ms / 32.346 TFLOPS → contiguous strided-batched group 3.999795 ms / 36.241 TFLOPS（accepted）。
- **输入与误差界**：GLM 每专家占 128 行，前 224 个各 114 有效行，另 64 个各 113 行（`224×114+64×113=32768`）；DSV 每专家有效 64 行（第二表有效行 3072/6144，报告吞吐区分填充）。完整输出对照基线最大绝对误差 ≤0.001，独立 CPU 抽样 ≤0.01。
- **离线核对**：列主序、每组 128×4，组号 1、行 2、列 3 的零起始地址为 `512+384+2=898`；若算成 900 是重复加了行号。独立参考不要把行号同时加到专家起点与列内偏移。

## SwiGLU 门控乘法二维网格

- 基准配置：预热 5 次、HIP 事件计 20 次启动。`blockIdx.y` 表示 token 与专家对，x 方向每线程连续处理 4 项，剩余项标量处理；扁平向量化仍需逐线程做行号除法与余数，可能更慢。
- 两组 shape **4096×6×2304** 与 **4096×8×2048**，最大绝对误差均为 **3.814697266e-6**：
  - 第一组：scalar 0.765904 ms / 887.16 GB/s（1.0000 baseline）→ flat `float4` 1.117883 ms / 607.82 GB/s（1.45956 rejected）→ 2D `float4` **0.377476 ms / 1800.06 GB/s（0.49285 accepted）**。
  - 第二组：scalar 0.893974 ms / 900.82 GB/s（1.0000）→ flat `float4` 1.303169 ms / 617.96 GB/s（1.45773 rejected）→ 2D `float4` **0.443379 ms / 1816.29 GB/s（0.49596 accepted）**。
- **输入与离线核对**：每行先 gate 后 up 两段连续数据，行间不重置 xorshift 生成；结果 `g/(1+exp(-g))×u`，参考容差 `2e-5 + 2e-5×|ref|`。`0.377476/0.765904≈0.493`、`1.117883/0.765904≈1.46`；首值 `((0x4619/32768)-1)*6`。

## 稀疏 MLA 打分与加权归约

- 基准配置：预热 3 次、HIP 事件计 10 次启动；每组 64 头。DSV4.1 的 K/V 宽 512、选 512 项；GLM5.3 的 K 宽 512、V 宽 256、选 2048 项。v1 只并行化加权输出，v2 还以块为单位归约分数与指数和；先定位真正占时的阶段。
- 历史汇总（ms，v2/serial）：DSV4.1 B1 27.522949 → v1 10.322827 → v2 0.678344（**0.024647**）；B8 29.115362 → 12.290404 → 4.264128（**0.146456**）；GLM5.3 B1 78.117172 → 43.009739 → 2.308070（**0.029546**）；B8 81.655434 → 48.147942 → 16.176106（**0.198102**）。
- **输入与判定**：批量 1 或 8、KV 长 65536；Q `[B,64,512]`，K/V 同批共享 `[B,65536,512]` 与 `[B,65536,Dv]`；value 尺度 Q/K/V 依次 0.20/0.08/0.10；选下标 `(j*1315423911+b*2654435761)%65536`；分数点积 `/sqrt(512)` 后对选中项稳定 softmax 并加权 V；容差 `2e-5 + 2e-5×|ref|`。
- **离线核对**：只保留位置 `[0,2]`，分数 `[0,99,0]`、值 `[2,100,4]` → 输出应为 3；被屏蔽的高分不得进入最大值或分母；`0.678344/27.522949≈0.02465`。

## GDN 单步状态更新

- 基准配置：预热 5 次、HIP 事件计 20 次启动；GLM5.3 64 头、状态维 128、短卷积核宽 4。先读旧状态求 `o=Sᵀ q`、`delta=v−Sᵀ k`，再更新 `S′=beta·S + k·deltaᵀ`；单步解码不代表分块 prefill。
- 历史汇总（scalar vs Block128，accepted）：Batch1 9.198384 → 0.050175 ms（**0.005455**）；Batch8 9.506052 → 0.124679 ms（**0.013116**）；Batch64 37.943073 → 0.782207 ms（**0.020615**）。
- **输入与离线核对**：状态 `S[batch,64,128,128]` 最后两轴依次为键维、值维；各张量独立线性生成，S 尺度 0.10，q/k/v 尺度 0.20；每头 `beta=0.75+0.20×((j mod 8)/7)`，逐步 FP32 舍入；用非对称矩阵检查转置方向。一维 `S=2,q=3,k=1,v=5,beta=0.5` → 输出 6、delta 3、新状态 4；先更新再算输出会错得 12。
