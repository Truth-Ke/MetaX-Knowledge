---
type: Guide
title: torch.profiler trace 到逐算子 CSV 聚合静态契约
description: torch.profiler trace→逐算子 CSV 聚合的固定来源静态源码契约与反例：cpu_op/kernel 关联、合并键、phase 启发式、GEMM 公式/dtype bug、13 条后端正则+其他兜底与大 trace fallback 缺陷。traceEvents 字段与 9 列 CSV schema 是硬件无关的 platforms:any 静态声明；其余范围保持 unknown，不声明设备支持或实测性能。
tags:
- task.validation
- task.optimization
- task.testing
- topic.performance
- topic.tooling
- topic.runtime
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
sources:
- key: getprofiler-json
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L148-L296
- key: getprofiler-merge
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L298-L403
- key: getprofiler-save
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L405-L512
- key: getprofiler-extract
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L515-L660
- key: getprofiler-stream
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L662-L740
- key: getprofiler-main
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L999-L1028
- key: tag-backend
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/tag_backend.py#L50-L200
- key: example-csv
  role: example
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/references/example_profiler_OP_res1_tagged.csv#L1-L26
aliases:
- torch-profiler-op-csv-aggregation
- profiler_OP_res1 聚合
- trace 到 CSV 聚合
- GetProfilerInfo
- op csv aggregation
platforms:
- unknown
- any
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: trace-to-csv-join-merge
  kind: code
  section: traceEvents 到逐算子行的关联与合并契约
  scope:
    platforms: unknown
  evidence:
  - getprofiler-extract
  - getprofiler-merge
  - getprofiler-save
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L542-L660
  note: 只处理 traceEvents 中 cat=='cpu_op' 或 cat=='kernel' 的事件。cpu_op 侧跳过名称含 aten::view/aten::empty/aten::flatten/aten::lift_fresh/aten::as_strided/aten::slice 的噪声 op；收集 args['Input Dims']、args['Input type']、args['External id']，仅当 InputDims 非空时按 str(External id) 存入 cpu_op_list。kernel 侧读取 args['queued']、args['External id']（默认 -1）与 dur，按 str(queued) 存入 gpu_op_list。第二遍遍历 gpu_op_list：若 CLI kernel 过滤为默认 'None' 或核名含该子串；external_id > 0 时用 str(external_id) 直接索引 cpu_op_list 取 cpu_kernel_name/input_dims/input_type（静态缺陷：若对应 cpu_op 被跳过或缺 InputDims，会直接 KeyError，没有缺失回退）；external_id <= 0 时回退到最近一次成功匹配的 last_cpu_op_info，cpu_kernel_name 前缀 'Unknown_' 并复用其 dims/type（若之前没有任何有效 cpu_op 则只打印核名，cpu/dims/type 维持 'Unknow'）。kernel_type 先经有序正则列表判定 fusemoe/gemm，否则 Unknown（顺序上 fusemoe 必须先于 gemm，避免被 gemm 抢占）；但第二遍匹配使用第一遍循环遗留的 name（第一遍最后处理事件名）而非当前 gpu_kernel_name，导致 kernel_type 通常与当前 kernel 无关，进而污染合并键与 GEMM 公式触发。具体正则见 ../../vllm/guides/vllm-gemm-op-profiling-csv.md，本卡不复制。合并键为 (cpu_kernel_name, gpu_kernel_name, input_dims_nested_tuple,
    input_type_tuple, kernel_type_tuple)；normalize_input_dims 把 None 变 []、合法二维整数列表原样保留、一维数值变 [[int]]、混合列表清理后保留，无法处理返回 None 并告警跳过；normalize_input_type 把 None 变 []、list/tuple/set 转字符串列表、单字符串变 [str]。合并结果 count=len(组内记录)，收集 external_ids 与 duration 列表，duration_sum=round(sum,3)、duration_avg=round(duration_sum/len,3)。
