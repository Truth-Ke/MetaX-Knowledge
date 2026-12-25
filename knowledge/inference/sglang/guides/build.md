---
type: Guide
title: MACA 构建差异与工具链（v0522）
description: v0522 构建引脚、Rust/Torch 版本门限、AOT 在 SGLANG_USE_MCOPLIB=True 时短路到 mcoplib、JIT 的 cu-bridge/cucc 与 maca_compat.h、import 硬依赖及版本串。
tags:
- task.lookup
- topic.compilation
- topic.tooling
- topic.deployment
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: pyproject-build
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/pyproject.toml#L1-L9
  locator: python/pyproject.toml:1-9
  role: reference
- key: pyproject-deps
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/pyproject.toml#L24-L101
  locator: python/pyproject.toml:24-101
  role: reference
- key: cargo
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/rust/sglang-radix-tree/Cargo.toml#L23-L28
  locator: rust/sglang-radix-tree/Cargo.toml:23-28
  role: reference
- key: toolchain-file
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/rust/rust-toolchain.toml#L1-L4
  locator: rust/rust-toolchain.toml:1-4
  role: reference
- key: torch-build
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/rust_extensions/torch_build.py#L15-L16
  locator: python/sglang/srt/rust_extensions/torch_build.py:15-16
  role: reference
- key: torch-build-flags
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/rust_extensions/torch_build.py#L82-L102
  locator: python/sglang/srt/rust_extensions/torch_build.py:82-102
  role: implementation
- key: aot-setup
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/aot/setup.py#L33-L49
  locator: python/sglang/kernels/aot/setup.py:33-49
  role: implementation
- key: aot-flags
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/aot/setup.py#L55-L92
  locator: python/sglang/kernels/aot/setup.py:55-92
  role: implementation
- key: platform-py
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/aot/python/sgl_kernel/platform.py#L7-L17
  locator: python/sglang/kernels/aot/python/sgl_kernel/platform.py:7-17
  role: implementation
- key: env-mcoplib
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1006
  locator: python/sglang/srt/environ.py:1006
  role: reference
- key: build-version
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/_build_version.py#L7-L30
  locator: python/sglang/_build_version.py:7-30
  role: implementation
- key: setup-rust
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/setup.py#L189-L211
  locator: python/setup.py:189-211
  role: implementation
- key: jit-toolchain
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/jit/utils/compile/toolchain.py#L35-L53
  locator: python/sglang/kernels/jit/utils/compile/toolchain.py:35-53
  role: implementation
- key: jit-toolchain2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/jit/utils/compile/toolchain.py#L74-L109
  locator: python/sglang/kernels/jit/utils/compile/toolchain.py:74-109
  role: implementation
- key: jit-flags
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/jit/utils/compile/toolchain.py#L160-L219
  locator: python/sglang/kernels/jit/utils/compile/toolchain.py:160-219
  role: implementation
- key: deps-spdlog
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/jit/utils/deps.py#L73-L83
  locator: python/sglang/kernels/jit/utils/deps.py:73-83
  role: implementation
- key: layernorm-import
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/layernorm.py#L50-L52
  locator: python/sglang/srt/layers/layernorm.py:50-52
  role: constraint
- key: flashmla-wrapper
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/aot/python/sgl_kernel/flash_mla.py#L8-L24
  locator: python/sglang/kernels/aot/python/sgl_kernel/flash_mla.py:8-24
  role: constraint
- key: maca-compat
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/jit/include/sgl_kernel/maca_compat.h#L1-L11
  locator: python/sglang/kernels/jit/include/sgl_kernel/maca_compat.h:1-11
  role: implementation
- key: flashmla-backend
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/flashmla_backend.py#L14
  locator: python/sglang/srt/layers/attention/flashmla_backend.py:14
  role: constraint
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/topics/build.md
  locator: knowledge/metax/topics/build.md
  role: reference
