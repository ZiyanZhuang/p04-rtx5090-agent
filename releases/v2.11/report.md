# v2.11 验证报告

复用同一份现场生成的算术，对比 pageable 与锁页或输入缓冲复用路径。已完成公开、困难集和同卡配对，累计墙钟代理均分 96.22。首个验证作业在无参考变体的结果回执前结束，变体另作补跑。

公开正确性 9/9、9/9、9/9。
严格加速通过 2/3 次完整公开回归。

本地独立压力检查 24/24、24/24、24/24、24/24。
逐轮代理分 96.10、96.07、95.68、97.16，均分 96.25。

`public` 运行耗时 685.27 秒，现场调用模型 12 次，收到文本响应 11 次。

公开 Agent 流程与压力评测合计 793.15 秒。计入压力评测的代理均分为 96.22。

### Task 卡配对

| 用例 | 复测 | 路线 | 三轮加速比 |
| --- | ---: | --- | --- |
| matrix-public | 1 | locked_v26 | 2.669× / 2.400× / 30.238× |
| matrix-public | 1 | candidate | 2.586× / 2.888× / 27.880× |
| matrix-public | 1 | independent_1 | 1.904× / 0.101× / 15.465× |
| matrix-public | 1 | independent_2 | 1.221× / 1.594× / 15.181× |
| matrix-narrow | 1 | locked_v26 | 3.208× / 2.670× / 4.670× |
| matrix-narrow | 1 | candidate | 3.186× / 2.561× / 4.396× |
| matrix-narrow | 1 | independent_1 | 1.608× / 1.432× / 2.539× |
| matrix-narrow | 1 | independent_2 | 1.646× / 1.422× / 2.470× |
| conv-64-narrow | 1 | locked_v26 | 1.427× / 1.389× / 1.346× |
| conv-64-narrow | 1 | candidate | 1.442× / 1.495× / 1.421× |
| conv-64-narrow | 1 | independent_1 | 1.653× / 1.598× / 1.671× |
| conv-64-narrow | 1 | independent_2 | 1.456× / 1.413× / 1.310× |
| conv-1x1-narrow | 1 | locked_v26 | 2.106× / 1.443× / 1.548× |
| conv-1x1-narrow | 1 | candidate | 1.501× / 1.546× / 1.541× |
| conv-1x1-narrow | 1 | independent_1 | 2.352× / 1.539× / 1.669× |
| conv-1x1-narrow | 1 | independent_2 | 1.995× / 1.298× / 0.100× |
| layernorm-small | 1 | locked_v26 | 1.263× / 1.354× / 1.435× |
| layernorm-small | 1 | candidate | 1.319× / 1.422× / 1.454× |
| layernorm-small | 1 | independent_1 | 1.951× / 1.594× / 1.665× |
| layernorm-small | 1 | independent_2 | 1.884× / 1.412× / 1.461× |
| layernorm-small-wide | 1 | locked_v26 | 2.224× / 2.206× / 2.285× |
| layernorm-small-wide | 1 | candidate | 2.223× / 2.252× / 2.322× |
| layernorm-small-wide | 1 | independent_1 | 1.335× / 1.173× / 1.179× |
| layernorm-small-wide | 1 | independent_2 | 1.310× / 1.229× / 1.136× |
| layernorm-small-wide | 2 | locked_v26 | 2.256× / 2.245× / 2.378× |
| layernorm-small-wide | 2 | candidate | 2.349× / 2.183× / 2.423× |
| layernorm-small-wide | 2 | independent_1 | 1.265× / 1.184× / 1.359× |
| layernorm-small-wide | 2 | independent_2 | 1.223× / 1.240× / 1.490× |
| layernorm-small | 2 | locked_v26 | 1.389× / 1.423× / 1.420× |
| layernorm-small | 2 | candidate | 1.349× / 1.443× / 1.431× |
| layernorm-small | 2 | independent_1 | 1.591× / 1.596× / 1.707× |
| layernorm-small | 2 | independent_2 | 1.481× / 1.428× / 1.426× |
| conv-1x1-narrow | 2 | locked_v26 | 1.637× / 1.597× / 1.619× |
| conv-1x1-narrow | 2 | candidate | 1.545× / 1.571× / 1.477× |
| conv-1x1-narrow | 2 | independent_1 | 1.583× / 1.725× / 1.620× |
| conv-1x1-narrow | 2 | independent_2 | 1.427× / 1.428× / 1.355× |
| conv-64-narrow | 2 | locked_v26 | 1.304× / 1.222× / 1.247× |
| conv-64-narrow | 2 | candidate | 1.496× / 1.416× / 1.352× |
| conv-64-narrow | 2 | independent_1 | 1.632× / 1.608× / 1.607× |
| conv-64-narrow | 2 | independent_2 | 1.342× / 1.287× / 1.319× |
| matrix-narrow | 2 | locked_v26 | 2.545× / 2.536× / 2.486× |
| matrix-narrow | 2 | candidate | 2.392× / 2.380× / 2.376× |
| matrix-narrow | 2 | independent_1 | 0.260× / 1.343× / 1.314× |
| matrix-narrow | 2 | independent_2 | 1.368× / 1.296× / 1.293× |
| matrix-public | 2 | locked_v26 | 2.974× / 2.939× / 3.302× |
| matrix-public | 2 | candidate | 2.784× / 2.223× / 3.065× |
| matrix-public | 2 | independent_1 | 1.422× / 1.434× / 1.589× |
| matrix-public | 2 | independent_2 | 1.496× / 1.391× / 1.543× |

`candidate` 为 Qwen 现场产物。`independent` 和 `independent_1` 为独立 Agent 对照，`independent_2` 为第二个独立对照。所有倍数均以同卡顺序参考为分母。

代理分来自各版的本地测试面板，正式分由课程评测确定。

完整 ZIP SHA-256 为 `24ed940c6ab05cb39952023b2200e11ff93cb7f10a816ee3cb6f9f9e40671ee2`。
增量以 `v2.10` 为基准。新增 0，修改 3，删除 0 个文件。
