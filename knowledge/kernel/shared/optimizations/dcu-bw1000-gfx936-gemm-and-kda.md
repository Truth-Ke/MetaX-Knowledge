---
type: Optimization
title: Hygon DCU BW1000 gfx936 Group GEMM 与 Flash KDA 分块优化记录（BoltOPs 历史配置蒸馏）
description: 蒸馏海光 DCU BW1000（gfx936）的 4 篇历史优化记录：Group GEMM 的偏移/分组/布局与 37 组测试形状、gfx936 group-gemm 与 flash-kda 的 BoltOPs 分块候选切换规律、Flash KDA 变长序列隔离与状态精度；全部为 reference_only 历史配置，无 BW1000 实机验收速度结论。
tags:
- task.optimization
- task.implementation
- topic.operators
- topic.performance
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: flash-kda-varlen
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw1000/flash-kda-varlen.md
  locator: all/dcu-bw1000/flash-kda-varlen.md
  role: reference
- key: gfx936-flash-kda
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw1000/gfx936-flash-kda.md
  locator: all/dcu-bw1000/gfx936-flash-kda.md
  role: reference
- key: gfx936-group-gemm
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw1000/gfx936-group-gemm.md
  locator: all/dcu-bw1000/gfx936-group-gemm.md
  role: reference
- key: group-gemm-bf16
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw1000/group-gemm-bf16.md
  locator: all/dcu-bw1000/group-gemm-bf16.md
  role: reference
aliases:
- dcu-bw1000-gfx936-gemm-and-kda
- Hygon BW1000 Group GEMM
- gfx936 group-gemm
- gfx936 flash-kda
- BW1000 KDA
- Hygon
- DCU
- BW1000
- gfx936
- hipprof
- BoltOPs
- 海光
platforms:
- dcu-bw1000
vendor: hygon
hardware_binding: vendor_specific
claims:
- id: gfx936-group-gemm-layout
  kind: doc
  section: Group GEMM 偏移、分组与布局
  scope:
    platforms:
    - dcu-bw1000
    vendor: hygon
  evidence:
  - group-gemm-bf16
  note: BF16；NT/NN/TN 按转置读取；每组逻辑 A[Mᵢ,K]×B[K,N]；offs int32 累积行不含起始零；均匀/偏斜分开；组 tile 前缀和后块号二分；零行跳过、超行数禁止写回；37 组测试形状；FP16/BF16 atol=0.1 rtol=0.01，OOM 不计通过；离线示例 [10,21,28]。
- id: gfx936-group-gemm-config
  kind: doc
  section: gfx936 group-gemm 分块候选（BoltOPs）
  scope:
    platforms:
    - dcu-bw1000
    vendor: hygon
  evidence:
  - gfx936-group-gemm
  note: 18 节：16 节 80cu/triton/batched_gemm_a16w16（B=16/56，TN/TT）+3 个 DEFAULT；DEFAULT_FALLBACK=true，M_LEQ_* 阈值 + any；默认 BM=128/BN=128/BK=32/GROUP_SIZE_M=1/8 warps/2 stages；小 M 用 BM=32/16/8、BN=64、BK=32/64/128、4 warps、1–2 stages，TT 小 M 常 BATCH_LAST_GRID=true；大 M 有 256×256；离线核对 M=129,N=128,K=33 网格 2×1。
- id: gfx936-flash-kda-config
  kind: doc
  section: gfx936 flash-kda 分块候选（BoltOPs）
  scope:
    platforms:
    - dcu-bw1000
    vendor: hygon
  evidence:
  - gfx936-flash-kda
  note: 6 阶段：fused_sigmoid_gating_recurrent、chunk_gla_fwd_o_gk、chunk_kda_inter_solve、chunk_kda_state_output_fused、kda_gate_chunk_cumsum、recompute_w_u_fwd；按阶段/B/T/H/K/V/dtype/varlen 精确匹配；含 config/dot_config/verify_config 回退链树（fallback_chain_T4_from_N=28、default_chain BV=16/1w/1s、default_tree BV=4/reuse_parent）；各阶段代表分块与离线核对。
- id: gfx936-flash-kda-varlen
  kind: doc
  section: Flash KDA 变长序列隔离与状态精度
  scope:
    platforms:
    - dcu-bw1000
    vendor: hygon
  evidence:
  - flash-kda-varlen
  note: BF16 [B,T,H,D] D=128；长度 271/512/963/4096/8192/16384，块长 16/32；cu_seqlens 时 B=1，每段独立 [H,D,D] 状态，空初态零；FP32 初态转 BF16 运算再转回；阶段门控前缀和/块内求解/跨块更新/输出；U/O/S_next 简化矩阵式仅核对分段依赖不含低精度舍入；离线核对末块 15/3 行与串状态反例 -3。
