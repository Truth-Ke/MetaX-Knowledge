---
type: Guide
title: mxcc CLI 选项语义与设备链接：产品范围、编译阶段、寄存器上限与 fast-math 默认值
description: 从所引来源材料的 mxcc 命令矩阵与模板 Makefile 整理：适用产品列表、操作形态与输入后缀、File/Path、编译阶段与行为/透传/驱动选项、可重定位设备代码与 --maca-link、--maxrregcount/--maxsregcount（MTREG/STREG）、--use-fast-math 与 -ftz/-prec-div/-prec-sqrt/-fmad 默认值，以及模板观测的 mxcc/cucc 构建配方；不复制全部选项表，不声称在目标工具链复跑。
tags:
- task.lookup
- task.implementation
- topic.compilation
- topic.tooling
- topic.performance
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: a4k-mxcc-matrix-ops
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_atomic_skills/skills/mxcc/references/command-matrix.md#L1-L40
- key: a4k-mxcc-matrix-inputs
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_atomic_skills/skills/mxcc/references/command-matrix.md#L50-L104
- key: a4k-mxcc-matrix-filepath
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_atomic_skills/skills/mxcc/references/command-matrix.md#L107-L247
- key: a4k-mxcc-matrix-stages
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_atomic_skills/skills/mxcc/references/command-matrix.md#L250-L370
- key: a4k-mxcc-matrix-behavior
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_atomic_skills/skills/mxcc/references/command-matrix.md#L373-L492
- key: a4k-mxcc-matrix-passthrough
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_atomic_skills/skills/mxcc/references/command-matrix.md#L494-L587
- key: a4k-mxcc-matrix-codegen
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_atomic_skills/skills/mxcc/references/command-matrix.md#L590-L655
- key: a4k-mxcc-matrix-general
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_atomic_skills/skills/mxcc/references/command-matrix.md#L657-L736
- key: a4k-mxcc-matrix-examples
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_atomic_skills/skills/mxcc/references/command-matrix.md#L746-L819
- key: a4k-mxcc-skill-contract
  role: supporting
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_atomic_skills/skills/mxcc/SKILL.md#L1-L123
- key: a4k-mxcc-compiler-flow
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/mxmaca-language-compiler.md#L60-L98
- key: a4k-mxcc-start
  role: supporting
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/guide/getting-started.md#L9-L25
- key: a4k-mxcc-tool-order
  role: supporting
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L85-L85
- key: a4k-mxcc-template-makefile
  role: example
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/Makefile#L1-L27
- key: a4k-mxcc-utbuilder-makefile
  role: example
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/SKILL.md#L140-L166
- key: a4k-mxcc-gemm-template-makefile
  role: example
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/reference/template/64_64_64/Makefile#L1-L34
- key: a4k-mxcc-plugin-makefile
  role: example
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-writeback/scripts/plugin_template/csrc/Makefile#L5-L15
aliases:
- mxcc CLI 选项
- mxcc 设备链接
- mxcc fast-math
- mxcc maxrregcount
- mxcc product list
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: mxcc-positioning-and-products
  kind: doc
  section: 编译器定位、产品范围与工具链
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - a4k-mxcc-matrix-ops
  - a4k-mxcc-compiler-flow
  - a4k-mxcc-tool-order
  - a4k-mxcc-start
  note: mxcc 面向沐曦 GPU，将 MXMACA 源文件编译为含主机部分和设备部分的可执行文件；主机部分在 CPU 执行、设备部分在 GPU 执行。前端解析 MXMACA 语言扩展生成 IR，后端将 IR 翻译为 C500 ISA。手册适用产品：MXC500 系列 C500、C500X、C550、C550-PL、C588、N260、X206；MXC600 系列 C600、N300、X301、X302（手册未点名 C600-U，不外推）。最简命令 mxcc add_vectors.maca -o a.out；CMake 示例使用 mx_add_executable(name src.cpp)/mx_add_library(name src.cpp) 后 cmake .. && make -j；ptxrjvt 将 PTX 中间代码反译为高级语言（示例 ./ptxrjvt cube.maca cube_rjvt.maca）用于调试/分析编译后代码。工具链顺序：cucc/mxcc → mcTracer → mcProfiler → Cycle Trace → Compiler Explorer。
