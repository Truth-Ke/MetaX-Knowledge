---
type: Guide
title: C500 实机观测：合并知识声明、跨芯片契约与噪声底验证（2026-12-24）
description: 在单张空闲 MetaX C500（GPU 4，C500 MACA 3.10.1 container，torch 2.10.0+metax3.10.1.3，mxcc
  1.0.0 a4e493749b）上实测 Wave64 64-bit ballot/6 步 shuffle、RoPE FMA 收缩与显式 rn 差异、BF16
  中点偶数舍入、1048576 元素 vector_add 31 对 A/A 与 A/B 噪声底/带宽/95% bootstrap CI、200 次小核 FP64
  shuffle 延迟分布，以及 GELU、BMM K=1、Split-KV LSE、稀疏过滤、GDN/KDA/FlashMLA/stride key 与 RMSNorm/SiLU
  契约；仅绑定该单卡容器与探针。
tags:
- task.validation
- topic.hardware
- topic.precision
- topic.operators
- topic.performance
- verify.hardware_tested
aliases:
- merge-20261224
- verification-20261224
- bootstrap-band-check
- rne-midpoint-check
- sparse-filter-check
- aa-band-check
status: stable
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: obs
  role: evidence
  observation: obs-c500-knowledge-verify-20261224
  resource: sources/observations/obs-c500-knowledge-verify-20261224.yaml
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: c500-wave64-rope-bf16-20261224
  kind: experiment
  section: MACA C++ 探针结果
  scope:
    platforms:
    - c500
  evidence:
  - obs
  locator: raw-output.txt
  note: 单张空闲 C500（GPU 4，C500 MACA 3.10.1 container，mxcc 1.0.0 a4e493749b）实测：64-thread
    单波谓词 lane 0/32/63 的 uint64 ballot 为 0x8000000100000001（精确匹配），32 位截断为 0x00000001（丢失
    lanes 32–63），65 元素行 6 步 shfl_down（32,16,8,4,2,1）求和 3.0。RoPE 运行期输入 a=0x3f800400、b=0x3f7ff800：fmaf(a,b,-1)
    位型 0xb2800000（-2^-26），__fadd_rn(__fmul_rn(a,b),-1) 为 0x00000000，而 -O2 默认 a*b-1.0f
    也为 0xb2800000（本构建默认收缩为 FMA）。BF16 中点位型 0x3f808000/0x3f818000 经软件 RNE、__float2bfloat16
    与 __float2bfloat16_rn 均分别得 0x3f80/0x3f82。
- id: c500-vector-add-noise-floor-20261224
  kind: experiment
  section: VectorAdd 噪声底与带宽
  scope:
    platforms:
    - c500
  evidence:
  - obs
  locator: raw-output.txt
  note: N=1048576 FP32 add_f32(x,y) 与交换操作数 add_f32(y,x)（x[i]=i%8、y[i]=1-x[i]）在 C500
    GPU 4 上均逐元素精确 1.0（0 mismatches）。各 31 对交错 A/A 与 A/B（A/B 交替 AB/BA）用 mcEventRecord
    计时：A/A 中位 delta -6.2015%（95% bootstrap CI [-8.9431%, -3.2258%]）；A/B 按操作数调整后的中位
    delta -1.6529%，95% CI [-5.8823%, +2.5000%] 包含 0；顺序偏差显著，AB 序 B-A -8.3286%、BA 序
    B-A +8.0000%，AB-vs-BA bias -0.9212%。基准 A 中位 31.488 us（399.61 GB/s），交换 B 中位 30.720
    us（409.60 GB/s），全部调用中位 30.976 us（406.21 GB/s，12 bytes/element）。本运行不支持操作数交换有稳定收益；AB/BA
    顺序偏差与 launch/事件底主导差值。
