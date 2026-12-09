# RTX 5090 Task worker 启动接口验证

单卡探针读取了与冻结 R1 相同的现场张量。Task 上的模块版本为 PyTorch `2.8.0a0+5228986c39.nv25.06` 和 Triton `3.3.0`，安装包记录为 `torch 2.8.0a0+5228986c39.nv25.6` 和 `pytorch-triton 3.3.0+git96316ce52.nvinternal`。模块与安装包版本分别核验。

小 LayerNorm 和窄卷积均验证通过。两个 CUDA stream 上的已编译路径使用当次的输入、权重、偏置和输出张量，结果与普通 R1 JIT 逐位一致。真实未对齐参数及安装 pre-run hook 两种情况均进入普通 JIT。启动器闭包记录三维 grid 和编译模块。

本次验证覆盖兼容性。R3 发布版使用原有的 Triton 3.5.1 版本条件，实际端到端性能须用支持该 Task 安装包的新候选比较。

[R3 对照源码与范围](report.md) · [Triton 3.3.0 编译启动器](https://github.com/triton-lang/triton/blob/v3.3.0/python/triton/compiler/compiler.py#L403-L413)
