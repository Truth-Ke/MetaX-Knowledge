---
type: Operator
title: 'McFlashInfer 原语：RMSNorm、Activation、PackBits、FastDiv、RoPE 与 Paged KV'
description: 'McFlashInfer@4d23f89f 固定源码深挖：norm.cuh 的 RMSNorm/FusedAddRMSNorm/Gemma（warp_size=32、block=(32,num_warps)、math::shfl_xor_sync 64-bit mask、vec_size=gcd(16/sizeof(T),d)、FusedAdd smem=(ceil_div(num_warps,4)*4+d)*4B、enable_pdl 未用）；activation.cuh 的 act_and_mul（1 CTA/token、vec_size=16/sizeof(T)、16B 对齐检查、silu __expf/gelu erf/gelu_tanh tanh）；quantization.cuh 的 PackBits/SegmentPackBits（CUB BlockLoad<bool,256,8>、big/little 位序、int64 start_offset vs uint32 循环、segment 缺 status 检查、indptr 强转 int32）；fastdiv __umulhi 与 math.cuh 包装（ptx_rcp 实为 1.f/x、shfl 64-bit mask）；pos_enc.cuh 半拆分/交错 RoPE、cos_sin cache 头并行 vs token 并行、Llama3.1 频域平滑与 reuse_half；paged_kv_t HND/NHD、AppendPagedKVCacheDecode/Kernel、BlockSparseIndices 转换与 paged_kv_mla_t 强制 ckv=512/kpe=64/vec_size=2；status draft，无上机实测。'
tags:
- task.implementation
- task.lookup
- task.validation
- topic.operators
- topic.kv_cache
- topic.precision
- topic.data_movement
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: fi-norm
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/norm.cuh#L30-L278
  locator: include/flashinfer/norm.cuh
  role: implementation
- key: fi-activation
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/activation.cuh#L28-L56
  locator: include/flashinfer/activation.cuh
  role: implementation
- key: fi-activation-cu
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/activation.cu#L22-L86
  locator: csrc/activation.cu
  role: implementation
- key: fi-activation-py
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/activation.py#L97-L211
  locator: flashinfer/activation.py
  role: reference
- key: fi-jit-activation
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/jit/activation.py#L25-L75
  locator: flashinfer/jit/activation.py
  role: implementation
- key: fi-quant
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/quantization.cuh#L30-L111
  locator: include/flashinfer/quantization.cuh
  role: implementation
- key: fi-quant-cu
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/quantization.cu#L22-L57
  locator: csrc/quantization.cu
  role: implementation
- key: fi-quant-py
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/quantization.py#L55-L160
  locator: flashinfer/quantization.py
  role: reference
- key: fi-fastdiv
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/fastdiv.cuh#L26-L107
  locator: include/flashinfer/fastdiv.cuh
  role: header
- key: fi-math
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/math.cuh#L44-L202
  locator: include/flashinfer/math.cuh
  role: header
- key: fi-utils
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/utils.cuh#L190-L309
  locator: include/flashinfer/utils.cuh
  role: header
- key: fi-vec
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/vec_dtypes.cuh#L311-L395
  locator: include/flashinfer/vec_dtypes.cuh
  role: header
- key: fi-pos-enc
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/pos_enc.cuh#L35-L208
  locator: include/flashinfer/pos_enc.cuh
  role: implementation
- key: fi-pos-enc-host
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/pos_enc.cuh#L568-L883
  locator: include/flashinfer/pos_enc.cuh
  role: implementation
- key: fi-rope-cu
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/rope.cu#L22-L247
  locator: csrc/rope.cu
  role: implementation
- key: fi-rope-py
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/rope.py#L285-L370
  locator: flashinfer/rope.py
  role: reference
- key: fi-page
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/page.cuh#L38-L411
  locator: include/flashinfer/page.cuh
  role: implementation
- key: fi-page-mla
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/page.cuh#L413-L646
  locator: include/flashinfer/page.cuh
  role: implementation
- key: fi-page-cu
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/page.cu#L22-L216
  locator: csrc/page.cu
  role: implementation
- key: fi-page-py
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/page.py#L181-L437
  locator: flashinfer/page.py
  role: reference
aliases:
- McFlashInfer RMSNorm warp32
- FusedAddRMSNorm smem d*4
- act_and_mul 16 byte 对齐
- PackBits CUB BlockLoad
- uint_fastdiv __umulhi
- McFlashInfer RoPE interleave reuse_half
- Llama3.1 smooth_a smooth_b
- AppendPagedKVCacheDecodeKernel
- append_paged_mla_kv_cache 512 64
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: rmsnorm-family
  operator: rmsnorm
  match:
    axis: last-dim
    residual_fusion: none|fused-add
    weight_bias: 0|1
    dtype: fp16|bf16
    layout: strided-row
  pending:
  - d-vec-size-divisibility
  - fused-add-smem-over-64KiB
  - warp32-vs-wave64-shuffle
  - enable-pdl-unused
  boundary: RMSNorm / FusedAddRMSNorm / GemmaRMSNorm / GemmaFusedAddRMSNorm 都在 include/flashinfer/norm.cuh；FusedAddRMSNorm 的 smem=(ceil_div(num_warps,4)*4+d)*4B，d>=16384 时超过 C500 每 block 64 KiB；enable_pdl 参数被接收但未使用；weight_bias=0 为普通 RMSNorm、=1 为 Gemma。
  semantics: 'out = x * rsqrt(mean(x^2, dim=-1) + eps) * (weight_bias + weight)；FusedAdd 先 residual_new = input + residual 并把 residual_new 写回 residual，再对 residual_new 做 RMSNorm 写回 input（input 被覆盖，residual 保留未归一化之和）；weight_bias=1 等价于 (1+weight)。'
  fields:
    input: '行主序 [num_rows, d]，stride_input 可非连续；FusedAdd 中被结果覆盖'
    weight: '[d] 连续；按 len(1+bias) 缩放：普通/Gemma RMSNorm 与 FusedAdd'
    residual: '仅 FusedAdd：与 input 同形，先被 input+residual 覆盖'
    output: '普通/Gemma 写 output；FusedAdd 写回 input（无独立 output 指针）'
  variants:
  - fi-norm-rmsnorm
  - fi-norm-fused
  - fi-norm-gemma
  evidence:
  - fi-norm
  - fi-utils
  - fi-vec
  - fi-math
- id: act-and-mul
  operator: silu_and_mul
  match:
    layout: gate-second-half-input
    dtype: fp16|bf16
    alignment: last-dim-16B-multiple
    per_token_grid: true
  pending:
  - tail-scalar-path
  - enable-pdl-unused
  - vec-size-16B-binding
  boundary: 一个 CTA 处理一个 token，input last dim=2*d（前 d 为 gate，后 d 为 up），输出 d；Python 层要求 input.shape[-1]*itemsize % 16 == 0，否则 ValueError；csrc 的 enable_pdl 参数未使用；DISPATCH 仅 fp16/bf16。
  semantics: 'out[t, i] = Activation(x[t, i]) * y[t, i]；x = input[t, :d]，y = input[t, d:2d]；silu = x/(1+__expf(-x))，gelu = x*0.5*(1+erf(x/sqrt2))，gelu_tanh = x*0.5*(1+tanh(0.7978845608028654*(x+0.044715*x^3)))。'
  fields:
    input: '[num_tokens, 2*d]（最后一维 2 倍输出宽度）'
    output: '[num_tokens, d]；走 vec_t<float> cast_load/cast_store 以 16/sizeof(T) 个元素为向量'
    activation: 'silu | gelu | gelu_tanh 三个编译期函数指针模板参数'
  variants:
  - fi-act-torch-jit
  evidence:
  - fi-activation
  - fi-activation-cu
  - fi-activation-py
  - fi-jit-activation
- id: packbits
  operator: packbits
  match:
    input: bool-1d
    bitorder: big|little
    segmented: optional-indptr
    dtype_out: uint8
  pending:
  - one-dimensional-assumption
  - int64-vs-uint32-start-offset
  - int32-indptr-cast
  - segment-missing-error-check
  boundary: PackBits 全局把 bool 数组打包为 uint8，SegmentPackBits 按 input_indptr/output_indptr 分段；Python `_packbits` 用 x.size(0) 计算输出长度并把 x 转 bool，隐含 1D；csrc segment 路径不检查 kernel 返回 status；indptr 被强转 int32*。
  semantics: '按 8 个 bool 打成一个 uint8；big: ret=(b0<<7)|...|b7；little: ret=(b7<<7)|...|b0；越界前半字节补 0（CUB BlockLoad default=0）；segment 的 new_indptr 满足 Δ=(len+7)//8。'
  fields:
    x: 'bool（Python 转 torch.bool）；1D，长度 num_elements'
    y: 'uint8，全局长度 (num_elements+7)//8；分段长度 (indptr[i+1]-indptr[i]+7)//8 按段累计'
    indptr: 'input_indptr[batch+1] 与 output_indptr[batch+1]（int32 传入 kernel）'
    bitorder: '字符串 "big"/"little"（"bit" 会被 csrc TORCH_CHECK 拒绝）'
  variants:
  - fi-packbits-cub
  evidence:
  - fi-quant
  - fi-quant-cu
  - fi-quant-py
