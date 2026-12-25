---
type: Guide
title: mcTlass 接口选取、构建版本与特化核验
description: 按调用层与数据类型选取可用的 mcTlass 路径；区分公开 2.20.2 与 SDK 3.8.2.6/MCTLASS 2.10.0，给出头文件手算、构建命令、特化定位与错误分支。
tags:
- task.design
- task.implementation
- task.lookup
- task.validation
- topic.operators
- topic.compilation
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: wiki-authoring
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-authoring-guide.md#L1-L848
  locator: wiki/api/mctlass-authoring-guide.md
  role: reference
- key: wiki-dense-example
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-example-dense-gemm.md#L1-L464
  locator: wiki/api/mctlass-example-dense-gemm.md
  role: example
- key: wiki-device-gemm
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-device-gemm.md#L1-L1779
  locator: wiki/api/mctlass-device-gemm.md
  role: reference
- key: sdk-env
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md
  role: constraint
- key: sdk-manifest
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/header-manifest.sha256#L1-L653
  locator: sources/sdk/3.8.2.6/header-manifest.sha256
  role: header
- key: public-readme
  snapshot: kernel-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/README_MX.md#L1-L42
  locator: README_MX.md
  role: reference
- key: wiki-mctlass-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mctlass/README_MX.md#L1-L101
  locator: sources/repos/mctlass/README_MX.md
  role: reference
- key: wiki-languages
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/languages/mctlass.md#L1-L568
  locator: wiki/languages/mctlass.md
  role: reference
- key: public-matrix
  snapshot: kernel-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/matrix.h#L7828-L7848
  locator: include/mctlass/matrix.h#L7150, L7828, L7848, L14008, L14028
  role: implementation
- key: public-gemm-interface
  snapshot: kernel-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/gemm.h#L169-L233
  locator: include/mctlass/gemm/device/gemm.h:169-233,571-632
  role: implementation
- key: public-default-gemm-config
  snapshot: kernel-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/default_gemm_configuration.h#L160-L184
  locator: include/mctlass/gemm/device/default_gemm_configuration.h:55-63,160-184,459-482
  role: implementation
- key: public-default-gemm
  snapshot: kernel-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/kernel/default_gemm.h#L188-L224
  locator: include/mctlass/gemm/kernel/default_gemm.h:188-224
  role: implementation
- key: dense-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/examples/mctlass/dense_gemm_c500_authoring/README.md#L1-L277
  locator: artifacts/examples/mctlass/dense_gemm_c500_authoring/README.md
  role: evidence
- key: dense-results
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/examples/mctlass/dense_gemm_c500_authoring/results.txt#L1-L135
  locator: artifacts/examples/mctlass/dense_gemm_c500_authoring/results.txt
  role: evidence
- key: mismatch-experiment
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-mctlass-base-gemm-mismatch.md#L1-L56
  locator: sources/experiments/exp-c500-mctlass-base-gemm-mismatch.md
  role: evidence
- key: mismatch-artifact
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/examples/mctlass/base_gemm_mismatch/results.txt#L1-L15
  locator: artifacts/examples/mctlass/base_gemm_mismatch/results.txt
  role: evidence
