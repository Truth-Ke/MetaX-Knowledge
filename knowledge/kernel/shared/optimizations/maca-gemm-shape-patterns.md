---
type: Optimization
title: C500 BF16 MMA GEMM 按 shape 特征的优化 decision playbook 与调参顺序
description: 从 BF16 MMA GEMM 核静态对比提炼的 9 类 shape 决策、默认骨架、首批动作、BK 与 int4 宽 load 耦合的 LOAD_VEC 规则（含手算例子与 128_512_1124 源文参考值）、宽 N/B_SKEW、9 步调参顺序、大方向提示、C500 约束速查与优化循环/停止条件（含源文口径冲突与未验证边界）。
tags:
- task.optimization
- task.validation
- topic.performance
- topic.operators
- topic.memory
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: shape-patterns
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_optimizer/reference/optimization/gemm-shape-patterns.md#L1-L355
  role: reference
- key: optimizer-index
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_optimizer/reference/index.md#L59-L116
  role: reference
- key: optimizer-skill-main
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_optimizer/SKILL.md#L106-L225
  role: reference
- key: optimizer-skill-refs
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_optimizer/SKILL.md#L249-L284
  role: reference
- key: optimizer-readme
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/readme.md#L58-L87
  role: reference
- key: testgen-skill
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_testgen/SKILL.md#L17-L43
  role: reference
- key: step02-gen
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/step02_gen.py#L46-L65
  role: implementation
- key: step02-sort
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/step02_gen.py#L125-L140
  role: implementation
- key: gen-case-skill
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/SKILL.md#L12-L38
  role: reference
aliases:
- bf16-gemm-builtin-shape-playbook
- maca-gemm-shape-patterns
- C500 GEMM shape 决策
- GEMM LOAD_VEC int4
- B_SKEW
- GEMM 调参顺序
platforms:
- c500
claims:
- id: specialization-order-and-features
  kind: doc
  section: 特化顺序、决定特征与默认骨架
  scope:
    platforms:
    - c500
  evidence:
  - shape-patterns
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_optimizer/reference/optimization/gemm-shape-patterns.md#L1-L67
  note: BF16 MMA GEMM 的静态优化决策：先按 shape 特征分类与专用化，再看默认骨架与首批动作（OFFSET、launch_bounds、线程数、B_SKEW 等）；决策顺序与依据见正文。
- id: bk-int4-loadvec-coupling
  kind: doc
  section: BK 与 int4 宽 load 的 LOAD_VEC 规则
  scope:
    platforms:
    - c500
  evidence:
  - shape-patterns
  - optimizer-skill-refs
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_optimizer/reference/optimization/gemm-shape-patterns.md#L83-L105
  note: LOAD_VEC = BK / (THREADS_PER_BLOCK / BM)；LOAD_VEC >= 8 时必须走 int4 宽 load，LOAD_VEC=8 最优，LOAD_VEC=16 需两条 int4；手算与 128_512_1124 参考表见正文。
- id: shape-classes-and-decision-table
  kind: doc
  section: 九类 shape 决策、调参顺序与大方向提示
  scope:
    platforms:
    - c500
  evidence:
  - shape-patterns
  - optimizer-skill-main
  - optimizer-index
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_optimizer/reference/optimization/gemm-shape-patterns.md#L107-L348
  note: 按 shape 归类的 9 类优化决策、9 步调参顺序与大方向提示（单缓冲、WARP_TILE_M/N、B_SKEW、swizzle、ldg_bsm、非对称预加载、Split-K 等）；决策表与手算例子见正文。
- id: c500-constraints-and-patterns
  kind: doc
  section: C500 约束速查与高频模式
  scope:
    platforms:
    - c500
  evidence:
  - optimizer-index
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_optimizer/reference/index.md#L59-L116
  note: C500 约束速查与高频模式（含 128_512_1124 源文参考值 7.10x→1.44x）；数值为源文报告，无配套日志/环境记录，不是本卡实测。
- id: optimization-loop-and-stop-rules
  kind: doc
  section: 优化循环协议、停止条件与源文冲突
  scope:
    platforms:
    - c500
  evidence:
  - optimizer-skill-main
  - optimizer-readme
  - testgen-skill
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_optimizer/SKILL.md#L102-L225
  note: 优化循环协议：初始化并提交基线、run.sh 500 500 0、trace-report profiling、只改 inc/tmp_use.cuh、每轮 commit、连续 3 次改进<5% 重 profile；停止条件含 runtime_ratio≤0.5 与同句“在 cuBLAS 10%以内”的源文口径冲突。