- id: mxcc-operations-and-inputs
  kind: doc
  section: 操作形态、输入后缀与选项语法
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - a4k-mxcc-matrix-ops
  - a4k-mxcc-matrix-inputs
  note: 四种操作形态：compile executable `mxcc SOURCES -o OUTPUT`；object only `mxcc -c SOURCE -o OUTPUT`；relocatable device code `mxcc -fgpu-rdc -c SOURCES`；device_link `mxcc -fgpu-rdc --maca-link OBJECTS -o OUTPUT`。支持输入后缀：.maca（host+device）、.c、C++ 系列（.C/.cc/.CC/.cp/.cpp/.CPP/.c++/.C++/.cxx/.CXX）、目标/静态库 .o/.a、共享目标 .so。选项多数有长/短名，有值选项可用空格或等号：`opt value` 与 `opt=value` 均受支持。
- id: mxcc-filepath-and-stages
  kind: doc
  section: 文件/路径与编译阶段选项
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - a4k-mxcc-matrix-filepath
  - a4k-mxcc-matrix-stages
  note: 'File/Path：-o 输出；-include/--pre-include 等效源文件首行 #include；-l/-D/-U/-I/-isystem/-L；-MF 依赖输出（必须配合 -M/-MM）；-MP 伪目标；-arbin 静态库归档工具；-maca-path 指向安装路径下的 [installation_path]/opt/maca；-maca-host-lib-path 与 -maca-host-lib（发布包提供 maca_mathlib_host.bc，由 mxcc 自动引入）；-maca-device-lib-path 与 -maca-device-lib（发布包提供 maca_kernellib.bc 与 maca_mathlib.bc，由 mxcc 自动引入）；-maca-host-input/-maca-device-input 指定仅 host 或仅 device 输入；-input-is-host/-input-is-device 将所有输入按 host/device 处理。编译阶段：-lib 打包静态库（默认输出 a.a）；-dlink-obj/-dlink-asm 仅与 -fgpu-rdc 使用；-c 编译为目标文件（默认替换扩展名为 .o）；--fatbin 仅设备 .mcfb（丢弃 host 代码）；--device-obj 仅设备 .o；--device-bin 仅设备二进制；-E 预处理（host+device 捆绑到一个输出，默认 stdout）；-M/-MM 生成依赖（默认 stdout，-MM 忽略系统头）；-MD/-MMD 生成依赖并编译（-MD 不可与 -E 同用；依赖文件名按 -MF > -o 后缀替换 .d > 输入后缀替换 .d；基于 -MF 或 -o 计算时不支持多输入）；-run 编译链接后执行。'
- id: mxcc-behavior-passthrough-driver
  kind: doc
  section: 行为、透传、驱动与通用工具选项
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - a4k-mxcc-matrix-behavior
  - a4k-mxcc-matrix-passthrough
  - a4k-mxcc-matrix-general
  note: 行为：-pg（gprof 插桩）、-g（host 调试信息）、-device-debug（device 调试信息）、-lineinfo（device 行号）、-opt-info kind（优化报告）、-O level（host 优化级别，默认 O3）、-ftemplate-backtrace-limit=limit、-ftemplate-depth=limit、-noeh（禁用 host 异常）、-shared（生成共享库，必须配合 -fPIC）、-x {c|c++|maca}（仅对之后文件生效）、-std {c++03|c++11|c++14|c++17}（默认 c++14）、-extended-lambda/-expt-extended-lambda、-fkeep-device-symbols/-fno-keep-device-symbols、-default-stream {legacy|null|per-thread}。透传：-Xcompiler/-Xlinker（每个选项一个 -Xlinker）/-Wl,/-Xarchive/-Xmaca-device-linker。驱动：-clean（删除同一命令未用该选项时生成的非临时文件）、-run-args、-MT（依赖规则目标名）、-maca-device-only（只跑设备编译流程）、-maca-host-only（只跑主机编译流程，对非 MXMACA 编译无影响）、-maca-link（中间文件按 MXMACA 流程处理，需同时含 host+device 内容）、-nogpuinc（不添加 MXMACA include 路径/默认适配头）、-nogpulib（不链接设备库）。通用：-w（禁止所有警告）、-Werror、-h、-V、-optf（包含选项文件）、-fproc-stat-report[=file]（打印/保存子流程统计）；设备链接器：-w、--preserve-relocs、--verbose、--warning-as-error。
