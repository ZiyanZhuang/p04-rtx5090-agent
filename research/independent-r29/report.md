# 独立 Agent 算子对照 r29

单批窄 3×3 卷积只将归约块宽度从 32 改为 64，沿用 R16 C++ 绑定、R8 队列、CUDA stream 及 32 像素 tile。CPU 公开与附加 9/9、3/3，两块宽度的独立 FP32 oracle 各为 10/10。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `f1694e9cd8539da8e77d90a80f269717c9f338c16688cb9ce7e89e1e2d684e05`。

本次发布记录 CPU、离线编译和 RTX 5060 功能验证。RTX 5090 的端到端数据待后续配对。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再将同一目录传入 `python verify.py`。可选 `--compile-blackwell` 检查 Triton 的 `sm_120` 编译。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)
