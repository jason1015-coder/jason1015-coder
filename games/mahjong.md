# 🀄 Hong Kong Mahjong — game table

<!-- game-table
{"status":"active","turn":0,"round":1,"round_users":[],"turn_user":null,"phase":"discard","hands":[["2m","2m","5m","6m","1p","2p","3s","4s","5s","6s","E","S","N","F"],["1m","6m","1p","4p","5p","6p","1s","5s","7s","7s","8s","W","N"],["3m","4m","7m","7m","9m","2p","3p","5p","7p","2s","9s","9s","R"],["1m","1m","2m","8m","3p","4p","9p","9p","4s","5s","7s","E","B"]],"melds":[[],[],[],[]],"discards":[[],[],[],[]],"flowers":[[],["F1","F2"],[],["F5"]],"wall":["5p","1s","W","F","4p","S","N","7p","7s","7p","B","E","4p","6s","3s","W","7m","8p","E","4m","2s","6m","4s","8s","5s","8m","4s","1p","6p","6p","3s","8s","9m","F7","F","9p","F8","8s","1m","2p","8p","1s","6p","1p","B","5m","3p","8p","9m","8p","3m","2s","8m","7m","2s","R","1s","3s","3m","6s","F3","6m","3p","3m","B","F","7p","4m","5m","5p","S","R","5m","F6","9s","6s","2m","9p","N","S","F4","9s","9m","8m","R","2p","W","4m"],"seat_users":[["jason1015-coder"],[],[],[]],"last_discard":null,"winner":null,"last_activity":"2027-01-01T19:39:28+00:00","history":[]}
-->

🟢 **active** · Turn: **East (round 1)** · Last activity: 2027-01-01 19:39:28 UTC

<p align="center">
  <img src="https://raw.githubusercontent.com/jason1015-coder/jason1015-coder/main/games/boards/mahjong.svg" alt="Hong Kong Mahjong table graphic" width="980">
</p>

- Wall tiles left: **88**
- Round **1** · players in this round: nobody yet
- Phase: **discard** (turn: East)
- Flowers taken — East: — · South: `F1` `F2` · West: — · North: `F5`
- Discards — East: — · South: — · West: — · North: —
- Only the seat to move shows its hand. The board shows the wall and all discards.
- Seats — East: @jason1015-coder · South: open · West: open · North: open
- An account is bound to the seat it first looked at until this game ends. It can only play that seat. One seat can hold many accounts.

## How to play

Play with the issue title `mahjong|move|<action>`. Actions: `draw`, `discard|<tile>`, `win`, `ron`, `pung|<tile>|<discard>`, `chow|<tile>|<discard>`. Tiles: `1m`-`9m` (萬), `1p`-`9p` (筒), `1s`-`9s` (索), winds `E S W N`, dragons `R F B`. Flower tiles `F1`-`F4` (seasons 春夏秋冬) and `F5`-`F8` (flowers 梅蘭菊竹) are in the wall: when you draw one it is set aside in your flowers area and you draw a replacement tile. Turn order: East, South, West, North. **One turn per player per round:** a GitHub user who already played in the current round (one full cycle of the four seats) cannot play again until the next round. **Fan rule:** a win needs at least 3 fan. Fan comes from self-draw (1), each flower (1), all chows (1), all simples (1), each dragon pung (1), seat wind pung (1), prevailing wind pung East (1), each terminal pung (1), half flush (3), all pungs (3), seven pairs (4), full flush (7), all honors (10), thirteen orphans (13).

- Play a move (opens a pre-filled issue): [`mahjong|move|discard|5m`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=mahjong%7Cmove%7Cdiscard%7C5m)
- Any GitHub user can move. The issue title carries the move. A bot checks the move and updates this table.

## Legal moves (13)

<details>
<summary>Show all 13 legal moves — click a move to open an issue</summary>

[`discard|2m`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=mahjong%7Cmove%7Cdiscard%7C2m) · [`discard|5m`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=mahjong%7Cmove%7Cdiscard%7C5m) · [`discard|6m`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=mahjong%7Cmove%7Cdiscard%7C6m) · [`discard|1p`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=mahjong%7Cmove%7Cdiscard%7C1p) · [`discard|2p`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=mahjong%7Cmove%7Cdiscard%7C2p) · [`discard|3s`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=mahjong%7Cmove%7Cdiscard%7C3s) · [`discard|4s`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=mahjong%7Cmove%7Cdiscard%7C4s) · [`discard|5s`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=mahjong%7Cmove%7Cdiscard%7C5s)

[`discard|6s`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=mahjong%7Cmove%7Cdiscard%7C6s) · [`discard|E`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=mahjong%7Cmove%7Cdiscard%7CE) · [`discard|S`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=mahjong%7Cmove%7Cdiscard%7CS) · [`discard|N`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=mahjong%7Cmove%7Cdiscard%7CN) · [`discard|F`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=mahjong%7Cmove%7Cdiscard%7CF)

</details>

## Table rules

- **One table per game:** each game has one table file. A finished table resets to a fresh game after 5 days with no move.
- **5-day rule:** a table with no move for 5 days is reset to a fresh game.
- **One move per turn:** the table shows whose turn it is. Colours or seats alternate.
- **One turn per player per round:** the same GitHub user cannot play twice in the same round.

[Back to the game menu](https://github.com/jason1015-coder/jason1015-coder/blob/main/README.md#-game-menu)
