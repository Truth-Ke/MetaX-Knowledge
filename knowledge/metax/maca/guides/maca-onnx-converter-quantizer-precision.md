---
type: Guide
title: MACA ONNX 工具链：MacaConverter 转换/优化、MacaQuantizer INT8 量化、校准数据准备与 MacaPrecision 精度对比
description: MetaX 推理工具链的 ONNX 侧命令与契约：MacaConverter 源框架与优化参数（fp32_to_fp16/simplify/extract_sub/op_set/fuse_pad_pool/fp32_to_u8/matmul_to_gemm/fuse_mha）、MacaQuantizer 的 ONNX 限定/opset 11-13/算法与校准门禁/YAML 字段/MXGPU 环境变量与隔离发布、校准数据 ABI 顺序与 NPY 契约、MacaPrecision 的 snr/cosine/mse CLI，以及源文件拼装污染警示与证据边界。
tags:
- task.lookup
- task.implementation
- topic.quantization
- topic.tooling
- topic.precision
- task.integration
- task.validation
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: converter-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-converter/SKILL.md#L33-L64
  role: primary
- key: converter-contract
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-converter/references/command-contract.md#L1-L26
  role: constraint
- key: converter-matrix-ops
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-converter/references/command-matrix.md#L1-L117
  role: reference
- key: converter-matrix-examples
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-converter/references/command-matrix.md#L121-L180
  role: reference
- key: converter-matrix-opt
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-converter/references/command-matrix.md#L405-L527
  role: reference
- key: converter-script-validate
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-converter/scripts/run_converter.py#L103-L110
  role: implementation
- key: converter-script-run
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-converter/scripts/run_converter.py#L175-L235
  role: implementation
- key: quantizer-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-quantizer/SKILL.md#L30-L54
  role: primary
- key: quantizer-guide
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-quantizer/references/maca-quantizer-guide.md#L5-L48
  role: reference
- key: quantizer-contract
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-quantizer/references/quantization-contract.md#L1-L34
  role: constraint
- key: quantizer-script-contract
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-quantizer/scripts/quantizer_contract.py#L7-L101
  role: implementation
- key: quantizer-script-const
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-quantizer/scripts/run_quantizer.py#L16-L17
  role: implementation
- key: quantizer-script-plan
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-quantizer/scripts/run_quantizer.py#L72-L156
  role: implementation
- key: quantizer-script-run
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-quantizer/scripts/run_quantizer.py#L211-L305
  role: implementation
- key: calib-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-calibration-data-prepare/SKILL.md#L29-L53
  role: primary
- key: calib-contract
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-calibration-data-prepare/references/dataset-contract.md#L1-L19
  role: constraint
- key: calib-script-dtypes
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-calibration-data-prepare/scripts/prepare_calibration.py#L22-L31
  role: implementation
- key: calib-script-shape
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-calibration-data-prepare/scripts/prepare_calibration.py#L88-L123
  role: implementation
- key: calib-script-publish
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-calibration-data-prepare/scripts/prepare_calibration.py#L151-L165
  role: implementation
- key: calib-script-run
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-calibration-data-prepare/scripts/prepare_calibration.py#L167-L253
  role: implementation
- key: precision-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-precision/SKILL.md#L89-L131
  role: primary
- key: precision-matrix
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-precision/references/command-matrix.md#L5-L7
  role: constraint
- key: precision-matrix-pollution
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-precision/references/command-matrix.md#L33-L528
  role: reference
- key: precision-matrix-tail
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-precision/references/command-matrix.md#L529-L535
  role: reference
- key: precision-examples
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/maca-precision/references/examples.md#L5-L16
  role: example
aliases:
- maca-onnx-converter-quantizer-precision
- MacaConverter
- MacaQuantizer
- MacaPrecision
- maca_converter
- maca_quantizer
- maca_precision
- MACA ONNX 量化
- MACA ONNX 精度对比
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: converter-doc-contract
  kind: doc
  section: MacaConverter：转换与 ONNX 优化参数
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - converter-skill
  - converter-contract
  - converter-matrix-ops
  - converter-matrix-examples
  - converter-matrix-opt
  locator: maca-converter/SKILL.md#L33-L64; references/command-contract.md#L1-L26; references/command-matrix.md#L1-L117; references/command-matrix.md#L121-L180; references/command-matrix.md#L405-L527
  note: 官方 3.8.0.x 文档摘录（doc 级）与收编 contract；不把文档默认值当本仓实测。
