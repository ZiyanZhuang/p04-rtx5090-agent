# 独立 Agent 算子对照 r19

以冻结 R16 为算子基线，仅在小 LayerNorm 的 C++ 入口试验一个有界工作区。形状、尺寸、设备和 CUDA context 一致且立即取得锁时可复用。其他调用按 R16 当次分配。每次复制新的 CPU 输入，读取当前 GPU 权重和偏置，并独立分配 pageable CPU 输出。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `e1ac94979cbf63a80acb65b0a80c0d832d86d8b726961b32c16d78fdd24d5f24`。

CPU 公开正确性 9/9，附加仿射及状态 3/3。RTX 5060 通过 CUDA Driver 和原 R8 队列验证 6/6 与同 kernel 新建工作区逐位一致，覆盖换参、切流、异形、跨 context 和锁竞争回退。

实测原生分配最大请求和 Driver 返回的地址范围为 1,048,831 B。Torch allocator 的峰值另计。目标 RTX 5090 的实际 PyTorch CUDA 绑定和端到端收益待同卡验证。

复现公开数学检查时，可从课程官网获取第四题公开 ZIP。将包中的 `reference.py`、`check.py` 和 `cases.json` 分别复制为 `p04__reference.py`、`p04__check.py` 和 `p04__cases.json`，再用该目录作为下方 CPU 复测的 `PUBLIC_INPUTS`。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)

## 构建与复测

在解包根目录进入目标 Worker 的 Torch 环境后，构建原 R8 桥接与两个绑定。

```sh
build=$(mktemp -d)
nvcc -std=c++17 -arch=sm_120 -O3 --shared --cudart=shared -Xcompiler=-fPIC \
  independent-r8/queue_bridge.cu -L/usr/local/cuda/lib64/stubs -lcuda -o "$build/libp04_r8.so"
for arm in r16 r19; do
  MAX_JOBS=1 python "independent-$arm/build.py" --build-dir "$build/$arm" \
    --cuda-include /usr/local/cuda/include
  cp "$build/$arm/p04_${arm}_binding.so" "$build/libp04_r8.so" "independent-$arm/"
done
python independent-r19/compare_worker.py --public "$PUBLIC_P04" \
  --paired independent-r19/paired.py --stages independent-r19/stages.py \
  --r16 independent-r16/submission.py --r19 independent-r19/submission.py \
  --local-cuda-receipt independent-r19/local-cuda-probe.json --output results/r19.json
```

将 `PUBLIC_P04` 指向自行取得的课程第四题公开目录，保留 `cases.json`、`check.py` 和 `reference.py` 原名。脚本逐形状隔离冷启动，分别记录公开顺序、三轮完整时延、CUDA 分阶段活动和内存。

CPU 复测另外用 `--cpu-fixture` 构建两个绑定，使用已有课程输入的 `p04__` 文件名副本。

```sh
for arm in r16 r19; do
  MAX_JOBS=1 python "independent-$arm/build.py" --build-dir "$build/$arm-fixture" \
    --cuda-include /usr/local/cuda/include --cpu-fixture
done
python independent-r19/probe.py --fixture "$build/r19-fixture/p04_r19_fixture.so" \
  --r16-fixture "$build/r16-fixture/p04_r16_fixture.so" --binding "$build/r19/p04_r19_binding.so" \
  --public-payload "$PUBLIC_INPUTS"
```

完整包包含 R16/R8/R19 源码、配对和阶段分析脚本、CPU 及 CUDA Driver 本机回执。课程资料及编译产物由复测者自行准备。增量包基于 R18 的 `source.zip`。按 `change-manifest.json` 把 `overlay/` 文件复制到 R18 解包根目录，按该清单核对全部文件摘要。
