# 独立 Agent 算子对照 r2

R2 沿用 R1 的矩阵、卷积和归一化 kernel、launch 配置、通用 FP32 路径及阻塞式 D2H。它仅在默认 Task CUDA stream 上对小于等于 1 MiB 的连续 BF16 输入复用一块设备缓冲区。每次仍从新 pageable CPU 输入执行 H2D，使用该次调用的参数，并返回新分配且已就绪的 CPU 输出。

缓冲区在首次符合条件时创建。租约覆盖 H2D、kernel 和 D2H，争用、其他 stream、其他设备和大输入走 R1 路径。入队后报错会先等待 stream，等待失败就丢弃缓冲区并报告错误。设备缓冲区最多 1 MiB，冷调用单独计时。R1 和 R2 只供外层评测加载。

| 版本 | `submission.py` SHA-256 |
| --- | --- |
| R1 | `efaf246f58e1e6863aeff48ae637d98411b10c6fce4897409f596b87f8923fcf` |
| R2 | `68e65d56ac2b2da8c9e41f24cf57b9b28826600267f67e36451636c36f8163a3` |

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `68e65d56ac2b2da8c9e41f24cf57b9b28826600267f67e36451636c36f8163a3`。

对照组使用同一张 RTX 5090 和相同输入，参考时间覆盖从 CPU 输入到 CPU 输出可读的完整路径。

| 用例 | 复测 | 参考 / 对照三轮 |
| --- | ---: | --- |
| matrix-public | 1 | 1.221× / 1.594× / 15.181× |
| matrix-narrow | 1 | 1.646× / 1.422× / 2.470× |
| conv-64-narrow | 1 | 1.456× / 1.413× / 1.310× |
| conv-1x1-narrow | 1 | 1.995× / 1.298× / 0.100× |
| layernorm-small | 1 | 1.884× / 1.412× / 1.461× |
| layernorm-small-wide | 1 | 1.310× / 1.229× / 1.136× |
| layernorm-small-wide | 2 | 1.223× / 1.240× / 1.490× |
| layernorm-small | 2 | 1.481× / 1.428× / 1.426× |
| conv-1x1-narrow | 2 | 1.427× / 1.428× / 1.355× |
| conv-64-narrow | 2 | 1.342× / 1.287× / 1.319× |
| matrix-narrow | 2 | 1.368× / 1.296× / 1.293× |
| matrix-public | 2 | 1.496× / 1.391× / 1.543× |

对照公开 GPU 正确性 9/9。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再将同一目录传入 `python verify.py`。可选 `--compile-blackwell` 检查 Triton 的 `sm_120` 编译。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)
