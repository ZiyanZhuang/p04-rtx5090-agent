# 复用文件与本地输入

完整包内 `provenance.py` 校验同一轮归档与决策，`replay.py` 执行公开检查及配对计时，`child.py` 是隔离运行入口。`test_replay.py` 的合成归档测试可通过 `python -B -m unittest test_replay` 执行。GPU 复验需要操作者持有摘要匹配的两份候选树，以及 `cases.json`、`check.py`、`reference.py` 三个公开文件。候选树与计算实现需从该现场运行的授权归档取得。

用 root 拥有且目标组可读及搜索的 `0750` 私有目录存放上述 Python 模块。`PAYLOAD` 是目标用户只读的 `0400` JSON，字段 `binding` 来自 `provenance.py`，`arms` 包含两臂的文件名到 Base64 字节映射，`public` 包含三个公开文件的同类映射，`threads`、`inter_op_threads` 均为 64。给目标用户独立的 `0700` 结果目录，以 UID/GID 65534、空补充组和只含运行需要的环境启动 `python -s -B child.py PAYLOAD OUTPUT STATUS`。同一物理卡 UUID 同时用于 `CUDA_VISIBLE_DEVICES` 与 `P04_TASK_GPU_UUID`。运行中可读 `STATUS` 的固定阶段，结束后用 `OUTPUT` 的摘要、9/9 和九个配对确认完成。

增量包是在既有 `provenance.py` 与 `replay.py` 上替换 `child.py`，并增加本次回执聚合与报告。两包均只包含基准执行与验证代码及校验后的公开测量。附带的聚合保留每轮未舍入秒数、公开可复现用例标识和候选树摘要，云端运行控制与原候选文件由各自授权目录保管。
