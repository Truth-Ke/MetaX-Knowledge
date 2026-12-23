---
type: Guide
title: SGLang 测试执行契约：run_suite 输出锚点、validated CPU 子集、UT_DONE 协议与单测 bundle 发布
description: 整理 SGLang CPU 测试套件与算子单测的结构化结论契约：parse_run_suite 的 Test Summary 与 FAILED/PASSED 块解析、内置 76 个已验证 CPU 测试文件与上游 76/82 记录、容器守卫与 submit/status 后台状态机、单测 bundle 的必需文件/manifest.json/SHA256SUMS 与原子发布、run_all.py --no-report 与 [UT_DONE] name/op status=PASS|FAIL 分类、结果分析标记与失败分类优先级；只解析既有输出契约，不执行任何测试。
tags:
- task.validation
- task.testing
- topic.tooling
- topic.runtime
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: suite-skill-core
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-test-suite-run/SKILL.md#L16-L67
  role: primary
- key: suite-skill-exec
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-test-suite-run/SKILL.md#L138-L185
  role: primary
- key: suite-skill-service
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-test-suite-run/SKILL.md#L93-L119
  role: constraint
- key: upstream-workflow
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-test-suite-run/references/upstream-workflow.md#L11-L31
  role: reference
- key: parse-run-suite
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-test-suite-run/scripts/parse_run_suite_output.py#L13-L41
  role: implementation
- key: run-suite-list
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-test-suite-run/scripts/run_test_suite.py#L16-L95
  role: implementation
- key: run-suite-parse-guard
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-test-suite-run/scripts/run_test_suite.py#L100-L199
  role: implementation
- key: run-suite-subset
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-test-suite-run/scripts/run_test_suite.py#L297-L419
  role: implementation
- key: run-suite-submit
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-test-suite-run/scripts/run_test_suite.py#L448-L576
  role: implementation
- key: run-suite-status
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-test-suite-run/scripts/run_test_suite.py#L579-L642
  role: implementation
- key: run-suite-cli
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-test-suite-run/scripts/run_test_suite.py#L667-L683
  role: implementation
- key: op-skill
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-operator-unittest-execution/SKILL.md#L13-L40
  role: primary
- key: op-contract
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-operator-unittest-execution/references/execution-contract.md#L1-L23
  role: constraint
- key: op-script
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-operator-unittest-execution/scripts/execute_unittest.py#L7-L71
  role: implementation
- key: bundle-contract
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-unittest-bundle-publication/references/publication-contract.md#L1-L10
  role: constraint
- key: bundle-script
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-unittest-bundle-publication/scripts/publish_bundle.py#L18-L116
  role: implementation
- key: analysis-contract
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-unittest-result-analysis/references/analysis-contract.md#L1-L20
  role: constraint
aliases:
- SGLang test suite run
- run_suite parser
- validated-cpu-subset
- UT_DONE protocol
- unittest bundle publication
- UT_CASE UT_ACC UT_PERF
platforms:
- unknown
claims:
- id: suite-parser
  kind: code
  section: run_suite 输出解析契约
  scope:
    platforms: any
    framework: sglang
  evidence:
  - parse-run-suite
  - run-suite-parse-guard
  - upstream-workflow
  locator: metax_atomic_skills/skills/sglang-test-suite-run/scripts/parse_run_suite_output.py#L13-L41; metax_atomic_skills/skills/sglang-test-suite-run/scripts/run_test_suite.py#L125-L148; metax_atomic_skills/skills/sglang-test-suite-run/references/upstream-workflow.md#L29-L31
  note: '稳定锚点是 SUMMARY_RE = Test Summary:\s*(\d+)/(\d+)\s+passed；解析时按行 strip，遇到 ✗ FAILED: 或 FAILED: 进入失败块并继续，遇到 ✓ PASSED: 或 PASSED: 退出失败块，失败块内非空且不以 = 开头的行加入 failed_tests。failed_count = len(failed_tests)，若为空且 passed/total 都有值则退化 total-passed；返回 summary_found、passed_count、total_count、failed_count、failed_tests。parse_run_suite_output.py 与 run_test_suite.py 内置 parse_log 共用同一契约；CLI 输出 SUMMARY_FOUND/PASSED_COUNT/TOTAL_COUNT/FAILED_COUNT/FAILED_TESTS（| 连接）或 --json。'
