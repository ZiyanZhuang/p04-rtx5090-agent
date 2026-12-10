# v2.34 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 2 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 95.827、98.276、96.494、98.019，均分 97.154。累计耗时 843.02 秒，包含另一个无参考变体的双卡作业总耗时 1059.50 秒。

Agent 公开阶段 724.58 秒，模型现场调用 14 次，模型阶段合计 345.17 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 14 | 345.17 |
| inventory | 1 | 0.36 |
| probe | 2 | 4.78 |
| public | 22 | 84.26 |
| development | 22 | 141.21 |
| focus-screen | 8 | 39.95 |

候选池内 7/13 条路线符合公开逐轮门槛。原内部路线 `focused-conv-tensorcore-pageable` 通过 3 个形状，实际选择 `focused-conv-tensorcore-pageable` 通过 3 个形状。该采样属于内部选型。

本地可选优化软预算设为 1000 秒，已启动 12 个可选步骤，终选在 724.45 秒完成。这轮没有触发软截止。

比较了 8 对同算术的搬运候选，其中 13/16 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 15/15，结果为 `validated`。

按困难集性能权重计算，平均失分为矩阵 0.000、卷积 2.302、归一化 0.264。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 1.976–9.005× | 5/6 |
| matrix-narrow | candidate | 2.147–8.921× | 6/6 |
| matrix-narrow | independent_1 | 1.260–4.772× | 2/6 |
| matrix-narrow | independent_2 | 1.277–4.955× | 2/6 |
| conv-64-narrow | locked_v26 | 1.243–1.501× | 0/6 |
| conv-64-narrow | candidate | 0.828–1.518× | 0/6 |
| conv-64-narrow | independent_1 | 1.301–1.792× | 0/6 |
| conv-64-narrow | independent_2 | 1.688–1.901× | 0/6 |
| conv-1x1-narrow | locked_v26 | 1.533–1.907× | 0/6 |
| conv-1x1-narrow | candidate | 1.241–1.408× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.324–2.084× | 1/6 |
| conv-1x1-narrow | independent_2 | 1.709–2.238× | 1/6 |
| layernorm-small | locked_v26 | 1.169–1.343× | 0/6 |
| layernorm-small | candidate | 0.912–1.372× | 0/6 |
| layernorm-small | independent_1 | 1.556–2.020× | 1/6 |
| layernorm-small | independent_2 | 1.610–2.063× | 1/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。

公开臂两次自写探针都没通过参考校准，随后用公开检查器与独立面板评估同次现场实现。最后一次参考校准的异常为 `RuntimeError`，明确报告同一次运算混用了 `cuda:0` 和 CPU 张量。回执尚未定位具体运算。公开数值为 9/9；无参考臂的自写探针独立通过 15/15。

作业 `pt-ov1my7ef`，终态收集 SHA-256 `049ed0ad34c96b5b8b830ab66165bcb20dc3defd94901ceaa37e91d749dab8c6`。只读错误回执 `pt-rwr23u8p`，收集 SHA-256 `062e92c1b00e41ed5c1a393b061f87b43b726d787d2f63c2bc9bd89ae3665199`。
