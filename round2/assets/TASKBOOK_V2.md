# AS2-W 多地形与楼梯盲走强化学习训练任务书
## DOBOT RoverX1 recipe 方法迁移版 · 本地 Agent 执行合同

> 版本：V2 / 2026-12-12  
> 目标机器人：Unitree AS2-W（12 个腿关节 + 4 个驱动轮，16 个驱动自由度）  
> 参考方法：DOBOT RoverX1 多地形盲走训练方案  
> 训练栈：训练机现有 Isaac Lab / Isaac Sim / PyTorch / RSL-RL 环境；以运行时实际版本为准  
> GPU：单卡 NVIDIA L40 46 GB  
> 训练起点：**随机初始化（from scratch）**  
> 目标：训练一个统一的本体感知策略，覆盖平地、粗糙地面、箱体/离散障碍、上坡、下坡、上楼梯和下楼梯。  
> 本文件是本地 Agent 的执行合同。先核验环境和资产，再按 M0→M4 实施。任何未通过的验收门都不得跳过。

---

# 执行摘要：本次任务到底做什么

## 1. 项目边界

本次目标是为 AS2-W 从零训练一套统一多地形轮足运动策略。DOBOT RoverX1 recipe 是**主要方法参考**，AS2-W 是**实际训练目标平台**。

两者同为 16 自由度轮足构型，因此可以迁移 DOBOT 的方法结构：

- PPO；
- 非对称 Actor-Critic；
- Actor 使用本体状态和速度指令历史；
- Critic 训练时额外使用真实机身线速度和地形高度扫描；
- 16 维混合动作：12 路腿关节位置目标 + 4 路车轮速度目标；
- 50 Hz 策略、200 Hz 物理仿真；
- 七类地形与难度课程；
- 轮地滚动、侧滑、空转、接触、动作平滑等奖励和域随机化。

**方法结构可以参考，DOBOT 的机器人参数不能直接复制。** AS2-W 的质量、关节限位、力矩、轮速上限、标称姿态、轮胎摩擦和执行器参数必须按 AS2-W 的资料重新确定。

## 2. 当前固定的观测和动作合同

| 项目 | 当前合同 |
|---|---|
| Actor 输入 | **262 维** |
| Critic 输入 | **452 维** |
| Actor / Critic 网络 | MLP `[512, 256, 128]`，ELU |
| Actor 输出 | 16 维高斯动作 |
| 腿动作 | 12 维，关节位置目标 |
| 轮动作 | 4 维，车轮角速度目标 |
| 历史 | 6 帧，按 50 Hz 更新 |
| command | 所有地形统一为 `[vx, vy, wz]` |
| Actor 地形输入 | 不使用地形高度扫描 |
| Critic 特权信息 | 3 维真实机身线速度 + 187 维地形高度扫描 |
| 策略频率 | 50 Hz |
| 物理频率 | 200 Hz，`dt=0.005 s`，`decimation=4` |
| 回合时长 | 初始 20 s |
| 算法 | PPO |
| 训练起点 | 随机初始化；禁止加载旧楼梯策略 |

维度必须满足：

\[
o_{\mathrm{Actor}}\in\mathbb{R}^{262},\qquad
o_{\mathrm{Critic}}\in\mathbb{R}^{452}
\]

\[
452=262+3+17\times11
\]

## 3. stair_mode 的最终裁决

**当前版本不增加 `stair_mode`，不改变 Actor 的 command 语义，也不做平地/楼梯两套 command 切换。**

原因：

1. DOBOT recipe 的 262 维 Actor 输入没有 `stair_mode`。
2. 本次目标是一个统一多地形盲走策略，而不是依赖任务标签切换的楼梯专项策略。
3. 当前没有定义真机 `stair_mode` 的可靠上游来源。仿真环境知道自己生成了楼梯，不代表真机也能直接知道。
4. 把 command 从速度指令改成目标方向，会使同一输入维度在不同模式下代表不同物理量，增加训练和部署的不一致。

所有地形统一使用：

\[
command=[v_x,v_y,\omega_z]
\]

楼梯通过训练地形、课程、奖励和评测来学习，不通过新增 Actor 标签来告诉策略“现在是楼梯”。

如果未来产品明确需要任务层传入楼梯任务标记，必须另开接口变更：明确上游模块、消息字段、有效期、丢失时行为，并保证训练、仿真评测、真机推理三处完全一致。本任务不实现该扩展。

## 4. 本任务书的优先级与不允许继承的旧内容

**本 V2 任务书是本地 Agent 的唯一执行合同。** 它覆盖旧版 `06_AS2W_TRAINING_TASKBOOK_FOR_AGENT.md`，也覆盖项目输入文件中与本任务冲突的旧楼梯专项要求。

阅读 `01_PROMPT_FOR_GPT.md`、`02_CONTEXT_BRIEF.md` 和其他输入文件时，只提取本次仍有效的平台事实、环境信息和研究要求。特别注意：

- 忽略 `01_PROMPT_FOR_GPT.md` 中要求复盘上一轮楼梯专项训练、沿用其失败经验或围绕其专项问题继续设计的内容；
- 忽略 `02_CONTEXT_BRIEF.md` 中上一轮楼梯专项训练的成绩、失败结论和旧训练路线；
- `AS2W-vs-DOBOT.md` 只用于核对两台机器人的构型和参数差异，不采用其中引用旧楼梯训练结果的训练建议；
- `public-work-and-baselines.md` 只作为公开研究入口；其中出现的 stair Boolean 或位置目标方法，不得自动加入本任务的 Actor 合同；
- AS2-W 官方 URDF、当前部署配置和当前训练机实测仍然可以作为本次任务的事实来源。

本次任务不得使用或复制：

- 以前楼梯专项训练的 checkpoint、policy 权重或 optimizer 状态；
- 以前楼梯专项训练的 `stair_mode` Actor 输入；
- 以前楼梯专项训练的“楼梯时 command 改为目标方向”定义；
- 以前楼梯专项任务专用的后轮抬升 shaping、深蹲门控、阶段切换奖励；
- 以前自定义 `strict_env_*.py` 训练栈；
- 任何没有在本任务中重新核验的旧训练超参数。

可以使用的输入仅限于：AS2-W 官方 URDF/描述包、当前部署接口和硬件参数、当前项目输入资料、DOBOT RoverX1 recipe，以及可核验的公开研究资料。AS2-W 的候选 nominal 姿态如来自官方运行日志，必须标为“间接证据/待复核”，不得写成官方公开参数。

---

# D0 · 参考方法、公开研究和事实核验

## 0.1 主要方法参考：DOBOT RoverX1 recipe

文件：

`assets/DOBOT-RoverX1-recipe.md`

该文件来自用户提供材料的 OCR 整理，原文说明尚未拿到 DOBOT 训练仓库、完整配置和源码。因此：

- 262/452 维、16 维动作、MLP、频率、奖励骨架和地形类型，作为**参考方案中记录的设计**；
- 具体 API、动作处理顺序、奖励累计方式、随机化时机和每个字段的实际运行效果，仍须由本地 Agent 核验；
- 不得把 DOBOT 的 Isaac Sim/Isaac Lab 版本、双卡环境数、机器人质量、执行器参数、轮速上限或 base height 直接复制到 AS2-W。

## 0.2 必须完成的研究检查

本地 Agent 在写最终配置前，必须完成下列检查并在 `docs/research_review.md` 留下来源 URL、结论和对 AS2-W 的影响。

