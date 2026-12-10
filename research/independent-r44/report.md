# R44 · 窄 3×3 的 H2D 单侧暂存

在冻结 R16 的 3×3 卷积入口中，A 用原 pageable CPU 张量，B 在当前调用分配一份最多 **256 KiB** 的锁页输入、复制当前输入，再把这份张量交给同一个原生 `enqueue`。两路使用相同的 cubin、设备工作区、权重和偏置、当前 CUDA 流，以及普通 pageable D2H 和就绪 CPU 返回。锁页张量只从当次分配活到流同步返回。原始形状、dtype、设备、对齐、资源和 CUDA 检查仍由冻结 R16 入口处理，已锁页或超 256 KiB 的输入沿用原来源。

此前 R21 在此卷积测得 H2D 主机 API 中位 26.952 µs、独立窗口中的 H2D DMA 中位 5.824 µs。R22 双向暂存三轮变慢，R23 输出侧锁页收益混合。R34 保留 pageable 输入并只换 H2D API，未形成稳定收益。R41 的单侧输入暂存仅验证较大的 LayerNorm。这些结果支持在该窄卷积只改变 H2D 来源，端到端收益仍需实测。 [R21](../independent-r21/gpu-validation.md) · [R22](../independent-r22/gpu-validation.md) · [R23](../independent-r23/gpu-validation.md) · [R34](../independent-r34/gpu-validation.md) · [R41](../independent-r41/R6-RESULTS.md)

| 用例，Cin32 → Cout8 | 输入 | 输出 | 验证 |
| --- | ---: | ---: | --- |
| 64×64 | 256 KiB | 64 KiB | 双流、三轮暖测、物理 H2D/D2H |
| 32×124 | 248 KiB | 62 KiB | 双流、三轮暖测、物理 H2D/D2H |
| 65×64 | 260 KiB | 65 KiB | 双流，确认 B 走 pageable 回退 |

数值门槛为两臂均公开 9/9。专项验证使用两个不同 CUDA 流、同址换输入与参数、实测同一个 CUfunction、两臂输出 BF16 逐位一致，且普通 CPU 输出的所有权独立。计时采用官方公开 `check.benchmark` 的 host-to-host 口径，参考、A、B 轮换三轮，每臂每轮 5 次预热和 5 次测量。端到端测量包含当次锁页分配、CPU 暂存、设备端分配、搬运、卷积及全部同步。对两个范围内形状分别为每臂采集 7 个额外 CUPTI 窗口，核对真实 H2D/D2H 的内存类别、字节数和 CUDA API correlation，并区分 CPU 暂存、设备复制、kernel 和流同步。独立阶段的中位数不可直接相加解释暖测节省。

Windows 与 WSL 各通过 3 项 CPU 测试。测试覆盖 256 KiB 边界迁移、真实 ABI 参数保留的模拟验证，CUPTI 合成帧的实际类别、字节数与 CPU 暂存门槛，以及只生成单卡启动计划。实际公开正确性、物理路径和完整时延仍待真卡回执。

## 源码复测

从解包后的根目录开始，在 Torch `2.8.0a0+5228986c39.nv25.06`、Triton 3.3.0 和 CUDA 12.9 的单 RTX 5090 环境中构建。通过 `P04_PUBLIC` 提供课程公开 `check.py`、`reference.py` 和 `cases.json`。路径也接受 `p04__` 前缀，Worker 会核验摘要。

```sh
nvcc -std=c++17 -arch=sm_120 -O3 --shared -Xcompiler=-fPIC --cudart=shared \
  independent-r8/queue_bridge.cu -L/usr/local/cuda/lib64/stubs -lcuda \
  -o independent-r16/libp04_r8.so
build=$(mktemp -d)
MAX_JOBS=2 python3 -B independent-r16/build.py --build-dir "$build" \
  --cuda-include /usr/local/cuda/include
cp "$build/p04_r16_binding.so" independent-r16/
mkdir "$build/public"
cp "$P04_PUBLIC"/*.py "$P04_PUBLIC"/*.json "$build/public/"
cp stages.py paired.py "$build/"
OMP_NUM_THREADS=4 python3 -B independent-r44/gpu_worker.py \
  --inputs "$build" --output "$build/r44-result.json"
```

完整包包含真实运行布局所需的辅助源码。增量以 R42 r2 `source.zip` 为基准，按 `change-manifest.json` 校验前版 ZIP，删除清单中的文件再应用 `overlay/`。 [课程第四题](https://mlsys.github.io/projects/#project-4)
