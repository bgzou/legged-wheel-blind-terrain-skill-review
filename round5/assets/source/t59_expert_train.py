"""T59 privileged (terrain-scan) box-array expert: PPO with actor reading the 452-dim critic group."""
import argparse
import itertools
import json
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('--run-name', required=True)
p.add_argument('--num-envs', type=int, default=2048)
p.add_argument('--iters', type=int, default=1200)
p.add_argument('--seed', type=int, default=7201)
p.add_argument('--terrain-seed', type=int, default=7201)
p.add_argument('--rows', type=int, default=10)
p.add_argument('--cols', type=int, default=10)
p.add_argument('--difficulty', type=float, default=.15)
p.add_argument('--difficulty-max', type=float, default=.55)
p.add_argument('--smoke', action='store_true')
a = p.parse_args()
ROOT = Path('/root/gpufree-data/as2w/work/as2w_blind')
run = ROOT / 'outputs/checkpoints' / a.run_name
run.mkdir(parents=True, exist_ok=False)

from isaaclab.app import AppLauncher
app = AppLauncher(headless=True).app
import numpy as np
import torch
import gymnasium as gym
import as2w_rl
from rsl_rl.runners import OnPolicyRunner
from isaaclab_rl.rsl_rl import RslRlVecEnvWrapper
from as2w_rl.tasks.manager_based.locomotion.as2w.as2w_env_cfg import RoughEnvCfg
from as2w_rl.tasks.manager_based.locomotion.as2w.agents.rsl_rl_ppo_cfg import AS2WRunnerCfg, native_runner_dict
from as2w_rl.tasks.manager_based.locomotion.as2w.mdp.events import configure_dr

torch.set_num_threads(8)
torch.manual_seed(a.seed)
np.random.seed(a.seed)

_layout_counter = itertools.count()


def multi_layout_boxes(difficulty, cfg):
    """Same box field as positive_boxes, but a distinct layout per terrain cell."""
    import trimesh
    layout_seed = int(getattr(cfg, 'seed', 42)) + next(_layout_counter) * 7919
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
cfg.scene.num_envs = 8 if a.smoke else a.num_envs
cfg.seed = a.seed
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
gen.difficulty_range = (a.difficulty, a.difficulty_max)
gen.seed = a.terrain_seed
cfg.scene.terrain.max_init_terrain_level = None
cfg = configure_dr(cfg, 'M1')
cfg.commands.base_velocity.resampling_time_range = (1000., 1000.)
cfg.commands.base_velocity.rel_standing_envs = 0.
cfg.commands.base_velocity.ranges.lin_vel_x = (.3, .3)
cfg.commands.base_velocity.ranges.lin_vel_y = (0., 0.)
cfg.commands.base_velocity.ranges.ang_vel_z = (0., 0.)

runner_cfg = AS2WRunnerCfg()
runner_cfg.seed = a.seed
runner_cfg.max_iterations = 2 if a.smoke else a.iters
runner_cfg.save_interval = 100
runner_cfg.obs_groups = {'actor': ['critic'], 'critic': ['critic']}
runner_cfg.algorithm.learning_rate = .001

env = RslRlVecEnvWrapper(gym.make('AS2W-Blind-Rough-v0', cfg=cfg), clip_actions=None)
core = env.unwrapped
n = cfg.scene.num_envs
term = core.command_manager.get_term('base_velocity')
command = torch.zeros(n, 3, device=env.device)
command[:, 0] = .3
term.vel_command_b.copy_(command)
term.is_standing_env[:] = False
core.observation_manager.reset()
core.obs_buf = core.observation_manager.compute(update_history=True)
obs = env.get_observations()
print('OBS_SHAPES', {k: tuple(v.shape) for k, v in obs.items()}, flush=True)

manifest = {'stage': 'EXPERT_BOX_ARRAY', 'run': a.run_name, 'envs': n, 'iters': runner_cfg.max_iterations,
            'seed': a.seed, 'terrain_seed': a.terrain_seed, 'rows': a.rows, 'cols': a.cols,
            'difficulty': [a.difficulty, a.difficulty_max], 'actor_obs_group': 'critic',
            'started_at': datetime.now(timezone(timedelta(hours=8))).isoformat(), 'state': 'running'}
(run / 'run_manifest.json').write_text(json.dumps(manifest, indent=2))
runner = OnPolicyRunner(env, native_runner_dict(runner_cfg), log_dir=str(run), device='cuda:0')
t0 = time.perf_counter()
runner.learn(runner_cfg.max_iterations, init_at_random_ep_len=False)
manifest['state'] = 'completed'
manifest['elapsed_seconds'] = time.perf_counter() - t0
manifest['latest_checkpoint'] = str(run / f'model_{runner_cfg.max_iterations - 1}.pt')
(run / 'run_manifest.json').write_text(json.dumps(manifest, indent=2))
print('EXPERT_TRAIN_DONE', run, flush=True)
env.close()
app.close()
