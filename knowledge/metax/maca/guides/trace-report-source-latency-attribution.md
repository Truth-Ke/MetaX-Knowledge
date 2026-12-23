---
type: Guide
title: trace-report source-latency 源码行归因：lineinfo binary、固定 cycle 建模、coverage/Actionability 与严格质量门
description: trace-report 的 source-latency 后处理：ENABLE_SOURCE_LATENCY=true 严格输入（MACA_SOURCE_FILE、带 -lineinfo --kernel-probe 0 的 MACA_LINEINFO_BINARY、MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD、MACA_OBJDUMP_BIN/LLVM_OBJDUMP_BIN，PF-019..021/TGT-007/008）；CycleTrace line/code + lineinfo objdump 回映射源码行；无 latency 事件固定 cost（MTE Transcendental 16、普通 MTE 4、STE 4、ARRIVE 4、LDU 64、SNOP 4、MMA 16；wrapped latency >=2^63 排除）与手算示例；输出 md/csv/json 与 % total/% mapped、coverage、Actionability 阈值 70%/30%；TR-REP-004 报告门禁、usecase 逐用例归因（TR-WF-009/010）及反例。
tags:
- task.optimization
- task.debugging
- task.validation
- topic.tooling
- topic.performance
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: sl-doc-boundary
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/10-source-latency.md#L14-L56
- key: sl-doc-inputs
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/10-source-latency.md#L57-L101
- key: sl-doc-output
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/10-source-latency.md#L102-L148
- key: preflight-sl-fields
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/00-preflight.md#L71-L79
- key: preflight-sl-rules
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/00-preflight.md#L126-L157
- key: collection-sl-switch
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/02-collection.md#L336-L348
- key: errors-sl-pf
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L345-L381
- key: errors-sl-tgt
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L500-L523
- key: errors-sl-col
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L932-L963
- key: errors-sl-rep
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L1213-L1228
- key: errors-code-sl
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/errors.py#L27-L43
- key: errors-code-rep
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/errors.py#L88-L89
- key: sl-code-model
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/source_latency.py#L22-L37
- key: sl-code-cycles
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/source_latency.py#L259-L313
- key: sl-code-output
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/source_latency.py#L600-L790
- key: metrics-sl-summary
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/metrics.py#L310-L367
- key: render-sl
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/render.py#L177-L295
- key: render-next-edit
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/render.py#L663-L690
- key: report-check-sl
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/report_check.py#L76-L106
- key: env-sl-run
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report_env.py#L484-L559
- key: env-sl-usecase
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report_env.py#L650-L734
- key: usecase-metric-boundary
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/13-usecase-split.md#L207-L228
- key: analysis-overlay
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/04-analysis-dimensions.md#L202-L239
- key: playbook-overlay
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/06-diagnosis-playbook.md#L140-L170
- key: template-sl
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/07-report-template.md#L195-L234
- key: llm-sl
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/08-llm-followup-diagnosis.md#L112-L116
aliases:
- trace-report source-latency
- source-latency attribution
- TR-REP-004
- MACA_LINEINFO_BINARY
- lineinfo 源码行归因
platforms:
- c500
claims:
- id: source-latency-strict-inputs
  kind: doc
  section: 严格开关与输入
  scope:
    platforms:
    - c500
  evidence:
  - sl-doc-boundary
  - preflight-sl-fields
  - preflight-sl-rules
  - collection-sl-switch
  - errors-sl-pf
  - errors-sl-tgt
  - errors-code-sl
  locator: metax_atomic_skills/skills/trace-report/references/10-source-latency.md#L14-L32
  note: ENABLE_SOURCE_LATENCY=false（默认）时 source-latency 不属于三工具 profile 成功质量门，MACA_SOURCE_FILE/MACA_LINEINFO_BINARY/MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD/MACA_OBJDUMP_BIN/MACA_LLVM_OBJDUMP_BIN 可暂存且不做目标文件/可执行性校验。ENABLE_SOURCE_LATENCY=true 时属于 collect-run 强制后处理质量门，失败必须非零：MACA_SOURCE_FILE 必填且目标 REMOTE_WORKDIR 存在（PF-019/TGT-007），MACA_LINEINFO_BINARY 必填且目标存在、为单个 binary 路径不含运行参数（PF-019/TGT-007），MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD 可选但非空须为合法 shell-style argv 且在目标可运行（PF-020/TGT-008），为空则运行期 CycleTrace 回退执行 MACA_LINEINFO_BINARY 并自动追加运行期 --kernel-probe；MACA_OBJDUMP_BIN、MACA_LLVM_OBJDUMP_BIN（空则从 MACA_OBJDUMP_BIN 同目录派生 llvm-objdump）在 true 时检查可执行（PF-021）；MACA_OBJDUMP_ARGS 非空须为合法 shell-style argv，默认 --source --print-code，仅手工调试保留，标准 source-latency 路径固定使用 mxobjdump --extract-elf。采集分工：mcTracer/mcProfiler 仍用 OP_EXEC_CMD；只有 CycleTrace 执行 lineinfo 命令并追加运行期 --kernel-probe；后处理使用 MACA_LINEINFO_BINARY 提取 device ELF 和行号。Preflight 只检查存在/可执行与命令可运行，不反推 binary 编译 flags 是否真的含 -lineinfo --kernel-probe 0；workflow 不自动重编译目标程序。注意
    MACA_OBJDUMP_BIN 只控制后处理 --extract-elf，不能修 cycle-trace-ng --kernel-probe plugin 内部 mxobjdump 查找（TR-COL-015）；plugin 加载失败是 TR-COL-014（详见 trace-report-troubleshooting）。
