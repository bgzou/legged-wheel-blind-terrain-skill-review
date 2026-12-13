# 背景（15 分钟版）：从 Codex 交棒到 ROUND6

## 0. 对象与合同

AS2-W 轮足机器人：18 links、17 joints、16 驱动（4 髋、4 大腿、4 小腿、4 轮），轮半径约 0.10 m。合同 V2 分 M0–M4；M0/M1 已 PASS，**M2 未过，M3 未开**。

- 部署 Actor：**262 维纯本体盲观测**（command 18 + ang 18 + gravity 18 + joint pos 96 + joint vel 96 + last action 16，6 帧历史，50 Hz）。
- Critic：452 = 262 + base_lin_vel 3 + height_scan 187（仅训练期）。
- 动作：16 维（12 腿位置 hip .25 / thigh .75 / calf .85 rad + 4 轮速度 7.56 rad/s），clip [-1,1]，腿 5 Hz / 轮 15 Hz 滤波，软限位；腿 kp/kd 55/2，轮 kd 1.0（7.56 N·m）。
- M2 门：rough / boxes / up / down 各 **≥39/48**，planar ≤0.25 m/s，cap ≤2 s，stall ≤2 s；flat 原门（无失败 ≥.9、vx<.15、vy<.12、wz<.15、零漂）。
- held-out：seeds 1701/2701/3701，16 env/seed → 48 episodes/terrain，20 s，DR 关闭、确定性均值、5 worker 只调度。

细节见 ROUND5 `../round5/assets/contract_and_gates.md`、`hardware_and_training.md`。

## 1. Codex 交棒时的状态（2026-12-12 20:20）

- ROUND4 收口：M2 总 800 更新 FAIL（flat yaw .1707、rough 40/48、boxes 0/48、up 0/48、down 48/48）。
- codex 完成 T41 准备：CPU 原生 PPO.load 验证（Actor/Critic/完整 optimizer、16 维 std/Adam 映射、step32000），未启动训练。
- 当时最优研究对照是 B 臂：继承 M1 完整 std/Adam，flat/rough/down 全过，boxes 3/48、up 11/48。

## 2. DSH 接手后的执行（2026-12-12 至 2026-12-13）

### 2.1 ROUND4 四臂（T41–T43）

| 臂 | 唯一变量 | flat | rough | down | boxes | up | 结论 |
|---|---|---|---|---|---|---|---|
| A | 12 腿 std 强制 .5 | 过 | .667 FAIL | .896 过 | 1/48 | 9/48 | FAIL |
| **B** | 继承 M1 std/Adam | **过（wz .1037）** | **.958 过** | **1.000 过** | **3/48** | **11/48** | 最佳对照 |
| C | B + forward_progress 10/3 | wz .154 FAIL | .813 过 | .500 FAIL | 1/48 | 0/48 | FAIL |
| D | B + termination -50 | 过 | .833 过 | .375 FAIL | 1/48 | 0/48 | FAIL |

结论：探索幅度（A）、前进压力（C）、失败成本（D）都被证伪；轮端扭矩/scale 由只读诊断排除（boxes 扭矩≥7 仅 1.1% 步）。

### 2.2 第六轮（T45–T58）

- T45 直行命令混合：boxes 1/48、up 0/48；不支持。
- T46 越棱奖励：boxes stall 11.86→8.72 s 但 0/48；flat yaw/rough cap 退化。
- T47 B 配方 800 更新：rough 47/48、down 48/48，boxes 0/48（cap 15.46/stall 15.22）、up 3/48。加预算不解箱体。
- T48–T51 示范辅助 PPO：单箱脚本教师 → T48 boxes 11/48（flat 失败、up 48/48 但 cap 9.96）；T50 只模仿腿动作 boxes 11/48；T49B 验证学生 PPO 前 16/16、13/16，PPO 后 2/16、0/16（**PPO 覆盖技能**）；T51 单箱示范 + 冻结 M1 flat 保持 → **flat/rough/down 全过、up 48/48（cap 9.10）、boxes 3/48**，最接近 M2 的配方。
- T52–T58 随机箱阵教师资格：固定姿态/接触卸载/地形预览/迁移 B6B 10cm 策略/轮速标定/卡滞恢复，均未在两组独立布局同时 ≥13/16；无失败教师数据进入 PPO。

### 2.3 第七轮（T59）

