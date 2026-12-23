# MACA 软件栈概念

<!-- BEGIN MANAGED NAVIGATION -->
本页收录 MACA 术语表与已退役概念卡；退役条目仅保留历史导航，不作为推荐入口。

> 状态（含子目录）：稳定版（stable）1 张 · 草稿（draft）0 张 · 已废弃（deprecated）2 张。

## 主题导航

### 术语表

#### 稳定版（stable）
- [MACA 术语表：硬件单元、软件并行、性能指标与操作术语（源仓 glossary 口径）](maca-glossary.md)

### 硬件能力与性能问题

#### 已废弃（deprecated）
- [C550 是否支持 FP4/FP8 数据路径（unsupported legacy conjecture，退役）](hyp-c550-fp4.md)
- [C550 高并发性能劣化的根因与阈值（unsupported legacy conjecture，退役）](hyp-c550-perf.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [C550 是否支持 FP4/FP8 数据路径（unsupported legacy conjecture，退役）](hyp-c550-fp4.md) — 退役的 unsupported legacy conjecture：KernelWiki 无 C550 主机/FP4 能力声明，FP8 attention/KV 受限且有负向信号；v0522 代码放行不证明硬件能力，原假设无正证。 (`metax/maca/concepts/hyp-c550-fp4`, deprecated)
- [C550 高并发性能劣化的根因与阈值（unsupported legacy conjecture，退役）](hyp-c550-perf.md) — 退役的 unsupported legacy conjecture：KernelWiki 记录无 C550 主机与任何 C550 测量；旧社区 QPS/利用率口径无可核验一手记录；v0522 代码配置点不是根因或阈值证据。 (`metax/maca/concepts/hyp-c550-perf`, deprecated)
- [MACA 术语表：硬件单元、软件并行、性能指标与操作术语（源仓 glossary 口径）](maca-glossary.md) — 以源仓 metax_kernelopt_wiki/wiki/ref/glossary.md 为唯一来源的 MACA 术语速查：硬件 19 项（DPC/AP/PEU/VPG/DPE/CPE/SPE/MPE/TPE/RM/Lane/Warp/DRAM/SRAM/VL1/SL1/IL1/Dcache L1/WSM）、软件 7 项（Kernel/Grid/Block/Thread/SIMT/SIMD/Occupancy）、性能 9 项（FLOP/FLOPS/AI/HFU/MFU/Roofline/Bank Conflict/Coalescing/Transaction）与操作 6 项（FMA/GEMM/SGEMM/HGEMM/Reduction/Tiling）；标注源仓用 Warp 指 64 线程（本仓统一 wave）、DPC 13 vs 13-14 AP 冲突、WSM “每个 AP 独占”措辞与多 block 共享边界、源 glossary 无 LDS/STS 词条。 (`metax/maca/concepts/maca-glossary`, stable)
<!-- END GENERATED INDEX -->
