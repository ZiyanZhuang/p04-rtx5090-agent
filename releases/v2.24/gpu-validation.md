# v2.24 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 3 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 97.581、96.963、97.751、97.295，均分 97.398。累计耗时 785.75 秒，包含另一个无参考变体的双卡作业总耗时 1014.96 秒。

Agent 公开阶段 700.00 秒，模型现场调用 13 次，模型阶段合计 259.19 秒。

两份直接 3×3 候选通过开发正确性和计时，未重复 v2.22 的共享内存超限。两份最慢开发形状约 1.33× 和 1.34×。同轮 tensor-core 候选的最慢形状为 1.37×。公开 3/3 严格通过后，独立 64×64 窄 3×3 和小 LayerNorm 仍没有达到六轮都超过 2×。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 13 | 259.19 |
| inventory | 1 | 0.36 |
| probe | 24 | 86.16 |
| public | 23 | 81.31 |
| development | 21 | 135.73 |
| focus-screen | 9 | 34.36 |

比较了 9 对同算术的搬运候选，其中 12/18 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 31/31，结果为 `validated`。

按困难集性能权重计算，平均失分为矩阵 0.005、卷积 1.703、归一化 0.631。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 2.386–11.485× | 6/6 |
| matrix-narrow | candidate | 2.343–11.673× | 6/6 |
| matrix-narrow | independent_1 | 1.266–5.931× | 1/6 |
| matrix-narrow | independent_2 | 1.226–5.937× | 1/6 |
| conv-64-narrow | locked_v26 | 1.030–1.421× | 0/6 |
| conv-64-narrow | candidate | 1.001–1.457× | 0/6 |
| conv-64-narrow | independent_1 | 1.470–1.706× | 0/6 |
| conv-64-narrow | independent_2 | 1.247–1.793× | 0/6 |
| conv-1x1-narrow | locked_v26 | 1.509–1.874× | 0/6 |
| conv-1x1-narrow | candidate | 1.495–1.616× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.621–2.104× | 1/6 |
| conv-1x1-narrow | independent_2 | 1.602–1.805× | 0/6 |
| layernorm-small | locked_v26 | 0.016–1.437× | 0/6 |
| layernorm-small | candidate | 1.320–1.437× | 0/6 |
| layernorm-small | independent_1 | 1.518–1.787× | 0/6 |
| layernorm-small | independent_2 | 1.622–1.872× | 0/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。
