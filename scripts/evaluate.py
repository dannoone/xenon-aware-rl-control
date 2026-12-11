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

def run_episode(env, ctrl, profile_seed):
    obs, _ = env.reset(options={"profile_seed":profile_seed})
    ctrl.reset()
    ret, sum_sq, move_sum, steps = 0.0, 0.0, 0.0, 0
    prev_insertion = cfg.INSERTION_0

    while True:
        obs, r, term, trunc, info = env.step(ctrl.act(obs))
        ret += r
        err = info["n"] - info["target"]

        if np.isfinite(err):
            sum_sq += err ** 2

        move_sum += abs(info["insertion"] - prev_insertion) / cfg.INSERTION_RATE
        prev_insertion = info["insertion"]
        steps += 1

        if term or trunc:
            return dict(ret = ret, sum_sq=sum_sq, steps=steps,
                        move_sum=move_sum, violation=info["violation"])


def build_controllers(run_names):
    ctrls = {"fixed": FixedRods(), "PI": PID(*PID_GAINS)}
    for name in run_names:
        ctrls[name] = ModelController(f"runs/{name}/model.zip")
    return ctrls


def summarize(rows):
    print(f"{'controller':<12}{'pooled RMSE':>13}{'mean return':>13}{'mean move':>11}{'violations':>12}")
    for name in dict.fromkeys(r["controller"] for r in rows):
        mine = [r for r in rows if r["controller"] == name]
        steps = sum(r["steps"] for r  in mine)
        rmse = np.sqrt(sum(r["sum_sq"] for r  in mine) / steps)
        ret = np.mean([r["ret"] for r in mine])
        move = sum(r["move_sum"] for r in mine) / steps
        viol = sum(r["violation"] is not None for r in mine)
        print(f"{name:<12}{rmse:13.5f}{ret:13.2f}{move:11.4f}{viol:12d}")

def main():
    env = ReactorEnv()
    rows = []
    for name, ctrl in build_controllers(RUN_NAMES).items():
        for seed in EVAL_SEEDS:
            rows.append(dict(controller=name, profile_seed=seed, **run_episode(env, ctrl, seed)))
        print("done", name)

    OUT_DIR.mkdir(exist_ok=True)
    with open(OUT_DIR / "eval_episodes.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    summarize(rows)

if __name__ == "__main__":
    main()