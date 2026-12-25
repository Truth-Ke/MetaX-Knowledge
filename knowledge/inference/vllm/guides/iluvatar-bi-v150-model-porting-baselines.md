---
type: Guide
title: Iluvatar BI-V150 vLLM 模型迁移基线（CoreX 4.4.0 / vLLM 0.24.0–0.35.0 Port 快照）
description: 汇总 Iluvatar BI-V150（天数智芯 CoreX 4.4.0）8 篇 vLLM 模型迁移 Port 历史快照：vLLM 0.24.0+empty/0.35.0、torch 2.7.1+corex.4.4.0、启动参数与镜像/下载版本、MoE/GDN/Qwen4 兼容补丁、CPU 参考 common_prefix 与 top5_overlap 观测；全部为 reference_only 历史快照，尚未在当前目标机复验。
tags:
- task.migration
- task.validation
- topic.model_serving
- topic.deployment
- topic.precision
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: port-deepseek-v2-lite-bf16-vllm-serving-tp2-v024
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/iluvatar-bi-v150/port-deepseek-v2-lite-bf16-vllm-serving-tp2-v024.md
  locator: vllm/iluvatar-bi-v150/port-deepseek-v2-lite-bf16-vllm-serving-tp2-v024.md
  role: reference
- key: port-glm-4-5-air-bf16-vllm-serving-tp8-v024
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/iluvatar-bi-v150/port-glm-4-5-air-bf16-vllm-serving-tp8-v024.md
  locator: vllm/iluvatar-bi-v150/port-glm-4-5-air-bf16-vllm-serving-tp8-v024.md
  role: reference
- key: port-minimax-m3-vllm-serving-awq-full-v024
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/iluvatar-bi-v150/port-minimax-m3-vllm-serving-awq-full-v024.md
  locator: vllm/iluvatar-bi-v150/port-minimax-m3-vllm-serving-awq-full-v024.md
  role: reference
- key: port-qwen3-30b-a3b-vllm-serving-tp4-tgs-20261215
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/iluvatar-bi-v150/port-qwen3-30b-a3b-vllm-serving-tp4-tgs-20261215.md
  locator: vllm/iluvatar-bi-v150/port-qwen3-30b-a3b-vllm-serving-tp4-tgs-20261215.md
  role: reference
- key: port-qwen3-30b-a3b-vllm-serving-tp4-v024
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/iluvatar-bi-v150/port-qwen3-30b-a3b-vllm-serving-tp4-v024.md
  locator: vllm/iluvatar-bi-v150/port-qwen3-30b-a3b-vllm-serving-tp4-v024.md
  role: reference
- key: port-qwen3-4b-instruct-2507-vllm-serving-tp1-v024
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/iluvatar-bi-v150/port-qwen3-4b-instruct-2507-vllm-serving-tp1-v024.md
  locator: vllm/iluvatar-bi-v150/port-qwen3-4b-instruct-2507-vllm-serving-tp1-v024.md
  role: reference
- key: port-qwen3-5-35b-a3b-vllm-serving-tp4-gdn-v024
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/iluvatar-bi-v150/port-qwen3-5-35b-a3b-vllm-serving-tp4-gdn-v024.md
  locator: vllm/iluvatar-bi-v150/port-qwen3-5-35b-a3b-vllm-serving-tp4-gdn-v024.md
  role: reference
- key: port-qwen4-35b-a3b-vllm-serving-tp8-v035
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/iluvatar-bi-v150/port-qwen4-35b-a3b-vllm-serving-tp8-v035.md
  locator: vllm/iluvatar-bi-v150/port-qwen4-35b-a3b-vllm-serving-tp8-v035.md
  role: reference
aliases:
- Iluvatar
- BI-V150
- CoreX
- ivcore
- 天数智芯
- iluvatar-bi-v150-model-porting-baselines
- BI-V150 vLLM port 基线
- CoreX vLLM 0.24 port
platforms:
- iluvatar-bi-v150
vendor: iluvatar
hardware_binding: vendor_specific
claims:
- id: iluvatar-port-toolchain-boundary
  kind: doc
  section: 迁移矩阵与工具链边界
  scope:
    platforms:
    - iluvatar-bi-v150
    vendor: iluvatar
    framework: vllm
  evidence:
  - port-deepseek-v2-lite-bf16-vllm-serving-tp2-v024
  - port-glm-4-5-air-bf16-vllm-serving-tp8-v024
  - port-minimax-m3-vllm-serving-awq-full-v024
  - port-qwen3-30b-a3b-vllm-serving-tp4-tgs-20261215
  - port-qwen3-30b-a3b-vllm-serving-tp4-v024
  - port-qwen3-4b-instruct-2507-vllm-serving-tp1-v024
  - port-qwen3-5-35b-a3b-vllm-serving-tp4-gdn-v024
  - port-qwen4-35b-a3b-vllm-serving-tp8-v035
