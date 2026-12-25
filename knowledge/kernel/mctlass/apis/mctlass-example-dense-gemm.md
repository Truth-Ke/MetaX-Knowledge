---
type: API
title: mcTlass dense GEMM example (C500, FP16/BF16)
description: mcTlass dense GEMM C500 示例与反例：固定旧 Wiki artifact 记录的 MacaGemmGrouped(problem_count=1) FP16/BF16 历史可运行路径、device::Gemm no-op 与 dense MacaGemmUniversal 编译失败证据，含 N%4/K%8 tail guard。
tags:
- task.implementation
- task.validation
- topic.operators
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-21'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-example-dense-gemm.md#L1-L464
  locator: wiki/api/mctlass-example-dense-gemm.md
  role: reference
- key: sdk-maca-3-8-2-6
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md
  role: constraint
- key: exp-c500-mctlass-base-gemm-mismatch
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-mctlass-base-gemm-mismatch.md#L1-L56
  locator: sources/experiments/exp-c500-mctlass-base-gemm-mismatch.md
  role: evidence
- key: exp-c500-device-selection
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-selection.md#L1-L92
  locator: sources/experiments/exp-c500-device-selection.md
  role: evidence
- key: doc-mcoplib-gemm-tn-configure
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-gemm-tn-configure.md#L1-L30
  locator: sources/docs/mcoplib-gemm-tn-configure.md
  role: reference
- key: repo-mctlass-readme-mx
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mctlass/README_MX.md#L1-L101
  locator: sources/repos/mctlass/README_MX.md
  role: reference
- key: sdk-header-manifest
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/header-manifest.sha256#L1-L653
  locator: sources/sdk/3.8.2.6/header-manifest.sha256
  role: header
- key: example-dense-artifact
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/examples/mctlass/dense_gemm_c500_authoring/results.txt#L1-L135
  locator: artifacts/examples/mctlass/dense_gemm_c500_authoring/results.txt
  role: evidence
- key: mismatch-artifact
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/examples/mctlass/base_gemm_mismatch/results.txt#L1-L15
  locator: artifacts/examples/mctlass/base_gemm_mismatch/results.txt
  role: evidence
- key: pub-mctlass-device-gemm
  snapshot: kernel-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/gemm.h#L1-L771
  locator: include/mctlass/gemm/device/gemm.h
  role: reference
aliases:
- api-mctlass-example-dense-gemm
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
constraints:
- Dense use requires problem_count=1 and a single problem in host_problem_sizes; multi-group scheduling is not exercised.
- 'Layouts are fixed by the specialization: A RowMajor (M,K), B ColumnMajor logical (K,N) stored (N,K) row-major, C/D RowMajor (M,N). Any other layout selects the empty primary MacaMmaMultistage and the example''s static_assert fails.'
- Tile is fixed at CTA 128x128x128, warp 64x64x128, instruction 16x16x16. In SDK 2.10.0 this is the only dense-capable FP16/BF16 specialization family; there is no FP16/BF16 specialization in gemm/threadblock/maca_mma_multistage/.
- ElementA == ElementB == ElementC in {mctlass::half_t, mctlass::bfloat16_t}, FP32 accumulator, epilogue LinearCombination<Element,4,float,float> with alpha=1, beta=0.
- N%4==0 and K%8==0 are required by the 64-bit epilogue stores and 128-bit mainloop loads. can_implement() returns kSuccess unconditionally, so the caller must enforce them; the example exits 6 instead of launching.
- Workspace is 0 bytes. lda/ldb/ldc/ldd and threadblock_count are stored in Params but not read by this specialization; grid_x=N/128, grid_y=M/128 come from host_problem_sizes.
- 'device::MacaGemmUniversal is not a fallback: its dense kernel does not compile against the SDK''s classic epilogue (3 errors).'
public_api:
- mctlass::gemm::device::MacaGemmGrouped (problem_count=1 dense use)
claims:
- id: example-working-path
  kind: doc
  section: 核心结论
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - wiki
  - example-dense-artifact
  - sdk-header-manifest
  locator: artifacts/examples/mctlass/dense_gemm_c500_authoring/results.txt
  note: 旧 Wiki artifact 记录 C500 physical GPU2 2026-12-03：MacaGemmGrouped(problem_count=1) 通过 FP16 256³ max_abs 1.52215e-05、BF16 256³ 1.12534e-04 等 6 组 shape；特化为 MacaGroupMmaMultistage 128x128x128/64x64x128 + MacaGroupGemmEpilogueDirectStore；历史 artifact 未重跑。
- id: example-negative-paths
  kind: code
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - example-dense-artifact
  - mismatch-artifact
  - wiki
  locator: artifacts/examples/mctlass/base_gemm_mismatch/results.txt
  note: base device::Gemm 旧实验 max_abs 0.0554119 且 C[1,1] 错但 can_implement/launch=0；dense MacaGemmUniversal 编译失败 3 处；无 guard 时 N=130/134、K=132 数值错，K=127 触发 memory violation/trap；该历史 example 以 N%4/K%8 guard 拒绝（exit 6）。
- id: manifest-public-match
  kind: doc
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - wiki
  - sdk-header-manifest
  - pub-mctlass-device-gemm
  locator: sources/sdk/3.8.2.6/header-manifest.sha256
  note: manifest 包含 SDK-only MacaGroupMmaMultistage/MacaGroupGemmEpilogueDirectStore 等头文件；public 3d125cdd 无 Maca* epilogue/kernel 组特化（epilogue manifest 143 vs public 76，67 SDK-only）。示例行级依据为安装 SDK，不是 public 2.20.2。
---
# mcTlass dense GEMM example (C500, FP16/BF16)

> **文档版本范围**：C500 历史 artifact（2026-12-03；MACA 3.8.2.6 / MCTLASS 2.10.0 / mxcc 1.0.0 (890c70f3aa) / KMD 2.15.9，physical GPU 2、logical 0、`pciBusID 0x0e`）；public mcTlass 2.20.2（3d125cdd）仅作谱系，SDK 专有 headers 未随仓分发，行级内容来自固定旧 Wiki 记录。C550/C600 未测；当前设备 MACA 3.10.1.11 不能替代该历史验证。表内 SDK header 路径相对 `include/mctlass/`。

## 调用契约速查

