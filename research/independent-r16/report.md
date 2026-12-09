# 独立 Agent 算子对照 r16

把 R13 通过验收的小 LayerNorm cubin 接到 R15 风格的本次分配和 C++ 入队。CPU 二维夹具 5/5，RTX 5060 最终 Driver 路由诊断 5/5 逐位正确，CPU 公开 9/9、附加 3/3。输出按新调用分配。真实 PyTorch CUDA 绑定的端到端结果另行测量。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `cf02f73dfb980fc065e9685792df5910b7614a2089d699b6312729aba174eba3`。

本机 GPU 探针验证实际 cubin、stream 及分离的原生 CUDA 队列。另有生产注册及 CPU 夹具。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再将同一目录传入 `python verify.py`。可选 `--compile-blackwell` 检查 Triton 的 `sm_120` 编译。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)

按 [R8 构建命令](../independent-r8/report.md) 生成桥接库。在 Task Torch 环境运行
`python independent-r16/build.py --build-dir "$BUILD" --cuda-include /usr/local/cuda/include`，
将 `p04_r16_binding.so` 与 R8 `.so` 一并放至 R16 入口目录。
