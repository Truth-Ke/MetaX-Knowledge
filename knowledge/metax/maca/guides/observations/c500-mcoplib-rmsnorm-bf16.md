---
type: Guide
title: C500 实机观测：已安装 mcoplib.op.rms_norm BF16 正确性
description: 在单张 MetaX C500 上对已安装二进制 mcoplib 0.4.13+g7419a0a（op.so SHA256 e645d538…）运行 rms_norm（BF16 输入/权重，eps=1e-6，rms_div=false，无残差），与 FP32 PyTorch 参考对比：3 个精确形状全部通过，输出与 bf16 舍入参考逐元素一致；仅绑定该二进制与这些输入。
tags:
- task.validation
- topic.precision
aliases:
- g7419a0a-sha256
- e645d538-sha256
- cos-sim-check
- binary-digest-check
- atol-rtol-band
- 20261218-obs
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-18'
sources:
- key: obs
  role: evidence
  observation: obs-c500-mcoplib-rmsnorm-rope-20261218
  resource: sources/observations/obs-c500-mcoplib-rmsnorm-rope-20261218.yaml
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: rmsnorm-bf16-pass
  kind: experiment
  section: 实验结论
  scope:
    platforms:
    - c500
  evidence:
  - obs
  locator: raw-output.txt
  note: 精确二进制观测：单张 C500 GPU 0、已安装 mcoplib 0.4.13+g7419a0a（op.so SHA256 e645d538…）、seed 20261218、BF16 输入/权重、eps=1e-6、rms_div=False、无残差、形状 [1,4096]/[4,4096]/[3,3584]；3/3 满足 atol=1e-2 rtol=1e-2 与 cos_sim>=0.9999，且与 bf16 舍入 FP32 参考逐元素一致（max_abs=0）。不外推到其他二进制、源码或输入。
- id: rmsnorm-bf16-boundary
  kind: experiment
  section: 适用范围与边界
  scope:
    platforms:
    - c500
  evidence:
  - obs
  note: 边界仅在正文说明；wheel 只报告短提交 7419a0a，完整 40-hex 源码未知，卡片只绑定记录的二进制的 SHA256 与精确输入；未测项不构成结论。
---
## 实验结论

2026-12-18 在单张空闲 MetaX C500（GPU 0）上对已安装二进制 mcoplib 0.4.13+g7419a0a（`op.cpython-312-x86_64-linux-gnu.so` SHA256 `e645d538015ca6f108f4ae52c90b1d32dbbaa7d3d808ae82bdbc2aadb0641e23`）运行 `mcoplib.op.rms_norm`：BF16 输入/权重，`eps=1e-6`，`rms_div=False`，`after_res=residual=None`。对比 FP32 PyTorch 参考 `y = x_fp32 * rsqrt(mean(x_fp32^2) + eps) * w_fp32`，3/3 形状通过（`atol=1e-2, rtol=1e-2`，`cos_sim >= 0.9999`）。

| shape | max_abs vs FP32 | max_abs vs BF16 参考 | cos_sim | 结果 |
|---|---|---|---|---|
| [1, 4096] | 0.024645 | 0.0 | 0.99999863 | 通过 |
| [4, 4096] | 0.017102 | 0.0 | 0.99999869 | 通过 |
| [3, 3584] | 0.015615 | 0.0 | 0.99999875 | 通过 |

所有形状输出与 BF16 舍入后的 FP32 参考严格相等（`max_abs_vs_bf16_ref=0`）；相对 FP32 参考的偏差为 BF16 舍入量级（`max_rel` 下限 1e-3 时为 0.00379–0.00389）。

## 实验条件

- 设备：单张 MetaX C500（65536 MiB，GPU 0，运行前 `mx-smi` 显示 Available、0% 利用率），`CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0`（torch 可见 1 卡）。
- 软件：KMD 2.15.9、mx-smi 3.100.0、MACA 3.10.1.11、BIOS 1.25.1.0、mxcc 1.0.0 (a4e493749b)、Python 3.12.11、torch 2.10.0+metax3.10.1.3、mcoplib 0.4.13+g7419a0a.maca3.9.0.31.torch2.10。
- 二进制 SHA256：`mcoplib/op.cpython-312-x86_64-linux-gnu.so` 为 `e645d538015ca6f108f4ae52c90b1d32dbbaa7d3d808ae82bdbc2aadb0641e23`；`mcoplib/_C.abi3.so` 为 `f88cb5ec0dc885e8bcf056ab048aeedff8600db634d2d0af3c5481a07f0599f4`。
- 输入：seed `20261218`，BF16 随机输入与 1D BF16 权重，无残差；未做计时或性能测试。

## 复现与证据

- 可执行复现：`sources/evidence/c500-mcoplib-rmsnorm-rope-20261218/repro.py`；在目标容器内以 stdin 传入：`CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0 python3 - < sources/evidence/c500-mcoplib-rmsnorm-rope-20261218/repro.py`。
- 脱敏原始输出：`sources/evidence/c500-mcoplib-rmsnorm-rope-20261218/raw-output.txt`（SHA256 `3c2880fc1617924b1e3d17c819494cc4cc42f85c46f91f55a09a14abec08c049`；复跑 stdout 与记录逐字节一致）。
- 结构化观测：`sources/observations/obs-c500-mcoplib-rmsnorm-rope-20261218.yaml`（`verification_status: complete`，`gaps: []`，边界写入 `summary`）。

## 适用范围与边界

- 仅代表本次单卡 C500 + 已安装 mcoplib 二进制（op.so SHA256 `e645d538…41e23`；运行时 MACA 3.10.1.11、构建 MACA 3.9.0.31，导入时会打印兼容性警告）在 seed `20261218`、BF16 无残差、`eps=1e-6`、`rms_div=False` 下三个精确形状的观测。wheel 仅报告短提交 `7419a0a`，完整 40-hex 源码未知，本卡不绑定源码快照，也不作源码级断言。
- 不覆盖 C550/C600U、FP16/FP32 权重、`after_res`/`residual`/fused-add、非连续输入、其他 hidden size、SGLang/KV-cache 路径或性能结论；这些未测范围不作为负面结论。卡片保持 draft，待独立复核，不构成 stable 结论。
