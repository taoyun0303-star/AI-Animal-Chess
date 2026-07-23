"""
AI Strategy Module
------------------
Implements the three core AI agents:
1. Negamax: Baseline search with Alpha-Beta Pruning.
2. MCTS: Optimized Monte Carlo Tree Search with v6.1 Heuristic Policy.
3. Hybrid RL: Q-Learning Inference with MCTS Fallback.

Also handles model loading and state serialization.
"""

import random
import math
import pickle
import os
from pathlib import Path
import numpy as np
from copy import deepcopy
from typing import Optional, Tuple, Dict, List

# <<< MODIFIED START >>>
# Switched to relative imports to work correctly within the 'animalchess' package
from .settings import CHESS_SCORE, POS_SCORE, HOME
from .board import Board
# <<< MODIFIED END >>>

# Global log for tracking Q-Table hit/miss events
# This list is populated by the rl_move function and saved by the experiment script.
HIT_RATE_LOG = []


# ===========================
# Part 0: Global RL Model Management
# ===========================
RED_Q_TABLE: Optional[Dict] = None
BLUE_Q_TABLE: Optional[Dict] = None

PACKAGE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = PACKAGE_DIR.parent
DEFAULT_MODEL_DIR = PROJECT_ROOT / "models"
MODEL_DIR_ENV = "ANIMALCHESS_MODEL_DIR"
MODEL_FILENAMES = {
    "red": ("q_table_red_final.pkl", "q_table_red.pkl", "q_table_red_fused.pkl"),
    "blue": ("q_table_blue_final.pkl", "q_table_blue.pkl", "q_table_blue_fused.pkl"),
}


def _model_directories() -> List[Path]:
    """Return model search directories, in priority order, without duplicates."""
    configured_directory = os.environ.get(MODEL_DIR_ENV)
    directories = []
    if configured_directory:
        directories.append(Path(configured_directory).expanduser())
    directories.extend((DEFAULT_MODEL_DIR, PACKAGE_DIR))  # PACKAGE_DIR supports legacy layouts.

    unique_directories = []
    for directory in directories:
        resolved_directory = directory.resolve()
        if resolved_directory not in unique_directories:
            unique_directories.append(resolved_directory)
    return unique_directories


def find_rl_model(team: str) -> Optional[Path]:
    """Find the highest-priority model file for ``red`` or ``blue``."""
    if team not in MODEL_FILENAMES:
        raise ValueError(f"Unknown model team: {team!r}")

    for directory in _model_directories():
        for filename in MODEL_FILENAMES[team]:
            model_path = directory / filename
            if model_path.is_file():
                return model_path
    return None


def _load_model(team: str) -> Optional[Dict]:
    """Load one trusted local Q-table model, returning ``None`` when unavailable."""
    model_path = find_rl_model(team)
    if model_path is None:
        print(
            f"WARNING: No {team} RL model found. "
            f"Set {MODEL_DIR_ENV} or place trusted files in {DEFAULT_MODEL_DIR}."
        )
        return None

    print(f"Loading {team} RL model: {model_path} ...")
    try:
        # Pickle files must only come from a trusted project source.
        with model_path.open("rb") as model_file:
            model = pickle.load(model_file)
    except (OSError, pickle.UnpicklingError, EOFError, AttributeError, ValueError) as exc:
        print(f"ERROR: Failed to load {team} RL model from {model_path}: {exc}")
        return None

    if not isinstance(model, dict):
        print(f"ERROR: {team} RL model at {model_path} is not a Q-table dictionary.")
        return None

    print(f">>> {team.capitalize()} RL model loaded successfully.")
    return model


def load_rl_models() -> None:
    """Load available red and blue Q-tables once, on first use."""
    global RED_Q_TABLE, BLUE_Q_TABLE

    if RED_Q_TABLE is None:
        RED_Q_TABLE = _load_model("red")
    if BLUE_Q_TABLE is None:
        BLUE_Q_TABLE = _load_model("blue")


# ===========================
# Part 1: Negamax Algorithm
# ===========================

