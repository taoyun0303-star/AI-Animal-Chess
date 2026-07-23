"""
Piece Module
-----------
Defines the `Piece` class and its subclasses (`LionTiger`, `Mouse`).
Handles movement rules, capture logic, and special abilities (jumping over rivers).
"""

from typing import List, Tuple
# <<< MODIFIED START >>>
# Changed to relative import
from .settings import ANIMAL_NAMES, TRAP, RIVER, HOME, BOARD_ROW, BOARD_COLUMN
# <<< MODIFIED END >>>

class Piece:
    """
    Base class representing a chess piece.
    """

    def __init__(self, name: str, team: int, x: int, y: int):
        """
        Initialize a piece.
        
        Args:
            name: The name of the animal (e.g., "Lion").
            team: Team ID (0 for Blue, 1 for Red).
            x: Initial x-coordinate (0-8).
            y: Initial y-coordinate (0-6).
        """
        self._pos = (x, y)
        self.team = team
        self.name = name
        # Determine value based on the animal hierarchy (1-8)
        # Mouse=1 ... Elephant=8
        try:
            self._value = ANIMAL_NAMES.index(self.name) + 1
        except ValueError:
            self._value = 0 # Fallback
            
        self.choosen = False  # UI state: is this piece currently selected?

    @property
    def pos(self) -> Tuple[int, int]:
        return self._pos

    @pos.setter
    def pos(self, pos: Tuple[int, int]):
        self._pos = pos

    @property
    def value(self) -> int:
        return self._value

    def can_beat(self, target_piece: 'Piece') -> bool:
        """
        Determine if this piece can capture the target piece.
        
        Rules:
        1. Any piece can capture an enemy in a Trap.
        2. Rat (1) can capture Elephant (8), unless Rat is in the river.
        3. Elephant (8) cannot capture Rat (1).
        4. Otherwise, piece with value >= target.value can capture.
        
        Args:
            target_piece: The opponent's piece object.
            
        Returns:
            True if capture is valid, False otherwise.
        """
        # Rule 1: Trap logic (Defending piece is in its own team's trap)
        # Your rule description seems inverted. Let's assume ANY piece in a trap is vulnerable.
        # This implementation checks if the TARGET is in ANY trap.
        if target_piece.pos in TRAP[0] or target_piece.pos in TRAP[1]:
            # More accurately, if the target is in the opponent's trap relative to self
            if self.team == 0 and target_piece.pos in TRAP[1]: return True
            if self.team == 1 and target_piece.pos in TRAP[0]: return True


        # Rule 2: Rat vs Elephant
        if self.value == 1 and target_piece.value == 8:
            # Rat in river cannot attack Elephant on land
            if self.pos in RIVER and target_piece.pos not in RIVER:
                return False
            return True

        # Rule 3: Elephant vs Rat
        if self.value == 8 and target_piece.value == 1:
            return False

        # Rule 4: Standard Rank Comparison
        if self.value >= target_piece.value:
            return True
        
        return False

    def get_passable_area(self, board) -> List[Tuple[int, int]]:
        """
        Calculate all valid moves for this piece.
        """
        passable_area = []

        # Helper to check a single destination
        def check_move(x, y):
            pos = (x, y)
            
            # Boundary check
            if not (0 <= x < BOARD_COLUMN and 0 <= y < BOARD_ROW):
                return

            # Cannot move onto own piece or own Den
            if pos in board.pos_list[self.team] or pos == HOME[self.team]:
                return

            # Only the Mouse may enter river squares.
            if pos in RIVER and self.value != 1:
                return

            # Check target location
            target_piece = board.piece_on(pos)
            
            if target_piece:
                # Attempt to capture
                if self.can_beat(target_piece):
                    passable_area.append(pos)
            else:
                # Move to empty square
                passable_area.append(pos)
        
        # Check 4 directions: Up, Down, Left, Right
        cx, cy = self._pos
        check_move(cx, cy + 1)
        check_move(cx, cy - 1)
        check_move(cx + 1, cy)
        check_move(cx - 1, cy)

        return passable_area


class LionTiger(Piece):
    """
    Subclass for Lion (7) and Tiger (6), who can jump over rivers.
    """
    
    def get_passable_area(self, board) -> List[Tuple[int, int]]:
        """Return normal moves plus legal jumps across an adjacent river.

        A lion or tiger may jump only when the entire river segment contains no
        piece (a rat in the water blocks the jump), and may land on an empty
        square or capture a capturable opposing piece.
        """
        moves = super().get_passable_area(board)
        cx, cy = self._pos
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nx, ny = cx + dx, cy + dy
            if (nx, ny) not in RIVER:
                continue

            river_x, river_y = nx, ny
            blocked = False
            while (river_x, river_y) in RIVER:
                if board.piece_on((river_x, river_y)) is not None:
                    blocked = True
                    break
                river_x += dx
                river_y += dy

            if blocked or not (0 <= river_x < BOARD_COLUMN and 0 <= river_y < BOARD_ROW):
                continue

            landing = (river_x, river_y)
            if landing == HOME[self.team] or landing in board.pos_list[self.team]:
                continue
            target_piece = board.piece_on(landing)
            if target_piece is None or self.can_beat(target_piece):
                moves.append(landing)

        return moves


class Mouse(Piece):
    """
    Subclass for Mouse (1), who can swim in the river.
    """
    def get_passable_area(self, board) -> List[Tuple[int, int]]:
        moves = []

        def check_move(x, y):
            pos = (x, y)
            if not (0 <= x < BOARD_COLUMN and 0 <= y < BOARD_ROW): return
            if pos in board.pos_list[self.team] or pos == HOME[self.team]: return

            target_piece = board.piece_on(pos)
            if target_piece:
                # A rat may not capture across the water/land boundary.
                if (self.pos in RIVER) != (target_piece.pos in RIVER):
                    return
                
                # Normal capture rule
                if self.can_beat(target_piece):
                    moves.append(pos)
            else:
                # Can always move to empty square (including river)
                moves.append(pos)

        cx, cy = self._pos
        check_move(cx, cy + 1)
        check_move(cx, cy - 1)
        check_move(cx + 1, cy)
        check_move(cx - 1, cy)
        
        return moves
