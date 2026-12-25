---
type: Guide
title: vLLM 最小独立 GEMM 插件写回（MACA C500）：entry point、custom_op 路由、dispatch.json 与 kCaseK 陷阱
description: 把自研 MACA C500 C++ GEMM 核写回 vLLM 的自包含最小插件：vllm.general_plugins 入口、MYOPT_ENABLE 开关、ctypes launcher、torch.library.custom_op + register_fake、F.linear 静态 (K,N,dtype) 路由与运行期 m_range 回落、dispatch.json、cucc 构建、kCaseK 单 K 静默算错、fp32 输出多一次转换、安装/e2e smoke 与 ON/OFF 对比；含通用模式说明与反例。
tags:
- task.integration
- task.implementation
- task.validation
- topic.runtime
- topic.compilation
- topic.performance
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: gemm-readme
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/README.md#L5-L102
  role: reference
- key: writeback-skill
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/SKILL.md#L12-L97
  role: reference
- key: step04-writeback
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/step04_writeback.py#L46-L155
  role: implementation
- key: plugin-py
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/myopt/plugin.py#L31-L139
  role: implementation
- key: dispatch-json
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/myopt/dispatch.json#L1-L17
  role: constraint
- key: fused-ops-cu
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/csrc/fused_ops.cu#L1-L32
  role: implementation
- key: csrc-makefile
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/csrc/Makefile#L1-L33
  role: constraint
- key: pyproject
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/pyproject.toml#L1-L18
  role: constraint
- key: e2e-smoke
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/e2e_smoke.py#L1-L59
  role: implementation
- key: plugin-template-readme
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/README.md#L1-L51
  role: reference
- key: writeback-run-two-csv
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/run_two_csv.sh#L1-L116
  role: implementation
- key: bench-loop-skill
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-bench-loop/SKILL.md#L12-L21
  role: reference
- key: example-meta
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/references/example_gate_up_proj_10_decode/.meta#L1-L11
  role: example
- key: example-variant
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/references/example_gate_up_proj_10_decode/.variant#L1-L7
  role: example
- key: example-tmp-use-head
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/references/example_gate_up_proj_10_decode/inc/tmp_use.cuh#L2-L108
  role: example
- key: example-tmp-use-tail
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/references/example_gate_up_proj_10_decode/inc/tmp_use.cuh#L536-L560
  role: example
aliases:
- vllm-out-of-tree-gemm-plugin
- out-of-tree-gemm-plugin-writeback
- vLLM 最小独立 GEMM 插件写回（通用）
- myopt plugin dispatch.json
- F.linear patch custom_op myopt::gemm
- MYOPT_ENABLE MYOPT_STATS
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: entrypoint-and-enable
  kind: code
  section: 入口、开关与幂等加载
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - pyproject
  - plugin-py
  - writeback-skill
  - plugin-template-readme
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/myopt/plugin.py#L31-L79
  note: myopt.plugin:register 是幂等入口；MYOPT_ENABLE 小写属 {1,true,yes,on} 才启用，MYOPT_STATS 启用退出统计，缺 .so 时 warning 并早返回；register() 只读一次 dispatch.json，改表需重启进程。
- id: custom-op-route-and-whitelist
  kind: code
  section: custom_op、register_fake 与 F.linear 路由
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - plugin-py
  - writeback-skill
  - dispatch-json
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/myopt/plugin.py#L81-L139
  note: 'dispatch.json 的 entries 转为 {(K,N,dtype): [(m_lo,m_hi)]} 静态表；custom_op 运行期查 m_range 并回落 torch.matmul(...).to(float32)，register_fake 保持 M 符号，patched F.linear 仅按 bf16 与静态 keys 路由。'
