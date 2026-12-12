"""Window decisions queue the whole cell, then migrate each env at its own reset."""
import json
import torch
from as2w_rl.curriculum_window_v2 import CurriculumWindowV2

def terrain_levels_v2(env,env_ids):
    terrain=env.scene.terrain
    if terrain.cfg.terrain_type!='generator':return 0.
    if not hasattr(env,'curriculum_window'):
        g=terrain.cfg.terrain_generator
        env.curriculum_window=CurriculumWindowV2((g.num_rows,g.num_cols))
        env.curriculum_command_distance=torch.zeros(env.num_envs,device=env.device)
        env.curriculum_pending_level=torch.full((env.num_envs,),-1,dtype=torch.long,device=env.device)
        env.curriculum_moves={'up':0,'down':0}
    if env_ids is None or isinstance(env_ids,slice):
        env_ids=torch.arange(env.num_envs,device=env.device)[env_ids if env_ids is not None else slice(None)]
    complete=env.termination_manager.terminated[env_ids]|env.termination_manager.time_outs[env_ids]
    ids=env_ids[(env.episode_length_buf[env_ids]>0)&complete]
    w=env.curriculum_window;closed=[]
    if len(ids):
        level=terrain.terrain_levels[ids].clone();kind=terrain.terrain_types[ids].clone()
        dist=(env.scene['robot'].data.root_pos_w.torch[ids,:2]-env.scene.env_origins[ids,:2]).norm(dim=-1)
        physical=env.termination_manager.terminated[ids]
        success=(dist>4.)&~physical
        cumulative=0.;g=terrain.cfg.terrain_generator
        for name,sub in g.sub_terrains.items():
            start=round(cumulative*g.num_cols);cumulative+=sub.proportion;end=round(cumulative*g.num_cols)
            if name.startswith('stairs'):
                mask=(kind>=start)&(kind<end)
                success[mask]=getattr(env,'stairs_success',torch.zeros(env.num_envs,dtype=torch.bool,device=env.device))[ids[mask]]&~physical[mask]
        command=env.curriculum_command_distance[ids]
        progress=dist/command.clamp_min(1e-6)
        batch=torch.stack([level,kind,success,progress,command,physical],dim=-1).detach().cpu().tolist()
        for lv,ty,ok,p,cmd,failed in batch:
            rows,_=w.record(int(lv),int(ty),bool(ok),p,cmd,bool(failed))
            closed.extend(rows)
    if w.pending:
        up,down=w.take_pending(terrain.terrain_levels.detach().cpu().tolist(),terrain.terrain_types.detach().cpu().tolist())
        delta=torch.tensor(up,device=env.device,dtype=torch.long)-torch.tensor(down,device=env.device,dtype=torch.long)
        queue=(delta!=0)&(env.curriculum_pending_level<0)
        env.curriculum_pending_level[queue]=(terrain.terrain_levels[queue]+delta[queue]).clamp(0,terrain.cfg.terrain_generator.num_rows-1)
    # Do not change level/origin for any live episode: only the reset IDs consume targets.
    move_ids=env_ids[env.curriculum_pending_level[env_ids]>=0]
    if len(move_ids):
        old=terrain.terrain_levels[move_ids].clone();new=env.curriculum_pending_level[move_ids]
        env.curriculum_moves['up']+=int((new>old).sum());env.curriculum_moves['down']+=int((new<old).sum())
        terrain.terrain_levels[move_ids]=new
        terrain.env_origins[move_ids]=terrain.terrain_origins[new,terrain.terrain_types[move_ids]]
        env.curriculum_pending_level[move_ids]=-1
    env.curriculum_command_distance[env_ids]=0
    if closed and hasattr(env,'curriculum_log_path'):
        with env.curriculum_log_path.open('a') as f:
            for row in closed:
                row.update({'policy_step':env.common_step_counter,'deferred_to_individual_reset':True,
                    'pending_envs_total':int((env.curriculum_pending_level>=0).sum()),
                    'stall_rate':None,'stall_metric_collected':False})
                f.write(json.dumps(row,allow_nan=False)+'\n')
    return {'mean_level':terrain.terrain_levels.float().mean(),'frozen_windows':int(w.frozen.sum()),
        'promotions_total':env.curriculum_moves['up'],'demotions_total':env.curriculum_moves['down'],
        'closed_windows':w.windows_total()}