def evaluation(board: Board) -> int:
    """
    Heuristic evaluation function for the board state.
    
    [CRITICAL FIX FOR 9x7 BOARD]:
    - Board is 9 columns wide (x=0 to x=8).
    - Red starts on the LEFT (x=0 side).
    - Blue starts on the RIGHT (x=8 side).
    
    The POS_SCORE table in settings.py is structured as [80, 70, ..., 10, 0].
    - Index 0 has HIGH score (80).
    - Index 8 has LOW score (0).
    
    Therefore:
    - BLUE (Team 0) wants to move LEFT (towards x=0).
      So Blue pieces at x=0 should get high score.
      We use POS_SCORE[piece][y][x] directly.
      
    - RED (Team 1) wants to move RIGHT (towards x=8).
      So Red pieces at x=8 should get high score.
      But POS_SCORE[...][8] is 0.
      We must mirror the index: POS_SCORE[piece][y][8 - x].
      Now, if x=8, index is 0 -> High Score.
    """
    value = 0
    
    # --- Calculate score for Blue player (Team 0) ---
    # Blue pieces contribute positively.
    # Logic: Closer to x=0 (Red's base) => Higher Score.
    for p in board.all_pieces()[0]: 
        y, x = p.pos[1], p.pos[0]
        # Material value
        value += CHESS_SCORE[p.value - 1]
        # Positional value (Direct indexing)
        value += POS_SCORE[p.value - 1][y][x] 

    # --- Calculate score for Red player (Team 1) ---
    # Red pieces contribute negatively (subtracted from Blue's perspective).
    # Logic: Closer to x=8 (Blue's base) => Higher Score.
    for p in board.all_pieces()[1]: 
        y, x = p.pos[1], p.pos[0]
        # Material value (subtracted from total score)
        value -= CHESS_SCORE[p.value - 1]
        # Positional value (Mirrored indexing: 8-x)
        value -= POS_SCORE[p.value - 1][y][8 - x]
    
    # --- Check for terminal states (Win/Loss) with a very large score ---
    # A win/loss state is far more important than any material or positional advantage.
    winner = board.check_winner() # Using the simplified method
    if winner is not None:
        if winner == 0:  # Blue wins
            value += 100000
        elif winner == 1: # Red wins
            value -= 100000
    
    # --- Return score relative to the current player ---
    # Negamax requires the evaluation to be from the perspective of the player whose turn it is.
    # If it's Blue's turn (0), the raw score is correct.
    # If it's Red's turn (1), we need to negate the score.
    if board.turn == 0: 
        return value
    else: 
        return -value

def negamax(board: Board, depth: int, alpha: int, beta: int) -> int:
    """
    Recursive Negamax search with Alpha-Beta Pruning. This function explores
    the game tree to a specified depth to find the best possible score.
    """
    # If we've reached the maximum depth, stop and evaluate the board
    if depth == 0:
        return evaluation(board)
    
    # If the game is already over at this node, return its evaluation
    winner = board.check_winner()
    if winner is not None:
        return evaluation(board)

    best_value = -1000000  # Initialize with a very low value
    
    # Get all possible moves for the current player
    possible_moves = board.get_next_steps(board.turn)
    
    # If there are no moves, it's a loss for the current player
    if not possible_moves:
        return -1000000

    for move_tuple in possible_moves:
        # --- Simulate move ---
        piece_to_move = board.piece_on(move_tuple[0])
        if not piece_to_move: continue # Safety check
        board.move(piece_to_move, move_tuple[1])
        
        # --- Recursive call ---
        # The score is negated because we switch player perspectives.
        value = -negamax(board, depth - 1, -beta, -alpha)
        
        # --- Undo move (Backtracking) ---
        # This is crucial to restore the board to its original state for the next iteration.
        board.undo_move()
        
        # Update the best value found so far
        if value > best_value:
            best_value = value
        
        # --- Alpha-Beta Pruning logic ---
        # Alpha represents the best score found so far for the maximizing player.
        alpha = max(alpha, best_value)
        # If alpha is greater than or equal to beta, this branch can be pruned.
        if alpha >= beta:
            break
            
    return best_value

