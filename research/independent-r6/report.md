# 独立 Agent 算子对照 r6

两版使用同一个 WMMA kernel，以 BF16 加载、FP32 累加，再融合 bias、ReLU 和 BF16 写回。原生路径支持当前设备为 SM120 的连续 3×3 NCHW 卷积，B=1–8、Cin=1–64、Cout=1–16、H/W=1–128。其他算子和形状使用 SHA-256 已核验的冻结 R1。两版只供外层评测加载。 [NVIDIA Warp Matrix Functions](https://docs.nvidia.com/cuda/archive/12.9.0/cuda-c-programming-guide/index.html#warp-matrix-functions)

| 版本 | 工作区来源 | 释放边界 |
| --- | --- | --- |
| R5 | C ABI 内 `cudaMallocAsync`，每次最多请求 20 MiB | 当前 stream 的 `cudaFreeAsync` 和同步 |
| R6 | Python 在 `run_pipeline` 内新建一个 PyTorch CUDA `uint8` Tensor，每次最多请求 20 MiB + 255 字节 | Torch Tensor 保存到原生调用同步完成，其生命周期在当次调用内结束 |

R6 将同一工作区划分为两个 256 字节对齐的区域，分别用于当前输入和输出。小于所需容量的区域在入队前报错。两个版本均传入 PyTorch 当前 CUDA stream，使用当次的 pageable CPU 输入与设备端权重，提交一次 H2D、一次 kernel 和一次 D2H，最后同步并返回新分配的 CPU 输出。原生非零错误码在 Python 转为异常。源码比对显示融合 kernel 完全一致，CUDA 12.9.86 的 SM120 产物中设备指令逐条一致。

## 本地证据

- R5 在 WSL RTX 5060 上通过 6/6 实卡数值检查，覆盖双 stream、换输入与参数、空间尾块、双 batch 和未按 16 字节对齐的权重。返回值通过 FP32 参考容差，无效调用抛出异常。
- R6 在同一环境使用 CUDA Driver API 提供的独立 scratch，与 R5 配对通过 6/6，输出逐位一致。测试故意将 scratch 基址偏移一字节，覆盖完整的 255 字节对齐余量，实际最大传入容量为 655,615 字节。缩小一字节会在计算前报错，CPU 哨兵保持原值。两版的 CPU R1 路径均通过公共 9/9 和附加换参状态 3/3。
- R5 CUDA pool 的本地峰值为已用 655,360 字节、保留 33,554,432 字节，调用全部完成后两者当前值均为零。默认 release threshold 为零，最终 stream 同步可归还备用页。R6 的原生库保留 memcpy 与 stream 同步接口，工作区改由调用者管理。R6 的 PyTorch CUDA allocator 入口仍待 5090 Task worker 验证。 [CUDA Stream Ordered Memory Allocator](https://docs.nvidia.com/cuda/archive/12.9.0/cuda-runtime-api/group__CUDART__MEMORY__POOLS.html)

R1 的 5090 窄卷积 kernel 为 3.584 µs，完整调用中位数为 96.46 µs。达到 2× 目标需要节省约 15.4–19.3 µs，R5 与 R6 的 5090 延迟尚待同卡测量。配对时在相同数据、种子和运行次序下记录三轮 pageable CPU 到就绪 CPU 的时间，另测首调、设备 kernel、两段搬运和同步。R5 记录 CUDA pool 的实际已用与保留峰值，R6 记录 Torch allocator 的已分配与保留峰值。计时包含各版本实际发生的工作区分配与释放。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `4071a0456b91eb96da359ce52f459b6034dd66c087240079790693a88ae1799f`。

本次发布记录 CPU、离线编译和 RTX 5060 功能验证。RTX 5090 的端到端数据待后续配对。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再将同一目录传入 `python verify.py`。可选 `--compile-blackwell` 检查 Triton 的 `sm_120` 编译。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)

完整源码包含 R1 回退和本地功能探针。解包后在根目录使用 CUDA 12.9 构建。

```sh
nvcc -std=c++17 -O3 -arch=sm_120 --shared --cudart=shared -Xcompiler=-fPIC independent-r5/narrow_conv.cu -o independent-r5/libp04_r5.so
nvcc -std=c++17 -O3 -arch=sm_120 --shared --cudart=shared -Xcompiler=-fPIC independent-r6/narrow_conv.cu -o independent-r6/libp04_r6.so
```

CPU 校验入口为 `independent/verify.py`。对应的 `probe.py` 用于 RTX 5060 功能验证。
