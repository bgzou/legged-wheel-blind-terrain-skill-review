# M2 夜班自判

结论：**FAIL**（V2 D7.3；执行方自主判门，无审批等待）。

| 指标 | 实测 | 门 | 判定 |
|---|---|---|---|
| flat_no_failure_rate | 1.0 | 0.9 | PASS |
| flat_vx_rmse | 0.07504931837320328 | 0.15 | PASS |
| flat_vy_rmse | 0.05928284674882889 | 0.12 | PASS |
| flat_wz_rmse | 0.09493359178304672 | 0.15 | PASS |
| flat_zero_drift | True | pre-registered zero-drift checks | PASS |
| random_rough_success | 0.14583333333333334 | 0.8 | FAIL |
| random_rough_velocity | 0.1587437242269516 | 0.25 | PASS |
| random_rough_cap | 13.98 | 2.0 | FAIL |
| random_rough_stall | 8.84 | 2.0 | FAIL |
| boxes_success | 0.0 | 0.8 | FAIL |
| boxes_velocity | 0.2310204952955246 | 0.25 | PASS |
| boxes_cap | 15.82 | 2.0 | FAIL |
| boxes_stall | 13.6 | 2.0 | FAIL |
| slope_up_success | 0.0 | 0.8 | FAIL |
| slope_up_velocity | 0.1975249946117401 | 0.25 | PASS |
| slope_up_cap | 15.02 | 2.0 | FAIL |
| slope_up_stall | 1.26 | 2.0 | PASS |
| slope_down_success | 0.1875 | 0.8 | FAIL |
| slope_down_velocity | 0.05886486545205116 | 0.25 | PASS |
| slope_down_cap | 0.18 | 2.0 | PASS |
| slope_down_stall | 0.0 | 2.0 | PASS |

训练：day_M2_skill800，2048 env，实做800/预算800 it，状态completed，seed 601；参数量 {'actor': 300960, 'critic': 396289, 'total': 697249}；PPO循环耗时 1500.6725199320354 s。
实际DR profile=skill，no_dr=False；命令范围={'lin_vel_x': [-0.5, 0.5], 'lin_vel_y': [-0.15, 0.15], 'ang_vel_z': [-0.6, 0.6], 'heading': None}。skill为用户R-002批准的小DR训练组织，评测门与heldout集保持原合同。
checkpoint：/root/gpufree-data/as2w/work/as2w_blind/outputs/checkpoints/day_M2_skill800/model_799.pt；SHA 29930294f165cee7674e17579f1778897d9f17ffbb4ce19dc7816275d1331e28。
评测：day_M2_skill_eval799；三个固定heldout seeds，48完整episode/地形；关闭DR、固定种子特定摩擦和起始位姿，关闭Actor噪声；真实末帧在自动reset前记录。
命令：`bin/py scripts/evaluate_checkpoint.py --stage M2 --checkpoint /root/gpufree-data/as2w/work/as2w_blind/outputs/checkpoints/day_M2_skill800/model_799.pt --run-name <new-name>`。
偏离/修订：R-001(base reward .403)、DEV-006(native Runner ABI兼容)，M2含DEV-007直线坡、DEV-009有效扫描/数值guard、DEV-010课程纠错（适用时由源码commit与日志确认）；C2部署滤波尚未决定，不声称可部署。其余262/452/16/command/滤波/7.56合同保持。
下一步：不进入下一阶段；按协议允许一次≤400it单变量诊断，先定位并预注册。

八件套与附加指标由 SHA256SUMS.txt 逐文件校验；训练reward不作为验收。