- id: csv-output-phase-truncation
  kind: code
  section: CSV 输出列、phase 启发式与截断陷阱
  scope:
    platforms: unknown
  evidence:
  - getprofiler-save
  - example-csv
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L405-L441
  note: 写 CSV 固定表头 9 列：phase, cpu_kernel_name, gpu_kernel_name, input_dims, input_type, count, dur_avg (us), tflops, bandwidth_gbs；input_dims/input_type 以 Python list 的 str() 形式写出；tflops/bandwidth_gbs 非 gemm 保持 -1。文件为空（不存在或 size==0）才写表头；但函数用 open(save_path,'w+') 截断重写，若目标已有非空文件，is_file_empty 为 False 会只写数据不写表头（静态陷阱，ana_shape.sh 以存在即跳过规避）。gpu_kernel_name 写出时统一取 [:88] + '...'（源码无条件追加省略号，即使原名不超过 88 字符也会多出 '...'，下游需要去尾部省略号）。phase 启发式：若第一输入维 input_dims[0] 为空列表则 phase='prefill or decode'；否则若 input_dims[0][0] > 1024 记 prefill，否则 decode。它假设 input_dims[0][0] 是 batch/served token 数（M），因此 M 恰好=1024 的 prefill 步会被误记为 decode（源仓 example_backend_summary 自述），input_dims 为空列表时还会在 input_dims[0] 索引处异常。示例 CSV 行展示 phase=decode/prefill、input_dims 形如 [[1024,1536],[1536,17920],[1024,17920]]、input_type 含 c10::BFloat16、count、dur_avg、tflops/bandwidth=-1 与 backend 列（示例仅来自单模型站点，不可当通用占比）。
- id: gemm-formula-dtype-bug
  kind: code
  section: GEMM FLOPs/bytes 公式与 dtype 字节映射反例
  scope:
    platforms: unknown
  evidence:
  - getprofiler-save
  - example-csv
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L441-L512
  note: 仅当 kernel_type 含 'gemm' 时计算公式，否则 tflops/bandwidth_gbs 保持 -1；但 kernel_type 受 stale name 静态缺陷影响，修复前 tflops/bandwidth_gbs 不可信。维度选择按 cpu_kernel_name：aten::mm 取 dims[0] 为 MK、dims[1] 为 KN、input_type[0] 为输入 dtype、output_type=input_type[2]（若长度>2 否则 input_type[0]）；_C::cutlass_scaled_mm 或 mctlassEx_w8a8_scaled_mm 取 dims[1]/[2]、input_type[1]、output_type=input_type[0]；aten::addmm 取 dims[1]/[2]、input_type[1]、output_type=input_type[5]；aten::bmm 取 dims[0]/[1]、input_type[1]、output_type=input_type[0]；default 取 dims[0]/[1]、input_type[1]、output_type=input_type[0]。若 MK 为 3 维取 B,M,K 且 KN 取 _,_,N；MK 为 2 维取 M,K、B=1、KN 取 _,N；其它长度无保护会解包异常。公式：flops=2*B*M*N*K；total_bytes=B*((M*K+K*N)*input_data_size + (M*N)*output_data_size)；tflops=round(flops/(dur_avg*10**6),3)；bandwidth_gbs=round(total_bytes/(dur_avg*1000),3)；duration_avg=0 未做除零保护。dtype 字节映射（输入）：含 float16/bfloat16→2（源码用 'float16' in lower，bfloat16 因包含 float16 子串命中）、signed char→1、float64→8、float32 或 float→4、未知打印并默认 4。反例 bug（输出映射）：signed char 分支误写 input_data_size=1，float64
    分支误写 input_data_size=8，而非设置 output_data_size，导致输出 dtype 为 signed char/float64 时 output_data_size 可能未定义（UnboundLocalError）且输入字节被篡改；不要把该实现当正确公式源码照抄，应显式按输出 dtype 赋 output_data_size 并区分 bfloat16/float16。
