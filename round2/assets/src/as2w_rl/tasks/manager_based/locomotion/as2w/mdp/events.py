import torch
from isaaclab.envs import mdp
from isaaclab.managers import EventTermCfg,SceneEntityCfg

def randomize_motor_strength(env,env_ids,spread=.05):
    if env_ids is None or isinstance(env_ids,slice): env_ids=torch.arange(env.num_envs,device=env.device)[env_ids if env_ids is not None else slice(None)]
    r=env.scene['robot']
    if not hasattr(env,'motor_limit_reference'): env.motor_limit_reference=r.data.joint_effort_limits.torch.clone()
    factor=1.+(torch.rand((len(env_ids),16),device=env.device)*2-1)*spread
    # URDF effort remains the hard ceiling. Strength randomization only derates motors.
    factor=factor.clamp_max(1.)
    r.write_joint_effort_limit_to_sim_index(limits=env.motor_limit_reference[env_ids]*factor,env_ids=env_ids)

def randomize_delay(env,env_ids,max_steps=3):
    # Target FIFO advances at 200 Hz; filtering remains at 50 Hz.
    ids=torch.arange(env.num_envs,device=env.device)[env_ids if env_ids is not None else slice(None)] if env_ids is None or isinstance(env_ids,slice) else env_ids
    for name in ('legs','wheels'):
        term=env.action_manager.get_term(name)
        term.delay_steps[ids]=torch.randint(max_steps+1,(len(ids),),device=env.device)
        term.delay_queue[:,ids]=term.target[ids]

def configure_dr(cfg,stage='M1'):
    """Opt-in. M0 leaves every DR event disabled for asset diagnosis."""
    small=stage=='M1'
    events=cfg.events
    events.mass=EventTermCfg(func=mdp.randomize_rigid_body_mass,mode='startup',params={
        'asset_cfg':SceneEntityCfg('robot',body_names='.*'),'mass_distribution_params':(.97,1.03) if small else (.9,1.1),
        'operation':'scale','recompute_inertia':False})
    events.inertia=EventTermCfg(func=mdp.randomize_rigid_body_inertia,mode='startup',params={
        'asset_cfg':SceneEntityCfg('robot',body_names='.*'),'inertia_distribution_params':(.95,1.05) if small else (.9,1.1),'operation':'scale','diagonal_only':True})
    events.material=EventTermCfg(func=mdp.randomize_rigid_body_material,mode='startup',params={
        'asset_cfg':SceneEntityCfg('robot',body_names=['FL_foot','FR_foot','RL_foot','RR_foot']),
        'static_friction_range':(.6,.6) if small else (.35,.7),'dynamic_friction_range':(.4,.4) if small else (.25,.55),
        'restitution_range':(0.,0.) if small else (0.,.05),'num_buckets':64,'make_consistent':True})
    events.gains=EventTermCfg(func=mdp.randomize_actuator_gains,mode='reset',params={
        'asset_cfg':SceneEntityCfg('robot',joint_names='.*'),'stiffness_distribution_params':(.95,1.05) if small else (.9,1.1),
        'damping_distribution_params':(.95,1.05) if small else (.9,1.1),'operation':'scale'})
    events.delay=EventTermCfg(func=randomize_delay,mode='reset',params={'max_steps':1 if small else 3})
    events.strength=EventTermCfg(func=randomize_motor_strength,mode='reset',params={'spread':.05 if small else .1})
    if not small:
        events.com=EventTermCfg(func=mdp.randomize_rigid_body_com,mode='startup',params={
            'asset_cfg':SceneEntityCfg('robot',body_names='base_link'),'com_range':{'x':(-.02,.02),'y':(-.02,.02),'z':(-.01,.01)}})
        events.joint_parameters=EventTermCfg(func=mdp.randomize_joint_parameters,mode='startup',params={
            'asset_cfg':SceneEntityCfg('robot',joint_names='.*'),'friction_distribution_params':(.8,1.2),
            'armature_distribution_params':(.8,1.2),'operation':'scale'})
        events.push=EventTermCfg(func=mdp.push_by_setting_velocity,mode='interval',interval_range_s=(6.,10.),params={
            'velocity_range':{'x':(-.4,.4),'y':(-.4,.4)}})
    events.root=EventTermCfg(func=mdp.reset_root_state_uniform,mode='reset',params={
        'pose_range':{'roll':(-.02,.02) if small else (-.05,.05),'pitch':(-.02,.02) if small else (-.05,.05),'yaw':(-.05,.05) if small else (-.15,.15)},
        'velocity_range':{'x':(-.05,.05) if small else (-.2,.2),'y':(-.05,.05) if small else (-.2,.2),'yaw':(-.05,.05) if small else (-.2,.2)}})
    events.joints=EventTermCfg(func=mdp.reset_joints_by_offset,mode='reset',params={
        'position_range':(-.005,.005) if small else (-.01,.01),'velocity_range':(0.,0.)})
    return cfg
