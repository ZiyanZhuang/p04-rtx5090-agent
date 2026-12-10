# R38 窄 3×3 卷积的短归约块

冻结的 R1 已沿 `Cin × 3 × 3` 将输入通道和空间偏移一起送入 BF16 dot，使用 FP32 累加、偏置和 ReLU。R29 已对照 BK32 和 BK64，R31 单测流水级数，R36 单测 warps。R38 只把 R16 原生卷积入口的 BK 从 32 改为 16，继续使用同一 R1 kernel、NCHW/OIHW、BP32、BC16、4 warps、3 流水级、128 线程、R16 C++ binding 和 R8 队列。该原型只用于独立评估。[R29](../independent-r29/report.md) · [R31](../independent-r31/report.md) · [R36 离线数据](../independent-r36/report.md)

| `B/Cin/Cout/H/W` | CTA 数 | K 步 BK32 / BK16 | 填充后 K | 寄存器/线程 | 动态共享内存 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `1/32/8/64/64` 旧锚点 | 128 | 9 / 18 | 288 / 288 | 40 / 36 | 4096 / 2048 B |
| `1/64/8/16/128` 长 K 控制 | 64 | 18 / 36 | 576 / 576 | 40 / 36 | 4096 / 2048 B |
| `2/8/8/16/128` 短 K 主对照 | 128 | 3 / 5 | 96 / 80 | 40 / 40 | 4096 / 2048 B |
| `2/13/7/19/37` 奇数矩形、仅用作边界验证 | 44 | 4 / 8 | 128 / 128 | 56 / 48 | 3072 / 1536 B |

八个 SM120 cubin 均由 CPU 环境中的 Triton 3.5.1 编译。四组沿用 `mma.sync.aligned.m16n8k16.row.col.f32.bf16.bf16.f32`、128 线程和相同 pointer ABI。静态共享内存均为 1024 B，无 spills、stack 或 local bytes。BK16 的静态 MMA 站点从 2 降到 1，归约环次数增加。64×64 两种 BK 的填充后 K 相同，CTA 数也相同，因此离线结果未支持把共享内存减半换算为这项用例的速度收益。短 K 对照的填充 K 减少 16 个，也增加两次循环，这是本轮唯一值得进一步比对的假设。移植至实际 Task 时需重新读取 Triton 3.3 ABI 与资源，并按配对实测判断。

CPU 用手写的 NCHW 定位及边界掩码复演两种 BK，以独立的 FP32 `conv2d` 检查。两组输入和原地址更新参数在四种几何共通过 16/16 项，最大相对 L2 为 `4.3166e-5`。另用可手算的稀疏输入检查批次、输入输出通道、非对称偏移、矩形右下边界和 ReLU。CPU 数值夹具没有执行 GPU kernel。

在已有 CPU Torch、固定 Triton 和可用 `cuobjdump` 的环境复验。

```bash
CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 python3 -B \
  independent-r38/audit.py \
  --cuobjdump /usr/local/cuda/bin/cuobjdump --output /tmp/p04-r38-offline.json
python3 -B -m unittest discover -s independent-r38 -v
```

当前保留原 R16 路由。若进行真卡复验，优先验证同一短 K 形状的端到端、kernel 和队列，再用旧锚点及长 K 几何检测回退。任何真卡结果仍需要公开 9/9、双流正确性、原始绑定、交错三轮和实际发射，当前没有同卡用时或官方评分。

[研究源码](source.zip) · [相对 R37 增量](changes.zip) · [校验清单](SHA256SUMS)
