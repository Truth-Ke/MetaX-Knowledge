---
type: Optimization
title: 向量化加载与 128 B 事务：对齐、宽度与尾部
description: 以 16 B 对齐向量、128 B 合并事务为目标，记录 mcoplib store_kv v8 的 uint4 读与打包 8 B 写、C500/C600 指南中的宽度探测与反例，以及对齐/尾部边界条件。
tags:
- task.optimization
- task.debugging
- topic.data_movement
- topic.memory
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-21'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/vectorized-loads.md
  locator: wiki/techniques/vectorized-loads.md
- key: store-kv
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/store_kv.cu#L94-L116
  locator: op/store_kv.cu#L94-L116, L36
- key: c500-guide
  role: reference
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L612-L735
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L612-L735
- key: c600-guide
  role: reference
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L492-L765
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L492-L505, L699-L765
- key: hw-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-hw-limitations.md#L1-L31
  locator: sources/docs/metax-c500-hw-limitations.md#L1-L31
aliases:
- technique-vectorized-loads
- maca
- vectorized-loads
- coalescing
- 128-byte-transaction
- alignment
- quantization
- store-kv
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- uncoalesced-access
- instruction-bound
- memory-bound
claims:
- id: store-kv-v8
  kind: code
  section: 源码证据与宽度模式
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - store-kv
  - c600-guide
  locator: op/store_kv.cu#L94-L116, L36; c600-optimization-guide.md#L699-L765
  note: 本地 mcoplib 39511c53 store_kv_cache_kernel_v8（L36 定义）以 uint4 读取 8 个 bf16（16 B），逐元素量化后打包为 int64 写 8 个 int8（8 B）。C600 指南记录该 kernel 在 dispatch 路径重写后从 331 提升到 940 GB/s（bf16，(q,kv)=(80,8)，head_dim=128），另有案例 E 的 569 GB/s 属于不同 kernel；这些仅是 C600-U 系记录，不是 C500/C550 实测。
- id: width-dispatch
  kind: doc
  section: 源码证据与宽度模式
  scope:
    platforms:
    - c500
  evidence:
  - c500-guide
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L612-L735
  note: mcoplib C500 指南 fused_silu_mul_per_group_quant 案例（L612-735）记录对齐门控的多宽度 dispatch：主机检查对齐余数与 hidden%VEC，选择最宽合法 VEC；第 733 行建议按指针 alignment 与 hidden%VEC 探测并在 C500 上指出单个 128-bit load 比四个 32-bit load 快约 3x（来源报告，未在本仓复现）。
- id: coarsening-tradeoff
  kind: doc
  section: 线程粗化与反例
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - old-wiki
  - hw-notes
  locator: wiki/techniques/vectorized-loads.md; sources/docs/metax-c500-hw-limitations.md#L1-L31
  note: C500 旧 Wiki 指南推荐每线程 2-4 个向量的粗化，并记录 ReLU 在 8 元素/线程时比例由 0.455 退化至 0.671、BF16 RMSNorm backward 的统计 pass 用 16B 加载退化而 8B 更好、__ldg 在 cu-bridge 主机编译失败；这些属于旧来源报告，本仓无对应实验记录，需按目标 shape 复测。
gaps: []
---
# 向量化加载与 128 B 事务：对齐、宽度与尾部

Elementwise、量化、cache 写入和 GEMM 加载内核常在全局内存读写上耗时。每线程 32-bit 访问会放大指令数与内存队列压力；硬件侧的目标是让连续线程覆盖完整的 128 B L2 行，并让每线程使用自然对齐的宽向量（16 B、8 B、4 B 降级）。但宽向量不是无条件更快：寄存器压力、对齐、尾部谓词和统计/输出 pass 的差异都会反转收益。

## 源码证据与宽度模式

本地 mcoplib `39511c53` 的 `op/store_kv.cu:94-116`（`store_kv_cache_kernel_v8`，定义在 L36）是典型非对称量化写入：

```cpp
// 128-bit vectorized loads (N=8 bf16 = 16B = uint4).
uint4 rk = *reinterpret_cast<const uint4*>(kp);
uint4 rv = *reinterpret_cast<const uint4*>(vp);
const scalar_t* pk = reinterpret_cast<const scalar_t*>(&rk);
const scalar_t* pv = reinterpret_cast<const scalar_t*>(&rv);
// ... per-element quantize ...
*reinterpret_cast<int64_t*>(kd) = *reinterpret_cast<const int64_t*>(ok);
*reinterpret_cast<int64_t*>(vd) = *reinterpret_cast<const int64_t*>(ov);
```

即每线程 16 B 读（8 个 bf16）、8 B 打包写（8 个 int8）。指南（`c600-optimization-guide.md:699-765`）记录该 kernel 的收益必须配合 grid 占用率：把 kv_head 折进 block 后如果没有沿 token 维（`grid.z = sm_count * 32`）补回 block 数，带宽反而从 331 掉到 245；16*sm 与 32*sm 分别约 931 与 940 GB/s，表明已进入带宽受限。该数字只属于 bf16、`(q,kv)=(80,8)`、`head_dim=128` 的特定 C600-U 系实测；C600 指南的案例 E（569 GB/s）是另一条 kernel，不可混用。

本地 mcoplib C500 指南（`c500-optimization-guide.md:612-735`）的 `fused_silu_mul_per_group_quant` 案例采用对齐门控多宽度 dispatch：

- 主机探测指针对齐与 `hidden % VEC`，选择合法的最宽 VEC；
- 模板按 `can_vec8/4/2` 或等价分支实例化；
- 保持值在寄存器中一次算出并复用于 absmax 与量化；
- 第 733 行总结：“Vectorize at the widest legal width”，并称 C500 上单个 128-bit load 比四个 32-bit load 快约 3x（来源报告，未复测）。

