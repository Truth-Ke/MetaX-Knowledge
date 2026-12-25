---
type: Guide
title: 'mcoplib 无 CMake 树外 AOT 构建/加载与 __builtin_mxc_mma_16x16x16bf16 片段布局'
description: C550-PL 上不依赖 CMake、不改共享 site-packages 的单 kernel 树外 AOT 路径：cu-bridge nvcc + PyTorch cpp_extension/Ninja、TORCH_EXTENSION_ENABLE_XC1500_COMPILE=1 与 4 个 --offload-arch、约 29–36 s 构建、TORCH_LIBRARY_FRAGMENT(sgl_kernel,m) 的 import 顺序、pybind/METH_FASTCALL 与 /proc/self/maps 驻留证明、CMakeLists.txt:604 -use-fast-math 精度分歧，以及 wave-64 lane→A/B/C 的 MMA fragment 映射、stride-36 bank-conflict 修复（1.03x→1.40x）与 4.77e-7 探针残差。
tags:
- task.implementation
- task.integration
- task.validation
- topic.compilation
- topic.operators
- topic.data_movement
- topic.precision
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
local_only: true
verification:
  level: unverified
  method: none
  scope_checked: true
  summary: 构建命令、MMA 片段映射、bank-conflict 修复与探针残差来自内部 C550 算子调优经验档案及公开 mcoplib/sglang 源码核对；C550 构建耗时与性能数字未由本仓在物理硬件上复跑。
sources:
- key: exp-extend-p90
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/03_extend_attention_long_p90.md#L8-L24
  locator: 03_extend_attention_long_p90.md
  role: evidence
- key: exp-verify-splitkv
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/04_verify_splitkv.md#L7-L25
  locator: 04_verify_splitkv.md
  role: evidence
- key: mt-cmake-arch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L300-L309
  locator: CMakeLists.txt
  role: constraint
- key: mt-cmake-fastmath
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L598-L606
  locator: CMakeLists.txt
  role: constraint
- key: mt-cmake-grouped-fastmath
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L630-L636
  locator: CMakeLists.txt
  role: constraint
- key: mt-fragment-sglang
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/common_extension.cc#L18-L30
  locator: op/sglang/csrc/common_extension.cc
  role: implementation
- key: mt-fragment-flash
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/flash_extension.cc#L18-L30
  locator: op/sglang/csrc/flash_extension.cc
  role: implementation
- key: mt-utils-arrive
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/utils.cuh#L140-L150
  locator: kernel/utils.cuh
  role: implementation
- key: mt-utils-builtins
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/utils.cuh#L184-L215
  locator: kernel/utils.cuh
  role: implementation
- key: mt-gdn-mma
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/chunk_gated_delta_rule_fwd_h_native.cu#L660-L680
  locator: op/chunk_gated_delta_rule_fwd_h_native.cu
  role: example
- key: mt-sparse-attn
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/attention/sparse_attention_generated.cuh#L200-L230
  locator: op/sglang/csrc/attention/sparse_attention_generated.cuh
  role: example
- key: sgl-maca-compat
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/include/sgl_kernel/maca_compat.h#L1-L11
  locator: python/sglang/kernels/jit/include/sgl_kernel/maca_compat.h
  role: header
aliases:
- mcoplib-c550-out-of-tree-aot
- mcoplib-no-cmake-cpp-extension-build
- torch-extension-enable-xc1500-compile
- mxc-mma-16x16x16bf16-fragment
- mctriton-mma-lane-fragment-layout
- c550-stride36-shared-bank-conflict
- torch-library-fragment-sgl-kernel
- mctriton-aot-fast-math-divergence
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
constraints:
- 本卡构建配方只在 C550-PL 的 xcore1000 运行时镜像与 MACA cu-bridge 工具链上验证；换工具链、torch/mcoplib 版本或目标 arch 后必须重建并重跑数值/驻留证明。
- 树外 AOT .so 不得在 CUDA Graph capture 内首次加载或首次分配；必须先在 capture 外 prewarm，并保留精确 Triton fallback。
- MMA builtin `__builtin_mxc_mma_16x16x16bf16` 的 lane→fragment 索引是架构级硬约束；在 C500/C550 以外或其他 warp size 目标上必须先重跑 basis probe，不得沿用本卡映射。
claims:
- id: aot-build-without-cmake
  kind: code
  section: 无 CMake 的树外构建链
  scope:
    platforms:
    - c550
  evidence:
  - exp-extend-p90
  - exp-verify-splitkv
  - mt-cmake-arch
  - sgl-maca-compat
  locator: 03_extend_attention_long_p90.md#L22-L23; 04_verify_splitkv.md#L23-L24; mcoplib/CMakeLists.txt:300-309
  note: C550-PL 容器无 cmake、也无 cmake Python 模块，但有 ninja 1.11.1、g++ 11.4、mxcc 1.0.0 与 cu-bridge wrapper（nvcc/cucc/gnu）。树外单 kernel AOT 以 TORCH_EXTENSION_ENABLE_XC1500_COMPILE=1 MAX_JOBS=4 运行 torch.utils.cpp_extension.load（经 Ninja 驱动 cu-bridge nvcc/gnu），extra_cflags=-O3、extra_cuda_cflags=-O3 + --offload-arch=xcore1000/xcore1008/xcore1500/xcore1600；extend GQA 构建 35.82 s，verify stage1/stage2 重建 29–36 s；不写 site-packages 或共享树。cu-bridge 接受 MACA AOT/JIT 的 __grid_constant__ 兼容定义，内核无需为移植重写 CUDA 限定符。
