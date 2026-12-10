# v2.64 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 1 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 99.481、96.091、99.625、98.370，均分 98.392。累计耗时 1095.94 秒，包含另一个无参考变体的双卡作业总耗时 1338.33 秒。

Agent 公开阶段 1000.25 秒，模型现场调用 9 次，模型阶段合计 234.44 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 9 | 234.44 |
| inventory | 1 | 0.37 |
| probe | 14 | 43.19 |
| public | 12 | 43.47 |
| development | 12 | 560.12 |
| focus-screen | 4 | 13.94 |

候选池内 5/10 条路线符合公开逐轮门槛。原内部路线 `attempt-1` 通过 3 个形状，实际选择 `attempt-1` 通过 3 个形状。该采样属于内部选型。

本地可选优化软预算设为 1000 秒，已启动 6 个可选步骤，终选在 1000.09 秒完成。从 1000.09 秒的 `focused-conv-direct-repair` 起停止启动可选步骤，当时已完整验证的候选之一为 `attempt-1`。

比较了 4 对同算术的搬运候选，其中 5/8 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 14/14，结果为 `validated`。

按困难集性能权重计算，平均失分为矩阵 0.521、卷积 0.000、归一化 0.716。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 1.581–3.389× | 5/6 |
| matrix-narrow | candidate | 0.223–3.329× | 5/6 |
| matrix-narrow | independent_1 | 1.216–1.686× | 0/6 |
| matrix-narrow | independent_2 | 1.166–1.691× | 0/6 |
| conv-64-narrow | locked_v26 | 0.273–1.498× | 0/6 |
| conv-64-narrow | candidate | 0.826–1.470× | 0/6 |
| conv-64-narrow | independent_1 | 1.600–1.956× | 0/6 |
| conv-64-narrow | independent_2 | 1.600–1.835× | 0/6 |
| conv-1x1-narrow | locked_v26 | 1.535–2.155× | 1/6 |
| conv-1x1-narrow | candidate | 1.358–1.616× | 0/6 |
| conv-1x1-narrow | independent_1 | 0.291–2.111× | 1/6 |
| conv-1x1-narrow | independent_2 | 1.653–2.410× | 1/6 |
| layernorm-small | locked_v26 | 1.270–1.443× | 0/6 |
| layernorm-small | candidate | 1.353–1.473× | 0/6 |
| layernorm-small | independent_1 | 1.647–2.037× | 1/6 |
| layernorm-small | independent_2 | 1.657–2.158× | 1/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。
