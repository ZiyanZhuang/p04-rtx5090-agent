# v2.10 验证报告

验证现场生成代码的完整 Python 模块，回传编译、数值和搬运异常，无参考变体恢复自测。独立困难集累计墙钟口径均分为 97.24，窄卷积与小 LayerNorm 的同卡配对仍有多轮低于 2×。

公开正确性 9/9、9/9、9/9。
严格加速通过 3/3 次完整公开回归。

本地独立压力检查 24/24、24/24、24/24、24/24。
逐轮代理分 97.68、97.21、97.21、97.06，均分 97.29。

变体独立验收 8/8。 原公开兼容 9/9。 Agent 决策为 `validated`。

`public` 运行耗时 1000.66 秒，现场调用模型 12 次，收到文本响应 11 次。
`variant-no-reference` 运行耗时 203.95 秒，现场调用模型 3 次，收到文本响应 2 次。

公开 Agent 流程与压力评测合计 1173.28 秒。计入压力评测的代理均分为 97.24。

包含无参考变体在内的双卡验证耗时 1412.43 秒。

无参考自写探针 7/7。

### Task 卡配对

| 用例 | 复测 | 路线 | 三轮加速比 |
| --- | ---: | --- | --- |
| matrix-public | 1 | locked_v26 | 2.567× / 2.248× / 2.644× |
| matrix-public | 1 | candidate | 1.874× / 2.764× / 2.643× |
| matrix-public | 1 | independent | 1.092× / 1.684× / 1.713× |
| matrix-narrow | 1 | locked_v26 | 2.460× / 11.946× / 4.068× |
| matrix-narrow | 1 | candidate | 2.416× / 11.097× / 4.017× |
| matrix-narrow | 1 | independent | 1.365× / 6.540× / 2.366× |
| conv-64-narrow | 1 | locked_v26 | 0.878× / 1.408× / 1.390× |
| conv-64-narrow | 1 | candidate | 0.746× / 1.213× / 1.260× |
| conv-64-narrow | 1 | independent | 1.434× / 1.616× / 1.664× |
| conv-1x1-narrow | 1 | locked_v26 | 2.154× / 1.501× / 1.687× |
| conv-1x1-narrow | 1 | candidate | 1.409× / 1.431× / 1.468× |
| conv-1x1-narrow | 1 | independent | 2.474× / 1.674× / 1.647× |
| layernorm-small | 1 | locked_v26 | 1.276× / 1.278× / 1.255× |
| layernorm-small | 1 | candidate | 1.759× / 1.234× / 1.250× |
| layernorm-small | 1 | independent | 2.407× / 1.811× / 1.837× |
| layernorm-small-wide | 1 | locked_v26 | 1.889× / 2.080× / 1.991× |
| layernorm-small-wide | 1 | candidate | 1.867× / 2.020× / 2.065× |
| layernorm-small-wide | 1 | independent | 1.484× / 1.323× / 1.268× |
| layernorm-small-wide | 2 | locked_v26 | 0.466× / 2.173× / 1.981× |
| layernorm-small-wide | 2 | candidate | 2.062× / 2.081× / 2.068× |
| layernorm-small-wide | 2 | independent | 1.221× / 1.272× / 1.244× |
| layernorm-small | 2 | locked_v26 | 1.296× / 1.273× / 1.241× |
| layernorm-small | 2 | candidate | 1.239× / 0.015× / 1.211× |
| layernorm-small | 2 | independent | 1.769× / 1.633× / 1.704× |
| conv-1x1-narrow | 2 | locked_v26 | 1.588× / 109.649× / 1.570× |
| conv-1x1-narrow | 2 | candidate | 1.429× / 104.689× / 1.396× |
| conv-1x1-narrow | 2 | independent | 1.663× / 115.797× / 1.652× |
| conv-64-narrow | 2 | locked_v26 | 1.386× / 1.404× / 1.365× |
| conv-64-narrow | 2 | candidate | 1.246× / 1.153× / 1.257× |
| conv-64-narrow | 2 | independent | 1.604× / 1.605× / 1.567× |
| matrix-narrow | 2 | locked_v26 | 2.238× / 7.470× / 2.393× |
| matrix-narrow | 2 | candidate | 2.238× / 7.241× / 2.291× |
| matrix-narrow | 2 | independent | 1.226× / 4.082× / 1.438× |
| matrix-public | 2 | locked_v26 | 38.068× / 2.663× / 0.174× |
| matrix-public | 2 | candidate | 37.972× / 2.664× / 2.636× |
| matrix-public | 2 | independent | 22.481× / 1.581× / 1.646× |

`candidate` 为 Qwen 现场产物。`independent` 和 `independent_1` 为独立 Agent 对照，`independent_2` 为第二个独立对照。所有倍数均以同卡顺序参考为分母。

代理分来自各版的本地测试面板，正式分由课程评测确定。

完整 ZIP SHA-256 为 `7b663e8e8008c642b4c038c9c5d6283a5f3a3bbd537931ef98da2aabe6954016`。
增量以 `v2.9` 为基准。新增 0，修改 5，删除 0 个文件。
