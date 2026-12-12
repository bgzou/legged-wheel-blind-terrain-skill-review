# 03 · 证据地图：每条论断 → 出处 → 强度

> 引用数字前先看这里。`【事实】`=源码/URDF 可复现；`【实测】`=我们跑出来的、文件名可追；
> `【推断】`=我们的分析结论，未证明因果；`【待核对】`=我们也没把握。

## A. 平台与合同

| 论断 | 出处 | 强度 |
|---|---|---|
| 26 kg、12 腿关节 + 4 轮、轮半径 0.086 m、16 驱动 | `assets/as2w.urdf`、`assets/src/as2w_rl/contract.py` | 事实 |
| 动作 16 维，腿=位置增量（scale .125/.25/.20 rad），轮=速度（7.56 rad/s），α=5/15 Hz 低通 | `assets/src/as2w_rl/tasks/manager_based/locomotion/as2w/mdp/actions.py`、`contract.py` | 事实 |
| 执行延迟随机 0–1 步（小 DR）/ 0–3 步（全 DR），FIFO 200 Hz | `.../mdp/events.py` | 事实 |
| Actor 262 / Critic 452 维（5 组本体 ×6 帧 + 16 动作；critic 另加 3+187） | `.../as2w_env_cfg.py`、`.../mdp/observations.py` | 事实 |
| V1 的 342 obs 口径已废弃 | `assets/TASKBOOK_V2.md`、`assets/REVISIONS.md` | 事实 |
| M2 指令范围 vx±0.5, vy±0.15, wz±0.6，10 s 重采样，10% 零速 env | `.../as2w_env_cfg.py`、`assets/src/train_as2w.py` | 事实 |
| PPO：γ=0.99、λ=0.95、clip 0.2、5 epoch、8 minibatch、entropy 3e-4、lr 1e-3 自适应、init std 0.5、MLP[512,256,128] | `.../agents/rsl_rl_ppo_cfg.py` | 事实 |
| 26 项奖励与权重 | `.../mdp/rewards.py` | 事实 |

## B. 地形与课程

| 论断 | 出处 | 强度 |
|---|---|---|
| 8×8 m tile、10 行 × 20 列、`max_init_terrain_level=1`、difficulty=level/9 | `assets/terrain_spec_M2_legstd400.yaml`、`.../mdp/curriculum.py` | 事实 |
| 箱体高 = 0.03 + 0.09·d（3–12 cm）；坡高 = 4·0.30·d（坡度 30·d%） | `.../mdp/curriculum.py` | 事实 |
| 课程窗口 ≥128 episode、升级=净位移>4 m、降级=终止或净位移<0.5×指令路程、连续 3 窗无改善冻结 | `assets/src/as2w_rl/curriculum_window.py`、`.../mdp/curriculum.py` | 事实 |
| 累计升级 618/899 vs 降级 10,441/23,816；mean_level 曾 0.48 → 末 0.08–0.17 | `assets/train_metrics_day_M2_legstd400.jsonl`、`assets/train_metrics_day_M2_skill800.jsonl`（每行 `curriculum` 字段） | 实测 |
| 关闭窗口（397 个）：平均指令路程中位数 4.56 m（p10–p90 3.63–4.94）、平均净位移中位数 1.65 m（1.41–2.11）、成功率中位数 2.9%（最高 19%） | `assets/curriculum_windows_M2_legstd400.jsonl` + `..._skill800.jsonl`（`mean_command_distance_m` / `mean_net_distance_m` / `success_rate`） | 实测 |
| 窗口成功率随窗口序号下降（0.12 → 0.01） | `assets/training_curves_curriculum.png`、上面的 jsonl | 实测 |
| 训练实际覆盖 level 0–1，评测在 difficulty 0.15–0.55 | 前者=上面的 mean_level+降级计数；后者=`assets/gate_protocol_M2.json` | 实测+事实；**"错位是主因"属推断** |

## C. 评测结果

| 论断 | 出处 | 强度 |
|---|---|---|
| 六次 held-out 全量指标（含每个门的值/阈值/是否过） | `assets/eval_summary_M2_repair400.json`、`..._curriculum629.json`、`..._yaw400.json`、`..._skill800.json`、`..._legstd400.json` | 实测 |
| 逐 episode 明细（seed/terrain/env/steps/duration/success/RMSE） | `assets/eval_episodes_M2_*.csv` | 实测 |
| 最新候选 boxes 0/48（4 次 80° 倾角失败 + 44 timeout）、up 0/48（48 timeout，无物理失败）、down 13/48 | `assets/eval_summary_M2_legstd400.json`、`assets/diag_gate_legstd400.json` | 实测 |
| boxes 机身 vx 0.10 m/s（指令 0.30）、up 0.15 m/s；目标轮速饱和比例 27%/20% | `assets/diag_gate_legstd400.json`（`body_vx_mean`、`target_cap_fraction`） | 实测 |
| "目标轮速饱和 ≠ 实际轮速到 7.56"：饱和时实际轮速 2.38–4.21 rad/s、轮矩 1.5–2.6 N·m | `assets/diag_gate_legstd400.json` | 实测 |
| flat 48/48、RMSE vx/vy/wz = 0.067/0.058/0.090 | `assets/eval_summary_M2_legstd400.json` | 实测 |
| 逐地形成功/失败位置图（每个 episode 终点） | `assets/terrain_*_success_failure_*.png` | 实测（作图） |

