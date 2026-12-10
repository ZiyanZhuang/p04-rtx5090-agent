# 小 LayerNorm 的 Triton helper 单因素复测

v2.32 现场生成的小 LayerNorm 使用了 `triton.next_power_of_two`。在一张 RTX 5090 的实际 Triton 3.3.0 环境中，原件三个形状各两种新输入均报 `AttributeError`。仅把三个 AST 确认的调用改为 `triton.next_power_of_2`，六次原异常都消失，六次仍未得到通过参考判定的输出。本次只隔离了 Python 侧的 API 名称，未量化完整算术的剩余差异。 [Triton v3.3.0 源码](https://github.com/triton-lang/triton/blob/v3.3.0/python/triton/__init__.py#L55-L70)

两路使用相同的工作负载、BF16 输入、GPU 权重及偏置。原始与修订各自调用相同签名的 device 入口，输出返 CPU 后按公开判定与参考比较。本次未测端到端时间。v2.40 只更新生成提示，后续仍需检验 Qwen 重新生成的实现能否完成合约与数值验证。

| LayerNorm 形状 | 原件出现该 API 异常 | 仅改名后出现该 API 异常 | 仅改名后数值通过 |
| --- | ---: | ---: | ---: |
| 1049×128 | 2/2 | 0/2 | 0/2 |
| 1163×128 | 2/2 | 0/2 | 0/2 |
| 1377×128 | 2/2 | 0/2 | 0/2 |

原件 SHA-256 `9c0ea9368cb31540405a191e8635767fc2249b78baeefcc33ddef4ef09459e1e`，单因素修改 `f39f77dd2a74dbeb067cb2f77a5be667e6a183b119d7be6323e28573f9684540`。作业 `pt-jxh3d8a9`，结果 `4c5f82c562b317406827b637e52660a4a75c219a583c03949fa42bae1805d782`，本地回读 `3848be687acb446545e8fd2c399620059acba74f0235b42f56c53be862a9bb06`。

[复现实验源码](repro.zip) · [校验清单](SHA256SUMS) · [v2.40 提示修订](../../releases/v2.40/report.md)
