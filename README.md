# AI Animal Chess

A Pygame desktop implementation of **Dou Shou Qi** (Animal Chess). Play against an AI or watch AI agents compete using Negamax, Monte Carlo Tree Search (MCTS), and a hybrid reinforcement-learning strategy. The repository also contains training, benchmarking, and visualization scripts.

## Features

- Complete Animal Chess board rules: rivers, traps, dens, captures, and victory conditions.
- Polished Pygame interface with custom artwork, sound control, restart, and surrender.
- Three AI options: Negamax with alpha-beta pruning, MCTS, and Q-learning with MCTS fallback.
- Human vs AI and AI vs AI modes.
- An in-game AI Thinking Panel showing the active agent, search budget, and measured decision time.
- In-game quality-of-life controls: `F1` opens the rules panel and `U` undoes the latest Human-vs-AI round.
- Experiment scripts, benchmark logs, charts, CI checks, and release packaging support.

## Interface Preview

<p align="center">
  <img src="docs/screenshots/main-menu.png" alt="Main menu" width="48%" />
  <img src="docs/screenshots/algorithm-selection.png" alt="Algorithm selection" width="48%" />
</p>
<p align="center">
  <img src="docs/screenshots/board-initial-state.png" alt="Initial Animal Chess board" width="48%" />
  <img src="docs/screenshots/ai-battle.png" alt="AI versus AI match" width="48%" />
</p>
<p align="center">
  <img src="docs/screenshots/game-over-red-wins.png" alt="Game-over screen" width="48%" />
</p>

<details>
<summary>More interface screens</summary>

<p align="center">
  <img src="docs/screenshots/difficulty-selection.png" alt="Difficulty selection" width="48%" />
  <img src="docs/screenshots/ai-vs-ai-red-selection.png" alt="Red AI selection" width="48%" />
</p>
<p align="center">
  <img src="docs/screenshots/ai-vs-ai-blue-selection.png" alt="Blue AI selection" width="48%" />
</p>

</details>

## Quick Start

Requires Python 3.10 or later.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python main_ui.py
```

Install development and experiment dependencies:

```powershell
pip install -r requirements-dev.txt
pytest
```

## Controls and Rules

- Click one of your pieces, then click a highlighted destination.
- Reach the opponent's den, eliminate all opposing pieces, or leave the opponent with no legal move to win.
- Only the Rat may enter the river. Lions and Tigers may jump across an empty river, but a Rat in the water blocks the jump.
- `F1`: open or close the in-game help panel.
- `U`: undo the latest completed Human-vs-AI round.

For a detailed rules reference, see [docs/GAME_RULES.md](docs/GAME_RULES.md).

## Project Layout

```text
animalchess/       Core rules, pieces, AI strategies, setup, and training code
assets/            Images and sound assets
experiments/       Benchmarks, training-log utilities, and chart scripts
models/            Local reinforcement-learning model instructions; model binaries are not tracked
data/              Local SQLite game data, created at runtime
main_ui.py         Pygame application entry point
database.py        SQLite match-history module
```

## Reinforcement-Learning Models

Large Q-table files are not committed as ordinary Git files. At runtime, the game searches for models in this order:

1. The directory specified by `ANIMALCHESS_MODEL_DIR`;
2. `models/`;
3. The legacy compatibility location `animalchess/`.

The expected model files are `q_table_red_final.pkl` and `q_table_blue_final.pkl`. Only load `.pkl` files from trusted sources: Python pickle is unsafe for untrusted data. If no model is installed, the RL choice falls back to MCTS and the game remains playable.

See [models/README.md](models/README.md) for setup details.

## AI Comparison

The saved round-robin summary, metric limitations, and reproducibility instructions are documented in [docs/ai-comparison.md](docs/ai-comparison.md). The document distinguishes recorded win/loss data from metrics, such as average decision time, that must be measured in a fresh run.

## Development and Quality Checks

```powershell
python -m compileall -q .
pytest
ruff check .
```

GitHub Actions runs compilation, unit tests, and Ruff checks on Python 3.11.

## Packaging and Releases

The release process, model-validation notes, and GitHub Release instructions are in [docs/RELEASE_CHECKLIST.md](docs/RELEASE_CHECKLIST.md). Run the following command locally to create a downloadable source archive without local data or model binaries:

```powershell
.\scripts\build_release.ps1 -Version 1.0.0
```

Pushing a `v*` tag triggers the Release workflow, which repeats the quality checks and uploads the archive.

## Data and Git Policy

- `models/*.pkl`, `animalchess/*.pkl`, SQLite databases, and continuously generated training logs are ignored by default.
- Experiment code, curated final charts, result tables, documentation, and UI screenshots are tracked so results can be reviewed and reproduced.
- If models must be distributed, use GitHub Releases, trusted storage, or Git LFS; do not add large model binaries to ordinary Git history.

## License

This project is released under the [MIT License](LICENSE).