- id: pos-encoding-rope
  operator: rope
  match:
    style: half-split|interleave
    cache: cos-sin-cache|on-the-fly
    llama31: optional-smooth
    dtype: fp16|bf16
    rotary_dim: prefix-subset
  pending:
  - head-dim-64-128-256-512
  - qk-contiguity-difference-llama31
  - interleave-reuse-half-cache-load
  - invalid-pos-idx
  boundary: pos_enc.cuh 支持 half-split（默认）与 interleave 两种布局、cos_sin_cache 与在线算频两套路径，以及 Llama3.1 的频域平滑；DISPATCH_HEAD_DIM 只允许 64/128/256/512；非 llama31 csrc 要求 q/k 最后一维连续，llama31 只 CHECK_CUDA；rotary_dim 可为 head_dim 的前缀子集。
  semantics: 'half-split: out[i] = x[i]*cos_i - sign*x[i+half]*sin_i（i<half），out[i+half]=x[i+half]*cos_i + x[i]*sin_i；interleave: out[i] = x[i]*cos -/+ x[i^1]*sin（偶数位取负）；cos/sin 来自 __sincosf(offset*freq) 或 cos_sin_cache[pos]（R=2*rotary_dim，前一半 cos 后一半 sin）。'
  fields:
    q/k: '[nnz, H, D]（或 batch 维由 indptr/offsets 给出）；D=head_dim，rotary_dim ≤ D'
    q_rope/k_rope: '输出/原位张量，可共享 stride 配置；interleave=True 表示最后一维交错布局'
    cos_sin_cache: '可选 [max_seq_len, 2*rotary_dim]，前一半 cos、后一半 sin（csrc 由 size(1) 取 rotary_dim）'
    pos_ids/indptr+offsets: 'int32 位置索引，二选一决定 batch 组织方式'
  variants:
  - fi-rope-pos-enc
  evidence:
  - fi-pos-enc
  - fi-pos-enc-host
  - fi-rope-cu
  - fi-rope-py
- id: paged-kv-append
  operator: append_paged_kv_cache
  match:
    layout: HND|NHD
    phase: decode|prefill|mla
    page_size: uint_fastdiv
    dtype: fp16|bf16
    head_dim: 64|128|256|512
  pending:
  - page-size-zero-division
  - mla-512-64-hard-lock
  - nnz-zero-grid
  - fp8-enable-macros
  boundary: AppendPagedKVCacheDecode 每 batch 一个 CTA、block=(HEAD_DIM/vec_size, num_heads)；AppendPagedKVCache 按 nnz 网格跨步、occupancy 查询后取 min(occ, ceil(nnz/num_sms))*num_sms 个 CTA；paged_kv_mla_t 强制 head_dim_ckv=512、head_dim_kpe=64、vec_size=2、bdx=256；page_size 经 uint_fastdiv 转换，0 会在 host 构造除以 0；head_dim 由 DISPATCH_HEAD_DIM 限制 64/128/256/512。
  semantics: '把 append 的 KV 写入分页缓存：decode 用 seq_len=(indptr[b+1]-indptr[b]-1)*page_size+last_page_len[b] 得 page_iter=indptr[b]+(seq_len-1)/page_size、entry=(seq_len-1)%page_size 后按 head_dim 拷贝每个 head；prefill 用 page_size.divmod(indptr[batch_indices[i]] * page_size + positions[i], page_iter, entry_idx) 定位后按 nnz 网格拷贝；MLA 以 ckv/kpe 两段缓存分别拷贝，只对 tx*vec_size<head_dim_kpe 写 kpe。'
  fields:
    paged_kv_cache: '[max_num_pages, H, page_size, D]（HND）或 [max_num_pages, page_size, H, D]（NHD）；最后一维连续，k/v 必须相同 strides（append_paged_kv_cache）'
    append_key/value: '[nnz, H, D]（last dim 连续；可带 stride_n/stride_h）'
    indices/indptr/last_page_len: 'int32；indptr[batch+1]；last_page_len[batch] 为每请求最后一页已用长度'
    mla: 'ckv_cache [pages, page_size, 512]、kpe_cache [pages, page_size, 64]；append_ckv [nnz,512]、append_kpe [nnz,64]'
  variants:
  - fi-page-paged-kv
  - fi-page-mla-kv
  evidence:
  - fi-page
  - fi-page-mla
  - fi-page-cu
  - fi-page-py
- id: fastdiv-and-math-wrappers
  operator: utility
  match:
    kind: integer-divmod-and-math-wrappers
    platform: maca-vs-cuda
  pending:
  - d-zero-behavior
  - ptx-rcp-fast-math
  - shfl-mask-64bit
  boundary: uint_fastdiv 在 __MACA_ARCH__ 下用 __umulhi(m,n)，非 MACA 用 64-bit 乘法后再 >>32；math.cuh 的 ptx_rcp 源码实现是 1.f/x 而非硬编码 rcp.approx（依赖 JIT -use_fast_math 才可能降到近似指令）；shfl_xor_sync 用 uint64_t(-1) 64-bit mask。
  semantics: 'divmod: q = ((__umulhi(m, n) + a*n) >> s)，r = n - q*d（d==1 时 q=n）；math::ptx_exp2/log2 用 __builtin_exp2f/__log2f，CHECK_NANS 时把 subnormal 置为带符号零；rsqrt 用 rsqrtf；tanh 用 tanhf。'
  fields:
    uint_fastdiv: 'host 模板构造 m/s/a 魔数；device 端 /、%、divmod 用乘高位替代除法'
    math: 'ptx_exp2/ptx_log2/ptx_rcp/shfl_xor_sync/rsqrt/tanh 的 fp32 与 half/half2 重载'
  variants: []
  evidence:
  - fi-fastdiv
  - fi-math
  - fi-utils
variants:
- id: fi-norm-rmsnorm
  contract: rmsnorm-family
  repository: McFlashInfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: include/flashinfer/norm.cuh
  backend: maca-cuda-compat
  language: cpp
  applicability:
    chips:
    - c500
    - c550
    - c600u
    dtypes:
    - fp16
    - bf16
    shape_constraints:
    - 'vec_size = gcd(16/sizeof(T), d), block_size=min(1024, d/vec_size), num_warps=ceil_div(block_size,32), nthrs=(32,num_warps)'
    - 'smem = num_warps * 4 bytes; 两阶段归约：warp_level 32-lane shuffle + 第一 warp 跨 warp'
    - 'enable_pdl 参数存在但未使用'
  selection:
    default: 'RMSNorm/GemmaRMSNorm 用 RMSNormKernel；weight_bias=0/1 区分'
  evidence:
  - fi-norm
- id: fi-norm-fused
  contract: rmsnorm-family
  repository: McFlashInfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: include/flashinfer/norm.cuh
  backend: maca-cuda-compat
  language: cpp
  applicability:
    chips:
    - c500
    - c550
    - c600u
    dtypes:
    - fp16
    - bf16
    shape_constraints:
    - 'FusedAddRMSNormKernel: residual += input（写回 residual），x=float(input)+float(residual) 暂存 smem_x 后归一化写回 input'
    - 'smem_size=(ceil_div(num_warps,4)*4 + d)*4 bytes；d>=16384 时超过 C500 64 KiB block 上限'
    - '无条件调用 cudaFuncSetAttribute(MaxDynamicSharedMemorySize, smem_size)'
  selection:
    default: '需要融合残差加时用 FusedAddRMSNorm/GemmaFusedAddRMSNorm；注意 input 被覆盖、residual 保留未归一化之和'
  evidence:
  - fi-norm
- id: fi-norm-gemma
  contract: rmsnorm-family
  repository: McFlashInfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: include/flashinfer/norm.cuh
  backend: maca-cuda-compat
  language: cpp
  applicability:
    chips:
    - c500
    - c550
    - c600u
    dtypes:
    - fp16
    - bf16
    shape_constraints:
    - 'GemmaRMSNorm/GemmaFusedAddRMSNorm 与普通版共享 kernel，仅 weight_bias=1.f'
  selection:
    default: 'Gemma 模型权重按 (1+weight) 缩放时使用'
  evidence:
  - fi-norm
- id: fi-act-torch-jit
  contract: act-and-mul
  repository: McFlashInfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: csrc/activation.cu
  backend: maca-cuda-compat
  language: cpp
  applicability:
    chips:
    - c500
    - c550
    - c600u
    dtypes:
    - fp16
    - bf16
    shape_constraints:
    - 'grid(num_tokens), block(min(d/vec_size, 1024)), vec_size=16/sizeof(T)'
    - 'Python 检查 input.shape[-1]*itemsize % 16 == 0'
    - 'silu: x/(1+__expf(-x)); gelu: erf; gelu_tanh: tanh 多项式近似'
  selection:
    default: 'JIT 模板 gen_act_and_mul_module(act_func_name, act_func_def) 生成每个激活的独立扩展'
  evidence:
  - fi-activation-cu
  - fi-jit-activation
- id: fi-packbits-cub
  contract: packbits
  repository: McFlashInfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: include/flashinfer/quantization.cuh
  backend: maca-cuda-compat
  language: cpp
  applicability:
    chips:
    - c500
    - c550
    - c600u
    dtypes:
    - bool
    shape_constraints:
    - 'PackBits: 256 threads，8 bits/thread，grid=ceil_div(n, 2048)'
    - 'SegmentPackBits: grid=batch_size，256 threads/segment，段内循环 start_offset uint32'
    - 'CUB BlockLoad<bool,256,8,BLOCK_LOAD_VECTORIZE>'
  selection:
    default: 'packbits 为全局打包；segment_packbits 按 indptr 分段并返回 new_indptr'
  evidence:
  - fi-quant
  - fi-quant-cu
- id: fi-rope-pos-enc
  contract: pos-encoding-rope
  repository: McFlashInfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: include/flashinfer/pos_enc.cuh
  backend: maca-cuda-compat
  language: cpp
  applicability:
    chips:
    - c500
    - c550
    - c600u
    dtypes:
    - fp16
    - bf16
    shape_constraints:
    - 'DISPATCH_HEAD_DIM ∈ {64,128,256,512}'
    - 'bdx = HEAD_DIM / vec_size; num_threads = max(128, bdx); bdy = num_threads / bdx'
    - 'cos_sin_cache 形状 [max_seq_len, R]，前一半 cos 后一半 sin；interleave 用 reuse_half 读取 cos[i/2]/sin[i/2]'
  selection:
    default: '5 个 host launcher：CosSinCache（含 head-parallelism 回退）、PosIds、Rotary(offsets/indptr)、InPlace、Llama31 两版本'
  evidence:
  - fi-pos-enc
  - fi-pos-enc-host
  - fi-rope-cu
