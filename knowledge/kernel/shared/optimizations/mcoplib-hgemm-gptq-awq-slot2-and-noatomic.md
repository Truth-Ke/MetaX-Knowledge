---
type: Optimization
title: 'mcoplib hgemm_gptq / AWQ：16 KiB SMEM singular-even 双内核、Slot-2 反量化与 no-atomic 路由'
description: 'mcoplib@39511c53 的 MACA 原生 W4/W8 权重反量化 GEMM：singular(PAD_SLICE_K=40) 与 even(DOUBLE_PAD_SLICE_K=72) 的 16 KiB 静态 SMEM 映射、CVT_B*TOF32 + pk_fma_f32 + 手工 RNE f32x2_cvt_bf16x2 的 Slot-2 VALU/MMA 竞争、gptq_prefer_no_atomic 精确阈值与 3-launch ~3.8us 开销、split-K FP32 atomic 相消 2^-13 偏差、PEUS=416 调度，以及休眠 AWQ 128x32x128 与 legacy AWQ 兼容入口；纠正 mcoplib/docs/hgemm_gptq_analysis.md 过时判据；status draft，无上机复测。'
tags:
- task.optimization
- task.design
- task.debugging
- topic.quantization
- topic.performance
- topic.hardware
- topic.precision
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: mcoplib-hgemm-header
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/hgemm_gptq.h#L1-L65
  locator: op/vllm/quantization/gptq/hgemm_gptq.h
  role: implementation
- key: mcoplib-hgemm-constants
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/hgemm_gptq.h#L182-L198
  locator: op/vllm/quantization/gptq/hgemm_gptq.h
  role: implementation
- key: mcoplib-hgemm-cvt
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/hgemm_gptq.h#L200-L220
  locator: op/vllm/quantization/gptq/hgemm_gptq.h
  role: implementation
- key: mcoplib-hgemm-tilemgr
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/hgemm_gptq.h#L223-L347
  locator: op/vllm/quantization/gptq/hgemm_gptq.h
  role: implementation
- key: mcoplib-hgemm-dequant
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/hgemm_gptq.h#L435-L661
  locator: op/vllm/quantization/gptq/hgemm_gptq.h
  role: implementation
- key: mcoplib-hgemm-zeros
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/hgemm_gptq.h#L663-L690
  locator: op/vllm/quantization/gptq/hgemm_gptq.h
  role: implementation
- key: mcoplib-hgemm-writec
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/hgemm_gptq.h#L1116-L1129
  locator: op/vllm/quantization/gptq/hgemm_gptq.h
  role: implementation
- key: mcoplib-hgemm-even
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/hgemm_gptq.h#L1508-L1510
  locator: op/vllm/quantization/gptq/hgemm_gptq.h
  role: implementation
- key: mcoplib-hgemm-dispatch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/hgemm_gptq.h#L3660-L3932
  locator: op/vllm/quantization/gptq/hgemm_gptq.h
  role: implementation
- key: mcoplib-hgemm-launch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/hgemm_gptq.h#L3743-L3861
  locator: op/vllm/quantization/gptq/hgemm_gptq.h
  role: implementation
- key: mcoplib-qgemm
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/q_gemm.cu#L1567-L1664
  locator: op/vllm/quantization/gptq/q_gemm.cu
  role: implementation
- key: mcoplib-qgemm-chunks
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/q_gemm.cu#L1687-L1702
  locator: op/vllm/quantization/gptq/q_gemm.cu
  role: implementation
- key: mcoplib-awq-hgemm
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/awq/Hgemm_nn_128x32x128_8m1n8k_awq.hpp#L109-L360
  locator: op/vllm/quantization/awq/Hgemm_nn_128x32x128_8m1n8k_awq.hpp
  role: implementation
- key: mcoplib-awq-dormant
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/awq/gemm_kernels.cu#L22-L27
  locator: op/vllm/quantization/awq/gemm_kernels.cu
  role: implementation
- key: mcoplib-gptq-utils
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/utils.cuh#L136-L153
  locator: kernel/utils.cuh
  role: header
- key: mcoplib-gptq-test
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/unit_test/test_op_vllm_gptq_gemm.py#L336-L366
  locator: unit_test/test_op_vllm_gptq_gemm.py
  role: evidence
- key: mcoplib-gptq-doc
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/docs/hgemm_gptq_analysis.md#L70-L80
  locator: docs/hgemm_gptq_analysis.md
  role: reference
- key: mcoplib-gptq-common
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/Hgemm_common.cuh#L80-L96
  locator: op/vllm/quantization/gptq/Hgemm_common.cuh
  role: header