## D. 腿与"抬脚"（口径最容易被误读的部分）

| 论断 | 出处 | 强度 |
|---|---|---|
| 固定机身、合同动作幅度内 9×9×9 网格 FK：前腿可收 ~6.6 cm、后腿 ~5.8 cm | `assets/diag_leglift_legstd400.json`（`kinematic_workspace`） | 事实（在固定机身假设下） |
| 箱体接近段每 episode 最大相对机身收腿中位数 FL 8.79 / FR 4.77 / RL 5.89 / RR 5.65 cm | 同上（`observed_upright_box_approach`） | 实测 |
| 关节目标常达幅度边界；实际跟踪 RMS 0.05–0.25 rad | 同上（`target_offset_abs_p95_rad`、`joint_target_tracking_RMS_rad`） | 实测 |
| "无接触且轮心世界高度升 >2 cm"占比 FL 2.75% / FR 0.55% / RL 0.22% / RR 0.00% | 同上 | 实测，但**只是代理指标**：未记录每轮正下方地面，且机身下沉会造成相对升高 |
| 没有证据表明策略"学会了抬脚越障" | 由上面两条 + boxes 0/48 | 推断（强） |
| 没有证据表明机器人"动态上不可能做到" | 机械单脚可达性/支撑转移测试**未做** | 待核对（明确未测） |

## E. 训练曲线（可复核）

| 论断 | 出处 | 强度 |
|---|---|---|
| 六个 run 的 reward / std / value loss / surrogate / entropy / 跟踪误差 | `assets/training_curves_reward_ppo.png` | 实测 |
| 26 项加权分项：`track_lin_vel_xy` + `track_ang_vel_z` ≈ 4.0–4.4，全部惩罚 <0.35 | `assets/training_curves_reward_terms.png`、`assets/training_key_metrics.csv` | 实测 |
| 课程 level / 冻结格 / 窗口成功率 / 指令路程 | `assets/training_curves_curriculum.png` | 实测 |
| held-out 门 vs 实测（每地形 success/cap/stall） | `assets/training_curves_eval_gates.png` | 实测 |
| 全量标量（每 tag ≤300 点，含 26 项奖励、终止项、指标项） | `assets/training_scalars.json`（2.8 MB；`runs[run][tag]=[[step,value],...]`） | 实测 |
| 精简宽表（iteration × 20 个关键列，可直接读） | `assets/training_key_metrics.csv` | 实测 |
| 自动生成的收敛体检表（reward 首末、末25%增量、std、level） | `assets/training_curves_CONVERGENCE.md` | 实测 |

**怎么读这些文件**
- `training_key_metrics.csv` 列：`run,iteration,mean_reward,policy_mean_std,value_loss,surrogate_loss,
  entropy,learning_rate,train_success_rate,curriculum_mean_level,curriculum_frozen_cells,
  r_lin_vel,r_ang_vel,r_leg_torques,r_joint_power,r_stand_still,r_leg_deviation,r_termination,
  term_bad_orientation,term_time_out`；`r_*` 是**已乘权重**的 episode 分项均值。
- `eval_summary_*.json` 的 `gate` 字典里每项有 `value / minimum|maximum / pass`；
  `per_seed` 里是逐 (seed,terrain) 明细，含 `goal_reached`、`max_cap_seconds`、
  `max_stall_seconds`、`torque_rms[16]`、`base_height_mean`、`wheel_target_saturation`。
- `curriculum_windows_*.jsonl` 每行一个关闭的 (level,type) 窗口：
  `episodes / successes / success_rate / promotions / shortfall_episodes /
  mean_command_distance_m / mean_net_distance_m / stagnant_windows / frozen / reason`。
- `training_scalars.json` 的 tag 命名：原生 `Train/*`、`Loss/*`、`Policy/*`、`Metrics/*`、
  `Episode_Reward/*`、`Episode_Termination/*`；本项目审计流 `audit/curriculum/*`、
  `audit/curriculum_window/*`、`audit/resource/*`、`audit/reward_term_instant/*`。

## F. 明确"不要当成证据"的东西

- `climbed_phys_*` 这类"前轮搭上 riser 就算登顶"的旧指标（本项目已弃用）。
- 训练 reward 的绝对值（不同 run 地形组合/起点/时长不同，不可横比）。
- 旧 `M2/` 空 CSV/NPZ（未采集占位，不是阶段验收）。
- 慢速下坡"速度接近指令"并不等于"出口保持窗已完成"。
- `Metrics/success_rate`（原生 logger 里的该项恒为 1.0，语义未核对）**不是**课程的 4 m 成功率；
  课程的窗口成功率请看 `audit/curriculum_window/*`。
