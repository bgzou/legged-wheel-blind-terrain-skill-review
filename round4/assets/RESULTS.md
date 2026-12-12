# ROUND4 运行与判门报告

更新：2026-12-12T16:25:57+08:00。完整证据在服务器独立仓库；本报告不用训练reward验收。

## 当前能力M1 · PASS

Run `round3_F2_envelope_800`，状态completed，2048env，seed601，本目录已记录400更新，参数{'actor': 300960, 'critic': 396289, 'total': 697249}。
PPO循环489.0903645846993s，采样整卡峰值3775.0MiB；启动2026-12-12T14:15:27.764607+08:00，结束2026-12-12T14:23:59.836594+08:00。
训练源码HEAD `b22858e30d67c2f4ecef83b713adfc11634e0cd5`，配置SHA `fe8bc4fe16f21bc7dc17976ec21b30a9c1fcc7b74c7ceb783a72e7770a942c99`。恢复源 `outputs/checkpoints/round3_F2_envelope/model_399.pt`。

本目录是后400更新，前400在round3_F2_envelope/；合计800更新，本棒只正式复测/封包。

评测耗时100.0s，checkpoint `outputs/checkpoints/round3_F2_envelope_800/model_799.pt`，SHA `4347178ea9045bbb8f302d2ba83e140175629312328cdf29f55f7d4f15d67576`。
证据 `outputs/evidence/M1_round4_fidelity/`，逐文件清单 `SHA256SUMS.txt`。

| 地形 | 完成/48 | 物理失败 | cap(s) | stall(s) |
|---|---:|---:|---:|---:|
| flat | 48/48 | 0 | 19.86 | 0.16 |

| 原门 | 实测 | 判定 |
|---|---:|---|
| no_failure_rate | 1.0 | PASS |
| vx_rmse | 0.03724933788180351 | PASS |
| vy_rmse | 0.05568856745958328 | PASS |
| wz_rmse | 0.1250690370798111 | PASS |
| zero_drift | True | PASS |

flat完成定义是无失败；零速漂移单独保留原门。非平地是出口稳定完成，不以无摔替代通关。

## E0 新能力、旧课程/奖励 · FAIL

Run `round4_M2_envelope`，状态completed，2048env，seed601，本目录已记录400更新，参数{'actor': 300960, 'critic': 396289, 'total': 697249}。
PPO循环799.1832459871657s，采样整卡峰值4345.0MiB；启动2026-12-12T14:46:03.300970+08:00，结束2026-12-12T14:59:49.544298+08:00。
训练源码HEAD `a7b1a9a99900f5a53b9470f762baaae53833d73d`，配置SHA `19eaf70a35d534a91d0cc2c4b317e5dca274e1b33d271b8e42791bf09c620345`。恢复源 `outputs/checkpoints/round3_F2_envelope_800/model_799.pt`。

课程末值：`{"mean_level": 0.24072265625, "frozen_cells": 0, "closed_windows": 121, "up": 929, "down": 10207}`。

评测耗时443.0s，checkpoint `outputs/checkpoints/round4_M2_envelope/model_399.pt`，SHA `ad50dc37d124bdb7b0f247553145c2d4e84ca8c2b98b2b58361e6c61e9726f79`。
证据 `outputs/evidence/M2_round4_envelope/`，逐文件清单 `SHA256SUMS.txt`。

| 地形 | 完成/48 | 物理失败 | cap(s) | stall(s) |
|---|---:|---:|---:|---:|
| flat | 48/48 | 0 | 19.50 | 0.70 |
| random_rough | 48/48 | 0 | 9.98 | 0.34 |
| boxes | 0/48 | 4 | 17.28 | 14.02 |
| slope_up | 0/48 | 0 | 14.98 | 0.06 |
| slope_down | 48/48 | 0 | 12.08 | 0.06 |

| 原门 | 实测 | 判定 |
|---|---:|---|
| flat_no_failure_rate | 1.0 | PASS |
| flat_vx_rmse | 0.06421651691198349 | PASS |
| flat_vy_rmse | 0.060017433017492294 | PASS |
| flat_wz_rmse | 0.13905026018619537 | PASS |
| flat_zero_drift | False | FAIL |
| random_rough_success | 1.0 | PASS |
| random_rough_velocity | 0.111786387860775 | PASS |
| random_rough_cap | 9.98 | FAIL |
| random_rough_stall | 0.34 | PASS |
| boxes_success | 0.0 | FAIL |
| boxes_velocity | 0.2579467296600342 | FAIL |
| boxes_cap | 17.28 | FAIL |
| boxes_stall | 14.02 | FAIL |
| slope_up_success | 0.0 | FAIL |
| slope_up_velocity | 0.08178635686635971 | PASS |
| slope_up_cap | 14.98 | FAIL |
| slope_up_stall | 0.06 | PASS |
| slope_down_success | 1.0 | PASS |
| slope_down_velocity | 0.10988090932369232 | PASS |
| slope_down_cap | 12.08 | FAIL |
| slope_down_stall | 0.06 | PASS |

