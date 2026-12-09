# R28 真实 RTX 5090 的普通 pageable 访问能力

在任务镜像内按 PCI 位置匹配 CUDA Driver、CUDA Runtime 和 `nvidia-smi` 的同一张 RTX 5090。驱动为 `580.95.05` 开源内核模块，运行库为 CUDA `12.9`，主机 Linux 为 `5.14.0-284.25.1.el9_2.x86_64`。

| 能力 | Driver | Runtime |
| --- | ---: | ---: |
| `pageableMemoryAccess` | **0** | **0** |
| `pageableMemoryAccessUsesHostPageTables` | 0 | 0 |
| `managedMemory` | 1 | 1 |
| `concurrentManagedAccess` | 1 | 1 |
| `hostRegisterSupported` | 1 | 1 |

两套 API 查询都成功。该 Worker 的普通系统 pageable 内存没有 GPU 访问能力，已加载系统内核也低于 NVIDIA 对软件 HMM 列出的版本。managed memory 和注册内存能力属于不同的路径。本实验执行了零次 kernel，零次数据地址访问，后续保留 pageable 显式搬运。[CUDA 12.9 统一内存支持条件](https://docs.nvidia.com/cuda/archive/12.9.0/cuda-c-programming-guide/index.html#system-requirements-for-unified-memory)

验证作业 `pt-fn9e31pp`，只读观察者 `pt-osgmgca1`。原始报告 SHA-256 `075506115acbca69d3965a4784f9e48d689f1e4e08a50e4331ccbdd7796f42ef`，收集文件 SHA-256 `10343d69f89907f74f1f1567168ca0b59990c6349fc7d40ae928f82a71d86bb6`。
