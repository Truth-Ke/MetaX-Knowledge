---
type: Guide
title: MetaX C550 产品档案、family-inherited 规则与验证边界
description: C550 的 source-reported 产品规格、由 C500 继承的微架构默认值、FP8 attention/KV 与 FP4 边界、待验证清单，以及 v0522 的 MACA 代码路径。
tags:
- task.lookup
- topic.hardware
- task.migration
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: kw-c550
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/c550.md#L23-L76
  locator: wiki/hardware/c550.md:23-76
  role: reference
- key: kw-c550-val
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/c550.md#L78-L112
  locator: wiki/hardware/c550.md:78-112
  role: reference
- key: kw-c550-api
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/c550.md#L114-L154
  locator: wiki/hardware/c550.md:114-154
  role: constraint
- key: kw-c550-compiler
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/c550.md#L174-L185
  locator: wiki/hardware/c550.md:174-185
  role: constraint
- key: kw-mig
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/migration/c500-to-c550.md#L135-L203
  locator: wiki/migration/c500-to-c550.md:135-203
  role: reference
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
- key: sbo
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/single_batch_overlap.py#L116-L126
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:116-126
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/hardware/c550.md
  locator: knowledge/metax/hardware/c550.md
  role: reference
aliases:
- hw-c550
platforms:
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: kw-c550-product
  kind: doc
  section: 产品级事实（source-reported）
  scope:
    platforms:
    - c550
    framework: sglang
  evidence:
  - kw-c550
  note: C550（MXC550）为 OAM 1.5/2.0 模组，与 C500 同属 XCORE 1.0：FP32 ~15 TFLOPS、FP16/BF16 ~280 TFLOPS、INT8 ~560 TOPS、64 GB HBM2e、HBM 带宽 ~1600-1800 GB/s 产品级、450 W OAM（另引 250 W，冲突未解）、8 卡互联聚合 896 GB/s（非单卡 HBM）。无 C550 主机，以上均 source-reported。
  locator: wiki/hardware/c550.md:39-54
- id: kw-c550-inherited
  kind: doc
  section: family-inherited 与待验证项
  scope:
    platforms:
    - c550
    framework: sglang
  evidence:
  - kw-c550
  - kw-c550-val
  note: AP=104、wave=64、2048/1024 threads、shared 65536 B、131072 regs、L2 8 MiB、compute capability 8.0、xcore1000 编译目标均为 C500 实测值的 family-inherited 默认，不是 C550 测量。C550 必须现场验证 AP/PEU/VPG、wave/shuffle、shared、regs、L2、HBM 实测带宽、MMA、编译目标、FP8/FP4、SDK/驱动。
  locator: wiki/hardware/c550.md:56-76
- id: kw-c550-fp8fp4
  kind: doc
  section: FP8/FP4 边界
  scope:
    platforms:
    - c550
    framework: sglang
  evidence:
  - kw-c550-api
  - kw-c550-compiler
  - kw-mig
  note: KernelWiki 明确：C550 FP8 GEMM 可 family-inherit 自 C500-class，但 FP8 attention/KV 受限——DeepSeek-V4.1 sparse-SWA fp8 KV 在 C550 被拒（source-reported 未复测），mcoplib Triton attention 测试对 C500/C550/C588 跳过 FP8 dot；FP4 无 C550 能力声明，不能借 C600U FP4；任何 C550 实测声明必须绑定 SDK/compiler/driver 与正确性运行；无任何 C550 测量。
  locator: wiki/migration/c500-to-c550.md:135-203
- id: v0522-c550-code
  kind: code
  section: sglang v0522 对应
  scope:
    platforms:
    - c550
    framework: sglang
    branch: v0522
  evidence:
  - mhc
  - tilelang
  - sbo
  note: v0522 对 MACA 统一：MHC prenorm 128 线程/boundary 64；tilelang DSA 按 shared_memory_per_block<160KB 减半 stages、<96KB 减半 block_I/threads；SBO 设备名白名单 ("MetaX C550","MetaX C500")；C550 命中白名单（仅代码路径，正确性/性能未实测），不在名单首次 forward 抛 ValueError。这些是代码路径/门控事实，不等于 C550 正确性或性能实测。
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:116-126
---
## 产品级事实（source-reported）

KernelWiki C550 页明确标注 **no C550 host**，以下均为产品级 source-reported：

