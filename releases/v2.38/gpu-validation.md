# v2.38 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 2 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 98.191、97.766、98.951、97.711，均分 98.155。累计耗时 915.68 秒，包含另一个无参考变体的双卡作业总耗时 1145.45 秒。

Agent 公开阶段 820.26 秒，模型现场调用 13 次，模型阶段合计 287.01 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 13 | 287.01 |
| inventory | 1 | 0.36 |
| probe | 27 | 91.00 |
| public | 26 | 95.80 |
| development | 26 | 201.47 |
| focus-screen | 9 | 33.62 |

候选池内 6/14 条路线符合公开逐轮门槛。原内部路线 `overlapped-transport` 通过 3 个形状，实际选择 `overlapped-transport` 通过 3 个形状。该采样属于内部选型。

本地可选优化软预算设为 1000 秒，已启动 12 个可选步骤，终选在 820.18 秒完成。

比较了 9 对同算术的搬运候选，其中 16/18 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 13/13，结果为 `validated`。

按困难集性能权重计算，平均失分为矩阵 0.140、卷积 0.810、归一化 0.587。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 0.206–9.057× | 5/6 |
| matrix-narrow | candidate | 2.210–8.823× | 6/6 |
| matrix-narrow | independent_1 | 1.296–5.210× | 2/6 |
| matrix-narrow | independent_2 | 1.337–5.044× | 2/6 |
| conv-64-narrow | locked_v26 | 0.910–1.582× | 0/6 |
| conv-64-narrow | candidate | 0.708–1.464× | 0/6 |
| conv-64-narrow | independent_1 | 1.506–1.742× | 0/6 |
| conv-64-narrow | independent_2 | 1.639–1.928× | 0/6 |
| conv-1x1-narrow | locked_v26 | 1.456–1.778× | 0/6 |
| conv-1x1-narrow | candidate | 1.432–1.565× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.560–2.168× | 1/6 |
| conv-1x1-narrow | independent_2 | 1.610–2.119× | 1/6 |
| layernorm-small | locked_v26 | 1.052–1.687× | 0/6 |
| layernorm-small | candidate | 1.057–1.785× | 0/6 |
| layernorm-small | independent_1 | 1.544–2.636× | 2/6 |
| layernorm-small | independent_2 | 1.783–2.736× | 2/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。

现场 1×1 首稿的 Triton launcher 缺了输出的两个空间 stride 位置参数。修订通过数值和资源验收，其 pageable 开发最慢轮为 1.203×。首稿未满足资格，因此未触发针对已合格慢 1×1 的分块归约反馈。本次选中叠加搬运路线。焦点回执 SHA-256 `a462b221dc7b19a990ae993233909d800c85c9a853bc1421c766a318793cc26b`。
