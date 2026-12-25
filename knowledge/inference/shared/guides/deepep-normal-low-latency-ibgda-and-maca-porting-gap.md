---
type: Guide
title: 'DeepEP@3885404f：上游 NVIDIA Hopper sm_90 + NVSHMEM 参考快照（0 个 __MACA__/xcore/mxc_ 命中）与 C500/C600-U 移植缺口'
description: '固定快照 DeepEP@3885404f 的源码审计：这是上游 NVIDIA Hopper sm_90 + NVSHMEM + IBGDA + mlx5 参考实现，源码树对 __MACA__/xcore/mxc_/metax/maca 的守卫命中数为 0，不能直接在 C500/C600-U 运行；拆解正常模式（intranode ring buffer、internode NVSHMEM put/signal + NVL 转发）与低延迟模式（3×10 warps、FP8 E4M3 per-128 scale、IBGDA WQE、双缓冲、SEND/RECV hook、cg::this_grid().sync()）的 shape/配置与字节方程；给出逐项 MACA 移植缺口清单；status draft，仅源码走读、未在 MACA 编译或上机。'
tags:
- task.lookup
- task.migration
- task.design
- topic.parallelism
- topic.data_movement
- topic.architecture
- topic.hardware
- topic.performance
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: deepep-setup
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/setup.py#L8-L30
  locator: setup.py
  role: constraint
- key: deepep-readme
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/README.md#L41-L71
  locator: README.md
  role: reference
- key: deepep-readme-ptx
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/README.md#L285-L290
  locator: README.md
  role: evidence
- key: deepep-cmake
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/CMakeLists.txt#L12-L27
  locator: csrc/CMakeLists.txt
  role: constraint
- key: deepep-thirdparty
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/third-party/README.md#L65-L107
  locator: third-party/README.md
  role: constraint
- key: deepep-configs
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/configs.cuh#L3-L50
  locator: csrc/kernels/configs.cuh
  role: header
- key: deepep-launch
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/launch.cuh#L5-L60
  locator: csrc/kernels/launch.cuh
  role: header
- key: deepep-utils
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/utils.cuh#L37-L379
  locator: csrc/kernels/utils.cuh
  role: header
- key: deepep-runtime
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/runtime.cu#L36-L115
  locator: csrc/kernels/runtime.cu
  role: implementation
- key: deepep-ibgda
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/ibgda_device.cuh#L1-L423
  locator: csrc/kernels/ibgda_device.cuh
  role: implementation
- key: deepep-intranode
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/intranode.cu#L11-L769
  locator: csrc/kernels/intranode.cu
  role: implementation
- key: deepep-internode
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/internode.cu#L13-L1678
  locator: csrc/kernels/internode.cu
  role: implementation
- key: deepep-internode-ll
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/internode_ll.cu#L10-L529
  locator: csrc/kernels/internode_ll.cu
  role: implementation
- key: deepep-host-buffer
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/deep_ep.cpp#L16-L80
  locator: csrc/deep_ep.cpp
  role: implementation
- key: deepep-host-ll
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/deep_ep.cpp#L1014-L1169
  locator: csrc/deep_ep.cpp
  role: implementation
- key: deepep-host-pybind
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/deep_ep.cpp#L1173-L1208
  locator: csrc/deep_ep.cpp
  role: implementation
- key: deepep-config
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/config.hpp#L18-L175
  locator: csrc/config.hpp
  role: header
- key: deepep-buffer-py
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/deep_ep/buffer.py#L153-L207
  locator: deep_ep/buffer.py
  role: implementation
- key: deepep-python-ll
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/deep_ep/buffer.py#L452-L537
  locator: deep_ep/buffer.py
  role: implementation
aliases:
- DeepEP upstream NVIDIA reference
- DeepEP normal low-latency gap
- DeepEP NVSHMEM IBGDA audit
- DeepEP MACA porting checklist
- DeepEP FP8 low latency dispatch
- DeepEP Hopper sm_90 only
- DeepEP IBGDA WQE
- DeepEP xcore mxc zero hits
platforms:
- c500
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: upstream-nvidia-only-boundary
  kind: code
  section: 核心结论：这是 NVIDIA Hopper 参考实现，不是 MACA 可运行实现
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - deepep-setup
  - deepep-readme
  - deepep-cmake
  - deepep-thirdparty
  - deepep-readme-ptx
  note: DeepEP@3885404ffb31a3d9cbd238aa1a366408881bb069 是上游 NVIDIA Hopper sm_90 + NVSHMEM 参考快照；全仓 grep __MACA__、xcore、mxc_、metax、maca 的守卫命中数为 0；setup.py 固定 TORCH_CUDA_ARCH_LIST='9.0'，csrc/CMakeLists.txt 同样固定 9.0 并 find_package(NVSHMEM REQUIRED)；README 要求 Hopper GPU、CUDA 12.3+、NVLink/RDMA 与修改版 NVSHMEM v3.1.7。因此底部列出的任何性能数字都不能解释为 C500/C600-U 实测，也不存在可直接编译的 MACA 分支。
- id: normal-vs-low-latency-regimes
  kind: code
  section: 正常模式与低延迟模式：Shape-Regime 与分派表
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - deepep-configs
  - deepep-launch
  - deepep-intranode
  - deepep-internode
  - deepep-internode-ll
  - deepep-buffer-py
  note: ranks<=8 走 intranode 正常模式（num_sms=20、channels=num_sms/2、偶 block 发送/奇 block 接收、NVL ring buffer + head/tail 标志）；ranks>8 的正常模式走 internode.cu 的 RDMA 通道（dispatch block=(7+1+8)*32=512、combine block=(8+kNumForwarders+1)*32，NVSHMEM put/signal + NVL 转发）；低延迟模式 internode_ll.cu 用 3 warp groups×10 warps=960 threads、grid=ceil(num_experts/3)、cooperative launch，dispatch 做 FP8 E4M3 per-128 scale 转换，combine 做 BF16 加权归约并在收尾用 cg::this_grid().sync()。
- id: low-latency-geometry-and-bytes
  kind: code
  section: 硬件约束方程与执行流
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - deepep-internode-ll
  - deepep-config
  - deepep-host-ll
  - deepep-ibgda
  note: 低延迟 dispatch 每 SM 3 个 warp group、每组 10 warps，第 29 个 warp 只做计数、其余 29 个 warp 处理 token；kNumPerChannels=128、kFP8Margin=1e-4、kFP8Amax=448；num_scales=hidden/128，dispatch 消息大小=hidden+num_scales*4+sizeof(int4)；combine 消息大小=sizeof(int4)+hidden*2；LowLatencyLayout 固定 2 份 send/recv/signaling 缓冲并 128B 对齐；host 断言 hidden%128==0、topk<=9、hidden_bf16_int4<=960、tokens 对齐 4。
