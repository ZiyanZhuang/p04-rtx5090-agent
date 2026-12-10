# R41 r4 在锁页统计字段检查时退出

首轮 r4 的回执绑定了源、公共输入和实际环境。它在 RTX 5090、Triton 3.3.0、Torch `2.8.0a0+5228986c39.nv25.06` 和四个 Torch CPU 线程下进入 `public`，随后在锁页统计采样中以 `pin_stats_schema` 退出。原脚本在九个公开用例全部执行后才写下一条检查点，因此空 `public` 和 `cases` 只说明没有公开正确性或专项结果被保存。这份回执无法区分初始采样与任一公开用例后的采样，也无法指出哪个字段不符合条件。

`host_memory_stats()` 的上游历史存在字面同名、含义不同的字段。对应 commit 的 C++ 导出使用 `allocation`、`allocated_bytes`、`segment` 和 `reserved_bytes` 四组键，前两组是当前及待回收请求，后两组是物理保留池。较新的公开接口使用 `active_requests`、`active_bytes` 表示前两组，用 `allocations`、`allocated_bytes` 表示后两组。`allocated_bytes` 的同名不能作为语义落点的证据。NVIDIA 25.06 的发布说明只声明构建基于该 commit。 [早期原始 C++ 导出](https://github.com/pytorch/pytorch/blob/5228986c39/torch/csrc/cuda/Module.cpp#L623-L661) · [较新的统计文档](https://docs.pytorch.org/docs/2.15/generated/torch.cuda.memory.host_memory_stats.html) · [NVIDIA 25.06 发布说明](https://docs.nvidia.com/deeplearning/frameworks/pytorch-release-notes/rel-25-06.html)

同一构建的真实 Worker 短探针取得七个完整统计快照。28 个返回字段中的 18 个原关注字段各次均存在并满足整数、非负要求。这七个快照全部通过原 r4 核算层，故它们不支持更换字段映射。直接申请 1,051,648 B 记为一个 2,097,152 B 锁页块。同尺寸热复用新增一次申请和 2,097,152 B 活动申请字节，未增长物理池。探针的非阻塞搬运和 GPU 标量读回组合还观测到一个 1 B 申请。完成时请求数显示为零，而字节统计尚计 2,097,153 B，进一步提示应观察请求、暂未回收和物理保留的分项变化。

r5 在初始采样、每个公开用例启动和每个公开用例后的采样前保存阶段与序号。八个实际用于计数和峰值的字段仍必须是非负整数。其他字段的原始带符号整数保留，缺失或类型不符用固定状态标记。状态验证将兼容性比较可能产生的一字节分配单列在候选调用采样之后，A0/A 零申请和 B 恰好一个正确尺寸申请的条件仍对候选调用本身有效。真实 pageable/pinned CUPTI 活动及独立 512 MiB 上限保持。

Windows 和 WSL 各通过 11 项预检。覆盖真实单卡探针统计的离线回放、公开采样序号、不传播原始错误文本、带符号辅助字段、严格保留计量字段校验，以及 1 B 校验器分配归因。r4 源码包、启动计划和回执独立保留，r5 尚无新的 GPU 正确性和性能结果。
