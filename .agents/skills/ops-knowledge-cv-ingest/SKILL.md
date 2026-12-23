---
name: ops-knowledge-cv-ingest
description: 源码级算子 Producer（CV / Cube 相关路径）：区分直接 kernel、库/API 分派与混合调用，闭合 Cube 与同图节点，回查签名、分支、fallback、测试和限制，输出 draft。
---

# 算子源码 Producer（CV / Cube 加速路径）

若实际执行路径完全不含 Cube/AIC 等 CV 节点，改用 `ops-knowledge-vv-ingest`。本 Skill 只产出 draft 候选，不运行硬件/编译，不自动写 stable。

## 触发例
- 从固定源码整理包含 Cube/GEMM 加速或混合执行的算子知识。
- 核对一个入口是否直接 kernel、经库/API 分派，或同时混合多条执行路径。

## 调用命令
```bash
python3 .agents/skills/knowledge-ingest/scripts/version_scan.py --old <old-snapshot-or-manifest> --new <new-manifest> --out artifacts/scan/report.json --json
python3 .metax-knowledge/bin/knowledge_ingest.py plan --input <manifest.yaml> --out artifacts/plans/cv --json
python3 .metax-knowledge/bin/knowledge_lint.py --path <card.md> --json
```
规则与拒绝样例见 [producers.yaml](../knowledge-ingest/references/producers.yaml) 与 [producers.md](../knowledge-ingest/references/producers.md)。

## 步骤与证据顺序
1. 固定 repo/commit/入口/平台/分支；枚举可达路径及每个节点执行族（Cube、Vector、SIMT、通信、库调用）。
2. 标注 `direct_kernel`、`library_dispatch`、`mixed`；混合路径必须分别列直接 kernel 与库/API 分派边及顺序、workspace/同步/lifetime。
3. 回查签名、参数默认/覆写、分支与模板条件、layout/dtype/尾块、fallback、测试和限制；记录固定源码 locator。
4. 与 `mctlass`/`mcTriton`/`maca` Producer 交叉引用时区分 SDK header、public header 和实际部署包；无证据不宣称可运行或更快。
5. 产出 draft，运行 plan/lint 校验；稳定状态由维护者在 PR 复核后修改 `status`，不自动写 stable 或历史审核事件，不套用单来源极简声明。

## 停止条件
- 缺固定 pin/符号定位、可达路径无法闭合、fallback 或实际 kernel 未证、或把 wrapper 当库保证时停止。
- 缺测试/观测时保留 correctness=unverified、performance=unmeasured，不填 preferred。

## 正例任务
- 对含 Cube 与 Vector/通信混合的入口，逐节点列出执行族、调用顺序、workspace/同步、签名、测试与未决边界。
- 标明哪些结论来自源码，哪些需要设备观测验证。

## 反例任务
- 把公共模板或 wrapper 行为当所有实例保证；或仅凭目录/文件名判 CV 执行族。