- id: fi-page-paged-kv
  contract: paged-kv-append
  repository: McFlashInfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: include/flashinfer/page.cuh
  backend: maca-cuda-compat
  language: cpp
  applicability:
    chips:
    - c500
    - c550
    - c600u
    dtypes:
    - fp16
    - bf16
    shape_constraints:
    - 'DISPATCH_HEAD_DIM ∈ {64,128,256,512}；vec_size=max(16/sizeof(DType), HEAD_DIM/32)；bdx=HEAD_DIM/vec_size；bdy=num_heads'
    - 'Decode: grid=batch_size, nthrs=(bdx, num_heads)；Prefill: grid=min(occ, ceil_div(nnz,num_sms))*num_sms'
    - 'page_size 以 uint_fastdiv 存储，host 构造要求 page_size>0'
  selection:
    default: 'decode 追加单 token 用 AppendPagedKVCacheDecode；批量/ragged 追加用 AppendPagedKVCache'
  evidence:
  - fi-page
  - fi-page-cu
- id: fi-page-mla-kv
  contract: paged-kv-append
  repository: McFlashInfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: include/flashinfer/page.cuh
  backend: maca-cuda-compat
  language: cpp
  applicability:
    chips:
    - c500
    - c550
    - c600u
    dtypes:
    - fp16
    - bf16
    shape_constraints:
    - 'FLASHINFER_CHECK head_dim_ckv==512 且 head_dim_kpe==64'
    - 'vec_size=2, bdx=256 threads, grid=min(occ, ceil_div(nnz,num_sms))*num_sms'
    - 'kpe 仅在 tx*vec_size < 64 时拷贝'
  selection:
    default: 'MLA KV cache 写入用 append_paged_mla_kv_cache（Python docstring 亦强调 only support ckv=512 and kpe=64）'
  evidence:
  - fi-page-mla
  - fi-page-cu
  - fi-page-py
claims:
- id: norm-family-contract
  kind: code
  section: RMSNorm 家族：32-lane 归约、FusedAdd smem 与 Gemma bias
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fi-norm
  - fi-math
  - fi-utils
  - fi-vec
- id: activation-packbits
  kind: code
  section: Activation 与 PackBits：逐 token 向量化与 CUB 位打包
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fi-activation
  - fi-activation-cu
  - fi-activation-py
  - fi-jit-activation
  - fi-quant
  - fi-quant-cu
  - fi-quant-py
- id: fastdiv-math
  kind: code
  section: FastDiv、math 包装与类型分派宏
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fi-fastdiv
  - fi-math
  - fi-utils
  - fi-vec
- id: rope-pos-encoding
  kind: code
  section: RoPE：半拆分/交错、cos_sin cache 与 Llama3.1 频域平滑
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fi-pos-enc
  - fi-pos-enc-host
  - fi-rope-cu
  - fi-rope-py
- id: page-kv-append
  kind: code
  section: Paged KV：HND/NHD、Append kernel 与 MLA 512/64 硬约束
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fi-page
  - fi-page-mla
  - fi-page-cu
  - fi-page-py
---

## 核心结论

1. **RMSNorm 家族是固定 32-lane 归约 + (32, num_warps) 线程块**：`warp_size = 32`（硬编码）、`thread_id = tx + ty*32`、每 warp 用 `math::shfl_xor_sync`（mask 为 `uint64_t(-1)`）做 16/8/4/2/1 蝶形归约，再由 `ty==0` 的第一 warp 跨 warp 归约 `smem[ty]`；`rms_rcp = math::rsqrt(smem[0]/d + eps)`，输出为 `input * rms_rcp * (weight_bias + weight)`，FusedAdd 版本先把 `input+residual` 写回 `residual` 并暂存 `smem_x`，再归一化写回 `input`（`McFlashInfer/include/flashinfer/norm.cuh:30-98`、`:121-206`、`McFlashInfer/include/flashinfer/math.cuh:140-175`）。
2. **FusedAddRMSNorm 的 SMEM 随 d 线性增长，是最容易撞 C500 64 KiB 的原语**：`smem_size = (ceil_div(num_warps,4)*4 + d) * sizeof(float)`，`smem_x` 是 fp32 的 d 个元素（外加 16B 对齐的 warp 槽）；d=16384 时仅 `d*4` 就已是 65536 B，再加 warp 槽超过 64 KiB，且 launch 无条件调用 `cudaFuncSetAttribute(MaxDynamicSharedMemorySize, smem_size)`（`McFlashInfer/include/flashinfer/norm.cuh:133-134`、`:218-227`、`:264-274`、[c500.md](../../../metax/hardware/guides/c500.md)）。
3. **Activation 是“一 CTA 一 token”的纯带宽 kernel**：`act_and_mul_kernel` 的 `token_idx=blockIdx.x`、`offset=token_idx*2*d`，以 `vec_size=16/sizeof(T)`（fp16/bf16 为 8）做 `vec_t<float>::cast_load/cast_store`，尾部用标量 `remaining_offset = d - d % (stride*vec_size)` 补齐；`silu` 用 `__expf`，`gelu` 用 `erf`，`gelu_tanh` 用 `math::tanh` 多项式；Python 层要求 `input.shape[-1]*itemsize % 16 == 0`，`enable_pdl` 参数存在但 csrc 未使用（`McFlashInfer/include/flashinfer/activation.cuh:28-56`、`McFlashInfer/csrc/activation.cu:22-86`、`McFlashInfer/flashinfer/activation.py:121-122`、`:163-164`、`:201-202`）。
4. **PackBits/SegmentPackBits 是 CUB `BlockLoad<bool,256,8,BLOCK_LOAD_VECTORIZE>` 的 8-bit 打包器**：全局 kernel 256 线程、每线程 8 bit、grid=`ceil_div(n, 2048)`；big 位序 `b0<<7 | ... | b7`，little 反序；segment kernel grid=batch、段内 `start_offset` 为 `uint32_t`（不是 int64_t），csrc segment 路径算出的 `status` 未被 `TORCH_CHECK` 检查；Python `segment_packbits` 用 torch cumsum 算 `new_indptr` 并 `.item()` 同步，把 indptr 转 int32（`McFlashInfer/include/flashinfer/quantization.cuh:41-111`、`McFlashInfer/csrc/quantization.cu:38-57`、`McFlashInfer/flashinfer/quantization.py:55-160`）。
5. **FastDiv 在 MACA 上用 `__umulhi(m,n)` 替代 64-bit 乘法，math 包装的语义与注释有差距**：`uint_fastdiv::divmod` 与 `operator/` 在 `__MACA_ARCH__` 下走 `q = __umulhi(m,n); q += a*n; q >>= s`，非 MACA 走 `((unsigned long long)(m*n))>>32` 后再同两步；`math::ptx_rcp` 源码是 `1.f/x`（依赖 JIT `-use_fast_math` 才可能变近似，注释中的 `rcp.approx` 不是硬编码 asm）；`shfl_xor_sync` 用 64-bit `uint64_t(-1)` mask（`McFlashInfer/include/flashinfer/fastdiv.cuh:69-107`、`McFlashInfer/include/flashinfer/math.cuh:44-202`、`McFlashInfer/flashinfer/jit/core.py:126-155`）。
6. **RoPE 与 Paged KV 的硬门控都在头文件里**：RoPE 通过 `DISPATCH_HEAD_DIM` 只接受 64/128/256/512，支持 half-split（默认）与 interleave（`interleave=True` 时用 `reuse_half` 只取 cos/sin 前半），cos_sin_cache 的 `rotary_dim` 由 `cos_sin_cache.size(1)` 推出；Paged KV 同样只接受 head_dim 64/128/256/512，`paged_kv_mla_t` 强制 `head_dim_ckv==512`、`head_dim_kpe==64`、`vec_size=2`、256 线程，append decode 一个 CTA 处理一个 batch 且 block=(HEAD_DIM/vec_size, num_heads)（`McFlashInfer/include/flashinfer/utils.cuh:190-217`、`McFlashInfer/include/flashinfer/pos_enc.cuh:190-208`、`McFlashInfer/csrc/rope.cu:109-156`、`McFlashInfer/include/flashinfer/page.cuh:345-363`、`:604-642`）。

## RMSNorm 家族：32-lane 归约、FusedAdd smem 与 Gemma bias

### 四个入口

| 入口 | kernel | weight_bias | 写回 | 备注 |
|---|---|---|---|---|
| `RMSNorm` | `RMSNormKernel` | 0.0 | `output` | 读 input 两遍（gmem reload） |
| `GemmaRMSNorm` | `RMSNormKernel` | 1.0 | `output` | 等价 `(1+weight)` |
| `FusedAddRMSNorm` | `FusedAddRMSNormKernel` | 0.0 | `input` 覆盖 | residual 写回 `input+residual`；`smem_x` 存 fp32 的和 |
| `GemmaFusedAddRMSNorm` | `FusedAddRMSNormKernel` | 1.0 | `input` 覆盖 | 同上，weight bias=1 |

实现依据：`McFlashInfer/include/flashinfer/norm.cuh:30-98`、`:101-119`、`:121-206`、`:209-231`、`:234-252`、`:255-278`。

### 归约与配置公式

```
vec_size   = gcd(16 / sizeof(T), d)          # 保证向量访问与 d 的整除
block_size = min(1024, d / vec_size)
num_warps  = ceil_div(block_size, 32)
nthrs      = (32, num_warps)                  # blockDim.x=32, blockDim.y=num_warps
nblks      = (batch_size)
smem_RMS   = num_warps * 4 bytes
smem_Fused = (ceil_div(num_warps, 4) * 4 + d) * 4 bytes
rounds     = ceil_div(d, VEC_SIZE * num_warps * 32)
```

（`McFlashInfer/include/flashinfer/norm.cuh:104-117`、`:212-228`、`:237-250`、`:258-275`。）

