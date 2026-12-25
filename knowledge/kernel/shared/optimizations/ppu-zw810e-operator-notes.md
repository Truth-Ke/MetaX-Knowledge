---
type: Optimization
title: PPU-ZW810E 算子历史优化笔记（MLA YaRN RoPE Q / Relative Position Encoding / Indices to Multihot）
description: 整理 PPU-ZW810E（平头哥 T-Head）3 个算子的 reference_only 历史参考/候选对照：mla_yarn_rope_q（30/30 正确，几何平均 16.10×/15.96×，大形状 546.8→412.1 μs）、relative_position_encoding（几何平均 8.66×/8.51×）、indices_to_multihot（几何平均 12.59×/13.36×，last 重复语义）；保留设备标识冲突（BI-V150/ZW810E 同现）、unknown 版本与未在当前目标验收边界。
tags:
- task.optimization
- task.validation
- topic.operators
- topic.performance
- topic.precision
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: op-history-pp-indices-to-multihot
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/op-history-pp-indices-to-multihot.md
  locator: all/ppu-zw810e/op-history-pp-indices-to-multihot.md
  role: reference
- key: op-history-pp-mla-yarn-rope-q
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/op-history-pp-mla-yarn-rope-q.md
  locator: all/ppu-zw810e/op-history-pp-mla-yarn-rope-q.md
  role: reference
- key: op-history-pp-relative-position-encoding
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ppu-zw810e/op-history-pp-relative-position-encoding.md
  locator: all/ppu-zw810e/op-history-pp-relative-position-encoding.md
  role: reference
aliases:
- PPU
- ZW810E
- T-Head
- 平头哥
- ppu-zw810e-operator-notes
- mla_yarn_rope_q
- relative_position_encoding
- indices_to_multihot
- PPU 算子历史优化笔记
platforms:
- ppu-zw810e
vendor: ppu
hardware_binding: vendor_specific
claims:
- id: ppu-opnotes-env-device-boundary
  kind: doc
  section: 共同软件环境与设备标识冲突
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
  evidence:
  - op-history-pp-indices-to-multihot
  - op-history-pp-mla-yarn-rope-q
  - op-history-pp-relative-position-encoding
- id: ppu-opnotes-mla-yarn-rope-q
  kind: doc
  section: MLA YaRN RoPE Q 性能对照
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
  evidence:
  - op-history-pp-mla-yarn-rope-q
- id: ppu-opnotes-relative-position-encoding
  kind: doc
  section: Relative Position Encoding 性能对照
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
  evidence:
  - op-history-pp-relative-position-encoding
- id: ppu-opnotes-indices-to-multihot
  kind: doc
  section: Indices to Multihot 性能对照
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
  evidence:
  - op-history-pp-indices-to-multihot
- id: ppu-opnotes-unaccepted-boundary
  kind: doc
  section: 未验收边界与复测缺口
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
  evidence:
  - op-history-pp-indices-to-multihot
  - op-history-pp-mla-yarn-rope-q
  - op-history-pp-relative-position-encoding
gaps:
- 全部 3 篇为 reference_only 历史对照；设备标识同时出现 Iluvatar BI-V150 与 PPU-ZW810E，硬件型号未经独立确认，按 PPU 归类仅为检索。
- 版本边界、驱动、PyTorch、编译器版本与运行时套件均为 unknown；镜像 digest 只标识复现配置，未核实运行时组件。
- 尚未在当前目标机独立复验，历史运行未在 PPU-ZW810E 目标机验收；倍率仅对原始输入/候选/参考/种子有效，不能作为任一型号验收或跨记录拼接。
- CPU 顶层张量字节核对仅覆盖顶层输入，不含嵌套字典/模型参数/输出；relative_position_encoding 的 case_00 固定 CUDA 输入需 CUDA。
- 候选片段仅适用原始设备和输入，可能复用同一候选；多处实现同时变化时未隔离单一根因；indices_to_multihot 的重复索引分支未在所列用例覆盖。
---

# PPU-ZW810E 算子历史优化笔记（MLA YaRN RoPE Q / Relative Position Encoding / Indices to Multihot）

> 边界声明：本卡整理 3 篇 reference_only 历史算子对照（源快照 `wopeizl/knowledge@47faf935`），记录参考 → 候选的耗时、倍率、误差与候选片段，未在当前目标验收。设备标识存在冲突：历史设备描述同时出现 Iluvatar BI-V150 与 PPU-ZW810E，复现工具链为 PPU SDK；此处沿用 PPU-ZW810E 分类仅为检索，硬件型号未经独立确认，待复验。不能把表中倍率用作任一型号的验收依据。

## 共同软件环境与设备标识冲突