- id: iluvatar-port-model-matrix
  kind: doc
  section: 模型迁移矩阵
  scope:
    platforms:
    - iluvatar-bi-v150
    vendor: iluvatar
    framework: vllm
  evidence:
  - port-deepseek-v2-lite-bf16-vllm-serving-tp2-v024
  - port-glm-4-5-air-bf16-vllm-serving-tp8-v024
  - port-minimax-m3-vllm-serving-awq-full-v024
  - port-qwen3-30b-a3b-vllm-serving-tp4-tgs-20261215
  - port-qwen3-30b-a3b-vllm-serving-tp4-v024
  - port-qwen3-4b-instruct-2507-vllm-serving-tp1-v024
  - port-qwen3-5-35b-a3b-vllm-serving-tp4-gdn-v024
  - port-qwen4-35b-a3b-vllm-serving-tp8-v035
- id: iluvatar-port-compat-details
  kind: code
  section: 兼容补丁与运行时细节
  scope:
    platforms:
    - iluvatar-bi-v150
    vendor: iluvatar
    framework: vllm
  evidence:
  - port-deepseek-v2-lite-bf16-vllm-serving-tp2-v024
  - port-glm-4-5-air-bf16-vllm-serving-tp8-v024
  - port-minimax-m3-vllm-serving-awq-full-v024
  - port-qwen3-30b-a3b-vllm-serving-tp4-tgs-20261215
  - port-qwen3-30b-a3b-vllm-serving-tp4-v024
  - port-qwen3-4b-instruct-2507-vllm-serving-tp1-v024
  - port-qwen3-5-35b-a3b-vllm-serving-tp4-gdn-v024
  - port-qwen4-35b-a3b-vllm-serving-tp8-v035
- id: iluvatar-port-precision-observations
  kind: doc
  section: 精度判定与请求观测
  scope:
    platforms:
    - iluvatar-bi-v150
    vendor: iluvatar
    framework: vllm
  evidence:
  - port-deepseek-v2-lite-bf16-vllm-serving-tp2-v024
  - port-glm-4-5-air-bf16-vllm-serving-tp8-v024
  - port-minimax-m3-vllm-serving-awq-full-v024
  - port-qwen3-30b-a3b-vllm-serving-tp4-tgs-20261215
  - port-qwen3-30b-a3b-vllm-serving-tp4-v024
  - port-qwen3-4b-instruct-2507-vllm-serving-tp1-v024
  - port-qwen3-5-35b-a3b-vllm-serving-tp4-gdn-v024
  - port-qwen4-35b-a3b-vllm-serving-tp8-v035
- id: iluvatar-port-gaps
  kind: doc
  section: 复测与未决边界
  scope:
    platforms:
    - iluvatar-bi-v150
    vendor: iluvatar
    framework: vllm
  evidence:
  - port-deepseek-v2-lite-bf16-vllm-serving-tp2-v024
  - port-glm-4-5-air-bf16-vllm-serving-tp8-v024
  - port-minimax-m3-vllm-serving-awq-full-v024
  - port-qwen3-30b-a3b-vllm-serving-tp4-tgs-20261215
  - port-qwen3-30b-a3b-vllm-serving-tp4-v024
  - port-qwen3-4b-instruct-2507-vllm-serving-tp1-v024
  - port-qwen3-5-35b-a3b-vllm-serving-tp4-gdn-v024
  - port-qwen4-35b-a3b-vllm-serving-tp8-v035
gaps:
- 全部 8 篇为 reference_only 历史 Port 快照，尚未在当前目标机独立复验；直接运行、打包运行与独立参考精度须分别核对。
- 前缀/Top-5 仅覆盖每例 2 条提示的观测；minimax-m3 仅覆盖 256 token、单序列、每批 64 与短窗口稠密注意力，且参考为 ppu-zw810e 跨目标结果。
- 镜像摘要只标识配置；qwen3-4b 的 sitecustomize/vendor_packages、qwen3-5-35b 的导入顺序与头维展开、qwen4 的缺失算子补齐与 torch GDN/FLA/causal_conv1d 均需在目标机重新核对。
- torch 回退以数值正确为目标，不代表厂商融合算子性能；qwen3-30b-a3b tgs 的单流 1.8545 tok/s 与近似并列翻转仅是该批次观测。
- 独立参考仅 CPU（minimax 例外）且无阈值判定批次仅列观测；缺少当前机器的配对性能、长上下文与稳定性验证。
---

