---
type: Optimization
title: Ascend A3（910C）与 Ascend 950 算子精度/性能注记：flash_attention 余弦异常、RMSNorm 融合与 chemm 消去误差
description: 记录 A3/Ascend910_9382 flash_attention 20 组历史结果中的余弦 1.000015 精度异常（禁止作为验收阈值，须用 FP64 补偿求和复核）及 550.76/102.30 μs 计时对比、Ascend910_9392 rms_norm 融合与显式 FP32 路径（decode 设备任务 4→16）、Ascend 950PR aclblas_chemm 复数 Hermitian 乘的消去误差与 P/Q/R 重建公式；全部为 reference_only 历史资料，未在目标机独立复验。
tags:
- task.validation
- task.optimization
- topic.precision
- topic.operators
- topic.hardware
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: chemm-risk
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-950/chemm-risk.md
  locator: all/ascend-950/chemm-risk.md
  role: reference
- key: a3-fa-multicore
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/a3-fa-multicore.md
  locator: all/ascend/a3-fa-multicore.md
  role: reference
- key: a3-rmsnorm-recast
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/a3-rmsnorm-recast.md
  locator: all/ascend/a3-rmsnorm-recast.md
  role: reference
platforms:
- ascend-910c
- ascend-950
vendor: ascend
hardware_binding: vendor_specific
aliases:
- Ascend 910C
- Ascend 950
- Ascend910_9382
- Ascend910_9392
- A3
- 950PR
- 昇腾
- flash_attention
- 余弦 1.000015
- FP64
- rms_norm
- torch_npu 2.9.0
- aclnn_chemm
- aclblas_chemm
- Hermitian
- 复数矩阵乘
claims:
- id: a3-fa-cosine-anomaly
  kind: doc
  section: flash_attention 多核精度异常与 FP64 复核
  scope:
    platforms:
    - ascend-910c
    vendor: ascend
  evidence:
  - a3-fa-multicore
  note: Ascend910_9382 的 flash_attention 20 组历史结果：B×N=32、S=512、D=64 的四条记录（核数 1/2/4/−1）原样保留余弦 1.000015，比理论上限高 0.000015；表中 True 仅代表历史判定，原始点积/范数累加精度、归约顺序与输出张量未留存，不能确认四次计算均正确，禁止把该余弦作为验收阈值。复核须在同一输入保存参考与候选输出，检查形状和有限性，按相同顺序展平为 x、y，转 FP64 后用补偿求和分别累加 x·y、x·x、y·y，再算 (x·y)/(‖x‖₂‖y‖₂)；任一范数为零时余弦未定义，须另查零向量与绝对误差；结果非有限或越界时保留原值并更高精度复算，不能截断为 1；同时按预设 atol/rtol 检查逐元素误差（x=(3,4)、y=(6,8) 余弦恰 1 但最大绝对误差 4）。独立计时 B=4,N=8,S=512,D=64：候选中位 550.76 μs、最小 543.78 μs；厂商中位 102.30 μs、最小 95.39 μs；102.30/550.76≈0.186，候选更慢。
- id: a3-rmsnorm-recast
  kind: doc
  section: A3 RMSNorm 融合与显式 FP32 路径
  scope:
    platforms:
    - ascend-910c
    vendor: ascend
  evidence:
  - a3-rmsnorm-recast
  note: Ascend910_9392、torch_npu 2.9.0：比较直接融合与显式 FP32 转换，覆盖 FP16 的 [1,4096]、[32,4096]、[1024,4096]、[64,4093] 与 BF16 的 [256,4096]，按场景分别测量；曾观察到 4 次 decode 调用的设备任务从 4 增至 16；应先查精度再决定是否支付转换成本。离线例：每行填 3、权重 1、epsilon=1e-5，参考每项为 3/sqrt(9+1e-5) 再对照目标类型舍入值；4093 宽度单独检查尾块，不能把额外 3 项填充值纳入分母。
