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

def fig_boxplot(df):
    """Spread of per-episode RMSE over 100 held out profiles, one box per controller"""
    names = ["fixed", "PI"] + [f"{a}_seed{s}" for a, _, _ in ALGOS for s in range(3)]
    fig, ax = plt.subplots(figsize = (10, 5))
    bp = ax.boxplot([df[df.controller == n].rmse for n in names], patch_artist= True)

    for box, n in zip(bp["boxes"], names):
        box.set_facecolor(COLOR[n[:3]] if n[:3] in COLOR else COLOR[n])

    plt.setp(bp["medians"], color="black", lw=2)
    ax.set_xticklabels([n.replace("_seed", "\nseed ") for n in names])
    ax.set_yscale("log")
    ax.set_ylabel("Per-episode tracking RMSE (log scale)")
    ax.grid(axis="y", alpha = 0.3)
    fig.savefig(FIG_DIR / "fig1_rmse_boxplot.png", dpi=200, bbox_inches="tight")
    summary = df.groupby("controller").rmse.describe()[["mean", "std", "50%", "max"]]
    print(summary.to_string(float_format=lambda x: f"{x:.5f}"))
    summary.to_csv(FIG_DIR / "rmse_summary.csv")

def trace(env, ctrl, seed):
    """One episode - power, demand, rod insertion at every step"""
    obs, _ = env.reset(options={"profile_seed":seed})
    ctrl.reset()
    out = []

    while True:
        obs, r, term, trunc, info = env.step(ctrl.act(obs))
        out.append((info["n"], info["target"], info["insertion"]))

        if term or trunc:
            return np.array(out).T