- 归约：每个线程累计 `sum_sq`（`float(input_vec[j])^2`），先 `for offset=16..1: sum_sq += shfl_xor_sync(sum_sq, offset)`（32-lane 内蝶形）；`smem[ty]=sum_sq; __syncthreads();` 后由 `ty==0` 的 warp 读 `tx<num_warps ? smem[tx] : 0` 再做一次 16..1 蝶形并把总和写 `smem[0]`；`__syncthreads()` 后所有线程读 `smem[0]` 算 `rms_rcp=rsqrt(smem[0]/float(d)+eps)`（`:44-77`）。
- 第二遍：普通版重新从 gmem 读 `input` 与 `weight`；FusedAdd 版从 `smem_x` 读 fp32 和（不重读 input），因此 input 只读一遍但 SMEM 为 d 个 float（`:79-97`、`:186-205`）。
- 向量访存：`vec_t<T, VEC_SIZE> input_vec` 的 `load/store` 用 16B 对齐向量；`vec_size` 由 `std::gcd(16/sizeof(T), d)` 保证 `d` 可被向量宽整除；`DISPATCH_ALIGNED_VEC_SIZE` 只允许 16/8/4/2/1（`McFlashInfer/include/flashinfer/norm.cuh:104`、`McFlashInfer/include/flashinfer/utils.cuh:243-275`）。
- `math::rsqrt` 实际是 `rsqrtf`（`McFlashInfer/include/flashinfer/math.cuh:158-175`）；`CHECK_NANS` 编译宏打开时先把 subnormal 清成带符号 0 再算，`#else` 直接 `rsqrtf`（`math.cuh:44-61`、`:67-84`、`:158-175`）。
- `vec_cast<maca_bfloat16, float>` 在 vec_size>1 时用 `__builtin_mxc_cvt_pk_f32tobf16({src[2i], src[2i+1]})` 两两打包，标量用 `__float2bfloat16`（`McFlashInfer/include/flashinfer/vec_dtypes.cuh:325-339`）。

### 风险与边界

- **FusedAdd 的 SMEM 上限**：`smem_size=(ceil_div(num_warps,4)*4 + d)*4`。以 bf16 `d=16384` 为例，光是 `d*4=65536` 已等于 C500 64 KiB 上限，再加至少 4 个 warp 槽（16 B）就超过；实际可用 d 上限约 `16384 - ceil_div(num_warps,4)*4`（还取决于 `cudaFuncSetAttribute` 是否成功）。`cudaFuncSetAttribute` 错误由 `FLASHINFER_CUDA_CALL` 转 TORCH 错误，不会静默截断（`McFlashInfer/include/flashinfer/norm.cuh:218-227`、`:264-274`）。
- **`enable_pdl` 未使用**：四个 host 函数都接收 `bool enable_pdl = false`，但 kernel launch 参数里没有使用（无 PDL 属性/`cudaLaunchAttribute`）（`:101-118`、`:209-231`、`:234-251`、`:255-278`）。
- **32-lane 归约在 64-lane wave 上的假设**：`warp_size` 硬编码 32，blockDim.x=32，`ty` 每行 32 线程；MACA wave=64 时相邻 `ty` 进入同一 wave，代码用 `shfl_xor_sync(..., offset<=16)` 且 mask 为 `uint64_t(-1)`（要求 64 lane 都参与）。xor 偏移 ≤16 不会跨 32-lane 半区，因此半区内归约仍成立，但 `__syncthreads` 与 `smem[ty]` 的写入依赖 blockDim 排布；需上机验证跨 `ty` 的 wave 配对没有隐藏依赖（`McFlashInfer/include/flashinfer/norm.cuh:36-41`、`:60-75`、`McFlashInfer/include/flashinfer/math.cuh:140-152`）。

## Activation 与 PackBits：逐 token 向量化与 CUB 位打包

### `act_and_mul_kernel`

- 每个 token 一个 CTA：`token_idx = blockIdx.x`、`thread_idx = threadIdx.x`、`stride = blockDim.x`、`offset = token_idx * 2 * d`；grid=`num_tokens`，block=`min(d/vec_size, 1024)`（`McFlashInfer/include/flashinfer/activation.cuh:29-34`、`McFlashInfer/csrc/activation.cu:35-51`）。
- 向量循环：`for idx=thread_idx; idx < d/vec_size; idx += stride`：`x_vec.cast_load(input+offset+idx*vec_size)`、`y_vec.cast_load(input+offset+d+idx*vec_size)`，`out_vec[i]=Activation(x_vec[i])*y_vec[i]`，`out_vec.cast_store(out+token_idx*d+idx*vec_size)`（`activation.cuh:36-46`）。`vec_t<float, vec_size>` 把 fp16/bf16 加载后转 float 计算再写回；对 bf16 转换用 `__builtin_mxc_cvt_pk_f32tobf16`（`McFlashInfer/include/flashinfer/vec_dtypes.cuh:325-339`）。
- 尾部：`remaining_offset = d - d % (stride * vec_size)`，随后标量循环 `for idx=thread_idx; idx < d % (stride*vec_size); idx += stride`，读 `input[offset+remaining_offset+idx]` 与 `input[offset+remaining_offset+d+idx]` 写 `out[token_idx*d+remaining_offset+idx]`（`activation.cuh:48-55`）。因此 `d` 不必是 16B 对齐就能正确覆盖尾部，但 Python 层仍强制 `input.shape[-1]*itemsize % 16 == 0`（`McFlashInfer/flashinfer/activation.py:121-122`、`:163-164`、`:201-202`）。
- 三个激活函数（`McFlashInfer/csrc/activation.cu:22-33`）：
  - `silu(val) = val / (1.0f + __expf(-val))`（用 `__expf`，非 `expf`）；
  - `gelu(val) = val * 0.5f * (1.0f + ::erf(val * M_SQRT1_2))`；
  - `gelu_tanh(val) = val * 0.5f * (1.0f + math::tanh(0.7978845608028654f * (val + 0.044715f * val^3)))`，其中 `math::tanh` 用 `tanhf`（`McFlashInfer/include/flashinfer/math.cuh:181-204`）。
- 注册与 JIT：`csrc/activation.cu` 定义 `silu_and_mul/gelu_tanh_and_mul/gelu_and_mul` 三个 host 函数（只接收 `enable_pdl` 但未用）；`flashinfer/jit/activation.py` 的 jinja 模板按 `act_func_name` 生成 `<name>_and_mul.cu` 并用 `gen_jit_spec` 编译（`McFlashInfer/csrc/activation.cu:35-86`、`McFlashInfer/flashinfer/jit/activation.py:25-75`）。JIT 的 `gen_jit_spec` 使用 `-DUSE_MACA`、fp16/bf16 enable 宏与 `--offload-arch=xcore1000/xcore1500`，无 FP8 enable 宏（`McFlashInfer/flashinfer/jit/core.py:58-65`、`:126-155`）。

### `PackBitsKernel` / `SegmentPackBitsKernel`

- `enum class BitOrder { kBig=0, kLittle=1 }`，`DISPATCH_BITORDER` 把字符串选择的位序抬成模板参数（`McFlashInfer/include/flashinfer/quantization.cuh:30-39`）。
- `PackBitsKernel<BITORDER>`：`start_offset = blockIdx.x * blockDim.x * 8`（`int64_t`），`tx=threadIdx.x`，`bool input_vec[8]`，`cub::BlockLoad<bool,256,8,cub::BLOCK_LOAD_VECTORIZE>::Load(input+start_offset, input_vec, num_elements - start_offset, /*default=*/0)`；big 位序 `ret = (b0<<7)|(b1<<6)|...|b7`，little 为反序；仅当 `start_offset + tx*8 < num_elements` 时写 `output[start_offset/8 + tx]`（`:41-59`）。Host 侧 `nthrs(256)`、`nblks = ceil_div(num_elements, 256*8)`（`:87-97`）。
- `SegmentPackBitsKernel<BITORDER,IdType>`：`bx=blockIdx.x`（每段一个 CTA）、`tx=threadIdx.x`、`num_elements = input_indptr[bx+1]-input_indptr[bx]`（`int64_t`），`for (uint32_t start_offset=0; start_offset<num_elements; start_offset += 8*blockDim.x)`；每轮 CUB `BlockLoad` 读 8*256=2048 个 bool，写 `output[output_indptr[bx] + start_offset/8 + tx]`（`:61-85`）。Host `nthrs(256)`、`nblks=batch_size`（`:99-111`）。
- `csrc/quantization.cu`：`packbits` 检查 `bitorder=="big"||"little"` 后调用 `PackBits` 并 `TORCH_CHECK(status==cudaSuccess)`；`segment_packbits` 检查 `input_indptr.size(0)-1 == batch_size`、`output_indptr.size(0)==batch_size+1`，随后调用 `SegmentPackBits(..., static_cast<int32_t*>(input_indptr.data_ptr()), static_cast<int32_t*>(output_indptr.data_ptr()), batch_size, ...)`——**注意 `cudaError_t status` 被赋值但后面没有任何 `TORCH_CHECK`**（`McFlashInfer/csrc/quantization.cu:22-36`、`:38-57`）。
- Python：`_packbits` 把 `x.to(torch.bool)`，y 形状 `((x.size(0)+7)//8,)`（只看第 0 维，隐含 1D），调用 JIT op `packbits`；`segment_packbits` 用 `seglen=indptr[1:]-indptr[:-1]`、`packed_len=(seglen+7)//8`、`indptr_new[1:]=cumsum(packed_len)`、`output_nnzs=indptr_new[-1].item()`（触发 host 同步），把 indptr/indptr_new 转 `torch.int32` 后调 `segment_packbits`（`McFlashInfer/flashinfer/quantization.py:55-66`、`:149-160`）。
- 边界：`SegmentPackBitsKernel` 的循环变量 `start_offset` 是 `uint32_t`，而 `num_elements` 是 `int64_t`；超过 2^32 bit（约 512 MiB 的 bool 段）会回绕/死循环风险（`:68-69`）。`segment_packbits` 的 `.item()` 破坏 `torch.compile`（docstring 自述 `torch.compile is not supported for this function because it's data dependent`，`:141-143`）。

## FastDiv、math 包装与类型分派宏

### `uint_fastdiv`

