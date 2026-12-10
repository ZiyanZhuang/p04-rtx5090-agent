# v2.36 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 2 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 98.131、96.297、97.292、94.133，均分 96.463。累计耗时 834.11 秒，包含另一个无参考变体的双卡作业总耗时 1095.04 秒。

Agent 公开阶段 708.32 秒，模型现场调用 13 次，模型阶段合计 281.86 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 13 | 281.86 |
| inventory | 1 | 0.36 |
| probe | 22 | 74.48 |
| public | 21 | 75.41 |
| development | 21 | 136.44 |
| focus-screen | 8 | 26.91 |

候选池内 8/15 条路线符合公开逐轮门槛。原内部路线 `focused-norm-row-repair-small-pageable` 通过 3 个形状，实际选择 `focused-norm-row-repair-small-pageable` 通过 3 个形状。该采样属于内部选型。

本地可选优化软预算设为 1000 秒，已启动 12 个可选步骤，终选在 708.21 秒完成。

比较了 8 对同算术的搬运候选，其中 11/16 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 13/13，结果为 `validated`。

按困难集性能权重计算，平均失分为矩阵 0.971、卷积 1.015、归一化 1.274。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 0.227–12.653× | 5/6 |
| matrix-narrow | candidate | 2.398–12.015× | 6/6 |
| matrix-narrow | independent_1 | 1.176–6.896× | 2/6 |
| matrix-narrow | independent_2 | 1.374–6.811× | 2/6 |
| conv-64-narrow | locked_v26 | 0.879–1.553× | 0/6 |
| conv-64-narrow | candidate | 0.795–1.359× | 0/6 |
| conv-64-narrow | independent_1 | 1.509–2.211× | 1/6 |
| conv-64-narrow | independent_2 | 1.606–1.822× | 0/6 |
| conv-1x1-narrow | locked_v26 | 1.518–2.288× | 1/6 |
| conv-1x1-narrow | candidate | 1.438–1.519× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.448–2.612× | 1/6 |
| conv-1x1-narrow | independent_2 | 1.582–2.610× | 1/6 |
| layernorm-small | locked_v26 | 1.132–1.319× | 0/6 |
| layernorm-small | candidate | 1.411–1.770× | 0/6 |
| layernorm-small | independent_1 | 1.593–2.426× | 1/6 |
| layernorm-small | independent_2 | 1.647–2.340× | 2/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。

Direct 3×3 首稿把 `tl.constexpr` 写入 `tl.arange` 的参数表达式，Python 解析失败。下一份生成通过 Python 解析，但仍在 `tl.dot` 遇到编译错误。这一轮未触发针对两个显式 FP32 dot 操作数的提示。焦点回执 SHA-256 `d8b4b45f860deb4cda870a7a340591c2341e9d938a1b2b4c5305e932b9b79abe`。
