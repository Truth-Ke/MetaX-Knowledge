---
type: Guide
title: vLLM-MetaX 自定义算子接入 companion：OOT 插件 A/B 通道、CustomOp.__new__ 拦截与 MACA 构建
description: 基于 vllm_opt_skill 的 out-of-tree 插件模板说明 MetaX vLLM 适配层的接入机制：vllm.general_plugins 入口与 pkgutil 自动发现、A 通道 CustomOp.__new__ 拦截器（解耦 vllm_metax op_registry_oot）、B 通道 monkey-patch 与 MY_VLLM_OPT_PATCHES 门控、ctypes 加载单文件 fused_ops.cu 并注册 torch.library.custom_op/register_fake/mutates_args、MACA C500 编译参数、W8A8 类继承链挂点、测试与微基准契约，以及参考文档与模板之间的新旧命名漂移。
tags:
- task.implementation
- task.integration
- task.testing
- topic.operators
- topic.compilation
- topic.graph_execution
- topic.runtime
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: plugin-skill-structure
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/SKILL.md#L25-L107
  role: primary
- key: plugin-skill-channels
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/SKILL.md#L111-L185
  role: primary
- key: plugin-skill-kernel-reg
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/SKILL.md#L188-L249
  role: primary
- key: plugin-skill-test-bench
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/SKILL.md#L252-L306
  role: primary
- key: plugin-skill-env
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/SKILL.md#L310-L318
  role: primary
- key: plugin-pyproject
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/template/pyproject.toml#L1-L18
  role: implementation
- key: plugin-py
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/template/my_vllm_opt/plugin.py#L30-L107
  role: implementation
- key: plugin-config
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/template/my_vllm_opt/config.py#L15-L63
  role: implementation
- key: plugin-registry
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/template/my_vllm_opt/registry.py#L11-L76
  role: implementation
- key: plugin-cuda-loader
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/template/my_vllm_opt/cuda_loader.py#L1-L137
  role: implementation
- key: plugin-makefile
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/template/csrc/Makefile#L1-L34
  role: implementation
- key: plugin-fused-ops
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/template/csrc/fused_ops.cu#L1-L82
  role: implementation
- key: plugin-bench
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/template/scripts/bench_template.py#L1-L154
  role: example
- key: plugin-unit-conftest
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/template/unit_test/conftest.py#L1-L139
  role: example
- key: plugin-ref-cuda
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/cuda-op-template.md#L1-L101
  role: reference
- key: plugin-ref-dynamo
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/dynamo-patch-compatibility.md#L1-L87
  role: reference
- key: plugin-ref-gotchas
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/plugin-dev-gotchas.md#L1-L109
  role: reference
- key: plugin-ref-class-hierarchy
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/vllm-metax-class-hierarchy.md#L1-L70
  role: reference
aliases:
- vLLM-MetaX OOT plugin
- my_vllm_opt
- CustomOp.__new__ interceptor
- vllm-metax custom op integration
- MY_VLLM_OPT_PATCHES
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: ab-channels
  kind: code
  section: A/B 双通道与自动发现
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - plugin-pyproject
  - plugin-skill-structure
  - plugin-skill-channels
  - plugin-py
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/template/pyproject.toml#L1-L18; vllm_opt_skill/skills/vllm-custom-op-integration/SKILL.md#L25-L107,L111-L185; vllm_opt_skill/skills/vllm-custom-op-integration/template/my_vllm_opt/plugin.py#L76-L107
  note: 入口是 pyproject 的 vllm.general_plugins → my_vllm_opt.plugin:register；pkgutil.walk_packages 自动扫描 customized/ops/<module>.py（导出 register_oot_classes）与 patches/<name>.py（导出 register）。A 通道 OOT 类只要加载就生效，B 通道 patch 由 MY_VLLM_OPT_PATCHES 选择；新 kernel 常 A+B 配对，否则 baseline enabled() 返回 False 会静默退回 forward_native。
