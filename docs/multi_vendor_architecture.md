# 多厂商解耦与 MetaX 硬件独占范围

本文说明 `MetaX-Knowledge` 如何用声明式注册表区分「厂商强绑定知识」与「跨芯片共享知识」，保证 MetaX 独占卡不会泄漏到其他芯片厂商查询，并给出后续接入新厂商的零侵入清单。

## 1. `vendor` 与 `hardware_binding` 语义

每张卡在 frontmatter 声明两个正交字段：

| 字段 | 取值 | 含义 |
| --- | --- | --- |
| `vendor` | 具体厂商 ID（当前已登记 10 厂商：`metax`、`ascend`、`iluvatar`、`ppu`、`biren`、`cambricon`、`hygon`、`nvidia`、`kunlun`、`enflame`）或 `shared` | 知识归属的芯片厂商；`shared` 表示厂商无关 |
| `hardware_binding` | `vendor_specific` / `hardware_agnostic` | 是否强绑定特定厂商硬件、平台常量或工具链 |

默认一致性规则（`knowledge_lint.py` 以 `vendor.binding_mismatch` / `registry.value` 强制）：

1. `vendor: shared` 只能搭配 `hardware_binding: hardware_agnostic`；具体厂商只能搭配 `vendor_specific`。
2. 落在厂商独占域/技术路径（如 `metax/*`、`runtime/maca/*`、`kernel/mctlass/*`、`kernel/mctriton/*`、`ascend/*`、`hygon/*`、`nvidia/*`、`cambricon/*`、`enflame/*`）的卡必须是该厂商 + `vendor_specific`。
3. 声明了具体厂商平台（如 `c500`/`c550`/`c600u`、`ascend-910b2`/`910c`/`950`、`nvidia-h100`/`h200`/`b200`、`dcu-bw1000`/`bw200`、`cambricon-mlu590`、`iluvatar-bi-v150`、`ppu-zw810e`、`biren-br106m`、`kunlun-p800`、`enflame-s60`）的卡不能标 `shared` 或 `hardware_agnostic`，且 `vendor` 必须覆盖平台归属。
4. `claims[].scope.vendor` 如出现，也必须是已登记厂商或 `shared`。

查询隔离规则（`resolve_effective_vendor` + `vendor_matches`）：

- **默认芯片/厂商为 `metax`（沐曦）**：调用 `search` / `matrix` / `unified_search` / 兼容 CLI `search` 时，若未显式传 `--vendor`、`--platform` 或其他厂商的独占 `--domain`/`--technology`，`resolve_effective_vendor()` 自动采用 `vendors.yaml` 的 `default_vendor: metax`，仅返回 `metax` 卡与 `shared / hardware_agnostic` 卡，**绝不泄漏其他 9 个厂商的 `vendor_specific` 卡及 `draft_hints`**。
- **跨厂商全局视图**：显式传 `--vendor all`（或 `vendor="all"`）可关闭厂商隔离，跨全部 10 个厂商与 `shared` 检索；未过滤的 `discover` 返回全仓目录分布，并在结果中标明 `default_vendor: "metax"` 与 `vendors` 明细。
- **自动厂商推导**：传 `--platform <chip>`（如 `ascend-910b2`、`nvidia-b200`、`dcu-bw1000`）或独占域/技术（如 `--domain nvidia`、`--technology cann`）时自动推导对应厂商；若项目配置了默认平台（如 `c500`），显式传入其他 `--vendor`、`--vendor all`、`--hardware-binding hardware_agnostic` 或异厂商 `--domain` 时不会被默认平台静默覆盖。
- `requested_vendor` 为具体厂商（例如 `nvidia`）：仅返回该厂商卡，以及 `vendor: shared` 且 `hardware_binding: hardware_agnostic` 的卡（`include_shared=True` 时）。
- 其他厂商的 `vendor_specific` 卡**永不命中**，即使其 claim 声明 `scope.platforms: any`。
- `--vendor shared`：只返回 `shared` 卡。
- `--vendor-only`：禁止共享卡并强制 `hardware_binding=vendor_specific`。
- `search`、`matrix`、`discover`、`unified_search` 与兼容 CLI `search` 均在返回 JSON 中携带 `effective_vendor` 字段。