- id: fastmath-precision-divergence
  kind: code
  section: "CMake 构建的 `-use-fast-math` 分歧"
  scope:
    platforms:
    - c550
  evidence:
  - exp-verify-splitkv
  - mt-cmake-fastmath
  - mt-cmake-grouped-fastmath
  locator: 04_verify_splitkv.md#L23-L24; mcoplib/CMakeLists.txt:598-606,630-636
  note: 树外 standalone build.ninja 无 fast-math 标志，verify stage1/stage2 在该构建上通过 FP64 包络与差分（stage1 24 例 max_abs out 3.5763e-7、LSE 9.5367e-7，非全部 bitwise；raw==op==hot bitwise）。而 mcoplib 的 sgl_kernel CMake target 在 CMakeLists.txt:604 传 -use-fast-math，sgl_grouped_gemm_cuda 在 :634 传 --use_fast_math。把新 .cu 并入 sgl_kernel 前必须为这些源文件加 source-specific no-fast-math 选项，或在 fast-math 构建上重跑 FP64/golden/差分门禁，不能默认数值等价。
- id: load-registration-order
  kind: code
  section: 加载顺序、注册与 .so 驻留证明
  scope:
    platforms:
    - c550
  evidence:
  - exp-extend-p90
  - exp-verify-splitkv
  - mt-fragment-sglang
  - mt-fragment-flash
  locator: 03_extend_attention_long_p90.md#L22-L24; 04_verify_splitkv.md#L23-L25; mcoplib/op/sglang/csrc/common_extension.cc:21-30; mcoplib/op/sglang/csrc/flash_extension.cc:21-30
  note: 树外 binding 通过 TORCH_LIBRARY_FRAGMENT(sgl_kernel, m) 把 op 注册进 sgl_kernel 命名空间（与 mcoplib common_extension.cc/flash_extension.cc 同模式），但这要求加载前先 import sgl_kernel 让命名空间/fragment 已存在，然后再 torch.ops.load_library(so) 或 importlib spec_from_file_location；每个 op 同时导出 pybind raw 入口、prepare/plan 句柄入口与 CPython METH_FASTCALL hot 入口（verify stage2 raw 5.96 us vs hot 5.20 us），并断言 torch-op == raw == hot bitwise。驻留证明用 /proc/self/maps 解析 .so 路径并核对声明 sha256，结合 loaded_module_proof 记录包/设备/无 sglang 导入与模块哈希；首次加载只允许在 capture 外，prewarm 后再捕获。
- id: mma-builtin-fragment-layout
  kind: experiment
  section: "`__builtin_mxc_mma_16x16x16bf16` 的 lane 片段映射"
  scope:
    platforms:
    - c550
  evidence:
  - exp-extend-p90
  - exp-verify-splitkv
  - mt-gdn-mma
  - mt-sparse-attn
  - mt-utils-builtins
  locator: 03_extend_attention_long_p90.md#L22-L23; 04_verify_splitkv.md#L23-L24; mcoplib/kernel/utils.cuh:205-215
  note: 在 C550 上 __builtin_mxc_mma_16x16x16bf16 降为 llvm.mxc.mma.f32.16x16x2bf16；one-hot basis probe 实测（max_err 4.77e-7）wave64 lane t：r=t%16、g=t/16，A 第 j 槽=A[m=r,k=4g+j]，B 第 j 槽=B[k=4g+j,n=r]，C 第 i 槽=C[m=4g+i,n=r]。注意 C 的 m 索引使用同组 i，而 A/B 的 k 共享 4g+j；每个 lane 持有 4 个 bf16（A/B）或 4 个 fp32（C），对应 vector_size(8)/vector_size(16) 类型。QK 取 A=K（16 keys×D）、B=Q（D×16 queries）；PV 取 A=V^T（D×16 keys）、B=P（16 keys×16 queries）。
