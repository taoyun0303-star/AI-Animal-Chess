"""
=====================================================
==         ULTIMATE TOURNAMENT BENCHMARK           ==
==              (Corrected Setup)                  ==
=====================================================
A full round-robin tournament between all 7 AI agents.
NOW reads piece layout from piece.json to ensure consistency.
"""
import sys
import os
import time
import csv
from itertools import combinations

# --- Path Fix ---
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

try:
    from animalchess import strategy
    from animalchess.game_setup import create_initial_board
except ImportError:
    # Fallback structure if script is run from root
    current_dir = "."
    project_root = "."
    from animalchess import strategy
    from animalchess.game_setup import create_initial_board

# ===========================
# Configuration
# ===========================
GAMES_PER_MATCHUP = 20
MAX_MOVES_PER_GAME = 150
RESULTS_CSV = os.path.join(current_dir, "ultimate_tournament_results.csv")

# ===========================
# Agent Definitions
# ===========================
AGENTS = {
    "Negamax-D1": lambda board: strategy.move(board, depth=1),
    "Negamax-D2": lambda board: strategy.move(board, depth=2),
    "Negamax-D3": lambda board: strategy.move(board, depth=3),
    "MCTS-500": lambda board: strategy.mcts_move(board, simulations_number=500),
    "MCTS-1000": lambda board: strategy.mcts_move(board, simulations_number=1000),
    "MCTS-2000": lambda board: strategy.mcts_move(board, simulations_number=2000),
    "Hybrid-RL": lambda board: strategy.rl_move(board),
}

# ===========================
# Match Engine
# ===========================
def play_game(red_agent, blue_agent):
    board = create_initial_board()
    
    for _ in range(MAX_MOVES_PER_GAME):
        turn = board.turn
        move = red_agent(board) if turn == 1 else blue_agent(board)
        if move is None: return 0 if turn == 1 else 1
        
        p = board.piece_on(move[0])
        if not p: return 0 if turn == 1 else 1
        board.move(p, move[1])
        
        winner = board.check_winner()
        if winner is not None: return winner
    return -1

def run_matchup(agent1_name, agent2_name, num_games):
    agent1_func = AGENTS[agent1_name]
    agent2_func = AGENTS[agent2_name]
    switch_at = num_games // 2
    
    results = {'wins': 0, 'losses': 0, 'draws': 0}

    print(f"\n--- Match: {agent1_name} vs {agent2_name} ({num_games} games) ---")

    for i in range(switch_at):
        print(f"  Game {i+1}/{num_games} ({agent1_name} as Red)...", end=" ", flush=True)
        winner = play_game(agent1_func, agent2_func)
        if winner == 1: results['wins'] += 1; print("Win")
        elif winner == 0: results['losses'] += 1; print("Loss")
        else: results['draws'] += 1; print("Draw")

    for i in range(switch_at, num_games):
        print(f"  Game {i+1}/{num_games} ({agent1_name} as Blue)...", end=" ", flush=True)
        winner = play_game(agent2_func, agent1_func)
        if winner == 0: results['wins'] += 1; print("Win")
        elif winner == 1: results['losses'] += 1; print("Loss")
        else: results['draws'] += 1; print("Draw")
    
    return results

def load_completed_matchups():
    if not os.path.exists(RESULTS_CSV):
        return set()
    completed = set()
    with open(RESULTS_CSV, 'r') as f:
        reader = csv.reader(f)
        try:
            next(reader) # Skip header
            for row in reader:
                matchup = tuple(sorted((row[0], row[1])))
                completed.add(matchup)
        except StopIteration:
            pass # File is empty
    return completed

# ===========================
# Main
# ===========================
if __name__ == "__main__":
    print("Pre-loading RL Models...")
    strategy.load_rl_models()

    agent_names = list(AGENTS.keys())
    matchups = list(combinations(agent_names, 2))
    
    completed = load_completed_matchups()
    
    with open(RESULTS_CSV, 'a', newline='') as f:
        writer = csv.writer(f)
        if not completed:
            writer.writerow(['AgentA', 'AgentB', 'A_Wins', 'A_Losses', 'A_Draws'])

        for agent_a, agent_b in matchups:
            if tuple(sorted((agent_a, agent_b))) in completed:
                print(f"Skipping completed matchup: {agent_a} vs {agent_b}")
                continue

            results = run_matchup(agent_a, agent_b, GAMES_PER_MATCHUP)
            
            writer.writerow([agent_a, agent_b, results['wins'], results['losses'], results['draws']])
            f.flush()

    print("\n\n=== ULTIMATE TOURNAMENT COMPLETE! ===")
    print(f"Results saved to: {RESULTS_CSV}")
