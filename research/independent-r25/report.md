# 独立 Agent 算子对照 r25

以冻结 R16 为基线，尝试复用当前 CUDA 设备索引，仍在每次调用读取实际能力及 stream。保持目标驱动和方法身份守卫。合成 CPU 配对省约 61.4 ns，归档生产入口沿用 R16 的相同字节。CPU 公开 9/9、附加 3/3。真实 GPU 耗时增益待证。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `cf02f73dfb980fc065e9685792df5910b7614a2089d699b6312729aba174eba3`。

本次计时来自 CPU 模拟。以同一个公开检查输入目录执行探针。

`python3 -B independent-r25/probe.py --public-payload "$PUBLIC_INPUTS" --output r25-cpu.json`

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再用该目录作为下方 CPU 复测的 `PUBLIC_INPUTS`。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)
