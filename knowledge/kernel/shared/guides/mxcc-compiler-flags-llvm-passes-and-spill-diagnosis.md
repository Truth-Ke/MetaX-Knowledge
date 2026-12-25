---
type: Guide
title: 'mxcc/cucc 实构建参数、metaxgpu LLVM pass 与寄存器溢出诊断'
description: '从 13 个固定源码仓的真实构建脚本反推 MACA 编译参数：flashattn/mcFlashMLA/McFlashInfer/mcoplib/vLLM-metax/sglang/mcPytorch 的 -mllvm -metaxgpu-* 开关、--offload-arch 目标矩阵、-maxmregcount/-minreg 调度、launch_bounds、--resource-usage 报告路径与 fast-math 跨构建链数值分歧；status draft，源码核验、未上机实测。'
tags:
- task.implementation
- task.debugging
- task.optimization
- topic.compilation
- topic.tooling
- topic.performance
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
aliases:
- mxcc-llvm-pass-flags
- mxcc 后端参数与溢出诊断
- metaxgpu-mllvm-flags
- xcore offload arch matrix
- mxcc resource usage spill
- fast-math mcoplib parity
- launch bounds mxcc spill
- mllvm minreg scheduler
sources:
- key: fa-setup
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/setup.py#L167-L205
  locator: setup.py
  role: implementation
- key: fa-cmake
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/CMakeLists.txt#L66-L100
  locator: CMakeLists.txt
  role: implementation
- key: mla-setup
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/setup.py#L390-L426
  locator: setup.py
  role: implementation
- key: mcop-cmake
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L299-L308
  locator: CMakeLists.txt
  role: implementation
- key: mcop-utils
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/cmake/utils.cmake#L55-L153
  locator: cmake/utils.cmake
  role: implementation
- key: mcop-fp8quant
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/quantization/fp8_quantize_kernel.cu#L137-L205
  locator: op/sglang/csrc/quantization/fp8_quantize_kernel.cu
  role: implementation
- key: mcop-topk
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/moe/grouped_topk_kernels.cu#L507-L518
  locator: op/vllm/moe/grouped_topk_kernels.cu
  role: implementation
- key: mcop-guide-c600
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L164-L176
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: mcop-guide-triton
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md#L55-L90
  locator: Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md
  role: reference
- key: sgl-loader
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/compile/loader.py#L82-L115
  locator: python/sglang/kernels/jit/utils/compile/loader.py
  role: implementation
- key: sgl-ninja
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/compile/ninja.py#L173-L202
  locator: python/sglang/kernels/jit/utils/compile/ninja.py
  role: implementation
- key: sgl-toolchain
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/compile/toolchain.py#L74-L109
  locator: python/sglang/kernels/jit/utils/compile/toolchain.py
  role: implementation
- key: sgl-arch
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/arch.py#L109-L181
  locator: python/sglang/kernels/jit/utils/arch.py
  role: implementation
- key: sgl-minreg
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/dsv4/fp4_indexer_maca.py#L49-L102
  locator: python/sglang/kernels/ops/attention/dsv4/fp4_indexer_maca.py
  role: implementation
- key: mcfi-core
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/jit/core.py#L58-L162
  locator: flashinfer/jit/core.py
  role: implementation
- key: mcfi-attn
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/jit/attention/pytorch.py#L183-L194
  locator: flashinfer/jit/attention/pytorch.py
  role: implementation
- key: vllm-cmake
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/CMakeLists.txt#L251-L306
  locator: CMakeLists.txt
  role: implementation
- key: vllm-utils
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/cmake/utils.cmake#L95-L124
  locator: cmake/utils.cmake
  role: implementation
- key: mcpt-cppext
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/torch/utils/cpp_extension.py#L2634-L2674
  locator: torch/utils/cpp_extension.py
  role: implementation
- key: mcpt-inductor
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/torch/_inductor/codecache.py#L3888-L3906
  locator: torch/_inductor/codecache.py
  role: implementation
- key: mccl-cmake
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/CMakeLists.txt#L455-L460
  locator: CMakeLists.txt
  role: implementation
- key: mcop-triton-rope
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_rope_quant_insert_kernel.py#L256-L283
  locator: mcoplib/triton_rope_quant_insert_kernel.py
  role: implementation
- key: mcop-triton-chunk
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_chunk_delta_h.py#L206-L217
  locator: mcoplib/triton_sglang_chunk_delta_h.py
  role: implementation
claims:
- id: observed-flags-by-build-chain
  kind: code
  section: 真实构建参数矩阵（AOT / JIT / 独立）
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fa-setup
  - fa-cmake
  - mla-setup
  - mcop-cmake
  - mcfi-core
  - sgl-loader
  - vllm-cmake
  - mcpt-cppext
  note: 消费方 AOT/JIT/独立构建各自携带不同的 -mllvm -metaxgpu-* 与 --offload-arch 组合；不能把 flashattn/McFlashInfer 的参数栈当作 mxcc 默认值，也不应把 vLLM/mcoplib 某些 target 的 -use-fast-math 外推到全部 target。
- id: llvm-pass-names-and-observed-consumers
  kind: code
  section: LLVM 后端 pass 开关与语义
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fa-setup
  - fa-cmake
  - mla-setup
  - mcfi-attn
  - vllm-cmake
  - sgl-minreg
  - mcop-utils
  - mccl-cmake
  note: 记录 -metaxgpu-inlinescope、-disable-bsm-offset、-enable-promote-kernel-arguments、-const-KArgs-LDU、-LdgBSM-store-MD、-enable-unorder-dispatch、-enable-gvn-loadclobber、-disable-early-vector-combine、-llvm19-inline-max-bb、-preisel-simplifycfg、-igroup/-igroup-config、-enable-tbaa、-sink-gep、-prefer-scsel、-mmasched、-internalize-symbols、-sched-select=metaxgpu-minreg、-GridDim-UseLdu、-structurizecfg-skip-uniform-regions、-misched-postra、-disable-args-check 的出现位置；语义多由名称/注释推断，未在目标工具链逐一消融。
