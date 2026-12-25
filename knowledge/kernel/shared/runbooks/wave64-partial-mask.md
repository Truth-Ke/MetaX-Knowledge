---
type: Runbook
title: Wave-64 部分 mask、padding lane 与 sentinel 取值
description: MACA 以 64-lane wave 执行；非 64 倍数 valid lane 或 padding lane 使用 0.0 sentinel 参与 max/sum/sort 会产出错误 expert/NaN/挂起；记录固定源码模式、部分名 barrier 与检测。
tags:
- task.debugging
- task.validation
- topic.precision
- topic.operators
- topic.hardware
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-24'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/wave64-partial-mask.md
  locator: wiki/patterns/wave64-partial-mask.md
- key: gate-src
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/moe_softmax_topk.cuh#L10-L11
  locator: kernel/moe_softmax_topk.cuh#L10-L11, L328-L335
- key: align-src
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/moe/moe_align_kernel.cu#L73-L84
  locator: op/sglang/csrc/moe/moe_align_kernel.cu#L73-L84
- key: commit-8a
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/8aada6c7bfcc.md#L1-L40
  locator: sources/commits/mcoplib/8aada6c7bfcc.md#L1-L40
- key: commit-e80
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/e80a8a19ca1d.md#L1-L40
  locator: sources/commits/mcoplib/e80a8a19ca1d.md#L1-L40
- key: commit-tilekernels
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/tilekernels-metax/6de5ba78ca3c.md#L1-L40
  locator: sources/commits/tilekernels-metax/6de5ba78ca3c.md#L1-L40
- key: commit-tileops
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/tileops-metax/955cdbc1adf5.md#L17-L35
  locator: sources/commits/tileops-metax/955cdbc1adf5.md#L17-L35
- key: device-query
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L11-L35
  locator: sources/experiments/exp-c500-device-query.md#L11-L35
- key: tuner-wave-vote
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/c500-wave-vote.md
  locator: all/metax-c500/c500-wave-vote.md
  role: reference
aliases:
- pattern-wave64-partial-mask
- wave64-partial-mask
- partial-wave
- padded-lane
- sentinel-value
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- wrong-experts-nonmultiple64
- nan-last-wave
- barrier-hang
- padding-corruption
steps:
- 从设备查询确认 wave=64（C500/C600U；C550 按家族继承再核对），不继承 CUDA 32。
- partial wave 显式 mask；max/sort 的 padded lane 用 -inf/类型最小值，不用 0.0；sum/argmax 合同明确空 lane。
- 测试 E/topk/tokens 在 63/64/65 与非 64 倍数 expert 数；运行 canary/ASan 检查 padding 写。
- 审查 barrier：partial/named barrier 可能为 no-op；用 MACA arrive/barrier builtin 与明确期望计数。
exit_criteria:
- 所有非 64 倍数与边界用例与参考一致，无 NaN/挂起/越界写。
- partial mask 与 sentinel 语义写入 kernel 合同；barrier 计数经受竞态检查。
rollback: 回退到全 mask 安全路径/有效 lane 显式 mask 实现；不要通过限制输入为 64 倍数规避合同。
claims:
- id: wave-geometry
  kind: code
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - device-query
  - gate-src
  locator: sources/experiments/exp-c500-device-query.md#L11-L35; kernel/moe_softmax_topk.cuh#L328-L335
  note: C500 运行时查询 wave_size=64、104 AP；本地 mcoplib 39511c53 kernel/moe_softmax_topk.cuh 用 __ballot_sync(active, flag) 与 laneMask/popcll 计票（L328-335），mask/width 需与 64-lane 分组一致。
- id: historical-partial-mask-cases
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - old-wiki
  - commit-8a
  - commit-e80
  - commit-tilekernels
  - commit-tileops
  - align-src
  locator: wiki/patterns/wave64-partial-mask.md; commits/mcoplib/8aada6c7bfcc.md; commits/moe_align_kernel.cu e80a8a19ca1d
  note: 旧 Wiki 记录 GLM MoE gate（8aada6c7bfcc）在 NUM_EXPERTS%64!=0 时全 64-lane 排序 + 0.0 sentinel 导致错误 expert/NaN/VGPR 垃圾或挂起；TileKernels 6de5ba78ca3c 有 32-lane mask 与 uint32 __match_any_sync；TileOPs 955cdbc1adf5 记录 sync_threads(3,RADIX) partial named barrier 在 MACA 为 no-op；align padding 尾部问题 e80a8a19ca1d 在本地 align 源码有显式向量边界修复。上述旧提交未本仓重跑。
- id: wave64-ballot-and-shuffle-offsets
  kind: doc
  section: Wave64 投票掩码与树形归约偏移
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - tuner-wave-vote
  locator: all/metax-c500/c500-wave-vote.md#L1-L19
  note: 共享知识复核（固定 commit 47faf935）：CUDA warp 的 32 位参与掩码须换为 64 位，检查移位常量与 ballot 结果类型；32 位截断会丢失 lane 32–63（参考掩码 0x8000000100000001 对 0xffffffff 取与仅剩 1）。整波同步参与 shuffle，无效 lane 提供幺元；每波处理一行时 lane j 读取 j、j+64 等列，64 项树形求和偏移为 32、16、8、4、2、1；跨波汇合仍需共享缓冲与同步。