# Iluvatar BI-V150 vLLM 模型迁移基线

> 边界声明：本卡整理 8 篇 reference_only 历史 Port 快照（源快照 `wopeizl/knowledge@47faf935`），仅用于复测，尚未在当前目标机复验。案例中直接运行、打包运行和独立参考精度须分别核对；前缀与 Top-5 数字按原始请求顺序列出，是观测值，不是验收结论。

## 迁移矩阵与工具链边界

- 常规栈：`vLLM 0.24.0+empty`（PyPI sdist `vllm-0.24.0.tar.gz`，sha256 `0862453adc1f3339f1a0c9dca1179c34d6ed6e118f87b6e5bddd120af614ac66`）、`torch 2.7.1+corex.4.4.0`、Python 3.10.18、Transformers 5.20.2、FlagGems 5.0.2、`toolchain corex 4.4.0 / cuda_compat 10.2 / driver 4.4.0 / ix_ml 4.4.0`；`qwen4-35b-a3b` 例外，使用 vLLM 0.35.0 / Python 3.12.11 / Transformers 5.26.0。
- 镜像身份（前缀，仅标识配置）：`sha256:fe0f412eb8b5…`（deepseek-v2-lite、glm-4.5-air、minimax-m3）、`sha256:f1d9141db030…`（qwen3-4b-instruct-2507）、`sha256:56ec0b0acdd2…`（qwen3-30b-a3b 两例、qwen3-5-35b-a3b）、`sha256:9b701d41ad9d…`（qwen4-35b-a3b）。
- 运行边界：CoreX 负责设备执行，上游 vLLM 负责调度与服务；先核对版本与运行时注入顺序，再查模型专用兼容实现。下文 torch 回退以数值正确为目标，不能据此推断厂商已提供同等性能的融合算子。
- 共同请求口径：每例 2 条对照（普通/流式提示），从第一个 token 起逐位比较，首次不等停止累计前缀；首步 Top-5 取参考与目标集合的交集大小；独立参考为 CPU（`cpu-fp32`/`cpu-bf16`/`cpu`），`minimax-m3` 例外以 `ppu-zw810e` 为跨目标参考。未列默认值需按运行环境核查。
- 下载版本与启动参数：`d174ca84ff4d`（deepseek-v2-lite）、`0876fc4bacf0`（glm-4.5-air）、`05ced1e9ca71`（minimax-m3）、`e840b8a04a01`（qwen3-30b-a3b）、`2de2439ea21b`（qwen3-4b-instruct-2507）、`7f6648bb7e5a`（qwen3-5-35b-a3b）、`be841953a262`（qwen4-35b-a3b）；显式启动选项与请求/协议记录见各源文档。

## 模型迁移矩阵

