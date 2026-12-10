# v2.61 与 v2.58 窄卷积终选同卡复验

在同一张 RTX 5090 上原样回放 v2.58 终选 `bounded-1` 与 v2.61 公开终选 `focused-conv-tensorcore-repair-pageable`。既有 v2.58 对照在 64×64 和 128×32 分别观测到 6 个和 3 个 kernel。复用该对照的两组固定合成输入、种子、公开参考和物理事件解析，直接核验 v2.61 两格各有多少次实际 CUDA launch，并测主机到主机、H2D、kernel 和 D2H 的差异。[v2.58 对照与静态核查](../v258-dispatch-study/RESULTS.md)

v2.61 的历史作业后续处于 `FAILED`，公开分支已独立产生有效终选，公开三轮均 9/9，公开终选选择器记录严格三项资格。新的启动约定复用已经验证的公开部分终态、历史 Worker 身份、公开终选入口与完整组件清单、先前零 GPU 观察器读出的决策 SHA，以及同一批 14 个现场模型调用的有序摘要。决策 SHA 的出处是该限定范围内的回读。实际 Worker 在导入前重新校验两棵终选目录中的每个模块，包括嵌套 fallback。读取只涉及两个公开终选与发布的 fixture。

每臂先复验公开 9/9、默认与替代 CPU 调用发起的 CUDA 流、同址刷新当前输入和 GPU 参数、返回即读 BF16 普通 CPU 张量、旧结果保留及产物独立。真实同卡三臂配对每格 3 轮，每臂 5 次预热和 5 次计时。另录每格每臂 3 个 CUPTI 窗口，合计 18 个。事件回执需同时通过物理活动与分段汇总的 H2D、kernel、D2H 和其他设备活动计数。物理 profiling 与无插桩主计时分开。实际是否单 kernel 由活动回执决定。

## 本机复验

Windows 通用测试 3/3，Linux UID 测试跳过。WSL 4/4，包括 UID/GID 65534 无附加组的 Worker 导入、两棵相对路径不同的合成嵌套 fallback、错摘要与额外文件拒绝、完整计时与部分 CUPTI 回读的边界。当前是本机预检，尚无本计划的实际 v2.61 回放结果。

```powershell
python -B control.py verify
python -B control.py parse --job $GpuJob --platform $SavedTerminalJson --log $SavedLiveLog
```

`private/launch-plan.json` SHA-256 为 `5155a79eda80e02e4d8168a6f3518edd4845aa999e97718c79175f3e85fc2afc`。计划只读继承现有 AFS 资料，Worker 用 `/tmp` 和原始 SHA 绑定 stdout，不需要新准备或 AFS 写入。Child 上限 190 秒，外层 250 秒，回执打印后保留 45 秒日志窗口。后续处理需要保存 `P04_V261_DISPATCH_START`、`BOUND`、`RESULT`、`DATA` 与平台终态。
