# 独立 Agent 算子对照 r11

将当次设备输入和输出放在一块新分配的 256 字节对齐工作区，保留 R8 C ABI 和单独的 pageable CPU 输出。RTX 5060 的四组真实 CUDA 功能验证与 R9 逐位一致，覆盖两条 stream、换参和小空间尾部。CPU 公开 9/9，附加换参与状态 3/3。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `14508e256e452650a94d2a6cdf0f29a26505fc7fc2f8e01cb21a8ab1bfdd49ae`。

本机探针使用 CUDA Driver API 分配测试工作区。PyTorch CUDA 分配器和 RTX 5090 端到端表现另行复测。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再将同一目录传入 `python verify.py`。可选 `--compile-blackwell` 检查 Triton 的 `sm_120` 编译。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)

用 [R8 构建命令](../independent-r8/report.md) 生成桥接库。
用 `python independent-r11/probe.py --library "$R8_LIBRARY" --public-payload "$PUBLIC_INPUTS"` 复测工作区区域和数值。
