from animalchess import strategy


def test_model_discovery_prefers_the_configured_directory(tmp_path, monkeypatch):
    configured_model_dir = tmp_path / "models"
    configured_model_dir.mkdir()
    expected_model = configured_model_dir / "q_table_red.pkl"
    expected_model.write_bytes(b"test")
    monkeypatch.setenv(strategy.MODEL_DIR_ENV, str(configured_model_dir))

    assert strategy.find_rl_model("red") == expected_model


def test_trainer_module_imports_from_the_project_root():
    import animalchess.train_rl  # noqa: F401