- id: launcher-and-build
  kind: code
  section: launcher 契约与 cucc 构建
  scope:
    platforms:
    - c500
  evidence:
  - fused-ops-cu
  - csrc-makefile
  - writeback-skill
  - gemm-readme
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/csrc/fused_ops.cu#L12-L32
  note: fused_ops.cu 导出 extern "C" launch_gemm(A,B,C,M,N,K,stream)，以 block(256)、128x128 grid 调 13 参 wmma_launch；Makefile 用 cucc/CUFLAGS 构建 myopt/libfused_ops.so，具体变量与 flags 见正文。
- id: step04-scaffold-and-kcase
  kind: code
  section: step04 生成、dispatch.json 与 kCaseK 约束
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - step04-writeback
  - dispatch-json
  - writeback-skill
  - bench-loop-skill
  - gemm-readme
  - example-meta
  - example-variant
  - example-tmp-use-head
  - example-tmp-use-tail
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/step04_writeback.py#L69-L155
  note: step04_writeback.py 读取 .meta 的 K/N/layer/rival_kernel，复制模板并替换 dispatch.json/fused_ops.cu 占位符；dispatch.json 只给静态键与 M 区间，而 .so 仅含一个按 kCaseK 编译的核，多 K 会静默算错。
- id: install-smoke-and-ab
  kind: doc
  section: 安装、end-to-end 自测与 ON/OFF 对比
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - writeback-skill
  - plugin-template-readme
  - e2e-smoke
  - writeback-run-two-csv
  - gemm-readme
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/e2e_smoke.py#L21-L59
  note: 安装用 pip install -e . --no-build-isolation 注册 entry point，并用 e2e_smoke.py 在 MYOPT_ENABLE=0/1 下观察路由文本与 kernel/fallback 计数；最终提速必须用 run_two_csv.sh 同负载同卡 OFF/ON 对拍，step4 不保证性能。
- id: generic-pattern-and-boundary
  kind: doc
  section: 通用模式与证据边界
  scope:
    platforms:
    - c500
  evidence:
  - gemm-readme
  - writeback-skill
  - plugin-py
  - example-meta
  locator: vllm_e2e/gemm/README.md#L17-L42
  note: 可复用骨架为 vllm.general_plugins 入口 + 不透明 custom_op/register_fake + F.linear 静态 (K,N,dtype) 白名单 + op 内 M 区间回落 + 配置开关；所有证据仅来自 MACA C500 插件模板，未在其他平台或 vLLM 版本验证，零回归是 fallback 设计目标而非实测。
---
# vLLM 最小独立 GEMM 插件写回（MACA C500）

## 核心结论

- 最小插件由四件事组成：`myopt.plugin:register` 入口、`myopt::gemm` 不透明 custom_op/register_fake、`F.linear` 静态 `(K,N,dtype)` 白名单、以及 op 内 `m_range` 回落；`MYOPT_ENABLE` 是总开关，缺 `.so` 或运行期越界时回落原生 `F.linear`。
- `dispatch.json` 可列多条 entry，但 `.so` 只包含一个按 `kCaseK` 编译的核：跨 K 复用会静默算错，必须为每个 shape 单独生成插件并重新编译；最终提速只能用同负载 OFF/ON 对拍，step4 不保证性能。
- 若需要核对 harness 标签/时间单位/方向，跳转 [gemm-kernel-harness-contract](../../../kernel/shared/guides/gemm-kernel-harness-contract.md)；若需要回到完整 profile→step2→step4 流程，跳转 [vllm-gemm-optimization-loop](../../../kernel/shared/guides/vllm-gemm-optimization-loop.md)。

## 通用模式与证据边界

本卡把自研 MACA C500 GEMM 核写回 vLLM 的最小插件模板从入口到自测整理成一张可执行指南。可复用骨架是四件事：

1. `pyproject.toml` 的 `vllm.general_plugins` entry point 调 `myopt.plugin:register`；
2. `torch.library.custom_op` + `register_fake` 把 M 维留成符号、把按 M 选核/回落放在 op 内部运行期；
3. `F.linear` 只按静态 `(K, N, dtype)` 白名单决定是否路由，界外/非 bf16/未列 (K,N) 回落原生 `F.linear`；
4. `dispatch.json` 是路由白名单单一事实源，`MYOPT_ENABLE` 是总开关，`MYOPT_STATS` 只用于证明路由命中。

