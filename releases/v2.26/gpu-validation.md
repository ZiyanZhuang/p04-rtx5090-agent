# v2.26 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 3 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 94.260、92.287、95.696、95.064，均分 94.327。累计耗时 819.06 秒，包含另一个无参考变体的双卡作业总耗时 1025.64 秒。

Agent 公开阶段 703.01 秒，模型现场调用 13 次，模型阶段合计 289.00 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 13 | 289.00 |
| inventory | 1 | 0.36 |
| probe | 22 | 72.44 |
| public | 21 | 73.01 |
| development | 21 | 131.44 |
| focus-screen | 9 | 33.71 |

比较了 9 对同算术的搬运候选，其中 12/18 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 18/18，结果为 `validated`。

本轮探针首次运行就通过。新增的 fixture 修复分支本轮未触发，该分支的同候选重测证据来自 CPU 受控夹具。公开按每形状三轮速度比计算严格 3/3；困难集回到四轮均分 94.327，主要失分来自卷积。同卡同输入的补测中，v2.26 的卷积平均失分比 v2.25 多 2.319 分。[BG/BH 同卡回放](../../research/v225-v226-matched-holdout.md)

按困难集性能权重计算，平均失分为矩阵 0.519、卷积 4.258、归一化 0.625。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 0.251–3.544× | 5/6 |
| matrix-narrow | candidate | 2.380–3.029× | 6/6 |
| matrix-narrow | independent_1 | 1.283–1.890× | 0/6 |
| matrix-narrow | independent_2 | 1.289–1.900× | 0/6 |
| conv-64-narrow | locked_v26 | 1.326–1.469× | 0/6 |
| conv-64-narrow | candidate | 1.349–1.501× | 0/6 |
| conv-64-narrow | independent_1 | 1.494–1.912× | 0/6 |
| conv-64-narrow | independent_2 | 1.660–1.996× | 0/6 |
| conv-1x1-narrow | locked_v26 | 1.522–1.992× | 0/6 |
| conv-1x1-narrow | candidate | 0.951–1.128× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.544–2.202× | 1/6 |
| conv-1x1-narrow | independent_2 | 1.618–2.406× | 1/6 |
| layernorm-small | locked_v26 | 1.260–1.433× | 0/6 |
| layernorm-small | candidate | 1.312–1.414× | 0/6 |
| layernorm-small | independent_1 | 1.661–1.957× | 0/6 |
| layernorm-small | independent_2 | 1.696–2.030× | 2/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。