aliases:
- mcoplib hgemm_gptq
- gptq_prefer_no_atomic
- MCOP_GPTQ_NOATOMIC_MIN
- hgemm gptq 4bit dequant Slot 2
- PAD_SLICE_K 40 DOUBLE_PAD_SLICE_K 72
- f32x2_cvt_bf16x2 手工 RNE
- Hgemm_nn_128x32x128_8m1n8k_awq
- split_k_fp32_cancellation
- PEUS 416 split-K 调度
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: gptq-noatomic-routing
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-hgemm-dispatch
  - mcoplib-hgemm-launch
  - mcoplib-qgemm
  - mcoplib-qgemm-chunks
  - mcoplib-gptq-doc
  note: gptq_prefer_no_atomic(m,tiles_k,tiles_n,chunks) 默认判据为 (m<=4 && tiles_k<=3 && tiles_n*tiles_k<=8) || (m<=64 && tiles_k<=2)；环境变量 MCOP_GPTQ_NOATOMIC_MIN 可恢复旧式 tiles_n*max(chunks,1)>=v。no-atomic 仅省 3-launch 链（clean_zero+gemm+all_reduce，C500 探针 ~3.8us/launch），tiles_k>=4 保留 split-K atomic（扫描 -110%..-238%；对抗相消输入偏差 ~2^-13；1x384x1024/gs128 共 12 tiles 时 no-atomic -2.3%）。mcoplib/docs/hgemm_gptq_analysis.md:78 的 tiles_n*chunks>=PEUS 判据已过时；PEUS=416 只用于 split-K 路径 blocks/iters 调度。
- id: slot2-valu-dequant
  kind: code
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-hgemm-constants
  - mcoplib-hgemm-cvt
  - mcoplib-hgemm-dequant
  - mcoplib-hgemm-zeros
  - mcoplib-gptq-utils
  - mcoplib-gptq-common
  note: 每 8 个 4-bit 权重先掩码 0x0f0f0f0f，再 B0/B2/B1/B3 四次 CVT_B*TOF32、四次 __builtin_mxc_pk_fma_f32(scale,-zero*scale)、四次 f32x2_cvt_bf16x2；后者为手工 RNE ((bits + 0x7fff + ((bits>>16)&1)) 后 byte_perm 0x03020706)，不处理 NaN。8-bit 为 B0/B1→out0..1、B2/B3→out2..3。代码不对 scale 做 K 外因式分解，逐权重显式反量化后喂 bf16/fp16 MMA；MMA 与向量 ALU 共用 C500 slot 2，4-bit decode VALU 发射数远高于 MMA，故该路径受 Slot-2 VALU 发射而非张量峰值约束。
- id: smem-singular-even-map
  kind: code
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-hgemm-header
  - mcoplib-hgemm-constants
  - mcoplib-hgemm-tilemgr
  - mcoplib-hgemm-even
  - mcoplib-hgemm-dispatch
  - mcoplib-awq-hgemm
  note: 四个 kernel namespace 均声明 __shared__ uint8_t smem_base[0x4000]（16 KiB 静态 SMEM，mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:1378/2177/2887/3565），THREADS=256=4 waves，ThreadView 按 wave_idx=tid/64、slot_idx=wave_tid/16、slot_tid=wave_tid%16 映射。singular（PAD_SLICE_K=40）：A 区 0x0000 起 S_A=1,280*BLOCKS_M B（BM=4 → 5,120 B/0x1400），scales 区 0x2000 起 1 KiB（sts_scales 对 256 线程无条件写 half2=4B → 到 0x2400），zeros 区 0x3000 起（sts_zeros 仅 TILE_N/ZERO_PACK_RATIO 线程，4-bit BN=16 最大 1 KiB → 到 0x3400）。even（DOUBLE_PAD_SLICE_K=72）：A 区 S_A=2,304*BLOCKS_M B（BM=4 → 9,216 B，到 0x2400），scales 0x3000 起 1 KiB（到 0x3400），zeros 0x3400 起（4-bit BN=16 最大 1 KiB → 到 0x3800，BN=8 → 0x3600）。BLOCKS_K%2==1 选 singular、否则 even；TILE_K 须整除/被 quant_group 整除（否则 host printf 并返回 false）。格式实例为所有 BK 同时生成 singular/even 的 BM∈{1,2,3,4,8}，但 host launch_gemm_gptq 把 BLOCKS_M 钳到 max_blocks_m=4（mcoplib/op/vllm/quantization/gptq/q_gemm.cu:1574-1590、mcoplib/op/vllm/quantization/gptq/q_gemm.cu:1758-1778），默认路径不会启用 BM=8；静态审计下 BM=8 singular A 区 10,240 B 覆盖 0x2000 scales、even A 区 18,432 B 超过 0x4000，属于不可当成已验证配置的越界风险。
- id: splitk-fp32-atomic-cancellation
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-hgemm-writec
  - mcoplib-hgemm-launch
  - mcoplib-gptq-test
  note: split-K 路径用 FP32 atomicAdd 合并跨 block K 部分和；BF16_HIGH_PRECISION 下 BF16 写 C_temp（FP32）再 all_reduce 转 BF16（C500 无 BF16 atomicAdd），half 在 !legacy_awq && C_temp!=nullptr 也走 FP32，legacy AWQ 无 scratch 时直接 half atomicAdd。FP32 加法非结合使结果随 block 完成顺序变化；测试 test_gptq_gemm_split_k_fp32_cancellation 用 m=64,k=256,n=96,gs=64 构造 +65536/-65536 相消并校验 atol=rtol=0；源码注释记录 no-atomic 直存在 tiles_k=4 对抗相消输入上偏差 ~2^-13，故 tiles_k>=4 保留 atomic。