| 案例（源 key） | 模型/架构 | 并行/上下文与关键启动选项 | 兼容要点 | 独立参考与精度观测 | 镜像/下载版本 |
|---|---|---|---|---|---|
| `port-deepseek-v2-lite-bf16-vllm-serving-tp2-v024` | DeepseekV2ForCausalLM · bf16 | TP2；ctx 4096；`--enforce-eager`；关闭前缀缓存；`--trust-remote-code` | CoreX 4.4 接入 vLLM 0.24；核对 MoE 路由/专家权重/分片；缺 FlagGems MoE 算子时 torch 逐专家 GEMM | cpu-bf16；2/2 全覆盖；前缀 4、4；Top-5 4、4 | fe0f412e… / d174ca84ff4d |
| `port-glm-4-5-air-bf16-vllm-serving-tp8-v024` | Glm4MoeForCausalLM · bf16 | TP8；ctx 2048；seqs 8；batched 2048；mem 0.9；eager；前缀缓存关 | CoreX 4.4 接入 vLLM 0.24；核对 MoE 路由/专家权重/分片；以独立参考判断兼容路径 | cpu-fp32；2/2 全覆盖；前缀 4、4；Top-5 5、5 | fe0f412e… / 0876fc4bacf0 |
| `port-minimax-m3-vllm-serving-awq-full-v024` | MiniMaxM3SparseForCausalLM · bf16 + compressed-tensors AWQ INT4（pack-quantized, group 32, asymmetric） | TP8；ctx 256；seqs 1；batched 64；mem 0.993；eager；前缀缓存关 | 每卡完整 AWQ 文本权重 ~30.48 GiB，KV 余量 ~0.33 GiB；2048 分配失败改 256/单序列/64，短窗口用稠密注意力；结论仅覆盖该窗口；`compressed_tensors 0.17.0` | **ppu-zw810e**（跨目标参考）；2/2 全覆盖；前缀 16、16；Top-5 5、5 | fe0f412e… / 05ced1e9ca71 |
| `port-qwen3-30b-a3b-vllm-serving-tp4-v024` | Qwen3MoeForCausalLM · bf16 | TP4；ctx 2048；seqs 8；batched 2048；mem 0.9；eager；前缀缓存关 | CoreX 4.4 接入 vLLM 0.24；核对 MoE 路由/专家权重/分片；含 triton 3.1.0+corex.4.4.0 | cpu；2/2 全覆盖；前缀 4、4；Top-5 5、5 | 56ec0b0a… / e840b8a04a01 |
| `port-qwen3-30b-a3b-vllm-serving-tp4-tgs-20261215` | Qwen3MoeForCausalLM · bf16 | 同上一行（TP4、ctx 2048、seqs 8、batched 2048、mem 0.9、eager、前缀缓存关） | 与 v024 同下载版本/同镜像批次；普通与流式同题；另一题近似并列致最高分 token 翻转，未纳入一致性声明 | cpu；2/2 全覆盖；前缀 4、4；Top-5 5、5；单流生成 128 token 为 1.8545 tok/s | 56ec0b0a… / e840b8a04a01 |
| `port-qwen3-4b-instruct-2507-vllm-serving-tp1-v024` | Qwen3ForCausalLM · bf16 | TP1；ctx 4096；eager；`--trust-remote-code` | CoreX torch 2.7.1 接入 vLLM 0.24；先由 sitecustomize 处理 float4 等接口差异，再应用归档厂商适配；检查普通与流式返回；vendor_packages flash_attn 2.6.3+corex.4.4.0 / ixformer 0.7.0+corex.4.4.0 / triton 3.1.0+corex.4.4.0 | cpu-fp32；2/2 全覆盖；前缀 16、16；Top-5 5、5 | f1d9141d… / 2de2439ea21b |
| `port-qwen3-5-35b-a3b-vllm-serving-tp4-gdn-v024` | Qwen3_5MoeForConditionalGeneration · bf16 | TP4；ctx 4096；eager；前缀缓存关；`--trust-remote-code` | CoreX 上 GDN 编译结果存在偏差，改走 torch；12 月 14 日会话定位两处额外问题：导入顺序会覆盖补丁、GQA 4 头与 8 头未对齐；修正注入时机并展开头维后核对混合注意力输出 | cpu；2/2 全覆盖；前缀 4、4；Top-5 5、5 | 56ec0b0a… / 7f6648bb7e5a |
| `port-qwen4-35b-a3b-vllm-serving-tp8-v035` | Qwen4ExpForConditionalGeneration · bf16 | TP8；ctx 2048；seqs 1；batched 2048；mem 0.9；eager；前缀缓存关；vLLM 0.35.0 | 补齐词嵌入、分组 Top-K 路由与 MoE 汇总等缺失算子；GDN/FLA/causal_conv1d 用 torch；2048 token 预算内以稠密注意力代替 QSA，超出预算应拒绝 | cpu；2/2 全覆盖；前缀 4、4；Top-5 5、5 | 9b701d41… / be841953a262 |

## 兼容补丁与运行时细节