| 符号 / 入口 | 参数 / 形状 | 返回与限制 | 出处 |
|---|---|---|---|
| `DenseGemm<Element>` = `mctlass::gemm::device::MacaGemmGrouped<...>` | 模板参数：`Element`（`mctlass::half_t` 或 `mctlass::bfloat16_t`），A RowMajor、B ColumnMajor、C RowMajor，累加 float，`OpClassTensorOp`，`arch::Sm80`，Threadblock `GemmShape<128,128,128>`，Warp `GemmShape<64,64,128>`，Instruction `GemmShape<16,16,16>`，Epilogue `LinearCombination<Element,4,float,float>`，Swizzle `GemmBatchedIdentityThreadblockSwizzle`，Stages 2，AlignmentA/B 4；A `(M,K)` row-major，B 逻辑 `(K,N)` 存储 `(N,K)` row-major，C/D `(M,N)` row-major；`Arguments` 含 device `problem_sizes(1)`、`problem_count=1`、`threadblock_count=1`、`host_problem_sizes`、设备指针数组 A/B/C/D 与 `lda..ldd` 设备数组；epilogue `alpha=1,beta=0` | `initialize`/`run` 返回 `Status`；workspace 0；`grid_x=ceil(N/128)`、`grid_y=ceil(M/128)`、`grid_z=1`；每 CTA 256 线程、64 KiB 静态 shared、0 dynamic；`can_implement` 恒 `kSuccess`；`lda..ldd` 与 `threadblock_count` 存而不用；调用方必须保证 `N%4==0 && K%8==0`（否则尾列/尾 K 错或 trap）；示例以 exit 6 在启动前拒绝 | 旧 Wiki L55-L104、L92-L257、L298-L368（SDK `gemm/device/maca_gemm_grouped.h:91-191`、`maca_gemm_grouped_base.h:278-360`） |
| 编译期特化断言 `static_assert(Gemm::GemmKernel::Mma::MacaSpecialTag, ...)` | 断言选中真实 group MMA 特化 `MacaGroupMmaMultistage<128x128x128,64x64x128,RowMajor,ColumnMajor,half/bfloat16>` + `MacaGroupGemmEpilogueDirectStore<128x128x128,...>`；任何其它 tile/layout/dtype 会退回 SDK-only 空 primary `MacaMmaMultistage` | 断言在空 primary 上失败；`Stages=2`、`AlignmentA/B`、`ThreadblockSwizzle`、`threadblock_count`、`lda..ldd`、workspace 在该特化不生效；只覆盖 FP16/BF16 TN 路径 | 旧 Wiki L55-L104、L298-L368（SDK `gemm/threadblock/maca_group_mma_multistage/maca_group_mma_multistage_bf16_and_fp16_tn_128x128x128.h:57-75`、`epilogue/threadblock/maca_group_epilogue_direct_store/maca_group_epilogue_direct_store_fp16_and_bf16_tn_128x128x128.h:32-52`） |
| 示例程序 `./dense_gemm_c500 <fp16,bf16> M N K`（host launcher `run_dense_gemm`） | 构建命令：`mxcc -x maca -std=c++17 -O2 -Wno-macro-redefined -I/opt/maca/include dense_gemm_c500.cu -o dense_gemm_c500 --maca-path=/opt/maca -lmcruntime`；运行前填充 host A/B，执行 `mcMalloc`/`mcMemcpy`/`initialize`/`run`/`mcDeviceSynchronize` 后与 CPU float 参考比对 | 退出码 0 pass、1 MACA 调用、2 initialize、3 run、4 numeric、5 sync、6 shape guard 拒绝；历史结果 FP16 256³ `max_abs=1.52215e-05`/`rmse=4.73522e-06`，BF16 256³ `max_abs=0.000112534`/`rmse=3.74205e-05`；pre-guard N=130 `0.034407`、N=134 `0.0485994`、K=132 `0.0216098` 仍 PASS 但尾块错，K=127/N=127 可 trap `sync=700`；未在本任务重跑 | 固定 artifact `artifacts/examples/mctlass/dense_gemm_c500_authoring/results.txt:1-135`；旧 Wiki L258-L368 |
| 邻近 dense 路径（旧 Wiki 记录的 SDK 3.8.2.6 / C500 配置） | generic `device::Gemm<half,...Sm80,128x128x32,64x64x32,16x8x16>`；dense `device::MacaGemmUniversal` 默认 classic epilogue 探针 | 旧 Wiki 记录 generic `device::Gemm` 的 `MacaMmaTensorOp::operator()` 空/partial：`can_implement=0`、launch=0、`max_abs=0.0554119`、`C[1,1] diff=-0.019606`、该环境 `-O2/-O3` 构造段错误需 `-O0`；dense `MacaGemmUniversal` 编译失败 3 处（`kMacaEpilogueReduceTag`、`kAccumVecSize`、Epilogue 构造）。结论限定于旧 Wiki 记录的 SDK/配置，public 2.20.2 无 `MacaMmaTensorOp` 且其 `DefaultMmaTensorOp` 活跃 | 旧 Wiki L369-L422、L423-L438；`artifacts/examples/mctlass/base_gemm_mismatch/results.txt:1-15`；`dense_gemm_c500_authoring/results.txt:118-135` |

## 核心结论

- 固定旧 Wiki artifact 记录（2026-12-03，C500/MACA 3.8.2.6）的 dense FP16/BF16 GEMM 示例走 `mctlass::gemm::device::MacaGemmGrouped` 且 `problem_count=1`；实际特化为 `threadblock::MacaGroupMmaMultistage<128x128x128,64x64x128,RowMajor,ColumnMajor,half|bfloat16>` + `epilogue::threadblock::MacaGroupGemmEpilogueDirectStore<128x128x128,half|bfloat16,RowMajor>`。
- 旧 Wiki 固定 artifact `artifacts/examples/mctlass/dense_gemm_c500_authoring/results.txt` 记录 2026-12-03 在 C500 physical GPU2（logical 0，MACA 3.8.2.6/MCTLASS 2.10.0/mxcc 1.0.0）上的构建/运行：FP16 256³ max_abs 1.52215e-05、BF16 1.12534e-04，另有 FP16 160×192×160、BF16 128³、FP16 128×132×128、FP16 128×136×136 通过；结果为准入的历史 artifact，不是本次新观测。
- 两个邻近 dense API 不可用：generic `device::Gemm` 选到空 warp MMA（旧实验 max_abs 0.0554119、C[1,1] 错，但 can_implement/launch 返回 success）；dense `device::MacaGemmUniversal` 编译失败 3 处（epilogue kMacaEpilogueReduceTag、kAccumVecSize、Epilogue 构造）。
- 尾部边界由 example guard 强制：选中 128x128x128 kernel 需要 N%4==0 且 K%8==0；不满足时 exit 6。旧 Wiki 记录移除 guard 后的反例：N=130/134 或 K=132 时 PASS 但尾列/尾块数值错（max_abs 0.0216-0.0486），K=127 触发 GPU memory violation/trap（sync=700, exit 5）。
- public 2.20.2 与 SDK 3.8.2.6 不能混作编译真值：旧 Wiki 所有行级定位来自安装 SDK headers；本仓 manifest 只能核对文件存在/哈希，public 本地可用于对照路径/行数但非 SDK 副本。

