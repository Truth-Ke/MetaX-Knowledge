# vLLM plugin-registration

<!-- BEGIN MANAGED NAVIGATION -->
本目录尚未在导航注册表中登记，以下条目由生成器按卡片元数据自动汇总；可在 `governance/registries/navigation.yaml` 补充中文标题、导语与主题分组。

> 状态（含子目录）：稳定版（stable）1 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 目录直属卡片

#### 稳定版（stable）
- [vLLM-MetaX（MACA fork，pin 2b99eff7）插件入口点：platform/general 插件与惰性全局补丁](entrypoints.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [vLLM-MetaX（MACA fork，pin 2b99eff7）插件入口点：platform/general 插件与惰性全局补丁](entrypoints.md) — 基于 vLLM-MetaX MACA fork 固定提交 2b99eff7 与上游 vLLM 提交 a19af6de，说明 pyproject 入口点、平台类返回、general 插件首次调用时的全局补丁与注册表导入顺序；包含 MacaPlatformBase 的 device_type=cuda、device_name=maca 等类常量与 vllm.device_allocator.cumem allocator 重定向的静态接口定义（platforms:any，仅源码声明），以及 MACA 插件实现/设备支持范围（unknown，不声明可运行性）。 (`inference/vllm/guides/plugin-registration/entrypoints`, stable)
<!-- END GENERATED INDEX -->
