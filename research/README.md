# 独立算子与 Qwen 生成实验

独立对照由 Agent 单独编写，和 Qwen 现场生成的算子共用外部评测。每个对照版本分别有完整源码、对上一归档的变更、报告及校验清单。

| 版本 | 改动 | 已记录验证 |
| --- | --- | --- |
| [R1](independent-r1/report.md) | 融合矩阵、卷积与小归一化 | RTX 5090 公开 9/9 与同卡配对 |
| [R2](independent-r2/report.md) | 复用设备输入缓冲区 | RTX 5090 公开 9/9 与同卡配对 |
| [R3](independent-r3/report.md) | 复用编译启动器 | [RTX 5090 Worker ABI 验证](independent-r3/worker-abi.md) |
| [R4](independent-r4/report.md) | 调整窄 3×3 空间 tile | RTX 5090 公开 9/9，[R1 同卡配对](../releases/v2.13/gpu-validation.md) |
| [R5](independent-r5/report.md) | 原生 WMMA 卷积与完整主机调用 | RTX 5090 公开 9/9，[完整调用配对](native-r5-r6-matched.md) |
| [R6](independent-r6/report.md) | 同一原生 kernel，工作区由调用方分配 | RTX 5090 公开 9/9，[完整调用配对](native-r5-r6-matched.md) |
| [R7](independent-r7/report.md) | 按实测兼容版本复用编译启动器 | RTX 5090 公开 9/9，[启用缓存的同卡复测](independent-r7/gpu-validation.md) |
| [R8](independent-r8/report.md) | 固定 R1 cubin，合并主机入队 | [RTX 5090 公开 9/9 与同卡分段](independent-r8/gpu-validation.md) |
| [R9](independent-r9/report.md) | 共享库路径在导入时预建 | [RTX 5090 公开 9/9，同库同卡复测](independent-r9/gpu-validation.md) |
| [R10](independent-r10/report.md) | 试测预组装原生 launch 参数 | RTX 5060 的 108 对 GPU 输出一致，计时收益不稳定，保留 R9 源码 |
| [R11](independent-r11/report.md) | 一次新分配承载设备 X 与 Y | [RTX 5090 公开 9/9，64×64 有 4/6 轮超过 2×](independent-r11/gpu-validation.md) |
| [R12](independent-r12/report.md) | 复测参数地址及输入字节数 | RTX 5060 的 144 对逐位相同，计时不足以采用，保留 R11 源码 |
| [R13](independent-r13/report.md) | 小 LayerNorm 复用 R1 cubin 和原生交付路径 | [RTX 5090 公开 9/9，小 LayerNorm 中位 98.38 µs](independent-r13/gpu-validation.md) |
| [R14](independent-r14/report.md) | 当次锁页暂存较大卷积输入 | RTX 5060 两组各40对正确，计时均较慢，保留 R11 源码 |
| [R15](independent-r15/report.md) | C++ 合并本次 Tensor 分配与入队 | [RTX 5090 实际构建、公开 9/9、64×64 中位 79.55 µs](independent-r15/gpu-validation.md) |
| [R16](independent-r16/report.md) | 小 LayerNorm 使用 C++ 交付 | [RTX 5090 公开 9/9，主要小 LN 中位 100.52 µs](independent-r16/gpu-validation.md) |
| [R17](independent-r17/report.md) | 交付路径扩展到窄 1×1 卷积 | [RTX 5090 公开 9/9，窄 1×1 中位 83.15 µs](independent-r17/gpu-validation.md) |
| [R18](independent-r18/report.md) | 窄 1×1 有界原生路径 | [八形状配对与 512 KiB 边界](independent-r18/gpu-validation.md) |
| [R19](independent-r19/report.md) | 尝试单个原生工作区 | [原生分配及自然顺序复核](independent-r19/gpu-validation.md) |
| [R20](independent-r20/report.md) | 细分 Python、驱动和 C++ 延时 | [同卡分段和等价形状桶](independent-r20/gpu-validation.md) |
| [R21](independent-r21/report.md) | 跟踪小归一化与窄卷积的 CUDA 调用和 DMA | [RTX 5090 分段结果](independent-r21/gpu-validation.md) |
| [R22](independent-r22/report.md) | 对照输入及输出锁页暂存 | [同卡配对与缓冲区边界](independent-r22/gpu-validation.md) |
| [R23](independent-r23/report.md) | 单独尝试小输出锁页暂存 | [同卡初测](independent-r23/gpu-validation.md) · [换形状复测](independent-r23/holdout-validation.md) |
| [R24](independent-r24/report.md) | 小输出使用映射宿主缓冲区 | [真卡路由、CUDA 活动和端到端耗时](independent-r24/gpu-validation.md) |
| [R25](independent-r25/report.md) | 比较重复设备查询 | CPU 模拟配对节省 61.4 ns，入口沿用 R16 |
| [R26](independent-r26/report.md) | 小 LayerNorm 的 pageable 输出提前触页 | [同卡配对与独立驻留探测，无稳定收益](independent-r26/gpu-validation.md) |
| [R27](independent-r27/report.md) | 固定现场算术，单独对照通用 D2H 回传 | [窄 3×3 同卡配对](independent-r27/gpu-validation.md) · [卷积复测](independent-r27/conv-holdout.md) · [小 LayerNorm](independent-r27/norm-validation.md) |
| [R28](independent-r28/report.md) | 查询普通 pageable 内存能否由 GPU 直接访问 | [RTX 5090 实测能力](independent-r28/gpu-validation.md) |
| [R29](independent-r29/report.md) | 对照窄 3×3 的归约块宽度 32 与 64 | [同卡结果，64×64 为 0/3 过 2×](independent-r29/gpu-validation.md) |
| [R30](independent-r30/report.md) | 缓存不可变 CUDA 目标元数据 | CPU 模拟新增守卫开销，沿用 R16 |
| [R31](independent-r31/report.md) | 对照窄 3×3 的 Triton 流水级数 3 与 1 | [同卡端到端与真实寄存器](independent-r31/gpu-validation.md) |
| [R32](independent-r32/report.md) | 合并当次 Tensor 元数据检查 | [真卡配对](independent-r32/gpu-validation.md) · [新形状复测](independent-r32/holdout-validation.md) |
| [R34](independent-r34/report.md) | 对照 pageable H2D 的 CUDA Driver 与 Runtime 入口 | [RTX 5090 同卡结果](independent-r34/gpu-validation.md) |
| [R35](independent-r35/report.md) | 小 LayerNorm 的单指针当次设备工作区 | 五种形状的离线 SM120 编译，CPU 独立参考 10/10 |

