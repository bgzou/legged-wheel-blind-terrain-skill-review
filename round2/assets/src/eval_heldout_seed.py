"""One held-out seed, exact pre-reset state recording, no training updates."""
import argparse,json,hashlib,subprocess,time
from pathlib import Path
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--checkpoint',required=True); parser.add_argument('--run-name',required=True)
parser.add_argument('--seed',type=int,required=True); parser.add_argument('--stage',default='M1',choices=['M1','M2','M3'])
parser.add_argument('--terrain',default='flat'); parser.add_argument('--num-envs',type=int,default=16)
parser.add_argument('--height',type=float,default=None)
args=parser.parse_args()
ROOT=Path(__file__).resolve().parents[1]; checkpoint=Path(args.checkpoint).resolve()
assert checkpoint.is_relative_to((ROOT/'outputs/checkpoints').resolve())
out=ROOT/'outputs/eval'/args.run_name; out.mkdir(parents=True,exist_ok=False)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(name,v): (out/name).write_text(json.dumps(v,indent=2,default=str,allow_nan=False))
ckptmeta=json.loads(checkpoint.with_name(checkpoint.name+'.manifest.json').read_text()); assert sha(checkpoint)==ckptmeta['sha256']
write('run_manifest.json',{'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
    'config_sha256':None,'envs':args.num_envs,'iters':0,'seed':args.seed,'taskbook_version':'V2+R-001','checkpoint_sha256':sha(checkpoint),'checkpoint':str(checkpoint),'stage':args.stage,'terrain':args.terrain})
from isaaclab.app import AppLauncher
app=AppLauncher(headless=True).app
import torch,numpy as np,gymnasium as gym,as2w_rl
from rsl_rl.runners import OnPolicyRunner
from isaaclab_rl.rsl_rl import RslRlVecEnvWrapper
from isaaclab.envs import mdp
from isaaclab.managers import EventTermCfg
from as2w_rl.tasks.manager_based.locomotion.as2w.as2w_env_cfg import FlatEnvCfg,RoughEnvCfg,StairsEnvCfg
from as2w_rl.tasks.manager_based.locomotion.as2w.agents.rsl_rl_ppo_cfg import AS2WRunnerCfg,native_runner_dict
from as2w_rl.tasks.manager_based.locomotion.as2w.mdp.audit import AuditRecorderCfg
torch.set_num_threads(8); torch.manual_seed(args.seed); np.random.seed(args.seed)
cfg=FlatEnvCfg() if args.terrain=='flat' else (StairsEnvCfg() if args.stage=='M3' else RoughEnvCfg())
cfg.scene.num_envs=args.num_envs; cfg.seed=args.seed; cfg.recorders=AuditRecorderCfg()
if args.terrain!='flat':
    generator=cfg.scene.terrain.terrain_generator
    chosen=generator.sub_terrains[args.terrain]; chosen.proportion=1.; generator.sub_terrains={args.terrain:chosen}
    cfg.curriculum=None; generator.curriculum=False; generator.num_cols=1; generator.num_rows=3
    generator.difficulty_range=(.15,.55); generator.seed=args.seed; cfg.scene.terrain.max_init_terrain_level=None
    if args.height is not None:
        difficulty=(args.height-.05)/.11; generator.difficulty_range=(difficulty,difficulty)
for group in [cfg.observations.policy,cfg.observations.critic]:
    for term_name in ['ang','gravity','pos','vel']: getattr(group,term_name).params['noise']=False
cfg.commands.base_velocity.resampling_time_range=(1000.,1000.); cfg.commands.base_velocity.rel_standing_envs=0.
index=[1701,2701,3701].index(args.seed)
sf=[.45,.55,.65][index]; df=[.30,.40,.50][index]
cfg.scene.terrain.physics_material.static_friction=sf; cfg.scene.terrain.physics_material.dynamic_friction=df
cfg.events.heldout_initial=EventTermCfg(func=mdp.reset_root_state_uniform,mode='reset',params={
    'pose_range':{'x':(-.25,.25),'y':(-.25,.25),'yaw':(-.15,.15)},'velocity_range':{}})
runner_cfg=AS2WRunnerCfg()
write('train_config.snapshot.json',{'env':cfg.to_dict(),'runner':native_runner_dict(runner_cfg),'standard_DR':False,'heldout_seed_friction':[sf,df]})
manifest=json.loads((out/'run_manifest.json').read_text()); manifest['config_sha256']=sha(out/'train_config.snapshot.json'); write('run_manifest.json',manifest)
task='AS2W-Blind-Flat-v0' if args.terrain=='flat' else 'AS2W-Blind-Rough-v0'
env=RslRlVecEnvWrapper(gym.make(task,cfg=cfg),clip_actions=None); core=env.unwrapped
runner=OnPolicyRunner(env,native_runner_dict(runner_cfg),log_dir=None,device='cuda:0')
runner.load(str(checkpoint),load_cfg={'actor':True,'critic':True,'optimizer':False,'iteration':False,'rnd':False})
policy=runner.get_inference_policy(device='cuda:0')
commands=torch.zeros((args.num_envs,3),device=env.device)
probes=[[.3,0,0],[-.3,0,0],[0,.1,0],[0,-.1,0],[0,0,.4],[0,0,-.4],[.25,.05,.3],[-.25,-.05,-.3]]
for i in range(4,args.num_envs):
    commands[i]=torch.tensor(probes[i-4],device=env.device) if i<12 else torch.tensor([np.random.uniform(-.3,.3),np.random.uniform(-.1,.1),np.random.uniform(-.4,.4)],device=env.device)
if args.terrain!='flat':
    commands[:,0]=.3; commands[:,1:]=0.