aliases:
- mctlass-interface-selection
- mctlass-build-version
- mctlass-specialization-check
- mcTlass 接口选择
- mcTlass 构建版本
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
constraints:
- Public 2.20.2 (3d125cdd, 396 headers; branch label is not an SDK version) is a lineage snapshot, not the installed SDK 3.8.2.6 (MCTLASS 2.10.0; 652 mctlass + 1 mctlassEx = 653 headers in the recorded manifest); never mix include roots or reuse line numbers across trees.
- 'Recorded for installed SDK 3.8.2.6: the three working authoring routes are mctlassEx Python for shipped ops, MacaGemmUniversalAdapter for dense INT8/W8A16/W4A16, and device::MacaGemmGrouped (problem_count=1) for dense FP16/BF16 TN. On the same SDK, generic device::Gemm (via MacaDefaultMmaTensorOp) is recorded with an empty MacaMmaTensorOp::operator(), and dense MacaGemmUniversal fails to compile against the default classic epilogue (3 errors). These findings are bounded to the recorded SDK/config: public 2.20.2 has no MacaMmaTensorOp and its DefaultMmaTensorOp is live; other SDK builds or specializations require checking the actual headers.'
- BF16/FP16 dense through MacaGemmGrouped<128x128x128,64x64x128,16x16x16> requires A RowMajor, B ColumnMajor, C RowMajor, same half/bfloat16 type and N%4==0, K%8==0.
- Status::kSuccess and compile success are not correctness evidence; confirm the selected specialization and compare against a reference.
claims:
- id: interface-routing
  kind: doc
  section: 先选接口：按调用层与数据类型分流
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - wiki-authoring
  - wiki-dense-example
  - wiki-device-gemm
  locator: wiki/api/mctlass-authoring-guide.md#L49-L92,L631-L639; wiki/api/mctlass-example-dense-gemm.md#L49-L104
  note: 旧 Wiki 针对安装 SDK 3.8.2.6 记录三类可行路径（mctlassEx Python、MacaGemmUniversalAdapter dense INT8/W8A16/W4A16、单 problem MacaGemmGrouped dense BF16/FP16）。同页记录 SDK 经 MacaDefaultMmaTensorOp 的 generic device::Gemm 落到空 MacaMmaTensorOp::operator()，并注明 public 2.20.2 无 MacaMmaTensorOp、其 DefaultMmaTensorOp 活跃；dense MacaGemmUniversal 编译失败 3 处限定于该 SDK 默认 classic epilogue 探针。这些是固定旧 Wiki 记录，不构成对其他 SDK、其他配置或公开树的编译/运行结论。
- id: version-accounting
  kind: doc
  section: 版本与头文件：两个产物与可手算的账
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - sdk-env
  - sdk-manifest
  - public-readme
  - wiki-mctlass-readme
  - wiki-languages
  locator: sources/repos/mctlass/README_MX.md#L55-L65; wiki/languages/mctlass.md#L113-L135; sources/sdk/3.8.2.6/environment.md
  note: 旧 Wiki 固定 README 镜像与语言页记录的可手算账目：公开 2.20.2 的 396 个 headers = 348 字节一致 + 48 不同（1 空白、47 实质），0 缺失；SDK 3.8.2.6 共 653 个 = 652 mctlass + 1 mctlassEx，其中 652 mctlass = 396 公共路径 + 256 SDK 专有；SDK version.h 报告 2.10.0，公开分支名 2.20.2 不是 SDK 版本。这是旧 Wiki 对固定 pin 的统计记录，不是新扫描结果。
- id: public-interface-definition
  kind: code
  section: 公开 2.20.2 头文件：平台无关选型与接口定义
  scope:
    platforms: any
    commit: 3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d
  evidence:
  - public-gemm-interface
  - public-default-gemm-config
  - public-default-gemm
  locator: include/mctlass/gemm/device/gemm.h#L169-L233,L571-L632; include/mctlass/gemm/device/default_gemm_configuration.h#L55-L63,L160-L184,L459-L482; include/mctlass/gemm/kernel/default_gemm.h#L188-L224
  note: public mcTlass 2.20.2（3d125cdd）头文件定义 device::Gemm 模板接口：tile/warp/instruction/epilogue/stages/alignment/operator 默认值由 DefaultGemmConfiguration 编译期 trait 给出；kernel::DefaultGemm 的 OpClassTensorOp+Sm80 特化按类型/布局/对齐选择 threadblock Mma 与 epilogue，并静态要求 kernel LayoutC 为 RowMajor 或 AffineRankN<2>；device::Gemm 的 LayoutC=ColumnMajor 部分特化交换 A/B 并委托 RowMajor underlying kernel。该 claim 仅定义接口/编译期选型规则，与平台运行时无关，可跨 C500/C550 检索；不是实测结论，不外推到 SDK 3.8.2.6/MCTLASS 2.10.0、其他 commit 或硬件行为。
