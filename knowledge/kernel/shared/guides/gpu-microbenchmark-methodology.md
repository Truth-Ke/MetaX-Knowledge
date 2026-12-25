---
type: Guide
title: GPU 微基准方法学：延迟/带宽/吞吐/launch 的测量协议、统计与常见陷阱
description: 从源仓 microbenchmark 16 个程序与 roofline 示例抽象出的通用微基准方法学：指针追逐延迟测量、ILP/线程/在途字节与数组大小×stride 扫描、Little's Law 拐点、clock64 与 event 计时边界、warmup/重复统计、DCE sink 反例（7 处恒假 guard）、单位与流量口径（MiB/ms、GiB/s、单向拷贝）、峰值带宽/FLOP 换算与设备属性实探；用源套件的成功与失败写法作例证，不夹带 C500 实测数值或目标平台结论。
tags:
- task.validation
- task.optimization
- task.lookup
- topic.performance
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: src-meth-l2
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/cache/l2_lat_roofline/l2_lat_roofline.cu#L87-L169
  role: implementation
- key: src-meth-l2arr
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/cache/l2_lat_roofline/l2_lat_roofline.cu#L21-L33
  role: implementation
- key: src-meth-gls
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency_sweep/global_latency_sweep.cu#L52-L141
  role: implementation
- key: src-meth-gls-init
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency_sweep/global_latency_sweep.cu#L39-L49
  role: implementation
- key: src-meth-gs1
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_strided_1sm/global_strided_1sm.cu#L20-L42
  role: implementation
- key: src-meth-dram
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/dram_bandwidth/dram_bandwidth.cu#L15-L77
  role: implementation
- key: src-meth-float
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/float_maxflops/maxflops.h#L8-L71
  role: implementation
- key: src-meth-sched
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/scheduler/scheduler.cu#L17-L104
  role: implementation
- key: src-meth-wflops
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/wmma_flops/wmma_flops.cu#L18-L108
  role: implementation
- key: src-meth-wmma-max
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/wmma/wmma_maxflops.cu#L76-L160
  role: implementation
- key: src-meth-shared
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/shared/shared_latency/shared_latency.cu#L29-L98
  role: implementation
- key: src-meth-launch
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/system/kernel_launch/kernel_launch.cu#L14-L93
  role: implementation
- key: src-meth-gl
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency/global_latency.cu#L61-L72
  role: implementation
- key: src-meth-d2d
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/d2d_memcpy/d2d_memcpy.cu#L118-L126
  role: implementation
- key: src-meth-roof-float
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/2.reduction/roofline/float_maxflops/float_maxflops.h#L19-L22
  role: implementation
- key: src-meth-roof-readme
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/2.reduction/roofline/README.md#L19-L35
  role: reference
- key: src-meth-sgemm
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/4.sgemm_tt/test_sgemm.cpp#L13-L16
  role: reference
- key: src-meth-devq
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/common/include/cudaDeviceQuery.h#L10-L17
  role: header
- key: src-meth-devq-freq
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/common/include/cudaDeviceQuery.h#L78-L83
  role: header
- key: src-meth-l2devq
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/cache/l2_lat_roofline/deviceQuery.h#L8-L8
  role: header
- key: src-meth-arch-little
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L157-L165
  role: reference
- key: src-meth-summary
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L7-L32
  role: reference
- key: src-meth-precision
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/guide/precision-guard.md#L62-L69
  role: reference
- key: src-meth-wlat
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/wmma_latency/wmma_latency.cu#L44-L48
  role: implementation
- key: src-meth-gsf
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_strided_full/global_strided_full.cu#L23-L27
  role: implementation
- key: src-meth-gs1-bw
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_strided_1sm/global_strided_1sm.cu#L118-L124
  role: implementation
- key: src-meth-gsf-bw
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_strided_full/global_strided_full.cu#L67-L90
  role: implementation
- key: src-meth-roof-readme-note
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/2.reduction/roofline/README.md#L44-L46
  role: reference
