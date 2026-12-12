# 论断→证据→强度

| 论断 | 证据 | 强度 |
|---|---|---|
| M1保真配置通过 | [M1 summary](assets/evidence/M1_round4_fidelity/eval_summary.json) | 实测 |
| E0与E1-400、E1-800原门失败 | [E0](assets/evidence/M2_round4_envelope/eval_summary.json)、[400](assets/evidence/M2_round4_windowV2/eval_summary.json)、[800](assets/evidence/M2_round4_windowV2_800/eval_summary.json)及同目录episode CSV | 实测 |
| 课程不再逐episode升降 | [规则](assets/source/curriculum_v2_window.py)、[reset适配](assets/source/curriculum_v2_adapter.py)、各证据curriculum_windows.jsonl | 源码+日志 |
| 排除短命令影响失败分母 | [400诊断](assets/diagnostics/curriculum_windowV2.json)：全部19.6% vs合格14.2%，37%物理失败落在排除样本 | 实测，非全部阶段结论 |
| reset=.5在扩大scale后可能过强 | [物理噪声标定](assets/diagnostics/exploration_scale.json)及[训练入口](assets/source/train_as2w.py) | 计算事实，因果待验证 |
| 箱体卡住且轮目标长期cap | [E0轮诊断](assets/diagnostics/E0_wheel_gate.json)、[800轨迹汇总](assets/diagnostics/E1_800_analysis.json) | 实测 |
| 资源吞吐提升 | [4096报告](assets/diagnostics/throughput4096.json)、[guard测试](assets/diagnostics/guard_sync.json) | 实测；技能收益未知 |

物理噪声按未clip的Gaussian线性映射计算，实际soft-limit/EMA/接触使分布改变，不能把表值当实际q。离地+世界升高是代理，不是轮心相对局部地面净空。历史[ROUND2](../round2/00_READ_ME_FIRST.md)冻结，仅作背景；动作语义已经变化。
