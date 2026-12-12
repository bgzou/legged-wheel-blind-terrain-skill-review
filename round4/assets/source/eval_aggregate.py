"""Run fixed-seed heldout episodes and report V2 gates, never training reward gates."""
import argparse,subprocess,json,hashlib,time,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--checkpoint',required=True); parser.add_argument('--run-name',required=True)
parser.add_argument('--stage',choices=['M1','M2','M3'],default='M1')
parser.add_argument('--workers',type=int,choices=[1,2,3,4,5],default=1)
args=parser.parse_args()
ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'outputs/eval'/args.run_name; out.mkdir(parents=True,exist_ok=False)
def write(name,value): (out/name).write_text(json.dumps(value,indent=2,default=str,allow_nan=False))
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
protocol_path=ROOT/'docs'/('NIGHT_EVAL_PROTOCOL.json' if args.stage=='M1' else 'NIGHT_M2_EVAL_PROTOCOL.json')
protocol=json.loads(protocol_path.read_text())
manifest={'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
    'config_sha256':sha(protocol_path),'envs':16,'iters':0,'seed':protocol['seeds'],
    'taskbook_version':'V2+R-001','checkpoint':args.checkpoint,'checkpoint_sha256':sha(args.checkpoint),'stage':args.stage}
write('run_manifest.json',manifest)
cases=[('flat',None)] if args.stage=='M1' else ([(t,None) for t in protocol['M2']['terrains']] if args.stage=='M2' else [(t,h) for t in protocol['M3']['terrains'] for h in protocol['M3']['heights']])
summaries=[]; trajectories=[]; start=time.time()
def evaluate_case(case):
        terrain,height,seed=case
        name=f'{args.run_name}_{terrain}'+(f'_h{height:.2f}' if height is not None else '')+f'_{seed}'
        log=ROOT/'outputs/logs'/f'{name}.log'; assert not log.exists()
        command=[str(ROOT/'bin/py'),str(ROOT/'scripts/eval_heldout_seed.py'),'--checkpoint',args.checkpoint,'--run-name',name,'--seed',str(seed),'--stage',args.stage,'--terrain',terrain]
        if height is not None: command+=['--height',str(height)]
        with log.open('w') as stream:
            process=subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,cwd=ROOT)
            (ROOT/'outputs/logs'/f'{name}.pid').write_text(str(process.pid))
            rc=process.wait(timeout=900)
        if rc: raise RuntimeError(f'heldout child failed rc={rc}: {log}')
        child=ROOT/'outputs/eval'/name
        print(f'HELDOUT_FINISHED {terrain} seed={seed}',flush=True)
        return json.loads((child/'eval_summary.json').read_text()),{k:v for k,v in np.load(child/'trajectory.npz').items()}

# Independent seeded processes; map preserves the original terrain/seed aggregation order.
with ThreadPoolExecutor(max_workers=args.workers) as pool:
    for summary,trajectory in pool.map(evaluate_case,[(terrain,height,seed) for terrain,height in cases for seed in protocol['seeds']]):
        summaries.append(summary); trajectories.append(trajectory)
data={k:np.stack([t[k] for t in trajectories]) for k in trajectories[0]}
np.savez_compressed(out/'trajectory.npz',**data)
error=data['base_velocity_body'][...,[0,1,5]]-data['command']; valid=data['valid']
rmse=np.sqrt(np.mean(error[valid]**2,axis=0)); failure_rate=float(np.mean([f for s in summaries for f in s['failed_episodes']]))
zero=all(s['zero_drift_pass'] for s in summaries)
gate={'no_failure_rate':{'value':1-failure_rate,'minimum':.9,'pass':1-failure_rate>=.9},
    'vx_rmse':{'value':float(rmse[0]),'less_than':.15,'pass':bool(rmse[0]<.15)},
    'vy_rmse':{'value':float(rmse[1]),'less_than':.12,'pass':bool(rmse[1]<.12)},
    'wz_rmse':{'value':float(rmse[2]),'less_than':.15,'pass':bool(rmse[2]<.15)},
    'zero_drift':{'value':zero,'pass':zero}}