**边界**：所有证据来自 `metax_agent4kernel_all-master` 的 MACA C500 插件模板/示例，未在其它平台、其它 vLLM 版本或上游 vLLM 验证；未执行编译、安装、smoke 或 ON/OFF；“零回归”是 fallback 设计目标，不是本卡实测性能结论；示例 `.meta` 中的 `mcblas_us=52.63` 没有配套日志，只能当字段格式示例。

## 入口、开关与幂等加载

- `pyproject.toml:11-18`：`[project.entry-points."vllm.general_plugins"]` 下 `myopt = "myopt.plugin:register"`；`[tool.setuptools.package-data] myopt = ["*.so", "*.json"]`。
- `plugin.py:41-71`：
  - `_DONE = False` 是 `register()` 的幂等守卫（`vllm` 可能多次触发）。
  - `_enabled()` 仅当 `MYOPT_ENABLE` 小写后 ∈ `{1, true, yes, on}` 为真；否则 `log.info("myopt: disabled ...")` 并直接返回（保持原生 `F.linear`）。
  - 若 `myopt/libfused_ops.so` 不存在，`log.warning` 提示先 `make -f csrc/Makefile` 并返回，不抛异常。
  - `register()` 调用 `_load_table()` 读一次 `dispatch.json`；**改 `dispatch.json` 后必须重启进程**才会重读（`SKILL.md:71`）。
  - `MYOPT_STATS` 小写后 ∈ `{1, true, yes, on}` 时启用统计；用 `atexit` 注册 `_dump` 把 kernel/fallback 次数打印到 stderr（注释说明用 `print` 而非 `logging`，避免解释器退出时 handler 已拆导致消息丢失）。

**反例**：设置 `MYOPT_ENABLE=0` 或未编译 `.so` 不应报错，而是静默保持原生路径；若你的部署依赖“插件存在就自动生效”，会得到无提示的 fallback。

## custom_op、register_fake 与 F.linear 路由

### 白名单与 launcher 绑定（`plugin.py:73-104`）

- `ctypes.CDLL(_SO)` 取 `launch_gemm`，`argtypes = [ctypes.c_void_p]*3 + [ctypes.c_int]*3 + [ctypes.c_void_p]`，顺序 `(A, B, C, M, N, K, stream)`，与 `fused_ops.cu` 的 `extern "C"` 对齐。
- `_load_table()`（`:48-58`）把 `dispatch.json` 的 `entries` 转为 `{(K, N, dtype): [(lo, hi), ...]}`，跳过 `enabled=false` 的条目；`keys = frozenset(table.keys())` 在 `register()` 时固定，即 `F.linear` 只查静态 `(K, N, "bfloat16")`。
- `@torch.library.custom_op("myopt::gemm", mutates_args=())`（`:82-104`）：
  - `a = a.contiguous(); b = b.contiguous()`；`M, K = a.shape[0], a.shape[1]`，`N = b.shape[0]`（约定 `out[M,N] fp32 = a[M,K] bf16 @ b[N,K]^T bf16`，`b` 为原生 weight `[N,K]`）。
  - 查 `table.get((K, N, "bfloat16"))`；若任一段 `lo <= M <= hi` 命中，计数 kernel 并 `out = torch.empty(M, N, dtype=torch.float32, device=a.device)`，调 `launch(a_ptr, b_ptr, out_ptr, M, N, K, current_stream)`，返回 `out`。
  - 否则计数 fallback，返回 `torch.matmul(a, b.t()).to(torch.float32)`。注意这是 bf16 `a @ b^T` 再转 fp32，与原生 `F.linear` 的数值等价性依赖同 dtype 约定；它直接调 `torch.matmul` 是为了避免递归进入被 patch 的 `F.linear`。
