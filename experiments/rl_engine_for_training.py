"""
RL Training Environment (RLEngine)
----------------------------------
A simplified, high-performance simulation environment for training RL agents.
It uses a numpy array for the board state to maximize speed. This engine is
designed for training only and is separate from the main game's `Board` class.
"""

import numpy as np
from typing import List, Tuple, Optional

# --- FIX: Ensure the path allows importing from the parent 'animalchess' dir ---
import sys
import os
# This structure assumes the script is run from the project root (animalchess-master)
# or the path is correctly configured.
# A more robust solution for execution from anywhere:
try:
    from animalchess.settings import RIVER, TRAP, HOME
except ImportError:
    # Fallback for direct execution within experiments/
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_dir)
    sys.path.insert(0, project_root)
    from animalchess.settings import RIVER, TRAP, HOME

# ===========================
# CONSTANTS
# ===========================
ROWS = 7
COLS = 9
TEAM_BLUE = 0  # Represents Blue, uses negative piece values
TEAM_RED = 1   # Represents Red, uses positive piece values

class RLEngine:
    """
    A lightweight Animal Chess environment optimized for RL training.
    """
    def __init__(self):
        self.river_set = set(RIVER)
        self.trap_blue = set(TRAP[0]) 
        self.trap_red = set(TRAP[1])  
        self.home_blue = HOME[0] # (8, 3) for Blue's Den
        self.home_red = HOME[1]  # (0, 3) for Red's Den
        
        self.board = np.zeros((ROWS, COLS), dtype=int)
        self.turn = TEAM_RED 
        self.steps = 0
        self.max_steps = 200 

    def reset(self) -> bytes:
        """
        Resets the board to the initial state for a new episode.
        
        Returns:
            The initial board state as a bytes string.
        """
        self.board.fill(0)
        self.turn = TEAM_RED
        self.steps = 0
        
        # Piece values: 1(Mouse) to 8(Elephant)
        red_pieces = [
            (0, 0, 7), (0, 6, 6), (1, 1, 4), (1, 5, 5), (2, 0, 8), 
            (2, 2, 3), (2, 4, 2), (2, 6, 1)
        ]
        blue_pieces = [
            (8, 6, -7), (8, 0, -6), (7, 5, -4), (7, 1, -5), (6, 6, -8), 
            (6, 4, -3), (6, 2, -2), (6, 0, -1)
        ]
        
        for x, y, val in red_pieces:
            self.board[y, x] = val
        for x, y, val in blue_pieces:
            self.board[y, x] = val
            
        return self.get_state_str()

    def get_state_str(self) -> bytes:
        """Returns the current board state as a hashable bytes string."""
        return self.board.tobytes()

    def is_valid_pos(self, r: int, c: int) -> bool:
        """Checks if a position (row, col) is within board boundaries."""
        return 0 <= r < ROWS and 0 <= c < COLS

    def get_legal_moves(self) -> List[Tuple[Tuple[int, int], Tuple[int, int]]]:
        """Generates all legal moves for the current player."""
        moves = []
        current_sign = 1 if self.turn == TEAM_RED else -1
        
        for r in range(ROWS):
            for c in range(COLS):
                piece = self.board[r, c]
                if piece * current_sign > 0: # Check if the piece belongs to the current player
                    rank = abs(piece)
                    moves.extend(self._get_piece_moves(r, c, rank, current_sign))
        return moves

    def _get_piece_moves(self, r: int, c: int, rank: int, sign: int) -> List[tuple]:
        """Helper to get moves for a single piece."""
        moves = []
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)] # Up, Down, Left, Right
        
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if not self.is_valid_pos(nr, nc): continue
            
            # Prevent moving into own den
            if (sign == 1 and (nc, nr) == self.home_red) or \
               (sign == -1 and (nc, nr) == self.home_blue):
                continue
            
            target = self.board[nr, nc]
            # Prevent capturing own piece
            if target * sign > 0: continue
                
            # River Logic
            if (nc, nr) in self.river_set:
                if rank == 1: # Mouse can swim
                    moves.append(((r, c), (nr, nc)))
                elif rank in [6, 7]: # Lion/Tiger can jump
                    self._check_jump(moves, r, c, dr, dc, rank, sign)
                continue 
            
            # Land Logic
            if target == 0: # Move to empty square
                moves.append(((r, c), (nr, nc)))
            else: # Capture enemy piece
                if self._can_capture(rank, target, (c, r), (nc, nr)):
                    moves.append(((r, c), (nr, nc)))     
        return moves

    def _can_capture(self, rank: int, target: int, pos_from: tuple, pos_to: tuple) -> bool:
        """Determines if a capture is legal."""
        enemy_rank = abs(target)
        
        # Check if enemy is in a trap
        is_enemy_in_trap = (target > 0 and pos_to in self.trap_red) or \
                           (target < 0 and pos_to in self.trap_blue)
        if is_enemy_in_trap:
            return True
        
        # Special capture rules
        if rank == 1 and enemy_rank == 8: # Mouse captures Elephant
            # Mouse cannot attack from water to land
            return pos_from not in self.river_set
        elif rank == 8 and enemy_rank == 1: # Elephant cannot capture Mouse
            return False
        
        # Standard capture rule
        return rank >= enemy_rank

    def _check_jump(self, moves: list, r: int, c: int, dr: int, dc: int, rank: int, sign: int):
        """Helper for Lion/Tiger river jump logic."""
        nr, nc = r + dr, c + dc
        # Traverse the river
        while (nc, nr) in self.river_set:
            if self.board[nr, nc] != 0: return # Path blocked by a Mouse
            nr += dr
            nc += dc
            
        if not self.is_valid_pos(nr, nc): return
        
        target = self.board[nr, nc]
        # Can land on empty square or capture an enemy of lower/equal rank
        if target * sign <= 0 and rank >= abs(target): 
            moves.append(((r, c), (nr, nc)))

    def step(self, move: tuple) -> Tuple[bytes, float, bool, Optional[int]]:
        """
        Executes a move and returns the new state, reward, and done status.
        """
        if move is None: # Handle case where no move is possible
             return self.get_state_str(), -1000, True, 1-self.turn

        (fr, fc), (tr, tc) = move
        piece = self.board[fr, fc]
        target = self.board[tr, tc]
        
        # --- REWARD ENGINEERING ---
        reward = -0.1  # Small penalty for each move to encourage shorter games.
        
        # 1. Positional Reward: Encourage moving towards enemy den
        target_den_pos = self.home_blue if self.turn == TEAM_RED else self.home_red
        old_dist = abs(fc - target_den_pos[0]) + abs(fr - target_den_pos[1])
        new_dist = abs(tc - target_den_pos[0]) + abs(tr - target_den_pos[1])
        if new_dist < old_dist: 
            reward += 1.0
        
        # 2. Capture Reward: Based on the value of the captured piece
        if target != 0:
            reward += abs(target) * 10
            if abs(target) == 8: reward += 20 # Extra reward for capturing Elephant

        # --- Update Board State ---
        self.board[tr, tc] = piece
        self.board[fr, fc] = 0
        self.steps += 1
        
        # --- Check for Terminal State ---
        done = False
        winner = None
        
        # 3. Winning Reward
        if (self.turn == TEAM_RED and (tc, tr) == self.home_blue) or \
           (self.turn == TEAM_BLUE and (tc, tr) == self.home_red):
            reward += 1000; done = True; winner = self.turn
        elif not np.any(self.board < 0): # Blue team eliminated
            reward += 1000; done = True; winner = TEAM_RED
        elif not np.any(self.board > 0): # Red team eliminated
            reward += 1000; done = True; winner = TEAM_BLUE

        # 4. Draw Penalty
        if not done and self.steps >= self.max_steps:
            done = True; winner = None; reward -= 50 

        # Switch turn
        self.turn = TEAM_BLUE if self.turn == TEAM_RED else TEAM_RED
        
        return self.get_state_str(), reward, done, winner

if __name__ == "__main__":
    # A simple self-check to verify board setup
    env = RLEngine()
    env.reset()
    print(f"RL Engine Check: {ROWS}x{COLS} board")
    # Red Lion should be at (0,0) -> board[0,0] = 7
    print(f"Red Lion at (0,0): {env.board[0, 0]}")
    # Blue Lion should be at (8,6) -> board[6,8] = -7
    print(f"Blue Lion at (8,6): {env.board[6, 8]}")