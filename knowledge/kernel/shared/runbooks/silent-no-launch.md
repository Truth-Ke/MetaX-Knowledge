---
type: Runbook
title: 静默不启动与空操作路径
description: API 返回成功、输入可能已拷贝，但 kernel 未启动或选中了空模板 specialization；输出保持陈旧/未初始化。记录 mcTlass Base、flashattn hdim512、McFlashInfer 无效 static_assert、TileOPs 门控等检测与哨兵验证。
tags:
- task.debugging
- task.validation
- topic.runtime
- topic.compilation
- topic.debugging
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-21'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/silent-no-launch.md
  locator: wiki/patterns/silent-no-launch.md
- key: exp-mismatch
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-mctlass-base-gemm-mismatch.md#L29-L51
  locator: sources/experiments/exp-c500-mctlass-base-gemm-mismatch.md#L29-L51
- key: infer-assert
  role: implementation
  snapshot: practice-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/prefill_utils.cuh#L283-L314
  locator: include/flashinfer/attention/prefill_utils.cuh#L283, L314
- key: commit-flashattn
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/flashattn/b04811c0e4c5.md#L1-L40
  locator: sources/commits/flashattn/b04811c0e4c5.md#L1-L40
- key: commit-flashmla
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/flashmla/d4d889febbf6.md#L1-L40
  locator: sources/commits/flashmla/d4d889febbf6.md#L1-L40
- key: commit-infer
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcflashinfer/4d23f89fab84.md#L1-L40
  locator: sources/commits/mcflashinfer/4d23f89fab84.md#L1-L40
- key: commit-tileops
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/tileops-metax/955cdbc1adf5.md#L17-L35
  locator: sources/commits/tileops-metax/955cdbc1adf5.md#L17-L35
aliases:
- pattern-silent-no-launch
- silent-no-launch
- no-op-kernel
- stale-output
- sentinel-check
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- near-zero-latency-with-wrong-output
- untouched-output
- no-kernel-in-profiler
steps:
- 调用前把输出填为哨兵（NaN/0xDEAD 模式）；正确 kernel 必须覆盖合同内每个元素。
- 抓 profiler 的 kernel 名与启动次数，检查返回值和 stderr（有路径仅打印后 return）。
- Python wrapper 断言返回不为 None 且 trace 中确有 kernel；新模板检查选中 specialization 是否为空 operator()/空主模板/无效断言。
- MACA 上核对 supported_archs/arch 分支，并确认输入与输出指针非空、grid>0、输出被改写。
exit_criteria:
- 每个合同覆盖的输出元素都被哨兵检查确认改写，profiler 有预期 kernel 启动，且数值对照参考通过。
- 不支持组合抛出明确异常或返回错误状态，不返回陈旧缓冲。
rollback: 回退到已验证非空的 specialization 或 MCTlassEx/consumer kernel；不要仅凭 Status::kSuccess 发布。
claims:
- id: mctlass-empty
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
  evidence:
  - exp-mismatch
  - old-wiki
  locator: sources/experiments/exp-c500-mctlass-base-gemm-mismatch.md#L29-L51
  note: C500 负例实验：mctlass::gemm::device::Gemm<half,...Sm80,128x128x32,64x64x32,16x8x16> 编译并启动，can_implement=0、launch=0，C[0,0] 对但其他元素错，max_abs 0.0554、rmse 0.0173；-O2/-O3 构造器 segfault、-O0 运行。SDK 头审计发现 MacaMmaTensorOp::operator() 为空、MacaMmaMultistage 主模板 no-op；根因未用反汇编证明，但结论限定为该配置不完整，不是数学 bug。
- id: static-assert-noop
  kind: code
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - infer-assert
  - commit-infer
  - old-wiki
  locator: include/flashinfer/attention/prefill_utils.cuh#L283, L314; commits/mcflashinfer/4d23f89fab84.md#L1-L40
  note: 本地 McFlashInfer 4d23f89 的 prefill_utils.cuh 多处写成 static_assert("SwizzleMode::k64B is not supported"); C++ 中字符串字面量作条件在编译期恒真，无法阻断不受支持的 SwizzleMode，表现为无效 guard。
- id: host-print-return
  kind: doc
  section: 反例与停止条件
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - old-wiki
  - commit-flashattn
  - commit-tileops
  - commit-flashmla
  locator: wiki/patterns/silent-no-launch.md; commits/flashattn/b04811c0e4c5.md; commits/tileops-metax/955cdbc1adf5.md#L17-L35
  note: 旧 Wiki 记录 flashattn xcore1500 hdim512 dense/split specialization 打印到 cerr 后直接 return，out/lse 保持未初始化（API 接受至 512）；TileOPs warp-specialized 路径在 MACA 因 mbarrier 拒绝而仅注册 gemm_maca；FlashMLA xcore1500 dense decode 只覆盖 blockM=64。均为固定提交/旧来源记录，未本地设备重跑。
gaps: []
---
# 静默不启动与空操作路径

## 症状与触发条件

- 调用返回很快、无异常，甚至完成了输入分配/拷贝，但输出仍是哨兵/陈旧值；或 profiler 中无预期 kernel、命中另一个 kernel。
- `can_implement`/`Status` 报成功，但选中了空 `operator()`、空主模板或未通过编译的 guard。
- 只在某 dtype/layout/tile、特定 head_dim（如 hdim512）、特定 arch 或 Python 包装 fallthrough 组合出现。