- id: maca-porting-gap-checklist
  kind: migration
  section: MACA C500/C600-U 移植缺口清单
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - deepep-setup
  - deepep-runtime
  - deepep-ibgda
  - deepep-utils
  - deepep-launch
  - deepep-host-buffer
  - deepep-host-ll
  - deepep-python-ll
  note: 逐项缺口包括构建（mxcc/-x maca 替代 nvcc/CUDA 9.0 与 NVSHMEM 链接）、warp 宽度（32-lane PTX shfl/laneid 假设 vs C500 wave=64）、PTX 内存序与缓存提示（fence/st.release/ld.acquire/ld.global.nc.L1::no_allocate.L2::256B/bar.sync）、NVSHMEM/IBGDA/mlx5 WQE（nvshmemi_ibgda_put_nbi_warp、nvshmemi_ibgda_rma_p、poll_recv、QP 深度>=64、GDRCopy 与驱动参数）、cooperative launch 与 cg::this_grid().sync() 的驻留约束、CUDA IPC/host mapped/事件/流 API 替换、Python 环境变量与双缓冲/hook 契约。
- id: pitfalls-and-unverified
  kind: code
  section: Trick / 陷阱五问速记表
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - deepep-readme-ptx
  - deepep-ibgda
  - deepep-internode-ll
  - deepep-internode
  - deepep-config
  note: 高风险点包括 README 明示的 out-of-doc PTX：ld.global.nc.L1::no_allocate.L2::256B 访问 volatile GPU memory，仅在 Hopper 上确认正确性，其他平台可用 DISABLE_AGGRESSIVE_PTX_INSTRS=1 退回；IBGDA_WQE 为硬编码 mlx5 布局与 NVSHMEM 私有设备头；LL 的 cg::this_grid().sync() 要求 cooperative 全 grid 驻留；正常模式依赖 32-lane 掩码与系统级 atom/flag；上述均未在 C500/C600-U 编译或实测。
---

# DeepEP@3885404f：上游 NVIDIA Hopper 参考快照与 MACA 移植缺口

**先给结论**：`DeepEP@3885404ffb31a3d9cbd238aa1a366408881bb069` 是一个 **上游 NVIDIA Hopper `sm_90` + NVSHMEM + IBGDA + mlx5** 的专家并行通信参考实现。对固定快照全仓检查 `__MACA__`、`xcore`、`mxc_`、`metax`、`maca`，守卫命中数为 **0**；它没有 MACA 编译分支，也没有任何可在 C500/C600-U 上直接运行的 kernel。本卡把它作为 **参考设计与移植缺口样本** 来审计，而不是把它当作 MACA 可用库。MACA 侧的集合通信与拓扑实现见 [mccl-nccl 协议与拓扑卡](../../../metax/maca/guides/mccl-nccl-protocols-topologies-and-maca-collectives.md) 与 [mccl-nccl graph/path/MSCCL 卡](../../../metax/maca/guides/mccl-nccl-graph-topology-path-search-and-msccl.md)。

## 核心结论：这是 NVIDIA Hopper 参考实现，不是 MACA 可运行实现

- **零 MACA 守卫**：`DeepEP/setup.py:8-30` 要求 `NVSHMEM_DIR`，设置 `TORCH_CUDA_ARCH_LIST='9.0'`，并链接 `-l:libnvshmem.a`、`-lnvshmem_bootstrap_uid.so`、`-lnvshmem`；`DeepEP/csrc/CMakeLists.txt:12-27` 同样写死 `TORCH_CUDA_ARCH_LIST "9.0"` 并 `find_package(NVSHMEM REQUIRED)`。源码没有 `__MACA__`、`__MACA_ARCH__`、`xcore` 或 `mxc_` 分支。
- **硬件与依赖门槛**：`DeepEP/README.md:41-56` 明确要求 Hopper GPU（并说明后续才可能支持其他架构）、CUDA 12.3+、PyTorch 2.1+、NVLink/RDMA，以及修改版 NVSHMEM；`DeepEP/third-party/README.md:65-107` 要求下载 NVSHMEM v3.1.7、应用 `third-party/nvshmem.patch`，以 `NVSHMEM_IBGDA_SUPPORT=1`、`NVSHMEM_USE_GDRCOPY=1` 构建，驱动侧还需 `NVreg_EnableStreamMemOPs=1`、`PeerMappingOverride=1`。
- **两个模式，不是两个后端**：正常模式使用 `intranode.cu`（NVL ring buffer）与 `internode.cu`（NVSHMEM put/signal + NVL 转发）；低延迟模式使用 `internode_ll.cu`（IBGDA 纯 RDMA、FP8 E4M3 per-128 scale、双缓冲、SEND/RECV 两阶段 hook）。两者共享 `configs.cuh` 的进程/通道常数与 `deep_ep.cpp`/`buffer.py` 的 rank/缓冲布局。
- **C500/C600-U 不是改编译选项就能跑**：除了 `mxcc`/`-x maca` 的构建差异，代码深度依赖 32-lane warp（`__shfl_*_sync(0xffffffff)`、`%laneid`、`threadIdx.x%32`）、PTX 内存序与缓存提示（`fence.acq_rel.sys`、`st.release.sys.global.s32`、`ld.acquire.sys.global.s32`、`ld.global.nc.L1::no_allocate.L2::256B`、`bar.sync`）、NVSHMEM 私有设备头与 mlx5 WQE 布局，以及 `cg::this_grid().sync()` 的 cooperative 全 grid 驻留假设。这些在 C500 上都必须替换并重新验证。
- **源码级可用性判断**：在 C500/C600-U 上，DeepEP 当前只能作为 **协议/调度参考**：可借鉴它的分块、双缓冲、phase hook、token 计数与 topk 归约设计；不能复用 CUDA PTX、IBGDA WQE、NVSHMEM 设备端 API 或 32-lane warp 几何。

## 正常模式与低延迟模式：Shape-Regime 与分派表