- id: converter-runner-code
  kind: code
  section: MacaConverter：转换与 ONNX 优化参数
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - converter-script-validate
  - converter-script-run
  locator: run_converter.py#L103-L110; run_converter.py#L175-L235
  note: attempt 路径（uuid.uuid4().hex 后缀）、help 探针、overwrite 门禁与 ONNX 校验分发来自脚本；REAL_INTEGRATION 未完成。
- id: quantizer-doc-contract
  kind: doc
  section: MacaQuantizer：ONNX INT8 量化契约与隔离执行
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - quantizer-skill
  - quantizer-guide
  - quantizer-contract
  locator: maca-quantizer/SKILL.md#L30-L54; references/maca-quantizer-guide.md#L5-L48; references/quantization-contract.md#L1-L34
  note: opset/算法/阈值/设备/校准范围与 YAML 字段来自文档；MACA_QUANTIZER_USING_MXGPU 由设备推导。
- id: quantizer-runner-code
  kind: code
  section: MacaQuantizer：ONNX INT8 量化契约与隔离执行
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - quantizer-script-contract
  - quantizer-script-const
  - quantizer-script-plan
  - quantizer-script-run
  locator: quantizer_contract.py#L7-L101; run_quantizer.py#L16-L17; run_quantizer.py#L72-L156; run_quantizer.py#L211-L305
  note: manifest/ABI 匹配、run_id 单段与 standalone-uuid4().hex 默认、attempt 路径（quant-attempt-uuid4().hex）、探针、base64 配置写入、日志脱敏与发布门禁来自脚本；额外 dataset 键在 run_quantizer.build_plan/_render_config 中只保留三项，而 quantizer_contract.build_quantization_plan 会保留其余键，存在实现不一致。
- id: calib-doc-contract
  kind: doc
  section: 校准数据准备：ABI 顺序、NPY 与拒绝计数
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - calib-skill
  - calib-contract
  locator: maca-calibration-data-prepare/SKILL.md#L29-L53; references/dataset-contract.md#L1-L19
  note: 显式预处理适配器、ABI 名称/顺序、dtype 白名单与拒绝计数/发布契约来自 skill 与参考。
- id: calib-runner-code
  kind: code
  section: 校准数据准备：ABI 顺序、NPY 与拒绝计数
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - calib-script-dtypes
  - calib-script-shape
  - calib-script-publish
  - calib-script-run
  locator: prepare_calibration.py#L22-L31; prepare_calibration.py#L88-L123; prepare_calibration.py#L151-L165; prepare_calibration.py#L167-L253
  note: NPY v1.0 手写格式、shape 兼容、staging/backup（backup-uuid4().hex）发布、错误码输入顺序与 list 计数来自脚本。
- id: precision-doc-contract
  kind: doc
  section: MacaPrecision：CPU/GPU 输出精度对比
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - precision-skill
  - precision-matrix
  - precision-matrix-pollution
  - precision-matrix-tail
  - precision-examples
  locator: maca-precision/SKILL.md#L89-L131; references/command-matrix.md#L5-L7; references/command-matrix.md#L33-L528; references/command-matrix.md#L529-L535; references/examples.md#L5-L16
  note: 命令矩阵仅第 5-7 行为 MacaPrecision 操作；第 33-528 行混入 MacaConverter 官方文档，第 529-535 行为通用结构化执行说明，均不在本卡采信为 MacaPrecision 操作契约。
- id: scope-and-boundary
  kind: doc
  section: 适用范围、证据边界与未决条件
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - converter-skill
  - quantizer-skill
  - calib-skill
  locator: maca-converter/SKILL.md#L50-L64; maca-quantizer/SKILL.md#L48-L62; maca-calibration-data-prepare/SKILL.md#L47-L61
  note: REAL_INTEGRATION 未完成、文档 3.8.0.x 摘录与平台分类非逐型号验证等边界来自三类 skill 的边界/验证段。