- 字段 `d, m, s, a`；host 构造函数按 Hacker's Delight 计算 `m,s,a`：`nc = unsigned(-1) - unsigned(-d) % d`（d=0 会除零）、循环 `p=31` 迭代算 `q1,r1,q2,r2` 直到 `p<64 && (q1<delta || (q1==delta && r1==0))`，最后 `m=q2+1; s=p-32`（`McFlashInfer/include/flashinfer/fastdiv.cuh:26-65`）。
- `divmod(n, q, r)`：`d==1` 时 `q=n`；否则 `#ifdef __MACA_ARCH__` → `q = __umulhi(m, n);`，`#else` → `q = ((unsigned long long)((long long)m*(long long)n)) >> 32;`；然后 `q += a*n; q >>= s; r = n - q*d`（`:69-82`）。
- `operator/(n, divisor)` 同样在 `__MACA_ARCH__` 用 `__umulhi(divisor.m, n)`；`operator%` 用 `n - (n/divisor)*divisor` 复用除法（`:85-107`）。`uint_fastdiv` 被 `paged_kv_t`、`BlockSparseIndicesToVectorSparseOffsetsKernel` 等用来把 `page_size`/`block_size` 的除法换成乘高位+移位（`McFlashInfer/include/flashinfer/page.cuh:38-39`、`:275-276`、`:296-299`）。
- 注意：`d==0` 在 host 构造函数 `% d` 处未防御；调用方（page_size/block_size）必须保证 >0（`:34-37`）。

### `math.cuh`

| 函数 | 实现 | 说明 |
|---|---|---|
| `ptx_exp2(float)` | `CHECK_NANS` 时 FTZ subnormal 后 `exp2f`，否则 `__builtin_exp2f` | 注释称 ex2.approx，但源码不是内联 asm；`use_fast_math` 下可能降为近似（`math.cuh:44-61`） |
| `ptx_log2(float)` | FTZ 后 `__log2f` 或直接 `__log2f` | `math.cuh:67-84` |
| `ptx_exp2(half2/half)` | `h2exp2` / `hexp2` | `math.cuh:90-109` |
| `ptx_rcp(float)` | `1.f / x`（或 FTZ 后 `1.f/__a`） | 不是硬编码 `rcp.approx`；精度取决于编译 fast-math（`math.cuh:115-132`） |
| `shfl_xor_sync(float/half2)` | `__shfl_xor_sync(uint64_t(-1), x, lane_mask)` | 64-bit 全 mask（`math.cuh:140-152`） |
| `rsqrt(float)` | FTZ 后 `rsqrtf` 或直接 `rsqrtf` | `math.cuh:158-175` |
| `tanh(float/half/half2)` | `tanhf`；half2 逐分量转 float 再 `tanh` | `math.cuh:181-204` |

### 类型分派与容量宏

`McFlashInfer/include/flashinfer/utils.cuh:190-309`：

- `DISPATCH_HEAD_DIM(head_dim, HEAD_DIM, ...)`：仅 `case 64/128/256/512`，default `FLASHINFER_ERROR("Unsupported head_dim: ...")`（`:190-217`）。**不含 96/160/192**，因此 paged KV 与 RoPE 对 head_dim 的选择比 flashattention 更窄。
- `DISPATCH_POS_ENCODING_MODE`：`kNone / kRoPELlama / kALiBi` 三档（`:219-241`）。
- `DISPATCH_ALIGNED_VEC_SIZE`：16/8/4/2/1（`:243-275`）；RMSNorm/activation 的 `vec_size` 必须落在这五档（例如 bf16 d=128 → `gcd(8,128)=8`；d=100 → `gcd(8,100)=4`）。
- `DISPATCH_COMPUTE_CAP_DECODE_NUM_STAGES_SMEM`：`compute_capacity.first >= 8` → `NUM_STAGES_SMEM=2`，否则 1（`:277-284`）；`GetCudaComputeCapability()` 用 `cudaDeviceGetAttribute(cudaDevAttrComputeCapabilityMajor/Minor)`（`:302-309`）。这与 `flashinfer/utils.py` 的 `torch.cuda.get_device_capability` 是两条独立路径（`McFlashInfer/flashinfer/utils.py:190-194`、`:261-266`）。
- `vec_dtypes.cuh`：`vec_cast<float, maca_bfloat16>` 逐元素转 float，`vec_cast<maca_bfloat16, float>` 标量用 `__float2bfloat16`、向量用 `__builtin_mxc_cvt_pk_f32tobf16` 对；`vec_t` 的 `cast_load_impl` 在 `src==dst` 时直接 load，否则先 `vec_t<src>` load 再 `cast_from`，`cast_store_impl` 反之（`McFlashInfer/include/flashinfer/vec_dtypes.cuh:311-387`）；FP8 的 `vec_cast` 由 `FLASHINFER_HARDWARE_FP8_CONVERSION_ENABLED` 门控（未开时用 `fast_dequant_f8f16x4` 软解），而 `vec_t<__nv_fp8_e4m3>` 段从 `:389` 起被 `#if 0` 包住（`vec_dtypes.cuh:193-308`、`:389-395`）。

## RoPE：半拆分/交错、cos_sin cache 与 Llama3.1 频域平滑

### 两种布局的数学

`pos_enc.cuh` 的 `vec_apply_llama_rope(&x, freq, offset, rotary_dim)`（half-split，默认）：

```
if (tx*vec_size < rotary_dim):
    permuted = x[(tx*vec_size < rotary_dim/2) ? tx*vec_size + rotary_dim/2
                                              : tx*vec_size - rotary_dim/2]
    embed = float(offset) * freq[i]          # 每元素各自 freq[i]
    __sincosf(embed, &sin, &cos)
    out[i] = x[i]*cos + (tx*vec_size < rotary_dim/2 ? -permuted[i] : +permuted[i]) * sin
```

（`McFlashInfer/include/flashinfer/pos_enc.cuh:78-100`）。`vec_apply_llama_rope_cos_sin` 把 `__sincosf` 换成传入的 `cos/sin` 向量，几何相同（`:102-121`）。

`vec_apply_llama_rope_interleave`（交错布局）：`vec_before = vec`；`out[i] = x[i]*cos + (i%2==0 ? -vec_before[i^1] : +vec_before[i^1])*sin`，即偶数位与相邻奇数位成对旋转（`:134-152`）；带 cos/sin 版本 `vec_apply_llama_rope_cos_sin_interleave` 同理（`:154-169`）。**interleave 的 `reuse_half` 版本**用 `cos[i/2]`、`sin[i/2]`（只取 cos/sin 前半），注释承认加载了完整 cos/sin 向量只用一半，换来与非交错相同的算术强度与代码路径（`:171-208`）。`rotary_dim` 默认 `vec_size*bdx`，可在 `head_dim` 之上做前缀子集（`threadIdx.x*vec_size < rotary_dim` 条件）。

### Kernel 与 host 选择

- **cos_sin_cache 路径**：`BatchQKApplyRotaryPosIdsCosSinCacheKernel`（token-parallel，每个 q/k 头按 bdy 分组）与 `...HeadParallelismKernel`（按头并行，小 batch/少 token 时用）（`McFlashInfer/include/flashinfer/pos_enc.cuh:212-343`）。主 kernel 按 `interleave` 选 `vec_apply_llama_rope_cos_sin_interleave_reuse_half` 或 `vec_apply_llama_rope_cos_sin`（`:254-270`、`:320-338`）。
- **在线频率路径**：`BatchQKApplyRotaryPosIdsKernel`（token-parallel）与 `...HeadParallelismKernel`（`pos_enc.cuh:347-486`）；内部 `__powf` 生成 `freq`（`rope_rcp_scale/rope_rcp_theta`），并对 Llama3.1 做 `smooth = freq[i]*smooth_a + smooth_b` 的频率线性插值（`:362-371`、`:432-443`）。另有 `BatchQKApplyRotaryKernel`（按 batch × (q+kv heads) + indptr/offsets 索引，`:490-566`）。
- **host launcher**：`DISPATCH_INTERLEAVE(interleave, INTERLEAVE, ...)` 选模板；`bdx = HEAD_DIM / vec_size`，`num_threads = max(128, bdx)`，`bdy = num_threads / bdx`；`BatchQKApplyRotaryPosIdsCosSinCache` 对两个候选 kernel 各查一次 `cudaOccupancyMaxActiveBlocksPerMultiprocessor`，按 occupancy 选择 token-parallel 或 head-parallel（`:568-643`）；`BatchQKApplyRotaryPosIds`、`BatchQKApplyRotary` 同样（`:646-766`）；`BatchQKApplyRotaryInPlace`（`:769-780`）与两个 Llama3.1 launcher（`BatchQKApplyLlama31Rotary`/`...PosIds`，`:783-883`）复用 `BatchQKApplyRotaryKernel`，Llama3.1 的 `smooth_a = old_context_length / (2π*high_freq_factor - 2π*low_freq_factor)` 与 `smooth_b` 由 host 算好传入（`:793-794`）。
- **csrc/rope.cu**：5 个 op：`apply_rope`（indptr+offsets）、`apply_rope_pos_ids`（pos_ids）、`apply_rope_pos_ids_cos_sin_cache`（cos_sin_cache）、`apply_llama31_rope`、`apply_llama31_rope_pos_ids`（`McFlashInfer/csrc/rope.cu:22-247`）。非 llama31 路径检查 `CHECK_LAST_DIM_CONTIGUOUS(q/k)` 与 `CHECK_DIM(3)`、`q.size(0)==k.size(0)`、`q.size(2)==k.size(2)`；llama31 路径只 `CHECK_CUDA(q/k)`（允许非连续），但同样要求 3D 与形状匹配（`:25-42`、`:162-178`、`:210-223`）。`cos_sin_cache` 注释明确 `(max_seq_len, R)`，前一半 cos 后一半 sin，`rotary_dim = cos_sin_cache.size(1)`（`:120-131`）。全部走 `DISPATCH_PYTORCH_DTYPE_TO_CTYPE_FP16`（fp16/bf16），indptr/offsets/pos_ids 强转 `int32_t*`（`:54-65`、`:96-107`、`:143-155`）。
- **Python**：`apply_rope_inplace(q,k,indptr,offsets,rotary_dim=None,interleave=False,...)` 默认 `interleave=False`（half-split）；`rotary_dim=None` 时取 `q.size(-1)`；docstring 说明 `interleave=True` 表示最后一维交错（`q[..., 2i]` 与 `q[...,2i+1]` 配对），`False` 为前后两半配对（`McFlashInfer/flashinfer/rope.py:285-330`、`:365-369`）。`apply_rope_pos_ids_inplace`、`apply_llama31_rope_inplace`、`apply_llama31_rope_pos_ids_inplace` 提供对应原位/非原位变体（同文件 `:372-559`、`:616-1002`）；`apply_rope_with_cos_sin_cache`/`_inplace` 走 cos_sin_cache（`:1003-1115`）。

