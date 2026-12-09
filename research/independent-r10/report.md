# 独立 Agent 算子对照 r10

试验预先组装六个 ctypes 启动参数。在 RTX 5060 上保留同一桥接库，108 对调用均逐位一致。主机计时只有 3/9 个区组占优，区组配对节省中位数为 −4.909 µs。R10 收录试验与样本，生产实现保留 R9 的相同源码字节。CPU 公开 9/9、附加 3/3。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `eeff6a07eac15f2da66adca8603506cb3a2978955c54ff8a6e4fbc301838f5c2`。

该研究归档保留所有 RTX 5060 区组样本。RTX 5090 上的端到端证据见 [R9](../independent-r9/gpu-validation.md)。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再将同一目录传入 `python verify.py`。可选 `--compile-blackwell` 检查 Triton 的 `sm_120` 编译。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)

用 [R8 构建命令](../independent-r8/report.md) 生成桥接库。
用 `python independent-r10/cuda_host_study.py --library "$R8_LIBRARY"` 复测两个 stream 上的配对时间。
