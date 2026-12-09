# 独立 Agent 算子对照 r27

以 Qwen 已生成、可独立核验的 device 输出为前提。对同一算术、H2D、输入和当前流，比较 PyTorch 通用 `.cpu()` 与调用同一 c10 CUDA 同步 memcpy 的通用 D2H 尾段。CPU 夹具覆盖独立新输出、原始位、非默认流、保护性回退和失败传播。

这个实验的源码没有提供给 Qwen。

探针源码 SHA-256 为 `85bc9313ab6523d2dc462a49922d9dc07d5a4b5856c8a215c8438777d51b5b20`。

本次发布记录 CPU、离线编译和 RTX 5060 功能验证。RTX 5090 的端到端数据待后续配对。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再将同一目录传入 `python verify.py`。可选 `--compile-blackwell` 检查 Triton 的 `sm_120` 编译。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)