- key: src-meth-gs1-decl
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_strided_1sm/global_strided_1sm.cu#L13-L17
  role: implementation
- key: src-meth-gs1-stride
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_strided_1sm/global_strided_1sm.cu#L104-L109
  role: implementation
aliases:
- GPU microbenchmark methodology
- 微基准方法学
- pointer chasing latency
- roofline microbenchmark
- DCE sink
- bandwidth unit conversion
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: method-latency-pointer-chase
  kind: code
  section: 核心测量协议
  scope:
    platforms:
    - unknown
  evidence:
  - src-meth-l2
  - src-meth-gls
  - src-meth-shared
  - src-meth-roof-readme
  - src-meth-gls-init
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/cache/l2_lat_roofline/l2_lat_roofline.cu#L87-L169
  note: 延迟测法用单依赖链 pointer-chasing：数组元素存下一跳地址、尾部回绕（l2_lat_roofline.cu:135-143 在 host 初始化指针数组再拷贝，避免初始化 kernel 干扰计数器；global_latency_sweep.cu:39-49 用 initArray kernel 写入 (i+step)%array_len；shared_latency.cu:39-44 在 shared 内回绕）。计时区间包含 1 次初读 + (IterCount-1) 次循环读（l2 IterCount=32，loop 为 31 次），延迟需除以实际 chase 次数而不是循环次数；global_latency_sweep 每 config 跑 8 次 event 并输出均值与相对标准差。chase 数组中每线程独立起链，避免共享地址广播干扰延迟。反例：若把初始化/拷贝时间也算入或循环次数与除数不一致，延迟系统性偏高/偏低。
- id: method-sweep-and-little
  kind: code
  section: 核心测量协议
  scope:
    platforms:
    - unknown
  evidence:
  - src-meth-l2arr
  - src-meth-gls
  - src-meth-gs1
  - src-meth-shared
  - src-meth-arch-little
  - src-meth-gs1-stride
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency_sweep/global_latency_sweep.cu#L52-L141
  note: 并发/ILP/尺寸扫描用于找延迟受限到带宽受限的拐点：l2 扫 WarpsStart=4..65536 的 2 倍模板（实例化 4,8,...,32768）与 outstanding_bytes=NumWarps*32*8，MaxWarpPerBlock=32，NumWarps>32 时 grid=NumWarps/32、block=(32,32)；共享内存版扫 warps 1/2/4/8（不含 16）、InstPerThread 1/2/4/8/16/32、stride 仅 1（kMaxStride=2），shared 32 KiB，kIter=1024；全局版扫 warps 1/2/4（<8）、stride 1/2/4（<8）、array_len 4096..16777216 项（×8 步进，<32M）、InstPerThread 16/32、8 次重复；1sm 版扫 stride 1..32。Little's Law L=λ×W：足够在途请求才触及带宽上限，带宽固定时增加并发可能提高延迟；同时报告延迟与带宽，别只报单点。l2 的 ArraySizeMax=32*1024*1024/8 个 uint64（32 MiB）且注释按 40MB L2 假设，数组大于 L2 时得到的是 DRAM/L2 混合而非纯 L2 延迟，必须先按目标 L2 容量选数组。
- id: method-timing-and-stats
  kind: code
  section: 计时与统计
  scope:
    platforms:
    - unknown
  evidence:
  - src-meth-l2
  - src-meth-gls
  - src-meth-sched
  - src-meth-wflops
  - src-meth-shared
  - src-meth-launch
  - src-meth-sgemm
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/system/kernel_launch/kernel_launch.cu#L14-L93
  note: 区分 kernel 内 `clock64()`/`clock` 周期与 host `cudaEvent` 墙钟：l2 用 kernel 内 clock 取每 warp 最大 stop-start 再除以 chase 次数，同时用 event 测总时长；scheduler 先 1 次预热再计时 1 次，clock64 记录每 wave 并输出 max 与 std；wmma_flops 预热 1 次 + 计时 1 次，取 duration max；global_latency_sweep 对每 config 做 8 次 event 重复，计算均值、总体方差（除以 N）与相对标准差 var/avg^2*100（不是标准差的百分比）。launch 用空 nullKernel 与含可变工作量的 workKernel（nanosleep 循环），预热 10 次后重复 10 次，`overhead=kernelTime-workUnits/1000` ms；需注意该扣减假设每个 workUnit 恰好 1us、stream 未销毁、PTX 指令在目标平台的支持。SGEMM 测试示例 `kNRepeats=5`、范围 1024..4096 步进 256 说明扫描协议要写明重复次数、shape 步进与参考实现对比。建议：固定输入/seed/编译 flags/设备与时钟状态；至少 warmup + 多轮重复；报 mean/median/min/stddev；event 计时包含 launch，clock 周期需乘实测频率；不要把 min 当稳态或忽略离群值。
