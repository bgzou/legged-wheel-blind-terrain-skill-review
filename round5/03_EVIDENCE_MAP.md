# 证据图（claim → evidence → strength）

【实测】= 本轮/历史 run 的原始 gate 或轨迹统计；【推断】= 由实测组合出的机制解释；【待核对】= 需要真机/额外实验。

| # | 结论 | 证据 | 强度 | 边界/反证 |
|---|---|---|---|---|
| 1 | M1 已按合同正式 PASS | `../round4/assets/evidence/M1_round4_fidelity/`（eval_summary/SHA） | 实测 | 只到 400 更新 M1 + 前 400，共 800；不平移为部署 |
| 2 | B（继承 M1 std/Adam）是当前最好点 | `assets/t48_t51_formal_metrics.json` 的 B；`assets/gate_table.csv` | 实测 | flat/rough/down 过，boxes 3/48、up 11/48；单 seed 训练 |
| 3 | 高探索（std=.5）破坏已学技能 | ROUND4 A 组、T41 A vs B | 实测 | 不是“std 越大越差”的完整曲线；只两点 |
| 4 | forward_progress 10/3 与 termination -50 均失败 | `../round4/` T42/T43 证据；`assets/gate_table.csv` 前的历史 | 实测 | 权重未扫；不能排除更小权重 |
| 5 | 直行命令、越棱奖励、800 预算不解决 boxes | T45/T46/T47（`assets/t45_t59_results.md`） | 实测 | T46 降低 stall 但 0 完成；T47 更长更差 |
| 6 | 单箱示范可把 boxes 提到 11/48，但 flat/up cap 退化 | T48/T50/T49B/T51 gate；`assets/t48_t51_formal_metrics.json` | 实测 | 示范来自单箱；随机箱阵迁移不足 |
| 7 | PPO 会丢掉学生已学的单箱技能 | T49B：同 seed PPO 前低/高 16/16、13/16，后 2/16、0/16 | 实测 | 均值初始化与全程标签同时变，不能单独归因；但“退化”事实成立 |
| 8 | 随机箱阵脚本/迁移教师均未同时达两组资格 | round6 RESULTS、`assets/round6_results.md` | 实测 | 各教师使用不同布局/seed；未合格数据未进 PPO |
| 9 | 452 维地形扫描专家在随机箱阵上 32/32 | `assets/t59_expert_qualification.json`；`assets/t59_demo_manifest.json` | 实测 | 仿真、difficulty .15、命令 .3；轮×0.65 是固定推理增益 |
| 10 | 专家原始动作 cap 3.36/3.98 s 超门，×0.65 后 .88/.84 | 同上 | 实测 | cap 是目标饱和，不是实际轮速 |
| 11 | T51 配方盲学生 boxes 1/48、flat wz .1549、up 10/48 | `assets/t59_student_eval_summary.json`、`assets/t59_student_stage_result.json` | 实测 | 单 seed 训练；只评 model_399 |
| 12 | 纯 BC（无 PPO）闭环 0/32，train loss .0021 | `assets/t59_bc_diagnostic.json` | 实测 | 一次 BC 超参/3000 步；未做 DAgger |
| 13 | 专家动作依赖 187 维 height scan，盲 262 不足以复现 | 9–12 的组合；专家输入 452 vs 学生 262 | 推断 | 未做“去掉 scan 的专家”消融；DAgger 未试 |
| 14 | 失败不是 BC 拟合不足 | 12 的 train loss .0021；11 的 demo loss .03 | 实测+推断 | 只证明拟合训练分布，不证明泛化 |
| 15 | 轮端扭矩/scale 不是 boxes/up 瓶颈 | boxes 扭矩≥7 仅 1.1% 步、目标饱和 9.7%、实际 3.2 rad/s；up 无饱和 | 实测 | 扭矩是瞬时最大值口径；未做轮端力矩 RMS 分解 |
| 16 | up 主要差最后一只轮越线/保持窗 | T47 重放：32/37 未四轮越线、5/37 hold<30 帧；T51 48/48 但 cap 9.10 | 实测 | 门要求四轮+30 帧；成功组完成时间中位 19.64 s，余量小 |
| 17 | 箱体主要卡右前轮 | B 45 次失败 36 次右前近箱面+后向反力；T47 右前 17,472 帧 | 实测 | 接触位置≠关节动作因果；同一回合可多腿 |
| 18 | 部署真机可用外感知 | 无 | 待核对 | 需要用户给传感器型号/FOV/安装；当前部署合同是纯本体 |
| 19 | DAgger 能把盲学生从 0/32 救到 ≥39/48 | 无 | 推断/待核对 | 纯 BC 0/32 说明隐藏地形是主因；DAgger 只改状态分布，不改信息 |
| 20 | 上坡 cap 可用轮目标惩罚/调制修好 | 无直接实验 | 推断 | T46 的轮速惩罚未针对 up；需单变量验证 |

## 如何引用

- 需要原始 gate 值：`assets/t48_t51_formal_metrics.json`、`assets/t59_student_eval_summary.json`、`assets/t59_expert_qualification.json`。
- 需要逐臂表：`assets/t45_t59_results.md`、`assets/gate_table.csv`。
- 需要机制/历史：`02_CONTEXT_BRIEF.md`、`assets/round6_results.md`、`assets/t59_result.md`、`assets/t59_decision.md`。
- 代码：`assets/source/t59_expert_train.py`、`assets/source/t59_collect_demos.py`。
