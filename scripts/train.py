import argparse                                   
import json                                       
import time                                       
from pathlib import Path

from stable_baselines3 import PPO, SAC            
from stable_baselines3.common.monitor import Monitor            
from stable_baselines3.common.vec_env import DummyVecEnv, SubprocVecEnv   
from stable_baselines3.common.env_util import make_vec_env

from rl_reactor.env import ReactorEnv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--algo", choices=["ppo", "sac"], default="ppo")
    ap.add_argument("--steps", type=int, default=1_000_000, help="total control steps (1 step = 60 s of reactor time)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--gamma", type=float, default=0.995, help="discount; 0.995 looks ~200 steps (3.3 h) ahead, xenon is slow")
    ap.add_argument("--lr", type=float, default=3e-4)
    ap.add_argument("--n-envs", type=int, default=1, help="number of reactor environments stepped in parallel (separate processes)")
    ap.add_argument("--out", default="runs")
    args = ap.parse_args()

    run_dir = Path(args.out) / f"{args.algo}_seed{args.seed}" 
    run_dir.mkdir(parents=True, exist_ok=True)

    if args.n_envs == 1:
        env = DummyVecEnv([lambda: Monitor(ReactorEnv(), str(run_dir / "episodes"))])   # one env + episode logger > episodes.monitor.csv
    else:
        # N independent reactors, each in own process; gets own seed, so see different demand curves
        env = make_vec_env(ReactorEnv, n_envs=args.n_envs, seed=args.seed,
                           vec_env_cls=SubprocVecEnv, monitor_dir=str(run_dir))

    if args.algo == "ppo":
        model = PPO("MlpPolicy", env, n_steps=2048 // args.n_envs, learning_rate=args.lr, gamma=args.gamma, seed=args.seed, verbose=1)
    else:
        model = SAC("MlpPolicy", env, gradient_steps=args.n_envs, learning_rate=args.lr, gamma=args.gamma, seed=args.seed, verbose=1)

    settings = dict(vars(args)) # cmd line settings                             
    settings["note"] = "all other hyperparameters are Stable-Baselines3 defaults"
    (run_dir / "settings.json").write_text(json.dumps(settings, indent=2))

    t0 = time.time()
    model.learn(total_timesteps=args.steps) # training loop
    print(f"trained {args.steps} steps in {time.time() - t0:.0f} s ({args.steps / (time.time() - t0):.0f} steps/s)")

    model.save(str(run_dir / "model")) # writing model.zip
    print("saved", run_dir / "model.zip")


if __name__ == "__main__":
    main()
