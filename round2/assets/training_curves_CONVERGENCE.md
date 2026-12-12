# 训练收敛体检（自动生成，勿手改）

数据来源：`outputs/analysis/tb_series.json`（服务器 `scripts/tb_build.py` 生成；
原生 RSL-RL/IsaacLab tfevents + `train_metrics.jsonl` 审计流 + `curriculum_windows.jsonl`）。

| run | iters | reward 首 | reward 末 | reward 峰(平滑) | 末25%−前25% | std 首→末 | 课程 level 末/峰 |
|---|---:|---:|---:|---:|---:|---|---|
| night_M1_800 | 799 | -158.84 | 84.72 | 84.94 | +1.06 | 0.498→0.129 | nan/nan |
| morning_M2_repair400 | 370 | -197.36 | 55.24 | 51.07 | +8.98 | 0.163→0.183 | nan/nan |
| day_M2_curriculum629 | 999 | -189.83 | 46.64 | 53.17 | +10.85 | 0.183→0.208 | 0.07/0.48 |
| day_M2_yaw400 | 399 | -198.99 | 16.33 | 30.09 | +5.75 | 0.163→0.189 | 0.41/0.48 |
| day_M2_skill800 | 799 | -196.37 | 46.26 | 58.33 | +7.96 | 0.163→0.193 | 0.08/0.48 |
| day_M2_legstd400 | 399 | -190.71 | 34.53 | 53.75 | +10.89 | 0.396→0.420 | 0.17/0.48 |
| night_M2_1000 | 4 | -197.43 | -196.04 | -196.04 | +0.00 | 0.163→0.163 | nan/nan |

判读口径：

- `末25%−前25%`：最后 25% 迭代均值减之前 25% 迭代均值。接近 0 且曲线平坦 = 平台期，
  这类 run 继续加迭代买不到东西，必须换变量（奖励/课程/初始化/数据机会），不是加预算。
- `reward` 是 episode 平均回报（含 -200 终止惩罚，各 run 地形组合/起点/时长的混合），
  **不要跨 run 比绝对值**；只看同一 run 的趋势和相对量级。
- 课程 level/冻结格看 `audit/curriculum/*`；窗口成功率看 03 图（4 m 规则标注在右图）。
- held-out 门看 04 图：success ≥0.8，cap/stall ≤2 s。

## 图

- `01_training_curves.png`
- `02_reward_terms.png`
- `03_curriculum_windows.png`
- `04_eval_gates.png`
