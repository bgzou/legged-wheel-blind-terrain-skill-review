# ROUND6 · 双 Goal 执行后的瓶颈与下一步

这是同一公开仓库的最新一轮。ROUND2/ROUND4/ROUND5 是历史证据，**不要覆盖**；本轮所有新事实在 `round6/`，旧事实用相对链接引用。

## 30 秒结论

从 Codex 交棒后，DSH 执行了 7 个 AS2-W 盲走实验臂和一个 Go2W 开源基线分支，**没有任何单一盲模型通过原 M2 门**。本轮新增的关键事实是：

1. **箱体不是信息问题**：262 维观测对 boxes vs rough 的线性可分性 **99.19%**（A9 只读探针）。
2. **盲标签可用，但教师上限 26/48**：DAgger 学生状态 + 盲教师标签得到 boxes **26/48**（A2-D，历史最高），同时破坏 flat/up。
3. **特权教师标签不可迁移**：用 32/32 的 452 维地形扫描专家教箱体，多教师纯监督只得 **3/48**（A10）；纯 BC 闭环 0/32（ROUND5 T59）。
4. **PPO 会覆盖已学技能**（A6 两臂 boxes 0/48）；**锚定能救 flat/rough 但丢 down**（A7 boxes 15/48、down 0/48）；**多教师平均掉箱体**（A8 boxes 5/48，rough/down 48/48）。
5. **上坡 cap 与成功率脱钩**：A3 up 39/48 但 cap 8.46 s；A10 up 13/48 但 cap 0.8 s。
6. **Go2W 开源基线可跑通**：原生 4000 更新，dev flat 24/24、rough 144/144 存活、上楼梯 tilt p95 23.7°、下楼梯 37.2°；尚未做 AS2-W 本体迁移。

## 阅读顺序

1. [任务书 01_PROMPT_FOR_GPT](01_PROMPT_FOR_GPT.md) — 你要交的 D1–D8。
2. [背景 02_CONTEXT_BRIEF](02_CONTEXT_BRIEF.md) — 从 Codex 交棒到现在的完整时间线。
3. [证据图 03_EVIDENCE_MAP](03_EVIDENCE_MAP.md) — 每条结论的事实/推断/待核对。
4. [待裁决 04_OPEN_QUESTIONS](04_OPEN_QUESTIONS.md) — 14 个问题，每个都有我方默认值。
5. `assets/` — 原始 gate、探针、采集统计、A/B 表格。
6. 更早背景：[ROUND5](../round5/00_READ_ME_FIRST.md) / [ROUND4](../round4/00_READ_ME_FIRST.md) / [ROUND2](../round2/00_READ_ME_FIRST.md)。

## 证据规则

- `assets/` 的 JSON/CSV 是实测原始值；`02/03` 的机制解释标注为推断。
- 所有 gate 都是最终 checkpoint 的正式 held-out（3 seeds × 48 episodes/terrain），未挑 checkpoint/seed。
- 未上传：checkpoint、npz、tfevents、原厂 raw 日志、内网地址、凭据、未授权第三方资产。
- 本包不含真机；所有结论仅限仿真。
