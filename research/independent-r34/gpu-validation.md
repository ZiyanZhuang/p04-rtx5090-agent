# R34 的 pageable H2D 同卡对照

RTX 5090 上两路公开均为 **9/9**。窄 64×64 3×3 和小 LayerNorm 1049×128 在默认及另一条 CUDA stream 上，通过同址改写输入、改写 GPU 参数、逐位对照和独立 CPU 输出检查。两路使用同一个 Triton cubin、R32 元数据检查与 R16 C++ 绑定。只变更 H2D 的调用入口，保留相同 Runtime D2H 和同步。

| 用例 | 参考三轮，µs | Runtime H2D 三轮，µs | Driver H2D 三轮，µs | Driver 配对中位增时 |
| --- | --- | --- | --- | ---: |
| 窄 64×64 | 111.675 / 103.956 / 103.744 | 64.585 / 59.616 / 58.939 | 62.464 / 62.565 / 62.487 | 2.949 µs |
| 小 LayerNorm | 135.530 / 133.316 / 131.769 | 73.590 / 71.425 / 74.696 | 76.305 / 73.175 / 72.847 | 1.750 µs |

输入、输出覆盖页均通过 CUDA 未注册内存检查。每臂每形状另采七个 CUPTI 窗口。窄卷积与小 LayerNorm 两路的 H2D 均观察到 pageable DMA，中位分别为 5.696→5.728 µs、5.793→5.792 µs。Runtime H2D 各七次能对应主机 API，Driver H2D 各七次缺少唯一主机 API 关联。Driver 路径的主机调用耗时无法由这批 trace 确定。实测端到端为两组各一轮改善、六轮相对参考均低于 2×，继续沿用原 Runtime 路径。

NVIDIA CUDA 12.9 允许 `cuMemcpyHtoDAsync` 的整个源区间为未注册 host 内存。即使使用异步接口，pageable 传输仍可能包含主机阻塞或暂存。实验的完整时延包含这些开销。 [CUDA 内存管理](https://docs.nvidia.com/cuda/archive/12.9.0/cuda-driver-api/group__CUDA__MEM.html) · [同步语义](https://docs.nvidia.com/cuda/archive/12.9.0/cuda-driver-api/api-sync-behavior.html)

作业 `pt-0783s8dw`，只读观察者 `pt-nx1v8mbs`。Worker 报告 SHA-256 `434bdf27309ae6626ac0cf1848663eedb905c4729e3fad92a19fc3ac4647930a`，本地核验回执 `b914758dc3bfc11e1276eadea3864ecf9db60bfce69e89571bbff921d03fc180`。
