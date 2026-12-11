#!/usr/bin/env bash
# Training all the models takes hours, so will only run training if run : TRAIN=1 bash scripts/reproduce.sh

set -e
cd "$(dirname "$0")/.."
export PYTHONPATH=.

echo "== 1/5 building the C++ physics library"
bash scripts/build.sh # compile C++ physics library

if [ "$TRAIN" = "1" ]; then
    echo "== 2/5 training PPO (1M steps) and SAC (200k steps), 8 envs, seeds 0-2"
    for seed in 0 1 2; do
        python scripts/train.py --algo ppo --steps 1000000 --seed $seed --n-envs 8
        python scripts/train.py --algo sac --steps 200000  --seed $seed --n-envs 8
    done
else 
    echo "== 2/5 skipping training (using existing runs/); set TRAIN=1 to retrain"
fi

echo "== 3/5 PID grid search (Kd = 0 wins, so it becomes a PI controller)"
mkdir -p results
python scripts/tune_pid.py # PID grid search (turns into PI, best kd = 0.0) -> results/pid_tuning.csv

echo "== 4/5 held-out evaluation"
python scripts/evaluate.py # held out evaluation -> results_final/eval_episodes.csv

echo "== 5/5 figures"
python scripts/plots.py # figures -> results_final/figures/

echo "done"