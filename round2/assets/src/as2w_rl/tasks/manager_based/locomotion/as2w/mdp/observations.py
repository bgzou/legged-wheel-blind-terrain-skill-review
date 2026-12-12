import torch
from .surface import surface

def proprio(env,kind,noise=False):
    robot=env.scene['robot']; d=robot.data
    if kind=='command': return env.command_manager.get_command('base_velocity').clone()
    if kind=='ang': value=d.root_ang_vel_b.torch.clone(); bound=.20; scale=.25
    elif kind=='gravity': value=d.projected_gravity_b.torch.clone(); bound=.05; scale=1.
    elif kind=='pos':
        value=(d.joint_pos.torch-d.default_joint_pos.torch).clone(); value[:,12:]=0
        if noise: value[:,:12]+=(torch.rand_like(value[:,:12])*2-1)*.01
        return value
    elif kind=='vel':
        value=d.joint_vel.torch.clone()
        bound=torch.tensor([1.5]*12+[.3]*4,device=env.device)
        scale=torch.tensor([.05]*12+[.02]*4,device=env.device)
    elif kind=='action':
        return torch.cat([env.action_manager.get_term(n).filtered for n in ('legs','wheels')],dim=-1).clone()
    if noise: value+=(torch.rand_like(value)*2-1)*bound
    return value*scale

def base_lin(env): return env.scene['robot'].data.root_lin_vel_b.torch*2
def height(env):
    from .curriculum import update_stair_metrics
    update_stair_metrics(env)
    scan=env.scene['height_scanner'].data
    z=env.scene['robot'].data.root_pos_w.torch[:,2,None]-scan.ray_hits_w.torch[...,2]-.39
    z=z.masked_fill(~surface(env)[2],-1.)
    return torch.nan_to_num(z,nan=1.,posinf=1.,neginf=-1.).clamp(-1,1)
