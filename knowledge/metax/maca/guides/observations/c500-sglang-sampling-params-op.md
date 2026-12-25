---
type: Guide
title: C500 实机观测：SGLang SamplingParams 与采样核（2026-12-18）
description: 在单张 MetaX C500 容器内对已安装 SGLang 0.5.19+512ddff883.maca3.10.1.13 做短测试：CPU/Python-only SamplingParams greedy 与无效 top_p/limits 37/37 通过；cuda:0 采样 renorm 核与 CPU FP32 参考 5/5 通过；不使用服务器或 KV cache。
tags:
- task.validation
- topic.precision
aliases:
- sampling-params-cpu
- softmax-fallback-check
- cpu-python-check
- 37-case-check
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-18'
sources:
- key: obs
  role: evidence
  observation: obs-c500-sglang-sampling-20261218
  resource: sources/observations/obs-c500-sglang-sampling-20261218.yaml
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: sampling-params-cpu-greedy-limits
  kind: experiment
  section: 实验结论
  scope:
    platforms:
    - c500
    framework: sglang
  evidence:
  - obs
  locator: raw-output.txt
  note: CPU/Python-only（无 torch tensor/设备核）对已安装 SGLang 0.5.19+512ddff883.maca3.10.1.13 的 SamplingParams 运行 37 例全部符合记录行为：temperature=0.0 归一化为 temperature=1.0/top_k=1；无效 top_p/limits 与 stop/regex 上限抛指定 ValueError。仅针对该安装版本，不外推到其他版本或服务端行为。
- id: sampling-op-device-cpu-ref
  kind: experiment
  section: 实验结论
  scope:
    platforms:
    - c500
    framework: sglang
  evidence:
  - obs
  locator: raw-output.txt
  note: 单张 C500 cuda:0、float32 [3,16]、seed 20261218 上调用 sglang.kernels.ops.sampling.top_p_renorm_probs/top_k_renorm_probs；5/5 与 CPU FP32 参考在 atol/rtol=1e-5、zero-mask 全等、row-sum 误差<=1.19e-7 下通过；仅针对该安装文件/二进制与这些输入。
---
## 实验结论

2026-12-18 在单张空闲 MetaX C500（GPU 0）的现有容器内，对已安装 SGLang 0.5.19+512ddff883.maca3.10.1.13 运行短测试（未启动服务器、无下载/安装、无持久文件写入）。CPU 与设备结果分开记录：

| 范围 | 执行上下文 | 输入 | 用例 | 结果 |
|---|---|---|---|---|
| `SamplingParams` greedy / 无效 `top_p` / limits | CPU/Python-only（无 torch tensor、无设备核） | 纯 Python 参数对象 | 37 | 37/37 通过 |
| `sglang.kernels.ops.sampling` renorm 核 | 设备 `cuda:0`（MetaX C500）+ CPU FP32 参考 | float32 `[3, 16]`，seed `20261218` | 5 | 5/5 通过 |

- **CPU/Python-only**：`SamplingParams(temperature=0.0)` 构造后为 `temperature=1.0, top_k=1`（greedy 判据 `top_k<=1`；显式 `top_k=5` 被覆盖，`temperature=5e-7` 同；`temperature=1e-6` 不触发 greedy）；`top_k=-1` 归一化为 `TOP_K_ALL=1073741824`。`verify(32000)` 对 `top_p` 为 `0.0`/`-0.1`/`1.0001`/`nan` 抛 `ValueError`（`top_p must be in (0, 1], got ...`）；对 `temperature` 为负/非有限、`min_p` 越界、`top_k=0`、frequency/presence/repetition penalty 越界、`min_new_tokens=-1`、`max_new_tokens=-1`、`min_new_tokens=10 > max_new_tokens=5`、`beam_width=0`、`logit_bias` 键 `-1`/`32000`、`json_schema`+`regex` 冲突均抛记录中的 `ValueError`；`max_new_tokens=0,min_new_tokens=0` 与 `max_new_tokens=None,min_new_tokens=5` 通过。`normalize(tokenizer=None)` 对 33 个 stop、33 个 stop_regex、257 字节 stop_regex 先抛数量/长度上限错误；32 个 stop、256 字节 stop_regex、`min_new_tokens=1` 则因需要 tokenizer 抛 `unavailable when skip_tokenizer_init=True`；`min_new_tokens=0` 归一化成功。完整 37 例消息见 `raw-output.txt`。
- **设备采样核**：在 `cuda:0` 上调用 `sglang.kernels.ops.sampling.top_p_renorm_probs` / `top_k_renorm_probs`（kernel selector 的 AOT 目标解析为 `sgl_kernel.sampling` 对应函数）；输入概率在 CPU 生成（seed `20261218`，`softmax(randn(3,16))`）后复制到设备，参考在 CPU 以 FP32 计算。5/5 通过：zero mask 全部相等，row-sum 最大绝对误差 ≤ `1.19e-7`，相对 CPU 参考 `max_abs` 为 `0`–`5.96e-8`（`atol=rtol=1e-5`）；`top_k` 逐行 `[1,3,5]` 的 k=1 行取 argmax 与 CPU 一致（`4 == 4`）。
- **CPU vs 设备边界**：`SamplingParams` 测试不创建任何 torch tensor 或设备 kernel；单卡可见仅因导入已安装 `sglang` 包时执行 `torch.cuda.get_device_name(0)`（导入后 `torch.cuda.is_initialized()` 为 true）。设备测试才实际使用 `cuda:0` 张量与采样核，并将输出拷回 CPU 比较。

