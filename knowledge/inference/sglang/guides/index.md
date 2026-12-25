# 使用指南（Guides）

<!-- BEGIN MANAGED NAVIGATION -->
指南页面向整体理解和配置决策；每条指南通常同时标注 cr1 / v0522 分支差异与证据边界。建议先读总览与知识地图，再按主题深入。

> 状态（含子目录）：稳定版（stable）28 张 · 草稿（draft）4 张 · 已废弃（deprecated）0 张。

## 主题导航

### 入门、分支与知识地图

#### 稳定版（stable）
- [MetaX MACA SGLang 总览（v0522 固定基线 + KernelWiki 硬件口径）](overview.md)
- [共性 / 沐曦特有 / 分支知识地图（v0522 判据）](common-vs-metax.md)
- [版本与仓库差异对照：v0522、旧 Wiki cr1、vLLM-MetaX](differences.md)
- [MACA 平台判定：is_maca / is_cuda / runtime_context（v0522）](platform.md)

### 硬件、构建与内核约束

#### 稳定版（stable）
- [MACA 构建差异与工具链（v0522）](build.md)
- [MACA 内核/算子约束（框架可见，v0522）](kernels.md)
- [MetaX C500 硬件档案与 sglang 约束（KernelWiki + v0522）](hardware-c500.md)
- [MetaX C550 产品档案、family-inherited 规则与验证边界](hardware-c550.md)
- [MetaX C600U：材料边界、编译目标冲突与 sglang 门控](hardware-c600u.md)

### 服务与部署检查

#### 稳定版（stable）
- [服务与启动：warmup、健康检查、加载器、PP logprob 与参数（v0522）](serving.md)
- [部署前检查与症状排查顺序（v0522 固定源码）](deploy-checklist.md)

### 注意力、KV Cache 与量化

#### 稳定版（stable）
- [MACA attention、indexer 与稀疏解码（v0522）](attention.md)
- [MACA KV cache 几何与显存池（v0522）](kv-memory.md)
- [MACA 量化：W4A8/W8A8、JIT DeepGEMM、fused quant 与 index cache（v0522）](quantization.md)

### 分布式、PD 分离与投机

#### 稳定版（stable）
- [分布式与通信：prefill delayer、MiniMax QKNorm、DeepEP 与 DCP（v0522）](distributed.md)
- [PD 分离与 HiCache：ring、MACA 主机内存、Mooncake 与 Engram（v0522）](pd-hicache.md)
- [投机解码：DSpark、online C128、HiSparse 与 PD 约束（v0522）](speculative.md)
- [MACA MoE 分派与 DeepEP normal 指南（v0522 断言）](maca-moe-dispatch.md)

### 编译与内存卸载

#### 稳定版（stable）
- [SGLang v0522 编译入口与分段后端（MetaX fork）](torch-compile.md)
- [SGLang v0522 卸载与内存占位释放字段（MetaX fork）](offload-memory-saver.md)

### 镜像、依赖与产物溯源

#### 稳定版（stable）
- [SGLang 镜像版本与依赖溯源：tag 解析、Manifest、SDK/torch/triton/mcoplib 探针与 Git 区间比较](image-version-and-dependency-provenance.md)

### SGLang MACA JIT/HiCache/量化专题（draft）

#### 草稿（draft）
- [SGLang MACA JIT 内核、HiCache 与 Humming 量化：C600 peer merge、编译器桥与 32-lane 逻辑拷贝组](sglang-maca-jit-kernels-hicache-and-humming-quant.md)
- [SGLang MACA 层内分派：Attention/MLA、MoE mctlassEx 与量化/mcoplib 路由（1c1ca8ba）](sglang-maca-attention-moe-and-quantization-layer-dispatch.md)
- [SGLang MACA 内核审计：Speculative、LoRA、Mamba/通信与 fast-Hadamard/deep_select（1c1ca8ba）](sglang-maca-speculative-lora-and-hadamard-kernels.md)

### SGLang MetaX v26 MoE 前端分发与 Prewarm（draft）

#### 草稿（draft）
- [SGLang MetaX v26 MoE 前端分派与预热门禁：mega/aux cap、SB 桶与 k1/k3 缓存键](sglang-metax-v26-moe-front-dispatch-and-prewarm.md)

### 自动发现的子主题

