---
type: Guide
title: 算子单测的容差与数据域/累加长度耦合：绝对门假失败、rtol 忽略与输入初始化设计
description: 平台无关的测试数值设计指南：绝对容差门（如 1e-2）必须与输入幅值、累加长度 K 和输出 dtype 一起选择——来源注释明示 BF16 GEMM 在 K=1536~8960 时用 [-10,10] 输入会使 C~1e3、bf16 舍入误差越过 1e-2 绝对门造成假 precision=False，因此改用 [-1,1]；只检查 atol 会忽略 rtol；应报告 max_diff/error_rate/max_error_diff；输入初始化需覆盖正负/幅值/尾部并避免依赖测试常量；多输出需全部通过；tolerance 不能放宽到掩盖系统性错误；来源的 fp32 0.1/half 0.0001 硬阈值只是项目约定不是推荐值。
tags:
- task.testing
- task.validation
- topic.precision
- topic.operators
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: a4k-tol-vllm-domain
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/src/tmp_test.cu#L38-L48
- key: a4k-tol-vllm-compare
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/src/tmp_test.cu#L294-L349
- key: a4k-tol-ut-spec
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/SKILL.md#L97-L99
- key: a4k-tol-ut-check-custom
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/SKILL.md#L554-L568
- key: a4k-tol-ut-init
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/SKILL.md#L674-L689
- key: a4k-tol-common-check
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/examples/19_ReLU_run/inc/common.h#L99-L169
- key: a4k-tol-gemm-input-init
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/src/tmp_test.cu#L61-L64
- key: a4k-tol-gemm-threshold
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/src/tmp_test.cu#L139-L148
- key: a4k-tol-precision-rules
  role: reference
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/issues/precision_error.md#L22-L37
- key: a4k-tol-layernorm
  role: reference
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/operator_families/layernorm.md#L59-L64
aliases:
- kernel-test-tolerance-and-data-domain
- 容差与数据域
- K 累加长度误差
- atol rtol
- 测试输入初始化
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: absolute-gate-data-domain-coupling
  kind: code
  section: 绝对容差门与输入幅值/累加长度耦合
  scope:
    platforms: any
  evidence:
  - a4k-tol-vllm-domain
  - a4k-tol-vllm-compare
  - a4k-tol-gemm-input-init
  - a4k-tol-gemm-threshold
  note: vLLM 模板 tmp_test.cu 注释：BF16 数据生成用 [-1.0,1.0]（而非模板原生 [-10,10]）；原因写明生产 shape K 大（1536~8960），C 的量级随 K 增长，[-10,10] 会让 C~1e3，bf16 舍入使 max_diff 越过 1e-2 绝对门 → 假 precision=False。该模板使用 std::mt19937 seed=100、uniform_real_distribution(-1,1) 固定可复现输入。比较段：kThreshold=1e-2；逐元素 diff=abs(C_blas-C_wmma)；NaN/Inf 置 max_diff=1000、error_count++、打印并 break；diff>kThreshold 计 error_count、更新 max_error_diff、打印前 20 个 mismatch；打印 max_diff (all N elems)、errors_above_threshold、error_rate、max_error_diff；result_is_right=(max_diff<kThreshold)。time_rate（源码注释称 speedup）仅当 wmma_time>0 且 cublas_time>0 才按 cublas_time/wmma_time 计算，否则 0（避免除零）。gemm testgen 模板用 sin(i*0.001)/sin(i*0.002+1.0)（幅值 ±1），max_diff<1e-2 门，NaN/Inf=1000。注意该理由来自代码注释/静态分析，未在目标环境复测；bf16 舍入误差随 K 增长属数值分析推断，不是实测结论；不应把 1e-2 或 [-1,1] 当所有算子推荐值。
