# 独立 Agent 算子对照 r3

R3 只调整小卷积和小 LayerNorm 的 Triton 启动路径。算子、参数、分块、H2D 和阻塞式 D2H 沿用 R1。设备输入大小在 1 MiB 以内、Triton 版本为 3.5.1、当前 CUDA 目标为 SM120 时，满足条件的调用可以复用已经编译的启动器。

最多缓存 16 个启动器，键包含 kernel、设备编号、三维 grid 和编译期常量。尺寸和 grid 从当前张量形状计算。每次调用将新张量传给启动器，从当前 CUDA stream 发射。缓存中只有编译模块、启动配置和常量。对齐检查只读取本次指针的低位，张量参数仅在当次调用参与启动。

Triton 3.5.1 的 `warmup` 接受 dtype 来生成 mock 参数，并据此假定至少 16 字节对齐。对应的 `CompiledKernel[grid]` 启动器接收原始顺序的参数，包括 constexpr。版本、硬件、对齐、调试或 JIT hook 条件超出适用范围时执行普通 JIT 路径。只在启动器准备阶段尝试回退，已发射 kernel 的错误会直接返回调用者。 [Triton JIT 源码](https://github.com/triton-lang/triton/blob/v3.5.1/python/triton/runtime/jit.py) · [编译启动器源码](https://github.com/triton-lang/triton/blob/v3.5.1/python/triton/compiler/compiler.py#L498-L511) · [CUDA 参数封装](https://github.com/triton-lang/triton/blob/v3.5.1/third_party/nvidia/backend/driver.py)

| 版本 | `submission.py` SHA-256 |
| --- | --- |
| R1 | `efaf246f58e1e6863aeff48ae637d98411b10c6fce4897409f596b87f8923fcf` |
| R3 | `22830593832851437b8af1f649c90b58dd1b416a8f7601ae9c5f7842062e9b3a` |

## 验证结果

- 本机 WSL RTX 5060，SM120，驱动 595.95，Triton 3.5.1。用 CUDA Driver API 分配同进程缓冲区，将真实 GPU 输入参数传给 R3 启动路径。卷积和归一化都在默认和另一个 stream 通过，换输入和参数后与普通 R1 JIT 输出逐位相同。实际偏移两个字节的参数触发普通 JIT，禁用版本开关和安装 pre-run hook 时也分别触发普通 JIT，输出均符合 FP32 参考容差。
- PyTorch 2.9.1 CPU 版公开正确性 9/9，附加仿射及输出状态检查 3/3。Triton 3.5.1 离线编译三个 SM120 kernel 共 3/3。AST 比对确认 R1 与 R3 的三个 kernel、FP32 回退和 `run_pipeline` 入口相同。
- 5060 检查覆盖实际启动 ABI。PyTorch CUDA 的完整搬运链路和端到端加速需要在 RTX 5090 复测。Task worker 若使用其他 Triton 版本，当前 R3 会回到普通 JIT 路径，无法测出缓存启动效果。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `22830593832851437b8af1f649c90b58dd1b416a8f7601ae9c5f7842062e9b3a`。

本次发布记录 CPU、离线编译和 RTX 5060 功能验证。RTX 5090 的端到端数据待后续配对。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再将同一目录传入 `python verify.py`。可选 `--compile-blackwell` 检查 Triton 的 `sm_120` 编译。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)