| Shape/Regime 或配置 | 硬件/通信瓶颈 | Tile/块/协议参数 | 调度/流水策略 | 源码位置与切换条件 |
|---|---|---|---|---|
| 正常 intranode，`ranks<=8` | NVL/IPC 带宽、环槽位回压 | grid `num_sms=20`；dispatch block `ranks*32`；combine block `768`；`num_channels=num_sms/2` | 偶 `sm_id` 发送、奇 `sm_id` 接收；`notify_dispatch` 用 block0 广播计数、其余 block 按 rank 计算前缀；dispatch/combine 用 `send_head`/`head`/`tail` 标志与 `UNROLLED_WARP_COPY` 环形槽传递 | `DeepEP/csrc/kernels/intranode.cu:11-113`（notify）、`177-421`（dispatch）、`516-769`（combine）；host 要求 `num_sms%2==0`、`num_ranks<=8` |
| 正常 internode 控制面，`ranks>8` | NVSHMEM 对称缓冲、NVL 内转发 | `notify_dispatch` blocks=`1+num_rdma_ranks`、threads=256；`get_dispatch_layout` 256 threads、32 experts/SM、8 ranks/SM | block0 做 nvshmem barrier + 计数清洗，其余 block 计算每个 dst RDMA rank 的 channel 前缀；`SourceMeta` 为 2 个 int（`src_rdma_rank`、`is_token_in_nvl_rank_bits`，共 8 B） | `DeepEP/csrc/kernels/internode.cu:13-136`、`138-197`、`199-402` |
| 正常 internode dispatch/combine，`ranks>8` | RDMA 吞吐、NVL 转发延迟 | dispatch grid=`num_channels*2`、block=`(7+1+8)*32=512`；combine grid=`num_channels*2`、block=`(8+kNumForwarders+1)*32`，`kNumForwarders=num_rdma_ranks*max(16/num_rdma_ranks,1)` | dispatch：warp0-6 RDMA sender、warp7 RDMA sender coordinator、偶 block warp0-7 forwarder + warp8 coordinator、奇 block warp9-16 NVL receiver；sender 用 `nvshmemx_int8_put_nbi_warp` 突发写 + `nvshmemx_signal_op(..., NVSHMEM_SIGNAL_ADD)`；forwarder 读负 meta 并转发到 NVL buffer | `DeepEP/csrc/kernels/internode.cu:454-1030`；combine `1272-1678`；`SWITCH_RDMA_RANKS` 支持 2/3/4/8/16/18/20 个 RDMA rank（对应总 ranks 16..160） |
| 低延迟 dispatch，任意 `ranks`（含 <=8） | IBGDA RDMA 延迟、FP8 转换 | grid=`ceil(num_experts/3)`；block=960（30 warps = 3 groups×10）；每 SM 负责 3 个 expert；`kNumMaxTopK=9`；29 个 send warp + 1 个 count warp | cooperative launch；`sm_id*3+warp_group_id` 为 responsible expert；BF16→FP8 E4M3，per-128 channel amax；`scale=448/amax`、`scale_inv=amax/448`；slot=`atomicAdd(atomic_counter_per_expert+dst_expert,1)`；远程 `nvshmemi_ibgda_put_nbi_warp`，本地 `UNROLLED_WARP_COPY(8, ld_nc_global, st_na_global)` | `DeepEP/csrc/kernels/internode_ll.cu:39-289`、`291-332`；host 断言 `hidden%128==0`、`tokens<=max`、`num_experts%num_ranks==0` |
| 低延迟 combine，任意 `ranks` | BF16 归约、IBGDA RDMA | 同样 3×10 warps/block=960；grid=`ceil(num_experts/3)`；`num_bytes_per_slot=16+hidden*2` | 发送阶段按 `layout_range` 取 token，BF16 直接 `nvshmemi_ibgda_put_nbi_warp`；receiving 阶段 `nvshmemi_ibgda_poll_recv` 或自旋 `rdma_recv_flag`，然后 `cg::this_grid().sync()`，每个 thread 按 topk 权重做 FP32 加权累加再转 BF16 写 `combined_x` | `DeepEP/csrc/kernels/internode_ll.cu:334-491`、`493-529`；断言 `topk<=9`、`hidden_bf16_int4<=960`、`hidden%(32*8)==0` |
| 小规模/纯 NVL 低延迟 | 只走 RDMA，NVLink 被显式关闭 | `NVSHMEM_DISABLE_P2P=1`、`NVSHMEM_IB_ENABLE_IBGDA=1`、`NVSHMEM_IBGDA_NIC_HANDLER=gpu`、`NVSHMEM_IBGDA_NUM_RC_PER_PE=num_qps_per_rank`、`NVSHMEM_QP_DEPTH=1024`、`NVSHMEM_CUMEM_GRANULARITY=2^29`、`NVSHMEM_IB_ENABLE_RELAXED_ORDERING=0` | 即使同机也走 RDMA；文档明示只有两个 buffer，不能同时持有超过 2 个低延迟结果；`async` 与 `return_recv_hook` 互斥 | `DeepEP/deep_ep/buffer.py:73-83`、`452-537`；`DeepEP/csrc/deep_ep.cpp:1033-1087` |

### 推荐 Config 表（`num_sms` 默认 20；必须为偶数）

`Config(num_sms, nvl_send, nvl_recv, rdma_send, rdma_recv)` 的 Python 推荐值如下（`DeepEP/deep_ep/buffer.py:153-207`）；所有配置都要求 `send < recv`，且 `rdma_recv` 会按 `rdma_send` 对齐（`DeepEP/csrc/config.hpp:18-39`）：

| ranks | dispatch `(nvl_send, nvl_recv, rdma_send, rdma_recv)` | combine `(nvl_send, nvl_recv, rdma_send, rdma_recv)` |
|---|---|---|
| `<=8` | `(6, 256, 6, 128)` | `(6, 256, 6, 128)` |
| `16` | `(16, 288, 20, 128)` | `(2, 288, 28, 128)` |
| `24` | `(8, 288, 32, 128)` | `(1, 288, 20, 128)` |
| `32` | `(8, 288, 32, 128)` | `(1, 288, 20, 128)` |
| `64` | `(20, 288, 28, 128)` | `(1, 288, 20, 128)` |
| `128` | `(20, 560, 32, 128)` | `(1, 560, 12, 128)` |
| `144` | `(32, 720, 12, 128)` | `(2, 720, 8, 128)` |
| `160` | `(28, 720, 12, 128)` | `(2, 720, 8, 128)` |

`deep_ep/buffer.py:153-207` 之外，pybind 的 `Config` 默认构造参数为 `num_sms=20, nvl_send=6, nvl_recv=256, rdma_send=6, rdma_recv=256`（`DeepEP/csrc/deep_ep.cpp:1176-1180`）；推荐表把 `rdma_recv` 设为 128 以减少 RDMA 缓冲。`get_nvl_buffer_size_hint` 与 `get_rdma_buffer_size_hint` 在源码里假设 `kNumMaxTopK=128`、`kNumMaxScales=128`、`num_channels=num_sms/2`、`ranks<8 or ranks%8==0`，且 `num_sms%2==0`；`num_ranks<=8` 时 `get_rdma_buffer_size_hint` 直接返回 0（`DeepEP/csrc/config.hpp:41-87`）。

## 硬件约束方程与执行流

