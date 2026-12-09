# 独立 Agent 算子对照 r7

R7 从 R3 扩展启动器兼容范围。Triton 3.5.1 使用原有条件。已做过实际 ABI 检查的 5090 Task worker 需要同时满足下面两行的模块和安装包版本。

| 模块 | 模块 `__version__` | 安装包名 | 安装包版本 |
| --- | --- | --- | --- |
| `triton` | `3.3.0` | `pytorch-triton` | `3.3.0+git96316ce52.nvinternal` |
| `torch` | `2.8.0a0+5228986c39.nv25.06` | `torch` | `2.8.0a0+5228986c39.nv25.6` |

版本选择发生在导入阶段。该 worker 使用 Triton 3.3 JIT 的 `TRITON_DEBUG` 环境条件，3.5.1 继续使用 `knobs.runtime.debug`。开启调试、存在 pre-run hook、版本不匹配或张量未按 16 字节对齐时按原路径调用 JIT。两种环境的启动器都从当前 CUDA stream 发射，每次传入当前张量与参数。缓存上限为 16，仅保存编译启动器。 [Triton 3.3 JIT](https://github.com/triton-lang/triton/blob/v3.3.0/python/triton/runtime/jit.py#L484-L492)

## 验证

- 5090 的冻结 ABI 回执中，卷积和小 LayerNorm 的默认 stream、额外 stream、实时参数及逐位 R1 输出均通过。未对齐参数和 pre-run hook 两条路径均执行普通 JIT。该回执用于确认兼容资格。 [5090 ABI 回执](../r3-worker-compat-r3-results.json)
- 本地验证读取该回执，检查精确版本启用、保留 3.5.1、两类错误版本、缺少正确安装包名和 worker 调试回退。公开 CPU 用例 9/9，附加仿射和调用状态 3/3，SM120 离线编译 3/3。
- AST 比对确认 R3 和 R7 的三个 kernel、`_compiled_runner`、设备端调用、FP32 回退和 `run_pipeline` 一致。R7 的 5090 端到端加速待同卡配对。

```sh
python runs/p04-dual-track-20261210/independent-r7/verify.py \
  runs/p04-qwen4-dual-pt-edcffv4y/inputs --compile-blackwell
```

验证器默认读取上一级目录的 5090 ABI 回执，也可用 `--worker-proof` 传入同一回执。R7 源码 SHA-256 为 `8b897190351777dc6967d690b21f8b7ef88e978b9411be708f1bb14c16b0b772`，回执 SHA-256 为 `9466affb8e68e318142da10048a3ffea9568eefad0ced2fa3ec888d4981517fc`。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `8b897190351777dc6967d690b21f8b7ef88e978b9411be708f1bb14c16b0b772`。

本次发布记录 CPU、离线编译和目标 Worker 的 ABI 兼容性。R7 的 RTX 5090 端到端数据待同卡复测。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再将同一目录传入 `python verify.py`。可选 `--compile-blackwell` 检查 Triton 的 `sm_120` 编译。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)
