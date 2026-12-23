# 从算子契约查到可验证的优化方案

先用 `discover` 查看覆盖范围。默认检索 stable，引用时保留卡片 ID、状态、审核阶段、`local_only` 和来源限制。
平台、SDK 等条件应在同一条 claim 上成立。

## 查不到完整契约时

查询成功但 `hits=[]`，只说明当前过滤条件下缺少匹配。保留目标条件，按实际数据流选择检索词。
可以从入口符号找实现，从布局、归约或输出变换找可组合的原语，也可以按观测到的瓶颈找诊断方法。
用 `read` 核对候选的适用条件、源码位置和待验证项。遇到别名歧义改用完整 ID，遇到参数或索引错误先修复查询。

源码能说明哪些分支可能执行。要确认生产命中，需核对目标配置、已加载实现和实际调用。
功能关闭时按目标场景排期。若实际走了回退分支，先找触发条件。
缺少运行记录时先做小样本探测。`chips: unknown` 只表示芯片信息缺失。

## 示例 · 在已安装的项目中查询带掩码的分组矩阵乘

以 C500 和 SDK 3.8.2.6 为例。先查完整契约。若返回空集合，保留平台条件，
从掩码语义查 MCTlassEx 的接口，再查 MCTlass Base 的布局约束。

```bash
python3 .metax-knowledge/bin/knowledge_query.py discover --json
python3 .metax-knowledge/bin/knowledge_query.py search --operator grouped-gemm --contract grouping=masked --platform c500 --json
python3 .metax-knowledge/bin/knowledge_query.py search "masked grouped GEMM" --platform c500 --sdk 3.8.2.6 --json
python3 .metax-knowledge/bin/knowledge_query.py read kernel/mctlass/apis/mctlass-ex-masked-grouped-gemm --json
python3 .metax-knowledge/bin/knowledge_query.py search "mctlass layout" --platform c500 --sdk 3.8.2.6 --json
python3 .metax-knowledge/bin/knowledge_query.py read kernel/mctlass/apis/mctlass-layout --json
python3 .metax-knowledge/bin/knowledge_query.py read kernel/shared/guides/mctlass --json
```

从搜索结果选择与掩码和布局匹配的卡片。分别核对 Ex 预编译包、目标 SDK 头文件和公开源码的版本。
用目标环境验证需要的实例能否编译、加载并被调用。

要判断慢在掩码处理还是矩阵计算，可固定形状和有效元素总量，改变有效元素在各组的分布。
先用独立参考检查结果和空组边界。随后在相同输入上成对测量部署路径和候选，
对照设备时间与包含重排、分派的整次调用时间。只有接口证据时，性能保留为待测。
