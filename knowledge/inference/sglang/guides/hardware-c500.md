---
type: Guide
title: MetaX C500 硬件档案与 sglang 约束（KernelWiki + v0522）
description: C500 的 runtime-verified 规格、带宽口径、wave64/shared/寄存器执行约束，以及 v0522 sglang 的 MHC、tilelang 与 SBO 对应点。
tags:
- task.lookup
- topic.hardware
- topic.architecture
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: kw-c500
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/c500.md#L49-L108
  locator: wiki/hardware/c500.md:49-108
  role: reference
- key: kw-c500-limits
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/c500.md#L132-L153
  locator: wiki/hardware/c500.md:132-153
  role: constraint
- key: kw-c500-diff
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/c500.md#L155-L182
  locator: wiki/hardware/c500.md:155-182
  role: reference
- key: kw-sdk
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L29-L80
  locator: sources/sdk/3.8.2.6/environment.md:29-80
  role: reference
- key: sbo
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/single_batch_overlap.py#L116-L126
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:116-126
  role: implementation
- key: mhc
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/layernorm/mhc.py#L509-L513
  locator: python/sglang/kernels/ops/layernorm/mhc.py:509-513
  role: implementation
- key: tilelang
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsa/tilelang_kernel.py#L283-L289
  locator: python/sglang/kernels/ops/attention/dsa/tilelang_kernel.py:283-289
  role: implementation
- key: tilelang2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsa/tilelang_kernel.py#L314-L318
  locator: python/sglang/kernels/ops/attention/dsa/tilelang_kernel.py:314-318
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/hardware/c500.md
  locator: knowledge/metax/hardware/c500.md
  role: reference
aliases:
- hw-c500
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: kw-c500-runtime
  kind: doc
  section: 运行时实测档案
  scope:
    platforms:
    - c500
    framework: sglang
  evidence:
  - kw-c500
  - kw-sdk
  note: KernelWiki 2026-11-30 在一台 8xC500（MACA 3.8.2.6、mxcc 1.0.0、KMD 2.15.9、torch 2.10.0+metax3.8.2.2）实测：104 AP、wave=64、2048 threads/AP、1024 threads/block、shared 65536 B/AP 与 /block、131072x32-bit regs/AP、L2 8 MiB、显存 68283269120 B（63.6 GiB 可用）、memory clock 1800 MHz、bus 4096 bit、compute capability 8.0（MACA 兼容号）。
  locator: wiki/hardware/c500.md:53-70
- id: kw-c500-bw
  kind: doc
  section: 带宽与微架构口径
  scope:
    platforms:
    - c500
    framework: sglang
  evidence:
  - kw-c500
  note: 1843.2 GB/s 是 2×1800MHz×4096bit/8 的推断上限；gpuBenchmark 单次未锁频实测：只读 1558 GB/s，copy 单向 679 GB/s（读写合计 1358 GB/s）。PEU/VPG/MTE、~60-64 cycle shared、L2 ~200ns、HBM >400ns 等为 source-reported。
  locator: wiki/hardware/c500.md:74-108
- id: kw-c500-constraints
  kind: doc
  section: 执行约束
  scope:
    platforms:
    - c500
    framework: sglang
    branch: v0522
  evidence:
  - kw-c500-limits
  - mhc
  - tilelang
  - tilelang2
  note: 每 AP 2048 线程、每 block 1024、shared 64KiB 由驻留 block 共享；wave 64，32-bit shuffle mask 只覆盖半 wave，应使用 64-bit mask 或内置 wave 归约；LLVM 编译器目标 xcore1000，PTX/NVRTC 支持有限；每 wave cap 256 MTREG/104 STREG（source-reported），STREG 推导 7 waves/PEU。v0522 MACA 代码相应：MHC prenorm 128 线程/boundary 64；tilelang DSA 按 shared_memory_per_block 降档（<160KB stages/2，<96KB block_I 与 threads 各/2），MACA head_tile=16（注释指 C500x/C588 64KiB block 限制）。
  locator: python/sglang/kernels/ops/attention/dsa/tilelang_kernel.py:283-318
- id: v0522-c500-sbo
  kind: code
  section: sglang v0522 对应
  scope:
    platforms:
    - c500
    framework: sglang
    branch: v0522
  evidence:
  - sbo
  note: v0522 SBO combine-down-GEMM 双流重叠设备名白名单为 ("MetaX C550","MetaX C500")；C500 命中该白名单（仅代码路径，正确性/性能未实测）；不在名单时首次 forward 抛 ValueError("Current sbo only support C550/C500")；MACA 路径 MIN_BLOCK_M=128。
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:116-126
---
## 运行时实测档案

KernelWiki 在 2026-11-30 于一台 8×C500 主机（MACA SDK 3.8.2.6、mxcc 1.0.0、KMD 2.15.9、torch 2.10.0+metax3.8.2.2）通过 `torch.cuda.get_device_properties` 与 `mx-smi` 采集：