| 编号 | 调研内容 | 必须回答 |
|---|---|---|
| R1 | 近三年轮足 RL locomotion | 任务类型、盲走/感知输入、动作空间、轮控制方式、是否开源 |
| R2 | 非对称 Actor-Critic / 特权学习 | Actor 与 Critic 分别使用什么观测；哪些信息部署拿不到；是否有消融结果 |
| R3 | 当前训练机 Isaac Lab API | 实际版本、Manager-Based 环境、资产导入、动作项、观测历史、地形课程、RSL-RL 配置字段 |
| R4 | 可复用轮足实现 | `fan-ziqi/robot_lab` Go2-W 等配置的文件路径、动作/观测/奖励结构；逐项列出与 AS2-W 的差异 |
| R5 | 轮足 Sim-to-Real 风险 | 轮缘卡棱、摩擦、控制延迟、轮速归一化、动作滤波、轮胎半径和执行器动态 |
| R6 | 多地形与楼梯课程 | 地形类型、楼梯高度/踏面、课程升级与降级、课程停滞处理 |

起始资料：

- DOBOT 方法资料：`assets/DOBOT-RoverX1-recipe.md`
- AS2-W 与 DOBOT 参数差异：`assets/AS2W-vs-DOBOT.md`
- 公开基线：`assets/public-work-and-baselines.md`
- 轮足盲走楼梯公开研究：https://arxiv.org/abs/2402.06143
- Go2-W Isaac Lab 参考实现：https://github.com/fan-ziqi/robot_lab
- Unitree AS2-W 描述包：https://github.com/unitreerobotics/unitree_ros/tree/master/robots/as2w_description

**研究结论不得反过来改变本任务已确定的 262/452 维合同。** 如果 Agent 认为需要改变，必须先单独提交变更理由、部署影响和消融计划，不得在实现时静默增加维度。

## 0.3 AS2-W 资产事实核验

以本任务仓库中的 `assets/as2w.urdf` 和官方描述包为起点，重新解析并生成 `asset_report.json`。

当前可作为核验起点的数值：

| 项目 | AS2-W 参考值 | 属性 |
|---|---:|---|
| 驱动自由度 | 16 = 12 腿 + 4 轮 | URDF 拓扑 |
| Link / Joint | 18 / 17 | URDF 拓扑 |
| 总质量 | 26.00 kg | URDF 各 link 质量求和；确认 JT128 是否实际安装 |
| Hip 位置限位 | ±0.785 rad | URDF |
| 前腿 thigh 限位 | [-2.0, 3.492] rad | URDF |
| 后腿 thigh 限位 | [-1.3, 4.19] rad | URDF |
| Calf 限位 | [-2.7677, -0.8133] rad | URDF |
| Hip / thigh / calf / wheel effort | 60 / 60 / 90 / 15 N·m | URDF |
| Hip / thigh / calf / wheel velocity | 25 / 25 / 16.67 / 98.47 rad/s | URDF |
| 轴距 / 轮距 | 0.4238 / 0.3308 m | URDF joint origin |
| 大腿 / 小腿长度 | 0.212 / 0.212 m | URDF 几何 |
| 轮半径 | 0.086 m（简化圆柱模型） | 参考 MJCF；必须与碰撞体统一 |
| 实际轮胎半径 | 0.089 m（7 寸轮胎名义值） | 产品规格；需确认有效滚动半径 |

约束：

1. `JT128` 是 fixed link，若实际安装则质量必须保留；若实际未安装，必须重算质量、CoM 和惯量。
2. 轮关节是 continuous；策略轮速限幅与 URDF 机械速度上限是两回事。
3. AS2-W 的轮速策略目标第一版按表面速度 0.65 m/s 限制。若 `r_eff=0.086 m`：

\[
\omega_{\max}=\frac{0.65}{0.086}\approx7.56\ \mathrm{rad/s}
\]

若最终采用 `r_eff=0.089 m`，必须重新计算并在碰撞几何、动作映射、滚动奖励和评测中统一使用。

4. 官方运行日志反推的候选站姿：前 thigh 0.68 rad、后 thigh 0.76 rad、calf -1.44 rad，hip 分别约为 FL -0.177、FR +0.173、RL -0.171、RR +0.188 rad。该组数值不是官方 URDF 的 nominal 字段，M0 必须通过 FK、静态站立和部署配置复核。

---

# D1 · M0–M4 训练阶段

## 1.1 单卡算力规划

- 只使用单卡 NVIDIA L40 46 GB。
- 先测试 1、512、1024、2048 env；若 2048 稳定，再测试 4096。
- 2048 是正式训练的初始默认值；4096 只有在 100 iteration benchmark 无 OOM/NaN，显存峰值低于 42 GB，且吞吐确实提升时才采用。
- 每次记录 GPU 显存峰值、仿真步吞吐、PPO update 时间、总 iteration 时间。
- 不要在没有实测前承诺训练总时长。

## 1.2 阶段安排

| 阶段 | 目标 | 地形 | 初始 env 数 | 迭代起始预算 | 起点 | 通过门 |
|---|---|---|---:|---:|---|---|
| M0 | 资产、动作、观测、执行器和环境自检 | 平地 | 1→512 | 不做正式 PPO | 无策略 | 16 DoF、站姿、动作符号、维度、reset、10 s 稳定运行全部通过 |
| M1 | 学会平地站立、滚动、转向和速度跟踪 | flat | 512→2048 | 600–800 | **随机初始化** | 平地速度跟踪、零指令站立、无频繁跌倒 |
| M2 | 普通多地形泛化 | flat / rough / boxes / slope up/down | 2048 | 800–1200 | 仅加载本次 M1 best | 五类地形分别达到评测门，速度跟踪不明显退化 |
| M3 | 楼梯上下行课程 | 加 stairs up/down | 2048 | 1200–1800 | 仅加载本次 M2 best | 0.10 m 连续楼梯稳定；再逐级推进 0.12–0.16 m |
| M4 | 七类地形统一混合训练 | 七类地形 | 2048；可升 4096 | 800–1200 | 仅加载本次 M3 best | 多地形总体成功率、楼梯成功率和平地保持率均达标 |

上述 iteration 是训练预算起点，不是保证收敛的承诺。每阶段是否完成以固定评测和轨迹判读为准，不以 iteration 数或 total reward 单独判定。

## 1.3 训练起点与 checkpoint 规则

- M1 必须随机初始化 Actor、Critic 和 PPO optimizer。
- M2、M3、M4 可以 warm-start 前一阶段在**本次训练任务中**生成的 best checkpoint。
- 阶段间观测维度、动作顺序、滤波和动作映射必须保持不变。
- 不允许从旧楼梯专项模型、旧 optimizer、旧 replay 数据或旧训练状态恢复。
- 若 M2/M3/M4 改了 Actor/Critic 输入维度或动作语义，必须作为新实验重新初始化，不得直接加载旧权重。

## 1.4 命令课程

所有地形使用同一组 command 语义：

\[
command=[v_x,v_y,\omega_z]
\]

建议范围：

| 阶段 | vx (m/s) | vy (m/s) | wz (rad/s) | 说明 |
|---|---:|---:|---:|---|
| M1 | ±0.30 | ±0.10 | ±0.40 | 平地起步 |
| M2 | ±0.50 | ±0.15 | ±0.60 | 普通多地形 |
| M3 | ±0.50 | ±0.15 | ±0.60 | 楼梯课程，不改变语义 |
| M4 | ±0.65 | ±0.20 | ±0.80 | 最终混合范围；不得超过轮速和本体能力 |

- command 每 10 s 重新采样。
- 10% 环境使用零速度站立 command。
- 训练和评测必须记录 command 与实际 base velocity。
- command 在机器人 base frame 下定义；若导航输出 world frame 速度，由上游接口或统一的 command adapter 转到 base frame，不能在 Actor 里混用坐标系。
- 不因楼梯地形改变 command 三维量的含义。

---

# D2 · Actor / Critic 观测合同

## 2.1 Actor：262 维

Actor 只使用部署时可获得的本体观测和速度 command。

