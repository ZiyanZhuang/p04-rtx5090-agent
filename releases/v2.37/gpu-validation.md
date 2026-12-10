# v2.37 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 1 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 98.053、97.275、98.458、96.871，均分 97.664。累计耗时 840.60 秒，包含另一个无参考变体的双卡作业总耗时 1117.50 秒。

Agent 公开阶段 730.80 秒，模型现场调用 14 次，模型阶段合计 337.02 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 14 | 337.02 |
| inventory | 1 | 0.36 |
| probe | 2 | 5.08 |
| public | 23 | 90.84 |
| development | 23 | 147.11 |
| focus-screen | 9 | 35.20 |

候选池内 9/16 条路线符合公开逐轮门槛。原内部路线 `overlapped-transport` 通过 3 个形状，实际选择 `overlapped-transport` 通过 3 个形状。该采样属于内部选型。

本地可选优化软预算设为 1000 秒，已启动 12 个可选步骤，终选在 730.73 秒完成。

比较了 9 对同算术的搬运候选，其中 13/18 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 0/0，结果为 `partial`。

按困难集性能权重计算，平均失分为矩阵 0.000、卷积 0.619、归一化 1.437。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 2.540–2.669× | 6/6 |
| matrix-narrow | candidate | 2.531–2.622× | 6/6 |
| matrix-narrow | independent_1 | 1.406–1.545× | 0/6 |
| matrix-narrow | independent_2 | 1.435–1.525× | 0/6 |
| conv-64-narrow | locked_v26 | 0.918–1.542× | 0/6 |
| conv-64-narrow | candidate | 0.840–1.424× | 0/6 |
| conv-64-narrow | independent_1 | 1.546–1.796× | 0/6 |
| conv-64-narrow | independent_2 | 1.690–1.875× | 0/6 |
| conv-1x1-narrow | locked_v26 | 1.464–2.144× | 2/6 |
| conv-1x1-narrow | candidate | 1.300–1.441× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.569–2.605× | 1/6 |
| conv-1x1-narrow | independent_2 | 1.690–2.561× | 1/6 |
| layernorm-small | locked_v26 | 1.218–1.616× | 0/6 |
| layernorm-small | candidate | 1.262–1.502× | 0/6 |
| layernorm-small | independent_1 | 1.584–2.166× | 1/6 |
| layernorm-small | independent_2 | 1.706–2.492× | 3/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。

两份现场 1×1 候选均通过各自开发正确性和资源检查。Pageable 最慢轮分别 1.249× 与 1.217×。两份 direct 3×3 的 pageable 最慢轮是 1.177× 与 1.281×，最终选中叠加搬运路线。公开自写探针参考校准失败，无参考最后一次自写探针被 AST 规则拒绝，错误为 `getattr`。因此整体状态为部分通过。焦点回执 SHA-256 `4a1677dc4e12b3e62cc7ebe468e0c62c0be77524ef5b8c901e42496f19a9a18f`。