- id: build-and-locate
  kind: code
  section: 构建命令与特化定位
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - wiki-authoring
  - dense-readme
  - dense-results
  locator: artifacts/examples/mctlass/dense_gemm_c500_authoring/results.txt#L11-L20; wiki/api/mctlass-authoring-guide.md#L454-L551,L631-L647
  note: 历史 C500 artifact（2026-12-03，MACA 3.8.2.6/MCTLASS 2.10.0）记录 mxcc -x maca -std=c++17 -O2 -Wno-macro-redefined -I/opt/maca/include ... --maca-path=/opt/maca -lmcruntime 构建成功；旧 Wiki authoring guide 记录 Base 仅 header-only 无 -lmctlass、Ex 前端才需 -lmctlassEx；定位特化可用 static_assert(MacaSpecialTag)（grouped 且已知为 true 的特化）、dense kSmemSize>0、nm -C 与 D 哨兵检查。
- id: negative-paths
  kind: doc
  section: 失败分支与反例
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - wiki-device-gemm
  - wiki-authoring
  - mismatch-experiment
  - mismatch-artifact
  - wiki-dense-example
  - dense-results
  locator: sources/experiments/exp-c500-mctlass-base-gemm-mismatch.md#L35-L51; artifacts/examples/mctlass/base_gemm_mismatch/results.txt#L1-L15; wiki/api/mctlass-authoring-guide.md#L88,L631-L639
  note: 旧 Wiki 记录的安装 SDK 3.8.2.6 上，generic device::Gemm<half,...Sm80,128x128x32,64x64x32,16x8x16> C500 negative lab：can_implement=0、launch=0，但 C[0,0] diff=1e-06、C[1,1] diff=-0.019606，max_abs=0.0554119/rmse=0.0173312/max_rel=156.508，且该环境 -O2/-O3 构造段错误、-O0 才过。旧 Wiki 头审计记录 SDK 经 MacaDefaultMmaTensorOp 落到空 MacaMmaTensorOp::operator()，同时注明 public 2.20.2 无 MacaMmaTensorOp、DefaultMmaTensorOp 活跃。dense MacaGemmUniversal 在默认 classic epilogue 探针编译失败 3 处；单 group MacaGemmGrouped 的 128x128x128 特化要求 N%4==0 与 K%8==0，无 guard 时 N=134/K=132 尾块数值错、K=127 触发 memory violation。以上现象仅对应记录中的 SDK/配置。
- id: public-vs-sdk-boundary
  kind: doc
  section: 适用范围
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - public-readme
  - wiki-mctlass-readme
  - wiki-languages
  - public-matrix
  - sdk-env
  - wiki-authoring
  locator: README_MX.md#L16-L27; wiki/languages/mctlass.md#L113-L155,L190-L196; include/mctlass/matrix.h
  note: 公开 3d125cdd 无 frontend_op/mctlassEx/SDK-only Maca 文件（旧 Wiki 记录）；公开 matrix.h 在 :7828,:7848,:14008,:14028 调用 set_slice3x3 而只声明 set_slice_3x3（如 :7150），旧 Wiki 空 TU 首包含探针记录 4 个 no member named set_slice3x3 错误，公开树不能作为 SDK 目标路径的编译 include 根。SDK 专有 headers 未随仓分发，行级 SDK 结论来自 manifest/旧 Wiki 记录。
---
# mcTlass 接口选取、构建版本与特化核验

本页面向已确定要用 mcTlass GEMM、但还不确定该走哪条入口，以及如何确认“真的编到了可用特化”的读者。接口参数表留给既有 API 卡；这里只讲选取顺序、版本核对和可手算反例。

## 先选接口：按调用层与数据类型分流

