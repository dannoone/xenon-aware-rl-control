import json
from pathlib import Path
import numpy as np
from .env import OBS_N, OBS_TARGET, OBS_AHEAD

# kp, ki, kd, alpha. Chosen by scripts/tune_pid.py on training seeds 0-29 (results/pid_tuning_30seeds.csv).
# kd = 0 and alpha = 0 won, effectively a PI controller with no preview.
PID_GAINS = (50, 8, 0.0, 0.0) # actually PI

class FixedRods:
    """Rods never moved, Power simply follows reactor's own feedback"""
    def reset(self):
        pass

    def act(self, obs):
        return np.array([0.0], dtype=np.float32)

class PID: # essentially a PI controller bc kd tuned to 0.0
    def __init__(self, kp, ki, kd, alpha=0.0, i_limit=5.0):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.alpha = alpha
        self.i_limit = i_limit
        self.reset()

    def reset(self):
        self.integral = 0.0 # running sum of errors
        self.prev_err = None

    def act(self, obs):
        # will act per control step CONTROL_DT, not per second
        ref = obs[OBS_TARGET] + self.alpha * (obs[OBS_AHEAD] - obs[OBS_TARGET]) # blending current demand w/ 10 step preview
        # evens out the prior disparities where only agents saw preview
        err = float(obs[OBS_N] - ref)
        self.integral = float(np.clip(self.integral + err, -self.i_limit, self.i_limit)) # clipping to prevent windup
        d_err = 0.0 if self.prev_err is None else err - self.prev_err
        self.prev_err = err
        u = self.kp * err + self.ki * self.integral + self.kd * d_err 
        # P term (reponse propto error now) * I term (rumming some of errors) + D term (change in error since last step)
        return np.array([np.clip(u, -1.0, 1.0)], dtype = np.float32) # result clipped to action range [-1,1]

class ModelController:
    """Wraps trained SB3 model to have same reset/act setup as baselines"""
    def __init__(self, path):
        from stable_baselines3 import PPO, SAC # importing algs here
        run_dir = Path(path).parent
        algo_name = json.loads((run_dir / "settings.json").read_text())["algo"] # read alg from a run's settings.json, written by train.py
        algo = SAC if algo_name == "sac" else PPO
        self.model = algo.load(path)

    def reset(self):
        pass

    def act(self, obs):
        action, _ = self.model.predict(obs, deterministic=True) # no exploration at test time
        return action