旧卡缺少显式字段时，`resolve_card_vendor()` 按确定性规则回退：独占路由 → `fm.platforms` → `claims[].scope.platforms` → 否则 `shared/hardware_agnostic`。

## 2. 注册表与深模块接口

### `governance/registries/vendors.yaml`

单一事实来源，声明：

- `default_vendor` / `shared_vendor` / `hardware_bindings`；
- 每个厂商的 `display_name`、`platforms`、`exclusive_domains`、`exclusive_technologies`、`sdks`、`anchor_tokens`。

`load_governance()` 将其载入 `gov["vendors"]`；若最小测试夹具缺少该文件，则依据 `values.yaml` 合成等价默认注册表，避免单元测试崩溃。

### `scripts/metax_knowledge/vendors.py`

核心引擎只依赖该模块，不硬编码厂商名：

- `VendorKnowledgePlugin`（`typing.Protocol`，`runtime_checkable`）定义 `vendor_id`、`display_name`、`platforms`、`exclusive_domains`、`exclusive_technologies`、`owns_platform()`、`anchor_regex()`、`matches_scope()`。
- `RegistryVendorPlugin` + `load_vendor_plugins(gov)` 从 `vendors.yaml` 构造插件。
- `load_vendor_registry` / `registered_vendors` / `all_allowed_vendors` / `vendor_for_platform` / `exclusive_vendor_for_route` / `resolve_card_vendor` / `vendor_matches` / `dynamic_vendor_anchor_regex`。

### 引擎接入点

- **索引**：`index.py` 格式版本升至 `4`，`cards` 表新增 `vendor`、`hardware_binding` 两列及索引；构建时调用 `resolve_card_vendor()`。
- **范围**：`scope.py` 将 `vendor` 纳入允许维度；`evaluate_scope_states()` 在查询显式携带 `vendor` 或可映射到厂商的 `platform` 时，拒绝声明冲突 `vendor` 或异厂商具体平台的 claim，但不改变既有维度计数。
- **领域门禁**：`scope_gate.py` 的允许域与锚点由已登记厂商动态生成（`dynamic_vendor_anchor_regex`），新增厂商无需改代码即可通过；显式 `vendor: metax` 的外厂商多芯片汇编仍被拒绝。
- **查询/在线**：`query.py` 与 `online.py` 统一执行 `vendor_matches`，过滤发生在 `QueryPlan` 语料统计之前。

插件使用示意：

```python
from metax_knowledge.vendors import load_vendor_plugins, vendor_matches

plugins = load_vendor_plugins(gov)
plugin = plugins["metax"]
assert plugin.owns_platform("c500")
assert plugin.matches_scope("metax", "vendor_specific", "metax")
assert not vendor_matches("metax", "vendor_specific", requested_vendor="nvidia")
```

## 3. 接入新芯片厂商（4 步零侵入清单）

1. 在 `governance/registries/vendors.yaml` 的 `vendors` 下新增条目，声明 `display_name`、`platforms`（如 `[h100, h200]`）、`exclusive_domains`、`exclusive_technologies`、`sdks`、`anchor_tokens`（如 `[h100, h200, nvidia]`）。
2. 在 `governance/registries/values.yaml` 追加新平台与厂商 ID；若需要独立知识域或 Profile，再在 `governance/registries/routes.yaml` 注册路由，无需修改任何 Python 代码。
3. 为新卡声明 `vendor` + `hardware_binding`，并在 `platforms` / `claims[].scope.platforms` 写具体平台；共享知识卡保持 `vendor: shared`、`hardware_binding: hardware_agnostic`。
4. 重建索引并运行门禁：`python3 scripts/knowledge_index.py build`、`python3 scripts/knowledge_lint.py --json`、`python3 scripts/knowledge_scope_gate.py --json`，再跑测试与检索评测。

## 4. 查询与在线事件接口

CLI 新增过滤参数（离线 `search`、`discover`、`matrix`、`unified` 与兼容 CLI `search` 均支持）：

