# Agent Recipe: API / 源码跨层追踪

目标：从用户参数或 API 名称追到固定源码中的实际调用层，区分直接 kernel、库/API 分派与混合调用；结论必须绑定固定 commit、path/行段与适用范围。

1. 明确问题：目标 API/operator/框架、芯片、分支/commit、dtype/layout/shape；缺项列未知。
2. 先查已审核知识（默认 stable），再读全文与来源；需要尚未审核的草稿线索时显式加 `--status draft` 并标注生命周期（不要把草稿当 stable）：
   ```bash
   python3 .metax-knowledge/bin/knowledge_query.py search "<symbol or API>" --platform c500 --json
   python3 .metax-knowledge/bin/knowledge_query.py read <card-id> --json
   python3 .metax-knowledge/bin/knowledge_query.py sources <card-id> --json

   # 兼容 cannbot 入口（Claude 可用 .claude/skills 下的同一份定义）
   python3 .agents/skills/knowledge-query/scripts/knowledge_query.py \
     search --query "<symbol or API>" --platform c500 --json
   ```
   需要更精确范围时用 `--framework`/`--branch`/`--sdk` 或 `--scope-json`（同一 claim 同时满足；不支持维度会结构化报错）。需要查看 draft 时显式 `--status draft`，并如实报告未独立审核。
3. 核对 Producer 规则（`../.agents/skills/knowledge-ingest/references/producers.yaml`）；需要新卡时走贡献流程，先固定 repo + 40 位 commit + path/symbol，并登记 snapshot/observation 与许可/访问状态。
4. 逐层记录：用户参数 → 默认值/覆写 → 分支/谓词 → 库/API 分派 → 实际 kernel/fallback → 测试/观测。区分证据等级：
   - 固定来源：commit/path:行段与 claim `scope`；可用于源码与通用概念结论，不需要硬件；
   - 确定性推导：纯 CPU 算术/边界脚本，只说明公式与量级，不作为实测性能；
   - 实机观测：需匹配平台、二进制/文件哈希与原始输出（如 C500 观测卡），且保留 `local_only` 等来源许可/访问标记。
   混合调用不得停在 wrapper。
5. 引用时给出卡片 ID、`status`、`local_only`、`workflow_stage`、适用 scope 与未决条件/gaps。停止条件：缺固定 pin/locator、同名 API 跨 header/SDK/wrapper、实际执行 kernel 未证、scope 不匹配、alias 歧义（退出码 5）、索引异常，或需要设备观测但无匹配观测时停止推断并列出待验证项。
6. 反例：看到 `ContinuousGroupedGEMM` 就断言 MCTlass SDK 行为；把 wrapper 的 M=0 外推到局部空组；用无关分支/平台证据回答；把 draft 扩散成 stable 或删除 `local_only` / 许可元数据。
