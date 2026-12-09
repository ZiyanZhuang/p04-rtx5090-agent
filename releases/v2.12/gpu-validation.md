# v2.12 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 1 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 97.833、97.617、95.828、96.007，均分 96.821。累计耗时 760.47 秒，包含另一个无参考变体的双卡作业总耗时 974.19 秒。

Agent 公开阶段 652.10 秒，模型现场调用 12 次，模型阶段合计 275.22 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 12 | 275.22 |
| inventory | 1 | 0.36 |
| probe | 1 | 2.81 |
| public | 21 | 85.59 |
| development | 21 | 152.94 |
| focus-screen | 7 | 34.16 |

比较了 7 对同算术的搬运候选，其中 11/14 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 12/12，结果为 `validated`。

按困难集性能权重计算，平均失分为矩阵 0.689、卷积 1.434、归一化 0.639。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 0.215–11.268× | 5/6 |
| matrix-narrow | candidate | 2.440–12.051× | 6/6 |
| matrix-narrow | independent_1 | 1.339–6.448× | 1/6 |
| matrix-narrow | independent_2 | 1.350–6.240× | 1/6 |
| conv-64-narrow | locked_v26 | 0.969–1.562× | 0/6 |
| conv-64-narrow | candidate | 0.247–1.344× | 0/6 |
| conv-64-narrow | independent_1 | 1.513–1.828× | 0/6 |
| conv-64-narrow | independent_2 | 1.553–1.786× | 0/6 |
| conv-1x1-narrow | locked_v26 | 0.925–1.615× | 0/6 |
| conv-1x1-narrow | candidate | 1.270–1.469× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.661–2.370× | 1/6 |
| conv-1x1-narrow | independent_2 | 1.611–2.512× | 1/6 |
| layernorm-small | locked_v26 | 1.146–1.435× | 0/6 |
| layernorm-small | candidate | 1.034–1.505× | 0/6 |
| layernorm-small | independent_1 | 1.014–2.266× | 1/6 |
| layernorm-small | independent_2 | 0.744–2.061× | 1/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。

本次 Task 环境的 Triton 版本触发了 `independent_2` 的普通 JIT 回退。该对照验证了兼容路径。