### 1. 正常模式：NVL ring buffer 与 RDMA 两跳

**intranode dispatch**（`DeepEP/csrc/kernels/intranode.cu:177-421`）：每个 channel 有跨 rank 的对称 buffer 与 `send_head`/`head`/`tail` 数组；`notify_dispatch` 先在 block0（128 threads）里做 `barrier_device`，把每个 rank/expert 的计数写到 `buffer_ptrs` 与宿主映射计数器 `moe_recv_counter_mapped`、`moe_recv_expert_counter_mapped`，再 memset 并把 `rank_prefix_matrix_copy` 做好；其余 `num_ranks` 个 block 各自计算本通道对每个目标 rank 的发送前缀。dispatch 主核里偶 `sm_id` 是 sender、奇 `sm_id` 是 receiver，sender 从 `channel_head_idx` 的 volatile head 开始，用 `UNROLLED_WARP_COPY(5, __ldg, st_na_global)` 把 token 写入 receiver 的环形槽（`% num_recv_buffer_tokens`），写 `src_idx`/`topk_idx`/`topk_weights`/`x_scales` 元数据，`__syncwarp` 后用 `st_release_sys_global(channel_tail_idx, cached_tail)` 发布；receiver 用 `ld_acquire_sys_global` 等待 tail，并带 `NUM_TIMEOUT_CYCLES=200000000000ull` 的超时检查（`DeepEP/csrc/kernels/configs.cuh:3-50`、`DeepEP/csrc/kernels/utils.cuh:37-80`）。

**internode normal**（`DeepEP/csrc/kernels/internode.cu:138-197`、`454-1030`、`1272-1678`）：
- 每个 RDMA token 的字节数由 `get_num_bytes_per_rdma_token` 计算：`align16(hidden_int4*16 + SourceMeta(8B) + scales*4 + topk_idx*4 + topk_weights*4)`；`SourceMeta` 只有 2 个 int：`src_rdma_rank` 与 `is_token_in_nvl_rank_bits`。
- dispatch kernel 模板为 `<kLowLatencyMode,kNumRDMARanks,kCachedMode,kNumDispatchRDMASenderWarps=7,kNumTopkRDMARanks=min(8,num_rdma_ranks)>`，`__launch_bounds__((7+1+8)*32=512,1)`；warp0-6 做 RDMA 发送、warp7 做 sender coordinator、偶 block 的 warp0-7 做 NVL forwarder、warp8 做 forwarder coordinator、奇 block 的 warp9-16 做 NVL receiver。sender coordinator 调 `nvshmemx_int8_put_nbi_warp` 按 `num_bytes_per_rdma_token * num_tokens` 突发写，`nvshmem_fence`/本地 `memory_fence` 后 `nvshmemx_signal_op(rdma_channel_tail, n, NVSHMEM_SIGNAL_ADD)`；forwarder 读远程 RDMA 负 meta（`<-1` 编码）得到 `nvl_channel_prefix_start/end`，轮转 source RDMA rank 并将匹配 token 复制到 NVL buffer，同时把 topk idx 转成局部 expert 范围。
- combine kernel 的 `kNumCombineForwarderWarps=16`，`kNumForwarders=num_rdma_ranks*max(16/num_rdma_ranks,1)`，`kNumRDMAReceivers=kNumForwarders+8`，block=`(8+kNumForwarders+1)*32`；偶 block 为 NVL sender + forwarder + coordinator，奇 block 为 RDMA receiver + coordinator。NVL sender 先对每个 RDMA rank 使用独立的 `num_max_nvl_chunked_recv_tokens_per_rdma = recv_tokens/kNumRDMARanks`，forwarder 用 `combine_token<NUM_MAX_NVL_PEERS,...>` 合并 NVL token 到 RDMA buffer，再 `nvshmemx_int8_put_nbi_warp` + signal tail；RDMA receiver 等待 `rdma_channel_tail` acquire 后用 `combine_token<kNumRDMARanks,...>` 合并到 `combined_x/weights`。coordinator 用 `nvshmem_uint64_p` 或 `st_relaxed_sys_global` 更新 head，并 `__nanosleep(500)`。

**rank 映射**（`DeepEP/csrc/deep_ep.cpp:16-80`）：`rdma_rank=rank/8`、`nvl_rank=rank%8`、`num_rdma_ranks=max(1, num_ranks/8)`、`num_nvl_ranks=min(num_ranks,8)`；host 要求 `num_ranks<=160`（`NUM_MAX_NVL_PEERS*NUM_MAX_RDMA_PEERS=8*20`）或低延迟模式，`num_ranks<8` 或为 8 的倍数，`num_rdma_bytes>0` 时 `num_ranks>8` 或低延迟模式。LL 模式通过 `translate_dst_rdma_rank<true>` 把目标映射为 world rank `dst_rdma_rank*8+nvl_rank`，normal 用 `<false>` 映射为 `dst_rdma_rank`；LL 的 barrier 用 `nvshmem_barrier(rdma_team)`，normal 用 `nvshmem_barrier_all()`（`DeepEP/csrc/kernels/internode.cu:189-197`）。

### 2. 低延迟模式：3×10 warps、FP8 与两阶段 hook

