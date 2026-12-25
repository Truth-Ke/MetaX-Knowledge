---
type: Guide
title: MACA 平台判定：is_maca / is_cuda / runtime_context（v0522）
description: v0522 中 is_cuda() 检查 torch.cuda.is_available() 与 torch.version.cuda 非 None（MACA 上的实际返回值需主机确认）、is_maca() 判据是 torch.__version__ 含 metax；平台通过 runtime_context 探针与平台发现暴露，多个模块在 import 时缓存平台判定；SBO 设备名白名单仅 C550/C500。
tags:
- task.lookup
- topic.architecture
- topic.runtime
- topic.hardware
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: common-platform
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/utils/common.py#L157-L164
  locator: python/sglang/srt/utils/common.py:157-164
  role: implementation
- key: common-maca
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/utils/common.py#L209-L210
  locator: python/sglang/srt/utils/common.py:209-210
  role: implementation
- key: jit-common
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/jit/utils/common.py#L64-L70
  locator: python/sglang/kernels/jit/utils/common.py:64-70
  role: implementation
- key: runtime-probes
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/runtime_context.py#L1817-L1830
  locator: python/sglang/srt/runtime_context.py:1817-1830
  role: implementation
- key: runtime-get
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/runtime_context.py#L1856-L1900
  locator: python/sglang/srt/runtime_context.py:1856-1900
  role: implementation
- key: plat-init
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/platforms/__init__.py#L36-L40
  locator: python/sglang/srt/platforms/__init__.py:36-40
  role: implementation
- key: plat-cuda
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/platforms/__init__.py#L145-L155
  locator: python/sglang/srt/platforms/__init__.py:145-155
  role: implementation
- key: scoring-import
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsv4/v41_indexer/scoring.py#L14-L19
  locator: python/sglang/srt/layers/attention/dsv4/v41_indexer/scoring.py:14-19
  role: implementation
- key: quant-import
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/__init__.py#L57-L63
  locator: python/sglang/srt/layers/quantization/__init__.py:57-63
  role: implementation
- key: configurer-import
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/deep_gemm_wrapper/configurer.py#L16-L18
  locator: python/sglang/srt/layers/deep_gemm_wrapper/configurer.py:16-18
  role: implementation
- key: sbo-whitelist
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/single_batch_overlap.py#L123-L126
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:123-126
  role: constraint
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/topics/platform.md
  locator: knowledge/metax/topics/platform.md
  role: reference
aliases:
- topic-maca-platform
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
scope:
  knowledge: metax
  engine: sglang-maca
  backends:
  - maca
  hardware:
  - c500
  - c550
  - c600u
claims:
- id: v0522-is-cuda-maca
  kind: code
  section: 机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - common-platform
  - common-maca
  - jit-common
  - plat-init
  - plat-cuda
  note: is_cuda() = torch.cuda.is_available() and torch.version.cuda is not None；is_cuda_alike() = is_cuda() or is_hip()。is_maca() = "metax" in torch.__version__；JIT 侧 is_maca_runtime() 使用同一判据。平台发现 _is_cuda_available() 在 torch.cuda.is_available() 且 torch.version.hip is None 时选 CudaSRTPlatform；MACA 上 is_cuda/torch.version.cuda 实际值未实机核对。
  locator: python/sglang/srt/utils/common.py:157-210
- id: v0522-runtime-probes
  kind: code
  section: 机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - runtime-probes
  - runtime-get
  note: _PLATFORM_PROBES 将 is_maca 等注册为平台探针，PlatformContext.__getattr__ 按名回落到 utils.common 探针，get_platform 返回进程单例；scoped override 只对 get_platform() 读者生效。
  locator: python/sglang/srt/runtime_context.py:1817-1900
- id: v0522-import-time
  kind: code
  section: 机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - scoring-import
  - quant-import
  - configurer-import
  note: 多个模块在 import 时缓存 _is_maca/ENABLE_JIT_DEEPGEMM：v41 scoring 按 _is_maca 选 fp4_indexer_maca 或通用实现（scoring.py:14-19）；quantization/__init__ 在 _is_maca 时跳过导入 mxfp4/nvfp4_online/quark 等 Config（57-63）；deep_gemm_wrapper configurer 模块加载期计算 ENABLE_JIT_DEEPGEMM（16-18 与 36-60）。
  locator: python/sglang/srt/layers/attention/dsv4/v41_indexer/scoring.py:14-19
- id: v0522-sbo-device-name
  kind: code
  section: 机制
  scope:
    platforms:
    - c500
    - c550
    framework: sglang
    branch: v0522
  evidence:
  - sbo-whitelist
  note: SBO combine-down-GEMM 非 Blackwell 路径用 torch.cuda.get_device_name(0) 与 ("MetaX C550","MetaX C500") 做精确字符串比较，不等则 raise ValueError("Current sbo only support C550/C500")；该检查在 compute_overlap_args 首次 forward 路径内执行，不是启动期。
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:123-126
---
## 机制

