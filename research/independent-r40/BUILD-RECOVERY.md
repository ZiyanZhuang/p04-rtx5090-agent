# R40 构建失败和本机复验

首次 Task 的 R8 与 R16 分别在约 0.69 秒、6.73 秒完成构建。R40 观察库在约 0.07 秒以退出码 1 结束，公开检查和成对计时尚未开始。只读回读核验了原 stderr 的 SHA-256 `c6d685c50d80a887984955025968f42394f0a3ec95e5fad59b34aba2aeed9263`。异常为 `FileNotFoundError`，尝试执行的路径是 `/usr/local/cuda-12.9/targets/x86_64-linux/bin/nvcc`。

构建器先解析 `include` 的符号链接，再取其父目录，导致从工具链内部的目标目录查找 `nvcc`。修复改为先取工具链根目录，再解析根目录本身。WSL 临时夹具将 `include` 链接到 `targets/x86_64-linux/include`，并在工具链根目录提供真实的 CUDA 12.9 `bin` 和 `lib64`。解压原包运行旧构建器，复现相同的目标目录查找错误。新构建器在同一夹具编译成功，核验了队列、观察包装和所需 CUDA 符号。WSL 测试禁用 GPU 可见性。

原 `R40-task-source.zip` 和第一轮回执已保留。第二轮源码包更新 `build.py`、绑定它的 `PREFLIGHT.json` 和归档摘要。R8/R16、Driver D2H 队列、正常区间与回退形状、原生与 CUPTI 证据条件均沿用首轮冻结版本。首轮没有进入公开检查或性能测试。

| 冻结项 | SHA-256 |
| --- | --- |
| 原源码包 | `2151b7d2ba8e2182deb20c4b78c0565a08c7ea334d5bf6bffeec7fda373084a8` |
| 新构建器 | `ddf7511ed95fcdeb033a70feada83e8d2d931d6cb2f244e16208ec96b8f69cc6` |
| 新源码包 | `c8d80866be4cd2065980b11d5906e241dab0fabc2e78f5b889f09505d8eb8125` |
