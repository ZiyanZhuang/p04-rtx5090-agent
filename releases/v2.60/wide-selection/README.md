# 宽 LayerNorm 公开阶段只读回执

接受 v2.59 或 v2.60 的本机终态结果与同一作业的已保存 SCO `describe` JSON。保存 Worker JSON 时只保留 `job`、`uid`、`display_name`、`state`、`start_time` 和 `complete_time`。预检核对完整 Worker UID、终态时间、实际启动源码包/清单、最终入口 SHA 和模块清单 SHA，默认同时要求终态携带公开 `agent-decision.json` SHA。只有 v2.60 已完整成功且终态没有决策 SHA 时，可显式使用 `--discover-terminal-decision`。这个分支要求终态公开阶段的两份独立记录一致，并把选型和现场生成的有序响应摘要账本与限定范围内的 Worker 文件交叉核对，同时记录决策 SHA 的来源。

观察器仅访问显式授权项目根中该 UID 的 `public/agent-output/agent-decision.json` 与 `final/submission.py`，后者只计算摘要。输出两个宽筛选的同一次、同一参照下的三轮两臂时间，公开数值、探针、资源计数，整条流水线与组合准入，实际终选，以及确知未发起的阶段。任务调用日志只用于匹配固定标签和完成状态。未匹配到可信的调用账本时标 `unrecorded`，先出现任务调用而没有相应结果时也保留这个区别。回执不含题面、提示、源码文本、原日志、对象路径或凭证。

```powershell
$p04Wide = 'runs/p04-dual-track-20261210/wide-selection-readback/readback.py'
$p04Args = @('v259', '--terminal', $p04Terminal, '--worker', $p04WorkerIdentity, '--owner-root', $p04OwnedEvidenceRoot)
python -B $p04Wide prepare @p04Args
python -B $p04Wide observe @p04Args
```

`prepare` 仅写入本机忽略目录 `private/`。`observe` 创建一次零 GPU 只读观察器并立即尝试回读。启动前封存配置和命令摘要，结果由完整 Worker UID、配置摘要与 stdout 帧摘要绑定。`receive` 读取已有观察器，可在已完成的作业终态验证中复用。终态已预绑定决策 SHA 且已有两份本地原始文件时，可用 `filter-local` 搭配 `--decision` 与 `--entry`。v2.60 调用时把版本替换为 `v260`，并使用该版真实终态与完整 Worker 身份。

Windows 和 WSL 各通过 4 个 CPU 测试，覆盖两版范围、配对时钟引用的一致性、缺席和启动无结果、拒绝错误 UID/终态/源码摘要、v2.60 显式决策发现的限制，以及不透传私有字段。
