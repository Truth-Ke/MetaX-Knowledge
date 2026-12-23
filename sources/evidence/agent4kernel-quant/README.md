# 本地来源清单说明：metax_agent4kernel_all-master 哈希与行号定位

2026-12-21 · 只读来源清单的辅助说明。本 README 不是源仓原文，也不属于 `manifest.tsv` 的观测对象，不作为技术证据；技术结论以卡片引用的 `manifest.tsv` 条目、locator 与源文件原文为准。

## 来源身份与边界

- 来源工作区标签：`metax_agent4kernel_all-master`（本地目录）。
- 不合成 commit、不声明上游版本号、不把文档契约当实测或逐型号硬件支持。
- 本证据包**不复制原文源码、文档正文或大表**，只登记相对路径、原字节 SHA-256、行数，以及卡片中经过提炼的知识与精确定位。

## 文件

- `manifest.tsv` — 114 个唯一源文件，每文件一行，三列 Tab 分隔：`path`（相对工作区根目录的原样路径）、`sha256`（文件原字节 SHA-256）、`lines`（按 `splitlines()` 计行数）。
- `sources/observations/obs-agent4kernel-quant-manifest-20261221.yaml` — 对 `manifest.tsv` 本体的哈希/行数观测（仅验证该清单，不声称编译、设备运行、性能测量或硬件支持）。

## 使用方式

- 卡片 `sources[].resource` 指向本目录 `manifest.tsv`，`sources[].locator` 与 `claims[].locator` 写 `<相对路径>#L<起>-L<止>`。
- `manifest.tsv` 首行为字段名表头 `path\tsha256\tlines`；其后每行均为一个源文件记录。需要复核原文时，用行号定位本地只读工作区对应文件，并按 `sha256` 校验原字节未变。
- 本 README 仅辅助阅读，不冒充源仓原文或 `manifest.tsv` 的观测记录；如与 `manifest.tsv`、observation 或卡片 locator 冲突，以前者为准。
