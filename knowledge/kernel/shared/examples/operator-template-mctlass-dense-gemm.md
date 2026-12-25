---
type: Example
title: mcTlass 稠密 GEMM 算子模板（C500，FP16/BF16）
description: 通过 MacaGemmGrouped（problem_count=1）的 SDK 专有路径在 C500 上运行稠密 FP16/BF16 GEMM 的模板；记录 shape 守卫、构建/测试/计时与失败路径。
tags:
- task.implementation
- task.validation
- topic.operators
- topic.performance
- topic.tooling
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/templates/operator-template-mctlass-dense-gemm.md
  locator: wiki/templates/operator-template-mctlass-dense-gemm.md
- key: template-readme
  role: primary
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/mctlass-dense-gemm/README.md#L1-L175
  locator: artifacts/templates/mctlass-dense-gemm/README.md#L1-L175
- key: template-results
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/mctlass-dense-gemm/results.txt#L1-L137
  locator: artifacts/templates/mctlass-dense-gemm/results.txt#L1-L137
- key: template-provenance
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/mctlass-dense-gemm/PROVENANCE.yaml#L1-L52
  locator: artifacts/templates/mctlass-dense-gemm/PROVENANCE.yaml#L1-L52
- key: wiki-dense-example
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-example-dense-gemm.md
  locator: wiki/api/mctlass-example-dense-gemm.md
- key: sdk-env
  role: constraint
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md#L1-L80
- key: public-mctlass-lineage
  role: reference
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/gemm_grouped.h#L50-L61
  locator: include/mctlass/gemm/device/gemm_grouped.h#L50-L61
- key: repo-mctlass-readme-mx
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mctlass/README_MX.md#L1-L101
  locator: sources/repos/mctlass/README_MX.md#L1-L101
aliases:
- template-mctlass-dense-gemm
- mctlass-dense-gemm
- dense-gemm-template
- maca
- mctlass
- mctlass-base
- gemm
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
source_paths:
- include/mctlass/gemm/device/gemm_grouped.h
claims:
- id: dense-gemm-sdk-path
  kind: doc
  section: 适用条件与 SDK 路径
  scope:
    platforms:
    - c500
  evidence:
  - template-readme
  - template-results
  - sdk-env
  - repo-mctlass-readme-mx
  - public-mctlass-lineage
  locator: artifacts/templates/mctlass-dense-gemm/README.md#L1-L140; sources/sdk/3.8.2.6/environment.md#L1-L80
  note: 模板仅使用已安装 SDK 3.8.2.6 的 MCTLASS 2.10.0 头文件，经 MacaGemmGrouped(problem_count=1) 选中 128x128x128/64x64x128/16x16x16 FP16/BF16 特化；公开 mcTlass 3d125cdd 仅是谱系参考，不能替代 SDK 头。
- id: dense-gemm-validation
  kind: doc
  section: C500 验证记录
  scope:
    platforms:
    - c500
  evidence:
  - template-results
  - template-readme
  - template-provenance
  locator: artifacts/templates/mctlass-dense-gemm/results.txt#L1-L137
  note: 2026-12-04 C500 单机记录：build exit 0（仅 warning）、8/8 测试通过（FP16/BF16 128/160/256 立方形状；N=134 与 K=132 以 exit 6 拒绝）、4096^3 计时 FP16 0.8428 ms / BF16 1.6408 ms，均绑定该模板与工具链。
- id: dense-gemm-guard-limits
  kind: code
  section: 限制与反例
  scope:
    platforms:
    - c500
  evidence:
  - template-readme
  - template-results
  - public-mctlass-lineage
  locator: artifacts/templates/mctlass-dense-gemm/README.md#L120-L175
  note: can_implement() 恒返回 kSuccess 不是合法性检查；调用方需守 N%4==0 与 K%8==0；仅 alpha=1/beta=0 单问题 FP16/BF16，不支持多组调度/偏置/激活/split-K/其他布局。
gaps: []
---
# mcTlass 稠密 GEMM 算子模板（C500，FP16/BF16）

