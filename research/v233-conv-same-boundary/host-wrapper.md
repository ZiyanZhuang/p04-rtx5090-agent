# v2.33 直接卷积与 TensorCore 的主机包装层

CPU 观察者按原预检重新核对历史 v2.33 的组件清单、终态决策和三份现场生成源码，然后只解析每份源码的 `compute_device` AST。计数包含 launch 操作数的求值位置。文件顶层导入单列。源码主体、变量值和文件路径均未进入数据回执。 [分类回执](host-wrapper.json)

| 静态位置 | Direct 初稿 | Direct 修订 | TensorCore 初稿 |
| --- | ---: | ---: | ---: |
| `torch.empty` | 1 | 1 | 1 |
| `.contiguous()` | 3 | 3 | 3 |
| `.to()` | 0 | 0 | 0 |
| `.stride()` | 12 | 12 | 0 |
| `.device` | 1 | 1 | 1 |
| workload / 参数下标 | 5 / 2 | 5 / 2 | 5 / 2 |
| `triton.cdiv` | 2 | 2 | 2 |
| Python 赋值 / 二元运算 | 13 / 1 | 13 / 1 | 16 / 2 |
| 分支 / 函数内导入 | 0 / 0 | 0 / 0 | 0 / 0 |
| Triton launch | 1 | 1 | 1 |
| Launch 位置参数 / 关键字 | 20 / 3 | 20 / 3 | 9 / 3 |

Direct 的 12 处 `.stride()` 全位于 launch 操作数，两个 direct 版本的分类计数一致。此前预驻留输入的仪器采样中，64×64 的 launch 前主机区间中位数分别为 34.88、34.91 和 28.43 µs，TensorCore 相对两个 direct 约短 6.4–6.5 µs。较高输入通道的矩形中，两个 direct 的相同分类计数却对应 36.63 和 44.91 µs。AST 只能定位可能优先测的操作，`.contiguous()` 也可能复用已有连续缓冲区。 [仪器采样回执](launch-timeline.md)

单独核验主机原因时，可以固定同一编译计划、使用实际测得且相同的 stride 数值，比较 stride 查询放在计时区内或外。Qwen 的文字反馈可以要求它在布局合同和实测都允许时简化重复 stride 查询及 launch 实参，检查非连续或其他有效布局的回退路径。CPU 观察者未运行算子，也未生成候选或改变课程提交状态。

分类回执 SHA-256 为 `40c07530b466cf47f464e806420279f2c2cae3aa3633c92a5dbef7c834afea08`。Windows、WSL 的三项合成测试全部通过。

后续单变量实测中，三个 stride 元组替代逐轴 12 次查询。高 Cin 矩形的完整测量赢三轮，64×64 赢两轮，kernel 时长基本不变。 [同算术查询对照](stride-query-ablation.md)
