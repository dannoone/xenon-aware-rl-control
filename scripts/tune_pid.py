import numpy as np
from rl_reactor.env import ReactorEnv
from rl_reactor.controllers import PID

TUNE_SEEDS = list(range(100))

def run_episode(ctrl, seed):
    env = ReactorEnv()
    obs, _ = env.reset(options = {"profile_seed": seed})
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