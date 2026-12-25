---
type: Recipe
title: MACA 从源码构建 wheel（v0522 固定基线）
description: v0522 的 MACA wheel 构建配置：torch==2.14.1、tch 0.24.0、rust 1.92、Rust compat header、AOT/JIT 工具链、镜像算子依赖与版本串。
tags:
- task.implementation
- topic.tooling
- topic.compilation
- topic.deployment
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: pyproject
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/pyproject.toml#L1-L9
  locator: python/pyproject.toml:1-9
  role: reference
- key: pyproject-pins
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/pyproject.toml#L30-L95
  locator: python/pyproject.toml:30-95
  role: reference
- key: cargo
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/rust/sglang-radix-tree/Cargo.toml#L23-L28
  locator: rust/sglang-radix-tree/Cargo.toml:23-28
  role: reference
- key: rust-toolchain
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/rust/rust-toolchain.toml#L1-L4
  locator: rust/rust-toolchain.toml:1-4
  role: reference
- key: torch-build
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/rust_extensions/torch_build.py#L15-L58
  locator: python/sglang/srt/rust_extensions/torch_build.py:15-58
  role: implementation
- key: torch-build2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/rust_extensions/torch_build.py#L80-L102
  locator: python/sglang/srt/rust_extensions/torch_build.py:80-102
  role: implementation
- key: setup
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/setup.py#L48-L58
  locator: python/setup.py:48-58
  role: implementation
- key: setup2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/setup.py#L140-L167
  locator: python/setup.py:140-167
  role: implementation
- key: setup3
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/setup.py#L189-L218
  locator: python/setup.py:189-218
  role: implementation
- key: setup4
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/setup.py#L222-L254
  locator: python/setup.py:222-254
  role: implementation
- key: aot
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/aot/setup.py#L35-L49
  locator: python/sglang/kernels/aot/setup.py:35-49
  role: implementation
- key: aot2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/aot/setup.py#L55-L95
  locator: python/sglang/kernels/aot/setup.py:55-95
  role: implementation
- key: aot3
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/aot/setup.py#L194-L214
  locator: python/sglang/kernels/aot/setup.py:194-214
  role: implementation
- key: version
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/_build_version.py#L7-L30
  locator: python/sglang/_build_version.py:7-30
  role: implementation
- key: toolchain
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/jit/utils/compile/toolchain.py#L35-L53
  locator: python/sglang/kernels/jit/utils/compile/toolchain.py:35-53
  role: implementation
- key: toolchain2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/jit/utils/compile/toolchain.py#L74-L109
  locator: python/sglang/kernels/jit/utils/compile/toolchain.py:74-109
  role: implementation
- key: toolchain3
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/jit/utils/compile/toolchain.py#L160-L219
  locator: python/sglang/kernels/jit/utils/compile/toolchain.py:160-219
  role: implementation
- key: layernorm
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/layernorm.py#L45-L52
  locator: python/sglang/srt/layers/layernorm.py:45-52
  role: implementation
- key: flash-mla
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/aot/python/sgl_kernel/flash_mla.py#L8-L24
  locator: python/sglang/kernels/aot/python/sgl_kernel/flash_mla.py:8-24
  role: implementation
- key: env-mcoplib
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1006
  locator: python/sglang/srt/environ.py:1006
  role: reference
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/recipes/recipe-build-wheel.yaml
  locator: knowledge/metax/recipes/recipe-build-wheel.yaml
  role: reference
aliases:
- recipe-build-wheel
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
scope:
  engine: sglang-maca
  branch: v0522
  model: 与模型无关
  hardware:
  - maca
