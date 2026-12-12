# Contract excerpts (V2) and fixed evaluation protocol

The project contract is immutable for this review. Gates and held-out protocol below are the judge; training method is the variable.

## Stage gates (D7.3)

| Stage | Gate |
|---|---|
| M0 | 16 driven joints/order verified; nominal pose reachable; wheel directions; obs 262/452; action 16; 1 env 10 s without NaN/penetration |
| M1 | flat: ≥90% episodes without failure; vx RMSE <0.15 m/s; vy <0.12; wz <0.15 rad/s; no drift under zero command |
| M2 | rough / boxes / slope_up / slope_down each success ≥80%; planar velocity RMSE ≤0.25 m/s; no obvious rim jamming or long wheel-speed saturation |
| M3 | 0.10 m continuous up/down stairs ≥80%; 0.12 m ≥70%; 0.14–0.16 m recorded per height |
| M4 | 7-terrain overall ≥90%; 0.12 m stairs ≥80%; flat degradation ≤5%; no torque/wheel anomalies |

M2 evaluation details: 3 fixed held-out seeds 1701/2701/3701; 16 envs per seed → 48 episodes per terrain; 20 s episodes at 50 Hz (1000 policy steps); DR off; fixed seed-specific friction and initial pose ranges; actor uses deterministic mean action (no exploration noise); 5 workers only change scheduling. `cap` = longest continuous interval where any wheel target ≥0.9×7.56 rad/s. `stall` = longest continuous interval where body vx<0.02 m/s, commanded vx≥0.1, and ≥2 wheels in contact. For boxes/up/down, `success` is the exit condition: all four wheels beyond the exit line, within lateral corridor, body upright (<20°), held 30 consecutive steps (0.6 s). Flat success is “no failure”; zero-command drift is a separate gate.

## Observation contract

- **Actor (deployed): 262 dims, blind** = command 18 + ang 18 + gravity 18 + joint pos 96 + joint vel 96 + last action 16; 6-frame history at 50 Hz. No height scan, no base linear velocity, no exteroception.
- **Critic: 452 dims** = the 262 terms + base linear velocity 3 + height_scan 187. The height scan is a yaw-aligned 1.6 m × 1.0 m grid at 0.1 m resolution (187 values, inclusive grid endpoints) from a ray caster above the base.
- Any proposal that changes the 262 contract must explicitly say so and provide a versioned retraining/migration plan; it is a deployment product change, not a hyperparameter.

## Action / actuator contract

- 16 actions: 12 leg position targets (4 hip, 4 thigh, 4 calf) + 4 wheel velocity targets.
- Leg action scales: hip 0.25, thigh 0.75, calf 0.85 rad; wheel 7.56 rad/s; raw actions clipped to [-1,1]; leg target filtered at 5 Hz (alpha 0.60 at 50 Hz), wheel at 15 Hz; target then clipped to soft joint limits.
- Leg kp/kd 55/2; wheel kd 1.0 (effort limit 7.56 N·m at the wheel, matching the factory low-level command); policy 50 Hz, physics 200 Hz.
- Raw / clipped / filtered / physical target are all logged; do not collapse leg and wheel clipping.

## Training stack

- Isaac Lab manager-based env; native RSL-RL PPO; MLP [512,256,128] ELU for actor and critic; Gaussian policy with scalar per-dim std (init .5); 24 steps/env per update; 2048 envs; 400 or 800 updates; seed 601.
- Rewards: 26 terms (velocity tracking, posture, height, torque/power/acceleration, action rate/saturation, contacts, wheel rolling/slip/air-spin, termination). Weights are in `assets/round6_results.md`/source history; the current code also has an optional 27th `forward_progress` default 0 and an optional termination-weight override, both disabled by default.
- DR: `skill` profile (small): mass/inertia ±3–5%, friction fixed .6/.4, gain ±5%, delay ≤1 step, motor strength ±5%, root pose/velocity small. Default contract profile is stronger but was not used for these M2 runs.
- Curriculum: `window-v2` (windowed per-cell success/progress decisions, 128 valid episodes/window, freeze on stagnation); terrain 20 columns × 10 rows, difficulty .15–.55. Boxes height at difficulty d = uniform(3 cm, 3+9d cm), so level 0 (held-out) is 3–4.35 cm; held-out uses 3 rows and difficulty .15 only.
- Command ranges for M2: vx ±0.5, vy ±0.15, wz ±0.6, 10 s resampling, 10% standing. Held-out uses fixed vx=0.3.
