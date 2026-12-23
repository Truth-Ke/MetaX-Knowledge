# 路由与控制面（Routing）

<!-- BEGIN MANAGED NAVIGATION -->
本主题区分面向前端请求的副本路由方式与准入、P/D 专门路由。

> 状态（含子目录）：稳定版（stable）5 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 请求与语义、缓存感知路由

#### 稳定版（stable）
- [请求路由（Request Routing）](request-routing.md)
- [缓存感知路由（Cache-Aware Routing）](cache-aware-routing.md)
- [语义路由（Semantic Routing）](semantic-routing.md)

### 准入控制与 P/D 路由

#### 稳定版（stable）
- [准入控制（Admission Control）](admission-control.md)
- [PD 路由（Prefill/Decode Disaggregation Routing）](pd-routing.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [准入控制（Admission Control）](admission-control.md) — 请求进入前由网关限流/并发/队列与引擎 token 预留共同把关；静态预留避免超售但牺牲利用率，仅按 prompt 接纳会留下生成超售风险。 (`inference/shared/concepts/routing-control-plane/admission-control`, stable)
- [缓存感知路由（Cache-Aware Routing）](cache-aware-routing.md) — 网关用近似 radix/前缀匹配启发式判断哪个 worker 可能命中前缀 KV，配合队列负载平衡；它是基于文本匹配的启发式，不是读取真实 KV。 (`inference/shared/concepts/routing-control-plane/cache-aware-routing`, stable)
- [PD 路由（Prefill/Decode Disaggregation Routing）](pd-routing.md) — Prefill/Decode 分离把两阶段放到不同 worker 池，并通过 KV 传输/亲和性协调；路由要保证 KV owner 与 decode rank 对齐、传输带宽与失败语义可控。 (`inference/shared/concepts/routing-control-plane/pd-routing`, stable)
- [请求路由（Request Routing）](request-routing.md) — 网关在多个 worker/副本间选择目标：round-robin、random、power-of-two、prefix_hash、cache_aware、bucket 等，策略、负载指标与健康检查共同决定效果。 (`inference/shared/concepts/routing-control-plane/request-routing`, stable)
- [语义路由（Semantic Routing）](semantic-routing.md) — 按请求语义/难度/意图路由到不同模型/资源（如小模型优先、大模型兜底）；当前 pin 的 SGLang gateway 策略只按模型/worker 路由，未发现语义分类器实现。 (`inference/shared/concepts/routing-control-plane/semantic-routing`, stable)
<!-- END GENERATED INDEX -->