- id: awq-dormant-and-legacy
  kind: code
  section: 源码证据（固定 HEAD）
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-awq-hgemm
  - mcoplib-awq-dormant
  - mcoplib-hgemm-dispatch
  - mcoplib-gptq-common
  note: AWQ Hgemm_nn_128x32x128_8m1n8k_awq_4bit 使用 32 KiB SMEM（smem_base[0x8000]）、256 线程（4 wave，slot=tid/64、lane=tid&63）、SWIZZLE_INDEX(index,phase)=index^phase 对 B/C 面板做 XOR swizzle，并在 splitk 分支用 alpha 缩放的 atomicAdd。但 mcoplib/op/vllm/quantization/awq/gemm_kernels.cu:25-27 把 Hgemm 与 hgemv include 注释掉，AWQ 实际经 launch_gemm_gptq_kernel 的 legacy 重载 (SHUFFLED=true, V2=true, LEGACY_AWQ=true) 走 hgemm_gptq 格式 TU，zeros 采用交错字段且不做 GPTQv1 +1 偏移。
---

# mcoplib hgemm_gptq / AWQ：Slot-2 反量化与 no-atomic 路由

## 核心结论与范围

- 本卡聚焦 `mcoplib@39511c53` 的 MACA 原生 W4/W8 权重反量化 GEMM（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h` 及五个格式翻译单元 `hgemm_gptq_format_*.cu`，由 `mcoplib/op/vllm/quantization/gptq/q_gemm.cu` 接入），覆盖 singular/even 两套 split-K 内核、两套 no-atomic 直存内核，以及休眠的 AWQ `mcoplib/op/vllm/quantization/awq/Hgemm_nn_128x32x128_8m1n8k_awq.hpp`。
- 设计约束写死在头文件注释：256 线程 = 4 waves 必须同驻一个 PEU，因此每 block SMEM ≤16 KiB、MTRegisters <128；并且“split-K 会把 B 反量化多次，对 C500 不合适”（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:15-29`）。
- 量化类型为 `kU4`/`kU4B8`/`kU8`/`kU8B128`；`quant_group` 须为 2^n（n≥5，常用 32/64/128），`mcoplib/op/vllm/quantization/gptq/q_gemm.cu` 令 `BLOCKS_K = quant_group/32`、`quant_group>128` 时钳到 4（`mcoplib/op/vllm/quantization/gptq/q_gemm.cu:1590-1601`）。
- 与既有主卡关系：C500 资源与 5 发射槽见 [c500](../../../metax/hardware/guides/c500.md) 与 [maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)；跨芯片谓词见 [cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)；GEMM/MoE 管线总图见 [maca-contraction-gemm-moe-sparse-pipelines](maca-contraction-gemm-moe-sparse-pipelines.md)；同仓 MoE 量化 group GEMM 见 [mcoplib-fused-moe-quant-gemm-and-mhc-kernels](mcoplib-fused-moe-quant-gemm-and-mhc-kernels.md)。
- 范围边界：以下阈值与 3.8us/13.6–30.6% 等均为源码注释记录的 C500 探针结论，本卡未重新上机；C550/C600U 只按同一 C500 分支代码推断，不当作实测。

## 数学结构与 Shape-Regime 切换表

### 反量化契约与两条写回代数

