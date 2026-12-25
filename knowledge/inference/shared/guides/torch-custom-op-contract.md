---
type: Guide
title: PyTorch 自定义算子接入契约：torch.library.custom_op、register_fake、ctypes 与 Dynamo 编译安全分发
description: 从 vllm_opt_skill 插件模板与编译安全分发示例抽取的通用 PyTorch 工程契约：torch.library.custom_op/register_fake/mutates_args、ctypes argtypes 与 extern "C" launcher 对齐、TORCH_LIBRARY/PYBIND11_MODULE/CUDAExtension 构建、Dynamo 透明与 disable 策略及报错定位、静态编译期门与运行期回落的两级路由、幂等注册与环境开关、ctypes 直载单测与 us/call 微基准契约。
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
- key: skill-kernel-reg
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/SKILL.md#L111-L286
  role: primary
- key: ref-dynamo
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/dynamo-patch-compatibility.md#L1-L87
  role: reference
- key: ref-gotchas
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/plugin-dev-gotchas.md#L1-L109
  role: reference
- key: ref-cuda-op
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/cuda-op-template.md#L1-L101
  role: reference
- key: loader-comments
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/template/my_vllm_opt/cuda_loader.py#L56-L99
  role: implementation
- key: template-config
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/template/my_vllm_opt/config.py#L15-L63
  role: implementation
- key: template-conftest
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/template/unit_test/conftest.py#L45-L139
  role: example
- key: template-bench
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/template/scripts/bench_template.py#L1-L154
  role: example
- key: gemm-plugin
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/myopt/plugin.py#L31-L139
  role: example
- key: gemm-dispatch
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/myopt/dispatch.json#L1-L17
  role: example
- key: gemm-pyproject
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/pyproject.toml#L11-L18
  role: implementation
- key: gemm-smoke
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/e2e_smoke.py#L1-L59
  role: example
- key: gemm-readme
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/README.md#L34-L51
  role: reference
- key: gemm-skill
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/SKILL.md#L43-L97
  role: reference
aliases:
- torch.library.custom_op contract
- register_fake
- mutates_args
- compile safe custom op dispatch
- ctypes argtypes segfault
- Dynamo custom op strategy
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: custom-op-contract
  kind: code
  section: torch.library.custom_op 与 register_fake 契约
  scope:
    platforms: any
  evidence:
  - skill-kernel-reg
  - loader-comments
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/SKILL.md#L141-L152,L188-L249; vllm_opt_skill/skills/vllm-custom-op-integration/template/my_vllm_opt/cuda_loader.py#L56-L99
  note: 用 @torch.library.custom_op("ns::op", mutates_args=()) 把函数注册为不透明 torch.ops 算子；原地写入张量必须列入 mutates_args，否则 torch.compile 可能消掉副作用；register_fake 返回 shape/dtype/device 一致的 meta tensor（原地 op 返回 None），供 Dynamo/编译追踪。ctypes 的 argtypes 顺序与类型必须与 extern "C" launcher 一致否则 segfault；示例用 torch.cuda.current_stream().cuda_stream 传当前 stream。forward 内禁 print/logger。
- id: build-registration
  kind: code
  section: 构建与注册链路
  scope:
    platforms: any
  evidence:
  - ref-cuda-op
  - ref-gotchas
  - gemm-skill
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/cuda-op-template.md#L1-L101; vllm_opt_skill/skills/vllm-custom-op-integration/references/plugin-dev-gotchas.md#L19-L30; vllm_e2e/gemm/skills/gemm-writeback/SKILL.md#L69-L97
  note: C++ 扩展用 TORCH_LIBRARY(ns,m) 定义 schema、TORCH_LIBRARY_IMPL(ns,CUDA,m) 绑定实现，并必须包含 PYBIND11_MODULE(TORCH_EXTENSION_NAME,m) 才能被 Python import；原地参数 schema 用 Tensor!。扩展模块必须在 register()/插件加载时被 import 才触发 TORCH_LIBRARY 注册，否则 torch.ops 命名空间缺失。CUDAExtension 路线给 cxx/nvcc 传编译 flags 与 include_dirs，用 python setup.py build_ext --inplace 与 pip install -e . --no-build-isolation --no-deps；容器内 setuptools 遇 git dubious ownership 需对宿主仓库根设置 safe.directory。
