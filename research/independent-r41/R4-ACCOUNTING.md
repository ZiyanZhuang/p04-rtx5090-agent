# R41 锁页资源核算复验

r3 的 A0、A、B 公开正确性均为 9/9。任务在首个 D512 形状的默认流 A0 拒绝。额外 GPU 分配是 2,103,296 B，与两块 1,051,648 B 缓冲之和一致，调用后 GPU 活跃分配恢复基线。被拒绝的是旧门槛对 `allocated_bytes.peak == 0` 的要求，实际读数为 25,165,825 B。r3 没有记录调用前各项锁页统计，专项无计时或 CUPTI 数据。

本任务的 Torch 为 `2.8.0a0+5228986c39.nv25.06`。该 commit 的主机缓存分配器在重置峰值时将各桶峰值设置为当前值。查询统计不会回收已完成的流事件；待回收的旧块因此仍可能出现在当前值和重置后的峰值。`allocated_bytes.peak` 是各尺寸桶峰值之和，`reserved_bytes` 记录物理保留块的另一组统计。`allocation.allocated` 和 `allocated_bytes.allocated` 既计入新锁页请求，也计入从缓存复用的请求。 [Task 对应分配器源码](https://github.com/pytorch/pytorch/blob/5228986c39/aten/src/ATen/core/CachingHostAllocator.h#L323-L355) · [峰值复位](https://github.com/pytorch/pytorch/blob/5228986c39/c10/core/Allocator.h#L314-L342) · [Python 导出字段](https://github.com/pytorch/pytorch/blob/5228986c39/torch/csrc/cuda/Module.cpp#L623-L659)

公开集只在两组宽 LayerNorm 的 B 路径显式申请锁页输入。`4097×512` 的 BF16 输入申请下一个 8 MiB 桶，`8192×1024` 申请 16 MiB 桶。两桶共 24 MiB，与 r3 读数相差 1 B。矩阵、卷积和小 LayerNorm 均走冻结的普通路线，未显式申请 Torch 锁页输入。这解释了继承统计的来源与数值量级。r3 未逐项记录锁页分配器，额外 1 B 和精确保留构成仍待 r4 回读。 [锁页桶和缓存复用](https://github.com/pytorch/pytorch/blob/5228986c39/aten/src/ATen/core/CachingHostAllocator.h#L169-L219)

r4 保持原三臂和同一性能协议。在每次专项资格调用重置峰值后先记录一次完整锁页快照，调用后重读。A0/A 必须产生零锁页申请、零申请字节和零新增保留块，且相对本次基线的桶峰值增量为零。B 必须恰好申请一份与当前输入尺寸对应的取整锁页块。先前待回收的块能供本次复用时，B 的额外峰值可为零，申请次数、字节和 CUPTI 的实际 pinned H2D 仍须证明该路径。报告保留活动桶、缓存保留、累计申请和释放，以及实际 GPU 工作区。公共检查点、资格检查、暖测和 profiling 各自仍限制活动桶与物理保留的绝对峰值不超过 512 MiB，使基线扣减无法隐藏资源超限。 [课程第四题](https://mlsys.github.io/projects/#project-4)

Windows 和 WSL 各通过 8 项预检。新增 CPU 夹具重现 r3 的非零初始峰值、B 同尺寸桶复用、重新分配、A0 意外锁页、B 未获得锁页块、统计字段缺失和绝对上限越界。使用固定 commit 的统计语义建模，实际 Worker 的 r4 快照和 CUPTI 仍待运行。原计算、搬运、输入种子和计时协议保持不变。
