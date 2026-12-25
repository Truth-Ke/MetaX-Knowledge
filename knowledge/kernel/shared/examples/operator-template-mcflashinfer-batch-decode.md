---
type: Example
title: McFlashInfer 分页 decode attention 算子模板
description: 基于固定 McFlashInfer 源码与 JIT 生成单元的可运行分页 batch-decode 模板；记录 C500 单配置构建、正确性、负向测试与计时边界。
tags:
- task.implementation
- task.validation
- topic.attention
- topic.kv_cache
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/templates/operator-template-mcflashinfer-batch-decode.md
  locator: wiki/templates/operator-template-mcflashinfer-batch-decode.md
- key: template-readme
  role: primary
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/mcflashinfer-batch-decode/README.md#L1-L216
  locator: artifacts/templates/mcflashinfer-batch-decode/README.md#L1-L216
- key: template-results
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/mcflashinfer-batch-decode/results.txt#L1-L208
  locator: artifacts/templates/mcflashinfer-batch-decode/results.txt#L1-L208
- key: template-provenance
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/mcflashinfer-batch-decode/PROVENANCE.yaml#L1-L83
  locator: artifacts/templates/mcflashinfer-batch-decode/PROVENANCE.yaml#L1-L83
- key: code-batch-decode-host
  role: implementation
  snapshot: practice-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/batch_decode.cu#L37-L196
  locator: csrc/batch_decode.cu#L37-L196
- key: code-decode-kernel
  role: implementation
  snapshot: practice-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/decode.cuh#L209-L213
  locator: include/flashinfer/attention/decode.cuh#L209-L213; L383-L385; L603
- key: code-config
  role: constraint
  snapshot: practice-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/batch_decode_config.inc#L31-L52
  locator: csrc/batch_decode_config.inc#L31-L52
- key: code-jit-generator
  role: implementation
  snapshot: practice-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/jit/attention/pytorch.py#L484-L484
  locator: flashinfer/jit/attention/pytorch.py#L484; L873
- key: repo-readme-note
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcflashinfer/README.md#L1-L99
  locator: sources/repos/mcflashinfer/README.md#L1-L99
aliases:
- template-mcflashinfer-batch-decode
- mcflashinfer-batch-decode
- paged-decode-attention
- maca
- paged-attention
- cuda-cpp
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
source_paths:
- csrc/batch_decode.cu
- include/flashinfer/attention/decode.cuh
- flashinfer/jit/attention/pytorch.py
claims:
- id: paged-decode-jit-path
  kind: code
  section: 适用条件与 JIT 路径
  scope:
    platforms:
    - c500
  evidence:
  - code-batch-decode-host
  - code-decode-kernel
  - code-config
  - code-jit-generator
  - template-readme
  locator: csrc/batch_decode.cu#L37-L196; include/flashinfer/attention/decode.cuh#L209-L213; csrc/batch_decode_config.inc#L31-L52
  note: 模板使用固定配置的 JIT 生成翻译单元；host plan/run 要求 head_dim_qk==head_dim_vo 且 K/V stride 相同，decode kernel 读取 int32 页表并按 GQA group_size 映射 KV 头。
- id: c500-validation-record
  kind: doc
  section: C500 验证记录与边界
  scope:
    platforms:
    - c500
  evidence:
  - template-results
  - template-provenance
  - template-readme
  locator: artifacts/templates/mcflashinfer-batch-decode/results.txt#L1-L208
  note: 2026-12-04 单卡 C500 归档记录：B=4 Hq=8 Hkv=2 D=128 P=16 seq=[1,17,33,64] BF16 NHD max_abs=0.00390625；host stride 负向与 INT32_MAX 页号 GPU fault 通过；median 0.013656 ms 仅是该固定配置的 launch 时间。
- id: decode-metadata-limits
  kind: code
  section: 限制与反例
  scope:
    platforms:
    - c500
  evidence:
  - template-results
  - code-batch-decode-host
  - template-readme
  locator: artifacts/templates/mcflashinfer-batch-decode/results.txt#L83-L88; csrc/batch_decode.cu#L128-L133
  note: kernel 不校验 page id 或 last_page_len；归档记录观察到 last_page_len=0 输出 0、中等越界页号输出 NaN、INT32_MAX 触发非法地址；调用方必须校验。
gaps: []
---
# McFlashInfer 分页 decode attention 算子模板

本模板把固定提交 `MetaX-MACA/McFlashInfer@4d23f89fab846c48f40dc096a90fcb2b3ea3e006` 的分页 batch-decode 路径包装成可独立构建与运行的算子样例。它计算一次 decode step：

