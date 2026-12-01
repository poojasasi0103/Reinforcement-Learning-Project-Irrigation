# Results (SIMULATED – uncalibrated prototype)

Test = 100 unseen synthetic weather seasons; RL methods averaged over 5 training seeds (mean ± sd across seeds). Baselines are deterministic.

| Method | Water (L/m²) | Yield index | Stress steps | Irrigations | Score |
|---|---|---|---|---|---|
| Fixed schedule | 573.5 ± 0.0 | 100.0 ± 0.0 | 0.0 ± 0.0 | 38.2 ± 0.0 | 71.3 ± 0.0 |
| Threshold | 559.6 ± 0.0 | 100.0 ± 0.0 | 0.0 ± 0.0 | 37.3 ± 0.0 | 72.0 ± 0.0 |
| AWD rule | 380.4 ± 0.0 | 97.6 ± 0.0 | 7.0 ± 0.0 | 25.4 ± 0.0 | 78.6 ± 0.0 |
| Q-learning | 522.2 ± 51.1 | 99.0 ± 1.8 | 2.5 ± 3.8 | 77.2 ± 9.7 | 72.9 ± 2.9 |
| SARSA | 481.4 ± 42.1 | 99.4 ± 0.6 | 3.2 ± 3.3 | 64.3 ± 17.5 | 75.4 ± 2.1 |
| DQN | 420.3 ± 22.3 | 99.1 ± 1.0 | 4.7 ± 5.3 | 48.6 ± 10.9 | 78.1 ± 0.7 |
| Double DQN | 431.0 ± 36.3 | 99.2 ± 0.8 | 2.7 ± 3.1 | 60.9 ± 13.3 | 77.7 ± 1.4 |

**Score** = yield index − 0.05 × water (L). **Paired t-test vs AWD rule on per-season score:**

| Method | Mean score difference | p-value |
|---|---|---|
| Q-learning | -5.70 | 1.39e-45 |
| SARSA | -3.25 | 4.77e-29 |
| DQN | -0.56 | 0.00352 |
| Double DQN | -0.92 | 1.75e-06 |

## Reward ablation (Q-learning)

| reward_variant       |   water_L |   yield_idx |   stress_steps |
|:---------------------|----------:|------------:|---------------:|
| default              |     506   |        99.7 |            1.1 |
| no water cost        |     471.6 |        97.6 |            6   |
| high water cost (x3) |     411.6 |        99   |            3.5 |
| low stress penalty   |     521.3 |        98.5 |            3.9 |
| no excess penalty    |     555.4 |        99.8 |            0.9 |

## Figures

`figures/learning_curves.png`, `comparison.png`, `scenario_comparison.png`, `season_example.png`, `ablation.png`

## Interpretation rules
- Differences smaller than the seed sd are not evidence of improvement.
- Results are simulated; they say nothing about real yield until field trials.
- The AWD rule is a strong hand-designed baseline; RL must beat it, not just the fixed schedule.