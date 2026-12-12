# T45–T59 results (all runs: final checkpoint, 3 held-out seeds × 48 episodes/terrain, original gates)

`B` is the frozen research comparator from ROUND4: M1-inherited std/Adam, 2048 env × 400 updates, seed 601, skill DR, window-v2, original 26 rewards. Success counts are out of 48 per terrain; gate is ≥39/48 (80%), planar RMSE ≤0.25 m/s, max continuous wheel-target saturation (`cap`) ≤2 s, max continuous low-speed stall (`stall`) ≤2 s. Flat gate: no-failure ≥0.9, vx<0.15, vy<0.12, wz<0.15, zero-drift.

| Arm | What changed vs B | flat | rough | boxes | up | down | Key notes |
|---|---|---|---:|---:|---:|---:|---|
| **B** | none (round4 comparator) | PASS (wz .1037) | 46 | 3 | 11 | 48 | best overall research point; boxes cap 13.86/stall 11.86; up cap .08 |
| T45 | ~half of boxes/up train envs forced straight-forward commands | PASS (wz .1356) | 39 | 1 | 0 | 41 | does not support more straight-command sampling |
| T46 | one wheel-obstacle-recovery reward (ledge event) | FAIL wz .1533 | 45 (cap 2.4 FAIL) | 0 | 0 | 48 | boxes stall 11.86→8.72 s but zero completion; flat yaw/rough cap regress |
| T47 | B recipe, 800 updates | PASS | 47 | 0 | 3 | 48 | boxes cap 15.46/stall 15.22; longer training did not unlock boxes |
| T48 | 400 updates + certified single-box demos (all actions) | FAIL | 32 | 11 | 48 (cap 9.96 FAIL) | 48 | boxes 11/48; up success but saturation |
| T50 | T48 but BC loss only on 12 leg actions | FAIL | 38 | 11 | 48 (cap 14.36 FAIL) | 48 | wheel masking did not restore flat/zero-drift |
| T49B | verified blind-student mean init + demo labels on roll-ins | FAIL wz .2345 | 26 | 3 | 15 | 48 | student before PPO: low 16/16, high 13/16; after PPO: 2/16, 0/16 → PPO erases learned skill |
| T51 | single-box demos + frozen-M1 flat action retention | PASS | 46 | 3 | 48 (cap 9.10 FAIL) | 48 | flat/rough/down pass; only boxes (success/cap/stall) and up cap remain |
| T59 student | 160k demos from privileged box-array expert (Actor 452 with 187-dim height scan), wheel action ×0.65, T51 recipe | FAIL wz .1549 | 46 | 1 | 10 | 48 | boxes cap 13.36/stall 13.62; demo loss .350→.030 |
| T59 expert (not deployable) | privileged Actor 452, boxes-only, 100 layouts, difficulty .15 | n/a | n/a | **32/32** on independent layouts | n/a | n/a | wheel ×0.65: cap .88/.84 s, stall 0/.1 s, planar .078/.072, all four wheels crossed |
| T59 pure BC (diagnostic) | supervised only, 160k demos, no PPO, train loss .0021 | n/a | n/a | **0/32** | n/a | n/a | 20 early terminations, 12 timeouts, zero wheels ever crossed |

## Diagnostics that drove the experiments

- **Boxes**: B failure group has >50% of time below 0.05 m/s; 36/45 failures show right-front wheel near the box face with backward reaction while body crawls. T47 recorded 17,472 right-front blocked frames; right-front calf filtered action reached 95% of its range in only 1 of them (B: 0/8,769), so “just increase calf range” is not supported. T59 expert proves random box arrays are solvable when 187-dim height scan is available.
- **Up**: B failure group keeps moving (median 4.87 m forward, 0.47 m rise), no stall; 37 failures: 32 never get all four wheels past the exit line (median gap 0.72 m), 5 satisfy position/attitude but hold <0.6 s (2–29 frames vs 30). T51 reaches 48/48 but holds wheel targets saturated 9.10 s (gate 2 s).
- **Wheel capability**: B boxes `|tau|>=7.0 N·m` only 1.1% of steps, target saturation 9.7%, actual wheel speed 3.2 rad/s when target ≥6.8; up has no torque/target saturation. Wheel scale 12 or more torque is not supported.
- **Blind vs privileged**: pure BC with train loss .0021 still 0/32 in closed loop; the expert’s optimal action depends on the 187-dim height scan, so the 262-dim blind observation is ambiguous across hidden terrain.

## Source files in this bundle

- `t48_t51_formal_metrics.json` — per-gate values for B, T48, T50, T49B, T51.
- `t59_expert_qualification.json` — expert two-layout results at wheel scale 1.0 and 0.65.
- `t59_student_eval_summary.json` / `t59_student_stage_result.json` — T59 blind student final gates.
- `t59_bc_diagnostic.json` — pure BC closed-loop result.
- `t59_demo_manifest.json` — demo files, SHA, wheel scale.
- `source/t59_expert_train.py`, `source/t59_collect_demos.py` — privileged training and demo collection.
