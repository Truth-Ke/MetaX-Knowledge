---
type: Optimization
title: 'mcoplib 原生 MoE 路由、MXFP4 散射、Finalize 与 Gate 内核：无原子 gather、wave-64 top-k 与架构分派'
description: 'mcoplib@39511c53 原生 C++/CUDA MoE 内核审计：MXFP4 32 元素/组 E8M0+E2M1 编码与 rankwave 64-lane rank 广播；moe_finalize_routing_v2 的 k<=4096 SMEM 索引缓存+预取/无原子行独占；moe_softmax_topk 的 64-lane/16-lane 子组/w4/w8 bitonic 自动分派与 MOE_STK_MODE；fused_moe_gate_opt/deepseek 的固定模板表、moe_type 与共享专家语义；router_bias_topk 的 64-lane fold_key bitonic；moe_step4/moe_swiglu_dq/moe_gather 的量化与 gather 路径；status draft，无上机复测。'
tags:
- task.optimization
- task.implementation
- task.lookup
- topic.operators
- topic.model_architecture
- topic.quantization
- topic.performance
- topic.data_movement
- topic.precision
- topic.hardware
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: mx4-cu
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4_mx4.cu#L11-L259
  locator: op/moe_init_routing_v4_mx4.cu
  role: implementation
- key: finalize-cu
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_finalize_routing.cu#L22-L528
  locator: op/moe_finalize_routing.cu
  role: implementation
- key: gate-opt
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_fused_gate_opt.cu#L9-L96
  locator: op/moe_fused_gate_opt.cu
  role: primary
- key: gate-deepseek-cu
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_moe_gate_deepseek.cu#L14-L138
  locator: op/fused_moe_gate_deepseek.cu
  role: primary
- key: gate-deepseek-cuh
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/fused_moe_gate_deepseek.cuh#L129-L401
  locator: kernel/fused_moe_gate_deepseek.cuh
  role: implementation
- key: gate-cuh
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/fused_moe_gate.cuh#L1-L440
  locator: kernel/fused_moe_gate.cuh
  role: header
- key: softmax-cu
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_softmax_topk.cu#L42-L510
  locator: op/moe_softmax_topk.cu
  role: primary
- key: softmax-cuh
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/moe_softmax_topk.cuh#L1268-L2667
  locator: kernel/moe_softmax_topk.cuh
  role: implementation
- key: step4-gather
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_step4_weighted_topk_gather.cu#L47-L160
  locator: op/moe_step4_weighted_topk_gather.cu
  role: implementation
- key: swiglu-cu
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_swiglu_dq.cu#L65-L439
  locator: op/moe_swiglu_dq.cu
  role: implementation
- key: router-cu
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/router_bias_topk.cu#L144-L686
  locator: op/router_bias_topk.cu
  role: implementation
- key: moe-gather
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_gather.cu#L49-L457
  locator: op/moe_gather.cu
  role: implementation
- key: cmake-ops
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L456-L490
  locator: CMakeLists.txt
  role: supporting
aliases:
- mcoplib MoE routing MXFP4
- quantize_scatter_mx4_rankwave_tokens2
- moe_finalize_routing_v2_sm_kernel
- fused_moe_gate_opt rand shared
- fused_moe_gate_deepseek moe_type
- router_bias_warp_top8_kernel
- fusedSoftmaxTopk16Vpt8Bitonic
- moe_gather_bijective_kernel
- moe_swiglu_dynamic_quantize tokencentric
- moe_topk_1group_block_phase1
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: moe-pipeline-overview
  kind: code
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mx4-cu
  - finalize-cu
  - gate-deepseek-cu
  - softmax-cu
  - step4-gather
  - swiglu-cu
  - router-cu
  - moe-gather
  - cmake-ops
  note: 路由/门控/finalize/激活量化四段原生内核均在 MCOPLIB_EXT_SRC，无 #if 0 或 NVIDIA 门控；各段主路径与关键契约见核心结论。
- id: moe-regime-dispatch
  kind: code
  section: Shape-Regime 与分派切换表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mx4-cu
  - finalize-cu
  - gate-opt
  - gate-deepseek-cu
  - softmax-cu
  - router-cu
  - swiglu-cu
  - step4-gather
  - moe-gather
  note: 表内给出 MX4 rankwave（hidden==8192 && topk<=64）、finalize k<=4096/k>4096 与 H%VMAX、gate 固定表与 moe_type 表、softmax 的 w8/w4/sub16/64-lane/fallback、router fast/small、swiglu tokencentric/fallback、step4 K<=8/K>8、gather bijective/reverse 的精确切换条件。
- id: moe-resource-equations
  kind: code
  section: 硬件约束方程与执行时序
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mx4-cu
  - finalize-cu
  - softmax-cuh
  - router-cu
  - swiglu-cu
  - step4-gather
  - moe-gather
  note: 给出 32 元素/17B MX4 比例、finalize SMEM k*4B 与 256×VMAX slice、softmax bitonic 分组与 SMEM、router 16 KiB SMEM、swiglu 64-lane 与 512B s_start、step4 16 KiB sm_acc、gather 192 线程/3 waves 等字节方程。
