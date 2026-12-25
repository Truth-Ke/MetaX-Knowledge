---
type: Optimization
title: 共享内存 swizzling 与 LDS 转置：bank 冲突、XOR 布局与厂商副本差异
description: 解释 32 bank×4 B 模型、CuTe Swizzle<B,M,S> 的 424/242/333 布局、FlashMLA 与 McFlashInfer 副本的 LDS_TRANS/SM75 ldmatrix 门控差异，以及块级 rasterization swizzle 与共享内存 swizzle 的区别。
tags:
- task.optimization
- task.debugging
- topic.data_movement
- topic.memory
- topic.operators
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/swizzling.md
  locator: wiki/techniques/swizzling.md
- key: flashmla-swizzle-hpp
  role: implementation
  snapshot: practice-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/mctlass/include/cute/swizzle.hpp#L57-L99
  locator: csrc/mctlass/include/cute/swizzle.hpp#L57-L99, L509-L527
- key: flashmla-copy80
  role: implementation
  snapshot: practice-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/mctlass/include/cute/arch/copy_sm80.hpp#L36-L48
  locator: csrc/mctlass/include/cute/arch/copy_sm80.hpp#L36-L48, L183-L200
- key: flashmla-traits
  role: implementation
  snapshot: practice-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/kernel_traits.h#L42-L42
  locator: csrc/flash_kernel/kernel_traits.h#L42, L173-L218
- key: infer-swizzle
  role: implementation
  snapshot: practice-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/3rdparty/mcTlass/include/cute/swizzle.hpp#L57-L99
  locator: 3rdparty/mcTlass/include/cute/swizzle.hpp#L57-L99（共 499 行）
- key: infer-copy75
  role: implementation
  snapshot: practice-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/3rdparty/mcTlass/include/cute/arch/copy_sm75.hpp#L59-L64
  locator: 3rdparty/mcTlass/include/cute/arch/copy_sm75.hpp#L59-L64, L68-L106, L108-L141, L180-L198
- key: infer-mla
  role: implementation
  snapshot: practice-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/decode_mla_cute_sm80.cuh#L252-L257
  locator: include/flashinfer/attention/decode_mla_cute_sm80.cuh#L252-L257, L303
- key: mctlass-raster
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/threadblock_swizzle.h#L111-L198
  locator: include/mctlass/gemm/threadblock/threadblock_swizzle.h#L111-L198
- key: wiki-traits
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashmla/kernel-traits.md#L1-L25
  locator: sources/repos/flashmla/kernel-traits.md#L1-L25
aliases:
- technique-swizzling
- maca
- swizzling
- bank-conflict-avoidance
- shared-memory
- tensorop-layout
- mma
- attention
- flash-mla
- xcore-1000
- xcore-1500
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- shared-memory-bank-conflict
- low-throughput
- silent-wrong-answer
claims:
- id: xor-swizzle-def
  kind: code
  section: XOR swizzle 与厂商副本证据
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - flashmla-swizzle-hpp
  - infer-swizzle
  - flashmla-traits
  - wiki-traits
  locator: csrc/mctlass/include/cute/swizzle.hpp#L57-L99; csrc/flash_kernel/kernel_traits.h#L173-L218
  note: 本地 FlashMLA 82c9f1bb 与 McFlashInfer 4d23f89 的 cute Swizzle<B,M,S> 定义一致：apply 返回 offset ^ shiftr(offset & yyy_msk, msk_sft)，即把高位 Y 位 XOR 到 Z 位。FlashMLA kernel_traits.h 声明 SmemLayoutAtomK424/242/333 及对应 tile_to_shape 布局，以及带 NoSwizzle 视图的 V 转置布局；旧 Wiki 摘要也记录 xcore1000 用 424、xcore1500 用 K242+LDS_TRANS、共享内存上限 64/128 KiB。