| 属性 | 值 | 证据等级 |
|---|---|---|
| 设备名 | MetaX C500（MXC500） | runtime-verified |
| AP 数 | 104 | runtime-verified |
| Wave size | 64 threads | runtime-verified |
| Max threads/AP, /block | 2048 / 1024 | runtime-verified |
| Shared memory/AP, /block | 65536 B（64 KiB） | runtime-verified |
| Registers/AP | 131072 × 32-bit | runtime-verified |
| L2 | 8 MiB | runtime-verified |
| 显存容量 | 68283269120 B（mx-smi 65536 MiB，63.6 GiB 可用） | runtime-verified |
| Memory clock / bus | 1800 MHz / 4096 bit | runtime-verified |
| Core clock（观察） | 1125 MHz | runtime-observed |
| Board power limit（观察） | 350 W | runtime-observed |
| Compute capability | 8.0（MACA 兼容号，不是 NVIDIA SM 8.0） | runtime-verified |

## 带宽与微架构口径

- **HBM 带宽**：1843.2 GB/s 是按 `2×1800MHz×4096bit/8` 推断的上限，不是测量；gpuBenchmark 单次未锁频实测只读 1558 GB/s、copy 单向 679 GB/s（读写合计 1358 GB/s）。mcoplib 的 “1.55 TB/s” 与只读实测一致，不应写成双向带宽。
- **source-reported 微架构**：4 PEU/AP、8 resident waves/PEU、4 VPG/PEU；shared ~60–64 cycles、L2 ~200 ns、HBM >400 ns；Vector L1 默认关闭；GVM/BSM buffer 阈值等来自 vendor deck / 微基准表，不是本页实测。
- 编译目标 `xcore1000`/`__MACA_ARCH__=1000`（1008 也被 mcoplib 注为 C500 分支），`-arch=sm_80` 只是 cu-bridge 的 CUDA 兼容级别，不等同于设备镜像。

## 执行约束

- 64-lane wave：32-bit shuffle mask 只覆盖半个 wave；规约/scan 应使用 64-bit mask 或内置 wave 归约；硬编码 32-lane 的 CUDA kernel 即使能编译也会算错。
- Shared memory 每 AP 与每 block 都是 64 KiB，且驻留 block 共享 AP 容量；不要按每 block 独占 64 KiB 规划多 block 占用率。
- 每 wave 上限 256 MTREG、104 STREG（source-reported）；按 STREG 公式 `floor(800/104)=7` waves/PEU，低于硬件 8 wave，需用编译器 occupancy report 确认。
- PTX/NVRTC 支持有限；private memory 实际在片外，spill 代价高；避免热路径 global atomics。
- v0522 代码落点：`mhc.py:510-512` 在 MACA 用 128 线程、boundary 64；`tilelang_kernel.py:283-289` 在 `shared_memory_per_block < 160 KB` 时 `num_stages/=2`，`<96 KB` 时 `block_I/=2`、`threads/=2`；`:314-318` 注释说明 C500x/C588 64 KiB block 限制下 `head_tile=16`。

## sglang v0522 对应

- SBO combine-down-GEMM 双流重叠白名单含 `MetaX C500`（`single_batch_overlap.py:124-125`），不在名单抛 `ValueError("Current sbo only support C550/C500")`，且发生在首次 forward；MACA 路径 `MIN_BLOCK_M=128`。
- 量化/W4A8 等路径按 `is_maca()` 与 mctlassEx 选择；本卡不把 C500 的 FP8 MMA 指令存在等同于 FP8 attention/KV 可用；FP8 KV 在 KernelWiki matrix-compute 页有 FlashMLA 拒绝记录。

## 证据边界

- 以上硬件数值来自 KernelWiki MIT 快照；`runtime-verified` 行仅限该次主机/软件版本。

## 限制

- KernelWiki 的 C500 runtime 数据来自外部单机记录（2026-11-30），本卡未重跑设备查询；sglang 性能与正确性未实测。
- 第三方 SKU/带宽/功耗等非本卡 primary 来源数据未纳入；本卡只按 KernelWiki 固定快照与 v0522 源码核对。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`hardware-c500`（`knowledge/metax/hardware/c500.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`doc-main-guide`、`src-metax-docs`
- 旧字段 `type`：`Guide`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`hw-c500`（`knowledge/metax/hardware/c500.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`hardware`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`
- 旧字段 `confidence`：`source-reported`

### 相关卡

- [hw-c550](hardware-c550.md) (`inference/sglang/guides/hardware-c550`)
- [hw-c600u](hardware-c600u.md) (`inference/sglang/guides/hardware-c600u`)
- [topic-maca-platform](platform.md) (`inference/sglang/guides/platform`)
- [topic-maca-kernels](kernels.md) (`inference/sglang/guides/kernels`)
- [topic-maca-build](build.md) (`inference/sglang/guides/build`)

### 旧来源

- `doc-main-guide`
- `src-metax-docs`

### 旧 Wiki 结构化字段

```yaml
knowledge_scope: metax
vendor: MetaX
architecture: maca
confidence: source-reported
verified_at: '2026-11-26'
```