- `@gemm.register_fake`（`:106-109`）返回 `torch.empty(a.shape[0], b.shape[0], dtype=torch.float32, device=a.device)`，不把 M 具体化；这是 `torch.compile` 能安全 trace 的关键。

### F.linear monkeypatch（`:111-130`）

- 保存 `orig = F.linear`；`patched(x, weight, bias=None)` 仅当同时满足 `x.dtype == torch.bfloat16`、`x.is_cuda`、`(int(x.shape[-1]), int(weight.shape[0]), "bfloat16") in keys` 才进入路由：
  - `K = x.shape[-1]`、`N = weight.shape[0]`；
  - `out = torch.ops.myopt.gemm(x.reshape(-1, K), weight.contiguous()).to(x.dtype)`；
  - `bias is not None` 时 `out = out + bias`；返回 `out.view(*x.shape[:-1], N)`。
- 进入 try 后若异常，`log.exception` 并回落 `orig(x, weight, bias)`；不在白名单或 dtype 不是 bf16 直接 `orig(x, weight, bias)`。
- **已知风险（源文静态）**：条件没有检查 `weight.dtype`；若 `x` 为 bf16、weight 因某种原因非 bf16，但 `(K,N)` 命中白名单，仍会走核。`weight.contiguous()` 每次调用都可能产生拷贝（权重若已连续则通常 no-op，但未在本卡实测）。输出 `.to(x.dtype)` 会把 op 的 fp32 结果转回 bf16——这正是源文提醒的“op 输出 fp32 时回落/输出路径多一次转换/aten::copy_ 吃掉收益”的来源；要权衡是否让核直接输出 bf16。
- **手算路由例子**：`dispatch.json` 为 `K=1536,N=17920,m_range=[1,32],dtype="bfloat16"` 时：
  - `x` shape `[10,1536]` bf16、weight shape `[17920,1536]` bf16 → 命中 keys 且 M=10∈[1,32] → 路由到 `myopt::gemm` kernel。
  - `x` shape `[64,1536]` bf16 → 命中 keys 但 M=64∉[1,32] → op 内 fallback 到 `torch.matmul(a,b.t()).to(float32)`，再 `.to(bfloat16)` 回写。
  - `x` shape `[10,2048]` bf16 → `(2048, N)` 不在 keys → `patched` 直接 `orig`，不进入 `myopt::gemm`。
  - `x` dtype fp16 → 直接 `orig`。

## launcher 契约与 cucc 构建

- `fused_ops.cu:12-32`：定义 `WARP_SIZE 64`；用 `#pragma GCC diagnostic push/ignored "-Wsometimes-uninitialized"` 包住 `#include "kernels/__KERNEL_FILE__"`（step3 收敛核，内部定义 `__global__ wmma_launch`）；导出：
  - `extern "C" void launch_gemm(void *A, void *B, void *C, int M, int N, int K, void *stream)`；
  - `dim3 block(256); dim3 grid((M + 127) / 128, (N + 127) / 128, 1);`（对应 `WMMA_TILE_SIZE 128`）；
  - 调 `wmma_launch<<<grid, block, 0, (cudaStream_t)stream>>>(C, A, B, M, N, K, M*K, N*K, M*N, 1.0f, 0.0f, 0, 1);`。
