"""One definition of valid ray hits; missing surface is an explicit episode failure."""
import torch

def surface(env):
    hits=env.scene['height_scanner'].data.ray_hits_w.torch
    valid=torch.isfinite(hits).all(-1)
    z=hits[...,2].masked_fill(~valid,float('nan'))
    ground=torch.nanmedian(z,dim=-1).values
    supported=valid.any(-1)
    # A neutral reward reference only for failed episodes. Do not invent a surface.
    ground=torch.where(supported,ground,env.scene['robot'].data.root_pos_w.torch[:,2]-.403)
    return ground,supported,valid