- id: mxcc-rdc-registers-fastmath
  kind: code
  section: 可重定位设备代码、寄存器上限与 fast-math
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - a4k-mxcc-matrix-codegen
  - a4k-mxcc-matrix-examples
  note: -fgpu-rdc 启用可重定位设备代码，必须先链接再执行；禁用时生成可执行设备代码；启用可能增加构建时间。--maxrregcount amount 限制 GPU 函数最大 mtreg 数；--maxmregcount 是 maxrregcount 别名；--maxsregcount amount 限制最大 streg 数。--use-fast-math 等价设置 -ftz=true -prec-div=false -prec-sqrt=false -fmad=true；单独开关默认值：-ftz 默认 false（true 将单精度非规格化数刷新为零，false 保留）；-prec-div 默认 true（true 为 IEEE 最近舍入，false 为快速近似）；-prec-sqrt 默认 true；-fmad 默认 true（乘加收缩）。示例：用 mxcc 作链接器时不要加 -x maca（先 `mxcc -c a.maca -o a.o` 再 `mxcc a.o b.o -o a.out`）；跨文件设备函数需 `mxcc -fgpu-rdc a.maca b.maca -o a.out`；单独链接时编译与链接都带 -fgpu-rdc 且链接加 --maca-link（如 `mxcc -fgpu-rdc -c a.maca -o a.o`、`mxcc -fgpu-rdc --maca-link a.o b.o -o a.out`）；自定义设备库需把发布包 maca_kernellib.bc/maca_mathlib.bc 复制到同一目录，并用 --maca-device-lib-path 与多个 --maca-device-lib 传入。
- id: mxcc-observed-makefile-recipes
  kind: config
  section: 模板观测的构建配方与注意事项
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - a4k-mxcc-template-makefile
  - a4k-mxcc-utbuilder-makefile
  - a4k-mxcc-gemm-template-makefile
  - a4k-mxcc-plugin-makefile
  note: 所引四份模板的差异：① vLLM GEMM 模板用一个 `mxcc` 路径（/opt/maca/mxgpu_llvm/bin/mxcc），CFLAG 含 `-O2 -x maca` 与 `-mllvm -metaxgpu-disable-bsm-offset=0 -mllvm -structurizecfg-skip-uniform-regions=true -mllvm -metaxgpu-igroup=true -mllvm -misched-postra=true -use-dim-intrinsic -mllvm -metaxgpu-new-streg-abi=true -std=c++17`，LIBS 为 `-L$(MACA_PATH)lib -lmcruntime -lmcpti -lmcblas`；② maca-ut-builder 模板用 `$(MACA_PATH)tools/cu-bridge/bin/cucc`，CFLAG 含 `-D_MACACC_RTC__ -D__FAST_HALF_CVT__ -O3 -arch=sm_80 -use-dim-intrinsic -mllvm -metaxgpu-new-streg-abi=true --fast-bfloat16-math rz -DUSE_MACA`，LIBS 为 `-lmcruntime -lmxc-runtime64 -lcurand -lmcToolsExt`，另有 asm 目标 `-maca-device-only ... -aop -S -o test.asm` 与 test_maca 的 `--kernel-probe 0`；③ gemm testgen `64_64_64` 模板同样用 cucc 与相同 CFLAG，但 LIBS 为 `-lcurand -lcublas -lcudart`，没有 asm 目标，test_maca 不加 `--kernel-probe 0`；④ 最小插件 Makefile 用 `CUCC ?= /opt/maca/tools/cu-bridge/bin/cucc`、`CXXFLAGS ?= -std=c++17 -O3 -fPIC -ffast-math`、`CUFLAGS ?= -DUSE_MACA -DMACA_C500 -use-dim-intrinsic
    -mllvm -metaxgpu-new-streg-abi=true`，编 shared library。`-arch=sm_80` 只是模板里的 cu-bridge 标志，不要当作 MACA 设备目标；设备目标/宏核对见 [compiler-targets](../../../metax/hardware/guides/compiler-targets.md) 与 [mxcc](mxcc.md)。手册摘录未标 mxcc/手册版本，也未在目标工具链重新执行 flags，可能落后于实际安装版本。
