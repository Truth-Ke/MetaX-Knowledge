# 发布与回退

## 日常修改

运行 `bash check.sh`。本地检查默认串行，在系统支持时降低 CPU 和磁盘调度优先级。只改工具时可以先运行对应模块的测试，例如 `python3 -m unittest tests.test_simple_authoring`。

## 合并前

1. 维护者核对结论、平台、版本、证据与[来源许可](licenses.md)，确认卡片状态。设备行为需有相应环境下的实测记录。
2. CI 或本地运行 `bash check.sh --full`。它包含日常检查、单测、静态检查、依赖许可、当前检索题与安装测试，无需历史仓库。失败详情在 `artifacts/check/logs/`，汇总在 `artifacts/check/summary.json`。
3. 记录实质变更和验证结果。检查通过后由维护者合并，工具不会自动发布。

## 回退

定位引入错误的变更，恢复相关知识卡、来源和导航。运行 `bash check.sh` 重建并核验索引，复查原问题的搜索结果和卡片正文。安装问题按[安装说明](installation.md)卸载托管入口，保留用户文件。
