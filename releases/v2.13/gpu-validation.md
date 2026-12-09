# v2.13 双 RTX 5090 验证

公开正确性 9/9, 9/9, 9/9，三个公开回归中 2 次满足每个性能形状的每轮均超过 2×。独立困难集四轮正确性 24/24、24/24、24/24、24/24。

计入公开 Agent 和压力测试累计耗时的逐轮代理分为 97.471、97.531、95.964、97.489，均分 97.114。累计耗时 971.03 秒，包含另一个无参考变体的双卡作业总耗时 1192.15 秒。

Agent 公开阶段 860.92 秒，模型现场调用 13 次，模型阶段合计 254.81 秒。

| 阶段 | 调用数 | 秒 |
| --- | ---: | ---: |
| model | 13 | 254.81 |
| inventory | 1 | 0.37 |
| probe | 27 | 104.40 |
| public | 26 | 99.12 |
| development | 26 | 193.31 |
| focus-screen | 9 | 105.93 |

比较了 9 对同算术的搬运候选，其中 16/18 路进入完整验证。

无参考变体外测 8/8，公开兼容 9/9，自测 12/12，结果为 `validated`。

按困难集性能权重计算，平均失分为矩阵 0.172、卷积 2.088、归一化 0.299。

| 形状 | 路线 | 观察到的六轮范围 | 超过 2× 的轮数 |
| --- | --- | ---: | ---: |
| matrix-narrow | locked_v26 | 0.291–4.614× | 5/6 |
| matrix-narrow | candidate | 2.547–4.517× | 6/6 |
| matrix-narrow | independent_1 | 1.359–2.589× | 1/6 |
| matrix-narrow | independent_2 | 1.394–2.500× | 1/6 |
| conv-64-narrow | locked_v26 | 0.015–1.553× | 0/6 |
| conv-64-narrow | candidate | 0.726–1.384× | 0/6 |
| conv-64-narrow | independent_1 | 1.488–1.929× | 0/6 |
| conv-64-narrow | independent_2 | 1.576–1.811× | 0/6 |
| conv-1x1-narrow | locked_v26 | 1.415–2.108× | 1/6 |
| conv-1x1-narrow | candidate | 1.201–1.367× | 0/6 |
| conv-1x1-narrow | independent_1 | 1.462–2.013× | 1/6 |
| conv-1x1-narrow | independent_2 | 1.479–1.625× | 0/6 |
| layernorm-small | locked_v26 | 1.222–1.670× | 0/6 |
| layernorm-small | candidate | 0.018–1.763× | 0/6 |
| layernorm-small | independent_1 | 1.663–2.272× | 2/6 |
| layernorm-small | independent_2 | 1.725–2.789× | 2/6 |

`candidate` 为 Qwen 本次生成输出。`locked_v26` 为冻结基线。独立对照均在外部 Task 评测中加载。

本地代理分使用本研究的独立面板。正式分数以课程评测为准。

### 窄 1×1 生成与选型

| 生成轮 | 搬运方式 | 开发样本最慢轮 |
| --- | --- | ---: |
| focused-conv-pointwise | pageable | 1.313× |
| focused-conv-pointwise | small-pinned-input | 1.190× |
| focused-conv-pointwise-repair | small-pinned-input | 1.138× |
| focused-conv-pointwise-repair | pageable | 1.312× |

窄 1×1 两次现场生成均未超过当前回退路径的开发验收指标，最终保留已有路径。

R4 (`independent_2`) 与 R1 (`independent_1`) 的窄 3×3 卷积同轮对照中，更窄空间 tile 在 2/6 轮更快。
