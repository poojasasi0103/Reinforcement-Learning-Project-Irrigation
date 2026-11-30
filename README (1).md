# Irrigation Master – RL-Based Smart Paddy Irrigation

Reinforcement learning (RL) is the academic core. The simulator trains and tests the agent, the dashboard visualises it, and ESP32 hardware is a later validation layer.

> **Status:** simulation only. All results are simulated with uncalibrated prototype parameters. This is not a validated rice-growth model, and no real sensor data are used yet.

## Files
| File | Purpose |
|---|---|
| `irrigation_master.ipynb` | Python notebook: simulator, Q-learning, SARSA, baselines, 100-seed evaluation, plots, model saving |
| `irrigation_master.html` | Interactive browser dashboard (three plots, live season, human-approval mode, decision log) |
| `README.md` | This file |

## Quick start (notebook)
```bash
pip install numpy pandas matplotlib jupyter
jupyter notebook irrigation_master.ipynb      # run all cells top to bottom
```
Training 600 episodes for both algorithms takes roughly a minute on a normal laptop. Trained Q-tables are saved to `results/trained_models/`.

The dashboard needs no installation: open `irrigation_master.html` in any browser.

## Design
- **Plots:** A = fixed schedule (15 mm every 2 days), B = threshold (irrigate when depth < 10 mm), C = RL agent. All three use identical weather.
- **Season:** 120 days, 4 decisions per day, 480 steps per episode.
- **Actions:** 0, 5, 10 or 15 mm per decision (1 mm = 1 L on a 1 m² plot).
- **State (80 discrete states):** growth stage (5) × water depth relative to the stage band (8 bins) × rain forecast (2).
- **Water balance:** depth += irrigation + rain − evapotranspiration − percolation. Overflow above 100 mm is lost.
- **Paddy-specific logic:** each stage has an alternate wetting and drying (AWD) band (`LO`/`HI`). Stress occurs below the band and excess ponding above it.
- **Reward:** `0.5·(in band) − 0.04·mm water − 2·stress − 1·excess − 0.02·overflow`. The weights are initial values that need ablation tuning.
- **Safety layer:** blocks irrigation when the reservoir budget (1000 mm/plot) is used up or the field is already above the band. The agent cannot bypass it.
- **Hyperparameters:** α = 0.1, γ = 0.99, ε 1.0 → 0.05 (decay 0.995 per episode), 600 episodes.
- **Training seeds:** 1000+ with random scenarios. **Evaluation seeds:** 5000–5099 (100 unseen seasons).

## Example notebook output (simulated, normal rainfall)
| Method | Water (L/m²) | Yield index | Stress steps |
|---|---|---|---|
| A Conventional | 319 ± 68 | 100.0 | 0 |
| B Threshold | 277 ± 81 | 100.0 | 0 |
| C Q-learning | 259 ± 72 | 100.0 | 0 |
| C SARSA | 206 ± 66 | 99.0 | 5 |

These numbers come from one training run and change with seeds. They show that the pipeline works, not that RL improves real yield. Repeat over at least 5 seeds before drawing conclusions.

## Known limitations
- ET, percolation, AWD bands and the yield index are prototype values; calibrate them against TNAU or field data.
- Rain forecast is a perfect 1-day lookahead in the simulator; real forecasts are noisy.
- Single plot per treatment is a demonstration, not statistical evidence (use 3 replicates per treatment if possible).
- DQN and PPO are not implemented yet.
- Real fields are partially observable (sensor noise, faults); the simulator observes depth exactly.

## Roadmap
1. Reward-weight ablations and multi-seed statistics.
2. DQN (PyTorch or Stable-Baselines3) with the same environment wrapped as Gymnasium; optional PPO.
3. Calibration with TNAU / NASA POWER / IMD data for Tiruchirappalli and the Cauvery delta.
4. ESP32 firmware (soil moisture, water level, DHT22, flow sensor, pump, 3 valves) → MQTT → Python backend.
5. Deployment order: shadow mode → human-approved → supervised automatic, always behind an independent safety controller. No online exploration on live crops; policy frozen until validated retraining.

## Suggested project structure
```
Irrigation_Master/
├── notebooks/irrigation_master.ipynb
├── simulation/      (split PaddyEnv into water_balance.py, crop_growth.py, weather_model.py)
├── reinforcement_learning/   (q_learning.py, sarsa.py, dqn.py, evaluation.py)
├── backend/         (sensor_receiver.py, rl_controller.py, safety_controller.py)
├── hardware/        (esp32_firmware.ino, calibration/)
├── results/         (graphs, metrics, trained_models)
└── README.md
```