- id: fastmath-semantic-divergence
  kind: code
  section: fast-math 与数值一致性：跨构建链的隐式语义差异
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcop-fp8quant
  - mcop-topk
  - fa-setup
  - mcop-cmake
  - sgl-loader
  - mcfi-core
  note: mcoplib sgl_kernel 目标用 -use-fast-math、sgl_grouped_gemm 用 --use_fast_math，flashattn/McFlashInfer JIT 还叠加 -Xclang -menable-no-nans；同一 -use-fast-math 会把除法降为乘 fl(1/448)，约 54% scale 与精确商差 1 ulp，需 Markstein FMA 修正；无 fast-math 的 target 则保留 IEEE fdiv（grouped_topk 为此显式用 __frcp_rn/__expf）。
- id: resource-report-paths
  kind: code
  section: 寄存器上限、launch_bounds 与资源报告路径
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcop-cmake
  - sgl-loader
  - sgl-ninja
  - mcpt-inductor
  - vllm-cmake
  - sgl-minreg
  note: mcoplib sgl_kernel 目标加 --ptxas-options=-v；sglang JIT 在 SGLANG_JIT_LOG_RESOURCE_USAGE=1 时追加 -Xptxas=-v（非 `is_hip_runtime()` 运行时）并从编译输出过滤 ptxas info/spill/kernel-resource-usage；--resource-usage 仅出现在 mcPytorch inductor 的 enable_ptxas_info 分支；MACA 下 mxcc/cucc 是否接受 --resource-usage/ptxas 选项未验证。
- id: spill-and-minreg-workflow
  kind: doc
  section: 硬件约束方程与执行流 / 编译诊断时序
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcop-guide-c600
  - mcop-guide-triton
  - sgl-minreg
  - mcop-triton-rope
  - mcop-triton-chunk
  - mcpt-cppext
  note: 以 fp32 中间元素数/线程数估算寄存器需求；C600-U 255 regs/thread、warp=64，超过即 spill（TT=32/nw=1 的 32x512/64=256 例）；C500/C550 用 StaticActiveWarp=min(floor(2048/mtreg),floor(800/streg))；用 -maxmregcount/-metaxgpu-sched-select=metaxgpu-minreg/__launch_bounds__ 与资源报告闭环定位。
---
**直接结论**：MACA 消费仓里没有一份“统一 mxcc 参数表”。每个 AOT wheel、JIT kernel 和独立微基准各自拼装 `-mllvm -metaxgpu-*`、`--offload-arch`、`--use_fast_math`/`-use-fast-math` 与寄存器上限；同一算子在不同构建链下的浮点除法语义和寄存器分配可以不同。先读 `compile_commands.json`/`build.ninja` 或实际命令，再读资源报告，最后才谈调优。基础 CLI 语义（`--maxrregcount`/`--maxsregcount`/`-fgpu-rdc`）见 [mxcc-cli-options-and-device-link](mxcc-cli-options-and-device-link.md)，目标轴与 `__MACA_ARCH__` 映射见 [compiler-targets](../../../metax/hardware/guides/compiler-targets.md)。

## 核心结论

- **参数是“消费方配置”，不是 mxcc 默认值**：flashattn 在 `flashattn/setup.py:167-205` 和 `flashattn/CMakeLists.txt:73-95` 里同时启用 `--use_fast_math`、`-Xclang -menable-no-nans`、约 10 个 `-mllvm -metaxgpu-*` 开关；McFlashMLA、McFlashInfer、mcoplib、vLLM-metax、sglang 各用不同子集。复现性能或精度前必须固定完整命令与工具链版本。
- **LLVM pass 开关高度定制且多数无文档**：`-metaxgpu-disable-bsm-offset=0` 被多处注释为“try to merge ldg/lds”（`flashattn/setup.py:184-185`、`mcFlashMLA/setup.py:409-410`），`-metaxgpu-enable-promote-kernel-arguments`、`-metaxgpu-const-KArgs-LDU=1`、`-metaxgpu-LdgBSM-store-MD=0`、`-metaxgpu-enable-unorder-dispatch` 只在 flashattn 出现；`-metaxgpu-igroup=true/-igroup-config=B8` 只对特定 GEMM/attention 文件启用。把它们跨 kernel 复制属于未验证实验。
- **fast-math 是跨构建链的数值分歧源**：mcoplib `sgl_kernel` 与 `sgl_grouped_gemm_cuda` 分别用 `-use-fast-math` / `--use_fast_math`（`mcoplib/CMakeLists.txt:602-605`、`mcoplib/CMakeLists.txt:633-634`），而 vLLM `_C` 在 `vLLM-metax/cmake/utils.cmake:101-112` 覆盖 `GPU_FLAGS` 后**没有** fast-math；`mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:147-172` 明确记录 `-use-fast-math` 把除法降为乘 `fl(1/448)` 造成 ~54% scale 差 1 ulp，并用 Markstein FMA 修复。
- **寄存器/资源报告在 MACA 上要自己接通**：`SGLANG_JIT_LOG_RESOURCE_USAGE=1` 会追加 `-Xptxas=-v` 并在构建日志过滤 `ptxas info`/`spill`/`kernel-resource-usage`（`sglang/python/sglang/kernels/jit/utils/compile/loader.py:89-95`、`sglang/python/sglang/kernels/jit/utils/compile/ninja.py:180-202`）；`--resource-usage` 只在 mcPytorch inductor 的 `enable_ptxas_info` 分支出现（`mcPytorch/torch/_inductor/codecache.py:3890-3898`），MACA 工具链是否识别该选项无源码证据。
- **溢出先算术估算、再工具确认**：C600-U 单线程上限 255 regs、64-lane warp、128 KB shared（`mcoplib/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md:59-64`）；示例 `TT=32/nw=1` 时 `32×512/64=256 > 255` 直接 spill 到 157–339 GB/s（同文件 `:481`）。C500/C550 则用 `StaticActiveWarp = min(floor(2048/mtreg), floor(800/streg))`（见 [c500](../../../metax/hardware/guides/c500.md)）与每 wave 256 MTREG/104 STREG 上限判读。

## 真实构建参数矩阵（AOT / JIT / 独立）

