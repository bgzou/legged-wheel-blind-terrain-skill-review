"""Native RSL-RL PPO entry. Own checkpoint provenance, resource guards and deadlines."""
import argparse,json,time,hashlib,subprocess,threading,shutil,traceback,os,signal
from pathlib import Path
from datetime import datetime,timezone,timedelta

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--stage',choices=['M1','M2','M3'],default='M1')
parser.add_argument('--run-name',required=True)
parser.add_argument('--num-envs',type=int,default=2048)
parser.add_argument('--max-iterations',type=int,required=True)
parser.add_argument('--seed',type=int,default=601)
parser.add_argument('--resume',default=None)
parser.add_argument('--resume-iteration',action='store_true')
parser.add_argument('--lr',type=float,default=.001)
parser.add_argument('--stop-at',default=None,help='Optional ISO deadline; otherwise bounded by iteration budget')
parser.add_argument('--preceding-evidence',default=None,help='Verified evidence bundle under outputs/evidence for a new stage')
parser.add_argument('--yaw-limit',type=float,default=None,help='Optional global angular-command sampling bound (semantics unchanged)')
parser.add_argument('--dr-profile',choices=['contract','skill'],default='contract',help='Skill is an opt-in M1-sized DR profile for M2; default keeps stage contract ranges')
parser.add_argument('--leg-init-std',type=float,default=None,help='One-time M2 leg exploration reset after loading; wheel std and physical scales unchanged')
parser.add_argument('--no-dr',action='store_true')
parser.add_argument('--performance-only',action='store_true',help='Isolated 100-update capacity benchmark; checkpoint cannot seed formal stages')
parser.add_argument('--capacity-evidence',default=None,help='Verified 100-update report required for formal >2048 env runs')
parser.add_argument('--curriculum-profile',choices=['legacy','window-v2'],default='legacy')
args=parser.parse_args()
ROOT=Path(__file__).resolve().parents[1]
assert 1<=args.num_envs<=4096
if args.performance_only:
    assert args.stage=='M2' and args.max_iterations==100
elif args.num_envs>2048:
    assert args.capacity_evidence,'>2048 needs a completed 100-update capacity report'
    capacity_path=(ROOT/args.capacity_evidence).resolve()
    assert capacity_path.is_relative_to((ROOT/'outputs/round4').resolve())
    capacity=json.loads(capacity_path.read_text())
    assert capacity['capacity_PASS'] and capacity['envs']>=args.num_envs
    measured=(ROOT/'outputs/checkpoints'/capacity['run']/'run_manifest.json').resolve()
    assert measured.is_relative_to((ROOT/'outputs/checkpoints').resolve())
    assert hashlib.sha256(measured.read_bytes()).hexdigest()==capacity['train_manifest_sha256']
    measured_config=json.loads(measured.read_text())
    assert measured_config['performance_only'] and measured_config['state']=='completed' and measured_config['iterations_completed_this_run']==100
if args.stage!='M1': assert args.resume,'later stages must warm-start this task\'s verified preceding stage'
run=ROOT/'outputs/checkpoints'/args.run_name; run.mkdir(parents=True,exist_ok=False)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(name,value):
    p=run/name; temp=p.with_suffix(p.suffix+'.tmp'); temp.write_text(json.dumps(value,indent=2,default=str,allow_nan=False)); temp.replace(p)
manifest={'stage':args.stage,'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
    'config_sha256':None,'envs':args.num_envs,'iters':args.max_iterations,'seed':args.seed,
    'taskbook_version':'V2/2026-12-12 + R-001','revision':'reward base height .403; observation reference unchanged',
    'started_at':datetime.now(timezone(timedelta(hours=8))).isoformat(),'state':'starting','checkpoint_manifests':[],
    'asset_sha256':sha(ROOT/'assets/as2w.urdf'),'resume':args.resume,'training_performed':True}
