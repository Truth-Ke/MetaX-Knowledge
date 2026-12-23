---
type: Guide
title: CycleTrace pydpg bulk：ensure 型安装脚本、code_mapper.py patch、运行期启用与失败排查
description: trace-report 可选 fast path（仅 ENABLE_SOURCE_LATENCY=true 且 cycle-trace-ng --kernel-probe 源码映射写入慢）的安装与启用：install_cycle_trace_pydpg_bulk.sh 的 ensure 判断（code_mapper.py/pydpg.so/pydpg_bulk.cpp/pydpg_bulk.so/两处 patch 标记与 bundled Python import 校验）、用目标 bundled Python 3.12 + pybind11 构建 pydpg_bulk.so、原地 patch DPGMap.apply 与备份命名；CYCLE_TRACE_USE_PYDPG_BULK=1 / CYCLE_TRACE_PYDPG_BULK_STRICT=1 语义（strict 抛错 vs warning 回退）；collect-run 只读检查并自动注入；重复运行幂等性、`--print-env` stdout/stderr 约定、常见错误与新旧脚本差异；不属于 TR 错误链路，collect-run 不自动安装。
tags:
- task.integration
- task.optimization
- task.debugging
- topic.tooling
- topic.runtime
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: pydpg-doc-role
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/11-pydpg-bulk.md#L1-L64
- key: pydpg-doc-enable
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/11-pydpg-bulk.md#L65-L140
- key: pydpg-doc-installed
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/11-pydpg-bulk.md#L106-L166
- key: pydpg-install-atomic
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/install_cycle_trace_pydpg_bulk.sh#L1-L307
- key: pydpg-collect-check
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L789-L842
- key: pydpg-collect-inject
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L1341-L1346
- key: errors-col13
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L918-L931
- key: errors-pydpg-note
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L1266-L1269
- key: pydpg-install-top
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: trace-report/scripts/install_cycle_trace_pydpg_bulk.sh#L1-L256
aliases:
- pydpg bulk
- cycle-trace-pydpg-bulk
- install_cycle_trace_pydpg_bulk.sh
- CYCLE_TRACE_USE_PYDPG_BULK
- CYCLE_TRACE_PYDPG_BULK_STRICT
platforms:
- c500
claims:
- id: pydpg-role-and-boundary
  kind: doc
  section: 作用与使用边界
  scope:
    platforms:
    - c500
  evidence:
  - pydpg-doc-role
  - pydpg-collect-check
  - pydpg-collect-inject
  - errors-col13
  - errors-pydpg-note
  locator: metax_atomic_skills/skills/trace-report/references/11-pydpg-bulk.md#L10-L64
  note: 'pydpg bulk 是可选 CycleTrace `--kernel-probe` fast path，用于加速 kernel-probe 源码行映射写入；不属于标准 collect-run 必需步骤，普通三工具采集、非 source-latency 采集和离线分析不需要。只有需要 ENABLE_SOURCE_LATENCY=true、进入 cycle-trace-ng --kernel-probe 且源码映射写入耗时明显时使用；执行安装会修改目标 CycleTrace share 目录，需确认目标允许修改、CYCLE_TRACE_DIR 与当前 CYCLE_TRACE_BIN 匹配、目录可写、有 python3/C++ 编译器/bundled Python headers/pybind11 headers。脚本不改变 ENABLE_SOURCE_LATENCY 语义、不自动启用 source-latency；标准 collect-run 不自动安装。标准 collect-run 在 ENABLE_SOURCE_LATENCY=true 时只读检查与 CYCLE_TRACE_BIN 匹配的 share 目录（resolve_cycle_trace_share_dir: CYCLE_TRACE_BIN 所在 bin 的上级 install_dir/share/cycle-trace），pydpg_bulk_available 依次要求 code_mapper.py、pydpg.so、pydpg_bulk.cpp、非空 pydpg_bulk.so、code_mapper.py 含 CYCLE_TRACE_USE_PYDPG_BULK 与 pydpg_bulk.apply_mapped_tokens；全部满足才为本次 cycle-trace-ng 子进程 env 注入 CYCLE_TRACE_USE_PYDPG_BULK=1 与 CYCLE_TRACE_PYDPG_BULK_STRICT=1；未完整则逐项打印 `pydpg bulk fast path is not enabled because ...` warning 到 cycle-trace-ng.log 并继续原 kernel-probe 路径。安装脚本自身报错格式 `[pydpg-bulk]
    ERROR: ...` 不属于标准 [TR-*] 链路，不会自动映射 TR 码；TR-COL-013 超时提示中若日志出现 `pydpg bulk fast path is not enabled` warning，按 11-pydpg-bulk 判断是否显式安装 helper。'
- id: pydpg-install-script
  kind: code
  section: 安装脚本行为（ensure 型）
  scope:
    platforms:
    - c500
  evidence:
  - pydpg-install-atomic
  - pydpg-doc-installed
  locator: metax_atomic_skills/skills/trace-report/references/install_cycle_trace_pydpg_bulk.sh#L1-L307
  note: 'CLI/环境：`--cycle-trace-dir DIR`、`--print-env`、`-h/--help`；`CYCLE_TRACE_DIR` 环境变量覆盖；`CXX` 默认 g++。resolve_cycle_trace_dir：若 CYCLE_TRACE_DIR 非空要求其含 code_mapper.py；否则依次搜索 `/opt/maca/share/cycle-trace` 与 `/opt/maca-*/share/cycle-trace`，选同时含 code_mapper.py 和 pydpg.so 的目录；找不到 die。检查 `PYROOT=DIR/python`，`PYCFG=python/bin/python3.12-config`、`PYEXE=python/bin/python3.12`、`PYBIND_INC=python/lib/python3.12/site-packages/pybind11/include`；`PYEXE` 可执行直接用，否则若 `/lib64/ld-linux-x86-64.so.2` 存在用 loader 拉起，否则跳过 import validation 并打印 skip 日志。validate_imports 设 PYTHONPATH/LD_LIBRARY_PATH 为 CYCLE_TRACE_DIR 后执行 `import pydpg; import pydpg_bulk`。check_installed 要求 pydpg_bulk.so 非空、pydpg_bulk.cpp 存在、code_mapper.py 含两处 patch 标记，然后 validate_imports（失败 die，不启用）。已安装则打印 already installed 并 emit_env 退出 0（不重编译/不覆盖/不重复 patch/不新增备份）。未安装时：要求 python3、C++ 编译器、`PYBIND_INC/pybind11` 目录、CycleTrace 目录与 code_mapper.py 可写；Python headers 优先 `/bin/bash "$PYCFG" --includes`，其次 `PYROOT/include/python3.12`，否则 die。在 mktemp 临时目录生成
    pydpg_bulk.cpp（pybind11 模块 pydpg_bulk，导出 apply_mapped_tokens(wave, mapped_tokens, asm_marked)，链接目标目录 pydpg.so 并设 rpath），用 `${CXX} -O3 -shared -std=c++17 -fPIC ${PY_INCLUDES} -I"${PYBIND_INC}" ... -L"${CYCLE_TRACE_DIR}" -l:pydpg.so -Wl,-rpath,"${CYCLE_TRACE_DIR}"` 构建 pydpg_bulk.so；`install -m 0644` 写 pydpg_bulk.cpp、`install -m 0755` 写 pydpg_bulk.so。随后用 python3 原地 patch：若 code_mapper.py 已含 CYCLE_TRACE_USE_PYDPG_BULK 则直接 exit 0；要求文件含 `import os\n` 且存在锚点 `    def apply(self):\n        self.wave.add_info("asm_marked", str(self.asm_code.hostimage_va))`，否则拒绝自动 patch（ERROR: cannot find expected DPGMap.apply anchor; inspect code_mapper.py manually）；先备份为 `code_mapper.py.bak_<UTC时间戳YYYYMMDDTHHMMSSZ>_before_pydpg_bulk`，再替换为：当环境 CYCLE_TRACE_USE_PYDPG_BULK==1 时收集 filtered_tokens 中 type 属于 ISATokens 且 code 非空的 `(i, str(line), code)`，import pydpg_bulk 调 apply_mapped_tokens；异常时若 CYCLE_TRACE_PYDPG_BULK_STRICT==1 则 raise，否则打印 WARNING:pydpg_bulk failed, fallback to Python apply 并走原 Python 路径；非启用状态仍执行原 add_info。patch
    后再次 validate_imports，失败 die 且不输出启用 export；成功打印 done 并 emit_env。`--print-env` 时 stdout 只输出 `export CYCLE_TRACE_USE_PYDPG_BULK=1` 与 `export CYCLE_TRACE_PYDPG_BULK_STRICT=1`，所有 log/error 走 stderr，便于 `eval "$(...)"`；失败返回非零且不输出 export。'
- id: pydpg-runtime-enable
  kind: doc
  section: 运行期变量与启用方式
  scope:
    platforms:
    - c500
  evidence:
  - pydpg-doc-enable
  - pydpg-collect-inject
  - pydpg-install-atomic
  locator: metax_atomic_skills/skills/trace-report/references/11-pydpg-bulk.md#L120-L140
  note: 显式传目录可避免 /opt/maca 兼容软链或多版本误判：`references/install_cycle_trace_pydpg_bulk.sh --cycle-trace-dir <cycle-trace-install>/share/cycle-trace`。手工直接运行 cycle-trace-ng --kernel-probe 时：`eval "$(references/install_cycle_trace_pydpg_bulk.sh --cycle-trace-dir <...> --print-env)"` 或 `export CYCLE_TRACE_USE_PYDPG_BULK=1`，需确认 fast path 必须生效时再设 `CYCLE_TRACE_PYDPG_BULK_STRICT=1`。注意：脚本会写入目标 CycleTrace share 目录并 patch code_mapper.py，上述命令仅说明接口与变量语义，需目标管理员确认 CYCLE_TRACE_BIN 匹配、目录可写与授权后执行，不应直接照抄。strict=1 表示 pydpg_bulk 导入或执行失败直接抛错；未设 strict 时 patched code_mapper.py 打印 warning 并回退原 Python 写入路径。这两个变量是 cycle-trace-ng --kernel-probe 的运行期环境变量，非 active config 字段。标准 collect-run 不要求用户手工设置：ENABLE_SOURCE_LATENCY=true 且 pydpg_bulk_available 判定完整安装时，collect 阶段为 cycle-trace-ng 子进程 env 追加 `CYCLE_TRACE_USE_PYDPG_BULK=1 CYCLE_TRACE_PYDPG_BULK_STRICT=1`（与 MACA_VISIBLE_DEVICES/ENABLE_DPG=1/ENABLE_DPG_DUMP=1/ISU_FASTMODEL=0 同批），未安装完整时只警告并继续原路径，不注入变量。
- id: pydpg-idempotence-and-failures
  kind: doc
  section: 重复运行、失败与反例
  scope:
    platforms:
    - c500
  evidence:
  - pydpg-doc-installed
  - pydpg-install-atomic
  - pydpg-install-top
  - pydpg-collect-check
  locator: metax_atomic_skills/skills/trace-report/references/11-pydpg-bulk.md#L106-L166
  note: '已安装判断（同时满足）：CYCLE_TRACE_DIR/code_mapper.py 存在；pydpg.so 存在；pydpg_bulk.cpp 存在；pydpg_bulk.so 存在且非空；code_mapper.py 含 CYCLE_TRACE_USE_PYDPG_BULK 与 pydpg_bulk.apply_mapped_tokens；若 `CYCLE_TRACE_DIR/python/bin/python3.12` 可执行则 `import pydpg; import pydpg_bulk` 必须成功（bundled Python 不存在/不可执行时跳过 import 校验，以静态文件和 patch 标记为准）。连续运行：已完整安装时脚本不重编译、不覆盖 .so、不重复 patch、不新增备份，只输出启用方式/`--print-env` exports；只 patch 过但 pydpg_bulk.so 缺失→视为未完整安装，重新构建安装（patch 步骤因已有标记直接退出，不新增备份）；.so 存在但 code_mapper.py 未 patch→重新 patch；首次 patch 生成 `code_mapper.py.bak_<timestamp>_before_pydpg_bulk`，已 patch 后不再生成新 patch 备份；import validation 失败→返回非零且不输出启用变量；CycleTrace 升级或 code_mapper.py 被还原→按当前文件重新检查锚点并 patch。常见报错（`[pydpg-bulk] ERROR:`）与处理：`python3 not found` 安装/暴露 python3；`C++ compiler not found: <compiler>` 安装编译器或设 CXX；`CYCLE_TRACE_DIR does not contain code_mapper.py` / `cannot find cycle-trace directory; pass --cycle-trace-dir DIR or set CYCLE_TRACE_DIR` 传入含 code_mapper.py 和 pydpg.so 的 share 目录；`missing code_mapper.py` / `missing
    pydpg.so` / `missing bundled pybind11 headers` / `cannot find Python 3.12 headers under` 核对完整 plugin 目录/软链；`cycle-trace directory is not writable` / `code_mapper.py is not writable` 用有写权限用户；`code_mapper.py does not import os; refusing automatic patch` / `cannot find expected DPGMap.apply anchor; inspect code_mapper.py manually` 版本与锚点不符，停止自动 patch，人工检查 code_mapper.py。反例：(1) 对普通采集或未启用 source-latency 的运行安装 helper 无收益且会改目标安装目录；(2) 指向 /opt/maca 兼容软链或错误版本 share 目录导致与 CYCLE_TRACE_BIN 不匹配或锚点失败——显式传目录；(3) 安装/校验失败后仍手工 export 两个变量：可能导入失败或回退，strict 下直接抛错；以脚本返回码与非空 exports 为准；(4) 只 patch code_mapper.py 而不保留 pydpg_bulk.so 会被判未完整并重建；(5) 未设置 strict 却把 warning 回退当 fast path 已生效；看日志是否 enabled/无 WARNING；(6) 把 `[pydpg-bulk] ERROR` 当 TR 错误查 09；它不是 TR 链路。新旧副本差异：新版 references 脚本 307 行，ensure 型（已安装即退出、`--print-env`、日志走 stderr、import validation 失败即 die）；旧顶层 trace-report/scripts 脚本 256 行，无已安装早退/无 --print-env、日志走 stdout、始终重建并在末尾做 import validation；按 manifest sha256 固定副本，不混用。'
gaps: []
---
## 直接结论

- pydpg bulk 是可选 fast path，只在 `ENABLE_SOURCE_LATENCY=true`、进入 `cycle-trace-ng --kernel-probe` 且源码映射写入慢时需要；标准 `collect-run` 不自动安装，只读检测完整安装后为子进程注入两个运行期变量。
- 安装脚本会写入目标 CycleTrace share 目录并 patch `code_mapper.py`（先备份）；需确认与 `CYCLE_TRACE_BIN` 匹配且管理员授权，不直接照抄执行；失败格式 `[pydpg-bulk] ERROR` 不在 TR 错误链路。
- 需要确认 source-latency 整体归因/开关时跳转 [trace-report-source-latency-attribution](trace-report-source-latency-attribution.md)；需要看安装/运行期错误以外的 TR 错误码时跳转 [trace-report-troubleshooting](../../../kernel/shared/runbooks/trace-report-troubleshooting.md)。

## 作用与使用边界

`references/install_cycle_trace_pydpg_bulk.sh` 是可选 CycleTrace `--kernel-probe` fast path 的 **ensure 型**脚本：先判断目标 CycleTrace Python plugin 目录是否已有可用 `pydpg_bulk` helper；已安装则只输出启用方式，未完整安装才构建/写入 `pydpg_bulk` helper 并 patch `code_mapper.py`，用于加速 kernel-probe 源码行映射写入。

**只在这些条件同时需要时使用**：

- 已启用或准备启用 `ENABLE_SOURCE_LATENCY=true`；
- 采集会进入 `cycle-trace-ng --kernel-probe`；
- kernel-probe 源码映射写入耗时明显，需要 fast path；
- 目标 CycleTrace `share/cycle-trace` 目录允许修改且可写；
- 目标环境有 `python3`、C++ 编译器、CycleTrace bundled Python headers 与 pybind11 headers；
- 当前未满足完整安装判断（已完整安装则脚本自动早退）。

**不要用它的场景**：普通三工具采集、非 source-latency 采集、离线分析；这些不需要安装。脚本不会改变 `ENABLE_SOURCE_LATENCY` 语义，也不会自动启用 source-latency。

**标准 `collect-run` 的关系**：

- `collect-run` **不会自动安装** helper。
- `ENABLE_SOURCE_LATENCY=true` 时只读检查与 `CYCLE_TRACE_BIN` 匹配的 share 目录：`resolve_cycle_trace_share_dir` 取 `CYCLE_TRACE_BIN` 所在 bin 目录的上级 `install_dir/share/cycle-trace`；不存在则 warning `pydpg bulk fast path is not enabled because share/cycle-trace could not be resolved from CYCLE_TRACE_BIN=...`。
- `pydpg_bulk_available` 依次检查 `code_mapper.py`、`pydpg.so`、`pydpg_bulk.cpp`、非空 `pydpg_bulk.so`、`code_mapper.py` 含 `CYCLE_TRACE_USE_PYDPG_BULK`、含 `pydpg_bulk.apply_mapped_tokens`；每项缺失都有对应 warning（如 `run scripts/install_cycle_trace_pydpg_bulk.sh before collecting source-latency if kernel-probe is too slow`）。
- 全部满足：打印 `pydpg bulk fast path enabled for kernel-probe: <share_dir>`，并为本次 `cycle-trace-ng` 子进程注入 `CYCLE_TRACE_USE_PYDPG_BULK=1` 与 `CYCLE_TRACE_PYDPG_BULK_STRICT=1`（与 `ENABLE_DPG=1 ENABLE_DPG_DUMP=1 ISU_FASTMODEL=0 MACA_VISIBLE_DEVICES=...` 同批）。
- 未完整安装：不注入变量，继续原 kernel-probe 路径；warning 归档在 `logs/cycle-trace-ng.log`。

**错误链路边界**：脚本报错格式为 `[pydpg-bulk] ERROR: ...`，**不属于**标准 `[TR-*]` 链路，不会自动映射 TR 码；遇到 `TR-COL-013` 超时且日志出现 `pydpg bulk fast path is not enabled` warning 时，按本卡判断是否需要显式安装 helper；底层 kernel-probe 失败仍按 TR-COL-014/015 排查（见 [trace-report-troubleshooting](../../../kernel/shared/runbooks/trace-report-troubleshooting.md)）。

## 安装脚本行为（ensure 型）

> 高风险提示：本脚本会向目标 CycleTrace share 目录写入 `pydpg_bulk.cpp`/`pydpg_bulk.so` 并原地 patch `code_mapper.py`（先备份）。以下命令/步骤仅解释脚本行为与参数含义，不在未授权环境推荐直接执行；需目标管理员确认安装目录匹配 `CYCLE_TRACE_BIN`、可写且允许修改。

### 命令行与目录解析

```bash
references/install_cycle_trace_pydpg_bulk.sh [--cycle-trace-dir DIR] [--print-env]
```

- `--cycle-trace-dir DIR`：显式指定 CycleTrace share 目录（可避免 `/opt/maca` 兼容软链或多版本误判；不改变脚本会修改目标目录的性质）。
- `--print-env`：成功时 stdout 只输出两行 `export ...`；日志/错误全部走 stderr，便于 `eval "$(...)"`。
- `-h/--help` 输出用法；未知参数直接 `die "unknown argument: ..."`。
- 环境变量：`CYCLE_TRACE_DIR` 指定同上目录；`CXX` 指定 C++ 编译器（默认 `g++`）。
- 未显式指定时依次搜索 `/opt/maca/share/cycle-trace` 与 `/opt/maca-*/share/cycle-trace`，选同时包含 `code_mapper.py` 与 `pydpg.so` 的目录；若显式 `CYCLE_TRACE_DIR` 不含 `code_mapper.py` 直接报错 `CYCLE_TRACE_DIR does not contain code_mapper.py: <dir>`；全找不到报 `cannot find cycle-trace directory; pass --cycle-trace-dir DIR or set CYCLE_TRACE_DIR`。

### 已安装判断（check_installed）

以下**同时满足**才视为已安装可用：

1. `${CYCLE_TRACE_DIR}/code_mapper.py` 存在；
2. `${CYCLE_TRACE_DIR}/pydpg.so` 存在；
3. `${CYCLE_TRACE_DIR}/pydpg_bulk.cpp` 存在；
4. `${CYCLE_TRACE_DIR}/pydpg_bulk.so` 存在且非空；
5. `code_mapper.py` 含 `CYCLE_TRACE_USE_PYDPG_BULK` 与 `pydpg_bulk.apply_mapped_tokens` 两处标记；
6. bundled Python（`${CYCLE_TRACE_DIR}/python/bin/python3.12`）可执行时，`import pydpg; import pydpg_bulk` 必须成功（设 `PYTHONPATH`/`LD_LIBRARY_PATH` 指向 `CYCLE_TRACE_DIR`；若 `python3.12` 不可执行但 `/lib64/ld-linux-x86-64.so.2` 存在则用 loader 拉起；若 bundled Python 不存在或不可执行则**跳过** import validation，以静态文件与 patch 标记为准并打印 skip 日志）。

满足时打印 `pydpg bulk already installed`，直接 `emit_env` 并退出 0，**不重新编译、不覆盖 `pydpg_bulk.so`、不重复 patch、不新增备份**。

### 未完整安装时

1. 要求 `python3` 与 `${CXX:-g++}` 可执行；否则 `python3 not found` / `C++ compiler not found: <compiler>`。
2. 要求：
   - `PYROOT=${CYCLE_TRACE_DIR}/python`
   - `PYCFG=${PYROOT}/bin/python3.12-config`
   - `PYEXE=${PYROOT}/bin/python3.12`
   - `PYBIND_INC=${PYROOT}/lib/python3.12/site-packages/pybind11/include`
   - `PYBIND_INC/pybind11` 目录存在，否则 `missing bundled pybind11 headers: <path>`
   - `CYCLE_TRACE_DIR` 与 `code_mapper.py` 均可写，否则 `... is not writable; rerun with sufficient permissions: <path>`
   - Python 3.12 headers：优先 `/bin/bash "$PYCFG" --includes`；否则若 `${PYROOT}/include/python3.12` 存在用 `-I${PYROOT}/include/python3.12`；否则 `cannot find Python 3.12 headers under <path>`。
3. 在 `mktemp -d` 创建的系统临时目录生成 `pydpg_bulk.cpp`（pybind11 模块 `pydpg_bulk`，导出 `apply_mapped_tokens(wave, mapped_tokens, asm_marked)`；把 `(isa_index, line, code)` 批量写入 wave 的 isa 扩展信息并设置 `asm_marked`），用：

```bash
"${CXX}" -O3 -shared -std=c++17 -fPIC ${PY_INCLUDES} -I"${PYBIND_INC}" \
  "${CPP_TMP}" \
  -L"${CYCLE_TRACE_DIR}" -Wl,--no-as-needed -l:pydpg.so \
  -Wl,-rpath,"${CYCLE_TRACE_DIR}" \
  -o "${SO_TMP}"
