# R38 真卡复现

解开本目录的 GPU 源码 ZIP。课程公开的 check.py、cases.json 和 reference.py 放到 public/。复用 R37 GPU 增量包中的 paired.py 和 stages.py，预检固定两个工具的 SHA-256。按包内 gpu-study/README.md 构建 R8 队列和 R16 binding，再以同一张 RTX 5090、两条 Torch intra-op 线程运行两个臂。

[三轮实测](RESULTS.md) · [GPU 源码](gpu-validation-source.zip) · [R37 实测支持](../independent-r37/gpu-validation.md) · [GPU 校验清单](GPU-SHA256SUMS)