- 3 篇共享同一历史复现配置：版本边界 `unknown`、驱动 `unknown`、PyTorch `unknown`；编译器 `nvcc (PPU SDK, CUDA-source compatible)`（编译器版本 `unknown`），运行时套件 `unknown`；配置指定镜像 `sha256:55454f6df5e6a63f3d53741962615225cac4b562505f1584c0166eaf2bacb168`。
- 设备标识冲突：历史设备描述同时写有 Iluvatar BI-V150 和 PPU-ZW810E，复现工具链为 PPU SDK。本卡按 PPU-ZW810E 分类以便检索，但硬件型号未经独立确认；复测前先读取实际设备型号，不能把表中倍率用作任一型号的验收依据。
- 镜像摘要只标识复现配置，未独立核实执行时加载的组件；`unknown` 表示未留存版本，不能据此推断跨版本精度或性能。复测时须记录实际版本、重新生成输入、核对误差，并同轮测量参考与候选基线。
- 判定口径：对相同输入先按元素检查绝对误差不超过 `atol + rtol × |参考值|`，再交替测量参考和候选；候选耗时超过参考才算回退。原始记录采用 8 次预热、15 轮、每轮 20 次；每行时间单位为 μs，倍率 = 同用例参考耗时 / 候选耗时，倍率 < 1 表示回退。形状按原输入顺序列出；不同种子、参考或记录不能拼成一次测量。
- CPU 核对只比对原回执中顶层输入张量的连续 SHA-256 字节（不涵盖嵌套字典、模型参数或输出）；返回 False 时只可作为同形状实验，不能沿用历史结论。代码片段与原候选仅适用于该设备和原始输入，省略处不代表可直接拼接，调用签名需与工具链同时复核。

## MLA YaRN RoPE Q 性能对照

- 输入顺序 `forward(q, cos_sin)`；典型大形状 `bfloat16[5120×32×576], float32[2048×64]` → `bfloat16[5120×32×576]`；容差 `atol=1e-05, rtol=0.0001`。输入构造常量 `LENS=[512,1024,2048,1536]`、`H=32`、`QK=512`、`EMB=64`；10 组形状含 `[1]`、`[1,7]`、`[3,5,9]`、`[16,1,15]`、`[64,64]`、`[100]`、`[7,13,29,31]`、`[512,1024,2048,1536]`、`[2,3,5,7,11]`、`[33]`。
- 种子 67（第 1 组）：正确 30/30，几何平均 **16.09829×**，最慢相对表现 `case_18` 的 **1.325709×**，回退 0 例；最低倍率输入即上述大形状（546.824 → 412.12 μs，1.326856×），最大绝对误差 0，CPU 顶层张量 30/30 字节一致。
- 种子 2583701（第 2 组）：正确 30/30，几何平均 **15.96411×**，最慢相对表现 `case_00` 的 **1.325591×**，回退 0 例；最低倍率输入同上（`case_00`: 546.154 → 412.008 μs，1.325591×），最大绝对误差 0，CPU 顶层张量 30/30 字节一致。
- 候选耗时最长记录：种子 67 索引 0 为 546.824 → 412.12 μs（1.326856×）；种子 2583701 索引 28 为 546.88 → 412.052 μs（1.327211×）；两例最大绝对误差均 0，顶层张量字节一致。
- 收益分布：小形状约 23–26×（例如 `bfloat16[1×1×18], float32[1×2]` 149.038 → 6.306 μs，23.63432×；`bfloat16[8×2×40], float32[7×8]` 156.844 → 6.336 μs，24.75442×），`bfloat16[128×32×576]` 约 13.8–14.0×，大形状 `[5120×32×576]` 约 1.32×。
- 候选实现要点：`pair < base/2` 区间直接复制 `q`；否则 `j = pair - base/2`，用 `lens` 累积和定位 `seq`，读取 `q[row+base+2j]`、`q[row+base+2j+1]` 并转 fp32，再取 `cos_sin[seq*emb+j]` 与 `cos_sin[seq*emb+emb/2+j]` 做 YaRN 配对旋转。复验需核对：`cos_sin` 按变长序列的 `seq`（累计长度）取行而非全局 token；`EMB` 半宽配对；不同 `lens` 的累计边界。

## Relative Position Encoding 性能对照