- id: lineinfo-binary-and-objdump
  kind: doc
  section: Lineinfo binary 编译要求与手工输入变体
  scope:
    platforms:
    - c500
  evidence:
  - sl-doc-boundary
  - sl-doc-inputs
  - preflight-sl-rules
  locator: metax_atomic_skills/skills/trace-report/references/10-source-latency.md#L33-L56
  note: MACA_LINEINFO_BINARY 不是普通性能采集 binary：应与目标 kernel 等价源码、宏、优化级别和 workload，并在 kernel compile flags 同时加入 `-lineinfo`（保留 device ELF 到源码 file:line 映射）与编译期 `--kernel-probe 0`（生成与 cycle-trace-ng --kernel-probe 配对的 kernel-probe 兼容 binary）。编译期 --kernel-probe 0 不等同采集脚本追加的运行期 --kernel-probe，启用 source-latency 时两者必须配对；运行参数放 MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD。默认输入：primary CycleTrace JSON `<run-dir>/artifacts/c-trace_output_dpc_<CYCLE_TRACE_DPC_ID>.json`，缺失回退 `<run-dir>/c-trace_output_dpc_<...>.json`；binary 被复制为 `<run-dir>/artifacts/lineinfo/lineinfo_binary` 并生成 `lineinfo_binary.*.out` 与 `binary_lineinfo_objdump.txt`；kernel entry label 默认 MAIN_0；kernel-probe linked object 默认 `<run-dir>/_kernelprobe_replication_0.link.o`，回退 `<run-dir>/artifacts/_kernelprobe_replication_0.link.o`。kernel-probe 可能在 REMOTE_WORKDIR 根生成 `<cycle-exec-basename>.[0-9]*.out`（如 test_maca_lineinfo.0.out），它不是标准后处理输入（标准用 artifacts/lineinfo/lineinfo_binary.*.out），标准采集在当前 CycleTrace 阶段失败或整次成功时清理该根目录临时文件。手工输入变体：--device-elf 复用已提取
    device ELF；--lineinfo-objdump 复用已有 line-numbers objdump；--kernelprobe-link-obj 复用 linked object（用默认/此 object 时通过 MACA_LLVM_OBJDUMP_BIN 或派生 llvm-objdump 生成 artifacts/lineinfo/kernelprobe_link_lineinfo_objdump.txt）。手工路径仍可独立运行 trace_profile_pipeline.py source-latency 调试，但需经 trace_report_env.py --config ... run -- 进入目标环境；不属于 collect-run 默认严格路径。
- id: attribution-model
  kind: code
  section: 归因模型与手算示例
  scope:
    platforms:
    - c500
  evidence:
  - sl-doc-output
  - sl-code-model
  - sl-code-cycles
  - analysis-overlay
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/source_latency.py#L259-L313
  note: 建模顺序（_modeled_instruction_cycles）：(1) args 有 latency(cycles) 且可 int 且 < WRAPPED_LATENCY_MIN=1<<63 → 使用该值，kind=latency(cycles)；(2) >=1<<63 视为 wrapped latency 事件，不计入模型总数但计入 coverage.wrapped_latency_records_excluded，kind=wrapped_latency_excluded；(3) 无 latency 时按固定 cost：cat=MTE 且 name=Transcendental Function 为 16 cycles（MTE_transcendental_fixed_cycles），更优先于通用 MTE；mnemonic 为 snop 为 4 cycles（SNOP_fixed_cycles，先于 cat 判断）；否则按 cat：MTE=4、STE=4、ARRIVE=4、LDU=64、MMA=16（<CAT>_fixed_cycles）；没有固定 cost 的类别（如 BSM/GLOBAL 等，除非带有效 latency）返回 None，不计入 modeled totals 而列入 coverage.unmodeled_no_fixed_cycle_events。**不得把原始 dur=4 当通用真实 latency**。映射：读取 CycleTrace 指令事件，读取 JSON 的 line/code（含 filtered objdump 行号与 asm 文本），用该 filtered line 匹配 lineinfo objdump 的 instruction line，再通过 -lineinfo device ELF objdump / llvm-objdump --line-numbers 的源码 file:line 回到用户源码；同一条源码语句展开为多条 asm 时把映射指令 cycles 汇总到该源码行。若定位落到 runtime header，报表标记 attribution mode，并在控制语句 header 后的 intrinsic 场景尝试归到下一条源码语句。未映射原因：json_line_not_in_lineinfo_objdump（事件有
    JSON line/code 但不在所选 lineinfo objdump entry，可能属于 wrapper/probe/runtime/另一 entry 范围或 line mapper 不匹配）、missing_json_line_or_lineinfo_inputs（无可用 JSON line/code 或 lineinfo objdump 映射表不可用）、no_user_source_loc（映射到 asm 但未解析为请求用户源文件）；这些事件计入全局 modeled events/cycles，但不计入 source-line mapped 与源码行表。手算示意（非实测）：2 个 MTE Transcendental=32 cycles，3 个普通 MTE=12 cycles，1 个 snop（STE）=4 cycles，1 个 LDU=64 cycles，1 个 MMA=16 cycles，1 个带 latency(cycles)=25 的指令=25 cycles，另 1 个 latency=2^63 的 wrapped 事件被排除、1 个无 latency 的 GLOBAL 事件 unmodeled；raw_modeled_events=9（2+3+1+1+1+1，wrapped 与 unmodeled 不计入），raw_modeled_cycles=32+12+4+64+16+25=153。若其中 120 cycles 成功映射到用户源码行，则 mapped cycle share=120/153≈78.43%，某源码行独占 60 cycles 时 % total=60/153≈39.22%、% mapped=60/120=50.00%。
