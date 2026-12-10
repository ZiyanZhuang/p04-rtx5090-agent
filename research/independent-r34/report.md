# 独立 Agent 算子对照 r34

在 R32 的同一前置检查和 R16 绑定下，固定算术、当前流、Runtime D2H 与同步。单独比较 Runtime `cudaMemcpyAsync` 和 Driver `cuMemcpyHtoDAsync` 完成 pageable H2D。CPU 夹具通过同址换数据与错误优先级，RTX 5090 两路公开各9/9。

这个实验的源码没有提供给 Qwen。

CUDA 队列源码 SHA-256 为 `1e9e9ae474610ac84d4b315728a9aff4df75d70c03f091d15fb201bfc2c3cede`。

使用 `python3 -B independent-r34/build.py --build-dir "$BUILD"` 构建并运行 CPU 夹具。真实 CUDA 配对入口为 `independent-r34/compare_worker.py`。 两个目标形状的配对中位均变慢，CUDA Driver 主机 API 的 CUPTI 归因也不完整。 [RTX 5090 实测](gpu-validation.md)

同卡验证使用自行从课程官网取得的第四题公开资料，保留 `cases.json`、`check.py` 和 `reference.py` 原名。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)
