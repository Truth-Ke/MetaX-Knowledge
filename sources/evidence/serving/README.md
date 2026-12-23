# Serving 概念卡概念推导检查与 pin 审计

本目录是 serving 批次 54 张概念卡的本地可复现证据，不是硬件实测或性能基准。

## 文件

- `derive_checks.py`：纯 Python 标准库算术脚本，对 54 张卡各做 1 个概念推导/不等式/边界检查；所有示例中的带宽、算力、时延若未标明来自源码或观测，均为显式假设的算术输入，不代表 MetaX 任何卡型。
- `results.txt`：由 `derive_checks.py` 确定性生成的检查结果（54 行 `[OK]`），卡片的“推导算例”数字与此一致。
- `pin_catalog.md`：固定 git 修订、仓库范围说明与 vLLM-metax 插件关键词探测记录；用于说明“插件内未找到某实现”或“本 pin 不含上游 vLLM core”的可复现边界，不把单词命中当作功能存在。
- `../../snapshots/serving-*.yaml` 与 `../../registry/serving-vllm-metax.yaml`：本批次引用的固定文件 blob/sha256/lines 与来源登记。

## 复现

先将对应仓库的本地只读克隆路径导出为环境变量（占位符名称；`pin_catalog.md` 中的探测命令使用 `VLLM_METAX_REPO`）：

```bash
export SGLANG_REPO=/path/to/sglang
export VLLM_METAX_REPO=/path/to/vLLM-metax
export MCOPLIB_REPO=/path/to/mcoplib
export KERNELWIKI_REPO=/path/to/MetaX-KernelWiki

python3 sources/evidence/serving/derive_checks.py \
  --output sources/evidence/serving/results.txt

# 固定源码读取（只读）
git -C "$SGLANG_REPO" show \
  dab234654b0630d30c7041d0239154188b20c35c:<path>
git -C "$VLLM_METAX_REPO" show \
  2b99eff74caa80616ad5b9afd20502b34b194ed1:<path>
git -C "$MCOPLIB_REPO" show \
  39511c53f37e309128284b5fd0097cbe3ee721de:<path>
git -C "$KERNELWIKI_REPO" show \
  738a12684143734c19ebe749b4ee0990f82470ff:<path>
```

## 边界

- 推导检查只验证公式、计数、索引与阈值方向；不建立任何真实硬件性能、其他形状/数据类型/模型、或安装版本行为。
- 唯一与设备相关的引用是既有观测 `sources/observations/obs-c500-sglang-sampling-20261218.yaml`（仅单张 C500、单个已安装 SGLang 版本、37 个参数用例与 5 个采样核输入）。
- vLLM-metax pin 是硬件插件仓库（`vllm_metax/`、`csrc/`），不含上游 `vllm/` core 调度器；卡片对 vLLM 的代码断言仅限插件侧，未对上游 core 行号做断言。
- KernelWiki `data/hardware-profiles.yaml` 的 C500 容量为 runtime-query verified；其 HBM 带宽条目在源文件中标为 `verification: pending`，因此本批次只把它们作为“参数需按平台证据分级”的反例，不用于算性能结论。
