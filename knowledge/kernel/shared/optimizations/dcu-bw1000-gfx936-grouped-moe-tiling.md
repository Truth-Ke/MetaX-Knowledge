---
type: Optimization
title: Hygon DCU BW1000 gfx936 Grouped MoE 分块选择规律（9 篇历史配置蒸馏，含 Triton 3.2/3.6）
description: 蒸馏海光 DCU BW1000（gfx936）Grouped MoE 的 9 篇历史配置与负载文档：赛题分组约束与十二组负载、fp4/int4/int8/w16a16 的 MODE 路径分块、Triton 3.2（60 节 1024 项）与 Triton 3.6（106 节 1746 项）的 BLOCK_SIZE/N_TILES_PER_CTA/USE_MLS_LOAD/schedule_hint/kpack/num_warps/num_stages 统计与切换规律、MODE 枚举警示与缺键回退；全部为 reference_only 历史配置，无 BW1000 实机验收速度结论。
tags:
- task.optimization
- task.implementation
- topic.operators
- topic.performance
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: gfx936-flash-grouped-moe-fp4-w4a16
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw1000/gfx936-flash-grouped-moe-fp4-w4a16.md
  locator: all/dcu-bw1000/gfx936-flash-grouped-moe-fp4-w4a16.md
  role: reference
- key: gfx936-flash-grouped-moe-int4-w4a16
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw1000/gfx936-flash-grouped-moe-int4-w4a16.md
  locator: all/dcu-bw1000/gfx936-flash-grouped-moe-int4-w4a16.md
  role: reference
- key: gfx936-flash-grouped-moe-int8-w4a8
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw1000/gfx936-flash-grouped-moe-int8-w4a8.md
  locator: all/dcu-bw1000/gfx936-flash-grouped-moe-int8-w4a8.md
  role: reference
- key: gfx936-flash-grouped-moe-int8-w8a16
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw1000/gfx936-flash-grouped-moe-int8-w8a16.md
  locator: all/dcu-bw1000/gfx936-flash-grouped-moe-int8-w8a16.md
  role: reference
- key: gfx936-flash-grouped-moe-int8-w8a8
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw1000/gfx936-flash-grouped-moe-int8-w8a8.md
  locator: all/dcu-bw1000/gfx936-flash-grouped-moe-int8-w8a8.md
  role: reference
- key: gfx936-flash-grouped-moe-triton-3-2
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw1000/gfx936-flash-grouped-moe-triton-3-2.md
  locator: all/dcu-bw1000/gfx936-flash-grouped-moe-triton-3-2.md
  role: reference
- key: gfx936-flash-grouped-moe-triton-3-6
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw1000/gfx936-flash-grouped-moe-triton-3-6.md
  locator: all/dcu-bw1000/gfx936-flash-grouped-moe-triton-3-6.md
  role: reference
- key: gfx936-flash-grouped-moe-w16a16
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw1000/gfx936-flash-grouped-moe-w16a16.md
  locator: all/dcu-bw1000/gfx936-flash-grouped-moe-w16a16.md
  role: reference
- key: grouped-moe-routing
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/dcu-bw1000/grouped-moe-routing.md
  locator: all/dcu-bw1000/grouped-moe-routing.md
  role: reference
aliases:
- dcu-bw1000-gfx936-grouped-moe-tiling
- Hygon BW1000 Grouped MoE
- gfx936 flash-grouped-moe
- BW1000 Triton 3.6 MoE
- MODE 枚举 分块
- Hygon
- DCU
- BW1000
- gfx936
- hipprof
- BoltOPs
- 海光
platforms:
- dcu-bw1000
vendor: hygon
hardware_binding: vendor_specific
claims:
- id: gfx936-moe-routing-load
  kind: doc
  section: 分组约束与十二组负载
  scope:
    platforms:
    - dcu-bw1000
    vendor: hygon
  evidence:
  - grouped-moe-routing
  note: 赛题 8 组×48 专家=384，BF16 配置 8 组×32=256；三项乘积先核对；全局专家号 group×width+local；组内 top_k 整除约束；偏好按专家排序两段 GEMM+SiLU(gate)*up+路由权重累加；12 组负载（tokens/varlen/偏斜，hidden 4096/7168, intermediate 1280, topk 4/8, skew_zipf_alpha 1.2）；离线索引 255/367 与加权还原 5。
