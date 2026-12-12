"""Windowed terrain curriculum: count only completed episodes, never iteration count."""
import torch
import json
from as2w_rl.curriculum_window import CurriculumWindows
from isaaclab.utils import configclass
from isaaclab.terrains import SubTerrainBaseCfg,TerrainGenerator

class AS2WTerrainGenerator(TerrainGenerator):
    def _add_sub_terrain(self,mesh,origin,row,col,sub_terrain_cfg):
        floor=(0. if sub_terrain_cfg.down else float(mesh.bounds[1,2])) if isinstance(sub_terrain_cfg,(StraightStairsCfg,StraightSlopeCfg)) else 0.
        relative_z=floor-float(origin[2])
        super()._add_sub_terrain(mesh,origin,row,col,sub_terrain_cfg)
        if 'as2w_exit' not in self.flat_patches:
            self.flat_patches['as2w_exit']=torch.zeros((self.cfg.num_rows,self.cfg.num_cols,1,3),device=self.device)
        self.flat_patches['as2w_exit'][row,col,0]=torch.tensor([5.8 if isinstance(sub_terrain_cfg,StraightSlopeCfg) else 3.8,0.,relative_z],device=self.device)

def straight_stairs(difficulty,cfg):
    import numpy as np,trimesh
    height=.05+.11*difficulty
    xedges=[0.,3.,3.3,3.6,3.9,4.2,4.5,8.]
    levels=[0,1,2,3,4,5,5]
    if cfg.down: levels=[5-v for v in levels]
    meshes=[]
    for lo,hi,level in zip(xedges[:-1],xedges[1:],levels):
        h=.1+level*height
        mesh=trimesh.creation.box(extents=(hi-lo,8.,h))
        mesh.apply_translation(((lo+hi)/2,4.,level*height-h/2)); meshes.append(mesh)
    return meshes,np.array([1.5,4.,5*height if cfg.down else 0.])

@configclass
class StraightStairsCfg(SubTerrainBaseCfg):
    function=straight_stairs
    down:bool=False

def positive_boxes(difficulty,cfg):
    import numpy as np,trimesh
    rng=np.random.default_rng(getattr(cfg,'seed',42))
    ground=trimesh.creation.box(extents=(8.,8.,.1)); ground.apply_translation((4,4,-.05)); meshes=[ground]
    for x in np.arange(.25,8.,.45):
        for y in np.arange(.25,8.,.45):
            if (abs(x-4)<1.45 and abs(y-4)<1.45) or rng.uniform()<.5: continue
            h=rng.uniform(.03,.03+.09*difficulty+1e-9)
            width=min(.4,2*(8.-max(x,y)),2*min(x,y))
            box=trimesh.creation.box(extents=(width,width,h)); box.apply_translation((x,y,h/2)); meshes.append(box)
    return meshes,np.array([4.,4.,0.])

@configclass
class PositiveBoxesCfg(SubTerrainBaseCfg):
    function=positive_boxes

def straight_slope(difficulty,cfg):
    import numpy as np,trimesh
    height=4*.30*difficulty
    levels=[0.,0.,height,height] if not cfg.down else [height,height,0.,0.]
    vertices=[[x,y,z] for x,z in zip([0.,2.,6.,8.],levels) for y in [0.,8.]]
    faces=[]
    for i in range(3): faces.extend([[2*i,2*i+2,2*i+3],[2*i,2*i+3,2*i+1]])
    return [trimesh.Trimesh(vertices=vertices,faces=faces,process=False)],np.array([1.,4.,height if cfg.down else 0.])

@configclass
class StraightSlopeCfg(SubTerrainBaseCfg):
    function=straight_slope
    down:bool=False

def graded_rough(difficulty,cfg):
    from isaaclab.terrains import HfRandomUniformTerrainCfg
    cfg.noise_range=(-(.02+.03*difficulty),.02+.03*difficulty)
    return HfRandomUniformTerrainCfg().function(difficulty,cfg)