- id: mxcc-wrapper-and-permission-boundary
  kind: doc
  section: Wrapper 契约、环境准备与未复核项
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - a4k-mxcc-skill-contract
  - a4k-mxcc-start
  note: 'Skill wrapper 只接受 operation=compile/device_link、mode=execute、target=local/ssh，timeout_ms 1..86400000（默认 120000），SSH 只接受已有配置或 identity_file 路径，拒绝内联凭据；记录脱敏命令/退出码/错误码，不记录密码/令牌/私钥。环境页给出 CUCC_PATH/CUDA_PATH=/opt/maca/tools/cu-bridge、PATH 追加、`cucc your_code.cu -o your_binary`，以及 `MxcInit: mxkwOpenMXCD() return fail!` 时把用户加入 video 组并重新登录（未在目标环境复测）；不要把 wrapper 的 SSH 能力误读为卡片允许联网。'
- id: mxcc-limitations-and-counterexamples
  kind: doc
  section: 适用边界与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - a4k-mxcc-matrix-ops
  - a4k-mxcc-matrix-codegen
  - a4k-mxcc-template-makefile
  note: 手册产品列表比 c500/c550 宽（含 MXC600 系列等），本卡只把 c500/c550 作为当前声明范围，不据此推断 C600-U 或未列 SKU 的编译/运行行为；--maxrregcount/--maxsregcount 是控制手段，不能写成调优收益实测；-use-fast-math 改变 ftz/除法/平方根/fmad 默认语义，数值敏感算子需先做精度验证；`mxcc ... -x maca` 在链接阶段不要重复添加；不要把模板里的 `-arch=sm_80` 或示例中的路径当成设备镜像/版本结论。
---
**直接结论**：本卡是 mxcc 手册与模板的静态选项索引，不是目标工具链已验证的行为保证；声明平台仅 `c500`/`c550`。在启用 `-fgpu-rdc`/`--maca-link`、寄存器上限或 `--use-fast-math` 前，先按 [mxcc](mxcc.md) 的已观察环境与 [compiler-targets](../../../metax/hardware/guides/compiler-targets.md) 核对实际目标与版本；若要搭建第一个 kernel 或确认 cucc 环境变量，跳转 [maca-environment-and-first-kernel](maca-environment-and-first-kernel.md)。

## 编译器定位、产品范围与工具链

`mxcc` 是面向沐曦 GPU 的编译器，把 MXMACA 源文件编译成包含主机部分和设备部分的二进制：主机部分在 CPU 上执行，设备部分在 GPU 上执行。手册描述编译器分前后端：

- **前端**：解析 MXMACA 语言扩展，生成中间表示（IR）。
- **后端**：把 IR 翻译为 C500 ISA 机器码。

### 适用产品（手册原文范围）

- **MXC500 系列**：C500、C500X、C550、C550-PL、C588、N260、X206。
- **MXC600 系列**：C600、N300、X301、X302。

> 手册并未点名 C600-U；本卡只声明 `c500`/`c550` 范围，不外推其他 SKU 或 C600-U 的编译支持。

### 基本用法与工具链位置

```bash
mxcc add_vectors.maca -o a.out
./a.out
```

- CMake 工程示例使用 `mx_add_executable(add_vectors add_vectors.cpp)`、`mx_add_library(cube cube.cpp)`，随后 `cd build && cmake .. && make -j`。
- PTX Rejuvenator（`ptxrjvt`）把 PTX 中间代码反译为高级语言用于调试/分析编译后代码：`./ptxrjvt cube.maca cube_rjvt.maca`。
- 工具链顺序：`cucc`/`mxcc` 编译 → `mcTracer`（端到端）→ `mcProfiler`（Kernel 级指标）→ `Cycle Trace`（指令级）→ Compiler Explorer（汇编）。

## 操作形态、输入后缀与选项语法

### 四种操作形态

```bash
mxcc SOURCES -o OUTPUT                          # compile executable
mxcc -c SOURCE -o OUTPUT                        # object only
mxcc -fgpu-rdc -c SOURCES                       # relocatable device code
mxcc -fgpu-rdc --maca-link OBJECTS -o OUTPUT    # device_link
```

### 支持输入后缀

| 后缀 | 含义 |
|---|---|
| `.maca` | MXMACA 源文件（含主机代码与设备代码） |
| `.c` | C 源文件 |
| `.C/.cc/.CC/.cp/.cpp/.CPP/.c++/.C++/.cxx/.CXX` | C++ 源文件 |
| `.o/.a` | 目标文件 / 静态库 |
| `.so` | 共享目标文件 |

选项多数有长名/短名；有值选项支持空格或等号分隔，即 `opt value` 与 `opt=value` 均可。