- 输入顺序 `forward(asym_id, residue_index, entity_id, token_index, sym_id)`；典型输入 5 个 `int64[512]` + 模型参数 `float32[128×139]` → `float32[512×512×128]`；容差 `atol=1e-05, rtol=0.0001`。
- 种子 2583701（第 1 组）：正确 30/30，几何平均 **8.656302×**，最慢相对表现 `case_21` 的 **1.817548×**，回退 0 例；最低倍率输入 `int64[511]×5` + 模型参数 `float32[64×47]` → `float32[511×511×64]`；CPU 顶层张量 29 例字节一致、0 例仅类型与形状一致、1 例需 CUDA（`case_00` 为固定 CUDA 输入）。
- 种子 67（第 2 组）：正确 30/30，几何平均 **8.508028×**，最慢相对表现 `case_21` 的 **1.811166×**，回退 0 例；最低倍率输入同上；CPU 顶层张量 29 例字节一致、0 例仅类型与形状一致、1 例需 CUDA。
- 候选耗时最长记录：种子 2583701 索引 10 为 1364.714 → 559.03 μs（2.441218×，最大绝对误差 `5.960464e-08`）；种子 67 索引 22 为 1357.872 → 563.996 μs（2.407592×，最大绝对误差 `5.960464e-08`）。小形状 6.4–23 μs 对 343–367 μs（约 50–55×），`n=512` 大形状约 2.4×。
- 候选实现要点：`group1 = 2*(r_max+1)`、`group2 = group1`、`in_dim = group1+group2+1+2*(s_max+1)`；对每个 `lane` 取 `weight` 行，`value = row[d_pos] + row[group1 + d_tok]`；若 `same_entity` 再加 `row[group1+group2]`；再加 `row[group1+group2+1+d_chain]`；写入 `out[pair*channels+lane]`。输入构造 `N_TOKEN=256, N_CHAIN=2, R_MAX=32, S_MAX=2, C_Z=128`；12 组 `_CASE_SPECS` 覆盖 `(1,8,1,16)`、`(7,16,2,32)`、`(17,32,2,128)`、`(64,8,1,64)`、`(128,64,4,256)`、`(255,32,2,128)`、`(257,16,2,32)`、`(300,64,1,256)`、`(511,8,4,64)`、`(512,32,2,128)`、`(2,4,0,16)`、`(33,2,1,8)`。
- 复验注意：输出为 `pair×pair×channels` 成对相对位置编码，需同时核对 `same_entity`、residue/token/sym 四类索引与 `r_max`/`s_max` 边界；`case_00` 固定 CUDA 输入无法在 CPU 复现（1 例需 CUDA），其余 29 例顶层张量字节一致仅说明输入侧一致。

## Indices to Multihot 性能对照

- 输入顺序 `forward(indices, probs)`；典型输入 `int64[16384×8], float32[16384×8]` → 三个输出 `int32[16384×256], float32[16384×256], int32[16384×256]`；容差 `atol=1e-05, rtol=0.0001`；输入常量 `T=16384, E=256, TOPK=8`。
- 种子 2583701（第 1 组）：正确 30/30，几何平均 **12.59488×**，最慢相对表现 `case_00` 的 **2.73943×**，回退 0 例；最低倍率 85.914 → 31.362 μs（2.73943×），最大绝对误差 0，CPU 顶层张量 30/30 字节一致。
- 种子 67（第 2 组）：正确 30/30，几何平均 **13.3629×**，最慢相对表现 `case_00` 的 **2.647426×**，回退 0 例；最低倍率 83.108 → 31.392 μs（2.647426×），最大绝对误差 0，CPU 顶层张量 30/30 字节一致。
- 收益分布：小形状 5.2–6.0 μs 对 81–86 μs（约 14–16×）；`8192×16` 为 3.51–3.71×（23.37–23.39 μs）；`16384×8` 大形状为 2.65–2.74×。12 组 `_CASE_SPECS` 覆盖 `(1,1,1)`、`(7,2,1)`、`(17,8,8)`、`(64,256,4)`、`(255,64,8)`、`(257,8,5)`、`(511,128,8)`、`(128,16,8)`、`(1000,4,4)`、`(4096,17,8)`、`(8192,256,16)`、`(33,8,3)`，全部 `duplicate=False`（`randperm` 无重复）；代码另支持重复索引分支。
- 候选实现要点：对每 row 的 `topk` 槽位，`expert = indices[row*topk+k]`；越界（`<0` 或 `>=experts`）跳过；扫描后续槽位检查同一 `expert` 是否再次出现，仅保留最后一次出现（`last` 语义）；写 `multihot[base+expert]=1`、`prob_out[base+expert]=probs[row*topk+k]`、`pos_map[base+expert]=k`，其中 `base = row*experts`。重复专家只保留最后位置是行为契约。
- 复验注意：三个输出张量（multihot、prob、pos_map）必须同时核对；默认输入用 `randperm(E)[:TOPK]` 保证专家不重复，重复输入路径需单独造数（`case_id % ... duplicate` 分支）；CPU 顶层张量检查覆盖 30 例字节一致。

## 未验收边界与复测缺口

- 3 篇均为 reference_only 历史对照，未在当前 PPU-ZW810E 目标机验收；倍率仅对原始输入、候选实现、参考与种子有效，不能作为任一型号的验收依据或跨记录拼接。
- 设备标识冲突（Iluvatar BI-V150 与 PPU-ZW810E 同现）与 `unknown` 版本/驱动/PyTorch/编译器/运行时套件使复现环境不确定；镜像 digest 只标识配置。
- 候选实现片段仅适用于该设备和原始输入；多处实现同时变化时未隔离单一根因；不同种子/参考/记录不能拼成一次测量。
- CPU 顶层张量字节核对不涵盖嵌套字典、模型参数或输出；`relative_position_encoding` 的 `case_00` 固定 CUDA 输入需 CUDA；小形状收益主要来自 launch/调度差异，不能直接外推到真实业务负载。
- `indices_to_multihot` 的重复索引分支在所列用例中 `duplicate=False`，未覆盖重复专家路径的数值验收；`mla_yarn_rope_q` 与 `relative_position_encoding` 的跨形状泛化需重测。
