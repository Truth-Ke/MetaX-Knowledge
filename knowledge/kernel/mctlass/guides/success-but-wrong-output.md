---
type: Guide
title: mcTlass 返回成功却输出没变：静默空操作与精度检查
description: C500/SDK 3.8.2.6 上 mcTlass 编译并 launch 成功但 C/D 未变、部分错或尾块写坏的分层排查；哨兵、参考对比、阈值陷阱与可手算的向量尾块反例。
tags:
- task.debugging
- task.validation
- topic.precision
- topic.operators
- topic.debugging
- topic.compilation
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: wiki-authoring
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-authoring-guide.md#L1-L848
  locator: wiki/api/mctlass-authoring-guide.md
  role: reference
- key: wiki-dense-example
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-example-dense-gemm.md#L1-L464
  locator: wiki/api/mctlass-example-dense-gemm.md
  role: example
- key: wiki-device-gemm
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-device-gemm.md#L1-L1779
  locator: wiki/api/mctlass-device-gemm.md
  role: reference
- key: wiki-contiguous
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-ex-contiguous-grouped-gemm.md#L1-L550
  locator: wiki/api/mctlass-ex-contiguous-grouped-gemm.md
  role: reference
- key: wiki-masked
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-ex-masked-grouped-gemm.md#L1-L506
  locator: wiki/api/mctlass-ex-masked-grouped-gemm.md
  role: reference
- key: wiki-threadblock
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-threadblock-mma.md#L1-L2311
  locator: wiki/api/mctlass-threadblock-mma.md
  role: reference
- key: wiki-silent
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/silent-no-launch.md#L1-L94
  locator: wiki/patterns/silent-no-launch.md
  role: reference
- key: sdk-env
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md
  role: constraint
- key: mismatch-experiment
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-mctlass-base-gemm-mismatch.md#L1-L56
  locator: sources/experiments/exp-c500-mctlass-base-gemm-mismatch.md
  role: evidence
- key: mismatch-artifact
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/examples/mctlass/base_gemm_mismatch/results.txt#L1-L15
  locator: artifacts/examples/mctlass/base_gemm_mismatch/results.txt
  role: evidence
- key: mismatch-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/examples/mctlass/base_gemm_mismatch/README.md#L1-L20
  locator: artifacts/examples/mctlass/base_gemm_mismatch/README.md
  role: evidence
- key: dense-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/examples/mctlass/dense_gemm_c500_authoring/README.md#L1-L277
  locator: artifacts/examples/mctlass/dense_gemm_c500_authoring/README.md
  role: evidence
- key: dense-results
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/examples/mctlass/dense_gemm_c500_authoring/results.txt#L1-L135
  locator: artifacts/examples/mctlass/dense_gemm_c500_authoring/results.txt
  role: evidence
aliases:
- mctlass-success-no-output
- mctlass-silent-noop
- mctlass-output-unchanged
- mctlass-precision-check
- mcTlass 返回成功但输出没变
- mcTlass 输出没变
- mcTlass 精度检查
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
constraints:
- Status::kSuccess, can_implement==kSuccess and a successful launch only mean the launch was accepted; they do not prove that an MMA or epilogue specialization executed and finished writing correct values.
- Per the fixed old Wiki audit of SDK 3.8.2.6 headers, unmatched tile/layout/dtype in the SDK-only Maca* template families (MacaMmaMultistage, MacaEpilogueNormalDirectStore, MacaGroupMmaMultistage, MacaGroupGemmEpilogueDirectStore, contiguous/masked grouped Maca primaries) selects empty primary Mma or epilogue templates; output may stay stale or expose uninitialized accumulators. Generic MmaMultistage primary is recorded as a complete generic implementation, not a stub. This is a recorded header-audit conclusion, not an offline re-read or a blanket rule for every SDK/template.
- run() returning success only enqueues work; synchronize the stream/device and check the returned sync status before concluding C/D is unchanged (asynchronous execution or a sync error can look like an untouched buffer).
- The one-group BF16/FP16 MacaGemmGrouped path requires N%4==0 and K%8==0 because its epilogue uses 4-element stores and mainloop uses 8-element loads gated on the first element; can_implement does not check this.
- Check the full output against a CPU reference, including tail rows/columns and max_rel near zeros; a 0.05 max_abs threshold accepts known-wrong tail shapes.
claims:
- id: symptom-classes
  kind: doc
  section: 症状分层：没写、没算、算错、越界
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - wiki-authoring
  - wiki-contiguous
  - wiki-masked
  - wiki-threadblock
  - mismatch-artifact
  locator: wiki/api/mctlass-authoring-guide.md#L430-L452; wiki/api/mctlass-ex-contiguous-grouped-gemm.md#L293-L372; wiki/api/mctlass-ex-masked-grouped-gemm.md#L316-L343; wiki/api/mctlass-threadblock-mma.md#L702-L779
  note: 区分四类（均基于固定旧 Wiki 对 SDK 3.8.2.6 headers/旧 artifact 的记录）：C/D 哨兵原样（记录中的空 epilogue/空 primary、未支持 shape 不写）；垃圾值（记录中 MMA 未实现但 epilogue 匹配写入未初始化 accum）；局部错（旧 Base device::Gemm C[0,0] diff=1e-6 而 C[1,1] diff=-0.019606）；尾块错/越界（guard 前 N=130/134、K=132 exit 0 PASS 但尾列尾块错，K=127 trap sync=700）。contiguous/masked 非匹配实例化按旧 Wiki 记录同样不写 C。另：未同步完成或同步失败也会让 C/D 看似未变，需先同步再判空操作。
