---
type: Guide
title: 'C500 GEMM hardware envelope: static shared/stage accounting and mcTlass bridge'
description: C500 GEMM 硬件预算算例（mcTlass 桥接）：以手写 tmp_cute_ori.cuh 的 128x128x128、4-stage、256-thread/64-thread wave 常量为输入，独立复算 64 KiB 静态 shared（不乘 stage）、4 waves/block，在给定假设下给出至多 1 block/AP、4 waves/AP、12.5% thread/wave 的资源上限（非实际驻留保证），核算源级数组元素名义 192 个 32-bit/thread（非寄存器下界），核对 K 注释 256 与定义 128、int8 注释与 bfloat16 定义冲突，并用来源哈希与复算脚本取证。
tags:
- task.lookup
- task.optimization
- topic.hardware
- topic.performance
- topic.data_movement
- topic.operators
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/c500.md#L1-L227
  locator: wiki/hardware/c500.md
  role: reference
- key: wiki-memory
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/memory-hierarchy.md#L1-L256
  locator: wiki/hardware/memory-hierarchy.md
  role: reference
- key: wiki-c550
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/c550.md#L1-L231
  locator: wiki/hardware/c550.md
  role: reference
- key: exp-c500-device-query
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L1-L117
  locator: sources/experiments/exp-c500-device-query.md
  role: evidence
- key: wiki-mctlass-arch-mma
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-arch-mma.md#L1-L825
  locator: wiki/api/mctlass-arch-mma.md
  role: reference
- key: mctlass-mma-sm80
  snapshot: kernel-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/mma_sm80.h#L1-L2805
  locator: include/mctlass/arch/mma_sm80.h
  role: header
- key: local-manifest
  role: reference
  resource: sources/evidence/metax-hardware-m2-20261221/source-manifest.tsv
  locator: metax_agent4kernel_all-master relative paths + sha256
- key: local-readme
  role: reference
  resource: sources/evidence/metax-hardware-m2-20261221/README.md
  locator: source identity, recompute notes
- key: local-recompute
  role: reference
  resource: sources/evidence/metax-hardware-m2-20261221/recompute_c500_gemm_envelope.py
  locator: main()
- key: local-output
  role: reference
  resource: sources/evidence/metax-hardware-m2-20261221/raw-output.txt
  locator: SUMMARY recompute_c500_gemm_envelope.py PASS
- key: local-observation
  role: evidence
  observation: obs-metax-hardware-m2-derivation-20261221
  resource: sources/observations/obs-metax-hardware-m2-derivation-20261221.yaml
  locator: original_material.sha256 + environment.repro_sha256 + results
aliases:
- hw-c500-gemm-hardware-envelope
- C500 GEMM hardware envelope
- 为什么加 stage 后驻留会掉
- GEMM 硬件预算
- C500 GEMM shared 预算
- mcTlass 硬件预算
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: envelope-constants-source-conflict
  kind: code
  section: 工作算例：tmp_cute_ori.cuh 的常量与注释冲突
  scope:
    platforms:
    - c500
  evidence:
  - local-observation
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L11-L61
  note: 固定本地工作区手写模板 SHA256 14b38bf9…fa27；代码定义 kTileM/N/K=128/128/128、kStage=4、kThreadNum=256、kWarpSize=64、类型 T=maca_bfloat16；注释行 11-15 写 int8 与 Tile 128x128x256，与代码 K=128、bfloat16 冲突；kLdsNumPerThread 注释 16 与 sizeof(LdsType)/sizeof(T)=8 冲突（int8 口径残留）；独立脚本断言并输出。
