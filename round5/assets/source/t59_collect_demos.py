"""Collect blind-observation / expert-action demonstrations from a qualified T59 expert."""
import argparse
import itertools
import json
from pathlib import Path

import numpy as np
import torch

p = argparse.ArgumentParser()
p.add_argument('--checkpoint', required=True)
p.add_argument('--out', required=True)
p.add_argument('--seed', type=int, required=True)
p.add_argument('--terrain-seed', type=int, required=True)
p.add_argument('--num-envs', type=int, default=256)
p.add_argument('--rows', type=int, default=10)
p.add_argument('--cols', type=int, default=10)
p.add_argument('--difficulty', type=float, default=.15)
p.add_argument('--max-frames', type=int, default=120000)
p.add_argument('--wheel-scale', type=float, default=1.)
a = p.parse_args()
out = Path(a.out)
out.mkdir(parents=True, exist_ok=False)

from isaaclab.app import AppLauncher
app = AppLauncher(headless=True).app
import gymnasium as gym
import as2w_rl
from rsl_rl.utils import resolve_class
from isaaclab_rl.rsl_rl import RslRlVecEnvWrapper
from as2w_rl.tasks.manager_based.locomotion.as2w.as2w_env_cfg import RoughEnvCfg
from as2w_rl.tasks.manager_based.locomotion.as2w.agents.rsl_rl_ppo_cfg import AS2WRunnerCfg, native_runner_dict
from as2w_rl.tasks.manager_based.locomotion.as2w.mdp.audit import AuditRecorderCfg

torch.set_num_threads(8)
torch.manual_seed(a.seed)
np.random.seed(a.seed)
_layout = itertools.count()


def multi_layout_boxes(difficulty, cfg):
    import trimesh
    layout_seed = int(getattr(cfg, 'seed', 42)) + next(_layout) * 7919
    rng = np.random.default_rng(layout_seed)
    ground = trimesh.creation.box(extents=(8., 8., .1))
    ground.apply_translation((4, 4, -.05))
    meshes = [ground]
    for x in np.arange(.25, 8., .45):
        for y in np.arange(.25, 8., .45):
            if (abs(x - 4) < 1.45 and abs(y - 4) < 1.45) or rng.uniform() < .5:
                continue
            h = rng.uniform(.03, .03 + .09 * difficulty + 1e-9)
            width = min(.4, 2 * (8. - max(x, y)), 2 * min(x, y))
            box = trimesh.creation.box(extents=(width, width, h))
            box.apply_translation((x, y, h / 2))
            meshes.append(box)
    return meshes, np.array([4., 4., 0.])


cfg = RoughEnvCfg()
cfg.scene.num_envs = a.num_envs
cfg.seed = a.seed
cfg.recorders = AuditRecorderCfg()
gen = cfg.scene.terrain.terrain_generator
chosen = gen.sub_terrains['boxes']
chosen.proportion = 1.
chosen.function = multi_layout_boxes
gen.sub_terrains = {'boxes': chosen}
gen.use_cache = False
cfg.curriculum = None
gen.curriculum = False
gen.num_rows = a.rows
gen.num_cols = a.cols
gen.difficulty_range = (a.difficulty, a.difficulty)
gen.seed = a.terrain_seed
cfg.scene.terrain.max_init_terrain_level = None
cfg.commands.base_velocity.resampling_time_range = (1000., 1000.)
cfg.commands.base_velocity.rel_standing_envs = 0.
cfg.commands.base_velocity.ranges.lin_vel_x = (.3, .3)
cfg.commands.base_velocity.ranges.lin_vel_y = (0., 0.)
cfg.commands.base_velocity.ranges.ang_vel_z = (0., 0.)

env = RslRlVecEnvWrapper(gym.make('AS2W-Blind-Rough-v0', cfg=cfg), clip_actions=None)
core = env.unwrapped
n = a.num_envs
term = core.command_manager.get_term('base_velocity')
command = torch.zeros(n, 3, device=env.device)
command[:, 0] = .3
term.vel_command_b.copy_(command)
term.is_standing_env[:] = False
core.observation_manager.reset()
core.obs_buf = core.observation_manager.compute(update_history=True)
obs = env.get_observations()

c = native_runner_dict(AS2WRunnerCfg())
c['obs_groups'] = {'actor': ['critic'], 'critic': ['critic']}
cls, kw = resolve_class(c['actor'])
actor = cls(obs, c['obs_groups'], 'actor', 16, **kw).to(env.device)
actor.load_state_dict(torch.load(a.checkpoint, map_location=env.device, weights_only=False)['actor_state_dict'])
actor.eval()

origins = core.scene.env_origins.cpu().numpy()
buffers = [[] for _ in range(n)]
hold = np.zeros(n, dtype=int)
reached = np.zeros(n, dtype=bool)
collected_obs, collected_act = [], []
episodes = 0
with torch.inference_mode():
    for step in range(1000):
        act = actor(obs).clone()
        act[:, 12:] *= a.wheel_scale
        act.clamp_(-1., 1.)
        policy_obs = obs['policy'].detach().clone()
        obs, _, _, _ = env.step(act)
        snap = core.audit_snapshot
        xyz = snap['wheel_xyz']
        rel = xyz - origins[:, None, :]
        x, y, z = rel[..., 0], rel[..., 1], rel[..., 2]
        upright = 1 - 2 * (snap['base_pose'][:, 3] ** 2 + snap['base_pose'][:, 4] ** 2) >= np.cos(np.deg2rad(20))
        on_exit = (x > 3.086).all(-1) & (np.abs(y) < 3.5).all(-1) & upright
        new_fail = snap['terminated']
        hold = np.where(on_exit & ~new_fail, hold + 1, 0)
        new_goal = hold >= 30
        reached |= new_goal
        done = new_fail | new_goal | snap['timeout']
        for i in range(n):
            if step % 2 == 0 and not done[i]:
                buffers[i].append((policy_obs[i].cpu(), act[i].cpu()))
            if done[i]:
                if reached[i] and buffers[i]:
                    episodes += 1
                    for o, aa in buffers[i]:
                        collected_obs.append(o)
                        collected_act.append(aa)
                buffers[i] = []
                hold[i] = 0
                reached[i] = False
        if len(collected_obs) >= a.max_frames:
            break
# finalize unfinished successful episodes at timeout: reached already set on the final step
data = {'obs': torch.stack(collected_obs), 'action': torch.stack(collected_act)}
torch.save(data, out / 'demo.pt')
summary = {'seed': a.seed, 'terrain_seed': a.terrain_seed, 'episodes': episodes,
           'frames': len(collected_obs), 'checkpoint': str(a.checkpoint)}
(out / 'summary.json').write_text(json.dumps(summary, indent=2))
print('DEMO_COLLECTED', json.dumps(summary), flush=True)
env.close()
app.close()