aliases:
- topic-maca-build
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
- id: v0522-build-pins
  kind: config
  section: 分支基线
  scope:
    platforms:
    - any
    framework: sglang
    branch: v0522
  evidence:
  - pyproject-build
  - pyproject-deps
  - cargo
  - toolchain-file
  - torch-build
  note: v0522 的 python/pyproject.toml build-system 钉 torch==2.14.1；[project].dependencies 不声明 torch；Rust Cargo.toml 钉 tch="=0.24.0"；rust/rust-toolchain.toml 为 1.92；torch_build.py 允许 torch (2,11)..(2,14)。pyproject 还钉 compressed-tensors==0.15.0.1、numpy==1.26.4、pyarrow==25.0.1、tilelang>=0.1.12、tokenizers>=0.23.1,<0.24、torchao==0.9.0、transformers==5.16.1、sglang-kernel==0.4.9，并含 humming-kernels[cu13]==0.1.12、quack-kernels==0.6.5。
  locator: python/pyproject.toml:1-9
- id: v0522-rust-build
  kind: config
  section: 分支基线
  scope:
    platforms:
    - any
    framework: sglang
    branch: v0522
  evidence:
  - torch-build
  - torch-build-flags
  note: torch_build 检查 torch 版本在 _MIN_SUPPORTED_TORCH=(2,11) 与 _MAX_SUPPORTED_TORCH=(2,14) 之间；设置 LIBTORCH_BYPASS_VERSION_CHECK=1、CC_SHELL_ESCAPED_FLAGS=1；torch>=2.12 追加 -std=c++20；CXXFLAGS 追加 -include <compat_header>；设置 LIBTORCH/RUSTFLAGS rpath。
  locator: python/sglang/srt/rust_extensions/torch_build.py:15-102
- id: v0522-aot-mcoplib-shortcut
  kind: code
  section: AOT 与依赖
  scope:
    platforms:
    - any
    framework: sglang
    branch: v0522
  evidence:
  - aot-setup
  - platform-py
  - env-mcoplib
  note: kernels/aot/setup.py 先读平台 helper：若 use_mcoplib(is_maca(torch_version) or torch_version=="unknown") 为真，只执行 setup(**setup_kwargs) 安装 Python 包装并 sys.exit(0)，不做 native 编译。use_mcoplib 读 SGLANG_USE_MCOPLIB（默认取传入 default，MACA 默认 True）；运行时 environ.py:1006 的 SGLANG_USE_MCOPLIB 默认 True。
  locator: python/sglang/kernels/aot/setup.py:45-49
- id: v0522-aot-compile
  kind: config
  section: AOT 与依赖
  scope:
    platforms:
    - any
    framework: sglang
    branch: v0522
  evidence:
  - aot-flags
  - maca-compat
  note: 关闭 mcoplib 后 AOT 才编译：nvcc flags 固定含 -DUSE_MACA=1 与 -include sgl_kernel/maca_compat.h；include_dirs 含 $MACA_PATH/include（默认 /opt/maca）与 flashinfer include。maca_compat.h 在 __MACACC__ 下为空缺的 __grid_constant__ 提供宏。
  locator: python/sglang/kernels/aot/setup.py:55-92
- id: v0522-jit-toolchain
  kind: config
  section: JIT 工具链
  scope:
    platforms:
    - any
    framework: sglang
    branch: v0522
  evidence:
  - jit-toolchain
  - jit-toolchain2
  - jit-flags
  - deps-spdlog
  note: JIT 的 cuda_home 在 is_maca_runtime() 时回落到 $MACA_PATH/tools/cu-bridge（默认 /opt/maca）；device_compiler_path 在 MACA 缺 nvcc 时用 cu-bridge/bin/cucc；maca_home 从 cu-bridge 路径反推或取 MACA_PATH。target_flags 按检测到的 capability 生成 -gencode=arch=compute_X,code=sm_X；base_cuda_flags 在 MACA 追加 -include sgl_kernel/maca_compat.h；base_link_flags 追加 -L$MACA_PATH/lib、-L$MACA_PATH/lib64、-lruntime_cu。deps.py 在 MACA 允许缺失 flashinfer 的 spdlog 头。
  locator: python/sglang/kernels/jit/utils/compile/toolchain.py:35-219
