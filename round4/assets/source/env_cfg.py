import math
from isaaclab.utils import configclass
from isaaclab.envs import ManagerBasedRLEnvCfg
from isaaclab.scene import InteractiveSceneCfg
from isaaclab.assets import AssetBaseCfg
from isaaclab.managers import ObservationGroupCfg as OG,ObservationTermCfg as OT,RewardTermCfg as RT,TerminationTermCfg as TT,EventTermCfg as ET,SceneEntityCfg
from isaaclab.sensors import RayCasterCfg,ContactSensorCfg,patterns
from isaaclab.terrains import TerrainImporterCfg,TerrainGeneratorCfg
import isaaclab.terrains as terrain
import isaaclab.sim as sim
from isaaclab.envs import mdp
from as2w_rl.assets.as2w import AS2W_CFG
from .mdp.actions import LegPositionActionCfg,WheelVelocityActionCfg
from .mdp import observations as obs,rewards as rew,terminations as done
from .mdp.curriculum import StraightStairsCfg,StraightSlopeCfg,PositiveBoxesCfg,graded_rough,AS2WTerrainGenerator,terrain_levels
from isaaclab.managers import CurriculumTermCfg as CT

BODY='{ENV_REGEX_NS}/Robot/Geometry/base_link'
@configclass
class SceneCfg(InteractiveSceneCfg):
    terrain=TerrainImporterCfg(prim_path='/World/ground',terrain_type='plane',collision_group=-1,
        physics_material=sim.RigidBodyMaterialCfg(static_friction=.6,dynamic_friction=.4,restitution=0.))
    robot=AS2W_CFG
    height_scanner=RayCasterCfg(prim_path=BODY,offset=RayCasterCfg.OffsetCfg(pos=(0,0,20)),
        ray_alignment='yaw',pattern_cfg=patterns.GridPatternCfg(resolution=.1,size=(1.6,1.)),mesh_prim_paths=['/World/ground'],update_period=.02)
    base_contacts=ContactSensorCfg(prim_path=BODY,update_period=.005)
    hip_contacts=ContactSensorCfg(prim_path=BODY+'/.*_hip',update_period=.005)
    thigh_contacts=ContactSensorCfg(prim_path=BODY+'/.*_hip/.*_thigh',update_period=.005)
    calf_contacts=ContactSensorCfg(prim_path=BODY+'/.*_hip/.*_thigh/.*_calf',update_period=.005)
    wheel_contacts=ContactSensorCfg(prim_path=BODY+'/.*_hip/.*_thigh/.*_calf/.*_foot',update_period=.005,track_air_time=True)
    light=AssetBaseCfg(prim_path='/World/Light',spawn=sim.DomeLightCfg(intensity=1500.))

@configclass
class ActionsCfg:
    legs=LegPositionActionCfg()
    wheels=WheelVelocityActionCfg()

@configclass
class PolicyObs(OG):
    command=OT(func=obs.proprio,params={'kind':'command'},history_length=6)
    ang=OT(func=obs.proprio,params={'kind':'ang','noise':True},history_length=6)
    gravity=OT(func=obs.proprio,params={'kind':'gravity','noise':True},history_length=6)
    pos=OT(func=obs.proprio,params={'kind':'pos','noise':True},history_length=6)
    vel=OT(func=obs.proprio,params={'kind':'vel','noise':True},history_length=6)
    action=OT(func=obs.proprio,params={'kind':'action'})

@configclass
class CriticObs(PolicyObs):
    ang=OT(func=obs.proprio,params={'kind':'ang'},history_length=6)
    gravity=OT(func=obs.proprio,params={'kind':'gravity'},history_length=6)
    pos=OT(func=obs.proprio,params={'kind':'pos'},history_length=6)
    vel=OT(func=obs.proprio,params={'kind':'vel'},history_length=6)
    base_lin_vel=OT(func=obs.base_lin)
    height_scan=OT(func=obs.height)

@configclass
class ObservationsCfg:
    policy=PolicyObs(concatenate_terms=True,enable_corruption=False)
    critic=CriticObs(concatenate_terms=True,enable_corruption=False)

