import torch
from isaaclab.managers import ActionTerm,ActionTermCfg
from isaaclab.utils import configclass
from as2w_rl.contract import JOINTS,SCALES,ALPHAS,WHEEL_SCALE

class FilteredActionTerm(ActionTerm):
    wheel=False
    def __init__(self,cfg,env):
        super().__init__(cfg,env)
        names=JOINTS[12:] if self.wheel else JOINTS[:12]
        self.ids,self.names=self._asset.find_joints(names,preserve_order=True)
        assert self.names==names
        self.raw=torch.zeros((env.num_envs,len(names)),device=env.device)
        self.clipped=self.raw.clone(); self.filtered=self.raw.clone(); self.previous=self.raw.clone(); self.target=self.raw.clone()
        self.alpha=ALPHAS[int(self.wheel)]
        self.scale=WHEEL_SCALE if self.wheel else torch.tensor(SCALES,device=env.device)
        self.updates=0
        self.delay_steps=torch.zeros(env.num_envs,dtype=torch.long,device=env.device)
        self.delay_queue=torch.zeros((4,*self.raw.shape),device=env.device)
        self.applied_stamp=torch.zeros(env.num_envs,device=env.device)
    @property
    def action_dim(self): return self.raw.shape[1]
    @property
    def raw_actions(self): return self.raw
    @property
    def processed_actions(self): return self.target
    def process_actions(self,actions):
        if not self.wheel:
            from .curriculum import track_command_exposure
            track_command_exposure(self._env)
        self.raw.copy_(actions); self.clipped.copy_(actions.clamp(-1,1)); self.previous.copy_(self.filtered)
        self.filtered.lerp_(self.clipped,self.alpha); self.target.copy_(self.filtered*self.scale)
        if not self.wheel:
            self.target.add_(self._asset.data.default_joint_pos.torch[:,self.ids])
            lim=self._asset.data.soft_joint_pos_limits.torch[:,self.ids]
            self.target.copy_(torch.maximum(torch.minimum(self.target,lim[...,1]),lim[...,0]))
        self.updates+=1
    def apply_actions(self):
        self.delay_queue[1:]=self.delay_queue[:-1].clone(); self.delay_queue[0]=self.target
        target=self.delay_queue[self.delay_steps,torch.arange(self.raw.shape[0],device=self.raw.device)]
        self.applied_stamp[:]=self._env._sim_step_counter*self._env.physics_dt-self.delay_steps*self._env.physics_dt
        if self.wheel: self._asset.set_joint_velocity_target(target,joint_ids=self.ids)
        else: self._asset.set_joint_position_target(target,joint_ids=self.ids)
    def reset(self,env_ids=None):
        ids=slice(None) if env_ids is None else env_ids
        for a in (self.raw,self.clipped,self.filtered,self.previous): a[ids]=0
        self.target[ids]=0 if self.wheel else self._asset.data.default_joint_pos.torch[ids][:,self.ids]
        self.delay_queue[:,ids]=self.target[ids]

class LegPositionActionTerm(FilteredActionTerm): pass
class WheelVelocityActionTerm(FilteredActionTerm): wheel=True

@configclass
class LegPositionActionCfg(ActionTermCfg):
    class_type:type=LegPositionActionTerm
    asset_name:str='robot'
@configclass
class WheelVelocityActionCfg(ActionTermCfg):
    class_type:type=WheelVelocityActionTerm
    asset_name:str='robot'