- id: output-coverage-actionability
  kind: code
  section: 输出、覆盖率与 Actionability
  scope:
    platforms:
    - c500
  evidence:
  - sl-doc-output
  - sl-code-model
  - sl-code-output
  - metrics-sl-summary
  - render-sl
  - render-next-edit
  - template-sl
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/source_latency.py#L600-L790
  note: '输出文件：analysis/source_latency_<tag>.md（人工报表，30 行 top 表；每行 mapped asm 明细最多 3 条，完整在 CSV/JSON）、.csv（全部源码行粒度，含 pct total/mapped 4 位小数、latency/MTE/MTE Trans/STE/ARRIVE/LDU/SNOP/MMA 分项、top instruction、mapping modes、asm addresses 等）、.json（inputs、coverage、source_lines 前 100、top_modeled_instructions 前 100、modeled_unmapped_examples）。coverage 字段：wrapped_latency_records_excluded、wrapped_latency_threshold=2^63、trace_events_total、trace_events_with_line_code、lineinfo_entry_instructions、modeled_cycle_costs、raw_modeled_events/cycles、modeled_source_mapped_events/cycles 及 event/cycle share pct、modeled_cycle_kinds、modeled_mapping_modes、modeled_unmapped_reasons、modeled_adjustment_reasons、unmodeled_no_fixed_cycle_events。百分比定义：% total = 该源码行 modeled cycles / 全部 raw_modeled_cycles（保守全局占比）；% mapped = 该源码行 modeled cycles / 成功映射源码行的 modeled cycles（适合在已解释行间排序，排除未映射部分）。metrics.load_source_latency_summary 把 summary 压进 metrics_all：available、json/markdown/csv 路径、inputs 子集、coverage 子集、source_lines 前 10、top_modeled_instructions
    前 10；当环境变量 TRACE_REPORT_REQUIRE_SOURCE_LATENCY_SUMMARY=1（strict，refresh-report 设置）时 summary 缺失/不可解析/非 object 直接抛错，否则返回 {"available": false}。报告渲染（render.py）：coverage 摘要格式 mapped cycles=<mapped>/<raw> (<pct>), mapped events=<mapped>/<raw> (<pct>)；Actionability 按 mapped cycle share：无 top source line → no source lines were attributed；>=70% → high，can guide the first source-level edit target；>=30% → medium，can rank candidate source lines but aggregate metrics still choose the diagnosis direction；<30% → low，only a localization hint because most modeled cycles did not map to user source。报告 3.8 节表列 rank/file:line/% total/% mapped/modeled cycles/events/top instruction/source text，并注明百分比是 modeled attribution 非完整 wall-clock stall share；3.7/边界节说明仅有限 CycleTrace event-timeline 代理与 aggregate balance，不支持完整 per-PC stall hotspot 或逐 warp stall reason。Next Concrete Edit 有 top source line 时给 File 行并提示从 top lines 开始、编辑后确认识别映射；无时只按 aggregate 诊断并声明缺源码行归因。04 维度要求先看 coverage 再看 top line，top line 与 aggregate bound
    一致才提升 Next Concrete Edit 定位，不一致则保留为定位线索、不改变主瓶颈分类；coverage 低/空行/未映射高时不得编造源码行热点。'
- id: report-gates-and-usecase
  kind: doc
  section: 报告门禁与 usecase 边界
  scope:
    platforms:
    - c500
  evidence:
  - report-check-sl
  - errors-sl-rep
  - errors-code-rep
  - env-sl-run
  - env-sl-usecase
  - usecase-metric-boundary
  - llm-sl
  - template-sl
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/report_check.py#L76-L106
  note: collect-run 严格阶段（env 实现）：collect 后执行 source-latency（命令带 --run-dir/--tag/--source MACA_SOURCE_FILE/--binary MACA_LINEINFO_BINARY/--cycle-dpc-id/--objdump-bin MACA_OBJDUMP_BIN，可选 --llvm-objdump-bin），要求 analysis/source_latency_<tag>.md/.csv/.json 存在非空，否则阶段失败 TR-WF-005，日志 logs/source-latency.log；随后 refresh-report 以 `TRACE_REPORT_REQUIRE_SOURCE_LATENCY_SUMMARY=1` 重跑 analyze（未启用时跳过），失败 TR-WF-006，日志 logs/refresh-report.log。report_check（TR-REP-004）要求：三个文件存在；metrics_all.source_latency.available=true；coverage 是 object；coverage.raw_modeled_cycles>0；REPORT 含标记 `### 3.8 Source-Line Attribution`、`Coverage:`、`Actionability:`、`Percentages are modeled CycleTrace/asm attribution`、`Source-latency top line`、`source_latency_<tag>.md/.csv/.json`；若 source_lines 为空，REPORT 须含 `no source lines were attributed`；若非空，REPORT 须含 `Top instruction`。任一不满足抛错并可由 errors.py 映射 TR-REP-004。Usecase：主报告是 aggregate；启用 source-latency 且 split-usecases 生成 usecase reports 时，collect-run 在 split 后逐个对派生 usecase 的 CycleTrace 运行 source-latency（--run-dir
    usecase 目录、--tag usecase tag、--cycle-json usecase/c-trace_output_dpc_<primary>.json、相同 source/binary/objdump/dpc），输出到 usecases/usecase_XXX/analysis/ 并以 strict 模式刷新 usecase 报告；失败映射 TR-WF-009（source-latency）或 TR-WF-010（refresh）。父级 analysis/source_latency_<tag>.* 是 aggregate，多 usecase/occurrence 时可能混合，不能直接当某个单 usecase 源码行热点；只有 per-usecase source-latency 产物才能作单 usecase 源码行 edit target，缺失写边界而非用父级替代。LLM 第 9 章（08）：基础报告含 3.8 时必须检查并在推理链使用 top source line、coverage、top instruction 及其是否支持 aggregate bound；coverage 低/未映射未建模占比高/top line 与 bound 不一致时必须写 confidence boundary；不得把 modeled attribution 改写成完整 wall-clock stall share、per-PC stall hotspot 或逐 warp stall reason（可引用 top modeled instruction 作源码行证据）。
