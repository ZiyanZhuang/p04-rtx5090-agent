# 独立 Agent 算子对照 r30

试验只缓存目标硬件属性，命中仍核对进程、驱动与当前 CUDA context，逐调用读取设备和 stream。21 项模拟校验通过，公开 CPU 9/9。安全检查下 CPU 模拟九组均比 R25 慢，配对中位增加 297.5 ns。归档保留冻结 R16 入口，实机收益待证。

这个实验的源码没有提供给 Qwen。

探针源码 SHA-256 为 `ad5735f6be423918756d14fa75f0e5003749ee940ee8471fbf7b720c77d9adc7`。

本次计时来自 CPU 模拟。以同一个公开检查输入目录执行探针。

`python3 -B independent-r30/probe.py --public-payload "$PUBLIC_INPUTS" --output r30-cpu.json`

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再用该目录作为下方 CPU 复测的 `PUBLIC_INPUTS`。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)