- id: backend-label-aggregation
  kind: code
  section: 有序后端标签与按 phase 耗时汇总
  scope:
    platforms: unknown
  evidence:
  - tag-backend
  - example-csv
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/tag_backend.py#L50-L200
  note: 分类机制（源码机制）：classify(gpu_name, cpu_name) 把 gpu 名与 cpu 名拼成一个字符串，按有序正则列表逐条 search，首个命中即返回对应后端标签，全部未命中返回 '其他'；源文件 RULES 定义 13 条有序正则规则，classify 全部未命中返回 '其他'，即 13 条正则 + 其他兜底；具体平台后端模式见 ../../vllm/guides/vllm-gemm-op-profiling-csv.md，本卡不复制正则。CSV 读取容错：固定列序 HEADER=[phase,cpu_kernel_name,gpu_kernel_name,input_dims,input_type,count,dur_avg (us),tflops,bandwidth_gbs]，列位置 phase=0、cpu=1、gpu=2、count=5、dur=6；首行拼接小写后若含 'dur_avg' 或同时含 'count' 与 'phase' 视为表头跳过，否则提示无表头并按固定列位解析；len(row)<=6 的残缺行跳过；在新 CSV 写 HEADER+['backend'] 表头并逐行追加 backend。汇总：耗时口径严格为 count × dur_avg(us)；解析失败/非正值跳过；按总体与各 phase 分别聚合到 backend，输出 _backend_summary.txt（标题、数据源文件名、口径声明“此 CSV 为算子级，不含 Memcpy 事件”、各表按耗时降序的 总GPU(ms) 与 占比%）。summary 末尾保留 phase 启发式说明与 M=1024 误记提示。
- id: large-trace-recovery-bugs
  kind: code
  section: 大 trace 容错解析与静态缺陷
  scope:
    platforms: unknown
  evidence:
  - getprofiler-json
  - getprofiler-stream
  - getprofiler-main
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L148-L296
  note: '主入口 --json-path/--kernel(默认 ''None'')/--save-path(默认 profiler_OP_res1.csv)，--shape-path 未使用；load_json_with_error_handling 依次尝试：标准 json.load → 读取全文经 fix_json_common_issues（按行统计引号个数为奇数时在行尾补 ''"''；把 '': "True"''→'': true''、'': "False"''→'': false''、'': "None"''/'': "null"''→'': null''）后 json.loads → 可选 json5.load（缺库时提示 pip install）→ load_ndjson（逐行 json.loads 记为 kernel_i）→ 返回 None。主函数成功加载后调用 enhanced_extract_gemm_info（函数名含 gemm 但实际处理所有 kernel 事件），失败时调用 extract_kernels_from_large_file（逐行 brace 缓冲解析对象并调 process_kernel_object）。静态阅读可见 fallback 路径缺陷：extract_info_from_partial_json 引用了未定义的 start_pos 且 current_obj 不会累积；process_kernel_object 使用未定义的变量 name；extract_kernels_from_large_file 只打印计数、未见写 CSV。因此大 trace 修复/流式 fallback 不可盲信，应先小文件验证或修复后再依赖；正常路径仍是完整 JSON 加载后 enhanced_extract_gemm_info。'
- id: aggregation-scope
  kind: doc
  section: 边界与证据
  scope:
    platforms: unknown
  evidence:
  - getprofiler-extract
  - getprofiler-save
  - getprofiler-merge
  - tag-backend
  - example-csv
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L515-L660
  note: 本卡只整理固定源仓脚本中的 trace→逐算子 CSV 聚合契约、公式/阈值/陷阱与有序正则标签机制（静态源码口径，不声明平台/设备支持、实测性能或可运行承诺）；不涵盖 trace 采集协议（见 vLLM / SGLang Torch Profiler 采集卡）、不涵盖 MACA 语义类别模式与平台后端正则表（见 MACA trace 类别分析卡与 vLLM-MetaX 逐算子 CSV profiling 卡）、不涵盖 CSV→GEMM 单测生成契约（见 GEMM step2 单测生成契约卡）。来源为本地源仓，平台范围 unknown；本卡未执行脚本，所有 bug/公式/默认值来自源文件静态阅读与样例 CSV 前 26 行。 新增静态声明 claims（static-trace-event-fields、static-csv-column-schema）为 platforms:any，仅复述 traceEvents 字段与 CSV 列 schema；本 scope claim 及其余 claim/来源范围保持 unknown。
- id: static-trace-event-fields
  kind: declaration
  section: 静态声明：traceEvents 输入字段
  scope:
    platforms: any
  evidence:
  - getprofiler-extract
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L556-L595
  note: 源仓 GetProfilerInfo_FromLargeFile_opt.py 的静态事件读取约定：只处理 cat 为 cpu_op 或 kernel 的事件；cpu_op 读取 args 的 Input Dims、Input type、External id 并以 str(External id) 建键；kernel 读取 args 的 queued、External id（默认 -1）和 dur 并以 str(queued) 建键。本 claim 仅复述固定脚本的 Chrome traceEvents 字段与键约定，与硬件型号、设备能力、类别正则或性能无关。
