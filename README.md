# P04 RTX 5090 Agent

用于学习与复现实验的 GPU 编程 Agent。读取实际题面和数据清单，在 Agent 卡上离线调用 Qwen4，现场生成计算实现，再通过 Task 卡编译、校验、计时和选型。运行记录保存输入摘要、生成组件的校验和、验证结果与最终实现。

[`agent/`](agent/) 展示已验证的 **v2.6** 基线源码。[版本归档](#版本归档) 列出后续的发布和实测结果。[阶段测量](measurements.md) 记录 64×64 窄输出卷积、小 LayerNorm 和搬运路径的实测。

v2.58 在本版四个独立压力块上均分 **99.549**。v2.55 两次现场生成的八块均分 **99.048**，其中六块超过 99。更难的固定 R47 同卡复验中，v2.55 和 v2.58 的任务分分别为 88.518/90 和 88.464/90。两类结果都保留，独立困难集的稳定 99 分门槛仍待验证。 [v2.58 双卡预演](releases/v2.58/gpu-validation.md) · [v2.55 换种子](releases/v2.55/independent-repeat.md) · [R47](research/independent-r47/report.md) · [复测分数上限](research/r47-paired-headroom/report.md)

[卷积 launch 时间线](research/v233-conv-same-boundary/launch-timeline.md) 和 [小 LayerNorm 四线程复测](research/layernorm-v230-v232-controlled/omp4-validation.md) 记录固定搬运边界的阶段测量和热端到端计时。

[Qwen 现场生成的故障定位](research/qwen-field-guide.md) 汇总已复现的错误、同卡证据和提示修订。[早期生成诊断](research/qwen-lessons.md) 记录前三组小算子的调试过程。
[12 月 10 日 20 小时研究报告](research/2026-12-10-20h-report.md) 汇总完整双卡预演、独立算子配对、部分回执及公开发布。
[v2.10–v2.11 实测诊断](research/qwen-lessons-v210-v211.md) 提供任务失分拆解、同算术搬运试验与卷积生成约束。

[独立对照 R1](research/independent-r1/report.md) 和 [输入缓冲复用 R2](research/independent-r2/report.md) 提供算子研究源码、逐版本增量及双卡流程中同一 Task 卡上的配对结果。两组公开 GPU 检查均为 9/9。第二版的输入缓冲复用在两项重点小算子上均降低了本次配对加速。
[独立算子实验目录](research/) 汇总各版增量。近期有 [R36 三臂卷积对照](research/independent-r36/gpu-validation.md)、[R37 归一化实测](research/independent-r37/RESULTS-R3.md) 和 [R38 窄卷积离线对照](research/independent-r38/report.md)。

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
| [v2.24](releases/v2.24/) | 按真实共享内存门槛选择直接 3×3 卷积分块，[双卡记录](releases/v2.24/gpu-validation.md) |
| [v2.25](releases/v2.25/) | 无参考探针使用具名用例字段并验证形状，[双卡记录](releases/v2.25/gpu-validation.md) |
| [v2.26](releases/v2.26/) | 定位无参考探针的字段数错误并重测同一候选，[双卡记录](releases/v2.26/gpu-validation.md) |
| [v2.27](releases/v2.27/) | 窄 1×1 卷积使用合法点积分块及低流水级数，[双卡记录](releases/v2.27/gpu-validation.md) |
| [v2.28](releases/v2.28/) | 小 LayerNorm 的 pageable 与锁页输出对照，[双卡记录](releases/v2.28/gpu-validation.md) |
| [v2.29](releases/v2.29/) | 1×1 卷积核对掩码加载签名及索引定义，[双卡记录](releases/v2.29/gpu-validation.md) |
| [v2.30](releases/v2.30/) | 加入小面积窄 3×3 卷积的开发计时，[双卡记录](releases/v2.30/gpu-validation.md) |
| [v2.31](releases/v2.31/) | 终选时优先公开性能逐轮过线的合格候选，[双卡记录](releases/v2.31/gpu-validation.md) |
| [v2.32](releases/v2.32/) | 无参考探针按声明名称调用实际生成接口，[双卡记录](releases/v2.32/gpu-validation.md) |
| [v2.33](releases/v2.33/) | 直接 3×3 卷积的点积收缩轴与累加器形状，[双卡记录](releases/v2.33/gpu-validation.md) |
| [v2.34](releases/v2.34/) | 完整备选已验证后使用可选优化软预算，[双卡记录](releases/v2.34/gpu-validation.md) |
| [v2.35](releases/v2.35/) | 合格慢卷积尝试合并归约轴，[双卡记录](releases/v2.35/gpu-validation.md) |
| [v2.36](releases/v2.36/) | 编译修订区分点积操作数类型与 FP32 累加器，[双卡记录](releases/v2.36/gpu-validation.md) |
| [v2.37](releases/v2.37/) | 明确 1×1 卷积的权重及像素广播轴，[双卡记录](releases/v2.37/gpu-validation.md) |
| [v2.38](releases/v2.38/) | 合格慢 1×1 卷积尝试通道分块归约 |
| [v2.39](releases/v2.39/) | 给可选第二次通用优化设置验证预算，[双卡记录](releases/v2.39/gpu-validation.md) |
| [v2.40](releases/v2.40/) | 小 LayerNorm 生成提示说明 Triton 向上取整函数 |
| [v2.41](releases/v2.41/) | 公开流水线探针明确独立参考的设备放置 |
| [v2.42](releases/v2.42/) | 公开参考的混设备异常进入下一轮探针修订 |
| [v2.43](releases/v2.43/) | 3×3 性能修订只保留一种归约方式 |
| [v2.44](releases/v2.44/) | 直接 3×3 编译修订接收精简的 Triton 底层诊断，[双卡完整复验](releases/v2.44/gpu-tmp-recheck.md) · [原归一化选型](releases/v2.44/composition-readback.md) |
| [v2.45](releases/v2.45/) | 直接 3×3 语法修订说明 constexpr 声明位置 |
| [v2.46](releases/v2.46/) | 无参考探针遇到反射拒绝时列出真实接口调用形式 |
| [v2.47](releases/v2.47/) | 在合格慢 3×3 修订中减少同一次调用的重复 stride 查询 |
| [v2.48](releases/v2.48/) | 1×1 初稿和修订核对 Triton 发射实参和输出 stride |
| [v2.49](releases/v2.49/) | 公开探针的意外异常交由原校验器记录 |
| [v2.50](releases/v2.50/) | 显式记录公开终选的性能余量分歧 |
| [v2.51](releases/v2.51/) | 合格但慢的 TensorCore 3×3 每次只改一项调度变量 |
| [v2.52](releases/v2.52/) | 无参考探针遇到已知静态拒绝后明确语句和字典边界 |
| [v2.53](releases/v2.53/) | 允许研究运行启用有预算的 Qwen4 低推理档 |
| [v2.54](releases/v2.54/) | 私有保留同一轮的两份真实终选候选供复验 |
| [v2.55](releases/v2.55/) | 公开探针按题面合法维度构造尾部用例，[双卡完整验证](releases/v2.55/gpu-validation.md) · [换种子复验](releases/v2.55/independent-repeat.md) · [同次终选证据](releases/v2.55/probe-and-finalists.md) |
| [v2.56](releases/v2.56/) | 在研究回执中记录算子族选型前两名与比较依据 |
| [v2.57](releases/v2.57/) | 根据实测为现场生成的宽 LayerNorm 配对直传与锁页输入 |
| [v2.58](releases/v2.58/) | 第二次整流水线优化明确窄 3×3 的实际单核分派 |
| [v2.59](releases/v2.59/) | 固定通过配对的宽归一化输入与算术，对照输出锁页暂存 |
| [v2.60](releases/v2.60/) | 允许合格的宽归一化搬运候选进入分族组合验证，[双卡实测](releases/v2.60/gpu-validation.md) |
| [v2.61](releases/v2.61/) | 保存完整合格的第二次整流水线修订供回放，[核级实测](research/v261-dispatch-study/RESULTS.md) |
| [v2.62](releases/v2.62/) | 将窄卷积单次融合指引提前至首轮整流水线修订，[双卡实测](releases/v2.62/gpu-validation.md) |
| [v2.63](releases/v2.63/) | 开启定向矩阵现场生成和同次候选配对，[双卡实测](releases/v2.63/gpu-validation.md) |
| [v2.64](releases/v2.64/) | 明确公开探针的 Python 输出格式，[双卡实测](releases/v2.64/gpu-validation.md) |
| [v2.65](releases/v2.65/) | 宽归一化专用搬运限制到归一化组件排序，[双卡实测](releases/v2.65/gpu-validation.md) |
| [v2.66](releases/v2.66/) | 给合格但较慢的矩阵候选选择一个实际用例作单设置修订，[部分双卡实测](releases/v2.66/gpu-partial.md) |
| [v2.67](releases/v2.67/) | 已有完整候选时，为首个可选开发验证设置 90 秒预算，[双卡实测](releases/v2.67/gpu-validation.md) |
| [v2.68](releases/v2.68/) | 公开探针独立参考计算使用各个操作数的 CPU 副本 |
| [v2.69](releases/v2.69/) | 窄 3×3 TensorCore 首稿建议空间 tile32 |

版本报告区分公开正确性、独立压力代理分、资源检查及无参考变体验证。测试面板与正式评测各有自己的结果。原创源码按 [MIT License](LICENSE) 发布。

[距离 99 分的实测分解](research/proxy-score-headroom.md) · [现场写算子的故障定位](research/qwen-field-guide.md)

[R41 宽 LayerNorm 同卡结果](research/independent-r41/R6-RESULTS.md) · [v2.44 同源委托对照](research/v244-norm-forwarding/report.md)

[v2.41 与 v2.55 同卡困难集复测](research/v241-v255-matched-dw-dx.md) · [v2.55 同次终选配对](research/v255-finalist-replay/RESULTS.md)

[v2.55 参考与候选的线程和 CUDA 分段诊断](research/v255-finalist-focus/report.md)

[R42 窄 3×3 设备查询对照](research/independent-r42/report.md) · [R44 窄 3×3 输入搬运对照](research/independent-r44/gpu-validation.md)

[R43 宽 LayerNorm 输出暂存结果](research/independent-r43/R2-RESULTS.md)