## 适用条件与反例

- 不要把 `device::Gemm` 或 dense `MacaGemmUniversal` 当作正确 dense 路径：前者空 warp MMA 输出不完整，后者编译失败；应使用单 problem 的 `MacaGemmGrouped` 路径并确认 `MacaSpecialTag`。
- 必须对 N%4/K%8 等尾块做形状 guard 或独立校验；无 guard 的尾块可能 PASS 但数值错，K=127 级别会触发设备内存违例。
- 示例只在 C500（MACA 3.8.2.6、MCTLASS 2.10.0）历史运行；C550 无主机验证，C600 未测；不把该结果外推到其它 dtype/shape/平台或性能。
- 本例通过 grouped 设备 API 表达 dense，不能用 `device::Gemm` 的通用 API 语义或性能做比较；无 benchmark 吞吐结果。

## 契约与变体核对

- 本卡无 contracts/variants 条目；接口/版本范围见核心结论与证据边界，历史行级引用见下方固定旧 Wiki 技术参考。

## 证据与验证边界

- 本地固定快照包含 `artifacts/examples/mctlass/dense_gemm_c500_authoring/results.txt`（含 2026-12-03 构建/运行/guard 反例）与 `artifacts/examples/mctlass/base_gemm_mismatch/results.txt`（device::Gemm no-op 数值证据）。
- 旧 Wiki `wiki/api/mctlass-example-dense-gemm.md` 记录 template 特化、SDK 头文件行号与编译探针；本仓未重新编译或运行，artifact 中的绝对路径不复制进卡。
- 固定 manifest 含 `gemm/threadblock/maca_group_mma_multistage/..._128x128x128.h` 与对应 epilogue 文件（SDK 3.8.2.6）；public 本地无这些 SDK-only Maca group 文件。
- 路径约定：文中 `SDK-3.8.2.6/...` 指旧 Wiki 记录的本机 MACA SDK 3.8.2.6 树（专有 headers/binaries 未随仓分发；文件存在性/哈希以固定 header manifest 为准）；`public-mcTlass-3d125cdd/...` 指本地 public mcTlass 3d125cdd；`old-source:` 指本仓本地不可用的旧来源路径；这些不等同于当前设备 MACA 3.10.1.11。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-example-dense-gemm.md#L1-L464)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：示例结果来自 2026-12-03 旧 Wiki artifact，本仓未在当前 C500/新 MACA 上重跑；当前设备栈为 MACA 3.10.1.11（仅 RMSNorm/RoPE 观测），不能替代该历史验证；SDK 3.8.2.6 头文件未随仓分发；示例依赖的 SDK header 行级细节只来自旧 Wiki 固定记录；C550/C600 未验证；无性能基准/吞吐，不给 preferred；guard 之外的 shape 行为未系统枚举。


## 详细技术参考（固定旧 Wiki 摘要与定位）

以下为固定旧 Wiki 对 SDK 3.8.2.6 / C500 artifact 的记录摘要；SDK headers 未随仓分发，历史结果未在本任务重跑。

- **特化与参数**：示例显式实例化 `device::MacaGemmGrouped<Element, RowMajor, Element, ColumnMajor, Element, RowMajor, float, OpClassTensorOp, Sm80, GemmShape<128,128,128>, GemmShape<64,64,128>, GemmShape<16,16,16>, LinearCombination<Element,4,float,float>, GemmBatchedIdentityThreadblockSwizzle, 2, 4, 4>`，A/B/C 同类型（`half_t`/`bfloat16_t`），`problem_count=1`；以 `static_assert(Gemm::GemmKernel::Mma::MacaSpecialTag, ...)` 防止退回空 primary。见旧 Wiki `:55-104`。
- **运行契约**：`Arguments` 含 device `problem_sizes(1)`、`problem_count=1`、`threadblock_count=1`、epilogue `(alpha=1,beta=0)`、A/B/C/D 设备指针数组、`lda..ldd` 设备数组与 `host_problem_sizes`；网格由 `host_problem_sizes[0]` 得 `grid_x=ceil(N/128)`、`grid_y=ceil(M/128)`、`grid_z=1`；每 CTA 256 线程（4×64-lane waves）、64 KiB 静态 shared、0 dynamic shared；workspace=0；`can_implement` 恒 `kSuccess`；`lda..ldd`/`threadblock_count` 存而不用。见 `:92-257`、`:298-332`。
- **构建与历史观测**：2026-12-03 artifact 构建命令见 `:258-297`（`mxcc -x maca -std=c++17 -O2 -Wno-macro-redefined -I/opt/maca/include dense_gemm_c500.cu -o dense_gemm_c500 --maca-path=/opt/maca -lmcruntime`，退出 0，仅警告）；FP16 256³ `max_abs=1.52215e-05`/`rmse=4.73522e-06`，BF16 256³ `max_abs=0.000112534`/`rmse=3.74205e-05`；exit 码 0 pass、1 MACA 调用、2 initialize、3 run、4 numeric、5 sync、6 shape guard 拒绝。见 `:258-297`。
- **优化/硬编码常数**：selected kernel 主体固定 `kStage=4` 的 4 深寄存器流水、2×2 warp grid（256 线程/64-lane wave）、A/B 各 128×128×2B=32 KiB 共 64 KiB 静态 shared（模板 `Stages=2` 不改变它）、16 B `__builtin_mxc_ldg_b128_bsm_predicator` 加载、XOR swizzle、4 元素向量 direct-store epilogue；模板 `Stages=2`、`AlignmentA/B`、`ThreadblockSwizzle`、`threadblock_count`、`lda..ldd` 与 workspace 在该路径不生效；M tail 被 clamp（M=130 准确 `1.49e-05`），但 N 尾/ K 尾分别写 `N=134 max_abs=0.0485994`（PASS 但尾列错）与 `K=132 max_abs=0.0216098`（PASS），K=127/N=127 可 trap `sync=700`；示例以 `N%4==0 && K%8==0` guard 拒绝。见 `:333-368`。
- **相邻 dense 路径的旧记录**：旧 Wiki 记录 `device::Gemm` generic 的 `MacaMmaTensorOp::operator()` 空、negative lab `max_abs=0.0554119` 且 C[1,1] 错（配置限定见旧 Wiki `:369-400`）；dense `device::MacaGemmUniversal` 在默认 classic epilogue 探针编译失败 3 处（`kMacaEpilogueReduceTag`、`kAccumVecSize`、Epilogue 构造），日志见 `probe_dense_universal_compile.log`；这些是固定 SDK/配置记录，不是所有 `device::Gemm` 或其他 SDK 的通则。