- **契约细节**：fused_ops 的注释明确“契约(tn)：C[M,N] fp32 = A[M,K] bf16 @ B[N,K]^T bf16；B 为原生 weight [N,K]，不在 host 转置（核内 KERNEL_B_TRANSPOSE 0）”；strides/alpha/beta/trans 参数按约定传值，但不同模板对这些参数的处理不同（例如 CuTe 原始模板 `tmp_cute_ori.cuh` 定义 `KERNEL_B_TRANSPOSE 1` 且要求 host 先把 B 转成 `[N,K]` 行主序，而 warp 模板期望 `trans_b=1` 并按 `ldb=K` 读原生 `[N,K]`）。step3 改核时不能同时破坏入口符号 `wmma_launch`、13 参签名、`WMMA_TILE_SIZE 128` grid、block 256 和 `kCaseK`；写回前要用 `.meta`/模板宏确认 B 布局一致（见示例 `tmp_use.cuh` 把 `KERNEL_B_TRANSPOSE` 设为 0 的适配注释）。
- `csrc/Makefile:5-33`：`CUCC` 默认指向 `tools/cu-bridge/bin/cucc`、`MACA_PATH` 默认为 MACA 安装根（源 Makefile 用系统安装绝对路径，本卡不复制；均可由变量覆盖），`TORCH_PATH ?= ...`；`CXXFLAGS ?= -std=c++17 -O3 -fPIC -ffast-math`，`CUFLAGS ?= -DUSE_MACA -DMACA_C500 -use-dim-intrinsic -mllvm -metaxgpu-new-streg-abi=true`，`INCLUDES` 加 torch include、MACA include 与 cu-bridge include，`LDFLAGS ?= -shared`，`OUT_DIR := myopt`、`TARGET := myopt/libfused_ops.so`、`SRC := csrc/fused_ops.cu`；make 目标依赖 `csrc/kernels/*.cuh`，先生成目录、删除旧目标再编译，并 `test -f $@` 确认产物存在。该 Makefile 属容器内工具链适配，本卡未验证其他容器/路径。

## step04 生成、dispatch.json 与 kCaseK 约束

### 生成流程（`step04_writeback.py:49-155`）

- 输入：step3 收敛目录；读 `.meta` 的 `K`/`N`（缺失则退出）、`layer`（默认 `gemm`）、`rival_kernel` 或 `kernel`（决定核基名）；取 `inc/tmp_use.cuh`。
- 输出：`<out>/<layer>_K<K>N<N>/`（已存在先 `rmtree`），拷贝 `plugin_template/`；把优化核拷成 `csrc/kernels/<rival>_<K>.cuh`（`<K>` 后缀用于消歧编译期 `kCaseK`）。`--m-range` 默认 `[1,32]`；`--name` 可覆盖核基名。
- 模板替换：`dispatch.json` 与 `fused_ops.cu` 中的 `__LAYER__`/`__K__`/`__N__`/`__M_LO__`/`__M_HI__`/`__KERNEL_FILE__`/`__RIVAL__`。
- `--rebuild` 执行 `make -f csrc/Makefile`；`--e2e` 执行 `pip install -e . --no-build-isolation` 并以 `MYOPT_ENABLE=1 MYOPT_STATS=1` 跑 `e2e_smoke.py`（`--dry-run` 只打印）。

### `dispatch.json`（模板 `:1-17`）

字段：`version: 1`、`entries[]`，每条含 `layer`、`K`、`N`、`m_range: [lo,hi]`、`dtype: "bfloat16"`、`kernel: "kernels/<file>"`（仅注解，真正编进 `.so` 的是 `fused_ops.cu` 的 `#include`）、`op: "myopt::gemm"`、`enabled: true`、`rival_kernel`、`note`。

**两级门的含义**：

- 静态门 `(K,N,dtype)`：`F.linear` 只查这个集合，`torch.compile` 可安全 trace、不按 M 重编；
- 运行期门 `m_range`：进入不透明 op 后才按实际 `M` 查，界外回落。收窄/放宽核的有效 M 区间改 `m_range`；临时停用改 `enabled: false`；两者都只需重启进程，不必重编 `.so`。

### kCaseK 单 K 静默算错（硬约束）

源文 `SKILL.md:88`、`gemm-bench-loop/SKILL.md:19-21`、`README.md:86-89`：

