# M2 夜班自判

结论：**FAIL**（V2 D7.3；执行方自主判门，无审批等待）。

| 指标 | 实测 | 门 | 判定 |
|---|---|---|---|
| flat_no_failure_rate | 1.0 | 0.9 | PASS |
| flat_vx_rmse | 0.058684978634119034 | 0.15 | PASS |
| flat_vy_rmse | 0.057430826127529144 | 0.12 | PASS |
| flat_wz_rmse | 0.10554240643978119 | 0.15 | PASS |
| flat_zero_drift | True | pre-registered zero-drift checks | PASS |
| random_rough_success | 0.4375 | 0.8 | FAIL |
| random_rough_velocity | 0.19580164551734924 | 0.25 | PASS |
| random_rough_cap | 16.48 | 2.0 | FAIL |
| random_rough_stall | 10.98 | 2.0 | FAIL |
| boxes_success | 0.020833333333333332 | 0.8 | FAIL |
| boxes_velocity | 0.24958184361457825 | 0.25 | PASS |
| boxes_cap | 16.8 | 2.0 | FAIL |
| boxes_stall | 14.96 | 2.0 | FAIL |
| slope_up_success | 0.0 | 0.8 | FAIL |
| slope_up_velocity | 0.21115724742412567 | 0.25 | PASS |
| slope_up_cap | 1.02 | 2.0 | PASS |
| slope_up_stall | 13.88 | 2.0 | FAIL |
| slope_down_success | 1.0 | 0.8 | PASS |
| slope_down_velocity | 0.0625959113240242 | 0.25 | PASS |
| slope_down_cap | 0.1 | 2.0 | PASS |
| slope_down_stall | 0.0 | 2.0 | PASS |

训练：day_M2_yaw400，2048 env，实做400/预算400 it，状态completed，seed 601；参数量 {'actor': 300960, 'critic': 396289, 'total': 697249}；PPO循环耗时 778.8129273359664 s。
checkpoint：/root/gpufree-data/as2w/work/as2w_blind/outputs/checkpoints/day_M2_yaw400/model_399.pt；SHA e98ba77cb76cc0d782d74757923ee499104957356af6f550b3fbdb5bc0537a0b。
评测：day_M2_yaw_eval399；三个固定heldout seeds，48完整episode/地形；关闭DR、固定种子特定摩擦和起始位姿，关闭Actor噪声；真实末帧在自动reset前记录。
命令：`bin/py scripts/evaluate_checkpoint.py --stage M2 --checkpoint /root/gpufree-data/as2w/work/as2w_blind/outputs/checkpoints/day_M2_yaw400/model_399.pt --run-name <new-name>`。
偏离/修订：R-001(base reward .403)、DEV-006(native Runner ABI兼容)，M2含DEV-007直线坡、DEV-009有效扫描/数值guard、DEV-010课程纠错（适用时由源码commit与日志确认）；C2部署滤波尚未决定，不声称可部署。其余262/452/16/command/滤波/7.56合同保持。
下一步：本次唯一≤400it修复/单变量诊断已使用；不进入M3。分析本轮已有轨迹，不追加盲目PPO试跑。

八件套与附加指标由 SHA256SUMS.txt 逐文件校验；训练reward不作为验收。