- id: envelope-shared-stage-budget
  kind: code
  section: 共享内存与 stage 地址分配
  scope:
    platforms:
    - c500
  evidence:
  - local-observation
  - wiki-memory
  - exp-c500-device-query
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh#L61-L105
  note: 静态声明 __shared__ uint8_t smem[(kABSize+kABSize)*sizeof(T)]，kABSize=128*128=16384，sizeof(T)=2，故 smem_A=smem_B=32768 B，总 65536 B=64 KiB，不是 4×64 KiB=256 KiB；kStage 不增加数组维度，只用于同一数组内 LDS_OFS 偏移（stage 起始偏移 stage*kLdsRowStride*kTileK=0/8192/16384/24576 B）以及源级数组维度；脚本只检查这些 stage 起始偏移位于 64 KiB 数组内，不证明每次 LDS/STS 或 A/B 半区访问不越界，逐地址边界未验证。
- id: envelope-residency-and-registers
  kind: code
  section: 驻留上限与源级数组元素核算
  scope:
    platforms:
    - c500
  evidence:
  - local-observation
  - exp-c500-device-query
  - wiki-memory
  locator: wiki/hardware/c500.md#L49-L73
  note: 256 threads / 64-thread wave = 4 waves/block；在给定假设（C500 runtime 上限 2048 threads/AP、1024 threads/block、65536 B shared/AP 与 /block；该 block 静态 shared 按 65536 B 计且无动态/额外 shared；忽略分配粒度与其它限制）下，资源上限为至多 1 block/AP → 4 waves/AP = 256 threads/AP = 12.5% thread/wave；这是假设下的资源上限，不是实际驻留/占用率保证。源级声明数组元素按 32-bit 等价折算：accum 16×4 FP32=64 + a 64 + b 64 =192 个 32-bit/thread；这是名义数组总量，不是寄存器下界或实际寄存器分配（编译器可复用/消除/spill，地址/循环/输出未计），实际以目标编译资源报告为准。
- id: envelope-c550-estimate
  kind: doc
  section: C550 同族估算边界
  scope:
    platforms:
    - c550
  evidence:
  - wiki-c550
  - wiki-memory
  - exp-c500-device-query
  - local-observation
  locator: wiki/hardware/c550.md#L56-L77
  note: C550 与 C500 同属 XCORE 1.0，本算例的 64 KiB shared/AP、2048 threads/AP、1024 threads/block、131072×32-bit regs/AP 与 wave=64 在 C550 只能按 C500 family-inherited 估算，不是 C550 实测；C550 主机查询/编译资源报告是晋升条件；不得把 C500 推导的 1 block/AP 上限或 12.5% 上限估算写成 C550 验证结果或保证。
- id: envelope-mctlass-bridge
  kind: doc
  section: 与 mcTlass 的桥接
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - local-observation
  - wiki-mctlass-arch-mma
  - mctlass-mma-sm80
  - wiki-memory
  locator: wiki/api/mctlass-arch-mma.md#L41-L120
  note: 本手写模板不是 mcTlass SDK；桥接时把硬件预算映射到 mcTlass/消费者概念：64-lane wave→16x16 MMA（16x16x16 bf16 builtin，16x16x32 atom 常为两条 16x16x16 堆叠）、shared 64 KiB/AP 与 32 banks×4B、per-wave 256 MTREG/104 STREG、256-thread block=4 waves；public mcTlass 2.20.2 与消费者头文件存在操作数顺序冲突与版本差异，需回查 mctlass-arch-mma/threadblock-mma/warp-mma 卡并按目标编译验证。
- id: envelope-evidence-boundary
  kind: doc
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - local-observation
  locator: sources/evidence/metax-hardware-m2-20261221/README.md
  note: 只保存哈希、相对路径、行号与独立算术，不复制源码；未运行编译、mma 正确性、设备 launch 或性能基准；192 仅为源级数组元素名义 32-bit 等价总量（非寄存器下界），1 block/AP 与 12.5% 仅为给定假设下资源上限（非实际驻留保证），stage 起始偏移检查不证明逐次访问不越界；对齐、分配粒度、动态 shared、编译寄存器数与实际 launch 单列待核实。
---
# C500 GEMM hardware envelope：静态共享/stage 核算与 mcTlass 桥接

## 核心结论