- id: lds-trans-gate
  kind: code
  section: XOR swizzle 与厂商副本证据
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - flashmla-copy80
  - flashmla-swizzle-hpp
  - flashmla-traits
  locator: csrc/mctlass/include/cute/arch/copy_sm80.hpp#L40-L43, L183-L200; csrc/mctlass/include/cute/swizzle.hpp#L509-L527; csrc/flash_kernel/kernel_traits.h#L42
  note: 本地 FlashMLA 82c9f1bb 仅在 __MACA_ARCH__==1500 定义 MACA_ARCH_LDS_TRANS_ENABLED；MACA_LDS_TRANS_4X16 在其门控下调用 __builtin_mxc_load_shared_trans_4x16_i64，否则 CUTE_RUNTIME_ASSERT；kernel_traits.h L42 将 LDSB64Trans4x16Atom 绑定到该 Copy_Traits；get_swizzle_offset<elementPerThread,BBits,MBase,SShift> 按 tidx 计算无 swizzle 基址偏移。
- id: infer-stub-gap
  kind: code
  section: SM75 ldmatrix 在 McFlashInfer 旧副本中的门控
  scope:
    platforms:
    - c500
  evidence:
  - infer-copy75
  - infer-mla
  locator: 3rdparty/mcTlass/include/cute/arch/copy_sm75.hpp#L59-L64, L68-L106, L108-L141, L180-L198; include/flashinfer/attention/decode_mla_cute_sm80.cuh#L252-L257, L303
  note: 本地 McFlashInfer 4d23f89 的 copy_sm75.hpp 将 CUTE_ARCH_LDSM_SM75_ACTIVATED 置于
- id: raster-distinct
  kind: code
  section: 块级 swizzle 与共享内存 swizzle 的区别
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mctlass-raster
  locator: include/mctlass/gemm/threadblock/threadblock_swizzle.h#L111-L198
  note: 公开 mcTlass 3d125cdd 的 threadblock_swizzle.h 定义 GemmIdentityThreadblockSwizzle 等按 blockIdx 将 GEMM tile 重排的 rasterization swizzle，与共享内存地址 XOR swizzle 是不同层次的概念，不应混用证据。
gaps: []
---
# 共享内存 swizzling 与 LDS 转置：bank 冲突、XOR 布局与厂商副本差异

GEMM/attention tile 写入共享内存的布局与 MMA fragment 读取的布局不同。如果行步长与 32-bank 地址映射对齐，同一 wave 内多 lane 会命中同一 bank 的不同地址，访问串行化为 n-way 冲突；C500 一个 wave 有 64 线程，b32 访问按两个 32-thread 相位服务，两个相位都必须无冲突。Padding（如 `BK+1`）能消除冲突但耗容量且改变传输布局；XOR swizzling 不增加存储字节，而是在地址上做位置换。

## XOR swizzle 与厂商副本证据

CuTe 用 `Swizzle<B, M, S>` 表示该变换：从偏移的第 `M` 位起取 `B` 位，与第 `M+S` 位起的 `B` 位 XOR。本地 FlashMLA `82c9f1bb` 与 McFlashInfer `4d23f89` 的 `cute/swizzle.hpp:57-99` 定义一致：

```cpp
template <int BBits, int MBase, int SShift = BBits>
struct Swizzle {
  static constexpr int num_bits = BBits;
  static constexpr int num_base = MBase;
  static constexpr int num_shft = SShift;
  static_assert(abs(num_shft) >= num_bits, "abs(SShift) must be more than BBits.");
  ...
  apply(Offset const& offset) const {
    return offset ^ shiftr(offset & yyy_msk{}, msk_sft{}); // ZZZ ^= YYY
  }
};
```

缩写 `424`/`242`/`333` 分别指 `Swizzle<4,2,4>`、`Swizzle<2,4,2>`、`Swizzle<3,3,3>`。变换保持 tile 大小，只改变各 lane 命中的 bank；对于预期 fragment 访问模式可从冲突变为无冲突。

本地 FlashMLA `csrc/flash_kernel/kernel_traits.h:173-218` 声明并 `tile_to_shape` 了：

- `SmemLayoutAtomK424`、`SmemLayoutAtomK242`、`SmemLayoutAtomK333`（均基于 `Shape<_16, Int<kBlockKSmem>>` 行主序）；
- `SmemLayoutK424/242/333`（形状 `kBlockN × kHeadDim × Num_Stages`）；
- 另一份无 swizzle 视图 `SmemLayoutKNoswizzle`；
- V 侧 `SmemLayoutAtomVtransposedNoSwizzle` 及 `SmemLayoutVtransposed424/242`。