## 文件/路径与编译阶段选项

### File/Path

- `-o/--output-file file`：输出文件名与位置。
- `-include/--pre-include file`：等效于在源文件首行加入 `#include "file"`。
- `-l/--library`、`-D/--define-macro`、`-U/--undefine-macro`、`-I/--include-path`、`-isystem/--system-include`、`-L/--library-path`。
- `-MF/--dependency-output file`：依赖输出文件，必须同时指定 `-M` 或 `-MM`。
- `-MP`：为每个依赖添加空目标（避免删除旧依赖后 Makefile 报错；输入文件不作为伪目标）。
- `-arbin/--archiver-binary`：`-lib` 创建静态库所用归档工具路径。
- `-maca-path path`：运行时头文件与库所在目录（位于 MXMACA 安装路径下的 `[installation_path]/opt/maca`）。
- `-maca-host-lib-path` / `-maca-host-lib`：外部主机库路径/文件；发布包提供 `maca_mathlib_host.bc`，由 mxcc 自动引入。
- `-maca-device-lib-path` / `-maca-device-lib`：外部设备库路径/文件；发布包提供 `maca_kernellib.bc` 与 `maca_mathlib.bc`，由 mxcc 自动引入。
- `-maca-host-input` / `-maca-device-input`：指定文件仅含 host / device 代码；无需再通过 `-maca-link` 指示。
- `-input-is-host` / `-input-is-device`：把所有输入文件按仅 host / 仅 device 处理，语义同上面两项。

### 编译阶段

| 选项 | 行为 |
|---|---|
| `-lib` | 将输入编译为目标文件并加入库，默认输出 `a.a` |
| `-dlink-obj` / `-dlink-asm` | 编译为 dlink 阶段目标/asm 文件；仅与 `-fgpu-rdc` 一起使用 |
| `-c` | 把 `.c/.cc/.cpp/.cxx/.maca` 编译为目标文件（默认替换扩展名为 `.o`） |
| `--fatbin` | 把 `.maca` 编译为仅设备 `.mcfb`（丢弃 host 代码），默认替换扩展名为 `.mcfb` |
| `--device-obj` | 仅设备目标文件（丢弃 host 代码） |
| `--device-bin` | 仅设备二进制 |
| `-E` | 预处理 host+device 并捆绑到一个输出，默认 stdout |
| `-M` / `-MM` | 生成依赖（`-MM` 忽略系统头），默认 stdout |
| `-MD` / `-MMD` | 生成依赖并编译；`-MD` 不可与 `-E` 同用；依赖文件名按 `-MF` > `-o` 后缀改 `.d` > 输入后缀改 `.d`，基于 `-MF`/`-o` 计算时不支持多输入 |
| `-run` | 编译链接后执行 |

## 行为、透传、驱动与通用工具选项

### 编译器/链接器行为

- `-pg`（gprof 插桩）、`-g`（host 调试信息）、`-device-debug`（device 调试信息）、`-lineinfo`（device 行号）、`-opt-info kind`（优化报告）。
- `-O level`：host 优化级别，默认 `O3`。
- `-ftemplate-backtrace-limit=limit`、`-ftemplate-depth=limit`。
- `-noeh`：禁用 host 异常处理。
- `-shared`：生成共享库，**必须**配合 `-fPIC`。
- `-x {c|c++|maca}`：显式指定之后输入文件语言，覆盖后缀推断。
- `-std {c++03|c++11|c++14|c++17}`：默认 `c++14`。
- `-extended-lambda` / `-expt-extended-lambda`：允许 lambda 中的 `__host__`/`__device__` 注释。
- `-fkeep-device-symbols` / `-fno-keep-device-symbols`：保留/删除未使用设备符号。
- `-default-stream {legacy|null|per-thread}`：默认 MXMACA 命令发送到的流。

### 透传选项

- `-Xcompiler options,...`：向编译器/预处理器指定选项（含设备侧和主机侧）。
- `-Xlinker option`：向主机链接器指定选项，每个选项需要一个 `-Xlinker`；`-Wl,options,...` 可一次多个。
- `-Xarchive option`：向库管理器指定选项。
- `-Xmaca-device-linker option`：向设备链接器指定选项。

### 驱动选项