gaps: []
---
> **直接结论**：MacaConverter 负责多框架转 ONNX 与优化，MacaQuantizer 只接受 ONNX、opset 11–13 并以 ABI 对齐的 NPY 校准数据做 INT8 量化，MacaPrecision 用 `snr`/`cosine`/`mse` 比较 CPU/GPU 输出；三者都要求隔离 attempt、校验后发布且不宣称精度收益。需要 ABI/输出数值门禁细节时跳转 [onnx-output-compare-abi-contract](../../../inference/shared/guides/onnx-output-compare-abi-contract.md)；需要 MACA provider 改写与运行时证据时跳转 [maca-onnxruntime-provider-contract](maca-onnxruntime-provider-contract.md)；W8A8/LightCompress 量化流程见 [llmc-lightcompress-w8a8-quantization](../../../inference/shared/guides/llmc-lightcompress-w8a8-quantization.md)；数值误差原则见 [数值质量](../../../inference/shared/concepts/quantization/numerical-quality.md)。

## MacaConverter：转换与 ONNX 优化参数

`MacaConverter` 把多种框架模型转为 ONNX，并提供受支持的 ONNX 优化；统一入口为 `python -m maca_converter`，核心参数 `--model_path`、`--model_type`、`--output`。（`maca-converter/SKILL.md#L33-L64`、`references/command-contract.md#L1-L26`）

**源框架与输入形态**（`references/command-matrix.md#L1-L117`、`#L121-L180`）：

- 支持源框架：Caffe、TensorFlow（`tf-h5`、`tf-sm`、`tf-ckpt`、`tf-graph`；SavedModel 目录需含 `assets/saved_model.pb/variables`）、PyTorch（需 `model_def_file`/class/input_shape 等模型定义；旧 v1 `model_definition` 映射到 `--model_def_file`）、PaddlePaddle、Darknet（仅 yolov3/yolov4）。
- Caffe 的 `model_path` 是目录，需含 `.prototxt` 与 `.caffemodel`；H5 传 `.h5` 文件；ONNX 优化使用 `--model_type onnx`。
- 示例：`python -m maca_converter --model_path ./test.onnx --model_type onnx --output ./output.onnx`。

**优化与功能参数**（`references/command-contract.md#L5-L16`、`references/command-matrix.md#L405-L527`）：

| 功能 | 参数与默认值/限制 |
| --- | --- |
| ONNX 简化 | 默认开启（常量折叠、Conv+BN 融合等）；`--simplify 0` 关闭 |
| FP32→FP16 | `--fp32_to_fp16 1`（把相关算子输入类型由 Float32 改为 Float16） |
| 子图提取 | `--extract_sub 1 --inputs <...> --outputs <...>`（两者必须同时给出） |
| opset 转换 | `--op_set <version>`，示例 `--op_set 13` |
| 动态 batch | `--dynamic_batch 1` |
| Pad+Pool 融合 | `--fuse_pad_pool 1` |
| Float32→Uint8 | `--fp32_to_u8 1`（仅改模型 input 数据类型，不是所有算子） |
| MatMul+Add→Gemm | `--matmul_to_gemm 1` 默认开启；`--matmul_to_gemm 0` 关闭；满足条件时内部自动判断 |
| MHA 融合 | `--fuse_mha 1` 默认开启；KQV 组合融合成 MultiHeadAttentionV1；`--fuse_mha 0` 关闭 |

**安装与依赖（官方 3.8.0.x 文档摘录，doc 级）**（`references/command-matrix.md#L41-L91`）：

- MacaConverter 以 wheel 分发，建议 Python 3.10 的 Conda 环境；安装 MacaRT 后 wheel 位于 `/opt/maca-ai/onnxruntime-maca/python/tools`。
- 安装顺序示例：`pip install onnxruntime_gpu-1.12.0+mc*.whl`、`pip install maca_converter-*.whl`；wheel 安装过程会自动拉取依赖（`numpy`、`onnx`、`onnxruntime-gpu`、`TensorFlow==2.4.0`、`torch`、`torchvision`、`onnxoptimizer==0.2.6`、`rich==12.0.0`、`packaging`、`pyyaml`、`paddlepaddle`、`paddle2onnx`）。
- 若运行时报 `ImportError: libpython3.10.so.1.0: cannot open shared object file`，文档给出的处理是把对应 conda 环境的 `lib` 目录加入 `LD_LIBRARY_PATH`（文档示例含占位路径，本卡不照抄本地路径）。

