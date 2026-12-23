# 首搜偏题时怎么查

先把问题写成一句可核验的话。比如「在 C500 上，为什么分组 GEMM 调用成功却没有写结果？」这里有三个要分别查清的事实：哪个入口返回成功、分组元数据是否有效、有没有实际写回。平台是过滤条件，别靠标题里的型号判断。

以下命令在安装项目根目录用 Bash 运行。假设目标是 C500。实际使用时把用户明确的条件放在每次查询的公共参数中，分支、SDK 等用原来的 scope。原生入口特有的合同条件继续在原生入口执行。

```bash
q=.agents/skills/knowledge-query/scripts/knowledge_query.py
python3 "$q" discover --json
filters=(--platform c500 --status stable -k 5 --json)
python3 "$q" search "${filters[@]}" --query 'mcTlass 返回成功但输出没变'
```

## 按首轮结果选下一步

| 观察 | 下一步 | 怎么判断是否有用 |
| --- | --- | --- |
| 已有精确报错或符号 | 用 literal 查连续原文。报错去掉时间、地址，保留稳定错误片段 | 在正文确认完整标识符及调用方，子串也会命中 |
| 记不清写法 | 用 text 分别试已知别名、缩写、连字符或空格变体，按路径去重 | 名字近似只能提供线索，必须核对对象和参数 |
| 中文口语没有直达 | 保留对象和症状，去掉问候、泛词。可加同义英文副查询 | 比较两次候选，副查询可能稀释首搜 |
| 命中很多无关页 | 补最有辨识度的参数、错误码或阶段，别继续堆背景词 | 标题只重合 Python、API 或平台名时放弃该候选 |
| 一个问题有多个条件 | 拆成独立子问题，逐项读正文，再核对适用范围交集 | 不把两条不同分支的事实拼成一个配置保证 |

```bash
# 元数据和返回路径分开查
python3 "$q" search "${filters[@]}" --query 'm_num_tiles_indptr' --match literal
python3 "$q" search "${filters[@]}" --query 'seg_indptr 空组'
# 想看算子契约时才加类型。兼容入口用目录名 operators，区分大小写。
python3 "$q" search "${filters[@]}" --query '分组矩阵乘' --alt-query 'grouped GEMM' --match text --type operators
```

打开命中记录的 `local_path`，从入口沿相关链接读到契约或失败条件。元数据卡能解释如何识别空组。返回路径卡能说明哪条分支可能提前返回。没有本次执行记录，不能据此说这次一定走了该分支。

## 框架问题分两层查

搜框架名会混入大量调用方。先确认通用契约，再缩小到适配层。如果用户已限定领域或技术，保留原条件，不把范围外的机制当证据。

```bash
python3 "$q" search "${filters[@]}" --query 'register_fake'
python3 "$q" search "${filters[@]}" --domain inference --technology vllm --query 'vLLM-MetaX 自定义算子'
```

分别核对假实现的元信息和框架如何注册算子。只有注册记录时，无法确认某次请求实际调用了哪个内核。

## 什么情况下停止

- 例如要核实拼写为 `mcDefinitelyMissingV9` 的接口，先查原串。即使替换为相近的真实 API 查到了用法，也只能说原串在本次范围内未查到。不要替用户改接口名。
- 如果改写只重复出现同一批不相关卡，说明检索条件和未解决的子问题。能回答的部分分别列已读卡 ID、范围、证据和限制。
- 若命令失败、索引过期或别名冲突，先处理错误。空结果才进入改写流程。普通查询不改卡、不自动建索引。
