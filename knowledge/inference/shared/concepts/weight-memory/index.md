# 权重与显存管理

<!-- BEGIN MANAGED NAVIGATION -->
本主题覆盖 HBM 预算划分、权重加载开销以及权重驻留与卸载策略。

> 状态（含子目录）：稳定版（stable）3 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 显存规划与权重加载

#### 稳定版（stable）
- [GPU 显存规划（GPU Memory Planning）](gpu-memory-planning.md)
- [权重加载（Weight Loading）](weight-loading.md)

### 权重驻留与卸载

#### 稳定版（stable）
- [权重驻留与卸载（Weight Residency & Offload）](weight-residency-offload.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [GPU 显存规划（GPU Memory Planning）](gpu-memory-planning.md) — 显存预算 = 设备容量 − 权重 − 激活峰值 − 图/工作池 − 预留 − headroom；剩余可分给 KV token 池，但容量值、KV 字节与各项开销需按模型/硬件实测核对。 (`inference/shared/concepts/weight-memory/gpu-memory-planning`, stable)
- [权重加载（Weight Loading）](weight-loading.md) — 启动/恢复时把 checkpoint 权重读入设备并分配/初始化；耗时取决于参数量、精度、存储/网络带宽、分片/并行与加载方式，并影响冷启动和显存规划。 (`inference/shared/concepts/weight-memory/weight-loading`, stable)
- [权重驻留与卸载（Weight Residency & Offload）](weight-residency-offload.md) — 空闲时释放/卸载权重、KV 或运行时缓冲到主机或丢弃，唤醒时恢复；节省显存/腾出 KV 的代价是传输时间与主机内存，适合长空闲且链路带宽足够的场景。框架实现入口指向 SGLang v0522 字段卡与 vLLM-MetaX allocator/sleep 卡。 (`inference/shared/concepts/weight-memory/weight-residency-offload`, stable)
<!-- END GENERATED INDEX -->
