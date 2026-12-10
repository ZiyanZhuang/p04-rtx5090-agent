# R43 首轮公开验证和锁页计数复验

首轮在同一张已核验的 RTX 5090 上，A0、A、B 分别通过公开 9/9，Torch intra-op 为 4，Triton 为 3.3.0。混合序列第一个形状通过数值及 CPU 输出所有权，同时确认 B 请求两个 2 MiB 锁页块，首次实际新增物理分段和保留峰值均为 4,194,304 B。第二个形状在第一遍混合序列触发计数校验，未进入配对暖测或 CUPTI。没有速度、搬运阶段或 2× 结论。 [首轮公开聚合](R43-INITIAL-aggregate.json)

失败时，候选的申请计数及物理分段检查已通过。被拒的活动桶峰值增量为 4,194,305 B，而两次锁页申请取整相加为 4,194,304 B。封存回执只有失败数值，未记录该调用完整的前后计数。多一字节与先前 R41 观察一致。固定 PyTorch 所用的 allocator 在处理全部完成事件时传入 `-1`，事件处理沿该值更新活动桶，统计实现允许 `freed` 减一且 `current` 加一。这个机制解释了为何活动桶的每调用差值不宜用作物理借用字节。 [完成事件遍历](https://github.com/pytorch/pytorch/blob/5228986c39/aten/src/ATen/core/CachingHostAllocator.h#L445-L452) · [活动桶更新](https://github.com/pytorch/pytorch/blob/5228986c39/aten/src/ATen/core/CachingHostAllocator.h#L523-L531) · [有符号统计操作](https://github.com/pytorch/pytorch/blob/5228986c39/c10/core/Allocator.h#L322-L335)

r2 只改一个锁页记账判定。每调用活动桶读数和有符号派生值照样记录。物理保留自身的峰值与当前值、准确的申请次数与取整字节、新物理段及字节、两个各自独立的 512 MiB 绝对峰值审计都继续验收。输入与输出路径、R41 kernel、同步、GPU 工作区、相同的公开与两流数值校验、顺序、轮次、进程边界和 CUPTI 均使用原版本。

CPU 回归用实际首个成功调用的快照和失败调用的真实差值，合成一组完整的第二次快照。旧版复现 4,194,305/4,194,304 B 拒绝。r2 保留差值原样，并继续拒绝真实申请变化、物理保留峰/当前不一致及任一绝对峰越界。Windows、WSL 各 8 项通过。增量包中的 `r2_guard.py` 以精确旧 `worker_r43.py` 字节生成新的 Worker，`test_r2_guard.py` 用本地原始文件复验。首轮源码包和回执独立保留，r2 真实 GPU 复验待运行。