- 通用安装路径：CoreX 4.4 上接入上游 vLLM 0.24，按归档方式安装兼容模块；重点核对 MoE 路由、专家权重和分片。缺少对应 FlagGems MoE 算子时用 torch 逐专家执行 GEMM（deepseek-v2-lite），其余 MoE 模型以独立参考输出判断兼容路径（glm-4.5-air、qwen3-30b-a3b）。
- qwen3-4b-instruct-2507：先由 `sitecustomize` 处理 `float4` 等接口差异，再应用归档内厂商适配；归档依赖包含 `flash_attn 2.6.3+corex.4.4.0`、`ixformer 0.7.0+corex.4.4.0`、`triton 3.1.0+corex.4.4.0`、`tokenizers 0.23.3`。
- qwen3-5-35b-a3b（GDN）：CoreX 上的 GDN 编译结果存在偏差，改走 torch；12 月 14 日会话定位到两处额外问题——导入顺序会覆盖补丁、GQA 的 4 头与 8 头未对齐；修正注入时机并展开头维，再核对混合注意力输出。
- qwen3-30b-a3b（tgs 记录）：普通与流式请求使用同一题；另一题的近似并列导致最高分 token 翻转，未纳入一致性声明；记录单流生成 128 token 为 1.8545 tok/s（仅该历史记录观测，不是吞吐结论）。
- qwen4-35b-a3b（vLLM 0.35.0）：补齐词嵌入、分组 Top-K 路由与 MoE 汇总等缺失算子；GDN、FLA 和 causal_conv1d 用 torch 执行；在 2048 token 预算内以稠密注意力代替 QSA，超出预算应拒绝。
- minimax-m3：`compressed-tensors 0.17.0`；完整 AWQ 文本权重每卡约 30.48 GiB、KV 余量约 0.33 GiB；2048 上下文分配失败，改为 256 token、单序列、每批最多 64 token，并在短窗口使用稠密注意力；结论仅覆盖该窗口，不能外推到完整上下文。
- torch 回退的边界：以上回退以数值正确为目标，不能据此推断厂商已提供同等性能的融合算子；归档没有给出这些模型专属内核改写的性能证据。

## 精度判定与请求观测

- 判定方法：从第一个 token 起逐位比较，首次不等停止累计前缀；首步 Top-5 取两个集合交集大小；未给出阈值的批次只列观测；独立参考为 CPU fp32/bf16（`minimax-m3` 为 ppu-zw810e 跨目标参考）。
- 逐例摘要（按源文档顺序）：deepseek-v2-lite 参考 cpu-bf16，2 条前缀 4、4，Top-5 4、4，2/2 覆盖完整参考序列；glm-4.5-air 参考 cpu-fp32，前缀 4、4，Top-5 5、5，2/2；minimax-m3 参考 ppu-zw810e，前缀 16、16，Top-5 5、5，2/2；qwen3-30b-a3b v024 与 tgs 均参考 cpu，前缀 4、4，Top-5 5、5，2/2；qwen3-4b-instruct-2507 参考 cpu-fp32，前缀 16、16，Top-5 5、5，2/2；qwen3-5-35b-a3b 参考 cpu，前缀 4、4，Top-5 5、5，2/2；qwen4-35b-a3b 参考 cpu，前缀 4、4，Top-5 5、5，2/2。
- 直接运行与打包运行：8 例的最短匹配前缀在直接与打包记录中一致（源文档给出成对前缀）；打包初测、直接复核、打包复核的原始 token/top-5 数组见各源文档。相同前缀与 Top-5 仅为该 2 条提示上的观测，不能替代独立精度评测。
- 需单独保留的反例：qwen3-30b-a3b tgs 的另一题出现近似并列导致的最高分 token 翻转，已从一致性声明排除；minimax-m3 的 `ppu-zw810e` 参考不是 CPU 参考且窗口限制为 256，跨目标一致不等于目标机精度证明。

## 复测与未决边界

- 全部 8 篇为 reference_only 历史快照，尚未在当前目标机复验；直接运行、打包运行与独立参考精度须分别核对，镜像摘要仅标识配置，未核实运行时组件。
- 所有前缀与 Top-5 观测只覆盖源文档给出的 2 条提示；`minimax-m3` 仅覆盖 256 token/单序列/每批 64/短窗口稠密注意力；不具备长上下文、吞吐与稳定性结论。
- qwen3-4b-instruct-2507 依赖 sitecustomize 与厂商适配；qwen3-5-35b-a3b 依赖导入顺序修复与头维展开；qwen4-35b-a3b 依赖补齐词嵌入/分组 Top-K/MoE 汇总与 torch GDN/FLA/causal_conv1d；这些补丁的加载路径与版本需逐项核准。
- torch 回退只保证数值正确目标，不代表性能或融合算子能力；`flash_attn`/`ixformer`/`triton` 版本只在 qwen3-4b-instruct-2507 记录中给出。
- qwen3-30b-a3b tgs 的单流 1.8545 tok/s 是历史观测；其近似并列翻转提示需要更严格采样/解码判定；不能把两行同下载版本记录互相替代。