- id: mma-shared-layout-and-pipeline
  kind: experiment
  section: Shared 布局、bank conflict 与异步流水
  scope:
    platforms:
    - c550
  evidence:
  - exp-extend-p90
  - mt-utils-arrive
  - mt-utils-builtins
  - mt-sparse-attn
  locator: 03_extend_attention_long_p90.md#L9-L10,22-23; mcoplib/kernel/utils.cuh:140-150,184-215
  note: C550 extend GQA AOT 最终 v5 使用 8-wave/512-thread CTA（2 个 GQA query head × 64 query rows 共享 1 个 KV head）、BN=32 KV tile（16 KB K + 16 KB V shared）、packed K layout block^(key&7) 与 XOR-swizzled V rows；P shared 行 stride 补到 36 bf16（64 B 对齐 + 分散 bank），仅此 bank-conflict 修复把 p32768 从 1.03x 提到 1.40x。配合 __builtin_mxc_bsm_bpermute 直接 shuffle、__builtin_exp2f、__builtin_mxc_cvt_pk_f32tobf16、谓词化 async ldg128 与 B1 后延迟 arrive/store_k、B2 后 store_v，得到 242 MTREG/52 STREG/0 spill/43008 B shared、staticMaxWarps/PEU 2。
---

# mcoplib 无 CMake 树外 AOT 构建/加载与 MMA 片段布局

当一个算子需要绕过编译器前端上限（例如在 C550 上做 8-wave GQA extend attention 或 split-KV verify 的 D/2-split PV）时，最轻量的落地方式不是完整 mcoplib CMake 构建，而是**单 translation unit 的树外 AOT .so**：用 PyTorch MACA 的 `cpp_extension` + Ninja 调 cu-bridge `nvcc`，产出仅属于当前任务的共享库，再以 `sgl_kernel` fragment 的方式注册进 PyTorch dispatcher。与此同时，手写 MACA C++/CUDA kernel 的性能与正确性几乎都卡在 `__builtin_mxc_mma_16x16x16bf16` 的寄存器片段布局和 shared memory bank 布局上。

本卡分两部分：前半是构建、加载、注册与驻留证明；后半是该 MMA builtin 的 lane→A/B/C 索引、共享布局、bank-conflict 修复与流水原语。相关工具链细节见 [mxcc CLI](../guides/mxcc-cli-options-and-device-link.md)、[MACA builtins](maca-builtins.md)、[CUDA C++ on MACA](cuda-cpp-maca.md)，Split-KV 的 split policy/workspace 契约见 [C550 Split-KV verify 与 extend-attention 契约](../optimizations/c550-splitkv-verify-and-extend-attention-contracts.md)。

## 无 CMake 的树外构建链

### 工具链前提与命令

C550-PL 任务容器没有 `cmake` 可执行文件，也没有 `cmake` Python 模块；完整 mcoplib 构建会编译数十个 kernel 并安装到共享 site-packages，既不可行也不允许。可用组件为 Ninja 1.11.1、g++ 11.4、`mxcc` 1.0.0 与 `/opt/maca/tools/cu-bridge/bin/{nvcc,cucc,gnu}`。MACA 版 `torch.utils.cpp_extension` 已被 patch 成调用 cu-bridge wrapper，并注入 `-DUSE_MACA -DNV_ARCH_A100`。

```bash
# 1) 构建脚本内部设置 arch 环境，再调 torch.utils.cpp_extension.load
TORCH_EXTENSION_ENABLE_XC1500_COMPILE=1 MAX_JOBS=4 \
  /opt/conda/bin/python tests/build_mcoplib_aot.py --build-dir mcoplib_aot/build

# 2) 等价的最小 load 参数（脚本实际使用）
# load(
#   name="verify_splitkv_maca_aot",
#   sources=[binding.cpp, kernel.cu],
#   build_directory=...,
#   extra_cflags=["-O3", "-I" + src_dir],
#   extra_cuda_cflags=[
#       "-O3",
#       "--offload-arch=xcore1000", "--offload-arch=xcore1008",
#       "--offload-arch=xcore1500", "--offload-arch=xcore1600",
#   ],
# )

# 3) 单 TU 资源统计（不依赖完整构建）
/opt/maca/tools/cu-bridge/bin/nvcc -O3 -std=c++17 --offload-arch=xcore1000 \
  --resource-usage -I/opt/maca/include -I/opt/maca/tools/cu-bridge/include \
  -Isolution/mcoplib_aot -c solution/mcoplib_aot/extend_attention_gqa.cu
```

| 构建项 | 观测值 | 说明 |
|---|---|---|
| 环境变量 | `TORCH_EXTENSION_ENABLE_XC1500_COMPILE=1` | 让 MACA PyTorch 默认追加 `--offload-arch=xcore1000 --offload-arch=xcore1500`；仍需显式列出全部 4 个 arch 以覆盖 1008/1600 |
| 并行度 | `MAX_JOBS=4` | 4 个 arch × 单 TU；避免占满共享主机 CPU |
| 目标架构 | `xcore1000/xcore1008/xcore1500/xcore1600` | 与 `mcoplib/CMakeLists.txt:300-309` 的 `_C` target 架构列表一致；容器设备探测可能报 `xcore1004`，编译四 arch 后在目标 GPU 正常加载 |
| C++ 标准 / 优化 | `-O3`、`-std=c++17`（`nvcc` 默认流程） | host binding 与 device code 都开 `-O3` |
| 构建耗时 | extend GQA 35.82 s；verify stage1/stage2 29–36 s | 含四 arch 编译 + host link；重编单文件约 30 s 量级 |
| 输出与布局 | `mcoplib_aot_build/extend_attention_gqa_aot.so` 或 `mcoplib_aot/build/verify_splitkv_maca_aot.so` | 写入任务自有 build dir；不改 site-packages / 共享 staging |
| 冷启动 | fresh process `import torch` ~4.1 s、`import sgl_kernel` ~7.3 s、`load_library` ~1.7 ms | 首次 `.so` 加载本身很便宜，主要开销是导入框架 |