```text
o[b, h] = softmax(q[b, h] @ K_b^T * sm_scale) @ V_b
```

其中 `K_b`/`V_b` 按页表从分页 KV cache 收集并截断到请求长度，GQA 通过 `h // (num_qo_heads / num_kv_heads)` 把 query head 映射到 KV head。模板保留了固定配置的 kernel 数学与四个 JIT 生成翻译单元，新增 build 脚本、host plan/run 驱动、pybind 加载、torch 参考、测试、benchmark 与逐文件 SHA256 溯源。配套的核型导航见 [kernel-archetypes](kernel-archetypes.md)（`template-kernel-archetypes`）。

## 适用条件与 JIT 路径

**同时满足以下条件才可直接使用：**

- 单次 decode step（非 prefill、非 MLA）；
- 分页 KV cache，张量布局 `[num_pages, page_size, num_kv_heads, head_dim]` 为 NHD，页表/indptr 为 int32；
- BF16 的 Q/K/V/O，`head_dim=128`，`page_size=16`，GQA group size 4，无 sliding window、无 logits cap、无 positional encoding；
- C500 + MACA 3.8.2.6 工具链。

其他 dtype、head dim、page size 或 GQA group size 都需要重新生成配置（head dim 还需显式模板实例化）；模板的固定配置在 `csrc/batch_decode_config.inc`，`csrc/batch_decode.cu` 检查 `head_dim_qk == head_dim_vo`（第 52/107 行）并拒绝 K/V stride 不一致（第 132 行）。

**为何走 JIT 生成路径：** AOT 路径依赖被 gitignore 的 `csrc/generated/dispatch.inc` 与 `csrc/aot_default_additional_params.h`，在固定 pin 上不存在，不能从仓库直接编译。模板改为使用 JIT 生成器（`flashinfer/jit/attention/pytorch.py:484,873` 的 `gen_batch_decode_module → gen_customize_batch_decode_module`）在 `/root/.cache/flashinfer/80/generated/<uri>/` 物化的完整翻译单元：`batch_decode.cu` 与 `batch_decode_jit_pybind.cu` 与 pin 上 `csrc/` 文件逐字节一致，`batch_decode_kernel.cu` 与 `batch_decode_config.inc` 是该配置渲染出的 `batch_decode_kernel_inst.jinja` / `batch_decode_customize_config.jinja`。依赖文件显示 51 个头文件来自固定 checkout、0 个来自已安装 flashinfer 包。

## 文件与构建

模板目录 `artifacts/templates/mcflashinfer-batch-decode/`：

| 文件 | 作用 |
|---|---|
| `src/batch_decode.cu` | host plan/run 与 workspace 偏移（对应 `csrc/batch_decode.cu`） |
| `src/batch_decode_config.inc` | 固定 dtype/head dim/Params（JIT 渲染） |
| `src/batch_decode_jit_pybind.cu` | `TORCH_LIBRARY_FRAGMENT` 注册 plan/run |
| `src/batch_decode_kernel.cu` | `BatchDecodeWithPagedKVCacheDispatched<128, ...>` 实例化 |
| `build.sh` / `runtime.py` / `reference.py` | 构建、workspace 与调用约定、torch 参考 |
| `tests/test_batch_decode.py` / `bench/bench_batch_decode.py` | 正确性/负向测试与事件计时 |
| `results.txt` / `PROVENANCE.yaml` | 原始日志与逐文件哈希 |

```bash
cd artifacts/templates/mcflashinfer-batch-decode
./build.sh
python3 tests/test_batch_decode.py
python3 tests/test_batch_decode.py --gpu-fault
python3 bench/bench_batch_decode.py --json bench_out/final_bench.json
```

`build.sh` 沿用缓存 `build.ninja` 的 cucc 编译参数（`-DUSE_MACA`、`-gencode=arch=compute_80,code=sm_80`、`-std=c++17 -O3` 等），但把 include 根重指向固定 checkout，并链接实际存在的 MACA 运行时库（`libmccompiler`、`libmcruntime`），因为缓存 link 行中的 `cu-bridge/lib64` 与 `libcudart` 不存在。模块用 `torch.ops.load_library` 加载，导出 `mcflashinfer_batch_decode_template.plan` 与 `.run`。输入容差为 BF16 输出 `max_abs <= 0.01`（1.0 附近 1 ulp 为 0.0078125），LSE 先由 kernel 的 base-2 转自然对数，再用 0.01 容差比较。

## 适配接缝