- id: moe-trick-tradeoffs
  kind: code
  section: Trick 五问速记表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mx4-cu
  - finalize-cu
  - softmax-cuh
  - router-cu
  - swiglu-cu
  - moe-gather
  note: 表内逐项给出省资源、代价、数值语义、失效条件与层级，包括 rankwave 缓存、SMEM 索引缓存+预取、bitonic 并行归并、16-lane 子组、fold_key 折叠比较、warp_absmax 4 组归约、bijective 提升 MLP、swizzle 抗冲突。
- id: moe-open-boundaries
  kind: code
  section: 未决问题与验证边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - gate-opt
  - gate-cuh
  - softmax-cuh
  - softmax-cu
  - router-cu
  - swiglu-cu
  - finalize-cu
  note: 列出 32-lane 子 warp 与 wave-64 的差异、opt 共享专家 rand()、softmax fallback WARP_SIZE=32、swiglu fallback 零行保护差异与死分支、finalize raw API 无长度校验等未决项。
---
# mcoplib 原生 MoE 路由、MXFP4 与 Finalize/Gate 内核

## 核心结论

- 固定快照 `mcoplib@39511c53` 的默认 `op` 扩展包含完整原生 MoE 栈：MX4 散射、softmax+top-k、sigmoid/group 门控、加权合并（finalize/gather/step4）与 SiLU·mul 动态量化；全部列入 `MCOPLIB_EXT_SRC`（`mcoplib/CMakeLists.txt:456-490`），无 `#if 0`/NVIDIA-only 门控。
- MX4 用精确位运算编码：`e2m1_bf16_rne` 在 bf16 位域判 subnormal/normal 与饱和码 7；`quantize_mx4_fragment32` 每 lane 独占 32 个 bf16，对截断 bf16 精度的 amax 求 `code=max(max_exp-2,0)`（Inf/NaN→255）、`inv=ldexpf(1,127-code)`，输出 16 B `uint4` + 1 B E8M0 scale；散射 grid=`min((tokens+1)/2,65535)`、block=128（2 tokens×64 lanes），`hidden==8192 && 0<topk<=64` 选 rankwave 以 width=64 `__shfl_sync` 广播 `inverse` rank（`mcoplib/op/moe_init_routing_v4_mx4.cu:11-170`、`:207-257`）。
- Finalize 零原子、按输出行独占：grid=(num_rows, ceil(H/(256·VMAX)))，每输出元素唯一线程沿 K 累加；`k<=4096` 先把 `expanded_row_idx[k]` 搬入 SMEM（`4k` B）并对 kk+1 的 x/bias `float4` 深度 1 预取；`k>4096` 读全局索引；`drop_pad_mode` bit0=drop-pad、bit1=row-major 索引，`r<0` 连 bias/scale 跳过（`mcoplib/op/moe_finalize_routing.cu:77-223`、`:350-447`）。
- `moe_softmax_topk` 融合路径只收 FP32 logits、`topk<=16`、`vpt=ceil(E/64)<=14`（E≤896），在 raw logit 上选择并仅对 k 个赢家做 `expf(x-max)` 归一化。auto 分派：E=128/topk=8/float 走 w8bitonic（8-lane 子组，每 lane 16 专家）；T≥4096 走 w4bitonic（T≥20480 切 PRED）；E≤128 走 16-lane 子组 tournament/bitonic/smem；其余走 64-lane 串行；`MOE_STK_MODE` 有 12 个诊断模式与 orig 回退（`mcoplib/op/moe_softmax_topk.cu:87-351`）。
- 两套 gate 契约不同：`fused_moe_gate_opt` 固定枚举 (shared∈{0,1,2}, E∈{160,256,320,384,448}, group∈{1,8}, topk∈{8,9})，`scale_factor=1/routed_scaling_factor`，按 `gating_outputs` 单一 dtype 分派并把 `correction_bias` 强转同类型；`num_fused_shared_experts>1` 时 host 用 `rand()` 生成 512 个共享专家 id 并拷到设备（`mcoplib/op/moe_fused_gate_opt.cu:25-47`）。`fused_moe_gate_deepseek` 支持 `moegate_type` 0=DEEPSEEK（直接用 scale）与 1=SGLANG（取倒数），按 correction_bias 与 out_selected_experts dtype 双层 dispatch（gating dtype 可与 bias 不同），实例化 24 组（`mcoplib/op/fused_moe_gate_deepseek.cu:63-138`）。
- `router_bias_topk` 显式按 MACA wave-64 实现：`topk==8 && rows>=64` 走 `router_bias_warp_top8_kernel`（block=(64,8)=512；lane 读 8 专家；16-lane `GroupSelectTop8Keyed`；`sm_buffer[8][256]` int64=16 KiB 多级归并；`fold_key` 折叠 u64 后 64-lane bitonic）；否则走 512 线程小路径。两路径都在选完后减回 bias 再缩放/重归一化（`mcoplib/op/router_bias_topk.cu:144-556`）。
- `moe_swiglu_dq` token-centric 快路径 1 个 64-lane warp/行：`reg_g[VPT][8]` 驻留 `up*silu(gate)*smooth`，`warp_absmax` 用 4 步 16-lane `shfl_down_16` + 组长 `xor16/32` 合并；`scale[row]=absmax/QMAX`（FP8 448 / INT8 127），零行置 `tmp_scale=0` 防 NaN；FP8 用 `__builtin_mxc_cvt_pk4_f32tof8` 打包。`moe_gather` 在 `D<=num_tokens && hidden%8==0` 走 bijective（hoist `spb` 行 16B 读写，spb 由 `mpc*32` 目标 grid 选 1/2/4/8），否则 `build_dst_info` 原子分槽 + reverse gather，`tokens%2048==0` 启用 2-block hash swizzle（`mcoplib/op/moe_swiglu_dq.cu:65-229`、`mcoplib/op/moe_gather.cu:265-381`）。

