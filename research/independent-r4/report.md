# 独立 Agent 算子对照 r4

v2.11 同卡结果中，R1 的 64×64 窄 3×3 卷积六轮为 1.598–1.671×。R2 每次将新输入复制到复用缓冲区，六轮为 1.287–1.456×，均慢于 R1。R4 从 R1 分出，仅把单 batch、3×3、输出通道数不超过一个 16 通道 tile 的卷积空间 tile 从 32 改为 16。GEMM 累加、每块四个 warp、输入输出搬运、矩阵与归一化沿用 R1。 [同卡比较](../README.md)

## 性能假设

每次卷积的 CTA 数为 `B × ceil(Cout/16) × ceil(H×W/BP)`。对于 B=1、Cout=8、H=W=64 的窄卷积，R1 启动 128 个 CTA，R4 启动 256 个 CTA。RTX 5090 有 170 个 SM，128 个 CTA 最多覆盖约 75% 的 SM，256 个 CTA 给调度器提供更充分的空间并行度。实际占用率仍取决于每块寄存器与共享内存用量、warp 调度和执行时序。更小的 tile 会增加权重块的读取任务数，缓存复用和 CTA 开销都可能影响结果。 [NVIDIA Blackwell 架构白皮书，第 14 页](https://images.nvidia.com/aem-dam/Solutions/geforce/blackwell/nvidia-rtx-blackwell-gpu-architecture.pdf#page=14)

按已测 R1 加速比换算，R4 若要在相同参考耗时下达到 2×，端到端各轮需比 R1 再缩短约 16.45%–20.10%。这只是门槛换算。下轮在同卡、同种子、同轮次下比较 R1 和 R4，在无 profiler 的三轮测试保留端到端时间。另行测实际 CTA 数、活跃 SM 和 warp 占用率、寄存器和共享内存、权重读流量、kernel 时间及 H2D、D2H。R4 的 5090 占用率与加速尚待实测。

## 本地验证

- PyTorch 2.9.1 CPU 版通过公开 9/9、附加仿射与状态 3/3、卷积路由 5/5。Triton 3.5.1 离线编译 4/4，包含 BP16、BP32、矩阵和归一化。
- WSL RTX 5060 上复用本地 CUDA Driver API 测试夹具，使用不同形状、权重和确定性种子。32×128 的两轮换参、128×16、17×23 合成尾块、双 batch 回退均符合 FP32 参考容差，五次 GPU 输出与 R1 逐位相同。功能探针覆盖两种 tile 的实卡数值，实际代码的分派条件通过独立路由检查。端到端搬运成绩采用 5090 配对结果。
- AST 比对中仅 `_run_cuda` 的卷积 tile 参数发生变化。R1 源码 SHA-256 为 `efaf246f58e1e6863aeff48ae637d98411b10c6fce4897409f596b87f8923fcf`。R4 源码 SHA-256 为 `0984fbdba33b992660ac43dc2bfbaa917ba471ae77c042184708398aa9044352`。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `0984fbdba33b992660ac43dc2bfbaa917ba471ae77c042184708398aa9044352`。

本次发布记录 CPU、离线编译和 RTX 5060 功能验证。RTX 5090 的端到端数据待后续配对。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再将同一目录传入 `python verify.py`。可选 `--compile-blackwell` 检查 Triton 的 `sm_120` 编译。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)
