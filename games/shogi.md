# 🎌 Shogi — game table

<!-- game-table
{"status":"active","turn":"b","board":[["l","n","s","g","k","g","s","n","l"],[".","r",".",".",".",".",".","b","."],["p","p","p","p","p","p","p","p","p"],[".",".",".",".",".",".",".",".","."],[".",".",".",".",".",".",".",".","."],[".",".",".",".",".",".",".",".","."],["P","P","P","P","P","P","P","P","P"],[".","B",".",".",".",".",".","R","."],["L","N","S","G","K","G","S","N","L"]],"hands":{"b":{},"w":{}},"winner":null,"last_activity":"2027-01-01T18:42:52+00:00","history":[]}
-->

🟢 **active** · Turn: **Black (sente)** · Last activity: 2027-01-01 18:42:52 UTC

| | 9 | 8 | 7 | 6 | 5 | 4 | 3 | 2 | 1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **a** | l | n | s | g | k | g | s | n | l |
| **b** | · | r | · | · | · | · | · | b | · |
| **c** | p | p | p | p | p | p | p | p | p |
| **d** | · | · | · | · | · | · | · | · | · |
| **e** | · | · | · | · | · | · | · | · | · |
| **f** | · | · | · | · | · | · | · | · | · |
| **g** | P | P | P | P | P | P | P | P | P |
| **h** | · | B | · | · | · | · | · | R | · |
| **i** | L | N | S | G | K | G | S | N | L |

Hands — Black (sente): empty · White (gote): empty

## How to play

Play with the issue title `shogi|move|<from><to>`, for example `shogi|move|7g7f`. Add `+` to promote: `shogi|move|7g7f+`. Drops: `shogi|move|P*5e`. Black (sente) moves first. Same-file pawns (nifu) are blocked.

- Play a move (opens a pre-filled issue): [`shogi|move|7g7f`](../../issues/new?title=shogi%7Cmove%7C7g7f)
- Any GitHub user can move. The issue title carries the move. A bot checks the move and updates this table.

## Table rules

- **5-day rule:** a table with no move for 5 days is removed. The next move must start a new table.
- **One move per turn:** the table shows whose turn it is. Colours or seats alternate.

[Back to the game menu](../../README.md#-game-menu)
