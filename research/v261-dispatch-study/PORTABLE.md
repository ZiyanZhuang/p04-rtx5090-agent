# v2.61 窄卷积可移植复验增量

用本增量的 `binding.py` 和 `child.py` 覆盖 v2.58 公开复验完整包中的对应文件。`binding.py` 只定义两种合成输入和两条候选臂。继续使用上一包的 `provenance.py`、`focus_child.py`、`replay.py`、`protocol.py`、`activities.py`、`paired.py`、`followup_clock.py` 与 `trace_summary.py`。增量不需要第三方包更新或候选源码改写。

实际候选仍须从操作者自己的已授权来源取得，并核验包含嵌套文件在内的完整树。将 `arms` 和 `public` 分别设置为候选相对路径、公开 fixture 到 Base64 字节的映射，再带上 `binding.candidates` 对应的全量文件 SHA 和已核验公开任务身份。运行固定 `threads=4`、`inter_op_threads=64` 的子进程。以 UID/GID 65534、无附加组、独立临时目录及一个可用 RTX 5090 执行 `python -s -B child.py PAYLOAD OUTPUT STATUS`。子进程会在导入前复核公开和候选文件摘要。

公开增量省略专用于操作者私有环境的来源查询和启动控制，以及原生成候选、原始日志和平台身份。完整字节差异及来源范围见同包的 `V261-NARROW-DELTA.json`。
