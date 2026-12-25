---
type: Guide
title: C500 实机观测：MACA 3.10.1 设备属性、已安装 mcTlass 2.10.0 头文件与最小 dense GEMM（2026-12-21）
description: 在单张空闲 MetaX C500（GPU 0）容器内实测 torch 设备属性（104 AP、wave 64、shared_memory_per_multiprocessor/block/optin 均 65536 B 等）与版本，核对 /opt/maca-3.10.1/include/mctlass 2.10.0 头文件哈希（无 Git 修订），并用已安装 mcTlass 编译运行 BF16 128³ MacaGemmGrouped 单问题 dense GEMM（哨兵、显式同步、CPU double 参考全部通过）；仅绑定该环境与模板。
tags:
- task.validation
- topic.hardware
- topic.precision
aliases:
- header-hash-3d125cdd
- cube-sentinel-check
- macagroupedgemm-128
- binary-header-check
- header-check
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: obs
  role: evidence
  observation: obs-c500-mctlass-dense-gemm-20261221
  resource: sources/observations/obs-c500-mctlass-dense-gemm-20261221.yaml
- key: pub-mctlass-h
  snapshot: kernel-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/mctlass.h#L1-L209
  locator: include/mctlass/mctlass.h
  role: reference
- key: pub-mctlass-gemm
  snapshot: kernel-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/gemm.h#L1-L771
  locator: include/mctlass/gemm/device/gemm.h
  role: reference
- key: pub-mctlass-arch
  snapshot: kernel-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/arch.h#L1-L106
  locator: include/mctlass/arch/arch.h
  role: reference
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: c500-device-properties-20261221
  kind: experiment
  section: 设备与版本观测
  scope:
    platforms:
    - c500
  evidence:
  - obs
  locator: raw-output.txt
  note: 单张空闲 C500 GPU 0 的 torch 设备属性观测：104 AP、warp_size=64、2048 threads/AP、1024 threads/block、shared_memory_per_multiprocessor=shared_memory_per_block=shared_memory_per_block_optin=65536 B、131072 regs/AP、8 MiB L2、68283269120 B 显存、memory_clock_rate=1800000、memory_bus_width=4096、clock_rate=1600000、compute capability 8.0；空闲 mx-smi 读数 XCORE 428 MHz/MC 1800 MHz、功率上限 350 W。仅该容器环境，不外推到 C550/C600U 或其他 SKU。
- id: installed-mctlass-headers-20261221
  kind: experiment
  section: mcTlass 头文件与版本
  scope:
    platforms:
    - c500
  evidence:
  - obs
  - pub-mctlass-h
  - pub-mctlass-gemm
  - pub-mctlass-arch
  locator: raw-output.txt
  note: 该容器 /opt/maca-3.10.1/include/mctlass/version.h 报告 2.10.0 且 getGitRevision() 为空；可见 mctlass 头文件 653 个、mctlassEx 头文件 1 个；mctlassEx Python 包 0.1.1+metax3.10.1.3torch2.10（wheel archive sha256 a100428b…）。关键头文件/库 SHA256 已记录；对照公开快照 kernel-mctlass-3d125cdd，mctlass.h 与 gemm/device/gemm.h 哈希相同，但 arch/arch.h 不同，不证明整树等价。
- id: mctlass-dense-gemm-bf16-20261221
  kind: experiment
  section: 最小 dense GEMM 编译与运行
  scope:
    platforms:
    - c500
  evidence:
  - obs
  locator: raw-output.txt
  note: 使用已安装 mcTlass 2.10.0 头文件与 mxcc 1.0.0 (a4e493749b) 编译 MacaGemmGrouped 单问题 BF16 128x128x128 dense GEMM（128x128x128 CTA、64x64x128 warp、16x16x16 instr、2 stages、256 threads、alpha=1、beta=0），编译退出 0（22 条 warning 诊断，6 host warnings）；GPU 0 运行 initialize/run 状态 0、显式 mcDeviceSynchronize 返回 0、NaN 哨兵 0x7FC0 剩余 0、nan_count=0、mismatch=0 vs 独立 CPU double 参考（max_abs=0.00381660461，rmse=0.00144224636，atol=rtol=0.01）。仅此模板/布局/dtype/shape/环境。
