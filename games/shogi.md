# 🎌 Shogi — game table

<!-- game-table
{"status":"active","turn":"b","board":[["l","n","s","g","k","g","s","n","l"],[".","r",".",".",".",".",".","b","."],["p","p","p","p","p","p","p","p","p"],[".",".",".",".",".",".",".",".","."],[".",".",".",".",".",".",".",".","."],[".",".",".",".",".",".",".",".","."],["P","P","P","P","P","P","P","P","P"],[".","B",".",".",".",".",".","R","."],["L","N","S","G","K","G","S","N","L"]],"hands":{"b":{},"w":{}},"winner":null,"last_activity":"2027-01-01T19:01:27+00:00","history":[]}
-->

🟢 **active** · Turn: **Black (sente)** · Last activity: 2027-01-01 19:01:27 UTC

<p align="center">
  <img src="boards/shogi.svg" alt="Shogi table graphic" width="660">
</p>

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

## Legal moves (30)

<details>
<summary>Show all 30 legal moves — click a move to open an issue</summary>

[`9g9f`](../../issues/new?title=shogi%7Cmove%7C9g9f) · [`8g8f`](../../issues/new?title=shogi%7Cmove%7C8g8f) · [`7g7f`](../../issues/new?title=shogi%7Cmove%7C7g7f) · [`6g6f`](../../issues/new?title=shogi%7Cmove%7C6g6f) · [`5g5f`](../../issues/new?title=shogi%7Cmove%7C5g5f) · [`4g4f`](../../issues/new?title=shogi%7Cmove%7C4g4f) · [`3g3f`](../../issues/new?title=shogi%7Cmove%7C3g3f) · [`2g2f`](../../issues/new?title=shogi%7Cmove%7C2g2f)

[`1g1f`](../../issues/new?title=shogi%7Cmove%7C1g1f) · [`2h1h`](../../issues/new?title=shogi%7Cmove%7C2h1h) · [`2h3h`](../../issues/new?title=shogi%7Cmove%7C2h3h) · [`2h4h`](../../issues/new?title=shogi%7Cmove%7C2h4h) · [`2h5h`](../../issues/new?title=shogi%7Cmove%7C2h5h) · [`2h6h`](../../issues/new?title=shogi%7Cmove%7C2h6h) · [`2h7h`](../../issues/new?title=shogi%7Cmove%7C2h7h) · [`9i9h`](../../issues/new?title=shogi%7Cmove%7C9i9h)

[`7i7h`](../../issues/new?title=shogi%7Cmove%7C7i7h) · [`7i6h`](../../issues/new?title=shogi%7Cmove%7C7i6h) · [`6i6h`](../../issues/new?title=shogi%7Cmove%7C6i6h) · [`6i5h`](../../issues/new?title=shogi%7Cmove%7C6i5h) · [`6i7h`](../../issues/new?title=shogi%7Cmove%7C6i7h) · [`5i5h`](../../issues/new?title=shogi%7Cmove%7C5i5h) · [`5i4h`](../../issues/new?title=shogi%7Cmove%7C5i4h) · [`5i6h`](../../issues/new?title=shogi%7Cmove%7C5i6h)

[`4i4h`](../../issues/new?title=shogi%7Cmove%7C4i4h) · [`4i3h`](../../issues/new?title=shogi%7Cmove%7C4i3h) · [`4i5h`](../../issues/new?title=shogi%7Cmove%7C4i5h) · [`3i3h`](../../issues/new?title=shogi%7Cmove%7C3i3h) · [`3i4h`](../../issues/new?title=shogi%7Cmove%7C3i4h) · [`1i1h`](../../issues/new?title=shogi%7Cmove%7C1i1h)

</details>

## Table rules

- **One table per game:** each game has one table file. A new table can start only after the current one ends or is reset.
- **5-day rule:** a table with no move for 5 days is reset to a fresh game.
- **One move per turn:** the table shows whose turn it is. Colours or seats alternate.

[Back to the game menu](../../README.md#-game-menu)
