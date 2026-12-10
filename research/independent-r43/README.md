# R43 宽 LayerNorm D2H 暂存对照

R41 已实测锁页输入后，三个宽形状剩余 pageable D2H 主机 API 中位数约 75–140 µs。R43 固定该锁页入口、整个 R1 BR4 LayerNorm kernel、当前流、BF16 字节和 GPU 工作区。A0 是 R41 B 的原始 `.to('cpu')` 输出校准。A 与 B 都先分配本次独立普通 CPU 结果，并调用相同阻塞 Torch `copy_`。A 直接以普通结果为目标，B D2H 至本次锁页缓冲再做一次普通 CPU 拷贝。Pinned 输入、结果缓冲和设备输入输出均按调用生存，计时完整覆盖分配和拷贝。公开域以外或原 R41 家族不匹配时沿用原 R1 调用。 [固定 Torch copy_ 实现](https://github.com/pytorch/pytorch/blob/5228986c39/aten/src/ATen/native/cuda/Copy.cu#L378-L398) [固定同步实现](https://github.com/pytorch/pytorch/blob/5228986c39/c10/cuda/CUDAFunctions.h#L70-L90)

公开九项对三臂分别验证；三个研究形状 1027×512、1533×512、1031×1024 单独选新种子。每个形状需要两流同址换输入及仿射、官方 BF16 数值和跨臂逐位相等、普通 CPU 独立输出与旧输出保留、SM120 同 cubin/grid/128 线程和相同显存请求。三轮参考/A0/A/B 同流轮转并记录 cgroup 计数。独立采样七窗观察同一次 H2D、kernel、D2H、Torch Runtime 关联及内部流同步，并给出 CPU 暂存与真正 DMA 的相对时间。保留跨时钟边缘的有符号差。全程同一物理卡，比较以对应三轮端到端 B−A 为准。一个阶段的降低无法单独证明收益。

公开、混合序列、每个形状的暖计时及状态/采样各由独立子进程顺序运行。这样每套匹配 A/B 共享同一进程，并避免将旧实验见到的 `allocated_bytes.current` 累积异常误当成物理锁页峰值。每进程保留初始计数、处理后原始活动桶峰值与保留峰值，两项都保持 512 MiB 上限。针对每次候选验证 A0/A 一项输入 lease、B 两项同尺寸 lease，并区分真正新增的物理段，数值核对的单字节请求单列。混合序列在同一进程将三个研究形状和两个公开大形状循环三遍，用 live 仿射和不同数据覆盖 2/4/8/16 MiB 四个分配桶，保留各形状上一轮普通 CPU 输出及每次两类统计。这个小序列检验尺寸交替时锁页池的实际保留，长作业存储上限需要更长实验支撑。

所有应用证据通过现有 R41 分片 stdout 链路回传。已发布公开夹具由其固定摘要读取，工作文件在 Task `/tmp`，无 AFS 写入。冻结启动计划支持启动后在同一套参数下依次 `receive` 和 `confirm`。平台状态和全部应用门槛同时通过才有实测结果。

`test_local.py` 的 CPU 检查覆盖原 ingress、kernel 的 AST 一致性，签名与物理上限、八子进程聚合、CUPTI 方向、同步与重复注解。完整包保留固定基线、阶段工具、源码和本机测试。解包后执行 `python -B -m unittest discover -s independent-r43/gpu-study -p test_local.py`。跑独立阶段需提供 `public/cases.json`、`public/check.py`、`public/reference.py`，各文件摘要已写入 `PREFLIGHT.json`。真实测量用 Torch `2.8.0a0+5228986c39.nv25.06`、Triton 3.3.0 和一个 RTX 5090 的设备 UUID，设置 `OMP_NUM_THREADS=4` 与 `MKL_NUM_THREADS=4`；阶段脚本命令为 `python -B independent-r43/gpu-study/worker_r43.py --phase PHASE --case LABEL --inputs ROOT --output PATH`。`public` 与 `mixed` 用标签 `all`，`warm` 和 `state-profile` 用预检中相应的 case ID。研究路径是独立评测器对照，没有外部提交。
