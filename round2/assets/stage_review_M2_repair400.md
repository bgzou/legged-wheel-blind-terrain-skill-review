# M2 夜班自判

结论：**FAIL**（V2 D7.3；执行方自主判门，无审批等待）。

| 指标 | 实测 | 门 | 判定 |
|---|---|---|---|
| flat_no_failure_rate | 1.0 | 0.9 | PASS |
| flat_vx_rmse | 0.04237379506230354 | 0.15 | PASS |
| flat_vy_rmse | 0.05940855294466019 | 0.12 | PASS |
| flat_wz_rmse | 0.07474742829799652 | 0.15 | PASS |
| flat_zero_drift | True | pre-registered zero-drift checks | PASS |
| random_rough_success | 0.9166666666666666 | 0.8 | PASS |
| random_rough_velocity | 0.12659011781215668 | 0.25 | PASS |
| random_rough_cap | 1.98 | 2.0 | PASS |
| random_rough_stall | 1.26 | 2.0 | PASS |
| boxes_success | 0.020833333333333332 | 0.8 | FAIL |
| boxes_velocity | 0.24705587327480316 | 0.25 | PASS |
| boxes_cap | 16.72 | 2.0 | FAIL |
| boxes_stall | 14.120000000000001 | 2.0 | FAIL |
| slope_up_success | 0.0 | 0.8 | FAIL |
| slope_up_velocity | 0.16265083849430084 | 0.25 | PASS |
| slope_up_cap | 1.6400000000000001 | 2.0 | PASS |
| slope_up_stall | 10.88 | 2.0 | FAIL |
| slope_down_success | 1.0 | 0.8 | PASS |
| slope_down_velocity | 0.06659740954637527 | 0.25 | PASS |
| slope_down_cap | 0.02 | 2.0 | PASS |
| slope_down_stall | 0.0 | 2.0 | PASS |

训练：morning_M2_repair400，2048 env，实做371/预算400 it，状态stopped，seed 601；参数量 {'actor': 300960, 'critic': 396289, 'total': 697249}；PPO循环耗时 728.7987706321292 s。
checkpoint：/root/gpufree-data/as2w/work/as2w_blind/outputs/checkpoints/morning_M2_repair400/model_350.pt；SHA dc32670bcb826e7a6b63d534ce9251ef99d14d31f7332cc35b30fa95f633b52c。
评测：morning_M2_eval350；三个固定heldout seeds，48完整episode/地形；关闭DR、固定种子特定摩擦和起始位姿，关闭Actor噪声；真实末帧在自动reset前记录。
命令：`bin/py scripts/evaluate_checkpoint.py --stage M2 --checkpoint /root/gpufree-data/as2w/work/as2w_blind/outputs/checkpoints/morning_M2_repair400/model_350.pt --run-name <new-name>`。
偏离/修订：R-001(base reward .403)、DEV-006(native Runner ABI兼容)，M2含DEV-007直线坡及DEV-009有效扫描/数值guard修复；C2部署滤波尚未决定，不声称可部署。其余262/452/16/command/滤波/7.56合同保持。
下一步：本次唯一≤400it修复重跑已使用；不进入M3。分析本轮已有轨迹，不追加PPO试跑。

八件套与附加指标由 SHA256SUMS.txt 逐文件校验；训练reward不作为验收。