- id: dynamo-strategies
  kind: doc
  section: Dynamo 兼容策略与报错速查
  scope:
    platforms: any
  evidence:
  - ref-dynamo
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/dynamo-patch-compatibility.md#L1-L87
  note: 策略 A 让 Dynamo 透明追踪 TORCH_LIBRARY 注册的 torch.ops.* 与纯 PyTorch 运算，要求 launcher schema 匹配且扩展被 import；策略 B 用 @torch.compiler.disable() 把复杂 patch 变黑盒，整段不被 Inductor 优化但内部 GEMM 仍可能各自编译，且从 compiled 代码调用 disable 可能报 Skip inlining、vLLM 专用 wrapper 需实测。报错速查覆盖 Observed exception（TORCHDYNAMO_VERBOSE=1）、ObservedAttributeError、Unsupported Skip inlining、GuardOnDataDependentSymInt；调试顺序 --enforce-eager → TORCHDYNAMO_VERBOSE=1 → TORCH_LOGS=+dynamo。
- id: compile-safe-dispatch
  kind: code
  section: 编译安全的两级路由与零回归回落
  scope:
    platforms: any
  evidence:
  - gemm-plugin
  - gemm-dispatch
  - gemm-readme
  - gemm-skill
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/myopt/plugin.py#L31-L139; vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/myopt/dispatch.json#L1-L17; vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/README.md#L34-L51; vllm_e2e/gemm/skills/gemm-writeback/SKILL.md#L69-L97
  note: F.linear patch 只按静态编译期量 (K,N,dtype) frozenset 决定是否路由到不透明 op；命中后由 op 内部运行期查 (K,N,dtype) 的 m_range 段，界外回落纯 torch.matmul(a,b.t()).to(float32) 等原生实现，因此 torch.compile 把 op 当黑盒、不按 M 重编。patched 检查 x.dtype==bf16、x.is_cuda、(K,N,dtype) 命中后 try 调用 torch.ops.ns.op(x.reshape(-1,K), weight.contiguous()).to(x.dtype)，加 bias 后 view 回原形状，任意异常记录后回落原 F.linear；register_fake 只返回 meta torch.empty(a.shape[0], b.shape[0], dtype=float32) 保持 M 符号。dispatch.json 在 register() 读取一次（enabled:false 跳过；改 JSON 需重启进程）；限制：patched 未检查 weight.dtype，单 .so 只绑定一个编译期 K，不同 (K,N) 必须分别建插件或命名空间隔离，否则静默算错。
- id: env-idempotent
  kind: code
  section: 环境开关、幂等注册与 ON/OFF 统计
  scope:
    platforms: any
  evidence:
  - gemm-plugin
  - template-config
  - ref-gotchas
  - gemm-smoke
  - gemm-pyproject
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/myopt/plugin.py#L31-L71,L132-L139; vllm_opt_skill/skills/vllm-custom-op-integration/template/my_vllm_opt/config.py#L15-L63; vllm_opt_skill/skills/vllm-custom-op-integration/references/plugin-dev-gotchas.md#L5-L17; vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/e2e_smoke.py#L21-L47; vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/pyproject.toml#L11-L18
  note: register() 用 _DONE 守卫保证幂等；gemm 示例的 MYOPT_ENABLE 与插件模板的 MY_VLLM_OPT_ENABLE 均以 1/true/yes/on 判定，未启用或缺 .so 时 early-return 保持原实现；MYOPT_STATS=1 统计 kernel/fallback 次数，进程退出用 print 到 stderr（不用 logging，避免退出时 handler 被拆）。_env_list 必须区分未设置 None 与显式空 []，否则空列表 falsy 会全量启用；e2e_smoke 在 import vllm 前设 VLLM_ENABLE_V1_MULTIPROCESSING=0 让插件日志/stats 留在主进程，并示例 torch.compile 开、cudagraph 关。