[早期生成故障](qwen-lessons.md) 与 [v2.10–v2.11 同卡诊断](qwen-lessons-v210-v211.md) 记录了编译错误、搬运对照、计时波动和后续的生成约束。

[分段剖析](v211-stage-profile.md) 给出窄卷积、小 LayerNorm 和较宽 LayerNorm 的 H2D、计算、D2H、主机暂存及端到端时间。
[v2.12 与 v2.13 同输入复测](v212-v213-matched.md) 比较了固定面板上的各算子族失分。
[现场生成算子的失速分析](qwen-generated-operator-notes.md) 对照 17 个哈希核验的组件与实际 GPU 分段结果。
[固定 v2.13 算术的搬运对照](v213-transport-controlled.md) 记录了两个矩阵和两个归一化诊断形状。
[v2.18 与 v2.19 的匹配困难集复测](v218-v219-matched-holdout.md) 记录新种子下两个冻结生成产物的同卡表现。
[R11 的空间布局分解](independent-r11/layout-grid.md) 控制长宽、输入通道和体量，比较计时与各 CUDA 阶段。
[v2.20 直接卷积的 CUDA 分段](v220-direct-kernel-profile.md) 区分了已通过数值校验的生成算术与 CPU/GPU 搬运开销。

[Qwen CPU MoE 放置对照](model-placement-order-study.md) 记录了相反启动顺序下的真实生成耗时、解码速率和实际上下文。

[最终候选排序](final-public-selection.md) 对照候选池内部逐轮性能门槛与独立公开表现在两版中的差异。

[v2.29 直接卷积的 dot 复现](v229-dot-operands.md) 分别隔离收缩轴与 BF16 入参变化，记录 kernel 和完整调用耗时。

[Qwen v2.27–v2.30 生成经验](qwen-generation-lessons-v227-v230.md) 汇总收缩轴、FP32 累加、广播、无参考探针与慢候选选型的同卡证据。

[Task 进程 CPU 线程对照](task-validation-cpu-threads.md) 复测公开数值检查和开发程序的完整进程耗时，记录实际 Torch 线程与 cgroup 限流。

[1×1 输出通道 tile 对照](pointwise-output-tile/report.md) 在真实 Qwen 候选的冻结广播修复上只改一个发射常量，配对测 kernel 和完整调用，并提供脱敏复现包。

[v2.24 与 v2.32 同卡困难集复测](v224-v232-matched-holdout.md) 比较两个公开严格通过版本的实际生成产物，固定 Torch 线程和新输入。

[矩阵 K 与 16 MiB 输出分块](matrix-k-output-boundary.md) 对照两个冻结生成产物的冷首调、热端到端与 CUDA 分段，并隔离配对内的矩阵尺寸差异。

[LayerNorm Triton helper 单因素复测](layernorm-triton-api/report.md) 记录实际生成代码的 API 失败及改名后的数值结果。

[三版公开终选回放](final-public-selection-repeat.md) 重放 v2.33、v2.35、v2.38 的原选型并量化最慢轮的选择分歧。

[v2.39 矩阵长尾](../releases/v2.39/matrix-tail.md) 比较四个压力块中候选和参考的各轮端到端时延。

[R37 每块归一化行数](independent-r37/RESULTS-R3.md) 保持原生队列和精度合同，对照每 CTA 四行和八行的完整调用。

[R38 窄卷积归约](independent-r38/report.md) 用相同算术和队列做 BK32 与 BK16 的离线编译及数值对照。

[v2.39 单卡线程复测](../releases/v2.39/matrix-threads.md) 保存 48 对计时，对照 64 和 4 条 Torch intra-op 线程对候选及参考尾部的影响。

