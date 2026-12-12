# Hardware, stack, compute and time budget

## Robot

- AS2-W wheeled quadruped: 18 links, 17 joints, **16 actuated DoF** = 4 hip + 4 thigh + 4 calf + 4 wheel.
- Wheel radius ≈0.10 m; wheel effort limit 7.56 N·m (factory low-level wheel kd=1.0 mapping); wheel speed action scale 7.56 rad/s.
- Leg gains kp/kd 55/2 (factory low-level gains within range); leg action scales hip .25, thigh .75, calf .85 rad after the factory-envelope change (DEV-017), validated by an 800-update M1 re-run.
- Policy 50 Hz, physics 200 Hz (dt .005, decimation 4), episode 20 s (1000 policy steps).
- Real deployment currently uses only proprioception (same 262-dim actor, no exteroception). There is no onboard height scanner in the current deployment contract; any forward depth/height sensor is a product decision.

## Training stack and compute

- Isaac Lab 3.0 / Isaac Sim on one NVIDIA L40 (46 GB); native RSL-RL PPO.
- 2048 envs is the standard M2 budget. Real throughput: ~1.2–2.2 s per PPO update depending on terrain; 400 updates ≈ 14 min, 800 ≈ 28 min, 1200 ≈ 45 min including startup.
- Held-out evaluation: 3 seeds × 4 terrains × 16 envs, 20 s each, 5 parallel workers ≈ 7–10 min wall clock; it runs a separate Isaac process per case.
- Disk: ~35 GB free on the training volume. Checkpoints are ~8 MB each; trajectories (npz) ~100–150 MB per full evaluation and stay on the server, not in this repo.
- Training root: `/root/gpufree-data/as2w/work/as2w_blind` (independent git repo). Old `project/` tree is read-only reference.
- All runs are seeded (training seed 601, held-out seeds 1701/2701/3701); only the final checkpoint (model_399 / model_799) is evaluated. No seed or checkpoint cherry-picking.

## What is cheap vs expensive

- One bounded M2 arm (400 updates + full held-out evaluation): ~25 min end-to-end. An 800-update arm: ~40 min.
- A privileged teacher (452-dim actor) 1200 updates: ~45 min; demo collection: ~3 min; blind distillation 400 updates + evaluation: ~25 min.
- A full M1 retrain with a changed observation/action contract: ~30 min (800 updates) + ~10 min evaluation, plus M2 retraining afterward.
- Therefore the reviewer should optimize for **information per GPU hour**, but may recommend a contract change if the evidence says the blind contract is the blocker.
