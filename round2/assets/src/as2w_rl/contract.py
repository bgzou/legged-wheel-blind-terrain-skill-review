import math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
LEGS = ['FL','FR','RL','RR']
JOINTS = [f'{leg}_{j}' for leg in LEGS for j in ('hip','thigh','calf')] + [f'{leg}_foot' for leg in LEGS]
NOMINAL = [-.177,.68,-1.44,.173,.68,-1.44,-.171,.76,-1.44,.188,.76,-1.44,0.,0.,0.,0.]
SCALES = [.125,.25,.20]*4
ALPHAS = [1-math.exp(-2*math.pi*f*.02) for f in (5,15)]
WHEEL_RADIUS = .086
WHEEL_SCALE = 7.56
