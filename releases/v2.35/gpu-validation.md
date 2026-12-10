# v2.35 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 2 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 97.295、97.449、98.208、98.230，均分 97.795。累计耗时 926.79 秒，包含另一个无参考变体的双卡作业总耗时 1188.96 秒。

Agent 公开阶段 813.80 秒，模型现场调用 13 次，模型阶段合计 353.45 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 13 | 353.45 |
| inventory | 1 | 0.36 |
| probe | 24 | 86.36 |
| public | 23 | 83.30 |
| development | 23 | 151.15 |
| focus-screen | 8 | 30.29 |

候选池内 3/14 条路线符合公开逐轮门槛。原内部路线 `focused-norm-row-small-pageable` 通过 3 个形状，实际选择 `focused-norm-row-small-pageable` 通过 3 个形状。该采样属于内部选型。

本地可选优化软预算设为 1000 秒，已启动 12 个可选步骤，终选在 813.68 秒完成。

比较了 8 对同算术的搬运候选，其中 13/16 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 16/16，结果为 `validated`。

按困难集性能权重计算，平均失分为矩阵 0.281、卷积 1.025、归一化 0.589。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 0.240–10.831× | 5/6 |
| matrix-narrow | candidate | 2.549–11.322× | 6/6 |
| matrix-narrow | independent_1 | 1.268–5.776× | 2/6 |
| matrix-narrow | independent_2 | 1.255–5.600× | 2/6 |
| conv-64-narrow | locked_v26 | 1.292–1.477× | 0/6 |
| conv-64-narrow | candidate | 1.002–1.339× | 0/6 |
| conv-64-narrow | independent_1 | 1.458–1.899× | 0/6 |
| conv-64-narrow | independent_2 | 1.631–1.953× | 0/6 |
| conv-1x1-narrow | locked_v26 | 1.527–1.740× | 0/6 |
| conv-1x1-narrow | candidate | 1.392–1.611× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.652–1.778× | 0/6 |
| conv-1x1-narrow | independent_2 | 1.667–1.986× | 0/6 |
| layernorm-small | locked_v26 | 1.177–1.397× | 0/6 |
| layernorm-small | candidate | 1.583–1.869× | 0/6 |
| layernorm-small | independent_1 | 0.017–1.997× | 0/6 |
| layernorm-small | independent_2 | 1.712–2.069× | 1/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。

两份直接 3×3 候选都未通过编译资格，因此未触发合并归约轴的性能修订。 [现场候选与提示回放](replay-lesson.md)