| 构建链 / 代表入口 | 实际观察到的 device flags | offload target | 数值语义开关 | 主要风险 |
|---|---|---|---|---|
| flashattn `setup.py` | `-O3 -std=c++17 -w`、`--use_fast_math`、`-fno-strict-aliasing`、`-D__FAST_HALF_CVT__`、`-D__MERGE_LDS_B64`、`-Xclang -menable-no-nans`、`-mllvm -metaxgpu-inlinescope=50`、`-metaxgpu-disable-bsm-offset=0`、`-metaxgpu-enable-promote-kernel-arguments`、`-metaxgpu-const-KArgs-LDU=1`、`-metaxgpu-enable-unorder-dispatch`、`-metaxgpu-LdgBSM-store-MD=0` | 每次调用无 `--offload-arch`；CMake 按 `MACA_ARCH` 追加 `xcore1000`/`xcore1500`（`flashattn/CMakeLists.txt:175-189`） | fast-math + no-NaN | 与未开 fast-math/no-NaN 的对照实现数值不一致；`asm`/NaN 分支被静默优化 |
| flashattn CMake | 追加 `-metaxgpu-enable-gvn-loadclobber=false`、`-metaxgpu-disable-early-vector-combine=true`、`-metaxgpu-llvm19-inline-max-bb=2000`、`-metaxgpu-preisel-simplifycfg=true`，并 `-gencode arch=compute_80,code=sm_80` 与 `compute_90` | 仅 `xcore1000` 或 `xcore1500`，否则 `FATAL_ERROR` | 同 setup | CMake 与 setup 参数集不同；`sm_90` gencode 是兼容层，不代表目标硬件支持 SM90 特性 |
| mcFlashMLA `setup.py` | `--use_fast_math`、`-fno-strict-aliasing`、`-Xclang -menable-no-nans`、`-D__FAST_HALF_CVT__`、`-mllvm -enable-tbaa=false`、`-metaxgpu-disable-bsm-offset=0`、`-metaxgpu-sink-gep=true`、`--metaxgpu-prefer-scsel=true`、`-metaxgpu-mmasched=true`、`-metaxgpu-internalize-symbols` | 按文件名后缀选 `maca_post_cflags_xcore1000` / `xcore1500`（`mcFlashMLA/setup.py:109-112`、`:145-151`） | fast-math + no-NaN | TBA 关闭、GEP sink、select 偏好与 MMA 调度联合改变代码形态；仅对 xcore1000/xcore1500 两镜像 |
| McFlashInfer JIT | `-O3 -std=c++17 --threads=4 -use_fast_math -DUSE_MACA -DFLASHINFER_ENABLE_F16 -DFLASHINFER_ENABLE_BF16 -D__FAST_HALF_CVT__ -Xclang -menable-no-nans -mllvm -metaxgpu-disable-bsm-offset=0`，恒加 `--offload-arch=xcore1000 --offload-arch=xcore1500`；attention 额外 `-metaxgpu-disable-licm=true`，head_dim 192/128 额外 `-metaxgpu-igroup=true` | 双镜像同时编译（`McFlashInfer/flashinfer/jit/core.py:58-63`、`:137-151`） | fast-math + no-NaN | JIT 缓存键必须含 flags/工具链；xcore1600 不在目标列表，C600-U 只能依赖兼容或另行改源 |
| mcoplib CMake `_C`/`_moe_C`/`op` | `-O3`、`--offload-arch=xcore1000 xcore1008 xcore1500 xcore1600`、`--Wno-maca-min-blocks-per-multiprocessor --Wno-ignored-attributes --Wno-macro-redefined --Wno-pass-failed --Wno-maca-compat`；`MCOPLIB_GPU_FLAGS` 含 `-mllvm -metaxgpu-GridDim-UseLdu` 与 `--expt-relaxed-constexpr`，但 `get_torch_gpu_compiler_flags` 的覆盖块不含 fast-math | 四目标（`mcoplib/CMakeLists.txt:300-308`、`:387-394`、`:516-523`） | 默认无 fast-math；`clear_cuda_arches` 追加 `-mllvm -structurizecfg-skip-uniform-regions=true`（`mcoplib/cmake/utils.cmake:114-118`） | 同一仓库内不同 target 的 fast-math 状态不同，须按目标查命令；`--Wno-maca-min-blocks-per-multiprocessor` 会静默 `__launch_bounds__` 相关警告 |
| mcoplib `sgl_kernel`/`sgl_grouped_gemm_cuda` | `--ptxas-options=-v --expt-relaxed-constexpr -use-fast-math -DTORCH_API_INCLUDE_EXTENSION_H` + 四 `--offload-arch`；grouped_gemm 用 `--use_fast_math --expt-relaxed-constexpr --expt-extended-lambda`（`mcoplib/CMakeLists.txt:602-605`、`:633-638`） | 四目标 | fast-math（拼写 `-use-fast-math` 与 `--use_fast_math` 并存） | `--ptxas-options=-v` 在 mxcc/cucc 下是否输出同类报告未验证；fast-math 破坏精确除法/NaN 语义 |
| vLLM-metax CMake | `get_torch_gpu_compiler_flags` 覆盖为 `-D__CUDA_NO_HALF_OPERATORS__ -D__CUDA_NO_HALF_CONVERSIONS__ -D__CUDA_NO_HALF2_OPERATORS__ --expt-relaxed-constexpr` + `-mllvm -metaxgpu-GridDim-UseLdu`；逐文件：`-mllvm -metaxgpu-igroup=true -mllvm -metaxgpu-igroup-config=B8 -maxmregcount=128`（GPTQ/AWQ），`-mllvm -metaxgpu-igroup=true -mllvm -misched-postra=true`（scaled_mm）（`vLLM-metax/CMakeLists.txt:251-306`、`:359-364`） | 由 torch/CUDA 架构处理；`cmake_maca` + `-DUSE_MACA=1`（`vLLM-metax/setup.py:188-192`） | 默认无 fast-math；`-mtemple` 无 | `-maxmregcount=128` 只对两个量化 GEMM 文件生效；对其它算子照抄会强制降 register 引发 spill |
| sglang JIT | 默认 `arch.jit_flag` + `-std=c++20 -O3 --expt-relaxed-constexpr`，目标 flags 解析为 `-gencode=arch=compute_<major><minor><suffix>,code=sm_<...>`；具体算子在 `extra_cuda_cflags` 选择性加 `--use_fast_math`/`-use_fast_math`；`SGLANG_JIT_LOG_RESOURCE_USAGE` 追加 `-Xptxas=-v`（非 `is_hip_runtime()` 运行时） | 从运行时设备 capability 生成；MACA 下 `device_compiler_path()` 在 nvcc 不存在时回退 `$cuda_home/bin/cucc`（`sglang/python/sglang/kernels/jit/utils/compile/toolchain.py:97-109`） | 默认无 fast-math；逐算子 opt-in；`is_hip_runtime` 才剥离 fast-math（`loader.py:82-87`） | MACA 的 `is_hip_runtime()` 为假，fast-math 不会被剥离；`get_jit_cuda_arch` 的 target 来自 capability，与 `--offload-arch=xcoreNNNN` 语义不同 |
| mcPytorch `cpp_extension` / inductor | `USE_MACA` 时 `COMMON_MXCC_FLAGS = ['-DUSE_MACA','-DNV_ARCH_A100']`，`cuda_home` 回退 `$MACA_PATH/tools/cu-bridge`，编译器回退 `cucc`；无 capability 时 `arch_list=['8.0']` 生成 `-gencode=arch=compute_80,code=sm_80`；inductor 在 `config.cuda.enable_ptxas_info` 时加 `--keep --ptxas-options=--warn-on-local-memory-usage --ptxas-options=--warn-on-spills --resource-usage --source-in-ptx` | 默认 `sm_80` 兼容 gencode | 非 fast-math 默认；`config.cuda.use_fast_math` 才加 `--use_fast_math` | `--resource-usage`/`__warn-on-spills` 是 NVIDIA 路径语义，MACA 是否映射未知；`arch_list=['8.0']` 可能掩盖目标设备真实 ISA |
| mccl-nccl | `add_definitions("-O3 -w -lpthread -x maca -std=c++14 -mllvm -disable-args-check")` | `--offload-arch` 行被注释（`mccl-nccl/CMakeLists.txt:455-460`、`:534`） | 未声明 fast-math | C++14 与轮子要求的 C++17 不一致；`-disable-args-check` 放松参数校验，不能当通用安全性默认 |
| 独立 `cucc` 微基准 | 文档示例 `cucc -std=c++17 -arch=sm_80 -O3 ./softmax.cu -o softmax -lcudart`（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:432-438`）；环境还设置 `CUDA_PATH`、`CUCC_PATH`、`PATH`、`LD_LIBRARY_PATH`、`CUCC_CMAKE_ENTRY=2`（同文件 `:418-430`） | `-arch=sm_80` | 无 fast-math | 与框架 AOT 构建的 fast-math/no-NaN/igroup 等参数不同，单独测得的数值/性能不能直接代表线上 kernel |

## LLVM 后端 pass 开关与语义

以下开关均来自固定快照中的实际构建文件；除非备注引用源码注释，语义由名字与使用上下文推断，**没有在 mxcc 上做单开关消融**。

| `-mllvm` 开关 / 编译器选项 | 观察到的消费方 | 名称所指的变换/意图 | 工程含义与边界 |
|---|---|---|---|
| `-metaxgpu-inlinescope=50` / `=2` | flashattn setup/CMake；mcPytorch `cmake/public/cuda.cmake`（旧入口） | 控制内联范围阈值 | 值差 25 倍；不同阈值改变指令缓存压力与寄存器峰值，必须随 kernel 固定 |
| `-metaxgpu-disable-bsm-offset=0` | flashattn、mcFlashMLA、McFlashInfer JIT、mcoplib `utils.cmake` 把 `=1` 改写为 `=0`、vLLM `utils.cmake` 同样改写 | 注释：`#try to merge ldg/lds`（`flashattn/setup.py:184-185`） | 试图合并 global load 与 shared store 的地址偏移；改写逻辑说明工具链默认/上游 torch flags 可能为 `=1`，两边不一致会造成代码形态差异 |
| `-metaxgpu-enable-promote-kernel-arguments` | flashattn | 把 kernel 参数提升到寄存器/常量访问 | 减少参数栈访问；与 `-metaxgpu-const-KArgs-LDU=1` 常成对出现 |
| `-metaxgpu-const-KArgs-LDU=1` | flashattn | 常量 kernel 参数走 LDU 标量加载 | 依赖参数只读；改变参数后不可复用旧编译产物 |
| `-metaxgpu-LdgBSM-store-MD=0` | flashattn | ldg→BSM store 的 metadata 控制 | 关闭后可能改变 BSM 合并/别名假设；与 `disable-bsm-offset=0` 联动 |
| `-metaxgpu-enable-unorder-dispatch` | flashattn | 允许乱序发射/调度 | 提高 ILP，但可能加重寄存器压力与 barrier 周边调度风险 |
| `-metaxgpu-enable-gvn-loadclobber=false` | flashattn CMake | GVN 不把 load 视为 clobber 的优化开关关闭 | 保守别名/内存依赖，防错误删除 load；可能减少优化机会 |
| `-metaxgpu-disable-early-vector-combine=true` | flashattn CMake | 禁用过早向量合并 | 防止不合适的向量化破坏对齐/交错访问；增加指令数 |
| `-metaxgpu-llvm19-inline-max-bb=2000` | flashattn CMake | LLVM 19 内联基本块上限 | 指示构建基于较新 LLVM 方言；内核巨大时避免 inline 爆炸 |
| `-metaxgpu-preisel-simplifycfg=true` | flashattn CMake | pre-ISel 阶段运行 simplifycfg | 减 CFG，但可能改变寄存器分配结果 |
| `-metaxgpu-disable-licm=true` | McFlashInfer attention JIT（`flashinfer/jit/attention/pytorch.py:183-186`） | 禁用循环不变量外提 | 防止 LICM 把值拉长生命周期造成 spill；代价是重复计算/加载 |
| `-metaxgpu-igroup=true`、`-metaxgpu-igroup-config=B8` | McFlashInfer head_dim 192/128 JIT、vLLM GPTQ/AWQ/scaled_mm、mcoplib unit_test/mxbench/op/cv | 指令分组（igroup）与 B8 分组配置 | 面向特定 GEMM/attention 指令调度；对 elementwise kernel 无证据受益 |
| `-maxmregcount=128` | vLLM `q_gemm.cu`、`awq/gemm_kernels.cu` | 直接限制每线程 MTREG 上限 128 | 强制降到 128 可能提高驻留但诱发 spill；只对单文件启用说明是权衡结果 |
| `-metaxgpu-sched-select=metaxgpu-minreg` | sglang `fp4_indexer_maca.py`，注释“MACA minreg scheduling avoids spills introduced by the uniform skip branch” | 选择 min-register 调度策略 | 明确为规避 spill 的调度器选择；也可作为其它分支密集 kernel 的候选 |
| `-enable-tbaa=false`、`-metaxgpu-sink-gep=true`、`--metaxgpu-prefer-scsel=true`、`-metaxgpu-mmasched=true`、`-metaxgpu-internalize-symbols` | mcFlashMLA setup | 关闭 TBAA、下沉 GEP、偏好 select、MMA 调度、内部化符号 | 是一组联合优化；`internalize-symbols` 利于死代码消除/内联，可能影响符号可见性 |
| `-metaxgpu-GridDim-UseLdu` | mcoplib `cmake/utils.cmake:70-72`、vLLM `cmake/utils.cmake:108-110` | GridDim 使用 LDU 标量加载路径 | 两个仓都注入；可能减少特殊寄存器读取开销 |
| `-structurizecfg-skip-uniform-regions=true` | mcoplib/vLLM `cmake/utils.cmake` 在 `clear_cuda_arches` 追加；`clear_torch_arches` 会移除 | StructurizeCFG 跳过 uniform region | 与 torch 自带 `-mllvm` 清理逻辑配对；顺序/重复影响最终 flag 集 |
| `-misched-postra=true` | vLLM scaled_mm 文件 | 开启 post-RA 机器调度 | 只能在寄存器分配后重排，可调 ILP/延迟；需与 `-metaxgpu-igroup` 同看 |
| `-metaxgpu-combine-intrinsic-bfe=false` | mcoplib `unit_test/cpp`、`mxbench`、`op/cv` CMake | 禁止合并 bfe intrinsic | 防止 bfe 合并改变位域提取语义/寄存器压力；非全局 |
| `-disable-args-check` | mccl-nccl `CMakeLists.txt:458` | 关闭参数检查 | 性能/兼容取向；会放松参数错误检测，不能外推为框架级默认 |

