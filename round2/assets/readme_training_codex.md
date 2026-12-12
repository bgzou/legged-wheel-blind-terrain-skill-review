# AS2-W blind locomotion V2

Project root: `/root/gpufree-data/as2w/work/as2w_blind/`.
This is a new independent git repository. The migrated `/root/gpufree-data/as2w/project/` is read only.

Use `bin/py`, which sources the installed Isaac Sim runtime environment. The global wrapper alone cannot start Kit. Do not reinstall Isaac Lab/Torch or edit installation sources.

```bash
cd /root/gpufree-data/as2w/work/as2w_blind
/opt/isaaclab-venv/bin/pip install -e source/as2w_rl --no-deps
bin/py -c 'import gymnasium as g,as2w_rl; print([k for k in g.registry if k.startswith("AS2W-")])'
bin/py scripts/environment_report.py
bin/py scripts/convert_asset.py  # use only to rebuild; preserves JT128, original URDF unchanged
bin/py scripts/api_probe.py
bash scripts/check_as2w_all.sh --run-name <new_unique_name>
```

`check_as2w_actions.py`, `check_as2w_observations.py`, `check_as2w_filter.py`, and `check_as2w_wheel_sign.py` are independently runnable and execute the shared live-environment contract suite. The all script shares one Kit process for those checks. A failure raises/nonzero-exits. `--no-render` avoids renderer startup for repeated diagnostics; the rendered one-env evidence is separate. Each run path is unique and refuses overwrites.

M0 scan: detach `bash scripts/launch_scan.sh <new_suffix>` using `nohup setsid`, log and pid under outputs/logs. It runs 512→1024→2048→4096 serially and stops at the first failure. Each size runs 500 policy steps at 50 Hz. GPU figures are whole-card nvidia-smi samples every .1 s (include renderer/PhysX, not only torch). The scan does not include PPO rollout storage/update overhead. **4096 is not selected for training until a separate 100-iteration benchmark passes V2 D1.1.** Default remains 2048.

No M1 training has been launched. Before M1: DSH M0 review, review DEV entries, verify task and training CLI `--help`, use the installed IsaacLab `/workspace/isaaclab/scripts/reinforcement_learning/rsl_rl/train.py` with a registration import hook (the upstream script will not automatically import external as2w_rl). Runner config matches RSL-RL 5.5.1: actor/critic MLPs 512/256/128 ELU, policy/critic groups 262/452, no external action clip. No old checkpoint is allowed. Resume parameters and export remain unverified, so no speculative command is supplied here.

DR is explicitly opt-in via `configure_dr(cfg, 'M1'/'M2')`. M0 disables it. Friction/gains/delay and hardware motor indices are not verified deployment facts. Never deploy a model assuming the old 342-observation/alpha .60 interface matches this 262/452, 5/15 Hz contract.

Evidence: `outputs/evidence/M0/`, check `sha256sum -c SHA256SUMS.txt` from that directory. Eight required files include truthful M0 smoke data; no fake learned success rates or PPO reward curves. See stage_review.md for unmeasured future-stage metrics, limitations, hashes and next steps.