- id: atol-only-rtol-ignored-hardcoded
  kind: code
  section: atol-only、rtol 忽略与硬编码阈值
  scope:
    platforms: any
  evidence:
  - a4k-tol-ut-spec
  - a4k-tol-ut-check-custom
  - a4k-tol-ut-init
  - a4k-tol-common-check
  note: ut-builder YAML tolerance 默认 atol=0.1、rtol=0.0001，但 schema 注释明确 rtol 是保留字段、checkresult 以 atol 为主；模式 B 示例又给 rtol=0.001（与默认不一致）。生成代码 check_result_custom 只接受/使用 atol：逐元素 abs(float(test)-float(ref))>atol 计数，前 10 条打印 mismatch，全过 true。common.h 的 checkresult<T> 按 sizeof(T) 硬编码且无 atol/rtol 参数：sizeof==4(float) >0.1；sizeof==1 >0.0000001；其余 2B(half) >0.0001；int32 特化 >0 即错。输入初始化启发式：数据 `(T)((i*7)%127)`；名含 gamma/weight/scale 用 `1+0.01*((i*7)%127)`；名含 beta/bias 用 `0.01*((i*7)%127)`；多输出判定 `is_right = y_ok && mean_ok && rstd_ok`（全部 AND）。这些启发式只按名字匹配，未覆盖负值/极大极小/NaN/零/尾部专门分布，需按算子语义显式配置；0.1/0.0001/1e-2 均是来源项目约定，不是推荐阈值。
- id: tolerance-principles-and-boundaries
  kind: doc
  section: 容差设置原则、反例与边界
  scope:
    platforms: any
  evidence:
  - a4k-tol-precision-rules
  - a4k-tol-layernorm
  - a4k-tol-vllm-domain
  note: precision_error 规则：fp16/bf16 reduction 默认 fp32 accumulation；softmax 使用 max-subtraction；LayerNorm mean/variance 使用 fp32 intermediate；根据 dtype 设合理 tolerance，但不要放宽到掩盖真实 bug；先修数值稳定性再调 tolerance；验证测试 fp32 与 fp16/bf16（如适用）、large-magnitude 与 small-magnitude inputs，并报告 max absolute error 与 max relative error。layernorm 补充：fp16 tolerance 可适度放宽，但不要用 tolerance 掩盖系统性错误。本卡讨论的是绝对/相对容差、数据域与累加误差耦合，不绑定 C500 数值或工具链；来源阈值仅作案例，不是 METAX 硬件事实。反例：只查 atol 不检查 rtol，导致大值相对误差漏检；用固定绝对门测大 K/big-magnitude GEMM 造成假失败；用宽 tolerance 让系统性错误通过；只测正数/小值输入或只依赖模板常量初始化，遗漏负数/大值/NaN/尾部；多输出只检查第一个；报告只给最大值不给 error_rate/max_error_diff 与 NaN/Inf 处理。
---
**直接结论**：绝对容差门必须与输入幅值、累加长度 K 和输出 dtype 一起设计；`rtol` 在 ut-builder 生成检查中被忽略，`1e-2`、`[-1,1]`、`0.1`、`0.0001` 都是来源模板取值而非通用推荐阈值。需要按算子补齐输入分布与精度流程时跳转 [precision-guard](precision-guard.md)；需要判断整轮基准/验收是否有效时跳转 [kernel-iteration-acceptance-gates](kernel-iteration-acceptance-gates.md)；查模板 ratio/时间单位差异时跳转 [maca-standalone-ut-harness](maca-standalone-ut-harness.md)。

## 绝对容差门与输入幅值/累加长度耦合

本卡是平台无关的测试数值设计指南，案例来自所引来源材料的两份测试模板与精度文档；**不含复现实测**，阈值仅作案例分析。

### 代码注释中的直接案例

`vllm_e2e/.../template/src/tmp_test.cu` 的 BF16 数据初始化注释（L38-L48）：

