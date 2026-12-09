# 独立 Agent 算子对照 r9

预建 R8 共享库的不可变路径对象，复用原有符号缓存及同一原生桥接库。本机九个区组、每组十万次热查询，中位数从 3599.4 ns 降到 76.4 ns。CPU 对照 9/9 与附加检查 3/3。主机微测单独报告。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `eeff6a07eac15f2da66adca8603506cb3a2978955c54ff8a6e4fbc301838f5c2`。

本归档包含主机微测脚本和全部区组样本。RTX 5090 端到端结果单列。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再将同一目录传入 `python verify.py`。可选 `--compile-blackwell` 检查 Triton 的 `sm_120` 编译。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)

用 [R8 构建命令](../independent-r8/report.md) 生成桥接库，将同一 `.so` 放在两个版本目录。
用 `python independent-r9/host_study.py --library "$R8_LIBRARY"` 复测主机查询，
用 `python independent-r9/verify.py --library "$R8_LIBRARY" --public-payload "$PUBLIC_INPUTS"` 校验单一改动和公开用例。