| 观测项 | 单帧维度 | 历史帧数 | 总维度 | 缩放 | 初始噪声 |
|---|---:|---:|---:|---:|---|
| command `[vx, vy, wz]` | 3 | 6 | 18 | 1.0 | 0 |
| base_ang_vel | 3 | 6 | 18 | 0.25 | ±0.20（按原始物理量核对注入位置） |
| projected_gravity | 3 | 6 | 18 | 1.0 | ±0.05 |
| joint_pos | 16 | 6 | 96 | 1.0 | 腿 ±0.01 rad；轮位置槽为 0 |
| joint_vel | 16 | 6 | 96 | 腿 0.05；轮 0.02 起步 | 腿 ±1.5 rad/s；轮 ±0.3 rad/s |
| last_filtered_action | 16 | 1 | 16 | 1.0 | 0 |
| **合计** | | | **262** | | |

维度计算：

\[
6(3+3+3+16+16)+16=262
\]

实现约束：

1. 历史按 50 Hz 策略周期更新，不得在 200 Hz 物理子步重复推进。
2. 六帧覆盖约 120 ms 的历史窗口；最早与最新帧采样时刻相差 100 ms。
3. `joint_pos` 的 12 个腿关节使用 `q-q_nominal`；4 个连续旋转轮的位置槽恒置零。
4. `joint_vel` 保留 12 个腿速度和 4 个轮速度。
5. `last_filtered_action` 是上一策略周期 16 维滤波后、尚未做物理量映射的动作。
6. Actor 不接收 base_lin_vel 真值、height_scan、contact force、terrain friction 或 terrain id。
7. `command` 在所有地形上始终表示 `[vx,vy,wz]`，禁止按地形切换语义。
8. reset 时历史 buffer 必须用当前 reset 观测初始化，不能混入上一个 episode 的历史。

## 2.2 Critic：452 维

Critic 使用 Actor 结构相同的无噪声本体观测，并增加 DOBOT recipe 中的两类特权信息。

| Critic 输入 | 维度 | 缩放 | 来源 |
|---|---:|---:|---|
| clean proprioceptive observation | 262 | 与 Actor 相同 | 不加观测噪声 |
| base_lin_vel | 3 | 2.0（按 DOBOT recipe 起步） | 仿真 root 真值，机身坐标系 |
| height_scan | 187 | 先按扫描量程归一化 | 17×11 高度栅格 |
| **合计** | **452** | | |

高度扫描起始规格：

- 17×11 = 187 个采样点；
- DOBOT recipe 记录的扫描区域约 1.6 m × 1.0 m，间距约 0.1 m；
- 扫描只进入 Critic，不进入 Actor；
- AS2-W 的扫描参考高度必须按 AS2-W base 几何和 nominal 站姿校准。DOBOT 的 0.47 m 不能直接作为 AS2-W 的 base height；
- 输出 shape、坐标系、相对高度定义、裁剪范围和 NaN 处理必须写入 `obs_action_contract.json`。

**第一版不增加** `base_height`、`goal_rel_pos`、`wheel_contact_force`、`terrain_friction`、`terrain_id` 等额外 Critic 输入。若以后要做消融实验，应另建实验配置，不能改变本版 452 维基线。

## 2.3 Actor / Critic 组装和部署边界

- RSL-RL 的 Actor observation group 指向 `policy`（262 维、有噪声）。
- Critic observation group 指向 `critic`（452 维、无噪声本体 + 特权信息）。
- 部署只导出 Actor；真机不需要 height scanner 或仿真接触力。
- 导出模型必须同时保存观测顺序、缩放、历史长度、动作顺序、滤波和 scale 的合同文件。
- 部署推理必须用 262 维输入。任何维度不一致都应拒绝加载，不允许补零凑维度。

---

# D3 · 16 维动作、标称姿态和执行器

## 3.1 动作顺序

| 索引 | 关节 | 索引 | 关节 |
|---:|---|---:|---|
| 0–2 | FL_hip, FL_thigh, FL_calf | 3–5 | FR_hip, FR_thigh, FR_calf |
| 6–8 | RL_hip, RL_thigh, RL_calf | 9–11 | RR_hip, RR_thigh, RR_calf |
| 12 | FL_foot wheel | 13 | FR_foot wheel |
| 14 | RL_foot wheel | 15 | RR_foot wheel |

关节名以 AS2-W URDF 为准，不得照搬 Go2-W 的 `_joint` 后缀。策略索引到硬件电机索引的映射必须通过实际电机编号表核对，不能凭腿的排列顺序猜测。

## 3.2 Nominal pose

初始候选值：

| 腿 | hip (rad) | thigh (rad) | calf (rad) |
|---|---:|---:|---:|
| FL | -0.177 | 0.68 | -1.44 |
| FR | +0.173 | 0.68 | -1.44 |
| RL | -0.171 | 0.76 | -1.44 |
| RR | +0.188 | 0.76 | -1.44 |

这些是从运行日志反推的候选站姿，不是 URDF 的默认角。M0 必须检查：

- FK 后四轮是否能在同一平面正常接地；
- 关节角是否落在 URDF 限位内；
- calf 是否远离上下软限位；
- 站立时 base height 是否与实际站立高度相符；
- JT128 是否计入质量和 CoM；
- 左右 hip 符号是否与实际硬件映射一致。

若实际部署使用不同站姿，以当前部署配置和实测站立姿态为准，并重新生成合同文件。

## 3.3 腿部动作

DOBOT 的结构为位置偏移：

\[
q_{\mathrm{target}}=q_{\mathrm{nominal}}+s_{\mathrm{leg}}a_{\mathrm{filt}}
\]

AS2-W 第一版候选 scale：

| 关节组 | scale (rad/action) | 动作 ±1 对应偏移 |
|---|---:|---:|
| hip | 0.125 | ±0.125 rad |
| front thigh | 0.25 | ±0.25 rad |
| rear thigh | 0.25 | ±0.25 rad |
| calf | 0.20 | ±0.20 rad |

- 腿部动作先 clip 到 [-1,1]。
- 映射后再按 URDF 软限位做安全裁剪。
- 软限位建议从硬限位内缩 10% 起步；实际 margin 由 M0 检查。
- 不允许把 calf 目标设到 0 rad，也不允许策略目标超过 `[-2.7677,-0.8133]`。
- 上述 scale 是仿真初值，需检查动作满量程时每个关节的可达性和饱和率。

## 3.4 车轮动作

\[
\dot q_{\mathrm{wheel,target}}
=7.56\,a_{\mathrm{wheel,filt}}\quad \mathrm{rad/s}
\]

第一版约束：

- 轮动作 clip：[-1,1]；
- 轮速目标：[-7.56,+7.56] rad/s；
- 轮机械速度上限 98.47 rad/s 不是策略目标上限；
- `r_eff=0.086 m` 时，7.56 rad/s 对应约 0.65 m/s 理想轮缘速度；
- 轮速 scale、轮半径、滚动奖励和评测必须使用同一组 `r_eff`；
- 每个轮子的符号单独验证，不得假设四轮方向映射完全相同。

## 3.5 动作滤波

DOBOT recipe 的滤波参考为：腿 5 Hz、轮 15 Hz。按 50 Hz 更新周期计算：

\[
\alpha=1-\exp(-2\pi f_c\Delta t)
\]

其中 `Δt=0.02 s`：

| 动作组 | 截止频率 | EMA alpha |
|---|---:|---:|
| 腿 | 5 Hz | 约 0.467 |
| 轮 | 15 Hz | 约 0.848 |

滤波公式：

\[
a_{\mathrm{filt},t}
=\alpha a_{\mathrm{clip},t}
+(1-\alpha)a_{\mathrm{filt},t-1}
\]

注意：

1. 以上 alpha 只适用于每 20 ms 更新一次的滤波器。
2. 如果实际部署的滤波器更新周期或公式不同，训练必须复现部署实现，不能只匹配一个名义截止频率。
3. M0 必须用阶跃输入核验滤波器输出，并记录 raw / clip / filtered action。
4. 不得沿用未核验的旧任务 `alpha=0.60`。本版默认按 DOBOT 的 5 Hz / 15 Hz 起步；部署代码核验后再确定最终数值。