**运行器（`run_converter.py`）事务契约**（`maca-converter/SKILL.md#L37-L64`、`scripts/run_converter.py#L103-L110`、`#L175-L198`）：

- 先执行 `python -m maca_converter --help` 探针；探针失败区分传输错误、`CONVERTER_UNAVAILABLE`（模块不存在）与 `COMMAND_FAILED`。
- 输出始终先写到唯一隐藏 attempt 路径（`.<name>.maca-attempt-<uuid4().hex>`；`uuid4().hex` 为 32 位十六进制、无连字符）；最终输出已存在时必须 `overwrite_authorized=true`，否则 `OUTPUT_EXISTS`（本地先检查；远程/容器用 `test ! -e` 门禁）。
- 转换退出码 0 但本地 attempt 不存在或为空 → `COMMAND_FAILED`；本地直连用 `onnx-model-inspect` 校验 ONNX，远程/容器在对应域运行 `onnx.checker.check_model`；校验不通过 → `ONNX_INVALID`；仅校验通过才发布（本地 `copyfile` 到最终路径，远程 `mv` attempt 到最终路径）。
- SSH 密码/jump 密码等敏感值在命令证据、错误与报告中脱敏（`<redacted>`）；容器 `exec_args` 只插在 `docker exec` 与精确容器名之间；本 Skill 不安装/升级运行时包，不声称数值等价或运行时支持。
- **验证状态**：`CONTROLLED_EXECUTION` 仅用模拟转换器/传输器/注入式校验器；真实 MacaConverter 安装、SSH/容器目标、代表模型与 ONNX checker 的 `REAL_INTEGRATION` 尚未完成。（`maca-converter/SKILL.md#L58-L64`）

## MacaQuantizer：ONNX INT8 量化契约与隔离执行

**限定与默认值**（`maca-quantizer/SKILL.md#L30-L54`、`references/maca-quantizer-guide.md#L5-L48`、`references/quantization-contract.md#L1-L34`、`scripts/run_quantizer.py#L16-L17`、`#L72-L138`）：

- 输入仅支持 ONNX（`import_model` 必须以 `.onnx` 结尾，否则 `UNSUPPORTED_MODEL_FORMAT`）；其他框架先经 MacaConverter 转 ONNX。
- 支持的 ONNX opset：**11、12、13**，默认 13；量化算法：`percentile`、`minmax`、`mse`、`kl`，默认 `percentile`。
- `output_threshold` 范围 0 到 1，默认 0.1；`collecting_device` 为 `cpu` 或 `gpu`，默认 `gpu`；部署时 `MACA_QUANTIZER_USING_MXGPU=1`（GPU 采集）或 `0`（CPU 采集），由运行器按设备推导。
- 校准数量 `calib_num` 范围 **50 到 500**（整数，拒绝 bool）；`batch_size` 正整数；`export_type` 默认 `onnx`、`export_batch` 默认 1、`without_bs` 与 `force_advance_quant` 默认 `false`。
- 典型配置（缩略示例，字段来自 guide）：

```yaml
import_model: /models/model.onnx
export_model: /outputs/model-int8.onnx
export_type: onnx
export_batch: 1
opset: 13
quant_algorithm: percentile
output_threshold: 0.1
collecting_device: gpu
dataset:
  calib_dir: /data/calibration
  calib_num: 200
  batch_size: 8
  preprocessing: {enable: false}
```

- 安装与调用：MacaQuantizer 随 MacaRT 以 wheel 分发，通常位于 `/opt/maca-ai/onnxruntime-maca/python/tools`；调用 `python -m maca_quantizer -c quantize.yaml`。
- 校准数据：`calib_dir` 可指向目录或 `dataset.txt`；单输入模型使用每行按空白分隔后的第一列；多输入模型每行是一个样本、各输入文件以空格分隔，且多输入数据必须为 NPY 或二进制格式。若内置图像预处理与模型不匹配，应离线预处理为 NPY/二进制并把 `preprocessing.enable` 设为 `false`；启用预处理时只能提供模型契约已确定的值（通道翻转、均值、标准差、缩放、填充或中心裁剪）。

**校准门禁与运行器事务**（`maca-quantizer/scripts/quantizer_contract.py#L7-L101`、`scripts/run_quantizer.py#L211-L305`、`references/quantization-contract.md#L14-L34`）：