- **dtype**：同时改 `batch_decode_config.inc` 的 `DTypeQ/DTypeKV/DTypeO` 与 `FLASHINFER_ENABLE_*` 宏，并由 JIT 生成器重新渲染；partial-output 缓冲保持 FP32。
- **head dim**：`HEAD_DIM_QK`、`HEAD_DIM_VO`、`batch_decode_kernel.cu` 的模板实参 `128` 与配置 URI 必须一起改；该 CUDA-core 模板要求 QK/VO 维度相等。
- **page size / 页表**：page size 为运行时参数，无需重编，但页表或 batch 改变后必须重新 plan。
- **GQA**：`num_qo_heads / num_kv_heads` 需属于 `{1,2,3,4,8}`（`DISPATCH_GQA_GROUP_SIZE`）。
- **workspace/plan**：plan 元数据写入 int workspace 并由 run 消费；batch、页表、page size 或 dtype 改变后必须重新 plan；`enable_cuda_graph` 固定为 false。
- **layout**：kernel 支持 NHD(0)/HND(1)，但本模板参考与测试只验证 NHD；若改 HND 需补参考与测试。

## C500 验证记录与边界

归档记录（2026-12-04，C500 物理 GPU 6，`CUDA_VISIBLE_DEVICES=6` 重编号为 logical 0；MACA 3.8.2.6、KMD 2.15.9、mxcc 1.0.0 (890c70f3aa)、torch 2.10.0+metax3.8.2.2）位于 `results.txt`：

- 构建退出码 0，生成 `build/mcflashinfer_batch_decode_template.so`。
- 正向正确性 PASS：BF16，B=4、Hq=8、Hkv=2、D=128、P=16、seq_lens `[1,17,33,64]`，`max_abs=0.00390625`、`mean_abs=4.12947e-05`、LSE `max_abs=9.53674e-07`，无 NaN/Inf。
- host 负向：K/V stride 不一致时抛出 `RuntimeError: k/v strides must be identical`。
- opt-in GPU 故障负向（`--gpu-fault`）：`kv_indices[0]=INT32_MAX` 触发 `mcErrorIllegalAddress` / `AcceleratorError`，子进程退出 1（约 45 s）。
- benchmark（warmup 10、burst 32、rep 20、CUDA event、排除 plan）：中位 `0.013656 ms/run`，min `0.013624 ms`，max `0.014408 ms`；A/A 中位 `0.013684 ms`（+0.21%）。这是该固定配置的 launch-to-launch 算子时间，**不是硬件计数器剖析**，也不证明其他形状或芯片更快。

## 限制与反例

- 仅一个固定配置，没有跨 dtype/head dim 的 AOT 分发；CUDA-core 模板要求 `head_dim_qk == head_dim_vo`；NHD 是唯一被参考与测试覆盖的布局；未启用 CUDA graph；未在 C550/C600U 运行。
- **调用方必须校验页表**：kernel 不检查 page id 和 `last_page_len`。归档观测显示 `last_page_len=0` 不报错但该请求输出 0，中等越界页号（`num_pages + 4096`）不报错但输出 NaN，`INT32_MAX` 才触发非法地址。不能把“无报错”当输入合法。
- plan 与 run 分离：plan 依赖 batch、页表、page size、head 数量与序列长度，run 依赖当前 Q/KV 内容；不能拿旧 plan 复用于新 batch/页表。
- 不要把 `csrc/batch_decode.cu` 的 host 包装与 `include/flashinfer/attention/decode.cuh` 的 kernel 语义混为一处；`McFlashInfer` 自身 vendored 的 `3rdparty/mcTlass` 是独立分支，与本模板使用的 SDK 3.8.2.6 头/该 pin 的 decode 源码不是同一产物（见 KernelWiki `sources/repos/mcflashinfer/README.md`）。

## 参考与旧链接

- 旧 Wiki 页面：[operator-template-mcflashinfer-batch-decode](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/templates/operator-template-mcflashinfer-batch-decode.md)（`template-mcflashinfer-batch-decode`）
- 相关卡：[template-kernel-archetypes](kernel-archetypes.md)、[kernel-paged-attention](../operators/paged-attention.md)、[kernel-flash-attention](../operators/flash-attention.md)、[technique-wave-reduction](../optimizations/wave-reduction.md)
- 旧来源：`repo-mcflashinfer-readme`、`sdk-maca-3-8-2-6`
- 结构化字段（溯源）：`library: mcflashinfer`、`language: cuda-cpp`、`template_path: artifacts/templates/mcflashinfer-batch-decode`、`source_repo: mcflashinfer`、`source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006`、`validation: {status: verified, chip: c500}`、`confidence: verified`