- 手写案例 `tmp_cute_ori.cuh`（本地只读工作区，SHA-256 `14b38bf9…fa27`）的代码常量为 `kTileM/kTileN/kTileK = 128/128/128`、`kStage = 4`、`kThreadNum = 256`、`kWarpSize = 64`、`T = maca_bfloat16`；注释行写 `int8` 与 `Tile 128x128x256`，与代码冲突，必须按代码值并标冲突（见下）。
- `sizeof(T)=2` 时静态 shared 数组总大小是 `2 × 128 × 128 × 2 B = 65536 B = 64 KiB`（`smem_A` 与 `smem_B` 各 32 KiB）。`kStage` 在地址分配中是同一静态数组内的偏移/流水阶段索引，**不是额外四份 shared 缓冲**；把 64 KiB 再乘 4 得 256 KiB 是错误算法。`kStage` 相关检查只核对各 stage 行段起始偏移 0/8192/16384/24576 B 位于 64 KiB 数组内，不证明每次 LDS/STS 或 A/B 半区访问不越界。
- 256 线程按代码 `kWarpSize = 64` 得 **4 waves/block**。在给定假设（C500 runtime 上限 2048 threads/AP、1024 threads/block、65536 B shared/AP 与 /block；该 block 的静态 shared 按 65536 B 计且无动态/额外 shared；忽略分配粒度与其它限制）下，threads 侧至多 8 blocks/AP，shared 侧至多 `65536 / 65536 = 1 block/AP`，资源上限为 **至多 1 block/AP → 4 waves/AP → 256 threads/AP**，相对 2048 threads/AP 与 32 waves/AP 为 **12.5% thread/wave**。这只是假设下的资源上限，不是实际驻留或占用率保证；实际驻留取决于编译寄存器/spill、分配粒度、动态 shared 与运行时调度，可能更低。源级声明数组元素按 32-bit 等价折算为 192 个/thread，这是名义数组总量，不是寄存器下界或实际寄存器分配（编译器可复用、消除或 spill），实际以编译器资源报告为准。
- 本卡结论全部是**资源推导**，不是 C500 上的编译/launch/性能实测；C550 只能按 C500 family-inherited 同族估算，不能写成 C550 验证。

## 证据与来源身份

- 来源工作区：`metax_agent4kernel_all-master`；文件哈希与相对路径见 `sources/evidence/metax-hardware-m2-20261221/source-manifest.tsv`，来源见同名 README。本卡不复制代码片段，仅使用常量值、行号、哈希与独立算术。
- 主文件：`vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/inc/tmp_cute_ori.cuh`（630 行，SHA-256 `14b38bf91bf070a76e703f3793d33c9a110d70d18634279297b1b36b8baafa27`）。独立复算脚本 `sources/evidence/metax-hardware-m2-20261221/recompute_c500_gemm_envelope.py`（纯 Python 标准库；`--source-root` 可选复核 24 个 manifest 哈希；SHA-256 `9c13cbc13cf043f2195dc11ecd30dd5c5ef3b65a10ddf9755e773818b579e4d6`），一次运行输出见 `raw-output.txt`（SHA-256 `3b50acf83b02d23f82f179bcbe4af0d224b5164afd424ed7b2d161ccd082e88b`，末行 `SUMMARY recompute_c500_gemm_envelope.py PASS`）。
- 硬件上限来自固定旧 Wiki 的 2026-11-30 C500 运行时查询（`exp-c500-device-query`：104 AP、wave 64、2048 threads/AP、1024 threads/block、65536 B shared/AP 与 /block、131072×32-bit regs/AP、8 MiB L2），微架构补充来自旧 Wiki memory-hierarchy/c500 页；C550 继承边界来自 c550 页。

## 工作算例：tmp_cute_ori.cuh 的常量与注释冲突