## 实验条件

- 设备/环境：单张 MetaX C500（65536 MiB，GPU 0，运行前 `mx-smi` 显示 Available、0% 利用率），`CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0`（torch 可见 1 卡）。
- 软件：KMD 2.15.9、mx-smi 3.100.0、MACA 3.10.1.11、BIOS 1.25.1.0、mxcc 1.0.0 (a4e493749b)、Python 3.12.11、torch 2.10.0+metax3.10.1.3、sglang 0.5.19+512ddff883.maca3.10.1.13、sglang_kernel 0.4.6.post1+maca3.10.1.13.torch2.10.0、flashinfer 0.2.6+metax3.10.1.3torch2.10（导入时 mcoplib 横幅显示 0.4.13+g7419a0a.maca3.9.0.31.torch2.10 及 MACA 3.10.1.11/3.9.0.31 兼容性警告）。
- 文件/二进制 SHA256：`sglang/srt/sampling/sampling_params.py` `64f70d91…e6994f`；`sglang/srt/sampling/sampling_batch_info.py` `e2eae72a…ef9004`；`sglang/kernels/ops/sampling/__init__.py` `1c7676b6…d55ef75`；`sgl_kernel/sampling.py` `63a36689…2684e7c`；`flashinfer/data/aot/sampling/sampling.so` `361dab21…f125dfe`（完整哈希见 observation/raw-output）。
- 参数：`SamplingParams` 无随机种子；设备用例 seed `20261218`、batch 3、vocab 16、float32、`atol=rtol=1e-5`、row-sum 容差 `1e-5`；无计时或性能测试。

## 复现与证据

- CPU/Python-only 复现：`sources/evidence/c500-sglang-sampling-20261218/repro_sampling_params_cpu.py`；命令：`CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0 python3 - < sources/evidence/c500-sglang-sampling-20261218/repro_sampling_params_cpu.py`。
- 设备采样核复现：`sources/evidence/c500-sglang-sampling-20261218/repro_sampling_op_device.py`；命令：`CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0 python3 - < sources/evidence/c500-sglang-sampling-20261218/repro_sampling_op_device.py`。
- 脱敏原始输出：`sources/evidence/c500-sglang-sampling-20261218/raw-output.txt`（SHA256 `4644bf4ef39f0501ae100ab3059d5d28e8216a4c2325ec7d70bf1ce553f17cd9`；两段 stdout 与重放一致）。
- 结构化观测：`sources/observations/obs-c500-sglang-sampling-20261218.yaml`（`verification_status: complete`，`gaps: []`，边界写入 `summary`）。

## 适用范围与边界

- 仅代表该单卡 C500 容器 + 已安装文件/二进制（见上方 SHA256；包版本仅含短提交 `512ddff883`，完整 40-hex 源码未知）在所列 37 个参数校验案例与 5 个采样核输入上的观测；不绑定源码快照，也不作源码级断言。
- 未启动 SGLang 服务器，未运行模型前向/logits、KV cache、`sampling_from_probs`/`min_p` 或实际采样 token 序列，未覆盖其他形状/数据类型/卡型/性能；这些未测范围不作为结论。卡片保持 draft，待独立复核，不构成 stable 结论。
