# 独立 Agent 算子对照 r26

固定 R16 的算术、工作区、输入 H2D、kernel、当前 stream 和同步。小 LayerNorm 在 kernel 入队后，D2H 前对不超过 512 KiB 的本次 pageable 输出每个覆盖页触写一字节。原 D2H 覆盖写入。CPU 15 个边界与五种队列状态通过，CUDA 12.9 静态构建完成。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `ff9ac4c59feec2cf9677d1cb63599e5778ecc71bd440bccbdd4c27976bd816da`。

本次发布记录 CPU、离线编译和 RTX 5060 功能验证。RTX 5090 的端到端数据待后续配对。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再将同一目录传入 `python verify.py`。可选 `--compile-blackwell` 检查 Triton 的 `sm_120` 编译。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)