- 4-bit GPTQ：`B` 以 uint32 打包（每 word 8 个 4-bit 值），dequant 为 `w = q * scale + (-zero * scale)`，其中 scale 与 `-zero*scale` 在 `pack_scales()` 里预打包成 `v2f`；zeros 只对 `kU4`/`kU8` 读取，`kU4B8`/`kU8B128` 固定零点（0x4000 注释：`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:1-10`；`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:435-546`）。
- 反量化没有把 scale 提到 K 求和之外（不存在 `s_g*(Σ x·q) − s_g z_g*(Σ x)` 的因式分解），每个权重都要显式反量化成 bf16/fp16 再送入 `mma_16x16x16`；这直接决定 VALU 工作量，也解释了为何 split-K 重复反量化 B 不可接受（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:28-29`）。
- GPTQv1/V2/AWQ 三种零字段布局由 `decompress_gptq_zeros` 处理：GPTQv1 在提取后补 +1（15/255 → 16/256）、V2 不加、LEGACY_AWQ 对 4-bit 零字段按 `i/2 + (i&1)*4` 交错；4-bit ExLlama 权重 word 还需 `shuffle_gptq_4bit_word` 重排字段（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:663-690`）。
- 宿主侧格式选择无运行时分支：`legacy_awq` → `(SHUFFLED,V2,AWQ)=(true,true,true)`；`use_exllama` → v2 或 v1；否则 plain v2/v1（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:3886-3912`）。

### no-atomic vs split-K atomic 路由（Shape-Regime 切换表）

| 形状区间 | 判据（默认值，`gptq_prefer_no_atomic`） | 选中路径与 Grid | 关键依据 |
|---|---|---|---|
| decode 小网格 | `m<=4 && tiles_k<=3 && tiles_n*tiles_k<=8` | no-atomic 直存 `grid=(1, max(chunks,1), tiles_n)`；整 K 在块内顺序完成，单次 `write_c_pre` | 3-launch 链的 ~3.8us/launch 主导；扫描 shape 赢 13.6–30.6%；≤8 CTA 本就填不满 104 AP，放弃 split-K 并行无损失 |
| 小 K prefill | `m<=64 && tiles_k<=2` | 同上 no-atomic | 扫描 `64x256x320/gs256` 赢 30.1%，网格过小不值得两次额外 launch |
| decode 边界 / 一般 prefill | `tiles_k>=4`，或 `m<=4` 但 `tiles_n*tiles_k>8` 且不满足上两行 | split-K atomic：`blocks=PEUS=416` 起算，`iters=ceil(total_tiles/PEUS)`，`grid=(max(blocks,1), max(chunks,1), 1)` | `tiles_k>=4` 用 no-atomic 会崩塌（扫描 -110%..-238%）；`1x384x1024/gs128`（12 tiles）保留 atomic 否则 -2.3% |
| 环境覆盖 | `MCOP_GPTQ_NOATOMIC_MIN=<v>` | 对任意形状恢复旧判据 `tiles_n*max(chunks,1) >= v` | 源码注释称其为 probe/tuning override，不是默认策略 |

- **纠偏旧文档**：`mcoplib/docs/hgemm_gptq_analysis.md:78` 写“`launch_gemm_gptq_kernel` 根据 `tiles_n * chunks >= PEUS` 决定 atomic/no-atomic”，已与固定 HEAD 不符；实际判定在 `mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:3685-3692`，`PEUS=416`（`13×8×4`，8 DPC × 13 AP × 4 PEU）只用于 split-K 路径的 `blocks/iters` 调度（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:195-196`、`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:3765-3784`）。
- split-K 调度细节：`total_tiles=tiles_n*tiles_k`；`blocks=PEUS; iters=div_ceil(total_tiles,PEUS)`。若 `total_tiles<PEUS` 且 `TILE_K<quant_group`，取 `iters=quant_group/TILE_K`、`blocks=ceil(total_tiles/iters)`；否则 `iters=1, blocks=total_tiles`。若 `total_tiles>=PEUS` 且 `TILE_K<quant_group`，把 `iters` 上对齐到 `quant_group/TILE_K` 的倍数并重算 `blocks`；再执行 `while (iters*blocks - total_tiles >= iters) blocks--` 去掉过量冗余。注意一个 quant_group 尽量不跨 tile（`TILE_K` 须被 `quant_group` 整除或被其整除，否则 host printf 返回 false）。
- `chunks` 来自 M 维切块：`total_m_blocks=ceil(m/16)`，`chunks=total_m_blocks/MAX_BLOCKS_M`（`MAX_BLOCKS_M=4`），余数块由后续调用单独处理（`mcoplib/op/vllm/quantization/gptq/q_gemm.cu:1687-1702`）；`BLOCKS_M` 在 `mcoplib/op/vllm/quantization/gptq/q_gemm.cu` 中钳到 ≤4，且当 `m` 使 `ceil(m/16)>=4` 但非 4 的倍数时直接 TORCH_CHECK 失败（`mcoplib/op/vllm/quantization/gptq/q_gemm.cu:1584-1590`）。
- 双缓冲选择与 `BLOCKS_K` 奇偶绑定：`BLOCKS_K%2==1` → `__hgemm_singular_blocks_k` / `__hgemm_singular_opt1_blocks_k`；偶数 → even 版（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:3723-3738`、`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:3821-3835`）。`TileManager` 以 K-first 顺序遍历 `tiles_k`，使同一 N 列相邻 K tile 复用 scales/zeros；`need_save_data()` 仅在 `my_iters==1` 或到达 K 末尾时返回 true，从而减少原子写次数（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:223-282`）。

### split-K atomic 写回链与相消偏差