- id: noop-layers
  kind: code
  section: 为什么会返回成功却没结果
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - wiki-authoring
  - wiki-device-gemm
  - wiki-dense-example
  - wiki-silent
  - wiki-threadblock
  - mismatch-experiment
  locator: wiki/api/mctlass-authoring-guide.md#L49-L92,L430-L452,L631-L647; wiki/api/mctlass-device-gemm.md#L535-L580; wiki/api/mctlass-threadblock-mma.md#L702-L779
  note: 旧 Wiki 对 SDK 3.8.2.6 headers 记录的三层静默机制：MacaGemmUniversal::can_implement 只检查 problem_size 对齐，MacaGemmGrouped::can_implement 无条件 kSuccess、update 为 no-op、run 不检查 launch error；SDK-only MacaMmaMultistage/MacaEpilogueNormalDirectStore/MacaGroupMmaMultistage/MacaGroupGemmEpilogueDirectStore primary 记录为空，MacaMmaTensorOp::operator() 为空；MMA 空但 epilogue 匹配时写入未初始化 accum 而非保持旧值。旧 Wiki 同时注明 generic MmaMultistage primary 是完整通用实现而非空 stub、public 2.20.2 无 MacaMmaTensorOp 且其 DefaultMmaTensorOp 活跃。这些机制仅对应所记 SDK/特化，不外推其他 SDK。
- id: hand-tail
  kind: doc
  section: 可手算的布局与边界反例
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - dense-readme
  - dense-results
  - wiki-dense-example
  locator: artifacts/examples/mctlass/dense_gemm_c500_authoring/README.md#L200-L214; artifacts/examples/mctlass/dense_gemm_c500_authoring/results.txt#L104-L116
  note: N=134 时 4 元素向量写最后一组从列 132 开始写 132..135，越过行尾写入下一行列 0,1（predicate 只看首列 132<134）；K=132 时 8 元素加载从 k=128 读 128..135，k=132..135 落到下一行，结果 max_abs=0.0216098 但仍 PASS；K=127 触发 memory violation sync=700。以上为旧 Wiki 在移除 shape guard 后记录的同 kernel 反例，示例本身以 exit 6 拒绝这些 shape。
- id: precision-flow
  kind: doc
  section: 精度检查与哨兵流程
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - wiki-authoring
  - dense-readme
  - dense-results
  - mismatch-artifact
  - mismatch-readme
  locator: wiki/api/mctlass-authoring-guide.md#L515-L552; artifacts/examples/mctlass/base_gemm_mismatch/results.txt#L9-L15
  note: 先预填 C/D 哨兵（0xFF/NaN/唯一模式），调用后先同步 stream/device 并检查同步错误，再与 FP32 CPU 参考全元素比较并看 max_abs、rmse、max_rel 与尾行列；Base negative lab 的 C[0,0] diff=1e-06 但 max_rel=156.508、C[1,1] diff=-0.019606；dense 成功例 FP16 256^3 max_abs=1.52215e-05/rmse=4.73522e-06，BF16 256^3 max_abs=0.000112534/rmse=3.74205e-05；不可只用 0.05 的 max_abs 阈值，否则会放过 N=134 max_abs=0.0485994 的尾块错误。