## 寄存器上限、launch_bounds 与资源报告路径

**可验证的编译/资源诊断路径（按固定源码中的存在形式）**：

| 机制 | 源码位置 | 产生什么 | 在 MACA 上的已知/未知 |
|---|---|---|---|
| `--ptxas-options=-v` | `mcoplib/CMakeLists.txt:604`（仅 `sgl_kernel` target） | ptxas 风格寄存器/smem/spill 统计 | 仅该 target 打开；mxcc/cucc 是否输出同名报告未知 |
| `SGLANG_JIT_LOG_RESOURCE_USAGE=1` | `sglang/python/sglang/kernels/jit/utils/compile/loader.py:89-95` | 非 `is_hip_runtime()` 追加 `-Xptxas=-v`；`is_hip_runtime()` 追加 `-Rpass-analysis=kernel-resource-usage` | 注释显示按 nvcc/ptxas 路径设计；MACA 下走前者，输出由 ninja 日志捕获 |
| 日志重放过滤器 | `sglang/python/sglang/kernels/jit/utils/compile/ninja.py:180-202` | 只保留含 `ptxas info`、`spill`、`kernel-resource-usage` 的行 | `capture_output` 导致失败才回放；不开环境变量时报告被丢弃 |
| `--resource-usage` | `mcPytorch/torch/_inductor/codecache.py:3888-3898` | 与 `--keep`、`--ptxas-options=--warn-on-local-memory-usage`、`--warn-on-spills`、`--source-in-ptx` 同组 | 仅 `config.cuda.enable_ptxas_info=True`；该分支是通用 CUDA 路径，MACA 接受性未证实 |
| `-maxmregcount=128` | `vLLM-metax/CMakeLists.txt:251-255`、`:295-298` | 限制每线程 MTREG 数 | 与 CLI `--maxrregcount`/`--maxmregcount` 同义（见 [mxcc-cli-options-and-device-link](mxcc-cli-options-and-device-link.md)） |
| `-metaxgpu-sched-select=metaxgpu-minreg` | `sglang/python/sglang/kernels/ops/attention/dsv4/fp4_indexer_maca.py:49-102` | 选择 min-register 调度器 | 用于 arch87plus 的手工最优配置；其它配置未带该选项 |
| `__launch_bounds__(NT, MIN_BLOCKS)` | `mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:164-176`；`mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:207` | 告诉编译器每 block 线程数与最小驻留 block 数 | 与 `--Wno-maca-min-blocks-per-multiprocessor` 配对出现；警告被抑制不等于约束满足 |

