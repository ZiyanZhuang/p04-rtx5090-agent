# R59 独立 R1 卷积的空间 tile 32→64

R4 在同一独立 R1 上试过空间 tile 32→16。已有 R1 变体还测过归约 tile 和流水级数，未找到 BP64 的独立 R1 实测。R57 改的是 v2.61 现场生成的另一套算术。R59 直接比较原始 R1 与空间 tile 64，用于研究两种 CTA 划分的代价。

只对合法的 B1、Cout 8 或 16、3×3、已公布通道和空间范围启用 BP64。其余卷积仍用 BP32。冻结的 kernel、BK32、BC16、四个 warp、FP32 累加和融合 bias/ReLU、掩码、权重、输入输出边界及当前流不变。输入与输出都使用当次张量。64×64 的空间网格从 128 降至 64，新增矩形对照 16×128 从 64 降至 32。实际编译布局、共享内存、寄存器和 CUPTI 网格单列保存。网格缩小可能减少每个空间块的重复工作，也可能减少并行度。占用率和速度尚未实测。

两臂先通过原公开 9/9，再核对两个新种子的目标形状、相同地址更新输入和参数、两条流、新 BF16 CPU 输出及旧结果保留。每臂在独立子进程检查显存和页锁内存，保留课程资源门槛。端到端比较包含冻结课程参考，每条流三轮、每轮在同种子上轮换三臂六种次序。CUPTI 与完整墙钟分开，在每条流上按相同数据交叉运行 AB 与 BA。仅在物理活动和真实发射元数据齐全时归因阶段时差。

在兼容的 Linux CUDA 12.9/Triton 3.3.0 Worker 中保留一张 RTX 5090，提供原公开三个文件 `public/cases.json`、`public/check.py`、`public/reference.py`，并将 `P04_TASK_GPU_UUID` 设为分配的同一物理设备。将 `scratchDir` 指向独立可写目录。

```sh
sha256sum --check SOURCE-SHA256SUMS
python3 -B -m unittest discover -v -p test_r59.py
OMP_NUM_THREADS=4 python3 -B worker.py --work "$PWD" --output "$scratchDir/r59-result.json"
```

本包用于独立研究，课程资料由操作者另行提供。CPU 模拟仅验证限定分派、发射参数和采样顺序，未测量 GPU 时延或资源峰值。
