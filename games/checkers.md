# ⚪ Checkers — game table

<!-- game-table
{"status":"active","turn":"w","board":[[".","b",".","b",".","b",".","b"],["b",".","b",".","b",".","b","."],[".","b",".","b",".","b",".","b"],[".",".",".",".",".",".",".","."],[".",".",".",".",".",".",".","."],["w",".","w",".","w",".","w","."],[".","w",".","w",".","w",".","w"],["w",".","w",".","w",".","w","."]],"winner":null,"last_activity":"2027-01-01T19:01:27+00:00","history":[]}
-->

🟢 **active** · Turn: **White** · Last activity: 2027-01-01 19:01:27 UTC

<p align="center">
  <img src="boards/checkers.svg" alt="Checkers table graphic" width="640">
</p>

| | a | b | c | d | e | f | g | h |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **8** | · | ● | · | ● | · | ● | · | ● |
| **7** | ● | · | ● | · | ● | · | ● | · |
| **6** | · | ● | · | ● | · | ● | · | ● |
| **5** | · | · | · | · | · | · | · | · |
| **4** | · | · | · | · | · | · | · | · |
| **3** | ○ | · | ○ | · | ○ | · | ○ | · |
| **2** | · | ○ | · | ○ | · | ○ | · | ○ |
| **1** | ○ | · | ○ | · | ○ | · | ○ | · |

White: ○ (king ◎) · Black: ● (king ◉)

## How to play

Play with the issue title `checkers|move|<from><to>`, for example `checkers|move|c3d4`. Multi-jumps: `checkers|move|c3e5g7`. Captures are forced. White moves first.

- Play a move (opens a pre-filled issue): [`checkers|move|c3d4`](../../issues/new?title=checkers%7Cmove%7Cc3d4)
- Any GitHub user can move. The issue title carries the move. A bot checks the move and updates this table.

## Legal moves (7)

<details>
<summary>Show all 7 legal moves — click a move to open an issue</summary>

[`a3b4`](../../issues/new?title=checkers%7Cmove%7Ca3b4) · [`c3b4`](../../issues/new?title=checkers%7Cmove%7Cc3b4) · [`c3d4`](../../issues/new?title=checkers%7Cmove%7Cc3d4) · [`e3d4`](../../issues/new?title=checkers%7Cmove%7Ce3d4) · [`e3f4`](../../issues/new?title=checkers%7Cmove%7Ce3f4) · [`g3f4`](../../issues/new?title=checkers%7Cmove%7Cg3f4) · [`g3h4`](../../issues/new?title=checkers%7Cmove%7Cg3h4)

</details>

## Table rules

- **One table per game:** each game has one table file. A new table can start only after the current one ends or is reset.
- **5-day rule:** a table with no move for 5 days is reset to a fresh game.
- **One move per turn:** the table shows whose turn it is. Colours or seats alternate.

[Back to the game menu](../../README.md#-game-menu)