### RoPE 的精度与边界

- `__sincosf` 是单精度快速三角函数；与双精度 `sincos` 相比在长 sequence 的 `offset*freq` 大值时相位误差更大（`pos_enc.cuh:91-93`、`:145-147`）。
- `reuse_half` 的交错公式等价于标准 GPT-NeoX/LLaMA interleave：`out[2i] = x[2i]*cos_i - x[2i+1]*sin_i`，`out[2i+1] = x[2i+1]*cos_i + x[2i]*sin_i`；但它只使用 cos/sin 的前半 `rotary_dim/2` 个值，因此 `cos_sin_cache` 形状仍是 `R=2*rotary_dim`（前一半 cos 后一半 sin）时，`cos[i/2]` 取的是 cos 段的前半，不是把 sin 也按半取（`pos_enc.cuh:192-206`、`McFlashInfer/csrc/rope.cu:122-127`）。
- `DISPATCH_HEAD_DIM` 只允许 64/128/256/512，`head_dim=96/160/192` 会触发 `FLASHINFER_ERROR`（`McFlashInfer/include/flashinfer/utils.cuh:190-217`）。

## Paged KV：HND/NHD、Append kernel 与 MLA 512/64 硬约束

### `paged_kv_t` 的布局与索引

- 字段：`uint_fastdiv page_size`、`num_heads`、`head_dim`、`batch_size`、`stride_page`、`stride_n`、`stride_h`、`k_data`、`v_data`、`indices`、`indptr`、`last_page_len`、`rope_pos_offset`（`McFlashInfer/include/flashinfer/page.cuh:38-59`）。
- 内部布局：HND 为 `[max_num_pages, num_heads, page_size, head_dim]`，NHD 为 `[max_num_pages, page_size, num_heads, head_dim]`（注释 `:47-49`）；默认构造 `stride_page=num_heads*page_size*head_dim`，HND 时 `stride_n=head_dim, stride_h=page_size*head_dim`，NHD 时 `stride_n=num_heads*head_dim, stride_h=head_dim`（`:105-110`）。自定义 strides 构造从 `kv_strides[0]=stride_page`、`[1]/[2]` 按 layout 映射（`:140-145`）。
- `get_length(b)`：空页表（`indptr[b+1]==indptr[b]`）返回 0；否则 `(indptr[b+1]-indptr[b]-1)*page_size + last_page_len[b]`（`:147-152`）。
- `get_elem_offset(page, head, entry, feat) = page*stride_page + head*stride_h + entry*stride_n + feat`；`get_k_ptr/v_ptr` 用 `__ldg(indices + page_iter)` 取物理页号；`protective_get_kv_offset` 在 `page_iter >= last_indptr` 时返回 0（防越界读）（`:161-209`）。

### Append kernels

```
AppendPagedKVCacheDecodeKernel (grid=(batch_size), block=(bdx, num_heads)):
  seq_len  = (indptr[b+1] - indptr[b] - 1) * page_size + last_page_len[b]
  page_iter = indptr[b] + (seq_len - 1) / page_size        # uint_fastdiv 除法
  entry_idx = (seq_len - 1) % page_size
  k_ptr = get_k_ptr(page_iter, head_idx, entry_idx, tx*vec_size)
  v_ptr = get_v_ptr(page_iter, head_idx, entry_idx, tx*vec_size)
  memcpy vec_size elems: key[(b*num_heads + head)*head_dim + tx*vec_size] → k_ptr
                         value[...] → v_ptr
```

（`McFlashInfer/include/flashinfer/page.cuh:222-244`；`AppendPagedKVCacheDecode` 的 `vec_size=max(16/sizeof(DType), HEAD_DIM/32)`、`bdx=HEAD_DIM/vec_size`、`bdy=num_heads`，`:345-363`。）

```
AppendPagedKVCacheKernel (grid=min(occ, ceil_div(nnz, num_sms))*num_sms, block=(bdx, num_heads)):
  for i = cta_id; i < nnz; i += gridDim.x:
     page_size.divmod(indptr[batch_indices[i]] * page_size + positions[i], page_iter, entry_idx)
     k_ptr = get_k_ptr(page_iter, head_idx, entry_idx, tx*vec_size)
     memcpy from append_key[i*append_k_stride_n + head_idx*append_k_stride_h + tx*vec_size]
     v_ptr 同理
```

（`McFlashInfer/include/flashinfer/page.cuh:259-284`；host `num_blocks_per_sm = min(occ, ceil_div(nnz, num_sms))`、`nblks=num_blocks_per_sm*num_sms`，`:378-411`。）

- `BlockSparseIndicesToVectorSparseOffsetsKernel`：grid=num_sms、block=512；每个 batch/pos 用 `block_size.divmod(pos, q, r)`，写 `vector_sparse_offsets[vector_sparse_indptr[b]+pos] = block_sparse_indices[block_sparse_indptr[b]+q]*stride_block + r*stride_n`（`page.cuh:287-302`、`:305-333`）。
- `AppendPagedKVMlaCacheKernel`：grid-stride 处理 nnz；`page_size.divmod(indptr[batch_indices[i]]*page_size + positions[i], page_iter, entry_idx)`；`ckv_ptr = get_ckv_ptr(page_iter, entry_idx, tx*vec_size)` 始终拷贝；`if (tx*vec_size < head_dim_kpe)` 时 `kpe_ptr = get_kpe_ptr(...)` 拷贝 kpe（`page.cuh:575-602`）。
- `AppendPagedKVMlaCache`：`head_dim_ckv==512`、`head_dim_kpe==64` 用 `FLASHINFER_CHECK` 硬校验；`constexpr vec_size=2`；`bdx=512/2=256`、`num_threads=256`；`num_blocks_per_sm=min(occ, ceil_div(nnz, num_sms))`、`nblks=num_blocks_per_sm*num_sms`（`page.cuh:604-642`）。

### `csrc/page.cu` 与 Python 包装

- `append_paged_kv_cache`：检查 `append_key/value` 最后一维连续、`paged_k/v_cache` 最后一维连续（不要求整体连续）、各维数（append 3D、cache 4D、indices/indptr/last_page_len/positions/batch_indices 1D）、`nnz=append_key.size(0)`、`batch=kv_last_page_len.size(0)`、`kv_indptr.size(0)==batch+1`、`batch_indices.size(0)==positions.size(0)==nnz`；`k_strides == v_strides` 的 `TORCH_CHECK`；layout 决定 `num_heads/page_size`；`DISPATCH_PYTORCH_DTYPE_TO_CTYPE(kv_scalar_dtype)` 支持 fp16/bf16（以及定义 FP8 宏时的 FP8，但 JIT 默认不定义 FP8 宏）；构造带 strides 的 `paged_kv_t<c_type,int32_t>` 调 `AppendPagedKVCache`（`McFlashInfer/csrc/page.cu:22-113`、`McFlashInfer/flashinfer/jit/core.py:126-155`）。
- `append_paged_mla_kv_cache`：检查 `append_ckv/append_kpe` 2D、`ckv_cache/kpe_cache` 3D；`page_size=ckv_cache.size(1)`、`ckv_dim=size(2)`、`kpe_dim=kpe_cache.size(2)`；`ckv_strides`/`kpe_strides` 分别取自 cache 的 `.strides().data()`（GIL/生命周期需注意：`strides()` 临时对象指针在调用期间有效即可）；构造 `paged_kv_mla_t` 调 `AppendPagedKVMlaCache`（`McFlashInfer/csrc/page.cu:140-216`）。
- Python `page.py`：`get_batch_indices_positions` 使用 Triton `get_batch_indices_positions_kernel[(batch_size,)](..., num_stages=2)`（`McFlashInfer/flashinfer/page.py:181-234`）；`get_seq_lens` 用 torch 算子；`append_paged_mla_kv_cache` docstring 写明 `only support ckv=512 and kpe=64`（`:262-304`）；`append_paged_kv_cache` 包装（`:311-437`）。

### 硬件/资源约束

```
# 1) AppendPagedKVCacheDecode block
vec_size = max(16/sizeof(DType), HEAD_DIM/32)
bdx      = HEAD_DIM / vec_size
block    = (bdx, num_heads)             # total threads = bdx * num_heads
# bf16/fp16:
#   HEAD_DIM=64  -> vec_size=8,  bdx=8   -> num_heads <= 128 (1024/8)
#   HEAD_DIM=128 -> vec_size=8,  bdx=16  -> num_heads <= 64
#   HEAD_DIM=256 -> vec_size=8,  bdx=32  -> num_heads <= 32
#   HEAD_DIM=512 -> vec_size=16, bdx=32  -> num_heads <= 32   (128/32=4? wait HEAD_DIM/32=16)
# max block threads 1024 (C500 / CUDA); 超过则 launch 失败

# 2) MLA append
vec_size = 2; bdx = 512/2 = 256; num_threads = 256
# 若 nnz>0：grid = min(occ, ceil_div(nnz, num_sms)) * num_sms
# 若 nnz==0：ceil_div(0, num_sms)==0 → grid=0（launch 空 grid 的合法性未验证）

# 3) FusedAddRMSNorm smem
smem = (ceil_div(num_warps,4)*4 + d) * 4 bytes
# C500 每 block 64 KiB = 65536 B → d < 16384 - ceil_div(num_warps,4)*4
```

计算依据：`McFlashInfer/include/flashinfer/page.cuh:351-361`、`:391-409`、`:615-641`；`McFlashInfer/include/flashinfer/norm.cuh:218-227`；C500 限制见 [c500.md](../../../metax/hardware/guides/c500.md)。

## Shape-Regime 与硬件约束方程