```text
树外 AOT 数据流
  kernel.cu + binding.cpp + *.h
        │
        ├─ cu-bridge nvcc (xcore1000/1008/1500/1600) ──┐
        └─ cu-bridge gnu  (host binding) ──────────────┤
                                                       ▼
                                               Ninja link (.so)
                                                       │
                                       import sgl_kernel  (先建立 fragment 命名空间)
                                                       │
                                  torch.ops.load_library / spec_from_file_location
                                                       │
                                   torch.ops.sgl_kernel.<op>  +  pybind raw/prepare/hot
                                                       │
                                     /proc/self/maps 驻留核对 + loaded_module_proof
```

### CMake 构建的 `-use-fast-math` 分歧

树外构建与正式 mcoplib 构建并不完全等价。`mcoplib/CMakeLists.txt:604` 对 `sgl_kernel` target 的 CUDA 编译传入 **`-use-fast-math`**，而 `sgl_grouped_gemm_cuda` target 在 `:634` 传 `--use_fast_math`：

```cmake
# mcoplib/CMakeLists.txt:603-605 (sgl_kernel)
$<$<COMPILE_LANGUAGE:CUDA>:--ptxas-options=-v --expt-relaxed-constexpr  -use-fast-math  -DTORCH_API_INCLUDE_EXTENSION_H >
$<$<COMPILE_LANGUAGE:CUDA>: -DMCOPLIB_ENABLE_BF16 -DMCOPLIB_ENABLE_F16 ... --offload-arch=xcore1000  --offload-arch=xcore1008 --offload-arch=xcore1500 --offload-arch=xcore1600>

# mcoplib/CMakeLists.txt:634 (sgl_grouped_gemm_cuda)
$<$<COMPILE_LANGUAGE:CUDA>:--use_fast_math --offload-arch=xcore1000 ...>
```

cu-bridge `nvcc` 接受 `-use-fast-math`。但 `torch.utils.cpp_extension.load` 生成的 standalone `build.ninja` **没有 fast-math**；内部 C550 证据的 FP64 包络、差分测试、unit 数值（stage1 24 例 `max_abs out 3.5763e-7`、`LSE 9.5367e-7`，并非全部 bitwise；raw==hot==torch-op bitwise）全部是在无 fast-math 的 `.so` 上收集的。

| 构建路径 | fast-math | 数值证据归属 | 合入正式 CMake 前必须做 |
|---|---|---|---|
| standalone `cpp_extension` + Ninja | 无（已核对 build.ninja） | 当前 unit / FP64 / golden / 差分门禁 | 可保留同源数值声明 |
| mcoplib `sgl_kernel` CMake | `-use-fast-math` | 未在该构建上验证本卡算子的 exp/log/舍入路径 | 给该 `.cu` 加 source-specific 禁用 fast-math 选项，或在 fast-math 构建上重跑 FP64/golden/unit/差分门禁 |
| `sgl_grouped_gemm_cuda` CMake | `--use_fast_math` | 同上 | 同上；不要把 grouped target 的标志误当成等价 |

**停止条件**：若某次数值声明来自 standalone `.so`，却要部署到带 `-use-fast-math` 的 `sgl_kernel`，在没有重跑数值门禁前不得声称“数学等价”“bitwise 不变”或沿用原 max_abs 门限。

## 加载顺序、注册与 .so 驻留证明

### `TORCH_LIBRARY_FRAGMENT(sgl_kernel, m)` 与顺序约束

mcoplib 把 sglang 侧算子统一注册进 `sgl_kernel` 命名空间；多个编译单元的 binding 文件各自声明同一个 fragment（例如 `common_extension.cc:21` 与 `flash_extension.cc:21` 都以 `TORCH_LIBRARY_FRAGMENT(sgl_kernel, m)` 开头）。树外 `.so` 采用同样模式：

```python
import sgl_kernel                      # 1) 必须先让 sgl_kernel fragment 命名空间存在
import torch
torch.ops.load_library(so_path)        # 2) 或 importlib.util.spec_from_file_location + loader
assert hasattr(torch.ops.sgl_kernel, "verify_splitkv_merge_stage2")
```