- id: method-dce-and-validation
  kind: code
  section: 防 DCE 与结果校验
  scope:
    platforms:
    - unknown
  evidence:
  - src-meth-gl
  - src-meth-dram
  - src-meth-float
  - src-meth-roof-float
  - src-meth-sched
  - src-meth-wflops
  - src-meth-gs1
  - src-meth-precision
  - src-meth-wlat
  - src-meth-gsf
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/float_maxflops/maxflops.h#L8-L71
  note: 防 DCE 的 sink 必须让所有被测 load/MMA 结果以数据相关方式影响最终可观察输出，且输出缓冲尺寸覆盖全部写索引。源仓反例：global_latency.cu:68、global_latency_sweep.cu:76、global_strided_1sm.cu:33、global_strided_full.cu:25、scheduler.cu:46、wmma_flops.cu:48、wmma_latency.cu:46 共 7 处 guard 在当前 launch 配置下恒假（如 tid > blockDim.x 而 tid<blockDim.x），编译器可整段删除循环；dram_bandwidth.cu:30 的 guard 依赖数据但 L56 sink 只分配 kWarpSize*sizeof(DataType) 而 L32 写全数组偏移，数据非零时会越界；roofline/float_maxflops.h:22 的 TODO 明确写道去掉 `res[tid]=temp` 后编译器会优化掉前面代码。正例应把每个线程的结果归约到有界的单输出或按索引等长缓冲，并在输入域上确认 guard 可能触发（全 0 数据可能让数据相关 guard 永不写）。校验应与 scalar/参考实现对比并覆盖对齐/非对齐/边界/special values（NaN/Inf/极值），比较误差分布而非只看最大误差（precision-guard.md:62-69）。
- id: method-units-and-peaks
  kind: code
  section: 单位、流量与峰值换算
  scope:
    platforms:
    - unknown
  evidence:
  - src-meth-dram
  - src-meth-d2d
  - src-meth-gs1
  - src-meth-l2
  - src-meth-shared
  - src-meth-float
  - src-meth-wflops
  - src-meth-wmma-max
  - src-meth-gs1-bw
  - src-meth-gsf-bw
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/dram_bandwidth/dram_bandwidth.cu#L15-L77
  note: 单位必须显式：十进制 GB/s = bytes/(ms*1e6)；MiB/ms × 1.048576 = GB/s；除以 1024^3 得到 GiB/s，不能标 GB/s。反例：dram_bandwidth.cu:49/70、d2d_memcpy.cu:125、global_strided_1sm.cu:123、global_strided_full.cu:69/87 用 MiB/ms 标 GB/s；global_latency_sweep.cu:135 用 GiB/s 标 GB/sec；l2_lat_roofline.cu:164 的 bytes/(ms*1e6) 是正确十进制形式；shared_latency.cu:97 用 bytes/clock 得 B/cycle。流量口径要写清读/写/双向：d2d_memcpy 只按单向 size_data 计，而拷贝实际同时包含读与写；stride 访问要说明按有效字节还是实际传输字节。峰值换算：`max_bw=2*MemFrequency/1000*MemBitWidth/8` 在 MemFrequency 以 MHz 输入时得到 GB/s（假定 DDR×2），必须与同一单位的实测带宽比较；FLOP 峰值由 FLOP/clk/SM × NumSM × CoreFrequency(MHz) / 1e6 得 TFLOPS（maxflops.h:64-69）。WMMA 每次 16×16×16 的 FLOP=2*M*N*K，统计应乘实际执行 warp/wave 数（wmma_flops.cu:97 乘 num_warps，wmma_maxflops.cu:147 漏乘），并说明累加精度（wmma_maxflops 用 half 累加会改变可达吞吐与数值）。