| 场景 | 可用入口 | 先确认什么 |
|---|---|---|
| Python 调用，契约已是现成算子 | `mctlassEx`（如 `ScaledGEMM`、`ContinuousGroupedGEMM`、`FusedMoeGEMM`、`MaskedGroupedGEMM`、`HcPrenormGEMM`） | dtype/layout/shape 是否命中包装器分支；不支持组合可能返回 `None` 或抛错而不是启动 |
| C++ dense INT8 / W8A16 / W4A16 | `MacaGemmUniversal`（类型载体）+ adapter swap + `device::MacaGemmUniversalAdapter` | 是否命中 20 个 dense `maca_mma_multistage_*` 特化之一；`K` 对齐 |
| C++ dense BF16 / FP16 | `device::MacaGemmGrouped` 且 `problem_count=1`（单组 dense） | 只能是 `128x128x128` CTA / `64x64x128` warp / `16x16x16` instruction、TN 布局、同 dtype 的 `MacaGroupMmaMultistage` 特化 |
| C++ 真正的多组 / contiguous grouped | `device::MacaGemmGrouped` / `frontend_op` 配置；MCTlassEx `mctlassContiguousGroupedGemm` | 元数据约定见 [grouped 元数据卡](grouped-metadata.md) |
| MoE top-k 路由 | `mctlassMoeGemm` / `FusedMoeGEMM` | 走 `expert_ids`/`num_tokens_post_padded`，不是 `seg_indptr` |
| 安装 SDK 3.8.2.6 generic FP16/BF16 旧记录 | 不建议沿用 generic `device::Gemm` / `DefaultGemm` 的 `MacaMmaTensorOp` 路径 | 旧 Wiki 头审计记录 SDK 经 `MacaDefaultMmaTensorOp` 落到空 `MacaMmaTensorOp::operator()`；同时注明 public 2.20.2 无 `MacaMmaTensorOp`、其 `DefaultMmaTensorOp` 活跃，需按实际所在树和特化核对 |

先做一个可手算的布局检查，避免“数值看起来合理但全错”：

```text
A = [[1, 2], [3, 4]]                  # (M=2, K=2) row-major
B_store = [[5, 6], [7, 8]]            # (N=2, K=2) row-major
LayoutB = ColumnMajor 表示逻辑 B[k,n] = B_store[n,k]:
B_logical = [[5, 7],
             [6, 8]]
C = A @ B_logical = [[1*5+2*6, 1*7+2*8],
                     [3*5+4*6, 3*7+4*8]]
  = [[17, 23], [39, 53]]

若把 B_store 当成逻辑 (K,N) row-major，会期望 [[19,22],[43,50]]；
两者量级相近但每个元素都不同，正是 B 布局声明错位的典型后果。
```

## 版本与头文件：两个产物与可手算的账

| 产物 | 身份 | 用途 |
|---|---|---|
| 公开 `MetaX-MACA/mcTlass` 分支 2.20.2（`3d125cdd`） | 396 个 headers；无 `version.h`、无 `frontend_op/`、无构建系统；`README_MX.md` 写 “MCTLASS 2.10” | 结构/历史/行号阅读；不是 SDK，也不是更新版 SDK |
| 已安装 MACA SDK 3.8.2.6 | `include/mctlass` 652 个 + `include/mctlassEx` 1 个 = 653 个 headers；`version.h` 记录 MCTLASS 2.10.0 | 编译时真源（本仓仅有 header manifest，无专有 headers） |
| 消费者 vendored `mctlass/` | 各消费者自带派生副本（FlashMLA/flashattn/McFlashInfer） | 独立产物类；不可与公开/SDK 混用 include 根 |

可手算的对账（旧 Wiki 固定 README 镜像/语言页的 2026-12 记录）：

```text
公开 396 = 348（与 SDK 字节一致） + 48（1 个仅空白 + 47 个实质差异），0 个缺失
SDK mctlass 652 = 396（公共相对路径） + 256（SDK 专有）
SDK 总计 653 = 652（mctlass） + 1（mctlassEx）
```

推论：
- `mxcc -I$MACA_PATH/include` 会把 `<mctlass/...>` 解析到 SDK 3.8.2.6；即使源码树检出了分支 `2.20.2`，`version.h` 仍回答 2.10.0（旧 Wiki 语言页记录）。
- 公开树 `matrix.h` 在 `:7828,:7848,:14008,:14028` 调用 `set_slice3x3`，只声明 `set_slice_3x3`（如 `:7150`）；旧 Wiki 的 host 探针记录空 TU 首包含报 4 个 `no member named 'set_slice3x3'` 错误。公开树只适合读 348 个一致头与结构，不要粘进 SDK 构建。
- 混用 include 根会让 SDK 专有头从一处解析、其公共 include 又从另一处解析，无厂商支持。详见 [mcTlass C++ 模板模型指南](../../shared/guides/mctlass.md) 与 [mcTlass authoring guide](../apis/mctlass-authoring-guide.md)。