- 校验输入请求（`build_quantization_plan`）：`import_model`/`export_model` 必填；`opset`∈{11,12,13}（整数）；`quant_algorithm`∈{percentile,minmax,mse,kl}；`output_threshold` 为数值且非 bool、范围 [0,1]；`collecting_device`∈{cpu,gpu}；`calib_num` 50-500、`batch_size`≥1。
- 校准清单必须**按相同顺序**列出与 `model_abi` 完全相同的输入，并给出精确 dtype/shape；`manifest.inputs != model_abi` 或 `manifest.input_order != 输入名列表` → `INVALID_CALIBRATION`；`accepted_count` 必须 ≥ `calib_num`；若 `<calib_dir>/dataset.txt` 存在，非空行数必须 ≥ `calib_num`，否则拒绝。
- `run_id` 只能是单个路径段（不得含 `/` 或 `\`），默认 `standalone-<uuid4().hex>`；每次解析到 `<run_root>/<run_id>/maca-quantizer`，并发工作流不共享旧的步骤默认目录。
- **配置生成与实现不一致**：`run_quantizer.py` 的 `build_plan` 与 `_render_config` 生成的 `quantize.yaml` 只包含量化器字段（`import_model/export_model/export_type/export_batch/opset/quant_algorithm/output_threshold/without_bs/force_advance_quant/collecting_device`）与 `dataset{calib_dir,calib_num,batch_size}`（`run_quantizer.py#L118-L130`、`#L149-L156`），**示例中的 `preprocessing` 等额外 dataset 键会被该运行器丢弃**；但同 skill 的 `quantizer_contract.py#L73-L92` 构造配置时会保留 `dataset` 的其余键（如 `preprocessing`）并覆盖三键，两者实现对额外 dataset 字段是否保留不一致，不能假设任一行为自动成立。`export_model` 改为唯一 attempt 路径 `.<name>.quant-attempt-<uuid4().hex>`（32 位十六进制、无连字符）；配置通过 base64 原子写入。
- 在精确本地/SSH/容器域执行 `python -m maca_quantizer --help` 探针（失败区分 `QUANTIZER_UNAVAILABLE`/`QUANTIZATION_FAILED`）与 `python -m maca_quantizer -c <config>`；容器命令布局为 `docker exec <exec_args...> <container> env <env...> python -m maca_quantizer ...`。
- 输出门禁：本地直写且最终输出已存在需要 `overwrite_authorized=true`，否则 `OUTPUT_EXISTS`；非本地情形用 `test ! -e` 门禁。退出非零 → `QUANTIZATION_FAILED`；本地 attempt 为空同样失败；随后要求尝试工件通过 ONNX 校验（本地用 `onnx-model-inspect`，远程/容器运行 `onnx.checker.check_model`），仅通过后发布（本地 `copyfile`、非本地 `mv`）。
- 日志与保密：stdout/stderr 脱敏（`ssh.pass`、`ssh.jump.pass` 替换为 `<redacted>`）后写到 `report_dir/quantizer.log`；`quantize.yaml`、规范化配置、命令证据、本地日志和返回 JSON 均不得包含 `ssh_pass`。
- **不宣称**：量化成功不代表 INT8 精度验收通过；本 Skill 不评估任务精度、不调整重试、不执行基准测试。`CONTROLLED_EXECUTION` 使用模拟量化器/传输器与注入式 ONNX 校验；真实 MacaQuantizer、SSH/Docker、MXGPU 采集、真实校准数据集与量化后精度验证的 `REAL_INTEGRATION` 尚未完成。（`maca-quantizer/SKILL.md#L48-L62`）

## 校准数据准备：ABI 顺序、NPY 与拒绝计数

`maca-calibration-data-prepare` 把模型特定的源样本转换为 MacaQuantizer 可用的有序 NPY 校准数据；预处理必须由**外部适配器**提供，仅凭 ONNX 形状无法安全推断归一化、缩放、分词、布局、填充或特征构造。（`maca-calibration-data-prepare/SKILL.md#L29-L53`）