- id: method-device-properties
  kind: code
  section: 设备属性与硬编码反例
  scope:
    platforms:
    - unknown
  evidence:
  - src-meth-devq
  - src-meth-devq-freq
  - src-meth-l2devq
  - src-meth-gs1
  - src-meth-summary
  - src-meth-gs1-decl
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/common/include/cudaDeviceQuery.h#L78-L83
  note: 设备属性（warpSize、multiProcessorCount、maxThreadsPerMultiProcessor、maxThreadsPerBlock、sharedMemPerMultiprocessor/PerBlock、regsPerMultiprocessor、l2CacheSize、memoryClockRate、memoryBusWidth）应从运行时查询读取并随结果记录；`_METAX` 分支在 cudaDeviceQuery.h:78-83 把 CoreFrequency 硬编码为 1125 MHz（注释称来自 mx-smi --show-dpm all，并写 C500 1125/C550 1500），l2 局部 deviceQuery.h:8 又硬编码 1410 MHz，两者不一致且都不是探测值。硬编码 32 线程/固定 warp 数会与目标 warpSize 不符（l2 固定 ThreadsPerWarp=32）；block 线程数固定可按 32×kWarpSize 等组合超过源仓 SUMMARY 记的 Max Threads/Block=1024（如 global_strided_1sm 的 kWarpPerBlock=32）。建议以查询属性驱动 block/数组/并发选择，并把完整设备与版本输出落盘。
- id: method-pitfalls
  kind: doc
  section: 常见陷阱与反例
  scope:
    platforms:
    - unknown
  evidence:
  - src-meth-roof-readme
  - src-meth-roof-float
  - src-meth-gls
  - src-meth-l2arr
  - src-meth-d2d
  - src-meth-sgemm
  - src-meth-roof-readme-note
  locator: metax_kernelopt_wiki/wiki/code/2.reduction/roofline/README.md#L19-L35
  note: 源仓 README 的示例输出（108 个计算单元、block 512、32/64/128-bit 带宽约 1326/1454/1574 GB/s、123.45 flop/clk/SM、18.799 TFLOPS）是另一平台的记录，不是目标平台值；README.md:46 也提醒 roofline.py 数据来自该平台、课堂需要替换。陷阱：把示例输出当目标平台基准；把 32 MiB 数组称为 L2 延迟（实际大于某些平台的 L2）；用单向拷贝字节算双向带宽；在未初始化/未校验输入上测吞吐（float_maxflops 无 warmup、wmma 输入未初始化）；只跑一次/只看均值不看方差；忽略编译 flags 实际上未生效（如 Makefile 变量拼写错误）；未区分 event 墙钟与 kernel 周期。
- id: method-boundaries
  kind: doc
  section: 证据与验证边界
  scope:
    platforms:
    - unknown
  evidence:
  - src-meth-l2
  - src-meth-gls
  - src-meth-shared
  - src-meth-sgemm
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency_sweep/global_latency_sweep.cu#L52-L141
  note: 本卡是从源仓微基准与 roofline 代码抽象出的通用方法学，不提供目标平台数值，也不声明 C500/C550 实测；例证程序为 CUDA 风格且存在多处编译缺陷、恒假 sink、单位误标与缺失输出产物（逐项见 C500 微基准套件卡），本卡未编译或运行。方法本身是测量协议与反例总结，不是性能结论；具体平台的硬件口径和数值请查对应平台卡与观测卡。
---
# GPU 微基准方法学：延迟/带宽/吞吐/launch 的测量协议、统计与常见陷阱

