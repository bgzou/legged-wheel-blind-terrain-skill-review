# 术语

- **M0–M4**：合同 V2 阶段门；M2 = rough / boxes / slope_up / slope_down 四地形。
- **M2 门**：每地形成功 ≥39/48，planar RMSE ≤0.25 m/s，最大连续轮目标饱和 cap ≤2 s，最大连续低速停滞 stall ≤2 s；flat 原门另算。
- **held-out**：seeds 1701/2701/3701，16 env/seed × 3 = 48 episodes/terrain，20 s，DR 关闭、确定性均值。
- **cap**：任一车轮目标 |ω| ≥ 0.9×7.56 rad/s 的最长连续时间（是目标，不是实际轮速）。
- **stall**：机身 vx<0.02 m/s 且命令 vx≥0.1、≥2 轮承重的最长连续时间。
- **boxes 出口**：四轮越线、横向走廊、姿态<20°，保持 30 帧（0.6 s）。
- **262 / 452**：部署盲观测 / 训练期 critic（含 187 维 height_scan）。
- **height_scan**：1.6 m×1.0 m、0.1 m 网格、yaw 对齐、187 维局部高程图。
- **B 臂**：ROUND4 T41 std 继承配方，当前最佳研究对照。
- **T51 配方**：M1 起 400@2048，单箱示范辅助 + 冻结 M1 flat 动作保持。
- **A2-D**：盲 DAgger 臂（学生执行 + 教师标注，旧+新数据各半），boxes 26/48。
- **特权专家**：Actor 452（含 height_scan），仅训练期生成示范/标签。
- **DAgger**：在学生 roll-in 状态上用教师打标签再监督训练。
- **BC 锚定**：每次 PPO 更新后加一步监督损失，把 actor 拉回起点学生。
- **多教师监督**：不同地形族用不同教师标签训练单一学生。
- **MoE/门控**：多个子策略 + 仅用本体可观测信号（非地形 ID）的门控。
- **Newton MJWarp / PhysX**：Isaac Lab 的两条物理后端；Go2W 上游默认 Newton。
