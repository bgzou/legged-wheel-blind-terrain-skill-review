# M2 夜班自判

结论：**FAIL**（V2 D7.3；执行方自主判门，无审批等待）。

| 指标 | 实测 | 门 | 判定 |
|---|---|---|---|
| flat_no_failure_rate | 1.0 | 0.9 | PASS |
| flat_vx_rmse | 0.05338931083679199 | 0.15 | PASS |
| flat_vy_rmse | 0.05977591872215271 | 0.12 | PASS |
| flat_wz_rmse | 0.17068928480148315 | 0.15 | FAIL |
| flat_zero_drift | True | pre-registered zero-drift checks | PASS |
| random_rough_success | 0.8333333333333334 | 0.8 | PASS |
| random_rough_velocity | 0.12332972139120102 | 0.25 | PASS |
| random_rough_cap | 0.74 | 2.0 | PASS |
| random_rough_stall | 0.66 | 2.0 | PASS |
| boxes_success | 0.0 | 0.8 | FAIL |
| boxes_velocity | 0.23692235350608826 | 0.25 | PASS |
| boxes_cap | 14.16 | 2.0 | FAIL |
| boxes_stall | 13.3 | 2.0 | FAIL |
| slope_up_success | 0.0 | 0.8 | FAIL |
| slope_up_velocity | 0.09169551730155945 | 0.25 | PASS |
| slope_up_cap | 0.0 | 2.0 | PASS |
| slope_up_stall | 0.0 | 2.0 | PASS |
| slope_down_success | 1.0 | 0.8 | PASS |
| slope_down_velocity | 0.06660861521959305 | 0.25 | PASS |
| slope_down_cap | 0.0 | 2.0 | PASS |
| slope_down_stall | 0.0 | 2.0 | PASS |

训练：round4_M2_windowV2_800，4096 env，实做400/预算400 it，状态completed，seed 601；参数量 {'actor': 300960, 'critic': 396289, 'total': 697249}；PPO循环耗时 905.4186249491759 s。
实际DR profile=skill，no_dr=False；命令范围={'lin_vel_x': [-0.5, 0.5], 'lin_vel_y': [-0.15, 0.15], 'ang_vel_z': [-0.6, 0.6], 'heading': None}。skill为用户R-002批准的小DR训练组织，评测门与heldout集保持原合同。
checkpoint：outputs/checkpoints/round4_M2_windowV2_800/model_799.pt；SHA 30b4027c9136ba07d667371fe3b74b709014dfaf08bed667595cf14563a3a04b。
评测：round4_M2_windowV2_800_eval799；三个固定heldout seeds，48完整episode/地形；关闭DR、固定种子特定摩擦和起始位姿，关闭Actor噪声；真实末帧在自动reset前记录。
命令：`bin/py scripts/evaluate_checkpoint.py --stage M2 --checkpoint outputs/checkpoints/round4_M2_windowV2_800/model_799.pt --run-name <new-name>`。
偏离/修订：R-001(base reward .403)、DEV-006(native Runner ABI兼容)，M2含DEV-007直线坡、DEV-009有效扫描/数值guard、DEV-010课程纠错（适用时由源码commit与日志确认）；C2部署滤波尚未决定，不声称可部署。其余262/452/16/command/滤波/7.56合同保持。
下一步：按04_STAGE_800_PLAN总800预算收口；PASS自主进入M3，FAIL基于完整证据制定下一方案，保持原门。

八件套与附加指标由 SHA256SUMS.txt 逐文件校验；训练reward不作为验收。

## 完整阶段记账
{"previous_updates": 400, "previous_envs": 2048, "current_updates": 400, "current_envs": 4096, "total_updates": 800, "steps_per_update_per_env": 24, "total_env_steps": 58982400}
前阶段证据独立冻结；本包同时附前阶段manifest/config/窗口日志与全阶段曲线。续训保留PPO/normalizer/std和课程统计，按terrain column扩容并重置物理episode，不能称保存物理中间状态或800更新均为4096环境。
