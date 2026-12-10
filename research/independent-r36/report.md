# 独立 Agent 算子对照 r36

冻结 R16 的 3×3 算术在三个形状各编译出 2 warp 和 4 warp 的 SM120 cubin。64×64 和高输入通道矩形的每 CTA 未取整寄存器量下降 30%，小面积满输出通道用例升约 24%。共享内存相同，所有离线样本无 spill。

这个实验的源码没有提供给 Qwen。

SM120 编译审计源码 SHA-256 为 `29be74ce80e947c6449a5a0dbd05596ca3054acc9625c321670d6e3840d655c9`。

解包后运行 `CUDA_VISIBLE_DEVICES= python3 -B independent-r36/audit.py --cuobjdump "$CUOBJDUMP" --output "$REPORT"`。Windows 与 WSL 各通过三项 CPU 回归。两种 cubin 分别要求 64 和 128 线程，原 R8 只发射 128 线程。离线结果以及待验证的三臂发射要求随包附上。下一步若实测，使用原核原队列、原核新队列和新核新队列。
