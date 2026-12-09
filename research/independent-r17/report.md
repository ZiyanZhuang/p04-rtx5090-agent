# 独立 Agent 算子对照 r17

把 R1 的窄 1×1 卷积同一 Triton cubin 纳入 R13 工作区及 R8 交付。RTX 5060 四组逐位相等，覆盖换参、双 stream 和恰好 1 MiB。CPU 公开 9/9、附加 3/3，窄 3×3 和小 LayerNorm 回归通过。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `9477a075eef34d1aff9b604f69cb1744bcf71d2b89c59dd2b70bdaaa0dbd3a82`。

本机含真实 CUDA 及边界回读的三次重复一致。RTX 5090 的端到端结果另作同卡配对。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再将同一目录传入 `python verify.py`。可选 `--compile-blackwell` 检查 Triton 的 `sm_120` 编译。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)

按 [R8 构建命令](../independent-r8/report.md) 生成桥接库。
用 `python independent-r17/probe.py --library "$R8_LIBRARY" --public-payload "$PUBLIC_INPUTS"` 验证。
