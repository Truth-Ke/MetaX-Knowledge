---
name: source-ingest
description: 贡献模式：登记固定来源/快照/观测并离线验证、恢复资源。
---

# Source Ingest

## 触发例
- 新增来源 registry、snapshot、observation，或需要离线 verify/restore 固定快照。
- 来源许可/访问未知或本地缺件时需要明确状态。

## 调用命令
```bash
python3 .metax-knowledge/bin/resources.py verify --json
python3 .metax-knowledge/bin/resources.py restore --snapshot <snapshot_id> --out <local_dir> --json
python3 .metax-knowledge/bin/knowledge_lint.py --json
```

## 步骤与证据顺序
1. 登记 source_id、canonical_uri、owner、access、license；只用公开许可且固定修订的来源做普通迁移。
2. snapshot 记录完整 revision、文件 blob/sha256/行数或 remote_check；资源地址 SHA 必须与 snapshot 一致。
3. 许可未知/受限的来源明确标 `local_only`（来源许可/访问标记，与 status/正确性独立，stable 或 draft 均可能标记）；remote checked 与 local missing 分开记录，不伪造本地证据。
4. `restore` 只在离线本地对象可校验时写入；`verify` 区分缺件警告与哈希错误。
5. 固定提交、路径、行段与原始观测保留；外部源码与可再生成物留在 `artifacts/`；未被现役卡直接引用的快照/观测先核查历史消费者，不得按零引用自动删除。

## 停止条件
- 来源无许可/未固定、哈希不匹配、本地缺件且不能离线恢复、或需要联网下载时停止。

## 正例任务
- 固定 commit 的 snapshot verify 成功；篡改观测材料报 hash mismatch。

## 反例任务
- 把旧 Wiki unknown license 内容写成 stable 公开卡；用浮动 URL 或短 SHA 当固定来源。
