# Release Checklist

## Before Packaging

- [ ] In a clean virtual environment, run `pip install -r requirements-dev.txt`.
- [ ] Run `python -m compileall -q animalchess database.py main_ui.py`, `pytest`, and `ruff check .`.
- [ ] Start `python main_ui.py` and manually verify menus, Human vs AI, AI vs AI, the game-over screen, `F1`, `U`, and `E`.
- [ ] Confirm that README screenshots are correct and that no database, model, or personal data is staged for commit.
- [ ] Document the release in `CHANGELOG.md` and update the version in `pyproject.toml`.

## Create a Downloadable Archive

From the project root, run:

```powershell
.\scripts\build_release.ps1 -Version 1.0.0
```

The script writes a source archive to `dist/` and excludes local databases, virtual environments, caches, and `.pkl` model files. After extraction, users install dependencies using the README and start the game with `python main_ui.py`.

## Create a GitHub Release

1. Create and push a version tag, for example `v1.0.0`.
2. The GitHub Actions Release workflow runs tests, builds the archive, and uploads it as a Release asset.
3. Link this document, `CHANGELOG.md`, and `docs/ai-comparison.md` from the release notes. State the model download location, SHA-256 checksum, and required placement in `models/`.
4. Before publishing, download the asset in a fresh directory and complete one startup verification.

Model files use pickle format. Obtain them only from trusted sources, and never attach an untrusted `.pkl` file to a Release.