- id: source-latency-failures
  kind: doc
  section: 失败与反例
  scope:
    platforms:
    - c500
  evidence:
  - sl-doc-boundary
  - sl-doc-inputs
  - errors-sl-pf
  - errors-sl-tgt
  - errors-sl-col
  - errors-sl-rep
  - analysis-overlay
  - playbook-overlay
  locator: metax_atomic_skills/skills/trace-report/references/10-source-latency.md#L85-L101
  note: 失败/反例：(1) 把普通性能采集 binary 当 MACA_LINEINFO_BINARY：Preflight 只查存在，不会发现缺 -lineinfo 或编译期 --kernel-probe 0；后处理会提取失败/无行号，源码行归因不可用，只能报指令级热点和 coverage 边界；应重新按相同 flags 加 `-lineinfo --kernel-probe 0` 编译（运行参数放 MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD）并检查 TR-WF-005/source-latency.log。(2) 只设运行期 --kernel-probe 没设编译期 --kernel-probe 0：配对失败，kernel-probe 无可用 mapping/lineinfo。(3) 混淆 plugin 错误与后处理 objdump 错误：TR-COL-014（plugin 加载失败，退出 0 也可能硬失败）与 TR-COL-015（plugin 内部 mxobjdump --list-elf 127）分别涉及 CYCLE_TRACE_BIN 对应 share/cycle-trace 与 plugin 期望 mxgpu_llvm bin 目录的软链；按排错卡在目标管理员确认授权与路径后处理（会修改目标安装目录，不直接照抄命令）；改 MACA_OBJDUMP_BIN 不能修 plugin（见 trace-report-troubleshooting）。(4) 把 workdir 根 `<cycle-exec-basename>.[0-9]*.out` 当标准输入：标准只读 artifacts/lineinfo/lineinfo_binary.*.out 与 binary_lineinfo_objdump.txt。(5) 用 dur=4 当真实周期：CycleTrace 不记真实延迟，source-latency 只对无 latency 事件按固定 cost 建模（MTE 4/Transcendental 16/STE 4/ARRIVE 4/LDU 64/SNOP 4/MMA 16），wrapped latency(>=2^63) 被排除，无固定 cost 类别列入 unmodeled 不混入 totals。(6) 把 % total 与
    % mapped 混用：% mapped 分母小，易夸大排序；正式报告两者都列并说明分母，coverage 低（<30% mapped）只作定位提示，无 top source line 时 Actionability 明确不给源码行 edit target。(7) 把 modeled attribution 写成 wall-clock 占比或完整 per-PC/per-warp stall：不允许；不能从低 coverage、未映射或未建模事件编造源码行热点；top line 与 aggregate bound 不一致时不改主瓶颈分类。(8) 多 usecase run 直接拿父级 source_latency_* 当单 usecase 热点：不允许；检查 usecase_XXX/analysis/source_latency_* 是否生成；失败按 TR-WF-009/010 排查；缺失写边界。(9) 报告刷新失败/遗漏：TR-REP-004 会因缺标记、raw_modeled_cycles=0、无 top instruction 或无 no source lines 降级声明而失败；修复阶段后重跑 collect-run 或刷新报告，不手改 REPORT 绕过。
gaps: []
---
## 直接结论

- source-latency 是 CycleTrace/asm 的 modeled attribution：有有效 `latency(cycles)` 用采样值，否则按固定 cost 建模（MTE Transcendental 16、其他 MTE/STE/ARRIVE/SNOP 4、LDU 64、MMA 16；wrapped `>=2^63` 排除），不是 wall-clock stall share。
- 输出 md/csv/json 与 summary：`% total` 分母为全部 modeled cycles，`% mapped` 分母为已映射 modeled cycles；mapped cycle share 低时只作定位提示，无 top line 时不给源码行 edit target；严格阶段由报告质量门校验 summary 与标记。
- 需要核对报告质量门/父 usecase 职责时跳转 [profiling-report-evidence-contract](../../../kernel/shared/guides/profiling-report-evidence-contract.md)；需要看 kernel filter 与 usecase 拆分时跳转 [trace-report-kernel-filter-and-usecase-split](trace-report-kernel-filter-and-usecase-split.md)。

## 严格开关与输入