## Shape-Regime 与分派切换表

| 算子 / 配置区间 | 硬件瓶颈 | Tile/块/协议参数 | 调度/流水策略 | 源码切换条件 |
|---|---|---|---|---|
| MX4：`hidden==8192 && 0<topk<=64` | inverse rank 重读与 topk 份写回带宽 | block=128（2 tokens×64 lanes）；每 lane 2×32 元素片段（4096 片段）；grid=`min((T+1)/2,65535)` | rank 缓存：`lane<topk` 读一次 `ranks[lane]`，每 k 用 width=64 `__shfl_sync` 广播；`__stcs` 写 16B 数据与 scale | `launch_mx4_quantize_scatter` 的 `hidden==8192 && topk>0 && topk<=64`（`mcoplib/op/moe_init_routing_v4_mx4.cu:246-257`） |
| MX4：其它 hidden/topk | 同上；片段循环上界 | 同上；`fragment=0..hidden` 步长 4096，每 lane 负责 `fragment+lane*32` 与 `+2048` | 每 k 直接读 `inverse[token*topk+k]`；无跨 lane 广播 | 非 rankwave 条件（`mcoplib/op/moe_init_routing_v4_mx4.cu:174-204`） |
| Finalize `k<=4096` | 索引读与 K 轮激活/偏置加载延迟 | block=256；SMEM=`4k` B（≤16 KiB）；grid=(num_rows, ceil(H/(256·VMAX)))；VMAX=8(bf16/fp16)/4(fp32) | SMEM 缓存 `expanded_row_idx`（drop_pad_mode&2 选 row-major/col-major）；深度 1 预取：先发 kk+1 的 x/bias float4 再消费 kk；`r<0` 跳过 | `moe_fin_launch` 的 `k<=4096`；`H%VMAX==0` 用向量否则 VEC=1 标量（`mcoplib/op/moe_finalize_routing.cu:351-387`） |
| Finalize `k>4096` | 索引超 SMEM；K 轮索引全局读 | block=256；无 SMEM；同 grid 切片 | 每 kk 读全局索引后发 x/bias 两条独立 16B LDG，使用点转换 | `k>4096` 走 `moe_finalize_routing_v2_kernel`（`mcoplib/op/moe_finalize_routing.cu:372-386`） |
| Finalize dtype/可选 | FP8 范围；scales dtype | `T∈{fp32,fp16,bf16,fp8_e4m3}`；`TS∈{fp32,T}`；FP8 clamp ±448 | `x1+x2` 在 scale 外；`acc += s*(x+bias)`；`x2⇒x1`、`bias⇒expert_idx`；scales 空则 s=1、K=k | 状态码 `ERR_NULL/MODE/DIM/DEPEND/DTYPE`；`drop_pad_mode∈[0,3]`（`mcoplib/op/moe_finalize_routing.cu:395-447`） |
| Gate opt 固定表 | 单行全专家排序 + 分组归约 | grid=bs；block=`ceil(E/64)*64`（160→192，256→256，320/384/448→自身） | 1-group（E=160/320/384/448）用 `moe_topk_1group_block_phase1`（wave64 排序+max_cache）；8-group/4-topk（E=256）用 `moe_topk_block_phase1`（8 组 32-lane 排序+组权重 top4+32 候选中选 topk）；权重阶段按 shared 0/1/2 写共享专家槽 | `LAUNCH_MOE_GATE` 18 项；topk 仅 8/9；`num_shared>0⇒topk>=9`（`mcoplib/op/moe_fused_gate_opt.cu:51-91`） |
| Gate deepseek：moe_type/shared | 全专家 sigmoid 与多层排序 | grid=bs；block=`NUM_EXPERTS`（256/320/384/448）；24 组模板 | DEEPSEEK(0)：`deepseek_topk_phase2`，仅 shared=0/topk=8；SGLANG(1)：`sglang_topk_phase2`，shared=0/topk=8 与 shared=1..4/topk=9；SGLANG 第 TOPK-1 槽换共享专家 id | 24 项 `LAUNCH_MOE_GATE(NUM_SHARED, NUM_EXPERTS, NUM_EXPERT_GROUP, TOPK, MOE_TYPE)`（`mcoplib/op/fused_moe_gate_deepseek.cu:99-136`） |
| Softmax：E=128/topk=8/float | 串行 argmax 链 shuffle 延迟 | w8bitonic：SUBW=8，8 rows/warp，每 lane 16 专家（4×float4）；block=(64,WPC=4)=256；grid=ceil(T/(WPC·8))；T≥20480 切 w4/WPC=2（SUBW=4，16 rows/warp） | 每 lane `sort8_desc_packed`（19 compare-exchange）+ `mergeKeepTop8Local_w8` + 3 步 butterfly（1,2,4），全 lane 同持全局 top8；前两个 float4 到后 `arrive_gvmcnt(2)` 与本地排序重叠 | `auto_w8 = stk_mode==0 && topk==8 && sizeof(float)` 且 `E==128`；`T>=4096` 时 `>=20480` 选 `W4_WPC(2)` 否则 `W4 PRED=false`（`mcoplib/op/moe_softmax_topk.cu:132-179`） |
| Softmax：E≤128 其它 | 跨 16-lane 组慢 shuffle | 16-lane 子组：4 rows/warp；`vpt16=ceil(E/16)`；block=(64,WPC=4)；rows/CTA=WPC·4；grid=ceil(T/(WPC·4)) | `subgroupArgmax16`（8,4,2,1）或 `sort8_desc`+`mergeKeepTop8`（1,2,4,8）；E=128(vpt16=8) 有 tournament/smem/plain/rprobe/bitonic/f32bitonic；batch 模式一次分派 RPS | `use_sub16 = stk_mode==4 || >=7 || (auto && E<=128)` 且 `vpt16<=14`；`stk_mode==6` 跳过 sub16（`mcoplib/op/moe_softmax_topk.cu:184-292`） |
| Softmax：64-lane 串行 | 每 lane VPT 元素与 6 步 shfl 延迟 | `WAVES_PER_CTA=8`（block=512）；`VPT=ceil(E/64)∈1..14`；grid=ceil(T/8)；`s_lg/s_i[8][MAX_K]` | 每轮 lane 内扫 VPT 后 `SHFL_XOR_64` 6 步；用静态下标 `if(e==best_e)` 屏蔽避免 vals 落 local memory；rank0 作 row max 后只对 k 个 exp | 未命中 w8/w4/sub16 且 `vpt∈1..14`；`stk_mode==3` 走 `fusedSoftmaxTopkSort`（`warps_per_row*topk<=64`）；`stk_mode==1` 走 Probe（`mcoplib/op/moe_softmax_topk.cu:294-349`） |
| Softmax fallback | E≥1024 或 topk>16 通用路径 | E≥1024：`selectTopKSoftmax<512,sortSize>`（smem=8·topk B）；2 幂 E：1..256 模板，E=128 走 decode opt（k==8 && rows<1024，block=(128,4)=512，WAVE=64）；非 2 幂用 `moeSoftmax`+`moeTopK` workspace | 头文件 `WARP_SIZE=32` 的 `topkGatingSoftmax`；decode opt 用 `shared_experts[64][2]` | `launchFusedSoftmaxTopk` 返回 false（`mcoplib/op/moe_softmax_topk.cu:354-468`） |
| `router_bias_topk`：topk==8 && rows≥64 | 64 路并行与跨组归并 | block=(64,8)=512；grid=ceil(rows/8)；lane 读 8 专家（float 2×float4；half/bf16 1×16B）；静态 SMEM `sm_buffer[8][256]` int64=16 KiB | 每 lane 8 次 `GroupSelectTop8Keyed`（16-lane 选 8）；共享 4+2 轮（每轮 64-key 读、16-lane 选 8 写 32 槽）；末轮 64-lane `warpSortDescending`；`lane<8` 减 bias、写输出、renorm 用 `shfl_down_16` 4,2,1 + 广播 | `topk==8 && num_rows>=64`；`vec_ok=col_num%8==0 && 两指针 16B 对齐`（`mcoplib/op/router_bias_topk.cu:526-540`） |
| `router_bias_topk`：其它 | 行内专家多时 SMEM 排序 | grid=rows；block=512；`warps_per_row=ceil(col_num/64)`；SMEM=`col_num*4+next_pow2(warps_per_row*topk)*8` B | 64-lane `warpSortDescendingUpdate` 取各 warp topk 写 SMEM；`SortDescendingUpdate` 做 `length_power2` 个 int64 shared bitonic | `topk≠8 || rows<64`；`topk<=16`、`E<=512`；dtype bf16/half/float；ids int32/int64（`mcoplib/op/router_bias_topk.cu:579-686`） |
| swiglu token-centric | 2×inner 输入读与 absmax 归约 | WARP=64、WPB=4→block=256；`VPT=inner/512`（1536→3）；RPW=1(<1024)/2(<4096)/4(else)；grid=ceil(num_routed/(4·RPW)) | 每 warp 顺序 RPW 行；`s_start[128]` 缓存专家起点；二分查专家、跨边界重载 `sm[VPT][8]`；`warp_absmax` 4 步 16-lane+组间 xor16/32；寄存器直打包 8B 写 | `inner_hidden%512==0` 且 VPT∈{1..6,8}；y dtype fp8_e4m3fn/int8（`mcoplib/op/moe_swiglu_dq.cu:298-340`、`:387-439`） |
| swiglu fallback | 小行数/未 512 对齐 | block=512；grid=(E, ceil(sm_count/E))；CUB `BlockReduce<float,512>`；NUM_VT≤4 | 每线程扫 `i=tid*8` 步长 4096；fp32 `reg_i` 暂存；block_absmax 写 scale；二轮量化；仅 int8 | 非 tokencentric：fp8 直接 TORCH_CHECK；int8 需 `inner%8==0` 且≤4 块（`mcoplib/op/moe_swiglu_dq.cu:231-294`、`:342-384`） |
| step4 K≤8 / K>8 | 小 K 权重复用 vs 大 K 归约并行 | K≤8：block=256，grid=(ceil(ceil(H/8)/256), T)，每线程 N=8（16B）；K>8：block=(8,64)=512，grid=(ceil(ceil(H/8)/8), T)，SMEM `sm_acc[64][64]` fp32=16 KiB | K≤8：每线程顺序 k 循环 `acc += float(reg)*w[k]`；K>8：threadIdx.y 分摊 K 步长 64，SMEM 后 32→1 树归约（每步 sync），y==0 写回 | `K<=8` → opt kernel；`H%N==0` 用 N=8 否则 N=1；`K>8` → SMEM tree（`mcoplib/op/moe_step4_weighted_topk_gather.cu:80-160`） |
| moe_gather bijective / reverse | 行数少填充 AP vs 多专家写同 token | bijective：`VPT=8`，block=`H/8`（1536→192=3 waves），grid=`ceil(D/spb)`，spb∈{1,2,4,8} 按 `ceil(D/spb)>=mpc*32`；reverse：grid=tokens，block=`H/8` 或 min(256,H)，`build_dst_info` 原子分槽，topk 特化 {2,4,6,8,16} | bijective hoist `spb` 行输入/权重/scale/目标行使 MLP=spb；reverse 每 block 一目标 token 循环 topk 项累加；`tokens%2048==0` 用 `dst_row=((tile*2654435761u)%ntile)*2+lane` 置换 | `D<=tokens && H%8==0` 走 bijective；否则 reverse（要求 `D==tokens*topk`），不匹配走 generic 标量（`mcoplib/op/moe_gather.cu:299-380`） |