def update_stair_metrics(env):
    terrain=env.scene.terrain
    if terrain.cfg.terrain_type!='generator': return
    # ObservationManager samples term shapes before termination managers are constructed.
    if not hasattr(env,'termination_manager'): return
    if getattr(env,'stair_metric_tick',None)==env.common_step_counter: return
    env.stair_metric_tick=env.common_step_counter
    if not hasattr(env,'stairs_top_count'):
        env.stairs_top_count=torch.zeros(env.num_envs,dtype=torch.long,device=env.device)
        env.stairs_success=torch.zeros(env.num_envs,dtype=torch.bool,device=env.device)
    reset=env.episode_length_buf==0
    env.stairs_top_count[reset]=0; env.stairs_success[reset]=False
    r=env.scene['robot']; ids,_=r.find_bodies(['FL_foot','FR_foot','RL_foot','RR_foot'],preserve_order=True)
    from isaaclab.utils.math import quat_apply
    centers=torch.tensor([[0.,.05461429,0.],[0.,-.05461429,0.],[0.,.05461429,0.],[0.,-.05461429,0.]],device=env.device)
    xyz=r.data.body_pos_w.torch[:,ids]+quat_apply(r.data.body_quat_w.torch[:,ids],centers[None].expand(env.num_envs,4,3))
    relative=xyz-env.scene.env_origins[:,None,:]
    cumulative=0.
    for name,sub in terrain.cfg.terrain_generator.sub_terrains.items():
        cols=terrain.cfg.terrain_generator.num_cols
        start=round(cumulative*cols); cumulative+=sub.proportion; end=round(cumulative*cols)
        if not name.startswith('stairs'): continue
        mask=(terrain.terrain_types>=start)&(terrain.terrain_types<end)
        floor=terrain.flat_patches['as2w_exit'][terrain.terrain_levels,terrain.terrain_types,0,2]-env.scene.env_origins[:,2]
        on_exit=(relative[:,:,0]>3.086).all(-1)&(relative[:,:,1].abs()<3.8).all(-1)
        at_height=((relative[:,:,2]-(floor[:,None]+.086)).abs()<.035).all(-1)
        stable=mask&on_exit&at_height&~env.termination_manager.terminated
        env.stairs_top_count[mask]=torch.where(stable[mask],env.stairs_top_count[mask]+1,0)
        env.stairs_success|=mask&(env.stairs_top_count>=30)

def track_command_exposure(env):
    if env.scene.terrain.cfg.terrain_type!='generator': return
    if not hasattr(env,'curriculum_command_distance'):
        env.curriculum_command_distance=torch.zeros(env.num_envs,device=env.device)
    env.curriculum_command_distance+=env.command_manager.get_command('base_velocity')[:,:2].norm(dim=-1)*env.step_dt

def terrain_levels(env,env_ids):
    terrain=env.scene.terrain
    if terrain.cfg.terrain_type!='generator': return 0.
    if not hasattr(env,'curriculum_window'):
        generator=terrain.cfg.terrain_generator
        env.curriculum_window=CurriculumWindows((generator.num_rows,generator.num_cols),env.device)
        env.curriculum_command_distance=torch.zeros(env.num_envs,device=env.device)
        env.curriculum_moves={'up':0,'down':0}
    if env_ids is None or isinstance(env_ids,slice): env_ids=torch.arange(env.num_envs,device=env.device)[env_ids if env_ids is not None else slice(None)]
    complete=env.termination_manager.terminated[env_ids]|env.termination_manager.time_outs[env_ids]
    ids=env_ids[(env.episode_length_buf[env_ids]>0)&complete]
    if len(ids)==0:
        env.curriculum_command_distance[env_ids]=0
        return terrain.terrain_levels.float().mean()
    level=terrain.terrain_levels[ids].clone(); types=terrain.terrain_types[ids].clone()
    dist=(env.scene['robot'].data.root_pos_w.torch[ids,:2]-env.scene.env_origins[ids,:2]).norm(dim=-1)
    success=(dist>4.)&~env.termination_manager.terminated[ids]
    stair_mask=torch.zeros(len(ids),dtype=torch.bool,device=env.device)
    cumulative=0.
    for name,sub in terrain.cfg.terrain_generator.sub_terrains.items():
        cols=terrain.cfg.terrain_generator.num_cols
        start=round(cumulative*cols); cumulative+=sub.proportion; end=round(cumulative*cols)
        if name.startswith('stairs'):
            mask=(types>=start)&(types<end); stair_mask|=mask
    if stair_mask.any():
        success[stair_mask]=getattr(env,'stairs_success',torch.zeros(env.num_envs,dtype=torch.bool,device=env.device))[ids[stair_mask]]
    commanded=env.curriculum_command_distance[ids].clone()
    shortfall=env.termination_manager.terminated[ids]|((commanded>0)&(dist<.5*commanded))
    window=env.curriculum_window
    up,down,closed=window.record(level,types,success,shortfall,commanded,dist)
    terrain.update_env_origins(ids,up,down)
    env.curriculum_moves['up']+=int(up.sum()); env.curriculum_moves['down']+=int(down.sum())
    env.curriculum_command_distance[env_ids]=0
    if closed and hasattr(env,'curriculum_log_path'):
        with env.curriculum_log_path.open('a') as stream:
            for row in closed:
                row['policy_step']=env.common_step_counter
                stream.write(json.dumps(row,allow_nan=False)+'\n')
    return {'mean_level':terrain.terrain_levels.float().mean(),'frozen_windows':window.frozen.sum(),
        'promotions_total':env.curriculum_moves['up'],'demotions_total':env.curriculum_moves['down'],
        'closed_windows':window.windows.sum()}