**直接结论**：微基准必须以数据相关 sink、正确单位与设备实探为前提，再用 warmup 与重复统计判断延迟/带宽/吞吐；恒假 guard 或示例平台输出不能作为结论。

本卡从本地只读工作区 `metax_agent4kernel_all-master` 的微基准源码与 roofline 示例中抽象出**与具体芯片无关**的测量方法学。例证来自这些程序的正确与错误写法，但本卡**不携带任何目标平台的实测数值或支持结论**；C500 专用程序清单/缺陷逐项见 [c500-microbenchmark-suite](c500-microbenchmark-suite.md)。来源文件哈希与行号见 `sources/evidence/agent4kernel-hw/manifest.tsv`。

## 核心测量协议

### 1. 延迟：单依赖链 pointer-chasing

- **做法**：分配指针数组，每个元素存下一跳地址（末尾回绕），线程/波从不同起点沿链追逐；计时区间只覆盖追逐循环。源例：`l2_lat_roofline.cu:135-143` 在 host 侧建指针数组再拷入，避免初始化 kernel 打乱计数器；`global_latency_sweep.cu:39-49` 用独立 `initArray` kernel 写入 `(i+step) % array_len`；`shared_latency.cu:39-44` 在 shared 内回绕初始化。
- **除数核对**：`l2_lat_roofline.cu` 的 `IterCount=32` 包含 1 次初始读取 + 31 次循环读取，共 32 次依赖加载；延迟 = 周期差 / 实际 chase 次数。若直接除以循环次数（31）会偏高约 3%。
- **避免并行干扰**：每个线程/波使用独立链段；否则多次访问同一地址会命中广播/同一行，测到的不是单次加载延迟。

### 2. 并发、数组与 stride 扫描：找拐点

- **在途字节/ILP 扫描**：`l2_lat_roofline.cu:21-26` 扫 WarpsStart=4 到 WarpsEnd=65536 的 2 倍档（实际例化 4,8,16,...,32768），`ThreadsPerWarp=32`、`MaxWarpPerBlock=32`；每档输出 `outstanding_bytes = NumWarps*ThreadsPerWarp*8`、延迟与带宽。`shared_latency.cu` 扫 warps 1/2/4/8（kMaxWarpsNum=16 开区间）、`InstPerThread` 1/2/4/8/16/32、stride 只有 1（kMaxStride=2 开区间），shared 区 32 KiB。`global_latency_sweep.cu:89-141` 扫 `InstPerThread` 16/32、warps 1/2/4、stride 1/2/4、`array_len` 4096 到 16,777,216 元素（×8 步进直到 <32M，分配上限 256 MiB），每点 8 次重复。`global_strided_1sm.cu:107` 扫 stride 1..32。
- **Little's Law**：`c500-architecture.md:157-165` 给出 `L = λ × W`（在途任务数 = 到达率 × 等待时间）；并发不足时延迟主导，增加在途请求可提高带宽；带宽饱和后继续加并发只会增加排队延迟。因此延迟/带宽图应同时扫并发与数组大小，找到从“延迟受限斜线”转入“带宽平台”的拐点，而不是单点断言峰值。
- **数组大小决定命中层级**：要测 L1/L2/DRAM 延迟，数组工作集必须分别远小于 / 适配 / 远大于对应缓存容量。`l2_lat_roofline.cu:31-33` 的数组为 `32*1024*1024/8` 个 uint64 = 32 MiB，注释却按 40MB L2 假设“ArraySizeMax < L2_SIZE”；若目标 L2 小于 32 MiB，这组数据会落到 DRAM/L2 混合，不能标为 L2 延迟。选数组前先实探 `l2CacheSize`（见下）。
- **stride 与合并**：stride=1 时相邻线程访问相邻元素，可观察合并效率；stride>1 时访问跨度变大，要明确带宽分母按“有效字节”还是“实际触及的 cacheline/事务字节”。源仓 `global_strided_1sm/full` 的 footprint 未乘 stride，且 stride 越界风险需按数组分配覆盖最大 `(kIter-1)*blockDim*gridDim*stride` 检查。

