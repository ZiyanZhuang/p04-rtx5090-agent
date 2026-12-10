# v2.67 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 0 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 98.043、97.753、98.128、97.478，均分 97.850。累计耗时 940.88 秒，包含另一个无参考变体的双卡作业总耗时 1173.87 秒。

Agent 公开阶段 814.49 秒，模型现场调用 17 次，模型阶段合计 390.74 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 17 | 390.74 |
| inventory | 1 | 0.41 |
| probe | 1 | 2.32 |
| public | 26 | 103.17 |
| development | 26 | 170.71 |
| focus-screen | 12 | 41.90 |

候选池内 8/14 条路线符合公开逐轮门槛。原内部路线 `focused-norm-row-small-pageable` 通过 3 个形状，实际选择 `focused-norm-row-small-pageable` 通过 3 个形状。该采样属于内部选型。

本地可选优化软预算设为 1000 秒，已启动 16 个可选步骤，终选在 814.15 秒完成。

比较了 10 对同算术的搬运候选，其中 15/20 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 16/16，结果为 `validated`。

按困难集性能权重计算，平均失分为矩阵 0.469、卷积 0.180、归一化 1.097。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 0.222–7.374× | 5/6 |
| matrix-narrow | candidate | 0.468–6.509× | 5/6 |
| matrix-narrow | independent_1 | 1.231–3.666× | 1/6 |
| matrix-narrow | independent_2 | 1.289–4.127× | 1/6 |
| conv-64-narrow | locked_v26 | 1.075–96.434× | 1/6 |
| conv-64-narrow | candidate | 0.014–93.240× | 1/6 |
| conv-64-narrow | independent_1 | 1.329–113.136× | 1/6 |
| conv-64-narrow | independent_2 | 0.805–124.660× | 1/6 |
| conv-1x1-narrow | locked_v26 | 1.466–1.793× | 0/6 |
| conv-1x1-narrow | candidate | 1.360–1.504× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.549–1.994× | 0/6 |
| conv-1x1-narrow | independent_2 | 1.684–1.992× | 0/6 |
| layernorm-small | locked_v26 | 1.025–1.229× | 0/6 |
| layernorm-small | candidate | 1.502–1.712× | 0/6 |
| layernorm-small | independent_1 | 1.583–2.033× | 1/6 |
| layernorm-small | independent_2 | 1.713–2.028× | 1/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。
