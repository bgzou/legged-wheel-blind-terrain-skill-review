# 当前状态

AS2-W，26kg、12腿+4轮，wheel radius .086m，200Hz物理/50Hz策略，Actor262/Critic452，16动作，6帧proprio；无stair_mode。当前轮kd1.0、腿kp/kd55/2、腿scale[.25,.75,.85]*4、wheel7.56；EMA5/15Hz。唯一[原合同V2](../round2/assets/TASKBOOK_V2.md)，数值修正以本页和当前源码为准。

用户选择尽量还原原厂工况、机制由策略学。DSH完成F1/F2后M1 800更新复验通过；Codex补正式48episode包。3cm滚动、4.35cm撑体收腿时序已实测成功；≥5.5cm脚本未解，未证明动态不可达。箱体生成器是每块从.03m到(.03+.09*difficulty)均匀取高；heldout difficulty .15–.55对应高度上界4.35–7.95cm，不能说每块都至少4.35cm。

| run | flat | rough | boxes | up | down | PASS |
|---|---:|---:|---:|---:|---:|---|
| E0 | 48/48 | 48/48 | 0/48 | 0/48 | 48/48 | False |
| E1-400 | 48/48 | 32/48 | 1/48 | 9/48 | 43/48 | False |
| E1-800 | 48/48 | 40/48 | 0/48 | 0/48 | 48/48 | False |

E1-400 box stall14.02→2.02s，up首次9/48，但rough退化。继续按V2阶段预算完成总800更新：前400@2048、后400@4096，共58,982,400 env-steps；保留PPO/normalizer/std和窗口状态。最终799 box/up又回0，flat wz=.170689> .15，M2 FAIL，M3未开。原始400记录未改，当前不继续堆PPO。

课程V2：每level×20 terrain-columns一格，每格128有效episode（cmd distance≥1.5m），首窗基线、相对P增益≥.05或success≥.3且P≥.5升级；整窗崩塌降级、高失败守卫；三窗无提升双向冻结、真实提升恢复。整格决策排队至每env各自reset，顶部夹紧。训练range .15–.55/init level2。17逻辑+2接线+4恢复测试通过。末mean_level1.593、389窗、44冻结格。

本轮奖励26项未改，小DR沿用M1；PPO结构/参数未改。初次从M1载入后12腿std重置.5且保留Adam，续训不重复reset。其物理噪声幅度见诊断；不能直接当因果证据。

4096容量100真实更新PASS，5413MiB；样本吞吐25783→40299steps/s（约1.563倍）。容器实际14CPU核。5路评测411s vs前批3路443s；checkpoint不同，是工程观察。GPU资源不足不是已经证明的技能瓶颈。guard合并同步优化在记录的PPO结束后才做，CPU/CUDA拦截测试与微基准约1.256倍仅限guard，不是端到端训练提速。