flat完成定义是无失败；零速漂移单独保留原门。非平地是出口稳定完成，不以无摔替代通关。

## E1 窗口课程V2、奖励不改 · FAIL

Run `round4_M2_windowV2`，状态completed，2048env，seed601，本目录已记录400更新，参数{'actor': 300960, 'critic': 396289, 'total': 697249}。
PPO循环764.9411417329684s，采样整卡峰值4345.0MiB；启动2026-12-12T15:20:05.139762+08:00，结束2026-12-12T15:33:17.374912+08:00。
训练源码HEAD `d38a99a4d7e9f8a7c7ec118a3623ac0761e249da`，配置SHA `a7c5b55f97263855c741ae5026a39d433a5af73e8db29c1805caa3b3d31f4261`。恢复源 `outputs/checkpoints/round3_F2_envelope_800/model_799.pt`。

课程末值：`{"mean_level": 1.396484375, "frozen_cells": 0, "closed_windows": 115, "up": 713, "down": 0}`。

评测耗时411.0s，checkpoint `outputs/checkpoints/round4_M2_windowV2/model_399.pt`，SHA `8cc9146c67e5a89cbc7949f5258a24e8bce2a7840f5069b4bb3f79fec8cdcaab`。
证据 `outputs/evidence/M2_round4_windowV2/`，逐文件清单 `SHA256SUMS.txt`。

| 地形 | 完成/48 | 物理失败 | cap(s) | stall(s) |
|---|---:|---:|---:|---:|
| flat | 48/48 | 0 | 19.66 | 1.64 |
| random_rough | 32/48 | 15 | 9.00 | 0.94 |
| boxes | 1/48 | 3 | 13.98 | 2.02 |
| slope_up | 9/48 | 0 | 15.36 | 0.08 |
| slope_down | 43/48 | 0 | 14.58 | 0.08 |

| 原门 | 实测 | 判定 |
|---|---:|---|
| flat_no_failure_rate | 1.0 | PASS |
| flat_vx_rmse | 0.05751075595617294 | PASS |
| flat_vy_rmse | 0.060595352202653885 | PASS |
| flat_wz_rmse | 0.14367146790027618 | PASS |
| flat_zero_drift | True | PASS |
| random_rough_success | 0.6666666666666666 | FAIL |
| random_rough_velocity | 0.12945964932441711 | PASS |
| random_rough_cap | 9.0 | FAIL |
| random_rough_stall | 0.9400000000000001 | PASS |
| boxes_success | 0.020833333333333332 | FAIL |
| boxes_velocity | 0.23513230681419373 | PASS |
| boxes_cap | 13.98 | FAIL |
| boxes_stall | 2.02 | FAIL |
| slope_up_success | 0.1875 | FAIL |
| slope_up_velocity | 0.06751931458711624 | PASS |
| slope_up_cap | 15.36 | FAIL |
| slope_up_stall | 0.08 | PASS |
| slope_down_success | 0.8958333333333334 | PASS |
| slope_down_velocity | 0.10017009824514389 | PASS |
| slope_down_cap | 14.58 | FAIL |
| slope_down_stall | 0.08 | PASS |

flat完成定义是无失败；零速漂移单独保留原门。非平地是出口稳定完成，不以无摔替代通关。

## E1课程方案总800更新 · FAIL

Run `round4_M2_windowV2_800`，状态completed，4096env，seed601，本目录已记录400更新，参数{'actor': 300960, 'critic': 396289, 'total': 697249}。
PPO循环905.4186249491759s，采样整卡峰值5411.0MiB；启动2026-12-12T15:48:41.365206+08:00，结束2026-12-12T16:04:27.125005+08:00。
训练源码HEAD `7f697803a87802b8bd31f3236d6bcd940fb98428`，配置SHA `7056d52ab4a78ec731918d5595dcb8d8cabb58eee0d9d04dca4b9c0d2ef3afdf`。恢复源 `outputs/checkpoints/round4_M2_windowV2/model_399.pt`。

