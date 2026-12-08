import numpy as np
from . import config as cfg # importing own config file for constants

import gymnasium as gym
from gymnasium import spaces
from . import sim


# function to generate a demand profile
def make_profile(seed):
    length = cfg.EPISODE_STEPS + cfg.LOOKAHEAD_STEPS + 1 # getting length of profile, 720 real steps : 10 look ahead : 1 since env reads target after step counter inc 
    rng = np.random.default_rng(seed) # RNG
    level = 1.0 
    hold = int(rng.integers(cfg.HOLD_MIN, cfg.HOLD_MAX + 1))

    pieces = [np.full(hold, level)] # segments to "glue" together at end to make full profile

    while sum(len(p) for p in pieces) < length:
        new_level = rng.uniform(cfg.LEVEL_MIN, cfg.LEVEL_MAX)
        ramp = int(rng.integers(cfg.RAMP_MIN, cfg.RAMP_MAX + 1))
        pieces.append(np.linspace(level, new_level, ramp + 1)[1:])
        level = new_level
        hold = int(rng.integers(cfg.HOLD_MIN, cfg.HOLD_MAX + 1))
        pieces.append(np.full(hold, level))

    return np.concatenate(pieces)[:length]

# index pos for additonal observations
OBS_N = 0           # relative pwr n
OBS_TARGET = 11     # demand right now
OBS_ERR = 12        # n - target
OBS_INSERTION = 13  # rod insertion (0 = out, 1 = in)
OBS_AHEAD = 14      # demand LOOKAHEAD_STEPS from now 
OBS_DIM = 15        # 11 physics values + 4 additional

# ReactorEnv class
class ReactorEnv(gym.Env): # inherit from Gym bass class
    def __init__(self):
        super().__init__()
        self.y0 = sim.steady_state() # equilibrium state
        self.action_space = spaces.Box(low = -1.0, high = 1.0, shape = (1,), dtype = np.float32) # value -1 to 1, fraction of max rod move, rod move per step
        self.observation_space = spaces.Box(low = -np.inf, high = np.inf, shape = (OBS_DIM,), dtype = np.float32) # 15 unbounded numbers controller sees
        self.state = self.y0.copy() # 
        self.insertion = cfg.INSERTION_0
        self.rho_rod = 0.0
        self.k = 0
        self.targets = make_profile(0)

    # what agent sees
    def _obs(self):
        s = np.nan_to_num(self.state, nan=0.0, posinf=1e6, neginf=-1e6) # NaN/+-inf would corrupt NN weights, if physics produces any swap for finite values
        # NaN or inf violation caught elsewhere
        scaled = s.copy()
        scaled[sim.TF] = (s[sim.TF] - self.y0[sim.TF]) / cfg.TEMP_SCALE # scaling fuel temp to match other vars
        scaled[sim.TL] = (s[sim.TL] - self.y0[sim.TL]) / cfg.TEMP_SCALE # same for coolant outlet temp
        target = self.targets[self.k] # demand now, using step counter k
        ahead = self.targets[min(self.k + cfg.LOOKAHEAD_STEPS, len(self.targets) - 1)] # 10 steps in future, with check to not read past end
        extras = [target, s[sim.N] - target, self.insertion, ahead] # list of the additional obs to rxr state vec
        return np.concatenate([scaled, extras]).astype(np.float32) # full list of all obs for controller 

    # reset to start episode
    def reset(self, seed = None, options = None):
        super().reset(seed = seed)
        if options is not None and "profile_seed" in options:
            profile_seed = int(options["profile_seed"])
        else:
            profile_seed = int(self.np_random.integers(0, cfg.N_TRAIN_PROFILES))

        self.targets = make_profile(profile_seed)
        self.state = self.y0.copy()
        self.insertion = cfg.INSERTION_0
        self.rho_rod = cfg.RHO_MAX - self.insertion * cfg.ROD_WORTH
        self.k = 0
        return self._obs(), {"profile_seed": profile_seed}

    # take one 60s control step
    def step(self, action):
        # action -> rod pos.
        a = float(np.clip(np.asarray(action, dtype = np.float64).ravel()[0], -1.0, 1.0))
        old_insertion = self.insertion
        self.insertion = float(np.clip(old_insertion + a * cfg.INSERTION_RATE, 0.0, 1.0))
        moved = self.insertion - old_insertion

        # rod pos. -> rod reactivity
        self.rho_rod = cfg.RHO_MAX - self.insertion * cfg.ROD_WORTH

        # physics advanced for one control step
        self.state = sim.advance(self.state, self.rho_rod, cfg.CONTROL_DT, cfg.DT_SIM)
        self.k += 1

        # check for safety viol
        n = self.state[sim.N]
        target = self.targets[self.k]
        violation = None

        if not np.all(np.isfinite(self.state)):
            violation = "nan"
        elif n < cfg.N_SHUTDOWN:
            violation = "shutdown"
        elif n > cfg.N_MAX:
            violation = "overpower"


        # reward and term
        if violation is not None:
            reward = -cfg.C_VIOLATION
            terminated = True
        else:
            reward = cfg.ALIVE_BONUS - abs(n - target) - cfg.W_MOVE * abs(moved) / cfg.INSERTION_RATE
            terminated = False

        # time limit
        truncated = (not terminated) and (self.k >= cfg.EPISODE_STEPS)

        info = {
            "n": float(n) if np.isfinite(n) else float("nan"),
            "target": float(target),
            "insertion": self.insertion,
            "rho_dollars": self.rho_rod / cfg.BETA,
            "violation": violation 
        }

        return self._obs(), float(reward), terminated, truncated, info