- 训练仅训练期使用的 **452 维地形扫描箱阵专家**（Actor 452，仅 boxes、100 个独立布局、difficulty .15、2048×1200）→ 独立布局 7301/7302 **各 16/16**（轮动作 ×0.65 后 cap .88/.84、stall 0/.1）。
- 用其 16 万帧示范蒸馏盲 Actor：T51 配方 boxes 1/48、flat wz .1549、up 10/48；**纯 BC（train loss .0021）闭环 0/32**。
- 结论：专家动作依赖 187 维地形扫描，盲 262 无法闭环复现。

### 2.4 双 Goal 执行（2026-12-13，按总任务书 G2-BLIND-V1）

**Goal A（纯盲，约 280 GPU-min）**

| 臂 | 做法 | 结果 |
|---|---|---|
| A0 | P0 核验 + 复现 | PASS；BC 0/32、专家 32/32 |
| A2 | DAgger：学生执行 + 教师标注（C=旧数据，D=旧+新） | **D boxes 26/48**（C 0/48）；D flat .854 / vx .233 / wz .322 / 零漂 FAIL；up 9/48 |
| A3 | T51 配方 + 仅 slope_up 的轮目标饱和项 | up **39/48**、stall 0，**cap 8.46 s**；flat/rough/down 过；boxes 2/48 |
| A6 | 从 32/32 单箱盲学生做箱阵 PPO（FIXED vs 四阶段课程） | 两臂 boxes **0/48**；CURR 仅延缓退化（rough 11/48、down 22/48） |
| A7 | 同起点 + BC 锚定到起点学生（每 PPO 后一步） | boxes **15/48**、flat/rough 接近 B，**down 0/48**、wz .1504/零漂 FAIL |
| A8 | 多教师纯监督（flat/rough/down=B、boxes=A2-D、up=T51），无 PPO | rough/down **48/48**、up 18/48、boxes **5/48**、flat wz .170 |
| A9 | 只读可分性探针 | 262 观测 boxes vs rough **99.19%** |
| A10 | 同 A8，但 boxes 教师换成 452 特权专家 | boxes **3/48**、rough 30/48、up 13/48（cap .8） |

**Goal B（Go2W 开源基线，约 174 GPU-min）**

- B0：锁定 robot_lab `26acb225…`(=v3.0.0)、rl_sar `376d42c9…`、预训练模型 `eda0c490…`（57 维盲、16 动作、57→512→256→128→16）。
- B1：接口 A1–A6 全 PASS（关节索引、57 维装配、前向自洽 4.97e-5、站立有界、轮符号、轮速尺度/半径）；MuJoCo 平测 7/7 条件存活，但滑移 6.56×，不适合做原生训练。
- B2：原生 Go2W **4000 更新**（Newton MJWarp，USD 预转换资产），model_3999 `278ad6d9…`，0 NaN，err_xy .696→.319–.376；dev（9102/9103/9104，24/地形）flat 24/24、rough 144/144 存活，**上楼梯 tilt p95 23.7°、下楼梯 37.2°**、其余 ≤25.3°。终止集只有 time_out/OOB，存活≠成功。
- B3/B4/B5 未执行：AS2-W 本体映射 + 严格 262 桥接 + 2×2 矩阵未覆盖；已标 SKIPPED，不伪造结论。

## 3. 当前真正的瓶颈（我们的判断，供你复核）

1. **信息不缺**：262 对 boxes vs rough 可分 99.19%（A9）。
2. **盲标签可用但教师上限 26/48**：A2-D 是最佳盲箱体教师，但它自己也只有 26/48，且同一网络在 flat/up 上退化。
3. **特权标签不可迁移**：A10 3/48、T59 纯 BC 0/32。
4. **PPO 与保持冲突**：A6 0/48、A7 down 0/48、A8 boxes 5/48。
5. **上坡 cap 与成功率脱钩**：A3 39/48/cap 8.46；A10 13/48/cap 0.8。
6. 没有单一模型同时满足 boxes 与其它地形。

## 4. 约束与偏好

- 训练预算便宜（400 更新 25 min），但不要撒胡椒面；每个实验单变量、预注册、可判 FAIL。
- 不改门；不以训练 reward 当验收；不挑 checkpoint/seed；A/B 结果不能拼成一个 M2 PASS。
- 旧工程只读；所有写入在独立 `as2w_blind`；B 在独立 `go2w_b2`；证据八件套 + SHA。
- 真机需现场同意；本轮全部仿真。
