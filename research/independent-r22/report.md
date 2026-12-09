# 独立 Agent 算子对照 r22

以冻结 R16/R8 为基线，用一块按需分配的锁页暂存区双向转运。入端和出端各不超过 512 KiB，暂存区合计最多 1 MiB。保留原 Triton kernel、GPU 工作区和当前 stream，每次处理当前输入与参数并返回独立 pageable CPU 输出。容量、竞争或 CUDA context 不匹配时走原始路径。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `48b87aec28cf51e65c35edc68ce2f577333a3e0331d31d7035c34f7cc81cf944`。

本机 CPU 公开 9/9、附加 3/3。RTX 5060 使用 CUDA Driver 夹具和原 R8 队列，四次实际锁页调用和一次锁竞争回退均与同 cubin 的 pageable 对照逐位一致。Driver 读回确认锁页 1 MiB，实际 Torch CUDA 绑定及 RTX 5090 同卡时延另行报告。

课程额外设备工作区和锁页缓冲分别允许至 512 MiB。R22 的 1 MiB 是此对照的暂存设计容量。

同卡验证使用自行从课程官网取得的第四题公开资料，保留 `cases.json`、`check.py` 和 `reference.py` 原名。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)

## 构建与复测

在解包根目录用目标 Torch/CUDA 环境构建。两个对照共用同一 R8 队列。

```sh
build=$(mktemp -d)
nvcc -std=c++17 -arch=sm_120 -O3 --shared --cudart=shared -Xcompiler=-fPIC \
  independent-r8/queue_bridge.cu -L/usr/local/cuda/lib64/stubs -lcuda -o "$build/libp04_r8.so"
for arm in r16 r22; do
  MAX_JOBS=1 python3 -B "independent-$arm/build.py" --build-dir "$build/$arm" \
    --cuda-include /usr/local/cuda/include
  cp "$build/$arm/p04_${arm}_binding.so" "$build/libp04_r8.so" "independent-$arm/"
done
python3 -B independent-r22/compare_worker.py --public "$PUBLIC" \
  --paired independent-r19/paired.py --stages independent-r19/stages.py \
  --r16 independent-r16/submission.py --r22 independent-r22/submission.py --output results/r22.json
```

输出包含首次整调用、公开检查、逐轮三臂耗时、原生暂存命中、Driver 锁页请求和校验量。另外采集 CUDA H2D、kernel 和 D2H 活动以及实际 CUPTI 拷贝端点。

CPU 复验为 R16 与 R22 单独构建 `--cpu-fixture` 绑定。以下命令使用同一构建根目录。

```sh
for arm in r16 r22; do
  MAX_JOBS=1 python3 -B "independent-$arm/build.py" --build-dir "$build/$arm-fixture" \
    --cuda-include /usr/local/cuda/include --cpu-fixture
done
g++ -std=c++17 -O3 -shared -fPIC -pthread -I/usr/local/cuda/include \
  independent-r22/slot_probe.cpp -ldl -o "$build/slot_probe.so"
mkdir -p "$build/public-aliases"
for name in cases.json check.py reference.py; do cp "$PUBLIC/$name" "$build/public-aliases/p04__$name"; done
python3 -B independent-r22/probe.py --slot-probe "$build/slot_probe.so" \
  --fixture "$build/r22-fixture/p04_r22_fixture.so" --r16-fixture "$build/r16-fixture/p04_r16_fixture.so" \
  --binding "$build/r22/p04_r22_binding.so" --public-payload "$build/public-aliases" \
  --output r22-cpu.json
```

报告中的 RTX 5060 功能夹具固定到该本机 R8 产物的 SHA-256。发布包提供生产和诊断源码及功能回执，CUDA 二进制与课程资料从本地构建或自行取得。

增量包基于 R21 的 `source.zip`。按 `change-manifest.json` 核对基准包摘要，把 `overlay/` 文件复制到基准包解包根目录，再核对全部文件摘要。