- 收敛核的 `K` 是编译期常量 `kCaseK`（示例 `tmp_use.cuh` 里 `static constexpr int kCaseK = 1536; kCaseTileKNum = kCaseK / kTileK;`）；核只对它编译的那个 K 正确，拿别的 K 数据跑会**静默算错**（源文例子：K=1536 的 body 跑 K=8960 数据）。
- 本最小插件的 `fused_ops.cu` 只 `#include` 一个核、只导出一个 `launch_gemm`；`dispatch.json` 虽可列多条 entry，但多条都会路由到同一个按单一 `kCaseK` 编译的核——列一条不同 K 的 `(K,N)` 会把数据送进按错误 K 编译的核而静默算错。覆盖多个 shape 要对每个收敛核各跑一次 step4 生成**各自独立的插件**（或改用原版支持多核命名空间隔离的插件，源文提到 `_wb_slots.cuh` 机制）。
- 换 shape 必换目录重编；不要手改 `dispatch.json` 以为能改 K 或复用核。
- 写回前还需补 `.meta` 字段：`step02_gen.py` 生成的 `.meta` 只有 `kernel/slug/M/N/K/baseline`，而 step04 需要 `layer` 与 `rival_kernel`；示例 `.meta` 另含 `phase`、`batch`、`trans_a/trans_b`、`kernel_variant`、`mcblas_us`。缺失时 step04 会回落 `layer="gemm"`、`rival="kernel"` 等，容易生成错误命名/路由。

### 示例收敛目录（`references/example_gate_up_proj_10_decode`）

- `.meta`（`:1-11`）：`layer=gate_up_proj,K=1536,N=17920,M=10,phase=decode,batch=1,trans_a=0,trans_b=1,kernel_variant=cute_thin_k1536,rival_kernel=mcblas__Mck_bf16gemm_tn_128x64x256_2m1n8k_256t_bf16_bf16_fp32_sb_0_0,mcblas_us=52.63`。`mcblas_us` 是源仓示例值，源文无运行日志，不能当本卡实测。
- `.variant`（`:1-7`）：`file=<rival>.cuh,entry=<rival>::launch_tiled_prefill,layer=gate_up_proj,K=1536,N=17920,M=10,phase=decode`。
- `inc/tmp_use.cuh` 适配说明（`:2-10, 544-548`）：
  - 仅算 m-tile 0 的前 ≤32 行（`MMA_STAGE_MNKx2` 用 `if ((m)==0)` 把 m=1/2/3 的 MMA 编译掉，输出只写 `rowC<32`），故只对 `K=1536 且 M<=32` 正确；`M>32` 会漏算 32..M-1 行；
  - `wmma_launch` 适配为本 harness 的 13 参签名（K/strides/alpha/beta/trans 参数名标 `*_unused`），`kCaseK=1536` 硬编码，`KERNEL_B_TRANSPOSE 0`，静态 `__shared__` 64KB 数组；
  - 输出 fp32：注释说明原专家核输出 bf16，在 harness 的 `float*` 槽里被当 float 读导致 `error_rate≈99.95%`、`precision=False`（源文自述的修复原因，本卡未运行验证），此处仅改输出 dtype，计算/布局与 `KERNEL_B_TRANSPOSE 0` 不动。
  - 入口约束（`gemm-bench-loop/SKILL.md:12-17`）：step3 只改 `inc/tmp_use.cuh`，不要动 `wmma_launch` 符号、13 参签名、`WMMA_TILE_SIZE 128`、`block(256)`、`kCaseK`；收敛判据是 `precision=True` 且 `speedup=mcblas/kernel > 1`（注意与另一个 `gemm_builtin_optimizer` 的 `runtime_ratio` 方向相反，见 [gemm-kernel-harness-contract](../../../kernel/shared/guides/gemm-kernel-harness-contract.md)）。

## 安装、end-to-end 自测与 ON/OFF 对比