## 3.6 执行器参数

AS2-W 的 URDF effort / velocity limit 作为仿真硬约束：

| 关节组 | effort limit | velocity limit |
|---|---:|---:|
| hip | 60 N·m | 25 rad/s |
| thigh | 60 N·m | 25 rad/s |
| calf | 90 N·m | 16.67 rad/s |
| wheel | 15 N·m | 98.47 rad/s |

Kp/Kd、armature、frictionloss 不属于 URDF 已知事实，必须从当前部署配置和模型文件核对。

若本地暂时找不到完整部署配置，以下只允许作为**待验证初值**：

| 关节组 | Kp | Kd | armature | frictionloss |
|---|---:|---:|---:|---:|
| hip / thigh / calf | 55 | 2.0 | 0.01（参考值） | 0.5（参考值） |
| wheel | 0 | 0.5 | 0.002（参考值） | 0.15（参考值） |

Agent 必须在 `actuator_review.md` 中说明每个值的来源、单位、是否与部署一致。禁止把参考 MJCF 值写成硬件事实。

---

# D4 · PPO 和奖励函数

## 4.1 PPO 与网络

第一版按 DOBOT recipe 的配置骨架起步；原始资料来自 OCR，具体版本字段由 Agent 在当前环境核对。

| 参数 | 初始值 |
|---|---:|
| algorithm | PPO |
| rollout steps / env | 24 |
| gamma | 0.99 |
| GAE lambda | 0.95 |
| clip_param | 0.2 |
| value_loss_coef | 1.0 |
| entropy_coef | 0.0003 |
| learning_rate | 1.0e-3，adaptive |
| desired_kl | 0.01 |
| max_grad_norm | 1.0 |
| learning epochs | 5 |
| mini-batches | 8 |
| Actor hidden dims | [512, 256, 128] |
| Critic hidden dims | [512, 256, 128] |
| activation | ELU |
| initial action std | 0.5 |
| empirical / observation normalization | 默认关闭；确认部署不依赖运行时统计量 |

若训练出现 KL 长期过高、动作标准差快速塌缩、value loss 发散或饱和率过高，先保存现场并报告，再按小步调整学习率（例如降至 5e-4）。不能未经记录就同时改变多个 PPO 参数。

动作分布为状态无关对角高斯分布作为第一版。若 RSL-RL 当前版本不支持 recipe 中的标准差投影或动作均值边界惩罚，不要伪造配置字段；先使用标准 PPO 跑通基线，并把缺失项记入差异表。

## 4.2 奖励设计原则

- 第一版复用 DOBOT recipe 的 26 项奖励骨架。
- 按 AS2-W 的质量、力矩、轮速、轮半径和站姿重标定必要的物理尺度。
- 不增加 stair_mode 条件分支。
- 不增加楼梯专用目标方向 command。
- 不复制旧楼梯专项训练的后轮抬升 shaping、深蹲门控或自定义阶段奖励。
- 每项奖励必须记录 raw value、weighted value 和 episode sum。
- 先核对每项函数的单位和数量级，再调权重。
- 标准 RewardManager 是否乘 `env.step_dt`，必须按当前 Isaac Lab 实际实现确认；不能只根据权重数值猜测。

## 4.3 26 项奖励基线

以下权重是 DOBOT recipe 记录的起始值，不是 AS2-W 已验证最优值。AS2-W 需要按实际量纲和 effort limit 检查。

| # | reward term | 初始权重 | 主要定义 |
|---:|---|---:|---|
| 1 | track_lin_vel_xy | +3.0 | `exp(-||v_xy-v_cmd||² / 0.25)` |
| 2 | track_ang_vel_z | +1.5 | `exp(-(wz-wz_cmd)² / 0.25)` |
| 3 | lin_vel_z | -2.0 | base 竖直速度平方 |
| 4 | ang_vel_xy | -0.05 | base roll/pitch 角速度平方 |
| 5 | flat_orientation | -0.10 | projected gravity 水平分量平方 |
| 6 | base_height | -5.0 | base 相对局部地面的高度偏差；AS2-W 候选目标约 0.39 m，M0 实测后确定 |
| 7 | leg_torques | -2.0e-4 | 12 路腿关节力矩平方 |
| 8 | wheel_torques | -5.0e-5 | 4 路轮关节力矩平方 |
| 9 | joint_power | -2.0e-5 | 16 路关节绝对机械功率 |
| 10 | leg_acceleration | -2.5e-7 | 腿关节角加速度平方 |
| 11 | wheel_acceleration | -2.5e-9 | 轮关节角加速度平方 |
| 12 | filtered_action_rate | -0.01 | 滤波后动作一阶差分平方 |
| 13 | raw_action_saturation | -2.0e-3 | raw action 超出各动作组 clip 范围的超限量 |
| 14 | stand_still | -0.25 | command 近零时，腿接近 nominal 且轮速接近零 |
| 15 | hip_deviation | -0.15 | hip 相对 nominal 偏差平方 |
| 16 | leg_deviation | -0.03 | 腿关节相对 nominal 偏差平方 |
| 17 | leg_position_limits | -5.0 | 腿关节软限位惩罚 |
| 18 | wheel_velocity_limits | -0.01 | 轮速接近策略限速时惩罚，soft ratio 初值 0.90 |
| 19 | trunk_hip_contacts | -1.0 | base 或 hip 非期望接触 |
| 20 | thigh_contacts | -0.50 | thigh 非期望接触 |
| 21 | calf_contacts | -0.10 | calf 非期望接触 |
| 22 | wheel_contact_forces | -2.0e-4 | 轮接触力过大惩罚；150 N 仅作初始阈值，需检查传感器量纲 |
| 23 | wheel_rolling | -0.10 | 触地轮纵向滚动残差，基于 `v_long-r_eff*omega` |
| 24 | wheel_lateral_slip | -0.10 | 触地轮侧向滑移；低侧向 command 时重点计算 |
| 25 | wheel_air_spin | -1.0e-4 | 轮悬空时惩罚过大轮速 |
| 26 | termination | -200 | 非 timeout 失败终止的一次性惩罚 |

实现说明：

- `wheel_rolling` 必须按每个轮子的实际转轴和运动方向计算，不能统一套一个未经验证的符号。
- `wheel_lateral_slip` 必须在轮接触状态有效时计算。
- `wheel_air_spin` 只惩罚悬空空转，不应惩罚楼梯正常跨越时短暂离地。
- 楼梯 riser 接触可能是正常接触；若 `calf_contacts` 会把正常跨越全部判为异常，先检查接触几何和传感器，再决定是否对合法接触做 mask。
- `base_height` 使用局部地形高度参考，不能使用世界坐标固定 z。
- `base_height` 的 AS2-W 目标值必须先通过 M0 静态站立验证，不直接照抄 DOBOT 的 0.47 m。
- `raw_action_saturation` 必须按腿 [-1,1]、轮 [-1,1] 两组阈值计算。
- 不要因某一奖励项暂时无法可靠计算而写入错误数据；先关闭该项并保留日志。

---

# D5 · 七类地形和难度课程

## 5.1 七类地形

M3/M4 使用七类地形：

| 地形 | M4 初始采样比例 | 初始参数 |
|---|---:|---|
| flat | 0.25 | 平地基线 |
| random_rough | 0.20 | 高度噪声逐步增加；起始 ±0.02–0.05 m |
| boxes | 0.15 | 障碍高度 0.03–0.12 m，宽度和间距随机 |
| slope_up | 0.10 | 逐步增加坡度 |
| slope_down | 0.10 | 逐步增加坡度 |
| stairs_up | 0.10 | 台阶高 0.05–0.16 m，踏面 0.30 m |
| stairs_down | 0.10 | 台阶高 0.05–0.16 m，踏面 0.30 m |
| **合计** | **1.00** | |

M2 暂不启用楼梯时，五类地形比例：

- flat 0.25；
- random_rough 0.25；
- boxes 0.20；
- slope_up 0.15；
- slope_down 0.15。

