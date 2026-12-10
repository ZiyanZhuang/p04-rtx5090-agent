# R40 对照 pageable D2H 接口

单张 RTX 5090 对照 CUDA Runtime 与 Driver 的 pageable CPU 回传接口。两臂保留同一套独立 LayerNorm 算术、缓冲、流和同步，均通过公开 9/9。Driver 接口仅在 9 轮配对中快 3 轮，三个形状均未相对公开参考稳定达到 2×。继续保留 Runtime 基线。

先核验构建器修复，再验证真实队列、三轮端到端计时及各臂 21 个 CUDA 样本。详见[实卡结果](RESULTS.md)、[构建复验](BUILD-RECOVERY.md)、[清洁汇总](R40-aggregate.json)和[包清单](R40-GPU-MANIFEST.json)。

[实卡源码](R40-task-source-r2.zip) · [相对 R39 实卡包的增量](changes.zip) · [校验清单](SHA256SUMS)