- id: 950-chemm-cancellation
  kind: doc
  section: Ascend 950PR aclblas_chemm 消去误差
  scope:
    platforms:
    - ascend-950
    vendor: ascend
  evidence:
  - chemm-risk
  note: Ascend 950PR 的 aclblas_chemm 复数 Hermitian 矩阵乘：核对左右乘、三角存储、主对角虚部与 leading dimension；补全另一半时取共轭。将实虚面分开打包，Cube 计算 P=ArBr、Q=AiBi、R=(Ar+Ai)(Br+Bi)，Vector 重建 (P−Q)+i(R−P−Q)；合并 split-K 后再做 alpha、beta 后处理。按各分量抵消程度与归约深度选择有序补偿或四次实乘回退。离线例：A 上三角 [2,1+2i,3]、向量 B=[1,i]，补下三角 1−2i 后左乘应为 [i,1+i]；若未共轭第二项变为 1+5i；须单独检查实虚两个分量，避免大实部掩盖虚部误差。
- id: a3-950-history-boundary
  kind: doc
  section: 历史边界与复测条件
  scope:
    platforms:
    - ascend-910c
    - ascend-950
    vendor: ascend
  evidence:
  - a3-fa-multicore
  - a3-rmsnorm-recast
  - chemm-risk
  note: 以上均为 reference_only 历史记录；flash_attention 的 20 组结果无法完整重现，rms_norm 任务数变化与 chemm 消去误差策略需在目标芯片与软件栈重新验证；余弦 1.000015 只能作为复核线索，禁止作为验收阈值。
gaps:
- 三篇来源均为固定快照 47faf9358036fd01524cb544ad00fd7fec2eb6c1 中的 reference_only 历史资料；未在当前 A3（910C）或 Ascend 950 目标机独立复验。
- a3-fa-multicore 的原始输入值、生成种子、容差与重复轮数不足以重现整轮，只能核对汇总；原始点积与范数累加精度、归约顺序和输出张量均未留存。
- a3-rmsnorm-recast 的性能对比缺少配对基线与完整 shape 延迟表；chemm-risk 的消去误差选择策略需按实际分量抵消程度与归约深度重新评估。
- flash_attention 余弦 1.000015 超过理论上限，现有数据不足以确认原因，不能据此推断四次计算均正确，也不能把 True 当作验收通过。
---
# Ascend A3（910C）与 Ascend 950 算子精度/性能注记：flash_attention 余弦异常、RMSNorm 融合与 chemm 消去误差

本卡整理 3 篇 Ascend A3（910C）/Ascend 950 历史注记，重点保留 `a3-fa-multicore` 的余弦精度异常、`a3-rmsnorm-recast` 的融合/显式 FP32 路径与 `chemm-risk` 的复数 Hermitian 消去误差。全部内容来自固定提交 `47faf9358036fd01524cb544ad00fd7fec2eb6c1`，为 `reference_only` 历史资料，未在当前目标机独立复验。

## flash_attention 多核精度异常与 FP64 复核

`Ascend910_9382`，B×N 表示批量与头数的乘积。下表是 20 组历史结果；原始输入值、生成种子、容差及重复轮数不足以重现整轮，只能核对汇总。四组 `B×N=32, S=512, D=64` 记录（核数 1、2、4、−1）均出现 **余弦 1.000015**——比理论上限高 0.000015；**这是精度异常，禁止作为验收阈值**。表中 `True` 仅代表历史判定；原始点积与范数的累加精度、归约顺序和输出张量均未留存，浮点舍入或归约误差是可能原因，现有数据不足以确认，也不能推断四次计算均正确。

| B×N | S | D | 核数 | 最大绝对误差 | 余弦 | 精度通过 | 确定性 | 单核逐位相同 |
|---|---|---|---|---|---|---|---|---|
| 2 | 64 | 64 | 1 | 0.000566 | 0.999999 | True | True | True |
| 2 | 64 | 64 | 2 | 0.000566 | 0.999999 | True | True | True |
| 2 | 64 | 64 | 4 | 0.000566 | 0.999999 | True | True | True |
| 2 | 64 | 64 | −1 | 0.000566 | 0.999999 | True | True | True |
| 8 | 128 | 64 | 1 | 0.000365 | 0.999999 | True | True | True |
| 8 | 128 | 64 | 2 | 0.000365 | 0.999999 | True | True | True |
| 8 | 128 | 64 | 4 | 0.000365 | 0.999999 | True | True | True |
| 8 | 128 | 64 | −1 | 0.000365 | 0.999999 | True | True | True |
| 16 | 256 | 64 | 1 | 0.00037 | 1.0 | True | True | True |
| 16 | 256 | 64 | 2 | 0.00037 | 1.0 | True | True | True |
| 16 | 256 | 64 | 4 | 0.00037 | 1.0 | True | True | True |
| 16 | 256 | 64 | −1 | 0.00037 | 1.0 | True | True | True |
| 32 | 128 | 64 | 1 | 0.000445 | 0.999998 | True | True | True |
| 32 | 128 | 64 | 2 | 0.000445 | 0.999998 | True | True | True |
| 32 | 128 | 64 | 4 | 0.000445 | 0.999998 | True | True | True |
| 32 | 128 | 64 | −1 | 0.000445 | 0.999998 | True | True | True |
| 32 | 512 | 64 | 1 | 0.000333 | **1.000015** | True | True | True |
| 32 | 512 | 64 | 2 | 0.000333 | **1.000015** | True | True | True |
| 32 | 512 | 64 | 4 | 0.000333 | **1.000015** | True | True | True |
| 32 | 512 | 64 | −1 | 0.000333 | **1.000015** | True | True | True |

