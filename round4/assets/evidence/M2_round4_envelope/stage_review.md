# M2 夜班自判

结论：**FAIL**（V2 D7.3；执行方自主判门，无审批等待）。

| 指标 | 实测 | 门 | 判定 |
|---|---|---|---|
| flat_no_failure_rate | 1.0 | 0.9 | PASS |
| flat_vx_rmse | 0.06421651691198349 | 0.15 | PASS |
| flat_vy_rmse | 0.060017433017492294 | 0.12 | PASS |
| flat_wz_rmse | 0.13905026018619537 | 0.15 | PASS |
| flat_zero_drift | False | pre-registered zero-drift checks | FAIL |
| random_rough_success | 1.0 | 0.8 | PASS |
| random_rough_velocity | 0.111786387860775 | 0.25 | PASS |
| random_rough_cap | 9.98 | 2.0 | FAIL |
| random_rough_stall | 0.34 | 2.0 | PASS |
| boxes_success | 0.0 | 0.8 | FAIL |
| boxes_velocity | 0.2579467296600342 | 0.25 | FAIL |
| boxes_cap | 17.28 | 2.0 | FAIL |
| boxes_stall | 14.02 | 2.0 | FAIL |
| slope_up_success | 0.0 | 0.8 | FAIL |
| slope_up_velocity | 0.08178635686635971 | 0.25 | PASS |
| slope_up_cap | 14.98 | 2.0 | FAIL |
| slope_up_stall | 0.06 | 2.0 | PASS |
| slope_down_success | 1.0 | 0.8 | PASS |
| slope_down_velocity | 0.10988090932369232 | 0.25 | PASS |
| slope_down_cap | 12.08 | 2.0 | FAIL |
| slope_down_stall | 0.06 | 2.0 | PASS |

训练：round4_M2_envelope，2048 env，实做400/预算400 it，状态completed，seed 601；参数量 {'actor': 300960, 'critic': 396289, 'total': 697249}；PPO循环耗时 799.1832459871657 s。
实际DR profile=skill，no_dr=False；命令范围={'lin_vel_x': [-0.5, 0.5], 'lin_vel_y': [-0.15, 0.15], 'ang_vel_z': [-0.6, 0.6], 'heading': None}。skill为用户R-002批准的小DR训练组织，评测门与heldout集保持原合同。
checkpoint：outputs/checkpoints/round4_M2_envelope/model_399.pt；SHA ad50dc37d124bdb7b0f247553145c2d4e84ca8c2b98b2b58361e6c61e9726f79。
评测：round4_M2_envelope_eval399；三个固定heldout seeds，48完整episode/地形；关闭DR、固定种子特定摩擦和起始位姿，关闭Actor噪声；真实末帧在自动reset前记录。
命令：`bin/py scripts/evaluate_checkpoint.py --stage M2 --checkpoint outputs/checkpoints/round4_M2_envelope/model_399.pt --run-name <new-name>`。
偏离/修订：R-001(base reward .403)、DEV-006(native Runner ABI兼容)，M2含DEV-007直线坡、DEV-009有效扫描/数值guard、DEV-010课程纠错（适用时由源码commit与日志确认）；C2部署滤波尚未决定，不声称可部署。其余262/452/16/command/滤波/7.56合同保持。
下一步：本次唯一≤400it修复/单变量诊断已使用；不进入M3。分析本轮已有轨迹，不追加盲目PPO试跑。

八件套与附加指标由 SHA256SUMS.txt 逐文件校验；训练reward不作为验收。
