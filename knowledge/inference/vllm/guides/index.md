# vLLM 指南

<!-- BEGIN MANAGED NAVIGATION -->
本目录同时包含上游 vLLM 固定 checkout 的通用行为卡、参数覆盖/服务参数工作流规范与 vLLM-MetaX MACA fork 的适配卡；两者来源提交与平台 scope 不同，引用时请按卡片范围区分。

> 状态（含子目录）：稳定版（stable）22 张 · 草稿（draft）16 张 · 已废弃（deprecated）0 张。

## 主题导航

### 上游与通用编译归属

#### 稳定版（stable）
- [上游 vLLM 的 torch.compile 集成（固定 checkout a19af6de）](torch-compile.md)

### 参数覆盖速查

#### 稳定版（stable）
- [vLLM-MetaX 参数覆盖（override）与源码判读速查（26 个模型族；v0.17.0 历史静态线索）](model-support-and-overrides.md)

### 服务参数规划（工作流规范）

#### 稳定版（stable）
- [vLLM-MetaX 服务参数推导 companion：mx-smi 空闲显存输入、保守常量与复制前硬约束](serve-params-proposal.md)

### vLLM-MetaX GEMM profiling、写回与 W8A8 类链

#### 稳定版（stable）
- [vLLM-MetaX 逐算子 CSV profiling：MACA 后端正则、trace 解析、BLAS 日志路线与 step2 交接](vllm-gemm-op-profiling-csv.md)
- [vLLM 最小独立 GEMM 插件写回（MACA C500）：entry point、custom_op 路由、dispatch.json 与 kCaseK 陷阱](out-of-tree-gemm-plugin-writeback.md)
- [vLLM GEMM step2 单测生成契约与原生 MACA 模板：CSV 过滤、mxcc/mcblas 对拍、warp/CuTe 基线与 step3/4 交接](gemm-casegen-ut-contract.md)
- [vLLM-MetaX W8A8 量化 Linear 类继承链与 monkey-patch 挂点](vllm-metax-w8a8-linear-class-hierarchy.md)

### vLLM-MetaX 插件、平台与补丁

- [vLLM plugin-registration](plugin-registration/index.md) — 自动发现的子目录，待补充导航登记（共 1 张：稳定版 1）
- [vLLM platform-hooks](platform-hooks/index.md) — 自动发现的子目录，待补充导航登记（共 1 张：稳定版 1）
- [vLLM patch-framework](patch-framework/index.md) — 自动发现的子目录，待补充导航登记（共 1 张：稳定版 1）

### 自定义算子接入与源码构建

#### 稳定版（stable）
- [vLLM-MetaX 自定义算子接入 companion：OOT 插件 A/B 通道、CustomOp.__new__ 拦截与 MACA 构建](custom-op-integration.md)
- [vLLM-MetaX 构建与安装：容器内 wheel / editable 两条路线、env.sh 与导入同源校验](build-install.md)

### vLLM-MetaX 注意力与 MoE 后端

- [vLLM-MetaX 注意力后端选择](attention-backend-selection/index.md) — 优先级列表、有效性校验、显式选择回退与历史 PR 备注（共 2 张：稳定版 2）
- [vLLM int8-moe-backend](int8-moe-backend/index.md) — 自动发现的子目录，待补充导航登记（共 1 张：稳定版 1）
- [vLLM w4a8-moe](w4a8-moe/index.md) — 自动发现的子目录，待补充导航登记（共 1 张：稳定版 1）

### 融合算子与量化直连

#### 稳定版（stable）
- [vLLM-MetaX SDK 融合算子直连：mcoplib INT8 norm/activation/quant 算子域与 vllm_metax OOT pass-through 缺口](mcoplib-fused-op-dispatch.md)

### Profiling 与 trace 三角分析

#### 稳定版（stable）
- [vLLM-MetaX 性能采集 companion（固定来源静态工具说明）：源仓 profiling 环境变量、mx-smi 选卡脚本与 printf shape capture](cudagraph-profiling.md)
- [vLLM-MetaX trace 三角分析 companion（固定来源静态工具说明）：maca_c500.json 分析器常量、roofline 富化阈值、ModelProfile 锚点与 vllm_metax 归属](hotspot-triage-pipeline-analysis.md)

### C500 历史调优、模型迁移与跨芯片 KV 传输

#### 稳定版（stable）
- [C500 vLLM 历史调优配方与模型级杠杆（vLLM 0.30.0 快照）](c500-serving-tuning-recipes.md)
- [C500 vLLM 模型迁移基线与独立精度核对（Port 快照）](c500-model-porting-baselines.md)
- [C500 异构 PD KV-Cache 传输与物理页重映射（Cross 快照）](c500-cross-chip-kv-transfer.md)

