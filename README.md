# AquaZero – Reinforcement Learning for Smart Paddy Irrigation

A complete, downloadable semester project: a paddy-field simulator, tabular and **deep RL (DQN, Double DQN)** agents, baseline controllers, a separate weather dataset,
a step-by-step Jupyter notebook, a **playable game** (browser and terminal) and a hierarchical reservoir extension.

> **Everything is SIMULATED.** The weather file is synthetic and the water/yield model is an uncalibrated prototype, not a validated rice-growth model.
> Results say nothing about real yield until field trials. Hardware (ESP32) is future work.

## Is advanced RL used?
Yes, in these parts:
- **DQN and Double DQN**, implemented from scratch in NumPy (no PyTorch needed): neural network, experience replay, target network, Huber loss, Adam, ε-greedy.
- **Hierarchical control** (extension): a reservoir-release agent sits above rule-based canal and field dynamics.
- **Safe RL**: an independent safety layer can reject any action (reservoir empty, field already too wet).

Not implemented: PPO and multi-agent RL (listed as future work).

## Quick start
```bash
pip install -r requirements.txt
jupyter notebook notebooks/AquaZero_RL_Project.ipynb   # step-by-step project (FAST demo mode, a few minutes)
python run_experiments.py --seeds 5                    # full study: ~6 min, regenerates everything in results/
streamlit run app.py                                   # browser game + results + basin extension
python play_cli.py --scenario drought --season 3       # terminal game
```
Pre-computed results and trained models are already included, so the app and the game work immediately.

## Folder structure
```
aquazero_project/
├── data/weather_dataset.csv     # separate dataset file (SYNTHETIC, 60 000 rows)  + DATA_CARD.md
├── aquazero/
│   ├── env.py                   # paddy MDP, safety layer, baselines
│   ├── agents.py                # Q-learning, SARSA, NumPy DQN / Double DQN
│   ├── evaluate.py, data.py     # evaluation metrics, dataset loader/generator
│   ├── game.py                  # game engine (human vs AI vs baselines)
│   └── basin.py                 # hills → reservoir → canal → 4 fields extension
├── notebooks/AquaZero_RL_Project.ipynb
├── run_experiments.py           # multi-seed training, statistics, ablation, figures
├── app.py                       # Streamlit game and dashboard
├── play_cli.py                  # terminal game
└── results/                     # RESULTS.md, CSVs, figures/, models/
```

## The RL problem (field level)
| Element | Specification |
|---|---|
| Episode | 120-day season = 480 decisions (one every 6 h) |
| Actions | Irrigate 0 / 5 / 10 / 15 mm (1 mm = 1 L on a 1 m² plot) |
| State (deep RL) | Depth, depth relative to stage band, stage, rain forecast, temperature, reservoir left, last action, day |
| State (tabular) | Stage (5) × depth-vs-band bins (8) × forecast (2) = 80 states |
| Reward | `0.5·in-band − 0.04·mm − 2·stress − 1·excess − 0.02·overflow` |
| Hyperparameters | γ = 0.99; Q/SARSA α = 0.1; DQN lr 1e-3, batch 64, buffer 50 000, target sync 500 steps; ε 1.0 → 0.05 |
| Train / test | 400 training seasons, **100 unseen test seasons**, 5 random seeds |
| Metrics | Water (L/m²), yield index, stress steps, irrigations, **score = yield − 0.05 × water** |

Baselines: fixed schedule (15 mm every 2 days), generic threshold (depth < 10 mm), and a stage-aware **AWD rule** (a strong hand-designed baseline).

## Results (simulated, 100 unseen seasons, 5 seeds; full tables in `results/RESULTS.md`)
| Method | Water (L/m²) | Yield index | Score |
|---|---|---|---|
| Fixed schedule | 573.5 | 100.0 | 71.3 |
| Threshold | 559.6 | 100.0 | 72.0 |
| AWD rule | 380.4 | 97.6 | **78.6** |
| Q-learning | 522.2 ± 51.1 | 99.0 ± 1.8 | 72.9 ± 2.9 |
| SARSA | 481.4 ± 42.1 | 99.4 ± 0.6 | 75.4 ± 2.1 |
| DQN | 420.3 ± 22.3 | 99.1 ± 1.0 | 78.1 ± 0.7 |
| Double DQN | 431.0 ± 36.3 | 99.2 ± 0.8 | 77.7 ± 1.4 |

**Honest reading**
- DQN and Double DQN beat the fixed and threshold schedules clearly: about 25% less water (420–431 vs 560–574 L) with yield index about 99 vs 100.
- They do **not** beat the stage-aware AWD rule on the combined score. Paired t-tests on 100 seasons show them slightly worse (DQN −0.56, p = 0.0035; Double DQN −0.92, p < 0.001). The AWD rule saves ~40 L more water; the RL agents keep a higher yield index (≈99 vs 97.6) and fewer stress steps for Double DQN.
- Deep RL beat tabular RL in score, and was more stable across seeds (DQN sd 0.7).
- **Reward ablation** (Q-learning): tripling the water cost cut water from 506 to 412 L with yield index 99.0; removing the water cost raised stress steps from 1.1 to 6.0. The reward weights change the trade-off, so the score weighting is a design choice, not a fact of nature.
- The hierarchical basin agent (tabular, short demo training) did **not** beat the demand-following rule; it is a prototype.

## Game
**Browser (`streamlit run app.py`)**: pick a weather scenario and an unseen season, then choose 0 / 5 / 10 / 15 mm every 6 hours (or repeat a choice for a day), ask the AI for advice, or let the AI finish. A live depth chart shows the target band, safety-layer blocks appear as messages, and a final leaderboard compares you with the fixed schedule, threshold, AWD rule and the trained AI on the same weather.
**Terminal (`python play_cli.py`)**: type `0–3`, `a` (advice), `d` (repeat your last choice for a day) or `q` (AI finishes).
**Notebook (Step 9)**: set `INTERACTIVE = True` to play inside Jupyter.

## Dataset
`data/weather_dataset.csv` is synthetic (columns, size and how to substitute NASA POWER / IMD / TNAU data are in `data/DATA_CARD.md`). Only rainfall and temperature are used.

## Known limitations
- Synthetic weather; uncalibrated evapotranspiration, percolation, stage bands and yield index.
- Perfect 1-day rain forecast; real fields are partially observable (sensor noise).
- One simulated plot per policy; no physical replication.
- The 6-hour decision interval and reward weights were not tuned for real conditions.
- The Streamlit interface was not launched in the build environment (Streamlit was not installable there); its game logic is the same `aquazero/game.py` that was tested through the terminal game and the notebook.

## Future work
PPO, multi-agent canal allocation, calibration with TNAU/NASA POWER/IMD data, real forecast uncertainty, ESP32 shadow-mode validation, then human-approved and supervised automatic control behind the safety controller.
