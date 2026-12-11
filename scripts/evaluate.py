import csv
from pathlib import Path

import numpy as np

from rl_reactor import config as cfg
from rl_reactor.env import ReactorEnv
from rl_reactor.controllers import FixedRods, PID, PID_GAINS, ModelController

OUT_DIR = Path("results_final")
EVAL_SEEDS = range(cfg.EVAL_SEED_START, cfg.EVAL_SEED_START + cfg.N_EVAL_PROFILES)
RUN_NAMES = [f"{algo}_seed{s}" for algo in ("ppo", "sac") for s in (0, 1, 2)]
FIELDS = ["controller", "profile_seed", "ret", "sum_sq", "steps", "move_sum", "violation"]

