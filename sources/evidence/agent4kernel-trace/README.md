# trace 批次本地证据清单（agent4kernel-trace）

2026-12-21 · 供 trace 领域知识卡引用的只读来源清单。

## 来源身份与边界

- 来源工作区：本地目录 `metax_agent4kernel_all-master`。
- 本目录只记录相对路径、SHA-256、行数与行段定位，**不复制原文源码或大表**。
- 不合成 commit、不声称实测、不推断官方支持；文档、代码、配置按各自类别在卡片 `claims[].kind` 中区分。
- 卡片 `sources[].resource` 指向本目录 `manifest.tsv`，`locator` 使用精确相对路径 `#L起-L止`；行号以源文件 1-based 行计。

## manifest.tsv

- 表头：`path`、`sha256`、`lines`（tab 分隔，每文件一行，共 55 个文件）。
- `path`：相对来源工作区根的真实路径，原样保留。
- `sha256`：源文件原始字节（raw bytes）的 SHA-256。
- `lines`：源文件换行符数量（与常见 `wc -l` 口径一致）。
- 本目录不保存源文件内容；离线复核时需将来源工作区置于只读位置并按 manifest 校验。
- 本 README 仅为辅助说明，不属于 `manifest.tsv` 的源文件清单、其哈希对象或 observation 的技术依据；它不在任何卡片的 `sources` 中。

## 覆盖范围

- `metax_atomic_skills/skills/trace-report/` 新版参考文档、脚本与 Python 实现（含 `references/trace_report/*`）。
- `trace-report/` 旧顶层副本中用于对比新旧差异的 `errors.py`、`09-error-troubleshooting.md`、`env_config.py` 与 `install_cycle_trace_pydpg_bulk.sh`。
- `metax_atomic_skills/skills/mx-report/`、`mx-diagease/`、`metax-container-lifecycle/` 命令矩阵与生命周期片段。
- `metax_kernelopt_wiki/wiki/optimize/roofline-methodology.md`、`wiki/ref/performance-metric-interpretation.md`、`wiki/ref/optimization-pitfalls.md`。

## 局限

- 源仓是否存在其他版本或修订历史无法离线确认。
- 相关卡片只做文档/代码/配置级提炼；没有 C500 实测产物或性能数字，源文档中的示例输出、阈值与经验值均标注为示意/文档口径。
- 来源文档中含有示例主机/容器/路径或厂商对比文字，卡片已剔除敏感样例、外厂名与本地绝对路径，不随证据分发。