**dispatch kernel**（`DeepEP/csrc/kernels/internode_ll.cu:39-289`）：
- 模板 `<kNumWarpGroups=3,kNumWarpsPerGroup=10,kHidden>`；`__launch_bounds__(kNumWarpGroups*kNumWarpsPerGroup*32=960,1)`；`warp_group_id=warp_id/10`、`sub_warp_id=warp_id%10`、`responsible_expert_idx=sm_id*3+warp_group_id`。每个 block 有 3 个 group，每组 10 warps；前 29 个 warp 负责 token 发送（最后一个 warp 负责计数），所以 `kNumMaxTopK+1<=30`（即 topk<=29，但 launcher 进一步限制 `kNumMaxTopK=9`）。
- **FP8 E4M3 转换**：`kNumPerChannels=128`、`kFP8Margin=1e-4`、`kFP8Amax=448`、`kFP8AmaxInv=1/448`；`num_scales=kHidden/128`；`num_bytes_per_msg=kHidden + num_scales*4 + sizeof(int4)`。每个 token 先读 BF16 的 `int4` 向量（8 个 BF16），用 `half_warp_reduce_max` 求每个 128-channel 段的 amax，`amax=max(amax,1e-4)`，`scale=448/amax`、`scale_inv=amax/448`；lane0/16 写 scales；BF16→FP8 E4M3 用 `__NV_SATFINITE` 饱和；`bar.sync 1, num_threads` 后由各 warp 发送。
- **slot 与目标布局**：`dst_expert_idx` 来自 topk（`warp_id < num_topk`）；slot 由 `lane_id==0 ? atomicAdd(atomic_counter_per_expert + dst_expert_idx, 1) : 0` 分配；目标地址按 `[local_expert][rank][max_tokens][slot]` 组织；远程用 `nvshmemi_ibgda_put_nbi_warp(dst_ptr, src_ptr, num_bytes_per_msg, dst_rank, dst_expert_local_idx, lane_id, slot_idx)`（`DeepEP/csrc/kernels/internode_ll.cu:133-153`），本地用 `UNROLLED_WARP_COPY(8, ld_nc_global, st_na_global)`；完成后 `atomic_add_release_global(atomic_finish_counter_per_expert + dst_expert_idx, 1)`。
- **计数协议**：`sm0` 的最后一个 warp 清理 `next_clean`，并给所有 expert finish counter 加 `FINISHED_SUM_TAG=1024`；每个 block 统计自己负责的 3 个 expert 的发送 token 数，加上 `FINISHED_SUM_TAG - sum`；responsible expert 的自旋等待 `ld_acquire_global(atomic_finish_counter_per_expert + responsible_expert_idx) == FINISHED_SUM_TAG * 2`，确认所有 rank 计数完成后用 `nvshmemi_ibgda_rma_p(rdma_recv_count + dst_expert_local_idx*num_ranks + rank, -num_tokens_sent-1, ...)`（本地用 `st_na_release`）发布 `-(count)-1`；随后 `prepare_recvs` 并清零计数器。
- **接收阶段**：responsible group 的 `sub_warp1 lane0` 调 `nvshmemi_ibgda_poll_recv(src_rank, local_expert_idx)` 或自旋 `ld_acquire_global(rdma_recv_count)`，解码 `-val-1`，`atomicAdd(atomic_counter_per_local_expert, ...)` 分配 packed begin，写 `packed_recv_layout_range`（`pack2`）；`bar.sync group+2` 后 10 个 warp 用 `UNROLLED_WARP_COPY(7, ld_nc_global, st_na_global)` 把 token 拷到 `packed_recv_x`，scales 按列主序 stride `num_ranks*max_tokens` 写，`src_info` 写 `ld_nc_global(src_src_idx)`。
- **launcher 约束**（`DeepEP/csrc/kernels/internode_ll.cu:291-332`）：`kNumMaxTopK=9`；`EP_HOST_ASSERT(cell_div(hidden*2/16, 32*29) <= 2)`；`num_experts*sizeof(int)*2 <= NUM_WORKSPACE_BYTES`（32 MiB）；`atomic_counter_per_local_expert = rdma_recv_count + num_ranks*(num_experts/num_ranks)`；`SETUP_LAUNCH_CONFIG(cell_div(num_experts,3), 960, stream)`。

**combine kernel**（`DeepEP/csrc/kernels/internode_ll.cu:334-491`）：
- 同样 3×10 warps、960 threads、grid=`ceil(num_experts/3)`；发送用 BF16，`num_bytes_per_slot=16+kHidden*2`；`sm0` 的 group0/subwarp0 清理 `next_clean` 并给 `atomic_clean_flag` 加 `num_experts`；每个 responsible expert 用 `unpack2(layout, num_tokens_to_send, offset)` 解析 `layout_range`，按 `offset + sub_warp_id` 跨步处理 token；本地直接拷贝，远程用 `nvshmemi_ibgda_put_nbi_warp`；`bar.sync group+1` 后 `sub_warp1 lane0` 等待 `ld_acquire_global(atomic_clean_flag)!=0`，用 `nvshmemi_ibgda_rma_p`/`st_na_release` 发 flag，再递减 clean flag。
- 接收阶段：等待 `nvshmemi_ibgda_poll_recv` 或 `ld_acquire_global(rdma_recv_flag)` 后，**`cg::this_grid().sync()`**（`DeepEP/csrc/kernels/internode_ll.cu:451`）；`EP_DEVICE_ASSERT(num_topk <= 32 and hidden_bf16_int4 <= num_threads)`；`kHidden % (32*kNumElemsPerInt4)==0`；`thread_id < hidden_bf16_int4` 的线程按 `token_idx = sm_id; token_idx < num_combined_tokens; token_idx += num_sms` 跨步遍历 token，读 `topk_idx`/`topk_weights` 的寄存器数组，按有效 topk 项读 `rdma_recv_x + (reg_topk_idx[i]*max_tokens + token_idx)*num_bytes_per_slot`，BF16→FP32 加权累加后再转 BF16 写 `combined_x`。
- **SEND/RECV 两阶段**：`low_latency_dispatch` 返回 `recv_hook` 时，launcher 先以 `LOW_LATENCY_SEND_PHASE` 启动，hook 再以 `LOW_LATENCY_RECV_PHASE` 启动；非 hook 时一次传 `LOW_LATENCY_SEND_PHASE | LOW_LATENCY_RECV_PHASE`；`async` 与 `return_recv_hook` 互斥（`DeepEP/csrc/deep_ep.cpp:1039-1087`）。`LOW_LATENCY_SEND_PHASE=1`、`LOW_LATENCY_RECV_PHASE=2`（`DeepEP/csrc/kernels/configs.cuh:15-16`）。

### 3. 字节与 SMEM/缓冲方程

- **LL 消息尺寸**：`num_scales = hidden / 128`；`dispatch_msg = hidden + num_scales*sizeof(float) + sizeof(int4)`；`combine_msg = sizeof(int4) + hidden*sizeof(nv_bfloat16)`。以 `hidden=7168` 为例：`num_scales=56`、`dispatch_msg=7168+224+16=7408 B`、`combine_msg=16+14336=14352 B`（`DeepEP/csrc/config.hpp:117-152`）。
- **LL 布局**：`dispatch_send = max_tokens*dispatch_msg`；`combine_send = num_experts*max_tokens*combine_msg`；`send_buffer = max(dispatch_send, combine_send)*2`（奇偶 2 份）；`recv_buffer = max(num_experts*max_tokens*dispatch_msg, num_experts*max_tokens*combine_msg)*2`；`signaling = max(num_experts*4 + num_local_experts*4, num_experts*4)*2`；总大小再按 128B 对齐（`DeepEP/csrc/config.hpp:108-175`）。`get_low_latency_rdma_size_hint` 返回按 128B 对齐的总字节。
- **LL 共享内存/寄存器**：dispatch 使用 `__shared__ int shared_num_tokens_sent_per_expert[3]` 等少量共享内存；combine 使用 `__shared__` 计数；主要压力来自每线程寄存器（topk 9 项、FP32 累加 8 个元素）和 960 threads/block。C500 的 1024 threads/block、2048 threads/AP、64 KiB shared/AP 与 131072 寄存器/AP 口径见 [C500 硬件卡](../../../metax/hardware/guides/c500.md)；`StaticActiveWarp = min(floor(2048/mtreg), floor(800/streg))` 可用于估算每 AP 活跃 warp，但 DeepEP 没有针对 C500 调参，不能直接套用。
- **Cooperative grid 驻留约束**：LL dispatch/combine 的 grid 是 `ceil(num_experts/3)`，block 是 960 threads。若 C500 上每 AP 因寄存器/SMEM 只能驻留 1 个 960-thread block，cooperative grid 上限约为 `3 * 104 = 312` experts（104 AP；若寄存器允许 2 block/AP 则上限翻倍，但 `__launch_bounds__(960,1)` 与寄存器占用未在 C500 实测）。超过该专家数时，`cg::this_grid().sync()` 的 cooperative launch 会失败或无法调度；这是从 Hopper 代码直接迁移到 C500 的结构性限制，需要在移植时改为分块/多轮或降低 block 数。