1. 编译：在生成的插件根目录跑 `make -f csrc/Makefile` → `myopt/libfused_ops.so`（需要容器内 MACA cucc 工具链）。
2. 安装：`pip install -e . --no-build-isolation` 让 vllm 通过 entry point 发现插件。源文记录坑：若插件位于挂载进容器的宿主 git 仓库内且容器以 root 运行，setuptools 取版本可能因 git `"dubious ownership"` 报 `metadata-generation-failed`；源文提到容器内可用 `safe.directory` 豁免。该豁免会放宽 git 的仓库所有权校验，只应理解其容器/挂载权限风险后决定，本卡不把它作为通用推荐执行步骤（也未复现）。
3. 端到端自测（`e2e_smoke.py`）：
   - 文件在 `import vllm` 前 `os.environ.setdefault("VLLM_ENABLE_V1_MULTIPROCESSING", "0")`，让插件日志/stats 落在主进程（否则 V1 起子进程看不到 print）。
   - 用 `LLM(model=..., dtype="bfloat16", enforce_eager=False, gpu_memory_utilization=...（`--gpu-mem` 默认 0.5）, compilation_config={"cudagraph_mode": "NONE"})` + `SamplingParams(temperature=0.0, max_tokens=...)` + `llm.chat(...)`；注释强调也用 chat（Instruct 模型 raw prompt 常退化空白）。
   - 运行 `MYOPT_ENABLE=1 MYOPT_STATS=1 python e2e_smoke.py --model <模型占位>`，预期看到 `myopt: F.linear 已 patch;路由 keys=...` 且退出时打印 `myopt[STATS]: op myopt::gemm 调用 kernel=N 次, fallback=M 次`（N>0 证明路由命中）；再 `MYOPT_ENABLE=0` 跑一次文本一致用于对照。模型路径为容器占位，本卡不复制具体主机路径。
4. ON/OFF 对比：`scripts/run_two_csv.sh` 默认 `ONLY=both`：`run_one 0 OFF` → `run_one 1 ON`，其余负载相同只翻 `MYOPT_ENABLE`；`TARGET_N` 默认 `17920`。每遍流程：`fuser -k PORT/tcp` 清端口（会终止占用该端口的进程）→ 删旧输出目录（会丢弃旧输出，仅用于隔离 run 目录）→ `setsid bash online_serve.sh` → 最多 900s 等 `Application startup complete` → 内建 `vllm bench serve --profile`（源文注释旧 vendored `benchmark_serving.py` 与 vllm 0.17.0 不兼容 `ImportError: AnyTokenizer`）→ 按端口停服务等 6s 找 `*rank0*.pt.trace.json` → `allshape_script/ana_shape.sh` 解析成 tagged CSV → `compare()` grep `TARGET_N` 行。脚本提示 ON 核在 CSV 中可能归为 `backend=其他`（`myopt::gemm`/`wmma_launch` 未在 tag_backend 正则中），OFF 为 `mcBLAS`（`aten::mm`/`mcblas`）；decode 行按 M 对齐比 `dur_avg`。
5. 注意：step4 只保证“正确注册 + 正确路由”；快没快必须用 `run_two_csv.sh` 在相同负载/相同卡上跑 OFF/ON 对拍（源文；本卡未执行）。

## 相关卡与参考

- [vllm-gemm-optimization-loop](../../../kernel/shared/guides/vllm-gemm-optimization-loop.md)
- [gemm-casegen-ut-contract](gemm-casegen-ut-contract.md)
- [gemm-kernel-harness-contract](../../../kernel/shared/guides/gemm-kernel-harness-contract.md)
- [vllm-gemm-op-profiling-csv](vllm-gemm-op-profiling-csv.md)
- [vllm-metax-w8a8-linear-class-hierarchy](vllm-metax-w8a8-linear-class-hierarchy.md)
- [plugin-registration/entrypoints](plugin-registration/entrypoints.md)
- [patch-rules](patch-framework/patch-rules.md)
- [mctlass-observable-names-in-consumers-and-profilers](../../../kernel/mctlass/guides/mctlass-observable-names-in-consumers-and-profilers.md)
- 辅助说明（非源仓原文、未被 manifest 观测，不作为技术依据）：[sources/evidence/agent4kernel-gemm/README.md](../../../../sources/evidence/agent4kernel-gemm/README.md)