- id: customop-intercept
  kind: code
  section: A 通道：CustomOp.__new__ 拦截器
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - plugin-py
  - plugin-skill-channels
  - plugin-ref-gotchas
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/template/my_vllm_opt/plugin.py#L30-L59; vllm_opt_skill/skills/vllm-custom-op-integration/SKILL.md#L111-L143; vllm_opt_skill/skills/vllm-custom-op-integration/references/plugin-dev-gotchas.md#L43-L62
  note: 拦截器把替换表放在 CustomOp._my_vllm_opt_our_oot，保存原 __new__ 后在构造时按 cls.__name__ 换类并回落原 __new__；因此不向 vllm_metax op_registry_oot 写入，避开其 assert key not in op_registry_oot。注册需幂等并保留原 enabled 以便 rollback；forward_oot 与 patched function 内禁止 print/logger（进入 torch._dynamo trace），register() 阶段可打印。三种模式：薄壳路由、forward_oot 直调、仅翻 enabled()=True 复用 SDK forward_oot。
- id: env-switches
  kind: config
  section: 环境变量与注册状态
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - plugin-config
  - plugin-skill-env
  - plugin-ref-gotchas
  - plugin-registry
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/template/my_vllm_opt/config.py#L15-L53; vllm_opt_skill/skills/vllm-custom-op-integration/SKILL.md#L310-L318; vllm_opt_skill/skills/vllm-custom-op-integration/references/plugin-dev-gotchas.md#L5-L17; vllm_opt_skill/skills/vllm-custom-op-integration/template/my_vllm_opt/registry.py#L11-L76
  note: 模板 config.py 实际实现 MY_VLLM_OPT_ENABLE（1/true/yes/on 为真）、MY_VLLM_OPT_PATCHES（None=未设置，空列表=显式空；all 命中全部）与 MY_VLLM_OPT_LOG_LEVEL；SKILL 还列出 CAPTURE_SHAPES/SHAPES_FILE。_env_list 用 is not None 区分未设置与空值，避免 [] falsy 触发全量启用。registry.py 按 name 注册 patch，apply 前先取 original_func（未给时取当前属性），支持 rollback 与状态查询。
- id: ctypes-custom-op
  kind: code
  section: ctypes custom_op 与 register_fake
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - plugin-cuda-loader
  - plugin-skill-kernel-reg
  - plugin-fused-ops
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/template/my_vllm_opt/cuda_loader.py#L1-L137; vllm_opt_skill/skills/vllm-custom-op-integration/SKILL.md#L188-L249; vllm_opt_skill/skills/vllm-custom-op-integration/template/csrc/fused_ops.cu#L1-L82
  note: 每个 kernel 导出 extern "C" launch_<op>，ctypes 的 argtypes 顺序与类型必须与 launcher 逐一对齐否则 segfault；通过 torch.cuda.current_stream().cuda_stream 传当前 stream。用 @torch.library.custom_op 包装，原地写张量必须列入 mutates_args（如 x、residual）否则 torch.compile 可能消除副作用；register_fake 给 Dynamo 提供 shape/dtype/device 元数据，原地 op 返回 None。.so 缺失时 is_cuda_available() 为假并回落纯 PyTorch；所有 kernel 约定放在单文件 csrc/fused_ops.cu，两个 Makefile 都指向它。
- id: maca-build
  kind: code
  section: MACA C500 构建约定
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - plugin-makefile
  - plugin-fused-ops
  - plugin-skill-structure
  - plugin-ref-cuda
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/SKILL.md#L25-L107; vllm_opt_skill/skills/vllm-custom-op-integration/template/csrc/Makefile#L1-L34; vllm_opt_skill/skills/vllm-custom-op-integration/template/csrc/fused_ops.cu#L1-L82; vllm_opt_skill/skills/vllm-custom-op-integration/references/cuda-op-template.md#L74-L101
  note: 模板 Makefile 默认 CUCC=/opt/maca/tools/cu-bridge/bin/cucc、MACA_PATH=/opt/maca、TORCH_PATH=/opt/conda/lib/python3.10/site-packages/torch，CXXFLAGS 含 -std=c++17 -O3 -fPIC -ffast-math，CUFLAGS 含 -DUSE_MACA -DMACA_C500，include 指向 torch、maca 与 cu-bridge；产物 my_vllm_opt/libfused_ops.so。fused_ops.cu 使用 __maca_bfloat16/__maca_bfloat162、__bfloat1622float2、__floats2bfloat162_rn、WARP_SIZE 64 与 <common/maca_bfloat16.h>。替代的 CUDAExtension 路线使用 TORCH_LIBRARY/TORCH_LIBRARY_IMPL + PYBIND11_MODULE，setup.py extra_compile_args 中 cxx 为 `-std=c++17 -O3`、nvcc 为 `-std=c++17 -O3 -DUSE_MACA -DMACA_C500`，include_dirs 含 `/opt/maca/include` 与 `/opt/maca/tools/cu-bridge/include`，再用 build_ext --inplace 与 pip install -e . --no-build-isolation --no-deps 构建安装。
