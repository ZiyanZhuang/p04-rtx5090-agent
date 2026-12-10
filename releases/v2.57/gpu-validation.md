# v2.57 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 2 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 98.510、99.442、99.723、98.120，均分 98.948。累计耗时 825.07 秒，包含另一个无参考变体的双卡作业总耗时 1057.50 秒。

Agent 公开阶段 714.77 秒，模型现场调用 13 次，模型阶段合计 264.51 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 13 | 264.51 |
| inventory | 1 | 0.36 |
| probe | 24 | 89.85 |
| public | 23 | 89.49 |
| development | 19 | 131.14 |
| focus-screen | 10 | 36.30 |

候选池内 11/17 条路线符合公开逐轮门槛。原内部路线 `overlapped-transport` 通过 3 个形状，实际选择 `overlapped-transport` 通过 3 个形状。该采样属于内部选型。

本地可选优化软预算设为 1000 秒，已启动 13 个可选步骤，终选在 714.50 秒完成。

第二次通用优化候选的验证预算为 120 秒，本次用时 16.108 秒，按原规则参加选型。此前完整验证的备选为 `attempt-1`。

比较了 9 对同算术的搬运候选，其中 8/18 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 14/14，结果为 `validated`。

按困难集性能权重计算，平均失分为矩阵 0.597、卷积 0.069、归一化 0.112。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 0.420–8.154× | 5/6 |
| matrix-narrow | candidate | 0.452–7.946× | 4/6 |
| matrix-narrow | independent_1 | 1.125–4.268× | 1/6 |
| matrix-narrow | independent_2 | 1.081–4.590× | 1/6 |
| conv-64-narrow | locked_v26 | 1.006–1.469× | 0/6 |
| conv-64-narrow | candidate | 0.896–1.355× | 0/6 |
| conv-64-narrow | independent_1 | 1.471–1.655× | 0/6 |
| conv-64-narrow | independent_2 | 1.634–1.783× | 0/6 |
| conv-1x1-narrow | locked_v26 | 1.503–1.823× | 0/6 |
| conv-1x1-narrow | candidate | 1.330–1.477× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.573–2.088× | 1/6 |
| conv-1x1-narrow | independent_2 | 1.610–2.255× | 1/6 |
| layernorm-small | locked_v26 | 1.285–1.357× | 0/6 |
| layernorm-small | candidate | 1.292–1.391× | 0/6 |
| layernorm-small | independent_1 | 1.640–1.855× | 0/6 |
| layernorm-small | independent_2 | 1.661–1.984× | 0/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。