<details>
<summary>旧 Wiki 固定快照完整附录（原 stable 内容；点击展开）</summary>

## 详细技术参考（固定旧 Wiki 快照）

For a runnable build, correctness and benchmark harness, open the
[mcTlass dense GEMM template](../../shared/examples/operator-template-mctlass-dense-gemm.md).

> **Verdict.** A dense FP16/BF16 GEMM on C500 works through
> `mctlass::gemm::device::MacaGemmGrouped` with `problem_count = 1`. The kernel
> that actually executes is `MacaGroupMmaMultistage<128x128x128, 64x64x128,
> RowMajor, ColumnMajor, half|bfloat16>` plus
> `MacaGroupGemmEpilogueDirectStore<128x128x128, half|bfloat16, RowMajor>`.
> Measured on C500 physical GPU 2 (logical 0 under `CUDA_VISIBLE_DEVICES=2`):
> FP16 `256x256x256` max_abs `1.52215e-05`,
> BF16 max_abs `1.12534e-04`, both `exit 0`.
>
> Two nearby "dense" APIs are **not** usable in SDK 2.10.0: generic
> `device::Gemm` selects an empty warp MMA (the prior negative lab), and dense
> `device::MacaGemmUniversal` does not compile at all (three errors, captured).
> Use the one-group grouped call below; do not infer correctness from
> `Status::kSuccess`.

Copyable bundle:
`artifacts/examples/mctlass/dense_gemm_c500_authoring/` (`dense_gemm_c500.cu`,
`README.md`, `results.txt`, `compile.log`, plus the dense-universal failure
probe and its compile log).

## Full instantiation

Every template argument, from `dense_gemm_c500.cu`:

```cpp
template <typename Element>
using DenseGemm = mctlass::gemm::device::MacaGemmGrouped<
    /* ElementA       */ Element,
    /* LayoutA        */ mctlass::layout::RowMajor,
    /* ElementB       */ Element,
    /* LayoutB        */ mctlass::layout::ColumnMajor,
    /* ElementC       */ Element,
    /* LayoutC        */ mctlass::layout::RowMajor,
    /* Accumulator    */ float,
    /* OperatorClass  */ mctlass::arch::OpClassTensorOp,
    /* ArchTag        */ mctlass::arch::Sm80,
    /* Threadblock    */ mctlass::gemm::GemmShape<128, 128, 128>,
    /* Warp           */ mctlass::gemm::GemmShape<64, 64, 128>,
    /* Instruction    */ mctlass::gemm::GemmShape<16, 16, 16>,
    /* Epilogue       */ mctlass::epilogue::thread::LinearCombination<Element, 4, float, float>,
    /* Swizzle        */ mctlass::gemm::threadblock::GemmBatchedIdentityThreadblockSwizzle,
    /* Stages         */ 2,
    /* AlignmentA     */ 4,
    /* AlignmentB     */ 4>;
```

The source also asserts the specialization at compile time:

```cpp
static_assert(Gemm::GemmKernel::Mma::MacaSpecialTag,
              "selected MacaMmaMultistage is the empty primary template, ...");
```

`MacaSpecialTag` is `true` only in the real group-MMA partial specializations
and is hard-coded `false` in the primary template, so this catches a template
change that would silently run the no-op primary.

### Runtime contract

| Item | Value for this example |
|---|---|
| `Arguments` | `problem_sizes(device,1)`, `problem_count=1`, `threadblock_count=1`, epilogue `(alpha=1,beta=0)`, device pointer arrays A/B/C/D, lda..ldd device arrays, `host_problem_sizes` |
| A | `(M,K)` row-major, `half_t`/`bfloat16_t` |
| B | logical `(K,N)`; stored `(N,K)` row-major (`LayoutB=ColumnMajor`) |
| C/D | `(M,N)` row-major; same pointer may be passed for both when `beta=0` |
| Grid | `grid_x=ceil(N/128)`, `grid_y=ceil(M/128)`, `grid_z=1` |
| Block | 256 threads (4 x 64-lane waves), 64 KiB static shared memory, 0 dynamic |
| Workspace | 0 bytes; the example queries and allocates only if nonzero |
| Status | `initialize`/`run`/`mcDeviceSynchronize` all checked; numeric check is separate |

## Complete host launcher

Verbatim from `dense_gemm_c500_authoring/dense_gemm_c500.cu` (header comment
omitted; the bundle file is canonical). The `MC_CHECK` macro and
`assert_specialization` helper are defined earlier in that file. This function
allocates device metadata, builds `Gemm::Arguments` for one problem, launches,
and checks the result against a float reference.