- id: static-csv-column-schema
  kind: declaration
  section: 静态声明：CSV 9 列字段
  scope:
    platforms: any
  evidence:
  - getprofiler-save
  - tag-backend
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L408-L409; vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/tag_backend.py#L123-L126,L148-L151
  note: 源仓 GetProfilerInfo_FromLargeFile_opt.py 的 save_results 与 tag_backend.py 均固定 9 列顺序：phase、cpu_kernel_name、gpu_kernel_name、input_dims、input_type、count、dur_avg (us)、tflops、bandwidth_gbs；tag_backend.py 在其后追加 backend 列形成 10 列 tagged CSV。本 claim 仅复述脚本静态列 schema 与字段顺序，不涉及公式、解析正确性、硬件型号或性能结论。
---

# torch.profiler trace 到逐算子 CSV 的聚合契约与陷阱

## 核心结论

- 这份参考实现（文件名 `GetProfilerInfo_FromLargeFile_opt.py`，函数名 `enhanced_extract_gemm_info`）名字带 gemm，但实际是**通用 trace→逐算子 CSV 聚合器**：从 `traceEvents` 的 `cpu_op` 与 `kernel` 事件通过 `External id` / `queued` 关联，按 `(cpu名, gpu名, input_dims, input_type, kernel_type)` 合并，统计 `count` 与 `dur_avg`，输出 9 列 CSV；随后 `tag_backend.py` 追加 `backend` 列并汇总各后端耗时。
- 关联核心：cpu_op 收集 `Input Dims`/`Input type`/`External id`；kernel 以 `args["queued"]` 记录发射队列、以 `args["External id"]` 找对应 cpu_op；`external_id <= 0` 时回退到最近一次有效 cpu_op。
- 几个必须知道的坑：phase 启发式只看 `input_dims[0][0] > 1024`（M=1024 误判 decode）；GPU 核名写出时统一 `[:88] + "..."`；GEMM dtype 输出字节映射存在写错变量的 bug；fallback 流式/partial 解析存在未定义变量。本卡把这些作为反例记录，不把它们当正确实现。
- **最关键的静态缺陷**：`kernel_type` 正则在第二遍匹配时用了第一遍循环遗留的 `name` 变量，而不是当前 `gpu_kernel_name`；因此 `kernel_type` 通常与当前 kernel 无关，并同时污染合并键与 `if "gemm" in kernel_type` 公式触发，修复前 `tflops`/`bandwidth_gbs` 不可信。
- 读法建议：若还没采集 trace，先读 [vLLM / SGLang Torch Profiler 采集](../../shared/guides/torch-profiler-capture-vllm-sglang.md)；若已有 trace 需要先按语义类别聚合或做时间线分析，跳转 [torch.profiler Chrome trace 离线分析](../../shared/guides/torch-profiler-trace-analysis.md)；若目标是平台相关的 MACA CSV 采集、13 条后端标签正则 + 其他兜底或 BLAS 日志路线，跳转 [vLLM-MetaX 逐算子 CSV profiling](../../vllm/guides/vllm-gemm-op-profiling-csv.md)；若拿到 CSV 后要生成 GEMM 单测，跳转 [GEMM step2 单测生成契约](../../vllm/guides/gemm-casegen-ut-contract.md)。

## traceEvents 到逐算子行的关联与合并契约

- 事件过滤：只处理 `cat == "cpu_op"` 与 `cat == "kernel"` 两类事件；其它 cat 跳过。
- 第一遍收集 cpu_op：
  - 跳过名称包含 `aten::view`、`aten::empty`、`aten::flatten`、`aten::lift_fresh`、`aten::as_strided`、`aten::slice` 的噪声 op；
  - 读取 `args["Input Dims"]`、`args["Input type"]`、`args["External id"]`；
  - 当 `Input Dims` 非空时，以 `str(external_id)` 为键存入 `cpu_op_list`，记录 `cpu_kernel_name`、`input_dims`、`input_type`、`external_id`。