- **`is_cuda()` 的代码定义**：`is_cuda()` 检查 `torch.cuda.is_available() and torch.version.cuda is not None`（`common.py:157-159`）；`is_cuda_alike()` 再并上 `is_hip()`（`162-164`）。MACA 上 `is_cuda()` 是否成立取决于 MetaX torch 的 `torch.version.cuda` 是否为非 None；本卡仅核对源码定义，需在 MACA 主机打印 `torch.__version__`/`torch.version.cuda`/`is_cuda()` 确认。
- **`is_maca()` 判据是版本串**：`"metax" in torch.__version__`（`common.py:209-210`）；JIT 侧 `is_maca_runtime()` 使用同一判据（`kernels/jit/utils/common.py:64-70`）。平台发现 `_is_cuda_available()` 只检查 `torch.cuda.is_available() and torch.version.hip is None`（`platforms/__init__.py:36-37`），满足时选 `CudaSRTPlatform`（`:145-155`）；MACA 是否同时满足 `is_cuda()` 仍取决于 `torch.version.cuda`，需实机确认。
- **runtime_context 探针**：`_PLATFORM_PROBES` 注册 `is_maca` 等，`PlatformContext.__getattr__` 按名回落到 `utils.common` 探针；`get_platform()` 返回单例。scoped override 仅影响通过 `get_platform()` 的读者。
- **import-time 常量**：`v41_indexer/scoring.py:14-19` 在导入时 `_is_maca = is_maca()` 并选 `fp4_indexer_maca` 或通用实现；`quantization/__init__.py:57-63` 在 `_is_maca` 时不导入 `mxfp4`/`mxfp4_w4a8`/`nvfp4_online`/`quark_int4fp8_moe` 等 Config；`deep_gemm_wrapper/configurer.py:16-18,36-60` 在模块加载时缓存平台与 `ENABLE_JIT_DEEPGEMM`。
- **设备名白名单**：SBO combine-down-GEMM 非 Blackwell 路径检查 `torch.cuda.get_device_name(0)` 必须等于 `"MetaX C550"` 或 `"MetaX C500"`，否则 `ValueError("Current sbo only support C550/C500")`（`single_batch_overlap.py:123-126`）。

## 限制与坑

- 不要用 `is_cuda()` 或 `torch.version.cuda` 判断“仅 NVIDIA”：MACA 的 `torch.version.cuda`/`is_cuda()` 实际值须在目标镜像打印确认；`is_maca()` 只看 `torch.__version__` 是否含 `metax`。
- 自编/改名 torch 版本串若不含 `metax`，会让所有 `is_maca()` 分支静默失效；排查先打印 `torch.__version__`。
- 模块级 `_is_maca` 常量只反映导入时状态；测试切换平台需在导入前 monkeypatch 或重载模块，`override_platform` 改不到这些常量。
- SBO 白名单是精确设备名字符串；C600U、OAM、vGPU 等名称未列入，开启 SBO 会在首次 forward 抛错（不是启动期）。
- 可见性变量（如 `CUDA_VISIBLE_DEVICES`/`MACA_VISIBLE_DEVICES`）只改可见卡集合，不改变 `torch.__version__`，不能作为平台判据。
- 本卡结论基于固定源码/快照核对，未在 C500/C550/C600U 实机运行或进行性能/精度复测。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 迁移溯源

- 旧 Wiki 卡：`platform`（`knowledge/metax/topics/platform.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`src-metax-docs`、`doc-main-guide`、`upstream-metax-build`
- 旧字段 `type`：`Guide`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`topic-maca-platform`（`knowledge/metax/topics/platform.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`topic`
- 旧字段 `verified_at`：`2026-11-26`
- 旧字段 `confidence`：`verified`

### 相关卡

- [topic-maca-overview](overview.md) (`inference/sglang/guides/overview`)
- [topic-maca-build](build.md) (`inference/sglang/guides/build`)
- [topic-maca-kernels](kernels.md) (`inference/sglang/guides/kernels`)
- [topic-maca-differences](differences.md) (`inference/sglang/guides/differences`)
- [hw-c500](hardware-c500.md) (`inference/sglang/guides/hardware-c500`)
- [hw-c550](hardware-c550.md) (`inference/sglang/guides/hardware-c550`)
- [hw-c600u](hardware-c600u.md) (`inference/sglang/guides/hardware-c600u`)

### 旧来源

- `src-metax-docs`
- `doc-main-guide`
- `upstream-metax-build`

### 旧 Wiki 结构化字段

```yaml
scope:
  knowledge: metax
  engine: sglang-maca
  backends:
  - maca
  hardware:
  - c500
  - c550
  - c600u
confidence: verified
evidence_level: source_verified
verified_at: '2026-11-26'
```