```cpp
template <typename Element>
int run_dense_gemm(const char* dtype, int M, int N, int K) {
  using Gemm = DenseGemm<Element>;
  assert_specialization<Element>();

  // The kernel's can_implement() is an unconditional kSuccess, so enforce the
  // vectorized-store/load shape rules here (see the header comment).
  if ((N % 4) != 0 || (K % 8) != 0) {
    std::fprintf(stderr,
                 "unsupported shape M=%d N=%d K=%d: selected 128x128x128 kernel requires "
                 "N%%4==0 and K%%8==0 (got N%%4=%d, K%%8=%d)\n",
                 M, N, K, N % 4, K % 8);
    return 6;
  }

  std::printf("dtype=%s M=%d N=%d K=%d sizeof(Element)=%zu sizeof(Gemm)=%zu\n", dtype, M, N,
              K, sizeof(Element), sizeof(Gemm));
  std::printf(
      "tile=%dx%dx%d warp=%dx%dx%d instr=%dx%dx%d stages=%d alignA=%d alignB=%d "
      "threads=%d\n",
      (int)Gemm::ThreadblockShape::kM, (int)Gemm::ThreadblockShape::kN,
      (int)Gemm::ThreadblockShape::kK, (int)Gemm::WarpShape::kM, (int)Gemm::WarpShape::kN,
      (int)Gemm::WarpShape::kK, (int)Gemm::InstructionShape::kM,
      (int)Gemm::InstructionShape::kN, (int)Gemm::InstructionShape::kK, (int)Gemm::kStages,
      (int)Gemm::kAlignmentA, (int)Gemm::kAlignmentB, (int)Gemm::GemmKernel::kThreadCount);

  // Host data. A is (M,K) row-major. B is logically (K,N) column-major, i.e.
  // stored as (N,K) row-major. C is (M,N) row-major.
  std::vector<Element> hA((size_t)M * K), hB((size_t)N * K), hC((size_t)M * N, Element(0.f));
  for (size_t i = 0; i < hA.size(); ++i) hA[i] = Element(0.01f * float(i % 13) - 0.06f);
  for (size_t i = 0; i < hB.size(); ++i) hB[i] = Element(0.02f * float(i % 11) - 0.10f);

  Element* dA = nullptr;
  Element* dB = nullptr;
  Element* dC = nullptr;
  MC_CHECK(mcMalloc((void**)&dA, hA.size() * sizeof(Element)));
  MC_CHECK(mcMalloc((void**)&dB, hB.size() * sizeof(Element)));
  MC_CHECK(mcMalloc((void**)&dC, hC.size() * sizeof(Element)));
  MC_CHECK(mcMemcpy(dA, hA.data(), hA.size() * sizeof(Element), mcMemcpyHostToDevice));
  MC_CHECK(mcMemcpy(dB, hB.data(), hB.size() * sizeof(Element), mcMemcpyHostToDevice));
  MC_CHECK(mcMemset(dC, 0, hC.size() * sizeof(Element)));

  // Grouped-API metadata for a single dense problem.
  mctlass::gemm::GemmCoord hProblem(M, N, K);
  mctlass::gemm::GemmCoord* dProblem = nullptr;
  MC_CHECK(mcMalloc((void**)&dProblem, sizeof(mctlass::gemm::GemmCoord)));
  MC_CHECK(mcMemcpy(dProblem, &hProblem, sizeof(hProblem), mcMemcpyHostToDevice));

  Element** dAptr = nullptr;
  Element** dBptr = nullptr;
  Element** dCptr = nullptr;
  MC_CHECK(mcMalloc((void**)&dAptr, sizeof(Element*)));
  MC_CHECK(mcMalloc((void**)&dBptr, sizeof(Element*)));
  MC_CHECK(mcMalloc((void**)&dCptr, sizeof(Element*)));
  MC_CHECK(mcMemcpy(dAptr, &dA, sizeof(Element*), mcMemcpyHostToDevice));
  MC_CHECK(mcMemcpy(dBptr, &dB, sizeof(Element*), mcMemcpyHostToDevice));
  MC_CHECK(mcMemcpy(dCptr, &dC, sizeof(Element*), mcMemcpyHostToDevice));

  // The specialized group kernel derives strides from the problem size, so
  // these arrays are not read; they are supplied for API completeness.
  using LongIndex = typename mctlass::layout::RowMajor::Stride::LongIndex;
  LongIndex* dLd = nullptr;
  MC_CHECK(mcMalloc((void**)&dLd, 4 * sizeof(LongIndex)));
  LongIndex ld[4] = {(LongIndex)K, (LongIndex)K, (LongIndex)N, (LongIndex)N};
  MC_CHECK(mcMemcpy(dLd, ld, sizeof(ld), mcMemcpyHostToDevice));

  typename Gemm::EpilogueOutputOp::Params epilogue(1.0f, 0.0f);
  typename Gemm::Arguments args(dProblem, /*problem_count=*/1, /*threadblock_count=*/1, epilogue,
                                dAptr, dBptr, dCptr, dCptr, dLd, dLd + 1, dLd + 2, dLd + 3,
                                &hProblem);

  // Workspace. This kernel reports 0 bytes; keep the general path so the
  // example still works if the epilogue or split-K policy changes.
  size_t workspace_bytes = Gemm::get_workspace_size(args);
  void* workspace = nullptr;
  if (workspace_bytes != 0) {
    MC_CHECK(mcMalloc(&workspace, workspace_bytes));
  }
  std::printf("workspace=%zu can_implement=%d\n", workspace_bytes,
              (int)Gemm::can_implement(args));

  Gemm gemm_op;
  mctlass::Status status = gemm_op.initialize(args, workspace, nullptr);
  std::printf("initialize=%d\n", (int)status);
  if (status != mctlass::Status::kSuccess) return 2;
  status = gemm_op.run(nullptr);
  std::printf("run=%d\n", (int)status);
  if (status != mctlass::Status::kSuccess) return 3;
  mcError_t sync = mcDeviceSynchronize();
  std::printf("sync=%d (%s)\n", (int)sync, mcGetErrorString(sync));
  if ((int)sync != 0) return 5;
  MC_CHECK(mcMemcpy(hC.data(), dC, hC.size() * sizeof(Element), mcMemcpyDeviceToHost));

  // CPU reference in float, error statistics in double.
  double max_abs = 0.0, sum_sq = 0.0;
  for (int i = 0; i < M; ++i) {
    for (int j = 0; j < N; ++j) {
      float ref = 0.0f;
      for (int k = 0; k < K; ++k) {
        ref += static_cast<float>(hA[(size_t)i * K + k]) *
               static_cast<float>(hB[(size_t)j * K + k]);
      }
      double diff = std::fabs(static_cast<double>(static_cast<float>(hC[(size_t)i * N + j])) -
                              static_cast<double>(ref));
      max_abs = std::max(max_abs, diff);
      sum_sq += diff * diff;
    }
  }
  double rmse = std::sqrt(sum_sq / (double)((size_t)M * N));
  std::printf("max_abs=%.6g rmse=%.6g C[0]=%.6f C[1,1]=%.6f C[last]=%.6f\n", max_abs, rmse,
              (float)hC[0], (float)hC[(size_t)N + 1], (float)hC[(size_t)M * N - 1]);

  mcFree(dA);
  mcFree(dB);
  mcFree(dC);
  mcFree(dProblem);
  mcFree(dAptr);
  mcFree(dBptr);
  mcFree(dCptr);
  mcFree(dLd);
  if (workspace) mcFree(workspace);

  const double tol = 0.05;  // observed <= 8.1e-05 for both dtypes
  std::printf("result=%s\n", max_abs < tol ? "PASS" : "FAIL");
  return max_abs < tol ? 0 : 4;
}

int main(int argc, char** argv) {
  const char* dtype = argc > 1 ? argv[1] : "fp16";
  int M = argc > 2 ? std::atoi(argv[2]) : 256;
  int N = argc > 3 ? std::atoi(argv[3]) : 256;
  int K = argc > 4 ? std::atoi(argv[4]) : 256;
  if (M <= 0 || N <= 0 || K <= 0) {
    std::fprintf(stderr, "usage: %s [fp16|bf16] [M] [N] [K]\n", argv[0]);
    return 1;
  }
  if (std::strcmp(dtype, "fp16") == 0) return run_dense_gemm<mctlass::half_t>("fp16", M, N, K);
  if (std::strcmp(dtype, "bf16") == 0)
    return run_dense_gemm<mctlass::bfloat16_t>("bf16", M, N, K);
  std::fprintf(stderr, "usage: %s [fp16|bf16] [M] [N] [K]\n", argv[0]);
  return 1;
}
```