## 5.2 地形生成初始参数

以 DOBOT recipe 的地形布局作为起始参考，按 AS2-W 任务验证：

| 参数 | 初始值 |
|---|---:|
| terrain tile | 8 m × 8 m |
| num_rows | 10 |
| num_cols | 20 |
| horizontal_scale | 0.10 m |
| vertical_scale | 0.005 m |
| environment spacing | 2.5 m |
| stairs tread depth | 0.30 m |
| stairs height | 0.05–0.16 m |
| stairs width | 至少 2.5 m |
| 前后进出平台 | 0.5–1.0 m 起步 |
| boxes height | 0.03–0.12 m |
| random rough 起始高度 | ±0.02–0.05 m |

楼梯必须可视化核对。若 heightfield 的 vertical scale 造成台阶高度量化或边缘失真，应使用 mesh 生成直线楼梯。不能只凭 terrain config 名称认定生成了正确楼梯。

上坡、下坡和粗糙地形的最终参数应在 `terrain_spec.yaml` 中明确列出，不能只写“随机地形”。

## 5.3 难度课程

- 使用地形难度行组织从易到难的地形。
- 初始 `max_init_terrain_level=1` 作为 DOBOT 基础配置的起点；必须检查当前 Isaac Lab 版本对该字段的真实定义。
- 课程依据完整 episode 的结果更新，不按固定 iteration 数硬升级。
- 速度任务可先参考 DOBOT 的距离规则：行进距离超过 4.0 m 且无失败则升级；行进距离明显不足则降级。必须明确 command 速度、episode 时长和距离统计定义。
- 楼梯任务按实际完成情况升级难度；不得只因 episode timeout 或短暂碰到顶部就判定成功。
- 每个难度等级需要足够完整 episode 样本后再更新。默认每个 terrain-level 至少 128 个完整 episode；不足时延长统计窗口。
- 连续三个统计窗口无提升时，冻结课程并检查动作饱和、轮速、接触、地形几何、观测和奖励日志；不得直接无限增加 iteration。
- 不得在训练初期均匀抽取全部最高难度。

## 5.4 楼梯课程

楼梯先从低台阶开始，再逐级开放：

| 子阶段 | 单级/连续楼梯高度 | 目标 |
|---|---|---|
| S0 | 0.05–0.08 m | 确认接触和跨越行为正常 |
| S1 | 0.08–0.10 m | 连续楼梯稳定通过 |
| S2 | 0.10–0.12 m | 提升楼梯成功率 |
| S3 | 0.12–0.14 m | 更高台阶泛化 |
| S4 | 0.14–0.16 m | 当前阶段上限挑战 |

每一级必须同时包含上楼和下楼测试。单级台阶成绩与连续楼梯成绩分开统计，不能互相替代。

---

# D6 · 域随机化和终止条件

## 6.1 域随机化

先从小范围开始，再逐步打开。不要在 M1 初期同时随机化所有变量。

| 随机对象 | M1 | M2–M4 起始范围 | 时机/备注 |
|---|---|---|---|
| 全身质量 | ±3% | ±5–10% | startup；JT128 质量单独核实 |
| 惯量 | ±5% | ±10% | startup |
| base CoM | 固定 | x/y ±0.02 m，z ±0.01 m | startup |
| wheel static friction | 固定参考值 | 0.35–0.70 | startup；AS2-W 参考 MJCF 值不是官方实测 |
| wheel dynamic friction | 固定参考值 | 0.25–0.55 | startup；与 static friction 分开 |
| restitution | 0 | 0–0.05 | startup |
| Kp/Kd | ±5% | ±10% | reset；以部署值为中心 |
| motor strength | ±5% | ±10% | reset |
| armature | 固定待核验值 | ±20% | startup |
| frictionloss | 固定待核验值 | ±20% | startup |
| actuator delay | 0–1 physics step | 0–3 physics steps（0–15 ms） | reset；延迟位置必须明确 |
| joint position offset | ±0.005 rad | ±0.01 rad | reset |
| root roll/pitch | ±0.02 rad | ±0.05 rad | reset |
| root yaw | ±0.05 rad | ±0.15 rad | reset |
| root vx/vy | ±0.05 m/s | ±0.20 m/s | reset |
| root wz | ±0.05 rad/s | ±0.20 rad/s | reset |
| 外力扰动 | 关闭 | 每 6–10 s，水平速度扰动 0–0.4 m/s | interval |
| Actor 观测噪声 | 按 D2 | 按 D2 | observation |

说明：

1. DOBOT 的 wheel friction 0.60–1.20 / 0.50–1.00 不直接用于 AS2-W。AS2-W 的参考 MJCF 摩擦约 0.35，且轮缘卡棱是需要排查的仿真风险。
2. 上表摩擦区间只是工程起始范围，不能标为真实轮胎实测参数。
3. 先只对四个 wheel body 随机化接触材料；其他 link 的接触材料保持可控。若要扩展到全身，单独做实验。
4. 延迟必须明确加在 action、position/velocity target 还是 actuator output 上；记录 command stamp 和生效时刻。
5. 质量变化与惯量变化的执行顺序要确认，避免重复或不一致地修改惯量。

## 6.2 终止条件

| 条件 | 初始判据 | 处理 |
|---|---|---|
| time_out | episode 20 s | 时间截断，不算失败惩罚 |
| trunk_contact | base_link 持续非期望接触 | 失败终止 |
| hip_contact | 任意 hip 持续非期望接触 | 失败终止 |
| bad_orientation | roll 或 pitch 超过 80° | 失败终止 |
| low_clearance | base 相对局部地面净空低于 0.15 m | 失败终止；先核对测量定义 |
| NaN/Inf | 状态、观测或动作出现非有限值 | 立即终止并记录环境 ID |
| wheel off-ground | 轮离地 | 不单独终止；楼梯跨越允许短时离地 |

接触尖峰可以使用 2–3 个物理步确认，但不能用过长滤波掩盖真实碰撞。失败终止惩罚只作用于非 timeout 失败。

---

# D7 · 评测协议与阶段验收

## 7.1 固定评测集

每次阶段评测使用固定 seed 和 held-out 地形参数：

- 每类地形至少 10 个完整 episode；
- 每个正式 checkpoint 至少 3 个随机种子；
- 楼梯按高度、上/下行、单级/连续楼梯分别统计；
- held-out 地形改变障碍位置、粗糙度、坡度、台阶高度、起始位置和轮胎摩擦；
- 标准评测关闭随机化；鲁棒性评测再开启域随机化；
- 不允许用训练环境上的 reward 代替 held-out 成功率。

## 7.2 统一指标

| 指标 | 定义 |
|---|---|
| success rate | 完成该地形任务且未触发失败终止的 episode 比例 |
| vx/vy/wz RMSE | 实际 base velocity 与 command 的误差 |
| base height | base 相对局部地面的高度分布 |
| orientation | roll/pitch 分布和超限时长 |
| wheel speed saturation | 轮目标速度达到策略限幅附近的采样比例 |
| wheel slip ratio | `abs(v_long-r_eff*omega)/max(abs(v_long),0.1)` |
| contact duration | 四轮接触时间比例和短时离地时长 |
| torque RMS | 每个关节的力矩 RMS |
| action saturation | raw action 超出 clip 范围的比例 |
| fall rate | 非 timeout 失败 episode 比例 |
| stair completion | 完整越过楼梯并在出口平台稳定保持至少 0.6 s |

楼梯评测的出口平台判据只用于离线评测，不进入 Actor 输入，也不改变 command 语义。

## 7.3 阶段通过门

