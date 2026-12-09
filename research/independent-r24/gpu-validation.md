# R24 映射主机输出的 RTX 5090 测量

同一张 RTX 5090 上，两版共用算术和普通 pageable H2D。两路公开各 9/9，六形状各三轮在两个 stream 上验证新输入、实时参数及独立 CPU 输出。R24 的映射缓冲为 **512 KiB**。CUPTI 在合格形状均记录 H2D 和 kernel，未出现独立 D2H DMA，输出通过同步后 CPU 复制交付。诊断固定 Torch intra-op 为两个线程。

| 形状 | R16 三轮端到端 µs | R24 三轮端到端 µs | GPU kernel µs，R16 → R24 | R16 独立 D2H µs |
| --- | --- | --- | --- | ---: |
| 小 LayerNorm | 76.42、80.82、82.56 | 81.65、87.38、86.65 | 1.408 → 7.456 | 5.151 |
| 64×64 窄 3×3 | 67.06、62.01、60.88 | 66.93、61.62、61.54 | 3.712 → 4.704 | 1.472 |

小 LayerNorm 的三轮均变慢。窄 3×3 的 R24 对参考分别为 1.979、2.146、2.160×，端到端变化在 0.7 µs 内。另窗采样中，R24 小 LayerNorm 的 stream 同步和 CPU 复制中位分别为 14.803、7.067 µs，窄 3×3 为 11.461、1.686 µs。映射路径把输出传输纳入 kernel，GPU 承担宿主写入，CPU 仍需要同步和新输出复制。保留 R16 作为独立性能基线。[CUDA 映射内存文档](https://docs.nvidia.com/cuda/archive/12.9.0/cuda-c-programming-guide/index.html#mapped-memory)