- id: validated-subset
  kind: code
  section: 内置 76 个已验证 CPU 文件与子集执行
  scope:
    platforms: any
    framework: sglang
  evidence:
  - run-suite-list
  - run-suite-parse-guard
  - run-suite-subset
  - upstream-workflow
  locator: metax_atomic_skills/skills/sglang-test-suite-run/scripts/run_test_suite.py#L18-L95,L151-L159,L297-L419; metax_atomic_skills/skills/sglang-test-suite-run/references/upstream-workflow.md#L11-L31
  note: 'VALIDATED_STAGE_A_CPU_TESTS 是内置 76 个测试文件清单（例如 test/registered/utils/test_socket_utils.py、test/registered/unit/sampling/test_sampling_params.py 等），来源于 source/mx/master-0.5.11 HEAD 1e97232ea、容器 057-mx-0511 执行 python3 test/run_suite.py --hw cpu --suite stage-a-test-cpu --continue-on-error 的 76/82 passed 记录，6 个已知失败文件被排除；此 76/82 是文档记录，不在本仓可复现。mode=validated-cpu-subset 时逐个文件运行 [python_bin, 文件路径, "-f"]（cwd=repo），默认 timeout_per_file=1200；超时记 exit code 124、追加 TIMEOUT 行并继续套件；每文件写 TEST_SUITE_TEST_START/RESULT/PROGRESS（done/total/failed），最后生成伪 Test Summary: x/y passed、PASSED/FAILED 块与 TEST_SUITE_FINAL_STATUS，返回 test_suite_status=PASS/FAIL、exit_code 0/1、passed/total/failed_count、failed_tests、selected_tests。自定义 --test-list-file 每行一个相对路径，空行与 # 注释忽略。'
- id: container-guard-async
  kind: code
  section: 容器守卫与后台提交状态机
  scope:
    platforms: any
    framework: sglang
  evidence:
  - run-suite-parse-guard
  - run-suite-submit
  - run-suite-status
  - run-suite-cli
  - suite-skill-core
  - suite-skill-exec
  locator: metax_atomic_skills/skills/sglang-test-suite-run/scripts/run_test_suite.py#L166-L199,L448-L486,L489-L576,L579-L642,L667-L683; metax_atomic_skills/skills/sglang-test-suite-run/SKILL.md#L16-L67,L93-L119,L138-L185
  note: running_inside_container 仅当 FEATURE_MERGE_IN_CONTAINER=1 或 /.dockerenv 存在；默认 require_container，宿主机执行 submit/worker 返回 test_suite_status=NEEDS_AGENT、exit_code=10、reason=not_running_inside_container（worker 为 worker_not_running_inside_container），这是执行上下文错误而非测试失败。ensure_deps（默认开）在缺 tabulate 时先对非空参数执行 pip config set global.index/global.index-url/install.trusted-host（CLI 参数为 --pip-index-url/--pip-trusted-host/--pip-legacy-index），再执行 pip install tabulate（仅传入非空的 --index-url/--trusted-host）；可 --no-ensure-deps 跳过。submit 同 run_id 已有存活 pid 时直接返回原 pid 的 RUNNING（幂等），否则清理旧 rc/log/result，后台启动 worker 并写 pid、driver.log、rc；worker 成功结果 rc=0/1，异常 rc=2。status：无 pid 文件 → NOT_SUBMITTED（退出 3）；有 result_json → 按其 PASS(0)/FAIL(1) 返回；无 result 但有 rc → NEEDS_AGENT（退出 10，reason=result_json_missing_rc_<n>）；pid 存活 → RUNNING（0）；否则 NEEDS_AGENT（10，result_json_missing）。不内置轮询循环，由调用方控制节奏。
