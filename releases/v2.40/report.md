# v2.40 验证报告

根据 v2.32 现场小 LayerNorm 的 AttributeError，首轮与修订提示明确 Python 侧的合法 Triton 向上取整 helper。两种版本的 CPU API 核验和提示回归通过，双卡结果待测。

本版的公开归档记录源码和依赖校验。

完整 ZIP SHA-256 为 `efef79d36b214f5c02162f2391181e9a1fb80cb0991b3c1797c73b0e035453bf`。
增量以 `v2.39` 为基准。新增 0，修改 2，删除 0 个文件。
