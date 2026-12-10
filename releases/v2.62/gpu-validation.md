# v2.62 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 1 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 94.687、97.168、98.206、95.098，均分 96.290。累计耗时 850.49 秒，包含另一个无参考变体的双卡作业总耗时 1091.81 秒。

Agent 公开阶段 738.68 秒，模型现场调用 13 次，模型阶段合计 304.33 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 13 | 304.33 |
| inventory | 1 | 0.36 |
| probe | 24 | 77.31 |
| public | 23 | 87.00 |
| development | 19 | 129.35 |
| focus-screen | 10 | 36.93 |

候选池内 8/15 条路线符合公开逐轮门槛。原内部路线 `composed` 通过 3 个形状，实际选择 `composed` 通过 3 个形状。该采样属于内部选型。

本地可选优化软预算设为 1000 秒，已启动 14 个可选步骤，终选在 738.13 秒完成。

比较了 8 对同算术的搬运候选，其中 8/16 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 20/20，结果为 `validated`。

按困难集性能权重计算，平均失分为矩阵 1.423、卷积 0.270、归一化 1.732。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 0.293–3.603× | 5/6 |
| matrix-narrow | candidate | 2.560–3.584× | 6/6 |
| matrix-narrow | independent_1 | 1.201–1.760× | 0/6 |
| matrix-narrow | independent_2 | 1.159–1.780× | 0/6 |
| conv-64-narrow | locked_v26 | 1.012–1.683× | 0/6 |
| conv-64-narrow | candidate | 0.838–1.525× | 0/6 |
| conv-64-narrow | independent_1 | 1.515–2.214× | 1/6 |
| conv-64-narrow | independent_2 | 1.678–2.075× | 1/6 |
| conv-1x1-narrow | locked_v26 | 1.533–1.708× | 0/6 |
| conv-1x1-narrow | candidate | 1.234–1.477× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.613–1.742× | 0/6 |
| conv-1x1-narrow | independent_2 | 1.672–1.792× | 0/6 |
| layernorm-small | locked_v26 | 1.182–1.319× | 0/6 |
| layernorm-small | candidate | 1.131–1.383× | 0/6 |
| layernorm-small | independent_1 | 1.672–2.173× | 2/6 |
| layernorm-small | independent_2 | 1.725–2.174× | 2/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。