## Build and run

Verified with `mxcc 1.0.0 (890c70f3aa)`, MACA 3.8.2.6, KMD 2.15.9, C500
physical GPU 2 (`CUDA_VISIBLE_DEVICES=2`, logical 0, `pciBusID` 0x0e),
2026-12-03:

```bash
cd artifacts/examples/mctlass/dense_gemm_c500_authoring

mxcc -x maca -std=c++17 -O2 -Wno-macro-redefined -ISDK-3.8.2.6/include \
  dense_gemm_c500.cu -o dense_gemm_c500 \
  --maca-path=SDK-3.8.2.6 -lmcruntime

CUDA_VISIBLE_DEVICES=2 ./dense_gemm_c500 fp16 256 256 256
CUDA_VISIBLE_DEVICES=2 ./dense_gemm_c500 bf16 256 256 256
```

`CUDA_VISIBLE_DEVICES=2` selects physical GPU 2 and renumbers it to logical 0.
This example does not call `mcSetDevice`, so `mcGetDevice()` would report 0
while `mcGetDeviceProperties().pciBusID` is `0x0e` (physical 2). Record the
bus id/UUID when physical provenance matters; see `exp-c500-device-selection`.

Observed (exact, FP16):

```text
dtype=fp16 M=256 N=256 K=256 sizeof(Element)=2 sizeof(Gemm)=160
tile=128x128x128 warp=64x64x128 instr=16x16x16 stages=2 alignA=4 alignB=4 threads=256
workspace=0 can_implement=0
initialize=0
run=0
sync=0 (no error)
max_abs=1.52215e-05 rmse=4.73522e-06 C[0]=-0.008202 C[1,1]=0.023209 C[last]=-0.006401
result=PASS
```

BF16 `256x256x256` observed `max_abs=0.000112534 rmse=3.74205e-05`, `result=PASS`.
`160x192x160` FP16 observed `max_abs=1.42232e-05`. Exit codes: 0 pass, 1 MACA
call, 2 initialize, 3 run, 4 numeric, 5 sync, 6 rejected shape. The build emits
warning diagnostics only; `compile.log` is the full stderr.

## Line-level map

Paths are under `SDK-3.8.2.6/include/mctlass` (installed SDK, MCTLASS 2.10.0).

| Symbol | Locator | Role |
|---|---|---|
| `device::MacaGemmGrouped` | `gemm/device/maca_gemm_grouped.h:91-191` | Device wrapper used by the example; `GemmKernel = Base::BaseKernel` at `:137` |
| `MacaGemmGroupedBase::initialize` | `gemm/device/maca_gemm_grouped_base.h:278-325` | Computes `grid_x` from `host_problem_sizes[0][1]` and `grid_y` from `[0][0]` at `:286-287`, then fills `Params` |
| `MacaGemmGroupedBase::run` | `gemm/device/maca_gemm_grouped_base.h:331-360` | Launches `Kernel<BaseKernel>` with `grid(grid_x,grid_y,grid_z)`, block `kThreadCount`, smem 0 |
| `get_workspace_size` | `gemm/device/maca_gemm_grouped_base.h:140` | Returns 0 |
| `MacaDefaultGemmGrouped` | `gemm/kernel/maca_default_gemm_grouped.h:143-209` | Maps the device template to the kernel; wraps at `:205` |
| `DefaultGroupGemm` | `gemm/kernel/maca_default_group_gemm.h:153-191` | Selects `DefaulMacaGroupMma` at `:173`; builds `kernel::MacaGemm` at `:188` (only `Mma`/`Epilogue` are consumed) |
| `DefaulMacaGroupMma` | `gemm/threadblock/maca_default_group_mma.h:122-166` | `DefaultMacaMmaCore` at `:142`; `MacaGroupMmaMultistage` at `:162-164` |
| group MMA specialization | `gemm/threadblock/maca_group_mma_multistage/maca_group_mma_multistage_bf16_and_fp16_tn_128x128x128.h:57-75` | Enable-if: 128x128x128, RowMajor/ColumnMajor, half or bfloat16; `operator()` at `:133` |
| group MMA body constants | same file `:175-202`, `:322-324` | `kStage=4`, `kThreadNum=256`, 64 KiB `__shared__`, `accum[4][4]` INT4, `a`/`b` 64 mtregs each |
| group epilogue specialization | `epilogue/threadblock/maca_group_epilogue_direct_store/maca_group_epilogue_direct_store_fp16_and_bf16_tn_128x128x128.h:32-52` | Same shape/type/layout enable-if; `operator()` at `:97` |
| epilogue source gate | `epilogue/thread/linear_combination.h:246-266` | Reads C only when `is_source_needed()` (beta != 0); `beta=0` makes C/D aliasing safe |
| `MacaGemmGrouped::can_implement` | `gemm/kernel/maca_gemm_grouped.h:300-306` | Unconditional `kSuccess`; validates nothing |
| group kernel body | `gemm/kernel/maca_gemm_grouped.h:317-392` | Picks group index, runs `Mma::operator()`, then the epilogue |

### Mechanism in one pass

