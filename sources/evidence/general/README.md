# General inference concept derivation checks

本目录包含通用推理概念卡片的确定性推导/算术校验脚本，仅使用 Python 标准库、纯 CPU 运行，不进行 GPU/网络访问，也不产生硬件性能实测结论。脚本用于核对卡片中的公式、单位换算、小型确定性模拟与边界算例；卡片通过 `evidence` 角色引用具体函数名，来源 URL 指向固定 git 提交的真实文件行。

## 运行

在知识仓根目录执行：

```bash
for f in sources/evidence/general/scripts/*.py; do
  echo "===== $f"
  python3 "$f"
done
```

每个脚本打印 `CASE <name> ...` 行并以 `SUMMARY <script> PASS` 结束；任一断言失败会以非零状态退出。`raw-output.txt` 为当前脚本的一次完整输出快照，可供离线复核。

## 脚本与主题

- `scripts/fundamentals.py`：通信代价基础、时延/吞吐/goodput、内存层次、请求生命周期。
- `scripts/attention.py`：在线 softmax、注意力架构 KV/FLOPs、后端分派、数据布局、注意力 kernel 算例。
- `scripts/adapter.py`：适配器内存、分布式适配器、异构批处理、租户隔离。
- `scripts/communication.py`：集合通信算法、通信重叠、通信原语、互连网络。
- `scripts/disaggregation.py`：PD 分离、KV handoff、传输优化、多轮 PD、EPD、AFD、前端分离、多级服务。
- `scripts/input_multimodal.py`：输入缩减、语义缓存、模型级联、音频服务、多模态运行时。
- `scripts/graph_kernel.py`：CUDA graph、运行时图管理、torch.compile、GEMM/GEMV、kernel 分派/融合、访存与运行时 kernel。
- `scripts/kv_cache.py`：KV 生命周期、分页分配、前缀缓存、布局寻址、量化、卸载分层、驱逐/准入、混合状态、KV 传输连接器、循环状态池。
- `scripts/moe.py`：路由选择、token 分发、专家计算 roofline、combine、专家负载均衡、MoE 流水线。

## 边界

数值为解析模型或小规模合成算例，参数（峰值算力、带宽、时延等）为假设值，用于说明量级与失效边界，不代表 SGLang 或任何硬件（含 MetaX）的实测性能或支持声明。SGLang 行为描述固定在卡片声明的提交 `dab234654b0630d30c7041d0239154188b20c35c`，具体实现与行号以该提交源码为准。