| 顺序 / 步骤 | 正确做法 | 错误现象与后果 |
|---|---|---|
| 1 | 先 `import sgl_kernel` | 先 load `.so` 或未导入 `sgl_kernel` 时，fragment 注册可能找不到命名空间/只注册到未初始化表，`hasattr(torch.ops.sgl_kernel, op)` 为 False |
| 2 | `torch.ops.load_library(so)` 或 `spec_from_file_location` | 路径写错/缺失时不要吞掉异常后仍声明 op 可用；应保持 `_AOT_RAW=None` 并走精确 fallback |
| 3 | 检查 `OP_REGISTERED True`（build 脚本或加载后断言） | 只看到 `.so` 文件存在不等于 op 已注册 |
| 4 | 断言 `torch.ops.sgl_kernel.<op>` == pybind `raw` == `METH_FASTCALL hot` bitwise | 只测 raw 入口会漏掉 fastcall 参数解析/默认值差异 |
| 5 | `/proc/self/maps` 核对 `.so` 确实映射到当前进程 | 只记录路径与 sha256 可能记录到“磁盘上存在但进程未加载”的旧文件 |

### pybind raw / prepare / `METH_FASTCALL` hot 三层入口

C550 的 AOT binding 在 C++ 侧暴露三层入口，针对不同调用成本与测试需求：

| 入口 | 参数形态 | 典型用途 | 关键约束 |
|---|---|---|---|
| `*_raw`（pybind） | 完整显式参数（如 stage2 21 参、stage1 19 参） | 单元测试、差分测试、profiling 基准 | 每次调用都走 pybind 转换与参数解包 |
| `*_prepare` | 一次性返回 plan/config 句柄 | 在热路径前缓存不可变配置（网格、分块、workspace plan） | 不得在 capture 内做首次 prepare/分配 |
| `*_hot`（CPython `METH_FASTCALL`） | 固定个数位置参数（如 11 参：handle + 指针/标量/stream） | 生产热路径每次调用 | 必须与 `raw`/`torch.ops` 入口 bitwise 一致；raw 5.96 us vs hot 5.20 us 的差值说明参数绑定不可忽略 |

### `/proc/self/maps` 驻留证明与 loaded_module_proof

仅记录磁盘 sha256 不足以证明实际执行了树外 `.so`。驻留检查读取 `/proc/self/maps`，逐行取末列为 `.so` 或含 `.so.` 的映射路径，过滤到 `/opt/maca`、`/opt/conda/lib/python`、`mcoplib`、`triton`、`torch` 与任务自己的 `*_aot.so`，再核对：

```python
so_name = "extend_attention_gqa_aot.so"
loaded = [ln.split()[-1] for ln in Path("/proc/self/maps").read_text().splitlines()
          if len(ln.split()) >= 6 and ln.split()[-1].endswith((".so",)) or ".so." in ln]
residency_ok = any(Path(x).name == so_name for x in loaded)
```

更完整的证明由 `loaded_module_proof` 汇总：任务源码、baseline、candidate、`.so`/CUDA/H/binding 的 sha256，运行时包版本（torch/triton/mctlassex/mcoplib 等），设备属性、`mx-smi` 状态、是否导入 sglang，以及 `aot_extension_loaded_and_present`。**验证原则**：磁盘哈希、进程 maps 驻留、op 注册标志、数值探针四者相互独立，缺一不可。

## `__builtin_mxc_mma_16x16x16bf16` 的 lane 片段映射

### 降级与实测结果

C550（xcore1000/xcore1008，capability 80）上 `__builtin_mxc_mma_16x16x16bf16` 降为 `llvm.mxc.mma.f32.16x16x2bf16`。公开 mcoplib 源码大量直接使用该 builtin（`kernel/utils.cuh:211-215` 宏定义、`op/chunk_gated_delta_rule_fwd_h_native.cu:673` 的 GDN chunk 投影、`op/sglang/csrc/attention/sparse_attention_generated.cuh:205` 的 attention 分数 MMA），真实生产 kernel 也以 `float32x4 acc_s` 与 `bfloat16x4_vec` 作为操作数/累加器类型。

内部 C550 上以 one-hot basis + marker 编码的 MMA probe 实测（最大残差 `4.77e-7`，属 FP32 累加舍入范围）得到如下 **wave-64 lane 索引公式**：

```text
wave = 64 lanes, lane t ∈ [0, 64)
  r = t % 16          (0..15)
  g = t / 16          (0..3)

A fragment (bf16x4, 4 个 bf16 槽 j=0..3):  A_slot[j] = A[m = r,     k = 4*g + j]
B fragment (bf16x4, 4 个 bf16 槽 j=0..3):  B_slot[j] = B[k = 4*g + j, n = r]
C fragment (f32x4,  4 个 fp32 槽 i=0..3):  C_slot[i] = C[m = 4*g + i, n = r]
```

