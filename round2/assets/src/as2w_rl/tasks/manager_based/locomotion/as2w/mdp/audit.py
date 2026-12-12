"""Capture post-physics states before automatic reset, without advancing observation history."""
import torch
from isaaclab.managers.recorder_manager import RecorderTerm,RecorderManagerBaseCfg,DatasetExportMode
from isaaclab.managers import RecorderTermCfg
from isaaclab.utils import configclass
from isaaclab.utils.math import quat_apply
from as2w_rl.contract import JOINTS
from .surface import surface

class SnapshotTerm(RecorderTerm):
    def __init__(self,cfg,env):
        super().__init__(cfg,env)
        self.wheel_ids,_=env.scene['robot'].find_bodies(JOINTS[12:],preserve_order=True)
        self.centers=torch.tensor([[0,.05461429,0],[0,-.05461429,0],[0,.05461429,0],[0,-.05461429,0]],device=env.device)
    def record_post_step(self):
        env=self._env; d=env.scene['robot'].data
        legs=env.action_manager.get_term('legs'); wheels=env.action_manager.get_term('wheels')
        terrain=env.scene.terrain
        ground,supported,_=surface(env)
        values={'base_pose':d.root_link_pose_w.torch,'base_velocity_body':torch.cat((d.root_lin_vel_b.torch,d.root_ang_vel_b.torch),dim=-1),
            'q':d.joint_pos.torch,'dq':d.joint_vel.torch,'tau':d.applied_torque.torch,
            'command':env.command_manager.get_command('base_velocity'),
            'raw':torch.cat((legs.raw,wheels.raw),dim=-1),'clip':torch.cat((legs.clipped,wheels.clipped),dim=-1),
            'filtered':torch.cat((legs.filtered,wheels.filtered),dim=-1),'target':torch.cat((legs.target,wheels.target),dim=-1),
            'wheel_xyz':d.body_pos_w.torch[:,self.wheel_ids]+quat_apply(d.body_quat_w.torch[:,self.wheel_ids],self.centers[None].expand(env.num_envs,4,3)),
            'wheel_quat':d.body_quat_w.torch[:,self.wheel_ids],
            'contact':env.scene['wheel_contacts'].data.net_forces_w.torch,
            'base_height':torch.where(supported,d.root_pos_w.torch[:,2]-ground,0.),
            'surface_supported':supported,
            'terminated':env.termination_manager.terminated,'timeout':env.termination_manager.time_outs,'reward':env.reward_buf}
        if terrain.cfg.terrain_type=='generator':
            values['terrain_id']=terrain.terrain_types; values['terrain_level']=terrain.terrain_levels
        else:
            values['terrain_id']=torch.zeros(env.num_envs,device=env.device); values['terrain_level']=values['terrain_id']
        values.update({'termination_'+k:env.termination_manager.get_term(k) for k in env.termination_manager.active_terms})
        env.audit_snapshot={k:v.detach().cpu().numpy().copy() for k,v in values.items()}
        env.audit_terminations={k:env.termination_manager.get_term(k).detach().cpu().numpy().copy() for k in env.termination_manager.active_terms}
        return None,None

@configclass
class AuditRecorderCfg(RecorderManagerBaseCfg):
    dataset_export_mode=DatasetExportMode.EXPORT_NONE
    export_in_record_pre_reset=False
    capture=RecorderTermCfg(class_type=SnapshotTerm)
