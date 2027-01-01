# 🔴 Four-player chess — game table

<!-- game-table
{"status":"active","turn":"r","board":[[".",".",".","yR","yN","yB","yK","yQ","yB","yN","yR",".",".","."],[".",".",".","yP","yP","yP","yP","yP","yP","yP","yP",".",".","."],[".",".",".",".",".",".",".",".",".",".",".",".",".","."],["bR","bP",".",".",".",".",".",".",".",".",".",".","gP","gR"],["bN","bP",".",".",".",".",".",".",".",".",".",".","gP","gN"],["bB","bP",".",".",".",".",".",".",".",".",".",".","gP","gB"],["bK","bP",".",".",".",".",".",".",".",".",".",".","gP","gK"],["bQ","bP",".",".",".",".",".",".",".",".",".",".","gP","gQ"],["bB","bP",".",".",".",".",".",".",".",".",".",".","gP","gB"],["bN","bP",".",".",".",".",".",".",".",".",".",".","gP","gN"],["bR","bP",".",".",".",".",".",".",".",".",".",".","gP","gR"],[".",".",".",".",".",".",".",".",".",".",".",".",".","."],[".",".",".","rP","rP","rP","rP","rP","rP","rP","rP",".",".","."],[".",".",".","rR","rN","rB","rQ","rK","rB","rN","rR",".",".","."]],"alive":["r","b","y","g"],"winner":null,"last_activity":"2027-01-01T18:42:52+00:00","history":[]}
-->

🟢 **active** · Turn: **Red** · Last activity: 2027-01-01 18:42:52 UTC

| | a | b | c | d | e | f | g | h | i | j | k | l | m | n |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **14** | · | · | · | yR | yN | yB | yK | yQ | yB | yN | yR | · | · | · |
| **13** | · | · | · | yP | yP | yP | yP | yP | yP | yP | yP | · | · | · |
| **12** | · | · | · | · | · | · | · | · | · | · | · | · | · | · |
| **11** | bR | bP | · | · | · | · | · | · | · | · | · | · | gP | gR |
| **10** | bN | bP | · | · | · | · | · | · | · | · | · | · | gP | gN |
| **9** | bB | bP | · | · | · | · | · | · | · | · | · | · | gP | gB |
| **8** | bK | bP | · | · | · | · | · | · | · | · | · | · | gP | gK |
| **7** | bQ | bP | · | · | · | · | · | · | · | · | · | · | gP | gQ |
| **6** | bB | bP | · | · | · | · | · | · | · | · | · | · | gP | gB |
| **5** | bN | bP | · | · | · | · | · | · | · | · | · | · | gP | gN |
| **4** | bR | bP | · | · | · | · | · | · | · | · | · | · | gP | gR |
| **3** | · | · | · | · | · | · | · | · | · | · | · | · | · | · |
| **2** | · | · | · | rP | rP | rP | rP | rP | rP | rP | rP | · | · | · |
| **1** | · | · | · | rR | rN | rB | rQ | rK | rB | rN | rR | · | · | · |

Cells are two letters: colour (r/b/y/g) + piece (K Q R B N P). Alive: Red, Blue, Yellow, Green.

## How to play

Play with the issue title `four-player-chess|move|<from><to>`, for example `four-player-chess|move|d2d4` (files a-n, ranks 1-14). Turn order: Red, Blue, Yellow, Green. Red starts. No castling or en passant. A player with no legal move is out. The last player left wins.

- Play a move (opens a pre-filled issue): [`four-player-chess|move|d2d4`](../../issues/new?title=four-player-chess%7Cmove%7Cd2d4)
- Any GitHub user can move. The issue title carries the move. A bot checks the move and updates this table.

## Table rules

- **5-day rule:** a table with no move for 5 days is removed. The next move must start a new table.
- **One move per turn:** the table shows whose turn it is. Colours or seats alternate.

[Back to the game menu](../../README.md#-game-menu)