- id: observation-scope-boundary-20261221
  kind: experiment
  section: 适用范围与边界
  scope:
    platforms:
    - c500
  evidence:
  - obs
  note: 边界仅在正文说明；不覆盖其他平台、MACA/torch/mxcc 版本、dtype/tile/shape/layout、公开头文件等价性或性能；未测项不构成结论。
---
## 设备与版本观测

2026-12-21 在单张空闲 MetaX C500（GPU 0；运行前后 `mx-smi` 显示 0% 利用率、Available、无进程）上，以 `CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0` 运行 `torch.cuda.get_device_properties(0)`：

| 属性 | 实测值（本次容器） |
|---|---|
| Device / gcnArchName | MetaX C500 / MetaX C500 |
| Compute capability | 8.0（`major=8, minor=0`；MACA 兼容号，不是 NVIDIA SM 8.0） |
| AP 数 | 104 |
| Wave 大小（`warp_size`） | 64 |
| Max threads/AP | 2048 |
| Max threads/block | 1024 |
| Shared memory/AP（`shared_memory_per_multiprocessor`） | 65536 B（64 KiB） |
| Shared memory/block（`shared_memory_per_block`） | 65536 B（64 KiB） |
| Shared memory/block opt-in（`shared_memory_per_block_optin`） | 65536 B（64 KiB） |
| Registers/AP | 131072 × 32-bit |
| L2 | 8388608 B（8 MiB） |
| Total memory | 68283269120 B（torch 属性；mx-smi 容量显示 65536 MiB） |
| `memory_clock_rate` / `memory_bus_width` | 1800000 / 4096 |
| `clock_rate` | 1600000 |

- **两种 shared 限制**：`shared_memory_per_multiprocessor` 与 `shared_memory_per_block` 本次均报告 65536 B（64 KiB）；torch 同时暴露 `shared_memory_per_block_optin=65536 B`。该观测只确认属性值，不证明多 block 共存时的实际分配行为或旧资料中“16 KiB/block”口径。
- **wave**：`warp_size=64`，与既有 C500 64-thread wave 记录一致；不是 32。
- **时钟口径分开**：torch 属性 `clock_rate=1600000` 与空闲时 `mx-smi --show-clock` 的 `XCORE 428 MHz`、`MC 1800 MHz` 不是同一观测口径（属性字段 vs 当前动态频率）；本卡不把任一值当作稳态或锁频频率，也未测频率随负载变化。板卡功率上限读数为 `350.000 W`。
- **软件版本**：KMD 2.15.9、mx-smi 3.100.0、MACA 3.10.1.11、BIOS 1.25.1.0、mxcc 1.0.0 (a4e493749b)、Python 3.12.11、torch 2.10.0+metax3.10.1.3（`torch.version.maca` 字段为 `3.10.1.3`，`torch.version.cuda` 字段为 `11.6`）。

## mcTlass 头文件与版本

