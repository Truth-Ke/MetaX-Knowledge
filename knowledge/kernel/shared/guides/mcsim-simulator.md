---
type: Guide
title: McSim C500 ISA 仿真器：寄存器类型、运行与环境变量、Dump 调试
description: 从所引来源材料的 GEMM 优化页 McSim 小节整理：C500 ISA 仿真器类 C 语法、mtreg/sreg/特殊寄存器 cmsk/xmsk/smsk、gtest_filter 运行单 kernel、MC_TRACE_ON/MC_DEBUG_BLOCK 环境变量与 DUMP_REG_U32/U64；来源仅一节，工具可得性/版本/安装路径与示例输出未知。
tags:
- task.debugging
- task.lookup
- topic.tooling
- topic.performance
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: a4k-mcsim
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/gemm-optimization.md#L358-L393
aliases:
- McSim
- mcsim-simulator
- C500 ISA 仿真器
- MC_TRACE_ON
- MC_DEBUG_BLOCK
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: mcsim-syntax-registers
  kind: doc
  section: 仿真器定位、语法与寄存器类型
  scope:
    platforms: c500
  evidence:
  - a4k-mcsim
  note: McSim 是包含 C500 ISA 的仿真器，使用类 C 语法模拟 GPU Kernel 执行；真实汇编 `add_u32 r0, r0, r1` 在 McSim 中写为 `add_u32(r0, r0, r1);`。寄存器类型：mtreg（r0, r1, ...）作用域单线程，是每个线程独有的向量寄存器；sreg（s0, s1, ...）作用域单 Warp，是 64 线程共有的标量寄存器；特殊寄存器包括 cmsk、xmsk、smsk 等。
- id: mcsim-run-debug
  kind: doc
  section: 运行、Trace 与寄存器 Dump
  scope:
    platforms: c500
  evidence:
  - a4k-mcsim
  note: 运行特定 Kernel：`./example_kernels --gtest_filter=*SGemmnt32x32*`（gtest 风格过滤，来源原文未加引号）；启用 Trace：`export MC_TRACE_ON=1`；仅运行指定 Block：`export MC_DEBUG_BLOCK=0,0,1`；来源另列出寄存器 dump 宏名 `DUMP_REG_U32` / `DUMP_REG_U64`（仅名称，不是可直接执行的 shell 命令，未给参数/输出格式）。
- id: mcsim-boundaries
  kind: doc
  section: 来源边界与反例
  scope:
    platforms: c500
  evidence:
  - a4k-mcsim
  note: 来源仅有 GEMM 优化页的 McSim 一小节（L358-L393），没有工具版本、安装路径、依赖、可获得性、命令完整选项或示例输出；`example_kernels`、`DUMP_REG_*` 的实际接口/编译方式未知。不要把 McSim 当作真实硬件性能/正确性结论替代；它能帮助理解 C500 ISA 寄存器语义，但无法证明设备时间、occupancy 或数值等价；使用前需确认本地工具是否存在并记录版本。
---
**直接结论**：McSim 仅能帮助理解 C500 ISA 语法与寄存器语义，不能替代真实硬件上的性能或数值结论；来源只有 GEMM 优化页的一小节，工具版本、安装位置、命令选项与 `DUMP_REG_*` 参数均未知。核对 `mtreg/sreg` 对应的 C500 Wave=64 执行模型时跳转 [maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)；把 builtin 名称映射到函数目录时跳转 [maca-builtins](maca-builtins.md)。

## 仿真器定位、语法与寄存器类型

所引来源材料的 `gemm-optimization.md` 只有一小节介绍 McSim：

- **定位**：McSim 是包含 C500 ISA 的仿真器，使用类 C 语言模拟 GPU Kernel 执行。
- **语法**：

```cpp
// 真实汇编: add_u32 r0, r0, r1
// McSim 写法:
add_u32(r0, r0, r1);
```

- **寄存器类型**：

| 类型 | 作用域 | 说明 |
|---|---|---|
| `mtreg`（`r0, r1, ...`） | 单线程 | 每个线程独有的向量寄存器 |
| `sreg`（`s0, s1, ...`） | 单 Warp | 64 线程共有的标量寄存器 |
| 特殊寄存器 | — | `cmsk`, `xmsk`, `smsk` 等 |

与 C500 Wave=64 的对应关系：`sreg` 在单 Wave（64 线程）内共有，`mtreg` 每线程独有；这解释了寄存器类指令的向量/标量语义，但不是实际硬件寄存器文件大小或编译器分配的测量。

## 运行、Trace 与寄存器 Dump

来源给出的运行/环境示例（来源未说明 `example_kernels` 的构建方式与 `DUMP_REG_*` 的参数）：

```bash
# 运行特定 Kernel（gtest 风格过滤）
./example_kernels --gtest_filter='*SGemmnt32x32*'

# 启用 Trace
export MC_TRACE_ON=1

# 仅运行指定 Block
export MC_DEBUG_BLOCK=0,0,1
```

- 来源原文的过滤写法为 `--gtest_filter=*SGemmnt32x32*`（未加引号）；实际 shell 中建议加单引号，避免 `*` 被当前目录文件名提前展开。
- 来源另列出寄存器 dump 宏名 `DUMP_REG_U32` / `DUMP_REG_U64`，只给名称、未给参数与输出格式；它们不是可直接执行的 shell 命令。
- `MC_DEBUG_BLOCK=0,0,1` 在来源中表示只运行指定 Block 的坐标/索引（格式原样记录，三个数字的语义/维度顺序来源未展开）。

## 来源边界与反例

- **工具可得性未知**：来源只有这一节，没有说明 McSim 随哪个 SDK/仓库发布、安装路径、版本、支持的 ISA 子集、依赖或启动示例；`example_kernels` 与 `DUMP_REG_*` 的实际调用方式需在本地工具确认。
- **无示例输出**：来源材料未给出 trace、block 过滤或寄存器 dump 的样例输出，不能据此编写精确解析器或断言输出字段。
- **反例：把仿真当实测**：McSim 能帮助理解 C500 ISA 语法/寄存器类型，但不提供真实硬件周期、带宽、occupancy 或数值精度结论；性能/正确性结论仍须在目标设备用固定编译/运行证据验证。
- **反例：把 64 线程 `sreg` 当成全局标量**：来源明确 `sreg` 是单 Wave 共有，不是全 grid/全 block 所有线程共享；使用模型时别混淆作用域。
- 相关卡：[mxcc](mxcc.md)、[maca-builtins](maca-builtins.md)、[maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)。
- **来源**：本卡通过 `sources/evidence/agent4kernel-kernel/manifest.tsv` 记录相对路径/SHA256/行数，不复制源仓大表或源码。