- [SGLang deepep-normal-w4a8](deepep-normal-w4a8/index.md) — 自动发现的子目录，待补充导航登记（共 1 张：稳定版 1）
- [SGLang generate-stream-abort](generate-stream-abort/index.md) — 自动发现的子目录，待补充导航登记（共 1 张：稳定版 1）
- [SGLang grammar-scheduling](grammar-scheduling/index.md) — 自动发现的子目录，待补充导航登记（共 1 张：稳定版 1）
- [SGLang kv-capacity](kv-capacity/index.md) — 自动发现的子目录，待补充导航登记（共 1 张：稳定版 1）
- [SGLang openai-request-mapping](openai-request-mapping/index.md) — 自动发现的子目录，待补充导航登记（共 1 张：稳定版 1）
- [SGLang prefill-admission](prefill-admission/index.md) — 自动发现的子目录，待补充导航登记（共 1 张：稳定版 1）
- [SGLang queue-policy](queue-policy/index.md) — 自动发现的子目录，待补充导航登记（共 1 张：稳定版 1）
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- [deepep-normal-w4a8](deepep-normal-w4a8/index.md)
- [generate-stream-abort](generate-stream-abort/index.md)
- [grammar-scheduling](grammar-scheduling/index.md)
- [kv-capacity](kv-capacity/index.md)
- [openai-request-mapping](openai-request-mapping/index.md)
- [prefill-admission](prefill-admission/index.md)
- [queue-policy](queue-policy/index.md)

## 直属知识卡

