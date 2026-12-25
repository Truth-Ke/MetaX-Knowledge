---
type: Guide
title: 部署前检查与症状排查顺序（v0522 固定源码）
description: v0522 上线前检查：构建/torch/Rust 版本、AOT/JIT 工具链与 mcoplib/flash_mla 依赖、KV/index 预算、PD ring、online c128/HiSparse、SBO 白名单、HiCache/Mooncake、量化与服务门控。
tags:
- task.lookup
- topic.deployment
- task.validation
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: pyproject
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/pyproject.toml#L1-L9
  locator: python/pyproject.toml:1-9
  role: reference
- key: cargo
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/rust/sglang-radix-tree/Cargo.toml#L23-L28
  locator: rust/sglang-radix-tree/Cargo.toml:23-28
  role: reference
- key: rust-toolchain
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/rust/rust-toolchain.toml#L1-L4
  locator: rust/rust-toolchain.toml:1-4
  role: reference
- key: torch-build
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/rust_extensions/torch_build.py#L15-L16
  locator: python/sglang/srt/rust_extensions/torch_build.py:15-16
  role: reference
- key: torch-build2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/rust_extensions/torch_build.py#L80-L102
  locator: python/sglang/srt/rust_extensions/torch_build.py:80-102
  role: implementation
- key: aot
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/aot/setup.py#L35-L49
  locator: python/sglang/kernels/aot/setup.py:35-49
  role: implementation
- key: aot2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/aot/setup.py#L78-L95
  locator: python/sglang/kernels/aot/setup.py:78-95
  role: implementation
- key: setup
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/setup.py#L48-L58
  locator: python/setup.py:48-58
  role: implementation
- key: setup2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/setup.py#L189-L218
  locator: python/setup.py:189-218
  role: implementation
- key: version
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/_build_version.py#L7-L30
  locator: python/sglang/_build_version.py:7-30
  role: implementation
- key: layernorm
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/layernorm.py#L45-L55
  locator: python/sglang/srt/layers/layernorm.py:45-55
  role: implementation
- key: toolchain
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/jit/utils/compile/toolchain.py#L35-L53
  locator: python/sglang/kernels/jit/utils/compile/toolchain.py:35-53
  role: implementation
- key: toolchain2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/jit/utils/compile/toolchain.py#L74-L109
  locator: python/sglang/kernels/jit/utils/compile/toolchain.py:74-109
  role: implementation
- key: toolchain3
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/jit/utils/compile/toolchain.py#L160-L219
  locator: python/sglang/kernels/jit/utils/compile/toolchain.py:160-219
  role: implementation
- key: flash-mla
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/aot/python/sgl_kernel/flash_mla.py#L8-L24
  locator: python/sglang/kernels/aot/python/sgl_kernel/flash_mla.py:8-24
  role: implementation
- key: env-build
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L744-L749
  locator: python/sglang/srt/environ.py:744-749
  role: reference
- key: env-mcoplib
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1006
  locator: python/sglang/srt/environ.py:1006
  role: reference
- key: env-disagg
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L712-L733
  locator: python/sglang/srt/environ.py:712-733
  role: reference
- key: env-online
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1676-L1679
  locator: python/sglang/srt/environ.py:1676-1679
  role: reference
- key: ring-fn
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py#L56-L178
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:56-178
  role: implementation
- key: pool-cfg
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/pool_configurator.py#L1278-L1316
  locator: python/sglang/srt/model_executor/pool_configurator.py:1278-1316
  role: implementation
- key: sbo
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/single_batch_overlap.py#L116-L126
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:116-126
  role: constraint
- key: mooncake
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/mooncake/conn.py#L2898-L2945
  locator: python/sglang/srt/disaggregation/mooncake/conn.py:2898-2945
  role: constraint
- key: kimi
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/kvcache/kimi_k3_int8.py#L12-L41
  locator: python/sglang/kernels/ops/kvcache/kimi_k3_int8.py:12-41
  role: implementation
- key: dsa-layout
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsa/kv_cache_layout.py#L20-L42
  locator: python/sglang/kernels/ops/attention/dsa/kv_cache_layout.py:20-42
  role: implementation
- key: kv-layout
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/kv_layout.py#L95-L114
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:95-114
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/topics/deploy-checklist.md
  locator: knowledge/metax/topics/deploy-checklist.md
  role: reference
aliases:
- topic-maca-deploy-checklist
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
scope:
  knowledge: branch
  engine: sglang-maca
  backends:
  - maca
  hardware:
  - c500
  - c550
  - c600u