- id: vllm-step02-shape-link
  kind: code
  section: 与 vLLM step2 的 shape 筛选/模板演进边界
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - step02-gen
  - step02-sort
  - gen-case-skill
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/step02_gen.py#L47-L65
  note: vLLM step2 从 tagged CSV 过滤 mcBLAS 的 mm/addmm 行并按 MxKxN 目录生成单测；本卡与 step2 的 LAYER_BY_KN、模板演进边界及与 harness 的关系见正文。
- id: shape-boundary
  kind: doc
  section: 证据边界与未验证项
  scope:
    platforms:
    - c500
  evidence:
  - shape-patterns
  - optimizer-readme
  - optimizer-skill-main
  locator: gemm_kernel_optimize_assistant/skills/gemm_builtin_optimizer/reference/optimization/gemm-shape-patterns.md#L350-L355
  note: 来源为 gemm_builtin_optimizer 与 step02_gen 静态切片；未运行 GEMM、trace 或 benchmark，源文 ratio 表与 128_512_1124 表无配套日志，只能按来源报告引用。
---
# C500 BF16 MMA GEMM 按 shape 特征的优化 decision playbook 与调参顺序

## 核心结论

- 先按 shape 特征归类（极小矩阵、窄 N 深 K、浅 K、深 K、中等均衡、宽 N、shared 冲突、A 复用强、Split-K）再选特化方向；默认骨架为 256 threads、2×2 warps、`WARP_TILE_M/N=1`、`OFFSET=0` 双缓冲。
- `LOAD_VEC = BK / (THREADS_PER_BLOCK / BM)`；`LOAD_VEC >= 8` 必须使用 int4 宽 load，目标是让 `LOAD_VEC=8`。源文 `128_512_1124` 参考表与同 shape 的 256 线程/BM=32 手算存在参数口径冲突（见正文表下说明），引用前须统一线程/BM。
- 9 步调参顺序、停止条件与源文冲突见下文；源文 ratio 表无配套日志，不能当本卡实测。需要核对 harness 方向/单位时跳转 [gemm-kernel-harness-contract](../../../kernel/shared/guides/gemm-kernel-harness-contract.md)，需要核对 vLLM step2 交接时跳转 [gemm-casegen-ut-contract](../../../inference/vllm/guides/gemm-casegen-ut-contract.md)。

> 本卡汇总 `gemm-shape-patterns.md`（355 行）与 `gemm_builtin_optimizer` SKILL/readme 的决策表、约束与未决口径，面向 C500 BF16 MMA GEMM 的初始搜索空间。

## 特化顺序、决定特征与默认骨架

源文档从一批 `tmp_ori.cuh` / `tmp_use.cuh` 的静态对比中提炼 BF16 MMA GEMM 在 C500 上的经验（`gemm-shape-patterns.md:1-30`）：

- 约定：只总结“哪类 shape 倾向用哪类 kernel 组织”，不写死具体 shape 数值；结论以代码差异为依据，少量标“推断”。
- **七步特化顺序**：
  1. 线程数
  2. warp 布局
  3. `WARP_TILE_M/N`
  4. `BK` 深度
  5. shared memory padding / skew
  6. pipeline 结构
  7. `Split-K`
- **决定方向的特征**（不是绝对 shape）：`M/N/K` 是否都很小、`N` 是否非常窄、`N` 是否非常宽、`K` 是否很浅、A 侧复用是否显著强于 B 侧、当前 block 是否被同步/shared 访问模式拖慢。
- **默认骨架**：`THREADS_PER_BLOCK=256`、`BLOCK_COL_WARPS=2`、`WARP_TILE_M=1`、`WARP_TILE_N=1`、`OFFSET=0`、双缓冲 shared memory。源文说它适合无明显偏科的中等 shape，偏科（极小/窄 N/宽 N/浅 K/shared 冲突）时需专门化。
- **第一波稳定动作**（`:51-67`）：给 shared 加 padding（常见 `OFFSET=8`，少数 `4`）、加 `__launch_bounds__(...)`、重选 `THREADS_PER_BLOCK`；收益可能来自 occupancy 更合适、barrier 压力更低、shared 冲突更少、load/store 组织更合理。
- **宽位安全加载**（`:68-81`）：优化版普遍把加载改成 `int4`（128-bit）与 `longlong2`（64-bit）路径 + `safe`/`direct` 双入口；对齐且完整时走宽 load，边界 tile 补零或 fallback。这条是通用增强项，不是某个 shape 专属。

