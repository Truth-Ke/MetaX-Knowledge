# 图编译与捕获（Graph Compile）

<!-- BEGIN MANAGED NAVIGATION -->
本主题说明小内核启动开销下的图捕获、图生命周期管理、编译执行路径、上游 vLLM 编译期融合 pass 与自定义算子 fake/meta 边界。

> 状态（含子目录）：稳定版（stable）5 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 图捕获与运行时管理

#### 稳定版（stable）
- [CUDA Graph](cuda-graph.md)
- [Runtime Graph Management](runtime-graph-management.md)

### 图编译路径

#### 稳定版（stable）
- [torch.compile](torch-compile.md)

### PyTorch 自定义算子契约

#### 稳定版（stable）
- [PyTorch 自定义算子与 register_fake：不透明算子、FakeTensor 元数据与编译边界](custom-op-fake.md)

### 上游 vLLM 编译期融合

#### 稳定版（stable）
- [vLLM 上游 torch.compile 编译期融合 pass 与 pattern inventory（f3d536059，2026-05-15 刷新）](vllm-compile-fusion-passes.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [CUDA Graph](cuda-graph.md) — CUDA Graph 捕获/重放：launch 开销节省公式、静态地址/形状约束与 padding 浪费；SGLang v0522 分阶段 graph 配置、桶捕获与 ShapeKey 源码定位。 (`inference/shared/concepts/graph-compile/cuda-graph`, stable)
- [PyTorch 自定义算子与 register_fake：不透明算子、FakeTensor 元数据与编译边界](custom-op-fake.md) — 基于上游 PyTorch v2.10.0 源码与文档说明 torch.library.custom_op 的不透明边界、mutates_args 契约，以及为何 torch.compile/export/FX 追踪必须通过 register_fake 提供无数据张量的形状与 dtype 元数据。 (`inference/shared/concepts/graph-compile/custom-op-fake`, stable)
- [Runtime Graph Management](runtime-graph-management.md) — 运行时图管理：捕获桶集合选择、命中率/填充权衡、失效键与 shape key；SGLang v0522 分阶段默认、桶过滤与 ShapeKey 源码定位。 (`inference/shared/concepts/graph-compile/runtime-graph-management`, stable)
- [torch.compile](torch-compile.md) — torch.compile 通用机制：Dynamo 图捕获、graph break、guard 与重编译、动态形状与编译缓存成本模型（绑定上游 PyTorch v2.10.0）；自定义算子 fake/meta 边界与框架实现链接。 (`inference/shared/concepts/graph-compile/torch-compile`, stable)
- [vLLM 上游 torch.compile 编译期融合 pass 与 pattern inventory（f3d536059，2026-05-15 刷新）](vllm-compile-fusion-passes.md) — 基于 vllm-baseline-hotspot-analysis 参考文档梳理 vLLM 上游 src 树 origin/main f3d536059（2026-05-15 刷新）经 PassConfig 注册的编译期融合 pass 列表、15 行/12 个源文件的 pattern inventory 与替换线索、trace 分诊规则与 pass guard 边界，以及相关 overlap 家族和 PassConfig/PR 开关；非 MACA 验证、非固定知识仓快照，platforms=unknown。 (`inference/shared/concepts/graph-compile/vllm-compile-fusion-passes`, stable)
<!-- END GENERATED INDEX -->
