# v2.59 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 3 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 96.970、97.003、97.386、96.483，均分 96.961。累计耗时 881.20 秒，包含另一个无参考变体的双卡作业总耗时 1132.65 秒。

Agent 公开阶段 759.85 秒，模型现场调用 13 次，模型阶段合计 287.13 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 13 | 287.13 |
| inventory | 1 | 0.42 |
| probe | 25 | 80.97 |
| public | 24 | 87.24 |
| development | 24 | 156.82 |
| focus-screen | 11 | 42.18 |

候选池内 10/14 条路线符合公开逐轮门槛。原内部路线 `overlapped-transport` 通过 3 个形状，实际选择 `overlapped-transport` 通过 3 个形状。该采样属于内部选型。

本地可选优化软预算设为 1000 秒，已启动 14 个可选步骤，终选在 759.71 秒完成。

比较了 9 对同算术的搬运候选，其中 13/18 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 33/33，结果为 `validated`。

按困难集性能权重计算，平均失分为矩阵 0.568、卷积 0.538、归一化 1.641。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 0.371–2.661× | 5/6 |
| matrix-narrow | candidate | 2.246–2.637× | 6/6 |
| matrix-narrow | independent_1 | 1.279–1.481× | 0/6 |
| matrix-narrow | independent_2 | 1.343–1.543× | 0/6 |
| conv-64-narrow | locked_v26 | 1.227–1.463× | 0/6 |
| conv-64-narrow | candidate | 1.097–1.304× | 0/6 |
| conv-64-narrow | independent_1 | 1.600–1.967× | 0/6 |
| conv-64-narrow | independent_2 | 1.715–2.323× | 1/6 |
| conv-1x1-narrow | locked_v26 | 1.438–1.641× | 0/6 |
| conv-1x1-narrow | candidate | 1.206–1.508× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.613–1.981× | 0/6 |
| conv-1x1-narrow | independent_2 | 1.590–2.181× | 1/6 |
| layernorm-small | locked_v26 | 1.086–1.640× | 0/6 |
| layernorm-small | candidate | 1.208–1.740× | 0/6 |
| layernorm-small | independent_1 | 1.358–2.319× | 2/6 |
| layernorm-small | independent_2 | 0.015–2.433× | 2/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。