- id: bounded-cause-and-fix
  kind: doc
  section: 修复与停止条件
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - mismatch-experiment
  - wiki-dense-example
  - dense-readme
  - dense-results
  locator: sources/experiments/exp-c500-mctlass-base-gemm-mismatch.md#L42-L51; artifacts/examples/mctlass/dense_gemm_c500_authoring/README.md#L49-L113
  note: 旧 Wiki 记录中 Base device::Gemm 负向实验不可当参考实现；对安装 SDK 3.8.2.6 的记录路径可改用单 group MacaGemmGrouped 或 MCTlassEx/消费者验证 kernel（其他 SDK/配置需按实际头文件核对），加 N%4/K%8 shape guard、编译期特化断言、D 哨兵与同步后全量参考比对；dense device::Gemm 在该历史 C500 环境的 -O2/-O3 构造段错误与 -O0 条件需记录，不能用 Status::kSuccess 停止排查。
---
# mcTlass 返回成功却输出没变：静默空操作与精度检查

在 C500 / MACA 3.8.2.6 的历史记录与旧 Wiki 头文件审计范围内，`mxcc` 编译通过、`can_implement()` / `initialize()` / `run()` 返回 0，并不代表 C/D 被正确写入。本页按症状分层，给出先查什么、如何用哨兵与参考对比证明，以及两个可手算的尾块反例。接口怎么选见 [接口选取、构建版本与特化核验](interface-selection-build.md)。

## 症状分层：没写、没算、算错、越界

| 症状 | 典型来源 | 判别动作 |
|---|---|---|
| 调用刚返回时 C/D 没变或只改了一部分 | `run()` 仅入队，kernel 尚未完成；或同步失败/看错 stream | **先同步 stream/device 并检查 sync 错误，再读 C/D**；同步后哨兵仍原样才判空操作 |
| 同步后 C/D 仍完全没变（哨兵原样） | 按旧 Wiki 记录：SDK-only `Maca*` 模板族（`MacaMmaMultistage` 等）在 shape/layout/dtype 未命中特化时选中空 primary Mma/空 epilogue；contiguous/masked grouped 非支持 shape 同样不写 C。注意 generic `MmaMultistage` 的 primary 是完整通用实现而非空 stub | 预填哨兵；同步后核对特化断言与 `nm`；核对 grouped 元数据 |
| C/D 变成垃圾/NaN | 按旧 Wiki 记录：MMA 未实现但 epilogue 匹配，写入未初始化 accumulator；或输出缓冲未初始化 | 哨兵先填已知 pattern；检查 setup 与同步 |
| 局部正确、其他元素错 | 旧 Base `device::Gemm` 实验 C[0,0] diff `1e-06` 而 C[1,1] diff `-0.019606`、C[2,2] diff `+0.009597` | 全元素参考对比，不只看 C[0,0] |
| 尾列/尾 K 错但 exit 0 PASS | 4 元素 epilogue store / 8 元素 mainloop load 只按首元素做 predicate | 检查 N%4、K%8 与尾行列切片 |
| memory violation / trap `sync=700` | 未 guard 的越界读/写（如 K=127） | 加上 shape guard 前先复算尾块 |

## 为什么会返回成功却没结果

旧 Wiki 对 SDK 3.8.2.6 headers 的审计记录给出三层独立机制（以下为固定记录，不是所有 SDK/模板的通则）：