| 原语 | 典型 shape 契约 | 向量化/线程配置 | 主要上限/失败条件 |
|---|---|---|---|
| RMSNorm | `[batch, d]`，d 任意（vec_size=gcd(16/sizeof(T),d) 须∈{1,2,4,8,16}） | block=(32, ceil_div(min(1024,d/vec_size),32))；nblks=batch；smem=num_warps*4B | `d/vec_size` 若为 0（d<vec_size）block_size=0；`DISPATCH_ALIGNED_VEC_SIZE` 外值报错；enable_pdl 无用（`norm.cuh:100-119`） |
| FusedAddRMSNorm | 同上，额外 residual | 同 RMSNorm；smem=(pad+d)*4B | d≥16384 超 C500 64 KiB block；input 被覆盖；residual 写回未经归一化的和（`norm.cuh:208-231`） |
| act_and_mul | input `[T, 2d]`，out `[T, d]`；`input.shape[-1]*itemsize % 16 == 0` | grid=T；block=min(d/vec_size,1024)，vec_size=16/sizeof(T) | Python 16B 检查抛 ValueError；`d < vec_size` 时 block=0 非法；enable_pdl 无用；只支持 fp16/bf16（`activation.cu:35-86`、`activation.py:121`） |
| PackBits / SegmentPackBits | 1D bool → uint8；segment 用 indptr[batch+1] | 256 threads；全局 grid=ceil_div(n,2048)；分段 grid=batch | 1D 假设（x.size(0)）；`start_offset` 段内 uint32（>4G bits 风险）；segment 未检查 cuda error；indptr 强转 int32；`.item()` 同步（`quantization.cuh:41-111`、`quantization.py:149-160`） |
| FastDiv | 任意 uint32 除数 d>0（page_size/block_size） | host 预计算魔数；device 乘高位 | d=0 在 host ctor 除零；`__umulhi` 需 MACA 编译器内置；`operator%` 依赖 `operator/`（`fastdiv.cuh:34-107`） |
| RoPE | `[nnz,H,D]`；rotary_dim≤D；interleave 或 half-split | bdx=D/vec_size；num_threads=max(128,bdx)；bdy=num_threads/bdx；occupancy 选 token/head 并行 | D∈{64,128,256,512}；非 llama31 需 last-dim 连续；llama31 不要求 contiguous；cos_sin_cache 的 rotary_dim=size(1)；`__sincosf` 精度（`utils.cuh:190-217`、`pos_enc.cuh:578-883`、`rope.cu:109-156`） |
| AppendPagedKVCacheDecode | append_key/value `[B,H,D]`，cache 4D HND/NHD | grid=B，block=(bdx=H/vec_size, H_heads)；vec_size=max(16/sizeof, H/32) | D∈{64,128,256,512}；bdx*num_heads 可能超 1024（如 D=512、heads=64 → 2048）；page_size>0；k/v strides 必须相同（`page.cuh:345-363`、`page.cu:73-93`） |
| AppendPagedKVCache | append_key/value `[nnz,H,D]` + batch_indices/positions | grid=min(occ, ceil_div(nnz,num_sms))*num_sms；block=(bdx,H_heads) | nnz=0 时 grid=0；每 CTA 处理 1 个 nnz 的整行 ‖ 同上 block 限制（`page.cuh:378-411`） |
| AppendPagedKVMlaCache | append_ckv `[nnz,512]`、append_kpe `[nnz,64]`；ckv_cache `[P,page,512]`、kpe_cache `[P,page,64]` | vec_size=2、bdx=256；grid=min(occ, ceil_div(nnz,num_sms))*num_sms | head_dim_ckv 必须 512、head_dim_kpe 必须 64（`FLASHINFER_CHECK`）；263 检查只对 `tx*vec_size<64` 拷贝；nnz=0 grid=0（`page.cuh:604-642`） |

## Trick 五问表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| RMSNorm 的“warp 内蝶形 + 第一 warp 跨 warp 归约” | 省 SMEM 与全局原子：仅 `num_warps*4B` 共享内存，不用跨 CTA 归约；每行独立 | blockDim=(32,num_warps)，warp_size 硬编码 32；跨 warp 需要 `__syncthreads` 两次；`num_warps<=32`（blockDim.y 限制） | sum_sq 用 fp32 累加；shuffle 归约顺序固定为 32-lane 树形；与顺序求和末位有差；`rsqrt` 用 `rsqrtf` 近似（或 FTZ 路径） | `num_warps` 超过 32 注释假设失效；在 64-lane wave 上若 `ty` 配对与 mask 不一致会读到别的 warp 值；d 很大时 `rounds` 增加使跨线程归约不变但重读 gmem 代价上升 | kernel/block |
| FusedAddRMSNorm 用 `smem_x` 存 fp32 和（避免重读 input） | 省一次 gmem 读取；input+residual 只在第一遍读；residual 随后写回 | SMEM 随 d 线性增长（4d+pad 字节）；必须 `cudaFuncSetAttribute`；d≥16384 撞 64 KiB；input 被原地覆盖 | `residual_vec[j]=(T)x` 把和截回 T 写回；归一化用完整 fp32 x（`x_vec`）→ 与“先截断再重读”语义不同，结果更接近 fp32 和 | 大 d 上 SMEM 溢出；调用方若仍需要原 input 内容会被覆盖；`residual` 变成未归一化和而非原值 | kernel/SMEM |
| Gemma 通过 `weight_bias=1` 复用同一 kernel | 省一套 kernel 与模板：`weight_bias + weight` 即 `(1+weight)` | 多一次标量加法（broadcast 到向量）；语义绑定 Gemma 的 (1+w) 约定 | 组合 `weight_bias + float(weight_vec[j])` 在 fp32 中做，避免先把 weight 加 1 再截断到 T 的额外舍入 | 非 Gemma 模型误用 weight_bias=1 会全行偏移；weight 若已是 (1+w) 会重复加 1 | kernel/codegen |
| act_and_mul 的 16B 向量 load/store + 标量尾循环 | 省指令与访存事务：每线程一次 16B 读 x、一次 16B 读 y、一次 16B 写 out；尾部标量保证任意 d | 一个 CTA 只处理一个 token（T 小时启动多、每 CTA 线程数受 d 约束）；Python 强制 16B 对齐；`__expf`/`erf`/`tanhf` 成本 | `vec_t<float>` 转 fp32 计算再 cast_store 回 T（一次舍入）；silu 的 `__expf` 为快速指数；gelu `erf` 比 tanh 近似更精确；tail 标量路径同样 float 计算 | 小 d（如 d<vec_size）block=0 非法；d 非 16B 对齐被 Python 拒绝；token 很小而 d 很大时每 CTA 1024 线程但只处理 1 token，occupancy 与负载均衡差 | kernel/host |
| PackBits 用 CUB `BlockLoad<bool,256,8,VECTORIZE>` 一次读 8 bool/线程 | 省全局读次数与指令：每线程 8 个 bool 合并为一个 uint8 写 | 每 CTA 固定 256 线程；只有 1D 全局；分段版 grid=batch（段数多时 CTA 多、段内串行循环）；indptr 强转 int32 | 位序 big/little 与 numpy.packbits 对齐；越界补 0；无浮点 | 段长 >2^32 bit 时 uint32 循环回绕；段很短时大量 CTA 浪费；segment 路径未检查错误；indptr 超过 int32 被截断 | kernel/block |
| FastDiv `__umulhi(m,n)` 替代 `/` 与 `%` | 省整数除法（MACA 上可避免高延迟的除法指令）：一次 mul-high + 加 + 移位 + 乘减 | host 构造需计算魔数（有循环）；d==0 除零；魔数算法依赖 32-bit 无符号范围；`__umulhi` 仅在 MACA 分支使用 | 对 uint32 n 与 d 精确商与余数（Hacker's Delight 约束下）；不是浮点近似；只支持 32-bit 无符号 | n 超过 2^32-1 会截断；d=0 未防御；非 MACA 走 64-bit 乘法（编译器可能仍生成多指令） | host/device arithmetic |
| RoPE 的 interleave `reuse_half` 读取 cos/sin 前半 | 省一套 interleave cos/sin 布局：cos/sin cache 仍 `[max_seq,2*rotary_dim]` 但 interleave 只读前半，无需重排 cache | 加载了完整向量却只用一半（带宽略浪费）；`i/2` 索引只在 `vec_size<=rotary_dim` 且 `rotary_dim` 偶数时成立 | 标准 interleave 旋转公式；`cos[i/2]` 使相邻两元素共享同一角度，与 half-split `cos[i]` 不同；`__sincosf` 单精度 | 若调用方给 interleave 路径传的是已按半拆分排布的 cos/sin（如只存了 rotary_dim/2 个 cos），`i/2` 会读错；rotary_dim 为奇数时配对错位 | kernel/layout |
| Paged KV 追加的 occupancy 网格 clamp 与 `uint_fastdiv` 页号除法 | 省空闲 CTA 与除法：`num_blocks_per_sm=min(occ, ceil(nnz/num_sms))` 让 grid≈nnz 且不超过占满 SM 的块数；页号除法律用 `__umulhi` | 只有 prefill/MLA 路径用 occupancy 查询；decode 固定 grid=batch（小 batch 慢，注释自述 `could be slow for small batch size`）；密度低时 grid 很小 | 只做地址与索引计算，无浮点；`divmod` 精确；`__ldg(indices+page_iter)` 读页表 | decode 小 batch 利用率低；`bdx*num_heads>1024` 时 launch 失败；`nnz=0` 时 grid=0；page_size=0 host 除零；k/v strides 不同在 csrc 被拒 | host/kernel |

## 纠偏与适用边界

