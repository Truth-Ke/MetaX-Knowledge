---
type: Guide
title: MACA 内核/算子约束（框架可见，v0522）
description: v0522 中 JIT/AOT PDL 均关闭、MACA 64-lane warp、tilelang shared 分档与 head_tile 16、mctlassEx backend/W4A8 masked 与融合 MoE API 门控、以及 mcoplib import 约束。
tags:
- task.lookup
- topic.compilation
- topic.operators
- topic.hardware
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: jit-pdl
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/jit/include/sgl_kernel/utils.cuh#L465-L479
  locator: python/sglang/kernels/jit/include/sgl_kernel/utils.cuh:465-479
  role: implementation
- key: aot-pdl
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/aot/include/utils.h#L285-L295
  locator: python/sglang/kernels/aot/include/utils.h:285-295
  role: implementation
- key: tilelang
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsa/tilelang_kernel.py#L283-L318
  locator: python/sglang/kernels/ops/attention/dsa/tilelang_kernel.py:283-318
  role: implementation
- key: bitmask
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/grammar/bitmask_ops.py#L123-L142
  locator: python/sglang/kernels/ops/grammar/bitmask_ops.py:123-142
  role: implementation
- key: minimax
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/jit/csrc/minimax/minimax_decode_topk.cuh#L594-L652
  locator: python/sglang/kernels/jit/csrc/minimax/minimax_decode_topk.cuh:594-652
  role: implementation
- key: fused-moe-api
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/moe_runner/triton_utils/fused_moe.py#L163-L172
  locator: python/sglang/srt/layers/moe/moe_runner/triton_utils/fused_moe.py:163-172
  role: implementation
- key: entry-backend
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py#L57-L61
  locator: python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py:57-61
  role: implementation
- key: w4a8-act
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/moe_runner/deep_gemm.py#L511-L524
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:511-524
  role: implementation
- key: layernorm-import
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/layernorm.py#L50-L52
  locator: python/sglang/srt/layers/layernorm.py:50-52
  role: constraint
- key: kw-c500
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/c500.md#L49-L70
  locator: wiki/hardware/c500.md:49-70
  role: supporting
- key: kw-c550
  snapshot: framework-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/c550.md#L153-L160
  locator: wiki/hardware/c550.md:153-160
  role: supporting
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/topics/kernels.md
  locator: knowledge/metax/topics/kernels.md
  role: reference
aliases:
- topic-maca-kernels
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
scope:
  knowledge: metax
  engine: sglang-maca
  backends:
  - maca
  hardware:
  - c500
  - c550
  - c600u
claims:
- id: v0522-pdl-off
  kind: code
  section: 平台约束
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - jit-pdl
  - aot-pdl
  note: JIT LaunchKernel.enable_pdl 在非 ROCm 分支直接 enabled=false（ROCm 也置 numAttrs=0），因此 JIT PDL 实际恒关；AOT getEnvEnablePDL 仅在 getSMVersion()>=90 时读取 TRTLLM_ENABLE_PDL，KernelWiki 实测 C500 compute capability 8.0（C550 family-inherited 8.0）不满足 >=90。
  locator: python/sglang/kernels/jit/include/sgl_kernel/utils.cuh:465-479
- id: v0522-tilelang-shared
  kind: code
  section: 平台约束
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - tilelang
  note: tilelang DSA 按 shared_memory_per_block 降档：<160KB 时 num_stages//=2，<96KB 时 block_I//=2 且 threads//=2；C500x/C588 64KiB block 限制在 MACA 上把 head_tile 从 32 降到 16。
  locator: python/sglang/kernels/ops/attention/dsa/tilelang_kernel.py:283-318
- id: v0522-triton-and-maca-warp
  kind: code
  section: 平台约束
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - bitmask
  - minimax
  - kw-c500
  - kw-c550
  note: grammar bitmask Triton kernel 将 num_warps 封顶 16；MiniMax decode topk 在 v0522 有 USE_ROCM 与 __MACACC__ 两个 64-lane 排序分支（后者断言 kMaxTopK<=64、kCTASize%64==0）及通用分支。KernelWiki 记录 C500 运行时波前宽度 64（C550 为 family-inherited，未在 C550 实测）。
  locator: python/sglang/kernels/jit/csrc/minimax/minimax_decode_topk.cuh:594-652
- id: v0522-mctlass-surface
  kind: code
  section: mctlassEx 接口（框架可见）
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - entry-backend
  - w4a8-act
  - fused-moe-api
  - layernorm-import
  note: deep_gemm_wrapper/entrypoint 在 MACA 若 import mctlassEx 成功则 backend_name="mctlassEx"，否则 "torch_bf16"；W4A8 masked 路径支持 silu/situ，要求 is_maca 并硬 import MaskedGroupedGEMM；融合 MoE 的 mctlassEx Python API 由 is_maca() 且 env ENABLE_MCTLASS_FUSED_MOE_PYTHON_API 默认 "1" 共同门控，开启时 import FusedMoeGEMM。layernorm.py 顶层无条件 import mcoplib。
  locator: python/sglang/srt/layers/moe/moe_runner/triton_utils/fused_moe.py:163-172
