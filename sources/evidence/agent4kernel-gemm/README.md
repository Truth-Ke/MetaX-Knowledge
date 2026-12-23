# gemm 源仓证据 manifest 字段说明（辅助）

本目录只保存 `metax_agent4kernel_all-master` 本地只读工作区的文件身份记录，不复制原文源码或大表。

本 README 是 `manifest.tsv` 的辅助说明：不在 `manifest.tsv` 中、未被 `obs-agent4kernel-gemm-manifest-20261221` 观测，也不是源仓原文或技术依据；知识卡只能通过 `manifest.tsv` 及其观测绑定到具体源文件切片。

## 身份与边界

- 来源工作区标签：`metax_agent4kernel_all-master`（本地目录）。
- 不合成 commit，不保存本地绝对路径，不复制源码正文。
- `manifest.tsv` 三列：`path`（工作区相对路径，原样）、`sha256`（文件原字节 SHA-256）、`lines`（逻辑行数，`splitlines()` 计数；无尾部换行的末行计入）；每文件一行，制表符分隔。
- 卡片 `sources[].resource` 均指向本目录 `manifest.tsv`，`locator` 写 `相对路径#L起-L止`（严格按源文件逻辑行号），claims 通过 source key 绑定到具体文件切片。
- 本 manifest 不声明编译或运行结论；所有卡片的 claim 类型按文档/代码/配置实际类别记录，不造实测、commit 或平台支持。
