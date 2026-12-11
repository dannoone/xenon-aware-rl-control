import csv
import itertools
from multiprocessing import Pool

import numpy as np

from rl_reactor.env import ReactorEnv
from rl_reactor.controllers import PID

KP = [10, 20, 50, 100, 200]
KI = [0, 2, 4, 8, 16, 32]
KD = [0.0, 1.0, 5.0]
ALPHA = [0.0, 0.5, 1.0]          # 0 = no preview, 1 = track the demand 10 steps ahead
SEEDS = list(range(30))          # first 30 pf the training seeds

def run_episode(env, ctrl, seed):
    """Run one profile. Returns the squared errors and whether a violation happened."""
    obs, _ = env.reset(options={"profile_seed": seed})
    ctrl.reset()
    sq = []

    while True:
        obs, r, term, trunc, info = env.step(ctrl.act(obs))
        sq.append((info["n"] - info["target"]) ** 2)
        if term or trunc:
            return sq, info["violation"] is not None

def score(cfg):
    """Score one (kp, ki, kd, alpha) over all tuning seeds"""
    kp, ki, kd, alpha = cfg
    env = ReactorEnv()
    all_sq, violations = [], 0

    for seed in SEEDS:
        sq, violated = run_episode(env, PID(kp, ki, kd, alpha), seed)
        all_sq += sq
        violations += violated

    return dict(kp=kp, ki=ki, kd=kd, alpha=alpha,
                rmse = float(np.sqrt(np.nanmean(all_sq))), violations = violations)

def main():
    configs = list(itertools.product(KP, KI, KD, ALPHA))

    print(f"{len(configs)} configs x {len(SEEDS)} seeds")
    with Pool() as pool:
        rows = pool.map(score, configs, chunksize=1)

    with open("results/pid_tuning.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)

    safe = sorted((r for r in rows if r["violations"] == 0), key=lambda r: r["rmse"])
    print("top 10 (zero violations, lowest RMSE):")
    for r in safe[:10]:
        print(r)

if __name__ == "__main__":
    main()