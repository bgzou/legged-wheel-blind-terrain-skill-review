"""26 recipe terms. No prior stair-specific shaping."""
import torch
from isaaclab.utils.math import quat_apply,quat_apply_inverse
from as2w_rl.contract import WHEEL_RADIUS
from .surface import surface
WEIGHTS=dict(track_lin_vel_xy=3.,track_ang_vel_z=1.5,lin_vel_z=-2.,ang_vel_xy=-.05,flat_orientation=-.1,base_height=-5.,leg_torques=-2e-4,wheel_torques=-5e-5,joint_power=-2e-5,leg_acceleration=-2.5e-7,wheel_acceleration=-2.5e-9,filtered_action_rate=-.01,raw_action_saturation=-.002,stand_still=-.25,hip_deviation=-.15,leg_deviation=-.03,leg_position_limits=-5.,wheel_velocity_limits=-.01,trunk_hip_contacts=-1.,thigh_contacts=-.5,calf_contacts=-.1,wheel_contact_forces=-2e-4,wheel_rolling=-.1,wheel_lateral_slip=-.1,wheel_air_spin=-1e-4,termination=-200.)

def wheel_state(env):
    r=env.scene['robot']; ids,_=r.find_bodies(['FL_foot','FR_foot','RL_foot','RR_foot'],preserve_order=True)
    forces=env.scene['wheel_contacts'].data.net_forces_w.torch
    contact=forces.norm(dim=-1)>1.
    return ids,forces,contact

def reward(env,name):
    r=env.scene['robot']; d=r.data; cmd=env.command_manager.get_command('base_velocity')
    q=d.joint_pos.torch-d.default_joint_pos.torch; dq=d.joint_vel.torch
    legs=env.action_manager.get_term('legs'); wheels=env.action_manager.get_term('wheels')
    if name=='track_lin_vel_xy': v=torch.exp(-((d.root_lin_vel_b.torch[:,:2]-cmd[:,:2])**2).sum(-1)/.25)
    elif name=='track_ang_vel_z': v=torch.exp(-(d.root_ang_vel_b.torch[:,2]-cmd[:,2])**2/.25)
    elif name=='lin_vel_z': v=d.root_lin_vel_b.torch[:,2]**2
    elif name=='ang_vel_xy': v=(d.root_ang_vel_b.torch[:,:2]**2).sum(-1)
    elif name=='flat_orientation': v=(d.projected_gravity_b.torch[:,:2]**2).sum(-1)
    elif name=='base_height':
        ground,supported,_=surface(env)
        v=torch.where(supported,(d.root_pos_w.torch[:,2]-ground-.403)**2,0.)
    elif name in ('leg_torques','wheel_torques'): v=(d.applied_torque.torch[:,12:]**2).sum(-1) if name=='wheel_torques' else (d.applied_torque.torch[:,:12]**2).sum(-1)
    elif name=='joint_power': v=(d.applied_torque.torch*dq).abs().sum(-1)
    elif name in ('leg_acceleration','wheel_acceleration'): v=(d.joint_acc.torch[:,12:]**2).sum(-1) if name=='wheel_acceleration' else (d.joint_acc.torch[:,:12]**2).sum(-1)
    elif name=='filtered_action_rate': v=sum(((a.filtered-a.previous)**2).sum(-1) for a in (legs,wheels))
    elif name=='raw_action_saturation': v=sum((a.raw.abs()-1).clamp_min(0).square().sum(-1) for a in (legs,wheels))
    elif name=='stand_still': v=((q[:,:12]**2).sum(-1)+(dq[:,12:]**2).sum(-1))*(cmd.norm(dim=-1)<.05)
    elif name=='hip_deviation': v=(q[:,[0,3,6,9]]**2).sum(-1)
    elif name=='leg_deviation': v=(q[:,:12]**2).sum(-1)
    elif name=='leg_position_limits':
        lim=d.soft_joint_pos_limits.torch[:,:12]; v=((lim[...,0]-d.joint_pos.torch[:,:12]).clamp_min(0)+(d.joint_pos.torch[:,:12]-lim[...,1]).clamp_min(0)).sum(-1)
    elif name=='wheel_velocity_limits': v=(dq[:,12:].abs()-7.56*.9).clamp_min(0).square().sum(-1)
    elif name in ('trunk_hip_contacts','thigh_contacts','calf_contacts'):
        sensors={'trunk_hip_contacts':['base_contacts','hip_contacts'],'thigh_contacts':['thigh_contacts'],'calf_contacts':['calf_contacts']}[name]
        v=sum((env.scene[s].data.net_forces_w.torch.norm(dim=-1)>1).float().sum(-1) for s in sensors)
    elif name=='termination': v=env.termination_manager.terminated.float()/env.step_dt
    else:
        ids,forces,contact=wheel_state(env)
        if name=='wheel_contact_forces': v=(forces.norm(dim=-1)-150).clamp_min(0).square().sum(-1)
        elif name=='wheel_air_spin': v=((~contact)*dq[:,12:].square()).sum(-1)
        else:
            # World axle crossed with world up gives forward rolling tangent for positive rotation.
            quat=d.body_quat_w.torch[:,ids]; axis=quat_apply(quat,torch.tensor([0.,1.,0.],device=env.device).expand(env.num_envs,4,3))
            up=torch.tensor([0.,0.,1.],device=env.device).expand_as(axis)
            forward=torch.nn.functional.normalize(torch.cross(axis,up,dim=-1),dim=-1)
            velocity=d.body_lin_vel_w.torch[:,ids]
            if name=='wheel_rolling': v=(contact*((velocity*forward).sum(-1)-WHEEL_RADIUS*dq[:,12:])**2).sum(-1)
            else:
                lateral=torch.cross(up,forward,dim=-1)
                v=(contact*((velocity*lateral).sum(-1))**2).sum(-1)*(cmd[:,1].abs()<.05)
    if not hasattr(env,'reward_raw'): env.reward_raw={}
    env.reward_raw[name]=v.detach()
    return v
