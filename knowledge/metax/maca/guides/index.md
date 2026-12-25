# 指南

<!-- BEGIN MANAGED NAVIGATION -->
本页汇总 C500 实机观测记录与 MACA 侧服务、量化/ONNX、K8s、Profiler 指标模型/字段映射/Roofline 派生/Bound 阈值与 trace-report 覆盖度/归因指南；实机观测卡绑定固定设备、二进制/版本、命令与输入范围，引用前请核对适用边界与版本门限。

> 状态（含子目录）：稳定版（stable）23 张 · 草稿（draft）5 张 · 已废弃（deprecated）0 张。

## 主题导航

### 服务就绪与健康

#### 稳定版（stable）
- [MACA 服务就绪与健康检查：SGLang W8A8 量化启动测试、vLLM 与 mx-smi 探活](maca-serving-readiness-and-health.md)

### 量化与 ONNX 工具链

#### 稳定版（stable）
- [MACA 容器内 LLMC/LightCompress W8A8 量化运行：容器执行、选卡与换卡纪律](maca-quantize-container-run.md)
- [MACA ONNX 工具链：MacaConverter 转换/优化、MacaQuantizer INT8 量化、校准数据准备与 MacaPrecision 精度对比](maca-onnx-converter-quantizer-precision.md)
- [MACA ONNXRuntime provider 契约：MACAExecutionProvider 改写、provider 证据与算子回退边界](maca-onnxruntime-provider-contract.md)

### K8s GPU Operator 与调度

#### 稳定版（stable）
- [MetaX K8s GPU Operator：gpu-label 标签、gpu-device 模式（native/sgpu/shared/vgpu）、拓扑评分与 sGPU 资源](metax-k8s-gpu-device-modes-and-sgpu.md)
- [MetaX K8s GPU Operator：driver 配置 v1/v2、灰度发布、固件升级策略与多版本 MACA SDK 管理](metax-k8s-driver-and-maca-lifecycle.md)
- [MetaX K8s GPU 拓扑发现（config/dragonfly/switchbox）与 gpu-scheduler v1/v2 调度语义](metax-k8s-topology-and-gpu-scheduler.md)

### C500 Profiler、trace 类别与 trace-report

#### 稳定版（stable）
- [C500 profiler 指标字典入口：CycleTrace / mcTracer / mcProfiler 字段、派生公式、阈值与禁用口径](c500-profiler-metrics.md)
- [Torch Profiler trace 离线分析（MACA-portable）：GPU 事件、语义类别表、busy/idle 与 idle gap](maca-torch-profiler-category-patterns.md)
- [CycleTrace pydpg bulk：ensure 型安装脚本、code_mapper.py patch、运行期启用与失败排查](cycle-trace-pydpg-bulk.md)
- [trace-report kernel filter 与 usecase 拆分：args.name 精确匹配、tools.json 临时替换、per-kernel occurrence 与置信度公式](trace-report-kernel-filter-and-usecase-split.md)
- [trace-report source-latency 源码行归因：lineinfo binary、固定 cycle 建模、coverage/Actionability](trace-report-source-latency-attribution.md)

### C500 指标模型与字段映射

#### 稳定版（stable）
- [C500 CycleTrace 指标模型：cat 七类、nop_pct、span_cycles、WIF 四分位与 gvm_600cy_peak](c500-cycletrace-metric-model.md)
- [C500 mcTracer 字段与 effective_occupancy_pct：kernel event、shared_memeory_occupancy typo 与 C1 冲突](c500-mctracer-fields-and-occupancy.md)
- [C500 mcProfiler 字段映射：dumped/txt JSON、DPC spread、ISU stall、Compute Cycles 与 Memory Data Flow](c500-mcprofiler-field-map.md)

### C500 Roofline 派生与 Bound/Diagnose 阈值

#### 稳定版（stable）
- [C500 经验 Roofline 派生：峰值乘数 16/128/2048/4096、VL1/L2C 常数与 placement/gap 公式](c500-roofline-peaks-and-placement.md)
- [C500 bound 阈值与自动 diagnose：c500-heuristic 信号、7 类 finding 与 C1/C2/C3 文档-代码冲突](c500-bound-thresholds-and-diagnose.md)

### trace-report 指标覆盖度与 source-latency actionability

