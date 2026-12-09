# v2.21 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 2 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 94.252、95.755、97.492、96.450，均分 95.987。累计耗时 883.73 秒，包含另一个无参考变体的双卡作业总耗时 1092.61 秒。

Agent 公开阶段 796.92 秒，模型现场调用 13 次，模型阶段合计 259.08 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 13 | 259.08 |
| inventory | 1 | 0.36 |
| probe | 25 | 76.76 |
| public | 24 | 82.04 |
| development | 24 | 152.53 |
| focus-screen | 9 | 123.21 |

比较了 9 对同算术的搬运候选，其中 14/18 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 16/16，结果为 `validated`。

按困难集性能权重计算，平均失分为矩阵 0.716、卷积 2.039、归一化 0.961。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 2.357–11.514× | 6/6 |
| matrix-narrow | candidate | 2.356–11.214× | 6/6 |
| matrix-narrow | independent_1 | 1.221–5.652× | 2/6 |
| matrix-narrow | independent_2 | 1.249–6.470× | 2/6 |
| conv-64-narrow | locked_v26 | 1.104–1.385× | 0/6 |
| conv-64-narrow | candidate | 1.044–1.326× | 0/6 |
| conv-64-narrow | independent_1 | 0.628–1.662× | 0/6 |
| conv-64-narrow | independent_2 | 1.594–1.738× | 0/6 |
| conv-1x1-narrow | locked_v26 | 1.497–1.905× | 0/6 |
| conv-1x1-narrow | candidate | 1.422–1.850× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.576–2.091× | 1/6 |
| conv-1x1-narrow | independent_2 | 1.676–2.131× | 2/6 |
| layernorm-small | locked_v26 | 1.228–1.469× | 0/6 |
| layernorm-small | candidate | 1.588–2.184× | 1/6 |
| layernorm-small | independent_1 | 1.562–2.667× | 1/6 |
| layernorm-small | independent_2 | 1.691–2.638× | 1/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。

首个直接卷积在 Triton 3.3 上将局部标量用于 `tl.static_range` 上下界，编译失败。修订候选的可选预筛触发了 90 秒 Task 超时，Agent 退出该候选并继续运行。最终选中已有的归一化直传候选，完成公开、压力、独立对照和无参考变体。两次直接卷积均缺少通过验收的运行数据，因此该版不能单独量化 stride 提示的正确性收益。