support_status: unknown
constraints:
- 必须使用 no-isolation 构建；v0522 build-system 声明 torch==2.14.1，隔离构建会从索引拉取包，产物可能与 MACA 镜像不匹配。
- v0522 Rust 配置是 tch="=0.24.0"、rust 1.92、torch_build 支持 (2,11)..(2,14)；构建配置以目标分支源码为准。
- torch_build.py 自动追加 -include maca_compat.h，Torch>=2.12 追加 -std=c++20，并设置 LIBTORCH_BYPASS_VERSION_CHECK=1 与 CC_SHELL_ESCAPED_FLAGS=1；不要覆盖掉这些追加项。
- AOT 在 use_mcoplib() 为真（MACA 默认）时直接 exit(0) 只装 Python wrappers；需要 AOT 扩展时确认该分支与编译日志。
- mcoplib 是 import 硬依赖（layernorm.py:50-52），不能只靠 SGLANG_USE_MCOPLIB 关闭；flash_mla/FlashInfer 等算子库不在依赖表，需镜像自备。
- JIT 依赖 $MACA_PATH/tools/cu-bridge 下的 nvcc/cucc、maca_compat.h 与 -lruntime_cu；AOT 与 JIT 需同源 SDK。
- 依赖表仍含 humming-kernels[cu13]、quack-kernels 等 CUDA 标签包，其 MACA 可用性未验证。
- 未设 MACA_AI_VERSION 时版本串默认 maca0.0.0.0；本配方未实机构建，support_status 为 unknown。
claims:
- id: v0522-build-config
  kind: code
  section: 配置
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - pyproject
  - pyproject-pins
  - cargo
  - rust-toolchain
  - torch-build
  - torch-build2
  - setup
  - setup2
  - setup3
  - setup4
  - version
  note: v0522 构建声明 torch==2.14.1（pyproject:6，需 --no-build-isolation）；Rust tch="=0.24.0"、rust toolchain 1.92；torch_build 支持 (2,11)..(2,14)，仅在 Linux 构建，设置 LIBTORCH/LIBTORCH_INCLUDE/LIBTORCH_LIB/ABI、LIBTORCH_BYPASS_VERSION_CHECK=1、CC_SHELL_ESCAPED_FLAGS=1，>=2.12 追加 -std=c++20 并追加 -include <compat_header>；setup.py 的 BuildRust 按 python-module 元数据构建，SGLANG_BUILD_RUST_EXTS 支持 all/none/逗号列表，每扩展从 torch_build_configuration 取 env；版本串 BASE_VERSION=0.5.22，输出 0.5.22+<commit>-maca<MACA_AI_VERSION>。依赖表固定 numpy==1.26.4、pyarrow==25.0.1、transformers==5.16.1、compressed-tensors==0.15.0.1、sglang-kernel==0.4.9、torchcodec==0.15.0（非 Linux ARM），并含 humming-kernels[cu13]==0.1.12、quack-kernels==0.6.5。
  locator: python/pyproject.toml:1-9
- id: v0522-aot-jit-deps
  kind: code
  section: 配置
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - aot
  - aot2
  - aot3
  - toolchain
  - toolchain2
  - toolchain3
  - layernorm
  - flash-mla
  - env-mcoplib
  note: AOT setup：MACA 默认 use_mcoplib() 为真时只打包 Python wrappers 并 exit(0)；未短路时 include $MACA_PATH/include，nvcc 加 -DUSE_MACA=1、-include sgl_kernel/maca_compat.h，cxx_flags 含 -O3 -DUSE_MACA=1；版本追加 +maca<MACA_AI_VERSION>.torch<ver>。JIT toolchain：MACAruntime 且无 nvcc 时 cuda_home=$MACA_PATH/tools/cu-bridge，device_compiler 缺 nvcc 时用 cucc；base_cuda_flags 加 -include sgl_kernel/maca_compat.h；链接 -L$MACA_PATH/lib{,64} -lruntime_cu。layernorm.py:50-52 顶层无条件 import mcoplib；flash_mla.py 在 MACA import flash_mla，失败报 Failed to load the MACA flash_mla package；SGLANG_USE_MCOPLIB 默认 True。
  locator: python/sglang/kernels/aot/setup.py:45-49