| 常量/注释 | 代码值 | 来源 locator（相对工作区） | 独立复算值/硬件含义 |
|---|---|---|---|
| `kTileM/N/K` | 128 / 128 / 128 | `tmp_cute_ori.cuh:38-40` | tile 空间 128×128×128；K=128 |
| 文件头注释 Tile | 128×128×**256** | `tmp_cute_ori.cuh:11-15` | 与 `kTileK=128` 冲突；脚本断言 `header_k=256 != code_k=128` |
| 文件头注释 dtype | A/B 写 **int8**、C float | `tmp_cute_ori.cuh:11-16` | 与 `using T = maca_bfloat16`（`:30`）和 `sizeof(T)=2` 冲突；注释疑为 int8 旧模板残留 |
| `kStage` | 4 | `tmp_cute_ori.cuh:41` | 流水级数与 `a/b/accum` 第一维长度；脚本输出 `stages=4` |
| `kThreadNum` / `kWarpSize` | 256 / 64 | `tmp_cute_ori.cuh:42-43` | `kWaveNum = 4`；`kWaveM=2`、`kWaveN=2`（`:44-46`） |
| `kABSize` | `128×128 = 16384` | `tmp_cute_ori.cuh:47` | A/B 各 16384 个 T 元素 |
| `kLdgSize` / `kLdgNum` | 256×16 B = 4096 B；`16384×2/4096 = 8` | `tmp_cute_ori.cuh:50-54` | 每 stage `kLdgNumPerStage=8/4=2`；`kLdgNStride=128/2=64` |
| `kLdsNumPerThread` | `sizeof(LdsType)/sizeof(T)` = 16/2 = **8** | `tmp_cute_ori.cuh:57` | 注释写 `// 16`，与 2 B 的 bfloat16 不符（1 B int8 才是 16）；`kLdsNumPerK = 128/8/4 = 4` 与脚本一致 |
| `kLdsRowStride` / `kLdsColStride` | 32 / 32 | `tmp_cute_ori.cuh:59-60` | 用于 `LDS_OFS` 与 XOR swizzle 地址（`:193-213`） |
| `kSmemSize` 与静态数组 | 65536 B | `tmp_cute_ori.cuh:61,101` | 见下节；实际数组声明与 `kSmemSize` 一致 |

> 表中的冲突不影响按**代码**值复算预算，但任何直接复用注释（K=256 或 int8）都会把 tile/字节预算算错。独立脚本对这些冲突显式断言，避免只靠人工读注释。

## 共享内存与 stage 地址分配

| 项 | 公式/来源 | 结果 | 说明 |
|---|---|---|---|
| `smem_A` | `kABSize × sizeof(T)` = 16384×2 | 32768 B（32 KiB） | `T *smem_A = (T*)smem`（`tmp_cute_ori.cuh:104`） |
| `smem_B` | `kABSize × sizeof(T)` = 16384×2 | 32768 B（32 KiB） | `smem_B = smem_A + kABSize`（`:105`） |
| 静态 shared 总大小 | `(kABSize+kABSize)×sizeof(T)` = 2×128×128×2 | **65536 B（64 KiB）** | 声明为单个 `__shared__ uint8_t smem[...]`（`:101`），无 stage 维度 |
| `kStage` 的偏移角色 | `stage × kLdsRowStride × kTileK`（字节再乘 `sizeof(T)`） | stage 起始偏移 0 / 8192 / 16384 / 24576 B | `LDS_OFS` 在 `:209-224,249-...` 使用 0..3 stage 起始偏移；脚本只检查这些起始偏移位于 64 KiB 数组内。**这不证明每次访问不越界**：逐地址/半区访问是否在界内未验证，需完整索引、边界条件或运行期检查 |
| 若误乘 stage | 65536×4 | 262144 B（256 KiB） | 错误值；该 kernel 每 AP 只有 64 KiB shared，装不下 4 份 64 KiB |
| `bsm_ldgA/B` 别名 | `smem + kLdgSizePerWave×wave_id` 与 `smem + kABSize×sizeof(T) + ...` | 与 `smem_A/B` 共用同一 64 KiB 数组 | `:102-105`；加载缓冲与 matrix shared 共享同一数组区域，不另分配 |

