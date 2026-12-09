# v2.20 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 1 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 95.870、97.064、95.009、96.230，均分 96.043。累计耗时 850.89 秒，包含另一个无参考变体的双卡作业总耗时 1104.36 秒。

Agent 公开阶段 767.91 秒，模型现场调用 13 次，模型阶段合计 277.67 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 13 | 277.67 |
| inventory | 1 | 0.36 |
| probe | 24 | 91.02 |
| public | 23 | 90.32 |
| development | 23 | 168.09 |
| focus-screen | 9 | 37.33 |

比较了 9 对同算术的搬运候选，其中 14/18 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 23/23，结果为 `validated`。

按困难集性能权重计算，平均失分为矩阵 0.020、卷积 2.312、归一化 1.338。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 0.241–8.184× | 4/6 |
| matrix-narrow | candidate | 2.485–7.927× | 6/6 |
| matrix-narrow | independent_1 | 0.335–4.417× | 1/6 |
| matrix-narrow | independent_2 | 1.336–4.122× | 1/6 |
| conv-64-narrow | locked_v26 | 1.067–1.393× | 0/6 |
| conv-64-narrow | candidate | 1.074–1.371× | 0/6 |
| conv-64-narrow | independent_1 | 1.355–1.753× | 0/6 |
| conv-64-narrow | independent_2 | 1.559–1.807× | 0/6 |
| conv-1x1-narrow | locked_v26 | 1.533–1.918× | 0/6 |
| conv-1x1-narrow | candidate | 1.505–1.627× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.613–1.837× | 0/6 |
| conv-1x1-narrow | independent_2 | 0.016–2.129× | 1/6 |
| layernorm-small | locked_v26 | 1.311–1.473× | 0/6 |
| layernorm-small | candidate | 1.293–1.451× | 0/6 |
| layernorm-small | independent_1 | 1.555–1.789× | 0/6 |
| layernorm-small | independent_2 | 1.641–1.800× | 0/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。