- id: v0522-build-limits
  kind: code
  section: 限制
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - pyproject
  - setup2
  - setup3
  - setup4
  - version
  - layernorm
  note: 限制：隔离构建会用 build-system 的 torch==2.14.1 从索引拉包，必须 --no-build-isolation；运行时依赖表不声明 torch 的运行版本（build 声明只影响构建）；mcoplib/flash_mla/FlashInfer 等算子在依赖表中不出现，需镜像自备；layernorm 顶层 import mcoplib 无法仅靠 SGLANG_USE_MCOPLIB 关闭；MACA_AI_VERSION 未设时默认 0.0.0.0；未实测构建耗时/产物大小。
  locator: python/sglang/srt/layers/layernorm.py:50-52
---
## 工作负载

在 MACA 构建机上把 v0522（`dab23465`）源码打成 sglang wheel 与选定的 Rust TreeCore 扩展。构建期声明 `torch==2.14.1`；运行时 torch、mcoplib、mctlassEx、flash_mla、FlashInfer 等算子库由目标镜像提供。本页是配置约束记录，**未在真实构建机执行**。

## 拓扑

- `builder`：单台 Linux 构建机，已安装与目标镜像同版本的 PyTorch（2.14.1）、MACA SDK（默认 `MACA_PATH=/opt/maca`）与 rust 1.92。
- `artifacts`：Python wheel + 选定的 Rust TreeCore 扩展（如 mem_cache `.so`）；AOT 扩展在 `use_mcoplib()` 为真时只打包 Python wrapper。

## 配置

| key | value | note（v0522） |
|---|---|---|
| build-system torch | `==2.14.1` | `python/pyproject.toml:6`；必须用 `--no-build-isolation` 才能在隔离环境外匹配镜像 torch。 |
| `tch` | `=0.24.0` | `rust/sglang-radix-tree/Cargo.toml:27`；`torch_build.py:15-16` 支持 Torch `(2,11)..(2,14)`，超出报 RuntimeError。 |
| rust 工具链 | `1.92` | `rust/rust-toolchain.toml:2`。 |
| `CXXFLAGS` | 无需手动加 `-DUSE_MACA` | `torch_build.py:96-102` 在既有 `CXXFLAGS` 后追加 `-std=c++20`（Torch>=2.12）与 `-include <compat header>`；`CC_SHELL_ESCAPED_FLAGS=1` 保住带空格路径。 |
| 构建命令 | `python -m build --wheel --no-isolation` | 或等价 `pip wheel --no-build-isolation --no-deps`；隔离构建会从索引拉 torch==2.14.1 及 CUDA 依赖。 |
| AOT 扩展 | `use_mcoplib()==True` 短路；否则 `-DUSE_MACA=1` | `kernels/aot/setup.py:45-49`；`:81` 加 `$MACA_PATH/include`；`:90-92` nvcc 加 `-DUSE_MACA=1 -include sgl_kernel/maca_compat.h`；`:194` cxx_flags `-O3 -DUSE_MACA=1`。 |
| JIT 工具链 | `$MACA_PATH/tools/cu-bridge/bin/{nvcc,cucc}` | `toolchain.py:49-52` cuda_home 回落 cu-bridge；`:98-109` 无 nvcc 时用 cucc；`:184-190` MACA 追加 compat header；`:200-219` 链接 `-lruntime_cu`。 |
| 算子库 | 镜像自备 | `layernorm.py:50-52` 顶层无条件 import `mcoplib.custom_ops`；`sgl_kernel/flash_mla.py:10-24` MACA 导入 `flash_mla`，缺失报 `Failed to load the MACA flash_mla package`；`SGLANG_USE_MCOPLIB` 默认 True（`environ.py:1006`）。 |
| 依赖 pin | `numpy==1.26.4`、`pyarrow==25.0.1`、`transformers==5.16.1`、`compressed-tensors==0.15.0.1`、`sglang-kernel==0.4.9`、`torchcodec==0.15.0` | `pyproject.toml:34,58,69,81,90,93`；还保留 `humming-kernels[cu13]==0.1.12` 与 `quack-kernels==0.6.5`，其 MACA 可用性未验证。 |
| `SGLANG_BUILD_RUST_EXTS` | 未设/空/all = 全建；`none` = 不建；或逗号列表 | `python/setup.py:48,189-218`；`none` 时可不带 `../rust` 构建。 |
| `MACA_AI_VERSION` | 默认 `0.0.0.0` | 只进版本串：`0.5.22+<commit>-maca<MACA_AI_VERSION>`（`_build_version.py:7,23-30`）。 |