1. **校验层不检查特化**：记录中 `kernel::MacaGemmUniversal::can_implement` 只检查 `problem_size` 对齐；`MacaGemmGrouped::can_implement` 无条件返回 `kSuccess`，`MacaGemmGroupedBase::update` 是返回 `kSuccess` 的空操作，`run()` 的错误检查被注释。`can_implement == kSuccess` 不是 shape/tile/dtype 合法性证明。
2. **primary 模板为空（仅限记录中的 SDK-only `Maca*` 族）**：旧 Wiki 记录不匹配时回退到 SDK-only `MacaMmaMultistage` / `MacaEpilogueNormalDirectStore` / `MacaGroupMmaMultistage` / `MacaGroupGemmEpilogueDirectStore` 的 primary，`operator()` 为空；在本机 SDK 3.8.2.6 中经 `MacaDefaultMmaTensorOp` 的 generic `device::Gemm` 路径记录为走到空的 `MacaMmaTensorOp::operator()`。旧 Wiki 同时注明：generic `MmaMultistage` 的 primary 是**完整通用实现而非空 stub**；public 2.20.2 没有 `MacaMmaTensorOp`，其 `DefaultMmaTensorOp` 是活跃路径；其他 SDK/特化需核对。按该记录，命中的空 Maca primary 会启动、不计算、不存储，`run()` 返回 `kSuccess`。
3. **一半匹配更隐蔽**：记录中 MMA shape 未支持但 epilogue shape 匹配时，epilogue 会存储未初始化的 accumulator，表现为垃圾值而不是旧缓冲；contiguous/masked grouped 的未支持实例化按记录编译为空 primary Mma + 空 epilogue，C 完全不变。

Base `device::Gemm` 的根因要写清边界：旧 Wiki 公开记录为“与选中未实现/部分特化一致”，**没有用反汇编证明**；不能外推到 public 2.20.2 或其他 SDK/配置。见 [静默不启动与空操作路径](../../shared/runbooks/silent-no-launch.md)。

## 可手算的布局与边界反例

### 反例 A：4 元素 epilogue store 的 N 尾块

C 为 row-major `(M,N)`、元素 2 字节；`LinearCombination<Element,4,...>` 每次存 4 个连续元素，predicate 只检查该向量首列是否小于 N。

取 `N=134, M=K=128`：
- 每行需要 `ceil(134/4)=34` 个向量；
- 最后一组从列 `33*4=132` 开始，覆盖列 `132,133,134,135`；
- 首列 `132 < 134` 使 store 通过，但线性地址 `(r*N+c)` 下，偏移 `132,133` 是 `C[0][132]`、`C[0][133]`，偏移 `134,135` 已经是 `C[1][0]`、`C[1][1]`——下一行的前两列被覆盖。
- 旧 Wiki 记录移除 guard 后：`N=134` 得 `max_abs=0.0485994`、`rmse=0.00141481`、`exit 0 (PASS, wrong tail columns)`；`N=130` 得 `max_abs=0.034407`。示例现以 `N%4==0` guard 在启动前返回 exit 6。

### 反例 B：8 元素 mainloop load 的 K 尾块

A 为 row-major `(M,K)`，B 存储 `(N,K)` row-major；mainloop 每次发 8 元素（128-bit）load，predicate 只看向量首元素。

取 `K=132`：`132 = 16*8 + 4`，最后一组从 `k=128` 读取 `k=128..135`；`k=132..135` 越过本行落到下一行 `k=0..3`，把相邻行数据乘进累加，而不是零填充。旧 Wiki 记录 `K=132` 得 `max_abs=0.0216098`、`rmse=0.00779363`、`exit 0 (PASS; K%8!=0)`。更糟的 `K=127`（`15*8+7`）触发 GPU memory violation：`sync=700`、exit 5。示例现以 `K%8==0` guard 拒绝。

注意两个“PASS”都在 `max_abs < 0.05` 下通过，说明单一宽松阈值不可靠；B 布局错位的手算反例见 [接口选取卡](interface-selection-build.md)。

## 精度检查与哨兵流程

按顺序执行，每一步覆盖不同的静默失败：