## BK 与 int4 宽 load 的 LOAD_VEC 规则

源文 `:83-105` 给出硬规则：

- **BK 从 16 增大到 32/64 时，`LOAD_VEC_A` 与 `LOAD_VEC_B` 同步翻倍**；如果不把 scalar load 升级为 int4（128-bit），每线程 load 次数翻倍会直接抵消 BK 增大带来的 barrier 减少收益，甚至倒退。
- 计算式：`LOAD_VEC = BK / (THREADS_PER_BLOCK / BM)`。
- 规则：
  - 当 `LOAD_VEC >= 8` 时，**必须**走 int4 宽 load；
  - A 侧用 `load_global_a_int4_bf16`：一次 int4 加载 8 个 bf16（128-bit），带 16B 对齐检测；B 侧同理；
  - `LOAD_VEC` 不是越大越好：int4 一次覆盖 8 个 bf16；`LOAD_VEC=8` 时每线程只需 1 条 int4 指令，`LOAD_VEC=16` 需 2 条，效果反而不如控制 BK 使 `LOAD_VEC=8`。
- **手算例子**：取 `THREADS_PER_BLOCK=256`、`BM=32`，则 `THREADS_PER_BLOCK / BM = 8`，所以 `LOAD_VEC = BK / 8`：
  - `BK=16` → `LOAD_VEC=2`
  - `BK=32` → `LOAD_VEC=4`
  - `BK=64` → `LOAD_VEC=8`（1 条 int4 覆盖 8 个 bf16）
  - `BK=128` → `LOAD_VEC=16`（2 条 int4，不如 BK=64/LOAD_VEC=8）
  - 反推最佳 BK：`BK = 8 × (THREADS_PER_BLOCK / BM)`；若 `THREADS_PER_BLOCK=256, BM=64`，则 `THREADS_PER_BLOCK/BM=4`，最佳 `BK=32`。
  - 若 `BM` 或线程数变化（例如 128 线程、BM=32 → 4 threads/row），要让 `LOAD_VEC=8` 需 `BK=32`；先算这个再调 BK。
- **源文参考表**（shape `128_512_1124`，精确表已在既有 [double-buffering](double-buffering.md) 卡记录，不重复整表）：

| 配置 | BK | load 方式 | LOAD_VEC | ratio（源文） |
|---|---:|---|---:|---:|
| 基线 | 16 | scalar | 4 | 7.10× |
| BK=32 scalar | 32 | scalar | 8 | 2.88× |
| BK=64 scalar | 64 | scalar | 16 | 5.91×（倒退） |
| BK=64 int4 | 64 | int4 | 8 | 1.44× |

**口径冲突说明**：源表未列线程数与 BM；按 `LOAD_VEC = BK / (THREADS_PER_BLOCK / BM)` 反推，表中基线 `BK=16 → LOAD_VEC=4` 隐含 `THREADS_PER_BLOCK / BM = 4`（例如 256 线程、BM=64），而源文 `:205` 对同一 shape 举例写 `256 threads, BM=32 → LOAD_VEC = BK / 8`（与上文手算一致）。两处参数不一致，不能把表值直接套到 BM=32 的算例，引用前需按实际线程数/BM 重算。

源文未附该表的运行环境、设备/编译器版本、基线库 cuBLAS 版本与日志，按源文来源报告（source-reported）对待，不是本卡实测；引用时保留“同一环境才能比较”的未决条件。

## 九类 shape 决策、调参顺序与大方向提示

源文 `:107-348` 的经验（均为静态对比结论，适合作为初始搜索空间）：

