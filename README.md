# P04 RTX 5090 Agent

用于学习与复现实验的 GPU 编程 Agent。读取实际题面和数据清单，在 Agent 卡上离线调用 Qwen4，现场生成计算实现，再通过 Task 卡编译、校验、计时和选型。运行记录保存输入摘要、生成组件的校验和、验证结果与最终实现。

[`agent/`](agent/) 展示已验证的 **v2.6** 基线源码。[版本归档](#版本归档) 列出后续的发布和实测结果。[阶段测量](measurements.md) 记录 64×64 窄输出卷积、小 LayerNorm 和搬运路径的实测。

[Qwen 算子生成诊断](research/qwen-lessons.md) 记录编译错误、无参考探针、端到端搬运开销，以及同卡对照计划。
[v2.10–v2.11 实测诊断](research/qwen-lessons-v210-v211.md) 提供任务失分拆解、同算术搬运试验与卷积生成约束。

[独立对照 R1](research/independent-r1/report.md) 和 [输入缓冲复用 R2](research/independent-r2/report.md) 提供算子研究源码、逐版本增量及双卡流程中同一 Task 卡上的配对结果。两组公开 GPU 检查均为 9/9。第二版的输入缓冲复用在两项重点小算子上均降低了本次配对加速。
[独立算子实验目录](research/) 也收录 R3、R4 的启动器和窄卷积 tile 对照。

## 算子配方

配方以输入布局、归约轴、精度和放置为条件，描述可尝试的算法、融合策略和失败检查。Agent 根据本次契约选择配方、编写实现，再用实测反馈修订。改变参数名、形状和算子后，仍从实收数据确定接口。[v2.6 基线配方](agent/knowledge.md)

```bash
bash launch.sh --task-file "$TASK_FILE" --dataset-manifest "$DATASET_MANIFEST" --model-path "$MODEL_DIR"
```

依赖版本和 Linux 启动方式见 [Agent 说明](agent/README.md)。模型、运行库和工具按各自的上游发布与许可取得。

## 版本归档

每个版本目录包含 `source.zip`、`changes.zip`、`report.md` 和 `SHA256SUMS`。完整源码 ZIP 保留验证时的字节。增量 ZIP 的 `overlay/` 存放新增或修改的文件，`change-manifest.json` 标明前一版本及需移除的文件，并列出重建后的文件 SHA-256。首次使用可直接解包 `source.zip`。

| 版本 | 说明 |
| --- | --- |
| [v1.0](releases/v1.0/) | 初始可移植源码 |
| [v2.0](releases/v2.0/) | 实际题面和多接口选路 |
| [v2.1](releases/v2.1/) | 状态快照探针 |
| [v2.2](releases/v2.2/) | 探针参考校准 |
| [v2.3](releases/v2.3/) | 三类独立开发计时 |
| [v2.4](releases/v2.4/) | 定向生成与资源诊断 |
| [v2.5](releases/v2.5/) | 编译诊断反馈与搬运试验 |
| [v2.6](releases/v2.6/) | 有界资源基线 |
| [v2.7](releases/v2.7/) | 小算子搬运对照 |
| [v2.8](releases/v2.8/) | CUDA 分段剖析和提示词配方库 |
| [v2.9](releases/v2.9/) | 3×3 专用生成及小归一化搬运复测 |
| [v2.10](releases/v2.10/) | 现场生成追踪和无参考探针修复 |
| [v2.11](releases/v2.11/) | 固定生成算术比较搬运路径，[无参考变体补跑](releases/v2.11/variant-recheck.md) |
| [v2.12](releases/v2.12/) | 单 Task 进程预筛并保留完整校验，[双卡实测](releases/v2.12/gpu-validation.md) |
| [v2.13](releases/v2.13/) | 窄 1×1 卷积定向生成，[双卡实测](releases/v2.13/gpu-validation.md) |
| [v2.14](releases/v2.14/) | 识别并跳过同一运行内的重复候选检查 |
| [v2.15](releases/v2.15/) | 缩短无参考变体探针提示与生成结构，[实测和异常定位](releases/v2.15/variant-recheck.md) |
| [v2.16](releases/v2.16/) | 小 LayerNorm 的 pageable 直传对照，[双卡阶段回执](releases/v2.16/gpu-validation.md) |
| [v2.17](releases/v2.17/) | 无参考探针独立参考异常修复，[双卡专项实测](releases/v2.17/variant-recheck.md) |
| [v2.18](releases/v2.18/) | 可选卷积预筛超时和子进程清理，[双卡结果](releases/v2.18/gpu-validation.md) |
| [v2.19](releases/v2.19/) | 两种矩阵压力形状纳入开发计时，[双卡结果](releases/v2.19/gpu-validation.md) |
| [v2.20](releases/v2.20/) | 窄 3×3 现场生成时提示复用输入 stencil，[双卡结果](releases/v2.20/gpu-validation.md) |
| [v2.21](releases/v2.21/) | 窄 3×3 现场生成时明确输入与权重 stride，[双卡结果](releases/v2.21/gpu-validation.md) |
| [v2.22](releases/v2.22/) | 避免窄 3×3 卷积的逐输入通道串行循环 |
| [v2.23](releases/v2.23/) | 明确窄 3×3 的短静态循环和动态通道 tile |

版本报告区分公开正确性、独立压力代理分、资源检查及无参考变体验证。测试面板与正式评测各有自己的结果。原创源码按 [MIT License](LICENSE) 发布。
