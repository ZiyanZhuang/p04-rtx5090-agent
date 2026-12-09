# R21 pageable 复制与同步分段

在实际 RTX 5090 上构建原始 R16/R8 和单独的逐调用插桩。两路公开正确性均为 9/9。窄 3×3 和小 LayerNorm 各三轮、每轮 20 个新输入，验证了两个 stream、实时参数、逐位一致和独立 CPU 输出。

| 原生接口中位耗时，µs | 64×64 窄 3×3 | 1049×128 小 LayerNorm |
| --- | ---: | ---: |
| Torch 设备工作区分配 | 1.913 | 1.232 |
| pageable CPU 输出分配 | 0.862 | 0.878 |
| H2D API | 26.952 | 31.297 |
| Kernel enqueue API | 3.079 | 3.288 |
| D2H API | 23.743 | 30.866 |
| 最后的显式 stream 同步 | 0.678 | 0.585 |

另一时间窗口采用原始队列和 CUPTI 活动关联 ID。对两个形状各七次，H2D API 都在自身 DMA 完成前返回，D2H API 都在自身 DMA 完成后返回。窄 3×3 的 GPU H2D/计算/D2H 为 5.824/3.616/1.535 µs，小 LayerNorm 为 5.984/1.376/5.120 µs。原生接口与 GPU 活动来自不同窗口，分别用于定位各自耗时。CUDA 12.9 文档也说明 pageable 复制即使用异步 API，仍可能对主机同步。[CUDA API 同步说明](https://docs.nvidia.com/cuda/archive/12.9.0/cuda-runtime-api/api-sync-behavior.html)

大部分原生主机时间落在复制接口，末尾显式同步不到 1 µs。下一项同算术对照测量有界锁页暂存，计入两个 CPU copy、CUDA copy、等候同步以及最终新输出。课程计时覆盖这条完整路径。[课程第四题](https://mlsys.github.io/projects/#project-4)
