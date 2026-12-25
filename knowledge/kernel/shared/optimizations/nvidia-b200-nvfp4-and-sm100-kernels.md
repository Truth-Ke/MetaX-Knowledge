---
type: Optimization
title: NVIDIA B200 NVFP4 缩放与 SM100 Kernel 优化边界（6 篇历史笔记：分块指数、Gated DeltaNet、MoE padding、稀疏 MLA）
description: 汇总 NVIDIA B200 / SM100 的 6 篇历史优化笔记：四类低精度矩阵负载与理想耗时口径、NVFP4 E2M1 半字节/16 项共享缩放与 E4M3 变体边界、FlashAttention 分块指数修正、Gated DeltaNet 仿射分段合成、小 M 专家分组与门控融合、稀疏 MLA 索引与掩码；全部为 reference_only 历史参考并附离线手算核对。
tags:
- task.optimization
- task.design
- topic.precision
- topic.operators
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: nvfp4-workloads
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/nvidia-b200/nvfp4-workloads.md
  locator: all/nvidia-b200/nvfp4-workloads.md
  role: reference
- key: sm100-exp-correction
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/nvidia-b200/sm100-exp-correction.md
  locator: all/nvidia-b200/sm100-exp-correction.md
  role: reference
- key: sm100-gated-delta
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/nvidia-b200/sm100-gated-delta.md
  locator: all/nvidia-b200/sm100-gated-delta.md
  role: reference
- key: sm100-moe-padding
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/nvidia-b200/sm100-moe-padding.md
  locator: all/nvidia-b200/sm100-moe-padding.md
  role: reference
- key: sm100-nvfp4-blocks
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/nvidia-b200/sm100-nvfp4-blocks.md
  locator: all/nvidia-b200/sm100-nvfp4-blocks.md
  role: reference
- key: sm100-sparse-index
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/nvidia-b200/sm100-sparse-index.md
  locator: all/nvidia-b200/sm100-sparse-index.md
  role: reference
aliases:
- nvidia-b200-nvfp4-and-sm100-kernels
- NVIDIA B200 NVFP4
- SM100 NVFP4 blocks
- SM100 exp correction
- SM100 gated delta
- SM100 MoE padding
- B200 sparse MLA
- NVIDIA
- B200
- Blackwell
- SM100
- TMEM
- NVFP4
- NCU
platforms:
- nvidia-b200
vendor: nvidia
hardware_binding: vendor_specific
claims:
- id: b200-nvfp4-workloads
  kind: doc
  section: 四类低精度矩阵负载与理想耗时口径
  scope:
    platforms:
    - nvidia-b200
    vendor: nvidia
  evidence:
  - nvfp4-workloads
  note: M/N/K 逻辑维、L 批数；末列为赛题理想耗时非实测/阈值；变长分组缺具体 M 不可复原工作量；按有效乘加计，门控双矩阵乘两个乘积；四类负载表（GEMV/GEMM/gated dual/grouped）与离线核对 2×128×4096×7168=7516192768、2.354/4.708=0.5。
- id: b200-nvfp4-blocks
  kind: doc
  section: NVFP4 打包与缩放边界
  scope:
    platforms:
    - nvidia-b200
    vendor: nvidia
  evidence:
  - sm100-nvfp4-blocks
  note: E2M1 4 位/项，NVFP4 每 16 项共享缩放；明确半字节次序、尺度 dtype、全局因子；E4M3FN/E4M3FNUZ/UE4M3 不可混用；不混 MXFP4 32 项 UE8M0；内积分别取 A/B 组尺度并在组间合并前乘回；离线核对 17 项解码、尺度 [2,3] 点积 35 vs 34、decode(15)=-6。
- id: b200-exp-correction
  kind: doc
  section: FlashAttention 分块指数与修正
  scope:
    platforms:
    - nvidia-b200
    vendor: nvidia
  evidence:
  - sm100-exp-correction
  note: 先界定输入区间与最大误差再分派硬件特殊函数/软件近似；按块减最大值；旧分母与加权和按 exp(m_old−m_new) 修正；空块不改状态；避免 wargroup 指数阶段碰撞；离线核对 [0,ln(4)]/[8,3]→0.25 修正、分子 5/分母 1.25→输出 4、exp2 需乘 log2(e)。
