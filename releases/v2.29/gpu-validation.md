# v2.29 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 0 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 95.820、95.300、95.798、95.542，均分 95.615。累计耗时 926.35 秒，包含另一个无参考变体的双卡作业总耗时 1156.39 秒。

Agent 公开阶段 763.90 秒，模型现场调用 14 次，模型阶段合计 302.75 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 14 | 302.75 |
| inventory | 1 | 0.36 |
| probe | 26 | 84.02 |
| public | 24 | 86.99 |
| development | 24 | 156.53 |
| focus-screen | 9 | 31.98 |

比较了 9 对同算术的搬运候选，其中 15/18 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 13/13，结果为 `validated`。

按困难集性能权重计算，平均失分为矩阵 0.500、卷积 2.320、归一化 0.957。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 2.405–11.546× | 6/6 |
| matrix-narrow | candidate | 0.229–11.096× | 5/6 |
| matrix-narrow | independent_1 | 0.725–6.625× | 1/6 |
| matrix-narrow | independent_2 | 1.353–6.228× | 1/6 |
| conv-64-narrow | locked_v26 | 1.035–1.459× | 0/6 |
| conv-64-narrow | candidate | 0.894–1.359× | 0/6 |
| conv-64-narrow | independent_1 | 1.604–1.733× | 0/6 |
| conv-64-narrow | independent_2 | 1.544–1.871× | 0/6 |
| conv-1x1-narrow | locked_v26 | 1.582–1.805× | 0/6 |
| conv-1x1-narrow | candidate | 1.401–1.499× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.519–2.057× | 1/6 |
| conv-1x1-narrow | independent_2 | 1.782–2.240× | 1/6 |
| layernorm-small | locked_v26 | 1.000–1.408× | 0/6 |
| layernorm-small | candidate | 1.636–1.852× | 0/6 |
| layernorm-small | independent_1 | 1.779–2.192× | 2/6 |
| layernorm-small | independent_2 | 1.805–2.153× | 2/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。

1×1 初稿与修订的两种搬运方式都通过数值与资源验证。较快路线的开发最慢轮从 **1.331×** 到 **1.365×**。3×3 直接候选初稿在 `tl.dot` 编译失败，调用将两个操作数转为 FP32，修订版的最慢开发轮为 **1.216×**。`focused-norm-row-repair-small-pageable` 最终胜出，独立小 LayerNorm 六轮为 1.636–1.852×，64×64 窄卷积六轮均低于 2×。

双卡 `pt-33xgzrf9`，终态收集 SHA-256 `fb8884d9f3cfc11ea2170dbc74e996c8debf8ded851a9ff6e37796e2b63996b7`。候选摘要观察 `pt-2hf5sr68`，SHA-256 `1d1328945f5c9227e25cf71e97ab73c8fda42963112632eec5456afb8f0554b2`。
