# A6 · 反应式盲箱阵课程结果（2026-12-13）

状态：**FAIL**。两臂均未产生合格 X；正式 boxes 0/48，且 flat/up/down 快速退化。按 A6.4 记录 R-CURR vs R-FIXED 差、技能遗忘与下一步，不追加无授权训练。

## 起点资格（复验）

`aggregate2_bc.pt`（SHA `d3836f56…`）：单低 32/32、单高 28/32、错位双箱 59/64（6111/6112/6114/6115），满足 A6 最低资格。

## 训练

- 两臂同一 actor、M1 critic；std 重置 .5、optimizer 新建、seed601、命令 (.3,0,0)、26 奖励、skill DR、无 BC/DAgger。
- R-FIXED：100% 随机箱阵 difficulty .15；R-CURR：四阶段 400 更新混合 40/20/40/0 → 20/10/40/30 → 10/10/20/60 → 0/0/10/90。
- 各 1600 updates × 2048 = 78,643,200 steps；实际墙钟约 55 min/臂。

## 正式 M2（model_1599）

| 指标 | R-FIXED | R-CURR |
|---|---:|---:|
| flat no-failure / vx / vy / wz / drift | .125 / .217 / .156 / .360 / FAIL | .833 / .213 / .090 / .313 / FAIL |
| rough success / cap / stall | 5/48 / 19.04 / 11.44 | 11/48 / 8.52 / 8.44 |
| boxes success / cap / stall | **0/48** / 16.48 / 14.06 | **0/48** / 11.08 / 10.84 |
| up success / cap / stall | 0/48 / .52 / 1.90 | 0/48 / 15.22 / 15.38 |
| down success / cap / stall | 10/48 / 15.44 / .26 | 22/48 / 18.12 / .18 |

dev 7701/7702/7703：FIXED 0/0/0；CURR stage1 9/16、0/16，stage3 6/16、0/16，final 未改善。

## 诊断

- 从已会单/双箱的盲学生出发做 1600 步 PPO，先破坏 flat/up/down，再没有学出随机箱阵；R-CURR 的课程只延缓了退化（CURR 比 FIXED 保留更多 rough/down），没有产生 X。这与 T49B 的“PPO 覆盖已学技能”一致。
- 两臂 boxes cap/stall 仍 10–16 s；没有出现“会过箱但速度/卡滞不过”的正信号。
- 起点资格与训练域不一致（单/双箱 → 随机阵列）不是唯一原因：R-CURR 已按 0→30→60→90% 渐进，仍 0/48。
- **不能**据此称盲走不可达；只关闭“从 aggregate2_bc 直接 PPO + 地形课程”这一配置。

## 下一步（建议，不自动执行）

1. 约束式 PPO：冻结 actor 或加 KL/BC anchor 到 aggregate2_bc，先只学 boxes 增量，验证不再遗忘 flat/up；再逐步解冻。
2. 纯监督/DAgger 多教师：flat/rough/down 用 B、boxes 用 D（A2 26/48）或 aggregate2_bc，up 用 T51；训练单一 262 actor，不混 PPO 覆盖。
3. 上坡 cap 另案（A3 已 FAIL）；需要版本化轮目标调制或更强预注册 cap 项，不能与箱体混改。
4. 任何新臂需重新预注册并确认资源；不改门、不加感知。

证据：`outputs/checkpoints/a6_fixed`、`a6_curr`、`outputs/eval/a6_fixed_eval`、`a6_curr_eval`、`outputs/evidence/A6/`。GPU 约 126 min（A6 可选预算 240）。