def move(board: Board, depth: int = 3) -> Optional[Tuple[Tuple[int, int], Tuple[int, int]]]:
    """
    Entry point for the Negamax AI.
    It iterates through all possible root moves and calls the recursive negamax function
    to find the move that leads to the best score.
    """
    current_turn = board.turn
    all_possible_moves = board.get_next_steps(current_turn)
    
    # If no moves are possible, return None
    if not all_possible_moves:
        return None
    
    best_score = -9999999 
    best_moves = []
        
    for current_move in all_possible_moves:
        piece_to_move = board.piece_on(current_move[0])
        if not piece_to_move: continue # Safety check
        
        board.move(piece_to_move, current_move[1])
        # The initial call to negamax has a depth of (depth - 1)
        score = -negamax(board, depth - 1, -1000000, 1000000)
        board.undo_move()

        # If we found a new best score, reset the list of best moves
        if score > best_score:
            best_score = score
            best_moves = [current_move]
        # If we found a move with the same score, add it to the list
        elif score == best_score:
            best_moves.append(current_move)

    # If no best moves were found (should not happen if moves are possible), return a random move
    if not best_moves:
        return random.choice(all_possible_moves)
    
    # Randomly choose one of the best moves to add variety
    return random.choice(best_moves)


# ===========================
# Part 2: Monte Carlo Tree Search (MCTS)
# ===========================

EXPLORATION_CONSTANT = 1.414 

class MCTSNode:
    """
    Represents a node in the MCTS game tree.
    Stores statistics for a particular game state.
    """
    def __init__(self, move: Optional[Tuple] = None, parent: Optional['MCTSNode'] = None):
        self.move = move        
        self.parent = parent
        self.children: List['MCTSNode'] = []
        self.wins = 0.0
        self.visits = 0
        self.untried_moves: Optional[List[Tuple]] = None 

    def uct_select_child(self, current_turn_is_red: bool) -> 'MCTSNode':
        """
        Select a child node using the UCB1 formula (Upper Confidence Bound).
        This formula elegantly balances exploration (trying new moves) and exploitation (picking known good moves).
        """
        log_total_visits = math.log(self.visits)
        
        def uct_score(child: 'MCTSNode') -> float:
            if child.visits == 0:
                # Untried nodes have infinite score to ensure they get selected at least once
                return float('inf')
            
            # Exploitation part: the win rate of the child node
            red_win_rate = child.wins / child.visits
            # Exploration part: gives a bonus to less-visited nodes
            exploration_bonus = EXPLORATION_CONSTANT * math.sqrt(log_total_visits / child.visits)

            # The score is relative to the current player's perspective
            if current_turn_is_red:
                return red_win_rate + exploration_bonus
            else: # Blue's turn
                return (1.0 - red_win_rate) + exploration_bonus

        return max(self.children, key=uct_score)

    def add_child(self, move: Tuple) -> 'MCTSNode':
        """Create a new child node and add it to this node's children."""
        node = MCTSNode(move=move, parent=self)
        self.children.append(node)
        return node

    def update(self, result: float):
        """ Update node statistics (visits and wins) during backpropagation. """
        self.visits += 1
        self.wins += result 


