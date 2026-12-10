# Qwen 现场写算子的故障定位

每个办法先用同一次生成的冻结产物定位问题，再让下一版 Agent 在新运行中读题、现场写实现并验证。独立 Agent 的实现和临时替换只留在评测对照里。 [课程第四题](https://mlsys.github.io/projects/#project-4)

| 现象 | 已确认的原因或边界 | 下一次生成 |
| --- | --- | --- |
| 3×3 卷积编译后数值失配 | v2.18 两份生成按 NHWC 步长读 NCHW。只改一个地址表达式，各从 0/4 恢复到 4/4。 | 指明输入、权重、输出的布局和当前 strides。先用非对称稀疏输入查边缘与归约，再跑全量容差。 [寻址实测](qwen-generated-operator-notes.md) |
| 点积报错后修订仍不通过 | v2.29 只恢复 BF16 仍为 0/4，修轴后通过 4/4。v2.35 封存摘录只定位到 `tl.dot`。v2.36 首稿把 `tl.constexpr` 标在调用参数里，Python 解析先失败。 | 分别反馈语法、逻辑收缩轴、操作数类型和 FP32 累加。已测得的具体错误和发生阶段随本次反馈传递。 [两因素复测](v229-dot-operands.md) · [v2.35 回放](../releases/v2.35/replay-lesson.md) · [v2.36 回执](../releases/v2.36/gpu-validation.md) |
| 发给模型的异常太长 | 模拟的 Triton 异常链在两级截短时都可能丢掉底层原因。v2.44 的离线 SM120 验证可提取收缩轴错误。 | 已识别的根异常用一条短诊断表达，原始回执另存。修订提示只针对已确认的失败条件。 [v2.44 修订](../releases/v2.44/report.md) |
| kernel 更短，完整调用仍然慢 | v2.33 的 TensorCore 初稿 kernel 略慢，同搬运复测却 9/9 领先两份 direct。主要差异在 launch API 前。把同算术的 stride 查询从逐轴改成元组，两个形状的配对 prelaunch 中位约省 1.8–2.0 µs，64×64 完整调用仍有一轮变慢。 | 先分别测主机提交、H2D、kernel、D2H 和同步，再以无插桩三轮判断选型。重复查询的开销只按实际对照归因。 [时间线](v233-conv-same-boundary/launch-timeline.md) · [单因素实测](v233-conv-same-boundary/stride-query-ablation.md) |
| 参考长尾抬高加速倍数 | 旧的 64 线程诊断里小 LayerNorm 参考出现毫秒级长尾。同形状同种子换至 4 线程，同算术 staged 在 9/12 轮过 2×，pageable 为 0/12。 | 保留实际线程数和尾部时延，按同轮有效参考计算加速。 [四线程实测](layernorm-v230-v232-controlled/omp4-validation.md) |
| 外测通过，自写探针没有开始验收 | v2.37 的无参考任务外测 8/8、公开兼容 9/9，最后一次自写探针因 `getattr` 被拒。 | 用任务声明的真实接口名调用候选，通过独立 oracle 查数值和状态。自测与外测分别留回执。 [v2.37 回执](../releases/v2.37/gpu-validation.md) · [v2.46 修订](../releases/v2.46/report.md) |

候选先完成公开、数值、隔离、资源和全部计时检查。选型封存实际题面、模型调用、最终入口和完整组件清单。同卡同输入的冻结产物复测用于归因，完整 Agent 预演用于估分。 [冻结产物配对](v233-v235-matched-holdout.md)
