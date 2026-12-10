# R41 r5 锁页统计实卡读回

RTX 5090 的三臂公开各 9/9。首个专项用例的默认流 A0，调用前后活跃桶均为 25,165,825 B，保留桶峰值均为 25,165,824 B。旧校验要求保留值至少等于活跃值，试验在暖测前停止。

公开回执记录两次锁页申请，累计大小与保留大小均为 25,165,824 B，释放字节统计为 −1。Torch 对应源码把 size_t(-1) 用作全尺寸标记，事件回收时把它用于部分统计更新。这与一字节差和负释放值吻合。 [Task 对应源码](https://github.com/pytorch/pytorch/blob/5228986c39/aten/src/ATen/core/CachingHostAllocator.h#L445-L528)

[独立快照](pin-stats-witness.json) · [三臂部分回执](r5-verified-partial.json) · [完整源码](R41-task-source-r5.zip) · [源码增量](R41-r5-schema-increment.zip) · [校验清单](R5-SHA256SUMS)