> 边界限制：上述偏移检查只覆盖 stage 行段起始地址；它不证明循环内每次 LDS/STS、swizzle 地址或半区访问都不越界。实际访问边界需按完整地址表达式逐项核对或编译/运行期验证，本卡未完成。

**为什么“加 stage 后驻留会掉”要分情况**：若模板为每个 stage 分配独立 shared 缓冲，shared 随 stage 线性增长，可能压缩每 AP 的 resident block 数；但在 `tmp_cute_ori.cuh` 这个具体手写模板中，静态 shared 数组大小只由 `kABSize` 和 `sizeof(T)` 决定，`kStage=4` 只改变同一数组内的行段偏移与源级数组 `a[kStage][...]`/`b[kStage][...]` 的维度，**不会把 64 KiB 变成 256 KiB**。在这里，按给定假设（静态 shared 65536 B、无动态/额外 shared、忽略分配粒度等），64 KiB 静态 shared 给出的资源上限是至多 1 block/AP，而不是实际驻留保证；stage 增加主要增加源级数组维度与流水调度压力，而不是 shared 总量。两类模板不能混用结论。

## 驻留上限与源级数组元素核算

按 C500 runtime 上限（2026-11-30）并采用以下**给定假设**：该 block 的静态 shared 按 65536 B 计、无动态/额外 shared、忽略分配粒度与其它限制；下表给出资源**上限**，不是实际驻留保证：

| 限制维度 | 计算 | 假设下上限 | 说明 |
|---|---|---|---|
| Threads/AP | `2048 / 256` | 至多 8 blocks/AP | `max_threads_per_multiprocessor=2048`（runtime） |
| Shared/AP | `65536 / 65536` | **至多 1 block/AP**（按 65536 B 静态占用假设） | `shared_memory_per_multiprocessor=65536`（runtime）；与 per-block 上限相同 |
| Block 线程上限 | `256 ≤ 1024` | 不构成限制 | `max_threads_per_block=1024`（runtime）；每 block 4 waves |
| Block 数量上限（文档） | 文档最大 32 blocks/AP（source-reported，非 runtime 查询） | 不构成限制 | 与至多 1 block/AP 相比不紧 |
| 寄存器/编译资源 | 未编译 | 未验证 | 源级数组元素名义 192 个 32-bit/thread 不是寄存器下界或实际分配；编译器可复用/消除/spill |

- **waves/block**：`256 threads / 64 threads per wave = 4 waves`。
- **假设下的资源上限**：shared 侧最紧 → 至多 **1 block/AP = 4 waves/AP = 256 threads/AP**；相对 2048 threads/AP 与 32 waves/AP 为 **12.5% thread/wave**（若 4 waves 均匀分布到 4 个 PEU，约 1 wave/PEU，而每 PEU 硬件最大 8 waves，仅为分布假设）。该上限不是实际驻留保证：实际分配粒度、动态 shared、编译寄存器/spill、运行时调度都可能降低驻留，也可能因资源语义/实现细节不同而不适用；需目标机编译与运行时验证。
- **源级数组元素名义 32-bit 等价总量（每线程）**：`accum[kStage][kStage]` = 16 个 16×16 tile × 4 FP32 = 64；`a[kStage][kLdsNumPerK][2]` = 4×4×2 个 `ABType`（2×uint32）= 64；`b` 同样 64；按声明数组逐项折算合计 **192 个 32-bit/thread**（不含 `row_a/a_offs/b_offs_n/lds_k/asld/bsld/output/rowC`、地址与循环临时量）。这是源级数组元素的名义总量，**不是寄存器下界，也不是实际寄存器分配或可驻留判据**：编译器可以复用生命周期、消除死值、重排/折叠或 spill 到 private memory，实际寄存器数和 spill 完全未知；不能用 192 直接对照每 wave 256 MTREG 上限推断 occupancy，必须读目标编译器资源报告。
- **结论边界**：以上只是静态数组算术与给定假设下的资源上限；没有编译、没有 `--resource-usage` 读数、没有设备 launch 或实测占用率。实际驻留/占用率可能低于该上限（寄存器 spill 到 private memory、动态/额外 shared、分配粒度和运行时限制都可能影响），不能仅据此宣称任何实际 launch 能达到的驻留或性能。