- id: v0522-import-deps
  kind: code
  section: AOT 与依赖
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - layernorm-import
  - flashmla-wrapper
  - flashmla-backend
  note: layernorm.py 顶层无条件 from mcoplib.custom_ops import ...，缺 mcoplib 即 import 失败；MACA 的 sgl_kernel/flash_mla.py 顶层 import flash_mla，失败时抛 "Failed to load the MACA flash_mla package"；flashmla_backend.py 导入该 wrapper。
  locator: python/sglang/srt/layers/layernorm.py:50-52
- id: v0522-version-and-rust-exts
  kind: config
  section: 版本串与构建过滤
  scope:
    platforms:
    - any
    framework: sglang
    branch: v0522
  evidence:
  - build-version
  - setup-rust
  - aot-setup
  note: _build_version.BASE_VERSION="0.5.22"，maca_version 输出 {BASE_VERSION}+{node}-maca{MACA_AI_VERSION，默认 0.0.0.0}；AOT setup 额外追加 +maca{MACA_AI_VERSION}.torch{ver}。SGLANG_BUILD_RUST_EXTS 支持未设/空/all（全建）、none（不建）、逗号分隔子串；空项抛 ValueError。
  locator: python/sglang/_build_version.py:7-30
---
## 分支基线

以下均为 0522（`dab23465`）固定源码事实：

| 项目 | 0522 值 | 证据 |
|---|---|---|
| build-system torch | `torch==2.14.1` | `python/pyproject.toml:6` |
| 运行期 torch 依赖 | 不声明（由镜像提供） | `python/pyproject.toml:25-101` |
| Rust `tch` | `=0.24.0` | `rust/sglang-radix-tree/Cargo.toml:27` |
| Rust 工具链 | `1.92` | `rust/rust-toolchain.toml:2` |
| torch 支持范围 | `(2,11)` .. `(2,14)` | `torch_build.py:15-16` |
| torchcodec | `0.15.0` | `python/pyproject.toml:90` |

- `torch_build_configuration` 设置 `LIBTORCH_BYPASS_VERSION_CHECK=1`、`CC_SHELL_ESCAPED_FLAGS=1`；torch>=2.12 时追加 `-std=c++20`，并追加 `-include <compat_header>` 与 rpath。

## AOT 与依赖

- **MACA 默认短路到 mcoplib**：`kernels/aot/setup.py` 调 `use_mcoplib(is_maca(torch_version) or torch_version == "unknown")`；为真时只安装 Python wrapper 并 `sys.exit(0)`，不编译 native 扩展。`use_mcoplib()` 读 `SGLANG_USE_MCOPLIB`（默认取传入 default），运行时 `environ.py:1006` 默认 True。
- **真实 AOT 编译**：关闭 mcoplib 后，`include_dirs` 加入 `$MACA_PATH/include`（默认 `/opt/maca`）与 flashinfer include；`nvcc_flags` 固定含 `-DUSE_MACA=1` 与 `-include sgl_kernel/maca_compat.h`。该头文件在 `__MACACC__` 下仅为缺失的 `__grid_constant__` 提供宏。
- **import 硬依赖**：
  - `layernorm.py:50-52` 顶层无条件 `from mcoplib.custom_ops import ...`，缺 mcoplib 即 `ImportError`；`SGLANG_USE_MCOPLIB` 只控制使用路径，不能关掉该 import。
  - `kernels/aot/python/sgl_kernel/flash_mla.py` 顶层在 MACA import `flash_mla`，失败后所有调用抛 `ImportError("Failed to load the MACA flash_mla package")`；`flashmla_backend.py:14` 导入该 wrapper。
  - `mctlassEx` 缺失时 `deep_gemm_wrapper/entrypoint.py` 选择 `backend="torch_bf16"`；但 W4A8 masked 路径硬 import `MaskedGroupedGEMM`。
  - `mxmesh` 优先、`deep_ep` 次之，两者都无则首次初始化 DeepEP 时 `FileNotFoundError`（`deepep.py:91-104`）。
  - FlashInfer 不在 pyproject 依赖表，需镜像自带；JIT 侧 `deps.py:73-83` 对 MACA 跳过缺失的 flashinfer spdlog 头检查。

