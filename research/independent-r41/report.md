# R41 宽 LayerNorm 的 H2D 暂存对照

比较普通 CPU 输入和本次调用内分配的同字节数锁页暂存。计算保持同一个 BR4 LayerNorm–SiLU，沿用原 pageable CPU 返回和当前流。冻结 R1 校准包装成本。

三个合法形状通过离线 SM120 编译，六组 CPU 状态检查通过。单张 RTX 5090 的三臂公开均为 9/9，初次运行随后在第一个专项形状的状态校验阶段停止。当前没有专项计时或 CUDA 分段数据。诊断复验保留原对照和验收门槛。 [复验说明](R3-DIAGNOSTICS.md)

[初次源码](R41-task-source.zip) · [相对离线审计的 Worker 增量](R41-worker-increment.zip) · [复验源码](R41-task-source-r3.zip) · [复验增量](R41-r3-diagnostics-increment.zip) · [校验清单](SHA256SUMS)
