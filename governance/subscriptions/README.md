# Declarative Flow Subscriptions

Add one YAML file (`<flow_id>.yaml`) in this directory to connect any external optimization, profiling, migration, or troubleshooting Flow to `MetaX-Knowledge` without modifying core knowledge code.

## Minimal Contract

- `schema_version`: `"metax.subscription.v1"`
- `flow_id`: unique identifier matching the emitter's `--flow` / `flow_id`
- `domain`: `inference | kernel | metax | runtime`
- `stages[]`: stages allowed to contribute artifacts, their file formats (`json | jsonl | markdown | text`), dot-path field mappings, and contribution kinds.

## Quick Commands

```sh
python3 scripts/knowledge_collect.py subscriptions --json
python3 scripts/knowledge_collect.py emit --flow recipe-tuning --stage round_report --workdir <dir> --run-id <id>
python3 scripts/knowledge_worker.py --agent claude --mode all
python3 scripts/knowledge_query.py unified --query "sglang decode" --platform c500 --json
```