- **FP64 补偿求和复核法**：在同一输入下保存参考与候选输出，逐元素检查两者形状与有限性，再按相同顺序展平为 x 和 y；先转换到 FP64，分别用补偿求和累加 `x·y`、`x·x`、`y·y`，分别开方后计算 `(x·y)/(‖x‖₂‖y‖₂)`。任一范数为零时余弦未定义，单独检查零向量与绝对误差；若结果非有限或越界，保留原值并用更高精度复算，**不能截断为 1 后判通过**；另按预先确定的 atol、rtol 检查逐元素误差。例：x=(3,4)、y=(6,8)，点积 50、两范数 5 与 10，余弦恰为 1，但最大绝对误差为 4，不能仅凭余弦认定输出一致。
- **独立计时**：形状 `B=4, N=8, S=512, D=64`，候选中位 550.76 μs、最小 543.78 μs；厂商实现中位 102.30 μs、最小 95.39 μs。以厂商为基线，`102.30/550.76≈0.186`，候选更慢（两者计时输入与实现不同，仅限该形状的历史对照）。
- **离线核对**：独立构造两行 Q、K 全零，非因果且无掩码，V 为 2 和 6，每个头各行输出应为 4；将头拆分到不同核心后要保持相同映射。

## A3 RMSNorm 融合与显式 FP32 路径

- **对象**：`rms_norm`，`Ascend910_9392`，torch_npu 2.9.0；比较直接融合与显式 FP32 转换，覆盖 FP16 的 `[1,4096]`、`[32,4096]`、`[1024,4096]`、`[64,4093]` 与 BF16 的 `[256,4096]`，按场景测量。
- **观察**：曾观察到 4 次 decode 调用的设备任务从 4 增至 16；先查精度，再决定是否支付转换成本（任务数变化提示融合/显式转换改变设备侧发射数量，不能直接等同于收益）。
- **离线核对**：每行填 3、权重为 1、epsilon=1e-5；参考每项为 `3/sqrt(9+1e-5)`，对照目标类型舍入值；`4093` 宽度单独检查尾块，不能把额外 3 项填充值纳入分母。

## Ascend 950PR aclblas_chemm 消去误差

- **核对项**：`aclblas_chemm` 在 Ascend 950PR 上核对左右乘、三角存储、主对角虚部和 leading dimension；展开另一半时取共轭。
- **计算公式**：将实虚面分开打包，Cube 计算 `P=ArBr`、`Q=AiBi`、`R=(Ar+Ai)(Br+Bi)`，Vector 重建 `(P−Q)+i(R−P−Q)`；合并 split-K 后再做 alpha、beta 后处理。
- **数值策略**：按各分量的抵消程度与归约深度选择有序补偿或四次实乘回退；孤立检查两个分量，避免大实部掩盖虚部误差。
- **离线核对**：A 的上三角为 `[2, 1+2i, 3]`、向量 `B=[1, i]`；补下三角 `1−2i` 后左乘应为 `[i, 1+i]`；若未共轭第二项变为 `1+5i`。

## 历史边界与复测条件

- 三篇来源均为 `reference_only` 历史记录，未在当前 A3（910C）/Ascend 950 目标机独立复验；`flash_attention` 的原始输入/种子/容差/轮数不足，无法重现整轮，余弦 `1.000015` 只能作为复核线索，**禁止作为验收阈值**。
- `rms_norm` 的设备任务 4→16 观察与 `chemm` 的消去误差策略需按实际软件栈与目标芯片重新测；离线核对只重算局部算术，不代表完整算子验收。
