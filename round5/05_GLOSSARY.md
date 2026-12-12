# 术语

- **M0/M1/M2/M3/M4**：合同 V2 的阶段门；M2 是 rough/boxes/slope_up/slope_down 四地形。
- **held-out**：固定 3 seeds × 48 episodes/terrain 的正式评测；DR/探索噪声关闭，只评最终 checkpoint。
- **planar RMSE**：机身水平速度与命令的平方和再开根（m/s），门 ≤0.25。
- **cap**：任一车轮目标速度 ≥0.9×7.56 rad/s 的最长连续时间，门 ≤2 s。注意是**目标**，不是实际轮速。
- **stall**：机身 vx<0.02 m/s 且命令 vx≥0.1、至少 2 轮承重的最长连续时间，门 ≤2 s。
- **boxes**：随机箱阵地形；箱高 uniform(3 cm, 3+9d cm)，held-out d=.15 → 3–4.35 cm；出口判据为四轮越线、横向走廊、姿态<20°、保持 30 帧。
- **slope_up / slope_down**：直线坡，坡高 1.2×difficulty（d=.15 → .18 m，约 2.6°），出口平台需稳定 0.6 s。
- **262 Actor**：部署观测，盲，含 6 帧本体历史；无高度扫描、无 base_lin_vel。
- **452 Critic**：262 + base_lin_vel 3 + height_scan 187；只训练期可用。
- **height_scan**：yaw 对齐的 1.6 m×1.0 m、0.1 m 网格局部高程图，187 维。
- **B 臂**：ROUND4 的 T41 std 继承配方；继承 M1 完整 16 维 std/Adam，2048×400，seed 601，当前最佳 research comparator。
- **T51 配方**：从 M1 起 400@2048，单箱示范辅助 + 冻结 M1 flat 动作保持损失（独立 Adam 3e-5，batch 256）。
- **特权专家**：Actor 读 452（含 height_scan），只用于训练期生成示范，不作为部署策略。
- **纯 BC / DAgger**：纯监督模仿 / 在 student roll-in 状态上让专家打标签再训练；DAgger 改状态分布，不改观测信息。
- **cap .88/.84**：专家在轮动作 ×0.65 后的 boxes 最大连续目标饱和。
- **window-v2**：按地形格窗口统计成功/进度的课程；128 有效 episode/窗口，冻结/升降级。
- **skill DR**：M2 用的小 DR（质量/惯量 ±3–5%、摩擦固定、增益±5%、延迟≤1 步等）。
