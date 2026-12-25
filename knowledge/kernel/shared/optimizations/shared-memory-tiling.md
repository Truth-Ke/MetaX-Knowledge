---
type: Optimization
title: 共享内存分块与 BSM 占用
description: C500 全局内存延迟数百周期且带宽共享，分块把线程块级操作数 tile 拷入共享内存复用；代价是每 AP 硬资源与 occupancy 折衷，记录容量、bank/BSM 规则、动态 smem 与反例。
tags:
- task.optimization
- task.design
- topic.memory
- topic.data_movement
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/shared-memory-tiling.md
  locator: wiki/techniques/shared-memory-tiling.md
- key: exp-c500-device-query
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L57-L117
  locator: sources/experiments/exp-c500-device-query.md#L57-L117
- key: doc-c500-architecture
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-architecture.md#L1-L41
  locator: sources/docs/metax-c500-architecture.md#L1-L41
- key: doc-kernel-optimization
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-kernel-optimization.md#L1-L28
  locator: sources/docs/metax-kernel-optimization.md#L1-L28
- key: doc-compiler
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-mxmaca-language-compiler.md#L1-L34
  locator: sources/docs/metax-mxmaca-language-compiler.md#L1-L34
- key: code-flashmla-launch
  role: implementation
  snapshot: practice-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_dispatch/flash_fwd_launch_template.h#L37-L60
  locator: csrc/flash_dispatch/flash_fwd_launch_template.h#L37-L60
- key: flashmla-traits
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashmla/kernel-traits.md#L1-L25
  locator: sources/repos/flashmla/kernel-traits.md#L1-L25
- key: repo-mcoplib-readme
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcoplib/README.md#L1-L27
  locator: sources/repos/mcoplib/README.md#L1-L27
- key: repo-tileops-readme
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/tileops-metax/README.md#L1-L30
  locator: sources/repos/tileops-metax/README.md#L1-L30
- key: c500-guide
  role: supporting
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L104-L131
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L104-L131
aliases:
- technique-shared-memory-tiling
- shared-memory-tiling
- shared-memory
- bank-conflict-avoidance
- bsm
- occupancy-tuning
- gemm
- attention
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- shared-memory-pressure
- low-occupancy
- bank-conflict
- pipeline-stalls
claims:
- id: smem-facts
  kind: code
  section: C500 共享内存事实与强度
  scope:
    platforms:
    - c500
  evidence:
  - exp-c500-device-query
  - doc-c500-architecture
  - doc-kernel-optimization
  - c500-guide
  note: C500 运行时查询确认 65536 B 共享/AP 与 /block、wave 64、2048 threads/AP；旧架构文档给出 32 banks×4B、约 128 B/cycle/AP、~60 cycles（source-reported）；64-lane wave 对 32-bit shared 访问分两个 32-thread phase，BSM 每 AP 两通道、16 条目 buffer、sts 不能连续 cycle 发射；C500 指南同时出现 64KB 与 164KB 共享说法，取运行时 65536 B。
- id: smem-occupancy-tradeoff
  kind: doc
  section: Occupancy 折衷、实现与失败案例
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - code-flashmla-launch
  - flashmla-traits
  - repo-mcoplib-readme
  - repo-tileops-readme
  note: 一个 512-thread/64KB block 留 1 block/AP（8 waves）；两个 256-thread/32KB block 同 8 waves 且可重叠 barrier 与 compute；256/32KB 与 512/64KB 是旧指南推荐起点；FlashMLA 本地 launch template 以 xcore1000 64 KiB / 其他 128 KiB 截断 smem_size 并在 >=32KiB 调 cudaFuncSetAttribute；TileOPs MACA smem 预算 65536 B；无复用逐元素不要加 shared。
gaps: []
---
# 共享内存分块与 BSM 占用

## 问题

C500 全局内存延迟数百周期，带宽由所有 AP 共享。若每次 MMA 或归约步骤都从 global 重载操作数，kernel 到不了 compute roofline。分块把 threadblock 大小的操作数 tile 一次拷入共享内存，再跨许多算术操作复用。代价是片上容量：共享内存是每 AP 硬资源，大 tile 会压垮 occupancy。因此这是 tile 形状与 occupancy 的联合决策，不只是写一个 `__shared__`。

## C500 共享内存事实与强度

- **运行时查询**（2026-11-30）：共享内存每 AP 与每 block 均 `65536 B`（`exp-c500-device-query`），104 AP、wave=64、2048 threads/AP、131072 regs/AP。
- **架构文档（source-reported）**：32 banks、每 bank 4 B；每 bank 为 512×32 双端口 RAM，1R/1W per cycle；聚合带宽约 128 B/cycle/AP、延迟约 60 cycles；block 映射到 AP、warp 映射到 PEU 且为 64 threads。旧优化摘要记录：64-lane wave 对 32-bit shared 访问分两个 32-thread phase（`b16/b32`），`b64` 看 16-thread 组、`b128` 看 8-thread 组；BSM issue 每 AP 两通道（PEU0/1 一通道、PEU2/3 另一通道），BSM buffer 16 条目，四个 PEU 连续 4 条 BSM 可打满通道，`sts` 不能在连续 cycle 发射。
- **指南内部冲突**：mcoplib C500 指南同时出现 64 KB 与 “164 KB max” 共享内存说法（`c500-optimization-guide.md:104-131`）；本机运行时查询为 65536 B，以运行时值为准并保留冲突可见。
- **为何提高算术强度**：对 `BM×BN`、K 步 `BK` 的 GEMM tile，block tiling 把 global 算术强度提高到约 `BM*BN/(2*(BM+BN))`；thread-level tiling 把 shared 强度提高到 `TM*TN/(2*(TM+TN))`，需超过 shared 的 compute-to-bandwidth 比否则变成 shared-bound（`doc-metax-gemm-optimization` 摘要）。C500 上 shared 带宽远高于 HBM，适度 block tile 通常已把瓶颈从 global 移到 MMA 管道。

