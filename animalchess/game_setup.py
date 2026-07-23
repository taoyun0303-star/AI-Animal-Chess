"""Initial-board loading and validation for Animal Chess.

Keeping this logic outside the pygame UI makes the default setup reusable by
the game window, command-line experiments, and automated tests.
"""

from __future__ import annotations

import ast
import json
from pathlib import Path
from typing import Type

from .board import Board
from .piece import LionTiger, Mouse, Piece
from .settings import BOARD_COLUMN, BOARD_ROW


PIECE_SETUP_PATH = Path(__file__).with_name("piece.json")

PIECE_NAMES = {
    "Mouse",
    "Cat",
    "Dog",
    "Wolf",
    "Panther",
    "Tiger",
    "Lion",
    "Elephant",
}


def _parse_position(value: object) -> tuple[int, int]:
    """Safely parse a two-integer coordinate from the setup data."""
    if not isinstance(value, str):
        raise ValueError("Piece position must be a string tuple.")

    parsed = ast.literal_eval(value)
    if (
        not isinstance(parsed, tuple)
        or len(parsed) != 2
        or not all(isinstance(coordinate, int) for coordinate in parsed)
    ):
        raise ValueError(f"Invalid piece position: {value!r}")
    return parsed


def _create_piece(entry: dict[str, object], piece_type: Type[Piece]) -> Piece:
    """Build one validated piece from a JSON entry."""
    name = entry.get("name")
    team = entry.get("team")
    position = _parse_position(entry.get("pos"))

    if not isinstance(name, str) or name not in PIECE_NAMES:
        raise ValueError(f"Unknown piece name: {name!r}")
    if team not in (0, 1):
        raise ValueError(f"Invalid team: {team!r}")

    x, y = position
    if not (0 <= x < BOARD_COLUMN and 0 <= y < BOARD_ROW):
        raise ValueError(f"Piece position outside board: {position!r}")
    return piece_type(name, team, x, y)


def create_initial_board(setup_path: Path | str = PIECE_SETUP_PATH) -> Board:
    """Load the packaged position and return a ready-to-play board.

    The saved coordinates use the same ``(x, y)`` ordering as the board.
    """
    setup_path = Path(setup_path)
    with setup_path.open("r", encoding="utf-8") as setup_file:
        data = json.load(setup_file)

    board = Board(BOARD_COLUMN, BOARD_ROW)
    board.turn = 1  # Red moves first in the current UI convention.
    categories: tuple[tuple[str, Type[Piece]], ...] = (
        ("piece", Piece),
        ("lion_tiger", LionTiger),
        ("mouse", Mouse),
    )

    occupied: set[tuple[int, int]] = set()
    for category, piece_type in categories:
        entries = data.get(category)
        if not isinstance(entries, list):
            raise ValueError(f"Setup category {category!r} must be a list.")
        for entry in entries:
            if not isinstance(entry, dict):
                raise ValueError(f"Invalid entry in {category!r}: {entry!r}")
            piece = _create_piece(entry, piece_type)
            if piece.pos in occupied:
                raise ValueError(f"Duplicate piece position: {piece.pos!r}")
            occupied.add(piece.pos)
            board.add_piece(piece)

    if not all(board.pos_list[team] for team in (0, 1)):
        raise ValueError("Each team needs at least one piece.")
    return board
