# v2.42 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 2 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 96.700、98.125、98.007、97.951，均分 97.696。累计耗时 850.02 秒，包含另一个无参考变体的双卡作业总耗时 1117.55 秒。

Agent 公开阶段 708.12 秒，模型现场调用 13 次，模型阶段合计 261.94 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 13 | 261.94 |
| inventory | 1 | 0.36 |
| probe | 24 | 75.42 |
| public | 23 | 83.30 |
| development | 23 | 148.50 |
| focus-screen | 9 | 37.71 |

候选池内 7/13 条路线符合公开逐轮门槛。原内部路线 `overlapped-transport` 通过 3 个形状，实际选择 `overlapped-transport` 通过 3 个形状。该采样属于内部选型。

本地可选优化软预算设为 1000 秒，已启动 12 个可选步骤，终选在 708.04 秒完成。

比较了 9 对同算术的搬运候选，其中 14/18 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 0/0，结果为 `partial`。第二份探针的完整模块触发 Python 语法错误。平台为 FAILED，所有表中压力分来自已完成的公开臂。

按困难集性能权重计算，平均失分为矩阵 0.176、卷积 0.328、归一化 1.522。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 0.232–4.350× | 5/6 |
| matrix-narrow | candidate | 2.511–4.239× | 6/6 |
| matrix-narrow | independent_1 | 1.331–2.541× | 1/6 |
| matrix-narrow | independent_2 | 1.307–2.467× | 1/6 |
| conv-64-narrow | locked_v26 | 1.150–113.541× | 1/6 |
| conv-64-narrow | candidate | 0.910–92.531× | 1/6 |
| conv-64-narrow | independent_1 | 1.610–129.947× | 1/6 |
| conv-64-narrow | independent_2 | 1.675–140.301× | 2/6 |
| conv-1x1-narrow | locked_v26 | 1.565–1.964× | 0/6 |
| conv-1x1-narrow | candidate | 1.180–1.462× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.542–2.366× | 1/6 |
| conv-1x1-narrow | independent_2 | 1.613–2.493× | 1/6 |
| layernorm-small | locked_v26 | 1.161–1.385× | 0/6 |
| layernorm-small | candidate | 0.017–1.331× | 0/6 |
| layernorm-small | independent_1 | 1.749–2.234× | 1/6 |
| layernorm-small | independent_2 | 1.770–2.366× | 1/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。
