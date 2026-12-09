# 第四题 Qwen4 Agent 提交包

**v2.2 探针校准。** 变体探针将计算参考值的张量放到同一设备。实际数据包明确指定完整参考实现时，先用该参考校准探针。

**v2.1 探针修订。** 变体探针使用题面容差核验参考值，跨调用的输出稳定性则与保存的候选输出快照精确比较。

**v2 契约兼容修订。** 只有在收到的题面与数据包等于已核验的公开 P04 规格时，才启用三算子专用搬运和选型。收到不同规格时，Agent 从实收数据生成完整实现并检查声明的导出；自测探针允许 copy，首轮失效可重写一次。变体缺少可用探针时，回执记录为部分通过。

本包提供 Agent 源码、课程启动入口及模型依赖配置。Agent 接收课程注入的题面和数据
清单，在第一张 RTX 5090 上离线运行 Qwen4，现场生成计算实现并通过
`COURSE_TASK_EXEC` 在第二张 RTX 5090 上验证。交付物由本次运行写入
`COURSE_OUTPUT_DIR/final/`。 [课程第四题](https://mlsys.github.io/projects/#project-4)

## 提交前准备

1. 将此包解压到队友有权上传且评测端可读取的 AFS 目录。提交 Folder 选择
   `launch.sh` 所在的这一层。用 Linux 解包，或在上传前执行 `chmod +x launch.sh`。
2. 选择一个有权写入的模型目录。整个模型约 32.9 GB，此外需要空间存放 CUDA 运行库
   和临时解压文件。在联网的 Linux x86-64 准备环境中运行以下命令，先把
   `MODEL_DIR` 和 `ARCHIVE_DIR` 换成自己的实际路径。需要 Python 3.12、
   Hugging Face CLI 和 curl。若在其他机器下载，复制至相应目录后直接运行最后一条。

```bash
MODEL_DIR=/your/authorized/models/qwen4-q4-k-m
ARCHIVE_DIR=/your/authorized/downloads
mkdir -p "$MODEL_DIR" "$ARCHIVE_DIR"

hf download ggml-org/Qwen4-35B-A3B-GGUF \
  --revision a13293c9b6e09d4a3d767b3f5cad8e0b8491eb11 \
  --include 'Qwen4-35B-A3B-Q4_K_M-*.gguf' --local-dir "$MODEL_DIR"

RELEASE=https://github.com/ggml-org/llama.cpp/releases/download/b13098
for archive in llama-b13098-bin-ubuntu-cuda-12.8-x64.tar.gz \
               cudart-llama-b13098-bin-ubuntu-cuda-12.8-x64.tar.gz; do
  curl --fail --location --output "$ARCHIVE_DIR/$archive" "$RELEASE/$archive"
done

python3 prepare_model.py "$MODEL_DIR" "$ARCHIVE_DIR"
```

准备脚本逐个核对模型和官方运行时压缩包的大小及 SHA-256，生成 Agent 所需配置。
部署后保留 `MODEL_DIR` 和同级 `llama-b13098-cuda12` 目录。在已按本包配置完成的
环境中，可以用 `python3 prepare_model.py "$MODEL_DIR"` 重新检查模型与目录配置。
[模型文件](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF) ·
[llama.cpp 发布页](https://github.com/ggml-org/llama.cpp/releases/tag/b13098)

3. 提交选第四题和 RTX 5090。Model 填模型目录，Folder 填 Agent 目录。
   用有提交资格的账号填写表单。评测时从本地模型加载，模型服务绑定回环地址。
   Qwen4 GGUF 路径使用 Python 标准库，Task 卡使用课程镜像提供的 Torch、
   Triton 和 CUDA。

课程启动入口如下，题面和数据清单路径由评测端注入。

```bash
bash launch.sh --task-file "$TASK_FILE" --dataset-manifest "$DATASET_MANIFEST" --model-path "$MODEL_DIR"
```

入口默认设置 5,200 个生成 token，与验证配置一致。验收 `agent-decision.json`
和 `COURSE_OUTPUT_DIR/final/` 可追踪实际运行时生成内容。
提交前可在 Linux 解包目录运行 `sha256sum -c SHA256SUMS` 校验交付文件。

**v2.3 现场选型。** 分别对三类算子做开发计时，比较有界锁页、pageable 搬运和混合路径。GPU 算术由 Agent 读题后生成，按公开正确性、资源峰值和实测选择方案。

**v2.4 窄卷积和小 LayerNorm。** Agent 针对这两类小算子分别现场生成专用算术，并比较更改搬运策略后的收益。资源、公开正确性与全程计时继续参与选型。

**v2.5 生成后重试。** 三类定向候选的编译、数值和设备错误可反馈给模型重写一次。直接搬运候选把上传与算术排入同一流，在返回就绪 CPU 输出时完成同步。

**v2.6 有界资源。** 公共题的 GPU 调优候选由有界搬运层调用现场生成的 CUDA 算术。需退回独立逻辑时，使用 pageable 缓冲及有界分块。