## 计时与统计

- **两类计时器**：
  - `clock64()`/`clock`（kernel 内）：得到周期数，不受 launch/队列延迟影响，但需知道实际核心频率；按 warp/wave 记录后常取最大或均值。源例：`scheduler.cu:30-52` 记录每 wave 的 `stop-start`，host 取最大与 std；`wmma_flops.cu:35-53` 在 block 内记录每 wave 时长；`l2_lat_roofline.cu:98-113` 在每个线程内读 clock；`shared_latency.cu:48-67` 在 shared chase 前后读时钟。
  - `cudaEvent`（host 墙钟）：包含 launch 与队列开销，适合端到端/多轮平均，不适合直接除以迭代次数当单条指令延迟。`kernel_launch.cu:33-57` 先用空 nullKernel 测 launch 基线，再用 `workKernel`（含 `nanosleep.u32 1000`，意图每次 1us）测不同 block 数的总时延，`overhead = kernelTime - workUnits/1000`（ms）。注意 stream 未销毁、event 需同步、nanosleep 指令在目标平台可能不被支持或语义不同。
- **预热与重复**：`scheduler.cu:58-80` 先跑 1 次预热再计时；`wmma_flops.cu:68-90` 先预热 1 次再计时；`global_latency_sweep.cu:102-132` 每点做 8 次 event 重复并输出均值与**相对标准差**（`var/avg/avg*100`，其中 var 为总体方差）；`kernel_launch.cu` 预热 10 次、重复 10 次。建议：丢弃 warmup（驱动/时钟爬升、JIT/缓存预热），固定重复次数与统计窗口，报告均值、中位数、最小值与标准差/相对标准差；对时钟漂移与共享主机负载单列。
- **扫描协议**：`test_sgemm.cpp:13-16` 的 SGEMM 示例用 `kNRepeats=5`、扫描范围 1024..4096、步进 256，并对照参考实现；说明基准结果应同时记录 shape、重复次数、步进、参考实现与容差。

## 防 DCE 与结果校验

- **sink 必须数据相关且可写**：优化器会删除对最终内存无贡献的 load/MMA。正确做法是把每个线程的结果归约进一个大小匹配的输出（或按线程/索引定长的 sink），且让写回条件在合法输入下真的可能成立；写回后如需要再拉回 host 做校验。
- **源仓 7 处恒假 guard（反例）**：`global_latency.cu:68`（`tid > kThreadsPerWarp*blockDim.x`）、`global_latency_sweep.cu:76`（同）、`global_strided_1sm.cu:33`（`tid > blockDim.x*gridDim.x`）、`global_strided_full.cu:25`（`tid > kWarpSize*kWarpPerBlock`）、`scheduler.cu:46`（`tid > blockDim.x`）、`wmma_flops.cu:48`（`gid > blockDim.x`）、`wmma_latency.cu:46`（`gid > blockDim.x`）。在这些 launch 配置下条件恒假，store 永不执行，循环结果可被消除；测出来的可能是空循环/调度开销。
- **数据相关 guard 的坑**：`dram_bandwidth.cu:30` 检查 `*reinterpret_cast<uint32_t*>(&temp[i]) > blockDim.x*gridDim.x`，看起来数据相关，但输入被 `cudaMemset(..., 0, ...)` 清零时条件永假；若输入非零，`:32` 的 `sink_g[(iter+i)*blockDim.x*gridDim.x+tid]` 又超过 `:56` 仅 `kWarpSize*sizeof(DataType)` 的分配，会越界。`roofline/float_maxflops.h:22` 的 TODO 直接写明去掉 `res[tid] = temp` 会让编译器优化掉前面的计算。
- **输入与校验**：固定 seed/输入分布，覆盖全 0、正负混合、极值、重复值、NaN/Inf 与 tail shape；与 scalar/已知正确版本对比，比较误差分布而非只看最大误差（`precision-guard.md:62-69` 的 6 步检查）。测量前确认编译 flags 真正生效（源仓多处 Makefile 变量拼写错误 `NVCC_FLGAS` 未被引用，如 [c500-microbenchmark-suite](c500-microbenchmark-suite.md) 所列）。

