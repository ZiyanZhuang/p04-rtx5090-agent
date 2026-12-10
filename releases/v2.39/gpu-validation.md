# v2.39 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 2 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 95.311、96.460、96.080、93.309，均分 95.290。累计耗时 806.53 秒，包含另一个无参考变体的双卡作业总耗时 1025.20 秒。

Agent 公开阶段 696.27 秒，模型现场调用 13 次，模型阶段合计 260.63 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 13 | 260.63 |
| inventory | 1 | 0.36 |
| probe | 23 | 78.08 |
| public | 22 | 77.05 |
| development | 22 | 142.57 |
| focus-screen | 9 | 38.65 |

候选池内 7/18 条路线符合公开逐轮门槛。原内部路线 `focused-conv-pointwise-pageable` 通过 3 个形状，实际选择 `focused-conv-pointwise-pageable` 通过 3 个形状。该采样属于内部选型。

本地可选优化软预算设为 1000 秒，已启动 12 个可选步骤，终选在 696.10 秒完成。

第二次通用优化候选的验证预算为 120 秒，本次用时 15.740 秒，按原规则参加选型。此前完整验证的备选为 `attempt-1`。

比较了 9 对同算术的搬运候选，其中 12/18 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 17/17，结果为 `validated`。

按困难集性能权重计算，平均失分为矩阵 1.042、卷积 2.022、归一化 1.377。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 2.360–3.554× | 6/6 |
| matrix-narrow | candidate | 2.339–3.205× | 6/6 |
| matrix-narrow | independent_1 | 1.184–1.893× | 0/6 |
| matrix-narrow | independent_2 | 0.294–1.526× | 0/6 |
| conv-64-narrow | locked_v26 | 1.318–1.461× | 0/6 |
| conv-64-narrow | candidate | 1.256–1.515× | 0/6 |
| conv-64-narrow | independent_1 | 1.621–1.691× | 0/6 |
| conv-64-narrow | independent_2 | 1.649–1.792× | 0/6 |
| conv-1x1-narrow | locked_v26 | 1.527–1.960× | 0/6 |
| conv-1x1-narrow | candidate | 1.200–1.712× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.622–1.999× | 0/6 |
| conv-1x1-narrow | independent_2 | 1.462–2.182× | 1/6 |
| layernorm-small | locked_v26 | 1.297–1.387× | 0/6 |
| layernorm-small | candidate | 0.422–1.778× | 0/6 |
| layernorm-small | independent_1 | 1.605–1.981× | 0/6 |
| layernorm-small | independent_2 | 1.690–2.209× | 1/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。
