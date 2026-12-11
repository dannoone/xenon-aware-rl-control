# Xenon-Aware RL Control of a Nuclear Reactor

Final project for MECE 689 (Reinforcement Learning), RIT.
Daniel Noone, dan7492@rit.edu

Reinforcement learning for reactor power control with thermal and xenon feedback.
PPO and SAC are compared against a tuned PI controller and a fixed-rod baseline
on load-following power profiles.

## Overview

- **Plant:** 11-state point-kinetics model (neutron power, six delayed-neutron precursors,
  fuel and coolant temperatures, iodine-135, xenon-135). It is written in C++ (explicit Euler,
  dt = 0.005 s) and called from Python through ctypes.
- **Environment:** Gymnasium env, 60 s control step, 720 steps (12 h) per episode.
  The action is a control-rod reactivity change.
- **Controllers:** fixed rods, tuned PI, PPO, SAC (Stable-Baselines3).
- **Evaluation:** 100 held-out power profiles (seeds 10000-10099), 3 training seeds per RL algorithm.

## Repository layout

```
docs/ PARAMETERS.md, BACKGROUND.md - Just some background information behind the reactor model
results/ tune_pid.csv - results of the PID grid search tuning
rl_reactor/   config, simulator bridge, Gymnasium env, controllers, profile generator
scripts/      build.sh, train.py, evaluate.py, plots.py, tune_pid.py, reproduce.sh
sim/          C++ plant model
results_final/  evaluation CSVs and figures used in the paper
```

## Setup

Requires Python 3, a C++ compiler, and the packages in `requirements.txt`.

```bash
pip install -r requirements.txt
bash scripts/build.sh        # compiles the C++ plant
```

## Reproduce the results

```bash
bash scripts/reproduce.sh              # evaluates the saved models and regenerates tables/figures
TRAIN=1 bash scripts/reproduce.sh      # also retrains PPO and SAC from scratch (slow)
```

Training budgets: PPO 1M steps, SAC 200k steps, 3 seeds each.
SAC runs at roughly 96 steps/s, so retraining takes hours.

## Where are the final results and writeup? 
They can be found in the file titled noone_rl_final_project_report.pdf at the root of this repository.