## 公开 2.20.2 头文件：平台无关选型与接口定义

以下依据 public mcTlass 分支 2.20.2（commit `3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d`）的公开头文件；它定义编译期 C++ 接口与选型规则，不是 C500/C550 实测结果，也不外推到 SDK 3.8.2.6/MCTLASS 2.10.0。

- `device::Gemm` 的模板接口在 `include/mctlass/gemm/device/gemm.h:169-233`：`ElementA/LayoutA/ElementB/LayoutB/ElementC/LayoutC` 为必需参数，`ElementAccumulator`、`OperatorClass`、`ArchTag` 以及 `ThreadblockShape/WarpShape/InstructionShape/EpilogueOutputOp/Stages/AlignmentA/AlignmentB/Operator` 的默认值来自 `DefaultGemmConfiguration<OperatorClass, ArchTag, ElementA, ElementB, ElementC, ElementAccumulator>`。`LayoutC=ColumnMajor` 的部分特化（`:571-632`）交换 A/B 并切换到 `layout::RowMajor` 的 `UnderlyingOperator`。
- `DefaultGemmConfiguration` 是编译期 trait：`gemm/device/default_gemm_configuration.h:160-184` 的 `OpClassTensorOp,Sm70` 配置给出 `128x256x32` CTA、`64x64x32` warp、`8x8x4` instruction、2 stages；`:459-482` 的 `OpClassTensorOp,Sm80` 配置给出 `128x256x64`、`64x64x64`、`16x8x16`、3 stages，并按元素类型选择 `OpMultiplyAddSaturate` 或 `OpMultiplyAdd`。这里的 `ArchTag` 是模板标签，不是运行时芯片检测。
- `gemm/kernel/default_gemm.h:188-224` 的 `OpClassTensorOp,Sm80` 特化把配置转发给 `threadblock::DefaultMma` 与 epilogue，并用 `static_assert` 要求 kernel `LayoutC` 为 `RowMajor` 或 `AffineRankN<2>`。因此“选哪个 kernel/布局”在公开头文件中是模板参数与特化匹配问题，不是平台分支或硬件探测。

## 构建命令与特化定位

历史 C500 artifact（2026-12-03，C500 physical GPU 2，MACA 3.8.2.6，MCTLASS 2.10.0，mxcc 1.0.0）记录的构建命令：

```bash
mxcc -x maca -std=c++17 -O2 -Wno-macro-redefined -I/opt/maca/include \
  dense_gemm_c500.cu -o dense_gemm_c500 \
  --maca-path=/opt/maca -lmcruntime
```

- Base mcTlass 是纯 header-only，无 `-lmctlass`；只有 mctlassEx C++ 前端需要 `#include <mctlass_ex.h>` 并链接 `-lmctlassEx`。
- `-std=c++17` 是 Ex 前端与 `if constexpr` 所需；`-Wno-macro-redefined` 只压掉 umbrella 头的宏重定义告警，不加也能编过。
- 旧 Wiki authoring guide 另记 `--offload-arch=xcore1000` 作为文档配方（该页未实际执行）；上面是 artifact 中真实执行的命令，两者不要混成一条“已验证命令”。

确认“编到了哪个特化”按编译期、链接期、运行期三层：

1. **编译期断言**：grouped BF16/FP16 示例使用 `static_assert(Gemm::GemmKernel::Mma::MacaSpecialTag, ...)`；primary 把 `MacaSpecialTag` 硬编码为 `false`，可挡住退回空模板。注意并非所有 grouped 特化都置 `true`（如 fp32 特化硬编码 false），只对已知为 true 的形状可用；dense 路径用 `static_assert(Mma::kSmemSize > 0)`（20 个 dense 特化覆盖非零，grouped 无类级 `kSmemSize`，该探针不适用于 grouped）。
2. **符号检查**：`nm -C ./my_gemm | grep 'MacaMmaMultistage<'` 查自己二进制实例化；`nm -C --defined-only /opt/maca/lib/libmctlassEx.so | grep 'gemm::kernel::MacaGemmUniversal<'` 查库内符号。旧 Wiki 记录 `.so` 的参数表与安装 headers 不同，不能把 `nm` 输出当成可编译源码真值。
3. **运行期哨兵**：D/C 预填哨兵，比较参考结果；grouped 的 `update()` 是返回 `kSuccess` 的空操作，不能靠它刷新状态。完整检查见 [成功却输出没变与精度检查](success-but-wrong-output.md)。

