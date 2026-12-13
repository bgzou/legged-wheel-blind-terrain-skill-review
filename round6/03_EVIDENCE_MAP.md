# 证据图（claim → evidence → strength）

【实测】= 原始 gate / 轨迹 / 探针；【推断】= 由实测组合的解释；【待核对】= 需额外实验或真机。

| # | 结论 | 证据 | 强度 | 边界/反证 |
|---|---|---|---|---|
| 1 | M1 已在 ROUND4 正式 PASS | `../round4/assets/evidence/M1_round4_fidelity/` | 实测 | 不代表 M2/M3 |
| 2 | B 臂是至今最佳研究对照 | `assets/A_GATE_MATRIX.json` B_BASELINE | 实测 | boxes 3/48、up 11/48 仍 FAIL |
| 3 | 高探索（std=.5）破坏已学技能 | ROUND4 A vs B | 实测 | 只两点，不是完整曲线 |
| 4 | forward_progress 10/3、termination -50 失败 | ROUND4 C/D | 实测 | 权重未扫，不能排除更小权重 |
| 5 | 轮端扭矩/scale 不是箱体/上坡瓶颈 | ROUND4 只读诊断 | 实测 | 扭矩为瞬时最大值口径 |
| 6 | 800 更新不解箱体 | T47 | 实测 | 单 seed |
| 7 | 单箱示范可到 11/48，但 flat/up cap 退化 | T48/T50/T51 | 实测 | 示范来自单箱 |
| 8 | PPO 会丢已学单箱技能 | T49B PPO 前 16/16、13/16 → 后 2/16、0/16 | 实测 | 均值初始化与标签同时变 |
| 9 | 随机箱阵脚本/迁移教师均不合格 | T52–T58 | 实测 | 各组不同布局/seed |
| 10 | 452 特权专家 32/32 | ROUND5 `t59_expert_qualification.json` | 实测 | 仿真、difficulty .15、轮×.65 |
| 11 | 特权标签蒸馏盲学生失败 | ROUND5 学生 1/48、纯 BC 0/32 | 实测 | 一次 BC 超参 |
| 12 | 盲 DAgger 达 26/48 | `assets/A_GATE_MATRIX.json` A2_D | 实测 | 同臂 flat/up 崩 |
| 13 | 上坡 cap 项把 up 推到 39/48 但 cap 8.46 | A3_UCAP | 实测 | 惩罚权重未扫 |
| 14 | 从已会学生做 PPO 会覆盖技能 | A6_FIXED/A6_CURR boxes 0/48 | 实测 | 单 seed |
| 15 | BC 锚定救 flat/rough 但丢 down | A7_CONSTRAINED | 实测 | 锚定权重未扫 |
| 16 | 多教师纯监督恢复 rough/down 但箱体 5/48 | A8_MULTI | 实测 | 教师上限 26/48 |
| 17 | 262 观测对 boxes vs rough 可分 99.19% | `assets/A9_probe.json` | 实测 | 训练分布内、逻辑回归，非因果 |
| 18 | 特权教师标签不可迁移 | A10_MULTI_EXPERT boxes 3/48 | 实测 | 与 ROUND5 T59 一致 |
| 19 | 单一盲网络存在多行为冲突 | 12–18 的组合 | 推断 | 未做显式 MoE/门控对照 |
| 20 | Go2W 原生训练稳定 | B2 4000、0 NaN、err_xy .319–.376 | 实测 | 57 维、非 AS2-W 候选 |
| 21 | Go2W 上楼梯姿态收敛、下楼梯变差 | dev tilt p95 69→23.7 / 25.1→37.2 | 实测 | 存活≠成功（无 illegal_contact 终止） |
| 22 | AS2-W 本体迁移未做 | B3/B4 SKIPPED | 事实 | 不能回答“本体 vs 配方” |
| 23 | 盲箱体门 80% 在当前动作合同下可达 | 无 | 待核对 | 26/48 是最佳，但无单一模型全过 |
| 24 | MoE/门控能解决多行为冲突 | 无 | 推断 | 需一次 400 更新对照 |
| 25 | 上坡 cap 可用版本化轮目标调制修好 | 无直接实验 | 推断 | A3 只降 0.64 s |

## 如何引用

- 原始 gate：`assets/A_GATE_MATRIX.json`（A2/A3/A6/A7/A8/A10 与 B 基线）、`assets/A_ALL_GATES.csv`、`assets/B_ALL_GATES.csv`。
- 探针：`assets/A9_probe.json`。
- 采集统计：`assets/A8_collection.json`、`A10_collection.json`。
- 诊断叙述：`assets/A_PROBE_AND_A10.md`、`A_CONSOLIDATED_DIAGNOSIS.md`、`A6_REACTIVE_REPORT.md`。
- 历史：`../round5/`、`../round4/`、`../round2/`。
