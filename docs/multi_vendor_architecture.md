# 多厂商解耦与 MetaX 硬件独占范围

本文说明 `MetaX-Knowledge` 如何用声明式注册表区分「厂商强绑定知识」与「跨芯片共享知识」，保证 MetaX 独占卡不会泄漏到其他芯片厂商查询，并给出后续接入新厂商的零侵入清单。

## 1. `vendor` 与 `hardware_binding` 语义

每张卡在 frontmatter 声明两个正交字段：

| 字段 | 取值 | 含义 |
| --- | --- | --- |
| `vendor` | 具体厂商 ID（当前 `metax`）或 `shared` | 知识归属的芯片厂商；`shared` 表示厂商无关 |
| `hardware_binding` | `vendor_specific` / `hardware_agnostic` | 是否强绑定特定厂商硬件、平台常量或工具链 |

默认一致性规则（`knowledge_lint.py` 以 `vendor.binding_mismatch` / `registry.value` 强制）：

1. `vendor: shared` 只能搭配 `hardware_binding: hardware_agnostic`；具体厂商只能搭配 `vendor_specific`。
2. 落在厂商独占域/技术路径（`metax/*`、`runtime/maca/*`、`kernel/mctlass/*`、`kernel/mctriton/*`）的卡必须是该厂商 + `vendor_specific`。
3. 声明了具体厂商平台（如 `c500`、`c550`、`c600u`）的卡不能标 `shared` 或 `hardware_agnostic`，且 `vendor` 必须覆盖平台归属。
4. `claims[].scope.vendor` 如出现，也必须是已登记厂商或 `shared`。

查询隔离规则（`vendor_matches`）：

- 未传厂商过滤：全部返回。
- `requested_vendor` 为具体厂商（例如 `nvidia`）：仅返回该厂商卡，以及 `vendor: shared` 且 `hardware_binding: hardware_agnostic` 的卡（`include_shared=True` 时）。
- 其他厂商的 `vendor_specific` 卡**永不命中**，即使其 claim 声明 `scope.platforms: any`。
- `--vendor shared`：只返回 `shared` 卡。
- `--vendor-only`：禁止共享卡并强制 `hardware_binding=vendor_specific`。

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

CLI 新增过滤参数（离线 `search`、`discover`、`matrix`、`unified` 均支持）：

| 参数 | 说明 |
| --- | --- |
| `--vendor <id>` | 已登记厂商 ID 或 `shared`；未知值退出码 `2`（`arg.unknown_vendor`） |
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

# 按平台自动推导厂商：c500 -> metax，允许 shared 但阻断其他厂商 vendor_specific 卡
python3 scripts/knowledge_query.py search --query "SGLang SamplingParams" \
  --platform c500 --status all --json

# 查看厂商与绑定方式分布
python3 scripts/knowledge_query.py discover --status all --json
```