- 注册面：`op/pybind.cpp` 暴露 `fused_moe_gate_deepseek`/`fused_moe_gate_opt`（`mcoplib/op/pybind.cpp:260-285`）及 `moe_softmax_topk`、`moe_swiglu_dynamic_quantize`、`moe_gather`、`step4_weighted_topk_gather`、`router_bias_topk`、`moe_finalize_routing`（`mcoplib/op/pybind.cpp:81-82`、`:148-167`、`:223-232`、`:429-438`）。`moe_init_routing_v4_mx4.cu` 不单独绑定，由 `moe_init_routing_v4.cu` 调 `launch_mx4_quantize_scatter`（调用方负责 full-tile 分派，`mcoplib/op/moe_init_routing_v4_mx4.h:7-12`）。

## 硬件约束方程与执行时序

按 [c500 硬件卡](../../../metax/hardware/guides/c500.md)：AP=2048 threads（4 PEU×8 waves×64）、64 KiB shared、每 wave 上限 256 MTREG/104 STREG，保守公式 `StaticActiveWarp = min(floor(2048/mtreg), floor(800/streg))`（`c500.md:178`，104 STREG→7 waves/PEU）。本族 wave 换算：64 线程=1 wave、128=2、192=3、256=4、320=5、384=6、448=7、512=8（AP 上限）。

