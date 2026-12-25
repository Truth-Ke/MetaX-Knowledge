---
type: Concept
title: KV Quantization
description: KV 量化：BF16/FP8/FP4 字节与 scale 开销、量化粒度与舍入误差、上下文误差累积边界；SGLang v0522 kv_cache_dtype 解析、量化缓冲与 FP4/MXFP8 池源码定位。
tags:
- task.validation
- topic.kv_cache
- topic.quantization
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-kv-dtype
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/kv_cache_dtype.py#L17-L90
  locator: python/sglang/srt/mem_cache/kv_cache_dtype.py#L17-L90
  role: primary
- key: sglang-quant-buffers
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/memory_pool.py#L2384-L2480
  locator: python/sglang/srt/mem_cache/memory_pool.py#L2384-L2480
  role: primary
- key: sglang-fp4-mha
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/memory_pool.py#L3556-L3600
  locator: python/sglang/srt/mem_cache/memory_pool.py#L3556-L3600
  role: primary
- key: sglang-mxfp8
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/memory_pool.py#L3782-L3800
  locator: python/sglang/srt/mem_cache/memory_pool.py#L3782-L3800
  role: primary
- key: sglang-fp4-mla
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/memory_pool.py#L5132-L5160
  locator: python/sglang/srt/mem_cache/memory_pool.py#L5132-L5160
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/kv_cache.py
  role: evidence
  locator: kv_quantization
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/kv-cache-state/kv-quantization.md
  locator: knowledge/generic/mechanisms/kv-cache-state/kv-quantization.md
  role: reference
aliases:
- mechanism.kv-cache-state.quantization
- FP8 KV
- NVFP4 KV
- per-token-head scales
- KV compression
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: kvquant-bytes-error
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: kv_quantization
  note: BF16/FP8/FP4 字节、scale 开销与舍入/点积误差边界；算例由脚本断言。
- id: kvquant-sglang-dtype
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-kv-dtype
  - sglang-quant-buffers
  - sglang-fp4-mha
  - sglang-mxfp8
  - sglang-fp4-mla
  locator: kv_cache_dtype.py:17-90; memory_pool.py:2384-2480,3556-3600,3782-3800,5132-5160
  note: KV dtype 解析、量化缓冲校验与 FP4/MXFP8 池子类可定位。
- id: kvquant-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: kv_quantization
  note: 回退未生效、漏 scale、后端支持与长上下文误差是边界。
---
## 问题与边界

KV 量化用更低比特存储 K/V 以省容量与带宽，但引入舍入误差与 scale 元数据开销，并要求内核支持反量化/原生打包读取与对应布局。错误来自：量化 dtype 精度（E4M3 3 位尾数、E5M2 2 位、FP4 E2M1 1 位）、scale 粒度（per-tensor 粗到 block-wise 细，开销递增）、以及注意力对误差的放大。若 flag 未生效（池回退到计算 dtype）则无省显存；若后端反量化错误则困惑度/准确率下降。本卡给出字节/误差公式、数值例子与 SGLang v0522 实现定位。

## 第一性原理与公式

字节/token（每层）：BF16 2 B/元素、FP8 1 B、FP4 0.5 B（两元素打包一字节），再加 scale 元数据。MHA/GQA 每 token 每层元素数 \(2H_{kv}D\)（K 与 V）；MLA 为 \(D_c+D_{rope}\)。量化粒度细化降低量化误差但增加 scale 字节与计算：per-tensor < per-head < per-token < per-token-head < block-wise（16/32 元素）。核路径两类：先反量化再点积（需 workspace/带宽），或原生消费打包 FP4 + block scale（省反量化但约束后端/布局）。误差随上下文/深度累积：单 token KV 扰动在注意力分数中经加权求和，若各元素误差独立、相对幅度 \(\epsilon\)，点积相对扰动约 \(\epsilon/\sqrt{d}\)；若系统性偏置或尺度失配则可能按上下文放大/偏置 logits，不能仅用独立误差估计。

## 数值算例

MHA \(H=32,D=128\)（K+V 共 \(2\times32\times128=8192\) 元素/层/token）：BF16 16,384 B；FP8 8,192 B；FP4 4,096 B。若 FP4 加 per-token-head FP32 scale（32 头×4 B=128 B），总计 4,224 B，较 BF16 省约 3.88×（容量意义，未计对齐）。E4M3 在 1.0 附近步长 \(2^{-3}=0.125\)，最大相对舍入误差约 6.25%；E5M2 步长 0.25 → 约 12.5%。若元素相对扰动 \(\epsilon=0.05\)、\(d=128\) 独立舍入，点积相对误差标准差约 \(0.05/\sqrt{128}=0.44\%\)（仅理想随机近似）。数值由 `kv_cache.py::kv_quantization` 断言核对。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- 统一 KV dtype 解析 `configure_kv_cache_dtype`：映射 `float8_e4m3fn`/`e5m2`/`int8`/`nvfp4`/`fp4_mx_block16`/`bf16` 等；`auto` 路径若支持则选 fp8（HIP 用 `fp8_dtype`，否则 e4m3），否则回退模型 dtype；不支持的 dtype 抛错：`python/sglang/srt/mem_cache/kv_cache_dtype.py:17-90`。
- MHA 池按 `kv_cache_dtype` 定 `cell_size`（见 Memory Hierarchy 卡），`MHATokenToKVPool` 量化池创建 `quant_method` 缓冲并校验 one/two workspace、native FP4 scale 声明等：`python/sglang/srt/mem_cache/memory_pool.py:2384-2480`。
- 量化池子类：`MHATokenToKVPoolFP4`、`MHATokenToKVPoolMXFP8`、`MLATokenToKVPoolFP4`：`python/sglang/srt/mem_cache/memory_pool.py:3556-3600`、`python/sglang/srt/mem_cache/memory_pool.py:3782-3800`、`python/sglang/srt/mem_cache/memory_pool.py:5132-5160`。

## 失效模式与反例

- **困惑度/准确率下降**：缺校准 scale、scale 粒度太粗或后端反量化错误；用短 logprob 评测对比开关前后。
- **开了 flag 没省显存**：实际解析回退到计算 dtype 或不支持报错前未生效；查看解析后的 dtype/label 与启动告警。
- **只算数据字节漏 scale**：FP4/block scale 与对齐占用使实际节省小于名义倍数；容量估算用池实际 `cell_size`。
- **后端口径不一致**：某后端不支持该 KV dtype/布局（如原生 FP4 仅特定后端）；选择后端与 dtype 组合需一起校验。
- **长上下文误差累积**：短上下文评测通过但长上下文漂移；按长度分层测 logprob/生成质量。
- **量化+投机/MTP 草稿 dtype 不一致**：草稿与目标池 dtype 解析路径不同；检查 draft dtype 覆盖逻辑。

## 未验证项与限制

本卡未做 KV 量化精度实验或性能测试，舍入误差为数学近似、不代表任何模型准确率；不同模型/层对量化敏感度不同，必须按实际任务评测。不声明 FP4/MXFP8 在本仓硬件上的可用性（需按后端与设备验证）。

## 相关概念

- [Memory Hierarchy](../memory-hierarchy.md)
- [Paged KV Allocation](paged-kv-allocation.md)
- [KV Layout and Addressing](kv-layout-addressing.md)
- [Quantized Compute](../quantization/quantized-compute.md)
- [Numerical Quality](../quantization/numerical-quality.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.kv-cache-state.quantization`（`knowledge/generic/mechanisms/kv-cache-state/kv-quantization.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
