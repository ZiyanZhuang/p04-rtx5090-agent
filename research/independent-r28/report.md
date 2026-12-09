# 独立 Agent 算子对照 r28

只读查询同一张 RTX 5090 的 Linux 驱动模式以及 CUDA 12.9 Driver/Runtime pageable 内存属性。Worker 仅检查能力。Windows 和 WSL 各 5 项 CPU 模拟通过。

这个实验的源码没有提供给 Qwen。

探针源码 SHA-256 为 `f5a3890edfea0408d2eca49a4243d0059972bcdfed71c1c6eaff057848e2b733`。

本次发布记录 CPU、离线编译和 RTX 5060 功能验证。RTX 5090 的端到端数据待后续配对。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再将同一目录传入 `python verify.py`。可选 `--compile-blackwell` 检查 Triton 的 `sm_120` 编译。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)