## 诊断证据与机制

| 机制 | 证据 | 说明 |
|---|---|---|
| mcTlass Base 空 specialization | C500 负例实验 `exp-c500-mctlass-base-gemm-mismatch.md:29-51` | `device::Gemm<half,...,Sm80,128x128x32,64x64x32,16x8x16>` 编译启动但输出不完整（`max_abs=0.0554119`、`rmse=0.0173312`、`C[0,0]` 匹配）；旧 SDK 头审计发现 `MacaMmaTensorOp::operator()` 与主 `MacaMmaMultistage` 为空，未反汇编证明根因，结论局限于该配置 |
| McFlashInfer 无效 assert | 本地 `prefill_utils.cuh:283,314,371,...`：`static_assert("SwizzleMode::k64B is not supported");` | C++ 条件用字符串字面量恒为真，不构成编译期拒绝；本仓未构建 McFlashInfer，不能推断每个调用路径结果 |
| flashattn xcore1500 hdim512 | 旧 Wiki 与提交 `b04811c0e4c5` 记录 | dense/split 特化打印 cerr 后 return，out/lse 未初始化；仅 `head_size==512` 走此分支，API 却接受到 512；本仓未运行 |
| TileOPs MACA 拒绝/门控 | 旧 Wiki 与提交 `955cdbc1adf5` 记录；本地 `dsa/decode.py:665,781` 支持列表 `[80,86,89,90]`/`[90]` | warp-specialized 路径因 mbarrier 不下沉而拒绝，只注册 `gemm_maca`；被门控 kernel 不可计为已运行 |
| mctlassEx/Python fallthrough | 旧 Wiki 记录 | 不支持的 dtype/layout 组合可能返回 `None` 而不启动；需断言结果非 None |

旧 Wiki 还标记 flashattn `num_splits=0` forced split 存在 source-read 的零 grid 风险（未设备运行），列作待验证项而不是既成事实。

mcTlass 的进一步分层（先同步再读哨兵、区分异步未完成/空任务、SDK-only `Maca*` 空 primary 与 generic `MmaMultistage` 完整 primary、dtype/shape 走空特化与实际写回）见 [mcTlass 返回成功却输出没变：静默空操作与精度检查](../../mctlass/guides/success-but-wrong-output.md)；接口与构建版本见 [mcTlass 接口选取、构建版本与特化核验](../../mctlass/guides/interface-selection-build.md)。

## 处置步骤

1. 调用前用 NaN/0xDEAD 填充输出；调用后逐元素检查所有合同覆盖区是否被写。
2. 获取 profiler/kernel 名与 launch 次数；看 stderr 是否有 print-then-return 信息。
3. 若为 Python wrapper，检查返回值非 None 并断言 trace 出现 kernel；检查不支持的 dtype/layout 是否走 fallthrough。
4. 对新模板/新配置：查看选中 specialization 的 `operator()` 与 `static_assert` 条件是否真的会失败；对 `static_assert("...")` 这类恒真字符串字面量直接判为无效 guard。
5. 对 `num_splits=0`/空 grid 的 source-read 风险，先在目标芯片上记录 launch 结果与输出是否被写。

## 退出条件与回滚

- 退出条件：所有应写元素被改写、profiler 有预期 kernel、数值与参考一致；不支持的组合显式报错，而不是返回旧缓冲。
- 回滚：换用 consumer-vetted/MCTlassEx/已验证 specialization；保留负例实验的失败配置与输出检查作为回归。

## 反例与停止条件

- **反例：`Status::kSuccess` 即正确。** 负例实验显示成功状态与不完整输出共存；必须做哨兵与数值检查。
- **反例：延迟很短即快。** 空操作/no-op 的延迟接近 0；性能结论必须先证明 kernel 真的执行。
- **反例：把字符串字面量 `static_assert` 当有效保护。** 恒真条件不会阻止不支持的模板实例化；需要真实布尔表达式或 `#error`。
- **停止条件：** 只要输出哨兵未被全部覆盖或 profiler 无预期 kernel，就停在“未启动/空路径”，不得进入性能对比。

## 参考与旧链接

- 旧 Wiki 页面：[silent-no-launch](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/silent-no-launch.md)（`pattern-silent-no-launch`，`confidence: source-reported`）
- 相关卡：[arch-gated-kernel](arch-gated-kernel.md)、[silent-wrong-answer](silent-wrong-answer.md)、[mctlass 指南](../guides/mctlass.md)、[async-copy-maca](../optimizations/async-copy-maca.md)、[split-k](../optimizations/split-k.md)、[mcTlass 返回成功却输出没变与精度检查](../../mctlass/guides/success-but-wrong-output.md)、[mcTlass 接口选取、构建版本与特化核验](../../mctlass/guides/interface-selection-build.md)

## 旧链接保留

- [kernel-flashmla](../operators/flashmla.md)
- [kernel-flash-attention](../operators/flash-attention.md)
- [kernel-dense-gemm](../operators/dense-gemm.md)
- [kernel-moe](../operators/moe.md)
