import torch
from .surface import surface
def nonfinite(env):
    d=env.scene['robot'].data
    return ~(torch.isfinite(d.root_state_w.torch).all(-1)&torch.isfinite(d.joint_pos.torch).all(-1)&torch.isfinite(d.joint_vel.torch).all(-1))
def low_clearance(env):
    ground,supported,_=surface(env)
    return supported&(env.scene['robot'].data.root_pos_w.torch[:,2]-ground<.15)

def invalid_surface(env):
    return ~surface(env)[1]
