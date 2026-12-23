---
name: ops-knowledge-vv-ingest
description: 源码级算子 Producer：区分直接 kernel、库/API 分派与混合调用，按固定 MetaX 源码回查签名、分支、fallback、测试和限制，输出 draft 候选。
---

# 算子源码 Producer（VV / 非 Cube 路径与通用分派）

本 Skill 是仓库内贡献流程，不执行 GPU/编译/测试，也不自动写 stable。输出必须是 draft 候选或待复核说明；与 `ops-knowledge-cv-ingest` 共用验证流程，区别只在执行族判断。

## 触发例
- 从固定 MetaX/SGLang/mcoplib 源码整理算子实现知识，需要判断是直接 kernel、库/API 分派还是混合调用。
- 新源码 pin 或 SDK 变更后，需要复核签名、分支条件、fallback、测试和限制。

## 调用命令
```bash
python3 .agents/skills/knowledge-ingest/scripts/version_scan.py --old <old-snapshot-or-manifest> --new <new-manifest> --out artifacts/scan/report.json --json
python3 .metax-knowledge/bin/knowledge_ingest.py plan --input <manifest.yaml> --out artifacts/plans/vv --json
python3 .metax-knowledge/bin/knowledge_lint.py --path <card.md> --json
```
规则与拒绝样例见 [producers.yaml](../knowledge-ingest/references/producers.yaml) 与 [producers.md](../knowledge-ingest/references/producers.md)。

## 步骤与证据顺序
1. 固定 repo + 40 位 commit + 入口符号/行段/平台/分支；缺固定 pin 停止。
2. 分类调用路径：`direct_kernel`（直接启动设备 kernel）、`library_dispatch`（库/API 分派到实现）、`mixed`（公共入口含直接与库/分派混合，必须继续追下层）。
3. 逐层记录：签名/参数/返回、默认值与覆写、分支条件、layout/dtype/shape、fallback、测试、未测/未验证项；每条结论绑定 locator。
4. 混合调用不得停在 wrapper；若下层实现不在固定来源内，标 `gaps` 并保持 draft，不猜测实际 kernel。
5. 输出 draft 候选/补丁，由 Ingest plan/apply 校验；不写 stable、不伪造 verified；stable 由维护者在 PR 复核后修改 `status`，不套用单来源极简声明。

## 停止条件
- 缺固定 commit/locator、只有同名符号、无法区分库分派与直接 kernel、fallback/实际执行路径未证、或需要运行设备才能确认时停止结论。
- 推测或不完整闭环只能留 draft 并列出待验证项；`local_only` 标记来源许可/访问受限或未知，与正确性/status 独立。

## 正例任务
- W4A8 grouped GEMM：区分 API/wrapper 分派、实际 kernel 与 fallback；列出每条源码定位、分支条件和未证项。
- M=0 或空组：只报告固定源码可证的行为，不把 wrapper 检查外推成 SDK 保证。

## 反例任务
- 看到函数名 `grouped_gemm` 就断言实际运行某个 mctlass kernel；或把混合调用当成单一直接实现。
