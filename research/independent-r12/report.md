# 独立 Agent 算子对照 r12

同一调用内只读一次输入字节数和参数地址，检查对齐后复用这些值。CPU 微测节省约 82.8 ns。RTX 5060 两条 stream 上的 144 对均逐位一致，主机计时仅 5/9 区组占优。计时波动超过微测收益，研究入口保留 R11 的相同字节。CPU 公开 9/9、附加 3/3。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `14508e256e452650a94d2a6cdf0f29a26505fc7fc2f8e01cb21a8ab1bfdd49ae`。

本机配对针对热入队参数读取，工作区分配在计时窗口之外。完整 RTX 5090 调用见 [R11](../independent-r11/gpu-validation.md)。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再将同一目录传入 `python verify.py`。可选 `--compile-blackwell` 检查 Triton 的 `sm_120` 编译。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)

用 [R8 构建命令](../independent-r8/report.md) 生成桥接库。
用 `python independent-r12/address_study.py --library "$R8_LIBRARY"` 复测读取和入队。