| 阶段 | 通过门 |
|---|---|
| M0 | 16 个驱动关节和顺序核对通过；nominal pose 可达；四轮方向逐个确认；观测 262/452；动作 16；1 env 连续运行 10 s 无 NaN/Inf、明显穿透或异常接触 |
| M1 | 平地至少 90% episode 无失败；vx RMSE <0.15 m/s；vy RMSE <0.12 m/s；wz RMSE <0.15 rad/s；零指令时不持续漂移 |
| M2 | rough / boxes / slope_up / slope_down 各自成功率至少 80%；速度 RMSE 不超过 0.25 m/s；无明显轮缘卡棱或轮速长期饱和 |
| M3 | 0.10 m 连续上楼和下楼成功率至少 80%；0.12 m 达到至少 70%；0.14–0.16 m 逐级记录结果，不以训练时长替代验收 |
| M4 | 七类地形总体成功率至少 90%；0.12 m 连续楼梯上/下行成功率至少 80%；平地性能相对 M1 下降不超过 5%；没有明显的力矩或轮速异常 |

这些门是本项目的工程验收目标，不是 DOBOT 论文或公开资料已经保证的结果。未通过时必须保留失败记录，按 D9 回退，不得修改评测口径使其通过。

## 7.4 必须保存的评测证据

- `eval_summary.json`
- `eval_episodes.csv`
- `terrain_spec.yaml`
- `trajectory.npz` 或等价逐步轨迹
- 每个地形的成功/失败可视化
- `stage_review.md`

轨迹至少包含：base pose/velocity、joint q/dq/tau、command、action raw/clip/filtered、wheel target/actual velocity、contact、terrain id/level、终止原因。

---

# D8 · Isaac Lab 文件级实现规格

## 8.1 实现原则

- 使用当前训练机已安装的 Isaac Lab 和 RSL-RL。
- 优先采用 Manager-Based 环境组织观测、动作、奖励、终止、事件和课程。
- 不修改 Isaac Lab 安装目录。
- 不复用旧的 `strict_env_*.py` 自定义训练栈。
- 先检查当前项目是否已有等价目录；复用现有结构，不为符合下面的示例而复制重复文件。
- 不根据旧文档猜 API。Agent 必须在实际 Python 环境中检查类、字段和函数签名。

## 8.2 建议文件结构

```text
source/as2w_rl/
  as2w_rl/
    __init__.py
    assets/
      __init__.py
      as2w.py
    tasks/
      manager_based/
        locomotion/
          as2w/
            __init__.py
            as2w_env_cfg.py
            mdp/
              __init__.py
              actions.py
              observations.py
              rewards.py
              terminations.py
              events.py
              curriculum.py
            agents/
              __init__.py
              rsl_rl_ppo_cfg.py
scripts/
  check_as2w_asset.py
  check_as2w_actions.py
  check_as2w_observations.py
  check_as2w_filter.py
  check_as2w_wheel_sign.py
  check_as2w_env.py
  eval_as2w.py
assets/
  as2w.urdf
  meshes/
outputs/
  logs/
  checkpoints/
  eval/
  manifests/
docs/
  research_review.md
  actuator_review.md
  obs_action_contract.md
  README_TRAINING.md
```

## 8.3 各文件职责

| 文件 | 职责 |
|---|---|
| `assets/as2w.py` | URDF/USD 资产、关节列表、初始状态、执行器组和碰撞配置 |
| `as2w_env_cfg.py` | ManagerBasedRLEnvCfg、场景、物理频率、episode、动作/观测/奖励/终止/事件/课程配置 |
| `mdp/actions.py` | 腿部位置动作、车轮速度动作、分组 clip、IIR 滤波、目标限幅和日志 |
| `mdp/observations.py` | 262 维 Actor、452 维 Critic、历史 buffer、噪声和缩放 |
| `mdp/rewards.py` | DOBOT 26 项奖励骨架的 AS2-W 实现 |
| `mdp/terminations.py` | timeout、碰撞、姿态、低净空和 NaN 终止 |
| `mdp/events.py` | 质量、惯量、CoM、摩擦、增益、延迟、初始状态和推扰随机化 |
| `mdp/curriculum.py` | 地形等级和难度课程 |
| `agents/rsl_rl_ppo_cfg.py` | Actor/Critic 网络与 PPO 配置 |
| `scripts/check_as2w_*.py` | 资产、动作、观测、滤波、轮方向和环境自检 |
| `scripts/eval_as2w.py` | 固定 held-out 评测并输出 CSV/JSON/轨迹 |

## 8.4 资产配置要求

- 使用当前仓库中的 AS2-W URDF 和本地官方 meshes。
- 转换 USD 后打印所有 link、joint、mass、inertia、joint limit、effort 和 velocity。
- 核对 18 links、17 joints、16 actuated DoF。
- 核对 `JT128` fixed joint 是否保留，以及质量是否计入。
- 关节名称必须与 URDF 完全一致。
- 四轮碰撞体半径、宽度、轴向和 `r_eff` 必须一致。
- collision mesh 必须可视化检查；不允许只检查 URDF 能否导入。
- nominal pose reset 后检查四轮接地、base height、膝关节 margin 和碰撞体穿透。

## 8.5 动作实现要求

必须提供两个动作组：

1. `LegPositionActionTerm`：12 维；clip [-1,1]；按 5 Hz 参考滤波；按关节组 scale 映射为位置目标；按 URDF soft limit 裁剪。
2. `WheelVelocityActionTerm`：4 维；clip [-1,1]；按 15 Hz 参考滤波；乘 7.56 rad/s；按策略轮速上限裁剪。

如果实际部署动作后处理不同，必须先比较并统一训练/部署合同。不能在 Runner 统一 clip 16 维，因为腿和轮的物理映射不同。

必须保留 raw、clipped、filtered、physical target 四组数据。

## 8.6 观测实现要求

必须提供：

- `policy`：262 维，有噪声；
- `critic`：452 维，无噪声本体观测 + base_lin_vel + height_scan；
- 6 帧历史；
- 轮位置槽置零；
- 轮速度独立缩放；
- last_filtered_action；
- reset 时历史 buffer 正确初始化。

在环境 reset 和 step 后检查 shape、dtype、device、finite values。输出实际拼接顺序和每段维度。

## 8.7 PPO 配置和任务注册

- Actor/Critic 均使用 `[512,256,128]`、ELU。
- 使用 262 / 452 对应的 observation groups。
- `clip_actions=None`，分组 clip 在 action term 内执行。
- 初始 rollout 24 steps/env。
- 任务可注册为：
  - `AS2W-Blind-Flat-v0`
  - `AS2W-Blind-Rough-v0`
  - `AS2W-Blind-Stairs-v0`
  - `AS2W-Blind-MultiTerrain-v0`

四个 task id 只是不同地形配置入口，**必须共用相同的 Actor/Critic 维度、动作顺序和 command 语义**。如果用一个 task id + stage config 更简单，也可以采用，但不能因此改变策略合同。

---

# D9 · 本地 Agent 执行步骤

## 9.1 Step 0：读取资料和核验环境

必须按以下顺序读取：

1. `00_READ_ME_FIRST.md`：只读取项目入口和文件索引。
2. `01_PROMPT_FOR_GPT.md`：只读取平台目标、R1–R6 调研范围和原始交付背景；忽略其中关于上一轮楼梯专项训练的复盘要求，以及任何与本 V2 合同冲突的参数或设计。
3. `02_CONTEXT_BRIEF.md`：只读取当前训练机、资产和工具信息；忽略上一轮楼梯专项训练的成绩、失败结论和旧训练路线。
4. `03_EVIDENCE_MAP.md`：只用于核对事实等级；不得将旧训练结论当作本次设计前提。
5. `04_OPEN_QUESTIONS.md`：只把尚未核实的硬件/环境问题作为待核验项；不沿用其中由旧楼梯训练引出的专项奖励和模式建议。
6. `05_GLOSSARY.md`：术语参考。
7. `assets/AS2W-hardware.md`：优先核对 URDF 物理事实；候选站姿需独立验证。
8. `assets/AS2W-vs-DOBOT.md`：只使用构型与物理参数对照，不使用旧训练结论。
9. `assets/public-work-and-baselines.md`：作为研究入口；不要将其中其他论文的 stair Boolean 方案混入 DOBOT 观测合同。
10. `assets/DOBOT-RoverX1-recipe.md`：本次主要方法参考。
11. 本 V2 任务书：唯一执行合同；冲突时以本文件为准。