- id: bundle-publish
  kind: code
  section: 算子单测 bundle 发布契约
  scope:
    platforms: any
    framework: sglang
  evidence:
  - bundle-contract
  - bundle-script
  - op-contract
  locator: metax_atomic_skills/skills/sglang-unittest-bundle-publication/scripts/publish_bundle.py#L18-L116; metax_atomic_skills/skills/sglang-unittest-bundle-publication/references/publication-contract.md#L1-L10; metax_atomic_skills/skills/sglang-operator-unittest-execution/references/execution-contract.md#L10-L23
  note: 必需文件 REQUIRED={run_all.py, run_all.sh, op_unit_test/analyze_logs.py, op_unit_test/ut_report.py}；GENERATED={manifest.json, SHA256SUMS}。来源必须是 Git worktree，source_commit 取 HEAD，只处理 git ls-files 返回的成员，拒绝绝对路径、含 ..、符号链接与非普通文件；已有 manifest.json/SHA256SUMS 保留元数据不复制，发布时重建。manifest.json 为 {schema_version:1, source_commit:HEAD, files:{name:sha256}}；SHA256SUMS 严格按 sorted(files) 生成 "{sha}  {name}" 行。bundle 目标已存在默认报 UNAUTHORIZED_REPLACE；--allow-replace 时先在目标同级 .<name>.stage- 临时目录复制、写入并 verify，通过后把旧目录改名为 .<name>.backup-<pid>，再交换 stage→bundle，交换失败恢复 backup，成功后删除 backup；成功后 manifest_digest 为最终 manifest.json 的 SHA-256。verify 检查 files 存在/非符号链接/摘要一致、REQUIRED 齐全、SHA256SUMS 与排序清单一致；失败报 INTEGRITY_FAILED；CLI 支持 publish 与 --verify。