- **MX4 比例**：32 bf16（64 B）→ 16 B `uint4` + 1 B E8M0 = **17 B / 32 elem = 0.53125 B/elem**；每 4096 片段 = 64 lanes × 32 × 2 半边（`lane*32` 与 `2048+lane*32`）；scale `group=fragment/32+lane`，第二半边写 `+64`。H=8192 → 256 组/行 = 4,096 B 数据 + 256 B scale；topk 份复制写回（`mcoplib/op/moe_init_routing_v4_mx4.cu:185-200`）。
- **Finalize slice**：`k<=4096` 动态 SMEM=`4k` B（k=4096→16,384 B）；block=256；每 block 切片 `256×VMAX` 元素（bf16 即 2,048 元素=4,096 B）；每 kk 在飞 2×16 B（x+bias）；`__launch_bounds__(1024)`（`mcoplib/op/moe_finalize_routing.cu:76-130`、`:350-387`）。
- **Softmax**：64-lane 串行 block=512（8 waves），SMEM `8·MAX_K·8` B（MAX_K=16→1,024 B）；16-lane 子组 block=256，4 rows/warp×WPC=16 rows/CTA，`sort8_desc` 19 次比较 + 4 步 merge（每步 8 个独立 shuffle，关键路径 4 次 shuffle 延迟）；w8bitonic block=256，32 rows/CTA，3 步 merge；w4bitonic 16 rows/warp、8 次 16B `ldg_b128_reg_async`；Sort 模式 `smem=rows_per_cta·warps_per_row·topk·8` B 且 `warps_per_row·topk<=64`（`mcoplib/kernel/moe_softmax_topk.cuh:1270-1365`、`:1740-2125`；`mcoplib/op/moe_softmax_topk.cu:294-307`）。
- **Gate**：block=E（256/320/384/448→4/5/6/7 waves）；1-group 路径 `max_cache[64][2]`（bf16 256 B/fp32 512 B）且需 `E/64·TOPK<=64`（E=256/TOPK=8→32；E=448/TOPK=8→56；TOPK=9→63）；grouped 路径额外 `shared_group_weights[8][2]`、`shared_group_idex[8]`、`shared_experts[32][2]`（`mcoplib/kernel/fused_moe_gate_deepseek.cuh:129-315`、`:376-401`）。
- **router_bias_topk 快路径**：block=(64,8)=512；SMEM `int64_t[8][256]`=16,384 B；每 lane 8 专家（float 32 B/bf16 16 B）；8 次 16-lane GroupSelect + 4+2 轮 64-key 归并 + 1 次 64-lane bitonic（fold_key 把权重位保序映射、`~index` 折叠）；小路径 SMEM=`col_num*4+next_pow2(ceil(col_num/64)*topk)*8` B（E=256/topk=8→1,280 B）（`mcoplib/op/router_bias_topk.cu:217-240`、`:342-380`、`:406-556`）。
- **swiglu token-centric**：`VPT=inner/512`（1536→3）；`reg_g[VPT][8]` 与 `sm[VPT][8]` 各 32·VPT B（VPT=3→96 B）；block=256，SMEM `s_start[128]`=512 B；`warp_absmax`=4 步 `shfl_down_16`(8,4,2,1)+`shfl(lane&48,width64)`+`xor16/xor32`（6 次 shuffle/64-lane）。FP8 每 4 元素 1 次 `cvt_pk4`，8 元素 `uint2`；INT8 8 元素 `float2`（`mcoplib/op/moe_swiglu_dq.cu:90-101`、`:107-229`）。
- **step4 / gather**：step4 K>8 SMEM=`64×64×4`=16,384 B、512 线程；K≤8 grid.x=`ceil(ceil(H/8)/256)`。gather bijective block=`H/8`（1536→192=3 waves），每 block `spb` 行（spb=8→128 B/lane 输入），目标 grid `mpc*32`（104 AP→3,328；D=4096 时 ceil(4096/8)=512、/2=2048 均<3,328→spb=1）；reverse `dst_info`=[tokens,topk,2] int32=`8·topk` B/token（`mcoplib/op/moe_step4_weighted_topk_gather.cu:127-160`；`mcoplib/op/moe_gather.cu:299-345`）。

