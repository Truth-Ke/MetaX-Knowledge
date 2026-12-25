---
type: Optimization
title: 尾部效应缓解（Tail-effect reduction）
description: C500 有 104 AP，grid 为 104*k+r 时最后部分 wave 会闲置 104-r 个 AP；记录症状、四类技巧、FlashMLA split-KV 元数据锚点与禁止外推的结论。
tags:
- task.optimization
- task.design
- topic.performance
- topic.parallelism
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/tail-effect.md
  locator: wiki/techniques/tail-effect.md
- key: doc-c500-architecture
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-architecture.md#L1-L41
  locator: sources/docs/metax-c500-architecture.md#L1-L41
- key: exp-c500-device-query
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L57-L117
  locator: sources/experiments/exp-c500-device-query.md#L57-L117
- key: doc-gemm-optimization
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-gemm-optimization.md#L1-L22
  locator: sources/docs/metax-gemm-optimization.md#L1-L22
- key: flashmla-traits
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashmla/kernel-traits.md#L1-L25
  locator: sources/repos/flashmla/kernel-traits.md#L1-L25
- key: code-flashmla-metadata
  role: implementation
  snapshot: practice-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/instantiations/flash_fwd_mla_metadata.cu#L47-L75
  locator: csrc/instantiations/flash_fwd_mla_metadata.cu#L47-L75
- key: repo-tileops-readme
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/tileops-metax/README.md#L1-L30
  locator: sources/repos/tileops-metax/README.md#L1-L30
aliases:
- technique-tail-effect
- tail-effect
- wave-tail
- tile-scheduling
- split-k
- load-balancing
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: tail-effect-causes
  kind: doc
  section: 症状与技巧
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - doc-c500-architecture
  - exp-c500-device-query
  - doc-gemm-optimization
  note: C500 运行时查询确认 104 AP、wave 64；grid=104*k+r 时最后部分 wave 闲置 104-r 个 AP，tile-scheduled GEMM 的 M/N tile 不整除时同样出现。技巧含谓词化补齐 grid 到 104 倍数、persistent 104*k 工作循环、split-K（带 workspace/归约流量）与 stream-K/snake tile 调度，需目标形状验证。
- id: flashmla-metadata-anchor
  kind: code
  section: FlashMLA split-KV 元数据锚点
  scope:
    platforms:
    - c500
  evidence:
  - code-flashmla-metadata
  - flashmla-traits
  - repo-tileops-readme
  locator: csrc/instantiations/flash_fwd_mla_metadata.cu#L47-L75
  note: FlashMLA 固定源码的 decode split-KV metadata pass 以 ceil_div(total_num_blocks,num_sm_parts)+fixed_overhead_num_blocks 计算 payload 并分配现在/下一分区；它不证明 C500 grid 补齐到 104、不证明尾部均衡，也不证明可推广到 dense/grouped GEMM。
gaps: []
---
# 尾部效应缓解（Tail-effect reduction）

C500 有 104 AP。若 grid 启动 `104*k + r` 个 block，最后一个部分 wave 会闲置 `104 - r` 个 AP。同样的效应出现在 tile 调度的 GEMM 中：M/N tile 不能整除 tile grid 时，最后 wave 填充率下降。104 来自 C500 运行时设备查询；C550 家族继承但未测量。

## 症状与技巧

**症状：**
- 最后 wave occupancy 明显低于前面 wave。
- 小 M/N 形状利用率远低于大形状。
- 增大 tile 改善尾部却伤 occupancy/寄存器压力。

**技巧：**
1. **Grid 取 104 倍数**：仅当补齐工作便宜且安全（带谓词）时补齐 grid 到 104 倍数；补齐 block 不能越界写。
2. **Persistent kernel**：启动 `104*k` 个 block 循环领 tile，work queue 吸收尾部（无损但需 tile 级调度与每 tile 工作量相对均衡）。
3. **Split-K**：拆 K 维为小 M/N 造更多 tile 后归约；会增加 workspace 与归约流量，仅在尾部主导时使用（详见 [technique-split-k](split-k.md)）。
4. **Tile scheduler**：用 stream-K/snake 顺序分组 tile 使最后 wave 均衡；需在目标形状上验证。