- 第一遍收集 kernel：
  - 读取 `args["queued"]`、`args["External id"]`（缺省 -1）、`dur`；
  - 以 `str(queued)` 为键存入 `gpu_op_list`，记录 `gpu_kernel_name`、`external_id`、`queued_id`、`duration`。
- 第二遍关联：
  - CLI `--kernel` 默认字符串 `"None"` 表示不过滤；否则只保留核名包含该子串的 kernel；
  - 若 `external_id > 0`：按 `str(external_id)` 直接在 `cpu_op_list` 取值（静态缺陷：若该 cpu_op 被 skip 列表过滤或 InputDims 为空未入表，会 `KeyError`，没有缺失保护）；
  - 若 `external_id <= 0`：若存在 `last_cpu_op_info`，`cpu_kernel_name = "Unknown_" + last_cpu_op_info["cpu_kernel_name"]`，dims/type 复用最近一次有效 cpu_op；若此前从未见过有效 cpu_op，仅打印核名，字段保持 `"Unknow"`；
  - `kernel_type` 通过有序正则识别 `fusemoe`/`gemm`/`Unknown`；**顺序要求**：`fusemoe` 必须先于 `gemm`，避免 fusemoe 核名被 gemm 规则抢先吞掉。具体平台内核名正则见 [vLLM-MetaX 逐算子 CSV profiling](../../vllm/guides/vllm-gemm-op-profiling-csv.md)，本卡不复制。
  - **静态缺陷（stale `name`）**：第一遍循环在 `:559` 绑定 `name = kernel.get("name", "")`，循环结束后 `name` 保留最后一个被处理事件的名字；第二遍在 `:602` 读取当前 `gpu_kernel_name`，但 `:628` 的正则匹配仍写 `re.findall(ker_pat, name, ...)`，没有使用 `gpu_kernel_name`。因此所有 kernel 都拿同一个陈旧字符串判 `kernel_type`，结果通常与当前核无关；由于 `kernel_type` 进入合并键，并控制 `if "gemm" in kernel_type` 的公式分支，修复前 `kernel_type`、`tflops`、`bandwidth_gbs` 均不可信。
- 合并（`merge_similar_kernels`）：
  - 规范化 dims：`None → []`；合法二维整数列表原样；一维数值列表转 `[[int(x)...]]`；混合列表清理成二维整数；无法处理返回 `None` 并打印警告跳过该记录；
  - 规范化 dtype：`None → []`；list/tuple/set 转字符串列表；字符串转 `[str]`；其它尝试 `[str(value)]`；异常时跳过；
  - 分组键：`(cpu_kernel_name, gpu_kernel_name, input_dims_nested_tuple, input_type_tuple, kernel_type_tuple)`；
  - 每组输出：`count = len(组内记录)`；收集 `external_ids`、`duration` 列表；`duration_sum = round(sum(duration), 3)`；`duration_avg = round(duration_sum / len(duration), 3)`。
- 例子：CPU `aten::mm` 的 `input_dims` 常见形式 `[[1024,1536],[1536,17920],[1024,17920]]`，`input_type` 含 `c10::BFloat16`；相同 cpu/gpu 名、相同 dims/type 的多次调用会合并为一行，`count` 为调用次数。

## CSV 输出列、phase 启发式与截断陷阱

- 输出文件 9 列（`save_results`）：

| 列 | 来源/说明 |
|---|---|
| `phase` | 启发式 prefill/decode（见下） |
| `cpu_kernel_name` | 关联到的 cpu_op 名 |
| `gpu_kernel_name` | kernel 名截断：`[:88] + "..."`（无条件加省略号） |
| `input_dims` | 规范化 dims 的 Python 列表字符串 |
| `input_type` | 规范化 dtype 列表字符串 |
| `count` | 合并组内记录数 |
| `dur_avg (us)` | duration 平均值（3 位小数） |
| `tflops` | 仅 gemm 计算，否则 `-1` |
| `bandwidth_gbs` | 仅 gemm 计算，否则 `-1` |

