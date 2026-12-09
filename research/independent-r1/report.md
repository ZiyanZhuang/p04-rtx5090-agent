# 独立 Agent 算子对照 r1

`submission.py` 由独立 Agent 编写，供外层评测在同一张 Task GPU 上与 Qwen 现场生成的实现配对。Qwen 的运行目录、提示和发布包均独立于这个对照实现。

## 实现与验证目标

| 算子 | 实现 | 要核查的结果 |
| --- | --- | --- |
| 矩阵 | BF16 输入的块乘法用 FP32 累加，融合偏置和基于 erf 的 GELU | 公开矩阵和窄矩阵全对，计入全部搬运后检查配对加速 |
| 卷积 | 在 NCHW 布局内读取局部窗口，用 FP32 累加，融合偏置和 ReLU | 窄通道、边界填零和通道掩码正确，64×64 与 1×1 变体均覆盖 |
| 归一化 | 每个程序处理四行，FP32 两遍归约后融合仿射、SiLU 和门控 | 小尾块、非单位仿射和连续三次更换输入与参数均正确 |

之前的 RTX 5090 剖析记录中，64×64 窄卷积的计算段为 10.338 µs，包含六次 kernel 启动。小 LayerNorm 的计算段仅 4.864 µs，端到端仍为 139.60–165.12 µs，CPU 暂存复制约 56.01 µs。这版卷积只启动一次 kernel。小 LayerNorm 直接搬运原 pageable 输入并返回可读的 CPU 结果，省去显式锁页暂存。设备路径只为本次调用分配输入、输出，FP32 中间值保存在 kernel 内。通用 FP32 路径按 batch 或 1024 行切分。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `efaf246f58e1e6863aeff48ae637d98411b10c6fce4897409f596b87f8923fcf`。

对照组使用同一张 RTX 5090 和相同输入，参考时间覆盖从 CPU 输入到 CPU 输出可读的完整路径。

| 用例 | 复测 | 参考 / 对照三轮 |
| --- | ---: | --- |
| matrix-public | 1 | 1.904× / 0.101× / 15.465× |
| matrix-narrow | 1 | 1.608× / 1.432× / 2.539× |
| conv-64-narrow | 1 | 1.653× / 1.598× / 1.671× |
| conv-1x1-narrow | 1 | 2.352× / 1.539× / 1.669× |
| layernorm-small | 1 | 1.951× / 1.594× / 1.665× |
| layernorm-small-wide | 1 | 1.335× / 1.173× / 1.179× |
| layernorm-small-wide | 2 | 1.265× / 1.184× / 1.359× |
| layernorm-small | 2 | 1.591× / 1.596× / 1.707× |
| conv-1x1-narrow | 2 | 1.583× / 1.725× / 1.620× |
| conv-64-narrow | 2 | 1.632× / 1.608× / 1.607× |
| matrix-narrow | 2 | 0.260× / 1.343× / 1.314× |
| matrix-public | 2 | 1.422× / 1.434× / 1.589× |

对照公开 GPU 正确性 9/9。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再将同一目录传入 `python verify.py`。可选 `--compile-blackwell` 检查 Triton 的 `sm_120` 编译。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)