## Occupancy 折衷、实现与失败案例

AP 最多 2048 线程（32 waves）。occupancy 受 shared、MTREG、STREG 最小值限制：
- 一个 512-thread block 请求满 64 KB → 每 AP 1 block（8 waves）；
- 两个 256-thread block 各 32 KB → 总 8 waves，但调度器可把一个 block 的 barrier 与另一个 block 的 compute 重叠；
- 旧优化指南明确推荐 256 threads/32 KB 与 512 threads/64 KB 作为两类起点。
指南还建议至少 8 active warps/AP（25% occupancy），compute-bound kernel 的 active warps 至少为 AP 数 4 倍；寄存器限制 `min(floor(2048/mtreg), floor(800/streg))` 可能先于共享内存生效。对无数据复用的 kernel 加 shared 只多一个 barrier 并降低 occupancy；mcoplib `store_kv` 正因此刻意不用 shared（旧记录）。

**MACA 实现要点：**
- 编译期常量大小用静态 `__shared__`；依赖模板参数且超过默认上限时用动态 shared + `cudaFuncSetAttribute(..., cudaFuncAttributeMaxDynamicSharedMemorySize, n)`。FlashMLA 固定源码 `csrc/flash_dispatch/flash_fwd_launch_template.h:37-60`（本任务已核对）展示：

```cpp
constexpr int max_smem_size = arch == Arch::xcore1000 ? 64 * 1024 : 128 * 1024;
constexpr int smem_size = std::min(Kernel_traits::kSmemSize, max_smem_size);
...
if (smem_size >= 32 * 1024) {
    CUDA_CHECK(cudaFuncSetAttribute(
        kernel, cudaFuncAttributeMaxDynamicSharedMemorySize, smem_size));
}
```

该 64 KiB/128 KiB 切分是 xcore1000/xcore1500 策略，不是 C550 声明；`:81-104` 与 `:123-143` 的其他 launch 入口重复同一模式。
- 设计时区分 transfer layout 与 compute layout，但要核算重排代价：swizzled compute layout 可能需要 swizzled store 或 shared transpose（见 [technique-swizzling](swizzling.md)）。
- 按目标 blocks/AP 反推 tile 大小；64 KB tile 是 occupancy 决策不是中性选择。
- 64-thread wave 下按 32-thread phase 判断 b16/b32 bank conflict，b64 用 16-thread 组，b128 用 8-thread 组。
- TileOPs-Metax 在 MACA 上把 `device_smem_budget()` 设为 65536 B 并按此预算 sizing grouped-GEMM stage（`repo-tileops-readme`）。

| 芯片 | 共享内存 | 证据 |
|---|---|---|
| C500 | 64 KB/AP，运行时 65536 B | `exp-c500-device-query` |
| C600U | 128 KB/AP source-reported；4 PEU 共享 | `doc-mcoplib-c600-optimization-guide` |
| C550 | 64 KiB / 32 banks family-inherited；无 C550 运行 | 起点，需确认容量与 bank 行为 |

适合：有复用的 GEMM/attention tile、一行一 block 的归约、带 shared staging tile 的 transpose、多输入 concat/pad。不适合：纯流式逐元素、无复用 gather、tile 小于每线程一个向量的形状。

**成功与失败（source-reported 除非注明）：**
- Attention kernel 把 Q 留寄存器、K/V 放 staged shared tile；shared tile 使 576 宽的 MLA head 能放进 xcore1000 64 KiB 预算。
- C500 指南推荐 256 threads/32 KB 与 512 threads/64 KB 作为平衡起点。
- shared transpose 消除 mcoplib reshape/cache 路径的未合并全局读（C600-U case H 210→647 GB/s；仅 C600U）。
- **失败**：单 block 请求满 64 KB 只剩 1 block/AP，barrier 会停整个 AP，失去跨 block 隐藏；过宽 shared 向量抬高 BSM/WSM 压力且 `sts` 不能连续周期退休；无复用逐元素加 staging 只增加 `__syncthreads()` 并耗 occupancy；超过每 AP 预算的 tile 会 launch 失败或驱动静默裁剪——始终显式设置动态 smem 属性。

**版本**：64 KiB 是本 C500 主机运行验证，与 mcoplib C500 指南 “164 KB max” 注释冲突，运行时值胜出；C600U 指南报 128 KB/AP；动态 smem 上限、默认 carveout 与 `cudaFuncSetAttribute` 行为依赖 SDK/driver，需逐平台重查；C550 仅家族继承、无测量。

## 参考与旧链接

- 旧 Wiki 页面：[shared-memory-tiling](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/shared-memory-tiling.md)（`technique-shared-memory-tiling`）
- 相关卡：[technique-swizzling](swizzling.md)、[technique-double-buffering](double-buffering.md)、[technique-occupancy-tuning](occupancy-tuning.md)、[technique-async-copy-maca](async-copy-maca.md)
- 旧来源：`doc-metax-c500-architecture`、`doc-metax-kernel-optimization`、`doc-metax-mxmaca-language-compiler`、`doc-mcoplib-c500-optimization-guide`、`doc-mcoplib-c600-optimization-guide`、`repo-flashmla-kernel-traits`、`repo-mcoplib-readme`、`repo-tileops-readme`、`exp-c500-device-query`
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`、`symptoms: [shared-memory-pressure, low-occupancy, bank-conflict, pipeline-stalls]`

## 旧链接保留

- [technique-vectorized-loads](vectorized-loads.md)