- 适配器输入 `(sample, ordered_abi_specs)`，返回一个命名字典，键集合必须与 ABI 输入名集合完全一致、不返回额外名称；每个张量可以是类数组对象或 `{dtype, shape, data}` 对象。名称不匹配记 `InputOrderError`，在最终全部拒绝时错误码判为 `INPUT_ORDER_MISMATCH`。（`references/dataset-contract.md#L1-L19`、`prepare_calibration.py#L167-L221`）
- dtype 白名单（`prepare_calibration.py#L22-L31`）：`float16`、`float32`、`float64`、`int8`、`uint8`、`int32`、`int64`、`bool`；**没有 bfloat16**。ABI 输入 name 必须唯一、非空，shape 为 list。
- shape 兼容（`#L88-L123`）：rank 必须相同；期望维度为正整数时要求与实测精确相等；期望维度为符号、`null` 或非正时只要求实测维度 > 0。
- NPY 写入（`#L109-L123`）：手写 NPY v1.0 头（`descr` 小端格式、`fortran_order: False`、shape 字面量、16 字节头对齐），载荷按 dtype 打包；元素总数与 shape 不符或无法编码即拒绝该样本。
- 文件布局：每个接受的样本在 `val/` 下为每个输入写一个文件，文件名为 `{accepted_index:010d}_{input_name}.npy`（接受序号从 0 起）；`dataset.txt` 每个接受样本一行，按 ABI 顺序以空格列出相对路径，例如 `val/0000000000_tokens.npy val/0000000000_mask.npy`。
- 样本处理按调用方顺序进行，直到接受 `count` 个有效样本；适配器异常、错误 dtype/shape/data、名称不匹配都记入 `rejected_samples`（含 `source_index`/`reason`/`kind`）。接受数不足 `count` 时删除 staging，不发布；错误码：若所有拒绝均为 `InputOrderError` 且至少一条 → `INPUT_ORDER_MISMATCH`，否则 `SAMPLE_INSUFFICIENT`。
- manifest（`#L235-L247`）schema_version `"1.0"`，含 `input_order`、`inputs`、`requested_count`、`accepted_count`、`rejected_count`、`samples`（每样本每文件的 `input_name/path/dtype/shape/sha256`）与 `dataset_txt_sha256`。
- 发布（`#L151-L165`、`#L247-L253`）：所有工作在唯一同级 staging 目录；`output_dir` 必须是非空具体目录（拒绝根目录或空名），已存在且未 `overwrite_authorized=true` → `OUTPUT_EXISTS`；overwrite 时先把原目录改名为 `.<name>.backup-<uuid4().hex>`，再 `rename` staging，失败回滚备份，成功后删除备份；写出/发布 OSError → `WRITE_FAILED`。适配器或输出目录校验失败分别返回 `PREPROCESS_ADAPTER_REQUIRED`、`ABI_INVALID`、`INVALID_INPUT`。

## MacaPrecision：CPU/GPU 输出精度对比

- 命令矩阵（`maca-precision/references/command-matrix.md#L5-L7`，**仅第 5-7 行为本工具操作**）：`python -m maca_precision -i MODEL -t common|quantize -c snr|cosine|mse`；全量比较可加 `-b BATCH`；指定节点比较用 `-m node1,node2`。
- 结构化请求（`references/examples.md#L5-L16`）：`mode: execute`、`target: local|ssh`、`tool_args: {operation: compare, model_path, model_type, compare_method, scope, nodes?, batch_size?}`；示例 `model_type=common, compare_method=snr, scope=full`，以及 `model_type=quantize, compare_method=mse`。
- 接口契约（`maca-precision/SKILL.md#L89-L131`）：`mode` 仅 `execute`，`target` 仅 `local|ssh`，`timeout_ms` 1..86400000 默认 120000；`tool_args.operation` 仅 `compare`；SSH 只接受已有 SSH 配置或 `identity_file` 路径，拒绝内联凭据；执行前先做前置探测，缺依赖立即返回 `MISSING_DEPENDENCY`，不得自行 `pip install` 或在无超时控制下阻塞等待；`status` 只能是 `succeeded`/`failed`/`partial`，参数错误在执行前抛带错误码的 `SkillError`。
- 错误码：`INVALID_INPUT`、`UNSUPPORTED_MODE`、`UNSUPPORTED_TARGET`、`MISSING_DEPENDENCY`、`TOOL_NOT_FOUND`、`SSH_CONFIG_INVALID`、`SSH_CONNECT_FAILED`、`COMMAND_TIMEOUT`、`COMMAND_FAILED`、`OUTPUT_PARSE_FAILED`、`UNSUPPORTED_OPERATION`、`UNSUPPORTED_COMPARE_METHOD`、`UNSUPPORTED_MODEL_TYPE`、`MODEL_NOT_FOUND`；副作用为运行 CPU/GPU 推理并写入精度分析输出；默认不重试；示例提示不支持的 `MAE` 方法返回 `UNSUPPORTED_COMPARE_METHOD`、超时返回 `COMMAND_TIMEOUT` 并报告已产生的分析输出副作用。