## JIT 工具链

- `cuda_home()` 在 MACA 运行时回落到 `$MACA_PATH/tools/cu-bridge`；`device_compiler_path()` 在 MACA 且 `bin/nvcc` 不存在时用 `cu-bridge/bin/cucc`；`maca_home()` 可由 `MACA_PATH` 指定或从 cu-bridge 路径反推。
- `target_flags()` 按已检测到的 GPU arch 生成 `-gencode=arch=compute_X,code=sm_X`（HIP 用 `--offload-arch`）；`base_cuda_flags()` 在 MACA 追加 `-include sgl_kernel/maca_compat.h`；`base_link_flags()` 在 MACA 追加 `-L$MACA_PATH/lib -L$MACA_PATH/lib64 -lruntime_cu`。
- JIT 与 AOT 的 compat 头/运行库需同源；MACA 镜像需提供 cu-bridge 与 runtime。

## 版本串与构建过滤

- `_build_version.py`：`BASE_VERSION="0.5.22"`；`maca_version(commit)` 生成 `{BASE_VERSION}+{commit}-maca{MACA_AI_VERSION}`，`MACA_AI_VERSION` 默认 `0.0.0.0`；AOT `setup.py` 再追加 `+maca{MACA_AI_VERSION}.torch{token}`。
- 硬钉依赖包括 `compressed-tensors==0.15.0.1`、`numpy==1.26.4`、`pyarrow==25.0.1`（注释说明 PyArrow 26 需 NumPy>=2）、`tilelang>=0.1.12`、`tokenizers>=0.23.1,<0.24`、`torchao==0.9.0`、`transformers==5.16.1`、`sglang-kernel==0.4.9`；还保留 CUDA 标签包 `humming-kernels[cu13]==0.1.12` 与 `quack-kernels==0.6.5`。
- `SGLANG_BUILD_RUST_EXTS` 在 `python/setup.py:189-211` 解析：未设/空/`all` 全建，`none` 不建，逗号分隔按子串匹配；出现空项抛 `ValueError`。
- 构建建议：使用 `python -m build --wheel --no-isolation` 或 `pip wheel --no-build-isolation --no-deps`，避免隔离环境按 PyPI 安装与镜像不一致的 torch。

## 限制与待验证

- 未执行实际 wheel 构建或安装测试；未在 C500/C550/C600U 上验证 JIT/AOT 产物兼容性；性能/产物体积未测。
- 未验证 `humming-kernels[cu13]`/`quack-kernels` 在 MACA 镜像中的可用性。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`build`（`knowledge/metax/topics/build.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-build`、`src-metax-docs`、`doc-main-guide`
- 旧字段 `type`：`Guide`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`topic-maca-build`（`knowledge/metax/topics/build.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`topic`
- 旧字段 `verified_at`：`2026-11-26`
- 旧字段 `confidence`：`verified`

### 相关卡

- [topic-maca-overview](overview.md) (`inference/sglang/guides/overview`)
- [topic-maca-platform](platform.md) (`inference/sglang/guides/platform`)
- [topic-maca-kernels](kernels.md) (`inference/sglang/guides/kernels`)
- [topic-maca-differences](differences.md) (`inference/sglang/guides/differences`)
- [pitfall-mcoplib-import](../runbooks/pitfall-mcoplib-import.md) (`inference/sglang/runbooks/pitfall-mcoplib-import`)

### 旧来源

- `upstream-metax-build`
- `src-metax-docs`
- `doc-main-guide`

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