| Shape 特征 | 优先尝试 | 关键理由/边界 |
|---|---|---|
| 极小矩阵（M/N/K 都不大） | 降 `THREADS_PER_BLOCK`（可到单 warp 或近似单 warp）、`BLOCK_COL_WARPS` 压小（可到 1）、适当增大 BK 减少 K-loop、保留 MMA 主路径但简化组织 | 最大问题常是启动/同步/调度开销，不是算力不足；若增大 block 反而时延上升，优先试单 warp block |
| 窄 N、深 K | `BLOCK_COL_WARPS` 压到 1 或较小、高而窄 block、保持 BN 小并提高 BM、评估 Split-K | N 向并行天然不足，N 向加 warp 常浪费；当 N 的 tile 宽度接近一个 MMA tile 且 K 工作无法并行消化时优先怀疑 Split-K |
| 浅 K（单阶段可覆盖） | 增大 `K_TILE_STEPS`、让 BK=32/64、比较双缓冲与单缓冲、某些场景直接去掉 async pipeline | 不是所有 kernel 都需要深 pipeline；更大 BK 若已吃下主要工作，单缓冲更直接 |
| 深 K（如 ≥512） | 先上 int4 宽 load，再把 BK 推到 `LOAD_VEC=8` 对应最大值；保持 `WARP_TILE_M=WARP_TILE_N=1`；`K_TILE_STEPS=BK/WMMA_K`；`BLOCK_COL_WARPS=2` 保持 grid 规模 | barrier 次数是主要敌人；BK 16→32→64 把 barrier 减半再减半，但 BK 增大使 LOAD_VEC 翻倍，必须先上 int4；`WARP_TILE` 不建议超过 1×1（寄存器压力） |
| 中等偏大但不极端 | `THREADS_PER_BLOCK` 128 与 256 并列测、配 `__launch_bounds__(128)`、BM/BN 保守、必要时小幅增 BK | 资源平衡问题，不是越大 block 越好 |
| 宽 N | 增加 `BLOCK_COL_WARPS`、增大 BN、让 `WARP_TILE_N` 或 `WARP_TILE_M` 至少一个 >1、必要时提高线程数 | 资源更该投 N 向吞吐，而不是只堆 M |
| 宽 tile 下 shared 冲突 | 先查 `OFFSET`，仍不理想再对 B 单独 `B_SKEW`（让 B 的 shared stride 大于 `BN+OFFSET`） | OFFSET 是通用 padding；B_SKEW 更激进，通常只在宽 tile 与宽 N 方向值得引入 |
| A 侧复用明显强于 B | 先把多个 K-step 的 A fragments 预加载到寄存器，MMA 主循环按步加载 B，减少 A 在 shared 的重复读取 | 不对称优化：“A 更值得缓存，B 更值得流式推进” |
| 需要 Split-K | 增加 `grid.z`、沿 K 切 slice、每 block 只处理部分 K 累加 | 不是通用优化，而是平面并行度不够时的补偿 |

**简化决策表**（`:322-334`）与 **9 步调参顺序**（`:336-348`）：

1. `THREADS_PER_BLOCK`
2. `BLOCK_COL_WARPS`
3. `WARP_TILE_M/N`
4. `K_TILE_STEPS` / `BK`
5. `OFFSET`
6. `B_SKEW`
7. 单缓冲 / 双缓冲切换
8. `Split-K`
9. A/B 不对称预加载

**大方向提示表**（`SKILL.md:191-203`，源文强调“提示而非强制清单，只尝试 profiling 证据支持的方向”）：

| 大方向 | 改动量 | 何时优先 |
|---|---|---|
| 单缓冲 | 删代码 | 浅 K（BK 已覆盖大部分 K） |
| `WARP_TILE_M/N > 1` | fragment 翻倍 | 宽 N 或需提高 per-warp 计算 |
| B 侧独立 skew | 加一个 offset 常量 | 扩大 BN 后 B 侧 conflict 明显 |
| Swizzle | 改 shared mem 地址计算 | Bank conflict 持续高位 |
| ldg_bsm（GVM→BSM 直通） | 换 builtin | 寄存器压力大、spill 明显 |
| 非对称预加载 | 改 MMA 主循环数据流 | A 侧复用显著强于 B |
| Split-K | 全新 grid.z + 归约 kernel | 窄 N 深 K，平面并行度不够 |

## C500 约束速查与高频模式

源 `reference/index.md:59-116` 的速查（与既有硬件卡一致，本卡只转述）：

| 项目 | 值 |
|---|---|
| Warp Size | 64 |
| Max Threads/Block | 1024 |
| Max Warps/AP | 32 |
| Shared Memory/AP | 64 KB |
| L2 Cache Line | 128 B |
| GVM Buffer | ≤12 条安全，13–16 拥堵，≥17 严重堵塞 |
| BSM Buffer | 16 条 |

三个实战判断：

