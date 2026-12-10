# v2.33 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 3 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 97.683、98.588、97.951、97.587，均分 97.952。累计耗时 787.60 秒，包含另一个无参考变体的双卡作业总耗时 1009.28 秒。

Agent 公开阶段 684.17 秒，模型现场调用 13 次，模型阶段合计 298.94 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 13 | 298.94 |
| inventory | 1 | 0.36 |
| probe | 19 | 66.61 |
| public | 18 | 66.97 |
| development | 18 | 118.84 |
| focus-screen | 8 | 29.60 |

候选池内 8/14 条路线符合公开逐轮门槛。原内部路线 `focused-norm-row-small-pageable` 通过 3 个形状，实际选择 `focused-norm-row-small-pageable` 通过 3 个形状。该采样属于内部选型。

比较了 8 对同算术的搬运候选，其中 10/16 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 15/15，结果为 `validated`。

按困难集性能权重计算，平均失分为矩阵 0.359、卷积 1.124、归一化 0.301。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 0.326–10.494× | 5/6 |
| matrix-narrow | candidate | 2.337–10.378× | 6/6 |
| matrix-narrow | independent_1 | 1.251–5.580× | 2/6 |
| matrix-narrow | independent_2 | 1.259–5.825× | 2/6 |
| conv-64-narrow | locked_v26 | 1.157–1.392× | 0/6 |
| conv-64-narrow | candidate | 1.065–1.270× | 0/6 |
| conv-64-narrow | independent_1 | 1.468–2.016× | 1/6 |
| conv-64-narrow | independent_2 | 1.542–2.273× | 1/6 |
| conv-1x1-narrow | locked_v26 | 1.493–1.869× | 0/6 |
| conv-1x1-narrow | candidate | 1.189–1.421× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.428–1.948× | 0/6 |
| conv-1x1-narrow | independent_2 | 1.600–2.055× | 1/6 |
| layernorm-small | locked_v26 | 1.064–1.385× | 0/6 |
| layernorm-small | candidate | 1.560–1.824× | 0/6 |
| layernorm-small | independent_1 | 1.659–1.762× | 0/6 |
| layernorm-small | independent_2 | 1.698–1.904× | 0/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。

3×3 direct 初写与修订的 pageable 路线均完成开发验证，最慢轮从 0.666× 提至 1.177×。另一个 Tensor Core 初写达到 1.443× 的最慢轮，仍没有通过 2× 门槛。最终选中同次生成的小 LayerNorm pageable 路线。这次同时改变了提示与实际生成源码，通过结果尚不足以单独量化收缩轴提示的贡献。

作业 `pt-w9zoohdo`，终态收集 SHA-256 `283ba4f262f5057f7da46382e867eec62757ae5c92c63e95bf8cf072758b00a8`。候选读取 `pt-f0jx74wr`，SHA-256 `781deeb156062e26814edf524150531481e330066ed7156d5964a2abcbd74cd9`。 [冻结早期算术的轴对照](../../research/v229-dot-operands.md)