- id: test-bench
  kind: code
  section: 单测与微基准契约
  scope:
    platforms: any
  evidence:
  - template-conftest
  - template-bench
  - skill-kernel-reg
  - gemm-smoke
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/template/unit_test/conftest.py#L45-L139; vllm_opt_skill/skills/vllm-custom-op-integration/template/scripts/bench_template.py#L1-L154; vllm_opt_skill/skills/vllm-custom-op-integration/SKILL.md#L273-L286; vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/e2e_smoke.py#L1-L59; vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/README.md#L34-L51; vllm_e2e/gemm/skills/gemm-writeback/SKILL.md#L43-L60
  note: unit_test 用 ctypes 直载 .so，不依赖上层框架；load_lib 按 launcher 逐项设 argtypes；validate_correctness 默认 atol=0.1、rtol=0.02，返回 max_abs/max_rel；benchmark 默认 warmup=10、iters=100 并同步。micro-bench 输出契约要求 stdout 最后一行可解析为 <float> us/call；--profile 以 torch.profiler CUDA trace 的 kernel/gpu_memcpy dur 总和除以实际 profile 迭代数（模板取 max(iters//2,20)，warmup 取 max(warmup//3,5)）；示例 e2e_smoke 单次按当前 MYOPT_ENABLE 跑同一 prompt，ON/OFF 零回归对照需按 README/SKILL 手动分别以 MYOPT_ENABLE=1/0 运行两次比对生成文本，并保持 torch.compile 开、cudagraph_mode=NONE、enforce_eager=False。
- id: boundary
  kind: doc
  section: 边界与反例
  scope:
    platforms: any
  evidence:
  - ref-gotchas
  - skill-kernel-reg
  - gemm-skill
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/SKILL.md#L141-L152,L252-L286; vllm_opt_skill/skills/vllm-custom-op-integration/references/plugin-dev-gotchas.md#L77-L84; vllm_e2e/gemm/skills/gemm-writeback/SKILL.md#L69-L97
  note: '本卡只保留通用 PyTorch/Python 契约与一个编译安全分发示例；vllm_metax CustomOp.__new__ 拦截器、MACA cucc/C500 构建与 W8A8 挂点属 MetaX 适配 companion 卡，GEMM 写回全流程不在本卡展开。反例：在 forward_oot/patched function 中打印导致 Dynamo trace 崩；ctypes argtypes 未对齐导致 segfault；原地 op 漏写 mutates_args 导致副作用被优化掉；错误地按 M 在 Python patch 层路由导致 per-M 重编；未 import 扩展导致 AttributeError: torch._ops has no attribute ns；裸 pip install -e . 在容器外网受限时卡在 build isolation；所有条目为源码/文档级证据，无本卡实测。'
---
# PyTorch 自定义算子接入契约

本卡从 `vllm_opt_skill` 的 out-of-tree 插件模板与 `vllm_e2e/gemm` 的编译安全分发示例中抽出**与硬件无关**的 PyTorch/Python 工程契约。PyTorch `torch.library.custom_op`/`register_fake` 的 API 语义以上游固定来源卡 [PyTorch 自定义算子与 register_fake](../concepts/graph-compile/custom-op-fake.md) 为主，本卡侧重接入、构建、Dynamo、路由、测试与微基准规则。MetaX 专属的 vllm_metax 插件通道、MACA 构建与 W8A8 挂点见 [vLLM-MetaX 自定义算子接入 companion](../../vllm/guides/custom-op-integration.md)；GEMM 写回全流程不在本卡展开。

**结论与跳转**：通用接入先按 `custom_op`/`register_fake` + ctypes 对齐 + `TORCH_LIBRARY` 注册，路由与 Dynamo 兼容按本卡策略；需要 MetaX 专属 OOT 拦截器、MACA C500 构建或 W8A8 挂点时跳到 [vLLM-MetaX 自定义算子接入 companion](../../vllm/guides/custom-op-integration.md)，需要真实 GEMM 写回与 kCaseK 约束时跳到 [vLLM 最小独立 GEMM 插件写回](../../vllm/guides/out-of-tree-gemm-plugin-writeback.md)。

## torch.library.custom_op 与 register_fake 契约

`@torch.library.custom_op("namespace::op", mutates_args=...)` 将 Python 函数注册为不透明算子，通过 `torch.ops.namespace.op(...)` 调用；`@op.register_fake` 为 Dynamo/编译器提供无数据张量元数据（`SKILL.md:228-249`、`cuda_loader.py:60-99`）：

```python
_lib.launch_my_op.argtypes = [
    ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
]  # out, in, num_tokens, hidden_size, stream
_lib.launch_my_op.restype = None

@torch.library.custom_op("my_vllm_opt::my_op", mutates_args=())
def my_op(x: torch.Tensor) -> torch.Tensor:
    assert x.is_contiguous() and x.is_cuda
    out = torch.empty_like(x)
    _lib.launch_my_op(
        ctypes.c_void_p(out.data_ptr()), ctypes.c_void_p(x.data_ptr()),
        ctypes.c_int(x.shape[0]), ctypes.c_int(x.shape[-1]),
        ctypes.c_void_p(torch.cuda.current_stream().cuda_stream),
    )
    return out

@my_op.register_fake
def _my_op_fake(x: torch.Tensor) -> torch.Tensor:
    return torch.empty_like(x)
```

- **原地 op**：必须把所有被写张量列入 `mutates_args=("x","residual")`，否则 `torch.compile` 可能消掉副作用；原地 op 返回 `None`，对应 `register_fake` 也返回 `None`（`SKILL.md:244-246`）。
- **ctypes 签名**：`argtypes` 的顺序与 C 类型必须与 `.cu` 中 `extern "C"` launcher 逐一对齐，否则调用 segfault；stream 以 `void*` 传入，launcher 内转 `cudaStream_t`（`cuda_loader.py:62-75`、`SKILL.md:247-248`）。
- **热路径禁止打印**：`forward_oot`/patched function 内禁止 `print()`/`logger`，否则进入 `torch._dynamo` trace 可能导致编译失败；用 kernel `printf`、`register()` 期日志或 `atexit` 汇总。

## 构建与注册链路

两条原生扩展注册方式：

1. **TORCH_LIBRARY 路线**：`TORCH_LIBRARY(my_ops, m) { m.def("your_kernel(Tensor x) -> Tensor"); }` 配合 `TORCH_LIBRARY_IMPL(my_ops, CUDA, m) { m.impl("your_kernel", &your_kernel_cuda); }`；必须加 `PYBIND11_MODULE(TORCH_EXTENSION_NAME, m)`，否则 `.so` 无法作为 Python 模块 import（`cuda-op-template.md:1-29`）。原地 op schema 用 `Tensor!` 标记，例如 `"fused_inplace(Tensor! x, Tensor w, float eps) -> ()"`；launcher 签名必须与 schema 匹配（`dynamo-patch-compatibility.md:72-87`）。
2. **CUDAExtension 路线**：`setup.py` 用 `CUDAExtension(name=..., sources=[...], extra_compile_args={"cxx": [...], "nvcc": [...]}, include_dirs=[...])` 与 `BuildExtension`；构建/安装命令是 `python setup.py build_ext --inplace` 与 `pip install -e . --no-build-isolation --no-deps`（`cuda-op-template.md:74-101`）。

**注册时机**：`TORCH_LIBRARY` 宏在 `.so` 被 import 时执行；若扩展模块从未 import，`torch.ops.<ns>` 命名空间不存在，调用时报 `AttributeError: 'torch._ops' object has no attribute ...`。因此在插件 `register()` 中显式 `import` 扩展（`plugin-dev-gotchas.md:19-30`）。容器内 `pip install -e .` 若因宿主挂载仓库的 Git dubious ownership 导致 setuptools metadata 失败，来源建议仅对宿主仓库根设置 `git config --global --add safe.directory <repo-root>`（会写入全局 git 配置，应限定到该仓库根）；`--no-build-isolation --no-deps` 可避免临时 build 环境联网/卡住（`plugin-dev-gotchas.md:77-84`、`gemm-writeback SKILL.md:51-56`）。

## Dynamo 兼容策略与报错速查

在 `torch.compile` 上下文中，Python patch 与替换 `forward` 的类都会被 Dynamo 追踪（`dynamo-patch-compatibility.md:1-9`）：

- **策略 A：透明追踪（首选）**。条件是实现只调用 `TORCH_LIBRARY` 注册的 `torch.ops.*` 与纯 PyTorch 运算、无复杂实例属性链访问；要求所有 kernel 通过 `TORCH_LIBRARY` + `TORCH_LIBRARY_IMPL` 注册、扩展模块在 `register()` 中 import、launcher 签名与 schema 匹配（`dynamo-patch-compatibility.md:13-29`）。
- **策略 B：`@torch.compiler.disable()` 黑盒（备选）**。适合内部逻辑复杂、多层属性链或含 Dynamo 不支持的 Python 控制流；代价是被包裹的整段（如 MLP）不被 Inductor 优化，但内部 GEMM 若已是 custom op 或各自被 compile，代价可能较小；注意从 compiled 代码调用 disable 函数可能报 `Skip inlining`，且 vLLM `TorchCompileWithNoGuardsWrapper` 行为与标准 `torch.compile` 可能不同，需实测（`dynamo-patch-compatibility.md:31-52`）。

| 报错 | 常见原因 | 修复方向 |
|---|---|---|
| `Observed exception` + 空 debug context | eager 执行时有真实 Python 异常 | `TORCHDYNAMO_VERBOSE=1` 看真实错误 |
| `ObservedAttributeError` | 访问不存在的实例属性 | 检查 `self.xxx` 是否在 `__init__` 定义 |
| `Unsupported: Skip inlining` | 从 compiled 代码调用 `@torch.compiler.disable()` 函数 | 把 disable 提到更上层，或改 custom op |
| `GuardOnDataDependentSymInt` | 数据依赖 shape 作为维度 | 避免 `tensor[0:dynamic_size]`，用静态 shape |

调试流程：先 `--enforce-eager` 验证代码能跑，再 `TORCHDYNAMO_VERBOSE=1` 看真实错误，必要时 `TORCH_LOGS="+dynamo"` 看极详细 trace，仍无法解决再考虑策略 B（`dynamo-patch-compatibility.md:54-70`、`plugin-dev-gotchas.md:98-109`）。

## 编译安全的两级路由与零回归回落

一个通用的编译安全分发模式是“**静态编译期门 + op 内运行期门**”，来自最小独立插件示例（`plugin.py:31-139`、`README.md:44-51`）：

- **静态门**：`register()` 读取 `dispatch.json` 的 `entries`，跳过 `enabled:false`，得到 `{(K,N,dtype): [(m_lo,m_hi), ...]}`，再取 `frozenset(keys)`；Python 层 monkey-patch 只检查 `x.dtype == torch.bfloat16 and x.is_cuda and (K, N, dtype) in keys`。这些量在编译期固定，Dynamo 不需要进入 op 内部，也不会按 M 重编。
- **运行期门**：不透明 op 内部（如 `@torch.library.custom_op("myopt::gemm", mutates_args=())`）按 `(K,N,dtype)` 查表，实际 M 落 `m_range` 内才调用 ctypes launcher；界外 `return torch.matmul(a, b.t()).to(torch.float32)` 之类纯 PyTorch 实现。
- **op 与 fake**：`register_fake` 只返回 `torch.empty(a.shape[0], b.shape[0], dtype=torch.float32, device=a.device)`，保持 M 符号不具体化（`plugin.py:106-109`）。
- **F.linear 零回归 patch**：保存 `orig = F.linear`；patched 检查静态门命中后在 `try` 内执行 `torch.ops.myopt.gemm(x.reshape(-1, K), weight.contiguous()).to(x.dtype)`，有 bias 则相加，再 `view(*x.shape[:-1], N)`；任意异常记录日志后回落 `orig(x, weight, bias)`，非命中输入直接调用 `orig`（`plugin.py:111-128`）。
- **dispatch.json 契约**：示例字段含 `K`、`N`、`m_range`、`dtype`、`enabled`、`kernel`（仅注解）、`op`、`rival_kernel`、`layer`、`note`；`register()` 只读一次，改 JSON 需重启进程，`enabled:false` 可临时停用（`dispatch.json:1-17`、`gemm-writeback SKILL.md:69-86`）。
- **已知限制**：patched 只检查 `x.dtype`/`x.is_cuda`，未检查 `weight.dtype`；单个 `.so` 只导出一个 `launch_*`，多个 `dispatch.json` entry 若 K 不同会被送进按错误 K 编译的核而静默算错，多 shape 需各自独立插件或命名空间隔离；`register_fake` 不校验值域（`plugin_template README.md:44-51`、`gemm-writeback SKILL.md:88`）。

## 环境开关、幂等注册与 ON/OFF 统计

- `register()` 用模块级 `_DONE` 标志防止重复执行；gemm 示例的 `MYOPT_ENABLE` 与插件模板的 `MY_VLLM_OPT_ENABLE` 都使用 `1/true/yes/on` 判定；未启用或找不到 `.so` 时打日志并 early-return，保持原生实现（`plugin.py:41-71`、`config.py:15-53`）。
- 环境列表解析必须区分“未设置”（`None`）与“设为空”（`[]`）；用 `if cfg.features` 会把 `[]` 当 falsy 而应用全部 patch，正确写法是 `is not None`（`plugin-dev-gotchas.md:5-17`）。
- 可选自证：`MYOPT_STATS=1` 统计 kernel/fallback 调用次数，在 `atexit` 时用 `print(..., file=sys.stderr, flush=True)` 输出（解释器退出时 logging handler 可能已拆）；`e2e_smoke.py` 在 `import vllm` 前设置 `VLLM_ENABLE_V1_MULTIPROCESSING=0` 让插件日志/stats 留在主进程，并示例 `torch.compile` 开、`compilation_config={"cudagraph_mode": "NONE"}`、`enforce_eager=False`（`plugin.py:132-139`、`e2e_smoke.py:21-47`）。
- 通过 `vllm.general_plugins` entry point 暴露 `myopt.plugin:register` 时，pyproject 需声明 package-data 包含 `*.so` 与 `*.json`（`pyproject.toml:11-18`）。

## 单测与微基准契约

- **unit_test 直载 .so**：不依赖 vLLM 等上层框架，用 `ctypes.CDLL` 直接加载；`load_lib()` 为每个 op 登记 `argtypes`/`restype`；`validate_correctness(actual, expected, label, atol=0.1, rtol=0.02)` 同时检查 max_abs 与 max_rel 并返回两者；`benchmark(fn, warmup=10, iters=100)` 用 `time.perf_counter` 计时并先同步；`C500Stream` 之类的上下文管理器在退出时同步当前 stream（`conftest.py:45-139`）。
- **micro-bench 输出契约**：stdout 最后一行必须能被解析为 `<float> us/call ...`，供自动迭代脚本提取；`--profile` 用 `torch.profiler.profile(activities=[ProfilerActivity.CUDA])` 导出 Chrome trace，对 `cat` 为 `kernel`/`gpu_memcpy` 且 `dur>0` 的事件累加后除以实际 profile 迭代数（模板取 `max(iters//2, 20)`，warmup 取 `max(warmup//3, 5)`；`bench_template.py:1-154`）。
- **端到端 ON/OFF**：`e2e_smoke.py` 单次只按当前 `MYOPT_ENABLE` 运行一个模式，ON/OFF 零回归对照需按 README/SKILL 手动分别以 `MYOPT_ENABLE=1` 与 `0` 运行两次并比对同一 prompt 的生成文本；开启时利用 stats 确认 `kernel>0` 证明路由生效，关闭时作为纯基线；开启插件也可能因 M 界外走 fallback，需用 stats 区分（`e2e_smoke.py:1-59`、`README.md:34-51`）。

## 边界与反例

- **范围分离**：本卡不包含 vllm_metax `CustomOp.__new__` 拦截器、`op_registry_oot` 漂移、MACA cucc/C500 编译参数与 W8A8 挂点，这些属于 [vLLM-MetaX 自定义算子接入 companion](../../vllm/guides/custom-op-integration.md)；GEMM 四步写回全流程与 shape 选择见 [vLLM 最小独立 GEMM 插件写回](../../vllm/guides/out-of-tree-gemm-plugin-writeback.md)；当你从通用 custom-op 契约转到实际写回接入、dispatch.json 或 kCaseK 陷阱时跳转该卡，本卡只保留平台无关的 custom-op/路由/测试模式。
- **常见失败**：`forward_oot`/patched function 中打印导致 Dynamo trace 崩；ctypes `argtypes` 与 C launcher 不一致导致 segfault；原地 op 未写 `mutates_args` 导致副作用被编译优化掉；在 Python patch 层按 M 粒度路由导致 per-M 重编；忘记 import 扩展导致 `torch.ops` 命名空间缺失；容器内裸 `pip install -e .` 卡在 build isolation 或 git ownership；`MY_VLLM_OPT_PATCHES=""` 被 falsy 判断误当成全量启用。
- **证据边界**：以上均为源码/文档级整理，本卡未编译、未加载 `.so`、未跑 GPU/CPU 测试或性能测量；Dynamo/vLLM 行为随 PyTorch 与 vLLM 版本变化，需在目标环境复核。来源为本地源仓；未复制源码原文或大表。

## 相关卡

- [PyTorch 自定义算子与 register_fake](../concepts/graph-compile/custom-op-fake.md)
- [torch.compile](../concepts/graph-compile/torch-compile.md)
- [vLLM-MetaX 自定义算子接入 companion](../../vllm/guides/custom-op-integration.md)
- [上游 vLLM 的 torch.compile 集成](../../vllm/guides/torch-compile.md)
- [SGLang v0522 编译入口与分段后端](../../sglang/guides/torch-compile.md)