## C550 同族估算边界

C550 与 C500 同属 XCORE 1.0，本卡的硬件上限（64 KiB shared/AP、2048 threads/AP、1024 threads/block、131072×32-bit regs/AP、wave=64、4 PEU/AP）在 C550 侧只能作为 **C500 family-inherited 同族估算**，不是 C550 实测。若把相同 `tmp_cute_ori.cuh` 预算外推到 C550，仍需在 C550 主机上确认：实际 AP/wave/shared/寄存器、编译器资源报告、实际 launch 配置；在此之前只写“C550 同族估算”，不得把 1 block/AP 上限或 12.5% 上限估算写成 C550 结论或保证。C600/C600-U 等其它型号不适用本估算。

## 与 mcTlass 的桥接

本文件是**手写 CuTe-style 模板案例**，不是 mcTlass SDK API 示例；它复用 CuTe 的 `make_tensor/local_tile` 风格（`tmp_cute_ori.cuh:93,119-126`）和 MACA builtins，而不是 mcTlass 的 `Mctlass`/`MctlassEx` 接口。库入口与示例见 [mctlass 指南](../../../kernel/shared/guides/mctlass.md)、[mctlass-example-dense-gemm](../../../kernel/mctlass/apis/mctlass-example-dense-gemm.md)、[dense GEMM 模板](../../../kernel/shared/examples/operator-template-mctlass-dense-gemm.md)。桥接规则：

| 硬件/模板概念 | 本算例取值 | mcTlass/消费者对应与查阅入口 |
|---|---|---|
| 调度单位 | 64-thread wave（`kWarpSize=64`） | 旧 Wiki 的 `mctlass/warp` 模板曾用 32-thread `kThreads` 作为模板约定，不是硬件 wave；见 [maca-execution-model](maca-execution-model.md) 与 [mctlass-warp-mma](../../../kernel/mctlass/apis/mctlass-warp-mma.md) |
| MMA atom | `__builtin_mxc_mma_16x16x16bf16(a,b,acc)`（`:76-77`） | 旧 Wiki 消费者 `MACA_16x16x16`/`MACA_16x16x32` 组合：16x16x32 FP16/BF16 常是两条 16x16x16；public mcTlass 2.20.2 有 bf16→float 16x16x16 特化（`mma_sm80.h:2780-2782`）；参见 [mctlass-arch-mma](../../../kernel/mctlass/apis/mctlass-arch-mma.md) 与 [matrix-compute](matrix-compute.md) |
| 操作数顺序 | 本文件第 77 行为 `(a, b, accum)`；本地 `kernel_utils.h:23` 为 `(b, a, accum)` | 固定源码之间存在冲突（见 [matrix-compute](matrix-compute.md)），必须按目标头文件与最小非对称正确性单测裁决，不能从 atom 名推断 |
| Shared 预算 | 64 KiB/AP 总静态数组；32 banks×4B、128 B/cycle/AP | [memory-hierarchy](memory-hierarchy.md)、[shared-memory-tiling](../../../kernel/shared/optimizations/shared-memory-tiling.md)、[mctlass-threadblock-mma](../../../kernel/mctlass/apis/mctlass-threadblock-mma.md)；多 stage 若为每 stage 独立缓冲需按 stage 数乘 shared |
| 寄存器/occupancy | 源级数组元素名义 192 个 32-bit/thread（非寄存器下界/实际分配）；给定假设下至多 1 block/AP / 12.5% 资源上限（非驻留保证）；每 wave 256 MTREG/104 STREG | [register-budgeting](../../../kernel/shared/optimizations/register-budgeting.md)、[mctlass-threadblock-mma](../../../kernel/mctlass/apis/mctlass-threadblock-mma.md)；用编译器资源报告验证 |
| 异步/同步 | `arrive_gvmcnt=64+count`、`arrive_bsmcnt=4096+128*count`（`:63-64`）；`ldg_b128_bsm_predicator`（`:79-91`） | [async-copy-maca](../../../kernel/shared/optimizations/async-copy-maca.md)、[double-buffering](../../../kernel/shared/optimizations/double-buffering.md)；`cp_async_fenc()` 在本地 `kernel_utils.h:3` 为空宏，不能当真实 fence（见旧 Wiki/异步卡） |
| 主机 launch | `tmp_test.cu:130` `dim3 block(256)`；`:146-147` grid `(ceil(M/128), ceil(N/128), batch)` | 主机只用 256-thread block 与 128×128 tile；`tmp_test.cu` 只是本地工作区宿主示例，未在 C500 重跑 |
| 编译标签 | 本地 `Makefile` 用 mxcc `-x maca`；另有 cucc `-arch=sm_80` 分支 | `-arch=sm_80` 是 cu-bridge 兼容级别，不是 `--offload-arch=xcore1000`；见 [compiler-targets](compiler-targets.md) |