- [MACA attention、indexer 与稀疏解码（v0522）](attention.md) — v0522 的 DSV4 index cache 类型/打分分派、DSV4.1 v41 indexer DeepGEMM 门控、mHC pre/post 的 MX_OPT_* 开关与 MACA 线程参数，以及 MiniMax decode topk 的 64-lane 分支。 (`inference/sglang/guides/attention`, stable)
- [MACA 构建差异与工具链（v0522）](build.md) — v0522 构建引脚、Rust/Torch 版本门限、AOT 在 SGLANG_USE_MCOPLIB=True 时短路到 mcoplib、JIT 的 cu-bridge/cucc 与 maca_compat.h、import 硬依赖及版本串。 (`inference/sglang/guides/build`, stable)
- [共性 / 沐曦特有 / 分支知识地图（v0522 判据）](common-vs-metax.md) — 区分 common、metax、branch、mixed 四类知识的代码判据，列出 v0522 特有实现点与各子系统卡片入口。 (`inference/sglang/guides/common-vs-metax`, stable)
- [部署前检查与症状排查顺序（v0522 固定源码）](deploy-checklist.md) — v0522 上线前检查：构建/torch/Rust 版本、AOT/JIT 工具链与 mcoplib/flash_mla 依赖、KV/index 预算、PD ring、online c128/HiSparse、SBO 白名单、HiCache/Mooncake、量化与服务门控。 (`inference/sglang/guides/deploy-checklist`, stable)
- [版本与仓库差异对照：v0522、旧 Wiki cr1、vLLM-MetaX](differences.md) — v0522 固定源码基线与可核对实现点、旧 Wiki 对 cr1 分支的历史记录（未核验）、以及与 vLLM-MetaX 固定提交的变量/构建对照。 (`inference/sglang/guides/differences`, stable)
- [分布式与通信：prefill delayer、MiniMax QKNorm、DeepEP 与 DCP（v0522）](distributed.md) — v0522 的 prefill delayer 6 字段同步、MiniMax TP QKNorm 融合、DeepEP 包选择与 LL wire format、DCP 平台门控及 is_maca/is_cuda 判定。 (`inference/sglang/guides/distributed`, stable)
- [MetaX C500 硬件档案与 sglang 约束（KernelWiki + v0522）](hardware-c500.md) — C500 的 runtime-verified 规格、带宽口径、wave64/shared/寄存器执行约束，以及 v0522 sglang 的 MHC、tilelang 与 SBO 对应点。 (`inference/sglang/guides/hardware-c500`, stable)
- [MetaX C550 产品档案、family-inherited 规则与验证边界](hardware-c550.md) — C550 的 source-reported 产品规格、由 C500 继承的微架构默认值、FP8 attention/KV 与 FP4 边界、待验证清单，以及 v0522 的 MACA 代码路径。 (`inference/sglang/guides/hardware-c550`, stable)
- [MetaX C600U：材料边界、编译目标冲突与 sglang 门控](hardware-c600u.md) — KernelWiki 对 C600U 的有限相邻范围记录、FP8/FP4 声明状态、编译目标 xcore1500/xcore1600 冲突，以及 v0522 SBO 白名单与 mctlassEx 路径。 (`inference/sglang/guides/hardware-c600u`, stable)
- [SGLang 镜像版本与依赖溯源：tag 解析、Manifest、SDK/torch/triton/mcoplib 探针与 Git 区间比较](image-version-and-dependency-provenance.md) — 整理 SGLang 镜像版本核验与依赖溯源：从镜像引用解析 maca.ai<version>-torch 版本段、解析 Manifest XML 中 project[@name=sglang] 的 revision/upstream/dest-branch、镜像内 SDK/torch/triton/mcoplib 四段探针与离线归一键解析、以及本地 Git merge-base --is-ancestor 可比性与提交区间摘要；内网主机名与凭据不写入正文。 (`inference/sglang/guides/image-version-and-dependency-provenance`, stable)
- [MACA 内核/算子约束（框架可见，v0522）](kernels.md) — v0522 中 JIT/AOT PDL 均关闭、MACA 64-lane warp、tilelang shared 分档与 head_tile 16、mctlassEx backend/W4A8 masked 与融合 MoE API 门控、以及 mcoplib import 约束。 (`inference/sglang/guides/kernels`, stable)
- [MACA KV cache 几何与显存池（v0522）](kv-memory.md) — v0522 主 KV 字节几何（584/608/1024 B/token）、index 行宽（132/256/68 B@128）、SWA/compress ring 与 PD 对齐、Engram host table 的 mmap/注册布局、HiSparse 与 HiCache 守卫。 (`inference/sglang/guides/kv-memory`, stable)
- [MACA MoE 分派与 DeepEP normal 指南（v0522 断言）](maca-moe-dispatch.md) — SGLang MACA MoE 的三条 GEMM 通道、DeepEP normal/LL 约束与证据边界。 (`inference/sglang/guides/maca-moe-dispatch`, stable)
- [SGLang v0522 卸载与内存占位释放字段（MetaX fork）](offload-memory-saver.md) — 基于 MetaX-MACA/sglang 固定提交 dab23465（release/v0.5.22）列出 ExecOffload 的 CPU offload 字段默认值与 memory saver / 权重 CPU 备份开关；仅字段声明，不含运行时实现或性能。 (`inference/sglang/guides/offload-memory-saver`, stable)
- [MetaX MACA SGLang 总览（v0522 固定基线 + KernelWiki 硬件口径）](overview.md) — SGLang v0522 知识域的范围、基线、证据分级、阅读路径与硬件证据边界。 (`inference/sglang/guides/overview`, stable)
- [PD 分离与 HiCache：ring、MACA 主机内存、Mooncake 与 Engram（v0522）](pd-hicache.md) — v0522 的 PD ring 对齐、HiCache 主机内存分配与设备地址解析、Mooncake SSD 目录隔离与 room TTL、语法缓存 LRU、Engram host table 布局。 (`inference/sglang/guides/pd-hicache`, stable)
- [MACA 平台判定：is_maca / is_cuda / runtime_context（v0522）](platform.md) — v0522 中 is_cuda() 检查 torch.cuda.is_available() 与 torch.version.cuda 非 None（MACA 上的实际返回值需主机确认）、is_maca() 判据是 torch.__version__ 含 metax；平台通过 runtime_context 探针与平台发现暴露，多个模块在 import 时缓存平台判定；SBO 设备名白名单仅 C550/C500。 (`inference/sglang/guides/platform`, stable)
- [MACA 量化：W4A8/W8A8、JIT DeepGEMM、fused quant 与 index cache（v0522）](quantization.md) — v0522 的 W4A8/W8A8 masked DeepGEMM、compressed-tensors 选路、JIT DeepGEMM 自动开启、fused RMSNorm/SiLU 量化、index cache 与 INT8/DSA/Kimi 主 KV 几何。 (`inference/sglang/guides/quantization`, stable)
- [服务与启动：warmup、健康检查、加载器、PP logprob 与参数（v0522）](serving.md) — v0522 的 warmup/fake-PD、uvicorn/Granian 健康检查、权重加载线程、benchmark p50 TTFT、PP logprob CPU 元数据、CUDA graph 桶与 MRR/SWA 容量约束、废弃 DP attention 拼写。 (`inference/sglang/guides/serving`, stable)
- [SGLang MACA 层内分派：Attention/MLA、MoE mctlassEx 与量化/mcoplib 路由（1c1ca8ba）](sglang-maca-attention-moe-and-quantization-layer-dispatch.md) — 固定源码 sglang@1c1ca8ba 的 srt/layers 与 kernels/ops 分派审计：is_maca()="metax" in torch.__version__ 双轨判定；量化注册表在 MACA 移除 nvfp4_online/gptq_marlin/w4afp8/quark_int4fp8_moe/humming/mxfp_w4a8/mxfp4 并保留 fp8/mxfp8/blockwise_int8/w8a8_int8/compressed-tensors，OOT platform 优先 get_quantization_config；FP8 block [32,32] 在 is_sm90 或 is_maca 走 deepgemm 回退（n%8==0、k%32==0），marlin 在 MACA 禁启用；mxfp8→block 的 capability 80 特判；W8A8 INT8 经 sgl_kernel.cutlass_scaled_mm→mctlassEx 且要求 BF16 输出与对称激活；MXFP4 无 bias、scale transpose(1,2)、W4A8 cast_e2m1fn_to_e4m3fn；FlashInfer 在 MACA 不导入 fast_decode_plan 而以 _maca_fast_decode_plan 替换（15 参 _cached_module.plan、缺 backend=/fixed_split_size/disable_split_kv/prefix_len_ptr）、multi-item scoring 抛错；Triton backend max_kv_splits≤16、BLOCK=16、num_warps=4、num_stages=1、use_pdl=False；DSA/DSV4 从 flash_mla 导入、默认 prefill=flashmla_sparse/decode=flashmla_kv、KV int8 store 禁用、MX_ENABLE_FLASH_MLA_OPT 传 indices_all_valid_per_q；DSV4 v41 indexer ENABLE_DEEPGEMM_INDEXER 与 int8+is_maca 的 has_dense_int8_indexer；MoE topk 走 mcoplib.triton_sglang_moe_fused_gate 或 sgl_kernel.fused_moe_gate_opt（256/320/384/448 形状），Triton fused MoE 默认 ENABLE_MCTLASS_FUSED_MOE_PYTHON_API=1 用 mctlassEx.FusedMoeGEMM.get_kernel_m 同步 stage1/2 BLOCK_SIZE_M，deep_gemm masked INT8/W4A8 仅 MACA（MaskedGroupedGEMM/silu_and_mul_masked），ep_moe grouped INT8 默认 ContinuousGroupedGEMM；mcoplib._C 绑定 torch.ops._C.* 与 sgl_kernel 命名空间归属；JIT cucc/cu-bridge、__MACACC__ 跳过 SGL_CUDA_ARCH、kWarpThreads=32、cu-bridge 无 laneid、StaticActiveWarp=min(floor(2048/mtreg),floor(800/streg)) 与 64 KiB shared 上限；status draft，未上机。 (`inference/sglang/guides/sglang-maca-attention-moe-and-quantization-layer-dispatch`, draft)
- [SGLang MACA JIT 内核、HiCache 与 Humming 量化：C600 peer merge、编译器桥与 32-lane 逻辑拷贝组](sglang-maca-jit-kernels-hicache-and-humming-quant.md) — 固定源码 sglang@1c1ca8ba 的 MACA 适配：C600 四卡 DCP peer merge（Triton _pack/_merge + mxcc 编译的 peer_ready epoch 屏障）、Humming 0.1.12 编译器桥（cucc、ELF 符号解析、TMA/mbarrier/Stream-K 编译期禁用）、SGLang JIT 构建链（is_maca_runtime、cucc 回退、-include sgl_kernel/maca_compat.h、PDL 关闭）、HiCache 32-lane 逻辑拷贝组/128 B group/quota=2 与 page-unified 重排、staged write-back 的 cudaMemcpyBatchAsync 回退、MoE permute prepare 二分定位；status draft，源码核验、未上机实测。 (`inference/sglang/guides/sglang-maca-jit-kernels-hicache-and-humming-quant`, draft)
- [SGLang MACA 内核审计：Speculative、LoRA、Mamba/通信与 fast-Hadamard/deep_select（1c1ca8ba）](sglang-maca-speculative-lora-and-hadamard-kernels.md) — 固定源码 sglang@1c1ca8ba 的 kernels/ops/{speculative,lora,mamba,communication} 与 kernels/jit/csrc/{speculative,lora,fast-hadamard-transform,deep_select,distributed} 逐文件 MACA 适配审计。核心发现：该范围没有一处 is_maca()/is_maca_runtime() 分支；唯一 MACA 专用代码是 include/sgl_kernel/speculative/sampling.cuh 的 4 处 __MACACC__（typed SamplingStorage<DType,...>、sampled_id=d-1、DeviceSamplingFromProb 额外 DType 模板参数、跳过 last_valid_id 回退）与 include/sgl_kernel/distributed/ptx.cuh 的 !defined(__MACACC__) 包裹的 self-tagged 64-bit multimem 助手。其余文件或依赖通用 __MACACC__ utils.cuh（SGL_CUDA_ARCH 跳过、kWarpThreads=32、无 laneid），或仅用 is_cuda/is_hip/is_musa/is_xpu 分支（speculative/cache_locs 的 assign_extend_cache_locs 与 OOT get_speculative_cache_locs_fn 钩子、Triton kernel 的 .is_cuda 选择），或带 NVIDIA/AMD 硬门槛：Triton fused MoE-LoRA 的 use_gdc=is_sm90_supported()||is_blackwell_supported()、TRTLLM LoRA 的 supported_major_versions=[10,12] 与 flashinfer cubin、all_reduce_fusion 的 is_hip_runtime()||major<9 抛错、all_reduce_mhc_hip 的 #ifndef USE_ROCM #error、distributed multimem PTX 仅在 SGL_ARCH_HOPPER_OR_GREATER 下编译、fast Hadamard 的 kWarpSize=min(kNThreads,32) 与 FULL_MASK=0xffffffff 及 24/40/28/40 KiB smem 交换、deep_select 的 SUPPORTED_CUDA_ARCHS=((9,0),(10,0),(10,3)) 与 TMA/CUtensorMap/cluster st.async/__reduce_add_sync/kerutils SM80+ 断言。另含 causal_conv1d 仅 (9,0) fast_math 否则 precise_math、causal_conv1d_triton 与 distributed 内核经 is_arch_support_pdl() 在 MACA 关闭 PDL、transfer_mamba kBlockSize=1024/16B per thread per step 且 hicache 在 __MACACC__ 用 portable memory ops、moe_lora_align_kernel.cu 的 WARP_SIZE=32 与 cub 分支、LoRA dense 仅有 NVIDIA_H200 调优 JSON 而 MACA 回落 DEFAULT 配置；status draft，未上机。 (`inference/sglang/guides/sglang-maca-speculative-lora-and-hadamard-kernels`, draft)
- [SGLang MetaX v26 MoE 前端分派与预热门禁：mega/aux cap、SB 桶与 k1/k3 缓存键](sglang-metax-v26-moe-front-dispatch-and-prewarm.md) — SGLang MetaX v26 MoE 前端（mega/aux/silu front）的 cap 语义、env×T 路由矩阵、k3 SB 桶（16384→256、>131072→512）、k1/k3 缓存键与预热陷阱（32748/32768、odd-T bm1 冷编译）、SILU_ROLE 放置与回退链；公开 sglang/mcoplib 源码交叉核对 gate/前端锚点；status draft，C550 实测来自内部经验日志。 (`inference/sglang/guides/sglang-metax-v26-moe-front-dispatch-and-prewarm`, draft)
- [投机解码：DSpark、online C128、HiSparse 与 PD 约束（v0522）](speculative.md) — v0522 的 DSpark 后端继承与 gamma 解析、DP/PP/CP 约束、独立词表、deepep_v2 禁用、online C128、HiSparse 与 PD ring 对齐。 (`inference/sglang/guides/speculative`, stable)
- [SGLang v0522 编译入口与分段后端（MetaX fork）](torch-compile.md) — 基于 MetaX-MACA/sglang 固定提交 dab23465（release/v0.5.22）说明两条 torch.compile 入口、动态维标注、编译参数、SGLangBackend 图切分、分段解释器与 CUDAPiecewiseBackend CUDA Graph 捕获。 (`inference/sglang/guides/torch-compile`, stable)
<!-- END GENERATED INDEX -->