注意三组映射中 `r`/`g` 与 `i`/`j` 的角色不对称：**A 的 row 由 `r` 决定、k 由 `4g+j` 决定；B 的 k 由 `4g+j`、col 由 `r` 决定；C 的 row 由 `4g+i`、col 由 `r` 决定**。把 A/B 的 `i/j` 与 C 的 `i` 混用会得到“编译成功但数值错位”的输出（例如把 C 的 row 当作 `r`，或把 B 的 k 写成 `4r+j`）。

| 用途 | A 操作数 | B 操作数 | C 输出 | 行/列语义 |
|---|---|---|---|---|
| QK^T 分数 | K tile：16 keys × D 维（`m`=keys） | Q tile：D 维 × 16 queries（`n`=queries） | score tile：keys × queries | score 的 key 为 `key_tile*16 + 4g+i`，query 为 `q_tile*16 + r` |
| PV 累加 | V^T：D 维 × 16 keys（`m`=D、`k`=keys） | P：16 keys × 16 queries（`k`=keys、`n`=queries） | O tile：D × queries | 与 QK 的转置方向配套，避免额外 shared transpose |

### 寄存器类型与实现提示

```cpp
using bf16x4 = short  __attribute__((__vector_size__(4 * sizeof(short))));   // 4 x bf16 = 8 B
using f32x4  = float  __attribute__((__vector_size__(4 * sizeof(float))));   // 4 x f32 = 16 B

__global__ void mma_probe_kernel(const uint16_t* A, const uint16_t* B, float* C, int nblk) {
  const int b = blockIdx.x, lane = threadIdx.x;
  const size_t off = (size_t)b * 256 + (size_t)lane * 4;   // 64 lanes x 4 slots
  bf16x4 a  = *reinterpret_cast<const bf16x4*>(A + off);
  bf16x4 bb = *reinterpret_cast<const bf16x4*>(B + off);
  f32x4  zero = (f32x4){0.f, 0.f, 0.f, 0.f};
  f32x4  c = __builtin_mxc_mma_16x16x16bf16(a, bb, zero);
  *reinterpret_cast<f32x4*>(C + off) = c;
}
```

- 一个 16×16×16 MMA 吃掉 64 lane × 4 bf16 A + 4 bf16 B，并产出 64 lane × 4 f32 C（共 256 个 C 元素 = 16×16，每个 lane 拿 4 个）。
- probe 用 `uint16_t` 位模式装入 bf16（`A.shape == [n, 64, 4]`、`blockDim=64`），对 256 个 one-hot 输入与 marker 编码分别求 A/B/C 的行组、列组与 k 类，才能唯一确定上述公式；只看最终数值或只测一个非零 tile 无法区分多组索引置换。
- 公开 `kernel/utils.cuh` 把 `mma_16x16x16bf16(a_reg, b_reg, c_reg)` 定义为 `c_reg = __builtin_mxc_mma_16x16x16bf16(a_reg, b_reg, c_reg)`，输入 C 为累加起点；若要 `C = A·B` 而非 `A·B + C`，传入全零 `f32x4`。

## Shared 布局、bank conflict 与异步流水

### BN=32 KV tile 与 stride-36 P 布局

C550 的 GQA extend AOT kernel 以 8-wave（512 thread）CTA 组织：2 个 GQA query head × 64 query rows 共享 1 个 KV head；每 CTA 的 KV tile 为 `BN=32`，shared 中放置约 16 KB K + 16 KB V（总计 43008 B，仍在 64 KiB limit 内、`staticMaxWarps/PEU = 2`，即每 AP 1 个 512-thread CTA）。关键布局选择：

- **K packed layout**：以 `block ^ (key & 7)` 做 XOR swizzle，避免按 key 行访问 shared 时落到同一 bank。
- **V XOR-swizzled rows**：V 行也做 XOR 排列，配合按 D 分半（`D/2`）的 PV 读取以收窄共享占用。
- **P row stride = 36 bf16**：P 是 softmax 概率矩阵（tile 行宽 32 bf16）。逻辑行宽 32 bf16 = 64 B；实现把每行补齐到 **36 bf16**（72 B），既保持 b64 对齐，又让相邻行的起始 bank 错开，消除 P 写入/读取的 bank conflict。内部 C550 消融记录：**仅此 stride-36 修复，把 p32768 行从 1.03x 提升到 1.40x**；其他 tile/流水改动在该修复前都掩盖在 bank conflict 之下。
- **无 spill 的资源压力**：242 MTREG / 52 STREG / 0-byte stack frame（0 spill）/ 43008 B shared；C550 限制为 ≤256 MTREG、≤104 STREG、shared ≤64 KiB。若把更多行或 fp32 中间量塞进寄存器，先看 MTREG 是否越过 256，否则退化到 spill 会吞掉 bank 修复收益。

### 必要 builtin 与流水原语

