# 独立 Agent 算子对照 r26

固定 R16 的算术、工作区、输入 H2D、kernel、当前 stream 和同步。小 LayerNorm 在 kernel 入队后，D2H 前对不超过 512 KiB 的本次 pageable 输出每个覆盖页触写一字节。原 D2H 覆盖写入。CPU 15 个边界与五种队列状态通过，CUDA 12.9 静态构建完成。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `ff9ac4c59feec2cf9677d1cb63599e5778ecc71bd440bccbdd4c27976bd816da`。

本机完成候选原生队列构建。RTX 5090 上的两路公开验证、三轮计时及驻留实测另附。 [GPU 回执](gpu-validation.md)

同卡验证使用自行从课程官网取得的第四题公开资料，保留 `cases.json`、`check.py` 和 `reference.py` 原名。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)
