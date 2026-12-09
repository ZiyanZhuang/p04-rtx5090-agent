# 独立 Agent 算子对照 r13

让小 LayerNorm 复用冻结 R1 的同一份 4-warp Triton cubin，同时通过 R8 ABI 合并本次入队。范围为宽度不超过 256、BF16 输入不超过 512 KiB。RTX 5060 双 stream 五组与普通 R1 逐位相同。CPU 公开 9/9、换参与状态 3/3，R11 的 64×64 卷积回归通过。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `04b6e5b51f6256dfc569dea29b0cb2a31684b66c023c73285e84d62d05683e50`。

本机探针使用原生 CUDA Driver API 分配设备内存，RTX 5090 上的 PyTorch CUDA 实际路径另作配对。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再将同一目录传入 `python verify.py`。可选 `--compile-blackwell` 检查 Triton 的 `sm_120` 编译。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)

用 [R8 构建命令](../independent-r8/report.md) 生成桥接库。
用 `python independent-r13/probe.py --library "$R8_LIBRARY" --public-payload "$PUBLIC_INPUTS"` 复测小 LayerNorm。