> **结论。** 本模板在 MetaX C500 上用已安装 SDK 3.8.2.6（MCTLASS 2.10.0）编译并运行稠密 FP16/BF16 GEMM，与 CPU 参考比较通过。实现路径是 `mctlass::gemm::device::MacaGemmGrouped` 且 `problem_count = 1`，从而选中 `MacaGroupMmaMultistage<128x128x128, 64x64x128, RowMajor, ColumnMajor, half|bf16>` 特化。2026-12-04 物理 GPU 5 上 8/8 测试通过；该 SDK 中稠密 `device::Gemm` 与 `device::MacaGemmUniversal` 路径不可用/不产生正确结果，所以用单组 grouped 路线。

## 适用条件与 SDK 路径

**适用：** C500 + 已安装 SDK，FP16 或 BF16，`alpha=1`、`beta=0`，A 行优先 `(M,K)`，B 以 `(N,K)` 行优先存储（逻辑列优先），C 行优先；`problem_count=1`。模板同时提供 host launcher、设备元数据、workspace 查询与事件计时骨架，适合作为相近问题的起点。

**不适用：** CUDA/CUTLASS 骨架（该路径上的类均为 SDK 专有，kernel 发出 MACA 内建而非 NVIDIA PTX）；多 group 调度、bias/activation epilogue、split-K、INT8、FP32 输入或其他布局，除非另行核对 MCTLASS 2.10.0 特化。

**版本边界：** 公开 `MetaX-MACA/mcTlass@3d125cdd` 的 396 个头文件是 2.20.2 分支谱系，例如 `include/mctlass/gemm/device/gemm_grouped.h:50-61` 的 `GemmGrouped`；但本模板编译用的是 `/opt/maca/include/mctlass`（653 个 mctlass/mctlassEx 头，见 KernelWiki `sources/sdk/3.8.2.6/environment.md`）。两者是不同的产物，不能混用 include 根或行号。模板落地映射到 `gemm/device/maca_gemm_grouped.h`、`gemm/kernel/maca_default_gemm_grouped.h` 等 SDK-only 路径。

## 文件与构建

| 文件 | 作用 |
|---|---|
| `src/dense_gemm.cu` | kernel 实例化、host launcher、shape 守卫、CPU 参考、`bench_iters` 计时 |
| `build.sh` | 精确 `mxcc` 命令，输出 `build/dense_gemm` |
| `tests/test_dense_gemm.py` | 6 个正例（要求 `result=PASS`）与 2 个被拒尾形（要求 `N%4`/`K%8` 错误） |
| `bench/bench_dense_gemm.py` | FP16/BF16 `4096^3`，100 次迭代 |
| `README.md` / `results.txt` / `compile.log` / `PROVENANCE.yaml` | 说明、原始日志、编译告警与逐文件 SHA256 |

```bash
cd artifacts/templates/mctlass-dense-gemm
./build.sh
./tests/test_dense_gemm.py
./bench/bench_dense_gemm.py --json bench_out/dense_gemm_bench.json
```

`build.sh` 的命令为 `mxcc -x maca -std=c++17 -O2 -Wno-macro-redefined -I/opt/maca/include src/dense_gemm.cu -o build/dense_gemm --maca-path=/opt/maca -lmcruntime`。二进制退出码：0 通过，1 MACA 调用或 CLI 错误，2 初始化，3 运行，4 数值不匹配，5 同步，6 被拒形状。

## 适配接缝

- **dtype：** `run_dense_gemm<mctlass::half_t>` / `<mctlass::bfloat16_t>`；本模板 A/B/C 同 dtype。设备 API 另有 `ElementC` 参数，但改输出精度需重新核对输出契约与 epilogue 特化。
- **tile/warp/指令：** `DenseGemm` 别名固定为 128x128x128 CTA、64x64x128 warp、16x16x16 MMA；在 MCTLASS 2.10.0 中是唯一可用的稠密 FP16/BF16 特化，改 tile 会落到空的 primary template 并触发 `assert_specialization` 编译失败——它不是调优旋钮。
- **epilogue：** `LinearCombination<Element, 4, float, float>` + `Params(alpha, beta)`；`kCount=4` 给出 64-bit 存储，alpha/beta 运行时传入；bias/activation 需要新 epilogue 类型与对应 kernel 特化。
- **shape 守卫：** `N%4==0` 且 `K%8==0` 的 host 检查在分配前；除非重新测试尾形，否则保留。`can_implement()` 恒返回 `kSuccess`。作者实验记录 `N=134` 列错 0.0486、`N=127` 触发内存违例（K 同理）；M 没有 128 对齐要求。
- **布局：** 由特化固定（A RowMajor、B ColumnMajor、C RowMajor）；grouped 元数据数组与 `threadblock_count` 为 API 所需，但该特化从 problem size 推导 stride，二者只存储不读取。