| 开关/字段 | 默认 | 约束与行为 |
|---|---|---|
| `ENABLE_SOURCE_LATENCY` | `false` | `true` 时 source-latency 属于 `collect-run` 强制后处理质量门，失败必须非零；`false` 时不属于三工具质量门 |
| `MACA_SOURCE_FILE` | 空 | `true` 时必填，必须在目标 `REMOTE_WORKDIR` 存在，用于读取源码行文本与匹配用户源文件；缺失 TR-PF-019 / TR-TGT-007 |
| `MACA_LINEINFO_BINARY` | 空 | `true` 时必填，必须是目标存在的**单个 binary 路径**（不承载运行参数），按 `-lineinfo --kernel-probe 0` 编译；缺失 TR-PF-019 / TR-TGT-007 |
| `MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD` | 空 | 可选；非空须为合法 shell-style argv 且目标可执行（TR-PF-020 / TR-TGT-008）；为空时 CycleTrace 运行期回退执行 `MACA_LINEINFO_BINARY`，仍自动追加运行期 `--kernel-probe` |
| `MACA_OBJDUMP_BIN` | `/opt/maca/restricted/Tools/mxgpu_llvm/bin/mxobjdump` | 后处理用 `mxobjdump --extract-elf` 提取 device ELF；`true` 时检查可执行（TR-PF-021） |
| `MACA_LLVM_OBJDUMP_BIN` | 空 | 为空时从 `MACA_OBJDUMP_BIN` 同目录派生 `llvm-objdump`，用于 `--line-numbers --disassemble`；`true` 时检查可执行 |
| `MACA_OBJDUMP_ARGS` | `--source --print-code` | 仅手工调试保留；非空须合法 shell-style argv；标准路径固定用 `--extract-elf`，不读此参数 |

**采集分工**（`ENABLE_SOURCE_LATENCY=true`）：mcTracer 与 mcProfiler 仍执行 `OP_EXEC_CMD`；**只有 CycleTrace** 执行 `MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD`（空则回退 `MACA_LINEINFO_BINARY`）并追加运行期 `--kernel-probe`；后处理用 `MACA_LINEINFO_BINARY` 提取 lineinfo。workflow 不会自动重编译目标程序。

**Preflight 边界**：`ENABLE_SOURCE_LATENCY=true` 时 preflight 只检查源文件/binary 存在、lineinfo 命令可运行、objdump 可执行；**不会从 binary 反推编译 flags 是否真含 `-lineinfo --kernel-probe 0`**。`MACA_OBJDUMP_BIN` 只影响 source-latency 后处理，无法修复 `cycle-trace-ng --kernel-probe` plugin 内部 `mxobjdump --list-elf` 路径问题（后者是 TR-COL-015）；plugin 加载失败是 TR-COL-014，两者都属于采集阶段 `logs/cycle-trace-ng.log`，详见 [trace-report-troubleshooting](../../../kernel/shared/runbooks/trace-report-troubleshooting.md)。

## Lineinfo binary 编译要求与手工输入变体

`MACA_LINEINFO_BINARY` 不是普通性能采集 binary：应与目标 kernel **等价源码、宏、优化级别和 workload**，并在 kernel compile flags 中同时加入：

- `-lineinfo`：保留 device ELF 到源码 `file:line` 的映射；
- 编译期 `--kernel-probe 0`：生成与 `cycle-trace-ng --kernel-probe` 配对的 kernel-probe 兼容 binary。

编译期 `--kernel-probe 0` 与采集脚本追加的运行期 `--kernel-probe` 是两回事，启用 source-latency 时两者必须配对。运行参数放 `MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD`。示意 Makefile 片段：

```make
test_maca_lineinfo: $(objs)
	$(maca_cc) $(CFLAG) $(include) -lineinfo --kernel-probe 0 $^ -o test_maca_lineinfo $(LIBS)
```

**默认输入位置**：

- primary CycleTrace JSON：`<run-dir>/artifacts/c-trace_output_dpc_<CYCLE_TRACE_DPC_ID>.json`，缺失回退 `<run-dir>/c-trace_output_dpc_<...>.json`。
- lineinfo binary：`--binary "$MACA_LINEINFO_BINARY"`；复制到 `<run-dir>/artifacts/lineinfo/lineinfo_binary`，并生成 `lineinfo_binary.*.out` 与 `binary_lineinfo_objdump.txt`（`artifacts/lineinfo/` 下）。
- kernel entry label 默认 `MAIN_0`。
- kernel-probe linked object：默认 `<run-dir>/_kernelprobe_replication_0.link.o`，缺失回退 `<run-dir>/artifacts/_kernelprobe_replication_0.link.o`。
- kernel-probe workdir 临时文件：`cycle-trace-ng --kernel-probe` 可能在 `$REMOTE_WORKDIR` 根生成 `<cycle-exec-basename>.[0-9]*.out`（如 `test_maca_lineinfo.0.out`）。**它不是标准后处理输入**（标准用 `artifacts/lineinfo/lineinfo_binary.*.out`）；标准采集在当前 CycleTrace 阶段失败或整次成功时清理该根目录文件。

**手工输入变体**（独立 `trace_profile_pipeline.py source-latency` 调试，需经 `trace_report_env.py --config "$ACTIVE_CONFIG" run -- ...` 在目标环境执行；不属于 `collect-run` 默认严格路径）：

| 输入 | 用途 |
|---|---|
| `--device-elf` | 已有提取好的 device ELF，跳过 `mxobjdump --extract-elf` |
| `--lineinfo-objdump` | 已有 line-number objdump 文本，直接复核源码行映射 |
| `--kernelprobe-link-obj` | 复用 `cycle-trace-ng --kernel-probe` 生成的 linked object；使用它或默认 linked object 时，经 `MACA_LLVM_OBJDUMP_BIN` 或派生 `llvm-objdump` 生成 `artifacts/lineinfo/kernelprobe_link_lineinfo_objdump.txt` |

若最终 binary 无法提取 device ELF、未按 `-lineinfo --kernel-probe 0` 编译、无 linked object、CycleTrace JSON 没有可用 `line/code`，或 objdump 没有 `-lineinfo` 行号：源码行 cycle attribution 不可用，只能报告指令级热点与 coverage 边界。

## 归因模型与手算示例

### 事件 cycle 建模（`_modeled_instruction_cycles`）

