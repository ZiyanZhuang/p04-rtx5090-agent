# 独立 Agent 算子对照 r23

冻结 R16/R8 的 H2D、Triton kernel、GPU 工作区、当前参数和 stream。仍从本次 pageable CPU 输入传输。D2H 写入一块最多 512 KiB 的锁页暂存，原有同步成功后复制到本次新建的 pageable CPU 输出。容量、争抢或 CUDA context 不符合约束时走原始路径。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `556febe4890855905eb169d4e33e41e1e78cd90d5acd15c980493321032cb92a`。

本机 CPU 公开 9/9、附加 3/3。RTX 5060 用实际 CUDA Driver 和原 R8 队列验证四次 D2H 锁页及一次竞争回退，五次均与同 cubin 的 pageable 对照逐位一致。Driver 核验两个传输端点和 512 KiB 锁页请求。真实 Torch CUDA Worker 结果和时延另行报告。

512 KiB 是 R23 试验的槽容量。课程对额外设备工作区和锁页缓冲分别设 512 MiB 上限。

同卡验证使用自行从课程官网取得的第四题公开资料，保留 `cases.json`、`check.py` 和 `reference.py` 原名。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)

## 构建与复测

在解包根目录用目标 Torch/CUDA 环境构建。构建器校验冻结 R16/R8 及复用的 R19 context 和 R22 锁页组件。

```sh
build=$(mktemp -d)
nvcc -std=c++17 -arch=sm_120 -O3 --shared --cudart=shared -Xcompiler=-fPIC \
  independent-r8/queue_bridge.cu -L/usr/local/cuda/lib64/stubs -lcuda -o "$build/libp04_r8.so"
for arm in r16 r23; do
  MAX_JOBS=1 python3 -B "independent-$arm/build.py" --build-dir "$build/$arm" \
    --cuda-include /usr/local/cuda/include
  cp "$build/$arm/p04_${arm}_binding.so" "$build/libp04_r8.so" "independent-$arm/"
done
python3 -B independent-r23/compare_worker.py --public "$PUBLIC" \
  --paired independent-r19/paired.py --stages independent-r19/stages.py \
  --r16 independent-r16/submission.py --r23 independent-r23/submission.py --output results/r23.json
```

同卡结果记录首调、公开检查、三轮耗时、新输入及当前参数。CUDA 活动另行采集，逐方向核验实际 pageable H2D 与 pinned D2H。CPU 复测在相同的构建和公开资料布局下使用 `independent-r23/probe.py`。

```sh
for arm in r16 r23; do
  MAX_JOBS=1 python3 -B "independent-$arm/build.py" --build-dir "$build/$arm-fixture" \
    --cuda-include /usr/local/cuda/include --cpu-fixture
done
g++ -std=c++17 -O3 -shared -fPIC -pthread -I/usr/local/cuda/include \
  independent-r23/slot_probe.cpp -ldl -o "$build/slot_probe.so"
mkdir -p "$build/public-aliases"
for name in cases.json check.py reference.py; do cp "$PUBLIC/$name" "$build/public-aliases/p04__$name"; done
python3 -B independent-r23/probe.py --slot-probe "$build/slot_probe.so" \
  --fixture "$build/r23-fixture/p04_r23_fixture.so" --r16-fixture "$build/r16-fixture/p04_r16_fixture.so" \
  --binding "$build/r23/p04_r23_binding.so" --public-payload "$build/public-aliases" \
  --output r23-cpu.json
```

RTX 5060 功能夹具可用 `probe.py --r8-library` 重跑，它会核验该本机 R8 共享库的摘要。生产二进制须在复测环境构建，课程公开资料由复测者自行取得。

增量包基于 R22 的 `source.zip`。按 `change-manifest.json` 核对基准包摘要，把 `overlay/` 文件复制到基准包解包根目录，再核对全部文件摘要。
