# R41 r5 统计拒绝与 r6 复验

r5 在单张 RTX 5090 上三臂均通过公开 9/9，随后在首个 D512 形状的默认流 A0 因 `pin_baseline` 停止。该调用前后的活动字节和活动峰值均为 25,165,825 B，保留峰值均为 25,165,824 B，三项都没有变化。r5 没有专项配对计时或 CUPTI 数据。

公开统计明细进一步缩小了来源。三个矩阵、三个卷积和 D128 的公开用例没有形成锁页申请。两个宽归一化分别使物理保留从零到 8 MiB，再到 24 MiB。后一步的申请数及物理段数均为二，累计申请字节与实际保留计数都为 25,165,824 B。活动字节比该值多 1 B，对应 `allocated_bytes.freed=-1`。这些读数没有显示额外的一字节物理分配。

该行为与对应 PyTorch commit 的源码一致。全量处理待完成流事件传入 `-1` 哨兵。已完成的块随后减少的是该哨兵对应的统计量，`Stat::decrease` 转回有符号整数后使 `current` 加一、`freed` 减一。这解释了回执中两项异常同时出现的方向和值。真实 Worker 的独立标量读回可能产生另一个一字节申请，该现象已单列在候选后校验观测中。 [流事件回收](https://github.com/pytorch/pytorch/blob/5228986c39/aten/src/ATen/core/CachingHostAllocator.h#L445-L452) · [锁页桶计数](https://github.com/pytorch/pytorch/blob/5228986c39/aten/src/ATen/core/CachingHostAllocator.h#L523-L531) · [有符号统计操作](https://github.com/pytorch/pytorch/blob/5228986c39/c10/core/Allocator.h#L322-L335)

r6 仅移除两组统计相互要求大小关系的条件。回执直接记录调用前后的有符号差值。每组自身的计数边界、两个独立绝对峰值的 512 MiB 上限、每臂实际锁页申请和 CUPTI 搬运证据继续作为验收依据。公开形状、算术、搬运、随机输入、轮次和物理验证流程均保留。

封存的 r5 公开统计与首个 A0 的读数在本机复验后，前后有符号差均为 −1 B，A0 申请计数仍为零。Windows 和 WSL 各通过 13 项预检，分别验证跨组倒挂能被记录、同组异常仍被拒绝，以及各组绝对限额独立有效。r6 尚未派发。
