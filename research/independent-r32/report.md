# 独立 Agent 算子对照 r32

试验用一个 C++ 前置调用完成本次 Tensor 的布局、放置、形状和参数对齐检查，保留 R16 的设备、流、算术、入队与 C++ 校验。CPU 测试 37 项通过，公开 9/9。作为受控对照构建。

这个实验的源码没有提供给 Qwen。

C++ 前置检查源码 SHA-256 为 `5b88e2035a470d93ef6acb19b0e456c3762c6badfd42878926a98d5ffb332466`。

在 RTX 5090 上试验只读 Tensor 元数据的前置检查，另行计时完整调用。 [RTX 5090 实测](gpu-validation.md)

同卡验证使用自行从课程官网取得的第四题公开资料，保留 `cases.json`、`check.py` 和 `reference.py` 原名。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)
