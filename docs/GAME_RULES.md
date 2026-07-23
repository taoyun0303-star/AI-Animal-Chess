# Animal Chess Rules

## Objective

Win by moving one of your pieces into the opponent's den, capturing every opposing piece, or leaving the opponent with no legal move.

Red moves first. A game is declared a draw after 200 moves in the application.

## Piece Ranks

From lowest to highest, the ranks are: Rat, Cat, Dog, Wolf, Panther, Tiger, Lion, and Elephant. A piece normally captures an opposing piece of equal or lower rank.

Two exceptions apply:

- The Rat may capture the Elephant when the Rat is on land.
- The Elephant may never capture the Rat.

## Terrain

- **River:** only the Rat may enter river squares.
- **Lion and Tiger jump:** a Lion or Tiger adjacent to a river may jump to the first land square on the far side. Any piece in the river, including a Rat, blocks the jump.
- **Traps:** a piece standing in an opposing trap loses its normal rank protection and can be captured by any opposing piece.
- **Dens:** a player may not enter their own den. Entering the opponent's den wins immediately.

## Capture Restriction Around Water

A Rat cannot capture a piece across the boundary between water and land. In particular, a Rat in the river cannot capture a land piece, and a land Rat cannot capture a Rat in the river.

## Application Controls

- Click a piece and then a highlighted square to move.
- Press `F1` to open the in-game reference panel.
- Press `U` to undo the most recent completed Human-vs-AI round.