def mcts_move(board: Board, simulations_number: int = 800) -> Optional[Tuple]:
    """
    MCTS v6.1: Pure Score Engine (Optimized Suicide Check).
    Fast, aggressive, and avoids obvious blunders.
    """
    sim_board = deepcopy(board) 
    root_node = MCTSNode(move=None, parent=None)
    root_node.untried_moves = sim_board.get_next_steps(sim_board.turn)

    for _ in range(simulations_number):
        node = root_node
        
        # --- 1 & 2: Selection & Expansion ---
        while not node.untried_moves and node.children:
            node = node.uct_select_child(sim_board.turn == 1)
            p = sim_board.piece_on(node.move[0])
            if p: sim_board.move(p, node.move[1])
            else: break

        if node.untried_moves:
            move = random.choice(node.untried_moves)
            node.untried_moves.remove(move)
            p = sim_board.piece_on(move[0])
            if p:
                sim_board.move(p, move[1])
                node = node.add_child(move)
                node.untried_moves = sim_board.get_next_steps(sim_board.turn)
        
        # --- 3. Simulation (Optimized Policy) ---
        max_simulation_steps = 50
        sim_winner = sim_board.check_winner()
        rollout_moves = []
        
        for _ in range(max_simulation_steps):
            if sim_winner is not None: break
            
            possible_moves = sim_board.get_next_steps(sim_board.turn)
            if not possible_moves: break
            
            move_scores = []
            current_target = HOME[1 - sim_board.turn]
            
            for m in possible_moves:
                from_pos, to_pos = m
                attacker = sim_board.piece_on(from_pos)
                score = 1.0
                
                # 1. WIN Condition
                if to_pos == current_target:
                    score += 1_000_000
                    move_scores.append(score)
                    continue

                # --- 2. LIGHTWEIGHT SUICIDE CHECK ---
                # Instead of generating all opponent moves, just check neighbors.
                is_suicide = False
                for dx, dy in [(0,1), (0,-1), (1,0), (-1,0)]:
                    nx, ny = to_pos[0]+dx, to_pos[1]+dy
                    if 0 <= nx < 9 and 0 <= ny < 7:
                        neighbor = sim_board.piece_on((nx, ny))
                        if neighbor and neighbor.team != attacker.team and neighbor.can_beat(attacker):
                            is_suicide = True
                            break
                if is_suicide:
                    score -= 100_000
                    move_scores.append(score)
                    continue

                # 3. CAPTURE Bonus
                victim = sim_board.piece_on(to_pos)
                if victim:
                    if attacker.value == 1 and victim.value == 8: score += 5000
                    else: score += 100 + (victim.value * 10)
                
                # 4. ADVANCE Bonus
                else:
                    curr_dist = abs(from_pos[0] - current_target[0]) + abs(from_pos[1] - current_target[1])
                    new_dist = abs(to_pos[0] - current_target[0]) + abs(to_pos[1] - current_target[1])
                    if new_dist < curr_dist: score += 10
                
                move_scores.append(score)

            # Find best move
            max_score = max(move_scores)
            best_moves = [m for i, m in enumerate(possible_moves) if move_scores[i] == max_score]
            selected_move = random.choice(best_moves)
            
            # Execute
            p = sim_board.piece_on(selected_move[0])
            if p:
                sim_board.move(p, selected_move[1])
                rollout_moves.append(1)
            
            sim_winner = sim_board.check_winner()
        
        # --- 4 & 5: Backprop & Undo ---
        result = 1.0 if sim_winner == 1 else (0.0 if sim_winner == 0 else 0.5)
        current_node = node
        while current_node is not None:
            current_node.update(result)
            current_node = current_node.parent
        
        for _ in range(len(rollout_moves)): sim_board.undo_move()
        temp_node = node
        while temp_node.parent is not None:
            sim_board.undo_move()
            temp_node = temp_node.parent

    if not root_node.children:
        possible = board.get_next_steps(board.turn)
        return random.choice(possible) if possible else None

    return max(root_node.children, key=lambda c: c.visits).move


# ===========================
# Part 3: Reinforcement Learning (RL)
# ===========================

def board_to_numpy_state(game_board: Board) -> bytes:
    """ 
    Convert the board state to a hashable bytes object for Q-Table lookup.
    This serialization is the key to using a dictionary as a Q-Table.
    """
    # <<< MODIFIED START >>>
    # Reverted to the original 7x9 shape to match your project's coordinate system.
    # This was the source of the IndexError from the previous attempt.
    np_board = np.zeros((7, 9), dtype=int)
    # <<< MODIFIED END >>>
    
    for p in game_board.all_pieces()[2]: 
        x, y = p.pos
        val = p.value
        if p.team == 0: val = -val  # Blue pieces are represented by negative values
        np_board[y, x] = val
    return np_board.tobytes()