claims:
- id: v0522-build-identity
  kind: code
  section: 部署前检查
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - pyproject
  - cargo
  - rust-toolchain
  - torch-build
  - torch-build2
  - version
  note: v0522 构建声明 torch==2.14.1（pyproject:6），no-isolation 必需；Rust tch="=0.24.0"、rust toolchain 1.92；torch_build 支持 (2,11)..(2,14)，置 LIBTORCH_BYPASS_VERSION_CHECK=1、CC_SHELL_ESCAPED_FLAGS=1，>=2.12 加 -std=c++20，并追加 -include maca_compat.h；版本串 BASE_VERSION=0.5.22，格式 0.5.22+<commit>-maca<MACA_AI_VERSION>。
  locator: python/pyproject.toml:1-9
- id: v0522-aot-jit
  kind: code
  section: 部署前检查
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - aot
  - aot2
  - setup
  - setup2
  - layernorm
  - toolchain
  - toolchain2
  - toolchain3
  - flash-mla
  - env-mcoplib
  note: AOT setup：version 追加 +maca<MACA_AI_VERSION>.torch<ver>；use_mcoplib() 为真（MACA 默认）时只装 Python wrapper 并 exit(0)；AOT 包含 $MACA_PATH/include、-DUSE_MACA=1、-include sgl_kernel/maca_compat.h。JIT toolchain：cuda_home 在 MACA 且无 nvcc 时回落 $MACA_PATH/tools/cu-bridge；device_compiler_path 在该目录无 nvcc 时选 cucc；target_flags 用 -gencode=arch=compute_*；base_cuda_flags 对 MACA 加 -include sgl_kernel/maca_compat.h；链接 MACA 加 -L$MACA_PATH/lib{,64} -lruntime_cu。layernorm.py:50-52 顶层无条件 import mcoplib；flash_mla.py MACA 导入 flash_mla 包失败报 "Failed to load the MACA flash_mla package"。SGLANG_USE_MCOPLIB 默认 True。
  locator: python/sglang/kernels/aot/setup.py:45-49
- id: v0522-runtime-budget
  kind: code
  section: 部署前检查
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - kimi
  - dsa-layout
  - kv-layout
  - env-online
  - pool-cfg
  - ring-fn
  note: KV 几何：DSV4 FP8 584 B、INT8 608 B、BF16 1024 B；DSA packed INT8 656 B；Kimi-K3 INT8 nope 528 B + rope 128 B。index：int8/fp8 132 B、bf16 256 B、fp4 68 B。online compress 开关默认 False；online c128 最多 8 verify tokens，投机仅支持 EAGLE+MTP 或 DSpark + 对应 experimental env，需 draft>0 且 <=8。PD ring：由 max(local, SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS 默认5) 推；非投机须设0。
  locator: python/sglang/kernels/ops/kvcache/kimi_k3_int8.py:12-41
- id: v0522-failfast
  kind: code
  section: 部署前检查
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - sbo
  - mooncake
  - env-disagg
  - env-build
  note: SBO 双流重叠仅 C550/C500 设备名，否则首次 forward ValueError；Mooncake SSD rank 子目录仅在 storage_config 非 None 且 ssd_offload_path 非空时追加，TTL 环境变量为裸 os.environ（ROOM_TTL 60/ORPHAN 600/MAX_PENDING 4096）；bootstrap timeout 默认 300s；MX_ENABLE_WARMUP_OUTPUT 默认 True。
  locator: python/sglang/srt/disaggregation/mooncake/conn.py:2898-2945
---
## 部署前检查