随后：

- 运行训练机已有 `bin/doctor.sh`；
- 检查 `tools/remote.py --help`，复用已有远程执行工具；
- 用训练机 `bin/py` 检查 Python、torch、CUDA、Isaac Sim、Isaac Lab、RSL-RL 的实际版本；
- 检查 L40 型号和显存；
- 检查 URDF 和 meshes 的路径及 hash；
- 生成 `environment_report.json`；
- 不重装 Isaac Sim、Torch 或 Isaac Lab；环境异常先报告完整错误和版本。

不要把 `Isaac Lab 28.0.0` 自动解释为某个官方 API 版本。以 `import`、安装包元数据和实际源码为准。

## 9.2 Step 1：资产自检

完成以下项目后生成 `asset_report.json`：

- URDF 解析；
- URDF→USD 转换；
- link/joint/mass/inertia/limit/effort/velocity 打印；
- 18 links / 17 joints / 16 actuated DoF 核对；
- JT128 核对；
- 四轮轴向和正方向核对；
- 轮半径和碰撞体核对；
- nominal pose FK 和静态站立；
- 所有关节目标范围检查。

任何关节顺序、轴向或质量错误都必须先修复，不能靠 reward 或策略学习补偿。

## 9.3 Step 2：动作和观测自检

必须自动通过：

- action dim = 16；
- Actor obs dim = 262；
- Critic obs dim = 452；
- 6 帧历史按 50 Hz 推进；
- wheel joint position slots 恒为 0；
- wheel speed 目标最大值 = 7.56 rad/s（如 `r_eff` 改变则重新计算）；
- 轮速正负方向逐轮核对；
- 腿和轮分组 clip 正确；
- IIR 阶跃测试正确；
- action target 不越过软限位；
- reset 后无旧 episode 历史残留；
- 所有观测有限，无 NaN/Inf。

生成 `obs_action_contract.json` 和 `action_filter_test.json`。

## 9.4 Step 3：M0 环境 smoke test 和吞吐测试

- 1 env：reset、step、render、contact、reward、termination；
- 1 env 连续运行 10 s；
- 512 env 连续运行；
- 依次测试 1024、2048、4096 env；
- 每档记录显存峰值、steps/s、iteration time、PPO update time；
- 4096 只有在显存峰值低于 42 GB 且运行稳定时才采用；
- 若 4096 不稳定，正式训练用 2048 或更低，不改变 262/452 观测合同。

## 9.5 Step 4：M1–M4 训练

训练入口和 CLI 参数必须先通过 `--help` 核验。下面是执行意图，不代表所有安装版本都支持相同参数：

```bash
# M1：平地，随机初始化
${PY} scripts/rsl_rl/train.py \
  --task AS2W-Blind-Flat-v0 --headless \
  --num_envs 2048 --max_iterations 800

# M2：普通多地形，只加载本次 M1 best
${PY} scripts/rsl_rl/train.py \
  --task AS2W-Blind-Rough-v0 --headless \
  --num_envs 2048 --max_iterations 1000 \
  <使用当前脚本核实后的 resume/load 参数>

# M3：楼梯课程，只加载本次 M2 best
${PY} scripts/rsl_rl/train.py \
  --task AS2W-Blind-Stairs-v0 --headless \
  --num_envs 2048 --max_iterations 1500 \
  <使用当前脚本核实后的 resume/load 参数>

# M4：七类地形混合，只加载本次 M3 best
${PY} scripts/rsl_rl/train.py \
  --task AS2W-Blind-MultiTerrain-v0 --headless \
  --num_envs 2048 --max_iterations 1000 \
  <使用当前脚本核实后的 resume/load 参数>
```

不得假设训练脚本一定支持 `--load_checkpoint`。必须先读 `--help` 和 RSL-RL 当前版本实现，再使用真实的 resume 参数。

## 9.6 Step 5：日志、checkpoint 和远程后台运行

每次训练必须保存：

- 生效配置快照；
- 代码 commit；
- 资产 hash；
- seed；
- stdout/stderr；
- TensorBoard；
- best/latest/stage-end checkpoint；
- GPU 显存和吞吐记录；
- run manifest。

后台运行可参考：

```bash
mkdir -p outputs/logs

nohup setsid bash -lc '
  cd <PROJECT_ROOT>
  <PROJECT_ROOT>/bin/py <已核实的训练入口> \
    --task <TASK_ID> --headless \
    --num_envs <N> --max_iterations <ITERS>
' > outputs/logs/<RUN_NAME>.log 2>&1 < /dev/null &

echo $! > outputs/logs/<RUN_NAME>.pid
```

占位符必须替换为真实路径和已经核实的 CLI 参数。

## 9.7 Step 6：阶段评测和回退

每个阶段训练结束后：

1. 固定 seed 运行 held-out eval；
2. 输出 `eval_summary.json`、`eval_episodes.csv` 和轨迹；
3. 对照 D7 通过门；
4. 生成 `stage_review.md`；
5. 通过后才进入下一阶段；
6. 未通过时保存当前 checkpoint，定位问题后做最小修改，不得同时改观测、动作、奖励和 PPO 参数。

## 9.8 一键自检脚本

创建 `scripts/check_as2w_all.sh`，至少检查：

```bash
#!/usr/bin/env bash
set -euo pipefail

test -f assets/as2w.urdf
test -d assets/meshes

echo "[1/7] Environment"
<PROJECT_ROOT>/bin/py -c \
  "import torch; print(torch.__version__); print(torch.cuda.is_available())"

echo "[2/7] Asset"
<PROJECT_ROOT>/bin/py scripts/check_as2w_asset.py

echo "[3/7] Action"
<PROJECT_ROOT>/bin/py scripts/check_as2w_actions.py

echo "[4/7] Observation"
<PROJECT_ROOT>/bin/py scripts/check_as2w_observations.py

echo "[5/7] Filter"
<PROJECT_ROOT>/bin/py scripts/check_as2w_filter.py

echo "[6/7] Wheel sign"
<PROJECT_ROOT>/bin/py scripts/check_as2w_wheel_sign.py

echo "[7/7] One-env environment smoke test"
<PROJECT_ROOT>/bin/py scripts/check_as2w_env.py --num_envs 1
```

Agent 应替换占位路径，并确认每个脚本都能独立运行。不能用“脚本存在”代替检查通过。

## 9.9 常见问题的最小回退

| 问题 | 先检查 | 最小回退 |
|---|---|---|
| reset 后倒地/穿透 | URDF、USD、joint order、nominal、地面高度 | 回 M0；关闭 DR；只保留静态站姿 |
| 轮方向错误 | wheel axis、joint index、硬件映射 | 停止训练；修正逐轮符号 |
| 轮速目标频繁饱和 | command 范围、wheel scale、r_eff | 降低 command 范围；核对轮半径和速度映射 |
| M1 站立但轮速抖动 | wheel Kd、滤波、delay、控制频率 | 暂时关闭 wheel DR；固定执行器参数；复核部署滤波 |
| M2 地形摔倒 | collision geometry、friction、terrain scale | 回 M1 best；先降低地形难度和 DR 范围 |
| M3 楼梯卡住 | stair mesh、轮碰撞体、接触摩擦、轮速饱和 | 暂停升级；先检查几何和接触数据，不立即加 shaping |
| M3 下楼失败 | 下行几何、command、接触和姿态日志 | 单独降低下行难度，保持 Actor 输入合同不变 |
| M4 忘记楼梯 | terrain sampling、课程等级和各类 episode 数 | 回 M3 best；检查楼梯采样比例，不加 stair_mode |
| PPO 发散 | KL、value loss、action std、reward scale | 保存现场；先降低学习率，不同时改多项 |
| OOM | env 数、contact sensor、height scan、renderer | 4096→2048→1024；不改观测和动作合同 |

