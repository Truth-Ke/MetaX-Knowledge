# 依赖与许可清单

本仓离线运行，仅使用 Python 标准库与一个第三方依赖。`local_only` 标记来源许可/访问元数据受限或未知，与卡片 `status`、正确性和是否经过技术复核独立。

## 运行依赖

| 依赖 | 锁定版本 | 许可 | 说明 |
|---|---|---|---|
| Python | >= 3.10 | PSF-2.0 | 标准库无额外第三方依赖 |
| PyYAML | `6.0.1`（见 [`requirements.lock`](../requirements.lock)） | MIT | 唯一第三方包，用于严格 YAML 加载；CI 按 lock 安装 |

`python3 scripts/check_dependencies.py --json` 核对 lock 版本、运行环境 PyYAML 版本、第三方 import 白名单（仅 `yaml`）、`docs/licenses.md` 必要条目以及交付文件中的本地绝对路径/私钥模式。

## 来源与证据

以 `sources/registry/*.yaml` 为准。按来源 ID 查阅登记的访问范围和许可，例如 `metax-kernelwiki`、`metax-sglang-wiki`、`metax-sglang`、`mcoplib` 和 `tuner-knowledge-shared`（共享离线 MetaX C500/算子/vLLM 子集知识仓，固定提交 `47faf9358036fd01524cb544ad00fd7fec2eb6c1`，裁剪后保留 101 份文件，第三方声明保留于上游 `.github/licenses/`）。固定版本和观测记录分别见 `sources/snapshots/` 与 `sources/observations/`。

Phase 2 深挖新增来源 registry：`flashattn`（BSD-3-Clause）、`mcsparse`（MIT）、`deepep`（MIT）、`gpubenchmark`（Apache-2.0）、`mcpytorch`（BSD-3-Clause）与 `mccl-nccl`（BSD-3-Clause；固定树无 LICENSE.txt，按源码头与 MIT 修改声明记录并附 license_note）。

C550 算子调优实践复盘补充来源 registry：`c550-operator-experience-20261224`（`access: restricted`、`license: internal`；仅抽提芯片硬件、算子构建/布局、mcTriton/MCTlass/mcoplib 及推理框架实测边界，引用该来源的卡片统一标注 `local_only: true`、`status: draft` 与 `verify.unverified`）。

`local_only` 标示访问或许可限制。维护者在外发前核对原始许可与授权范围。登记的 `cleared` 表示项目记录的授权状态，技术审核不变更授权范围。参见[发布与回退](release.md)。