## 单位、流量与峰值换算

| 口径 | 正确换算 | 源仓反例/正例 |
|---|---|---|
| 十进制 GB/s | `bytes / (ms * 1e6)` | 正例：`l2_lat_roofline.cu:164`；反例：`dram_bandwidth.cu:49,70`、`d2d_memcpy.cu:125`、`global_strided_1sm.cu:123`、`global_strided_full.cu:69,87` 用 MiB/ms 标 GB/s（真实值需 ×1.048576，标称偏低约 4.7%） |
| GiB/s 与 GB/s | 分母 `1024^3` 得 GiB/s，`1e9` 得 GB/s | 反例：`global_latency_sweep.cu:135` 除以 1024^3 却标 `Bandwidth(GB/sec)` |
| 拷贝流量 | 明确单向下行还是读+写双向；d2d 通常应计 2× | 反例：`d2d_memcpy.cu:125` 只按单向 `size_data` 计 |
| B/cycle | `bytes / cycles` | 正例：`shared_latency.cu:97` 用 bytes/`duration[0]` 得 B/cycle（标签一致） |
| 峰值带宽 | `2 * MemFrequency(MHz) / 1000 * MemBusWidth(bit) / 8` → GB/s（假定 DDR×2） | `dram_bandwidth.cu:71` 公式本身按 MHz 输入正确，但 `bw_sec` 是 MiB/ms，`:72` percent 未输出且单位不一致 |
| 算力 | `FLOP/clk/SM × NumSM × CoreFrequency(MHz) / 1e6` → TFLOPS | `float_maxflops/maxflops.h:64-69`；注意其 block 数=1 且无 warmup、循环不变乘可能被折叠 |
| WMMA 工作量 | 每次 16×16×16 的 `2*M*N*K` 要乘实际 warp/wave 数 | `wmma_flops.cu:97` 乘 `num_warps`；`wmma_maxflops.cu:147` 漏乘，且 `:84` 用 half 累加器 |

> 单位换算示例：若某次测得 `footprint=216 MiB`、`time=0.200 ms`，源写法得到 `1080 MiB/ms`；正确十进制带宽是 `1080 × 1.048576 ≈ 1132.5 GB/s`，而不是 1080 GB/s。若还要计双向拷贝则再乘 2。以上示例仅说明算术，不是任何平台的测量值。

## 设备属性与硬编码反例

- **实探优先**：通过 `cudaGetDeviceProperties` 读取 `warpSize`、`multiProcessorCount`、`maxThreadsPerMultiProcessor`、`maxThreadsPerBlock`、`sharedMemPerMultiprocessor`、`sharedMemPerBlock`、`regsPerMultiprocessor`、`l2CacheSize`、`memoryClockRate`、`memoryBusWidth` 等；同时记录 `mx-smi`/编译器/驱动/框架版本，使频率与容量可复核。
- **反例 1（频率硬编码）**：`cudaDeviceQuery.h:78-83` 在 `_METAX` 分支把 `CoreFrequency` 写死为 1125 MHz（注释称来自 `mx-smi --show-dpm all` 的 xcore 最大值行，并写 C500 1125 MHz、C550 1500 MHz），另一目标分支才读 `deviceProp.clockRate`；`l2_lat_roofline/deviceQuery.h:8` 又写 `CLK_FREQUENCY 1410`。同一套件内三个频率口径并存，周期↔秒换算会差 20%+。
- **反例 2（线程宽度硬编码）**：`l2_lat_roofline.cu:25` 固定 `ThreadsPerWarp=32`；`global_strided_1sm.cu:16,83` 用 `kWarpPerBlock=32 × kWarpSize`，在 warpSize=64 的 METAX 分支达到 2048 threads/block，超过源仓 `SUMMARY.md:14` 的 Max Threads/Block=1024。应按查询到的 warpSize/maxThreadsPerBlock 选择 block，或显式 `assert`。
- **反例 3（容量假设）**：`l2_lat_roofline.cu:31-33` 按 40MB L2 注释与 32 MiB 数组，未按目标实际 `l2CacheSize` 选择工作集；`build.sh`/`plot.py` 还沿用旧文件名和硬编码 1400、x/600 的参考线。参考线与峰值应来自实测/实探，不应写死在绘图脚本。