- id: gfx936-moe-fp4-int4
  kind: doc
  section: FP4/INT4 权重分块（MODE 路径）
  scope:
    platforms:
    - dcu-bw1000
    vendor: hygon
  evidence:
  - gfx936-flash-grouped-moe-fp4-w4a16
  - gfx936-flash-grouped-moe-int4-w4a16
  note: MODE 是实现特定枚举，禁止当块长；数字行键为有效行数阈值；is_bottom 区分上下投影。fp4_w4a16 12 节，行<512 BM=16（bottom MODE 112/top 114），≥512 BM=128（511/514）；int4_w4a16 10 节，E=256 BM 16→48→64→48→128（1024/2048/4096/8192），E=384 BM 16→32→48→128（1024/2048/4096），MODE 2100xxxx bottom / 1100xxxx top。
- id: gfx936-moe-int8-w16
  kind: doc
  section: INT8/W16A16 权重分块（MODE 路径）
  scope:
    platforms:
    - dcu-bw1000
    vendor: hygon
  evidence:
  - gfx936-flash-grouped-moe-int8-w4a8
  - gfx936-flash-grouped-moe-int8-w8a16
  - gfx936-flash-grouped-moe-int8-w8a8
  - gfx936-flash-grouped-moe-w16a16
  note: int8_w4a8 50 节 BM<256 多为 16、256–8192 在 32/48/64 切换，MODE 11/21 前缀；int8_w8a16 6 节 BM 恒 16，MODE 0→1→5（N=1024）或 bottom MODE 2；int8_w8a8 24 节 BM 16→32/48→64，MODE 10/20 前缀；w16a16 28 节无 is_bottom，BM 16/32/64/128，MODE 值分散（1000/168/104/103/305/117/115 等）必须当枚举。
- id: gfx936-moe-triton32-stats
  kind: doc
  section: Triton 3.2 配置规模与字段统计
  scope:
    platforms:
    - dcu-bw1000
    vendor: hygon
  evidence:
  - gfx936-flash-grouped-moe-triton-3-2
  note: 60 节 1024 项 18 行键 1..65536；KMin=2048 KMod=1024 topk=8 arch=gfx936；dtype int8_w8a8 18、int4_w4a16 16、int4_w4a8 10、fp8_w8a8 2、无 dtype 14；is_bottom=True 30 节；block_shape [128,128] 14；BM 16/32/64/128/256；COMBINE_SCALE_LOAD true 76 仅非 bottom；instruction_sched_variant none/local-prefetch/llvm-iglp-8=863/108/53；sched_latency none/mmac5-ds10=506/354；kpack 1/2=740/120；num_warps 4/2/8/16=573/230/147/74；num_stages 1/2/3=654/355/15；bottom_a_use_mls_load 512 全 false；USE_MLS_LOAD 366 全 false。
- id: gfx936-moe-triton36-stats
  kind: doc
  section: Triton 3.6 配置规模与字段统计
  scope:
    platforms:
    - dcu-bw1000
    vendor: hygon
  evidence:
  - gfx936-flash-grouped-moe-triton-3-6
  note: 106 节 1746 项 18 行键 1..32768；topk 8/1/10=96/2/8；dtype int8_w8a8 36、fp8_w8a8 4、无 dtype 66；is_bottom=True 53 节（bottom/top 各 873 项）；K= 与 KMin/KMod 两类；N_TILES_PER_CTA 1/2=864/132（2 仅 bottom，19 节）；USE_MLS_LOAD 1746 全 false；bottom_a_use_mls_load false/true=559/314；schedule_hint none/local-prefetch=1216/530；sched_latency none/mmac5-ds10=1744/2；kpack 1/2=712/1034；num_warps 4/2/8/16=718/686/288/54；num_stages 2/1=1113/633；use_block_pingpong true 4；buffer_cache_swizzle true 186；COMBINE_SCALE_LOAD true 54 仅非 bottom；a_sorted true 12/false 4；GROUP_SIZE_M 1/4/8=1649/71/26。
