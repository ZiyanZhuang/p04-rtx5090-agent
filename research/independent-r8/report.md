# 独立 Agent 算子对照 r8

同一份 R1 Triton cubin 使用当前 stream。R8 在一个原生主机调用中依次提交 H2D、kernel、D2H 和同步。设备缓冲和 pageable CPU 输出均在调用内重新分配。本机 RTX 5060 的五组结果与普通 R1 逐位一致，覆盖换参、双 stream 和空间尾块。CPU 公开及附加检查为 9/9、3/3。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `d1d34ad7d7dff12e37ea74af41d1efcf0a29436f2b1d3112f4d194f6eb10b8c9`。

本次发布记录 CPU、离线编译和 RTX 5060 功能验证。RTX 5090 的端到端数据待后续配对。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再将同一目录传入 `python verify.py`。可选 `--compile-blackwell` 检查 Triton 的 `sm_120` 编译。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)

解包后使用 CUDA 12.9 在根目录构建。

```sh
nvcc -std=c++17 -O3 --shared --cudart=shared -Xcompiler=-fPIC \
  independent-r8/queue_bridge.cu -L/usr/local/cuda/lib64/stubs -lcuda \
  -o independent-r8/libp04_r8.so
```

用 `python independent-r8/probe.py --library independent-r8/libp04_r8.so --public-payload "$PUBLIC_INPUTS"` 运行功能检查。通用公开 CPU 检查入口为 `independent/verify.py`。
