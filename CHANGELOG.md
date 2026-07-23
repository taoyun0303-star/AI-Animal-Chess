# Changelog

All notable changes to this project are documented in this file.

## [Unreleased]

### Added

- Portable JSON export for the active game (`E` during a match).
- Human-vs-AI round undo (`U`) and an in-game controls/rules panel (`F1`).
- AI Thinking Panel with search configuration and measured decision time.
- Initial-position, river-jump, rat water-boundary, and stalemate tests.
- Release packaging script, release checklist, CI release workflow, and AI comparison documentation.

### Changed

- Moved default-board parsing into `animalchess.game_setup` so UI and benchmarks use the same validated source.
- Added the official no-legal-move loss rule and corrected lion/tiger river-jump behavior.
- Replaced the tournament script's unsafe `eval` setup parsing with the shared validated loader.
- Standardized public documentation, default setup data, and Python source text in English while preserving compatibility with existing localized asset filenames.

## [1.0.0] - 2026-07-23

### Added

- Pygame Animal Chess desktop game with Human vs AI and AI vs AI modes.
- Negamax, MCTS, and hybrid reinforcement-learning agents.
- Initial documentation, assets, experiment scripts, and MIT license.