- id: gfx936-moe-switching-rules
  kind: doc
  section: 分块切换规律与缺键回退
  scope:
    platforms:
    - dcu-bw1000
    vendor: hygon
  evidence:
  - gfx936-flash-grouped-moe-triton-3-2
  - gfx936-flash-grouped-moe-triton-3-6
  - gfx936-flash-grouped-moe-fp4-w4a16
  - gfx936-flash-grouped-moe-int4-w4a16
  - gfx936-flash-grouped-moe-int8-w8a8
  - gfx936-flash-grouped-moe-w16a16
  note: 按有效行数分桶：≤16 全 BM=16（3.2 300/300，3.6 530/530）；17–256 3.2 BM16 270/32 24/128 4/64 2，3.6 BM16 480/32 46；257–4096 3.2 BM64 104/128 56/32 52/16 18/256 8，3.6 64 184/128 116/32 106/16 18；>4096 3.2 BM128 102/256 48/64 32/32 4，3.6 128 166/256 64/64 34/32 2。投影/精度差异与缺键保守回退规则；17 行尾块与第 18 行预填 7 不得越界写回。
- id: gfx936-moe-boundary
  kind: doc
  section: 离线核对与未验收边界
  scope:
    platforms:
    - dcu-bw1000
    vendor: hygon
  evidence:
  - gfx936-flash-grouped-moe-fp4-w4a16
  - gfx936-flash-grouped-moe-int4-w4a16
  - gfx936-flash-grouped-moe-int8-w4a8
  - gfx936-flash-grouped-moe-int8-w8a16
  - gfx936-flash-grouped-moe-int8-w8a8
  - gfx936-flash-grouped-moe-triton-3-2
  - gfx936-flash-grouped-moe-triton-3-6
  - gfx936-flash-grouped-moe-w16a16
  - grouped-moe-routing
  note: 9 篇源文件统计（非 Triton 12/10/50/6/24/28 节，Triton 3.2 60 节 1024 项，3.6 106 节 1746 项）；未整段拷贝原始 JSON；配置仅在原 BoltOPs 条件成立，CU 数与工具链需目标机确认；没有 BW1000 验收速度结论。
gaps:
- 9 篇源文档为固定快照 47faf935 的 reference_only 历史配置/负载记录；大型 autotune JSON（triton-3-6 约 582 KB、triton-3-2 约 262 KB）已做统计蒸馏而非整段拷贝，原始逐键表需回源查阅。
- 所有配置仅在原 BoltOPs 采集条件下成立；具体 CU 数、HIP/Triton 编译器版本与目标工具链需目标机确认，**没有在 BW1000 验收的速度结论**。
- 行键只覆盖采集过的有效行数（1..32768/65536 等离散键），缺键、dtype/KMin-KMod/上下投影/架构不匹配时必须走保守回退并重新对照逐元素结果。
- MODE 为实现特定枚举，无法解码时禁止把枚举当块长；离线核对只验证尾块与越界写回边界，不代表性能收益。
---
# Hygon DCU BW1000 gfx936 Grouped MoE 分块选择规律（9 篇历史配置蒸馏，含 Triton 3.2/3.6）

本卡蒸馏 DCU BW1000（gfx936）Grouped MoE 的 9 篇 **reference_only 历史配置记录**。大型 autotune JSON 已通过脚本解析为维度统计与切换规律（未整段拷贝）；**没有 BW1000 实机验收速度结论**，数字键是配置选择条件，MODE 是枚举而非块长。

## 分组约束与十二组负载

- 赛题文字为 **8 组、每组 48 个专家**；以下 BF16 测试配置为每组 **32** 个，共 **256** 个专家。建立专家表前先核对 `num_groups × experts_per_group = num_experts` 三项乘积；全局专家号 `group×width+local` 随宽度变化，不能共用偏移。
- 路由选一组，再选该组内 `top_k` 个专家；均匀分配要求组内专家数能被 `top_k` 整除。按专家排序后，第一段矩阵乘生成 gate 与 up，计算 `SiLU(gate)×up`，第二段投影后按路由权重累加回原 token；偏斜负载单独测尾块。参数只指定工作量，未固定随机样本。
- **十二组负载**（topk_group=1，bf16，swiglu，skew_zipf_alpha=1.2）：均匀短序列 tokens 256/512/1024/2048（hidden 4096, intermediate 1280, topk 4 或 8）；长/超长序列 tokens 8192/16384（hidden 7168, topk 8）与 32768（hidden 4096, topk 4）；varlen `[15,256,31,1300]`（topk 8）、`[191,212,322,500]`（topk 4）、`[1024,2048,4096,8192]`（hidden 7168, topk 8）；偏斜 8192（hidden 7168, topk 8）与偏斜 varlen `[512,1024,4096,12288]`（hidden 7168, topk 8）。
- **离线核对**：第 7 组第 31 个专家在 32 宽配置索引为 **255**，在 48 宽配置为 **367**；宽度×8≠总数（如 48×8≠256）应拒绝。两路输出 `[2,6]`、权重 `[0.25,0.75]` 还原应为 **5**，不能直接取最后一路的 6。