```
moe_finalize_routing_v2_sm_kernel  (row i=blockIdx.x, slice j=blockIdx.y*256*VMAX + tid*VMAX)
  sm_buffer[0..k) = expanded_row_idx[i*k+kk 或 i+kk*num_rows]; __syncthreads()
  acc[VMAX] = x1 (+ x2)                         // raw float4 LDG，使用点转换
  rn = sm[0]; if rn>=0: rxn=x[rn]; rbn=bias[e0]
  for kk in 0..k-1:
      rn1 = sm[kk+1] -> ISSUE rxq, rbq (16B each)     // 深度 1 预取，无数据依赖
      if rn>=0: acc += scale[ik+kk]*(to_f2(rxn)+to_f2(rbn))
      rn,rxn,rbn = rn1,rxq,rbq
  out[i*h+j] = fm_f(acc)                        // 16B 写，fp8 clamp ±448

gate 1-group (每 block 一行、tid=专家号)
  fw=w[tid]; s=rcpf(1+expf(-fw)); global_score[tid]=s
  key=pack(bf16(s)+bf16(bias[tid]), tid); warpSortDescending<64>(key)
  wave_lane<TOPK -> max_cache[wave_lane + wave_idx*TOPK]; wave0 再按 64 排序
  tid<TOPK 得 top_k_idx; 权重阶段: deepseek 直接 / SGLANG 末槽换共享专家 id; renorm/scale -> output
```