1. CycleTrace 事件 args 含可转 int 的 `latency(cycles)` 且 `< 1<<63` → 使用采样值，kind=`latency(cycles)`。
2. `latency(cycles) >= 1<<63`（`WRAPPED_LATENCY_MIN`）→ wrapped latency 事件：**排除**，计入 `coverage.wrapped_latency_records_excluded` 与 `wrapped_latency_threshold`，kind=`wrapped_latency_excluded`。
3. 无有效 latency 时按固定 cost（按下表优先级）：
   - `cat=MTE` 且 `name=Transcendental Function` → 16 cycles（`MTE_transcendental_fixed_cycles`），优先于通用 MTE；
   - mnemonic 为 `snop` → 4 cycles（`SNOP_fixed_cycles`），先于 cat 判断；
   - 否则按 `cat`：MTE=4、STE=4、ARRIVE=4、LDU=64、MMA=16（`<CAT>_fixed_cycles`）。
4. 没有固定 cost 的类别（如 BSM、GLOBAL 等，除非带有效 `latency(cycles)`）→ 返回 None，不计入 modeled totals，列入 `coverage.unmodeled_no_fixed_cycle_events`。

> 不要把原始 `dur=4` 当通用真实 latency；`dur=4` 是 issue slot 计数，不是执行周期。建模只基于 CycleTrace + asm，不使用 mcProfiler。

### 指令 → 源码行映射

1. 读取 CycleTrace 指令事件及 JSON 的 `line/code`（filtered objdump 行号与 asm 文本）。
2. 用 JSON filtered line 匹配 lineinfo objdump 中的 instruction line。
3. 通过 `-lineinfo` device ELF objdump / `llvm-objdump --line-numbers` 得到的源码 `file:line` 回到用户源码。
4. 若定位落到 runtime header，报表标记 attribution mode，并在控制语句 header 后的 intrinsic 场景尝试归到下一条源码语句。
5. 一条源码语句展开成多条 asm 指令时，所有映射指令 cycles 汇总到该源码行。

**未映射原因**（`modeled_unmapped_reasons`）：

| reason | 含义 |
|---|---|
| `json_line_not_in_lineinfo_objdump` | 事件有 JSON `line/code`，但该 filtered line 不在所选 lineinfo objdump entry；通常属于 wrapper/probe/runtime、另一 entry 范围或 line mapper 不匹配 |
| `missing_json_line_or_lineinfo_inputs` | 事件缺可用 JSON `line/code`，或 lineinfo objdump 映射表不可用 |
| `no_user_source_loc` | 已映射到 asm，但 lineinfo 位置未解析为请求的用户源文件 |

这些事件计入全局 modeled events/cycles，但**不计入** source-line mapped events/cycles 与源码行表。

### 手算示例（示意数字，非实测）

| 事件 | 数量 | 建模 cycles |
|---|---:|---:|
| MTE Transcendental Function（无 latency） | 2 | 2×16 = 32 |
| 普通 MTE（无 latency） | 3 | 3×4 = 12 |
| STE + snop mnemonic（无 latency） | 1 | 1×4 = 4 |
| LDU（无 latency） | 1 | 1×64 = 64 |
| MMA（无 latency） | 1 | 1×16 = 16 |
| 带有效 `latency(cycles)=25` | 1 | 25 |
| `latency(cycles)=2^63`（wrapped） | 1 | 排除（计 wrapped=1） |
| 无 latency 的 GLOBAL 事件 | 1 | 不计入，列入 unmodeled |

- 建模事件数 `raw_modeled_events = 2+3+1+1+1+1 = 9`；wrapped 与 GLOBAL 事件不计入 modeled events/cycles。
- `raw_modeled_cycles = 32+12+4+64+16+25 = 153`。
- 若其中 120 cycles 成功映射到用户源码行：`mapped cycle share = 120/153 ≈ 78.43%`（Actionability 判 high，≥70%）。
- 某源码行独占 60 mapped cycles：`% total = 60/153 ≈ 39.22%`；`% mapped = 60/120 = 50.00%`。

## 输出、覆盖率与 Actionability

### 文件与字段

| 产物 | 内容 |
|---|---|
| `analysis/source_latency_<tag>.md` | 人工报表：Inputs、Coverage、统一源码行表（top 30；每行 mapped asm 明细最多 3 条，其余写 “… (N more in CSV/JSON)”）、Method And Boundaries |
| `analysis/source_latency_<tag>.csv` | 全部源码行：rank、source_path、source_line、source_text、modeled cycles、pct_total（4 位小数）、pct_mapped、events、max_cycles、latency/MTE/MTE Trans/STE/ARRIVE/LDU/SNOP/MMA 分项、top modeled instruction（events/max/total cycles）、asm_instruction_breakdown、cycle_kinds、cats、asm_addresses（最多 8）、mapping_modes |
| `analysis/source_latency_<tag>.json` | `inputs`（cycle_trace_json/source/entry_label/objdump bin/llvm bin/binary/device_elf/kernelprobe_link_obj/lineinfo_device_elf/lineinfo_objdump/lineinfo_input_kind）、`coverage`、`source_lines`（前 100）、`top_modeled_instructions`（前 100）、`modeled_unmapped_examples` |
| `artifacts/lineinfo/lineinfo_binary`、`lineinfo_binary.*.out`、`binary_lineinfo_objdump.txt` | 复制/提取/反汇编中间产物 |

