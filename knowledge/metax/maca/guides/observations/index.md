# observations

<!-- BEGIN MANAGED NAVIGATION -->
本页按实测主题汇总 C500 实机观测卡；每张卡只覆盖其记录的二进制哈希、SDK/框架版本、命令与输入，不把单次观测外推到其他环境。

> 状态（含子目录）：稳定版（stable）5 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 设备属性与 mcTlass dense GEMM

#### 稳定版（stable）
- [C500 实机观测：MACA 3.10.1 设备属性、已安装 mcTlass 2.10.0 头文件与最小 dense GEMM（2026-12-21）](c500-mctlass-dense-gemm-20261221.md)

### mcoplib 算子与 SGLang 采样

#### 稳定版（stable）
- [C500 实机观测：已安装 mcoplib.op.rms_norm BF16 正确性](c500-mcoplib-rmsnorm-bf16.md)
- [C500 实机观测：已安装 mcoplib.op.rotary_embedding BF16 正确性](c500-mcoplib-rope-bf16.md)
- [C500 实机观测：SGLang SamplingParams 与采样核（2026-12-18）](c500-sglang-sampling-params-op.md)

### 合并知识实机复验与噪声底

#### 稳定版（stable）
- [C500 实机观测：合并知识声明、跨芯片契约与噪声底验证（2026-12-24）](c500-knowledge-merge-verification-20261224.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [C500 实机观测：合并知识声明、跨芯片契约与噪声底验证（2026-12-24）](c500-knowledge-merge-verification-20261224.md) — 在单张空闲 MetaX C500（GPU 4，C500 MACA 3.10.1 container，torch 2.10.0+metax3.10.1.3，mxcc 1.0.0 a4e493749b）上实测 Wave64 64-bit ballot/6 步 shuffle、RoPE FMA 收缩与显式 rn 差异、BF16 中点偶数舍入、1048576 元素 vector_add 31 对 A/A 与 A/B 噪声底/带宽/95% bootstrap CI、200 次小核 FP64 shuffle 延迟分布，以及 GELU、BMM K=1、Split-KV LSE、稀疏过滤、GDN/KDA/FlashMLA/stride key 与 RMSNorm/SiLU 契约；仅绑定该单卡容器与探针。 (`metax/maca/guides/observations/c500-knowledge-merge-verification-20261224`, stable)
- [C500 实机观测：已安装 mcoplib.op.rms_norm BF16 正确性](c500-mcoplib-rmsnorm-bf16.md) — 在单张 MetaX C500 上对已安装二进制 mcoplib 0.4.13+g7419a0a（op.so SHA256 e645d538…）运行 rms_norm（BF16 输入/权重，eps=1e-6，rms_div=false，无残差），与 FP32 PyTorch 参考对比：3 个精确形状全部通过，输出与 bf16 舍入参考逐元素一致；仅绑定该二进制与这些输入。 (`metax/maca/guides/observations/c500-mcoplib-rmsnorm-bf16`, stable)
- [C500 实机观测：已安装 mcoplib.op.rotary_embedding BF16 正确性](c500-mcoplib-rope-bf16.md) — 在单张 MetaX C500 上对已安装二进制 mcoplib 0.4.13+g7419a0a（op.so SHA256 e645d538…）运行 rotary_embedding（BF16 packed QKV，NeoX rotate-half，FP32 cos/sin），与 FP32 PyTorch 参考对比：3 组精确小配置全部通过；仅绑定该二进制与这些输入。 (`metax/maca/guides/observations/c500-mcoplib-rope-bf16`, stable)
- [C500 实机观测：MACA 3.10.1 设备属性、已安装 mcTlass 2.10.0 头文件与最小 dense GEMM（2026-12-21）](c500-mctlass-dense-gemm-20261221.md) — 在单张空闲 MetaX C500（GPU 0）容器内实测 torch 设备属性（104 AP、wave 64、shared_memory_per_multiprocessor/block/optin 均 65536 B 等）与版本，核对 /opt/maca-3.10.1/include/mctlass 2.10.0 头文件哈希（无 Git 修订），并用已安装 mcTlass 编译运行 BF16 128³ MacaGemmGrouped 单问题 dense GEMM（哨兵、显式同步、CPU double 参考全部通过）；仅绑定该环境与模板。 (`metax/maca/guides/observations/c500-mctlass-dense-gemm-20261221`, stable)
- [C500 实机观测：SGLang SamplingParams 与采样核（2026-12-18）](c500-sglang-sampling-params-op.md) — 在单张 MetaX C500 容器内对已安装 SGLang 0.5.19+512ddff883.maca3.10.1.13 做短测试：CPU/Python-only SamplingParams greedy 与无效 top_p/limits 37/37 通过；cuda:0 采样 renorm 核与 CPU FP32 参考 5/5 通过；不使用服务器或 KV cache。 (`metax/maca/guides/observations/c500-sglang-sampling-params-op`, stable)
<!-- END GENERATED INDEX -->