## Trick 五问速记表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| MX4 rankwave 缓存 inverse rank + width=64 shfl | 每 token 仅 1 次 coalesced rank load（原 topk 次） | 仅 `hidden==8192 && 0<topk<=64`；`lane>=topk` 不读 inverse；两套 kernel 代码 | rank 为 int32，位精确；量化编码不变 | hidden≠8192、topk>64、topk=0 退回 generic；topk=1 收益小却多 shfl 链 | kernel/协议 |
| E2M1/E8M0 纯整数位运算（无 FP4 指令/查表） | 省特殊函数与查表内存，可在无原生 FP4 指令的 MACA 执行 | 32 路展开代码量大；4096 片段内串行 amax 链；amax 先截断 bf16（`&0x7fff0000`） | 精确复现 `e2m1_bf16_rne`：subnormal 阈值 0x3e80/0x3f40、normal `>>6` RNE + 饱和码 7；`max_exp==255` 写 255 且 inv=NaN；scale `max(max_exp-2,0)` | 非 bf16 输入不支持；bf16-truncated amax 在边界值与 fp32 参考可差 1 码 | 精度/编码 |
| Finalize SMEM 索引缓存 + 深度 1 预取 | 省 k 轮索引全局读；预取隐藏 x/bias 16B 延迟 | 需 `k<=4096`；k=1 无流水收益；`r<0` 使预取依赖 SMEM 数据 | `acc += s*(x+bias)`（bias 在 scale 内），`x1+x2` 在 scale 外；fp32 累加后一次 RNE/FP8 clamp | `k>4096` 退回全局索引；`H%VMAX!=0` 退 VEC=1 标量，带宽降 VMAX 倍 | kernel/流水 |
| 无原子按输出行独占 finalize | 省 atomic 争用与 L2 序列化；结果确定 | grid.x=num_rows，行数小并行度低；`__launch_bounds__(1024)` 约束寄存器 | 累加顺序固定 `kk=0..k-1`，同输入同结果 | num_rows 极小（1~8）只有 1 block/行；行数大时充足 | kernel/调度 |
| 64-lane 串行 argmax 静态下标屏蔽 | 避免 `vals[dynamic]` 落 local memory（注释称 ~10× 断崖） | 每轮扫 VPT 比较；6 步 shfl 串行；shared s_lg/s_i 1 KiB 级 | 在 raw logit 选择；平手小 id；rank0 为 row max，仅 k 个 exp 后 rcpf(sum) | 非 float、E>896、topk>16 不可用；VPT 接近 14 时寄存器压力大 | kernel/精度 |
| w8/w4/w16 bitonic 全 lane 归并（PackedTopK + sort8/mergeKeepTop8） | 8 轮 argmax 的 32 次串行 shuffle → 4 步×8 独立 shuffle（w8 仅 3 步）；renorm 无跨 lane 通信 | 每 lane 保 8 个 PackedTopK（16×32-bit 寄存器）；w4 需 8×float4；仅 topk∈{4,8,16} 精确（w8 3 步仅对 top-8 精确） | union{float value; int32 expert} 按 value 降序、平手 expert 升序；sort8=19 compare-exchange；merge `max(a[i],b[7-i])`+HALVE；exp 只算 k 个 | E≠128 不触发 w8/w4；非 float 或 topk∉{4,8,16} 退回；MAX_K 不匹配返回 false | kernel/算法 |
| 16-lane 子组（SUBW=16）限制在 fast-shuffle 域 | 避免跨 16 组慢 shuffle；64-lane wave 并行 4 行 | 每行 16 lane 分 `vpt16=ceil(E/16)` 专家；E=128 每 lane 8 专家；E>224 不可用 | 同上；`base0=lane*4, base1=64+lane*4` 覆盖 0..127 | E>224 回 64-lane；非 float 走标量/半精度 load | warp 子组 |
| `router_bias_topk` 16-lane GroupSelect + 16 KiB SMEM 归并 + fold_key | 8 行/block 并行；SMEM 归并免全局排序；u64 单次比较 | 16 KiB 静态 SMEM；每 lane 8 个 int64 key；仅 topk==8 特化；rows<64 退小路径；col_num≤512 | 先选 `sigmoid(x)+bias`（`rcpf(1+expf(-x))+bias`），选后减 bias；renorm=选中 sigmoid 和；平手 index 升序；NaN 行写 0 与 `nan_row_i_out` | topk≠8 或 rows<64 走 512 线程小路径；bf16 路径先 bf16 舍入 sigmoid 再加 bias | kernel/排序 |
| swiglu 64-lane 单 warp/行 + 寄存器 absmax | 省 SMEM 归约与 barrier；1 wave/行，grid 铺满 AP；smooth 仅边界重载 | 需 `inner%512==0`；`total_experts<=128`；VPT≤8；输入需按专家连续 | `sig=g*rcpf(1+expf(-g))`；`go=u*sig*smooth`；`scale=absmax/QMAX`（448/127）；`tmp_scale=QMAX/absmax`，零行置 0；fp8 clamp ±448→cvt_pk4；int8 RNE | fallback 仅 int8（fp8 报错）且 `tmp_scale=127*rcpf` 无零行保护；fallback 的 N==4 对 half/bf16 不可达 | kernel/精度 |
| moe_gather bijective 行提升 + swizzle | hoist spb 行 load 使 MLP=spb；swizzle 用乘法哈希打散 L2/DRAM bank 冲突 | 需 `D<=tokens && H%8==0`；spb 大时 v[8]+w/sc/dst 寄存器多；swizzle 仅 `tokens%2048==0` | int8/fp8 合并 `scale*weight` 一次乘子；bf16 先乘权重再加 residual；`res_len==1` 广播（stride 0）；输出 `__float2bfloat16` | D>tokens 或 H%8 走 reverse（build_dst_info 原子分槽）；generic 标量版仅 256 线程/块 | kernel/内存调度 |
| `MOE_STK_MODE` 诊断开关 | 一环境变量切 12 种实验模式便于 A/B 探测读上限（Probe/ReadProbe 输出故意错误） | 静态缓存一次；非 auto 组合可能返回 false；Probe 结果不可用 | 不影响 auto 语义；Sort/bitonic 均 raw logit 选+仅 k 个 exp 重归一 | 误设 orig(2) 绕过新融合；probe/rprobe 输出无效 | host 诊断 |

## 源码证据（固定 HEAD）

固定快照 `maca-deepdive-mcoplib-39511c53`，仓库 `mcoplib`，完整修订 `39511c53f37e309128284b5fd0097cbe3ee721de`（GitHub `https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/<path>#L<s>-L<e>`）。