---

# D10 · 交付验收、事实状态和风险

## 10.1 必须交付的文件

| 文件 | 内容 |
|---|---|
| `environment_report.json` | Python、Torch、CUDA、Isaac Lab、Isaac Sim、RSL-RL、GPU 版本 |
| `asset_report.json` | URDF/USD、link/joint、质量、惯量、限位、执行器上限 |
| `obs_action_contract.json` | 262/452 维观测、16 维动作、顺序、scale、clip、滤波 |
| `actuator_review.md` | Kp/Kd、effort、velocity、armature、frictionloss 和 delay 的证据 |
| `terrain_spec.yaml` | 七类地形参数、比例、课程等级 |
| `train_config.yaml` | 每阶段完整训练配置 |
| `run_manifest.json` | commit、资产 hash、环境版本、seed、GPU、时间 |
| `train.log` | 完整训练 stdout/stderr |
| TensorBoard | total reward、每项 reward、episode length、success、terrain level、KL、value loss、entropy、action std |
| `checkpoint_best.pt` | 阶段最佳 checkpoint |
| `checkpoint_latest.pt` | 最新 checkpoint |
| `checkpoint_stage_end.pt` | 阶段结束 checkpoint |
| `eval_summary.json` | 汇总评测结果 |
| `eval_episodes.csv` | 逐 episode 结果 |
| `trajectory.npz` | 状态、动作、接触、轮速和 command 时间序列 |
| `stage_review.md` | 阶段是否通过、失败原因、下一步和回退点 |
| `README_TRAINING.md` | 环境检查、任务注册、训练、resume、eval 和复现实验命令 |

## 10.2 必须标注的证据等级

每个关键参数都要标明：

- `URDF事实`：来自官方 URDF 可复现解析；
- `部署配置`：来自当前部署代码或配置；
- `实测`：来自当前机器人或训练机实测；
- `参考配方`：来自 DOBOT OCR 整理；
- `工程初值`：本次训练先采用，尚未验证；
- `待核对`：需要 Agent 检查后才能决定。

不能把 DOBOT OCR 中的配置写成 AS2-W 已验证事实。

## 10.3 最需要先验证的风险

1. **观测维度和历史拼接**：262/452 是否严格按合同实现，尤其是历史更新频率、wheel position 置零和 clean critic observation。
2. **动作与执行器一致性**：16 维索引、轮方向、轮速限幅、滤波更新周期和部署控制器是否一致。
3. **轮地接触模型**：摩擦过高可能使轮缘卡在台阶棱边，形成仿真假技能。
4. **base height 与 nominal**：DOBOT 的 0.47 m 不能照搬；AS2-W 候选 0.39 m 必须用当前资产和站姿验证。
5. **单卡并行环境数**：4096 env 不作预设，必须实测。
6. **RSL-RL 版本差异**：PPO 配置字段、观测组映射、resume 接口和导出方式必须以实际安装版本为准。

## 10.4 Agent 完成定义

只有全部满足以下条件，任务才算完成：

1. M0–M4 的任务代码已落地，并能在指定训练机环境运行。
2. M1 从随机初始化开始；没有加载旧楼梯策略或旧 optimizer。
3. Actor/Critic 输入严格为 262/452，动作严格为 16 维。
4. `stair_mode` 不在当前 Actor 输入中；所有地形 command 语义一致。
5. M0–M4 每阶段都有通过/未通过记录。
6. 至少一个最终 checkpoint 通过固定平地、普通地形、上楼和下楼评测。
7. 观测、动作、轮速限幅、滤波、执行器延迟和关节映射都有自动化检查。
8. 配置、代码 commit、模型 checkpoint、评测 CSV、轨迹和阶段报告齐全。
9. README 写清环境检查、任务注册、训练、恢复、评测和复现实验命令。
10. 所有未核实项保留在 open issues，不得用未经验证的参数填成事实。

**最终交付不是“训练跑完了”，而是一套从随机初始化开始、基于 DOBOT 方法结构、适配 AS2-W 物理参数、可复现且可检查的统一多地形轮足训练工程。**

---

# 附录 A · 关键数值速查表

| 类别 | 参数 | 当前起始值 |
|---|---|---:|
| 本体 | 总质量 | 26.00 kg，需核对 JT128 |
| 本体 | 驱动自由度 | 16（12 腿 + 4 轮） |
| 本体 | 轴距 / 轮距 | 0.4238 / 0.3308 m |
| 本体 | 大腿 / 小腿长度 | 0.212 / 0.212 m |
| 关节 | hip effort / velocity | 60 N·m / 25 rad/s |
| 关节 | thigh effort / velocity | 60 N·m / 25 rad/s |
| 关节 | calf effort / velocity | 90 N·m / 16.67 rad/s |
| 轮 | wheel effort / velocity | 15 N·m / 98.47 rad/s |
| 轮 | effective radius | 0.086 m 起步，最终统一实测值 |
| 轮 | policy speed cap | ±7.56 rad/s（r=0.086 m 时） |
| Nominal | front/rear thigh | 0.68 / 0.76 rad，待复核 |
| Nominal | calf | -1.44 rad，待复核 |
| Nominal | hip | FL -0.177 / FR +0.173 / RL -0.171 / RR +0.188 rad，待复核 |
| 仿真 | physics dt | 0.005 s |
| 仿真 | decimation | 4 |
| 频率 | physics / policy | 200 / 50 Hz |
| 回合 | episode length | 20 s |
| 观测 | Actor / Critic | **262 / 452** |
| 观测 | history | 6 frames |
| 观测 | height scan | 17×11 = 187 |
| 动作 | action dim | 16 |
| 动作 | leg clip | [-1,1] |
| 动作 | wheel clip | [-1,1] |
| 动作 | hip scale | 0.125 rad |
| 动作 | thigh scale | 0.25 rad |
| 动作 | calf scale | 0.20 rad |
| 滤波 | leg / wheel cutoff | 5 / 15 Hz 起步 |
| PPO | network | 512-256-128 ELU |
| PPO | rollout | 24 steps/env |
| PPO | learning rate | 1e-3 adaptive 起步 |
| PPO | epochs / mini-batches | 5 / 8 |
| PPO | gamma / lambda | 0.99 / 0.95 |
| PPO | clip / entropy | 0.2 / 0.0003 |
| 地形 | 类型 | flat / rough / boxes / slope up/down / stairs up/down |
| 地形 | stairs tread | 0.30 m |
| 地形 | stairs height | 0.05–0.16 m |
| 地形 | M4 sampling | 0.25 / 0.20 / 0.15 / 0.10 / 0.10 / 0.10 / 0.10 |
| DR | wheel static friction | 0.35–0.70，工程初值 |
| DR | wheel dynamic friction | 0.25–0.55，工程初值 |
| DR | actuator delay | 0–15 ms，逐步打开 |
| GPU | 默认 env 数 | 2048；实测后决定是否 4096 |

---

# 附录 B · 版本和来源

当前项目输入包固定版本：

`4cb21a9cb341e0613587d90d9ad200fc1b4ad4ce`

- 任务入口：`01_PROMPT_FOR_GPT.md`
- 项目背景：`02_CONTEXT_BRIEF.md`
- 证据地图：`03_EVIDENCE_MAP.md`
- 待确认问题：`04_OPEN_QUESTIONS.md`
- 参考方法：`assets/DOBOT-RoverX1-recipe.md`
- 平台参数：`assets/AS2W-hardware.md`
- 参数迁移边界：`assets/AS2W-vs-DOBOT.md`
- 公开基线：`assets/public-work-and-baselines.md`

**执行原则：DOBOT recipe 决定方法结构，AS2-W 资料决定机器人参数，当前训练机决定 API 和运行方式。三者不可互相替代。**