## MACA C500/C600-U 移植缺口清单

> 以下每一项都是 “源码已确认存在、C500/C600-U 未验证” 的缺口；不要只改 Makefile 就认为可跑。

1. **构建与工具链**：`setup.py:8-30` 使用 setuptools CUDA 扩展、`nvcc_dlink`、`-l:libnvshmem.a`、`-lnvshmem_bootstrap_uid.so`；`csrc/CMakeLists.txt:12-27` 固定 CUDA 9.0。MACA 侧需要 `mxcc`/`-x maca`、MACA SDK 头文件与运行时库；当前没有 CMake/Makefile 兼容层。
2. **NVSHMEM 依赖**：`nvshmemx_get_uniqueid`/`nvshmemx_init_attr`、`nvshmem_team_split_strided`、`nvshmem_align/free`、`nvshmem_barrier_all`、`nvshmemx_int8_put_nbi_warp`、`nvshmemx_signal_op`、`nvshmem_uint64_p` 以及 `nvshmemi_*` 私有设备头；`third-party/README.md:65-107` 要求 NVSHMEM v3.1.7 + 自定义 patch。C500 需要改用 MCCL/`mxc` 的 P2P/RDMA 机制，或实现等价的对称内存与信号 API。
3. **IBGDA / mlx5 WQE**：`ibgda_device.cuh:1-423` 是 NVSHMEM 派生代码（NVSHMEM SLA 许可），硬编码 `mlx5_wqe_ctrl_seg`、`mlx5dv.h`、`ibgda_write_rdma_write_inl_wqe`、`ibgda_get_lkey_and_rkey`、`ibgda_post_send`、`nvshmemi_ibgda_poll_recv`、`nvshmemi_ibgda_allocate_recvs`（`kMinIBGDARecvs=32`），并断言 `NVSHMEMI_IBGDA_MIN_QP_DEPTH >= 64`。MACA NIC 的 QP/WQE/CQ 布局不同，不能复用；需重新实现或改用 MCCL 的 transport。
4. **Warp 宽度与 lane 假设**：`utils.cuh:316-379` 的 `warp_reduce_sum` 用 32-lane `__shfl_xor_sync(0xffffffff, ...)`、`half_warp_reduce_max` 用 `__activemask()` + 16 步 XOR、`get_lane_id` 用 PTX `%laneid`、`barrier_device` 断言 `kNumRanks<=32`、`not_finished` 用 `threadIdx.x % 32`；`intranode.cu`/`internode.cu` 以 `threadIdx.x/32` 划分 warp。C500 wave=64 时这些索引、掩码和归约宽度全部需要重写或显式按 32-lane 子段处理。
5. **PTX 内存序与缓存提示**：`utils.cuh:37-80` 直接内联 `fence.acq_rel.sys/gpu/cta`、`st.relaxed.sys.global.s32`、`st.release.sys.global.s32`、`st.release.cta.s32`、`ld.acquire.sys.global.s32/u64`、`ld.acquire.gpu.global.s32`、`atom.add.release.sys/gpu.global.s32`；`LD_NC_FUNC` 使用 `ld.global.nc.L1::no_allocate.L2::256B`，`ST_NA_FUNC` 使用 `st.global.L1::no_allocate`；`bar.sync`、`bar.sync %1, %0`、`trap` 也以 PTX 内联出现。MACA 需要对应的原子/内存栅栏/缓存提示或编译器内建；PTX 不能直接由 `mxcc` 接受。
6. **激进 PTX 的正确性边界**：`README.md:285-290` 明示 `ld.global.nc.L1::no_allocate.L2::256B` 是 out-of-doc PTX，访问 volatile GPU 内存时用 `.nc` 修饰符属于未定义行为，仅在 Hopper 上测试保证正确；其他平台建议 `DISABLE_AGGRESSIVE_PTX_INSTRS=1` 禁用。C500 上即使把指令替换为普通 load，也要重新证明 non-coherent read 与 volatile 语义。
7. **Cooperative launch 与 grid sync**：`launch.cuh:5-60` 的 `SETUP_LAUNCH_CONFIG` 给所有 kernel 加 `cudaLaunchAttributeCooperative=1`，`LAUNCH_KERNEL` 走 `cudaLaunchKernelEx`；LL combine 显式 `cg::this_grid().sync()`（`internode_ll.cu:451`）。C500 需要确认 cooperative launch/`grid.sync` 支持与 grid 驻留上限；`ceil(num_experts/3)` 个 960-thread block 可能超过驻留上限（见上节）。
8. **CUDA Runtime/Host API**：`deep_ep.cpp` 使用 `at::cuda::getStreamFromPool`、`cudaIpcGetMemHandle`、`cudaHostAllocMapped`、`cudaHostGetDevicePointer`、`cudaMalloc`、`cudaMemsetAsync`、`cudaStreamWaitEvent`、`torch::Event`；`deep_ep/utils.py` 的 `EventOverlap` 依赖 torch CUDA stream。MACA 需要 `mcIpcGetMemHandle`/`mcHostAlloc`/`mcStreamWaitEvent`/`macaStream` 或兼容层；注意 `maca-samples` 的 IPC 示例要求 `unifiedAddressing` 与 `mcComputeModeDefault`（见 [maca-samples IPC/graph/mcrtc 卡](../../../runtime/maca/guides/maca-samples-runtime-ipc-graph-mcrtc-and-multigpu-idioms.md)）。
9. **Python 环境变量**：`buffer.py:73-83` 注入 `NVSHMEM_DISABLE_P2P=1`、`NVSHMEM_IB_ENABLE_IBGDA=1`、`NVSHMEM_IBGDA_NIC_HANDLER=gpu`、`NVSHMEM_IBGDA_NUM_RC_PER_PE=num_qps_per_rank`、`NVSHMEM_QP_DEPTH=1024`、`NVSHMEM_CUMEM_GRANULARITY=2^29`，并总是设 `NVSHMEM_IB_ENABLE_RELAXED_ORDERING=0`。这些变量应替换为 MCCL/MACA 的对应开关，且需要重新验证 relaxed ordering 与 P2P 禁用策略。
10. **FP8/BF16 数值语义**：dispatch 使用 CUDA `__NV_SATFINITE` 把 BF16 饱和到 FP8 E4M3，`scale=448/amax`、`scale_inv=amax/448`，`kFP8Margin=1e-4`；combine 用 FP32 累加后转 BF16。C500 上需确认 FP8 E4M3 转换/饱和、舍入模式与 `nv_bfloat16` 的等价实现，以及 per-128 分块是否与目标 kernel 的 scale 布局一致。
11. **对齐与 TMA 断言**：`deep_ep.cpp:1055` 断言 `(num_ranks * num_max_dispatch_tokens_per_rank) % 4 == 0`，注释写 “TMA requires ... multiple of 4”；这是 Hopper TMA 的约束，MACA 上若没有 TMA 可放宽，但接收端 `int4` 向量化与 `__ballot`/`shfl` 对齐仍需保留。
12. **双缓冲与 hook 契约**：`LowLatencyLayout` 固定 2 份 send/recv/signaling；`low_latency_buffer_idx ^= 1` 在每次调用切换；`async` 与 `return_recv_hook` 互斥；hook 模式强制使用当前 compute stream，非 hook 用 comm stream 并做 stream wait。移植到 MACA 后需保持该状态机，否则两个并发低延迟结果会互相覆盖（`deep_ep/buffer.py:452-537` 文档亦明示“不能持有超过 2 个结果”）。
13. **许可隔离**：`README.md:290` 说明除 `ibgda_device.cuh` 与 `third-party/nvshmem.patch` 外为 MIT，这两者受 NVSHMEM SLA 约束；移植时不要把这些 NVSHMEM 派生代码直接复制进 MACA 实现。