**没有 `--resource-usage` 时如何闭环**：

1. 先检查实际构建命令：sglang 看 JIT 生成目录的 `build.ninja` 与缓存键参数；mcoplib/vLLM 看 `compile_commands.json`；flashattn 看 `setup.py` 生成的 `extra_compile_args`。
2. 让报告落盘/落日志：仅在可控环境设置 `SGLANG_JIT_LOG_RESOURCE_USAGE=1`（并强制重编，缓存命中没有编译输出）；mcoplib 只对 `sgl_kernel` target 有 `--ptxas-options=-v`，需要在其构建日志中找。
3. 读不到报告时，用静态数组与活值估算做上界筛查（见下一节），再通过改动单一配置做 A/B 验证；不要把估算值当作编译器实际寄存器数。

## fast-math 与数值一致性：跨构建链的隐式语义差异

`--use_fast_math` / `-use-fast-math` 改变的不只是速度，还包括除法和 NaN 语义。源码中有一条完整、可复核的案例：

- `mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:147-176` 注释说明：该 TU 以 `-use-fast-math` 编译，**所有**除法（字面量、`__fdiv_rn`、运行期除数、甚至 fp64）都被降为乘以 `fl(1/448)`；对约 54% 的 scale，结果与真实 IEEE 商相差 1 ulp，破坏与参考实现的逐位一致。
- 修复不是改用 `__fdiv_rn`，而是 Markstein 迭代：
  - `r = 1.0f / 448.0f`
  - `q0 = RN(abs_max * r)`
  - `e = fmaf(-q0, 448.0f, abs_max)`（FMA 精确余项）
  - `y_s = fmaf(e, r, q0) == RN(abs_max / 448.0f)`（对所有有限值；`±inf` 走普通乘积）
  - 源码 `:160-172` 记录 2.1e6 个值（含接近 FLT_MAX）探针验证。