## 适用范围、证据边界与未决条件

- **适用**：在 MetaX/MACA 工具链（MacaRT）上把模型转为 ONNX、做 ONNX 优化、对 ONNX 模型执行 INT8 量化、准备 ABI 顺序的 NPY 校准数据，以及比较 ONNX 模型 CPU 与 MetaX GPU 输出的 `snr`/`cosine`/`mse`。
- **证据等级**：MacaConverter/MacaQuantizer/MacaPrecision 的参数与命令来自官方 3.8.0.x 文档摘录（`doc`）与原子 skill 的收编契约；`run_converter.py`/`run_quantizer.py`/`prepare_calibration.py` 为 code 级事务实现。三者在源仓都标注真实工具/SSH/容器/ONNX checker/MXGPU/校准数据的 `REAL_INTEGRATION` 尚未完成，只有 `CONTROLLED_EXECUTION`/`CONTRACT_ONLY` 夹具测试；**本卡不声称任何实机精度、性能或量化收益**。
- **源文件污染警示（证据判断）**：
  1. `maca-precision/references/command-matrix.md` 只有第 5-7 行是 MacaPrecision 实际操作命令；第 1-32 行为 MacaPrecision 命令、结构化执行说明与通用执行约定，第 33-528 行为误并入的 MacaConverter 官方文档（从 MacaConverter 标题到 fuse_mha 示例与备注），第 529-535 行又回到通用结构化执行说明（Input/Command/Preconditions/Output/Errors/Side effects，字段仍写 MacaPrecision）。引用该文件时**禁止**把 33-528 行的 Converter 参数当 MacaPrecision 契约，也不要把 529-535 行的通用模板当成 Converter 参数或实际操作。
  2. `maca-converter/references/command-matrix.md` 含官方文档 URL 与示例占位路径；本卡只提炼参数与行为，不把这些 URL 当固定 snapshot，也不复制占位本地路径。
- **平台范围**：`platforms` 标为 `c500/c550/c600u` 是按 MetaX 栈可移植分类（MacaRT 工具链），源文没有逐 SKU 支持矩阵或实测；C500 手册是文档摘录目标，不构成对 c550/c600u 的独立验证。
- **反例**：
  1. 把 MacaQuantizer 当通用 ONNX 量化器——它只接受 ONNX、opset 11-13、`percentile/minmax/mse/kl`；其他框架须先转换。
  2. 用超出范围的值（如 `output_threshold` 越界、`calib_num<50` 或 `>500`、`collecting_device` 非 cpu/gpu）或 `run_id` 含 `/` 仍提交。
  3. 未提供显式预处理适配器或让适配器返回额外名称/缺输入；把 bfloat16 校准 NPY 交给本流程（dtype 白名单不含 bfloat16）。
  4. 最终输出已存在却未授权覆盖；或转换/量化进程退出码 0 但 attempt 为空/校验失败仍当作成功发布。
  5. 在命令证据/日志/配置里泄漏 SSH 密码；或把量化成功当精度验收通过。
- **未决条件**：工具版本（3.8.0.x 文档与当前镜像）、wheel 依赖解析、MXGPU 实际行为、真实 ONNX checker/ORT 兼容性、校准数据与模型特定预处理均需目标机复核。
- 相关卡：[llmc-lightcompress-w8a8-quantization](../../../inference/shared/guides/llmc-lightcompress-w8a8-quantization.md)、[maca-onnxruntime-provider-contract](maca-onnxruntime-provider-contract.md)、[onnx-output-compare-abi-contract](../../../inference/shared/guides/onnx-output-compare-abi-contract.md)、[数值质量](../../../inference/shared/concepts/quantization/numerical-quality.md)。