| 原语 | C550 内置/形态 | 用途 | 注意点 |
|---|---|---|---|
| 字内置换 | `__builtin_mxc_bsm_bpermute` | 在线 softmax 的行内归约/max/sum 直接 shuffle | 以 wave64 语义工作；不要用假设 32-lane 的 shuffle 计数 |
| 指数 | `__builtin_exp2f`（或 `exp2f`） | log2 域 online softmax：`p = exp2(qk·sm_scale_log2 - e_max)` | 与 `LOG2E` 比例因子配对；精度门禁在无 fast-math build 上冻结 |
| BF16 打包 | `__builtin_mxc_cvt_pk_f32tobf16` | 把两个 FP32 打包成 bf16 pair（P 或 O 写回） | 舍入模式须与基线/PV 精度预算一致；不能凭名字假设为 RNE |
| 谓词化 128-bit 加载 | `__builtin_mxc_ldg_b128_bsm_predicator`（`kernel/utils.cuh:186-190` 等） | 单缓冲 shared KV pipeline 的 async `ldg128` | 谓词/掩码参数顺序容易写反；尾部 tile 需要早期探测 |
| 到达/等待 | `__builtin_mxc_arrive(64+n)` / `arrive_bsmcnt(n)` / `arrive_gvm_bsmcnt(gvm,bsm)`（`kernel/utils.cuh:147-149`） | 控制 async load 与后续 MMA 的依赖 | arrive 必须放在正确阶段：B1 后再 `arrive/store_k`、B2 后再 `store_v`；过早会读未就绪 shared，过晚损失重叠 |
| 屏障 | `__builtin_mxc_barrier_inst` / `__syncthreads` | stage 间同步 | 512-thread CTA 的 barrier 成本高于单 wave；能延迟的 arrive 不要提前插入 |

```text
C550 extend GQA 单缓冲 KV 流水（BN=32, 8 waves/CTA）
  for kv_tile in tiles:
    pred_ldg128 K[tile+1] -> shared K (XOR block^(key&7))
    MMA B1: QK^T (A=K, B=Q)  → score f32x4/lane
    online softmax: row max (bpermute), p=exp2(...), sum, pack p via cvt_pk_f32tobf16
    write P shared with row stride 36 bf16   ← bank-conflict 修复点
    arrive/store_k after B1; pred_ldg128 V[tile]
    MMA B2: PV (A=V^T, B=P) → acc f32x4
    store_v after B2; deferred arrive before next tile
```

### Split-KV 变体的布局与合并

同一 MMA/shared 框架也可派生 split-KV 变体：模板增加 `split_idx`/`num_splits`，把每个 CTA 的总 tile 区间均分；stage1 输出未归一化 FP32 partial `O[S,T,8,256]` 与 FP32 stats `[S,T,8,2]`（`m`/`l` 用 log2 刻度），同 stream 的 merge kernel 用 FP32 log-sum-exp 权重合成并写回 BF16（空/短 split 取中性值）。关键契约：workspace 必须 caller 预分配并缓存、≤1 GiB、最多 2 个条目；hot 路径不得 device read/D2H/H2D/sync/alloc/stream 切换；cold CUDA Graph capture 必须抛 `RuntimeError` fail-closed，warm capture/replay 安全；任何 dtype/shape/stride/feature 不匹配在写 `o_out` 前返回精确 fallback。

## Trick / Pitfall 五问表

| 触发信号 | 误判风险 | 正确决策 | 最小验证 | 停止条件 |
|---|---|---|---|---|
| `torch.ops.sgl_kernel.<op>` 不存在，尽管 `.so` 已生成 | 以为 `.so` 编译坏了或符号名错 | 先确认是否在 `torch.ops.load_library` 前 `import sgl_kernel`；核对 `TORCH_LIBRARY_FRAGMENT(sgl_kernel, m)` 与 schema 文本 | 加载后打印 `OP_REGISTERED`、`hasattr(torch.ops.sgl_kernel, op)`、`/proc/self/maps` | 顺序正确且 maps 命中仍无 op 时检查 schema/宏展开，不要绕过注册直接裸调 kernel 当生产路径 |
| MMA 探针数值接近但不精确、不同 tile 错位 | 以为 FP32 舍入误差，改容差掩盖 | 用 one-hot basis 与 marker 编码确认 `r/g/i/j` 是否混用；检查 C 的 m 索引是否用了 `4g+i`、B 的 k 是否用了 `4g+j` | 重跑 basis probe，预期残差 4.77e-7 量级；逐槽核对 A/B/C 映射 | 映射未由探针确认前不得把 kernel 结果接入基线/精度卡 |
| p32768 或类似长前缀行只有 ~1.03x | 盲目调 stages/tile 或归因于 HBM | 先查 P shared 行 stride 是否 32/64B 导致 bank conflict；试 stride-36 bf16 并记录前后比值 | 编译 metadata（shared/regs/spills）+ 同一 row A/B 对比；核对 1.03x→1.40x | stride 修复后仍无收益才转向 tile/流水；不要先改数值语义 |
| standalone 数值全过，合并进 mcoplib CMake 后未重测 | 默认 `-O3` 等价 | 查 `sgl_kernel` target 的 `-use-fast-math`（CMakeLists.txt:604）；给源文件加 no-fast-math 或重跑 FP64/golden/unit/差分 | 对比 build.ninja 与 CMake 编译 flags；重跑 max_abs/LSE/FP64 门禁 | 未重测前不得复用 standalone 数值声明或 rm fast-math 风险 |
| cold CUDA Graph capture 里首次加载 `.so` 或分配 workspace | 偶发失败或“图能跑”假象 | capture 外 `prewarm()`：加载 `.so`、校验契约、pin workspace 并 launch 一次；capture 内仅复用固定指针 | 用 fresh process + 空 Triton/torch cache 测 cold capture 应 `RuntimeError`；warm capture/replay 零分配 | 任何冷路径未 fail-closed 时停止宣布 graph-safe |

