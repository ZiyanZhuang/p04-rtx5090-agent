# R37 同卡复现文件

先解开 GPU 源码 ZIP，再在同一工作根目录叠加 GPU 增量 ZIP。增量包含配对、CUDA 分段、第三次试验的回退及状态验证入口。

在匹配的 Triton 3.3 和 CUDA 环境构建 R8 队列与 R16 的 PyTorch binding。将课程公开的 reference.py、check.py、cases.json 放进 public 目录。预检固定三个公开输入和两个计时工具的 SHA-256。将 Torch 设为两条 intra-op 线程，依次运行 fallback.py 和 r3_worker.py run。两条命令通过 binding、queue、public、helpers、output 参数传入路径，第二条还接收 preflight 和 state-report。

原始回执清单记录预检、运行库和本地测试的标识。公开复现文件另有完整下载校验清单。

[源码](gpu-validation-source.zip) · [增量](gpu-validation-changes.zip) · [GPU 校验](GPU-SHA256SUMS) · [实测结果](RESULTS-R3.md)