[R38 归约块实测](independent-r38/RESULTS.md) 比较三个形状的完整调用与 CUDA 阶段，保留 BK32。

[v2.39 逐调用时钟](../releases/v2.39/matrix-clock.md) 对照未插桩计时、分段墙钟和同批 CPU 限流读数。

[R39 小 LayerNorm 映射输入](independent-r39/report.md) 将跨 PCIe 的输入读取从显式 H2D 移入同一 kernel，比较同缓冲区和同算术。

[R39 同卡结果](independent-r39/RESULTS.md) 固定算术和资源，测得映射输入省去显式 H2D 后仍在 kernel 内读取 PCIe 数据。

[R45 窄卷积 CPU 输出分配](independent-r45/report.md) 从 60 条实卡历史计时复算新普通 CPU 输出的分配成本，解释当前为何优先测试其它阶段。

[R43 宽 LayerNorm 输出暂存复验](independent-r43/repeat/RESULTS.md) 新几何换种子复测，记录锁页出站及 D1024 长尾的同卡证据。

[v2.58 与 v2.55 窄卷积同卡分段](v258-dispatch-study/RESULTS.md) 验证两个实际终选的 CUDA 发射数量、同轮完整耗时和设备空档。两版在 64×64 均为 6 次发射。

[R47 · v2.55 与 v2.58 新困难集同卡对照](independent-r47/report.md) 两版完整正确，任务代理 88.518 与 88.464 分。公开聚合摘要保留各族失分、逐轮门槛和数值状态。

[v2.59 宽 LayerNorm 搬运的实际选型](../releases/v2.59/wide-selection/v259-report.md) 输入和输出两组对照各六轮全胜，输出路线公开三格严格过线，整条流水线排序仍保留原路线。

[99 分所需的任务分与时间余量](dec10-score-budget.md) 从四次完整运行以及 R47 同卡回放计算可允许失分，量化下一轮应该关注的算子。

[R48 矩阵真实计算与 16 MiB 边界](independent-r48/report.md) 两份现场终选在九个新形状上对照完整调用与 81 个独立 CUDA 窗。v2.58 九格计算均慢，两版均跨 16 MiB 两段运行。

[R49 同一生成算术的窄卷积 H2D](independent-r49/RESULTS.md) 固定 v2.58 实际算术和锁页 D2H，单独将 H2D 的来源改为普通 CPU 输入。六轮完整调用均变慢。

[R50 · 两份现场终选的矩阵分派](independent-r50/RESULTS.md) 从准确源码的 AST 核验相同的矩阵 tile 和核内 GELU，并与 R48 的计算段对照。

[v2.60 宽 LayerNorm 组合验收](../releases/v2.60/wide-selection/v260-report.md) 锁页出站候选通过归一化家族准入并参加整条组合验证，最终仍保留原路线。

[R52 · 真实矩阵编译物和设备时间](independent-r52/RESULTS.md) 将实际 Triton 缓存对象与 CUDA 活动绑定。K1024 的计算仍有明显回归，实际 tile、寄存器、共享内存和网格一致。

[R51 · 独立矩阵 BK32 和 BK64](independent-r51/R3-RESULTS.md) 固定算术与搬运，仅改归约块。BK64 三个目标的 GPU 计算都更慢，保留 BK32。

[R52 r3 · 矩阵实际编译物的 PTX](independent-r52/ptx-r3/RESULTS.md) 十二个活动窗均通过编译物和 ABI 校验。两个版本的静态 MMA 位置数为 64 与 128，动态执行次数和具体因果仍待隔离。

[R53 · 窄卷积和小 LayerNorm 的 Torch 调用边界](independent-r53/report.md) 同一调用的 Torch 外层减 C++ 时间，中位分别为 4.287 和 4.570 微秒。大部分低于 2× 的调用离门槛仍比这整段残差更远。

[v2.61 · 窄卷积单核实际回放](v261-dispatch-study/RESULTS.md) 入选窄卷积在两个合法形状均为 1 次发射，两个形状全部六轮端到端仍慢于 v2.58。

[R55 · 同搬运的 Qwen 融合卷积与独立 R1](independent-r55/report.md) 相同输入和传输下，64×64 计算段约 11.328→3.616 µs，完整调用仍有顺序混杂。

[R55 r2 · 同流换序](independent-r55/crossover-r2/report.md) 按流和种子抵消顺序后，独立核的完整调用领先 3–9 µs，GPU 计算快约 3 倍。

[R56 · v2.41 和 v2.55](independent-r56/report.md) 与 [R58 · v2.41 和 v2.63](independent-r58/report.md) 使用同一困难面板的原四块分别核验算子族。两次匹配各自保留同轮参考。

[R57 · 卷积作用域](independent-r57/scope-readback/REPORT.md) 原始生成入口的专用作用域无法完成严格证明，保留真实早停记录。

[R59 · 独立 R1 的空间 tile](independent-r59/gpu-validation.md) 单项增加 BP32→64 后，16/16 个配对 kernel 都更慢，保留 BP32。