## 常见陷阱与反例

- **别搬示例平台的输出**：`roofline/README.md:19-35` 记录另一平台（108 个计算单元、block 512）的输出约 1326/1454/1574 GB/s 与 123.45 flop/clk/SM、18.799 TFLOPS，并提醒 `roofline.py` 数据需按课堂平台替换。这些只是示例格式/期望量级，不能写成目标平台事实。
- **别把估计当测量**：单次 event、无预热、无重复/方差、未确认 flags 生效、数组大小与缓存不匹配、sink 被 DCE、单位标错，任何一项都会让结果失真。
- **别把单向当双向**：拷贝类带宽的“单向下行/上行”与“读写合计”是两个口径；d2d 只计单向会低估约 2×。
- **别把峰值当可达**：公式推导的峰值（带宽/FLOPs）是上限假设，不是 kernel 可达值；实测需同 shape、同 flags、同输入分布做 A/B（见 `test_sgemm` 的重复与参考对比思路）。
- **别忽略校验**：测量必须在正确性通过后进行；共享内存/异步/低精度路径的误差与边界 shape 需按精度防护清单验证。

## 证据与验证边界

- 本卡依据 `metax_agent4kernel_all-master` 的微基准与 roofline 源文件（`sources/evidence/agent4kernel-hw/manifest.tsv`）；未复制原文源码或大表，未造 commit，未运行任何编译或测量。
- 卡片定位为**通用方法学**，scope 为 `unknown`，不提供 C500/C550/C600-U 的实测或平台结论；具体程序缺陷、行号与构建状态见 [c500-microbenchmark-suite](c500-microbenchmark-suite.md)，纯平台数值/冲突见 [c500](../../../metax/hardware/guides/c500.md) 与 [hardware-conflict-register-and-verification-plan](../../../metax/hardware/guides/hardware-conflict-register-and-verification-plan.md)。
- 未覆盖：硬件性能计数器（Perf Counter/Cycle Trace/mcProfiler）具体字段语义、多卡/多进程同步、GPU 时钟锁频工具与功耗测量；这些需结合 profiling 卡与目标机环境执行。

## 相关卡与参考

- [c500-microbenchmark-suite](c500-microbenchmark-suite.md) — C500 16 个程序逐项测法、构建/编译缺陷与口径问题。
- [c500-measured-observations-and-methodology](../../../metax/hardware/guides/c500-measured-observations-and-methodology.md) · [c500-constraints-cheatsheet](../../../metax/hardware/guides/c500-constraints-cheatsheet.md)
- [roofline-and-arithmetic-intensity](../../../inference/shared/concepts/roofline-and-arithmetic-intensity.md) · [memory-bound](../runbooks/memory-bound.md) · [compute-bound](../runbooks/compute-bound.md) · [launch-bound](../runbooks/launch-bound.md)
- [occupancy-tuning](../optimizations/occupancy-tuning.md) · [memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md)
- 来源定位：`metax_kernelopt_wiki/wiki/code/microbenchmark/**`、`metax_kernelopt_wiki/wiki/code/2.reduction/roofline/{README.md,float_maxflops/float_maxflops.h}`、`metax_kernelopt_wiki/wiki/code/4.sgemm_tt/test_sgemm.cpp`、`metax_kernelopt_wiki/wiki/arch/c500-architecture.md:157-165`、`metax_kernelopt_wiki/wiki/SUMMARY.md:7-32`、`metax_kernelopt_wiki/wiki/guide/precision-guard.md:62-69`（本地清单 `sources/evidence/agent4kernel-hw/manifest.tsv`）。