- 该模板的 `MMA_STAGE_MNKx2` 宏每次调用一个 `16x16x16bf16` builtin（`:76-77`），16 个 `accum` tile 对应 `4×4` 16×16 输出分区（由 128×128 tile 分配 4 个 waves 推导），不是把 atom 名当 K=32。
- 本地手写模板与 mcTlass SDK 的版本/头文件不同：public mcTlass 2.20.2 在 `3d125cdd` 快照不含 `cute/` atoms，消费者（FlashMLA/flashattn/McFlashInfer）才 vendored `cute/`；不要用本卡的本地 `tmp_cute_ori.cuh` 替代 mcTlass API 文档或认为它是 SDK 特化。

## 对齐、分配粒度、动态 shared、寄存器与 launch（单列）

| 项 | 当前已知 | 尚未确认 / 待实现验证 |
|---|---|---|
| 对齐 | 声明为 `__shared__ uint8_t smem[...]`，随后 `reinterpret_cast` 成 `T*` 和 `ldstype*`（`:71-74,101-105`）；`LdgType`/`LdsType` 为 16 B 向量（`:31-32`），读地址按元素偏移计算 | `uint8_t` 数组基址对 16 B 向量的实际对齐由编译器保证程度未在固定规范确认；需看生成的 PTX/SASS 或编译期 `alignof`/静态断言；`__shared__` 对齐属性未在源文件显式声明 |
| 分配粒度 | AP shared 总 64 KiB 与 per-block 上限 65536 B（runtime） | 硬件/运行时按 block 分配 shared 的粒度（如 128B/256B/1KB）未在固定来源记录；若存在向上取整，按 64 KiB/AP 上限估算仍至多 1 个/AP（上限而非保证）；更小 tile 的计算需按粒度校正 |
| 动态 shared | 本文件只用静态 `__shared__` 数组，未使用动态 shared extern 声明或 launch 第三参数；`tmp_test.cu:149` launch 第三参数为 `0` | `cudaFuncSetAttribute`/动态 shared opt-in 与阈值行为未在 C500 本机测量；不要假设静态 64 KiB 与动态 64 KiB 的可用上限总是相同 |
| 编译寄存器数 | 源级数组元素名义 192 个 32-bit/thread（非寄存器下界）；本地 `Makefile`/工作台记录 `--resource-usage` 可查看编译报告（未运行） | 实际编译寄存器数、spill（`.local`/`ld.local`/`st.local`/`ldp`）与每 wave 256 MTREG/104 STREG 上限关系未知；必须用目标 mxcc 版本编译并读资源报告 |
| 实际 launch | `tmp_test.cu:130` block=256；`:146-147` grid=`(ceil(M/128), ceil(N/128), batch)`；`Makefile` 给出 mxcc/cucc flags | 未在本仓对 C500/C550 执行编译或 launch；实际 SKU/SDK/驱动、动态 shared、grid 与 L2 派发顺序均未测；不得声称性能/正确性 |
| C550 | XCORE 1.0 family-inherited 资源 | 需 C550 设备查询、编译资源报告与最小正确性/launch 验证后才能把“同族估算”改为实测 |

