# 独立 Agent 算子对照 r31

单批窄 3×3 卷积仅将 Triton 流水级数由默认 3 改为 1。保留 R16 CUDA 交付和全部 tile。CPU 公开 9/9、附加 3/3，独立 FP32 数值对照各 10/10。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `0418b42c143d404b0a440c2147701077700906efb563a5e55776167461c2cca9`。

真卡同算术配对复用原 R16 绑定。运行 `python3 -B independent-r31/compare_worker.py --help` 查看输入。 [RTX 5090 实测](gpu-validation.md)

同卡验证使用自行从课程官网取得的第四题公开资料，保留 `cases.json`、`check.py` 和 `reference.py` 原名。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)