- 紧接着 `:178-185` 用 `div = __builtin_mxc_rcpf(y_s)` 求逆；注释指出 `__builtin_mxc_rcpf` 在结果进入次正规时 flush 为 0，若写成 `448 * rcpf(absmax)` 会在 `absmax > ~8.5e37`（bf16 可达 3.4e38）静默把整组归零；把 `y_s` 作为参数使临界点远了 448 倍。
- `:179-182` 还记录 `__builtin_mxc_cvt_pk4_f32tof8` 在 >464 时非饱和并输出 `0x7f/0xff`（NaN），±inf/NaN 也输出 NaN；因此先 `fminf(fmaxf(f * div, -448), 448)`，且 `fmaxf` 在前会把 NaN 折到 `-448`。
- 反向用例：`mcoplib/op/vllm/moe/grouped_topk_kernels.cu:507-518` 说明该 target 构建**没有** `--use_fast_math`，普通 `1.0f / y` 会生成慢速 IEEE fdiv，所以显式写 `__frcp_rn(1.0f + __expf(-x))` 走硬件近似倒数。

| 构建链 / 文件 | fast-math | `-menable-no-nans` | 推论（源码/注释支持） |
|---|---|---|---|
| flashattn setup/CMake | 是（`--use_fast_math`） | 是（`-Xclang -menable-no-nans`，`flashattn/setup.py:180-189`） | 除法/NaN 语义不能与无 fast-math 版本逐位对齐 |
| McFlashInfer JIT | 是（`-use_fast_math`） | 是（`-Xclang -menable-no-nans`，`McFlashInfer/flashinfer/jit/core.py:138-151`） | 同上；JIT 与 AOT 对照时须固定这些 flag |
| mcoplib `sgl_kernel` / `sgl_grouped_gemm_cuda` | 是（`-use-fast-math` / `--use_fast_math`） | 否（该 target flags 未见） | fp8_quantize 的 Markstein 修复正是为这一 target 写 |
| mcoplib `_C` / `_moe_C` / `op` / lmdeploy | 未在 `target_compile_options` 显式开启；`MCOPLIB_GPU_FLAGS` 覆盖块无 fast-math | 否 | 与 `sgl_kernel` 同仓不同语义；跨 target 对照需先查命令 |
| vLLM-metax `_C` | 覆盖块无 fast-math（`vLLM-metax/cmake/utils.cmake:101-112`） | 否 | 与 mcoplib sgl 目标行为可能不同 |
| sglang JIT 默认 / 逐算子 | 默认目标 flags 无 fast-math（`sglang/python/sglang/kernels/jit/utils/arch.py:127-132`）；算子可传入 `--use_fast_math`/`-use_fast_math` | 由算子决定 | `loader.py:82-87` 只对 `is_hip_runtime()` 剥离，MACA 不剥离 |
| 独立 `cucc` 示例 | 否（示例只有 `-O3`） | 否 | 独立单测不能代表 AOT 量化 kernel 的除法/NaN 行为 |

## 硬件约束方程与执行流 / 编译诊断时序

**资源约束（源码可核对）**：

- 寄存器占用启发式（C500/C550，source-reported）：`StaticActiveWarp = min(floor(2048 / mtreg_per_wave), floor(800 / streg_per_wave))`；每 wave 上限 `256 MTREG / 104 STREG`；在 `streg=104` 时得 7 waves/PEU（硬件最大 8），这是保守上界推断，需编译器占用报告确认。详见 [c500](../../../metax/hardware/guides/c500.md) 与 [memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md)。
- 线程/寄存器粗估（C600-U）：`threads = num_warps × 64`（`c600u_triton_kernel_optimize.md:59-64`）；`regs_per_thread ≈ live_fp32_elements_per_thread + const`；`255 regs/thread` 是悬崖。示例：`TT=32, nw=1, cols=512` → `32×512/64 = 256 > 255` → spill 后带宽 157–339 GB/s（`:481`）。
- launch_bounds 甜点示例（C600-U fused_add_rmsnorm）：`NUM_REG × VEC_SIZE + const ≈ regs/thread`；`NT=128, NUM_REG=4` 实测 1257 GB/s，`NT=64, NUM_REG=8`（64 regs/thread 但单 warp 无法掩盖延迟）崩到 423 GB/s（`c600-optimization-guide.md:164-176`）。
- shared 预算：C500 64 KiB/AP、C600-U 128 KiB/AP（`c600-optimization-guide.md:43`）；`launch_bounds` 的 `MIN_BLOCKS` 与动态 shared、MTREG/STREG、warp 数需同时满足，否则编译警告被 `--Wno-maca-min-blocks-per-multiprocessor` 隐藏但驻留仍下降。

**编译/诊断单轮迭代时序（ASCII）**：

```text
[固定命令] 读取 setup.py / CMake / build.ninja 中的实际 flags
    │
    ├─► host pass ──► device pass (mxcc/cucc) ──► LLVM -mllvm metaxgpu passes
    │                                                   │
    │                                                   ├─ inline/scope, igroup, bsm, LICM, minreg...
    │                                                   ▼
    │                                            PTX/ISA + reg allocation
    │                                                   │
    │                         ┌─────────────────────────┴──────────────────────┐
    │                         ▼                                                ▼
    │             资源报告/警告(regs, spill, smem)                  反汇编/源码对照
    │                         │                                                │
    │                         └──────────────► 若 spill 或 occupancy 不足 ◄─────┘
    │                                            │
    │                                            ├─ 调 __launch_bounds__/MIN_BLOCKS
    │                                            ├─ 调 -maxmregcount / sched-select=minreg / 减少 live array
    │                                            └─ 重编、A/B、记录同一 shape 的带宽/延迟
    ▼
[核内重叠视角] 单轮迭代（典型 pipelined kernel，示意）
 GVM loads  : [load k+1]────────────┐
 BSM stores :      [store k→smem]───┤ (bsm-offset / ldg-lds merge 影响此处)
 Slot 2     :           [MMA/Vector compute k]─── (与 barrier/collective 争用)
 Barrier    :                [wait k+1]──[sync]──► [next iter]
 Collective :                     [mbarrier/arrive/wait]──► overlap window
```

