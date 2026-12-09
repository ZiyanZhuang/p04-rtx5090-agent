# v2.22 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 2 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 97.916、96.314、98.578、96.530，均分 97.334。累计耗时 903.77 秒，包含另一个无参考变体的双卡作业总耗时 1135.70 秒。

Agent 公开阶段 802.87 秒，模型现场调用 13 次，模型阶段合计 276.22 秒。

最终组合的矩阵和归一化取自 `norm-host-reuse`，卷积继续使用首轮 `attempt-1`。新增的直接 3×3 卷积在部分形状要求 132,096 或 264,192 字节共享内存，超过这台卡报出的 101,376 字节上限。修订版在 `tl.dot` 处编译失败。通过验证的 tensor-core 专项在开发集最慢速度比约为 1.25–1.32×，也未替换已选卷积。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 13 | 276.22 |
| inventory | 1 | 0.36 |
| probe | 26 | 103.59 |
| public | 25 | 94.61 |
| development | 23 | 168.92 |
| focus-screen | 9 | 55.90 |

比较了 9 对同算术的搬运候选，其中 14/18 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 28/28，结果为 `validated`。

按困难集性能权重计算，平均失分为矩阵 0.932、卷积 1.103、归一化 0.323。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 2.219–9.201× | 6/6 |
| matrix-narrow | candidate | 0.178–13.075× | 5/6 |
| matrix-narrow | independent_1 | 1.211–7.180× | 1/6 |
| matrix-narrow | independent_2 | 1.176–7.404× | 1/6 |
| conv-64-narrow | locked_v26 | 1.229–1.455× | 0/6 |
| conv-64-narrow | candidate | 1.158–1.330× | 0/6 |
| conv-64-narrow | independent_1 | 1.590–1.837× | 0/6 |
| conv-64-narrow | independent_2 | 1.613–2.062× | 1/6 |
| conv-1x1-narrow | locked_v26 | 1.526–1.877× | 0/6 |
| conv-1x1-narrow | candidate | 1.384–1.487× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.627–1.846× | 0/6 |
| conv-1x1-narrow | independent_2 | 1.658–2.053× | 1/6 |
| layernorm-small | locked_v26 | 1.124–1.333× | 0/6 |
| layernorm-small | candidate | 1.123–1.291× | 0/6 |
| layernorm-small | independent_1 | 1.753–2.405× | 1/6 |
| layernorm-small | independent_2 | 1.778–2.310× | 1/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。
