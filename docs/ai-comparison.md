# AI Comparison and Reproducibility

This page summarizes the saved results in `experiments/ultimate_tournament_results.csv` and explains how to reproduce the benchmark. It demonstrates the relative behavior of the agents; it is not a substitute for an independent, large-sample statistical study.

## Saved Round-Robin Summary

The source CSV contains pairwise matches among seven agents. Each pairing consists of 20 games, with ten games per side assignment. The table below aggregates each agent's results against all six opponents (120 games total). Score rate is calculated as `(wins + 0.5 × draws) / total games`.

| Agent | Wins | Losses | Draws | Win Rate | Score Rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hybrid-RL | 104 | 16 | 0 | 86.7% | 86.7% |
| MCTS-2000 | 91 | 28 | 1 | 75.8% | 76.2% |
| MCTS-1000 | 79 | 39 | 2 | 65.8% | 66.7% |
| MCTS-500 | 73 | 42 | 5 | 60.8% | 62.9% |
| Negamax-D3 | 38 | 74 | 8 | 31.7% | 35.0% |
| Negamax-D2 | 17 | 91 | 12 | 14.2% | 19.2% |
| Negamax-D1 | 0 | 112 | 8 | 0.0% | 3.3% |

For this historical run, with its fixed starting position and search budget, Hybrid-RL has the highest score rate. Larger MCTS budgets also show stronger aggregate performance. These results are version-specific: model files, random seeds, hardware, and rule changes can all alter the outcome.

## Metric Boundaries

- **Win rate and score rate:** calculated directly from the committed round-robin CSV and therefore independently reviewable.
- **Average decision time:** the historical CSV does not contain per-move timing, so this document does not invent a value. When rerunning the benchmark, wrap each agent decision with `time.perf_counter()` and record total decision time divided by legal moves played.
- **Q-table hit rate:** `experiments/hit_rate_log.csv` stores per-move hit data, and `plot_qtable_hitrate.py` creates `fig_qtable_hitrate.pdf`. This chart shows the lookup coverage of Hybrid-RL across game phases; it is not an accuracy metric shared by all agents.

## Reproducing the Benchmark

1. Install experiment dependencies: `pip install -r requirements-experiments.txt`.
2. Put trusted `q_table_red_final.pkl` and `q_table_blue_final.pkl` files in `models/`, or set `ANIMALCHESS_MODEL_DIR`. Without them, Hybrid-RL falls back to MCTS and cannot be compared directly with the table above.
3. Run `python experiments/benchmark_ultimate_tournament.py`.
4. Use `python experiments/plot_ultimate_heatmap.py` and the other plotting scripts to refresh the figures. Save regenerated results separately, or back up the historical CSV first, to preserve a comparable experiment version.

The benchmark and the game interface both use `animalchess.game_setup.create_initial_board()`, ensuring that the starting layout and loading validation stay aligned.
