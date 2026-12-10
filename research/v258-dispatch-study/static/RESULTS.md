# v2.58 与 v2.55 窄卷积终选的静态分派

两份真实终选都以 **Torch `conv2d` 加单独的 ReLU** 执行两种窄卷积。v2.55 从 `_compute_device` 调用 `_compute_conv`，随后以 `torch.nn.functional.relu` 激活；v2.58 通过 `_conv_relu` 调用同一个 Torch 卷积 API，再用 `relu_()`。两份卷积参数都观察到 `padding=1`。CPU 观察仅解析已校验的 `submission.py`、`dense.py` AST，实际候选未被导入或执行。 [分派与绑定数据](V258-STATIC-aggregate.json)

| 用例 | 两版相同的主机入口判定 | 观测到的实际 DMA 驻留 | GPU kernel 数 |
| --- | --- | --- | ---: |
| 64×64，Cin=32、Cout=8 | 256 KiB，未满足小于 192 KiB，进入 `_pinned_pipeline` | H2D 源和 D2H 目标均锁页 | 6 |
| 128×32，Cin=16、Cout=8 | 128 KiB，满足小于 192 KiB，走 `.to(..., non_blocking=True)`、设备计算与 `.cpu()` | H2D 源和 D2H 目标均为普通 CPU 内存 | 3 |

入口判定来自两棵 `bounded-1` 的同一 guard 指纹。它先验输入类型、工作负载家族及候选的 `staged` 设置；这里两组 CPU BF16 输入的字节数决定分支。64×64 进入的 helper 含 scratch、CPU 拷贝和 `view` 形状适配，是否首次分配取决于动态 `_scratch` 状态。复验的复制事件名称摘要与 CUPTI 的 pinned/pageable 名称逐项匹配，证明了实际路径采用的内存类型。

两个形状进入设备计算后均按 `family == 'conv'` 选择同一卷积分支。AST 没有显示形状专用核、显式 Triton launch、直接 cuDNN 调用、`permute` 或 `channels_last` 转换。`view` 属于搬运包装层；Torch 在 `conv2d` 内部采用了哪条库后端或哪些内部布局转换，需要独立调用栈或库活动作证。两版在同形状的全部窗口里 kernel 名摘要、网格、block、顺序完全一致，可以确认多次 launch 及相同活动指纹。

这说明 v2.58 的窄卷积提示目标没有落到本次实际选中的两条路径。该结果只覆盖已归档的两个终选和两个指定输入。`opt-2` 的原始完整候选树未纳入。 [同卡物理与端到端复验](../RESULTS.md)
