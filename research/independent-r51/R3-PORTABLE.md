# R51 r3 复现实验文件

先解包 `R51-evaluator-source.zip`，再将 `R51-r3-increment.zip` 叠加到同一目录。增量中 `worker.py`、`diagnose_r51.py`、`allocator_r3.py`、`replay.py` 来自经过认证的 r3 运行载荷。`replay.py` 包含远端运行时的紧凑版本，保持与实测同字节。矩阵 A 源码在基础包 `independent/submission.py`，B 由 `experiment.py` 的单一 BK 扰动产生。

提供课程已公开的 `cases.json`、`check.py`、`reference.py` 所在目录。可用校验清单中的 `public_inputs` 绑定实际版本。形状与随机种子由独立实验脚本生成，归档中没有任务凭据、私有题面或现场生成源码。

在与报告一致的 Linux/CUDA PyTorch、Triton 环境中，以 UID 65534 的测试进程运行。为该用户准备可读的源码和公开输入目录，以及专用的可写临时目录。`GPU` 取分配给本次实验的单张 RTX 5090 的完整 `GPU-…` UUID，可从 `nvidia-smi -L` 读取。命令示例见下。

```bash
CUDA_VISIBLE_DEVICES="$GPU" P04_TASK_GPU_UUID="$GPU" \
  OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 \
  python -B independent-r51/worker.py --public /path/to/public --output /tmp/r51-result.json
```

增量附带真实 r3 暖测及 CUPTI 活动数据、前两次失败的脱敏回执，以及 r3 边界说明。原始平台启动与接收文件由原运行者本地保留，其摘要用于证明本归档对应同一实测。
