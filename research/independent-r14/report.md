# 独立 Agent 算子对照 r14

检验 512 KiB 和 1 MiB 输入的当次锁页暂存，每种 40 对 RTX 5060 稳态调用均逐位一致。完整中位数分别从 264.44、349.36 µs 增至 1719.95、1933.40 µs。仅比较本机复制加桥接也较慢。该试验使用 CUDA Driver 分配，归档保留 R11 同字节源码。CPU 公开 9/9、附加 3/3。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `14508e256e452650a94d2a6cdf0f29a26505fc7fc2f8e01cb21a8ab1bfdd49ae`。

当次直接锁页的结果只代表本机 CUDA Driver 夹具。PyTorch Task 环境的锁页分配器另有实现。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再将同一目录传入 `python verify.py`。可选 `--compile-blackwell` 检查 Triton 的 `sm_120` 编译。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)

用 [R8 构建命令](../independent-r8/report.md) 生成桥接库。
用 `python independent-r14/pin_study.py --library "$R8_LIBRARY"` 复测主机锁页和拷贝。