## 证据与验证边界

- **来源哈希**：`sources/evidence/metax-hardware-m2-20261221/source-manifest.tsv` 列出本工作区 24 个文件的相对路径、SHA-256、行数与角色；`recompute_c500_gemm_envelope.py --source-root <workspace>` 复核结果为 `files=24 mismatches=0`。主文件哈希 `14b38bf9…fa27` 与脚本常量一致。
- **独立复算**：脚本仅用 Python 标准库和代码常量，不读取/复制源码实现，不调用编译器/GPU（脚本 SHA-256 `9c13cbc13cf043f2195dc11ecd30dd5c5ef3b65a10ddf9755e773818b579e4d6`）；输出断言常量/注释冲突、64 KiB 静态数组、stage 起始偏移、192 个源级 32-bit 元素名义总量、给定假设下的至多 1 block/AP 资源上限与指标推导；输出同时显式标注 `is_register_lower_bound=False`、`per_access_bounds_proven=False`、`is_actual_residency_guarantee=False`。`raw-output.txt` 为完整一次运行输出（SHA-256 `3b50acf83b02d23f82f179bcbe4af0d224b5164afd424ed7b2d161ccd082e88b`）。
- **未做的事**：未在 C500/C550 上编译 `tmp_cute_ori.cuh`，未运行 `--resource-usage`，未做 MMA 正确性/输出哨兵、未 launch、未测 occupancy/带宽；没有新硬件测量。对齐、分配粒度、动态 shared、编译寄存器数与实际 launch 均见上表单列。
- **冲突处理**：注释 `K=256`/int8 与代码 `K=128`/`bfloat16` 冲突以代码为准并保留原文位置；操作数顺序冲突未裁决，指向上层矩阵卡与独立验证建议。

## 相关卡与参考

- [hw-c500](c500.md) · [hw-c550](c550.md) · [hw-maca-execution-model](maca-execution-model.md) · [hw-memory-hierarchy](memory-hierarchy.md) · [hw-matrix-compute](matrix-compute.md) · [hw-compiler-targets](compiler-targets.md)
- [hw-metax-hardware-model-lookup](metax-hardware-model-lookup.md) · [hw-c600u-software-evidence](c600u-software-evidence.md)
- [mctlass 指南](../../../kernel/shared/guides/mctlass.md) · [mctlass-arch-mma](../../../kernel/mctlass/apis/mctlass-arch-mma.md) · [mctlass-threadblock-mma](../../../kernel/mctlass/apis/mctlass-threadblock-mma.md) · [mctlass-warp-mma](../../../kernel/mctlass/apis/mctlass-warp-mma.md)
- [shared-memory-tiling](../../../kernel/shared/optimizations/shared-memory-tiling.md) · [register-budgeting](../../../kernel/shared/optimizations/register-budgeting.md) · [async-copy-maca](../../../kernel/shared/optimizations/async-copy-maca.md) · [double-buffering](../../../kernel/shared/optimizations/double-buffering.md)
- 证据：`sources/evidence/metax-hardware-m2-20261221/{README.md,source-manifest.tsv,recompute_c500_gemm_envelope.py,raw-output.txt}`
- 旧 Wiki 固定来源：`wiki/hardware/c500.md`、`wiki/hardware/memory-hierarchy.md`、`wiki/api/mctlass-arch-mma.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（快照 `kernel-kernelwiki-738a1268`）。