| 属性 | C500 | C550 |
|---|---|---|
| 形态 | PCIe | OAM 1.5/2.0 |
| 架构 | XCORE 1.0 | XCORE 1.0 |
| FP32 | 15 TFLOPS | 15 TFLOPS（同） |
| FP16/BF16 | ~280 TFLOPS（另有 240 说法） | 280 TFLOPS |
| INT8 | 未列 | 560 TOPS |
| 显存 | 64 GB HBM2e | 64 GB HBM2e |
| HBM 带宽 | 产品级 ~1200；实测只读 1558 GB/s | 产品级 ~1600–1800 GB/s |
| 功耗 | 350 W | 450 W OAM（250 W 也被引用，冲突未解） |
| 8 卡互联聚合 | 未记录 | 896 GB/s（整机系统聚合，不是单卡 HBM） |

## family-inherited 与待验证项

**Family inheritance 是起点，不是测量。** 以下为 C500 实测值外推到同 XCORE 1.0 的 C550 默认，必须标 `family-inherited`，只有 C550 主机运行后才可升级：

- AP 数 104、4 PEU/AP、4 VPG/PEU；wave 64；2048 threads/AP、1024/block；shared 65536 B/AP 与 /block；131072×32-bit regs/AP；L2 8 MiB；compute capability 8.0；编译目标 `xcore1000`（无 C550 专用 target 字符串）。
- C550 主机必须验证：精确 AP/PEU/VPG、wave/shuffle mask、shared 容量、寄存器/per-wave caps、L2、HBM clock/bus 与实测带宽、MMA 指令矩阵、编译 target/`__MACA_ARCH__`、FP8/FP4、SDK/compiler/driver。
- 验证命令：`mx-smi --show-version`、`mxcc --version`、`mx-smi`（记录精确型号字符串，不预设 MXC550/MXC588），然后运行 `torch.cuda.get_device_properties` 设备查询。

## FP8/FP4 边界

- **FP8**：C550 的 C500-class FP8 GEMM 能力是 family-inherited；FP8 attention/KV 受限。DeepSeek-V4.1 sparse-SWA fp8 KV 在 C550 被拒（source-reported，未复测）；mcoplib Triton attention 测试对 C500/C550/C588 跳过 FP8 dot。不要在 C550 上直接启用 FP8 attention/KV，除非完成 C550 正确性运行。
- **FP4**：KernelWiki 对 C550 无能力声明（unknown）；C600U 的 FP4/FP8 声明属相邻 xcore-2.0 产品，不转移到 C550。
- mcoplib operator manual 列出 C500/C550 支持只是 API 级声明，不是正确性/性能结果。
- C550 无任何测量；OPS 阈值 int8 584/bf16 292/fp16 292/tf32 146 是验收门槛（单位未注明），不能当峰值。

## sglang v0522 对应

- `mhc.py:510-512`：MACA 统一 `MHC_PRE_THREAD_NUM=128`、`MHC_PRE_THREAD_BOUND=64`（64-thread warp 假设）。
- `tilelang_kernel.py:283-289`：依据运行时 `shared_memory_per_block` 降档；C550 的 shared 容量若不同于 family-inherited 的 64 KiB，会落入不同档位，需实机确认。
- `single_batch_overlap.py:124-125`：SBO combine-down-GEMM 双流重叠白名单含 `MetaX C550`；命中只代表路径允许，不代表性能收益。

## 证据边界

- 以上硬件事实来自 KernelWiki MIT 快照（快照时无 C550 主机）。

## 限制

- KernelWiki 记录无 C550 主机；所有 C550 微架构值均为 family-inherited，产品规格为 source-reported，均非实测；本卡未在 C550 主机运行。
- FP8 attention/KV 受限且唯一 C550 负向信号（sparse-SWA fp8 KV 被拒）未复测；FP4 无 C550 能力声明；本卡不声称 C550 硬件支持或性能。
- 第三方 issue/SKU 数字与微基准不作为 C550 实测，也未纳入本卡 primary 事实。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`hardware-c550`（`knowledge/metax/hardware/c550.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`doc-main-guide`、`src-metax-docs`
- 旧字段 `type`：`Guide`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`hw-c550`（`knowledge/metax/hardware/c550.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`hardware`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`
- 旧字段 `confidence`：`source-reported`

### 相关卡

- [hw-c500](hardware-c500.md) (`inference/sglang/guides/hardware-c500`)
- [hw-c600u](hardware-c600u.md) (`inference/sglang/guides/hardware-c600u`)
- [topic-maca-platform](platform.md) (`inference/sglang/guides/platform`)
- [topic-maca-kernels](kernels.md) (`inference/sglang/guides/kernels`)
- [topic-maca-differences](differences.md) (`inference/sglang/guides/differences`)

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