## 源码与实践证据

| 来源 key | 文件 / 行段 | 核对结论 |
|---|---|---|
| `mt-cmake-arch` | `mcoplib/CMakeLists.txt:300-309` | `_C` target 使用 `xcore1000/xcore1008/xcore1500/xcore1600` 四 arch |
| `mt-cmake-fastmath` / `mt-cmake-grouped-fastmath` | `mcoplib/CMakeLists.txt:598-606,630-636` | `sgl_kernel` 传 `-use-fast-math`；grouped target 传 `--use_fast_math`；均列四 arch |
| `mt-fragment-sglang` / `mt-fragment-flash` | `mcoplib/op/sglang/csrc/common_extension.cc:21-30`; `flash_extension.cc:21-30` | 多个 binding 文件以 `TORCH_LIBRARY_FRAGMENT(sgl_kernel, m)` 注册同一命名空间 |
| `mt-utils-arrive` / `mt-utils-builtins` | `mcoplib/kernel/utils.cuh:140-150,184-215` | `arrive_gvmcnt/bsmcnt` 与 `ldg_b128_bsm_predicator`、`byte_perm`、`mma_16x16x16bf16` 宏定义 |
| `mt-gdn-mma` / `mt-sparse-attn` | `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:660-680`; `sparse_attention_generated.cuh:200-230` | 真实 kernel 使用 `__builtin_mxc_mma_16x16x16bf16` 与 `float32x4/bfloat16x4_vec`；attention 还配合 `exp2f` |
| `sgl-maca-compat` | `sglang/python/sglang/kernels/jit/include/sgl_kernel/maca_compat.h:1-11` | MACA AOT/JIT force-include 兼容 `__grid_constant__` 定义，保留 CUDA 源码声明 |
| `exp-extend-p90` / `exp-verify-splitkv` | 内部 C550 经验档案 03 与 04 的 AOT 构建/加载/探针段落 | 构建命令/耗时、4 arch、import 顺序、`/proc/self/maps`、MMA 映射/残差 4.77e-7、stride-36 1.03x→1.40x、资源与 stage 数值 |

## 未决问题与验证边界

- **证据来源边界**：本卡的构建耗时（35.82 s / 29–36 s）、probe 残差（4.77e-7）、stride-36 修复前后比值（1.03x→1.40x）、资源数字（242 MTREG/52 STREG/43008 B shared）与 stage1/stage2 数值（out 3.5763e-7、LSE 9.5367e-7）来自**内部 C550 算子调优经验档案（2026-12-24）**；本仓未在物理 C550 机器上重新编译 `.so`、重跑 basis probe 或复测性能，统一以 `local_only: true`、`status: draft`、`verify.unverified` 提供。
- **公开源码可核部分**：`mcoplib@39511c53` 的 CMakeLists 行号、fragment 注册模式、`kernel/utils.cuh` builtin 宏、GDN/attention 使用示例，以及 `sglang@1c1ca8ba` 的 `maca_compat.h` 已在固定快照核对；但公开 `mcoplib` 树不含本卡所述的 `extend_attention_gqa.cu` / `verify_splitkv_maca*.cu` 任务内源码，因此无法仅从公开树复核其具体实现行号。
- **未测/不推断项**：未验证 `-use-fast-math` 对 `exp2f`/`log2f`/BF16 打包在 C550 上的具体 ULP 偏移；未验证 xcore1500/1600 上的运行时行为（仅验证编译通过且 xcore1000 运行时镜像可运行）；未验证不同 MACA/mcoplib/torch 版本下 `METH_FASTCALL` ABI 兼容性；未测 stride-36 对其他 BN/其他头维度（非 D=256）的 bank-conflict 最优性，换 shape 需重新用资源 metadata 与 A/B 验证。
- **落地前检查**：任何树外 `.so` 生产化前，必须在目标容器完成：四 arch 构建、`OP_REGISTERED` 与 raw/op/hot bitwise、`/proc/self/maps` 驻留、FP64/golden/fallback/graph 门禁、fast-math 来源确认，以及把 CUDA/H/binding/`.so` 的 sha256 固定进加载证明。
