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