- BF16（`BF16_HIGH_PRECISION` 默认定义）路径固定 3 次 launch：`clean_zero<<<N,512>>>` 清零 `C_temp`（FP32）→ hgemm split-K 内 `atomicAdd(C_temp+offset, v)` → `all_reduce<<<N,512>>>` 把 FP32 转 BF16 写 C。half 仅在 `!legacy_awq && C_temp!=nullptr` 时走 `clean_zero + all_reduce_fp16`；否则 kernel 内直接对 half 输出 `atomicAdd`（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:1116-1129`、`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:3799-3858`）。
- no-atomic 直存路径 `write_c(offset,v){ C[offset]=(scalar_t)v; }` 只在最后调用一次 `write_c_pre()`（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:2653-2656` 与 `:3334-3337` 区域），因此省掉 clean_zero 与 all_reduce 两次 launch 及 C_temp HBM 往返。
- FP32 加法非结合：split-K 的部分和顺序随 block 完成序变化，结果 run-to-run 可非确定；no-atomic 在块内固定顺序累加，数学上更确定，但与 split-K 的 FP32 累加顺序不同。对拍单测 `test_gptq_gemm_split_k_fp32_cancellation` 以 `m=64,k=256,n=96,group_size=64`、`a=1024`、`q=zero±1` 构造 +65536/-65536 部分和（half 会溢出、FP32 和有限），要求 `atol=0, rtol=0` 并做 CUDA Graph 捕获/重放（`mcoplib/unit_test/test_op_vllm_gptq_gemm.py:336-366`）；源码注释记录 tiles_k=4 时直存路径在对抗相消输入偏差约 `2^-13`（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:3677-3681`）。

## 硬件约束方程与单轮迭代时序

### SMEM 字节方程（singular / even / AWQ）

- 公共 tile 公式：`TILE_M=BLOCKS_M*16`、`TILE_N=BLOCKS_N*16`、`TILE_K=BLOCKS_K*32`；`WAVES_PER_BLOCK=256/64=4`、`N_ITERS=TILE_N/(4*16)`、`LOADING_A_LOOP=SLICE_K*TILE_M/2/256=BLOCKS_M`（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:44-50`）。`WAVES_PER_BLOCK` 下每个 64-lane wave 再分成 4 个 16-lane slot（`SLOT=16`），`ThreadView` 映射为 `wave_idx=tid/64`、`wave_tid=tid%64`、`slot_idx=wave_tid/16`、`slot_tid=wave_tid%16`（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:188-198`、`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:333-347`）。
- **singular**（`__shared__ uint8_t smem_base[0x4000]`，16,384 B；`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:1378`）：A 面板 `[BLOCKS_M*16][PAD_SLICE_K=40]`，每行 40 个 16-bit = 80 B ⇒ `S_A = 16*BLOCKS_M*80 = 1,280*BLOCKS_M B`（BM=4 → 5,120 B，到 0x1400）。scales 区从 `smem_base+0x2000` 起：`sts_scales()` 对全部 256 线程无条件写 `FragScaleLoading* scale_bsm = (FragScaleLoading*)(smem_base+0x2000) + tv.tid`（half2=4 B ⇒ 1 KiB，到 0x2400；`ldg_scales` 仅 `tv.tid < TILE_N/(sizeof(FragScaleLoading)/sizeof(scalar_t))` 有效），对应源码注释 `use 128xsizeof(float)*2 = 1k`。zeros 区从 `smem_base+0x3000` 起：`sts_zeros()` 仅 `tv.tid < TILE_N/ZERO_PACK_RATIO` 写 `float`，4-bit（kU4/kU4B8）`ZERO_PACK_RATIO=8`、8-bit（kU8/kU8B128）为 4；BN=16（BM=1/2，TILE_N=256）4-bit 最大 32 线程×8 float = 1 KiB → 到 0x3400，BN=8（BM=3/4）到 0x3200（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:927-946`、`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:1100-1112`）。BM=4 时静态占用上限 0x3400 = 13,312 B < 16,384 B（每 AP 64 KiB 共享额度下静态容量允许 4 个 16 KiB CTA，实际驻留需按寄存器与编译报告确认）；BM=8 时 `S_A = 10,240 B = 0x2800` 覆盖 0x2000 scales 区。
- **even**（`smem_base[0x4000]`；`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:2177`）：`DOUBLE_SLICE_K=64`，`DOUBLE_PAD_SLICE_K = 64 + sizeof(PackTypeInt4)/sizeof(scalar_t)` = 64+8 = **72**（每个 16-bit 元素），每行 72*2 = 144 B ⇒ `S_A = 16*BLOCKS_M*144 = 2,304*BLOCKS_M B`（BM=4 → 9,216 B，到 0x2400）；scales 移到 `0x3000` 起 1 KiB（到 0x3400）、zeros 移到 `0x3400` 起（4-bit BN=16 最大 1 KiB → 到 0x3800，BN=8 → 0x3600）（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:1508-1510`、`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:1732-1747`、`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:1902-1914`）。BM=4 时上限 0x3800 = 14,336 B < 16,384 B；BM=8 时 `S_A = 18,432 B = 0x4800` 超过整个 16 KiB 缓冲。`mcoplib/op/vllm/quantization/gptq/hgemm_gptq_format_instances.cuh` 为所有 BK（1/2/4/8）同时实例化 singular 与 even 的 BM∈{1,2,3,4,8}（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq_format_instances.cuh:1-30`），但 host `launch_gemm_gptq` 把 `BLOCKS_M` 钳到 `max_blocks_m`（默认 4；`mcoplib/op/vllm/quantization/gptq/q_gemm.cu:1574-1590`、`mcoplib/op/vllm/quantization/gptq/q_gemm.cu:1758-1778`），默认 vLLM 路径不会启动 BM=8；若外部传 `max_blocks_m=8` 或直接调用模板，BM=8 会因 SMEM 越界成为静态审计风险，不能当成已验证配置。
- **AWQ 128x32x128**：`__shared__ uint8_t smem_base[0x8000]` = 32,768 B，256 线程 4 waves（`slot=tid/64`、`lane=tid&63`、`m64d16=lane/16`、`m64m16=lane%16`）；B 面板 `[128][tileK]` 与 C 归约复用同一 32 KiB；B/C 访问使用 `SWIZZLE_INDEX(index,phase)=index^phase`（`mcoplib/op/vllm/quantization/awq/Hgemm_nn_128x32x128_8m1n8k_awq.hpp:16`、`mcoplib/op/vllm/quantization/awq/Hgemm_nn_128x32x128_8m1n8k_awq.hpp:109-120`、`mcoplib/op/vllm/quantization/awq/Hgemm_nn_128x32x128_8m1n8k_awq.hpp:148-151`）。

