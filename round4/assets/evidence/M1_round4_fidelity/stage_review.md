# M1 夜班自判

结论：**PASS**（V2 D7.3；执行方自主判门，无审批等待）。

| 指标 | 实测 | 门 | 判定 |
|---|---|---|---|
| no_failure_rate | 1.0 | 0.9 | PASS |
| vx_rmse | 0.03724933788180351 | 0.15 | PASS |
| vy_rmse | 0.05568856745958328 | 0.12 | PASS |
| wz_rmse | 0.1250690370798111 | 0.15 | PASS |
| zero_drift | True | pre-registered zero-drift checks | PASS |

训练：round3_F2_envelope_800，2048 env，实做400/预算400 it，状态completed，seed 601；参数量 {'actor': 300960, 'critic': 396289, 'total': 697249}；PPO循环耗时 489.0903645846993 s。
实际DR profile=contract，no_dr=False；命令范围={'lin_vel_x': [-0.3, 0.3], 'lin_vel_y': [-0.1, 0.1], 'ang_vel_z': [-0.4, 0.4], 'heading': None}。skill为用户R-002批准的小DR训练组织，评测门与heldout集保持原合同。
checkpoint：outputs/checkpoints/round3_F2_envelope_800/model_799.pt；SHA 4347178ea9045bbb8f302d2ba83e140175629312328cdf29f55f7d4f15d67576。
评测：round4_M1_fidelity_eval；三个固定heldout seeds，48完整episode/地形；关闭DR、固定种子特定摩擦和起始位姿，关闭Actor噪声；真实末帧在自动reset前记录。
命令：`bin/py scripts/evaluate_checkpoint.py --stage M1 --checkpoint outputs/checkpoints/round3_F2_envelope_800/model_799.pt --run-name <new-name>`。
偏离/修订：R-001(base reward .403)、DEV-006(native Runner ABI兼容)，M2含DEV-007直线坡、DEV-009有效扫描/数值guard、DEV-010课程纠错（适用时由源码commit与日志确认）；C2部署滤波尚未决定，不声称可部署。其余262/452/16/command/滤波/7.56合同保持。
下一步：按用户授权进入下一阶段；仍须满足其独立门及时间预算。

八件套与附加指标由 SHA256SUMS.txt 逐文件校验；训练reward不作为验收。

## ROUND4保真复验口径
本次M1来自F2连续400+400=800更新，当前目录只含后400更新；完整早段在round3_F2_envelope/。轮kd1.0、腿55/2、腿scale .25/.75/.85（DEV-015/017），与旧M0/旧M2动作语义不同。原M2仅作历史，不作当前能力验收。三seed共48episode正式复测PASS，无新增PPO或改门。
