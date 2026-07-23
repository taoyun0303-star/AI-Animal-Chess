"""
Game Logic Module: Board
------------------------
Encapsulates the core rules of Animal Chess (Dou Shou Qi).
Handles piece movement, capture logic, special terrain effects (River, Trap, Den),
and victory condition checks.

Implements the reversible `make_move` / `undo_move` mechanism for AI optimization.
"""

from typing import List, Dict, Tuple, Optional
# <<< MODIFIED START >>>
# All imports are now confirmed relative
from .settings import BOARD_COLUMN, BOARD_ROW, HOME
from . import piece
# <<< MODIFIED END >>>

class Board:
    """
    Represents the 9x7 game board.
    Stores piece locations and handles movement logic.
    """

    def __init__(self, width: int = BOARD_COLUMN, height: int = BOARD_ROW):
        """
        Initialize the board.
        
        Args:
            width: Board width (columns).
            height: Board height (rows).
        """
        self.width = width
        self.height = height
        # pos_list stores pieces for each team:
        # index 0 -> Team Blue (dict {pos: Piece})
        # index 1 -> Team Red (dict {pos: Piece})
        
        # <<< MODIFIED START >>>
        # Corrected Type Hint: Added 'piece.' prefix
        self.pos_list: List[Dict[Tuple[int, int], piece.Piece]] = [{}, {}]
        self._piece_picked: Optional[piece.Piece] = None
        # <<< MODIFIED END >>>
        
        self.turn = 1  # 1 for Red (starts first), 0 for Blue
        self.click_pos: List[Tuple[int, int]] = []
        self.winner: Optional[int] = None
        # History is also used by the AI to undo simulated moves and by the UI
        # to calculate the completed turn count.
        self.move_history: List[dict] = []

    @property
    def piece_picked(self) -> Optional[piece.Piece]: # Corrected Type Hint
        return self._piece_picked

    @piece_picked.setter
    def piece_picked(self, piece: Optional[piece.Piece]): # Corrected Type Hint
        if self._piece_picked:
            self._piece_picked.choosen = False
        self._piece_picked = piece
        if self._piece_picked:
            self._piece_picked.choosen = True

    @property
    def move_count(self) -> int:
        """Return the number of completed moves in the current game."""
        return len(self.move_history)

    def check_winner(self) -> Optional[int]: # Simplified signature
        """
        Check if the game has ended.
        
        Winning conditions:
        1. Opponent's Den is occupied.
        2. Opponent has no pieces left.
        3. The player whose turn it is has no legal move.
        
        Returns:
            0 (Blue wins), 1 (Red wins), or None (Game continues).
        """
        # Condition 1: Den Occupation
        if HOME[1] in self.pos_list[0].keys():
            return 0  # Blue pieces in Red's Den -> Blue wins
        if HOME[0] in self.pos_list[1].keys():
            return 1  # Red pieces in Blue's Den -> Red wins
            
        # Condition 2: Elimination
        if not self.pos_list[1]:  # Red has no pieces
            return 0  # Blue wins
        if not self.pos_list[0]:  # Blue has no pieces
            return 1  # Red wins

        # Condition 3: Stalemate.  The player unable to move loses.
        if not self.has_legal_moves(self.turn):
            return 1 - self.turn
        
        return None

    def move(self, piece_to_move: piece.Piece, target_pos: Tuple[int, int]): # Corrected Type Hint
        """
        Execute a move on the board.
        
        Args:
            piece_to_move: The piece to move.
            target_pos: The destination coordinates (x, y).
        """
        from_pos = piece_to_move.pos
        
        # Remove piece from old position
        self.pos_list[piece_to_move.team].pop(from_pos, None)
        
        # Update piece position
        piece_to_move.pos = target_pos
        self.pos_list[piece_to_move.team][target_pos] = piece_to_move

        # Handle capture
        captured_piece = self.pos_list[1 - piece_to_move.team].pop(target_pos, None)
        
        record = {
            "from_pos": from_pos,
            "target_pos": target_pos,
            "move_piece": piece_to_move,
            "captured_piece": captured_piece,
            "previous_turn": self.turn
        }
        self.move_history.append(record) # Use move_history for permanent log
        
        # Switch turn
        self.turn = 1 - self.turn

    def undo_move(self):
        """
        Revert the last move (Optimization for AI search).
        """
        if not self.move_history:
            return
            
        last_move = self.move_history.pop()
        from_pos = last_move["from_pos"]
        # target_pos = last_move["target_pos"] # Not needed for undo
        move_piece = last_move["move_piece"]
        captured_piece = last_move["captured_piece"]

        # Revert moving piece
        self.pos_list[move_piece.team].pop(move_piece.pos, None)
        self.pos_list[move_piece.team][from_pos] = move_piece
        move_piece.pos = from_pos

        # Restore captured piece (if any)
        if captured_piece:
            self.pos_list[captured_piece.team][captured_piece.pos] = captured_piece

        # Revert turn
        self.turn = last_move["previous_turn"]

    def reponse_click(self):
        """
        Handle mouse click events for human players.
        """
        if self.click_pos:
            pos = self.click_pos.pop()
            
            # Case 1: No piece selected -> Select a piece
            if not self.piece_picked:
                current_player_pieces_pos = self.pos_list[self.turn].keys()
                if pos in current_player_pieces_pos:
                    self.piece_picked = self.piece_on(pos)
            # Case 2: Piece selected -> Move or Re-select
            else:
                if pos in self.piece_picked.get_passable_area(self):
                    self.move(self.piece_picked, pos)
                    self.piece_picked = None
                elif pos == self.piece_picked.pos:
                    self.piece_picked = None  # Deselect
                elif pos in self.pos_list[self.turn].keys():
                    self.piece_picked = self.piece_on(pos)  # Switch selection

    def all_pos(self) -> Tuple[List[Tuple[int, int]], List[Tuple[int, int]], List[Tuple[int, int]]]:
        """
        Get all occupied positions.
        Returns: (Team0_Pos, Team1_Pos, All_Pos)
        """
        team0_pos = list(self.pos_list[0].keys())
        team1_pos = list(self.pos_list[1].keys())
        return team0_pos, team1_pos, team0_pos + team1_pos

    def all_pieces(self) -> Tuple[List[piece.Piece], List[piece.Piece], List[piece.Piece]]: # Corrected Type Hint
        """
        Get all piece objects.
        Returns: (Team0_Pieces, Team1_Pieces, All_Pieces)
        """
        team0_pieces = list(self.pos_list[0].values())
        team1_pieces = list(self.pos_list[1].values())
        return team0_pieces, team1_pieces, team0_pieces + team1_pieces

    def piece_on(self, pos: Tuple[int, int]) -> Optional[piece.Piece]: # Corrected Type Hint
        """
        Get the piece at a specific coordinate.
        """
        if pos in self.pos_list[0]:
            return self.pos_list[0][pos]
        elif pos in self.pos_list[1]:
            return self.pos_list[1][pos]
        else:
            return None

    def get_next_steps(self, turn: int) -> List[Tuple[Tuple[int, int], Tuple[int, int]]]:
        """
        Generate all valid moves for the current turn.
        Format: [((from_x, from_y), (to_x, to_y)), ...]
        """
        next_steps = []
        for p in self.all_pieces()[turn]:
            destinations = p.get_passable_area(self)
            for dest in destinations:
                next_steps.append((p.pos, dest))
        return next_steps

    def has_legal_moves(self, team: int) -> bool:
        """Return whether ``team`` has at least one legal move."""
        return bool(self.get_next_steps(team))

    def add_piece(self, p: piece.Piece): # Corrected Type Hint
        """ Add a piece to the board during initialization. """
        self.pos_list[p.team][p.pos] = p