- Block 规模通常至少覆盖 8 个 Warp，才更容易把 4 个 PEU 喂满。
- 先判断算力受限还是带宽受限，再决定做 MMA/流水线还是先做访存重排。
- 如果汇编出现 `ldp` / `stp` 或明显 `.local` 访问，先排查 Private Memory。

高频模式 → 资料：向量化访存（数据连续且对齐）、Block/SM Tiling（Block 内数据复用）、线程粗化（单线程工作量过小）、双缓冲（K-loop 可做稳定流水）、Predicated Load（边界 tile 不规整）、调度约束（汇编 pipeline 气泡）。源文档还给出阅读路径：A 初次接触、B 已有慢 kernel、C 写 BF16/MMA 版本。这些是源文档的阅读索引，具体硬件事实与冲突以 `metax/hardware` 卡为准。

## 优化循环协议、停止条件与源文冲突

### 循环（`SKILL.md:102-203`）

- 输入：`M_N_K`、容器名、`WORK_DIR` 等（源文件含 SSH 账号/密码、主机、本地路径示例，本卡不复制）。
- 基线验证：执行 `bash run.sh 500 500 0`，输出应含 `<time_cublas>`、`<time_macabuiltin>`、`<runtime_ratio>`、`<precision>True</precision>`；必须编译成功、precision True 且三项可解析，否则停止并报告原因，不进入 trace-report。
- 基线后调用外部 `trace-report` skill 做 profiling；每次迭代：
  1. 只改 `inc/tmp_use.cuh`；
  2. 跑 `bash run.sh 500 500 0`；
  3. 解析 `<time_macabuiltin>` 与 `<runtime_ratio>`；
  4. 向 `ITERATIONS.md` 追加假设/结果/分析；
  5. 强制 `git commit`（每次语义修改独立提交；禁止连续多次修改只提交一次、禁止复用旧 benchmark、禁止只改 ITERATIONS 不提交；bench 与 commit 之间不 profiling/不读文件）。
- **停滞处理**：连续 3 次迭代改进 <5% 时重新调用 `trace-report`（使用新的 run 目录），再读诊断报告与大方向表；若调参反复无突破，从大方向表选与瓶颈匹配的方向，尝试后无论成败都重新 benchmark 并记录。
- **停止条件**：
  1. 达成目标：原文写 `runtime_ratio ≤ 0.5 (在 cuBLAS 10%以内)`；
  2. 有证据的停滞：30 次迭代无改进 + profiling 显示已达物理极限；
  3. 方向耗尽：`ITERATIONS.md` 记录 30+ 个不同方向。
- **最终 HEAD**：读 ITERATIONS 找最佳迭代；若最佳≠最新，`git checkout <最佳sha> -- inc/tmp_use.cuh`，重跑 `run.sh 500 500 0`，提交 `[final]`。

### 源文冲突与坑

- **停止目标口径冲突**：`runtime_ratio = MACA Builtin 耗时 / 参考基线耗时`，若 <1 表示更快；`≤0.5` 意味着耗时约为基线一半（约 2× 加速），而同句括号写“在 cuBLAS 10%以内”通常应接近 0.9–1.1。源文两者字面不一致，本卡不替它选边，落地前向源维护者确认阈值定义。
- **停滞阈值漂移**：`readme.md:87` 写“连续改进 <5% 时重新 profiling”，`SKILL.md:186` 写“连续 3 次迭代改进 <5% 时重新调用 trace-report”；两处表述不同。
- **readme 比值表**：`readme.md:62-78` 定义 `runtime_ratio = MACA Builtin 耗时 / cuBLAS 耗时, <1 表示快于 cuBLAS`；列出 11 行 ratio 0.66–1.98（最小为 5000_128_32=0.66；示例 1500_256_40=0.68、64_64_64=0.69、128_512_1124=1.06、300_5000_256=1.98），标注模型 `deepseek-v4-pro`。源仓无配套日志/环境/编译器版本，只能当 source-reported/unverified-measured，不是本卡实测，也不能推到其他 shape。表内列名 `cuBLAS` 是源文指标名（参考基线库），本卡不据此推断其他厂商行为。
- **testgen 约束**（`gemm_builtin_testgen/SKILL.md:17-43`）：按 `M_N_K` 复制整套 `64_64_64` 模板到固定工作区；只改 `src/tmp_test.cu` 中 `main()` 的 `ResultStruct result = test_bf16gemm(...)` 三个整数为 M,N,K；不要擅自改 `run.sh`、`Makefile`、`inc/tmp_use.cuh`、`inc/tmp_ori.cuh`（除非为新目录修路径）；在容器中跑 `bash run.sh 10 100 0`，能编译并输出 `<time_cublas>`、`<time_macabuiltin>`、`<runtime_ratio>`、`<precision>` 才算完成。源文中的固定绝对路径与容器名是环境特定值，本卡不记录。
- **敏感信息**：源 SKILL/readme 含账号、密码、主机与本地路径；本卡已全部剔除，只保留流程与约束。