- `-clean`：删除同一 mxcc 命令未加该选项时生成的所有非临时文件。
- `-run-args arguments,...`：配合 `-run` 给可执行文件传参。
- `-MT target`：依赖文件规则目标名。
- `-maca-device-only` / `-maca-host-only`：只执行设备/主机编译流程（host-only 对非 MXMACA 编译无影响）。
- `-maca-link`：按 MXMACA 编译流程处理中间文件（需同时含 host 与 device 内容）。
- `-nogpuinc`：不添加 MXMACA include 路径，也不包含默认适配头文件。
- `-nogpulib`：不链接设备库。

### 通用与设备链接器

- 通用：`-w`（禁止所有警告）、`-Werror`、`-h`、`-V`、`-optf file`（包含选项文件）、`-fproc-stat-report` / `-fproc-stat-report=file`（打印/保存子流程统计）。
- 设备链接器：`-w`、`-preserve-relocs`（保留已解决重定位）、`-verbose`（打印代码生成统计）、`-Werror/--warning-as-error`（所有警告改错误）。

## 可重定位设备代码、寄存器上限与 fast-math

- **`-fgpu-rdc`**：启用生成可重定位设备代码；必须先链接再执行，禁用时生成可执行设备代码；启用可能使构建时间变长。
- **寄存器上限**：
  - `--maxrregcount amount`：限制 GPU 函数可使用的最大 **mtreg** 数量。
  - `--maxmregcount amount`：`maxrregcount` 的别名。
  - `--maxsregcount amount`：限制 GPU 函数可使用的最大 **streg** 数量。
- **`--use-fast-math`**：等价于设置 `-ftz=true -prec-div=false -prec-sqrt=false -fmad=true`。各开关默认值：

| 开关 | 默认 | true/false 语义 |
|---|---|---|
| `-ftz` | `false` | true 将单精度非规格化数刷新为零；false 保留 |
| `-prec-div` | `true` | true 启用 IEEE 最近舍入；false 启用快速近似 |
| `-prec-sqrt` | `true` | true 启用 IEEE 最近舍入；false 启用快速近似 |
| `-fmad` | `true` | 启用/禁用浮点乘加/减收缩 |

### 关键示例

```bash
# 用 mxcc 作链接器时，不要在链接命令中添加 -x maca
mxcc -c a.maca -o a.o
mxcc -c b.maca -o b.o
mxcc a.o b.o -o a.out

# 设备函数定义在其他文件：需要 -fgpu-rdc
mxcc -fgpu-rdc a.maca b.maca -o a.out

# 分开编译并单独设备链接：编译与链接都带 -fgpu-rdc，链接加 --maca-link
mxcc -fgpu-rdc -c a.maca -o a.o
mxcc -fgpu-rdc -c b.maca -o b.o
mxcc -fgpu-rdc --maca-link a.o b.o -o a.out

# 自定义设备库：把发布包的 maca_kernellib.bc / maca_mathlib.bc 复制到 selfdir
mkdir selfdir
cp /opt/maca/lib/maca_kernellib.bc /opt/maca/lib/maca_mathlib.bc selfdir
mxcc a.maca -o a.out --maca-device-lib-path ./selfdir \
  --maca-device-lib=maca_kernellib.bc --maca-device-lib=maca_mathlib.bc \
  --maca-device-lib=self.bc
```


## 模板观测的构建配方与注意事项

所引四份模板展示了不同入口，记录时应保留原始来源与目标语义：

