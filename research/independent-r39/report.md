# R39 小 LayerNorm 映射输入对照

R39 保留 R16 的 BR4 LayerNorm、C++ binding、设备工作区、GPU 权重和偏置、活跃 stream、pageable D2H 以及每次新建的 CPU 输出。原 R1 在源码中只有一个 `X` 载入点，每个元素供行内归一化和最后相乘使用。R22 在两端做暂存，R24 映射的是输出，这轮只研究输入一侧。[R22](../independent-r22/report.md) · [R24](../independent-r24/report.md)

| 臂 | CPU 输入处理 | kernel 的 X | 显式 H2D |
| --- | --- | --- | --- |
| A | 当前 pageable 输入，原 R8 | R16 工作区 X | pageable→设备 |
| B | 当前输入复制进共享的映射锁页槽 | R16 工作区 X | pinned→设备 |
| C | 同样复制到同一个映射锁页槽 | 经验证的 mapped device alias | 无；kernel 从该映射区读入 |

B/C 使用同一普通 `CU_MEMHOSTALLOC_DEVICEMAP` 模式。C 仍请求同样大小的 R16 工作区，留出的 X 分区不参与计算。两臂每次都完整复制本次输入，槽只保存已分配缓冲和证实的地址映射。没有调用者张量地址、权重数据或结果缓存，也不测 write-combining。用 `B→C` 隔离显式 H2D（与 kernel 发出的远端读取），再用 `A→C` 判断从本次原始 CPU 输入到本次 CPU 输出的实际成本。

NVIDIA 对离散 GPU 的建议适用于较少复用且合并访问的场合。C 省去显式 H2D 活动后，输入字节仍要跨 PCIe，开销会进入含远端读取的 kernel 阶段。CPU memcpy 和普通 pageable D2H 都保留。本地检查只能确认逻辑载入与现有 CUDA 调用边界，无法确定实际合并程度或 5090 的用时。[CUDA 12.9 Best Practices §9.1.3](https://docs.nvidia.com/cuda/archive/12.9.0/cuda-c-best-practices-guide/index.html#zero-copy)

沿用 R24 已验证的单个 512 KiB 槽、立即取得的互斥锁、设备与 CUDA context 生命周期、stream 归属、capture 检查、映射 flags 和 256 B 对齐验证。锁从 CPU 拷贝前一直持有到原 stream 同步返回。大小超限、占用、已有 context 不支持映射、流处于 capture 或映射证据不完整时，未入队即走原 R8。启动 B/C 之后若复制、launch 或同步出错，保留原错误优先级，停用该槽供安全退出，不改 context 标志。[CUDA 12.9 Runtime API](https://docs.nvidia.com/cuda/archive/12.9.0/cuda-runtime-api/group__CUDART__MEMORY.html)

## 本机证据

Linux C++ 构建通过，离线 `.so` 通过原 ABI，动态依赖中没有 CUDA 库，运行时才查驱动符号。CPU 夹具实际连接假 CUDA Driver/Runtime 与冻结 R8，核验 5/6 项 launch ABI、B 的 pinned H2D、C 的不同 host/device 地址、原 D2H 和两个流。通过模拟 C 在同步点仍在读映射数据时，另一线程尝试使用 B 并原路回退，证明槽未被提前覆盖。覆盖同址输入、同址参数更新、独立结果、512 KiB 边界、捕获/错误 context/foreign stream、映射别名拒绝、错误优先级和停用。六种分进程测试全部通过。

| `M×D` | 原 R16 工作区请求 | CUDA grid | 共同离线寄存器/线程 | 共同离线动态共享内存 |
| --- | ---: | --- | ---: | ---: |
| `1049×128` 主测 | 537343 B | `263×1×1` | 28 | 256 B |
| `1511×128` 中等行数对照 | 773887 B | `378×1×1` | 28 | 256 B |
| `1024×256` 输入恰至槽上限 | 1048831 B | `256×1×1` | 37 | 512 B |

同一个 BR4 kernel 编译出的 SM120 资源适用于三种传输模式。三份 cubin 的发射边界均为 128 线程，仍有独立 Y 指针。主测和宽度对照的 cubin 与冻结 R37 BR4 字节一致。三形状各两次的固定 BR4 CPU 参考检查通过。[离线收据](source.zip)

```bash
CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 python3 -B \
  independent-r39/audit.py --output /tmp/p04-r39-offline.json
```

## 目标 Worker 方案

- 保留真实 R16 的 Torch binding 和共享库，在 LayerNorm 的 `_norm_binding` 入口仅置换 B/C 的队列地址。三臂冻结同一 cubin SHA-256、BR4、grid 与 device workspace 范围。记录原 R8 与候选 library SHA、分配 flags、槽字节数与实际路由。CUDA Mapping 条件无法满足时，只能报告原路回退。其他算子沿用原路线。
- 两臂候选使用 `128` 和 `256` 两种合法小宽度及冻结工作区上限。把原地址更新输入、权重和偏置的双流数值及所有权检查与公共 9/9 作为验收。若提供冷路径数据，用独立进程各自记录首次分配，暖态统一预热，避免共享槽的首次分配偏袒先执行的一臂。
- 同卡交错三轮，从 CPU 输入到 CPU 输出。额外 CUPTI 窗口分别记录 A/B 的真实 H2D、C 的零显式 H2D、三臂的真实 kernel、普通 D2H、真实 CTA/grid 与同步。`p04_r39_profile` 记录 CPU copy-in、H2D API、launch、D2H API 和同步，独立窗口启用。先证实 B/C 真命中同一场景，再解释 C 的 kernel 是否抵消了省下的显式复制。C 必须在主测逐轮改善 B 与 A，才值得扩大范围。

目前仅完成 CPU 模拟和本地编译，未启动 SCO、CUDA 真卡或课程提交。

[研究源码](source.zip) · [相对 R38 增量](changes.zip) · [校验清单](SHA256SUMS)