- 表头写入陷阱：`is_file_empty = not os.path.isfile(save_path) or os.path.getsize(save_path) == 0`；若文件已存在且非空，`is_file_empty=False`，随后 `open(save_path, "w+")` 直接截断重写且**不写表头**。正常流程由 `ana_shape.sh` 在 CSV 存在时跳过，避免触发；直接复用路径时要注意。
- GPU 核名截断陷阱：`res["gpu_kernel_name"][:88] + "..."` 无条件执行，短名也会被追加 `...`；下游若需原核名要按规则去掉尾部省略号，且超过 88 字符的原名已不可恢复。
- phase 启发式：
  - 若 `len(input_dims[0]) == 0` → `phase = "prefill or decode"`（首输入是第一维为空的列表/标量形态）；
  - 否则 `input_dims[0][0] > 1024` → `prefill`，否则 `decode`。
  - 假设：`input_dims[0][0]` 是 batch / served token 数（M）。反例：M 恰好等于 1024 的 prefill 步会被记成 decode（源仓 `example_backend_summary.txt` 注释自述“量小可忽略”，但做统计时需知晓）；`input_dims` 为空列表 `[]` 时源码 `input_dims[0]` 会索引异常，聚合前应过滤或补默认维度。
- 示例 CSV（`references/example_profiler_OP_res1_tagged.csv` 前 26 行）：包含 `phase` 为 decode/prefill 的行、`input_dims` 嵌套列表、`input_type` 中的 `c10::BFloat16`、`count`/`dur_avg`、非 gemm 行的 `tflops=-1`/`bandwidth_gbs=-1` 与 `backend` 列；该样例来自单一模型/站点，不能当通用后端占比或性能结论。

## GEMM FLOPs/bytes 公式与 dtype 字节映射反例

- 触发条件：`if "gemm" in kernel_type`（合并后的 `kernel_type` 为字符串元组，包含 `gemm` 元素时为真）；否则 `tflops=-1`、`bandwidth_gbs=-1`。但 `kernel_type` 受上文 stale `name` 静态缺陷影响，修复前此分支可能误触发或漏触发，下面的公式与结果只作为代码审查对象，不能当作真实性能数据。
- 维度与 dtype 选择：

| `cpu_kernel_name` 分支 | MK 来源 | KN 来源 | 输入 dtype | 输出 dtype |
|---|---|---|---|---|
| `aten::mm` | `dims[0]` | `dims[1]` | `input_type[0]` | `input_type[2]`（若 len>2，否则 `input_type[0]`） |
| `_C::cutlass_scaled_mm` / `mctlassEx_w8a8_scaled_mm` | `dims[1]` | `dims[2]` | `input_type[1]` | `input_type[0]` |
| `aten::addmm` | `dims[1]` | `dims[2]` | `input_type[1]` | `input_type[5]` |
| `aten::bmm` | `dims[0]` | `dims[1]` | `input_type[1]` | `input_type[0]` |
| default | `dims[0]` | `dims[1]` | `input_type[1]` | `input_type[0]` |

- 形状解析：若 MK 长度为 3 → `B, M, K = MK`，KN 取 `_, _, N`；若 MK 长度为 2 → `M, K = MK`、`B = 1`、KN 取 `_, N`；其它长度没有保护，会解包异常。
- 公式：
  - `flops = 2 * B * M * N * K`（用原始 N，不是 padded）；
  - `total_bytes = B * ((M * K + K * N) * input_data_size + (M * N) * output_data_size)`；
  - `tflops = round(flops / (dur_avg * 10**6), 3)`；
  - `bandwidth_gbs = round(total_bytes / (dur_avg * 1000), 3)`；
  - 未做 `dur_avg == 0` 的除零保护。
- dtype 字节映射（输入）：
  - 小写含 `float16`（`bfloat16` 因包含该子串也会命中）→ 2；
  - 含 `signed char` → 1；
  - 含 `float64` → 8；
  - 含 `float32` 或 `float` → 4；
  - 未知 → 打印提示并默认 4。
- **源码 bug（必须当反例）**：输出 dtype 映射中：
  - `signed char` 分支写成 `input_data_size = 1`（应为 `output_data_size = 1`）；
  - `float64` 分支写成 `input_data_size = 8`（应为 `output_data_size = 8`）；
  - 结果：当输出 dtype 为 signed char/float64 时，`output_data_size` 可能从未赋值（后续 `total_bytes` 处 `UnboundLocalError`），同时输入字节数被覆盖。正确实现应分别维护 `input_data_size` 与 `output_data_size`，并显式区分 bfloat16 与 float16（两者此处同为 2，但不要依赖子串巧合）。此 bug 只作为代码审查反例列出，不得复述为可用公式。

