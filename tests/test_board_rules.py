from animalchess.board import Board
from animalchess.piece import LionTiger, Mouse, Piece
from animalchess.settings import HOME


def test_board_uses_the_configured_9_by_7_dimensions():
    board = Board()

    assert (board.width, board.height) == (9, 7)


def test_only_mouse_can_enter_a_river_square():
    board = Board()
    cat = Piece("Cat", team=1, x=2, y=1)
    mouse = Mouse("Mouse", team=1, x=2, y=1)

    board.add_piece(cat)
    assert (3, 1) not in cat.get_passable_area(board)

    board = Board()
    board.add_piece(mouse)
    assert (3, 1) in mouse.get_passable_area(board)


def test_capture_and_undo_restore_the_previous_board_state():
    board = Board()
    red_dog = Piece("Dog", team=1, x=0, y=0)
    blue_cat = Piece("Cat", team=0, x=0, y=1)
    board.add_piece(red_dog)
    board.add_piece(blue_cat)

    board.move(red_dog, (0, 1))
    assert board.piece_on((0, 1)) is red_dog
    assert board.piece_on((0, 0)) is None
    assert not board.pos_list[0]
    assert board.turn == 0
    assert board.move_count == 1

    board.undo_move()
    assert board.piece_on((0, 0)) is red_dog
    assert board.piece_on((0, 1)) is blue_cat
    assert board.turn == 1
    assert board.move_count == 0


def test_entering_the_opponent_den_wins_the_game():
    board = Board()
    red_mouse = Mouse("Mouse", team=1, x=HOME[0][0], y=HOME[0][1])
    board.add_piece(red_mouse)

    assert board.check_winner() == 1


def test_lion_or_tiger_can_jump_an_unblocked_river_but_not_a_rat():
    board = Board()
    tiger = LionTiger("Tiger", team=1, x=2, y=1)
    board.add_piece(tiger)

    assert (6, 1) in tiger.get_passable_area(board)

    board.add_piece(Mouse("Mouse", team=0, x=4, y=1))
    assert (6, 1) not in tiger.get_passable_area(board)


def test_rats_cannot_capture_across_the_water_land_boundary():
    board = Board()
    river_rat = Mouse("Mouse", team=1, x=3, y=1)
    land_rat = Mouse("Mouse", team=0, x=2, y=1)
    board.add_piece(river_rat)
    board.add_piece(land_rat)

    assert land_rat.pos not in river_rat.get_passable_area(board)


def test_player_with_no_legal_move_loses():
    class ImmobilePiece:
        def __init__(self, team, pos):
            self.team = team
            self.pos = pos

        def get_passable_area(self, _board):
            return []

    board = Board()
    board.turn = 1
    board.pos_list[1][(0, 0)] = ImmobilePiece(1, (0, 0))
    board.pos_list[0][(8, 6)] = ImmobilePiece(0, (8, 6))

    assert board.has_legal_moves(1) is False
    assert board.check_winner() == 0
