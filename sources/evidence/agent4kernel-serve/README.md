# 本地源仓证据清单（辅助说明）

本目录辅助说明本地来源身份与行段定位口径，不是硬件实测、性能基准或兼容性声明。本 README 仅为辅助说明，不是卡片的被引 source 原文，也不是 manifest observation 的 original material，不作为任何卡片的技术依据；实际观测绑定以 `sources/observations/obs-agent4kernel-serve-manifest-20261221.yaml` 为准（其 `original_material.resource` 指向 `manifest.tsv`，并固定其 SHA-256）。

## 来源身份与边界

- 来源工作区标签：`metax_agent4kernel_all-master`（本地只读目录）。
- 不合成 commit 或 revision。
- 本目录只保存相对路径、原字节 SHA-256、行数与行段定位，不复制源仓源码、文档正文或大表；卡片正文只写提炼后的中文知识与适用边界。
- 卡片为每个被引来源文件建立独立 `source` key，`resource` 指向 `sources/evidence/agent4kernel-serve/manifest.tsv`，带 manifest observation，`locator` 写 `相对路径#L起-L止`；claims 绑定这些 key。`type` 与 `claim.kind` 按来源实际类别区分（内部 workflow 规范/参考文档为 `doc`，脚本为 `code`，JSON 参数预设为 `config`），不把规范文本写成代码实现或实测结论。
- 这些材料是内部 workflow 规范与实现快照，不等同于 vLLM/SGLang 上游行为标准、硬件实测或跨平台支持承诺；具体行为需按目标镜像/版本复核。

## 文件

- `manifest.tsv`：90 个被引源文件的本地清单（含表头共 91 行），tab 分隔三列 `path`、`sha256`、`lines`，每个文件一行。`path` 为相对工作区根目录的真实路径原样；`sha256` 为文件原字节的 SHA-256；`lines` 为按 UTF-8 解码后的行数。该文件被观测记录 `obs-agent4kernel-serve-manifest-20261221` 作为 `original_material` 固定；本 README 不被任何卡片引用为 evidence/source，也不挂 manifest observation。

## 离线校验

把本地只读工作区根目录导出为环境变量后重算（不联网、只读；`SOURCE_ROOT` 由调用者设置，不在仓内记录绝对路径）：

```bash
export SOURCE_ROOT="<本地只读工作区 metax_agent4kernel_all-master 根目录>"
python3 - <<'PY'
import hashlib, os
from pathlib import Path
root = Path(os.environ["SOURCE_ROOT"])
bad = 0
rows = 0
for i, line in enumerate(Path("sources/evidence/agent4kernel-serve/manifest.tsv").read_text().splitlines()):
    if i == 0:
        continue
    rel, sha, lines = line.split("\t")
    data = (root / rel).read_bytes()
    ok = hashlib.sha256(data).hexdigest() == sha and len(data.decode("utf-8").splitlines()) == int(lines)
    rows += 1
    if not ok:
        bad += 1
        print("MISMATCH", rel)
print(f"checked={rows} mismatches={bad}")
PY
```

## 覆盖范围（按源 skill 前缀）

- 服务就绪、健康与启动/停止：`vllm-test-serve`、`service-health-check`、`sglang-serve`、`vllm-profiling-serve`、`model-serve-verify`、`model-service-ready`、`container-runtime-capability-check`、`vllm-serve`、`sglang-service-control`、`sglang-owned-resource-cleanup`。
- 生命周期、故障保留与远程执行：`metax-container-lifecycle`、`vllm-teardown`、`benchmark-teardown`、`performance-analysis-container-readiness`、`remote-ssh`。
- 故障诊断、阶段/变化分类与修复验证：`sglang-runtime-error-diagnosis`、`sglang-failure-signature-extraction`、`sglang-runtime-stage-classification`、`sglang-failure-change-classification`、`sglang-config-fix-verification`、`sglang-python-hotpatch-repair`。
- 显存/TP/参数规划：`vram-capacity-check`、`tensor-parallel-divisibility-check`、`serve-params-propose`、`benchmark-model-dataset-validate`。
- 基准压测、命令计划与结果对账：`bench-sweep-run`、`benchmark-summary-build`、`benchmark-report-render`、`benchmark-result-compare`、`onnx-runtime-benchmark`、`vllm-bench-regression-report`、`batched-test-dry-run`、`batched-test-launch`、`batched-test-evidence-analyze`、`modelzoo-result-reconcile`、`modelzoo-result-normalize`、`modelzoo-evidence-completeness`、`unified-report-build`、`sglang-quantization-report-generation`、`bench-serving-run`、`sglang-serving-benchmark`、`vllm-serving-benchmark`、`bench-params-resolve`、`benchmark-command-plan`、`vllm-cli-capability-scan`。
