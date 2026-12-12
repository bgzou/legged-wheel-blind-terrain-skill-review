# 背景（15 分钟版）

## 1. 对象与合同

AS2-W 轮足机器人：18 links、17 joints、16 驱动（4 髋、4 大腿、4 小腿、4 轮），轮半径约 0.10 m。合同 V2 分 M0–M4；当前 M0/M1 已 PASS，M2 未过，M3 未开始。

M2 门（不可改）：rough / boxes / slope_up / slope_down 各 ≥39/48，planar RMSE ≤0.25 m/s，最大连续轮速饱和 `cap` ≤2 s，最大连续低速停滞 `stall` ≤2 s。flat 原门：无失败 ≥0.9、vx<0.15、vy<0.12、wz<0.15、零指令不漂移。

held-out：3 个固定 seed（1701/2701/3701），每地形 48 个 20 s episode；DR 关闭、探索噪声关闭、固定初始位姿/摩擦；5 worker 只改调度；只评最终 checkpoint。

## 2. 观测/动作/训练栈

- **部署 Actor：262 维盲观测** = command 18 + ang 18 + gravity 18 + joint pos 96 + joint vel 96 + last action 16，6 帧历史（50 Hz）。**没有高度扫描、没有 base_lin_vel、没有外感知。**
- **Critic：452 维** = 262 + base_lin_vel 3 + height_scan 187（1.6 m×1.0 m、0.1 m 网格、yaw 对齐）。
- **动作：16 维** = 12 腿位置（髋 .25、大腿 .75、小腿 .85 rad）+ 4 轮速度（7.56 rad/s）；raw clip [-1,1]，腿 5 Hz 滤波（alpha .60）、轮 15 Hz；再按软限位裁剪。腿 kp/kd 55/2，轮 kd 1.0（轮端 effort 7.56 N·m）。
- 训练：Isaac Lab + 原生 RSL-RL PPO；MLP [512,256,128] ELU；Gaussian std 初始 .5；2048 env × 24 steps/update；400 或 800 updates；seed 601；skill 小 DR；window-v2 课程；26 项奖励；commands vx±.5、vy±.15、wz±.6。
- 地形：20 列×10 行，difficulty .15–.55；boxes 高度 = uniform(3 cm, 3+9d cm)，held-out 用 difficulty .15（3–4.35 cm）、3 行×1 列。
- 算力：单 L40 46 GB；400 更新约 14 min，800 约 28 min，1200 约 45 min；完整 held-out 评测约 7–10 min。磁盘约 35 GB。

细节见 `assets/contract_and_gates.md`、`assets/hardware_and_training.md`。

## 3. 历史（为什么走到今天）

- **ROUND2/3**：课程统计、原厂数据、机械可达性诊断。结论：不是“不会抬腿”那么简单，课程/统计与动作时序都要查。
- **ROUND4（`../round4/`）**：F2 M1 正式 PASS（flat 48/48，vx .0372/vy .0557/wz .1251）；M2 能力基线、window-v2 课程 400/800 均 FAIL。800 点：flat yaw .1707 超门、rough 40/48、boxes 0/48、up 0/48、down 48/48。
- **T41 std 继承（B 臂）**：取消 12 腿 std=.5，继承 M1 完整 16 维 std/Adam。flat/rough/down 全过（wz .1037、rough .958、down 1.0），boxes 3/48、up 11/48。**B 成为目前最好的 research comparator。**
- **T42/T43**：B + forward_progress 10/3、B + termination -200→-50，均 FAIL，且伤 flat yaw/down。证伪“前进压力/失败成本”方向。
- **T45**：约一半 boxes/up 训练环境强制直行。FAIL（boxes 1、up 0）。
- **T46**：轮受阻后 1 s 内净前移 9 cm/升高 1.8 cm 的越棱奖励。boxes stall 11.86→8.72 s，但 0/48；flat yaw/rough cap 退化。
- **T47**：B 配方 800 更新。rough 47/48、down 48/48，boxes 0/48（cap 15.46/stall 15.22）、up 3/48。加预算不解 boxes。
- **T48–T51（示范辅助 PPO）**：单箱脚本教师 4.35 cm 两 seed 16/16、5.5 cm 13/13；用示范 + PPO：
  - T48 全动作示范：boxes 11/48、up 48/48（cap 9.96）、flat FAIL。
  - T50 只模仿腿动作：boxes 11/48、flat FAIL、up cap 14.36。
  - T49B 验证过的盲学生初始化 + 全程示范：PPO 前低/高箱 16/16、13/16，PPO 后 2/16、0/16 —— **PPO 会丢掉已学技能**。
  - T51 单箱示范 + 冻结 M1 flat 保持：flat/rough/down 全过，up 48/48（cap 9.10），boxes 3/48。**目前最接近 M2 的配方，但 boxes 与 up cap 仍不过。**
- **T52–T58（随机箱阵教师资格）**：固定姿态/接触卸载/地形预览/迁移 B6B 10 cm 楼梯策略/轮速标定/卡滞后卸载，均未在两组独立布局同时 ≥13/16 且满足速度/饱和/卡滞。没有失败教师的数据进入 PPO。
- **T59（本轮）**：训练一个仅训练期使用的 **452 维地形扫描箱阵专家**，在随机箱阵上 32/32；用 16 万帧示范蒸馏盲 Actor：
  - T51 配方学生：boxes 1/48、flat wz .1549、up 10/48。
  - 纯 BC（无 PPO）train loss .0021，闭环 0/32。
  - 结论：盲 262 无法复现依赖 187 维 height scan 的专家动作。

逐臂数字见 `assets/t45_t59_results.md` 与 `assets/gate_table.csv`；T48–T51 原始 gate 值见 `assets/t48_t51_formal_metrics.json`。

## 4. 当前真正的卡点

1. **箱体**：随机箱阵在有地形扫描时可达；盲走纯模仿 0/32。是观测信息问题，不是奖励/探索/轮端问题。
2. **上坡**：T51 能 48/48，但轮目标饱和 9.10 s；是“会爬但不会调制轮指令”的问题，需要单独实验。
3. **合同**：M2 不过不能进 M3；改观测合同是产品级决定（真机传感器、部署输入维度、重训 M1/M2/M3）。

## 5. 约束与偏好

- 训练预算便宜（400 更新 25 min），但不要撒胡椒面；每个实验必须单变量、预注册、可判 FAIL。
- 不改门；不以训练 reward 当验收；不挑 checkpoint/seed。
- 旧工程只读；所有写入在独立 `as2w_blind` 仓库；证据八件套 + SHA。
- 真机动作需现场同意；本轮全部为仿真。