## Trick / 陷阱五问速记表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| 低延迟 dispatch 每 token per-128 FP8 E4M3 量化 | 把 RDMA 字节数从 `hidden*2` 降到 `hidden + num_scales*4 + 16`（hidden=7168 时 14352→7408 B，约 1.94×） | 仅 dispatch 量化；combine 仍 BF16；需 1/scale 与 int4 元数据；topk<=9 | 每 128 channel 独立 amax，`scale=448/amax`，`amax>=1e-4`，饱和 E4M3；误差随通道动态范围增大 | 通道内离群值导致小值精度下降；C500 FP8 转换语义未验证 | kernel/数值 |
| 3 warp groups × 10 warps（960 threads）负责 3 个 expert | 一个 block 覆盖 3 个 expert，减少 grid 规模；warp group 内协作 | 29/30 warp 用于发送，1 warp 计数；`grid=ceil(num_experts/3)`；`__launch_bounds__(960,1)` | 不改变数值；只是 token 分配与归约的分组 | 小 `num_experts` 时 grid 很小，SM 利用率低；大 expert 数超过 cooperative 驻留上限 | kernel 几何 |
| `FINISHED_SUM_TAG=1024` 双阶段 finish 计数 | 免全局 barrier，用原子计数确认所有 rank 发送完 | 需要 `atomic_add_release_global`、`ld_acquire_global` 与超时；状态需在 combine 清理 | 只影响同步，不改变 token 值 | 计数器溢出/未清理、跨轮次 workIndex 污染；rank 数多时自旋长 | 同步协议 |
| 双缓冲 + SEND/RECV phase hook | 把发送与接收拆成两段，允许上层 overlap 或按需触发 recv | 只有 2 个 buffer；async 与 hook 互斥；hook 模式强制 compute stream | 不改变数值；但同一 buffer 不能被超过 2 个在途结果复用 | 连续 3 个低延迟结果未消费时覆盖；hook 未调用导致 send 后无人接收 | host/状态机 |
| `cg::this_grid().sync()` 作为 combine 接收屏障 | 免多 block 原子 barrier，保证所有 rank 接收完成 | 必须 cooperative launch；grid 必须全驻留；`__launch_bounds__(960,1)` | 纯同步；不改变归约 | C500 上 expert 数超过驻留 grid 上限；非 cooperative 启动直接 UB/失败 | 同步/launch |
| 正常模式 NVL ring buffer + head/tail 标志 | 把 NVL 变成无锁环形队列，减少全局 barrier | 依赖 32-lane warp、`__syncwarp`、系统级 release/acquire；head/tail 必须按 slot 清理 | 不改变数值；topk 权重以 float 归约 | 环槽回压、timeout 100s（`NUM_TIMEOUT_CYCLES`）；MACA 内存序不同 | 传输协议 |
| 正常模式 RDMA put_nbi + `nvshmemx_signal_op` | 把消息拆成突发写，避免立即等待完成 | 需要 `nvshmem_fence` 与 signal tail；forwarder 做 NVL 二次转发 | 不改变数值；按 RDMA token 对齐 16B | mlx5/IBGDA 专有；C500 无此路径 | 传输协议 |
| 激进 PTX `ld.global.nc.L1::no_allocate.L2::256B` | 减少 L1 污染、提高只读流吞吐 | 访问 volatile 内存时属 out-of-doc UB；非 Hopper 未保证正确 | 读语义变成 non-coherent；可能读到旧值 | 其他架构可能错误；需 `DISABLE_AGGRESSIVE_PTX_INSTRS=1` | 访存指令 |

## 源码证据（固定 HEAD）

固定源码：`DeepEP@3885404ffb31a3d9cbd238aa1a366408881bb069`。全仓 `__MACA__`/`xcore`/`mxc_`/`metax`/`maca` 守卫命中数为 0（源码树检索结论）。