`MacaGemmGroupedBase::initialize` turns `host_problem_sizes[0]` into a
`grid_x x grid_y` launch (`N/128`, `M/128`). `run()` launches 256 threads per
CTA with no dynamic shared memory; the static 64 KiB buffer is declared inside
`MacaGroupMmaMultistage::operator()`. Because `problem_count=1`, the
`same_m`/`same_n` path is taken and the problem index is 0. The kernel builds
`tA = (M,K)` with stride `(K,1)` and `tB = (N,K)` with stride `(K,1)`, streams
128x128 K-slices through shared memory with `__builtin_mxc_ldg_b128_bsm` and a
4-deep register pipeline, issues `__builtin_mxc_mma_16x16x16f16` or
`...bf16` (`:149-155`), and stores 4-element vectors with
`LinearCombination<Element,4,float,float>`. `MacaSpecialTag`, the tile, and the
layout are all compile-time; `M`, `N`, `K`, pointer arrays and `same_m/same_n`
are runtime.

## Optimizations in the selected kernel

The example does not tune these knobs; they are hard-coded in
`maca_group_mma_multistage_bf16_and_fp16_tn_128x128x128.h` and its epilogue
sibling. The general treatment (what each knob means on other paths) is in
`technique-mctlass-optimization-map`.

| Optimization | Locator | What it does in this example |
|---|---|---|
| Four 64-lane waves, 2x2 warp grid | `maca_group_mma_multistage_bf16_and_fp16_tn_128x128x128.h:174-182` | 256 threads (`kThreadNum=256`); `kWaveM=2`, `kWaveN=2`; each wave owns a 64x64 C quadrant |
| Fixed 128x128x128 CTA tile, 16x16x16 MMA | same `:174-176`, macro `:143-149` | 4x4 MMA atoms per 64x64 warp tile; `accum[kStage][kStage]` is 16 `INT4` accumulators |
| Four-deep register pipeline with double-buffered shared memory | `:177`, `:202`, `:324` | `kStage=4`; A and B each hold 128x128 elements (32 KiB each, 64 KiB static shared); the template `Stages=2` does not change this |
| 16-byte asynchronous global-to-shared copies | `:152-163`, `:338-350` | `__builtin_mxc_ldg_b128_bsm_predicator` streams the K tile in two per-thread rounds per stage; the K tail is predicated with `MACA_ICMP_SLT` |
| XOR shared-memory swizzle | `:326`, `:358` | `colA_rowB` and `lds_k` XOR lane/row bits so MMA reads spread across LDS banks; no padding array is used |
| MMA / LDG / LDS interleaving | `:139-140`, `:370-383` | the main loop issues the next tile's LDG and LDS while MMA runs; `arrive_gvmcnt`/`arrive_bsmcnt` plus the barrier gate buffer reuse |
| In-bounds tail handling | `:329-332` | row/column indices clamp to `limit-1`; an M tail (for example M=130) stays in bounds |
| Vectorized direct-store epilogue | `maca_group_epilogue_direct_store_fp16_and_bf16_tn_128x128x128.h:97-180` | four-element stores at `colC`; with beta=0 the epilogue never reads C; D receives the result |
| Grid derived from the problem | `maca_gemm_grouped_base.h:286-294` | `grid_x=ceil(N/128)`, `grid_y=ceil(M/128)`, `grid_z=1`; one CTA per output tile, no persistent loop or split-K |

Not used on this path: the template `Stages`, `AlignmentA/B` for load width
(the loads are fixed 16-byte), `ThreadblockSwizzle`, `threadblock_count`,
`lda..ldd`, and the workspace. That is why the declaration says two stages
while the kernel header defines `kStage=4`, and why the example still enforces
`N%4==0` / `K%8==0` by hand.

## Invariants and failure modes

| Condition | What happens |
|---|---|
| Tile != 128x128x128, LayoutA != RowMajor, LayoutB != ColumnMajor, or dtype not half/bfloat16 | No partial specialization matches; the empty primary `MacaMmaMultistage` is selected and the `static_assert(MacaSpecialTag)` fails at compile time |
| `N % 4 != 0` | Epilogue stores 4-element vectors gated only on the first column. Pre-guard: `N=134` gave `max_abs 0.0486` (wrong tail but under a 0.05 threshold); `N=127` produced a GPU memory-violation trap (`sync=700`). `N=132` was accurate |
| `K % 8 != 0` | Mainloop issues 8-element (128-bit) loads and predicates on the vector's first element. Pre-guard: `K=132` gave `max_abs 0.0216`; `K=127` trapped. `K=136` was accurate |
| `M` not a multiple of 128 | Supported; rows are clamped (`M=130` accurate at `1.49e-05`) |
| Nonzero `beta` with `C != D` | Reads C through the epilogue; not tested in this lab |
| Trusting `can_implement() == kSuccess` | It always returns success; alignment, tails and layout are unchecked at runtime |

## Why the dense wrappers are not used

| Candidate | Evidence | Outcome |
|---|---|---|
| `device::Gemm` generic | `gemm/warp/maca_mma_tensor_op.h:247-249` — `MacaMmaTensorOp::operator()` is empty; prior lab `exp-c500-mctlass-base-gemm-mismatch` measured `max_abs 0.0554119` with `C[1,1]` wrong while `can_implement` and launch returned 0 | No-op/partial MMA; not a reference |
| dense `device::MacaGemmUniversal` | `gemm/kernel/maca_gemm_universal.h:74` uses `Epilogue::kMacaEpilogueReduceTag`, `:465` uses host `kAccumVecSize` in `__device__`, `:478` calls a 5-arg epilogue constructor that the dense classic `Epilogue` does not have | Compile error (exit 1); see `probe_dense_universal_compile.log` |
| dense `DefaultMacaGemm` -> `MacaMmaMultistage` | primary `operator()` empty at `gemm/threadblock/maca_mma_multistage.h:120-123`; `MacaSpecialTag=false` at `:79`; no FP16/BF16 partial specialization in `maca_mma_multistage/` | Would be a no-op |
| one-group `device::MacaGemmGrouped` | this page / bundle | Executes and matches the CPU reference |

The SDK's own frontend reaches the same conclusion: for TNT FP16/BF16,
`frontend_op/mctlass_splitk_parallel_gemm.h:331-361` selects
`GEMM_*_TN_128X128X128`, and `:527-661` builds
`GemmGroupConfig<..., 128x128x128, 64x64x128, 16x16x16, Stages=2, align 4/4,
OutputBits=64>`, whose `GemmGroup` is `device::MacaGemmGrouped`
(`frontend_op/gemm_group_config.h:144-169`). The example expands that
configuration explicitly.

## MACA vs public / CUTLASS boundary