| 文件（repo/path:start-end） | 固定 SHA | 关键内容 |
|---|---|---|
| `mcoplib/op/moe_init_routing_v4_mx4.cu:11-259` | 39511c53f37e309128284b5fd0097cbe3ee721de | E2M1/E8M0 精确编码、tokens2/rankwave scatter 与 launcher |
| `mcoplib/op/moe_finalize_routing.cu:22-528` | 39511c53f37e309128284b5fd0097cbe3ee721de | 错误码/dtype、SMEM 索引缓存+预取 kernel、k>4096、launch 与入口 |
| `mcoplib/op/moe_fused_gate_opt.cu:9-96` | 39511c53f37e309128284b5fd0097cbe3ee721de | 固定模板表、scale 倒数、rand 共享专家 |
| `mcoplib/op/fused_moe_gate_deepseek.cu:14-138` | 39511c53f37e309128284b5fd0097cbe3ee721de | moe_type 0/1、双 dtype、24 组实例化 |
| `mcoplib/kernel/fused_moe_gate_deepseek.cuh:129-401` | 39511c53f37e309128284b5fd0097cbe3ee721de | group/1-group 排序、deepseek/sglang 权重阶段、fused_moegate_topk |
| `mcoplib/kernel/fused_moe_gate.cuh:1-440` | 39511c53f37e309128284b5fd0097cbe3ee721de | 架构宏映射、排序原语与 fused_deepseek_topk/fused_topk |
| `mcoplib/op/moe_softmax_topk.cu:42-510` | 39511c53f37e309128284b5fd0097cbe3ee721de | decode opt、launchFusedSoftmaxTopk 全表、fallback 与 host 入口 |
| `mcoplib/kernel/moe_softmax_topk.cuh:1268-2667` | 39511c53f37e309128284b5fd0097cbe3ee721de | 64-lane 串行、16-lane 原语、w4/w8/w16 bitonic、Sort |
| `mcoplib/op/moe_step4_weighted_topk_gather.cu:47-160` | 39511c53f37e309128284b5fd0097cbe3ee721de | K≤8 向量 kernel、K>8 SMEM 树归约 |
| `mcoplib/op/moe_swiglu_dq.cu:65-439` | 39511c53f37e309128284b5fd0097cbe3ee721de | token-centric 64-lane 快路径、warp_absmax、fallback、host 分派 |
| `mcoplib/op/router_bias_topk.cu:144-686` | 39511c53f37e309128284b5fd0097cbe3ee721de | 快/小路径、fold_key bitonic、host 校验分派 |
| `mcoplib/op/moe_gather.cu:49-457` | 39511c53f37e309128284b5fd0097cbe3ee721de | bijective/reverse/swizzle/generic 与路径选择 |
| `mcoplib/CMakeLists.txt:456-490` | 39511c53f37e309128284b5fd0097cbe3ee721de | 默认 op 扩展中 MoE 源文件列表 |

## 未决问题与验证边界

- 本卡为固定 HEAD 静态审计，**未编译、未在 C500/C550/C600-U 上运行**。仓内存在 `unit_test/test_moe_softmax_topk.py`、`test_fused_moe_gate_deepseek.py`、`test_fused_moe_gate_opt.py`、`test_router_bias_topk.py`、`test_moe_finalize_routing.py`、`test_moe_step4_weighted_topk_gather.py`、`test_moe_swiglu_dq.py`、`test_moe_swiglu_dynamic_quant_fp8.py`、`test_op_moe_gather.py`、`test_topk_softmax_decode256.py` 等测试文件，均未执行。
- **32-lane 逻辑 warp 与 MACA 64-lane wave 混用**：`kernel/moe_softmax_topk.cuh:8` 硬编码 `WARP_SIZE 32`（fallback `topkGatingSoftmax` 与 decode opt 的 `__launch_bounds__`/`__shfl_xor_sync(0xffffffff)`）；`kernel/fused_moe_gate.cuh` grouped 路径用 `warpSortDescending<32,0xffffffff>`/`<8,0x000000ff>`/`group_idx=tid/32`，而 deepseek 1-group 路径显式 64-lane。64-lane 硬件上 32-bit mask 的语义决定这些路径是否正确，是最高优先级上机验证项。
- **Gate opt 非确定性共享专家与 dtype**：`num_shared>1` 时 host `rand()` 生成 512 个 `num_experts + num_shared*tmp`（非确定且浮点乘后截断）；只按 `gating_outputs` dtype 实例化 `scalar_t` 并把 `correction_bias` 强转同类型，bias dtype 不同会重解释。
- **softmax 语义**：`pre_softmax` 参数在融合路径未使用（仅注释掉的 `if(!pre_softmax)` 分支）；`gating_output` 必须 float；`topk∉{4,8,16}` 返回 false 落入旧路径；`MOE_STK_MODE`/`MOE_STK_WPC`/`MOE_STK_RPS` 只读一次。
- **Finalize 校验边界**：raw API 注释明确形状/范围由调用方保证（`mcoplib/op/moe_finalize_routing.cu:389-394`）；torch 入口不校验 `bias.size(0)==E`、`scales/expert_idx` 与 `expanded_x` dtype 一致，`drop_pad_mode&1` 的 `(E,C,H)` 只检查 dim 不检查 E/C 关系。
- **swiglu 边界**：host 未断言 `y.size(-1)==inner`、`per_tokens_scale.numel()==num_routed`；fallback 零行时 `127*rcpf(0)` 产生 inf（快路径有 `absmax>0` 保护）；fallback 的 `N==4` 分支对 half/bf16 不可达。
- **router_bias_topk**：快路径仅 topk==8；小路径 renorm 用 `shfl_down_16` 8,4,2,1；`bias` 选后减回，平手 index 升序；校验 `E<=512`、`topk<=16`。
- **MX4 / gather / step4 契约**：MX4 假设 `hidden` 为 4096 倍数（无断言）；`capacity` 外与 `row<0` 丢弃；gather 输出固定 bf16、量化输入需 float32 每行 scale、`sm_count` 取当前设备属性；step4 仅 bf16 输入且权重 fp32。
- 性能未测：源码注释中的 1.44×（w8bitonic）、2.4×（sub16）、~329 GB/s read ceiling 等均为作者注释，本卡未复测、不外推加速比。