## 与 vLLM step2 的 shape 筛选/模板演进边界

- **分清来源**：355 行的 shape 决策、`LOAD_VEC`/`B_SKEW`、9 步调参和 C500 约束速查来自 `gemm_kernel_optimize_assistant` 的 `gemm_builtin_optimizer` 参考页；**不是** vLLM `gemm-gen-case` 的内容。
- vLLM step2（`step02_gen.py:47-65,125-140`）只做：
  - CSV 过滤（`aten::mm/addmm`、`backend==mcBLAS`、gpu 名含 gemm/gemv 且排除 elementwiseadd）；
  - 按 `(kernel,M,N,K,phase)` 聚合、`count` 累加、`mcblas_us` 取最大 `dur_avg`、按 `(-count,K,N,M)` 排序；
  - `LAYER_BY_KN` 硬编码 Qwen2.5-1.5B 五组映射（未知回落 `gemm_{K}x{N}`）；
  - 复制单一 `scripts/template/`、替换 `__M__/__N__/__K__`、写 `.meta`。
- `gemm-gen-case/SKILL.md:12` 的演进方向：未来改成按 GEMM 类别/dtype/tn 布局/tile 形态维护模板库并按算子特征选模板，保持 `.meta`/产物目录与下游交接契约不变；目前尚未实现，不要把本卡的 shape 决策表当作 step2 自动选模板逻辑。
- 交接细节与方向相反问题见 [gemm-casegen-ut-contract](../../../inference/vllm/guides/gemm-casegen-ut-contract.md)、[gemm-kernel-harness-contract](../../../kernel/shared/guides/gemm-kernel-harness-contract.md)、[vllm-gemm-optimization-loop](../../../kernel/shared/guides/vllm-gemm-optimization-loop.md)。

## 证据边界与未验证项

- 全部来源：`metax_agent4kernel_all-master` 的 `gemm_kernel_optimize_assistant` 与 `vllm_e2e/gemm/.../step02_gen.py` 切片，登记于 `sources/evidence/agent4kernel-gemm/manifest.tsv`。
- 源文档自述限制：静态代码对比总结“最终留下来的特化方向”，适合指导初始搜索空间，不等价于替代 profiling；真实最优配置仍以具体 shape 的 trace 和 benchmark 为准。
- 本仓未运行 GEMM、trace 或 benchmark；`128_512_1124` 表、readme 的 ratio 表、示例 `M=10/K=1536` 等数值均无配套日志，不构成本卡实测；端口/路径/凭据类敏感字段未复制。
- 与既有卡：`double-buffering` 已记录 128_512_1124 的相同数值；本卡保留决策与手算规则并互相链接，避免重复维护。

## 相关卡与参考

- [double-buffering](double-buffering.md)
- [software-pipeline](software-pipeline.md)
- [swizzling](swizzling.md)
- [split-k](split-k.md)
- [shared-memory-tiling](shared-memory-tiling.md)
- [vectorized-loads](vectorized-loads.md)
- [thread-coarsening](thread-coarsening.md)
- [mctlass-optimization-map](mctlass-optimization-map.md)
- [c500](../../../metax/hardware/guides/c500.md)
- [operator-template-maca-builtin-bf16-gemm](../../../kernel/shared/examples/operator-template-maca-builtin-bf16-gemm.md)
- [gemm-casegen-ut-contract](../../../inference/vllm/guides/gemm-casegen-ut-contract.md)
- [gemm-kernel-harness-contract](../../../kernel/shared/guides/gemm-kernel-harness-contract.md)
- 辅助说明（非源仓原文、未被 manifest 观测，不作为技术依据）：[sources/evidence/agent4kernel-gemm/README.md](../../../../sources/evidence/agent4kernel-gemm/README.md)
