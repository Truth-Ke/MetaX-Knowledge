---
name: mctriton-knowledge-query
description: 查询 mcTriton/maca backend 使用、编译/分派约束与迁移边界。
---

# mcTriton Knowledge Query

## 触发例
- 问 mcTriton 3.x/3.6 分支、MACA lowering、tile/autotune 或与 Triton/CUDA 的差异。

## 调用命令
```bash
# 默认查询 stable
python3 .metax-knowledge/bin/knowledge_query.py search --domain kernel --technology mctriton --json
python3 .metax-knowledge/bin/knowledge_query.py search "mctriton" --platform c500 --json
python3 .metax-knowledge/bin/knowledge_query.py read kernel/shared/guides/mctriton --json

# 显式查看 mcTriton API/约束/Inductor 启发式/vLLM-SGLang 排坑/算子设计草稿卡（kernel/mctriton/{apis,guides}）
python3 .metax-knowledge/bin/knowledge_query.py search --domain kernel --technology mctriton --status draft --json
python3 .metax-knowledge/bin/knowledge_query.py search "mcTriton wave64 Gluon" --vendor metax --status all --json
```
默认只查 `stable`，不强制 draft；`--platform c500` 自动推导 `vendor=metax` 并匹配 claim 明确支持 c500 或 `any` 的卡，`unknown` 不命中；`kernel/mctriton/*` 均属 `vendor: metax` + `hardware_binding: vendor_specific`。草稿需显式 `--status draft` 或 `--status all`，引用时须保留 `verify.unverified` 与草稿边界说明。

## 首搜偏题时
先查原始编译诊断，再按原语名和布局拆查。相近的 Triton 符号要核对目标后端和版本。 参见[同范围改写与分解查询](../knowledge-query/references/query-refinement.md)。

## 步骤与证据顺序
1. 用 domain/technology 或原始符号定位 language/guide/operator 卡。
2. 核对卡片内版本/分支、编译目标、硬件平台与 source-reported 边界；需要代码行为时读来源定位。可用 `--scope-json/--scope-file` 约束同一 claim 的 branch/framework/sdk。
3. 区分 mcTriton 与 TileLang/mcTlass 路径；不把 Triton CUDA 行为直接套到 MACA。

## 停止条件
- 平台/版本未明确、仅旧摘要无源码定位、或证据仅推断时停止给确定结论。
- stable 零命中时不要静默以 draft 替代。

## 正例任务
- 问 MCTriton MMA lowering 时列出卡、来源边界与待核项。

## 反例任务
- 把 mctriton 通用文档当作已在 C500 运行的证明；或把 TileLang 写法当 mcTriton 语法；或把 draft 当 stable。