- Every class on this path is SDK-only (`MacaGemmGrouped`, `MacaDefaultGemmGrouped`,
  `MacaGroupMmaMultistage`, `MacaGroupGemmEpilogueDirectStore`); the public
  2.20.2 snapshot has no `frontend_op/` and no Maca production stack. Do not
  paste public line ranges into an SDK build; compile against
  `SDK-3.8.2.6/include/mctlass`.
- `arch::Sm80` is a template tag, not a MetaX chip identity; C500 execution is
  evidenced by this lab, C550 is not tested.
- The kernel body emits MACA builtins (`__builtin_mxc_ldg_b128_bsm_predicator`,
  `__builtin_mxc_mma_16x16x16f16/bf16`, `arrive_gvmcnt`/`arrive_bsmcnt`,
  `__builtin_mxc_barrier_inst`), not NVIDIA PTX `cp.async`/`mma.sync`.
- Only the FP16/BF16 TN path is exercised. The INT8 and FP32/TF32 group
  specializations are separate enable-ifs and are not covered here.

## Blocker evidence (dense `MacaGemmUniversal`)

`probe_dense_universal_fail.cu` in the bundle reproduces the failure with the
same explicit template arguments and a launch. Compile command and exact
result:

```text
$ mxcc -x maca -std=c++17 -O0 -ISDK-3.8.2.6/include probe_dense_universal_fail.cu \
    -o probe_dense_universal_fail --maca-path=SDK-3.8.2.6 -lmcruntime
exit: 1 (stdout empty)
SDK-3.8.2.6/include/mctlass/gemm/kernel/maca_gemm_universal.h:74:52:
  error: no member named 'kMacaEpilogueReduceTag' in '...::Epilogue<...>'
SDK-3.8.2.6/include/mctlass/gemm/kernel/maca_gemm_universal.h:465:28:
  error: reference to __host__ variable 'kAccumVecSize' in __device__ function
SDK-3.8.2.6/include/mctlass/gemm/kernel/maca_gemm_universal.h:478:18:
  error: no matching constructor for initialization of 'Epilogue'
```

This is a blocker, not a pass: the dense universal wrapper cannot be used with
the SDK's dense default configuration. The one-group grouped kernel above is
the closest complete, executing source skeleton for a dense FP16/BF16 GEMM.

## Evidence locators

- Primary artifact: `artifacts/examples/mctlass/dense_gemm_c500_authoring/`
  (`dense_gemm_c500.cu`, `README.md`, `results.txt`, `compile.log`,
  `probe_dense_universal_fail.cu`, `probe_dense_universal_compile.log`,
  `PROVENANCE.yaml`).
- Prior negative lab: `sources/experiments/exp-c500-mctlass-base-gemm-mismatch.md`
  (`max_abs 0.0554119`, `C[1,1] diff -0.019606`, `can_implement=0`, launch=0).
- SDK source of truth: `sources/sdk/3.8.2.6/header-manifest.sha256`,
  `SDK-3.8.2.6/include/mctlass/version.h` (2.10.0).
- Frontend selection: `doc-mcoplib-gemm-tn-configure` and
  `SDK-3.8.2.6/include/mctlass/frontend_op/mctlass_splitk_parallel_gemm.h:331-361,527-661`.
- Environment: MACA 3.8.2.6, KMD 2.15.9, mxcc 1.0.0 (890c70f3aa), C500 physical
  GPU 2 (`CUDA_VISIBLE_DEVICES=2`, logical 0, `pciBusID` 0x0e),
  2026-12-03.

## Verbatim anchor

The empty primary that makes the dense path a no-op
(`SDK-3.8.2.6/include/mctlass/gemm/threadblock/maca_mma_multistage.h:119-123`):

```cpp
  MCTLASS_DEVICE
  void operator()(const void *Aptr, const void *Bptr,
                  int M, int N, int K, INT4 output_[4], void *smem_data_ = nullptr,
                  int tid = threadIdx.x, int bidx = blockIdx.y,
                  int bidy = blockIdx.x, int bidz = blockIdx.z){}
```

## Related reading

- Authoring guide / reading map:
  [mcTlass operator authoring guide](mctlass-authoring-guide.md)
  (layer stack, template parameters to record, public-vs-SDK rules).
- API pages: [`api-mctlass-device-gemm`](mctlass-device-gemm.md),
  [`api-mctlass-threadblock-mma`](mctlass-threadblock-mma.md),
  [`api-mctlass-epilogue`](mctlass-epilogue.md),
  [`api-mctlass-gemm-kernel-catalog`](mctlass-gemm-kernel-catalog.md).
- Language model: [`lang-mctlass`](../../shared/guides/mctlass.md).
- Consumer configuration: `doc-mcoplib-gemm-tn-configure`
  (`mcoplib/op/sglang/include/gemm_tn_configure.h`, INT8 masked-grouped, not
  this dense FP16/BF16 path).

## 相关卡与参考

- [lang-mctlass](../../shared/guides/mctlass.md)
- [api-mctlass-authoring-guide](mctlass-authoring-guide.md)
- [kernel-grouped-gemm](../../shared/operators/grouped-gemm.md)
- [technique-shared-memory-tiling](../../shared/optimizations/shared-memory-tiling.md)
- [technique-mctlass-optimization-map](../../shared/optimizations/mctlass-optimization-map.md)
- 旧 Wiki 固定来源：`wiki/api/mctlass-example-dense-gemm.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：mctlass, mctlass-base, device-gemm, grouped-gemm, template-programming, api-contract, compile-artifact。

</details>

## 相关阅读与回链

- [mcTlass 接口选取、构建版本与特化核验](../guides/interface-selection-build.md)
- [mcTlass 返回成功却输出没变与精度检查](../guides/success-but-wrong-output.md)
- Authoring guide / reading map：[mcTlass operator authoring guide](mctlass-authoring-guide.md)
- API pages：[mcTlass device GEMM](mctlass-device-gemm.md)、[mcTlass threadblock MMA mainloop](mctlass-threadblock-mma.md)、[mcTlass epilogue](mctlass-epilogue.md)、[mcTlass GEMM kernel-class catalog](mctlass-gemm-kernel-catalog.md)
- Language model：[lang-mctlass](../../shared/guides/mctlass.md)
- 共享示例与优化：[dense GEMM template](../../shared/examples/operator-template-mctlass-dense-gemm.md)、[mcTlass optimization map](../../shared/optimizations/mctlass-optimization-map.md)、[Grouped GEMM 算子契约](../../shared/operators/grouped-gemm.md)
- 旧 Wiki 固定来源：`wiki/api/mctlass-example-dense-gemm.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（快照 `kernel-kernelwiki-738a1268`）。