## 失败分支与反例

| 选择 | 实际后果 | 固定证据 |
|---|---|---|
| `device::Gemm`（旧 Wiki 记录：SDK 3.8.2.6，half，`Sm80,128x128x32,64x64x32,16x8x16`，C500） | 该配置编译、`can_implement=0`、launch=0，但输出不完整：C[0,0] 匹配而 C[1,1] 错；该环境 `-O2/-O3` 构造函数段错误，需 `-O0` | 旧实验 `max_abs=0.0554119`、`rmse=0.0173312`、`max_rel=156.508`、`C[1,1] diff=-0.019606`；旧 Wiki 注明根因未反汇编证明，且 public 2.20.2 无 `MacaMmaTensorOp`，不可外推其他配置/树 |
| dense `device::MacaGemmUniversal`（旧 Wiki 默认 classic epilogue 探针） | 直接实例化编译失败 3 处（`kMacaEpilogueReduceTag`、`kAccumVecSize`、Epilogue 构造） | 固定 artifact `probe_dense_universal_fail.cu` / `results.txt`（仅该探针配置） |
| dense `DefaultMacaGemm` → `MacaMmaMultistage`（FP16/BF16，旧 Wiki 记录） | 该 SDK 目录没有 FP16/BF16 特化，按记录会选中空 primary（`operator()` 为空） | 旧 Wiki 头文件审计记录 |
| 单 group `MacaGemmGrouped`，N%4!=0 或 K%8!=0 | guard 前 N=134 `max_abs=0.0485994`、K=132 `max_abs=0.0216098` 仍 exit 0 PASS（尾列/尾块错）；K=127 触发 GPU memory violation `sync=700` | artifact `results.txt` 的 pre-guard 观测；示例以 exit 6 拒绝 |
| 用公开 2.20.2 作为 include 根 | 缺 `frontend_op/`、Maca 特化；公开 `matrix.h` 的 `set_slice3x3` 调用与声明不一致，旧 Wiki host 探针记录首包含解析失败；不能作为 SDK 目标路径 include 根 | 公开 README、公开 `matrix.h` 与旧 Wiki 语言页记录 |

## 适用范围

- 覆盖范围：固定旧 Wiki 记录（2026-11-30/12-03）对 SDK 3.8.2.6 / MCTLASS 2.10.0 的头文件、构建与实验记录，以及 public mcTlass 分支 2.20.2（`3d125cdd`）公开头文件的接口定义与手算账目；SDK 专有 headers 与 `libmctlassEx.so` 未随仓分发，行级 SDK 结论来自旧 Wiki 与 header manifest。
- 不在覆盖内：C550/C600 运行验证、性能/吞吐数据、其他 SDK 版本或特化、公开树 48 个差异头的逐项复核、历史 C500 artifact 的重新编译与运行；这些不作已实测结论。
- 公开树只用于版本谱系、公开接口定义与结构参考，不能作为 SDK 构建 include 根。`device::Gemm` 负向实验的根因未用反汇编证明，其现象与旧 Wiki 审计限定于所记 SDK/配置，不外推到 public 2.20.2 或其他 SDK/特化。`libmctlassEx.so` 符号参数表与安装 headers 的差异未做 revision 级核对，`nm` 输出不能当作可编译源码真值。
- 相关卡：[mcTlass dense GEMM example](../apis/mctlass-example-dense-gemm.md)、[mcTlass device GEMM](../apis/mctlass-device-gemm.md)、[mcTlass C++ 模板模型指南](../../shared/guides/mctlass.md)、[mcTlass 优化意图映射](../../shared/optimizations/mctlass-optimization-map.md)、[成功却输出没变与精度检查](success-but-wrong-output.md)、[grouped GEMM 元数据](grouped-metadata.md)。