- 容器内 `/opt/maca -> /opt/maca-3.10.1`，实际可见 `/opt/maca-3.10.1/include/mctlass`（653 个 `.h/.hpp/.cuh/.inl` 头文件）与 `/opt/maca-3.10.1/include/mctlassEx/mctlassEx.h`（1 个头文件）。
- `mctlass/version.h`（SHA256 `98e217477162a2ce95cd74f496191de3ef90ab6aac278f7cda47487a014f7791`）报告 `MCTLASS_MAJOR/MINOR/PATCH = 2/10/0`，`getVersionString()` 为 `"2.10.0"`，`getGitRevision()` 返回空字符串：**版本号 2.10.0，但该安装树没有可回查的 Git 修订**。
- 关键头文件 SHA256 摘录：`mctlass/mctlass.h` 为 `9fcb4c55…3118f6`、`mctlass/gemm/device/gemm.h` 为 `548e7e5e…0c05f`、`mctlass/arch/arch.h` 为 `2054342a…4c279`、`mctlass/gemm/device/maca_gemm_grouped.h` 为 `a6b0d0cb…77d09`、`mctlass/arch/maca_mma.h` 为 `d3903b82…ba3df1`、`mctlass/gemm/threadblock/maca_mma_multistage.h` 为 `517f0a52…eae15c`、`mctlass/gemm/warp/maca_mma_tensor_op.h` 为 `bd34c306…b4ae0`、`mctlass/kernel_launch.h` 为 `292d1235…21c7a`、`mctlassEx/mctlassEx.h` 为 `ad51cba1…87ce`（完整哈希见 raw-output 与 observation）。
- 与公开快照 `MetaX-MACA/mcTlass@3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d` 对照：`mctlass.h` 与 `gemm/device/gemm.h` 的 SHA256 相同，但 `arch/arch.h` 不同（公开快照 `220ddc6d…ef7161` vs 本安装树 `2054342a…4c279`）。因此只能说明本 SDK 3.10.1 树的部分文件与公开快照重合，**不能把本卡头文件证据当作公开快照的逐字节等价物或源码级结论**。
- 同镜像另有 Python 包 `mctlassEx 0.1.1+metax3.10.1.3torch2.10`（安装 wheel 归档 SHA256 `a100428b0f4f9eae2da9c9a10f0339c502c5960075d375a681dc652c7563642b`），以及 `/opt/maca-3.10.1/lib/libmctlassEx.so`（`82dbecd1…16ce6`）与 `mctlassEx_xcore1000/1500/1600.mcfb`；本次未调用 mctlassEx Python API。

## 最小 dense GEMM 编译与运行

- **探针**：`probe_dense_gemm.cu` 仅使用安装头文件，显式实例化
  `mctlass::gemm::device::MacaGemmGrouped<bfloat16_t, RowMajor, bfloat16_t, ColumnMajor, bfloat16_t, RowMajor, float, OpClassTensorOp, Sm80, GemmShape<128,128,128>, GemmShape<64,64,128>, GemmShape<16,16,16>, LinearCombination<bfloat16_t,4,float,float>, GemmBatchedIdentityThreadblockSwizzle, 2, 4, 4>`；
  以 `problem_count=1` 表示单个 dense 问题，并 `static_assert(Gemm::GemmKernel::Mma::MacaSpecialTag)` 防止落回空的通用模板。`Sm80` 是模板 tag，不是 MetaX 芯片身份。
- **编译**：`mxcc -x maca -std=c++17 -O2 -Wno-macro-redefined -I/opt/maca/include probe.cu -o probe --maca-path=/opt/maca -lmcruntime`，退出码 0；编译日志 269 行、22 条 warning 诊断，末尾汇总 `6 warnings generated when compiling for host.`。未修改 SDK 头文件。
- **运行与布局**：A 为 `(M,K)` 行主序，B 以 `(N,K)` 行主序存储（逻辑 `(K,N)` 列主序），C/D 为 `(M,N)` 行主序，`alpha=1, beta=0`；实际 `threadblock=128x128x128`、`warp=64x64x128`、`instr=16x16x16`、`stages=2`、`alignA=4`、`alignB=4`、`threads=256`、`workspace=0`、`can_implement=0`、`initialize=0`、`run=0`。
- **哨兵、同步与独立参考**：C 在设备上先写满 BF16 quiet-NaN 位型 `0x7FC0`（若 kernel 未写回则保持哨兵）；运行后显式调用 `mcDeviceSynchronize()` 返回 `0`（`no error`），回拷后 `sentinel_remaining=0`、`nan_count=0`。CPU 参考使用输入中实际存储的 BF16 值转 double 累加：`mismatch=0`（`atol=0.01, rtol=0.01`），`max_abs=0.00381660461`、`rmse=0.00144224636`；样本 `C[0]=0.578125`、`C[1,1]=-0.77734375`、`C[last]=1.1796875`。
- **结论范围**：该结果仅证明本次安装 SDK + 该模板/布局/BF16/128³ 形状 + 单张 C500 上，`MacaGemmGrouped` 单问题路径可编译、同步完成、覆盖全部输出并与独立参考一致；未测试 FP16/FP32/INT8、其他形状/tile/warp、`device::Gemm`、`MacaGemmUniversal`、公开 2.20.2 头文件或其他 epilogue，也不包含计时/性能结论。