term=core.command_manager.get_term('base_velocity'); term.vel_command_b.copy_(commands); term.is_standing_env[:]=False
# Fill reset history with this evaluation command; no old sampled command may remain.
core.observation_manager.reset(); core.obs_buf=core.observation_manager.compute(update_history=True)
obs=env.get_observations(); records=[]; first_done=np.full(args.num_envs,1000,dtype=int); failed=np.zeros(args.num_envs,dtype=bool)
finished=np.zeros(args.num_envs,dtype=bool); reached=np.zeros(args.num_envs,dtype=bool); stable_count=np.zeros(args.num_envs,dtype=int)
origins=core.scene.env_origins.cpu().numpy()
if args.terrain!='flat':
    terrain=core.scene.terrain
    exit_floor=terrain.flat_patches['as2w_exit'][terrain.terrain_levels,terrain.terrain_types,0,2].cpu().numpy()
start=time.perf_counter()
with torch.inference_mode():
    for step in range(1000):
        obs,reward,done,info=env.step(policy(obs))
        snapshot=core.audit_snapshot
        assert all(np.isfinite(v).all() for k,v in snapshot.items() if k not in ('terminated','timeout'))
        records.append(snapshot)
        active=~finished; new_failure=snapshot['terminated']&active
        new_goal=np.zeros(args.num_envs,dtype=bool)
        if args.terrain!='flat':
            xyz=snapshot['wheel_xyz']; relative=xyz-origins[:,None,:]
            exit_x=5.0 if args.terrain.startswith('slope') else 3.0
            upright=1-2*(snapshot['base_pose'][:,3]**2+snapshot['base_pose'][:,4]**2)>=np.cos(np.deg2rad(20))
            on_exit=(relative[:,:,0]>exit_x+.086).all(-1)&(np.abs(relative[:,:,1])<3.5).all(-1)&upright
            if args.terrain.startswith(('slope','stairs')): on_exit&=(np.abs(xyz[:,:,2]-(exit_floor[:,None]+.086))<.035).all(-1)
            stable_count=np.where(on_exit&active&~new_failure,stable_count+1,0)
            new_goal=(stable_count>=30)&active&~new_failure
        new_done=new_failure|new_goal|(snapshot['timeout']&active)
        first_done[new_done]=step+1; failed|=new_failure; reached|=new_goal; finished|=new_done
        term.vel_command_b.copy_(commands); term.is_standing_env[:]=False
data={k:np.array([r[k] for r in records]) for k in records[0]}; data['time']=np.arange(1,1001)*.02
data['valid']=np.arange(1000)[:,None]<first_done[None,:]
data['goal_reached']=reached
np.savez_compressed(out/'trajectory.npz',**data)
error=data['base_velocity_body'][:,:,[0,1,5]]-data['command']
rmse=np.sqrt(np.mean(error[data['valid']]**2,axis=0))
from scipy.spatial.transform import Rotation
zero=[]
for i in range(4 if args.terrain=='flat' else 0):
    pos=data['base_pose'][500:,i,:3]; yaws=np.unwrap(Rotation.from_quat(data['base_pose'][500:,i,3:7]).as_euler('xyz')[:,2])
    speed=np.linalg.norm(data['base_velocity_body'][500:,i,:2],axis=-1)
    row={'env':i,'mean_speed_last_10s':float(speed.mean()),'displacement_last_10s':float(np.linalg.norm(pos[-1,:2]-pos[0,:2])),
        'yaw_change_last_10s':float(abs(yaws[-1]-yaws[0])),'failed':bool(failed[i])}
    row['pass']=not row['failed'] and row['mean_speed_last_10s']<=.02 and row['displacement_last_10s']<=.10 and row['yaw_change_last_10s']<=.10
    zero.append(row)
def longest(mask):
    indices=np.flatnonzero(mask)
    if len(indices)==0: return 0.
    return max(map(len,np.split(indices,np.where(np.diff(indices)>1)[0]+1)))*.02
cap=(np.abs(data['target'][:,:,12:])>=.9*7.56).any(-1)&data['valid']
stall=(data['base_velocity_body'][:,:,0]<.02)&(data['command'][:,:,0]>=.1)&((np.linalg.norm(data['contact'],axis=-1)>1).sum(-1)>=2)&data['valid']
summary={'seed':args.seed,'terrain':args.terrain,'height':args.height,'episodes':args.num_envs,'no_failure_episode_rate':float((~failed).mean()),
    'task_success_rate':float((~failed).mean()) if args.terrain=='flat' else float(reached.mean()),'goal_reached':reached.tolist(),
    'max_cap_seconds':max(longest(cap[:,i]) for i in range(args.num_envs)),
    'max_stall_seconds':max(longest(stall[:,i]) for i in range(args.num_envs)),
    'rmse_vx_vy_wz':rmse.tolist(),'zero_command':zero,'zero_drift_pass':all(r['pass'] for r in zero),
    'failed_episodes':failed.tolist(),'episode_steps':first_done.tolist(),'elapsed_seconds':time.perf_counter()-start,
    'checkpoint':str(checkpoint),'checkpoint_sha256':sha(checkpoint),'standard_DR':False,
    'base_height_mean':float(data['base_height'][data['valid']&data['surface_supported']].mean()),'wheel_target_saturation':float((np.abs(data['target'][:,:,12:])>=.9*7.56)[data['valid']].mean()),
    'torque_rms':np.sqrt(np.mean(data['tau'][data['valid']]**2,axis=0)).tolist()}
write('eval_summary.json',summary)
print('EVAL_RESULT '+json.dumps(summary),flush=True)
env.close(); app.close()
