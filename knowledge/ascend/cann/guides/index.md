# 指南

<!-- BEGIN MANAGED NAVIGATION -->
本目录尚未在导航注册表中登记，以下条目由生成器按卡片元数据自动汇总；可在 `governance/registries/navigation.yaml` 补充中文标题、导语与主题分组。

> 状态（含子目录）：稳定版（stable）0 张 · 草稿（draft）2 张 · 已废弃（deprecated）0 张。

## 主题导航

### 目录直属卡片

#### 草稿（draft）
- [Ascend C、CATLASS、Triton-Ascend 与 HCCL CCU 算子开发边界（CANN 8.0/9.x 历史参考）](ascend-c-catlass-triton-and-hccl.md)
- [CANN 搬运尾部、流水同步、分块键、形状、矩阵、精度、量化、注意力、索引与路由边界（历史参考）](cann-pipeline-copy-tiling-and-numerics.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [Ascend C、CATLASS、Triton-Ascend 与 HCCL CCU 算子开发边界（CANN 8.0/9.x 历史参考）](ascend-c-catlass-triton-and-hccl.md) — 汇总 Ascend 910B2/Ascend 通用的 Triton-Ascend 块形状与循环降级、Ascend C 搬运/内存 API 与 host/device tiling、CATLASS 分块求逆与动态布局/DLPack 步长换算、HCCL CCU AllGather 启动参数与 PyPTO 变秩/分块等 8 篇历史笔记及离线核对例；全部为 reference_only，未在当前目标机独立复验。 (`ascend/cann/guides/ascend-c-catlass-triton-and-hccl`, draft)
- [CANN 搬运尾部、流水同步、分块键、形状、矩阵、精度、量化、注意力、索引与路由边界（历史参考）](cann-pipeline-copy-tiling-and-numerics.md) — 高密度提炼 10 篇 CANN 9.x 指导文档（cann-copy/pipeline/tiling/shape/matrix/numerics/quant/attention/indices/routing）：覆盖 32B 对齐与 65535 块上限、DataCopyPad 尾部、双缓冲与 Set/Wait 配对、tiling key 位域公式 2+(5<<2)=22、广播 [2,0,3]、K 分段矩阵、FP32 求和顺序、FP4/INT4 低位解码、页表与 RoPE 逻辑位置、重复写语义与多卡收发矩阵；全部 reference_only 历史资料。 (`ascend/cann/guides/cann-pipeline-copy-tiling-and-numerics`, draft)
<!-- END GENERATED INDEX -->