- id: b200-gated-delta
  kind: doc
  section: Gated DeltaNet 递推依赖与分块并行
  scope:
    platforms:
    - nvidia-b200
    vendor: nvidia
  evidence:
  - sm100-gated-delta
  note: 每段仿射 S′=AS+B 时先段内变换再按时间前缀合成；第二段 A 作用于第一段 A/B；仅证明线性条件时使用，输入依赖非线性需另推；离线核对 2→10 与交换顺序→1、compose (3,1)(2,-4)=(6,-2)/(2,-4)(3,1)=(6,-11)。
- id: b200-moe-padding
  kind: doc
  section: 小 M 专家分组与门控融合
  scope:
    platforms:
    - nvidia-b200
    vendor: nvidia
  evidence:
  - sm100-moe-padding
  note: 统计每专家有效行与 BM 补齐行；零行跳过、热点专家按行拆块；保留逆置换加权合并同 token 多路贡献；双投影共享输入但完整 K 归约后才施加 SiLU/up/路由权重；同步增或无效行多时试小 BM；离线核对 [0,1,63,65] BM64 4 块 256 计算行/129 有效、BM32 6 块 192 计算行。
- id: b200-sparse-mla-index
  kind: doc
  section: 稀疏 MLA 索引与掩码
  scope:
    platforms:
    - nvidia-b200
    vendor: nvidia
  evidence:
  - sm100-sparse-index
  note: 区分候选检索/因果截断/稀疏页映射/实际注意力；无效下标先屏蔽再算地址；明确 top-k 返回 token 或块号、重复、窗口/sink；索引器与 attention 分开计时并保留端到端；离线核对页表 [2,0,3]、候选 [3,4,0,-1]→逻辑 [3,0] 物理 [1,4]、等分 [2,6] 输出 4。
gaps:
- 6 篇笔记为固定快照 47faf935 的 reference_only 历史参考，未在 B200/SM100 目标机独立复验，也没有实测吞吐或验收结论。
- nvfp4-workloads 最后一列为赛题提供的理想耗时，不是实测值或验收阈值；变长分组缺少各组具体 M 时无法复原工作量。
- NVFP4 接口的尺度 dtype/全局因子与半字节次序需以目标库/指令文档复核；E4M3FN/E4M3FNUZ/UE4M3 不可按同一字节表解释。
---
# NVIDIA B200 NVFP4 缩放与 SM100 Kernel 优化边界（6 篇历史笔记：分块指数、Gated DeltaNet、MoE padding、稀疏 MLA）

本卡整理 NVIDIA B200（SM100）上低精度与稀疏/递推 kernel 的 6 类边界条件。内容为固定快照的 **reference_only 历史笔记**，每节附离线手算核对；未在 B200 上独立复验，不作性能承诺。

## 四类低精度矩阵负载与理想耗时口径

- `M/N/K` 指逻辑矩阵维度，`L` 为批数；各表最后一列是**赛题提供的理想耗时，不是实测值或验收阈值**；变长分组缺具体 M 时不能复原工作量；按实际有效乘加量统计，门控双矩阵乘有两个乘积。
- **批量 GEMV**（M,K,L→理想 μs）：`7168,16384,1→8.622`；`4096,7168,8→17.275`；`7168,2048,4→4.317`。
- **矩阵乘**（M,N,K,L=1→理想 μs）：`128,7168,16384→8.994`；`128,4096,7168→2.354`；`128,7168,2048→1.333`。
- **门控双矩阵乘**（M,N,K,L=1→理想 μs）：`256,4096,7168→4.708`；`512,4096,7168→8.714`；`256,3072,4096→2.125`；`512,3072,7168→6.535`。
- **分组矩阵乘**：groups=8,N=4096,K=7168（M 可变未给）→18.833；groups=8,N=7168,K=2048（M 未给）→10.667；groups=2,N=3072,K=4096,M=[192,320]→2.406；groups=2,N=4096,K=1536,M=[128,384]→1.525。
- **离线核对**：GEMM M=128,N=4096,K=7168,L=1 按每次乘加两次运算计 `2×128×4096×7168=7516192768`；若假设实测 4.708 μs，理想 2.354 μs 与其比值为 0.5。

