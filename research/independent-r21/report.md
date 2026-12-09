# 独立 Agent 算子对照 r21

以冻结 R16/R8 为基线，在独立副本逐调用记录 Torch 设备分配、pageable CPU 输出分配、H2D API、kernel 提交、D2H API 和原有同步。端到端保留原始对照。CUPTI 在另一窗口采集 GPU 活动，用同一拷贝的关联 ID 核对 API 返回与 DMA 完成顺序。

这个实验的源码没有提供给 Qwen。

探针源码 SHA-256 为 `8d3de988357040aff0608ea05cc1d10b6a8aa246d4e36306927df269cfd6e211`。

本机窄卷积与小 LayerNorm 的 CPU 夹具均与冻结 R16 逐位一致。四类模拟 CUDA 错误保留原同步和错误优先级，人工时间线验证了关联及缺失关联两种处理。CUDA 12.9 完成两套真实桥接的构建。RTX 5090 同卡结果和 CUPTI 证据另行报告。

同卡验证使用自行从课程官网取得的第四题公开资料，保留 `cases.json`、`check.py` 和 `reference.py` 原名。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)

## 构建与复测

在解包根目录运行 CPU 夹具。此步骤使用 CUDA 头文件和 CPU Torch。

```sh
build=$(mktemp -d)
MAX_JOBS=1 python3 -B independent-r21/build.py --build-dir "$build" \
  --cuda-include /usr/local/cuda/include --cpu-fixture
python3 -B independent-r21/probe.py --build "$build" --cpu-fixture --output results/r21-cpu.json
```

在 RTX 5090 目标 Worker 的 Torch 环境重新构建。将 `PUBLIC` 指向公开资料目录。

```sh
build=$(mktemp -d)
MAX_JOBS=1 python3 -B independent-r21/build.py --build-dir "$build" \
  --cuda-include /usr/local/cuda/include
python3 -B independent-r21/probe.py --build "$build" --public "$PUBLIC" --output results/r21.json
```

构建器核对冻结源文件的 SHA-256，再分别生成原始与插桩共享库。探针输出逐调用时钟和独立 CUPTI trace。发布包携带功能结果及构建摘要，复测时在目标环境生成二进制。

增量包基于 R20 的 `source.zip`。按 `change-manifest.json` 核对基准包摘要，把 `overlay/` 文件复制到基准包解包根目录，再核对全部文件摘要。
