# GPU 内核与访存（Kernel & GPU）

<!-- BEGIN MANAGED NAVIGATION -->
本主题从计算核心、内核分派与融合到访存和运行时开销，建立推理步内算子执行的基础认知。

> 状态（含子目录）：稳定版（stable）6 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 矩阵乘与访存

#### 稳定版（stable）
- [GEMM and GEMV](gemm-gemv.md)
- [Memory Access](memory-access.md)

### 内核分派、融合与运行时开销

#### 稳定版（stable）
- [Kernel Dispatch](kernel-dispatch.md)
- [Kernel Fusion](kernel-fusion.md)
- [Runtime Kernels](runtime-kernels.md)

### 融合/重叠家族查表

#### 稳定版（stable）
- [上游融合与重叠家族速查（SGLang/vLLM/FlashInfer/TensorRT-LLM）：已有路径判定表与 trace 解释开关](fuse-overlap-catalog.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [上游融合与重叠家族速查（SGLang/vLLM/FlashInfer/TensorRT-LLM）：已有路径判定表与 trace 解释开关](fuse-overlap-catalog.md) — 把 vllm_opt_skill 的 fuse-overlap-catalog / overlap-catalog 整理为跨框架判定表：先匹配已有融合/重叠家族与 PR-backed 行，命中则不得称 novel；覆盖 SGLang 主线融合/重叠/VLM/Diffusion、FlashInfer 主线与 PR、TensorRT-LLM AutoDeploy 多流、vLLM-origin 融合与重叠、PR-backed 行、影响 trace 解释的 toggles/caveats 与刷新命令；快照时间 2026-05-15（fuse）/2026-04-22（overlap），不是 MetaX 实测。 (`inference/shared/concepts/kernel-gpu/fuse-overlap-catalog`, stable)
- [GEMM and GEMV](gemm-gemv.md) — GEMM/GEMV：FLOPs 与字节/算术强度随 M 的标度、tiling/split-K/small-M 内核边界；SGLang v0522 线性层委托、BF16 GEMM 后端选择与 tiny_gemm 源码定位。 (`inference/shared/concepts/kernel-gpu/gemm-gemv`, stable)
- [Kernel Dispatch](kernel-dispatch.md) — 内核分派：按 dtype/形状/硬件/阶段/量化/模式选择实现的代价与健全性、确定性注册表与缓存解析；SGLang v0522 KernelSpec/registry/selector 源码定位。 (`inference/shared/concepts/kernel-gpu/kernel-dispatch`, stable)
- [Kernel Fusion](kernel-fusion.md) — 算子融合：中间张量读写/launch 节省公式、融合收益与寄存器/共享内存占用边界；SGLang v0522 SiluAndMul、RMSNorm 与 fused_qk_norm_rope 源码定位及 KernelWiki 参考说明。 (`inference/shared/concepts/kernel-gpu/kernel-fusion`, stable)
- [Memory Access](memory-access.md) — 访存模式：合并访问/sector 浪费、向量宽度、共享内存 bank 冲突与 swizzle、页拷贝/跨步拷贝；SGLang v0522 KV 写入/页拷贝/跨步拷贝源码与 KernelWiki 参考。 (`inference/shared/concepts/kernel-gpu/memory-access`, stable)
- [Runtime Kernels](runtime-kernels.md) — 运行时小内核：launch-bound 判据、采样/温度 softmax/renorm 两段归约与 vocab 带宽、惩罚稀疏更新；SGLang v0522 Sampler、sampling 注册与 temperature softmax 源码定位。 (`inference/shared/concepts/kernel-gpu/runtime-kernels`, stable)
<!-- END GENERATED INDEX -->