`coverage` 关键字段：`wrapped_latency_records_excluded`、`wrapped_latency_threshold`（`9223372036854775808` = 2^63）、`trace_events_total`、`trace_events_with_line_code`、`lineinfo_entry_instructions`、`modeled_cycle_costs`、`raw_modeled_events`、`raw_modeled_cycles`、`modeled_source_mapped_events`、`modeled_source_mapped_cycles`、`modeled_source_mapped_event_share_pct`、`modeled_source_mapped_cycle_share_pct`、`modeled_cycle_kinds`、`modeled_mapping_modes`、`modeled_unmapped_reasons`、`modeled_adjustment_reasons`、`unmodeled_no_fixed_cycle_events`。

`metrics.load_source_latency_summary` 把 JSON 压入 `metrics_all`：`available`、json/markdown/csv 路径、inputs 子集、coverage 子集（字段同上）、`source_lines` 前 10、`top_modeled_instructions` 前 10。环境变量 `TRACE_REPORT_REQUIRE_SOURCE_LATENCY_SUMMARY=1`（strict，`refresh-report` 阶段设置）时 summary 缺失/不可解析/非 object 直接抛错；非 strict 缺文件返回 `{"available": false}`。

### 百分比与 Actionability 阈值

- `% total` = 该源码行 mapped modeled cycles / **全部 modeled cycles**（保守全局占比）。
- `% mapped` = 该源码行 mapped modeled cycles / **成功映射到源码行的 modeled cycles**（用于已解释行之间相对排序，排除了未映射部分，容易显得更大）。

`render.py` 的 `source_latency_actionability` 按 `coverage.modeled_source_mapped_cycle_share_pct` 分级：

| mapped cycle share | 置信度 | 表述/用途 |
|---|---|---|
| 无 top source line | — | `no source lines were attributed`；保持为 coverage 边界，不从中选源码行 edit target |
| `>= 70.0` | high | can guide the first source-level edit target |
| `>= 30.0` 且 `< 70` | medium | can rank candidate source lines, but aggregate metrics still choose the diagnosis direction |
| `< 30.0` | low | only a localization hint because most modeled cycles did not map to user source |

- `boundary_lines` 明确：源码行归因是 CycleTrace/asm modeled attribution，**不是完整 wall-clock stall share**；只有有限 CycleTrace event-timeline 代理和 aggregate balance，不支持完整 per-PC stall hotspot 或逐 warp stall reason；会列出 unmapped reasons 与 unmodeled event 类别。
- 报告 3.8 节表列：rank、`file:line`、`% total`、`% mapped`、modeled cycles、events、top instruction、source text；并声明百分比是 modeled attribution 不是 wall-clock。
- `Next Concrete Edit`：有 top source line 时 `File:` 行给出 `source_path:source_line` 并提示从 top lines 开始、编辑后确认语句仍映射目标 kernel 路径；无 top line 时只按 aggregate 诊断并声明 artifacts 无源码行归因、需外部提供/确认文件。
- 04 维度 overlay：先看 coverage 再看 top source line；top line 的 instruction/category 与 aggregate bound 主信号一致时可提升 Next Concrete Edit 定位置信度；**不一致时保留为定位线索，不改变主瓶颈分类**；coverage 低/空行/unmapped/unmodeled 占比高时不给高置信结论，不得编造源码行热点。

## 报告门禁与 usecase 边界

### collect-run 严格阶段

1. **source-latency 阶段**（`ENABLE_SOURCE_LATENCY=true`）：在目标环境执行 `trace_profile_pipeline.py source-latency --run-dir <run-dir> --tag <tag> --source MACA_SOURCE_FILE --binary MACA_LINEINFO_BINARY --cycle-dpc-id <primary> --objdump-bin MACA_OBJDUMP_BIN`（若设 `MACA_LLVM_OBJDUMP_BIN` 追加 `--llvm-objdump-bin`）；日志 `logs/source-latency.log`。阶段必须产出非空 `analysis/source_latency_<tag>.md/.csv/.json`，否则失败并报阶段码 TR-WF-005（底层原始错误在 log，未必有独立 TR 码）。
2. **refresh-report 阶段**：以 `TRACE_REPORT_REQUIRE_SOURCE_LATENCY_SUMMARY=1` 重跑 `analyze`（未启用 source-latency 时跳过），让 `REPORT_<tag>.md` 吸收 summary 并重新生成 `metrics_all/metrics_key/digest`；失败报 TR-WF-006，日志 `logs/refresh-report.log`。
3. **check-report（TR-REP-004）**：`report_check._require_source_latency` 检查
   - `analysis/source_latency_<tag>.md/.csv/.json` 存在；
   - `metrics_all.source_latency.available is True`；
   - `coverage` 是 JSON object；
   - `coverage.raw_modeled_cycles > 0`；
   - `REPORT` 含：`### 3.8 Source-Line Attribution`、`Coverage:`、`Actionability:`、`Percentages are modeled CycleTrace/asm attribution`、`Source-latency top line`、`source_latency_<tag>.md`、`source_latency_<tag>.csv`、`source_latency_<tag>.json`；
   - 若 `source_lines` 为空：REPORT 必须含 `no source lines were attributed`；
   - 若 `source_lines` 非空：REPORT 必须含 `Top instruction`。

   任一不满足抛错，errors.py 映射 TR-REP-004。

### 多 usecase：逐用例 source-latency