- id: w8a8-hierarchy
  kind: code
  section: W8A8 类继承链挂点
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - plugin-ref-class-hierarchy
  - plugin-ref-gotchas
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/vllm-metax-class-hierarchy.md#L1-L70; vllm_opt_skill/skills/vllm-custom-op-integration/references/plugin-dev-gotchas.md#L31-L41
  note: W8A8 量化 Linear 链为 RowParallelLinear/MergedColumnParallelLinear → .quant_method CompressedTensorsLinearMethod → .scheme CompressedTensorsW8A8Int8 → .scheme.kernel MctlassScaledMMLinearKernel；kernel.apply_weights 调 ops.scaled_int8_quant(x) → cutlass_scaled_mm，_get_layer_params 返回 (weight_q, weight_s, input_s, input_zp, azp_adj)。替换对应层级应挂到 scheme.kernel、scheme 或 quant_method，避免在 quant_method 上找 kernel 方法。_POSSIBLE_INT8_KERNELS 以 PlatformEnum.OOT 映射 [MctlassScaledMMLinearKernel] 覆写 vllm 线性 kernel 表，init_int8_linear_kernel() 选首个 can_implement() 为 True 的项。Qwen2MLP 不保存 self.intermediate_size，d 需由 gate_up.shape[-1]//2 推算。