1. **`ptx_rcp` 不是硬编码 `rcp.approx`**：源码在 `CHECK_NANS` 时做 FTZ 后 `1.f/__a`，否则 `1.f/x`；注释仍写 “Wrapper of PTX rcp.approx” 是历史描述。是否变成硬件近似取决于 JIT `-use_fast_math`，不要把 `ptx_rcp` 当保证 1-2 ulp 的近似指令（`McFlashInfer/include/flashinfer/math.cuh:111-132`、`McFlashInfer/flashinfer/jit/core.py:126-155`）。
2. **`shfl_xor_sync` 使用 64-bit 全 mask**：`__shfl_xor_sync(uint64_t(-1), ...)` 而不是 32-bit；对 64-lane wave 是必要选择，但 RMSNorm 的 `warp_size=32` 与 blockDim.x=32 意味着一个 wave 可能覆盖两个 `ty` 行；`offset<=16` 不跨半区，归约结果仍正确的前提是同一 wave 内 64 个 lane 同步进入 shuffle（`McFlashInfer/include/flashinfer/math.cuh:140-152`、`McFlashInfer/include/flashinfer/norm.cuh:36-41`）。
3. **`DISPATCH_HEAD_DIM` 只有 64/128/256/512**：与 flashattention 支持 32/96/160/192 不同；paged KV 与 RoPE 传入这些维度会 `FLASHINFER_ERROR`；调用方（如 head_dim=192 的模型）不能在 McFlashInfer 的 page/rope 原语上直接工作（`McFlashInfer/include/flashinfer/utils.cuh:190-217`）。
4. **`append_paged_kv_cache` 要求 k/v strides 完全相等**：`TORCH_CHECK(k_strides == v_strides, "k/v strides must be identical")`；若 K 与 V cache 采用不同内存布局（或不同 stride），该 op 直接拒绝；`append_paged_mla_kv_cache` 则分别传 ckv_strides 与 kpe_strides，没有此限制（`McFlashInfer/csrc/page.cu:71-76`、`:182-185`）。
5. **FusedAddRMSNorm 的 `input` 覆盖语义**：它不是 `output = f(input+residual)` 的独立输出，而是把归一化结果写回 `input`，把未归一化的和写回 `residual`；若调用方仍持有 `input` 原始值或将 `residual` 误当原残差，会得到错误结果（`McFlashInfer/include/flashinfer/norm.cuh:152-160`、`:197-204`）。
6. **`segment_packbits` 的 host 同步与 dtype 假设**：`indptr_new[-1].item()` 会同步设备；`indptr` 被 `torch.int32` 化，`csrc` kernel 按 `int32_t` 读；若输入 indptr 为 int64 且值超过 2^31-1，转换溢出；`_packbits` 输出长度只用 `x.size(0)`，对多维输入会静默少算/错算（`McFlashInfer/flashinfer/quantization.py:56-61`、`:149-160`、`McFlashInfer/csrc/quantization.cu:52-56`）。
7. **`segment_packbits` 缺 status 检查**：`csrc/quantization.cu` 的 `segment_packbits` 调 `SegmentPackBits` 后未 `TORCH_CHECK(status == cudaSuccess)`，kernel 启动失败会被静默吞掉（Python 可能看到未初始化输出）；相比之下 `packbits` 有检查（`McFlashInfer/csrc/quantization.cu:30-35`、`:52-56`）。
8. **`AppendPagedKVCacheDecode` 小 batch 性能**：源码注释自述 `could be slow for small batch size, will optimize later`；decode grid=batch，小 batch 时每 CTA 的 `(bdx, num_heads)` 线程并行度不足以占满设备（`McFlashInfer/include/flashinfer/page.cuh:355-357`）。
9. **MLA 的 512/64 与 vec_size=2 是硬锁**：`FLASHINFER_CHECK(head_dim_ckv == 512)`、`FLASHINFER_CHECK(head_dim_kpe == 64)`、`constexpr vec_size=2`、`bdx=256`；若模型用 ckv=576/kpe=64 或 512/32 等组合，`append_paged_mla_kv_cache` 直接报错，不是通用分页 MLA cache 写入器（`McFlashInfer/include/flashinfer/page.cuh:615-626`、`McFlashInfer/flashinfer/page.py:274`）。

## 源码证据（固定 HEAD）

固定 HEAD：`4d23f89fab846c48f40dc096a90fcb2b3ea3e006`（快照 `maca-deepdive-mcflashinfer-4d23f89f`）。

| 仓库 | 快照 | 40-char HEAD | 关键路径与行段 |
|---|---|---|---|
| `McFlashInfer` | `maca-deepdive-mcflashinfer-4d23f89f` | `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `McFlashInfer/include/flashinfer/norm.cuh:30-119,121-231,234-278`；`McFlashInfer/include/flashinfer/activation.cuh:28-56`；`McFlashInfer/csrc/activation.cu:22-86`；`McFlashInfer/flashinfer/activation.py:97-211`；`McFlashInfer/flashinfer/jit/activation.py:25-75`；`McFlashInfer/include/flashinfer/quantization.cuh:30-111`；`McFlashInfer/csrc/quantization.cu:22-57`；`McFlashInfer/flashinfer/quantization.py:55-160`；`McFlashInfer/include/flashinfer/fastdiv.cuh:26-107`；`McFlashInfer/include/flashinfer/math.cuh:44-202`；`McFlashInfer/include/flashinfer/utils.cuh:190-309`；`McFlashInfer/include/flashinfer/vec_dtypes.cuh:193-339,341-395`；`McFlashInfer/include/flashinfer/pos_enc.cuh:35-208,212-343,347-486,490-566,568-883`；`McFlashInfer/csrc/rope.cu:22-247`；`McFlashInfer/flashinfer/rope.py:285-370`；`McFlashInfer/include/flashinfer/page.cuh:38-210,222-333,345-411,413-642`；`McFlashInfer/csrc/page.cu:22-113,115-138,140-216`；`McFlashInfer/flashinfer/page.py:181-234,236-437`；`McFlashInfer/flashinfer/jit/core.py:58-65,126-155` |

## 未决问题与验证边界

- **未上机验证**：本卡所有原语的公式、线程配置与 bin 位置来自 `4d23f89f` 固定源码；在 C500/C550/C600-U 上的实际正确性、`math::shfl_xor_sync`（64-bit mask）在 blockDim=(32,num_warps) 下的 wave 配对、`__builtin_mxc_cvt_pk_f32tobf16` 的数值舍入、`__umulhi` 的整除性均未实测。特别是 RMSNorm 在 wave-64 上以 `num_warps` 个 32 线程排布，是否每个 `ty` 行恰好落在独立 32-lane 半区取决于编译器/wave 调度，需实际输出对拍（`McFlashInfer/include/flashinfer/norm.cuh:36-75`、`McFlashInfer/include/flashinfer/math.cuh:140-152`）。
- **`AppendPagedKVCacheDecode` 的 block 线程上限**：`bdx*num_heads` 在 head_dim=512、num_heads>32 时超过 1024；源码没有 `TORCH_CHECK` 拦截，launch 失败会通过 `FLASHINFER_CUDA_CALL` 报错还是设备端异常未验证（`McFlashInfer/include/flashinfer/page.cuh:345-363`）。
- **`nnz=0` 的 grid=0**：`AppendPagedKVCache` / `AppendPagedKVMlaCache` 用 `ceil_div(int(nnz), num_sms)`，nnz=0 时 `num_blocks_per_sm=0`、`nblks=0`；`cudaLaunchKernel` 对 grid=0 的返回值与是否等价于 no-op 未实测（`page.cuh:400-408`、`:629-640`）。
- **`segment_packbits` 的错误吞掉与 dtype**：`status` 未检查、indptr 强转 int32、段内 `uint32_t` 偏移溢出风险，需用构造的失败/大段用例验证；Python 文档称 `torch.compile` 不支持（`McFlashInfer/csrc/quantization.cu:52-56`、`McFlashInfer/include/flashinfer/quantization.cuh:68-83`、`McFlashInfer/flashinfer/quantization.py:141-160`）。
- **RoPE 的 `reuse_half` 与 cos_sin_cache 形状**：`reuse_half` 要求 interleave 时 cos/sin 向量前半是 cos、后半是 sin 且只取 `i/2`；若调用方传的是 `[max_seq, rotary_dim]`（只有 cos 或只有半维）或 `rotary_dim` 为奇数会错；Llama3.1 的 `smooth_a/smooth_b` 具体系数未逐行核对，只确认 host 在 `:793-794` 计算并传入 kernel（`McFlashInfer/include/flashinfer/pos_enc.cuh:192-206`、`:783-832`、`McFlashInfer/csrc/rope.cu:109-156`）。
- **FP8 原语的构建默认值**：`vec_dtypes.cuh` 的 FP8 `vec_cast`/`vec_t` 依赖 `FLASHINFER_HARDWARE_FP8_CONVERSION_ENABLED`（JIT 未定义）且 `vec_t<__nv_fp8_e4m3>` 段被 `#if 0`；`csrc/page.cu` 的 `DISPATCH_PYTORCH_DTYPE_TO_CTYPE` 只在定义 `FLASHINFER_ENABLE_FP8_E4M3/E5M2` 时才含 FP8 case，而 `gen_jit_spec` 不定义这两个宏。因此 fp8 paged KV 写入在当前默认构建不可用（`McFlashInfer/include/flashinfer/vec_dtypes.cuh:193-308`、`:389-395`、`McFlashInfer/csrc/page.cu:94-110`、`McFlashInfer/flashinfer/jit/core.py:126-155`）。
- **`utils.cuh` 的 `DISPATCH_COMPUTE_CAP_DECODE_NUM_STAGES_SMEM`**：`compute_capacity.first >= 8` 就 2-stage，但 MACA 上 `GetCudaComputeCapability` 返回的 major 可能因 SKU/驱动而不同（C500 兼容 8.0，见 [c500.md](../../../metax/hardware/guides/c500.md)）；本卡未把它与具体 kernel 使用点一一配对，只在原语层记录规则（`McFlashInfer/include/flashinfer/utils.cuh:277-309`）。
- **关联卡**：[mcflashinfer-sampling-and-rejection-kernels.md](mcflashinfer-sampling-and-rejection-kernels.md)（同仓库 sampling）、[mcflashinfer-gemm-bmm-fp8-and-lora-kernels.md](mcflashinfer-gemm-bmm-fp8-and-lora-kernels.md)（同仓库 GEMM/LoRA 门控）、[rmsnorm.md](rmsnorm.md)、[rope.md](rope.md)、[kv-cache.md](kv-cache.md)、[activation.md](activation.md)、[quantization.md](quantization.md)、[c500.md](../../../metax/hardware/guides/c500.md)、[cross-chip-arch-constraints-and-macro-dispatch.md](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)。