write('run_manifest.json',manifest)
manifest['performance_only']=args.performance_only
stop_at=datetime.fromisoformat(args.stop_at).timestamp() if args.stop_at else float('inf')
resource={'peak_gpu_mib':0.,'min_disk_gib':1e9}; stop_event=threading.Event(); stop_reason=[None]
def monitor():
    while not stop_event.is_set():
        try:
            mem=float(subprocess.check_output(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader,nounits'],text=True).strip())
            disk=shutil.disk_usage(ROOT).free/2**30
            resource['peak_gpu_mib']=max(resource['peak_gpu_mib'],mem); resource['min_disk_gib']=min(resource['min_disk_gib'],disk)
            if disk<10: stop_reason[0]='disk below 10 GiB'
            if mem>44*1024: stop_reason[0]='GPU above 44 GiB'
            if time.time()>=stop_at: stop_reason[0]=f'deadline {args.stop_at}'
        except Exception as e: resource['monitor_error']=str(e)
        stop_event.wait(1.)
threading.Thread(target=monitor,daemon=True).start()
class ControlledStop(RuntimeError): pass
def requested_stop(signum,frame): stop_reason[0]=f'owned run stop signal {signum}'
signal.signal(signal.SIGTERM,requested_stop); signal.signal(signal.SIGINT,requested_stop)
from isaaclab.app import AppLauncher
app=AppLauncher(headless=True).app
import torch,gymnasium as gym,as2w_rl,numpy as np
from isaaclab_rl.rsl_rl import RslRlVecEnvWrapper
from rsl_rl.runners import OnPolicyRunner
from as2w_rl.tasks.manager_based.locomotion.as2w.as2w_env_cfg import FlatEnvCfg,RoughEnvCfg,StairsEnvCfg
from as2w_rl.tasks.manager_based.locomotion.as2w.agents.rsl_rl_ppo_cfg import AS2WRunnerCfg,native_runner_dict
from as2w_rl.tasks.manager_based.locomotion.as2w.mdp.events import configure_dr
from as2w_rl.numerical import FiniteGuard
finite_guard=FiniteGuard(run)
torch.set_num_threads(8); torch.manual_seed(args.seed); np.random.seed(args.seed)
cfg={'M1':FlatEnvCfg,'M2':RoughEnvCfg,'M3':StairsEnvCfg}[args.stage]()
cfg.scene.num_envs=args.num_envs; cfg.seed=args.seed
if args.dr_profile=='skill': assert args.stage=='M2','skill profile is only defined for the proposed M2 skill phase'
if not args.no_dr: cfg=configure_dr(cfg,'M1' if args.dr_profile=='skill' else args.stage)
if args.curriculum_profile=='window-v2':
    assert args.stage=='M2','ROUND4 window-v2 geometry profile is defined for M2'
    from as2w_rl.tasks.manager_based.locomotion.as2w.mdp.curriculum_v2 import terrain_levels_v2
    cfg.curriculum.levels.func=terrain_levels_v2
    cfg.scene.terrain.terrain_generator.difficulty_range=(.15,.55)
    cfg.scene.terrain.max_init_terrain_level=2
if args.stage!='M1':
    cfg.commands.base_velocity.ranges.lin_vel_x=(-.5,.5)
    cfg.commands.base_velocity.ranges.lin_vel_y=(-.15,.15)
    cfg.commands.base_velocity.ranges.ang_vel_z=(-.6,.6)
if args.yaw_limit is not None:
    assert 0<args.yaw_limit<=max(abs(x) for x in cfg.commands.base_velocity.ranges.ang_vel_z)
    cfg.commands.base_velocity.ranges.ang_vel_z=(-args.yaw_limit,args.yaw_limit)
runner_cfg=AS2WRunnerCfg(); runner_cfg.seed=args.seed; runner_cfg.save_interval=50; runner_cfg.max_iterations=args.max_iterations
runner_cfg.algorithm.learning_rate=args.lr
config={'env':cfg.to_dict(),'runner':native_runner_dict(runner_cfg),'cli':vars(args)}
write('train_config.snapshot.json',config); manifest['config_sha256']=sha(run/'train_config.snapshot.json'); write('run_manifest.json',manifest)
class GuardedEnv(RslRlVecEnvWrapper):
    def step(self,actions):
        if stop_reason[0]: raise ControlledStop(stop_reason[0])
        finite_guard.check('policy_action',{'actions':actions})
        obs,rewards,dones,extras=super().step(actions)
        finite_guard.check('environment_step',{'reward':rewards,**{'obs.'+k:v for k,v in obs.items()},
            **{'reward_raw.'+k:v for k,v in self.unwrapped.reward_raw.items()}},
            {'step':self.unwrapped.common_step_counter})
        return obs,rewards,dones,extras
task={'M1':'AS2W-Blind-Flat-v0','M2':'AS2W-Blind-Rough-v0','M3':'AS2W-Blind-Stairs-v0'}[args.stage]
env=GuardedEnv(gym.make(task,cfg=cfg),clip_actions=None)
env.unwrapped.curriculum_log_path=run/'curriculum_windows.jsonl'
class AuditRunner(OnPolicyRunner):
    def save(self,path,infos=None):
        path=Path(path)
        # Native Runner saves the same iteration twice for a one-iteration run.
        if not path.exists(): super().save(str(path),infos)
        record={'checkpoint':str(path),'sha256':sha(path),'iteration_label':self.current_learning_iteration,
            'performance_only':args.performance_only,
            'git_commit':manifest['git_commit'],'config_sha256':manifest['config_sha256'],'stage':args.stage,'seed':args.seed,
            'parameters':manifest.get('parameters'),'timestamp':datetime.now(timezone(timedelta(hours=8))).isoformat()}
        write(path.name+'.manifest.json',record)
        if hasattr(env.unwrapped,'curriculum_window'):
            w=env.unwrapped.curriculum_window
            payload=({'window':w.state_dict(),'terrain_levels':env.unwrapped.scene.terrain.terrain_levels.detach().cpu(),
                'terrain_types':env.unwrapped.scene.terrain.terrain_types.detach().cpu(),
                'moves':dict(env.unwrapped.curriculum_moves),
                'pending_level':env.unwrapped.curriculum_pending_level.detach().cpu()} if hasattr(w,'state_dict') else
                {k:v.detach().cpu() for k,v in vars(w).items() if isinstance(v,torch.Tensor)})
            torch.save(payload,run/(path.name+'.curriculum.pt'))
        manifest['checkpoint_manifests']=sorted(p.name for p in run.glob('*.pt.manifest.json'))
        manifest['latest_checkpoint']=str(path); write('run_manifest.json',manifest)
runner=None; start=time.perf_counter()
try:
    runner=AuditRunner(env,native_runner_dict(runner_cfg),log_dir=str(run),device='cuda:0')
    manifest['parameters']={name:sum(p.numel() for p in getattr(runner.alg,name).parameters()) for name in ['actor','critic']}
    manifest['parameters']['total']=sum(manifest['parameters'].values())
    if args.resume:
        checkpoint=Path(args.resume).resolve()
        assert checkpoint.is_relative_to((ROOT/'outputs/checkpoints').resolve()),'foreign checkpoint refused'
        previous=json.loads(checkpoint.with_name(checkpoint.name+'.manifest.json').read_text())
        assert sha(checkpoint)==previous['sha256']
        assert not previous.get('performance_only',False),'performance-only checkpoint cannot seed skill training'
        assert args.stage!='M1' or args.resume_iteration,'M1 from scratch unless explicitly bounded diagnostic continuation'
        if args.stage!='M1' and not args.resume_iteration:
            required_stage={'M2':'M1','M3':'M2'}[args.stage]
            proof_dir=(ROOT/'outputs/evidence'/(args.preceding_evidence or required_stage)).resolve()
            assert proof_dir.is_relative_to((ROOT/'outputs/evidence').resolve())
            proof=json.loads((proof_dir/'eval_summary.json').read_text())
            assert proof['stage']==required_stage
            assert proof['PASS'] and proof['checkpoint_sha256']==previous['sha256'],'preceding stage gate/checkpoint mismatch'
            for line in (proof_dir/'SHA256SUMS.txt').read_text().splitlines():
                expected,name=line.split('  ',1); assert sha(proof_dir/name)==expected
            manifest['preceding_stage_evidence_sha256']=sha(proof_dir/'SHA256SUMS.txt')
            manifest['preceding_stage_evidence']=str(proof_dir)
        if args.resume_iteration:
            assert previous['stage']==args.stage,'iteration continuation must remain in the same stage'
        runner.load(str(checkpoint),load_cfg={'actor':True,'critic':True,'optimizer':True,'iteration':args.resume_iteration,'rnd':False})
        if args.resume_iteration: runner.current_learning_iteration+=1
        if args.resume_iteration and args.curriculum_profile=='window-v2':
            from as2w_rl.curriculum_resume import restore_window_curriculum
            previous_config=json.loads((checkpoint.parent/'train_config.snapshot.json').read_text())
            assert previous_config['cli'].get('curriculum_profile')=='window-v2'
            for key in ['difficulty_range','num_rows','num_cols','size']:
                assert json.dumps(previous_config['env']['scene']['terrain']['terrain_generator'][key],sort_keys=True)==json.dumps(config['env']['scene']['terrain']['terrain_generator'][key],sort_keys=True)
            assert previous_config['cli'].get('dr_profile')==args.dr_profile and args.leg_init_std is None
            state_path=checkpoint.with_name(checkpoint.name+'.curriculum.pt')
            saved=torch.load(state_path,map_location='cpu',weights_only=True)
            last_metrics=json.loads((checkpoint.parent/'train_metrics.jsonl').read_text().splitlines()[-1])['curriculum']
            moves={k:last_metrics[k] for k in ['up','down']}
            manifest['curriculum_resume']=restore_window_curriculum(env.unwrapped,saved,moves)
            manifest['curriculum_resume']['snapshot_sha256']=sha(state_path)
            # A resumed PPO run starts fresh physical episodes, retaining course statistics.
            env.unwrapped.reset()
            config['curriculum_resume']=manifest['curriculum_resume']
        # A bounded single-variable lr diagnostic can override the loaded optimizer lr.
        if args.lr!=.001:
            runner.alg.learning_rate=args.lr
            for group in runner.alg.optimizer.param_groups: group['lr']=args.lr
        manifest['resume_sha256']=previous['sha256']
    if args.leg_init_std is not None:
        assert args.stage=='M2' and 0<args.leg_init_std<=.5
        distribution=runner.alg.actor.distribution
        assert distribution.std_type=='scalar' and distribution.std_param.shape==(16,)
        before=distribution.std_param.detach().clone()
        with torch.no_grad(): distribution.std_param[:12].fill_(args.leg_init_std)
        assert torch.equal(distribution.std_param[12:],before[12:])
        manifest['initial_exploration_reset']={'before':before.cpu().tolist(),'after':distribution.std_param.detach().cpu().tolist(),
            'optimizer_state_reset':False,'mean_network_changed':False}
        config['initial_exploration_reset']=manifest['initial_exploration_reset']
    manifest['state']='running'
    finite_guard.attach_optimizer(runner.alg.optimizer)
    config['runner']['algorithm']['learning_rate']=runner.alg.learning_rate
    config['effective_resume']=args.resume
    write('train_config.snapshot.json',config); manifest['config_sha256']=sha(run/'train_config.snapshot.json')
    write('run_manifest.json',manifest)
    original_log=runner.logger.log; losses=[]
    def audited_log(**kwargs):
        metrics={k:float(v) for k,v in kwargs['loss_dict'].items()}
        if not all(np.isfinite(v) and abs(v)<1e8 for v in metrics.values()): raise FloatingPointError(f'loss explosion: {metrics}')
        for model in (runner.alg.actor,runner.alg.critic):
            if any(not torch.isfinite(p).all() for p in model.parameters()): raise FloatingPointError('nonfinite model parameters')
        record={'iteration':kwargs['it'],'elapsed_seconds':time.perf_counter()-start,'collect_time':kwargs['collect_time'],
            'update_time':kwargs['learn_time'],'losses':metrics,'lr':kwargs['learning_rate'],**resource,
            'mean_action_std':float(kwargs['action_std'].mean()),'mean_episode_reward':float(np.mean(runner.logger.rewbuffer)) if runner.logger.rewbuffer else None,
            'reward_raw_last_step':{k:float(v.mean()) for k,v in env.unwrapped.reward_raw.items()}}
        if hasattr(env.unwrapped,'curriculum_window'):
            w=env.unwrapped.curriculum_window
            record['curriculum']={'mean_level':float(env.unwrapped.scene.terrain.terrain_levels.float().mean()),
                'frozen_cells':int(w.frozen.sum()),'closed_windows':int(w.windows.sum()),**env.unwrapped.curriculum_moves}
        with (run/'train_metrics.jsonl').open('a') as f: f.write(json.dumps(record,allow_nan=False)+'\n')
        original_log(**kwargs)
    runner.logger.log=audited_log
    runner.learn(args.max_iterations,init_at_random_ep_len=False)
    manifest['state']='completed'; manifest['iterations_completed_this_run']=args.max_iterations
except ControlledStop as e:
    manifest['state']='stopped'; manifest['stop_reason']=str(e)
    if runner is not None: runner.save(str(run/'checkpoint_stop.pt'),{'reason':str(e)})
except BaseException as e:
    manifest['state']='failed'; manifest['exception']=repr(e); (run/'failure.txt').write_text(traceback.format_exc())
    raise
finally:
    stop_event.set(); manifest.update(resource); manifest['elapsed_seconds']=time.perf_counter()-start
    manifest['finished_at']=datetime.now(timezone(timedelta(hours=8))).isoformat(); write('run_manifest.json',manifest)
    print('TRAIN_RESULT '+json.dumps(manifest,default=str),flush=True)
    env.close(); app.close(exit_code=1 if manifest['state']=='failed' else 0)