## C500 验证记录

2026-12-04，C500 物理 GPU 5（`CUDA_VISIBLE_DEVICES=5` 重编号为 logical 0，mx-smi bus-id `0000:38:00.0`），MACA 3.8.2.6、MCTLASS 2.10.0、KMD 2.15.9、mxcc 1.0.0 (890c70f3aa)，无 torch；原始记录在 `results.txt`：

| 项目 | 观测 |
|---|---|
| `./build.sh` | 退出码 0；6 条 host 编译警告，无错误 |
| `./tests/test_dense_gemm.py` | 8/8 通过（6 正例 + 2 拒绝用例） |
| FP16/BF16 `128^3`、`160×192×160` | PASS |
| FP16 `256^3` | `max_abs=1.52215e-05`，`rmse=4.73522e-06`，PASS |
| BF16 `256^3` | `max_abs=0.000112534`，`rmse=3.74205e-05`，PASS |
| FP16 `128×134×128`、BF16 `128×128×132` | exit 6，`N%4==0 and K%8==0` 错误 |
| FP16 `4096^3`×100 | `bench_ms=0.8428`，`gflops=163067.17`（复跑 0.8403 ms / 163568.45 GFLOPS） |
| BF16 `4096^3`×100 | `bench_ms=1.6408`，`gflops=83765.27`（复跑 1.6417 ms / 83716.95 GFLOPS） |

**反例/边界：** benchmark 模式跳过 `O(M*N*K)` CPU 参考并打印 `result=SKIP`，所以计时运行不是正确性证据；正确性来自小形状测试。观测到 FP16 与 BF16 约 2 倍差距，但记录明确“只报告实测、不解释原因”，也没有 roofline、时钟分级或 A/A 对照；不要据此宣称 C500 峰值或 BF16 指令吞吐缺陷。

## 限制与反例

- 仅一个 C500 主机、MACA 3.8.2.6、MCTLASS 2.10.0；C550 与 C600U 未测试、不作声明。
- 仅 FP16/BF16、`alpha=1`、`beta=0`、单问题；多组调度、bias/activation、split-K 与其他布局未运行。
- `arch::Sm80` 只是模板标签，不是 MetaX 芯片身份；kernel 使用 MACA 内建。
- 不要把 `can_implement()` 的 `kSuccess`、bench 的 SKIP 输出或单形状 GFLOPS 当成正确性/通用性能证据。

## 参考与旧链接

- 旧 Wiki 页面：[operator-template-mctlass-dense-gemm](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/templates/operator-template-mctlass-dense-gemm.md)（`template-mctlass-dense-gemm`）
- 相关卡：[template-kernel-archetypes](kernel-archetypes.md)、[api-mctlass-example-dense-gemm](../../mctlass/apis/mctlass-example-dense-gemm.md)、[kernel-dense-gemm](../operators/dense-gemm.md)、[kernel-grouped-gemm](../operators/grouped-gemm.md)
- 旧来源：`repo-mctlass-readme-mx`、`sdk-maca-3-8-2-6`
- 结构化字段（溯源）：`library: mctlass`、`language: mctlass-cpp`、`dtypes: [fp16, bf16]`、`template_path: artifacts/templates/mctlass-dense-gemm`、`source_repo: mctlass`、`source_commit: 3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d`、`validation: {status: verified, chip: c500}`、`confidence: verified`

## 旧链接保留

- 旧引用（当前仓库无目标）：`../api/mctlass-example-dense-gemm.md`
- 旧引用（当前仓库无目标）：`../api/mctlass-device-gemm.md`
- 旧引用（当前仓库无目标）：`../api/mctlass-gemm-kernel-catalog.md`
- 旧引用（当前仓库无目标）：`../api/mctlass-threadblock-mma.md`
- 旧引用（当前仓库无目标）：`../api/mctlass-epilogue.md`
- 旧引用（当前仓库无目标）：`../languages/mctlass.md`
- [campaign result](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/docs/kernelwiki-improvement-plan-2026-12.md)