```

   构建 `pydpg_bulk.so`，随后 `install -m 0644 pydpg_bulk.cpp`、`install -m 0755 pydpg_bulk.so` 写入 `${CYCLE_TRACE_DIR}`。临时目录用 EXIT trap 清理。
4. **原地 patch `code_mapper.py`**（用系统 `python3`）：
   - 若已含 `CYCLE_TRACE_USE_PYDPG_BULK`：打印 `code_mapper.py already patched` 并退出 0（不备份）。
   - 若不含 `import os\n`：拒绝自动 patch，报 `code_mapper.py does not import os; refusing automatic patch`。
   - 锚点必须存在：

     ```python
         def apply(self):
             self.wave.add_info("asm_marked", str(self.asm_code.hostimage_va))
     ```

     找不到则报 `cannot find expected DPGMap.apply anchor; inspect code_mapper.py manually`，**停止自动 patch**。
   - 先把原文件复制为 `code_mapper.py.bak_<UTC时间戳YYYYMMDDTHHMMSSZ>_before_pydpg_bulk`。
   - 替换为：当 `CYCLE_TRACE_USE_PYDPG_BULK == "1"` 时收集 `filtered_tokens` 中 `type in ISATokens` 且 `code` 非空的 `(i, str(code["line"]), code["code"])`，`import pydpg_bulk` 并调用 `pydpg_bulk.apply_mapped_tokens(self.wave, mapped_tokens, str(self.asm_code.hostimage_va))` 后返回；若导入/执行异常：
     - `CYCLE_TRACE_PYDPG_BULK_STRICT == "1"` → 直接 `raise`；
     - 否则打印 `WARNING:pydpg_bulk failed, fallback to Python apply: ...` 并继续执行原 Python 路径（`self.wave.add_info("asm_marked", ...)` 及后续原逻辑）。
   - 未启用时保持原 Python 路径。
5. patch 后再次 `validate_imports`；失败直接 `die "pydpg_bulk import validation failed; not enabling fast path"`，返回非零且**不输出** export。成功打印 done 并 `emit_env`。

### `--print-env` 输出约定

成功时 stdout 仅输出：

```bash
export CYCLE_TRACE_USE_PYDPG_BULK=1
export CYCLE_TRACE_PYDPG_BULK_STRICT=1
```

所有 log/error 走 stderr。失败（含 import validation 失败）返回非零且不输出启用 export，因此 `eval "$(...)"` 安全。非 `--print-env` 时在 stderr 打印 `enable with: export CYCLE_TRACE_USE_PYDPG_BULK=1` 与可选 strict 提示。

## 运行期变量与启用方式

| 变量 | 作用 |
|---|---|
| `CYCLE_TRACE_USE_PYDPG_BULK=1` | 启用 patched `code_mapper.py` 的 fast path；未设置时走原 Python 写入 |
| `CYCLE_TRACE_PYDPG_BULK_STRICT=1` | fast path 导入或执行失败时直接抛错；未设置时打印 warning 并回退原 Python 写入路径 |

这两个变量是 `cycle-trace-ng --kernel-probe` 的运行期环境变量，**不是 active config 字段**。

**手工运行 `cycle-trace-ng --kernel-probe`**（仅说明 `--print-env` 输出与含义；仍需先完成经授权的安装/校验，不应在未确认环境照抄）：

```bash
eval "$(references/install_cycle_trace_pydpg_bulk.sh --cycle-trace-dir <cycle-trace-install>/share/cycle-trace --print-env)"
```

或安装/确认成功后只 `export CYCLE_TRACE_USE_PYDPG_BULK=1`；需要确认 fast path 必须生效时再设 `CYCLE_TRACE_PYDPG_BULK_STRICT=1`。若安装或校验失败，脚本返回非零且不输出 export。

**标准 `collect-run`**：不要求用户手工设置；`ENABLE_SOURCE_LATENCY=true` 且 `pydpg_bulk_available` 判定完整安装时，collect 阶段自动为 `cycle-trace-ng` 子进程注入两个变量。未安装完整时只 warning（写入 `logs/cycle-trace-ng.log`）并继续原 kernel-probe 路径，**不会**注入变量或自动安装。

## 重复运行、失败与反例

### 连续多次运行行为

- 已满足安装判断：不重编译、不覆盖 `pydpg_bulk.so`、不重复 patch、不新增备份，直接输出启用方式/`--print-env` exports。
- 只 patch 过但 `pydpg_bulk.so` 缺失：视为未完整安装，重新构建并安装；patch 步骤因已有标记直接退出 0，**不会新增 patch 备份**。
- `pydpg_bulk.so` 存在但 `code_mapper.py` 未 patch：视为未完整安装，重新 patch（首次会生成备份）。
- 首次 patch 生成 `code_mapper.py.bak_<timestamp>_before_pydpg_bulk`；已经 patch 后不再生成新 patch 备份。
- import validation 失败：脚本返回非零，不输出启用变量。
- CycleTrace 版本升级或 `code_mapper.py` 被还原：按当前文件重新检查锚点并 patch（锚点不匹配则拒绝，需人工检查）。

### 常见错误（`[pydpg-bulk] ERROR: ...`）

| 报错信息 | 处理方式 |
|---|---|
| `python3 not found` | 在目标环境安装或暴露 `python3` 后重跑 |
| `C++ compiler not found: <compiler>` | 安装 C++ 编译器，或 `CXX=<compiler>` 指向目标可用编译器 |
| `CYCLE_TRACE_DIR does not contain code_mapper.py: <dir>` / `cannot find cycle-trace directory; pass --cycle-trace-dir DIR or set CYCLE_TRACE_DIR` | 传入包含 `code_mapper.py` 与 `pydpg.so` 的 CycleTrace share 目录（如 `--cycle-trace-dir <cycle-trace-install>/share/cycle-trace`） |
| `missing code_mapper.py: <path>` / `missing pydpg.so: <path>` / `missing bundled pybind11 headers: <path>` / `cannot find Python 3.12 headers under <path>` | 确认目录指向完整 CycleTrace Python plugin 目录，必要时修复安装目录或兼容软链 |
| `cycle-trace directory is not writable; rerun with sufficient permissions: <dir>` / `code_mapper.py is not writable; rerun with sufficient permissions: <path>` | 用有目标目录写权限的用户执行 |
| `code_mapper.py does not import os; refusing automatic patch` / `cannot find expected DPGMap.apply anchor; inspect code_mapper.py manually` | 当前 `code_mapper.py` 版本与预期 patch 锚点不一致，**停止自动 patch**；人工检查 CycleTrace 版本与 `code_mapper.py` 结构 |
| `pydpg_bulk import validation failed; not enabling fast path` | 检查 bundled Python/pybind11/链接与 rpath；修复后重跑，未通过前不要手工导出启用变量 |

### 反例与停止条件

1. **对普通采集或未启用 source-latency 的运行安装 helper**：无收益且会修改目标 CycleTrace 安装目录（写入 `pydpg_bulk.cpp/.so`、patch `code_mapper.py`）；只在 `ENABLE_SOURCE_LATENCY=true` + `--kernel-probe` + 写入耗时时使用。
2. **指向 `/opt/maca` 兼容软链或错误版本 share 目录**：可能与 `CYCLE_TRACE_BIN` 不匹配、找不到 `pydpg.so`/headers 或锚点失败；显式 `--cycle-trace-dir <cycle-trace-install>/share/cycle-trace`。
3. **安装/校验失败后仍手工 `export` 两个变量**：可能导入失败（strict 下直接抛错）或回退原路径；以脚本返回码与非空 exports 为准，失败时不要启用。
4. **只 patch `code_mapper.py` 而丢失 `pydpg_bulk.so`**：被判未完整安装并重建；不要手工删改这几个文件。
5. **未设 strict 把 warning 回退当作 fast path 已生效**：检查日志是否出现 `pydpg bulk fast path enabled` 且无 `WARNING:pydpg_bulk failed`；需要强制生效时设 `CYCLE_TRACE_PYDPG_BULK_STRICT=1`。
6. **把 `[pydpg-bulk] ERROR` 当 TR 错误查 09**：它不是 TR 链路；按本卡错误表处理，底层 kernel-probe plugin 问题仍按 TR-COL-014/015。
7. **新旧副本混用**：新版 `references/install_cycle_trace_pydpg_bulk.sh`（307 行）是 ensure 型，有已安装早退与 `--print-env`，日志走 stderr，import validation 失败即 die；旧顶层 `trace-report/scripts/install_cycle_trace_pydpg_bulk.sh`（256 行）无已安装早退/`--print-env`，日志走 stdout，始终重建并在末尾校验 import。固定 manifest sha256 对应的副本，不混用行号与行为描述。

## 相关卡

**何时跳转**：当你要确认 source-latency 严格输入、归因模型或报告门禁时，跳到 [trace-report-source-latency-attribution](trace-report-source-latency-attribution.md)；当 `[pydpg-bulk] ERROR` 之外的错误需要按 TR 码查时，跳到 [trace-report-troubleshooting](../../../kernel/shared/runbooks/trace-report-troubleshooting.md)。其余相关主题见下方。

- 排错与错误码：[trace-report-troubleshooting](../../../kernel/shared/runbooks/trace-report-troubleshooting.md)
- source-latency 归因：[trace-report-source-latency-attribution](trace-report-source-latency-attribution.md)
- kernel filter 与 usecase 拆分：[trace-report-kernel-filter-and-usecase-split](trace-report-kernel-filter-and-usecase-split.md)
- 工具链入口：[profiling-toolchain](../../../kernel/shared/guides/profiling-toolchain.md)
- C500 指标字典：[c500-profiler-metrics](c500-profiler-metrics.md)
- 报告证据契约：[profiling-report-evidence-contract](../../../kernel/shared/guides/profiling-report-evidence-contract.md)
- 静默不启动：[silent-no-launch](../../../kernel/shared/runbooks/silent-no-launch.md)