- id: test-bench-contract
  kind: code
  section: 测试与微基准契约
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - plugin-skill-test-bench
  - plugin-bench
  - plugin-unit-conftest
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/SKILL.md#L252-L306; vllm_opt_skill/skills/vllm-custom-op-integration/template/scripts/bench_template.py#L1-L154; vllm_opt_skill/skills/vllm-custom-op-integration/template/unit_test/conftest.py#L1-L139
  note: unit_test/ 用 ctypes 直接加载 .so，不依赖 vllm；conftest 提供 load_lib（按 op 登记 argtypes）、validate_correctness（默认 atol=0.1、rtol=0.02）、benchmark(fn, warmup=10, iters=100)、C500Stream 同步包装；pytest 默认跳过 @pytest.mark.perf，需 --perf。micro-bench 契约要求 stdout 最后一行可解析为 <float> us/call；默认 wall-clock；--profile 用 torch.profiler 的 CUDA activity 统计 kernel/gpu_memcpy dur 总和并除以实际 profile 迭代数（模板取 max(iters//2,20)，warmup 取 max(warmup//3,5)）；模板默认形状 16x1536、iters=100、warmup=30，默认先打印 max_abs_diff 是否 <0.01（模板不因 MISMATCH 中止；这些是示例默认值，不是实测最优形状）。
- id: dynamo-rules
  kind: doc
  section: Dynamo 兼容与报错定位
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - plugin-ref-dynamo
  - plugin-ref-cuda
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/dynamo-patch-compatibility.md#L1-L87; vllm_opt_skill/skills/vllm-custom-op-integration/references/cuda-op-template.md#L1-L101
  note: 策略 A 让 Dynamo 透明追踪 torch.ops.* 与纯 PyTorch 运算（要求 C++ 扩展通过 TORCH_LIBRARY/TORCH_LIBRARY_IMPL 注册并在 register() 中 import 触发）；策略 B 用 @torch.compiler.disable() 把复杂 patch 变黑盒，代价是被包裹整段不进 Inductor，但内部 GEMM 仍可能在自身编译范围内。报错速查覆盖 Observed exception（先 TORCHDYNAMO_VERBOSE=1 看真实异常）、ObservedAttributeError（检查 __init__ 属性）、Unsupported Skip inlining（提高 disable 层级或改 custom op）、GuardOnDataDependentSymInt（避免数据依赖动态 shape）。调试顺序为 --enforce-eager → TORCHDYNAMO_VERBOSE=1 → TORCH_LOGS=+dynamo。
- id: drift-boundary
  kind: doc
  section: 新旧方案漂移与边界
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - plugin-ref-gotchas
  - plugin-skill-channels
  - plugin-skill-env
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/plugin-dev-gotchas.md#L5-L84; vllm_opt_skill/skills/vllm-custom-op-integration/SKILL.md#L111-L185,L310-L318
  note: 参考文档存在漂移：plugin-dev-gotchas 使用旧 MY_VLLM_OPT_FEATURES 命名（当前模板是 MY_VLLM_OPT_PATCHES），并给出旧方案先 import vllm_metax.customized 再直接写 op_registry_oot；主 SKILL 与模板 plugin.py 则用 __new__ 拦截器与 op_registry_oot 解耦。安装命令也从裸 pip install -e . 到 gotchas 建议 --no-build-isolation --no-deps。模板明确针对 MACA C500（模板与 Makefile 均带 C500 标记），未证明 C550/C600-U 或其它 vLLM 版本；无运行记录，属代码/文档级草稿。
---
# vLLM-MetaX 自定义算子接入 companion：OOT 插件 A/B 通道、CustomOp.__new__ 拦截与 MACA 构建

本卡整理 `vllm-custom-op-integration` 插件模板与参考文档，覆盖 MetaX vLLM 适配层如何通过 out-of-tree 插件接入自定义算子。模板明示面向 **MACA C500**（pyproject 描述、Makefile `-DMACA_C500` 与 fused_ops 注释均标记 C500，并设 `WARP_SIZE 64`）；本卡不把 C500 模板外推为 C550/C600-U 或其它 vLLM 版本已验证，也不含真实运行结果。通用 PyTorch `custom_op`/`register_fake`/Dynamo 契约见 [PyTorch 自定义算子接入契约](../../shared/guides/torch-custom-op-contract.md)，完整 GEMM 写回与 kCaseK/多 shape 限制见 [vLLM 最小独立 GEMM 插件写回](out-of-tree-gemm-plugin-writeback.md)。

**结论与跳转**：MetaX 侧接入优先按本卡的 A/B 双通道与 ctypes `custom_op` 契约，模板只对 C500 有编译依据；若你要看通用 PyTorch `custom_op`/`register_fake`/Dynamo 原则（不只 MetaX），跳到 [PyTorch 自定义算子接入契约](../../shared/guides/torch-custom-op-contract.md)；若目标是完整 GEMM 写回、dispatch.json 或 kCaseK 陷阱，跳到 [vLLM 最小独立 GEMM 插件写回](out-of-tree-gemm-plugin-writeback.md)。

## A/B 双通道与自动发现

插件通过 `pyproject.toml` 的 `[project.entry-points."vllm.general_plugins"]` 注册 `my_vllm_opt.plugin:register`，并声明 `[tool.setuptools.package-data] my_vllm_opt = ["*.so"]`（`pyproject.toml:1-18`）。`register()` 在 `MY_VLLM_OPT_ENABLE` 为真时先用 `pkgutil.walk_packages` 扫描 `customized/` 与 `patches/` 两个包，再按配置应用 patch；新加文件即被导入，无需维护清单（`plugin.py:76-107`、`SKILL.md:55-59`）。

- **A 通道（OOT 类替换）**：`customized/ops/<module>.py` 导出 `register_oot_classes(_our_oot)`，按 upstream 类名登记替换类；加载即全量安装，不受 `MY_VLLM_OPT_PATCHES` 选择。
- **B 通道（monkey-patch）**：`patches/<name>.py` 导出 `register()`，注册到 patch registry；由 `MY_VLLM_OPT_PATCHES=name1,name2` 或 `all` 决定应用哪些。
- **典型配对**：一个新 kernel op 常同时提供 A 类的 `forward_oot` 与 B 类强制 `Xxx.enabled()=True`；否则 baseline 的 `enabled()` 返回 False，dispatch 会静默退回 `forward_native`，profile 中看不到自定义 kernel（`SKILL.md:95-107`）。

## A 通道：CustomOp.__new__ 拦截器

`_install_customop_interceptor()` 在 `CustomOp` 类上创建 `_my_vllm_opt_our_oot` 字典，并把原 `CustomOp.__new__` 保存为 `_my_vllm_opt_original_new`；替换后的 `_patched_customop_new` 读取 `cls.__name__`，命中表项时把 `cls` 换成替换类，再调用原 `__new__`（`plugin.py:30-59`）。这样无需向 vllm_metax 的 `op_registry_oot` 写入，避免触发其 `assert key not in op_registry_oot` 冲突；旧参考文档中“先 import vllm_metax.customized 再直接覆盖 op_registry_oot”的做法已不是模板主路径（`plugin-dev-gotchas.md:43-62`、`SKILL.md:102-103`）。

三种真实模式（`SKILL.md:111-143`）：

1. **薄壳原地路由**：如 `MyRMSNorm.forward_oot` 直接转 `self.forward_cuda`，真正 kernel 调用在配对的 B patch 里；
2. **函数式直调**：如 `MySiluAndMul.forward_oot` 在 `is_cuda_available() and x.is_cuda` 时调用 `torch.ops.my_vllm_opt.silu_and_mul(x)`，否则用纯 PyTorch fallback；
3. **复用 SDK**：不写 OOT 类，只翻 `enabled()=True` 走 metax 既有 `forward_oot`。

**铁律**：`forward_oot` 与 patched function 内禁止 `print()`/`logger`，它们会进入 `torch._dynamo` trace 导致编译失败；诊断改用 kernel `printf`、`register()` 期日志或 `atexit` 汇总。保存 `original_func` 时必须在 apply 前捕获原属性（例如 `_orig_enabled = RMSNorm.enabled`），不要手动 `setattr` 后再注册，否则 rollback 无法恢复（`SKILL.md:141-181`）。

## 环境变量与注册状态

模板 `config.py` 只解析 `MY_VLLM_OPT_ENABLE`（`1/true/yes/on` 为真）、`MY_VLLM_OPT_PATCHES` 与 `MY_VLLM_OPT_LOG_LEVEL`；SKILL 环境变量表还列出 `MY_VLLM_OPT_CAPTURE_SHAPES`、`MY_VLLM_OPT_SHAPES_FILE`，但模板 config 未实现它们（`config.py:15-53`、`SKILL.md:310-318`）。`_env_list()` 在未设置时返回 `None`，设为空字符串时返回 `[]`；调用方必须用 `is not None` 判断，否则空列表 falsy 会触发“应用所有 patch”（`plugin-dev-gotchas.md:5-17`）。

`registry.py` 的 `register_patch` 仅登记不应用；`apply_patch` 在首次应用前取 `original_func or getattr(target, attr)` 并保存，然后 `setattr` 并置 `applied=True`；`rollback_patch` 还原原属性；`apply_enabled_patches` 对未注册名称打 warn（`registry.py:11-76`）。

## ctypes custom_op 与 register_fake

`cuda_loader.py` 在 `libfused_ops.so` 存在时用 `ctypes.CDLL` 加载，否则将 `_lib_available` 置 False 并打印 BASELINE 模式提示；仅在 `MY_VLLM_OPT_ENABLE` 为真时于导入期尝试加载（`cuda_loader.py:23-57`）。每个 kernel 需按顺序完成：导出 `extern "C" launch_<name>`、设置 `argtypes/restype`、用 `@torch.library.custom_op("ns::name", mutates_args=...)` 包装、再写 `@<wrapper>.register_fake`（`cuda_loader.py:1-11`、`SKILL.md:188-249`）。

- **参数对齐**：`argtypes` 的顺序与 C 类型必须和 `.cu` 中 `extern "C"` launcher 逐项一致，否则 ctypes 调用会 segfault；模板示例为 `(out, in, num_tokens, hidden_size, stream)`，stream 通过 `torch.cuda.current_stream().cuda_stream` 取得。
- **原地副作用**：原地写入的 tensor 必须列入 `mutates_args=("x","residual")`，否则 `torch.compile` 可能消除副作用；原地 op 通常返回 `None`。
- **fake 实现**：`register_fake` 返回形状/dtype/device 一致的 meta tensor（如 `torch.empty_like(x)`），原地 op 返回 `None`；只用于追踪元数据，不执行真实 kernel。
- **单文件约定**：所有 kernel 与 launcher 都放在 `csrc/fused_ops.cu`，`csrc/Makefile` 与 `unit_test/Makefile` 都编译同一个文件；不要拆成 per-op `.cu`（`fused_ops.cu:1-17`）。

## MACA C500 构建约定

`csrc/Makefile` 默认 `CUCC ?= /opt/maca/tools/cu-bridge/bin/cucc`、`MACA_PATH ?= /opt/maca`、`TORCH_PATH ?= /opt/conda/lib/python3.10/site-packages/torch`；编译 flags 为 `-std=c++17 -O3 -fPIC -ffast-math` 与 `-DUSE_MACA -DMACA_C500`，include 包含 torch 头、`$(MACA_PATH)/include` 与 `$(MACA_PATH)/tools/cu-bridge/include`，产物为 `my_vllm_opt/libfused_ops.so`，并检查编译后有输出文件（`Makefile:1-34`）。`fused_ops.cu` 使用 `__maca_bfloat16`/`__maca_bfloat162`、`__bfloat1622float2`、`__floats2bfloat162_rn`、`WARP_SIZE 64` 和 `<common/maca_bfloat16.h>`，launcher 将 `void* stream` 转为 `cudaStream_t`（`fused_ops.cu:11-82`）。

另一条 `TORCH_LIBRARY` 模板路线用 `TORCH_LIBRARY(ns, m)` 定义 schema、`TORCH_LIBRARY_IMPL(ns, CUDA, m)` 绑定实现，并必须加 `PYBIND11_MODULE` 才能被 Python import；schema 中原地参数用 `Tensor!` 标记。其 `setup.py` 使用 `CUDAExtension` + `BuildExtension`，`extra_compile_args` 的 `cxx` 为 `-std=c++17 -O3`，`nvcc` 为 `-std=c++17 -O3 -DUSE_MACA -DMACA_C500`，`include_dirs` 含 `/opt/maca/include` 与 `/opt/maca/tools/cu-bridge/include`，构建命令为 `python setup.py build_ext --inplace` 与 `pip install -e . --no-build-isolation --no-deps`（`cuda-op-template.md:1-101`）。

## W8A8 类继承链挂点

参考文档给出的类链（`vllm-metax-class-hierarchy.md:5-22`）：

```text
RowParallelLinear / MergedColumnParallelLinear
  .quant_method  -> CompressedTensorsLinearMethod.apply -> layer.scheme.apply_weights
  .scheme        -> CompressedTensorsW8A8Int8.apply_weights -> self.kernel.apply_weights
  .scheme.kernel -> MctlassScaledMMLinearKernel.apply_weights
                      -> ops.scaled_int8_quant(x) -> cutlass_scaled_mm
                    ._get_layer_params(layer)
                      -> (weight_q, weight_s, input_s, input_zp, azp_adj)
```

挂点选择：想跳过 `scaled_int8_quant` 并接收已量化输入，挂 `.scheme.kernel`；替换整个 `apply_weights`，挂 `.scheme`；替换 Linear 对外接口，挂 `.quant_method`。这条类继承链的独立整理见 [vLLM-MetaX W8A8 量化 Linear 类继承链与 monkey-patch 挂点](vllm-metax-w8a8-linear-class-hierarchy.md)，当你要核对 monkey-patch 具体挂点或 Qwen2MLP 结构时跳转该卡。`Qwen2MLP` 的 `__init__` 虽接收 `intermediate_size` 却不保存为实例属性，需用 `gate_up.shape[-1] // 2` 或 projection 输出尺寸推算（`vllm-metax-class-hierarchy.md:24-57`）。

W8A8 kernel 注册：`scaled_mm.py` 定义 `_POSSIBLE_INT8_KERNELS = {PlatformEnum.OOT: [MctlassScaledMMLinearKernel]}` 并覆写 `vllm.model_executor.kernels.linear._POSSIBLE_INT8_KERNELS`；`init_int8_linear_kernel()` 遍历该表，选第一个 `can_implement()` 返回 True 的 kernel（`vllm-metax-class-hierarchy.md:59-70`）。

## 测试与微基准契约

`unit_test/` 通过 ctypes 直接加载 `.so`，不依赖 vllm；`conftest.py` 提供 `load_lib()`（按 op 登记与 C launcher 一致的 argtypes）、`validate_correctness(actual, expected, label, atol=0.1, rtol=0.02)`、`benchmark(fn, warmup=10, iters=100)` 与退出时同步当前 stream 的 `C500Stream`；标注 `@pytest.mark.perf` 的测试默认跳过，需 `--perf` 运行（`conftest.py:20-139`）。

`bench_<op>.py` 的解析契约是 stdout 最后一行必须可解析为 `<float> us/call ...`；默认 `--num-tokens 16 --hidden-size 1536 --num-iters 100 --warmup 30`，默认先计算并打印 `max_abs_diff`（`<0.01` 显示 OK，否则 MISMATCH；模板本身不因 MISMATCH 中止）；`--profile` 模式用 `torch.profiler` 导出的 Chrome trace 中 `cat` 为 `kernel`/`gpu_memcpy` 的 `dur` 总和除以实际 profile 迭代数（模板取 `max(iters//2, 20)`，warmup 取 `max(warmup//3, 5)`），其余模式用 `time.perf_counter` 并除以用户 iters 计时（`bench_template.py:1-154`）。这些是模板默认参数，不是任何实际 kernel 的实测结果。

## Dynamo 兼容与报错定位

在 vLLM `VLLM_COMPILE` 下，替换 `forward` 的 OOT 类与 monkey-patch 都会被 Dynamo 追踪（`dynamo-patch-compatibility.md:1-9`）：

- **策略 A（首选）**：OOT 类内部只调用 `TORCH_LIBRARY` 注册的 `torch.ops.*` 与纯 PyTorch 运算，且无复杂实例属性链访问；要求扩展模块在 `register()` 中被 import 以触发注册，launcher 签名与 schema 匹配。
- **策略 B（备选）**：用 `@torch.compiler.disable()` 将复杂 patch 变成黑盒；代价是整段 MLP 不被 Inductor 优化，但内部 `gate_up_proj`/`down_proj` 等仍可在自身编译范围内；文档提示从 compiled 代码调用 disable 函数可能报 `Skip inlining`，且 vLLM 的 `TorchCompileWithNoGuardsWrapper` 行为需实测（`dynamo-patch-compatibility.md:31-52`）。

报错速查：`Observed exception` + 空 debug context 先用 `TORCHDYNAMO_VERBOSE=1` 看真实异常；`ObservedAttributeError` 检查 `self.xxx` 是否在 `__init__` 定义；`Unsupported: Skip inlining` 提高 disable 层级或改用 custom op；`GuardOnDataDependentSymInt` 避免数据依赖动态 shape（`dynamo-patch-compatibility.md:54-70`）。调试顺序为 `--enforce-eager` → `TORCHDYNAMO_VERBOSE=1` → `TORCH_LOGS="+dynamo"`（`plugin-dev-gotchas.md:98-109`）。

## 新旧方案漂移与边界

- **命名漂移**：`plugin-dev-gotchas.md` 使用旧 `MY_VLLM_OPT_FEATURES`（并给出 `cfg.features` falsy 例子），当前模板与 SKILL 使用 `MY_VLLM_OPT_PATCHES`；阅读参考文档时以模板 `config.py`/`plugin.py` 为准，并注意 `_env_list` 的 `None`/`[]` 语义（`plugin-dev-gotchas.md:5-17`）。
- **注册方案漂移**：gotchas 第 4 条描述直接写 `op_registry_oot`（先 import `vllm_metax.customized` 规避 assert），主 SKILL 与模板改为 `CustomOp.__new__` 拦截器解耦；二者不要混用。
- **安装命令漂移**：SKILL 模板创建段使用裸 `pip install -e .`，gotchas 第 6 条建议容器内加 `--no-build-isolation --no-deps` 以避免 build 环境卡住/联网拉依赖。
- **适用边界**：模板与文档只覆盖 MACA C500 编译标记及对应时期的接口；本卡不含编译、加载、性能或正确性实测；未验证 C550/C600-U 与其它 vLLM 版本。`libfused_ops.so` 缺失时插件按纯 PyTorch fallback 运行，不能据此声称 kernel 已生效；profile 里需看到 `my_vllm_opt::<op>` 才算接入成功。来源为本地源仓；内部个人路径与主机名未写入本卡。

## 相关卡

- [PyTorch 自定义算子接入契约](../../shared/guides/torch-custom-op-contract.md)
- [PyTorch 自定义算子与 register_fake](../../shared/concepts/graph-compile/custom-op-fake.md)
- [vLLM-MetaX 插件入口点](plugin-registration/entrypoints.md)
- [vLLM-MetaX 补丁规则](patch-framework/patch-rules.md)
- [上游 vLLM 的 torch.compile 集成](torch-compile.md)
- [W8A8 int8 MoE 后端选择](int8-moe-backend/int8-selection.md)
