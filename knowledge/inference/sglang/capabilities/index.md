# 能力与契约（Capabilities）

<!-- BEGIN MANAGED NAVIGATION -->
本页按主题汇总沐曦 SGLang 的能力与契约卡。能力卡描述具体开关、函数和分支行为，引用前请结合对应指南与排障条目核对适用范围和未决条件。

> 状态（含子目录）：稳定版（stable）27 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 投机解码与 PD 协同

#### 稳定版（stable）
- [DSpark 投机与 DeepEP（0522）](cap-dspark.md)
- [online C128 投机（0522）](cap-online-c128.md)
- [PD peer draft 数声明（0522）](cap-pd-peer-draft.md)
- [SWA/compress ring 尺寸与 PD 对齐（0522）](cap-swa-ring.md)

### DeepEP、MoE 与低精度通信

#### 稳定版（stable）
- [EPLB 重映射（0522 基线）](cap-eplb-remap.md)
- [W4A8 masked GEMM 的 num_blocks 来源（0522）](cap-num-blocks.md)
- [SBO dispatch/combine 重叠（0522）](cap-sbo-overlap.md)
- [W4A8 masked DeepEP low_latency（0522）](cap-w4a8-ll.md)
- [W8A8 DeepEP low_latency（0522 masked INT8）](cap-w8a8-ll.md)
- [DeepEP-v1 normal 调度契约（cr1 / v0522 分支）](deepep-normal-contract.md)
- [0522 分支的 DeepEP normal INT8 开关声明](normal-int8-flag.md)

### KV Cache、HiCache 与稀疏注意力

#### 稳定版（stable）
- [MACA HiCache 主机内存 IO（0522）](cap-hicache-maca.md)
- [HiSparse 分层稀疏注意力（0522 启动约束）](cap-hisparse.md)
- [DSV4/DSA index cache 选择与行宽（0522）](cap-index-cache.md)
- [INT8 主 KV cache（0522：几何、默认与模型门控）](cap-int8-kv.md)
- [KV 与 index 字节几何（0522 公式）](cap-kv-geometry.md)
- [Mooncake SSD 每 rank 私有子目录（0522）](cap-mooncake-ssd.md)

### 量化、融合算子与内核

#### 稳定版（stable）
- [fused RMSNorm/SiLU 量化（0522）](cap-fused-quant.md)
- [JIT DeepGEMM（0522 自动开启与预编译）](cap-jit-deepgemm.md)
- [MiniMax TP QKNorm 融合（0522）](cap-minimax-qknorm.md)

### 服务启动、平台与运行时资源