- 父级 `analysis/source_latency_<tag>.*` 使用父级 CycleTrace，是 aggregate source-line attribution；同一目标 kernel 多 usecase/occurrence 时可能混合，**不能直接作为某个单 usecase 的源码行热点**。
- 启用 source-latency 且 `split-usecases` 生成 usecase reports 时，`collect-run` 在拆分后逐个运行：
  `source-latency --run-dir <usecase_dir> --tag <usecase_tag> --cycle-json <usecase_dir>/artifacts/c-trace_output_dpc_<primary>.json --source ... --binary ... --cycle-dpc-id ... --objdump-bin ...`，
  输出到 `usecases/usecase_XXX/analysis/source_latency_*`，随后以 strict 模式 `analyze` 刷新 usecase 报告；
  - source-latency 失败 → 阶段码 TR-WF-009，日志 `logs/source-latency-usecase_XXX.log`；
  - usecase 报告刷新失败 → TR-WF-010，日志 `logs/refresh-report-usecase_XXX.log`；任一失败 `collect-run` 返回非 0。
- 只有 per-usecase source-latency 产物才能作为单 usecase 源码行 edit target；缺失时（旧产物、手工拆分、未启用 source-latency）写成边界，不用父级 aggregate 替代。
- LLM 第 9 章（08-llm-followup-diagnosis）：基础报告含 `### 3.8 Source-Line Attribution` 时，诊断必须检查并在 reasoning chain 中使用 top source line、coverage、top instruction 及其是否支持当前 aggregate bound；coverage 低、unmapped/unmodeled 占比高或 top line 与 aggregate bound 不一致时必须写入 confidence boundary。不得把 source-latency modeled attribution 改写成完整 wall-clock stall share、完整 per-PC stall hotspot 或逐 warp stall reason；可引用 top modeled instruction 作源码行归因证据。

## 失败与反例

1. **普通性能 binary 当 `MACA_LINEINFO_BINARY`**：Preflight 只查存在，不会发现缺 `-lineinfo` 或编译期 `--kernel-probe 0`；后处理会提取失败/无行号，源码行归因不可用，只能报指令级热点与 coverage 边界。修复：按相同源码/宏/优化/workload 加 `-lineinfo --kernel-probe 0` 重编译（运行参数放 `MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD`），再查 `logs/source-latency.log` 与 TR-WF-005。
2. **只有运行期 `--kernel-probe`，没有编译期 `--kernel-probe 0`**：两者不配对，kernel-probe 无可用 mapping；需重新编译。
3. **混淆 plugin 错误与后处理 objdump 错误**：TR-COL-014（plugin 加载失败，`cycle-trace-ng` 返回 0 也可能硬失败）与 TR-COL-015（plugin 内部 `mxobjdump --list-elf` 127）分别涉及 `CYCLE_TRACE_BIN` 对应 `share/cycle-trace` 与 plugin 期望的 mxgpu_llvm bin 目录软链；按排错卡在目标管理员确认授权与路径后处理（会修改目标安装目录，不直接照抄命令）；改 `MACA_OBJDUMP_BIN` 修不了 plugin，只控制后处理 `--extract-elf`。
4. **把 workdir 根 `<cycle-exec-basename>.[0-9]*.out` 当标准输入**：标准只读 `artifacts/lineinfo/lineinfo_binary.*.out` 与 `binary_lineinfo_objdump.txt`；根目录临时文件会被清理。
5. **用 `dur=4` 当真实周期**：CycleTrace 不记真实延迟；建模只按 `latency(cycles)` 或固定 cost（16/4/4/4/64/16）。wrapped `latency(cycles) >= 2^63` 被排除；无固定 cost 类别列入 unmodeled，不混入 modeled totals。
6. **混用 `% total` 与 `% mapped`**：`% mapped` 分母排除未映射部分，数值偏高；报告两者都列并说明分母。mapped cycle share `<30%` 只作 localization hint；无 top source line 时 Actionability 明确不给源码行 edit target。
7. **把 modeled attribution 写成 wall-clock 占比或完整 per-PC/per-warp stall**：禁止；不得从低 coverage、未映射/未建模事件编造源码行热点；top source line 与 aggregate bound 不一致时不改写主瓶颈分类。
8. **多 usecase run 直接拿父级 `source_latency_*` 当单 usecase 热点**：禁止；检查 `usecases/usecase_XXX/analysis/source_latency_*` 是否生成，失败按 TR-WF-009/010 查日志；缺失写边界。
9. **报告刷新遗漏/手改 REPORT 绕过**：TR-REP-004 会因缺标记、`raw_modeled_cycles=0`、缺 `Top instruction` 或缺 `no source lines were attributed` 降级声明而失败；应修复阶段后重跑 collect-run 或刷新报告。

## 相关卡

**何时跳转**：当你要确认报告质量门、marker 或父/子报告职责时，跳到 [profiling-report-evidence-contract](../../../kernel/shared/guides/profiling-report-evidence-contract.md)；当输入来自多 usecase 或 kernel filter 边界时，跳到 [trace-report-kernel-filter-and-usecase-split](trace-report-kernel-filter-and-usecase-split.md)。其余相关主题见下方。

- 排错与错误码：[trace-report-troubleshooting](../../../kernel/shared/runbooks/trace-report-troubleshooting.md)
- kernel filter 与 usecase 拆分：[trace-report-kernel-filter-and-usecase-split](trace-report-kernel-filter-and-usecase-split.md)
- pydpg bulk：[cycle-trace-pydpg-bulk](cycle-trace-pydpg-bulk.md)
- C500 指标字典：[c500-profiler-metrics](c500-profiler-metrics.md)
- 工具链入口：[profiling-toolchain](../../../kernel/shared/guides/profiling-toolchain.md)
- 报告证据契约：[profiling-report-evidence-contract](../../../kernel/shared/guides/profiling-report-evidence-contract.md)
- 瓶颈分诊：[profiling-bottleneck-triage](../../../kernel/shared/runbooks/profiling-bottleneck-triage.md)