## 有序后端标签与按 phase 耗时汇总

- 标签机制（`tag_backend.py`）：
  - `classify(gpu_name, cpu_name)` 将 `gpu_name + " " + cpu_name` 拼成一个字符串，按有序正则规则列表逐条 `search`，首个命中即返回对应后端标签，全部不命中返回 `"其他"`；
  - 源文件 `RULES` 定义 13 条有序正则规则，`classify` 全部未命中返回 `"其他"`，即 13 条正则 + 其他兜底；具体平台后端模式见 [vLLM-MetaX 逐算子 CSV profiling](../../vllm/guides/vllm-gemm-op-profiling-csv.md)，本卡不复制其模式。
- 输入 CSV 容错解析：
  - 固定列序 `HEADER = [phase, cpu_kernel_name, gpu_kernel_name, input_dims, input_type, count, dur_avg (us), tflops, bandwidth_gbs]`，列位 `phase=0`、`cpu=1`、`gpu=2`、`count=5`、`dur=6`；
  - 首行拼接小写后含 `dur_avg` 或同时含 `count` 与 `phase` 则视为表头跳过；否则打印提示并按固定列位解析（适用于无表头的导出 CSV）；
  - `len(row) <= 6` 的残缺行跳过；
  - 输出时写 `HEADER + ["backend"]` 新表头，并逐行追加 backend 列。
- 汇总契约：
  - 耗时口径严格为 `count × dur_avg(us)`；`float` 转换失败或耗时 `<= 0` 的行跳过；
  - 按总体与按 `phase` 分别累计各后端耗时，排序降序输出 `总GPU(ms)` 与 `占比%`；
  - 生成 `_backend_summary.txt`：标题、数据源文件名、口径声明（“耗时 = count × dur_avg(us)；此 CSV 为算子级，不含 Memcpy 事件”）、总体表、各 phase 子表、判定依据说明与 phase 启发式/M=1024 提示；
  - 该汇总只是 profiler 算子级诊断口径，不是生产延迟测量。

## 大 trace 容错解析与静态缺陷

- 主入口（`--json-path`、`--kernel` 默认 `"None"`、`--save-path` 默认 `profiler_OP_res1.csv`，`--shape-path` 解析但未使用）：
  1. 尝试 `load_json_with_error_handling`；
  2. 成功则调 `enhanced_extract_gemm_info`（函数名含 gemm，但实际处理全部 kernel 事件）；
  3. 返回 None 时打印失败并调用 `extract_kernels_from_large_file(..., "gem")`。
- `load_json_with_error_handling` 的降级顺序：
  1. 标准 `json.load`；
  2. 读取全文 → `fix_json_common_issues`（逐行统计双引号数，奇数则在行尾补 `"`；把 `: "True"`→`: true`、`: "False"`→`: false`、`: "None"`→`: null`、`: "null"`→`: null`）→ 再次 `json.loads`；
  3. 尝试 import `json5` 并 `json5.load`（缺库时提示 pip install，离线环境不可假定可用）；
  4. `load_ndjson`：逐行 `json.loads`，每行对象记为 `kernel_i`，解析失败的行跳过；
  5. 全部失败返回 None。
- 静态阅读发现的 fallback 缺陷（不要盲信）：
  - 主路径（非 fallback）同样存在 stale `name` 缺陷：完整 JSON 正常加载后，第二遍关联仍用第一遍遗留的 `name` 判 `kernel_type`（见上文），会污染合并键与 GEMM 公式触发，不能假定正常路径完全正确。
  - `extract_info_from_partial_json`（大括号/字符串/转义扫描 partial 对象）引用了未定义的变量 `start_pos`，且 `current_obj` 始终为空，实际无法产出有效 kernels；
  - `extract_kernels_from_large_file` 的 `process_kernel_object` 使用了未定义的变量 `name`（静态 `NameError`），且只处理少数硬编码 cpu op 与 target kernel；
  - `extract_kernels_from_large_file` 只打印匹配计数，未见调用 `save_results` 写 CSV。
- 结论：大 trace 的正常可用路径是完整 JSON（必要时经简单文本修复）加载后走 `enhanced_extract_gemm_info`；源仓的流式/partial 兜底路径存在明显静态缺陷，遇到损坏大 trace 应先修复/小样本验证，不能假定能自动恢复。

