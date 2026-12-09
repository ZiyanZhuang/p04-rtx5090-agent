# 独立 Agent 算子对照 r29

单批窄 3×3 卷积只将归约块宽度从 32 改为 64，沿用 R16 C++ 绑定、R8 队列、CUDA stream 及 32 像素 tile。CPU 公开与附加 9/9、3/3，两块宽度的独立 FP32 oracle 各为 10/10。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `f1694e9cd8539da8e77d90a80f269717c9f338c16688cb9ce7e89e1e2d684e05`。

真卡同算术配对复用原 R16 绑定。运行 `python3 -B independent-r29/compare_worker.py --help` 查看输入。 [RTX 5090 实测](gpu-validation.md)

同卡验证使用自行从课程官网取得的第四题公开资料，保留 `cases.json`、`check.py` 和 `reference.py` 原名。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)