gaps:
- 4 篇源文档为固定快照 47faf935 的 reference_only 历史配置与说明，未在 BW1000/gfx936 目标机独立复验；所有分块候选都不是 BW1000 验收速度结论。
- BoltOPs 配置中的具体 CU 数、HIP/Triton 工具链与编译选项需目标机确认；缺键时必须回退保守路径并先对照逐元素结果与交错计时。
- group-gemm 测试表只给出形状与容差，未保留逐次计时/带宽；Flash KDA 的简化矩阵式用于核对分段依赖，未模拟低精度舍入。
---
# Hygon DCU BW1000 gfx936 Group GEMM 与 Flash KDA 分块优化记录（BoltOPs 历史配置蒸馏）

本卡蒸馏 DCU BW1000（gfx936）上 Group GEMM 与 Flash KDA 相关的 4 篇 **reference_only 历史记录**。配置来自 BoltOPs 参数整理，数字键是配置选择条件；**没有在 BW1000 验收的速度结论**，使用前需在目标机复核 CU 数、工具链与逐元素正确性。

## Group GEMM 偏移、分组与布局

- BF16；NT、NN、TN 分别按指定转置读取物理矩阵，每组以逻辑 `A[Mᵢ,K] × B[K,N]` 乘积作对照。`offs` 为 int32 累积行数，**不含起始零**；均匀与偏斜分布分开测。
- 调度：将所有组的 tile 数做前缀和，块号二分确定组后再求行列坐标；零行跳过，**超出实际行数禁止写回**；括号后的乘数表示整段按原序重复。
- **测试形状族**（每组分别跑 NT/NN/TN）：小组数 8/16/32/64/128（K=4096,N=14336, 行 32 重复；K=2048,N=8192/7168 等）；中等 64/128（行 128/512/4096 重复或混合）；斜偏 `16×4096×14336` 的 `(256,512,1024,2048)×4`、`(1024,2048,4096,8192)×8`；384 组家族覆盖 K=4096,N=28672、K=7168,N=40960、K=14336,N=4096、K=20480,N=7168 与 K=1024,N=4096，行分布含 `3×256,2×128`、`(15,256,31,1300)×96`、`(512,1024,4096,12288)×96`、`32768×1, 86×213, 85×170` 等。
- **判定与离线核对**：FP16/BF16 测试采用 `atol=0.1, rtol=0.01`，内存不足不能计为通过。令 `M=[1,2]`、`K=N=1`，A 按行 `[2,3,4]`，两组 B 为 5 与 7，`offs=[1,3]` → 拼接结果 `[10,21,28]`。

## gfx936 group-gemm 分块候选（BoltOPs）

- **配置规模**：共 18 节。16 节为 `80cu/triton/batched_gemm_a16w16/<BATCHED_GEMM-A16W16-...-TN|TT>`（覆盖 B=16/56、N/K 组合），另含 `80cu/triton/batched_gemm_a16w16/DEFAULT`、`triton/batched_gemm_a16w16/DEFAULT` 与 `triton/gemm_a16w16/DEFAULT`。batch 维网格顺序由 `BATCH_LAST_GRID` 控制，**不能改变矩阵逻辑布局**。
- **选择键与回退**：各节以 `DEFAULT_FALLBACK: true` + `M_LEQ_*` 阈值键选择，末尾提供 `any`；B=16 的 128 节族有 31 个键（`M_LEQ_1/7/8/15/16/31/32...`），B=56 节族使用 `M_LEQ_233/M_LEQ_234/any`，`triton/gemm_a16w16/DEFAULT` 使用 `M_LEQ_64/128/256/512/2048/any`。
- **默认与大形状**：默认/`any` 普遍为 `BLOCK_SIZE_M=128, BLOCK_SIZE_N=128, BLOCK_SIZE_K=32, GROUP_SIZE_M=1, num_warps=8, num_stages=2`；大 M 段出现 `256×256`（BK=64 或 128，GROUP_SIZE_M=4，2–3 stages）；`triton/gemm_a16w16/DEFAULT` 的 `M_LEQ_64` 为 `64×128×128, 4 warps, 2 stages`，`M_LEQ_2048` 与 `any` 为 `256×256×64`。
- **小 M 分支**：`M_LEQ_1/8` 常见 `BLOCK_SIZE_M=32`（个别 8/16）、`BLOCK_SIZE_N=64`、`BLOCK_SIZE_K=32/64/128`、4 warps、1–2 stages，部分带 `use_block_pingpong=true`；TT 小 M 分支常设 `BATCH_LAST_GRID=true`。B=56 的 `M_LEQ_234` 分支在 TN/TT 间差异明显（如 TT `256×256×32, GROUP_SIZE_M=4, 3 stages, pingpong=true, BATCH_LAST_GRID=true`；TN `128×256×64, BATCH_LAST_GRID=true`）。
- **离线核对**：默认批量 A16W16 为 BM=128、BN=128、BK=32、8 warps、2 stages；`M=129,N=128,K=33` 时网格 2×1，K 读两轮且第二轮仅 1 列有效。