> 说明：上方核内重叠为通用执行流示意，不是某一具体 kernel 的实测时序；本卡的重点是编译参数与资源报告的闭环。GVM/BSM/Slot 2/Barrier 的硬件口径见 [c500](../../../metax/hardware/guides/c500.md) 与 [maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)。

## Trick / 陷阱五问速记表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| `-mllvm -metaxgpu-disable-bsm-offset=0` | 尝试合并 ldg/lds，减少 BSM/地址指令 | 仅源码注释说明；与 `LdgBSM-store-MD`/`disable-early-vector-combine` 联动 | 不改浮点语义；可能改变 alias/调度假设 | 依赖 `=1` 行为或特定对齐时，合并可能失效/退化；未消融 | 编译器后端 |
| `-metaxgpu-enable-promote-kernel-arguments` + `-const-KArgs-LDU=1` | kernel 参数从内存/常量栈搬到寄存器/LDU，减少参数 load | 增加参数寄存器压力；只读假设 | 无直接精度影响 | 参数很多或 kernel 已高寄存器占用时可能加剧 spill | 编译器后端 |
| `-metaxgpu-igroup=true -igroup-config=B8` / `-misched-postra=true` | 改善 MMA/GEMM 指令分组与调度，提升 issue 效率 | 仅特定文件/形状验证；可能改变寄存器峰值 | 一般不改数值；指令重排需保持依赖 | elementwise/带宽受限 kernel 可能无收益或增 spill | 编译器后端 |
| `-metaxgpu-disable-licm=true` / `-metaxgpu-sched-select=metaxgpu-minreg` | 缩短 live range、降低寄存器峰值避免 spill | LICM 禁用会重复计算/加载；minreg 调度可能牺牲 ILP | 无直接数值语义 | 计算受限且无 spill 的 kernel 可能变慢；注意仅对特定分支有效 | 编译器后端 |
| `-maxmregcount=128` / `__launch_bounds__(NT, MIN_BLOCKS)` | 提高驻留 block/wave 数，掩盖延迟/barrier | 强制降寄存器会引发 local spill；`MIN_BLOCKS` 过高编译受限 | 不影响数学定义，但 spill 引入访存抖动 | 寄存器需求本来 >128 的 GEMM/attention 会崩；被 `--Wno-maca-min-blocks-per-multiprocessor` 掩盖警告 | 编译配置 / occupancy |
| `--use_fast_math` / `-use-fast-math` / `-Xclang -menable-no-nans` | 用硬件近似倒数/除法、去 NaN 分支，降指令数 | 除法误差 ~1 ulp（约 54% scale），NaN 被折叠/消除 | 破坏与 IEEE 参考的逐位一致；需 Markstein FMA 或显式 `__frcp_rn` 修正 | 量化/归一化/边界输入（NaN/±inf/接近 FLT_MAX）失效；与无 fast-math target 对照失败 | 数值语义 |
| `--ptxas-options=-v` / `SGLANG_JIT_LOG_RESOURCE_USAGE=1` / `--resource-usage` | 不省资源，提供 regs/spill/smem 可见性 | sglang 需强制重编且只过滤三类标记；MACA 下 ptxas 风格选项映射未验证 | 无 | 设了环境变量但命中 JIT cache 时没有报告；把 NVIDIA 选项当作 mxcc 保证 | 诊断 |
| 四目标 `--offload-arch=xcore1000 xcore1008 xcore1500 xcore1600` | 单包覆盖多代设备 | 编译时间/二进制体积 ×4；`xcore1600` 与 C600-U 对应关系仍有冲突 | 不同 arch 走不同内置函数/位宽实现，数值可能不同 | C600-U 用户把 xcore1500 当唯一目标会漏走 1600 分支；`xcore1610` 在 DCP 屏障单独出现 | 目标分派 |
| per-file `-maxmregcount` / igroup（vLLM GPTQ/AWQ） | 针对性改善量化 GEMM 占用/调度 | 只对 `q_gemm.cu`、`awq/gemm_kernels.cu`、scaled_mm 文件生效 | 无直接数值语义（除 spill 影响） | 推广到全部 `_C` 会使其它 kernel 变慢或编译受限 | 构建系统 |

## 源码证据（固定 HEAD）

