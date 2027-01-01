# 🀄 Hong Kong Mahjong — game table

<!-- game-table
{"status":"active","turn":0,"round":1,"round_users":[],"turn_user":null,"phase":"discard","hands":[["3m","4m","9m","2p","3p","6p","7p","2s","3s","4s","8s","8s","9s","W"],["7m","8m","1p","1p","6p","8p","8p","2s","5s","6s","7s","8s","R"],["3m","4m","5m","8m","4p","5p","8p","9p","3s","R","F","F","B"],["4m","5m","6m","6m","2p","6p","7p","7p","9p","3s","6s","W","B"]],"melds":[[],[],[],[]],"discards":[[],[],[],[]],"wall":["5p","1m","1s","4s","6s","9m","B","1s","2m","2s","5p","S","7p","R","8p","6s","2m","7m","N","S","5m","7s","9m","8m","R","W","W","E","1m","4p","9p","3p","2m","7s","8m","B","N","5s","E","3m","9s","5p","2p","7m","4s","7s","5m","4m","9s","9m","2s","1p","8s","4s","6m","1s","9s","E","5s","1m","F","1m","3p","4p","S","1s","3m","9p","N","E","6p","4p","7m","3p","3s","1p","2m","5s","S","F","2p","6m","N"],"last_discard":null,"winner":null,"last_activity":"2027-01-01T19:01:27+00:00","history":[]}
-->

🟢 **active** · Turn: **East (round 1)** · Last activity: 2027-01-01 19:01:27 UTC

<p align="center">
  <img src="boards/mahjong.svg" alt="Hong Kong Mahjong table graphic" width="840">
</p>

| Seat | Hand | Melds | Discards |
| --- | --- | --- | --- |
| **East ▶** | `3m` `4m` `9m` `2p` `3p` `6p` `7p` `2s` `3s` `4s` `8s` `8s` `9s` `W` | — | — |
| **South** | `7m` `8m` `1p` `1p` `6p` `8p` `8p` `2s` `5s` `6s` `7s` `8s` `R` | — | — |
| **West** | `3m` `4m` `5m` `8m` `4p` `5p` `8p` `9p` `3s` `R` `F` `F` `B` | — | — |
| **North** | `4m` `5m` `6m` `6m` `2p` `6p` `7p` `7p` `9p` `3s` `6s` `W` `B` | — | — |

- Wall tiles left: **83**
- Round **1** · players in this round: nobody yet
- Phase: **discard** (turn: East)

## How to play

Play with the issue title `mahjong|move|<action>`. Actions: `draw`, `discard|<tile>`, `win`, `ron`, `pung|<tile>|<discard>`, `chow|<tile>|<discard>`. Tiles: `1m`-`9m` (萬), `1p`-`9p` (筒), `1s`-`9s` (索), winds `E S W N`, dragons `R F B`. Turn order: East, South, West, North. **One turn per player per round:** a GitHub user who already played in the current round (one full cycle of the four seats) cannot play again until the next round.

- Play a move (opens a pre-filled issue): [`mahjong|move|discard|5m`](../../issues/new?title=mahjong%7Cmove%7Cdiscard%7C5m)
- Any GitHub user can move. The issue title carries the move. A bot checks the move and updates this table.

## Legal moves (13)

<details>
<summary>Show all 13 legal moves — click a move to open an issue</summary>

[`discard|3m`](../../issues/new?title=mahjong%7Cmove%7Cdiscard%7C3m) · [`discard|4m`](../../issues/new?title=mahjong%7Cmove%7Cdiscard%7C4m) · [`discard|9m`](../../issues/new?title=mahjong%7Cmove%7Cdiscard%7C9m) · [`discard|2p`](../../issues/new?title=mahjong%7Cmove%7Cdiscard%7C2p) · [`discard|3p`](../../issues/new?title=mahjong%7Cmove%7Cdiscard%7C3p) · [`discard|6p`](../../issues/new?title=mahjong%7Cmove%7Cdiscard%7C6p) · [`discard|7p`](../../issues/new?title=mahjong%7Cmove%7Cdiscard%7C7p) · [`discard|2s`](../../issues/new?title=mahjong%7Cmove%7Cdiscard%7C2s)

[`discard|3s`](../../issues/new?title=mahjong%7Cmove%7Cdiscard%7C3s) · [`discard|4s`](../../issues/new?title=mahjong%7Cmove%7Cdiscard%7C4s) · [`discard|8s`](../../issues/new?title=mahjong%7Cmove%7Cdiscard%7C8s) · [`discard|9s`](../../issues/new?title=mahjong%7Cmove%7Cdiscard%7C9s) · [`discard|W`](../../issues/new?title=mahjong%7Cmove%7Cdiscard%7CW)

</details>

## Table rules

- **One table per game:** each game has one table file. A new table can start only after the current one ends or is reset.
- **5-day rule:** a table with no move for 5 days is reset to a fresh game.
- **One move per turn:** the table shows whose turn it is. Colours or seats alternate.
- **One turn per player per round:** the same GitHub user cannot play twice in the same round.

[Back to the game menu](../../README.md#-game-menu)