- 生成范围用 **`[-1.0, 1.0]`**，而不是模板原生的 `[-10, 10]`。
- 注释理由：生产 shape 的 `K` 大（`1536~8960`），`C` 的量级随 `K` 增长；使用 `[-10,10]` 会让 `C ~ 1e3`，bf16 舍入使 `max_diff` 越过 `1e-2` 绝对门 → 出现假的 `precision=False`。
- 初始化实现：`constexpr int seed = 100; std::mt19937 rng(seed); std::uniform_real_distribution<float> dist(-1.0f, 1.0f);` 后转 `__float2bfloat16`。

`gemm_builtin_testgen` 模板则用确定性函数初始化：`A[i] = __float2bfloat16(std::sin(i * 0.001f))`、`B[i] = __float2bfloat16(std::sin(i * 0.002f + 1.0f))`，幅值约 ±1；精度门也是 `max_diff < 1e-2`，NaN/Inf 置 `max_diff = 1000`。

> 上述“K 增大→C 量级增大→bf16 舍入超过绝对门”的原因来自代码注释与静态分析，未做数值复现；它属于数值分析推断，不能写成某硬件实测结论。`1e-2` 与 `[-1,1]` 是模板选择，不是所有算子/输入的推荐值。

### vLLM 模板比较与报告字段

`tmp_test.cu` 比较段（L294-L349）：

- `constexpr double kThreshold = 1e-2;`
- 逐元素 `diff = std::abs((double)h_C_blas[i] - (double)h_C_wmma[i])`，维护 `max_diff`。
- `std::isinf(diff) || std::isnan(diff)`：`max_diff = 1000; ++error_count;` 打印 `[ERROR] idx=... diff=inf/nan` 并 `break`。
- `diff > kThreshold`：更新 `max_error_diff`，前 20 个打印 `[MISMATCH]`，`error_count++`；超过 20 个打印 suppressed 计数。
- 打印 `max_diff (all N elems)`, `errors_above_<threshold>`, `error_rate: %.4f%%`, `max_error_diff (above threshold)`。
- `result.result_is_right = (max_diff < kThreshold);`
- `time_rate = cublas_time / wmma_time`（源码输出标签为 `<speedup>`）仅当两个时间 `> 0` 才计算，否则 `0`，避免除零；注释说明 `>1` 表示 kernel 比 mcBLAS 快（与 `runtime_ratio` 口径不同，见 [maca-standalone-ut-harness](maca-standalone-ut-harness.md)）。

## atol-only、rtol 忽略与硬编码阈值

### ut-builder 规格与生成代码

- YAML 默认 `tolerance: {atol: 0.1, rtol: 0.0001}`；schema 注释明确：`rtol` 为**保留字段**，`checkresult` 以 `atol` 为主。模式 B 示例另写 `rtol: 0.001`（与默认不一致）。
- 生成代码：

```cpp
template<typename T>
bool check_result_custom(T* ref, T* test, int num_elements, float atol, const char* name) {
    int diff_nums = 0;
    for (int i = 0; i < num_elements; i++) {
        if (fabsf((float)test[i] - (float)ref[i]) > atol) {
            diff_nums++;
            if (diff_nums < 10)
                printf("[%s] Mismatch at %d: ref=%.6f, test=%.6f\n", ...);
        }
    }
    if (diff_nums > 0) { printf("[%s] result is not right, %d mismatches\n", name, diff_nums); return false; }
    printf("[%s] result is right\n", name);
    return true;
}
```

即：只使用 `atol`，没有相对误差项；`rtol` 在生成检查中被忽略。

### common.h 的硬编码阈值

`19_ReLU_run/inc/common.h` 的 `checkresult<T>`：

| `sizeof(T)` | 比较方式 | 阈值 |
|---|---|---|
| 4（float） | `abs((float)dst - (float)origin)` | `> 0.1` |
| 1（int8/uint8 等） | `abs((int)dst - (int)origin)` | `> 0.0000001` |
| 其余 2（half） | `abs((float)dst - (float)origin)` | `> 0.0001` |
| `int32_t` 特化 | `abs(dst - origin)` | `> 0`（完全相等） |

