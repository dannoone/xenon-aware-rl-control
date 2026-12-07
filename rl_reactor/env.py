import numpy as np
from . import config as cfg # importing own config file for constants

# function to generate a demand profile
def make_profile(seed):
    length = cfg.EPISODE_STEPS + cfg.LOOKAHEAD_STEPS + 1
    rng = np.random.default_rng(seed)
    level = 1.0
    hold = int(rng.integers(cfg.HOLD_MIN, cfg.HOLD_MAX + 1))
    pieces = [np.full(hold, level)]