### vLLM-MetaX C++/CUDA 算子核专题（draft）

#### 草稿（draft）
- [vLLM-metax csrc 量化与 KV Cache 内核：libtorch_stable 的 MACA 适配、FP8/AWQ 量化与 MLA 融合](vllm-metax-csrc-quantization-and-kv-cache-kernels.md)
- [vLLM-metax csrc 非 KV 算子族：Attention、Mamba、MoE、cooperative_topk、Router GEMM 与 Activation 的 MACA 编译审计](vllm-metax-csrc-attention-mamba-moe-and-router-kernels.md)
- [vLLM-metax Python 运行时架构：平台插件、Attention/MLA 后端、MoE Oracle/mctlassEx 分派与量化路由](vllm-metax-python-platform-attention-moe-and-quant-dispatch.md)

### vLLM-MetaX MoE Epilogue 与 Shared Gate 融合（draft）

#### 草稿（draft）
- [vLLM-MetaX MoE Epilogue 与 Shared-Expert Gate 融合调用链和数值合约（vLLM 0.35 / C550）](vllm-metax-moe-epilogue-and-shared-expert-gate-fusion.md)

### 新增或未归类卡片

#### 草稿（draft）
- [Ascend 910B2 vLLM 模型迁移基线（13 个 Port 快照：vLLM 0.30.0/0.34.0、TP1/TP8）](ascend-910b2-model-porting-baselines.md)
- [Ascend 910B2 vLLM 服务调优与对照实验（Qwen3-8B DP2/跨框架、DeepSeek-V4.1-Flash TP8、调度参数与冻结负载）](ascend-910b2-serving-tuning-recipes.md)
- [Ascend 910B2 vLLM-Ascend 运行栈、设备选择、图模式、模型支持与 Profiling（v0.30.0 历史参考）](ascend-910b2-vllm-stack-and-graph.md)
- [Biren BR106M vLLM 模型迁移基线（BirenSUPA 1.10 / vLLM 0.16.0 Port 与 Beacon 快照）](biren-br106m-model-porting-baselines.md)
- [Biren BR106M vLLM 服务调优与拓扑约束（MoE rank 序 / TP4 设备映射 / GLM 调优）](biren-br106m-serving-tuning-and-topology.md)
- [Cambricon MLU590 vLLM 模型迁移基线（vLLM 0.8.3 / vllm-mlu：DeepSeek V2 Lite、GLM-4.5-Air、Qwen3 4B/8B/30B-A3B）](cambricon-mlu590-model-porting-baselines.md)
- [Cambricon MLU590 vLLM 服务调优历史记录与调度实验（2 篇 tune-* 快照）](cambricon-mlu590-serving-tuning-recipes.md)
- [Iluvatar BI-V150 vLLM 模型迁移基线（CoreX 4.4.0 / vLLM 0.24.0–0.35.0 Port 快照）](iluvatar-bi-v150-model-porting-baselines.md)
- [Iluvatar BI-V150 vLLM 服务调优与调度预算历史记录](iluvatar-bi-v150-serving-tuning-recipes.md)
- [Kunlun 昆仑芯 P800 vLLM 迁移与调优记录（vLLM 0.25.1：Qwen3 4B/8B、Qwen3-32B、Qwen3.5-35B-A3B）](kunlun-p800-vllm-porting-and-tuning.md)
- [PPU-ZW810E vLLM 模型迁移基线（PPU SDK 2.2.0 / vLLM 0.27.0 Port 快照）](ppu-zw810e-model-porting-baselines.md)
- [PPU-ZW810E vLLM 服务调优与历史观测记录](ppu-zw810e-serving-tuning-recipes.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- [attention-backend-selection](attention-backend-selection/index.md)
- [int8-moe-backend](int8-moe-backend/index.md)
- [patch-framework](patch-framework/index.md)
- [platform-hooks](platform-hooks/index.md)
- [plugin-registration](plugin-registration/index.md)
- [w4a8-moe](w4a8-moe/index.md)

## 直属知识卡

- [Ascend 910B2 vLLM 模型迁移基线（13 个 Port 快照：vLLM 0.30.0/0.34.0、TP1/TP8）](ascend-910b2-model-porting-baselines.md) — 汇总 Ascend 910B2 上 13 个 vLLM-Ascend 模型 Port 历史快照（bloomz-3b、deepseek-v2-lite、falcon3-7b、gemma-2-9b、glm-53-flash、granite-3.3-8b、minimax-m3、mistral-7b-v0.2、olmo-2-1b、qwen3-4b、qwen4-35b-a3b、smollm2-1.7b、yi-1.5-9b）：记录 vLLM 0.30.0/0.34.0、CANN 9.2.0、torch 2.10.0+cpu/2.13.0+cpu、TP1/TP8、下载版本、镜像 SHA-256、直接/打包前缀与 Top-5 重合、CPU/PPU 独立参考边界及特殊模型补丁；全部 reference_only 历史记录。 (`inference/vllm/guides/ascend-910b2-model-porting-baselines`, draft)
- [Ascend 910B2 vLLM 服务调优与对照实验（Qwen3-8B DP2/跨框架、DeepSeek-V4.1-Flash TP8、调度参数与冻结负载）](ascend-910b2-serving-tuning-recipes.md) — 汇总 Ascend 910B2 上 6 篇 vLLM 服务调优历史记录：Qwen3-8B 七组并行/算子/跨框架对照（仅 DP2 通过，配对总吞吐 1.2272×）、延迟与算子微基准、DeepSeek-V4.1-Flash TP8 进展（22.5125→159.3265 tok/s，约 7.08×，状态 rejected）、BF16 direct-mm-a1 数值通过但端到端回退、调度参数实验与 Qwen4-35B-A3B 冻结负载；全部 reference_only 历史资料。 (`inference/vllm/guides/ascend-910b2-serving-tuning-recipes`, draft)
- [Ascend 910B2 vLLM-Ascend 运行栈、设备选择、图模式、模型支持与 Profiling（v0.30.0 历史参考）](ascend-910b2-vllm-stack-and-graph.md) — 整理 vLLM-Ascend 在 Ascend 910B2 的运行栈与图执行边界：在线/离线 benchmark 口径、ASCEND_RT_VISIBLE_DEVICES 与 --device-ids 映射（可见 4,5,6,7 选 3,1 → 物理 7,5）、ACLGraph/Npugraph_ex FULL/FULL_DECODE_ONLY/PIECEWISE 路径与 207008、Qwen3-Dense/30B-A3B A2/A3 支持矩阵、torch/MS Service Profiler 采集与 27B W8A8 MTP/图回放回归；全部 reference_only 历史资料（v0.30.0 / main，2026-12-17 快照）。 (`inference/vllm/guides/ascend-910b2-vllm-stack-and-graph`, draft)
- [Biren BR106M vLLM 模型迁移基线（BirenSUPA 1.10 / vLLM 0.16.0 Port 与 Beacon 快照）](biren-br106m-model-porting-baselines.md) — 汇总 Biren BR106M（壁仞，BirenSUPA 1.10）25 篇 vLLM 0.16.0 Port/Beacon 历史快照：base/selfbuilt/beacon 镜像族、各模型补丁与 CPU 参考 prefix/top5 观测；2 篇 Beacon 仅原生路径、未绑定补丁、不含独立精度或双模式交付判定；全部为 reference_only 快照。 (`inference/vllm/guides/biren-br106m-model-porting-baselines`, draft)
- [Biren BR106M vLLM 服务调优与拓扑约束（MoE rank 序 / TP4 设备映射 / GLM 调优）](biren-br106m-serving-tuning-and-topology.md) — 整理 Biren BR106M（壁仞，BirenSUPA 1.10）3 篇 vLLM 0.16.0 reference_only 历史记录：Qwen3-30B-A3B MoE 设备端路由还原与固定顺序累加（旧实现 0.125→0.25 偏差）、Qwen3-32B TP4 设备映射与 near-tie 0.1875 判定、GLM-4-9B-0414 rejected 调优进展；全部未在当前目标机复验，状态与阈值仅作历史参考。 (`inference/vllm/guides/biren-br106m-serving-tuning-and-topology`, draft)
- [vLLM-MetaX 构建与安装：容器内 wheel / editable 两条路线、env.sh 与导入同源校验](build-install.md) — 基于 vllm-metax-build-install 脚本与参考说明容器内重建/安装本地 vLLM-metax 的 wheel 路线（env.sh → use_existing_metax.py → apt/PyPI 内网镜像装 build 与 requirements/build.txt → python -m build -w -n → pip install --force-reinstall --no-deps）与 editable 路线（先卸载再 pip install -v -e . --no-build-isolation --no-deps，仅 --with-deps 才补依赖），以及安装前后 HEAD 记录、__file__/importlib.metadata.version/register()==MacaPlatform 验收、版本串 g<hash> 与源码 HEAD 比对和常见失败检查；内网主机名与个人默认路径不写入正文。 (`inference/vllm/guides/build-install`, stable)
- [C500 异构 PD KV-Cache 传输与物理页重映射（Cross 快照）](c500-cross-chip-kv-transfer.md) — 汇总 6 份 C500 case-cross 记录、MetaX→Biren/Iluvatar 两个方向、跨芯片复测方法与 PagedAttention 论文边界：覆盖昇腾/Iluvatar↔MetaX 与 MetaX→Biren/Iluvatar 传输对、有效 KV 字节公式、连接器基线/补丁与控制面校验、Mooncake/ABI 依赖、回读结果及传输一致性/独立准确率分离；全部为 reference_only 历史快照。 (`inference/vllm/guides/c500-cross-chip-kv-transfer`, stable)
- [C500 vLLM 模型迁移基线与独立精度核对（Port 快照）](c500-model-porting-baselines.md) — 汇总 C500 上 port 历史迁移记录、MetaX vLLM README/Quickstart、Port/OpenAI/Recipes 方法与独立参考核对：覆盖模型迁移矩阵、启动参数与镜像 SHA-256 边界、共享镜像补丁非归因、--generation-config vllm、配方 overlay 差分与 CPU 参考 common_prefix/top5_overlap；全部为 reference_only 历史快照。 (`inference/vllm/guides/c500-model-porting-baselines`, stable)
- [C500 vLLM 历史调优配方与模型级杠杆（vLLM 0.30.0 快照）](c500-serving-tuning-recipes.md) — 汇总 8 个 C500 tune 记录、DeepSeek-V4.1-Flash r2 进展、Qwen4-35B-A3B 基线配置与 vLLM V1 调度说明：覆盖图模式、批预算、FP8 活跃专家反量化、ngram/内核覆盖、并发阶梯与调度扫描；全部为 reference_only 历史快照，无本仓实时观测，复测须重建同轮同并发分母。 (`inference/vllm/guides/c500-serving-tuning-recipes`, stable)
- [Cambricon MLU590 vLLM 模型迁移基线（vLLM 0.8.3 / vllm-mlu：DeepSeek V2 Lite、GLM-4.5-Air、Qwen3 4B/8B/30B-A3B）](cambricon-mlu590-model-porting-baselines.md) — 汇总寒武纪 MLU590 上 8 篇 vLLM 0.8.3 / vllm-mlu 历史迁移快照：运行环境与依赖清单、统一启动参数与逐 token 前缀/Top-5 判定契约、8 个模型（DeepSeek V2 Lite、GLM-4.5-Air、Qwen3 4B/8B/30B-A3B TP1/TP2/TP4）证例矩阵、补丁片段与单流中位数；全部为 reference_only 历史快照。 (`inference/vllm/guides/cambricon-mlu590-model-porting-baselines`, draft)
- [Cambricon MLU590 vLLM 服务调优历史记录与调度实验（2 篇 tune-* 快照）](cambricon-mlu590-serving-tuning-recipes.md) — 汇总寒武纪 MLU590 的 2 篇 vLLM 历史调优记录：Qwen3-8B 与 DeepSeek V2 Lite 在 vLLM 0.24.0/0.8.3 下的 rejected/draft 停止原因与负载指纹，以及 1024x32-c32 / 1024x128-c32 的 max-num-batched-tokens 调度实验；全部为 reference_only 历史快照，不构成验收结论。 (`inference/vllm/guides/cambricon-mlu590-serving-tuning-recipes`, draft)
- [vLLM-MetaX 性能采集 companion（固定来源静态工具说明）：源仓 profiling 环境变量、mx-smi 选卡脚本与 printf shape capture](cudagraph-profiling.md) — 基于固定源仓脚本/文档的静态工具说明（不声明设备支持、实测规格、实测性能或可运行承诺）：run_vllm_profile_dual.sh 文本导出的 5 项工作台 profiling 环境变量与 PATH、mx-smi awk 选卡解析与 fallback、capture_shapes.sh 的环境与 MY_VLLM_OPT_* 开关、源仓文本记载的 MACA/CUDA kernel printf（stdout/ring buffer/图捕获重放打印）、shape capture 与正式 profile 分两次运行，以及源仓 skill 标题/注释标注的 vLLM 0.17.0 与 capture_shapes 旧 flag 漂移。源仓工作台名称与路径只是来源文本，平台范围 unknown；通用双 trace 工作流见 inference/shared/guides/vllm-profiling-and-shape-capture。 (`inference/vllm/guides/cudagraph-profiling`, stable)
- [vLLM-MetaX 自定义算子接入 companion：OOT 插件 A/B 通道、CustomOp.__new__ 拦截与 MACA 构建](custom-op-integration.md) — 基于 vllm_opt_skill 的 out-of-tree 插件模板说明 MetaX vLLM 适配层的接入机制：vllm.general_plugins 入口与 pkgutil 自动发现、A 通道 CustomOp.__new__ 拦截器（解耦 vllm_metax op_registry_oot）、B 通道 monkey-patch 与 MY_VLLM_OPT_PATCHES 门控、ctypes 加载单文件 fused_ops.cu 并注册 torch.library.custom_op/register_fake/mutates_args、MACA C500 编译参数、W8A8 类继承链挂点、测试与微基准契约，以及参考文档与模板之间的新旧命名漂移。 (`inference/vllm/guides/custom-op-integration`, stable)
- [vLLM GEMM step2 单测生成契约与原生 MACA 模板：CSV 过滤、mxcc/mcblas 对拍、warp/CuTe 基线与 step3/4 交接](gemm-casegen-ut-contract.md) — vllm_e2e/gemm step2（gemm-gen-case）的输入契约、step02_gen 生成规则、原生 MACA 模板（maca.h/mcblas.h、mxcc Makefile、mcblasGemmEx swap trick、数据域/seed/1e-2 门、us 标签、speedup 方向）、warp 与未接线 CuTe 两套基线、已知缺陷与 step3/step4 交接（kCaseK、入口契约）。 (`inference/vllm/guides/gemm-casegen-ut-contract`, stable)
- [vLLM-MetaX trace 三角分析 companion（固定来源静态工具说明）：maca_c500.json 分析器常量、roofline 富化阈值、ModelProfile 锚点与 vllm_metax 归属](hotspot-triage-pipeline-analysis.md) — 基于固定源仓脚本文本与参考文档的静态工具说明（不声明设备支持、实测规格、实测性能或可运行承诺）：源仓分析器自带 hardware_specs/maca_c500.json 的 955MHz/1.2TB/s/16KB shared 等常量（仅分析器配置字面量，不是设备已测/官方规格）与现有 C500 知识卡文本口径差异及 1.54× 分母换算警示；enrich_hotspots 的 bandwidth_utilization/opt_potential/60%-30% 阈值与 40% 上限；dsv4_csa_hca/dsv3_mla/generic ModelProfile 锚点、层的 compress_ratios 分类与 nextn 归一化；Qwen/vllm_metax 推荐 anchor、vllm_metax owning-path 线索与 triage/adjacency 产物消费合同；平台范围 unknown。 (`inference/vllm/guides/hotspot-triage-pipeline-analysis`, stable)
- [Iluvatar BI-V150 vLLM 模型迁移基线（CoreX 4.4.0 / vLLM 0.24.0–0.35.0 Port 快照）](iluvatar-bi-v150-model-porting-baselines.md) — 汇总 Iluvatar BI-V150（天数智芯 CoreX 4.4.0）8 篇 vLLM 模型迁移 Port 历史快照：vLLM 0.24.0+empty/0.35.0、torch 2.7.1+corex.4.4.0、启动参数与镜像/下载版本、MoE/GDN/Qwen4 兼容补丁、CPU 参考 common_prefix 与 top5_overlap 观测；全部为 reference_only 历史快照，尚未在当前目标机复验。 (`inference/vllm/guides/iluvatar-bi-v150-model-porting-baselines`, draft)
- [Iluvatar BI-V150 vLLM 服务调优与调度预算历史记录](iluvatar-bi-v150-serving-tuning-recipes.md) — 汇总 Iluvatar BI-V150（天数智芯 CoreX 4.4.0）8 篇 vLLM 服务调优历史快照：vLLM 0.24.0（sage-a1-5 为 0.11.2）/PyTorch 2.7.1，覆盖 deepseek-v2-lite、glm-4.5-air、qwen3-32b、qwen3-4b-instruct-2507、sage-a1-5、sage-evolve-35b 的配对倍率与 accepted/rejected 状态、调度 token 预算扫描与 observed 记录；全部为 reference_only 历史数据，含未验证设备门禁，尚未在当前目标机复验。 (`inference/vllm/guides/iluvatar-bi-v150-serving-tuning-recipes`, draft)
- [Kunlun 昆仑芯 P800 vLLM 迁移与调优记录（vLLM 0.25.1：Qwen3 4B/8B、Qwen3-32B、Qwen3.5-35B-A3B）](kunlun-p800-vllm-porting-and-tuning.md) — 汇总昆仑芯 P800 的 6 篇 vLLM 0.25.1 历史快照：Qwen3-4B/8B 迁移环境与 token 级匹配结果、Qwen3-32B 与 Qwen3.5-35B-A3B 的 TP1 调优终验倍率与噪声阈值回退、历史调度实验与停止原因；全部为 reference_only 历史快照，不构成验收结论。 (`inference/vllm/guides/kunlun-p800-vllm-porting-and-tuning`, draft)
- [vLLM-MetaX SDK 融合算子直连：mcoplib INT8 norm/activation/quant 算子域与 vllm_metax OOT pass-through 缺口](mcoplib-fused-op-dispatch.md) — 源文记录的 MetaX SDK mcoplib INT8 融合算子家族（10 个算子名与库路径）、vllm_metax OOT 包装仍 forward_cuda 透传的缺口、从 trace 分裂症状到 env-gated/fallback-safe sdk_fused_op_dispatch source_patch 的决策，以及 nm/rg 复核命令与证据边界（仅文档行，无符号 dump/源码 hunk/实测）。 (`inference/vllm/guides/mcoplib-fused-op-dispatch`, stable)
- [vLLM-MetaX 参数覆盖（override）与源码判读速查（26 个模型族；v0.17.0 历史静态线索）](model-support-and-overrides.md) — 固定源仓静态分析：基于 vllm-metax-model-optimization-guide 的源码判读顺序与 vllm_metax 26 个模型族历史文档，整理 models/*.py、customized/layers、v1/attention/backends 的参数覆盖（模型级 override）与历史代码线索（DeepSeek/Qwen/Kimi/MiniMax/Step3.5/FM9G/MTP 等）、“透传 forward_oot=可编辑入口”判读法与安全落地约定（envs.py 开关+白名单+shape/dtype/topology+回退）；仅覆盖 v0.17.0 邻近历史文档，不构成性能结论或设备支持承诺。 (`inference/vllm/guides/model-support-and-overrides`, stable)
- [vLLM 最小独立 GEMM 插件写回（MACA C500）：entry point、custom_op 路由、dispatch.json 与 kCaseK 陷阱](out-of-tree-gemm-plugin-writeback.md) — 把自研 MACA C500 C++ GEMM 核写回 vLLM 的自包含最小插件：vllm.general_plugins 入口、MYOPT_ENABLE 开关、ctypes launcher、torch.library.custom_op + register_fake、F.linear 静态 (K,N,dtype) 路由与运行期 m_range 回落、dispatch.json、cucc 构建、kCaseK 单 K 静默算错、fp32 输出多一次转换、安装/e2e smoke 与 ON/OFF 对比；含通用模式说明与反例。 (`inference/vllm/guides/out-of-tree-gemm-plugin-writeback`, stable)
- [PPU-ZW810E vLLM 模型迁移基线（PPU SDK 2.2.0 / vLLM 0.27.0 Port 快照）](ppu-zw810e-model-porting-baselines.md) — 汇总 PPU-ZW810E（平头哥 T-Head）8 篇 vLLM 模型迁移 Port 历史快照：常规 BF16 栈（vLLM 0.27.0、torch 2.13.0、镜像 55454f6d）与 AWQ 量化专用镜像（deepseek-v4-flash awq-w8a8、minimax-m3-awq），含启动参数、量化插件配方、CPU 参考 prefix/top5 观测；全部为 reference_only 历史快照，尚未在当前目标机复验。 (`inference/vllm/guides/ppu-zw810e-model-porting-baselines`, draft)
- [PPU-ZW810E vLLM 服务调优与历史观测记录](ppu-zw810e-serving-tuning-recipes.md) — 汇总 PPU-ZW810E（平头哥 T-Head）8 篇 vLLM 0.27.0 / PyTorch 2.13.0（PPU SDK 2.2.0 镜像）服务调优/观测历史快照：glm-4.5-air、qwen3.5-35b-a3b、qwen3-8b、sage-a1-5、sage-evolve-35b 的配对倍率与回退项，调度 token 预算扫描、rejected/基线失败观测与 MiniMax-M3 AWQ 240.3 GiB/TP4/block-size 128 负载规格；全部为 reference_only 历史数据，含未验证设备门禁，尚未在当前目标机复验。 (`inference/vllm/guides/ppu-zw810e-serving-tuning-recipes`, draft)
- [vLLM-MetaX 服务参数推导 companion：mx-smi 空闲显存输入、保守常量与复制前硬约束](serve-params-proposal.md) — MetaX/MACA 工作流中 vLLM serve 参数推导的专属输入与约束：mx-smi 空闲卡最小 free 显存减 runtime_overhead 5.0 GB、headroom 0.5 GB、cudagraph_headroom 2.0 GB 后除以单卡物理总显存，floor 到 0.05、截断上限 0.95、低于 0.70 判废；显存输入归一化（带 MiB/MB ÷1024，裸值 >1024 按 MiB 折 GB，≤1024 按 GB）；MODEL_WEIGHT_SIZE_GB 用 du -sb 字节向上取整 GiB，ATTENTION_HEADS 按 config 键回退链提取；用户覆盖文件复制前双硬约束（TP×PP×DP≤空闲卡数、TP 整除 ATTENTION_HEADS）并记录 source_sha256/serve_params_sha256；另含 TP/PP/DP 默认值（safety_factor=1.2、max_pp=4）与 max_model_len margin/对齐默认值（margin=max(128, ceil(max_context_len×0.05))，向上对齐 128）及 4352 算例。来源为本地源仓的内部 workflow 规范清单，是启动前启发式而非 vLLM 源码行为或硬件实测；platforms 标 c500/c550/c600u 是栈可移植分类，非逐 SKU 验证。 (`inference/vllm/guides/serve-params-proposal`, stable)
- [上游 vLLM 的 torch.compile 集成（固定 checkout a19af6de）](torch-compile.md) — 基于上游 vllm-project/vllm 固定 checkout 提交 a19af6de 说明 CompilationMode 静态接口定义（NONE/STOCK_TORCH_COMPILE/DYNAMO_TRACE_ONCE/VLLM_COMPILE）、CompilationConfig 模式与后端、@support_torch_compile 动态形状、splitting_ops 分段编译、注意力 custom op 与分段 CUDA Graph；CompilationMode 静态定义与硬件无关（claim scope any），其余实现与硬件/运行支持范围保持 unknown。 (`inference/vllm/guides/torch-compile`, stable)
- [vLLM-MetaX 逐算子 CSV profiling：MACA 后端正则、trace 解析、BLAS 日志路线与 step2 交接](vllm-gemm-op-profiling-csv.md) — vLLM-MetaX（C500）上从 serve+bench --profile 到 profiler_OP_res1_tagged.csv 的规则与缺陷：torch.compile/图捕获铁律、CSV 10 列契约、tag_backend 14 条有序正则、GetProfilerInfo 的合并/phase/FLOPs 公式与多个 bug、gemm-only BLAS 日志路线（MACA_LAUNCH_BLOCKING/MXLOG_LEVEL、ProcessLog_GetSize 22 列）、脚本漂移及 step2 交接契约；均为源仓静态切片，未运行复测。 (`inference/vllm/guides/vllm-gemm-op-profiling-csv`, stable)
- [vLLM-metax csrc 非 KV 算子族：Attention、Mamba、MoE、cooperative_topk、Router GEMM 与 Activation 的 MACA 编译审计](vllm-metax-csrc-attention-mamba-moe-and-router-kernels.md) — 固定源码 vLLM-metax@2b99eff7 的 csrc/libtorch_stable 非 KV-cache 算子审计：CMake 两个目标（_C_stable_libtorch 与 _moe_C_stable_libtorch）真实编译清单与 USE_MACA 开关；attention_kernels.cuh 为未被任何 TU include 的孤儿头（WARP_SIZE=32 逻辑口径）、merge_attn_states 的 128-bit pack 与 -inf LSE 保护、CUTLASS MLA 入口在 MACA 恒抛 NotImplemented；selective_scan_fwd 的分块 float2 扫描与 (64/128)×(4/8/16) 启动表、MAX_DSTATE=256 与 APC chunk 语义；topk_softmax/topk_softplus_sqrt/grouped_topk 的 WARP_SIZE=32 断言、PDL 守卫差异、redux.sync 在 MACA 回退 cg::reduce 与 half 比较转 float；moe_align_block_size 小批阈值、CUB radix 排序与 mctlass 头映射、moe_wna16 的 __CUDA_ARCH__<800 守卫与 Marlin 绑定排除；cooperative_topk 在 MACA 退化为 top_k_per_row_decode；fp32_router_gemm 的 SM90+ 门控、B300 调参路径在 MACA 全部失效与 32-lane shfl 假设；minimax_reduce_rms 的 Lamport 工作区、activation 的 SITU/分组 FP8 常量与 132-SM 硬编码、ngram_embedding 的哈希索引；status draft，未编译、未上机。 (`inference/vllm/guides/vllm-metax-csrc-attention-mamba-moe-and-router-kernels`, draft)
- [vLLM-metax csrc 量化与 KV Cache 内核：libtorch_stable 的 MACA 适配、FP8/AWQ 量化与 MLA 融合](vllm-metax-csrc-quantization-and-kv-cache-kernels.md) — 固定源码 vLLM-metax@2b99eff7 的 csrc/libtorch_stable 算子实现与 MACA 适配层：reshape_and_cache / flash / MLA / fp8_ds_mla 656B / grouped 写入内核、gather 与 cp_gather_cache 的 head_dim 白名单、async_util 同步回退、cuda_compat 逻辑 warp=32、FP8 量化 kFp8QuantVecSize=16/block=256 与 SDK 3.9.1.6 子正规数修正、layernorm_quant 静态 FP8、AWQ DivModFast/4bit 重排/GPTQ 启动白名单、RoPE 与 QK-Norm 融合的 USE_MACA BF16 早退；status draft，源码核验、未上机实测。 (`inference/vllm/guides/vllm-metax-csrc-quantization-and-kv-cache-kernels`, draft)
- [vLLM-MetaX MoE Epilogue 与 Shared-Expert Gate 融合调用链和数值合约（vLLM 0.35 / C550）](vllm-metax-moe-epilogue-and-shared-expert-gate-fusion.md) — vLLM 0.35 MetaX 下 MoE epilogue（moe_sum + shared add）与 Qwen3.5/3.6 shared-expert gate（ReplicatedLinear 2048→1 + sigmoid + mul）的调用链、两次/三次 BF16 舍入契约、custom-op 注册与回退、trace 归因与 C550 实测；纠正 fused_experts_impl/MoERunner._forward_impl 旧入口假设；含 PROMOTE→serving 边界；draft。 (`inference/vllm/guides/vllm-metax-moe-epilogue-and-shared-expert-gate-fusion`, draft)
- [vLLM-metax Python 运行时架构：平台插件、Attention/MLA 后端、MoE Oracle/mctlassEx 分派与量化路由](vllm-metax-python-platform-attention-moe-and-quant-dispatch.md) — 固定源码 vLLM-metax@2b99eff7 的 vllm_metax Python 分派架构：MacaPlatformBase/MxsmlMacaPlatform/NonMxsmlMacaPlatform 的 OOT 枚举、ISA→capability 映射（isa>=16→8.9、15→8.6、10→8.0）、supports_fp8/verify_quantization 门控与 check_and_update_config 改写（禁用 cascade、强制 MLA prefill=FLASH_ATTN、追加 mx_sparse_attn_indexer/mx_deepseek_v4_attention、H={hidden} MoE 调参目录、sleep_backend cumem→macamem、warmup 开关）；attention 优先级（MLA: FLASHMLA/TRITON_MLA/FLASHMLA_SPARSE；非 MLA: FLASH_ATTN/TRITON_ATTN/FLASHINFER/FLEX/TURBOQUANT）与本地注册表（MiniMax M3 走可移植 Triton，CUTLASS_MSA/TRITON_MSA 均指向它）；FlashMLA/FlashAttention FA2/FA3 版本与几何、FlashInfer log2-LSE→ln 转换与 fast_decode_plan 替换、TritonMLA split-KV（max_splits=sm*2、min 512 work/split）、DSA/DSV4 稀疏 flash_mla 与 mx_* custom op；MoE oracle 优先级（FP8: DEEPGEMM/TRITON/BATCHED_DEEPGEMM/BATCHED_TRITON、INT8: TRITON/BATCHED_TRITON/BATCHED_DEEPGEMM、WNA16: 仅 TRITON、非量化: TRITON/BATCHED_TRITON）、mctlassEx FusedMoeGEMM Python API 的 get_kernel_m 联动 BLOCK_SIZE_M、filter_expert 契约、DeepEP LL/HT/naive 与 masked INT8/W4A8 约束；量化方法注册表（MacaFp8Config/MacaDeepseekV41FP8Config/MacaMxfp4Config/MacaMiniMaxM3MxFp8Config）与 OOT linear kernel（MctlassFp8BlockScaledMMKernel block-32、MctlassScaledMMLinearKernel、EmulationMxfp8LinearKernel、GPTQ/AWQ mp）；mcoplib/_C 预编译开关与 USE_PRECOMPILED_KERNEL 编译因子、CUDAGraphWrapper/sleep macamem/msprobe Worker；status draft，未上机。 (`inference/vllm/guides/vllm-metax-python-platform-attention-moe-and-quant-dispatch`, draft)
- [vLLM-MetaX W8A8 量化 Linear 类继承链与 monkey-patch 挂点](vllm-metax-w8a8-linear-class-hierarchy.md) — 从源仓参考文档记录 vLLM-MetaX W8A8 量化 Linear 的四类挂点（Layer → quant_method → scheme → scheme.kernel）、MctlassScaledMMLinearKernel 的 apply_weights 调用链、Qwen2MLP forward 与 _POSSIBLE_INT8_KERNELS OOT 注册；仅依据固定源仓文档切片，未核对 vllm_metax 源码或运行。 (`inference/vllm/guides/vllm-metax-w8a8-linear-class-hierarchy`, stable)
<!-- END GENERATED INDEX -->
