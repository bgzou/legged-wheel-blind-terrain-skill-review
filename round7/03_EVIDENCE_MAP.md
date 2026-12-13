# 证据地图：论断 → 资产 → 强度

强度：**实测**（有原始 JSON/轨迹/命令）｜**推断**（由实测推得）｜**待核对**（我方未确认）

| # | 论断 | 资产 | 强度 |
|---|---|---|---|
| 1 | T84（训练+评测均在“限幅 .85 + 停滞反射”链）原 M2 = **19/21**，boxes 成功 .271 / planar .307 / cap 0 / stall 1.16 | `assets/gate_T84_clampreflex.json` | 实测 |
| 2 | T76 训练不带后处理、评测加限幅：18/21，up cap 7.96→0.00，boxes cap 12.74→0.00，boxes 成功仍 .042、stall 14.64 | `assets/gate_T76_clamp85.json` | 实测 |
| 3 | T76 + 限幅 + 反射（仅评测）：19/21，boxes 成功 .167 / stall 1.30 / planar .291 | `assets/gate_T76_clampreflex.json` | 实测 |
| 4 | T76 无后处理：16/21，up cap 7.96、boxes cap 12.74 / stall 14.64 / 成功 .0625 | `assets/gate_T76_noclamp.json` | 实测 |
| 5 | T51 + 限幅：19/21，up cap 9.10→0.00；boxes 成功 .042、stall 14.06 → 限幅效果不是 checkpoint 特有 | `assets/gate_T51_clamp85.json` | 实测 |
| 6 | T82（训练期也限幅）：18/21，boxes .125 / stall 12.62，rough .771（掉门） | `assets/gate_T82_trainedclamp.json` | 实测 |
| 7 | T83（boxes 训练占比 .30 + 链）：19/21，boxes .146 → 提高占比不如“训练与评测同链” | `assets/gate_T83_boxes30.json` | 实测 |
| 8 | 训练侧压 up cap 的四臂全部无效：7.66 / 8.70 / 8.26 / 8.38 s | `gate_T77_slip.json`, `gate_T79_overspeed.json`, `gate_T80_clamp_trainonly.json`（另 T76=7.96 见 #4） | 实测 |
| 9 | 箱高曲线：A2-D 在 .15 = 26/32（cap 2.00）、.23 = 29/32、.31 = 16/32、.47 = 6/32、.55 = 5/32 | `assets/curve_a2d_fd0*.json`, `assets/curve_a2d9102_fd0*.json` | 实测 |
| 10 | 特权教师（452 维，轮 ×0.65）单地形全难度 27–30/32 完成、cap 10–11 s | `assets/dev_t66e_m300_w65_d9101.json` | 实测 |
| 11 | 配对失败表：A2-D 64 回合 46 成功，18 失败 = 受阻 7 + 未越第一排 3 + 翻倒 8；按档分层 | `assets/diag_paired_failures.csv`, `assets/diag_paired_strata.json` | 实测 |
| 12 | 入口起步策略（合格 M1）在同一布局的覆盖：出口 10/32、越第一排 15/32、第二排挤压 15/32 | `assets/cov_m1_entry_8901.json` | 实测 |
| 13 | 覆盖式后段初态（35%）使闭环完成下降（A 17/64 → B 11/64） | `assets/dev_t65a_entry400_d9101.json`, `assets/dev_t65b_late400_d9101.json` | 实测 |
| 14 | 课程 + 前向命令（T73/T74）训练侧大改善但评测 7/32 | `assets/dev_t73_fwd400_d9101.json`, `assets/dev_t74_d9101.json` | 实测 |
| 15 | 上坡饱和是“1.5× 命令速度冲坡”，非卡住：饱和时机身 vx 0.461–0.465、滑移 0.05、轮目标 0.996 | 无原始轨迹入包（在训练机实例上） | 推断（有实测支撑，数值来自诊断脚本输出） |
| 16 | 轮限幅 ±0.85 ≡ `--max-wheel-surface-speed` 0.65→0.553 m/s（0.85×7.56×0.086） | 单位换算，`assets/m2_protocol.json` 的 action 定义 | 推断 |
| 17 | M4 evaluator/协议/冒烟已可用（flat 无失败 1.0、退化 vx .884× / vy 1.040× / wz 1.168×、boxes .125、overall .5625，均为 T63 模型） | `assets/m4_protocol.json`, `assets/m4_smoke.json` | 实测 |
| 18 | 反射触发条件（无净推进 0.4 s + ≥2 轮着地 + 前进命令 + 无转向命令/角速度）可避免平地误触发 | 由 #3（loose，flat wz .195）与 #1（含转向门，flat wz .146）对比得到 | 推断 |

## 不能从本包得到的证据（请勿假设）

- 上坡/箱阵的**逐帧轨迹**（`trajectory.npz` 每份 130–140 MB，未入包）；如需可另开私有渠道。
- M3（楼梯 10/12 cm）**尚未开跑**：M2 未过，按合同不开 M3。包内没有任何楼梯成绩。
- 导出 Actor 与训练 Actor 的**回放核对报告**：工具已实现（随机 262 obs / 真实轨迹 obs / 后处理链三重核对，误差 >1e-5 即失败），
  但尚未在最终 checkpoint 上执行——等最终模型确定后作为交付项跑。