#### 稳定版（stable）
- [trace-report metric_coverage 与 source-latency actionability：9/8/5 覆盖度、70/30 阈值与摘要字段](trace-report-metric-coverage-and-source-latency.md)

### 实机观测

- [实机观测](observations/index.md) — C500 设备属性、mcoplib 算子、SGLang 采样核与 mcTlass dense GEMM 的实机观测卡（共 5 张：稳定版 5）

### 集合通信协议与拓扑（draft）

#### 草稿（draft）
- [mccl-nccl 协议、拓扑与 MACA 集合通信：LL/LL128/Simple、Ring/Tree/MN_MIXED 与 P2P AllReduce](mccl-nccl-protocols-topologies-and-maca-collectives.md)
- [mccl-nccl 图子系统：MetaxLink 拓扑发现、BFS 路径预计算、Ring/Tree 图搜索与 MSCCL 解释器](mccl-nccl-graph-topology-path-search-and-msccl.md)

### C550 算子与推理测量噪声与归因陷阱（draft）

#### 草稿（draft）
- [C550 Kernel 与服务基准的噪声、计时边界与归因口径：host 地板、NUMA/采样窗、profiler 405 与 AIPerf cancelled](c550-kernel-and-serving-benchmark-noise-and-attribution.md)

### 集合通信与 cu-bridge 迁移参考（draft）