1. **分支与基线版本先对齐。** 本清单只对 0522（`dab23465`）断言。`pyproject.toml:6` 声明 `torch==2.14.1`，必须用 `--no-build-isolation` 打 wheel（否则会从 PyPI 拉 CUDA torch）；Rust `tch="=0.24.0"`、toolchain 1.92；`torch_build.py` 支持 Torch `(2,11)..(2,14)`，设置 `LIBTORCH_BYPASS_VERSION_CHECK=1`、`CC_SHELL_ESCAPED_FLAGS=1`，Torch>=2.12 追加 `-std=c++20` 并 `-include maca_compat.h`。版本串由 `_build_version.py` 生成 `0.5.22+<commit>-maca<MACA_AI_VERSION>`。不同分支的配置不要混用。
2. **确认 AOT/JIT 工具链路径。** `kernels/aot/setup.py:45-49`：`use_mcoplib()` 为真（MACA 默认）时只安装 Python wrappers 并 `exit(0)`，不会编 C++/CUDA 扩展；`:78-92` 包含 `$MACA_PATH/include`、`-DUSE_MACA=1`、`-include sgl_kernel/maca_compat.h`。JIT `toolchain.py:49-52` 在 MACA 且找不到 `nvcc` 时把 `cuda_home` 回落到 `$MACA_PATH/tools/cu-bridge`；`:98-109` 在该目录无 `nvcc` 时用 `cucc`；`:184-190` 对 MACA 附加 compat header；`:213-219` 链接 `-lruntime_cu`。确认 `MACA_PATH` 正确且 `$MACA_PATH/tools/cu-bridge/bin/{nvcc,cucc}` 可执行。
3. **镜像自备算子库。** `layernorm.py:50-52` 顶层无条件导入 `mcoplib.custom_ops`；`sgl_kernel/flash_mla.py:10-24` 在 MACA 导入 `flash_mla`，失败报 `Failed to load the MACA flash_mla package`；`SGLANG_USE_MCOPLIB` 默认 True。纯净镜像会在 import 时失败，见 [pitfall-mcoplib-import](../runbooks/pitfall-mcoplib-import.md)。
4. **按实际 dtype 算 KV/index 预算。** DSV4 主 KV：FP8 584 B、INT8 608 B、BF16 1024 B/token；INT8 不比 FP8 省。DSA packed INT8 656 B/token（512 NoPE + 16 B scale + 128 B RoPE）；Kimi-K3 INT8 nope 528 B + rope 128 B，`group_size=128` 且要求 BF16 输入。index 行宽：int8/fp8 132 B、bf16 256 B、fp4 68 B；MACA 默认 `SGLANG_DSV4_INDEX_CACHE_TYPE=int8`。不要按最小 FP4 行宽估启动容量；以 `--max-total-tokens` 与运行时 profiling 实测为准。
5. **PD ring 与 draft 数。** `SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS` 默认 5（`environ.py:733`）；`_effective_num_draft_tokens=max(local, declared)`。非投机 PD 必须显式设 0；gamma=5 设 6，默认 DSpark gamma=7 设 8。compress ring：ratio4 8/16，ratio128 128/256（online c128=1），SWA ring = `sliding_window + max(local(spec?draft-1:0), peer-1, 0)`；不匹配会导致 `swa item length mismatch`。
6. **online compress / HiSparse / 投机门控。** `SGLANG_OPT_USE_ONLINE_COMPRESS`、`SGLANG_EXPERIMENTAL_ONLINE_C128_MTP`、`SGLANG_EXPERIMENTAL_ONLINE_C128_DSPARK` 默认 False；online c128 最多 8 verify tokens，`speculative_num_draft_tokens` 必须 1..min(max_draft_tokens,8)，投机只支持 EAGLE+MTP 或 DSpark + 对应 env；DSpark 还需 `--enable-dp-lm-head`（attn_dp_size>1）等约束，见 [speculative.md](speculative.md)。
7. **SBO 与硬件白名单。** `single_batch_overlap.py:124-125` 仅接受设备名 `MetaX C550`/`MetaX C500`；C600U 或改名设备在首次 forward 抛 `ValueError("Current sbo only support C550/C500")`。`MX_ENABLE_SBO_OVERLAP_DISPATCH`、`MX_ENABLE_DSV4_SBO_MOE_SEPARATE_STREAM` 默认 False；启用前先确认设备名。
8. **HiCache / Mooncake。** `SGLANG_HICACHE_USE_PIN_MEMORY` 默认 False（走 host_register）；MACA + 非默认 HostTensorAllocator + page-first 需 `group_bytes` 满足 16B 对齐的 JIT load-back，否则池构造 RuntimeError。Mooncake SSD：`ssd_offload_path` 非空且 `storage_config` 非 None 时才追加 `rank_{dp}_{tp}_{pp}_{attn_cp}`；`ROOM_TTL/ORPHAN_ROOM_TTL/MAX_PENDING_ROOMS`（60/600/4096）用裸 `os.environ`，不能用 `envs.*.override`；`SGLANG_DISAGGREGATION_BOOTSTRAP_TIMEOUT` 默认 300s。见 [pd-hicache.md](pd-hicache.md)。
9. **量化与后端组合。** W4A8/W8A8 DeepGEMM masked 路径要求 MACA + deepep + low_latency；W4A8 支持 SiLU/SiTU，W8A8 仅 SiLU；非 masked 抛 `NotImplementedError`。MACA + DSV4 fp8 checkpoint 会自动打开 JIT DeepGEMM（`deepseek_v41` 还会开 TOPK_V2 并默认关预编译）；`--quantization compressed-tensors`（连字符）与内部 `compressed_tensors`（下划线）不能混写。见 [quantization.md](quantization.md)。
10. **服务与日志。** `MX_ENABLE_WARMUP_OUTPUT` 默认 True，warmup 会打印响应文本，fake-PD handoff 会改为使用采样 `output_id[0]`。`SGLANG_UVICORN_WORKER_HEALTHCHECK_TIMEOUT` 默认 60s 只在多 worker uvicorn supervisor 生效；`SGLANG_LOAD_MODEL_WORKERS` 默认 4，设为 0/负数不是串行。`--enable-http2` 默认 False，开启时用 Granian。见 [serving.md](serving.md)。