gaps: []
---
# Wave-64 部分 mask、padding lane 与 sentinel 取值

## 症状与触发条件

- `num_experts`、`topk` 或 token 数不是 64 的倍数时专家/索引错误；结果在 batch/shape 跨 64 倍数时改变。
- 最后 partial wave 出现 NaN/垃圾，或 barrier 等待不活跃 lane 导致挂起。
- 0.0 或其他 dummy sentinel 参与 max/sum/sort；named barrier 在 MACA 上无效却无报错。

## 诊断证据与机制

- **硬件几何**：本地设备查询（`exp-c500-device-query.md:11-35`）C500 wave_size=64、104 AP、wave 2048 threads/AP；C600U 亦 64；C550 为家族继承，需设备查询复核。
- **本地 gate 源码**：`kernel/moe_softmax_topk.cuh:328-335` 使用 `__ballot_sync(active, flag)`、`uint64_t ballot`、`__popcll(laneMask & ballot)` 做票数/前缀；mask 与 width 必须匹配参与 lane 集。
- **旧 Wiki 案例**（固定提交/旧来源，未本地重跑）：
  - GLM MoE gate（提交 `8aada6c7bfcc`，改 `fused_moe_gate.cuh`/`moe_fused_gate_opt.cu`）：`NUM_EXPERTS % 64 != 0` 仍用 full 64-lane sort，padding lane 用 0.0 而非 `-inf`，导致错误 expert、NaN/VGPR 垃圾或挂起。
  - TileKernels（`6de5ba78ca3c`）：32-lane mask 与 `uint32 __match_any_sync` 用在 64-lane wavefront。
  - TileOPs（`955cdbc1adf5`）：`sync_threads(3, RADIX)` partial named barrier 在 MACA 为 no-op。
  - MoE align padding：`e80a8a19ca1d` 与本地 `moe_align_kernel.cu:73-84` 显式 int4+标量 tail，避免 `max_num_tokens_padded%4!=0` 时写越界。

## Wave64 投票掩码与树形归约偏移

- CUDA warp 的 32 位参与掩码须换为 64 位，检查移位常量与 ballot 结果类型；32 位截断会丢失 lanes 32–63。参考样例的 64-bit 掩码为 `0x8000000100000001`，与 `0xffffffff` 相与仅剩 `1`。
- 整波同步参与 shuffle，无效 lane 提供幺元（identity element）。每波处理一行时，lane `j` 读取 `j`、`j+64` 等列；64 项树形求和需要偏移 `32, 16, 8, 4, 2, 1`。
- 跨波汇合仍需共享缓冲和同步（来源：`all/metax-c500/c500-wave-vote.md`）。

## 处置步骤

1. 查询设备 wave_size；不要沿用 32-lane 假设或 `warpSize` 的 CUDA 预期。
2. 审核每个 reduction/sort 的 mask 与 width：仅包含有效 lane 的 64-bit mask；max/sort 的 padded lane 使用 `-inf` 或类型最小值（不要 0.0），sum/argmax 有明确 ignored lane 权重。
3. 测试 `63/64/65`、非 64 倍数的 `num_experts/topk/tokens`、全 masked 行与极端值。
4. 检查 barrier：MACA 上用 arrive/barrier builtin 与明确计数，验证 partial/named barrier 是否实际生效；用 canary/ASan 查 padding 写。

## 退出条件与回滚

- 退出条件：所有 partial-wave/padded-lane 边界结果与参考一致，无 NaN/挂起/canary 破坏；mask/sentinel/barrier 合同清楚。
- 回滚：回退到有效 lane 显式 mask 的 reduction/sort；不要通过限制输入必须是 64 倍数绕过。

## 反例与停止条件

- **反例：仅 64 倍数测试通过。** 该模式只在非倍数出现，必须测 63/64/65 与非倍数 expert 数。
- **反例：把 0.0 当安全 sentinel。** max/sort 中 0.0 常大于负值，必须用 `-inf`/最小类型值。
- **反例：认为 barrier 调用即同步。** Partial/named barrier 可能是 no-op；需测试实际等待语义或改用受支持 builtin。
- **停止条件：** partial mask、sentinel 值、barrier 三者未分别验证前，不签收该 kernel。

## 参考与旧链接

- 旧 Wiki 页面：[wave64-partial-mask](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/wave64-partial-mask.md)（`pattern-wave64-partial-mask`，`confidence: source-reported`）
- 相关卡：[wave-reduction](../optimizations/wave-reduction.md)、[moe-align-barrier-sentinel](../optimizations/moe-align-barrier-sentinel.md)、[occupancy-tuning](../optimizations/occupancy-tuning.md)、[moe-routing-corruption](moe-routing-corruption.md)

## 旧链接保留

- [kernel-moe](../operators/moe.md)
- [kernel-rmsnorm](../operators/rmsnorm.md)
- [pattern-silent-wrong-answer](silent-wrong-answer.md)
