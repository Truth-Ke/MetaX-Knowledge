# 检查来源版本变化

将同一来源的两个快照 ID 或本地清单分别填入 `OLD` 和 `NEW`，在知识仓根目录执行以下命令。

```bash
python3 .agents/skills/knowledge-ingest/scripts/version_scan.py \
  --old "$OLD" --new "$NEW" --out artifacts/scan/report.json \
  --queue artifacts/scan/queue.json --json
```

先看 `comparable`。缺文件或无法比较时，应补齐证据。再核对 `changed_files`、`direct_hits` 和 `unmapped_changed_files`。关联卡仅作为候选，按改动位置和适用范围复核。扫描不会改卡或自动提升状态。
