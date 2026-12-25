---
type: Guide
title: MetaX C600U：材料边界、编译目标冲突与 sglang 门控
description: KernelWiki 对 C600U 的有限相邻范围记录、FP8/FP4 声明状态、编译目标 xcore1500/xcore1600 冲突，以及 v0522 SBO 白名单与 mctlassEx 路径。
tags:
- task.lookup
- topic.hardware
- topic.terminology
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: kw-c600u
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c600u-profile.md#L12-L18
  locator: sources/docs/metax-c600u-profile.md:12-18
  role: reference
- key: kw-matrix
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/matrix-compute.md#L176-L188
  locator: wiki/hardware/matrix-compute.md:176-188
  role: reference
- key: kw-compiler
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/compiler-targets.md#L45-L51
  locator: wiki/hardware/compiler-targets.md:45-51
  role: reference
- key: sbo
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/single_batch_overlap.py#L116-L126
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:116-126
  role: constraint
- key: entry
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py#L57-L61
  locator: python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py:57-61
  role: implementation
- key: mhc
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/layernorm/mhc.py#L509-L513
  locator: python/sglang/kernels/ops/layernorm/mhc.py:509-513
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/hardware/c600u.md
  locator: knowledge/metax/hardware/c600u.md
  role: reference
aliases:
- hw-c600u
platforms:
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: kw-c600u-profile
  kind: doc
  section: 材料记录
  scope:
    platforms:
    - c600u
    framework: sglang
  evidence:
  - kw-c600u
  - kw-matrix
  - kw-compiler
  note: KernelWiki 的 C600U 档案仅记录：相邻产品（KernelWiki C600U profile）；收集材料无显存/互联/微架构表；commit message 宣称 native fp8+fp4 未复测；sglang 有 DSV4.1、Kimi-K3 FP4 W4A16、DeepEP FP8 适配；不能把 C600U FP4/FP8 声明当 C550 证据，SBO 白名单仅 C550/C500。相邻页另记：FP8 pack builtin 受 __MACA_ARCH__ 1600..1700 门控，FP8 MMA 16x16x32 source-reported，FP4 MMA geometry unknown；编译目标在 xcore1500（registry）与 xcore1600/__MACA_ARCH__ 1600（mcoplib 注释）间冲突未解。
  locator: sources/docs/metax-c600u-profile.md:12-18
- id: v0522-c600u-code
  kind: code
  section: sglang v0522 对应
  scope:
    platforms:
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - sbo
  - entry
  - mhc
  note: v0522 SBO combine-down-GEMM 双流重叠白名单仅 ("MetaX C550","MetaX C500")，C600U 不在名单，开启会在首次 forward 抛 ValueError("Current sbo only support C550/C500")；DeepGEMM entrypoint 在 MACA 优先 backend="mctlassEx"；MHC prenorm MACA 用 128 线程/boundary 64。代码路径不证明 C600U 的 FP4/FP8 硬件能力或性能。
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:116-126
---
## 材料记录

KernelWiki 对 C600U 仅有相邻范围档案，明确 **没有显存/互联/微架构表**：

- 定位：相邻产品（KernelWiki C600U profile），不属于 C500/C550 primary scope；其 FP4/FP8 声明不能作为 C550 证据。
- sglang 仓库有 DSV4.1、Kimi-K3 FP4 W4A16、DeepEP FP8 等适配记录（KernelWiki 摘要）；硬件能力保持未验证。
- 相邻矩阵计算页记录：FP8 pack builtin `__builtin_mxc_cvt_pk4_f32tof8` 受 `__MACA_ARCH__ >= 1600 && < 1700` 门控；FP8 MMA geometry 16x16x32 为 source-reported；FP4 MMA geometry unknown。
- 编译目标本身存在冲突：chip-capability registry 写 `xcore1500`，mcoplib 注释/CMake 写 `xcore1600`/`__MACA_ARCH__==1600`（C600-U）；KernelWiki 标记 unresolved，不能用“假定 C550 一样”来解决。

## sglang v0522 对应

- `single_batch_overlap.py:124-125`：SBO combine-down-GEMM 双流重叠只认 `MetaX C550`/`MetaX C500`；C600U 不在白名单，开启会在首次 forward 抛 `ValueError("Current sbo only support C550/C500")`（不是启动期）。
- `entrypoint.py:57-61`：DeepGEMM wrapper 在 MACA 优先 `backend="mctlassEx"`；缺少该包时相关 W4A8/W8A8 masked 路径会导入失败。
- `mhc.py:510-512`：MACA 统一 128 线程/boundary 64（64-thread warp 假设）；无 C600U 专属 warp/shared 数据。

## 限制与待验证

- 未在 C600U 上实测 sglang；不给出任何性能外推。
- KernelWiki 无 C600U 显存容量/带宽、互联、功耗、AP/wave/shared/L2/寄存器表；实际 FP8/FP4 指令与 MMA 形状、SDK/驱动均缺专属数据或存在冲突。
- 历史提交号与性能信息未逐条复核；commit message 宣称 native fp8+fp4 未复测，不得把 commit 说明当硬件验证。
- C600U 编译目标存在 xcore1500/xcore1600 冲突未解。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。

## 证据边界

- 以上仅基于 KernelWiki MIT 快照与 v0522 固定代码；C600U 硬件能力保持 unknown/待验证。


## 迁移溯源

- 旧 Wiki 卡：`hardware-c600u`（`knowledge/metax/hardware/c600u.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`src-metax-docs`、`upstream-metax-misc`
- 旧字段 `type`：`Guide`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`hw-c600u`（`knowledge/metax/hardware/c600u.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`hardware`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`
- 旧字段 `confidence`：`source-reported`

### 相关卡

- [hw-c500](hardware-c500.md) (`inference/sglang/guides/hardware-c500`)
- [hw-c550](hardware-c550.md) (`inference/sglang/guides/hardware-c550`)
- [topic-maca-kernels](kernels.md) (`inference/sglang/guides/kernels`)
- [topic-maca-build](build.md) (`inference/sglang/guides/build`)
- [topic-maca-differences](differences.md) (`inference/sglang/guides/differences`)

### 旧来源

- `src-metax-docs`
- `upstream-metax-misc`

### 旧 Wiki 结构化字段

```yaml
knowledge_scope: metax
vendor: MetaX
architecture: maca
confidence: source-reported
verified_at: '2026-11-26'
```