| 模板 | 编译器 | 关键 flags | 库/产物 |
|---|---|---|---|
| vLLM GEMM 模板 `Makefile` | `/opt/maca/mxgpu_llvm/bin/mxcc` | `-O2 -x maca -mllvm -metaxgpu-disable-bsm-offset=0 -mllvm -structurizecfg-skip-uniform-regions=true -mllvm -metaxgpu-igroup=true -mllvm -misched-postra=true -use-dim-intrinsic -mllvm -metaxgpu-new-streg-abi=true -std=c++17` | `-L$(MACA_PATH)lib -lmcruntime -lmcpti -lmcblas` |
| maca-ut-builder 模板 | `$(MACA_PATH)tools/cu-bridge/bin/cucc` | `-D_MACACC_RTC__ -D__FAST_HALF_CVT__ -O3 -arch=sm_80 -use-dim-intrinsic -mllvm -metaxgpu-new-streg-abi=true --fast-bfloat16-math rz -DUSE_MACA` | `-lmcruntime -lmxc-runtime64 -lcurand -lmcToolsExt`；asm 目标 `-maca-device-only ... -aop -S -o test.asm`；test_maca 加 `--kernel-probe 0` |
| gemm testgen `64_64_64` 模板 | `$(MACA_PATH)tools/cu-bridge/bin/cucc` | 与 maca-ut-builder 相同的 CFLAG（含 `-O3 -arch=sm_80 -use-dim-intrinsic --fast-bfloat16-math rz -DUSE_MACA` 等） | `-lcurand -lcublas -lcudart`；**无 asm 目标**；test_maca **不加** `--kernel-probe 0` |
| 最小插件 `Makefile` | `CUCC ?= /opt/maca/tools/cu-bridge/bin/cucc` | `CXXFLAGS ?= -std=c++17 -O3 -fPIC -ffast-math`、`CUFLAGS ?= -DUSE_MACA -DMACA_C500 -use-dim-intrinsic -mllvm -metaxgpu-new-streg-abi=true` | 生成 shared library（`-shared`） |

注意：

- `-arch=sm_80` 只是这些模板传给 cu-bridge 的标志，**不是 MACA 设备镜像或目标结论**；设备目标、`__MACA_ARCH__` 与 cucc/cu-bridge 关系见 [compiler-targets](../../../metax/hardware/guides/compiler-targets.md) 与 [mxcc](mxcc.md)。
- 模板里的 `-mllvm -metaxgpu-*` 与 `--fast-bfloat16-math rz` 未在目标工具链重新执行验证；它们仅来自所引模板文本，不能当作所有版本的默认行为。
- 手册摘录未标注 mxcc/手册版本，可能落后于目标工具链的实际安装版本；引用具体 flag 前建议在目标工具链用 `mxcc -V`/`--help` 与真实编译复核。

## Wrapper 契约、环境准备与未复核项

- `metax_atomic_skills/skills/mxcc` 的 wrapper 契约：`operation ∈ {compile, device_link}`、`mode=execute`、`target ∈ {local, ssh}`、`timeout_ms` 1..86400000（默认 120000）；SSH 只接受已有配置或 `identity_file` 路径，拒绝内联凭据；返回标准结构（status/commands/results/errors/warnings/side_effects），记录脱敏命令/退出码/错误码，不记录密码、令牌、私钥内容或未脱敏凭据路径。该 wrapper 的能力不代表本知识卡允许联网。
- 环境页记录：`export CUCC_PATH=/opt/maca/tools/cu-bridge`、`CUDA_PATH` 同值、`PATH` 追加 `${CUCC_PATH}/tools:${CUCC_PATH}/bin`，编译 `cucc your_code.cu -o your_binary`。遇到 `MxcInit: mxkwOpenMXCD() return fail!` 时把当前用户加入 `video` 组并重新登录；该权限修复未在目标环境复测。环境与第一个 kernel 的完整流程见 [maca-environment-and-first-kernel](maca-environment-and-first-kernel.md)。

## 适用边界与反例

- **产品范围**：手册适用产品包含 MXC500 与 MXC600 两个系列（C500、C500X、C550、C550-PL、C588、N260、X206、C600、N300、X301、X302），本卡仅将平台 scope 限定在 `c500`/`c550`；不要推断 C600-U 或未列 SKU 的支持。
- **控制手段 ≠ 收益实测**：`--maxrregcount`/`--maxsregcount` 只限制 MTREG/STREG 上限；不能据此写成 C500 调优收益，寄存器压力与 occupancy 需结合编译报告与实测。
- **fast-math 改变数值语义**：`--use-fast-math` 会开启 FTZ、近似除法/平方根与 FMAD 收缩；数值敏感/精度测试算子开启前必须做 A/B 精度与边界验证，不能只看速度。
- **链接阶段不要重复 `-x maca`**：用 mxcc 作为链接器时加 `-x maca` 是手册明确给出的反例；跨文件设备函数必须启用 `-fgpu-rdc` 并在分开链接时加 `--maca-link`。
- **模板标识不是设备目标**：`-arch=sm_80` 是 cu-bridge 兼容标志，不能当作 MACA 目标或 C500 ISA 结论；真实目标核对见编译目标卡。
- **版本/复跑边界**：手册与模板摘录来自所引来源材料，未在目标工具链重新执行，manifest 仅记录相对路径/SHA256/行数。