## 基线

未实测基线：没有同配置的 wheel 构建耗时、体积或导入验证记录。

## 结果

未实测；仅为 v0522 配置与代码门控记录。构建后建议：`readelf -p .comment` 校验 rustc 版本，确认所选 Rust `.so` 在 wheel 内，然后在目标镜像中 `import sglang` 并跑一次最小 forward 以验证 mcoplib / flash_mla / mctlassEx 是否可加载。

## 限制

- 必须 `--no-build-isolation`；隔离构建会用 build-system 的 `torch==2.14.1` 从索引安装，容易与 MACA 镜像 torch 的本地版本/ABI 不一致。
- 依赖表不声明运行时实际 torch 版本（build-system 的 torch 仅构建期生效），镜像 torch 换版不会在安装期被发现；`torch_build.py` 会拒绝超出 `(2,11)..(2,14)` 的版本。
- `mcoplib` 是 import 硬依赖：`layernorm.py:50-52` 无条件导入，不能只靠关 `SGLANG_USE_MCOPLIB` 绕过；纯 CPU/非 MACA 调试需改代码加守卫。
- `flash_mla`、`FlashInfer` 不在依赖表，缺包在 import 或首次 forward 才失败；依赖表仍带 `humming-kernels[cu13]`、`quack-kernels` 等 CUDA 标签包，MACA 兼容性未验证。
- AOT 与 JIT 必须使用同源 SDK/MACA 路径；cuda_home/device_compiler 在 MACA 下依赖 `$MACA_PATH/tools/cu-bridge`，路径缺失会退回 `/opt/maca` 或找不到编译器。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。
- 未在 MACA 构建机实测构建；构建耗时、体积与导入/forward 验证未做。

## 备注

- 目标镜像启动前另见 [deploy-checklist.md](../guides/deploy-checklist.md) 的 mcoplib/FlashMLA 检查。


## 迁移溯源

- 旧 Wiki `scope`（迁移前）：`branch=cr1`、`model=与模型无关`、`hardware=['maca']`、`engine=sglang-maca`；本卡 `scope.branch` 已更新为 `v0522`，旧 cr1 分支记录未在本地 `5e6ce8f9` 核验。
- 旧 Wiki 卡：`recipe-build-wheel`（`knowledge/metax/recipes/recipe-build-wheel.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-build`、`upstream-metax-quant`、`upstream-metax-misc`、`doc-main-guide`、`src-metax-docs`
- 旧字段 `type`：`Recipe`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`recipe-build-wheel`（`knowledge/metax/recipes/recipe-build-wheel.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`recipe`
- 旧字段 `status`：`recommended`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-build](../guides/build.md) (`inference/sglang/guides/build`)
- [topic-maca-overview](../guides/overview.md) (`inference/sglang/guides/overview`)
- [pitfall-mcoplib-import](../runbooks/pitfall-mcoplib-import.md) (`inference/sglang/runbooks/pitfall-mcoplib-import`)
- [cap-jit-deepgemm](../capabilities/cap-jit-deepgemm.md) (`inference/sglang/capabilities/cap-jit-deepgemm`)

### 旧来源

- `upstream-metax-build`
- `upstream-metax-quant`
- `upstream-metax-misc`
- `doc-main-guide`
- `src-metax-docs`

### 旧 Wiki 结构化字段

```yaml
knowledge_scope: metax
verified_at: '2026-11-26'
commit_refs:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_pinned:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_corpus: []
```
