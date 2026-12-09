# v2.25 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 0 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 97.287、97.541、97.900、97.029，均分 97.439。累计耗时 840.29 秒，包含另一个无参考变体的双卡作业总耗时 1050.12 秒。

Agent 公开阶段 747.19 秒，模型现场调用 14 次，模型阶段合计 289.20 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 14 | 289.20 |
| inventory | 1 | 0.36 |
| probe | 26 | 83.89 |
| public | 24 | 84.89 |
| development | 24 | 147.61 |
| focus-screen | 9 | 36.29 |

比较了 9 对同算术的搬运候选，其中 14/18 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 21/21，结果为 `validated`。

无参考变体由两次 Qwen 请求完成，用时 168.42 秒。初写的探针成功执行。公开算子另有失败，1×1 初稿在 `tl.load` 处使用 `other_val` 并编译失败，修订稿在写回时引用未定义的 `pix_h`。两份 1×1 候选均保留在失败证据中。

按困难集性能权重计算，平均失分为矩阵 0.084、卷积 1.125、归一化 1.056。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 0.284–3.920× | 5/6 |
| matrix-narrow | candidate | 2.293–3.985× | 6/6 |
| matrix-narrow | independent_1 | 1.243–1.887× | 0/6 |
| matrix-narrow | independent_2 | 1.258–1.936× | 0/6 |
| conv-64-narrow | locked_v26 | 1.082–1.408× | 0/6 |
| conv-64-narrow | candidate | 0.897–1.436× | 0/6 |
| conv-64-narrow | independent_1 | 1.473–1.624× | 0/6 |
| conv-64-narrow | independent_2 | 1.609–1.695× | 0/6 |
| conv-1x1-narrow | locked_v26 | 1.463–1.991× | 0/6 |
| conv-1x1-narrow | candidate | 1.333–1.971× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.538–2.093× | 1/6 |
| conv-1x1-narrow | independent_2 | 1.631–2.143× | 2/6 |
| layernorm-small | locked_v26 | 1.286–77.057× | 1/6 |
| layernorm-small | candidate | 1.325–72.481× | 1/6 |
| layernorm-small | independent_1 | 1.628–96.664× | 1/6 |
| layernorm-small | independent_2 | 1.654–93.932× | 1/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。
