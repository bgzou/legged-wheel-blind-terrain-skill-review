from isaaclab.utils import configclass
from isaaclab_rl.rsl_rl import RslRlOnPolicyRunnerCfg,RslRlMLPModelCfg,RslRlPpoAlgorithmCfg
@configclass
class AS2WRunnerCfg(RslRlOnPolicyRunnerCfg):
    empirical_normalization=False
    policy=None
    num_steps_per_env=24
    max_iterations=800
    save_interval=100
    experiment_name='as2w_blind'
    init_at_random_ep_len=False
    obs_groups={'actor':['policy'],'critic':['critic']}
    clip_actions=None
    actor=RslRlMLPModelCfg(hidden_dims=[512,256,128],activation='elu',obs_normalization=False,stochastic=None,init_noise_std=None,
        distribution_cfg=RslRlMLPModelCfg.GaussianDistributionCfg(init_std=.5))
    critic=RslRlMLPModelCfg(hidden_dims=[512,256,128],activation='elu',obs_normalization=False,stochastic=None,init_noise_std=None)
    algorithm=RslRlPpoAlgorithmCfg(value_loss_coef=1.,use_clipped_value_loss=True,clip_param=.2,entropy_coef=.0003,
        num_learning_epochs=5,num_mini_batches=8,learning_rate=.001,schedule='adaptive',gamma=.99,lam=.95,desired_kl=.01,max_grad_norm=1.)

def native_runner_dict(cfg):
    """configclass replaces to_dict unconditionally; adapt outside the dataclass."""
    data=cfg.to_dict()
    for key in ('policy','empirical_normalization'): data.pop(key,None)
    for group in ('actor','critic'):
        for key in ('stochastic','init_noise_std','noise_std_type','state_dependent_std'): data[group].pop(key,None)
    return data
