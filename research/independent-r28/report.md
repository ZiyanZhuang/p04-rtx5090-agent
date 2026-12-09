# 独立 Agent 算子对照 r28

只读查询同一张 RTX 5090 的 Linux 驱动模式以及 CUDA 12.9 Driver/Runtime pageable 内存属性。Worker 仅检查能力。Windows 和 WSL 各 5 项 CPU 模拟通过。

这个实验的源码没有提供给 Qwen。

探针源码 SHA-256 为 `f5a3890edfea0408d2eca49a4243d0059972bcdfed71c1c6eaff057848e2b733`。

在有 CUDA 12.9 的 Worker 解包执行 `python3 -B hmm-capability/probe.py --device 0`。这一路径仅查询 GPU 属性。[RTX 5090 实测](gpu-validation.md)