## 实验条件

- 设备：单张 MetaX C500（65536 MiB，GPU 0；运行前后 `mx-smi` 显示 0% 利用率、Available、无进程；GPU 1–6 空闲未使用，GPU 7 Not Available 已排除），`CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0`（torch 可见 1 卡）。
- 软件：KMD 2.15.9、mx-smi 3.100.0、MACA 3.10.1.11、BIOS 1.25.1.0、mxcc 1.0.0 (a4e493749b)、Python 3.12.11、torch 2.10.0+metax3.10.1.3、已安装 mcTlass 2.10.0 头文件、mctlassEx 0.1.1+metax3.10.1.3torch2.10。
- 探针只在容器临时目录编译/运行，结束后已清理；无安装、无服务变更、无持久容器文件。

## 复现与证据

- 设备属性探针：`sources/evidence/c500-mctlass-dense-gemm-20261221/probe_device_env.py`；容器内 `CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0 python3 - < probe_device_env.py`，输出 `DEVICE_ENV` JSON。
- mcTlass 环境探针：`sources/evidence/c500-mctlass-dense-gemm-20261221/probe_mctlass_env.py`；容器内 `python3 - < probe_mctlass_env.py`，输出 `MCTLASS_ENV` JSON。
- 最小 dense GEMM：`sources/evidence/c500-mctlass-dense-gemm-20261221/probe_dense_gemm.cu`；在容器临时目录用上文 `mxcc` 命令编译后运行 `CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0 ./probe`，输出 `MCTLASS_INFO`/`MCTLASS_GEMM` 与 `RUN_RC=0`。
- 脱敏原始输出：`sources/evidence/c500-mctlass-dense-gemm-20261221/raw-output.txt`（SHA256 `23a704fa12d976307dd80b9cbb902c5f5b3a5180b4ea7a0ea66c9d810969abf1`；脚本与输出哈希见 evidence `README.md`）。
- 结构化观测：`sources/observations/obs-c500-mctlass-dense-gemm-20261221.yaml`（`verification_status: complete`，`gaps: []`，边界写入 `summary`）。

## 适用范围与边界

- 仅代表 2026-12-21 该单卡 C500 容器、MACA 3.10.1.11、torch 2.10.0+metax3.10.1.3、mxcc 1.0.0 (a4e493749b) 及记录哈希的安装头文件/库在所述输入上的观测；`mctlass/version.h` 无 Git 修订，不绑定公开 mcTlass 快照或源码级等价（仅 `mctlass.h`/`gemm/device/gemm.h` 哈希与公开 `3d125cdd` 相同，`arch/arch.h` 不同）。
- 不覆盖 C550/C600U、其他 MACA/torch/mxcc 版本、其他 GPU/SKU、多卡/多进程、其他 dtype/tile/shape/layout、非零 alpha/beta、split-K、bias/activation epilogue、SGLang/vLLM/mcoplib/mctlassEx Python 路径、性能或吞吐；未测项不构成负面结论。本卡为草稿，待独立复核，不构成 stable 结论。