@configclass
class CommandsCfg:
    base_velocity=mdp.UniformVelocityCommandCfg(asset_name='robot',resampling_time_range=(10.,10.),rel_standing_envs=.1,
        heading_command=False,debug_vis=False,
        ranges=mdp.UniformVelocityCommandCfg.Ranges(lin_vel_x=(-.3,.3),lin_vel_y=(-.1,.1),ang_vel_z=(-.4,.4)))

RewardsCfg=configclass(type('RewardsCfg',(),{name:RT(func=rew.reward,weight=weight,params={'name':name}) for name,weight in rew.WEIGHTS.items()}))

@configclass
class TerminationsCfg:
    time_out=TT(func=mdp.time_out,time_out=True)
    trunk_contact=TT(func=mdp.illegal_contact,params={'sensor_cfg':SceneEntityCfg('base_contacts'),'threshold':1.})
    hip_contact=TT(func=mdp.illegal_contact,params={'sensor_cfg':SceneEntityCfg('hip_contacts'),'threshold':1.})
    bad_orientation=TT(func=mdp.bad_orientation,params={'limit_angle':math.radians(80)})
    low_clearance=TT(func=done.low_clearance)
    invalid_surface=TT(func=done.invalid_surface)
    nonfinite=TT(func=done.nonfinite)

@configclass
class EventsCfg:
    reset_scene=ET(func=mdp.reset_scene_to_default,mode='reset')

@configclass
class CurriculumCfg:
    levels=CT(func=terrain_levels)

@configclass
class FlatEnvCfg(ManagerBasedRLEnvCfg):
    scene=SceneCfg(num_envs=2048,env_spacing=2.5,replicate_physics=True)
    actions=ActionsCfg()
    observations=ObservationsCfg()
    commands=CommandsCfg()
    rewards=RewardsCfg()
    terminations=TerminationsCfg()
    events=EventsCfg()
    def __post_init__(self):
        self.decimation=4; self.episode_length_s=20.
        self.sim.dt=.005; self.sim.render_interval=4
        self.sim.physics_material=self.scene.terrain.physics_material
        self.sim.log_dir=str(__import__('as2w_rl.contract',fromlist=['ROOT']).ROOT/'outputs/logs')

def terrain_config(stage):
    subs={
        'flat':terrain.MeshPlaneTerrainCfg(proportion=.25),
        'random_rough':terrain.HfRandomUniformTerrainCfg(function=graded_rough,proportion=.2,noise_range=(-.05,.05),noise_step=.005,downsampled_scale=.2,border_width=.25),
        'boxes':PositiveBoxesCfg(proportion=.15),
        'slope_up':StraightSlopeCfg(proportion=.1),
        'slope_down':StraightSlopeCfg(proportion=.1,down=True),
        'stairs_up':StraightStairsCfg(proportion=.1),
        'stairs_down':StraightStairsCfg(proportion=.1,down=True)}
    if stage=='rough':
        subs={k:v for k,v in subs.items() if not k.startswith('stairs')}
        for k,p in zip(subs,[.25,.25,.2,.15,.15]): subs[k].proportion=p
    return TerrainGeneratorCfg(class_type=AS2WTerrainGenerator,size=(8.,8.),num_rows=10,num_cols=20,horizontal_scale=.1,vertical_scale=.005,curriculum=True,sub_terrains=subs)

@configclass
class RoughEnvCfg(FlatEnvCfg):
    curriculum=CurriculumCfg()
    def __post_init__(self):
        super().__post_init__(); self.scene.terrain.terrain_type='generator'
        self.scene.terrain.terrain_generator=terrain_config('rough'); self.scene.terrain.max_init_terrain_level=1
@configclass
class MultiTerrainEnvCfg(RoughEnvCfg):
    def __post_init__(self):
        super().__post_init__(); self.scene.terrain.terrain_generator=terrain_config('multi')
@configclass
class StairsEnvCfg(MultiTerrainEnvCfg): pass
