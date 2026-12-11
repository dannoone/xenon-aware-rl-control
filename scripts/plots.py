import glob
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from rl_reactor.env import ReactorEnv
from rl_reactor.controllers import PID, PID_GAINS, ModelController

FIG_DIR = Path("results_final/figures")
TUNING_CSV = Path("results/pid_tuning_30seeds.csv")
COLOR = {"fixed": "gray", "PI": "tab:orange", "ppo": "tab:blue", "sac": "tab:red"}
STYLE = ["-", "--", ":"] # line styles, one per training seed
ALGOS = [("ppo", "PPO, 1M steps", 1_000_000), ("sac", "SAC, 200k steps", 200_000)]