- id: c500-small-kernel-distribution-20261224
  kind: experiment
  section: 小核延迟分布实证
  scope:
    platforms:
    - c500
  evidence:
  - obs
  locator: raw-output.txt
  note: 20 次预热后 200 次顺序发射单块 64-thread FP64 shuffle 归约小核（mcEventRecord 逐次计时）：min 8.192
    us、p5 8.704、p25 9.472、p50 9.984、p75 11.008、p95 12.288、max 12.544 us，IQR 1.536
    us；1 us 直方图 [8,9):28、[9,10):73、[10,11):39、[11,12):43、[12,13):17。**实证判定：本 200 样本空闲运行呈单峰/宽
    launch-floor 分布（约 8–12.5 us），未观察到 ~15 us 慢模态**，不复现历史双峰记录中的 ~8 vs ~15 us 双峰分离；仅代表本
    GPU/探针/计时方式。
- id: c500-pytorch-contracts-20261224
  kind: experiment
  section: PyTorch 与跨芯片契约核对
  scope:
    platforms:
    - c500
  evidence:
  - obs
  locator: raw-output.txt
  note: 在 C500 GPU 4、torch 2.10.0+metax3.10.1.3 上：精确 erf GELU 对 CPU FP64 的 max_abs
    为特殊点 3.19e-08、4096 随机点 2.86e-07，tanh 近似为 1.53e-04 / 4.73e-04；BMM K=1（[1024,16,1]@[1024,1,16]
    FP64）与广播外积 max_abs=0.0，K=2 与首项广播差异 10.81（必须拒绝广播）；Split-KV LSE 合并 5.2 vs 朴素局部平均
    4.0，全掩码 -inf 朴素 2 NaN vs 守卫 0 NaN；稀疏注意力过滤无效索引得 3.0，而只把无效值置零仍计权得 2.23e-43；GDN 继承预热状态使第
    2 步差 0.5；KDA cu_seqlens [0,271,1234] 块尾 [15,3]、总量 [271,963]，零初态 0 vs 状态泄漏 -3；FlashMLA
    104 AP、topk=2048/page=64 活跃分区 32（按 AP 切将有 72 空分区），边界 2047/2048/2049→32/32/33；[32,64]
    连续 stride(64,1) 与转置 stride(1,32) cache key 不同且仅前者末维连续；torch FP32 RMSNorm max_abs
    6.58e-07、torch silu_and_mul 5.35e-07，mcoplib.op.rms_norm BF16 0.01437 vs CPU FP64（BF16
    输入），该 wheel 未暴露 silu_and_mul。
- id: c500-verification-boundary-20261224
  kind: experiment
  section: 适用范围与边界
  scope:
    platforms:
    - c500
  evidence:
  - obs
  locator: raw-output.txt
  note: 仅绑定 2026-12-24 该 C500 容器、GPU 4（运行前后 mx-smi 0% Available/no process found；GPU
    7 Not Available 未触碰）、mxcc 1.0.0 (a4e493749b)、torch 2.10.0+metax3.10.1.3、mcoplib
    0.4.13+g7419a0a 及记录输入上的结果；不覆盖其他 GPU/SKU、C550/C600U、dtype/shape/layout、服务吞吐或其他工具链版本。vector_add
    数值与 A/B 区间只属于本次事件计时；小核分布判定不构成对历史双峰观测的否定，只说明本运行未复现。原始输出与脚本哈希见 sources/evidence/c500-knowledge-verify-20261224/README.md。
