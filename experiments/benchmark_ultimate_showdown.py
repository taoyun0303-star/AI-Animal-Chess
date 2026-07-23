"""
DEBUG: Ultimate Showdown Benchmark
----------------------------------
Adds verbose logging to diagnose why RL is failing.
"""

import sys
import os
import time
import csv

# Set Pygame to headless mode
os.environ['SDL_VIDEODRIVER'] = 'dummy'
import pygame

# --- Patched Import Path ---
try:
    from animalchess.board import Board
    from animalchess.game_setup import create_initial_board
    import animalchess.strategy as strategy
except ImportError:
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_dir)
    sys.path.insert(0, project_root)
    
    from animalchess.board import Board
    from animalchess.game_setup import create_initial_board
    import animalchess.strategy as strategy

# ===========================
# ⚔️ BATTLE CONFIGURATION (Reduced for Debug)
# ===========================
MATCHUPS = [
    (("RL_54M", "rl", 0), ("MCTS_1200", "mcts", 1200))
]

GAMES_PER_MATCH = 1  # Only run 1 game to check logs

# ===========================
# HELPER FUNCTIONS
# ===========================

def setup_board() -> Board:
    """Use the same validated initial position as the game interface."""
    return create_initial_board()

def get_move(board: Board, algo_type: str, param: int):
    """Unified move interface."""
    if algo_type == "negamax": return strategy.move(board, depth=param)
    elif algo_type == "mcts": return strategy.mcts_move(board, simulations_number=param)
    elif algo_type == "rl": 
        # !!! DEBUG: Force print inside RL logic
        print(f"[DEBUG] Requesting RL Move for Turn {board.turn}...")
        move = strategy.rl_move(board)
        if move:
            print(f"[DEBUG] RL returned: {move}")
        else:
            print(f"[DEBUG] RL returned None!")
        return move
    return None

def run_single_game(red_p, blue_p):
    board = setup_board()
    moves = 0
    max_moves = 50 # Short game for debug
    start_t = time.time()
    
    if strategy.RED_Q_TABLE is None:
        strategy.load_rl_models()

    while moves < max_moves:
        winner = board.check_winner()
        if winner is not None:
            return winner, moves, time.time() - start_t

        if board.turn == 1: # Red
            move = get_move(board, red_p[1], red_p[2])
        else: # Blue
            move = get_move(board, blue_p[1], blue_p[2])

        if not move:
            print(f"[DEBUG] Game Stuck! Player {board.turn} cannot move.")
            return 1 - board.turn, moves, time.time() - start_t

        print(f"Step {moves}: {move}") # Print every move
        board.move(board.piece_on(move[0]), move[1])
        moves += 1

    return -1, moves, time.time() - start_t

if __name__ == "__main__":
    pygame.init()
    
    print("\n" + "=" * 60)
    print("🐛 DEBUG MODE START")
    print("=" * 60)

    for red_conf, blue_conf in MATCHUPS:
        run_single_game(red_conf, blue_conf)