当前方案前400@2048、后400@4096，合计800更新/58,982,400 env-steps；继承窗口统计与PPO状态、重置物理episode。恢复记录：`{"old_envs": 2048, "new_envs": 4096, "column_preserved": true, "old_types_derived_from_importer_rule": true, "pending_before_reset": 111, "level_histogram_before_reset": [893, 1356, 1176, 671, 0, 0, 0, 0, 0, 0], "window_count_restored": 115, "snapshot_sha256": "a0033ca58d7b67e264253b86475612cf82f6f1468546c5de907ba220b5ece4bd"}`。

课程末值：`{"mean_level": 1.593017578125, "frozen_cells": 44, "closed_windows": 389, "up": 1517, "down": 0}`。

评测耗时408.1s，checkpoint `outputs/checkpoints/round4_M2_windowV2_800/model_799.pt`，SHA `30b4027c9136ba07d667371fe3b74b709014dfaf08bed667595cf14563a3a04b`。
证据 `outputs/evidence/M2_round4_windowV2_800/`，逐文件清单 `SHA256SUMS.txt`。

| 地形 | 完成/48 | 物理失败 | cap(s) | stall(s) |
|---|---:|---:|---:|---:|
| flat | 48/48 | 0 | 19.98 | 1.40 |
| random_rough | 40/48 | 8 | 0.74 | 0.66 |
| boxes | 0/48 | 6 | 14.16 | 13.30 |
| slope_up | 0/48 | 0 | 0.00 | 0.00 |
| slope_down | 48/48 | 0 | 0.00 | 0.00 |

| 原门 | 实测 | 判定 |
|---|---:|---|
| flat_no_failure_rate | 1.0 | PASS |
| flat_vx_rmse | 0.05338931083679199 | PASS |
| flat_vy_rmse | 0.05977591872215271 | PASS |
| flat_wz_rmse | 0.17068928480148315 | FAIL |
| flat_zero_drift | True | PASS |
| random_rough_success | 0.8333333333333334 | PASS |
| random_rough_velocity | 0.12332972139120102 | PASS |
| random_rough_cap | 0.74 | PASS |
| random_rough_stall | 0.66 | PASS |
| boxes_success | 0.0 | FAIL |
| boxes_velocity | 0.23692235350608826 | PASS |
| boxes_cap | 14.16 | FAIL |
| boxes_stall | 13.3 | FAIL |
| slope_up_success | 0.0 | FAIL |
| slope_up_velocity | 0.09169551730155945 | PASS |
| slope_up_cap | 0.0 | PASS |
| slope_up_stall | 0.0 | PASS |
| slope_down_success | 1.0 | PASS |
| slope_down_velocity | 0.06660861521959305 | PASS |
| slope_down_cap | 0.0 | PASS |
| slope_down_stall | 0.0 | PASS |

flat完成定义是无失败；零速漂移单独保留原门。非平地是出口稳定完成，不以无摔替代通关。

## 资源效率

独立4096env真实PPO100更新，容量PASS=True，峰值5413.0MiB。
去前10更新：2048 25783 vs4096 40299 env-steps/s；吞吐比1.563。
样本吞吐不是收敛速度；当前课程对照仍2048，不混入环境数变量。性能checkpoint不可作技能best。
宿主显示128线程，容器CPU实际约14核；评测5路调度对照整批墙钟，协议/种子/门不改。

同原协议两批评测：3路443.0s，5路411.0s，观察到墙钟缩短7.2%；checkpoint不同，属于工程观察，不能作严格同策略A/B。后续保留5路。

## 实现、归档与限制

新课程先经17个CPU窗口逻辑测试、2个torch队列接线测试；冻结可解锁、高失败守卫先于升级、整格决策在各自reset迁移、顶部夹紧均有覆盖。IsaacLab安装目录未改。
排除指令路程<1.5m的episode仍按DSH提案；被排除的物理失败另行计数，不能用合格窗口失败率代表全部episode。课程连续stall未采集，log为null；正式heldout stall不变。
旧课程窗口只有均值，未伪造逐episode精确反事实重放。E0与E1难度覆盖不同，是完整课程组织对照。
根目录七个当前入口，175文件归档并逐项核对原SHA；路径映射见docs/FILE-MOVES-2026-12-12.csv。Codex/DSH共用目录与命名约定。
原厂原始数据只读；本报告没有真机动作或真机验证。M3须M2原门通过后才可开始。
