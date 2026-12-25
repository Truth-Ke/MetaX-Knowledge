---
type: Guide
title: C500 实机观测：已安装 mcoplib.op.rotary_embedding BF16 正确性
description: 在单张 MetaX C500 上对已安装二进制 mcoplib 0.4.13+g7419a0a（op.so SHA256 e645d538…）运行 rotary_embedding（BF16 packed QKV，NeoX rotate-half，FP32 cos/sin），与 FP32 PyTorch 参考对比：3 组精确小配置全部通过；仅绑定该二进制与这些输入。
tags:
- task.validation
- topic.precision
aliases:
- e645d538-digest
- cos-sin-check
- inv-freq-table
- offset-zero-check
- wheel-20261218-obs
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
- id: rope-bf16-pass
  kind: experiment
  section: 实验结论
  scope:
    platforms:
    - c500
  evidence:
  - obs
  locator: raw-output.txt
  note: 精确二进制观测：单张 C500 GPU 0、已安装 mcoplib 0.4.13+g7419a0a（op.so SHA256 e645d538…）、seed 20261218、BF16 packed QKV、FP32 cos/sin、rope_offset=0、3 组配置；3/3 满足 atol=1e-2 rtol=1e-2 与 cos_sim>=0.9999，max_abs_vs_bf16_ref<=3.15e-9。不外推到其他二进制、源码或配置。
- id: rope-bf16-boundary
  kind: experiment
  section: 适用范围与边界
  scope:
    platforms:
    - c500
  evidence:
  - obs
  note: 边界仅在正文说明；wheel 只报告短提交 7419a0a，完整 40-hex 源码未知，卡片只绑定记录的二进制的 SHA256 与精确配置；未测项不构成结论。
---
## 实验结论

2026-12-18 在单张空闲 MetaX C500（GPU 0）上对已安装二进制 mcoplib 0.4.13+g7419a0a（`op.cpython-312-x86_64-linux-gnu.so` SHA256 `e645d538015ca6f108f4ae52c90b1d32dbbaa7d3d808ae82bdbc2aadb0641e23`）运行 `mcoplib.op.rotary_embedding`：BF16 `packed_qkv` 原地更新，int32 `accum_q_lens`/`cache_lens`，FP32 `cos`/`sin` 表（`half=rope_dim//2`，`inv_freq=1/10000^(arange(half)/head_dim)`，前 `half` 列填 `cos/sin`，其余为 0），NeoX rotate-half 参考在 FP32 计算。3/3 配置通过（`atol=1e-2, rtol=1e-2`，`cos_sim >= 0.9999`）。

| config (q/kv/hd/rope_dim/offset/batch/cache/q_len) | packed_shape | max_abs vs FP32 | max_abs vs BF16 参考 | cos_sim | 结果 |
|---|---|---|---|---|---|
| 4/2/128/128/0/2/16/4 | [8, 6, 128] | 0.006348 | 3.14e-09 | 0.99999863 | 通过 |
| 8/4/128/128/0/2/32/1 | [2, 12, 128] | 0.003879 | 0.0 | 0.99999857 | 通过 |
| 4/2/128/64/0/2/16/3 | [6, 6, 128] | 0.003902 | 0.0 | 0.99999928 | 通过 |

三组配置均满足 `max_abs_vs_bf16_ref <= 1e-2`（实际 ≤3.15e-9）；首组与 BF16 舍入参考的最大绝对差为 3.14e-09，其余两组严格相等。

## 实验条件

- 设备：单张 MetaX C500（65536 MiB，GPU 0，运行前 `mx-smi` 显示 Available、0% 利用率），`CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0`（torch 可见 1 卡）。
- 软件：KMD 2.15.9、mx-smi 3.100.0、MACA 3.10.1.11、BIOS 1.25.1.0、mxcc 1.0.0 (a4e493749b)、Python 3.12.11、torch 2.10.0+metax3.10.1.3、mcoplib 0.4.13+g7419a0a.maca3.9.0.31.torch2.10。
- 二进制 SHA256：`mcoplib/op.cpython-312-x86_64-linux-gnu.so` 为 `e645d538015ca6f108f4ae52c90b1d32dbbaa7d3d808ae82bdbc2aadb0641e23`。
- 调用：`rotary_embedding(packed_qkv, accum_q_lens, accum_q_lens, cache_lens, cos, sin, q_head_num, kv_head_num, rope_offset)`；seed `20261218`，无计时或性能测试。

## 复现与证据

- 可执行复现：`sources/evidence/c500-mcoplib-rmsnorm-rope-20261218/repro.py`；在目标容器内以 stdin 传入：`CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0 python3 - < sources/evidence/c500-mcoplib-rmsnorm-rope-20261218/repro.py`。
- 脱敏原始输出：`sources/evidence/c500-mcoplib-rmsnorm-rope-20261218/raw-output.txt`（SHA256 `3c2880fc1617924b1e3d17c819494cc4cc42f85c46f91f55a09a14abec08c049`；复跑 stdout 与记录逐字节一致）。
- 结构化观测：`sources/observations/obs-c500-mcoplib-rmsnorm-rope-20261218.yaml`（`verification_status: complete`，`gaps: []`，边界写入 `summary`）。

## 适用范围与边界

- 仅代表本次单卡 C500 + 已安装 mcoplib 二进制（op.so SHA256 `e645d538…41e23`；运行时 MACA 3.10.1.11、构建 MACA 3.9.0.31，导入时会打印兼容性警告）在 seed `20261218`、3 组精确配置（head_dim=128，rope_dim=64/128，rope_offset=0，batch=2，cache_len=16/32）下的 packed NeoX rotate-half 默认 op 观测。wheel 仅报告短提交 `7419a0a`，完整 40-hex 源码未知，本卡不绑定源码快照，也不作源码级断言。
- 不覆盖 SGLang 服务/KV cache、`sgl_kernel.rotary_embedding` 入口、非零 `rope_offset`、其他 head_dim/布局、反向或性能；这些未测范围不作为负面结论。卡片保持 draft，待独立复核，不构成 stable 结论。
