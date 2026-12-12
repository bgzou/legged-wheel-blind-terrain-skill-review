"""Registration stays importable without starting Kit."""
import gymnasium as gym
for stage in ('Flat', 'Rough', 'Stairs', 'MultiTerrain'):
    gym.register(id=f'AS2W-Blind-{stage}-v0', entry_point='isaaclab.envs:ManagerBasedRLEnv',
                 disable_env_checker=True,
                 kwargs={'env_cfg_entry_point': f'as2w_rl.tasks.manager_based.locomotion.as2w.as2w_env_cfg:{stage}EnvCfg',
                         'rsl_rl_cfg_entry_point': 'as2w_rl.tasks.manager_based.locomotion.as2w.agents.rsl_rl_ppo_cfg:AS2WRunnerCfg'})
