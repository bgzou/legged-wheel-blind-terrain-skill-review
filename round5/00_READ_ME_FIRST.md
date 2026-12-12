# ROUND5 · 随机箱阵：特权专家已解，盲学生仍不解

这是同一个公开仓库的最新一轮。ROUND2/ROUND4 是历史证据，不要覆盖；本轮所有**新**事实在 `round5/`，旧事实用相对链接引用。

## 30 秒结论

- 地形扫描专家（Actor 452 = 262 本体 + base_lin_vel 3 + height_scan 187）在随机箱阵上 **32/32**，轮动作 ×0.65 后 cap .88/.84 s、stall 0/.1 s。
- 用它的 160k 帧示范蒸馏盲 Actor（262）：
  - T51 配方（PPO + 示范 + flat 保持）：boxes **1/48**、flat wz .1549、up 10/48，M2 FAIL。
  - 纯 BC（不跑 PPO，train loss .0021）：闭环 **0/32**，四轮从未越线。
- 结论：不是拟合不足或 PPO 覆盖，而是**盲 262 观测无法复现依赖 187 维地形扫描的专家动作**。这是部署观测合同的产品级决策，不是再调一个奖励权重。
- 上坡另有独立问题：T51 48/48 但轮速饱和 9.10 s（门 2 s）。

## 阅读顺序

1. [任务书 01_PROMPT_FOR_GPT](01_PROMPT_FOR_GPT.md) — 你要交的 D1–D7。
2. [背景 02_CONTEXT_BRIEF](02_CONTEXT_BRIEF.md) — 机器人、合同、训练栈、T45–T59 全历史。
3. [证据图 03_EVIDENCE_MAP](03_EVIDENCE_MAP.md) — 每条结论的事实/推断/待核对。
4. [待裁决 04_OPEN_QUESTIONS](04_OPEN_QUESTIONS.md) — 14 个问题，每个都有我方默认值。
5. `assets/` — 本轮新增的原始表格、gate 值、专家资格、学生评测、BC 诊断、源码片段。
6. 需要更早的背景时再看 [ROUND4](../round4/00_READ_ME_FIRST.md) / [ROUND2](../round2/00_READ_ME_FIRST.md)。

## 证据规则

- `assets/` 里的 JSON/CSV 是**实测原始值**；`02/03` 中的机制解释标注为推断。
- 所有数字都是最终 checkpoint `model_399`/`model_799` 的正式 held-out 结果，3 seeds × 48 episodes/terrain，未挑 checkpoint/seed。
- 未上传：checkpoint、npz、tfevents、原厂 raw 日志、内网地址、凭据。需要时只能由执行方在服务器复核。
- 本包不含真机动作或真机验证；所有结论仅限仿真。

## 本轮没有上传什么

- 16 万帧示范张量（每个约 80 MB），只上传 manifest 与 SHA；专家/学生完整轨迹在服务器 `outputs/evidence/`。
- 原厂 B6B 10 cm 楼梯策略的 checkpoint 与原始日志（只读迁移实验，T56–T58 已判定不合格）。