---
## 平台约束

- **PDL 实际关闭**：JIT `LaunchKernel::enable_pdl()` 在非 ROCm 路径直接 `enabled=false`（ROCm 清空 attributes），因此不会启用 PDL；AOT `getEnvEnablePDL()` 只在 `getSMVersion() >= 90` 时读取 `TRTLLM_ENABLE_PDL`，MACA compute capability 8.0 不满足（`aot/include/utils.h:285-295`）。
- **shared memory 分档**：tilelang DSA 读取 `torch.cuda.get_device_properties(...).shared_memory_per_block`：<160KB 把 `num_stages` 减半，<96KB 再把 `block_I` 与 `threads` 减半；源码注释说明 C500x/C588 的 64 KiB block 限制使 MACA 上 `head_tile=16`（其它平台 32）。
- **Triton**：grammar bitmask kernel 用 `num_warps=min(16, ...)` 封顶 16；MetaX Triton 的允许 warp 数限制未在本卡源码验证，不作为结论。
- **mcoplib**：`layernorm.py:50-52` 顶层无条件导入 `mcoplib.custom_ops`，缺包即 import 失败。

## mctlassEx 接口（框架可见）

- **backend 选择**：`deep_gemm_wrapper/entrypoint.py:57-61` 在 MACA 上先尝试 `import mctlassEx`，成功则 `backend_name="mctlassEx"`，失败退 `"torch_bf16"`；非 MACA 不传 backend kwarg。
- **W4A8 masked**：`deep_gemm.py:511-524` 的 `_run_masked_int8_int4_gemm` 支持 `silu`/`situ`；非 MACA 抛 `NotImplementedError`；MACA 缺 mctlassEx 在 `from mctlassEx import MaskedGroupedGEMM` 处失败。权重断言 `torch.quint4x2`，激活 BF16。
- **融合 MoE Python API**：`triton_utils/fused_moe.py:165-172` 以 `is_maca()` 且 `ENABLE_MCTLASS_FUSED_MOE_PYTHON_API`（默认 `"1"`）门控，开启时 import `mctlassEx.FusedMoeGEMM` 并实例化一次。
- **参数语义**：mctlassEx 的 `signal`/`single_batch_overlap`/`num_blocks` 等是 MetaX 私有 kwarg（见 W4A8/ W8A8 overlap 分支），上游 DeepGEMM API 不接受；SBO 白名单只认 `MetaX C550`/`MetaX C500`。

## 迁移检查

1. 选择依赖 PTX 级特性的后端（TMA/wgmma/cluster/FA3/FA4/Marlin 等）前先确认 MACA 不可用；MACA 只走 CUDA 兼容的 mxcc/cu-bridge 与 xcore1000 目标（KernelWiki）。
2. 处理 32-lane ballot/掩码时按 64-lane warp 或显式 32 线程改写，并在目标卡上验证等价性。
3. 不依赖 PDL 时序（JIT/AOT 均不启用）。
4. tilelang/Triton 先按 64KB shared 与 16 warp 上限估算资源。
5. 调用 mctlassEx 扩展 kwarg 前确认目标分支与包版本；上游 DeepGEMM 不接受这些参数。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在 MACA 上编译或运行内核；PDL 关闭的性能影响未测。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`kernels`（`knowledge/metax/topics/kernels.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`src-metax-docs`、`doc-main-guide`、`upstream-metax-build`、`upstream-metax-misc`
- 旧字段 `type`：`Guide`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`topic-maca-kernels`（`knowledge/metax/topics/kernels.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`topic`
- 旧字段 `verified_at`：`2026-11-26`
- 旧字段 `confidence`：`verified`

### 相关卡

- [topic-maca-overview](overview.md) (`inference/sglang/guides/overview`)
- [topic-maca-platform](platform.md) (`inference/sglang/guides/platform`)
- [topic-maca-build](build.md) (`inference/sglang/guides/build`)
- [topic-maca-differences](differences.md) (`inference/sglang/guides/differences`)
- [hw-c500](hardware-c500.md) (`inference/sglang/guides/hardware-c500`)
- [hw-c550](hardware-c550.md) (`inference/sglang/guides/hardware-c550`)
- [hw-c600u](hardware-c600u.md) (`inference/sglang/guides/hardware-c600u`)

### 旧来源

- `src-metax-docs`
- `doc-main-guide`
- `upstream-metax-build`
- `upstream-metax-misc`

### 旧 Wiki 结构化字段

```yaml
scope:
  knowledge: metax
  engine: sglang-maca
  backends:
  - maca
  hardware:
  - c500
  - c550
  - c600u
confidence: verified
evidence_level: source_verified
verified_at: '2026-11-26'
```