q=data['base_pose'][...,3:7]; rpy=Rotation.from_quat(q.reshape(-1,4)).as_euler('xyz').reshape(*q.shape[:-1],3)
axis=Rotation.from_quat(data['wheel_quat'].reshape(-1,4)).apply(np.tile([0.,1.,0.],(data['wheel_quat'].size//4,1))).reshape(*data['wheel_quat'].shape[:-1],3)
tangent=np.cross(axis,[0.,0.,1.]); tangent/=np.maximum(np.linalg.norm(tangent,axis=-1,keepdims=True),1e-8)
v=np.diff(data['wheel_xyz'],axis=1,prepend=data['wheel_xyz'][:,:1])/.02
long=(v*tangent).sum(-1); slip=np.abs(long-.086*data['dq'][...,12:])/np.maximum(np.abs(long),.1)
contact=np.linalg.norm(data['contact'],axis=-1)>1.
def stats(a):
    a=np.asarray(a); return {'mean':float(a.mean()),'p05':float(np.quantile(a,.05)),'p95':float(np.quantile(a,.95)),'min':float(a.min()),'max':float(a.max())}
summary={'stage':args.stage,'checkpoint':args.checkpoint,'checkpoint_sha256':sha(args.checkpoint),
    'seeds':protocol['seeds'],'episodes_per_terrain':48,'full_episode_duration_s':20,
    'success_rate':float(np.mean([s['task_success_rate'] for s in summaries])),'no_failure_rate':1-failure_rate,
    'vx_vy_wz_rmse':rmse.tolist(),'gate':gate,'PASS':all(g['pass'] for g in gate.values()),
    'per_seed':summaries,'base_height':stats(data['base_height'][valid&data['surface_supported']]),
    'orientation':{'roll_rad':stats(rpy[...,0][valid]),'pitch_rad':stats(rpy[...,1][valid])},
    'wheel_speed_saturation':float((np.abs(data['target'][...,12:])>=.9*7.56)[valid].mean()),
    'wheel_slip_ratio':stats(slip[valid]),'contact_duration':{'per_wheel_fraction':contact[valid].mean(0).tolist()},
    'torque_rms':np.sqrt(np.mean(data['tau'][valid]**2,axis=0)).tolist(),
    'action_saturation':float((np.abs(data['raw'])>1)[valid].mean()),'fall_rate':failure_rate,
    'stair_completion':None,'elapsed_seconds':time.time()-start,'protocol_sha256':manifest['config_sha256']}
tilt=np.arccos(np.clip(1-2*(q[...,0]**2+q[...,1]**2),-1,1))
for angle in [20,80]:
    summary['orientation'][f'combined_tilt_over_{angle}deg_seconds_per_episode']=stats(((tilt>np.deg2rad(angle))&valid).sum(axis=1)*.02)
air=(~contact)&valid[...,None]
def longest_run(mask):
    edges=np.flatnonzero(np.diff(np.r_[False,mask,False].astype(np.int8)))
    return float((edges[1::2]-edges[::2]).max(initial=0))*.02
summary['contact_duration']['airborne_seconds_per_wheel_per_episode']=stats(air.sum(axis=1)*.02)
summary['contact_duration']['longest_contiguous_airborne_seconds_per_wheel']=[
    max(longest_run(air[i,:,e,w]) for i in range(len(summaries)) for e in range(16)) for w in range(4)]
if args.stage=='M2':
    # Preserve the frozen M1 gates for flat retention; nonflat completion is gated separately.
    flat_indices=[i for i,s in enumerate(summaries) if s['terrain']=='flat']
    flat_error=np.concatenate([error[i][valid[i]] for i in flat_indices]); flat_rmse=np.sqrt((flat_error**2).mean(0))
    flat_success=float(np.mean([not f for i in flat_indices for f in summaries[i]['failed_episodes']]))
    gate={'flat_no_failure_rate':{'value':flat_success,'minimum':.9,'pass':flat_success>=.9},
        **{f'flat_{name}_rmse':{'value':float(flat_rmse[j]),'less_than':limit,'pass':bool(flat_rmse[j]<limit)} for j,(name,limit) in enumerate([('vx',.15),('vy',.12),('wz',.15)])},
        'flat_zero_drift':{'value':all(summaries[i]['zero_drift_pass'] for i in flat_indices),'pass':all(summaries[i]['zero_drift_pass'] for i in flat_indices)}}
    by_terrain={}
    for terrain,_ in cases:
        if terrain=='flat': continue
        indices=[i for i,s in enumerate(summaries) if s['terrain']==terrain]
        local=np.concatenate([error[i][valid[i]] for i in indices])
        rate=float(np.mean([summaries[i]['task_success_rate'] for i in indices])); planar=float(np.sqrt(np.mean(np.sum(local[:,:2]**2,axis=-1))))
        cap=max(summaries[i]['max_cap_seconds'] for i in indices); stall=max(summaries[i]['max_stall_seconds'] for i in indices)
        by_terrain[terrain]={'success_rate':rate,'planar_RMSE':planar,'max_cap_seconds':cap,'max_stall_seconds':stall}
        gate.update({f'{terrain}_success':{'value':rate,'minimum':.8,'pass':rate>=.8},
            f'{terrain}_velocity':{'value':planar,'maximum':.25,'pass':planar<=.25},
            f'{terrain}_cap':{'value':cap,'maximum':2.,'pass':cap<=2.},f'{terrain}_stall':{'value':stall,'maximum':2.,'pass':stall<=2.}})
    summary.update({'gate':gate,'PASS':all(g['pass'] for g in gate.values()),'per_terrain':by_terrain})
if args.stage=='M3':
    gate={}
    for terrain,height in cases:
        selected=[s for s in summaries if s['terrain']==terrain and s['height']==height]
        rate=float(np.mean([s['task_success_rate'] for s in selected])); limit=.8 if height==.10 else .7
        gate[f'{terrain}_{height:.2f}']={'value':rate,'minimum':limit,'pass':rate>=limit}
    summary.update({'gate':gate,'PASS':all(g['pass'] for g in gate.values()),'stair_completion':{k:g['value'] for k,g in gate.items()}})
write('eval_summary.json',summary)
import csv
with (out/'eval_episodes.csv').open('w',newline='') as stream:
    fields=['seed','terrain','env','steps','duration_s','success','vx_rmse','vy_rmse','wz_rmse']; writer=csv.DictWriter(stream,fieldnames=fields); writer.writeheader()
    for i,s in enumerate(summaries):
        for env in range(16):
            values=error[i,:,env][valid[i,:,env]]; er=np.sqrt((values**2).mean(0))
            writer.writerow(dict(seed=s['seed'],terrain=s['terrain'],env=env,steps=s['episode_steps'][env],duration_s=s['episode_steps'][env]*.02,
                success=(not s['failed_episodes'][env]) if s['terrain']=='flat' else s['goal_reached'][env],vx_rmse=er[0],vy_rmse=er[1],wz_rmse=er[2]))
print('GATE_RESULT '+json.dumps({'checkpoint':args.checkpoint,'stage':args.stage,'PASS':summary['PASS'],'gate':gate}),flush=True)