def rl_move(board: Board) -> Optional[Tuple]:
    """ 
    Make a move using the pre-trained Q-Table (the "Hybrid RL-MCTS" agent).
    If the current board state is in the Q-Table, it plays the best-known move.
    If the state is unknown (a "miss"), it falls back to a strong MCTS search.
    MODIFIED TO LOG HIT/MISS FOR ANALYSIS.
    """
    # Lazy-load the models only when they are needed for the first time
    if RED_Q_TABLE is None and board.turn == 1: load_rl_models()
    if BLUE_Q_TABLE is None and board.turn == 0: load_rl_models()
        
    state_key = board_to_numpy_state(board)
    q_table = RED_Q_TABLE if board.turn == 1 else BLUE_Q_TABLE
    
    # Get the current move number for logging purposes
    move_number = len(board.move_history) + 1
    
    # --- Q-Table Lookup (HIT) ---
    if q_table and state_key in q_table:
        raw_data = q_table[state_key]
        moves_dict = None
        
        # The Q-Table might have different formats from different training runs.
        # This block handles multiple possible structures.
        if isinstance(raw_data, dict) and 'moves' in raw_data:
            moves_dict = raw_data['moves']
        elif isinstance(raw_data, dict):
            first_key = next(iter(raw_data), None)
            if isinstance(first_key, tuple):
                moves_dict = raw_data
        
        if moves_dict:
            # Helper function to reliably extract the Q-value
            def extract_q_value(item: Tuple):
                val = item[1]
                if isinstance(val, (int, float)): return val
                if isinstance(val, dict): return val.get('q', val.get('Q', -9999))
                if isinstance(val, (list, tuple)): return val[0]
                return -9999

            # Find the move with the highest Q-value
            sorted_moves = sorted(moves_dict.items(), key=extract_q_value, reverse=True)
            
            for move_key, raw_val in sorted_moves:
                q_val = extract_q_value((None, raw_val))
                p1, p2 = None, None
                
                # Parse the move key which could be in different tuple formats
                if len(move_key) == 2 and isinstance(move_key[0], tuple): 
                    p1, p2 = move_key
                elif len(move_key) == 4: # Flattened format e.g., (x1, y1, x2, y2)
                    p1 = (move_key[0], move_key[1])
                    p2 = (move_key[2], move_key[3])
                
                if not p1 or not p2: continue

                # The Q-Table might have been trained with a different coordinate system.
                # This block attempts to match the move to the current board state.
                potential_moves = []
                # Plan A: Assume (Row, Col) from table -> Convert to (X, Y) for game
                if len(p1) == 2 and len(p2) == 2:
                    ui_from_A = (p1[1], p1[0]); ui_to_A = (p2[1], p2[0])
                    potential_moves.append( (ui_from_A, ui_to_A) )

                # Plan B: Assume (X, Y) from table -> Use directly
                ui_from_B = (p1[0], p1[1]); ui_to_B = (p2[0], p2[1])
                potential_moves.append( (ui_from_B, ui_to_B) )

                # Validate the best move found and execute if legal
                for u_from, u_to in potential_moves:
                    piece_to_move = board.piece_on(u_from)
                    if piece_to_move and piece_to_move.team == board.turn:
                        if u_to in piece_to_move.get_passable_area(board):
                            print(f"RL (Turn {board.turn}, Move #{move_number}) Hit! Q={q_val:.2f} | Move: {u_from}->{u_to}")
                            
                            # Log the successful "hit"
                            HIT_RATE_LOG.append({'move_number': move_number, 'hit': 1})
                            
                            return (u_from, u_to)
    
    # --- Fallback to MCTS (MISS) ---
    # If no valid move was found in the Q-Table, the state is "unknown".
    print(f"RL (Turn {board.turn}, Move #{move_number}) Miss! Falling back to MCTS...")
    
    # Log the "miss"
    HIT_RATE_LOG.append({'move_number': move_number, 'hit': 0})
    
    # Call a strong MCTS search as a high-performance fallback.
    return mcts_move(board, simulations_number=3000)
