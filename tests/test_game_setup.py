import json

import pytest

from animalchess.game_setup import create_initial_board


def test_packaged_initial_board_contains_all_sixteen_pieces():
    board = create_initial_board()

    assert len(board.pos_list[0]) == 8
    assert len(board.pos_list[1]) == 8
    assert board.turn == 1
    assert board.check_winner() is None


def test_initial_board_rejects_duplicate_piece_positions(tmp_path):
    invalid_setup = {
        "piece": [
            {"name": "Cat", "team": 0, "pos": "(0, 0)"},
            {"name": "Dog", "team": 1, "pos": "(0, 0)"},
        ],
        "lion_tiger": [],
        "mouse": [],
    }
    setup_path = tmp_path / "invalid_piece.json"
    setup_path.write_text(json.dumps(invalid_setup), encoding="utf-8")

    with pytest.raises(ValueError, match="Duplicate piece position"):
        create_initial_board(setup_path)