| 固定 HEAD（40 位） | 仓库/文件:行段 | 说明 |
|---|---|---|
| `8f279843ce18cb5c1c9e695267e28060d0b6273c` | `flashattn/setup.py:167-205` | flashattn 扩展 flags、fast-math、metaxgpu pass 列表 |
| `8f279843ce18cb5c1c9e695267e28060d0b6273c` | `flashattn/CMakeLists.txt:66-100`、`flashattn/CMakeLists.txt:175-189` | cucc 编译器、CMake flags、xcore1000/1500 分派 |
| `82c9f1bbda344cef2d17c67e3f4de14b235e4959` | `mcFlashMLA/setup.py:109-112`、`mcFlashMLA/setup.py:390-426` | 按文件名后缀分派 xcore1000/1500，metaxgpu 调度/select 开关 |
| `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `McFlashInfer/flashinfer/jit/core.py:58-63`、`McFlashInfer/flashinfer/jit/core.py:137-162` | get_maca_arch 双目标与 JIT fast-math/no-NaN/bsm flags |
| `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `McFlashInfer/flashinfer/jit/attention/pytorch.py:183-194`、`McFlashInfer/flashinfer/jit/attention/pytorch.py:1063-1074` | attention LICM 禁用与 head_dim 192/128 igroup |
| `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/CMakeLists.txt:299-308`、`mcoplib/CMakeLists.txt:602-605`、`mcoplib/CMakeLists.txt:633-638` | `_C`/`sgl_kernel`/`sgl_grouped_gemm_cuda` flags 与四目标 |
| `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/cmake/utils.cmake:55-153` | `-metaxgpu-GridDim-UseLdu`、bsm-offset 改写、uniform regions、清理宏 |
| `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:137-205` | fast-math 除法、Markstein FMA、rcpf flush、clamp 与 cvt 注释 |
| `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/op/vllm/moe/grouped_topk_kernels.cu:507-518` | 无 fast-math target 的显式 `__frcp_rn`/`__expf` |
| `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:43-57`、`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:164-176`、`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:418-455` | C600-U 资源、launch_bounds 甜点、环境与单文件编译 |
| `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md:55-90`、`mcoplib/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md:145-157`、`mcoplib/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md:369-383`、`mcoplib/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md:466-484` | C600-U 寄存器/带宽/编译器限制/spill 悬崖 |
| `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/mcoplib/triton_rope_quant_insert_kernel.py:256-283`、`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:206-217` | per-tile 寄存器预算与 spill 负例 |
| `1c1ca8ba367ba7ff3032870c30fd197926164d1f` | `sglang/python/sglang/kernels/jit/utils/compile/loader.py:82-115`、`sglang/python/sglang/kernels/jit/utils/compile/ninja.py:173-202` | JIT fast-math 剥离条件、资源报告注入与过滤 |
| `1c1ca8ba367ba7ff3032870c30fd197926164d1f` | `sglang/python/sglang/kernels/jit/utils/compile/toolchain.py:74-109`、`sglang/python/sglang/kernels/jit/utils/arch.py:26-38`、`sglang/python/sglang/kernels/jit/utils/arch.py:109-132`、`sglang/python/sglang/kernels/jit/utils/arch.py:172-181` | maca_home/cucc 解析、target flags、PDL 关闭 |
| `1c1ca8ba367ba7ff3032870c30fd197926164d1f` | `sglang/python/sglang/kernels/ops/attention/dsv4/fp4_indexer_maca.py:49-102` | minreg 调度选项与手工最优配置 |
| `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `vLLM-metax/CMakeLists.txt:251-306`、`vLLM-metax/CMakeLists.txt:359-364` | 逐文件 maxmregcount/igroup/misched-postra |
| `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `vLLM-metax/cmake/utils.cmake:95-124` | GPU_FLAGS 覆盖、GridDim-UseLdu、uniform regions |
| `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `vLLM-metax/setup.py:188-192` | `cmake_maca` 与 `-DUSE_MACA=1` |
| `eda08b2f4982b7009704c3d53bdcacfa402e74cb` | `mcPytorch/torch/utils/cpp_extension.py:2634-2674`、`mcPytorch/torch/utils/cpp_extension.py:2886-2930`、`mcPytorch/torch/utils/cpp_extension.py:3207-3224` | 无 capability 默认 sm_80、USE_MACA flags、nvcc→cucc 回退 |
| `eda08b2f4982b7009704c3d53bdcacfa402e74cb` | `mcPytorch/torch/_inductor/codecache.py:3888-3906` | `--resource-usage`/warn-on-spills/warn-on-local-memory-usage 路径 |
| `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `mccl-nccl/CMakeLists.txt:455-460`、`mccl-nccl/CMakeLists.txt:534` | `-x maca -mllvm -disable-args-check` 与注释掉的 offload-arch |
| `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/docs/build_summary.md:273-292` | 单次 cmake_maca 配置、四目标与逐文件优化说明 |

## 未决问题与验证边界

- **未运行任何 mxcc/cucc 编译**：本卡所有 `-mllvm -metaxgpu-*` 的语义来自源码名称、相邻注释与使用位置，未做单开关消融；不能把“开了某 flag”当作已验证收益。
- **`--resource-usage` / ptxas 风格报告在 MACA 上的行为未知**：源码中它们只出现在 mcPytorch inductor（通用 CUDA 分支）、mcoplib `sgl_kernel`（`--ptxas-options=-v`）和 sglang JIT（`-Xptxas=-v`，`is_hip_runtime()` 才走 `-Rpass-analysis`）；mxcc/cucc 是否接受这些选项、输出格式是否相同，均未在目标工具链验证。
- **fast-math 的精确影响随工具链版本变化**：`fp8_quantize_kernel.cu` 的 54% / 1 ulp / 2.1e6 值探针记录是来源中的测量描述，没有在本仓重跑；不同 mxcc 版本的除法降级策略可能变化，需对关键量化/归一化算子做逐位对照。
- **C600-U 目标未闭合**：固定快照里 mcoplib 同时发 `xcore1000/1008/1500/1600`；`xcore1600` 与 C600-U 的绑定、以及 `xcore1610`（仅在 sglang `dcp_peer_merge_maca.py` 的 barrier 编译命令出现）的关系仍无主机验证。详见 [c600u-software-evidence](../../../metax/hardware/guides/c600u-software-evidence.md) 与 [compiler-targets](../../../metax/hardware/guides/compiler-targets.md)。
- **资源口径存在源内冲突**：mcoplib C600 guide 写 64K 32-bit/AP、255/thread；C500 硬件卡记录 131072×32-bit/AP、每 wave 256 MTREG/104 STREG；C600-U 文档写 128 KB shared/AP 但 AP 报告 28/32/64 三种口径。本卡只用它们做量级诊断，不作容量裁决；详见 [hardware-conflict-register-and-verification-plan](../../../metax/hardware/guides/hardware-conflict-register-and-verification-plan.md)。
- **参数复制风险**：`-metaxgpu-igroup-config=B8`、`-maxmregcount=128`、`-metaxgpu-disable-bsm-offset=0` 等均只在特定文件/形状上出现；跨 kernel、跨 target 复制前需重新做资源报告 + 数值/性能 A/B。

## 相关卡

- [mxcc-cli-options-and-device-link](mxcc-cli-options-and-device-link.md)：CLI 选项、`--maca-link`、`--maxrregcount`/`--maxsregcount` 与 fast-math 默认值。
- [compiler-targets](../../../metax/hardware/guides/compiler-targets.md)：`--offload-arch`、`__MACA_ARCH__` 与 compute capability 的轴拆分。
- [register-budgeting](../optimizations/register-budgeting.md)：寄存器预算与 occupancy 的优化决策。
- [maca-environment-and-build-vars](maca-environment-and-build-vars.md)：`MACA_PATH`/`CUCC_PATH`/`CUCC_TARGETS` 与构建命令链。
- [mcoplib-out-of-tree-aot-build-and-mma-layout](mcoplib-out-of-tree-aot-build-and-mma-layout.md)：mcoplib 外部 AOT 构建与 MMA 布局。