| 文件 | 行段 | 说明 |
|---|---|---|
| `DeepEP/setup.py:8-30` | 8-30 | NVSHMEM 检查、`TORCH_CUDA_ARCH_LIST='9.0'`、PTX 开关、链接参数 |
| `DeepEP/README.md:41-56` | 41-56 | Hopper、CUDA/NVSHMEM 依赖 |
| `DeepEP/README.md:285-290` | 285-290 | out-of-doc PTX 警告与许可例外 |
| `DeepEP/csrc/CMakeLists.txt:12-27` | 12-27 | CUDA 9.0、`find_package(NVSHMEM REQUIRED)` |
| `DeepEP/third-party/README.md:65-107` | 65-107 | NVSHMEM v3.1.7 patch、IBGDA/GDRCopy 构建参数 |
| `DeepEP/csrc/kernels/configs.cuh:3-50` | 3-50 | `NUM_MAX_NVL_PEERS=8`、`NUM_MAX_RDMA_PEERS=20`、`NUM_MAX_FIFO_SLOTS=32768`、32 MiB workspace、`FINISHED_SUM_TAG=1024`、`NUM_TIMEOUT_CYCLES`、phase 常量 |
| `DeepEP/csrc/kernels/launch.cuh:5-60` | 5-60 | cooperative launch 配置、rank/hidden/dtype 分派分支 |
| `DeepEP/csrc/kernels/utils.cuh:37-80` | 37-80 | PTX fence/st.release/ld.acquire/atom |
| `DeepEP/csrc/kernels/utils.cuh:316-379` | 316-379 | 32-lane warp_reduce、half_warp_reduce_max、laneid、timeout、barrier_device |
| `DeepEP/csrc/kernels/runtime.cu:36-115` | 36-115 | uniqueid、`nvshmemx_init_attr`、`nvshmem_team_split_strided`、IBGDA init、alloc/free/barrier/finalize |
| `DeepEP/csrc/kernels/ibgda_device.cuh:1-423` | 1-423 | NVSHMEM 派生 IBGDA、mlx5 WQE、QP/CQ、`put_nbi_warp`、`rma_p`、`poll_recv` |
| `DeepEP/csrc/kernels/intranode.cu:11-113` | 11-113 | `notify_dispatch` 计数与前缀 |
| `DeepEP/csrc/kernels/intranode.cu:177-421` | 177-421 | intranode dispatch 的 ring buffer 与 send/recv |
| `DeepEP/csrc/kernels/intranode.cu:516-769` | 516-769 | intranode combine 的 768 threads、named barrier、topk 归约 |
| `DeepEP/csrc/kernels/internode.cu:13-136` | 13-136 | dispatch layout 计算 |
| `DeepEP/csrc/kernels/internode.cu:138-197` | 138-197 | SourceMeta、token 字节数、rank 映射、barrier 选择 |
| `DeepEP/csrc/kernels/internode.cu:199-402` | 199-402 | internode notify/prefix |
| `DeepEP/csrc/kernels/internode.cu:454-1030` | 454-1030 | internode normal dispatch（sender/forwarder/receiver） |
| `DeepEP/csrc/kernels/internode.cu:1272-1678` | 1272-1678 | internode normal combine |
| `DeepEP/csrc/kernels/internode_ll.cu:10-37` | 10-37 | clean buffer 与 launch_bounds |
| `DeepEP/csrc/kernels/internode_ll.cu:39-289` | 39-289 | LL dispatch（FP8、slot、finish 计数、recv） |
| `DeepEP/csrc/kernels/internode_ll.cu:291-332` | 291-332 | LL dispatch launcher 约束与 launch |
| `DeepEP/csrc/kernels/internode_ll.cu:334-491` | 334-491 | LL combine（clean flag、BF16 写入、grid sync、加权归约） |
| `DeepEP/csrc/kernels/internode_ll.cu:493-529` | 493-529 | LL combine launcher |
| `DeepEP/csrc/deep_ep.cpp:16-80` | 16-80 | Buffer 构造、rank 映射、IPC/workspace/计数 |
| `DeepEP/csrc/deep_ep.cpp:1014-1091` | 1014-1091 | `low_latency_dispatch` 断言、layout、双缓冲、hook |
| `DeepEP/csrc/deep_ep.cpp:1093-1169` | 1093-1169 | `low_latency_combine` 断言与返回 |
| `DeepEP/csrc/deep_ep.cpp:1173-1208` | 1173-1208 | pybind Config 默认值与 Buffer 方法 |
| `DeepEP/csrc/config.hpp:18-175` | 18-175 | Config 断言、NVL/RDMA size hint、LowLatencyLayout |
| `DeepEP/deep_ep/buffer.py:153-207` | 153-207 | dispatch/combine 推荐 Config |
| `DeepEP/deep_ep/buffer.py:452-537` | 452-537 | LL dispatch/combine Python 文档与返回契约 |

## 未决问题与验证边界

1. **未编译、未上机**：本卡没有在 MACA 工具链上编译 DeepEP，也没有在 C500/C600-U 上运行任何 kernel。所谓 “0 个 __MACA__/xcore/mxc_ 命中” 是对固定快照的源码检查结论，不等于 “已证明不可移植”；它证明的是当前源码没有 MACA 分支，需要重写/替换上述依赖。
2. **C500 warp=64 与 32-lane 假设**：需要在 MACA 上确认 `__shfl_xor_sync(0xffffffff,...)`、`__activemask()`、`%laneid`、`threadIdx.x%32` 在 wave=64 下的实际行为；若编译器按 32-lane 解释 `0xffffffff` 还是按 64-lane，结果不同。
3. **Cooperative grid 上限**：`ceil(num_experts/3)` 个 960-thread block 的 cooperative launch 在 C500 104 AP 上能支持多大 `num_experts`，取决于每 block 的寄存器与 SMEM 占用；需用 `mx-sys`/profiler 或最小 cooperative launch 测试确认。
4. **NVSHMEM/IBGDA 替代**：MACA 侧没有 NVSHMEM v3.1.7 + mlx5 WQE 的直接替代；若改用 MCCL/`mxc`，需要重做对称缓冲、QP/CQ、signal/put_nbi、barrier 与 timeout 语义。不能仅把 `nvshmem_*` 宏映射到 `mccl*` 就认为等价。
5. **FP8/BF16 数值**：C500 上 `__NV_SATFINITE` 的饱和行为、`nv_bfloat16` 与 FP8 E4M3 的舍入/NaN/Inf 处理、per-128 scale 的 amax 归约是否与 Hopper 一致，均未验证。
6. **正常模式性能**：正常模式的大块元数据（`topk_idx` int64、`topk_weights` float、`scales` float、`SourceMeta` 8B、`int4`）在 C500 RDMA/NVL 上的实际带宽、ring slot 回压与 timeout 行为未测；`NUM_TIMEOUT_CYCLES=200000000000ull` 按 100s 估算在 C500 时钟下是否成立也需核对。
7. **低延迟边界**：`num_experts` 很大时的 workspace 32 MiB 约束、`kNumMaxTopK=9`、`hidden` 只支持 2560/5120/7168（`SWITCH_HIDDEN`）是否覆盖目标模型、`tokens` 必须为 4 的倍数等，都是移植前需要逐项确认的硬约束。
8. **许可**：`ibgda_device.cuh` 与 `third-party/nvshmem.patch` 受 NVSHMEM SLA 约束；若要在 MetaX 仓库内复用其代码片段，需先完成许可评估。