该文件 L42 定义 `LDSB64Trans4x16Atom = Copy_Atom<Copy_Traits<MACA_LDS_TRANS_4X16>, elem_type>`。本地 FlashMLA `csrc/mctlass/include/cute/arch/copy_sm80.hpp:40-43, 183-200` 确认：

```cpp
#if defined(__MACA_ARCH__) && (__MACA_ARCH__ == 1500)
#  define MACA_ARCH_LDS_TRANS_ENABLED
#endif
...
struct MACA_LDS_TRANS_4X16 {
  CUTE_HOST_DEVICE static void copy(uint64_t& smem_src, uint64_t& dst) {
#if defined(MACA_ARCH_LDS_TRANS_ENABLED)
    int64_t *smem_src_ptr = reinterpret_cast<int64_t*>(&smem_src);
    dst = __builtin_mxc_load_shared_trans_4x16_i64(smem_src_ptr);
#else
    CUTE_RUNTIME_ASSERT("Trying to use lds_b64_trans_4x16 without MACA_ARCH_LDS_TRANS_ENABLED.");
#endif
  }
};
```

即该副本只在 `__MACA_ARCH__ == 1500` 启用 LDS 4x16 转置；其他架构编译可通过但会运行时断言。旧 Wiki 与 kernelwiki repo 摘要还记录：xcore1000 使用 424 布局与普通/ shuffle 拷贝，xcore1500 使用 K242 + LDS_TRANS；xcore1000 共享内存上限 64 KiB，xcore1500 为 128 KiB（`sources/repos/flashmla/kernel-traits.md#L1-L25`，属于摘要，需按具体配置复核）。

厂商副本还包含辅助函数 `cute::get_swizzle_offset<elementPerThread, BBits, MBase, SShift>(tidx)`（本地 FlashMLA `cute/swizzle.hpp:509-527`；McFlashInfer 的 499 行旧版无此函数）。它由 `Mbase_thread = (1 << MBase) / elementPerThread` 推导每行线程数，再用 `col_id ^ (row_id % (1 << BBits))` 返回基址偏移。FlashMLA 以 `<8,3,3,3>` 等方式将其用于无 swizzle 张量视图；其算术隐含 elementPerThread 整除 `1 << MBase` 与行主序线程布局，这是从代码推断的合同，不是文档承诺。

## SM75 ldmatrix 在 McFlashInfer 旧副本中的门控

本地 McFlashInfer `4d23f89` 的 vendored `3rdparty/mcTlass/include/cute/arch/copy_sm75.hpp`（共 324 行）显示：

- `L59-64`：`CUTE_ARCH_LDSM_SM75_ACTIVATED` 宏被 `#if 0` 关闭（注释掉的 `__MACA_ARCH__ >= 750` 判断）。
- `L108-141`：`SM75_U32x4_LDSM_N` 在 `__MACA_ARCH__` 下有仿真分支，但开头 `const int lane_id = __lane_id(); if (lane_id >= 32) return;`——lane 32-63 不写任何目的寄存器。这是源码文本事实；消费者是否只使用低半 warp 寄存器是未在本文建立的布局合同，不能仅凭此推断安全。
- `L68-106, L180-198`：`SM75_U32x1_LDSM_N`、`SM75_U32x2_LDSM_N`、`SM75_U16x2_LDSM_T` 只有 `CUTE_ARCH_LDSM_SM75_ACTIVATED` 的 asm 分支，否则 `CUTE_RUNTIME_ASSERT`；没有 MACA 仿真分支。

`include/flashinfer/attention/decode_mla_cute_sm80.cuh` 在 L252 用 `SM75_U32x4_LDSM_N`、L257 用 `SM75_U32x2_LDSM_N`、L303 用 `SM75_U16x2_LDSM_T`。因此该 McFlashInfer 版本的 MLA 路径包含可能触发运行时断言的原子；这只是静态源码审计结果，本仓未构建或运行 McFlashInfer，不能据此断言所有路径必失败或全部可用。旧 Wiki 还记录 MatMul 外部 `3rdparty/mcTlass` 与 FlashMLA 副本在 `MACA_LDS_TRANS_4X16`、`get_swizzle_offset` 上存在差异，引用时必须固定到具体 repo/content pin，不能混合门控行为。