| 参数 | 说明 |
| --- | --- |
| `--vendor <id\|shared\|all>` | 已登记厂商 ID、`shared` 或 `all`（跨厂商全局视图）；省略时默认 `metax`（沐曦）；未知值退出码 `2`（`arg.unknown_vendor`） |
| `--hardware-binding <value>` | `vendor_specific` / `hardware_agnostic`；未知值退出码 `2`（`arg.unknown_hardware_binding`） |
| `--vendor-only` | 仅返回具体厂商的 `vendor_specific` 卡，排除共享卡 |

- `--platform c500` 会自动推导 `vendor=metax`：允许 `metax` 卡与 `shared/hardware_agnostic` 卡命中（保持既有检索评测），同时阻断其他厂商的 `vendor_specific` 卡。
- `search` / `read` 命中对象附带 `vendor`、`hardware_binding`；`matrix` 行同样携带；`discover` 返回 `vendors` 与 `hardware_bindings` 分布。
- 在线检索：`unified_search(..., vendor=..., hardware_binding=..., vendor_only=...)` 透传到离线检索与在线条目过滤；在线条目不单独存 `vendor`，按 `platform` 推导归属（`any`/`unknown`/空视为共享），异厂商观测不会跨厂商泄漏。

示例：

```bash
# 仅返回 MetaX 硬件强绑定卡（排除 shared 卡）
python3 scripts/knowledge_query.py search --query "C500 RMSNorm" \
  --vendor metax --vendor-only --platform c500 --json

# 按平台自动推导厂商：c500 -> metax，允许 shared 但阻断其他 9 个厂商的 vendor_specific 卡
python3 scripts/knowledge_query.py search --query "SGLang SamplingParams" \
  --platform c500 --status all --json

# 默认芯片为 metax（沐曦）：不传 --vendor/--platform 时仅返回 metax + shared，永不泄漏其他 9 厂商
python3 scripts/knowledge_query.py search --query "vLLM 模型迁移基线" --status all --json

# 跨厂商全局检索：显式传 --vendor all
python3 scripts/knowledge_query.py search --query "LLM 算子构建与精度探针矩阵" --vendor all --status all --json

# 定向查询已合入的其他厂商 draft 卡（自动隔离 MetaX 与其他厂商）
python3 scripts/knowledge_query.py search --query "SM100 TMEM 128 lane" \
  --platform nvidia-b200 --status all --json
python3 scripts/knowledge_query.py search --query "gfx936 flash grouped moe" \
  --vendor hygon --vendor-only --status draft --json

# 查看 10 厂商 + shared 与绑定方式分布（含 default_vendor: metax）
python3 scripts/knowledge_query.py discover --status all --json
```

## 5. 当前已登记的 10 厂商与平台覆盖（594 卡）

| 厂商 (`vendor`) | 平台 ID (`platforms`) | 独占路由 / 技术 | 卡数 (`stable` / `draft`) |
| --- | --- | --- | --- |
| `metax` | `c500`, `c550`, `c600u` | `metax/*`, `runtime/maca/*`, `kernel/{mctlass,mctriton}/*` | 312 stable + 80 draft (+2 deprecated) |
| `shared` | `any` / 省略（跨芯片共享） | — | 164 stable |
| `ascend` | `ascend-910b2`, `ascend-910c`, `ascend-950` | `ascend/{hardware,cann}/*` | 12 draft |
| `hygon` | `dcu-bw1000`, `dcu-bw200` | `hygon/hardware/*` | 4 draft |
| `cambricon` | `cambricon-mlu590` | `cambricon/hardware/*` | 4 draft |
| `ppu` | `ppu-zw810e` | `ppu`（按需建目录） | 4 draft |
| `iluvatar` | `iluvatar-bi-v150` | `iluvatar`（按需建目录） | 3 draft |
| `biren` | `biren-br106m` | `biren`（按需建目录） | 3 draft |
| `nvidia` | `nvidia-h100`, `nvidia-h200`, `nvidia-b200` | `nvidia/hardware/*` | 3 draft |
| `kunlun` | `kunlun-p800` | `kunlun`（按需建目录） | 2 draft |
| `enflame` | `enflame-s60` | `enflame/hardware/*` | 1 draft |
