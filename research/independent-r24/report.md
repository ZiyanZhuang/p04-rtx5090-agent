# 独立 Agent 算子对照 r24

保留冻结 R16 的 Triton cubin、pageable H2D、当前参数和 CUDA stream。核验当前 context 支持映射且 stream 未处于捕获后，GPU kernel 直接写入最多 512 KiB 的映射主机缓冲。以原 stream 同步确认可读后，CPU 复制到本次新建的 pageable 输出。映射不可用或发生竞争时走原 R8。

这个实验的源码没有提供给 Qwen。

对照源码 SHA-256 为 `0d1ee78c2e2703a75aea6cf500c9fb4d21d80bb92c00e4d01cae9f47c8c29a93`。

本机 CPU 公开 9/9、附加 3/3。RTX 5060 使用 CUDA Driver 夹具实测四次同 cubin 直接写入映射区，一次争抢回退。五次均与原 R8 逐位一致。Driver 核验映射区 512 KiB，实际捕获流和外部 context 均拒绝映射。真实 Torch CUDA Worker 与 RTX 5090 时延另行报告。

同卡验证使用自行从课程官网取得的第四题公开资料，保留 `cases.json`、`check.py` 和 `reference.py` 原名。

[第四题公开资料](https://mlsys.github.io/projects/#project-4)

## 构建与复测

沿用 R23 报告中的原 R8 和 R16 构建命令。从解包根目录构建 R24，对照使用同一原 R8 二进制。 [R16/R8 构建与 CPU 夹具](../independent-r23/report.md)

```sh
build=$(mktemp -d)
MAX_JOBS=1 python3 -B independent-r24/build.py --build-dir "$build" \
  --cuda-include /usr/local/cuda/include
cp "$build/p04_r24_binding.so" "$R8_LIBRARY" independent-r24/
python3 -B independent-r24/compare_worker.py --public "$PUBLIC" \
  --paired independent-r19/paired.py --stages independent-r19/stages.py \
  --r16 independent-r16/submission.py --r24 independent-r24/submission.py --output results/r24.json
```

实测完整调用时关闭原生阶段插桩。另窗分别核对 GPU kernel 活动、pageable H2D 与独立 D2H DMA 是否出现，并记录主机入队、同步等待和复制到 pageable 输出的时间。GPU kernel 时长包括其发出的映射写入。

CPU 复验分别构建 R16 与 R24 的 `--cpu-fixture` 绑定，准备公开文件的 `p04__` 名称副本。

```sh
g++ -std=c++17 -O3 -shared -fPIC -pthread -I/usr/local/cuda/include \
  independent-r24/slot_probe.cpp -ldl -o "$build/slot_probe.so"
python3 -B independent-r24/probe.py --slot-probe "$build/slot_probe.so" \
  --fixture "$R24_FIXTURE" --r16-fixture "$R16_FIXTURE" \
  --binding "$build/p04_r24_binding.so" --public-payload "$PUBLIC_ALIASES" --output r24-cpu.json
```

本机 GPU 功能探针固定已验 R8 库摘要。课程资料及原生二进制由复测者自行取得或构建。增量包基于 R23 的 `source.zip`。按 `change-manifest.json` 核对基准包摘要，把 `overlay/` 文件复制到基准包解包根目录，再核对全部文件摘要。
