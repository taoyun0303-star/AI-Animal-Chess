def test_game_setup_loads_assets_and_all_pieces(tmp_path, monkeypatch):
    # Pygame can initialize without opening a visible window in CI.
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    monkeypatch.chdir(tmp_path)

    import pygame
    from main_ui import Game

    game = Game()
    try:
        game.setup_backend()
        assert len(game.board.pos_list[1]) == 8
        assert len(game.board.pos_list[0]) == 8
        assert game.board.check_winner() is None
    finally:
        pygame.quit()


def test_human_vs_ai_undo_restores_the_start_of_the_round(tmp_path, monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    monkeypatch.chdir(tmp_path)

    import pygame
    from main_ui import Game

    game = Game()
    try:
        game.setup_backend()
        game.game_mode = "vs_ai"
        red_move = game.board.get_next_steps(1)[0]
        game.board.move(game.board.piece_on(red_move[0]), red_move[1])
        blue_move = game.board.get_next_steps(0)[0]
        game.board.move(game.board.piece_on(blue_move[0]), blue_move[1])

        game.undo_human_round()

        assert game.board.move_count == 0
        assert game.board.turn == 1
        assert game.status_message == "Undid 2 move(s)."
    finally:
        pygame.quit()