### 反量化指令序列与 Slot-2 竞争

- 4-bit（BF16 目标，`dequant_gptq_4bits`）每 word 的处理顺序：`p0 = p & 0x0f0f0f0f`；`CVT_B0TOF32(p0,tmp0)` + `CVT_B2TOF32(p0,tmp1)` → `__builtin_mxc_pk_fma_f32(tmp, scale, scale_zero)` → `f32x2_cvt_bf16x2(out+0,tmp)`；再以 B1/B3 → `out+4`，随后 `p0=(p>>4)&0x0f0f0f0f` 重复得到 `out+2`、`out+6`。8-bit 则两次 `CVT_B0/B1` + `pk_fma` 得 out0..1，`CVT_B2/B3` 得 out2..3（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:549-661`）。
- `CVT_B*TOF32` 分别映射到 `__builtin_mxc_b0_cast_to_f32` … `b3_cast_to_f32`（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:217-220`）；`pk_fma_f32` 对应 `__builtin_mxc_pk_fma_f32`（`mcoplib/kernel/utils.cuh:136-153`）；这两个都是 MACA 专有 builtin，不依赖哪个厂商 PTX。
- `f32x2_cvt_bf16x2`（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:200-209`）对两个 FP32 做手工 RNE：`t0 = bits + ((bits>>16)&1)`、`t0 += 0x7fff`（经 `__builtin_mxc_ubfe(bits,16,1)` 取位），再 `__builtin_mxc_byte_perm(t0, t1, 0x03020706)` 拼两个 bf16；它不加 NaN 规范化，且只用整数+byte_perm 指令（B0..B3 处理清零高 16 位后加 0x7fff 属于确定性 RNE，与 `__float2bfloat16` 在 NaN 输入上可能差 1 ulp/类别）。
- **Slot-2 预算（估算，非实测）**：C500 每 AP 每周期 5 个发射槽，MMA 与 vector ALU 共用 slot 2（`knowledge/metax/hardware/guides/maca-execution-model.md:306-320`，经 [maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)）。以 BM=2、N_ITERS=4 的 singular 4-bit 为例，每线程每 K 子片需反量化 4 个 8-weight 组：每组约 `4 CVT_B + 4 pk_fma + 4×(3 整数 + 1 byte_perm) ≈ 36–50` 条 VALU，合计 ~150–200 条 VALU；对应 MMA 每 M 块仅 `N_ITERS×2 = 8` 条 `mma_16x16x16`，BM=2 共 16 条。即 `I_valu >> I_mma`，dequant 的 VALU 发射主导 Slot 2，张量单元远未饱和；HBM/L2 侧每 K 子片读 A `32×32×2=2,048 B` + B `256×32×0.5=4,096 B`，在小 M 下 B 的 HBM 读和 VALU 共同决定时延。
- 延迟隐藏手段（源码未用 `arrive_gvmcnt`/`arrive_bsmcnt`）：A/B/scales/zeros 全部用 `ldg_b*_reg_noasync`（同步 predicated load，`mcoplib/op/vllm/quantization/gptq/Hgemm_common.cuh:19-28`），靠寄存器双缓冲 `local_b_cache → swap_b_cache`、`on_dequant` 中把 `sts_a`、下一次 `ldg_b/ldg_a`、dequant 与 `lds_a` 交错，以及 `next_tile_pre` 预取下一 tile；跨线程共享内存序只靠 `barrier_bsm = __builtin_mxc_barrier_ex(1)`（`mcoplib/op/vllm/quantization/gptq/Hgemm_common.cuh:80-96`、`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:889-896`）。
- 单轮 K-slice 有效时序（示意，BM=2/N_ITERS=4，槽位占比：slot 2 巨大、slot 3/4 稀疏）：

```
Slot1(scalar):  [addr/loop]
Slot2(MMA|VALU):[CVT_B0..3 -> pk_fma -> f32x2_cvt_bf16x2 x4: ~150-200 cyc][mma 0..15 ~16 cyc][next dequant ...]
Slot3(vecload): [ldg_b/ldg_a next slice (predicated, async=false)]
Slot4(smem):    [sts_a 2x][lds_a 2x + lds_scales]
```

### 寄存器与 occupancy 约束

- 成员数组（singular，`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:745-755`）：`local_a[BM][2]`（每个 2×u32 = 4 reg）、`local_b[N_ITERS]`、`local_b_cache[N_ITERS]`、`local_dequanted_b[N_ITERS][8]`（16-bit，N_ITERS=4 → 16 reg）、`local_dequanted_b_8bits[N_ITERS][2][4]`、`local_scales/zeros[N_ITERS]`（v2f = 2 reg/个）、`output[BM][N_ITERS][4]`（FP32）。
- 以 BM=2、N_ITERS=4 计：output 32 + local_a 8 + local_b/cache 8 + deq(4bit) 16 + deq(8bit) 16 + scales/zeros 16 + temp_a 2 + 地址/循环 ~15 ⇒ 约 105–120 regs/thread（编译期 `if constexpr` 互斥可合并 4-bit/8-bit 数组到 ~90–100）；头文件要求 MTRegisters <128（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:15-21`）。
- 每 AP 2048 线程、64 KiB shared 与 131072×32-bit 寄存器（`knowledge/metax/hardware/guides/c500.md:176-179`）；16 KiB 静态 shared 与 ~112 regs/256-thread block 使 resident block 数受 shared（4 个）与寄存器（每 AP 可容 ~4–5 个 4-wave block）共同限制，实际驻留需以编译资源报告为准。
- split-K 路径的额外约束：atomic 路径在 `write_c_pre` 之前必须保证 `C_temp` 已清零且跨 block 原子序接受；`clean_zero`/`all_reduce` 固定 512 线程×4 打包（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:80-180`），对 decode 小输出（如 n=1）这两次 launch 的固定成本与 GEMM 本体可比，是 no-atomic 判据的经济来源。

## Trick 五问速记

| Trick | 省什么 | 代价/前提 | 适用与反例 |
|---|---|---|---|
| `CVT_B*TOF32` + `pk_fma_f32` + 手工 `f32x2_cvt_bf16x2` | 用两种 MACA builtin 直接从打包字节取 FP32，2-wide FMA 完成 affine；bf16 用 3 条整数+1 byte_perm 代替 2 条 cvt | 需要 FP32 中间寄存器；手工 RNE 不处理 NaN；half 目标走普通 `(scalar_t)a0.x` | 仅 `scalar_t=__maca_bfloat16` 走此路；要求 NaN 语义严格一致或原生 bf16 cvt 更便宜时需重测 |
| 16 KiB SMEM + 256 线程(4 waves) + PEUS=416 | 每 AP 可驻 4 CTA（4×16 KiB=64 KiB），把 104 AP 填满；每块 4 waves 填 1 个 PEU | tile 很小（BM≤4，TILE_N≤256）；无 SMEM 多 stage，A 仅寄存器/SMEM 单缓冲 | 大 M/N 高算术强度时小 tile 反复读 B/A；`tiles_k>=4` 时 no-atomic 崩（见阈值） |
| `gptq_prefer_no_atomic` 双阈值路由 | small decode / 小 K prefill 省 2 次 launch（~7.6us）+ 省 C_temp HBM 往返 | 编译 4 套 namespace；阈值硬编码 + env 覆盖；两路径 FP32 累加顺序不同 | `tiles_k>=4` 用 no-atomic -110..-238%；`tiles_n*tiles_k>8` 的 decode 形状 no-atomic -2.3%；对抗相消输入差 2^-13 |
| singular/even K 双内核（BK 奇偶） | even 一次处理 64-k，`barrier_bsm` 频率减半、地址计算摊半；A/B 预取双缓冲 | even A padding 更大（72 vs 40）、scales/zeros 后移到 0x3000/0x3400；BM=4 时 A 区 9,216 B，BM=8 越界（默认 host 钳 BM≤4） | `quant_group=32` 且 BK 偶数时 TILE_K 会跨多个 quant_group，必须逐子片切 scales/zeros；TILE_K 与 quant_group 非整除即 host 拒绝 |
| `swap_b_cache` 寄存器双缓冲 + K-first tile 序 | B 预取与 dequant/MMA 交错；相邻 K tile 复用 scales/zeros，减少原子次数 | 依赖编译期 N_ITERS∈{2,4}；无 `arrive_gvm`，访存延迟靠 predicated load + 代码排布 | 大 K 且 quant_group 小时仍反复搬 scales/zeros；不适用于 `quant_group` 非 2^n（`get_power2` 返回 -1） |

## 源码证据（固定 HEAD）

| 仓库 @ SHA | 文件与行号 | 证明内容 |
|---|---|---|
| mcoplib `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:15-29` | 4 waves/PEU、SMEM≤16K、MTRegisters<128；split-K 重复反量化 B 的注释 |
| 同上 | `mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:35-65` | `WAVES_PER_BLOCK`/`TILE_*`/`N_ITERS`/`LOADING_A_LOOP` 宏；`BF16_HIGH_PRECISION`；`quant_group` 须 2^n (n≥5) |
| 同上 | `mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:182-198` | `v2f`、Q4/Q8 位宽、`SLICE_M/N/K=16/16/32`、`PAD_SLICE_K=40`、`SLOT=16`、`WAVE=64`、`PEUS=13*8*4`、`MAX_BLOCKS_M=4` |
| 同上 | `mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:200-220` | `f32x2_cvt_bf16x2` 手工 RNE + byte_perm；`CVT_B*TOF32` 宏 |
| 同上 | `mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:223-347` | K-first `TileManager`、`need_save_data`、`ThreadView`（wave/slot/slot_tid） |
| 同上 | `mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:435-661` | `awq_dequant_4bits`、`dequant_gptq_4bits`、`dequant_gptq_8bits` 指令序列与 half/bf16 分支 |
| 同上 | `mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:663-690` | `shuffle_gptq_4bit_word`；`decompress_gptq_zeros`（v1 +1、LEGACY_AWQ 交错） |
| 同上 | `mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:1116-1129` | `write_c`：BF16→FP32 atomicAdd(C_temp)、half 有/无 C_temp、legacy AWQ half atomic |
| 同上 | `mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:1508-1510` | `DOUBLE_SLICE_K=64`、`DOUBLE_PAD_SLICE_K=64+8=72` |
| 同上 | `mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:3660-3932` | 路由注释、`gptq_prefer_no_atomic`、no-atomic/split-K 启动、格式分支与 legacy AWQ 重载 |
| 同上 | `mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:3743-3861` | blocks/iters/PEUS 调度、`clean_zero`/`all_reduce` 3-launch 链与 grid |
| 同上 | `mcoplib/op/vllm/quantization/gptq/q_gemm.cu:1567-1664` | THREADS=256、BLOCKS_M/N/K 选择、HAS_ZP、格式实例分发宏 |
| 同上 | `mcoplib/op/vllm/quantization/gptq/q_gemm.cu:1687-1702` | `chunks = ceil(m/16)/MAX_BLOCKS_M` 的 M 分块 |
| 同上 | `mcoplib/op/vllm/quantization/awq/Hgemm_nn_128x32x128_8m1n8k_awq.hpp:109-360` | 32 KiB SMEM、slot/lane 映射、XOR swizzle、splitk atomic |
| 同上 | `mcoplib/op/vllm/quantization/awq/gemm_kernels.cu:22-27` | Hgemm/hgemv AWQ include 被注释（休眠状态） |
| 同上 | `mcoplib/kernel/utils.cuh:136-153` | `__MACA_ARCH__` 下 `CVT_B*TOF32` 与 `_pk_fma_f32` 定义 |
| 同上 | `mcoplib/op/vllm/quantization/gptq/Hgemm_common.cuh:80-96` | `mma_16x16x16f16/bf16`、`barrier_bsm`、`arrive_*` 宏定义 |
| 同上 | `mcoplib/unit_test/test_op_vllm_gptq_gemm.py:336-366` | `test_gptq_gemm_split_k_fp32_cancellation` 构造与 atol/rtol=0 断言 |
| 同上 | `mcoplib/docs/hgemm_gptq_analysis.md:70-80` | 旧文档 `tiles_n*chunks>=PEUS` 过时判据（本卡纠偏对象） |

## 未决问题与验证边界

- 源码注释中的 3.8us/launch、13.6–30.6%、-2.3%、-30.1%、-110%..-238%、2^-13 均来自提交者 C500 探针/扫描记录（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:3661-3685`），本卡未在目标机重跑；C550/C600U 未测。
- 复现与重测建议：在 C500 用 `mcoplib/unit_test/test_op_vllm_gptq_gemm.py` 的 `split_k_fp32_cancellation` 与 shape 扫描对比 `MCOP_GPTQ_NOATOMIC_MIN` 默认/旧判据；用 mxprofiler/编译资源报告核对 singular/even 与 BM=2/N_ITERS=4 的实际寄存器数、spill 与 resident block。
- `BF16_HIGH_PRECISION` 未定义时的 half-atomic 分支（legacy AWQ 无 C_temp）精度与性能未验证；legacy AWQ 仅存在于 `mcoplib/op/vllm/quantization/awq/gemm_kernels.cu` 调用路径，未被 CUDA 单测覆盖。
- AWQ `mcoplib/op/vllm/quantization/awq/Hgemm_nn_128x32x128_8m1n8k_awq.hpp` 处于 include 注释的休眠状态，未进入 `mcoplib/op/vllm/quantization/gptq/q_gemm.cu` 分发；其 SMEM 布局/寄存器量仅是静态阅读，不作为可用变体。
- 未验证边界：N 非 16 倍数被 host 拒绝（`n%16`），K 须 32 倍数（`k%32`）；`m` 使 `ceil(m/16)>=4` 但非 4 倍数时报错；`TILE_K` 与 `quant_group` 须互为整除关系。上述为 host 端确定性 `TORCH_CHECK`，不是静默回退。