事务模型（旧 Wiki 与硬件文档摘要）：L2 行为 128 B，合并目标为连续 32 个 4 B、16 个 8 B 或 8 个 16 B 线程；编译器可把相邻 `ldg_b32` 合并为 `ldg_b64`/`ldg_b128`，上限 `b128`，sub-32-bit 不合并；部分写 128 B 行触发 read-modify-write，因此完整对齐的 128 B 写更优（`metax-c500-hw-limitations.md` 摘要亦记载 partial line write 的 RMW 风险）。

## 对齐、尾部与安全模式

起始地址任意的行不能直接 `reinterpret_cast<const float4*>`。通用模式与 top-k 卡一致：

```cpp
uintptr_t base = reinterpret_cast<uintptr_t>(ptr);
int prefix = (alignof(Vec) - base % alignof(Vec)) % alignof(Vec) / sizeof(Elem);
int vecs   = (len >= prefix) ? (len - prefix) / VecElems : 0;
int tail   = len - prefix - vecs * VecElems;
// 标量前缀 [0,prefix) → 对齐向量主体 → 标量尾部
```

没有主机 dispatch 的 kernel 必须在设备端处理对齐前缀/尾部；合同已要求 `head_dim % 8 == 0` 且基址 16 B 对齐时，才可依赖调用方而不写尾部。非自然对齐的 8/16 B 访问可能读到相邻错误字或直接 trap，不只是变慢；`__builtin_assume_aligned(ptr, align[, offset])` 只能表达真实事实，错误假设会导致错误代码生成。

## 线程粗化与反例

- 每线程 1 个 16 B 向量未必耗尽带宽；旧指南建议 2-4x 粗化（每线程 2-4 个向量，或 1 向量加若干标量），再多通常被寄存器压力和占用率主导。
- **反例（旧来源报告）**：mcoplib ReLU 案例从每线程 1 个 float4 增到 2 个后，相对比例从 0.455 退化到 0.671（约 0.105 ms 对 0.103 ms 的语境需按原实验核对），不能仅凭“更宽”断言更快。
- **反例（旧来源报告）**：BF16 RMSNorm backward 在 C500 开发扫描中，16 B 加载令三流统计 pass 退化，而分块输出 pass 仍适合 16 B；最终统计 pass 使用 8 B。不要用一个 pass 的结论覆盖另一个 pass。
- **反例（旧来源报告）**：`__ldg` 变体在 MACA cu-bridge 主机编译失败，不要假定 CUDA intrinsic 存在。
- 动态索引的局部数组会溢出到 off-chip private memory（`metax-c500-hw-limitations.md` 摘要）；优先原生向量类型 `uint4/float4/int4`，避免局部数组。

## 形状、平台与验证

| 平台 | 证据 | 边界 |
|---|---|---|
| C500 | 本地 mcoplib C500 指南案例、store_kv 代码形状 | 指南中的 3x 与 ReLU/RMSNorm 数字为来源报告；需按 shape 复测 |
| C600U | 本地 mcoplib C600 指南案例 E/G/L | 569/940 GB/s 仅限记录中的 kernel 与形状，不得外推到 C500/C550 |
| C550 | 继承 C500 的 128 B/向量规则 | 无 C550 运行记录；C600 数字不可迁移 |

适合：最后一维 stride=1、行长可被向量宽度整除、基址至少 16 B 对齐的连续流。不适合：gather/scatter、非连续转置、极短行（一线程一行已自然）。

验证清单：

1. 长度 `V*w-1`、`V*w`、`V*w+1` 与 base 偏移 0/4/8/12 全组合；行尾放 canary，配合内存检查器。
2. 对“统计 pass / 输出 pass / 不同 hidden”分别扫 4/8/16 B 与 1/2/4 倍粗化，不要只测单 pass。
3. 量化输出需比 `convert_to_float(x)*scale` 的舍入与饱和；8 B 打包写检查 int8 排列与 int64 端序。
4. 任何向量化改写都以与参考实现逐元素比较为准；对齐修复不证明 index/tail/scale 正确。

## 源仓补充证据

本地源仓 `metax_kernelopt_wiki` 中 PPL 激活/Reformat/Arithmetic 页的 int8 打包逐元素量化模式（uint64 8×int8、float4、zero_point 特化、Swish/GELU/LeakyReLU、量化公式与 Host 预计算）单独记录于 [ppl-int8-packed-elementwise-patterns](ppl-int8-packed-elementwise-patterns.md)；本卡原有公共来源、正文与 claims 保持不变。

## 参考与旧链接

- 旧 Wiki 页面：[vectorized-loads](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/vectorized-loads.md)（`technique-vectorized-loads`）
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`
- 相关卡：[topk-aligned-vectorization](topk-aligned-vectorization.md)、[vector-access-boundary-fault](../runbooks/vector-access-boundary-fault.md)、[thread-coarsening](thread-coarsening.md)、[wave-reduction](wave-reduction.md)
- 旧来源：`doc-metax-gemm-optimization`、`doc-metax-kernel-optimization`、`doc-metax-c500-hw-limitations`、`doc-mcoplib-c500-optimization-guide`

## 旧链接保留

- [task evidence locator](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/docs/kernelwiki-improvement-plan-2026-12.md)
- [technique-shared-memory-tiling](shared-memory-tiling.md)
- [technique-fine-grained-quantization](fine-grained-quantization.md)
- [technique-double-buffering](double-buffering.md)
