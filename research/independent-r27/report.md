# 独立 Agent 算子对照 r27

以 Qwen 已生成、可独立核验的 device 输出为前提。对同一算术、H2D、输入和当前流，比较 PyTorch 通用 `.cpu()` 与调用同一 c10 CUDA 同步 memcpy 的通用 D2H 尾段。CPU 夹具覆盖独立新输出、原始位、非默认流、保护性回退和失败传播。

这个实验的源码没有提供给 Qwen。

探针源码 SHA-256 为 `85bc9313ab6523d2dc462a49922d9dc07d5a4b5856c8a215c8438777d51b5b20`。

RTX 5090 对照使用经过组件清单核验的现场生成设备函数。

[窄 3×3 配对](gpu-validation.md) · [小 LayerNorm 配对](norm-validation.md)

同卡验证使用自行从课程官网取得的第四题公开资料，保留 `cases.json`、`check.py` 和 `reference.py` 原名。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)