## gfx936 flash-kda 分块候选（BoltOPs）

- **阶段划分**：`fused_sigmoid_gating_recurrent`、`chunk_gla_fwd_o_gk`、`chunk_kda_inter_solve`、`chunk_kda_state_output_fused`、`kda_gate_chunk_cumsum`、`recompute_w_u_fwd`；按阶段、B、T、H、K、V、dtype 与 varlen 精确匹配，重算 U/W、门控前缀和与状态输出分开选择。
- **选择键与回退**：`fused_sigmoid_gating_recurrent` 含 `config`（29 键，`default` 为 BV=32/1 warp；T=4,H=4,HV=16 → BV=32/4 warps；T=16,H=4,HV=16 → BV=16/1 warp；H=96/HV=96 → BV=64/4 warps/3 stages；H=12/HV=12 → 同左）、`dot_config`（102 键，dtype/K/V/T/N 大小精确匹配）与 `verify_config`（`fallback_chain_T4_from_N=28`，`default_chain_T4/T8` BV=16/1 warp/1 stage，`default_tree_T4/T8` BV=4/1 warp/1 stage/`reuse_parent=true`）。
- **各阶段代表值**：`chunk_gla_fwd_o_gk` 六键均 `BK=128,BV=128,num_warps=8`，T=512 用 1 stage，其余（含 varlen=True、B=4）2 stages；`chunk_kda_inter_solve` 六键均 `BK=32,num_warps=1`，T=8192（varlen True/False）与 T=512 用 2 stages，T=2048/4096 与 B=4 用 1 stage；`recompute_w_u_fwd` 均 `BK=64,BV=128,num_warps=4`，唯 T=2048 用 BV=64，B=4 用 1 stage，其余 2 stages；`chunk_kda_state_output_fused` 按 programs：24→BV=64/8w/2s，48→BV=128/16w/2s，B=4/96→BV=64/8w/1s；`kda_gate_chunk_cumsum` 按 T：512→BS=32/1w/1s，2048→BS=32/2w/1s，4096→BS=64/4w/1s，8192→BS=64/1w/2s，varlen 8192→BS=64/1w/2s，B=4→BS=64/4w/2s。
- **离线核对**：`recompute_w_u_fwd` 在 B=1、T=8192、H=24、K=V=128、BF16、varlen=False 时可试 `BK=64,BV=128,4 warps,2 stages`，K 分两块；改成变长输入原键失效，需重选。

## Flash KDA 变长序列隔离与状态精度

- BF16 输入 `[B,T,H,D]`，D=128；长度测试 271、512、963、4096、8192、16384，块长 16 或 32。传 `cu_seqlens` 时 B=1，每段拥有自己的 `[H,D,D]` 状态，空初态按零；FP32 初态在该参考路径转 BF16 运算，输出再按要求转回。
- 分阶段计时门控：前缀和、块内求解、跨块更新、输出。简化矩阵关系（Qd/Kd 为已施加衰减的查询/键，Kr 为恢复尺度的键，L 为块内逆变换，M 为因果权重，g 为块末以 2 为底的对数衰减）：

```text
U = L @ ((V - Kd @ S.T) * beta)
O = Qd @ S.T + M @ U
S_next = (Kr.T @ U + S.T * exp2(g)).T
```

- 只写有效行，状态增量以 FP32 累积；该式用于核对分段依赖，**未模拟低精度舍入**。
- **离线核对**：边界 `[0,271,1234]`、块长 32 时末块分别为 15、3 行。标量令 `L=Qd=Kd=Kr=M=beta=1`、`g=0,S=0,V=3` → `U=3,O=3,下一状态 3`；新序列 `V=0` 且零初态应有 `U=0`，若串用前一状态会得到 −3。