它没有 `atol`/`rtol` 参数，因此会忽略 spec 里的 tolerance；fp32 的 0.1 阈值很宽，不是推荐默认值。前 10/16 个 mismatch 会打印，全过时输出 `result is right`。

### 输入初始化与多输出

ut-builder 生成协议的初始化规则：

- 数据张量：`{input}_cpu[i] = (T)((i * 7) % 127);`（值域约 0..126 的确定性序列，未覆盖负数/极大极小/NaN/Inf）。
- 名字含 `gamma`/`weight`/`scale`：`(T)(1.0f + 0.01f * ((i * 7) % 127));`
- 名字含 `beta`/`bias`：`(T)(0.01f * ((i * 7) % 127));`
- 多输出：`is_right = y_ok && mean_ok && rstd_ok;`（全部输出都必须通过）。

这只是按参数名启发式的夹具初始化；对于一般算子，应按语义显式配置分布：正负混合、幅值与累加长度匹配、边界/尾部、NaN/Inf、重复值 tie-break 等（见 [precision-guard](precision-guard.md)）。另外也要注意这些初始化值与累加长度、dtype 的耦合：大输入幅值 + 长 K 会让 bf16 误差变大，小输入幅值则可能掩盖溢出/饱和问题。

## 容差设置原则、反例与边界

来源精度规则（precision_error / layernorm）：

- fp16/bf16 reduction 默认使用 fp32 accumulation。
- softmax 使用 max-subtraction 提升稳定性。
- LayerNorm mean/variance 使用 fp32 intermediate values。
- 根据 dtype 设置合理 tolerance，但**不要放宽到掩盖真实 bug**；过宽 tolerance 会隐藏错误；先修数值稳定性，再调整 tolerance。
- 验证测试 fp32 与 fp16/bf16（如适用）、large-magnitude 与 small-magnitude inputs；报告 max absolute error 与 max relative error。
- LayerNorm 来源：fp16 tolerance 可适度放宽，但不要用 tolerance 掩盖系统性错误。

### 反例与停止条件

- **反例：只用 atol 不看 rtol**：大数值输出上的相对误差会被固定绝对门放过；`rtol` 在 ut-builder 模板里甚至不会生效，需要显式改为组合阈值或按 dtype/输出量级设计。
- **反例：用固定 1e-2 绝对门测大 K / 大幅值 GEMM**：来源注释已给出 `C~1e3` 时 bf16 舍入越过 `1e-2` 造成假失败的案例；应根据输入幅值和累加长度选择数据域或阈值，并记录理由。
- **反例：为通过测试而放宽 tolerance**：会掩盖系统性错误；先修数值稳定性/索引/边界。
- **反例：只测模板启发式输入**：`(i*7)%127` 全为非负且有限，无法覆盖负数、极大/极小、NaN/Inf、重复值 tie-break、非对齐尾部；需按算子语义补分布与边界。
- **反例：多输出只检查第一个**：生成规则要求所有输出 AND；漏检会让部分输出错误静默通过。
- **反例：报告只给最大值**：来源模板同时打印 `error_rate`、`errors_above_threshold` 与 `max_error_diff`，只看 `max_diff` 很难区分单点离群与系统性错误。
- **适用边界**：本卡阈值/案例来自所引来源材料模板与文档，**不是 METAX 硬件事实或通用推荐阈值**；未做复测；在目标实现中应把容差、输入分布、累加长度、dtype 与种子写入测试 spec，并保留失败/反例记录。相关卡：[precision-guard](precision-guard.md)、[kernel-iteration-acceptance-gates](kernel-iteration-acceptance-gates.md)、[silent-wrong-answer](../runbooks/silent-wrong-answer.md)、[build-reproducibility](../runbooks/build-reproducibility.md)、[numerical-quality](../../../inference/shared/concepts/quantization/numerical-quality.md)。
- **来源**：本卡通过 `sources/evidence/agent4kernel-kernel/manifest.tsv` 记录相对路径/SHA256/行数，不复制源仓大表或源码。
