# 训练收敛体检（自动生成，勿手改）

数据来源：`outputs/analysis/tb_series.json`（服务器 `scripts/tb_build.py` 生成；
原生 RSL-RL/IsaacLab tfevents + `train_metrics.jsonl` 审计流 + `curriculum_windows.jsonl`）。

| run | iters | reward 首 | reward 末 | reward 峰(平滑) | 末25%−前25% | std 首→末 | 课程 level 末/峰 |
|---|---:|---:|---:|---:|---:|---|---|
| round3_F2_envelope_800 | 799 | -180.23 | 78.84 | 81.82 | -0.46 | 0.207→0.121 | nan/nan |
| round4_M2_envelope | 399 | -199.41 | 22.85 | 25.68 | +5.49 | 0.393→0.389 | 0.24/0.48 |
| round4_M2_windowV2 | 399 | -199.80 | -2.50 | 17.59 | +0.04 | 0.393→0.397 | 1.40/1.40 |
| round4_M2_windowV2_800 | 799 | -200.61 | 14.77 | 13.07 | +13.41 | 0.397→0.408 | 1.59/1.59 |

判读口径：

- `末25%−前25%`：最后 25% 迭代均值减之前 25% 迭代均值。接近 0 且曲线平坦 = 平台期，
  这类 run 继续加迭代买不到东西，必须换变量（奖励/课程/初始化/数据机会），不是加预算。
- `reward` 是 episode 平均回报（含 -200 终止惩罚，各 run 地形组合/起点/时长的混合），
  **不要跨 run 比绝对值**；只看同一 run 的趋势和相对量级。
- 课程 level/冻结格看 `audit/curriculum/*`；03图的4m成功率是诊断量，窗口V2实际升级还依据进度比P。
- held-out 门看 04 图：success ≥0.8，cap/stall ≤2 s。

## 图

- `01_training_curves.png`
- `02_reward_terms.png`
- `03_curriculum_windows.png`
- `04_eval_gates.png`