#### 草稿（draft）
- [MCCL 多机 RDMA / RoCE / InfiniBand 环境变量矩阵与 hang/吞吐诊断](mccl-multinode-rdma-roce-ib-and-env-diagnostics.md)
- [cu-bridge / cucc：CUDA→MACA 宏、头文件与运行时 ABI 迁移参考](cu-bridge-cucc-cuda-to-maca-macros-and-abi-reference.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- [observations](observations/index.md)

## 直属知识卡

- [C500 bound 阈值与自动 diagnose：c500-heuristic 信号、7 类 finding 与 C1/C2/C3 文档-代码冲突](c500-bound-thresholds-and-diagnose.md) — C500 trace-report bound 分类阈值与自动 diagnose 规则：bound.method=c500-heuristic、coarse compute/memory/latency/occupancy/mixed/unclear、detailed 复合标签、tensor_underuse/mte_path/bank_conflict/low_occupancy/memory_pressure/latency_signal 触发条件、is_issue_stall_signal 只进 rationale、7 类 diagnose finding（Tensor core underuse、bank conflict、low occupancy、pipeline bubble 等）与 C/F/G/H 无自动 finding、C1/C2/C3 文档-代码冲突。 (`metax/maca/guides/c500-bound-thresholds-and-diagnose`, stable)
- [C500 CycleTrace 指标模型：cat 七类、nop_pct、span_cycles、WIF 四分位与 gvm_600cy_peak](c500-cycletrace-metric-model.md) — C500 trace-report CycleTrace 指标定义与派生：cat 七类 MTE/STE/MMA/BSM/GLOBAL/ARRIVE/LDU、total_instructions、name 子事件 S_NOP/Branch/GVM Load/GVM Store/Synchronization、span_cycles 与 issue_density_inst_per_cycle、WIF sweep 线性插值四分位 wif_mean/p25/p50/p75/max、gvm_600cy_peak 600-cycle 滑窗、dur=4 是 issue slot 非延迟。 (`metax/maca/guides/c500-cycletrace-metric-model`, stable)
- [C500 mcProfiler 字段映射：dumped/txt JSON、DPC spread、ISU stall、Compute Cycles 与 Memory Data Flow](c500-mcprofiler-field-map.md) — C500 trace-report mcProfiler 原始名到 JSON 字段映射：dumped/txt JSON、parse_optional_number 与 empty_profiler N/A、Total Instructions/Compute Instructions/Total Cycles、AP MTE/STE/MMA Duty、VLS/L2C Duty、real_ipc、VL1/L2C Hit Rate、Dnoc Read Average Latency/Req、shared memory efficiency/conflict、WAVES/Achieved waves、Instructions Comparison、DPC Computing cycles spread_pct、ISU stall cycles layout、Compute Instructions Cycles Rate 与 Memory Data Flow Chart。 (`metax/maca/guides/c500-mcprofiler-field-map`, stable)
- [C500 mcTracer 字段与 effective_occupancy_pct：kernel event、shared_memeory_occupancy typo 与 C1 冲突](c500-mctracer-fields-and-occupancy.md) — C500 trace-report mcTracer 字段与派生：kernel event ph=X 且 args 含 grid/block/mem、args.name 精确匹配与 target_kernel_occurrence_count、grid/block/mem 字段、mtreg_occupancy_pct、shared_memory_occupancy_pct 与 shared_memeory_occupancy typo 回退、effective_occupancy_pct 代码取非零最小与文档 C1 冲突、kernel_event_duration 与 top_api_calls_by_duration。 (`metax/maca/guides/c500-mctracer-fields-and-occupancy`, stable)
- [C500 profiler 指标字典入口：CycleTrace / mcTracer / mcProfiler 字段、派生公式、阈值与禁用口径](c500-profiler-metrics.md) — trace-report metrics_all 的 C500 指标字典入口：按问题导航 CycleTrace cat 七类/span_cycles/WIF/gvm_600cy_peak、mcTracer 字段与 C1 effective_occupancy 冲突、mcProfiler 原始名→JSON 字段、经验 Roofline 峰值乘数 16/128/2048/4096 与 VL1/L2C 常数/placement、bound 阈值与 diagnose 7 类 finding、metric_coverage 9/8/5 与 source-latency actionability 70/30 专题卡；附禁用口径、N/A 与 0 值边界和新旧副本差异。 (`metax/maca/guides/c500-profiler-metrics`, stable)
- [C500 经验 Roofline 派生：峰值乘数 16/128/2048/4096、VL1/L2C 常数与 placement/gap 公式](c500-roofline-peaks-and-placement.md) — C500 trace-report 经验 Roofline 派生公式：ROOFLINE_PEAK_FIELDS（TRANS 16、FMA 128、MMA-FP16 2048、INT8 4096）、MAX_Flops_base、hbm_usage_pct、C500_AP_COUNT 104 与 VL1 128 B/cycle/AP、L2C 4096 B/cycle、core_clk 1.125 演示算例 14976/4608、derive_roofline_placement 的 hbm_ridge_i/hbm_vs_roof/compute_gap/hbm_bandwidth_gap/selected_roof_gap/latency_or_efficiency_gap 20/60/50 阈值、selected peak MMA-FP16 vs FMA 与边界。 (`metax/maca/guides/c500-roofline-peaks-and-placement`, stable)
- [C550 Kernel 与服务基准的噪声、计时边界与归因口径：host 地板、NUMA/采样窗、profiler 405 与 AIPerf cancelled](c550-kernel-and-serving-benchmark-noise-and-attribution.md) — C550 上内核微基准与 SGLang/vLLM 服务基准的测量卫生与归因方法：tiny-kernel ~50us host 地板与 eager/CUDA-Graph 计时差、fork CUDA 报错与 spawn 导入成本、NUMA/target-sample-us 偏置、gpu_user_annotation trace 匹配、stop_profile 405 与 22–78s 阻塞、AIPerf cancelled token 口径差与 server-normalized 公式、2.1ms/step 端到端上限、Triton 二进制缓存与冷捕获、idle gate 噪声；status draft，C550 实测来自内部经验日志。 (`metax/maca/guides/c550-kernel-and-serving-benchmark-noise-and-attribution`, draft)
- [cu-bridge / cucc：CUDA→MACA 宏、头文件与运行时 ABI 迁移参考](cu-bridge-cucc-cuda-to-maca-macros-and-abi-reference.md) — 固定源码 cu-bridge/cucc 迁移参考：__MACA_ARCH__ / __MACACC__ / __MXCC__ / __MACA__ / USE_MACA 与 __CUDA_ARCH__ 的分支差异；cucc 强制 include、头文件路径与 cuda*→mc* ABI 映射；不支持的 PTX（%laneid、cp.async、PDL、TMA、multimem、e2m1 cvt）及替代实现；32-lane 逻辑 warp 与 64-lane physical wave 的同步/掩码陷阱；FP8 解码内建缺陷与软件兜底；status draft，源码核验、未上机实测。 (`metax/maca/guides/cu-bridge-cucc-cuda-to-maca-macros-and-abi-reference`, draft)
- [CycleTrace pydpg bulk：ensure 型安装脚本、code_mapper.py patch、运行期启用与失败排查](cycle-trace-pydpg-bulk.md) — trace-report 可选 fast path（仅 ENABLE_SOURCE_LATENCY=true 且 cycle-trace-ng --kernel-probe 源码映射写入慢）的安装与启用：install_cycle_trace_pydpg_bulk.sh 的 ensure 判断（code_mapper.py/pydpg.so/pydpg_bulk.cpp/pydpg_bulk.so/两处 patch 标记与 bundled Python import 校验）、用目标 bundled Python 3.12 + pybind11 构建 pydpg_bulk.so、原地 patch DPGMap.apply 与备份命名；CYCLE_TRACE_USE_PYDPG_BULK=1 / CYCLE_TRACE_PYDPG_BULK_STRICT=1 语义（strict 抛错 vs warning 回退）；collect-run 只读检查并自动注入；重复运行幂等性、`--print-env` stdout/stderr 约定、常见错误与新旧脚本差异；不属于 TR 错误链路，collect-run 不自动安装。 (`metax/maca/guides/cycle-trace-pydpg-bulk`, stable)
- [MACA ONNX 工具链：MacaConverter 转换/优化、MacaQuantizer INT8 量化、校准数据准备与 MacaPrecision 精度对比](maca-onnx-converter-quantizer-precision.md) — MetaX 推理工具链的 ONNX 侧命令与契约：MacaConverter 源框架与优化参数（fp32_to_fp16/simplify/extract_sub/op_set/fuse_pad_pool/fp32_to_u8/matmul_to_gemm/fuse_mha）、MacaQuantizer 的 ONNX 限定/opset 11-13/算法与校准门禁/YAML 字段/MXGPU 环境变量与隔离发布、校准数据 ABI 顺序与 NPY 契约、MacaPrecision 的 snr/cosine/mse CLI，以及源文件拼装污染警示与证据边界。 (`metax/maca/guides/maca-onnx-converter-quantizer-precision`, stable)
- [MACA ONNXRuntime provider 契约：MACAExecutionProvider 改写、provider 证据与算子回退边界](maca-onnxruntime-provider-contract.md) — MACAExecutionProvider 会话选择与 provider 改写策略（仅 CPU/CUDA/MACA 字面量 list/tuple 替换为 ["MACAExecutionProvider","CPUExecutionProvider"]，all-or-nothing、AST 约束与幂等）、provider 证据/无静默回退（CPU 回退不得报 MACA）、ABI/inspect 前置、PyTorch→ONNX 导出与 PyTorch-ONNX 输出比较的 provider 归属及 REAL_INTEGRATION 缺口。 (`metax/maca/guides/maca-onnxruntime-provider-contract`, stable)
- [MACA 容器内 LLMC/LightCompress W8A8 量化运行：容器执行、选卡与换卡纪律](maca-quantize-container-run.md) — MetaX/MACA 专属部分：docker exec -d 登录 shell 容器执行（/opt/conda PATH、PYTHONPATH=/workspace/LightCompress、CUDA_VISIBLE_DEVICES）、mx-smi 语义的空闲卡选择与 ioctl create queue block timeout 换卡纪律（先杀进程后清目录、gpu_swap_count≤3）及产物/终态判定的容器侧约定。 (`metax/maca/guides/maca-quantize-container-run`, stable)
- [MACA 服务就绪与健康检查：SGLang W8A8 量化启动测试、vLLM 与 mx-smi 探活](maca-serving-readiness-and-health.md) — MetaX/MACA 服务就绪与健康检查工作流：覆盖 SGLang（t-step3）W8A8 量化启动测试（--quantization w8a8_int8、--tp-size 优先或 --tp、flag 终验、启动期 TP/内存峰值）、vLLM 可执行路径回退与 mx-smi 宿主机选卡、监听级端口复用、/v1/models 与 /health 探针、host/容器双探活裁决（SUCCESS/NEEDS_AGENT/FAILED，rc 0/10/11/12）、致命日志 8 词与 tail -120、300s 静止/1800s 闭环/2h 墙钟超时、MACA device/OOM/ioctl 重选卡特征、ServiceSpec 五字段 config_digest。启动测试只验证量化产物能拉起并 ready，不等同于 W4A8/W8A8 支持矩阵、精度评测或回答正确性；选路与配置示例的查阅入口见正文首屏。来源为本地内部 workflow 文档/脚本清单，不声明硬件实测；platforms c500/c550/c600u 是栈可移植分类，非逐 SKU 验证。 (`metax/maca/guides/maca-serving-readiness-and-health`, stable)
- [Torch Profiler trace 离线分析（MACA-portable）：GPU 事件、语义类别表、busy/idle 与 idle gap](maca-torch-profiler-category-patterns.md) — MetaX/MACA 侧 trace 类别分析规则：Chrome/Kineto trace 的 GPU 事件判定与 annotation 排除、14 类 MACA 语义类别模式（含 splitkv_combine 负向环视）、busy/idle/gap 计算、SGLangAggregate v2 的 manifest/stage/warmup 与证据质量规则；附手算示例、反例与源仓证据边界。 (`metax/maca/guides/maca-torch-profiler-category-patterns`, stable)
- [MCCL 多机 RDMA / RoCE / InfiniBand 环境变量矩阵与 hang/吞吐诊断](mccl-multinode-rdma-roce-ib-and-env-diagnostics.md) — 固定源码 mccl-nccl@157bc6bb 的多机通信配置与诊断手册：NCCL_PARAM 宏实际读取 MCCL_ 前缀而直接 mcclGetEnv 读取 NCCL_ 前缀的前后缀陷阱；IB/RoCE HCA、GID/TC/SL/PKEY、GDR、PXN、CrossNIC、拓扑 XML、socket 接口、buffer/chunk、协议/算法与调试输出默认值；多机 hang/吞吐诊断清单；status draft，源码核验、未上机实测。 (`metax/maca/guides/mccl-multinode-rdma-roce-ib-and-env-diagnostics`, draft)
- [mccl-nccl 图子系统：MetaxLink 拓扑发现、BFS 路径预计算、Ring/Tree 图搜索与 MSCCL 解释器](mccl-nccl-graph-topology-path-search-and-msccl.md) — 固定源码 mccl-nccl@157bc6bb 的 graph/MSCCL 子系统审计：maca_smi 的 MetaxLink 发现与 XML <metaxlink>、mcclTopoAddMetaxLink 与 C500_METAXLINK_WIDTH=46.0、BFS 路径带宽/类型预计算、P2P/GDR/PXN 与 allMetaxLink 判定（LL128 只在 METAXLINK_ALL 开放）、site 搜索 speedArray/timeout 与 Ring/Tree 构建、NCCL_TOPO_FILE/NCCL_GRAPH_FILE/NCCL_RINGS/MCCL_TREES 覆盖、XML 导入 metaxLink/metaxlink 大小写不匹配、MSCCL XML 算法/解释器/flag 协议与 barrier() 缺少 MACA 分支；status draft，源码核验、未上机。 (`metax/maca/guides/mccl-nccl-graph-topology-path-search-and-msccl`, draft)
- [mccl-nccl 协议、拓扑与 MACA 集合通信：LL/LL128/Simple、Ring/Tree/MN_MIXED 与 P2P AllReduce](mccl-nccl-protocols-topologies-and-maca-collectives.md) — 固定源码 mccl-nccl@157bc6bb 的协议线格式（LL/LL128/Simple 常量与 shmem 方程）、MACA 平台适配（MN_MIXED→WARP_SIZE=64、barrier_by_group+__builtin_mxc_sleep、空 __syncwarp__/__synclds__、nontemporal 访存）、tuning 模型与 FakeHcclCap=119 导致 LL128 默认关闭、Ring/Tree/alltoall_pivot 拓扑，以及 vLLM-metax custom_all_reduce.cu 宿主机 P2P 契约；status draft，源码核验、未上机实测。 (`metax/maca/guides/mccl-nccl-protocols-topologies-and-maca-collectives`, draft)
- [MetaX K8s GPU Operator：driver 配置 v1/v2、灰度发布、固件升级策略与多版本 MACA SDK 管理](metax-k8s-driver-and-maca-lifecycle.md) — metax-operator 的 driver 与 maca 组件语义：虚拟化前提（BIOS SRIOV/IOMMU/-VF VBIOS）、driver-config v1（内核参数 xcore_page_size/topo_df/topo_type/disable_pci_cpl_timeout、vfnum、metax-vfio-config）、driver config v2 字段与切换、内核驱动灰度发布 upgradePolicy 字段/状态机、fwUpgradePolicy/fwEnableVirt 与 VBIOS 1.12.0.0/NodeNeedReboot 限制、maca payload 多版本与 METAX_MACA_VERSION、container-runtime 注入 /opt/maca-$version。 (`metax/maca/guides/metax-k8s-driver-and-maca-lifecycle`, stable)
- [MetaX K8s GPU Operator：gpu-label 标签、gpu-device 模式（native/sgpu/shared/vgpu）、拓扑评分与 sGPU 资源](metax-k8s-gpu-device-modes-and-sgpu.md) — 来自 mx-exporter/references/metrics-guide.md 的 metax-operator 组件手册：组件矩阵与 MinimalMode、podTemplateSpec 覆盖规则、gpu-label 节点标签、gpu-device 健康检查/拓扑最优分配/losses+scores 标签/vfio-gpu、sGPU/shared-gpu/vgpu 模式与 metax-device-config 全部字段、sGPU 分配（sgpu/vcore/vmemory/sgpu-qos-policy）与 driver≥2.32.0 等前提。 (`metax/maca/guides/metax-k8s-gpu-device-modes-and-sgpu`, stable)
- [MetaX K8s GPU 拓扑发现（config/dragonfly/switchbox）与 gpu-scheduler v1/v2 调度语义](metax-k8s-topology-and-gpu-scheduler.md) — metax-operator 的 topoDiscovery 三模式（ConfigMap 层级规则与节点标签、dragonfly :9001/cluster_status、switchbox :9001/node_group 与 SuperNodeAbnormal 事件）及 gpu-scheduler v1（Extender gpu-aware+weight.score/loss）与 v2（scheduling framework、GPUAware/sGPU 插件、schedulerName、gpuPolicy/nodePolicy、ignoredResources、重启生效、QoS、metrics 服务）配置与语义。 (`metax/maca/guides/metax-k8s-topology-and-gpu-scheduler`, stable)
- [trace-report kernel filter 与 usecase 拆分：args.name 精确匹配、tools.json 临时替换、per-kernel occurrence 与置信度公式](trace-report-kernel-filter-and-usecase-split.md) — trace-report 单 kernel 采集与多 usecase 拆分机制：CYCLE_TRACE_SAMPLE_MODE A/B/C/D 与 CYCLE_TRACE_KERNEL_NAME/REPEAT/TOOLS_JSON 语义（只临时替换 cycleTrace.kernels；args.name mangled name，TR-COL-016 候选最多 8 个）、AP/PEU/DPC/DPG 范围与采集边界；mcProfiler per-kernel occurrence 发现/归一化（single vs multi occurrence、WORKGROUPS 校验、per-usecase-ref）；split-usecases 匹配与手算 wave/span 比例误差置信度阈值（high ≤0.05/≤0.15，medium OR ≤0.15/≤0.25）、signature 聚合、manifest/generated_reports 与反例。 (`metax/maca/guides/trace-report-kernel-filter-and-usecase-split`, stable)
- [trace-report metric_coverage 与 source-latency actionability：9/8/5 覆盖度、70/30 阈值与摘要字段](trace-report-metric-coverage-and-source-latency.md) — trace-report metric_coverage.summary 的 reported_metric_groups 9（+source_line_attribution 10）、parsed_not_promoted_groups 8、unavailable_dimensions 5/6；source-latency summary 字段、TRACE_REPORT_REQUIRE_SOURCE_LATENCY_SUMMARY=1 与 actionability 70/30 阈值。 (`metax/maca/guides/trace-report-metric-coverage-and-source-latency`, stable)
- [trace-report source-latency 源码行归因：lineinfo binary、固定 cycle 建模、coverage/Actionability](trace-report-source-latency-attribution.md) — trace-report 的 source-latency 后处理：ENABLE_SOURCE_LATENCY=true 严格输入（MACA_SOURCE_FILE、带 -lineinfo --kernel-probe 0 的 MACA_LINEINFO_BINARY、MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD、MACA_OBJDUMP_BIN/LLVM_OBJDUMP_BIN，PF-019..021/TGT-007/008）；CycleTrace line/code + lineinfo objdump 回映射源码行；无 latency 事件固定 cost（MTE Transcendental 16、普通 MTE 4、STE 4、ARRIVE 4、LDU 64、SNOP 4、MMA 16；wrapped latency >=2^63 排除）与手算示例；输出 md/csv/json 与 % total/% mapped、coverage、Actionability 阈值 70%/30%、usecase 逐用例归因边界及反例。 (`metax/maca/guides/trace-report-source-latency-attribution`, stable)
<!-- END GENERATED INDEX -->
