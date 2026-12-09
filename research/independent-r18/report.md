# 独立 Agent 算子对照 r18

按 SHA-256 载入冻结 R16 与 R17。矩阵、3×3 和小 LayerNorm 走 R16。合法的 1×1 pageable CPU 输入不超过 512 KiB 时使用 R17，守卫拒绝时由 R16 处理原调用。CPU 公开 9/9、附加 3/3。本机 RTX 5060 三组组合入口与普通 R1 逐位一致，覆盖双 stream 和 512 KiB 边界。

组合入口用于外部独立对照。

对照源码 SHA-256 为 `70a1ce8d87f969579ce952d2b73cf0196b34ac2b9428c442dba8ddba90ad8ca0`。

此归档记录 CPU 路由检查和本机 CUDA Driver 功能回执。真实 RTX 5090 同卡配对与端到端耗时另行报告。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再用该目录运行 `python independent-r18/probe.py --public-payload "$PUBLIC_INPUTS"`。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)

完整包包含冻结组件、构建源码和测试。增量包以 R17 为基准。
在目标 Worker 运行 `python independent-r16/build.py --build-dir "$BUILD" --cuda-include /usr/local/cuda/include`。
把生成的 `p04_r16_binding.so` 放在 R16 入口旁，再把同一份 `libp04_r8.so` 放在 R16 与 R17 各自的入口旁。
对照直接 R16 与 R18 时，共用同一路径下的 R16 绑定库。加载入口为 `independent-r18/submission.py`。 [R8 构建命令](../independent-r8/report.md)

在 CPU 复测命令上加 `--library "$R8_LIBRARY"` 启用本机点卷积 CUDA 检查。