- id: operator-execute
  kind: code
  section: UT_DONE 协议与结果分类
  scope:
    platforms: any
    framework: sglang
  evidence:
  - op-skill
  - op-contract
  - op-script
  locator: metax_atomic_skills/skills/sglang-operator-unittest-execution/SKILL.md#L13-L40; metax_atomic_skills/skills/sglang-operator-unittest-execution/references/execution-contract.md#L1-L23; metax_atomic_skills/skills/sglang-operator-unittest-execution/scripts/execute_unittest.py#L7-L71
  note: 执行前用 validate_bundle 校验 manifest.json、SHA256SUMS、必需文件与摘要（失败 INVALID_BUNDLE）；RUN_ID 正则 ^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$；run_id/scope/filter 非法报 INVALID_INPUT；scope=fast 默认，scope=all 必须显式，filter 原样作为一个参数传递不拼 shell；目标目录 <runtime_root>/<run_id> 已存在报 TARGET_EXISTS；复制到 <run_id>/repo 后执行 run_all.py --no-report，按选择追加 --filter VALUE 或 --all。证据文本为 stdout 加本次新生成 repo/op_unit_test/logs/*.log（不扫描共享历史）；DONE 正则 \[UT_DONE\].*?(?:name|op)=(?P<name>\S+).*?status=(?P<status>PASS|FAIL)，按 name 去重。分类优先级：无记录且 filtered 且含 No eligible tests match filter → NO_ELIGIBLE_TESTS；无记录非零退出 → CRASHED；无记录零退出 → filtered 时 NO_ELIGIBLE_TESTS 否则 LOG_INCOMPLETE；有记录时若退出非零或任一 FAIL → TEST_FAILED，否则 SUCCESS。结果含 status、runtime_repo、bundle_commit、bundle_digest、environment、selected_tests、skipped_tests、exit_code、result_summary{pass,fail}、logs、side_effects、errors；只有 SUCCESS 退出 0，其余退出 2；不自动重跑失败测试。
- id: analysis-classify
  kind: doc
  section: 结果分析标记与失败分类优先级
  scope:
    platforms: any
    framework: sglang
  evidence:
  - analysis-contract
  locator: metax_atomic_skills/skills/sglang-unittest-result-analysis/references/analysis-contract.md#L1-L20
  note: 日志标记支持 [UT_CASE]、[UT_ACC]、[UT_PERF]、[UT_DONE]；只有 UT_DONE status=PASS|FAIL 构成完整测试终态，ACC/PERF 是指标或失败证据不能替代终态。失败分类优先级为 environment（import/module/runtime/driver/dependency 等明确文本）→ crash（traceback/segfault/abort/exception 且无更具体证据）→ accuracy（UT_ACC 或 tolerance/mismatch）→ performance（UT_PERF 或 latency/throughput/regression）→ test-defect（仅日志明确指出 fixture/assertion/test setup 本身错误）→ unknown（其余必须列入 limitations，不猜根因）。同一测试同时出现 PASS 与 FAIL 返回 CONFLICTING_EVIDENCE；出现 UT_CASE 但缺对应 UT_DONE 视为截断证据；提供 selected_tests 时只统计所选测试，不带入目录历史日志。CLI 可读单文件或 logs/ 目录并输出 JSON/Markdown。
- id: boundary
  kind: doc
  section: 边界与未验证项
  scope:
    platforms: any
    framework: sglang
  evidence:
  - upstream-workflow
  - suite-skill-exec
  - suite-skill-service
  - op-skill
  note: 本卡整理测试执行/解析契约，不创建或发现容器、不做 GPU/服务级验证、不修改测试或源码、不解析 run_suite 之外的自定义输出；76 个清单与 76/82 通过记录来自上游 workflow 文档（source/mx/master-0.5.11 HEAD 1e97232ea 容器 057-mx-0511），本卡未运行测试、未复现该数字，也未验证当前分支测试是否仍通过。bundle 发布/执行与分析脚本的契约来自源仓代码，未在本卡实测；source precheck 准入不属于本卡的测试执行契约。
  locator: metax_atomic_skills/skills/sglang-test-suite-run/references/upstream-workflow.md#L11-L31; metax_atomic_skills/skills/sglang-test-suite-run/SKILL.md#L93-L119,L138-L185; metax_atomic_skills/skills/sglang-operator-unittest-execution/SKILL.md#L13-L40
---
# SGLang 测试执行契约

本卡把 `sglang-test-suite-run`、`sglang-operator-unittest-execution`、`sglang-unittest-bundle-publication` 与 `sglang-unittest-result-analysis` 的脚本/合同整理为可检索的结构化测试契约。它们只规定如何运行既有套件/单测、如何解析输出与如何判定结果，不包含本卡的测试执行。

**结论与跳转**：本卡只定义“如何运行既有测试、解析输出、发布与执行单测 bundle”的契约，不执行测试也不判断被测代码是否正确；如果你需要采集主机/镜像版本证据并解释环境失败，跳转到 [MACA 版本探测与依赖证据](../../../kernel/shared/guides/maca-version-evidence-and-alignment.md)；如果你要接入或验证自定义算子本身（custom_op/ctypes/微基准），跳到 [PyTorch 自定义算子接入契约](torch-custom-op-contract.md)；若需要 SGLang 构建与平台判定背景，见 [SGLang 构建差异与工具链](../../sglang/guides/build.md)。

## run_suite 输出解析契约

`parse_run_suite_output.py` 与 `run_test_suite.py` 内置 `parse_log` 共用同一契约（`sglang-test-suite-run/scripts/parse_run_suite_output.py:13-41`、`run_test_suite.py:125-148`）：

```python
SUMMARY_RE = re.compile(r"Test Summary:\s*(\d+)/(\d+)\s+passed")
```

- 解析按行 `strip()`：以 `✗ FAILED:` 或 `FAILED:` 开头的行进入失败态；以 `✓ PASSED:` 或 `PASSED:` 开头的行退出失败态；失败态内非空且不以 `=` 开头的行加入 `failed_tests`。
- `failed_count`：若 `failed_tests` 非空则取其长度；否则当 `passed_count` 与 `total_count` 都非空时用 `total_count - passed_count`，否则为 `null`。
- 返回 `summary_found`、`passed_count`、`total_count`、`failed_count`、`failed_tests`；独立 CLI `parse_run_suite_output.py --log <file> [--json]` 打印 `SUMMARY_FOUND/PASSED_COUNT/TOTAL_COUNT/FAILED_COUNT/FAILED_TESTS=`（以 `|` 连接）。
- `SUMMARY_RE` 缺失本身不会抛错，只令 `summary_found=false` 且 counts 为 null；调用方需结合退出码与 `failed_tests` 判读。

## 内置 76 个已验证 CPU 文件与子集执行

`VALIDATED_STAGE_A_CPU_TESTS` 列出 **76** 个已通过的 CPU 测试文件（如 `test/registered/utils/test_socket_utils.py`、`test/registered/unit/sampling/test_sampling_params.py`、`test/registered/unit/parser/test_reasoning_parser.py` 等；`run_test_suite.py:18-95` 共 76 条）。来源 workflow 文档记录该清单来自分支 `source/mx/master-0.5.11` HEAD `1e97232ea`、容器 `057-mx-0511` 执行 `python3 test/run_suite.py --hw cpu --suite stage-a-test-cpu --continue-on-error` 的结果 `76/82 passed`，被排除的 6 个已知失败文件不进入内置清单（`sglang-test-suite-run/references/upstream-workflow.md:11-31`）。

`mode=validated-cpu-subset`（`run_test_suite.py:297-419`）：

- 测试文件列表优先取 `--test-list-file`（每行一个相对路径，忽略空行与 `#` 注释），否则使用内置 76 项。
- 逐个文件在 `cwd=repo` 下执行 `[python_bin, full_path, "-f"]`，`timeout_per_file` 默认 `1200` 秒；超时时追加 `TIMEOUT after <n>s`、以退出码 `124` 记失败并继续下一个文件，不中断套件。
- 日志实时输出 `TEST_SUITE_TEST_START index=... total=... file=...`、`TEST_SUITE_TEST_RESULT status=... exit_code=... duration_seconds=... file=...` 与 `TEST_SUITE_PROGRESS done=<n> total=<m> failed=<k>`；全部结束后追加稳定 `Test Summary: x/y passed`、`✓ PASSED:`/`✗ FAILED:` 块与 `TEST_SUITE_FINAL_STATUS`。
- 结果字段含 `test_suite_status`（PASS/FAIL）、`exit_code`（0/1）、`hw`、`suite`、`mode`、`tabulate_dependency`、`log_path`、`summary_found`、`passed_count`、`total_count`、`failed_count`、`failed_tests`、`selected_tests`；测试失败返回码非零视为 `FAIL`。

## 容器守卫与后台提交状态机

`run_test_suite.py` 默认 `--require-container`（`run_test_suite.py:166-199,489-642`、`SKILL.md:138-175`）：

- **容器守卫**：仅当环境变量 `FEATURE_MERGE_IN_CONTAINER=1` 或文件 `/.dockerenv` 存在时才认为在容器内；宿主机运行 `submit`/worker 返回 `TEST_SUITE_STATUS=NEEDS_AGENT`、`exit_code=10`、`reason=not_running_inside_container`（worker 为 `worker_not_running_inside_container`），并写 `TEST_SUITE_EXECUTION_CONTEXT=host`。这是执行上下文错误，不代表被测代码失败；可用 `--no-require-container` 显式允许宿主执行。
- **依赖补齐**：`ensure_deps` 默认开启；先 `python -c "import tabulate"`，缺失时按非空参数执行 `pip config set global.index|global.index-url|install.trusted-host`（参数为 `--pip-index-url`/`--pip-trusted-host`/`--pip-legacy-index`），再执行 `pip install tabulate`（仅传入非空的 `--index-url`/`--trusted-host`）；可用 `--no-ensure-deps` 跳过。
- **后台提交**：`submit` 在存在 pid 文件且进程存活时直接返回原 pid 的 `RUNNING`（幂等，不重复提交）；否则清理旧 rc/log/result，启动后台 worker 并写 pid、driver.log、rc；`_worker` 实际运行并写 rc（PASS→0，FAIL→1，异常→2）。
- **状态查询**：`status` 无 pid 文件 → `NOT_SUBMITTED`（退出 3）；有 result_json → 按其 `test_suite_status` 返回 PASS(0)/FAIL(1)；无 result 但有 rc → `NEEDS_AGENT`（退出 10，reason=`result_json_missing_rc_<n>`）；pid 存活 → `RUNNING`（0）；否则 `NEEDS_AGENT`（10，reason=`result_json_missing`）。
- **轮询**：本 skill 不内置循环，长任务由调用方 `sleep` 后重复 `status`；`submit` 幂等但 `FAIL` 不自动重试。

## 算子单测 bundle 发布契约

`publish_bundle.py` 与发布合同（`sglang-unittest-bundle-publication/scripts/publish_bundle.py:18-110`、`references/publication-contract.md:1-10`）：

- **必需与生成文件**：`REQUIRED = {run_all.py, run_all.sh, op_unit_test/analyze_logs.py, op_unit_test/ut_report.py}`；`GENERATED = {manifest.json, SHA256SUMS}`。
- **来源约束**：source 必须是 Git 仓库，`git ls-files -z` 获取 tracked 成员，`source_commit = git rev-parse HEAD`；拒绝绝对路径、含 `..` 的纯 POSIX 路径、符号链接或非普通文件；`manifest.json` 与 `SHA256SUMS` 即使 tracked 也作为生成元数据跳过，发布时重建。
- **清单格式**：`manifest.json = {"schema_version": 1, "source_commit": commit, "files": {name: sha256}}`；`SHA256SUMS` 按 `sorted(files)` 生成 `"{sha}  {name}\n"`。`verify(bundle)` 检查每个 member 是普通文件且摘要一致、`REQUIRED` 完整、`SHA256SUMS` 与排序期望完全相等；失败报 `INTEGRITY_FAILED`。
- **原子替换**：目标已存在且未传 `--allow-replace` 时报 `UNAUTHORIZED_REPLACE`；允许替换时先在目标同级 `.<name>.stage-` 临时目录构建并 `verify`，然后把旧目录改名为 `.<name>.backup-<pid>`，再 `stage.rename(bundle_path)`；交换异常时恢复 backup；成功后删除 backup 与临时目录。`manifest_digest` 是最终 `manifest.json` 的 SHA-256。
- **CLI**：`publish_bundle.py SOURCE_REPO BUNDLE_PATH [--allow-replace]` 与 `publish_bundle.py --verify BUNDLE_PATH`；成功输出 `status=SUCCESS`、`bundle_path`、`source_commit`、`file_count`、`manifest_digest`、`errors=[]`；失败输出 `status=FAILED` 与 `errors[{code,message}]`（退出 2）。

## UT_DONE 协议与结果分类

`execute_unittest.py` 与执行合同（`sglang-operator-unittest-execution/scripts/execute_unittest.py:7-71`、`references/execution-contract.md:1-23`、`SKILL.md:28-40`）：

- **输入与校验**：`RUN_ID = ^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$`；`scope` 为 `fast`（默认）或 `all`（必须显式）；`filter` 原样作为单个参数传给 runner，不拼 shell；`validate_bundle` 校验 `manifest.json`、`SHA256SUMS`、`REQUIRED` 与文件摘要，失败 `INVALID_BUNDLE`。
- **运行**：`target=local` 复制到 `<runtime_root>/<run_id>/repo`，目标已存在报 `TARGET_EXISTS`；执行 `run_all.py --no-report`，按选择追加 `--filter VALUE` 或 `--all`。证据文本是 stdout 加上本次新 runtime 的 `op_unit_test/logs/*.log`（不扫描共享历史；源注：run_all.py 只打印截断失败摘要，必须合并 per-test 日志）。
- **记录解析**：`DONE = \[UT_DONE\].*?(?:name|op)=(?P<name>\S+).*?status=(?P<status>PASS|FAIL)`，同一 name 去重（后出现覆盖前出现）。
- **分类**：无记录且 `filtered` 且文本含 `No eligible tests match filter` → `NO_ELIGIBLE_TESTS`；无记录且退出非零 → `CRASHED`；无记录且退出 0 → `filtered` 时为 `NO_ELIGIBLE_TESTS`，否则 `LOG_INCOMPLETE`；有记录时若退出非零或任一 `status==FAIL` → `TEST_FAILED`，否则 `SUCCESS`。
- **输出与退出码**：结果含 `status`、`runtime_repo`、`bundle_commit`、`bundle_digest`、`environment`、`selected_tests`、`skipped_tests`、`exit_code`、`result_summary{pass,fail}`、`logs`、`side_effects`、`errors`；仅 `SUCCESS` 返回 0，其余返回 2；`INVALID_INPUT`、`INVALID_BUNDLE`、`TARGET_EXISTS`、`TRANSFER_FAILED`、`EXTRACT_FAILED`、`ENVIRONMENT_NOT_READY`、`NO_ELIGIBLE_TESTS`、`INSUFFICIENT_GPUS`、`TEST_FAILED`、`CRASHED`、`LOG_INCOMPLETE` 为合同错误码；多 rank 由 Workflow 协调，每 rank 使用同一 bundle digest、唯一 runtime 目录并分别返回证据；不自动重跑失败测试。

## 结果分析标记与失败分类优先级

`sglang-unittest-result-analysis` 合同（`references/analysis-contract.md:1-20`）：

- 支持标记：`[UT_CASE]`、`[UT_ACC]`、`[UT_PERF]`、`[UT_DONE]`；只有 `UT_DONE status=PASS|FAIL` 构成完整测试终态，ACC/PERF 不能替代终态。
- 失败分类优先级：`environment`（import/module/runtime/driver/dependency 等明确文本）→ `crash`（traceback/segfault/abort/exception 且无更具体证据）→ `accuracy`（`UT_ACC` 或 tolerance/mismatch 证据）→ `performance`（`UT_PERF` 或 latency/throughput/regression 证据）→ `test-defect`（仅当日志明确指出 fixture、assertion/test setup 本身错误）→ `unknown`（其余必须列入 limitations，不猜根因）。
- 同一测试同时出现 PASS 和 FAIL 返回 `CONFLICTING_EVIDENCE`；出现 `UT_CASE` 但缺对应 `UT_DONE` 视为截断证据；存在 `selected_tests` 时只统计所选测试，不把目录中的历史日志带入。
- CLI 示例：`analyze_results.py run.log --json-output result.json --markdown-output result.md` 或 `analyze_results.py logs/ --selected test_a,test_b`。

## 边界与未验证项

- 本卡只整理测试执行/解析契约；不创建或发现容器（由 `metax_container_exec` 等负责）、不做 GPU/服务级验证、不修改测试或源码、不解析 run_suite 之外的自定义输出；`submit` 模式天然幂等，FAIL 不自动重试。
- 76 个已验证文件清单与 `76/82 passed` 来自上游 workflow 文档（`source/mx/master-0.5.11` @ `1e97232ea`、容器 `057-mx-0511`），本卡没有重跑该套件，不能保证当前分支仍有相同通过数；6 个被排除文件的名字未在来源中列出。
- `publish_bundle.py`、`execute_unittest.py`、`analyze_results.py` 仅按源码/合同整理，本卡未发布/执行任何 bundle，也未验证 `op_unit_test/analyze_logs.py` 与 `ut_report.py` 内部实现。
- 没有运行证据，不声明任何平台/分支上的实测通过。

## 相关卡

- [PyTorch 自定义算子接入契约](torch-custom-op-contract.md)
- [SGLang 总览](../../sglang/guides/overview.md)
- [SGLang 构建差异与工具链](../../sglang/guides/build.md)
- [MACA 版本探测与依赖证据](../../../kernel/shared/guides/maca-version-evidence-and-alignment.md)