#### 稳定版（stable）
- [Engram host table（0522 布局、注册与地址翻译）](cap-engram.md)
- [语法编译缓存 LRU（0522）](cap-grammar-cache.md)
- [权重加载线程数（0522 DeepSeek loader）](cap-load-workers.md)
- [NUMA 自动绑核（0522 MACA 分支）](cap-numa.md)
- [prefill delayer 6 字段与 TP 同步（0522）](cap-prefill-delayer.md)
- [Qwen/ MiMo FlashInfer workspace 预算（0522）](cap-qwen-workspace.md)
- [warmup 输出与 fake-PD 首 token 开关（0522）](cap-warmup.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [DSpark 投机与 DeepEP（0522）](cap-dspark.md) — 0522 DSpark 的 draft 上下文、DP attention 约束、deepep_v2 禁止作 draft、gamma/verify 窗口解析以及独立词表开关与权重加载校验。 (`inference/sglang/capabilities/cap-dspark`, stable)
- [Engram host table（0522 布局、注册与地址翻译）](cap-engram.md) — 0522 在 SGLANG_ENABLE_DSV41_ENGRAM_HOST_TABLE=1 时用 mmap 建 Engram host table：shared 为跨 TP 共享 memfd（要求共享 PID namespace），per_rank 为匿名映射；两者 cudaHostRegister，MACA 经 cudaHostGetDevicePointer 取设备地址。 (`inference/sglang/capabilities/cap-engram`, stable)
- [EPLB 重映射（0522 基线）](cap-eplb-remap.md) — 0522 的 EPLB 重映射门控、topk 逻辑到物理映射算法分派与 DeepEP 前处理（stable sort + searchsorted）；0522 无 eplb_remap_fused.py / SGLANG_EPLB_FUSED_REMAP。 (`inference/sglang/capabilities/cap-eplb-remap`, stable)
- [fused RMSNorm/SiLU 量化（0522）](cap-fused-quant.md) — MX_ENABLE_FUSE_RMSNORM_QUANT / MX_ENABLE_FUSE_SILUMUL_QUANT 控制 RMSNorm 与 SiLU+Mul 融合量化；RMSNorm 融合固定输出 int8 + FP32 scale，DeepGEMM W8A8 masked 路径可消费已量化输入。 (`inference/sglang/capabilities/cap-fused-quant`, stable)
- [语法编译缓存 LRU（0522）](cap-grammar-cache.md) — BaseGrammarBackend 用 OrderedDict 做编译语法 LRU，默认上限 64，<=0 关闭上限回到无界；SGLANG_GRAMMAR_CACHE_MAX_ENTRIES 为裸 os.environ 读取，未登记 environ.py。 (`inference/sglang/capabilities/cap-grammar-cache`, stable)
- [MACA HiCache 主机内存 IO（0522）](cap-hicache-maca.md) — 0522 HiCache 通过 SGLANG_HICACHE_USE_PIN_MEMORY 在 torch pinned 与 host-register 分配间选择；MACA 注册主机内存的设备指针经 get_device_accessible_ptr（缺失时回退 JIT host_pointer）；MACA + 非默认 allocator + page-first 强制 16B 对齐的 JIT load-back。 (`inference/sglang/capabilities/cap-hicache-maca`, stable)
- [HiSparse 分层稀疏注意力（0522 启动约束）](cap-hisparse.md) — HiSparse 仅支持 DSA/DeepSeek V4/MiniMax M3，要求 --disable-radix-cache、线性投机（topk=1、禁 adaptive），V4 投机要求 page-size 256 且 DSPARK 要求 static verify；C4 行宽只接受 584/1024 B。 (`inference/sglang/capabilities/cap-hisparse`, stable)
- [DSV4/DSA index cache 选择与行宽（0522）](cap-index-cache.md) — 0522 的 DSV4 index cache 由字符串解析器与 dsv4_index_cache_kind() 枚举共同决定，两者边界不同；DSA IndexerKPool 按 SGLANG_DSA_INDEX_CACHE_TYPE 选 int8/fp8；默认值由 overrides 按模型与量化配置推断。 (`inference/sglang/capabilities/cap-index-cache`, stable)
- [INT8 主 KV cache（0522：几何、默认与模型门控）](cap-int8-kv.md) — 0522 将 --kv-cache-dtype int8 映射为 torch.int8；V4 INT8 主 KV 为 608 B/token（576 data + 32 scale），比 FP8 的 584 B 更大；DSA packed INT8 为 656 B/token；Kimi-K3/K3.1 各有独立约束。 (`inference/sglang/capabilities/cap-int8-kv`, stable)
- [JIT DeepGEMM（0522 自动开启与预编译）](cap-jit-deepgemm.md) — 0522 在 MACA + DSV4 fp8 checkpoint 时自动置 SGLANG_ENABLE_JIT_DEEPGEMM=True（用户值优先）；deepseek_v41 额外自动开 SGLANG_OPT_USE_TOPK_V2 并在未显式设置时关 SGLANG_JIT_DEEPGEMM_PRECOMPILE。 (`inference/sglang/capabilities/cap-jit-deepgemm`, stable)
- [KV 与 index 字节几何（0522 公式）](cap-kv-geometry.md) — 0522 的 KVLayout 与 kv_cache_bytes_per_token/kv_cache_page_bytes 计算主 KV 页宽：V4 FP8 584 B/token、INT8 608 B/token、BF16 1024 B/token；index 行宽 int8/fp8 132 B、bf16 256 B、fp4 68 B（head=128）。 (`inference/sglang/capabilities/cap-kv-geometry`, stable)
- [权重加载线程数（0522 DeepSeek loader）](cap-load-workers.md) — SGLANG_LOAD_MODEL_WORKERS 默认 4，限制 DeepSeek 公共 loader 与 DeepSeek-V4 loader 的 ThreadPoolExecutor 并发；<=0 传 None 回退执行器默认并发，不是串行。 (`inference/sglang/capabilities/cap-load-workers`, stable)
- [MiniMax TP QKNorm 融合（0522）](cap-minimax-qknorm.md) — MiniMaxM2QKRMSNorm 通过裸 env SGLANG_USE_FUSED_PARALLEL_QKNORM 在 attn_tp_size>1、is_cuda 与 CustomAllReduceV2 可用时启用融合 QK RMSNorm；否则回退 naive 的 TP all-reduce + RMSNorm。 (`inference/sglang/capabilities/cap-minimax-qknorm`, stable)
- [Mooncake SSD 每 rank 私有子目录（0522）](cap-mooncake-ssd.md) — MooncakeStore 在 ssd_offload_path 下按 storage_config 追加 rank_{dp}_{tp}_{pp}_{attn_cp} 子目录并创建；storage_config 为空时不追加。共享目录会因 O_CREAT|O_TRUNC 与重启扫描导致静默 bucket 截断。 (`inference/sglang/capabilities/cap-mooncake-ssd`, stable)
- [W4A8 masked GEMM 的 num_blocks 来源（0522）](cap-num-blocks.md) — 0522 没有 MX_MASKED_INT8_INT4_GEMM_NUM_BLOCKS；W4A8/W8A8 masked SBO 使用 compute_overlap_args 计算的 num_sms 作为 num_blocks，并固定 block_m=128。 (`inference/sglang/capabilities/cap-num-blocks`, stable)
- [NUMA 自动绑核（0522 MACA 分支）](cap-numa.md) — 0522 的 numa_utils 增加 MACA 自动探测：_query_numa_node_for_maca 通过 pymxsml.mxsml.mxSmlGetNodeAffinity 查询 GPU 亲和节点；缺失 pymxsml 或 MXSMLError 时 warning 并返回空。--numa-node 显式列表优先，SGLANG_AUTO_NUMA_BIND 默认 True。 (`inference/sglang/capabilities/cap-numa`, stable)
- [online C128 投机（0522）](cap-online-c128.md) — online C128 在 OPT_USE_ONLINE_COMPRESS + 实验性 MTP/DSPARK env 下启用，ratio-128 ring 固定为 1，verify 上限 8（DSpark block-size<=7），ragged verify 通过 verify_lens/extend_start_loc 传入，commit 只提交接受前缀。 (`inference/sglang/capabilities/cap-online-c128`, stable)
- [PD peer draft 数声明（0522）](cap-pd-peer-draft.md) — SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS 默认 5，用于 PD prefill 声明 decode 的 draft 数；_pd_peer_num_draft_tokens 仅在 prefill 使用声明值，SWA ring 按 sliding_window+max(local,declared-1,0) 计算，必须与 decode 的 gamma+1 一致。 (`inference/sglang/capabilities/cap-pd-peer-draft`, stable)
- [prefill delayer 6 字段与 TP 同步（0522）](cap-prefill-delayer.md) — 0522 prefill delayer 在 overlap 调度下每轮 all-gather 6 个状态字段并按 tp0 行决策；支持 token 水位与 opt-in queue 触发，max_delay_ms 缺省 5000ms；NCCL 同步由环境变量或关 overlap 触发。 (`inference/sglang/capabilities/cap-prefill-delayer`, stable)
- [Qwen/ MiMo FlashInfer workspace 预算（0522）](cap-qwen-workspace.md) — FlashInfer backend 对 Qwen2/Qwen3/Qwen3-VL/Qwen3.5/Qwen3.5-MoE 与 MiMo 架构无条件把 SGLANG_FLASHINFER_WORKSPACE_SIZE 设为 512MB；--enable-deterministic-inference 则对所有模型设为 2048MB；默认 env 为 384MB。 (`inference/sglang/capabilities/cap-qwen-workspace`, stable)
- [SBO dispatch/combine 重叠（0522）](cap-sbo-overlap.md) — SBO combine-down-GEMM 重叠需 --enable-single-batch-overlap 与 deep_gemm/cutedsl 后端；MACA 上仅设备名 MetaX C550/MetaX C500 通过白名单，否则首次 forward ValueError；block_m=128 与 num_blocks 由 overlap 参数统一。 (`inference/sglang/capabilities/cap-sbo-overlap`, stable)
- [SWA/compress ring 尺寸与 PD 对齐（0522）](cap-swa-ring.md) — get_compress_state_ring_size 按压缩比与 draft 数定 ring：c4 8/16、c128 128/256、online c128=1；SWA ring = sliding_window + max(local, peer-1, 0)；copy_packed_tokens 对 bf16 按元素宽度处理。 (`inference/sglang/capabilities/cap-swa-ring`, stable)
- [W4A8 masked DeepEP low_latency（0522）](cap-w4a8-ll.md) — 0522 的 CompressedTensorsW4A8Int8MoEMethod 在 --moe-runner-backend deep_gemm + deepep low_latency 下调用 mctlassEx MaskedGroupedGEMM；masked 路径支持 SiLU/SiTU，要求 MACA、quint4x2 权重与 BF16 激活。 (`inference/sglang/capabilities/cap-w4a8-ll`, stable)
- [W8A8 DeepEP low_latency（0522 masked INT8）](cap-w8a8-ll.md) — get_int8_moe_runner_backend 在 deep_gemm 下要求 MACA + deepep + low_latency，否则 ValueError；_run_masked_int8_gemm 仅支持 MACA/SiLU/BF16 激活/int8 权重，使用两次 masked INT8 GEMM。 (`inference/sglang/capabilities/cap-w8a8-ll`, stable)
- [warmup 输出与 fake-PD 首 token 开关（0522）](cap-warmup.md) — MX_ENABLE_WARMUP_OUTPUT 默认 True：控制 warmup 响应日志打印，以及 fake-transfer warmup 首 token 取真实采样 output_id[0] 还是 request id 的 blake2b 合成值（2.2.2.2 fake bootstrap）。 (`inference/sglang/capabilities/cap-warmup`, stable)
- [DeepEP-v1 normal 调度契约（cr1 / v0522 分支）](deepep-normal-contract.md) — MACA DeepEP normal 调度契约、W4A8 路径与 cr1/v0522 分支边界；0522 主来源本地已验证，cr1 固定提交远程源码已核对但本地缺提交。 (`inference/sglang/capabilities/deepep-normal-contract`, stable)
- [0522 分支的 DeepEP normal INT8 开关声明](normal-int8-flag.md) — 0522 声明 SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT=EnvBool(False)；该声明本身不证明 W4A8 运行路径使用它，证据边界见限制。 (`inference/sglang/capabilities/normal-int8-flag`, stable)
<!-- END GENERATED INDEX -->
