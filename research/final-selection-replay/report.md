# v2.54 公开终选候选同卡复验

`replay.py` 以当前研究运行已核验的 v2.54 公共决策摘要和归档清单摘要作为输入。绑定流程核对实际最终模块树与归档 incumbent 的 `submission.py` 和每份嵌套 Python 源码，校验 challenger 的路线及完整清单，并从决策原始检查和计时复算两者此前的公开九次严格加速门槛。两个候选必须是不同路线和不同源码树。路径别名、链接、额外或缺失文件、摘要不符和超过整对 128 文件或 4 MiB 的归档均在导入前拒绝。

运行只读指定的公共结果目录和课程公开 `cases.json`、`reference.py` 与 `check.py`，后者使用现有冻结哈希。独立 Task 必须是 UID 和 EUID 65534、单张已分配 RTX 5090，Torch 的可见 GPU UUID 与 Task 绑定一致。关闭 TF32，逐臂调用同一份 `check.prepare`，使用公开种子和对应的相同输入值，按候选各自独立构造输入和参数。先对每个候选完成公开正确性 9/9，读回每次 CPU BF16 输出并应用官方 `check.same`。候选输出在测试框架额外进行 CUDA 同步前直接比较。

全部正确后，用未修改的 `check.benchmark(..., host_timing=True)` 对三个公开性能用例各跑三轮，轮换 reference、incumbent 和 challenger，使每个臂在每个用例中各占一次三个次序位置。每块先热身五次，再测五次。保留参考与候选实际顺序、每块原始每次调用平均秒数、预热输出核对和异常类型。完整时附上每个臂九个同轮加速比中的最小值。这一轮只复验数值与端到端耗时，历史资源资格单列，未重测峰值资源。三轮位置轮转也没有覆盖所有相邻次序。

打包 `replay.py` 与同目录的 `provenance.py`。使用隔离 Task 已可读的研究副本，保留 `agent-decision.json`、`final/` 与 `research-finalists/` 的原始字节结构。`--binding-only` 运行同一份来源校验，不导入模型源码、Torch 或调用 GPU。使用原授权调度器为正式对照设置仅包含分配物理卡 UUID 的 `CUDA_VISIBLE_DEVICES` 和 `P04_TASK_GPU_UUID`。

```sh
python3 -B replay.py \
  --agent-output "$SCOPED_AGENT_OUTPUT" \
  --public "$FROZEN_PUBLIC_DIR" \
  --decision-sha256 "$BOUND_DECISION_SHA256" \
  --manifest-sha256 "$BOUND_ARCHIVE_SHA256" \
  --output "$NEW_REPLAY_RESULT"
```

WSL 通过全部八项本机测试，Windows 通过七项，实际软链接用例因主机权限跳过并由 WSL 覆盖。测试读回真实冻结的公开检查文件，计时路径用合成 CPU 夹具验证；RTX 5090 数值、时延及两臂实际表现待同卡运行。本工具不改 Agent 终选，也不产生官方分数。

| 文件 | SHA-256 |
| --- | --- |
| `provenance.py` | `f11af74018c7f234b77c54c42019834a96039c6db29cfccc7de38567125fc38f` |
| `replay.py` | `039f3110dba94d56433e68e5e3fd632d3d4a46f76dbf8ae8b4f7d27dbf448304` |
| `test_replay.py` | `4c63e32e9fb8d0fb5e21fe5eda28d3ee992c89ee71646acab9ca295209437a48` |

[运行源码](source.zip) · [下载校验](SHA256SUMS)
