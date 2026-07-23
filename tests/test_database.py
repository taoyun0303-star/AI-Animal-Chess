
import database


def test_database_path_can_be_configured_per_environment(tmp_path, monkeypatch):
    database_path = tmp_path / "battle_records.db"
    monkeypatch.setenv(database.DB_PATH_ENV, str(database_path))

    connection = database.connect_db()
    assert connection is not None
    try:
        database.create_table(connection)
        tables = connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'battles'"
        ).fetchall()
    finally:
        connection.close()

    assert tables == [("battles",)]
    assert database.get_database_path() == database_path.resolve()
    assert database_path.exists()