verification:
  level: hardware_tested
  method: hardware_test
  verifier: process:claude-verifier
  verified_at: '2026-12-24T11:21:19Z'
  evidence_sha256: 8f7bcc8ecaa61918b7f4ca3b652e5201944e28a45be1b5f3b8074f9fdf2a9567
  scope_checked: true
  summary: All five claims are supported by the 2026-12-24 C500 GPU 4 real-hardware
    dossier. Real on-device execution is present (raw probe stdout rc=0 with C500
    device properties, exactness/mismatch counters, per-pair event timings, 200 raw
    latency samples, torch/mcoplib environment; plus a fresh live on-device check
    rc=0 on "MetaX C500" torch 2.10.0+metax3.10.1.3). Correctness gates are explicit
    (ballot/sh
  evidence_dossier: sources/evidence/c500-knowledge-verify-20261224
---

## MACA C++ 探针结果

2026-12-24 在单张空闲 MetaX C500（GPU 4；`C500 MACA 3.10.1 container`；运行前后 `mx-smi` 显示 0% 利用率、Available、无进程；GPU 7 Not Available 未触碰）上，以 `CUDA_VISIBLE_DEVICES=4 MACA_VISIBLE_DEVICES=4` 运行 `probe_c500_maca_claims.cu`（`mxcc -x maca -std=c++17 -O2 ... -lmcruntime`，编译退出 0）：

- **Check 1 · Wave64 64-bit ballot 与 6 步 shuffle**：64-thread 单波，谓词 lane 0/32/63 → `__ballot_sync(0xffffffffffffffffULL, pred)` = **`0x8000000100000001`**（期望一致）；32 位截断 = **`0x00000001`**（丢失 lanes 32–63）；65 元素行（lane 0 承担列 0 与列 64）经 `32,16,8,4,2,1` 六步 `__shfl_down_sync` 求和 = **3.0**。
- **Check 2 · RoPE 乘加收缩 vs 显式 rn**：运行期设备内存输入 `a=0x3f800400`（1+2^-13）、`b=0x3f7ff800`（1-2^-13）：
  - `fmaf(a,b,-1.0f)` = **`0xb2800000`**（-2^-26，-1.49011612e-08）；
  - `__fadd_rn(__fmul_rn(a,b), -1.0f)` = **`0x00000000`**（0）；
  - 默认 `a * b - 1.0f`（`-O2`）= **`0xb2800000`** → 本构建默认收缩为 FMA。逐位一致必须显式 `__fmul_rn`/`__fadd_rn` 的结论在真机复现。
- **Check 3 · FP32→BF16 中点偶数舍入**：`0x3f808000`（偶数保留位）经软件 RNE、`__float2bfloat16`、`__float2bfloat16_rn` 均得 **`0x3f80`**；`0x3f818000`（奇数保留位）均得 **`0x3f82`**。

## VectorAdd 噪声底与带宽

- `N=1048576` FP32，`x[i]=i%8`、`y[i]=1-x[i]`；`add_f32(x,y)` 与 `add_f32(y,x)` 输出在全部 1,048,576 元素上均为精确 `1.0f`（`outA_mismatch=0`、`outB_mismatch=0`）。
- 10 次预热后做 31 对 A/A 与 31 对 A/B（A/B 交替 AB/BA 顺序），每对用 `mcEventRecord` 记录首/次 kernel 时间：

| 指标 | 实测值 |
|---|---:|
| A/A 中位 delta %（CI95） | **-6.2015%**（[-8.9431%, -3.2258%]） |
| A/B 操作数调整中位 delta %（CI95） | **-1.6529%**（[-5.8823%, +2.5000%]，含 0） |
| AB 序 second-vs-first % / BA 序 | -8.3286% / -7.4074% |
| AB-vs-BA bias % | -0.9212% |
| AB 序 B-A % / BA 序 B-A % | -8.3286% / +8.0000% |
| base A 中位延迟 / 带宽 | 31.488 us / 399.61 GB/s |
| 交换 B 中位延迟 / 带宽 | 30.720 us / 409.60 GB/s |
| 全部调用中位延迟 / 带宽 | 30.976 us / 406.21 GB/s |

- 带宽按 `12*N=12,582,912 bytes / time` 计算；bootstrap 为 10,000 次重采样中位数。A/A 与 AB/BA 显示显著 first-vs-second 顺序偏差（约 -7%～-8%），操作数调整后的 A/B delta 的 95% CI 包含 0，**支持“操作数交换无稳定收益”的结论**；本运行绝对值与历史快照不同，不能把 raw 差值当收益。

## 小核延迟分布实证

- 20 次预热后 200 次顺序发射单块 64-thread FP64 shuffle 归约小核（求和校验 80 精确），逐次 `mcEventRecord` 计时：

| min | p5 | p25 | p50 | p75 | p95 | max | IQR |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 8.192 us | 8.704 us | 9.472 us | **9.984 us** | 11.008 us | 12.288 us | 12.544 us | 1.536 us |

- 1 us 直方图：`[8,9):28`、`[9,10):73`、`[10,11):39`、`[11,12):43`、`[12,13):17`。
- **实证判定**：本 200 样本空闲运行呈单峰/宽 launch-floor 分布（约 8–12.5 us），**没有观察到 ~15 us 慢模态**，因此本次运行未复现历史双峰记录的 ~8 vs ~15 us 双峰分离；该判定只适用于本 GPU、探针与计时方式。

## PyTorch 与跨芯片契约核对

- 环境：`torch 2.10.0+metax3.10.1.3`（`torch.version.maca=3.10.1.3`，cuda_compat 11.6）、`mxcc 1.0.0 (a4e493749b)`、Python 3.12.11、`mcoplib 0.4.13+g7419a0a`（build MACA 3.9.0.31，import 时提示 runtime 3.10 兼容警告）；device properties：MetaX C500、104 AP、warp_size 64、shared_memory_per_block 65536、total_memory 68283269120。

| 检查 | 实测结果 |
|---|---|
| 精确 erf GELU vs CPU FP64 | 特殊点 `[-1,0,1]` max_abs **3.19e-08**；4096 随机点 **2.86e-07**；首三点 `[-0.15865526, 0, 0.84134471]` |
| tanh 近似 GELU vs CPU FP64 | 特殊点 **1.53e-04**；4096 随机点 **4.73e-04**（与精确 GELU 分歧最大 4.73e-04） |
| BMM K=1 | `[1024,16,1]@[1024,1,16]` FP64 与广播外积 **max_abs=0.0 / exact equal** |
| BMM K=2 反例 | 与首项广播差异 **10.81** → 广播外积不充分 |
| Split-KV LSE 合并 | 合并 **5.2** vs 朴素局部平均 **4.0** |
| 全掩码 `-inf` 守卫 | 朴素 `exp(-inf - (-inf))` **2 NaN**；安全守卫 **0 NaN**、行和 0 |
| 稀疏无效索引过滤 | 过滤后 **3.0**；仅把无效值置零仍计权得 **2.23e-43** |
| GDN 预热状态重置 | 参考 `[4,3]`；继承预热 `[3,3.5]`，第 2 步差 **0.5** |
| KDA `cu_seqlens` | `[0,271,1234]` 块尾 `[15,3]`、块总量 `[271,963]`；零初态 `U=0` vs 状态泄漏 `U=-3` |
| FlashMLA 有效页数 | 104 AP、topk 2048、page 64 → 活跃分区 **32**（按 AP 切 72 空分区）；2047/2048/2049→**32/32/33** |
| stride-aware cache key | 同 shape `[32,64]`：连续 stride `(64,1)` vs 转置 `(1,32)`，key 不同，仅前者末维连续 |
| torch RMSNorm / silu_and_mul | FP32 vs CPU FP64 max_abs **6.58e-07** / **5.35e-07** |
| mcoplib RMSNorm | BF16 `rms_norm` vs CPU FP64（BF16 输入）max_abs **0.01437**；该 wheel `mcoplib.op` 未暴露 `silu_and_mul` |

## 适用范围与边界

- 仅代表 2026-12-24 该单卡 C500 容器、GPU 4、mxcc 1.0.0 (a4e493749b)、torch 2.10.0+metax3.10.1.3、mcoplib 0.4.13+g7419a0a 及记录输入上的观测；不覆盖其他 GPU/SKU、C550/C600U、其他 dtype/shape/layout、服务吞吐或工具链版本。
- vector_add 数值与 CI 仅属本次事件计时；小核分布判定仅说明本运行未复现历史 ~8 vs ~15 us 双峰，不否定其他环境/负载的观测。
- 原始输出 `sources/evidence/c500-knowledge-verify-20261224/raw-output.txt`（SHA256 `c87d9e036e71dc612fb4d7e2d25ebf847de0e5c213f2e02a05941d0ed10a5b7e`）；脚本 SHA256 与复现命令见 evidence `README.md`；结构化观测 `sources/observations/obs-c500-knowledge-verify-20261224.yaml`（`verification_status: complete`，`gaps: []`）。

## 相关卡

- [c500-mctlass-dense-gemm-20261221](c500-mctlass-dense-gemm-20261221.md)
- [c500-mcoplib-rmsnorm-bf16](c500-mcoplib-rmsnorm-bf16.md)
- [c500-operator-micro-patterns](../../../../kernel/shared/optimizations/c500-operator-micro-patterns.md)
