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

def fig_trace(env, models, seed):
    """PPO on left, SAC on right ; same held out profile; PI drawn in both"""
    pi = trace(env, PID(*PID_GAINS), seed)
    fig, ax = plt.subplots(3, 2, figsize=(13, 7.5), sharex=True, sharey="row", constrained_layout = True)
    for col, (algo, title, _) in enumerate(ALGOS):
        runs = [("PI", COLOR["PI"], "-", 3.0, pi)]
        runs += [(f"seed {s}", COLOR[algo], STYLE[s], 1.5, trace(env, models[f"{algo}_seed{s}"], seed)) for s in range(3)]
        ax[0, col].plot(pi[1], "k", lw=1, label="demand")
        for name, color, ls, lw, (n, target, ins) in runs:
            ax[0, col].plot(n, color=color, ls=ls, lw=lw, label=name)
            ax[1, col].plot(n - target, color=color, ls=ls, lw=lw)
            ax[2, col].plot(100 * ins, color=color, ls=ls, lw=lw)
        ax[0, col].set_title(title)
        ax[1, col].set_yscale("symlog", linthresh=0.01)     # linear near 0, log far out
        ax[2, col].set_xlabel("minutes")
    ax[0, 0].set_ylabel("relative power"); ax[1, 0].set_ylabel("power - demand"); ax[2, 0].set_ylabel("rod insertion (%)")
    ax[0, 0].legend(ncol=5, fontsize=9, loc="lower left")
    fig.suptitle(f"held-out demand profile, seed {seed}")
    fig.savefig(FIG_DIR / f"fig2_trace_seed{seed}.png", dpi=180)


def fig_learning(pi_return):
    """Training return vs steps, one line per seed"""
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), sharey=True)
    for ax, (algo, title, budget) in zip(axes, ALGOS):
        for s in range(3):
            eps = pd.concat(pd.read_csv(f, skiprows=1) for f in glob.glob(f"runs/{algo}_seed{s}/*.monitor.csv"))
            eps = eps.sort_values("t")
            ax.plot(eps.l.cumsum(), eps.r.rolling(20).mean(), color=COLOR[algo], ls=STYLE[s], label=f"seed {s}")
        ax.axhline(pi_return, color="k", ls="--", lw=1, label="PI (held-out mean)")
        ax.set(xlim=(0, budget), ylim=(0, 760), title=title, xlabel="Training steps (all envs)")
        ax.grid(alpha=0.3)
        ax.legend(loc="lower right")
    axes[0].set_ylabel("Training episode return (20-episode rolling mean)")
    fig.savefig(FIG_DIR / "fig3_learning_curves.png", dpi=200, bbox_inches="tight")


def fig_tuning():
    """Kp x Ki heatmap (Kd = 0, no preview) and best RMSE for each preview weight alpha"""
    df = pd.read_csv(TUNING_CSV)
    ok = df[df.violations == 0]
    grid = ok[(ok.kd == 0) & (ok.alpha == 0)].pivot_table(index="kp", columns="ki", values="rmse")
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 4.8), gridspec_kw={"width_ratios": [1.5, 1]}, constrained_layout=True)
    im = a.imshow(grid.values, origin="lower", cmap="viridis_r", aspect="auto")
    a.set_xticks(range(len(grid.columns)), grid.columns)
    a.set_yticks(range(len(grid.index)), grid.index)
    for (i, j), v in np.ndenumerate(grid.values):
        a.text(j, i, f"{v:.4f}", ha="center", va="center", fontsize=8, color="white")
    a.set(xlabel="Ki", ylabel="Kp", title="Pooled RMSE on tuning seeds (Kd = 0, alpha = 0)")
    fig.colorbar(im, ax=a, label="RMSE")
    best = ok.groupby("alpha").rmse.min()
    b.plot(best.index, best.values, "o-", color=COLOR["PI"])
    b.set(xlabel="alpha (0 = no preview, 1 = full preview)", ylabel="best RMSE over all Kp, Ki, Kd", title="Effect of the demand preview")
    b.grid(alpha=0.3)
    fig.savefig(FIG_DIR / "fig4_pi_tuning.png", dpi=200, bbox_inches="tight")
    print("\nbest RMSE by Kd:\n", ok.groupby("kd").rmse.min().to_string())
    print("\nbest RMSE by alpha:\n", best.to_string())


def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv("results_final/eval_episodes.csv")
    df["rmse"] = np.sqrt(df.sum_sq / df.steps) 
    fig_boxplot(df)

    pi = df[df.controller == "PI"]
    hardest = int(pi.loc[pi.rmse.idxmax(), "profile_seed"])
    print(f"\nPI's hardest held-out profile: seed {hardest}")
    env = ReactorEnv()
    models = {f"{a}_seed{s}": ModelController(f"runs/{a}_seed{s}/model.zip") for a, _, _ in ALGOS for s in range(3)}
    for seed in (10000, hardest):
        fig_trace(env, models, seed)

    fig_learning(pi.ret.mean())
    if TUNING_CSV.exists():
        fig_tuning()
    print("\nfigures written to", FIG_DIR)


if __name__ == "__main__":
    main()