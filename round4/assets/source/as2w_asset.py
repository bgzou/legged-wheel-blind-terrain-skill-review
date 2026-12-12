from isaaclab.assets import ArticulationCfg
from isaaclab.actuators import ImplicitActuatorCfg
import isaaclab.sim as sim
from as2w_rl.contract import ROOT,JOINTS,NOMINAL

AS2W_CFG=ArticulationCfg(
    prim_path='{ENV_REGEX_NS}/Robot',
    spawn=sim.UsdFileCfg(usd_path=str(ROOT/'assets/as2w/as2w.usd'),activate_contact_sensors=True,
        rigid_props=sim.RigidBodyPropertiesCfg(disable_gravity=False,max_depenetration_velocity=1.),
        articulation_props=sim.ArticulationRootPropertiesCfg(enabled_self_collisions=False,solver_position_iteration_count=8,solver_velocity_iteration_count=4)),
    init_state=ArticulationCfg.InitialStateCfg(pos=(0,0,.435),joint_pos=dict(zip(JOINTS,NOMINAL))),
    joint_ordering=JOINTS,soft_joint_pos_limit_factor=.8,
    actuators={
        'hips_thighs':ImplicitActuatorCfg(joint_names_expr=['.*_hip','.*_thigh'],joint_effort_limit=60.,joint_velocity_limit=25.,stiffness=55.,damping=2.,armature=.01,friction=.5),
        'calves':ImplicitActuatorCfg(joint_names_expr=['.*_calf'],joint_effort_limit=90.,joint_velocity_limit=16.67,stiffness=55.,damping=2.,armature=.01,friction=.5),
        'wheels':ImplicitActuatorCfg(joint_names_expr=['.*_foot'],joint_effort_limit=15.,joint_velocity_limit=98.47,stiffness=0.,damping=1.0,armature=.002,friction=.15)})