## 静态声明：traceEvents 输入字段

源仓 `GetProfilerInfo_FromLargeFile_opt.py` 的静态事件读取约定（L556-595）：只处理 `cat == "cpu_op"` 与 `cat == "kernel"`；cpu_op 读取 `args["Input Dims"]`、`args["Input type"]`、`args["External id"]` 并以 `str(External id)` 建键，kernel 读取 `args["queued"]`、`args["External id"]`（默认 -1）与 `dur` 并以 `str(queued)` 建键。该声明只描述 Chrome traceEvents 的事件字段/键约定，不涉及类别正则、合并策略、硬件或性能。

## 静态声明：CSV 9 列字段

源仓 `GetProfilerInfo_FromLargeFile_opt.py` 的 `save_results` 与 `tag_backend.py` 均固定 9 列顺序：`phase, cpu_kernel_name, gpu_kernel_name, input_dims, input_type, count, dur_avg (us), tflops, bandwidth_gbs`（前者 L408-409，后者 L123-126），`tag_backend.py` 在其后追加 `backend` 列（L148-151）形成 10 列 tagged CSV。该声明只复述脚本静态列 schema/字段顺序，不涉及公式、解析正确性、硬件或性能结论。

## 边界与证据

- 平台范围分层：静态声明 claim static-trace-event-fields、static-csv-column-schema 为 platforms:any（仅复述固定脚本的 traceEvents 字段/键与 CSV 列 schema，与硬件无关）；本卡其余 claim 与来源范围保持 platforms:unknown，不声明设备支持、实测结果或可运行性。


- 本卡只整理固定源仓脚本中的 trace→逐算子 CSV 聚合算法、字段契约、公式/阈值反例、有序正则标签机制与按 `count×dur_avg` 汇总的静态源码口径（不声明平台/设备支持、实测性能或可运行承诺）；不含：
  - trace 采集协议与 vLLM 服务配置（见 [vLLM / SGLang Torch Profiler 采集](../../shared/guides/torch-profiler-capture-vllm-sglang.md)、[vLLM 逐算子 CSV profiling](../../shared/guides/vllm-op-profiling-csv.md)）；
  - MACA 语义类别模式（13 个类别模式 + compute_other 兜底）见 [MACA trace 类别分析卡](../../../metax/maca/guides/maca-torch-profiler-category-patterns.md)、平台后端标签规则（13 条正则 + 其他兜底）与 MACA 专用 CSV/BLAS 日志路线见 [vLLM-MetaX 逐算子 CSV profiling](../../vllm/guides/vllm-gemm-op-profiling-csv.md)；
  - CSV→GEMM 单测生成契约见 [GEMM step2 单测生成契约](../../vllm/guides/gemm-casegen-ut-contract.md)。
- 来源为本地源仓 `metax_agent4kernel_all-master`，文件哈希与路径见 `sources/evidence/agent4kernel-perf/manifest.tsv`；未复制源码或大表，不带本地绝对路径与敏感信息。
- 本卡未运行解析器；源码 bug、phase 误判、截断、表头丢失与 fallback 缺陷均来自静态阅读和样例 CSV 前 26 行；未提供真实 trace 运行结果。

### 静态分析边界与未验证项

- 口径：本卡只做固定源仓脚本的静态阅读与样例 CSV 前 26 行文本核对，未运行解析器或大 trace fallback，未提供运行记录，不声明平台/设备支持、实测性能或可运行承诺；平台适用范围保持 `unknown`。
- kernel_type 使用陈旧 name 变量、Output dtype 字节映射 bug、空 input_dims 索引、external_id>0 直接索引、非空 CSV 重写丢表头、fallback 未定义变量等均为静态阅读发现，未在运行环境复现。
- phase 启发式对 M=1024 和缺失/布局特殊 input_dims 不准确；源仓未提供按 torch schema 与真实 trace 校准的结果。
- 示例 CSV 仅来自单模型/站点文本，源仓未提供其它模型或硬件测量，不能当通用后端占比或性能结论；平台后端正则表见 vllm-gemm-op-profiling-csv 卡，本卡未展开。
- 本卡不声称任何硬件或平台支持。