## FP4/INT4 权重分块（MODE 路径）

- 非 Triton 配置按标题维度 `E / N / K / dtype / is_bottom` 精确匹配；数字行键是**有效行数阈值**，`is_bottom` 区分下投影与上投影（同一行数在两类投影下 MODE 不同）。**MODE 为实现特定枚举，无法解码时只能使用显式 `BLOCK_SIZE_M` 等字段，禁止把 MODE 当块长。**
- **fp4_w4a16**：12 节（6 个形状组合：E=384,N=256；E=896,N∈{1536,192,3072,384,768}；每组合 is_bottom=True/False），每节 13–25 个行键（1..4096 或 1..16384；E=896,N=192 为 1..8192 共 25 键）。全部在 **行 <512 时 BM=16**（bottom MODE 112 / top 114），**≥512 时 BM=128**（bottom MODE 511 / top 514）。
- **int4_w4a16**：10 节（E=256,N=256 共 26 键 1..16384；E=384,N∈{1024,2048,256,512} 各 25 键 1..8192；均含 is_bottom 成对）。E=256 的 bottom 路径：BM=16（<1024，MODE 21001101/21001102/21001103 随行段变化）→ BM=48（1024，21003101）→ BM=64（2048，21004101）→ BM=48（4096，21003101）→ BM=128（8192+，21008103）；top 路径对应 MODE 1100xxxx（BM 序列相同，小行段有 11001103/11001102 交替）。E=384 路径：BM=16（<1024）→ 32（1024）→ 48（2048）→ 128（4096+），bottom MODE 21001103/21002101/21003101/21008103，top 为 11001104/11002102/11003102/11008103。

## INT8/W16A16 权重分块（MODE 路径）

- **int8_w4a8**：50 节（25 对上下投影；E∈{32,128,192,256,384,512,896}，N∈{128,192,256,384,512,640,768,1024,1536,2048,3072}，部分标题带 K=4096/3584/7168），多数 25 个行键（1..16384）。行 <256 基本为 BM=16；256–8192 在 BM=32/48/64 间随行键与 N/K 切换（如 E=128,N=640 bottom：1→BM16/21201101，256→BM32/21202102，512→BM48/21203102，1024→BM32/21102202，2048→BM48/21103203，4096→BM64/21204104，6144→BM64/21104204，8192+→BM64/21204104）。
- **int8_w8a16**：6 节（E=128,N=1024；E=128,N=768；E=256,N=512；各含 bottom/top 成对），每节 25 键 1..8192，**BLOCK_SIZE_M 恒为 16**；N=1024 与 768/512 的 top 路径 MODE 呈 `0（行 1）→1（行 2–255）→5（行 ≥512）`；而 N=768 bottom 与 N=512 bottom 全行段保持 MODE 2（E=128,N=1024 bottom 为 0→1→5）。
- **int8_w8a8**：24 节（12 对；E∈{128,256,288,384,512}，N∈{128,256,384,512,768,1024}），行键最多到 32768。BM=16 在行 <128；128–512 在 BM=32/48 间切换；≥1024 多为 BM=64；MODE top 为 10xxxxxx、bottom 为 20xxxxxx。代表：E=128,N=384 bottom 在 1→BM16/20001101，64→BM16/20001103，128→BM48/20203102，256→BM32/20202101，512→BM48/20203102，1024+→BM64/20204104；top 路径同阈值附近模式 10001102/10001103/10001101、10203101/10202102/10204102。
- **w16a16**：28 节（无 is_bottom；E=256 22 节，E=392 4 节，E=8 2 节；N 覆盖 32..7168、K 覆盖 16..7168），每节 25–31 个行键（1..16384）。BM 在 16/32/64/128 间切换且 **MODE 取值高度分散**（含 1000、168、104、103、305、301、117、115、1000 等），必须当作不可解码枚举处理。代表 E=256,N=192,K=4096：<390 BM=16（MODE 302/304/305 交替）→390 BM64/MODE117→512 BM32/MODE115→1024 BM64/MODE117→1536+ BM128/MODE1000。