1. **输出哨兵 + 先同步**：启动前把 C/D 填成 `0xFF`、NaN 或每元素唯一 pattern。`run()` 返回后先对调用 stream/device 做显式同步并检查 sync 状态，再读 C/D：未同步就看到的“没变/部分变”可能是异步未完成；同步失败（如 `sync=700`）不能靠 print 的 PASS 掩盖。同步且无错后原样不变时，优先检查空 epilogue/空 primary、指针或元数据错误；只改一部分时，优先检查尾块、边界或缺失 block；最终根因须结合特化断言、元数据与全量参考判断，不能只凭哨兵原样下结论。
2. **CPU 参考**：按逻辑契约计算 `C[r,n] = Σ_k A[r,k] * B_store[n,k]`（TN；FP32 累加），不要用被测 kernel 的结果反推参考。dense `kernel::MacaGemmUniversal` 只写 `ptr_C`、不读 `ptr_D`；grouped 路径把结果写入 D（C 仅在 `beta != 0` 时作为 source 读取），D 必须是真输出；`alpha=1,beta=0` 的示例可传同一 C/D 指针。
3. **全量指标**：同时看 `max_abs`、`rmse`、`max_rel` 与逐行/逐列/尾部切片。旧 Base 实验 `C[0,0]` 只差 `0.000001`，但 `C[1,1]` 差 `-0.019606`、`max_abs=0.0554119`、`rmse=0.0173312`、`max_rel=156.508`；只看首元素或只看绝对阈值都会漏。正确路径的历史量级可作参考：FP16 256³ `max_abs=1.52215e-05`、`rmse=4.73522e-06`；BF16 256³ `max_abs=0.000112534`、`rmse=3.74205e-05`；FP16 128×132×128 `max_abs=1.4931e-05`、128×136×136 `max_abs=7.01658e-06`。
4. **状态与同步分开记录**：记录 `can_implement`、`initialize`、`run`、`mcDeviceSynchronize` 返回值；`run()` 成功只说明提交成功。
5. **编译期定位特化**：dense 用 `static_assert(Mma::kSmemSize > 0)`；grouped 仅对已知 `MacaSpecialTag == true` 的特化断言；其他情况以同步后的 D 哨兵为准。
6. **优化级别异常也要记**：旧 Base `device::Gemm` 在该历史 C500 环境 `-O2/-O3` 下构造函数段错误、`-O0` 才过；单 group `MacaGemmGrouped` 示例记录的构建命令是 `-O2`。不要把前者的“能启动”当作可用路径，也不要把这些优化级别观察外推到其他环境。

## 修复与停止条件

- **换到有真实特化的路径（旧 Wiki/artifact 记录的 SDK 3.8.2.6 C500 路径）**：dense BF16/FP16 → `device::MacaGemmGrouped`（`problem_count=1`，`128x128x128` TN）；dense INT8/W8A16/W4A16 → `MacaGemmUniversalAdapter`；Python 契约匹配现成算子 → `mctlassEx`。其他 SDK、public 2.20.2 或其他特化需按实际头文件核对；参考 [dense 示例卡](../apis/mctlass-example-dense-gemm.md) 与 [authoring guide](../apis/mctlass-authoring-guide.md)。
- **补齐调用方 guard**：对单 group 128x128x128 FP16/BF16 在启动前检查 `N%4==0 && K%8==0`；其他特化按对应 shape 约束检查，不能依赖 `can_implement`。
- **停止条件**：同步后哨兵仍未变、`C[0,0]` 对而其他元素错、同步返回 700、或只有编译/启动成功而没有参考数值对比时，不得宣称正确；先定位是否空特化、布局/尾块或元数据错误（grouped 见 [grouped 元数据卡](grouped-metadata.md)）。
- **根因表述**：可写“与未实现/部分特化一致”，不要写成已证明的数学 bug 或硬件缺陷；同步完成前不判断“没写”。

## 适用范围

- 覆盖范围：固定旧 Wiki 记录（Base negative lab 2026-11-30；dense artifact 2026-12-03，C500/MACA 3.8.2.6）中的 SDK-only `Maca*` primary/部分特化、校验层行为、可手算尾块反例，以及哨兵与参考对比流程。
- 不在覆盖内：C550/C600、其他 dtype/layout/优化级别或 SDK 版本、性能/吞吐数据；本页数值来自固定 artifact，未重新运行。SDK 3.8.2.6 专有 headers 未随仓分发，行级审计来自旧 Wiki 固定记录。
- Base `device::Gemm` 负向实验的根因未用反汇编证明，结论限定于所记 SDK/配置；其他特化与优化级别未覆盖。mctlassEx Python 路径与自定义 binding 的 torch 对照不在覆盖范围。
- 相关卡：[mcTlass dense GEMM example](../apis/mctlass-example-dense-gemm.md)、[MCTlassEx contiguous grouped GEMM](../apis/contiguous-grouped-gemm.md)、[MCTlassEx masked grouped GEMM](../apis/mctlass-ex-masked-grouped-gemm.md)、[静默错误答案](../../shared/runbooks/silent-wrong-answer.md)、[向量访问边界故障](../../shared/runbooks/vector-access-boundary-fault.md)。
