# 独立 Agent 算子对照 r20

剖析冻结 R16 中窄 3×3 卷积和小 LayerNorm 的热调用，分别计量输入校验、Triton 当前设备/目标/stream 读取、热启动计划及绑定查询，以及 C++ 入口至结果可读。小 LayerNorm 的宽度桶候选以 1–256 的逐值等价检查和同卡配对验证。

这个实验的源码没有提供给 Qwen。

探针源码 SHA-256 为 `5d8d6f66847275e2190ac76d6e1e0aa6c4ad35972330c6f4e4313d219e43957c`。

本机 CPU 检查公开 9/9、附加 3/3。归档包含模拟绑定分段和内联守卫初筛的两份本机回执。它们的计时来自 CPU 夹具。

宽度桶候选在 RTX 5090 配对中的收益随轮次波动，继续采用冻结 R16。RTX 5090 实机结果另行报告。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再用该目录作为下方 CPU 复测的 `PUBLIC_INPUTS`。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)

## 复测

在解包根目录运行 CPU 夹具。

```sh
python independent-r20/probe.py --device fake --public-payload "$PUBLIC_INPUTS"
```

准备 R8 桥接库及 R16 绑定后，可用同一 Worker 做小 LayerNorm 的配对。探针每次运行核对冻结 R16 源码的 SHA-256。 [R16 构建命令](../independent-r16/report.md)

```sh
python independent-r20/probe.py --device cuda --public-payload "$PUBLIC_INPUTS" \
  --samples 400 --warmups 10 --compare-width-bucket
```

增量包基于 R19 的 `source.zip`。按 `change-manifest.json` 核对基准包摘要，把 `overlay/` 文件复制到基准包解包根目录，再核对全部文件摘要。