## NVFP4 打包与缩放边界

- E2M1 每项 4 位，按本 NVFP4 接口**每 16 项共享缩放**；先明确半字节次序（低半字节先读）、实际尺度 dtype 与是否另有全局因子。
- **E4M3FN、E4M3FNUZ、无符号 UE4M3 不可按同一字节表解释**；不要混用 MXFP4 的 32 项 UE8M0 分组。
- 做内积时分别取 A、B 的组尺度，组间合并前先乘回。
- **离线核对**：低半字节先读；17 个编码 `2` 代表 17 个正 1，最后高半字节为无效值；尺度 `[2,3]` 与全 1 做点积得 `16×2 + 1×3 = 35`，单一组会错得 34。E2M1 解码表 `(0,.5,1,1.5,2,3,4,6)`、符号位 8；`decode(15) = -6`。

## FlashAttention 分块指数与修正

- 将指数计算分配给硬件特殊函数和软件近似路径前，先界定输入区间与最大允许误差。
- 按块减去最大值；旧分母和加权和都按 `exp(m_old − m_new)` 修正；空块不改变状态；避免不同 warpgroup 的指数阶段碰撞；额外修正工作须计入关键路径。
- **离线核对**：得分 `[0, ln(4)]`、值 `[8,3]` 分块处理，新最大值使旧状态乘 0.25；分子 5、分母 1.25，输出 **4**；用 `exp2` 时必须乘 `log2(e)`。

## Gated DeltaNet 递推依赖与分块并行

- 若每段都能表示为同一状态空间上的仿射变换 `S′=A·S+B`，先求段内变换，再按时间顺序做前缀合成；第二段的 A 同时作用于第一段的 A 和 B。
- **只在证明线性条件成立时使用**；输入依赖的非线性状态更新需单独推导。
- **离线核对**：初值 2，先乘 3 加 1，再乘 2 减 4，应得 `((2×3+1)×2)−4 = 10`；交换两段顺序会得到 1。`compose((3,1),(2,-4))=(6,-2)`；`compose((2,-4),(3,1))=(6,-11)`。

## 小 M 专家分组与门控融合

- 先统计每专家有效行数与按 BM 补齐后的行数；零行跳过，热点专家按行拆块；保留逆置换，把同一 token 的多路贡献加权合并。
- 双矩阵投影可以共享输入，**只有完整 K 归约后才施加 SiLU、乘 up 和路由权重**；同步增加或无效行过多时尝试较小 BM。
- **离线核对**：专家行数 `[0,1,63,65]`，BM=64 时共 0+1+1+2=**4 块**（BM 补齐 256 计算行，仅 129 有效行）；BM=32 时为 0+1+2+3=**6 块**、**192** 计算行；需按有效工作比较（`rows(64)=256, rows(32)=192`）。

## 稀疏 MLA 索引与掩码

- 区分**候选检索、因果截断、稀疏页映射和实际注意力**；无效下标先屏蔽再算地址。
- 必须明确 top-k 返回 token 还是块编号、索引是否重复、是否带窗口或 sink；索引器与 attention 分开计时，同时保留端到端结果。
- **离线核对**：逻辑长度 5、页长 2、页表 `[2,0,3]`；查询位置 3，候选 `[3,4,0,−1]`；屏蔽未来与无效项后逻辑位置 `[3,0]`，物理位置 `[1,4]`；等分值 `[2,6]` 的注意力输出为 **4**。`physical = [pages[i//2]*2+i%2 for i in [3,4,0,-1] if 0<=i<=3] == [1,4]`。