## 按症状排查顺序

1. import/启动失败 → 检查 mcoplib、flash_mla、cu-bridge/cucc、compat header、`MACA_PATH`。
2. OOM/容量不足 → 重算 KV/index 行宽（主 KV INT8 608 > FP8 584；Kimi-K3 INT8 528+128），核对 `--max-total-tokens` 与实际 dtype。
3. PD 长度不匹配/挂起 → 核对 `SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS`、online c128、SWA/compress ring、bootstrap timeout 与 Mooncake room TTL。
4. 首次 forward 抛 ValueError → 检查 SBO 设备名白名单、quant/deepep/low_latency 组合、online c128 / DSpark 约束。
5. 静默数据损坏 → 检查 Mooncake 共享 SSD 目录是否跨 rank/节点、rank 子目录是否启用。
6. 能力与文档不符 → 确认目标分支与卡型；C550/C600U 的 FP8/FP4 支持按硬件页边界处理，不借用 C500 实测或 commit 声明。

## 限制

- 未在真实集群执行完整上线验证；未在 C500/C550/C600U 实机验证；性能与稳定性未测。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`deploy-checklist`（`knowledge/metax/topics/deploy-checklist.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-build`、`upstream-metax-pd`、`upstream-metax-server`、`upstream-metax-memory`、`upstream-metax-dspark`、`upstream-metax-misc`、`src-metax-docs`、`doc-main-guide`
- 旧字段 `type`：`Guide`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`topic-maca-deploy-checklist`（`knowledge/metax/topics/deploy-checklist.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`topic`
- 旧字段 `verified_at`：`2026-11-26`
- 旧字段 `confidence`：`verified`

### 相关卡

- [topic-maca-overview](overview.md) (`inference/sglang/guides/overview`)
- [topic-maca-spec](speculative.md) (`inference/sglang/guides/speculative`)
- [topic-maca-pd-hicache](pd-hicache.md) (`inference/sglang/guides/pd-hicache`)
- [topic-maca-serving](serving.md) (`inference/sglang/guides/serving`)
- [topic-maca-distributed](distributed.md) (`inference/sglang/guides/distributed`)
- [pitfall-branch-capability-mismatch](../runbooks/pitfall-branch-capability-mismatch.md) (`inference/sglang/runbooks/pitfall-branch-capability-mismatch`)
- [pitfall-pd-swa-mismatch](../runbooks/pitfall-pd-swa-mismatch.md) (`inference/sglang/runbooks/pitfall-pd-swa-mismatch`)
- [pitfall-hicache-group-bytes](../runbooks/pitfall-hicache-group-bytes.md) (`inference/sglang/runbooks/pitfall-hicache-group-bytes`)
- [pitfall-mooncake-shared-dir](../runbooks/pitfall-mooncake-shared-dir.md) (`inference/sglang/runbooks/pitfall-mooncake-shared-dir`)
- [pitfall-warmup-output-change](../runbooks/pitfall-warmup-output-change.md) (`inference/sglang/runbooks/pitfall-warmup-output-change`)
- [pitfall-sbo-device-whitelist](../runbooks/pitfall-sbo-device-whitelist.md) (`inference/sglang/runbooks/pitfall-sbo-device-whitelist`)
- [pitfall-mcoplib-import](../runbooks/pitfall-mcoplib-import.md) (`inference/sglang/runbooks/pitfall-mcoplib-import`)
- [cap-pd-peer-draft](../capabilities/cap-pd-peer-draft.md) (`inference/sglang/capabilities/cap-pd-peer-draft`)
- [cap-hicache-maca](../capabilities/cap-hicache-maca.md) (`inference/sglang/capabilities/cap-hicache-maca`)
- [cap-mooncake-ssd](../capabilities/cap-mooncake-ssd.md) (`inference/sglang/capabilities/cap-mooncake-ssd`)
- [cap-jit-deepgemm](../capabilities/cap-jit-deepgemm.md) (`inference/sglang/capabilities/cap-jit-deepgemm`)

### 旧来源

- `upstream-metax-build`
- `upstream-metax-pd`
- `upstream-metax-server`
- `upstream-metax-memory`
- `upstream-metax-dspark`
- `upstream-metax-misc`
- `src-metax-docs`
- `doc-main-guide`

### 旧 Wiki 结构化字段

```yaml
scope:
  knowledge: branch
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
