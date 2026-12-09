# v2.30 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 2 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 96.089、97.898、97.850、96.925，均分 97.191。累计耗时 792.09 秒，包含另一个无参考变体的双卡作业总耗时 1022.58 秒。

Agent 公开阶段 696.25 秒，模型现场调用 13 次，模型阶段合计 249.79 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 13 | 249.79 |
| inventory | 1 | 0.36 |
| probe | 24 | 79.23 |
| public | 23 | 82.72 |
| development | 23 | 148.56 |
| focus-screen | 9 | 34.64 |

比较了 9 对同算术的搬运候选，其中 13/18 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 16/16，结果为 `validated`。

按困难集性能权重计算，平均失分为矩阵 0.844、卷积 1.117、归一化 0.583。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 2.345–6.477× | 6/6 |
| matrix-narrow | candidate | 1.977–6.265× | 5/6 |
| matrix-narrow | independent_1 | 1.299–3.711× | 1/6 |
| matrix-narrow | independent_2 | 1.317–3.762× | 1/6 |
| conv-64-narrow | locked_v26 | 0.967–1.444× | 0/6 |
| conv-64-narrow | candidate | 0.804–1.346× | 0/6 |
| conv-64-narrow | independent_1 | 1.542–1.731× | 0/6 |
| conv-64-narrow | independent_2 | 1.665–1.792× | 0/6 |
| conv-1x1-narrow | locked_v26 | 1.500–2.188× | 1/6 |
| conv-1x1-narrow | candidate | 1.397–1.525× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.555–2.363× | 1/6 |
| conv-1x1-narrow | independent_2 | 1.657–2.619× | 1/6 |
| layernorm-small | locked_v26 | 1.108–1.350× | 0/6 |
| layernorm-small | candidate | 1.592–1.979× | 0/6 |
| layernorm-small | independent_1 | 1.628–2.546× | 1/6 |
| layernorm-small | independent_2 | 1.736–2.495× | 2/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。

新开发形状 16×32 窄 3×3 的最慢轮，在两份可运行候选中分别是 **1.182×** 和 **1.480×**。直接初稿的首个慢形状就是新增项。它的修订之后在 16×32 和 64×64 上都出现编译错误。新增测量让 Agent 实际看到小面积失速，最终仍选择已完成验证的现场归一化路线。

双卡 `pt-y381hnrs`，终态收集 SHA-256 `195d70f8c66a20c2aa7124ebdc1346ba02ee73c56c43559aedf195952ed39695`。候选摘要读取 `pt-49bx8cog`，SHA-256 `ce194c295afbebac7d8925b0cce990c76eeed30535a99df091a117b6f6172725`。
