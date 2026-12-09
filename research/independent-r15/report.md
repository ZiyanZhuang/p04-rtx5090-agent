# 独立 Agent 算子对照 r15

在 Python 保留设备和 Triton ABI 守卫，C++ 负责当次工作区及 CPU 输出分配并调用原 R8 队列。本机 CPU 代理 4/4 逐位一致，64×64 尾段 8.964→7.560 µs，生产绑定的本机构建及载入约 5.25 秒。CPU 公开 9/9、附加 3/3。RTX 5090 端到端另行测量。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `9d996e7c7ab9d67264fa43fdba69c62f1fb5671607d3dc60f9c93597d9c5d72f`。

绑定使用目标 Worker 的 Torch ABI 构建。源码包包含构建脚本和 CPU 测试入口。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再将同一目录传入 `python verify.py`。可选 `--compile-blackwell` 检查 Triton 的 `sm_120` 编译。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)

先按 [R8 构建命令](../independent-r8/report.md) 生成桥接库。在 Task 的 Torch 环境中运行
`python independent-r15/build.py --build-dir "$BUILD" --cuda-include /usr/local/cuda/include`，
将生成的 `p04_r15_binding.so` 与同一 R8 `.so` 放在 `independent-r15/submission.py` 旁。