xcore1500 的 LDS 转置在 FlashMLA 副本只接受 1500；旧 Wiki 记录的 flashattn 更老 vendor 树（`8f279843` / content `b04811c`）曾把门控放宽到 `1500 || 1600`。xcore1600 与 C600/C600-U/C550 的对应关系未在本仓源码中解决；不能把 1600 映射为 C550，也不从任一副本推断 C550 支持 LDS 转置。

## 块级 swizzle 与共享内存 swizzle 的区别

公开 mcTlass `3d125cdd` 的 `include/mctlass/gemm/threadblock/threadblock_swizzle.h:111-198` 定义 `GemmIdentityThreadblockSwizzle` 等类，其 `get_tile_offset` 把逻辑 tile 坐标映射为 `blockIdx` 发射顺序（用于 L2 局部性或负载分布）。这是 **threadblock rasterization swizzle**，不是共享内存地址 XOR swizzle；两者都叫 “swizzle”，但作用对象、公式与证据不可互换。

## 形状、条件与反例

- **bank 模型**：32 bank × 4 B；同 bank 不同地址 n-way 冲突，同 bank 同地址广播。冲突组随访问宽度变化：旧 Wiki 摘要记录 b16/b32 按连续 32 线程、b64 按 16 线程、b128 按 8 线程判定；64-lane wave 的 b32 有两个相位，两相位都需无冲突。该逐宽规则来自来源摘要，需以目标编译器的实测/文档复核。
- **适用重点**：16×16 MMA atom + 64 宽 K tile（`kBlockKSmem=64`，常配 `kSwizzle=3`）和转置 V tile；小 K tile（32）用较小 swizzle（`kSwizzle=2`）。fp16/bf16 是常见已验证路径；int8 KV dequant 有自己的 copy atom。
- **反例：传输与读取视图不一致**。写入用 swizzled 布局、读取用非 swizzled 解释会得到错误数据而非仅变慢。保留显式 `SmemLayoutKNoswizzle` 等视图用于不能接受置换的路径。
- **反例：padding 与异步拷贝布局冲突**。`BK+1` 破坏假设连续传输的 layout；采用 async copy 时要重新核对 swizzle 与 copy atom。
- **反例：只按 32-lane CUDA 调 swizzle**。即使公式来自 `Swizzle<...>`，32-lane 相位无冲突不保证 64-lane wave 的第二相位无冲突。
- **反例：把 SM75 名称当原语**。`SM75_U32x4_LDSM_N` 在 McFlashInfer 副本中是仿真（且跳过 lanes 32-63），`U32x2`/`U16x2` 是断言；不能当作 C600/FLA 类原生 LDS 转置。

## 验证清单

1. 对目标布局核对 `Swizzle<B,M,S>` 的位掩码与 tile 尺寸，验证 `apply(offset)` 是双射且不越出分配的共享内存范围。
2. 在 64-lane wave 下测试两个 32-thread 相位以及转置 V 的实际访问 address；用 canary 检测写读布局不一致。
3. 若调用 `MACA_LDS_TRANS_4X16`/`LDSB64Trans4x16Atom`，确认编译目标 `__MACA_ARCH__` 与门控一致，并准备非 1500 架构编译/运行测试以触发显式断言。
4. 对 vendor 副本锁定 repo commit/content，不跨 FlashMLA/McFlashInfer/flashattn 混合验证；本仓未做 swizzle 微基准，旧 Wiki 亦无性能数据，不得引用推测加速比。

## 参考与旧链接

- 旧 Wiki 页面：[swizzling](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/swizzling.md)（`technique-swizzling`）
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`；前置条件：共享内存 32 bank × 4 B，CuTe `Swizzle<B,M,S>` 作为行主序 tile 上的 XOR 地址变换。
- 相关卡：[shared-memory-tiling](shared-memory-tiling.md)、[async-copy-maca](async-copy-maca.md)、[double-buffering](double-buffering.md)、[wave-reduction](wave-reduction.md)
- 旧来源：`doc-metax-gemm-optimization`、`doc-metax-kernel-optimization`、`doc-metax-mxmaca-language-compiler`、`repo-flashmla-kernel-traits`、`repo-flashattn-kernel-traits`、`repo-mcflashinfer-readme`、`repo-mctlass-readme-mx`、`sdk-maca-3-8-2-6`
