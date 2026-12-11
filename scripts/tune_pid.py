import argparse
import csv
import itertools
import os
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from rl_reactor.env import ReactorEnv
from rl_reactor.controllers import PID

KP = [10, 20, 50, 100, 200, 400]
KI = [0, 1, 2, 4, 8, 16, 32]
KD = [0.0, 0.5, 1.0, 2.0, 5.0]
ALPHA = [0.0, 0.25, 0.5, 0.75, 1.0] # 0 = no prev, 1 = track demand 10 steps ahead

TUNE_SEEDS = list(range(50))

def run_episode(env, ctrl, seed):
    """One episode on one profile. Returns return, per-step sq error, and violation (or lack thereof)"""
    obs, _ = env.reset(options={"profile_seed": seed})
    ctrl.reset()
    sq, ret, viol = [], 0.0, None

    while True:
        obs, r, term, trunc, info = env.step(ctrl.act(obs))
        ret += r
        sq.append((info["n"] - info["target"]) ** 2)
        if term or trunc:
            viol = info["violation"]
            break
    return ret, sq, viol