## Triton 3.2 配置规模与字段统计

- **规模**：`triton_3_2` 共 **60 节**、**1024 个行键配置项**、**18 个离散行键**（1..65536）；全部为 `KMin=2048,KMod=1024,topk=8,arch=gfx936`；E∈{2,4,8,16,32,128,256,384,392}，N∈{128,192,256,384,512,768,1024,1536,2048}；dtype 分布：int8_w8a8 18 节、int4_w4a16 16 节、int4_w4a8 10 节、fp8_w8a8 2 节、无 dtype 字段 14 节；`is_bottom=True` 30 节；14 节标题带 `block_shape=[128,128]`。
- **BLOCK_SIZE 取值**：M∈{16,32,64,128,256}（16 出现 588 项、128 出现 162、64 出现 138、32 出现 80、256 出现 56）；N∈{16,32,64,128,256,512}；K∈{32,64,128,256,512}；GROUP_SIZE_M 以 1（901 项）为主，4（106）、8（17）。
- **调度与加载字段**：`COMBINE_SCALE_LOAD` false 948 / true 76（**true 仅出现在非 bottom 节**）；`instruction_sched_variant` none 863 / local-prefetch 108 / llvm-iglp-8 53；`sched_latency` none 506 / mmac5-ds10 354；`kpack` 1 740 / 2 120；`num_warps` 4（573）、2（230）、8（147）、16（74）；`num_stages` 1（654）、2（355）、3（15）；`bottom_a_use_mls_load` 在 bottom 节 512 项**全为 false**；`USE_MLS_LOAD` 366 项全为 false。

## Triton 3.6 配置规模与字段统计

- **规模**：`triton_3_6` 共 **106 节**、**1746 个行键配置项**、**18 个离散行键**（1..32768，含 6144）；topk：8 为 96 节、1 为 2 节、10 为 8 节；E∈{128,192,256,384,392,512}，N∈{64,96,128,192,256,384,512,768,1536}；K 既支持精确 `K=`（2048/3072/4096/6144/7168/1232）也支持 `KMin/KMod`（KMin∈{2048,3072,4096,6144,7168}，KMod=1024）；dtype：int8_w8a8 36 节、fp8_w8a8 4 节、无 dtype 字段 66 节；`is_bottom=True` 53 节（bottom/top 各 873 项）；12 节标题带 `block_shape=[128,128]`。
- **BLOCK_SIZE 与 N_TILES_PER_CTA**：M∈{16,32,64,128,256}；N 覆盖 16..512；K 覆盖 32..512；`N_TILES_PER_CTA` 1（864 项）/ 2（132 项，**仅出现在 is_bottom=True 节**，分布于 19 节，如 E=256,N=128,K=7168 int8_w8a8 bottom 与 E=256,N=256,K=6144 bottom）；非 bottom 节恒为 1（466 项）。
- **加载/调度字段**：`USE_MLS_LOAD` 全表 1746 项均 false；`bottom_a_use_mls_load` 仅在 bottom 节出现：false 559 / true 314（约 36% 为 true）；`schedule_hint` none 1216 / local-prefetch 530；`sched_latency` none 1744 / mmac5-ds10 仅 2；`kpack` 2（1034）/ 1（712）（bottom 1:451,2:422；top 1:261,2:612）；`num_warps` 4（718）、2（686）、8（288）、16（54）；`num_stages` 2（1113）/ 1（633），无 3；`use_block_pingpong` false 1742 / true 4；`buffer_cache_swizzle` false 1416 / true 186（bottom 123 / top 63）；`COMBINE_SCALE_LOAD` false 1692 / true 54（true 仅非 bottom）；`a_sorted` true 12 / false 4；`GROUP_SIZE_M` 1（1649）/ 4（71）/ 8（26）。

## 分块切换规律与缺键回退

- **按有效行数分桶的 BLOCK_SIZE_M（全部 Triton 配置项统计）**：

