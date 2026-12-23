# 排障手册（Runbooks）

<!-- BEGIN MANAGED NAVIGATION -->
排障卡以现象或错误信息为入口，给出触发条件与规避方式；修改配置前请对照分支与能力契约卡。

> 状态（含子目录）：稳定版（stable）11 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 分支、导入与启动行为

#### 稳定版（stable）
- [按另一条分支的文档/开关配置：v0522 与 cr1 边界（v0522 核验）](pitfall-branch-capability-mismatch.md)
- [导入即失败：mcoplib 顶层硬依赖（v0522 layernorm.py:50-52）](pitfall-mcoplib-import.md)
- [HiSparse 启动约束：模型/DSV4.1 门控、page-size 256、static verify 与 584/1024 行宽](pitfall-hisparse-constraints.md)
- [MX_ENABLE_WARMUP_OUTPUT 默认 True：fake-PD 首 token 改用真实采样并打印 warmup 日志](pitfall-warmup-output-change.md)

### 投机、PD 与并行开关

#### 稳定版（stable）
- [deepep_v2 不能作 draft 后端；DP attention 下显式 draft 后端必须等于 target](pitfall-dspark-deepep-v2.md)
- [PD peer draft 数不等于 gamma+1：SWA/state item length mismatch](pitfall-pd-swa-mismatch.md)
- [SBO 设备名白名单：首次 forward 才抛 ValueError（C550/C500）](pitfall-sbo-device-whitelist.md)

### KV Cache、HiCache 与主机内存

#### 稳定版（stable）
- [HiCache page-first：MACA 非默认 allocator 的 group_bytes % 16 守卫](pitfall-hicache-group-bytes.md)
- [INT8 主 KV 608 B/token 比 FP8 584 B 更大（含页对齐放大）](pitfall-int8-kv-not-smaller.md)
- [Engram host table：v0522 shared memfd/PID namespace、per_rank 分片与 MACA 指针解析](pitfall-engram-shared-host-mem.md)
- [Mooncake SSD offload 共享叶子目录：O_CREAT|O_TRUNC 静默截断 bucket](pitfall-mooncake-shared-dir.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [按另一条分支的文档/开关配置：v0522 与 cr1 边界（v0522 核验）](pitfall-branch-capability-mismatch.md) — 分支能力不匹配的症状与排查：v0522 固定源码的 torch/build 门限、env/index_cache/hook 判据，以及 cr1 旧记载未验证的边界。 (`inference/sglang/runbooks/pitfall-branch-capability-mismatch`, stable)
- [deepep_v2 不能作 draft 后端；DP attention 下显式 draft 后端必须等于 target](pitfall-dspark-deepep-v2.md) — DSpark deepep_v2 draft 拒绝与 draft/target a2a 不一致的报错、根因和修复；基于 v0522 固定源码。 (`inference/sglang/runbooks/pitfall-dspark-deepep-v2`, stable)
- [Engram host table：v0522 shared memfd/PID namespace、per_rank 分片与 MACA 指针解析](pitfall-engram-shared-host-mem.md) — v0522 Engram host table 启用后的启动/内存/指针故障排查：shared 需共享 PID namespace、per_rank 分配本 rank 行、cudaHostRegister/GetDevicePointer 与 huge page 提示。 (`inference/sglang/runbooks/pitfall-engram-shared-host-mem`, stable)
- [HiCache page-first：MACA 非默认 allocator 的 group_bytes % 16 守卫](pitfall-hicache-group-bytes.md) — MACA + 非默认 HostTensorAllocator + page-first 时 group_bytes 不满足 16 字节对齐导致池构造 RuntimeError 的根因、计算与修复。 (`inference/sglang/runbooks/pitfall-hicache-group-bytes`, stable)
- [HiSparse 启动约束：模型/DSV4.1 门控、page-size 256、static verify 与 584/1024 行宽](pitfall-hisparse-constraints.md) — v0522 HiSparse 启动校验：模型范围与 DSV4.1 拒绝、disable-radix-cache、线性投机/topk=1/adaptive、DSPARK static verify、V4 page-size 256、C4 584/1024 行宽。 (`inference/sglang/runbooks/pitfall-hisparse-constraints`, stable)
- [INT8 主 KV 608 B/token 比 FP8 584 B 更大（含页对齐放大）](pitfall-int8-kv-not-smaller.md) — v0522 KVLayout.V4 字节几何：FP8 584 B、INT8 608 B、BF16 1024 B、page_align 576 与小页放大；并区分 index cache 与 DSA/Kimi INT8。 (`inference/sglang/runbooks/pitfall-int8-kv-not-smaller`, stable)
- [导入即失败：mcoplib 顶层硬依赖（v0522 layernorm.py:50-52）](pitfall-mcoplib-import.md) — v0522 layernorm.py 顶层无条件 import mcoplib 导致缺包即 ImportError；说明 SGLANG_USE_MCOPLIB 与 AOT 短路并不消除该依赖及排查修复。 (`inference/sglang/runbooks/pitfall-mcoplib-import`, stable)
- [Mooncake SSD offload 共享叶子目录：O_CREAT|O_TRUNC 静默截断 bucket](pitfall-mooncake-shared-dir.md) — v0522 MooncakeStore SSD 目录隔离：storage_config 非 None 才自动拼 rank 子目录，共享目录的静默截断根因、跨节点命名缺口与排查修复。 (`inference/sglang/runbooks/pitfall-mooncake-shared-dir`, stable)
- [PD peer draft 数不等于 gamma+1：SWA/state item length mismatch](pitfall-pd-swa-mismatch.md) — v0522 PD prefill/decode ring 不一致（默认 peer draft=5）导致的 SWA/state stride mismatch 根因、ring 公式、诊断与修复，含 online C128 和 DSV4.1 PD 约束。 (`inference/sglang/runbooks/pitfall-pd-swa-mismatch`, stable)
- [SBO 设备名白名单：首次 forward 才抛 ValueError（C550/C500）](pitfall-sbo-device-whitelist.md) — v0522 SBO combine-down-GEMM 双流重叠的精确设备名白名单（MetaX C550/C500）、SboFlags 触发条件、forward 期报错与处理，以及两个 MX env 的区别。 (`inference/sglang/runbooks/pitfall-sbo-device-whitelist`, stable)
- [MX_ENABLE_WARMUP_OUTPUT 默认 True：fake-PD 首 token 改用真实采样并打印 warmup 日志](pitfall-warmup-output-change.md) — v0522 warmup 输出开关的双重作用：warmup 响应日志与 fake-PD handoff 首 token（真实采样 vs rid blake2b 确定性合成），以及诊断与回退。 (`inference/sglang/runbooks/pitfall-warmup-output-change`, stable)
<!-- END GENERATED INDEX -->
