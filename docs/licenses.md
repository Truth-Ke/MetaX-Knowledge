# 依赖与许可清单

本仓离线运行，仅使用 Python 标准库与一个第三方依赖。`local_only` 标记来源许可/访问元数据受限或未知，与卡片 `status`、正确性和是否经过技术复核独立。

## 运行依赖

| 依赖 | 锁定版本 | 许可 | 说明 |
|---|---|---|---|
| Python | >= 3.10 | PSF-2.0 | 标准库无额外第三方依赖 |
| PyYAML | `6.0.1`（见 [`requirements.lock`](../requirements.lock)） | MIT | 唯一第三方包，用于严格 YAML 加载；CI 按 lock 安装 |

`python3 scripts/check_dependencies.py --json` 核对 lock 版本、运行环境 PyYAML 版本、第三方 import 白名单（仅 `yaml`）、`docs/licenses.md` 必要条目以及交付文件中的本地绝对路径/私钥模式。

## 来源与证据

以 `sources/registry/*.yaml` 为准。按来源 ID 查阅登记的访问范围和许可，例如 `metax-kernelwiki`、`metax-sglang-wiki`、`metax-sglang` 和 `mcoplib`。固定版本和观测记录分别见 `sources/snapshots/` 与 `sources/observations/`。

`local_only` 标示访问或许可限制。维护者在外发前核对原始许可与授权范围。登记的 `cleared` 表示项目记录的授权状态，技术审核不变更授权范围。参见[发布与回退](release.md)。