| 有效行数桶 | Triton 3.2（项数） | Triton 3.6（项数） |
|---|---|---|
| ≤16 | BM=16：300/300 | BM=16：530/530 |
| 17–256 | BM=16：270，32：24，128：4，64：2 | BM=16：480，32：46 |
| 257–4096 | BM=64：104，128：56，32：52，16：18，256：8 | BM=64：184，128：116，32：106，16：18 |
| >4096 | BM=128：102，256：48，64：32，32：4 | BM=128：166，256：64，64：34，32：2 |

  规律：**小行数固定 BM=16；中行数向 32/64/128 爬升；大行数收敛到 BM=128 或 256**。3.6 相比 3.2 更少用 BM=32（64 与 128 占比提高），且 K 分块更常取 128/256/512。
- **随有效行数的 warps/stages/kpack/MLS 迁移**：3.2 中 ≤16 行 warps 4/2/8/16=157/118/23/2、stages 1/2/3=168/127/5；>4096 行 warps 4/16/8/2=76/51/48/11、stages 1/2=126/60；kpack=2 由小行约 13% 降至大行 8.6%（16/186），`llvm-iglp-8` 集中在小行（≤16 为 23 项、>4096 仅 2 项）。3.6 中 ≤16 行 warps 2/4/8=332/169/29、stages 2/1=362/168、kpack 2/1=348/182；17–256 行 warps 2/4/8=285/218/23、stages 2/1=399/127；257–4096 行 warps 4/8/2/16=210/131/69/14、stages 1/2=215/209；>4096 行 warps 4/8/16=121/105/40（无 2 warps）、stages 2/1=143/123、kpack 2/1≈1:1（134/132）；`bottom_a_use_mls_load=true` 比例随行数上升（≤16 为 49/265≈18%，257–4096 为 112/212≈53%，>4096 为 93/133≈70%）；N_TILES_PER_CTA=2 在四个行桶均约 12–14%。
- **精度与投影方向的系统差异**：3.2 中 `sched_latency=mmac5-ds10` 占约 35%（bottom 172/512、top 182/510），3.6 几乎消失（2/1746）；3.6 的 `kpack=2` 占总项 59%（top 612/873 更高），但 bottom 接近 1:1；`buffer_cache_swizzle=true` 在 3.6 约 11%；`COMBINE_SCALE_LOAD=true` 仅在非 bottom 出现（3.2 76 项、3.6 54 项）；`N_TILES_PER_CTA=2` 只在 3.6 bottom；`bottom_a_use_mls_load` 是 bottom 专属字段（3.2 全 false，3.6 约 36% true）；`schedule_hint=local-prefetch` 在 3.6 约占 30%（bottom 234/873、top 296/873）。
- **缺键保守回退**：配置键需同时匹配 E、N、K 或 KMin/KMod、dtype（无 dtype 字段表示默认路径）、topk、arch、`is_bottom` 与有效行数；行键是离散阈值，**缺键时不跨精度/跨投影套用相邻项**，优先使用显式 `BLOCK_SIZE_M/N/K` 与 `DEFAULT_FALLBACK`/`default_chain`/`default_tree` 保守路径，并在目标机先做逐元素对照、再交错计时。切换上/下投影后必须重新选键。
- **离线核对**：构造单专家 17 行，若选择 `BLOCK_SIZE_M=16`，需两块且第二块只有 1 行有效；输出缓冲第 18 行预填 7，运算后必须仍为 7（禁止越界写回）。切换上投影和下投影后重新选键。

## 离线核对与未验收边界

- 本卡所有统计来自固定快照 `47faf935` 的 9 篇历史源文件的 JSON 结构解析：非 Triton 6 个 dtype 文件 12/10/50/6/24/28 节，Triton 3.2 60 节 1024 项，Triton 3.6 106 节 1746 项；**未整段拷贝原始 autotune JSON**，逐键配置回源查阅。
- 边界：配置在 Canonical BoltOPs 采集条件下记录，具体 CU 数与工具链需目标机确认；**没有在 BW1000 验收的速度结论**，不得把选中某分块写成性能收益或验收通过。
- 使用流程：先按标题维度精确匹配 → 校验 dtype/K/上下投影/有效行数 → 缺键走保守回退 → 目标机逐元素正确性（含 17 行尾块与越界写回）→ 交错计时复验。