```text
// 概念示意（非逐字）:
grid = min(tiles, 104 * k)   // persistent
for (tile = blockIdx.x; tile < tiles; tile += gridDim.x) { ... }
```

## FlashMLA split-KV 元数据锚点

旧 Wiki 引用 FlashMLA `csrc/instantiations/flash_fwd_mla_metadata.cu:47-75` at `b246af1`；本任务在固定 mcFlashMLA `82c9f1bb` 的同路径同范围核对到相同算法结构：以 `payload = ceil_div(total_num_blocks, num_sm_parts) + fixed_overhead_num_blocks` 为每个 scheduler 分区预算，逐 batch 推进 block，必要时切分 split（`num_splits_shared`、`now_n_split_idx`、`remain_payload`）：

```cpp
int payload = mctlass::ceil_div(total_num_blocks, num_sm_parts) + fixed_overhead_num_blocks;
...
for (int i = 0; i < num_sm_parts; ++i) {
    ...
    int remain_payload = payload;
    while (now_idx < batch_size) {
        int num_blocks = num_blocks_shared[now_idx];
        int now_remain_blocks = num_blocks - now_block;
        if (remain_payload >= now_remain_blocks + fixed_overhead_num_blocks) {
            cum_num_splits += now_n_split_idx + 1;
            num_splits_shared[now_idx + 1] = cum_num_splits;
            remain_payload -= now_remain_blocks + fixed_overhead_num_blocks;
            ++now_idx; now_block = 0; now_n_split_idx = 0;
        } else {
            if (remain_payload - fixed_overhead_num_blocks > 0) {
                now_block += remain_payload - fixed_overhead_num_blocks;
                ++now_n_split_idx;
                remain_payload = 0;
            }
            break;
        }
    }
```

**边界：** 这是 FlashMLA decode split-KV 的 metadata pass；它**不证明** C500 grid 补齐到 104、不证明最后 wave 均衡、也不证明该 decode scheduler 可推广到 dense 或 grouped GEMM。`num_sm_parts` 与实际 AP 数的映射需按调用方配置/目标芯片确认。TileOPs 的 persistent grouped GEMM 路径在 KernelWiki 快照中被列为 orphaned MACA 文件，同样未验证。

## 不要得出

- “小形状慢是因为 kernel 数学”——先查 wave 数（`ceil(grid/104)` 与最后 wave 填充）与每个 AP 可驻留 wave 数（8 waves/PEU 为架构文档 source-reported）。
- “Split-K 总是有帮助”——归约流量可能大于节省的尾部时间。
- “104 是唯一倍数”——occupancy 每 AP 的 wave 数、每 block 线程数与共享内存预算会改变有效并发单位。
- “FlashMLA 的 split-KV 启发式在任何 block_m 下都正确”——[dispatch-cost-model](dispatch-cost-model.md) 记录了 `num-splits` 使用 block_m=32 而 dispatch 选择 16 的历史不一致。

## 参考与旧链接

- 旧 Wiki 页面：[tail-effect](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/tail-effect.md)（`technique-tail-effect`）
- 相关卡：[technique-persistent-kernels](persistent-kernels.md)、[technique-split-k](split-k.md)、[technique-load-balancing](load-balancing.md)、[pattern-wave-tail](../runbooks/wave-tail.md)
- 旧来源：`doc-metax-c500-architecture`、`doc-metax-gemm-optimization`、`repo-flashmla-kernel-traits`、`repo-tileops-readme`
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`、`prerequisites`：grid 大小或 tile 数不是 104 AP / wave 容量的整倍数。
