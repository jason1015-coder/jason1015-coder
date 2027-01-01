
# 👋 Hey, I'm Jason <img src="https://komarev.com/ghpvc/?username=jason1015-coder&color=58A6FF&style=flat-square&label=Profile+Views" alt="Profile Views" align="right"/>
<div align="center">

  ![Typing SVG](https://readme-typing-svg.demolab.com?font=Fira+Code&size=22&duration=3000&pause=1000&color=58A6FF&center=true&vCenter=true&width=600&lines=Hobby+Developer+%7C+Builder;Turning+ideas+into+working+code;Always+shipping+something+new)

</div>

---

## 🎮 Game Menu

<p align="center">
  <img src="./game-menu.svg" alt="A game menu that slides between three screens: continuing games, leaderboards, and the seven open tables" width="720">
</p>

Seven tables are live, one markdown file each, and only one table per game. Every table has an SVG board graphic. Play a move by opening a GitHub issue with a title like `chess|move|e2e4`, or click a legal-move link on the table page. A bot checks the move, updates the board graphic and table file, and closes the issue. Any GitHub user can play.

| Game | Table | Start a new table | Move example |
| :--- | :--- | :--- | :--- |
| ⚫ **Go** | [games/go.md](games/go.md) | [`go\|new`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=go%7Cnew) | `go\|move\|D4` or `go\|move\|pass` |
| 🀄 **Xiangqi** | [games/xiangqi.md](games/xiangqi.md) | [`xiangqi\|new`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=xiangqi%7Cnew) | `xiangqi\|move\|h2e2` |
| ♟️ **Chess** | [games/chess.md](games/chess.md) | [`chess\|new`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=chess%7Cnew) | `chess\|move\|e2e4` |
| 🎌 **Shogi** | [games/shogi.md](games/shogi.md) | [`shogi\|new`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=shogi%7Cnew) | `shogi\|move\|7g7f`, drop `shogi\|move\|P*5e` |
| ⚪ **Checkers** | [games/checkers.md](games/checkers.md) | [`checkers\|new`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=checkers%7Cnew) | `checkers\|move\|c3d4` |
| 🔴 **Four-player chess** | [games/four-player-chess.md](games/four-player-chess.md) | [`four-player-chess\|new`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=four-player-chess%7Cnew) | `four-player-chess\|move\|d2d4` |
| 🀄 **Hong Kong Mahjong** | [games/mahjong.md](games/mahjong.md) | [`mahjong\|new`](https://github.com/jason1015-coder/jason1015-coder/issues/new?title=mahjong%7Cnew) | `mahjong\|move\|discard\|5m` |

**Rules of the tables**

- **Play via issues.** Click any legal-move link on a table page, or open an issue with the title `<game>|move|<move>`. The bot replies on the issue and closes it.
- **One table per game.** Each game has one table file. `<game>|new` works only when the table is finished.
- **5-day rule.** A table with no move for 5 days is reset to a fresh game.
- **One turn at a time.** Colours or seats alternate. The table shows whose turn it is.
- **Mahjong round rule.** Hong Kong Mahjong allows one turn per player per round. A GitHub user who has already played in the current round (one full cycle of East, South, West, North) cannot play again until the next round.
- **Mahjong flowers.** The 8 flower tiles (4 seasons and 4 flowers) are in the wall. A drawn flower is set aside and you draw a replacement tile.
- **Mahjong fan rule.** A win needs at least 3 fan. Fan comes from self-draw, flowers, pungs, chows, flushes and special hands.
- **Four-player chess.** Turn order is Red, Blue, Yellow, Green. A player with no legal move is out. The last player left wins.

**How it works**

- `games/engine.py` reads the issue title, checks the move with the rules in `games/rules/`, and rewrites the table markdown.
- `.github/workflows/game-tables.yml` runs on new issues and once a day. It replies on the issue, commits the changed tables, and runs `python3 -m unittest games.test_games`.
- Each table stores its state in an HTML comment at the top of its markdown file, and its SVG graphic in `games/boards/`.

---

## 🧑‍💻 About Me

I'm a **hobby developer** who codes because I genuinely enjoy it. Day job is one thing — nights and weekends are for building, refining, and solving interesting problems.

- 🌱 Currently creating tools that is personal to myself
- ⚡ Fun fact: I still read the docs first… most of the time

---
## 🚀 Projects

**Status key:** 🟢 daily driver · 🔵 frequently used · 🟡 sometimes used · 🟠 rarely used · 🔴 not ready · 🎮 only for fun · 🐕 dogfooding · 🩶 not a tool . / retired

| Project | Status | Replaces / aims to replace |
| :--- | :---: | :--- |
| [**weather-ext**](https://github.com/jason1015-coder-web-tools/weather-ext) | / (browser changed) | Weather apps, weather.com tabs, ad-heavy weather extensions |
| [**audio-pitch-converter**](https://github.com/jason1015-coder-web-tools/audio-pitch-converter) | / (browser changed) | Audacity pitch-shifting, 432Hz converter sites, paid retune plugins |
| [**quick-note-ext**](https://github.com/jason1015-coder-web-tools/quick-note-ext) | / (browser changed) | Google Keep / Notion quick-capture, sticky-note extensions |
| [**manager-ext**](https://github.com/jason1015-coder-web-tools/manager-ext) | / (browser changed) | Digging through `chrome://extensions`, "extension manager" store extensions |
| [**press**](https://github.com/press-lang/press) | 🔵 🐕 (frequently used + dogfooding) | writing glue code between programming languages |
| [**scriptura**](https://github.com/jason1015-coder/scriptura) | 🔴 | VS Code / Cursor / JetBrains IDEs |
| [**scriptura lite**](https://github.com/jason1015-coder-dev-tool/scipturalite) | 🟢 | lightweight editors like notepad |
| [**gitpusher**](https://github.com/jason1015-coder-dev-tool/gitpusher) | 🔵 | typing `git add`, `git commit` and `git push` by hand |
| [**website**](https://github.com/jason1015-coder/website) | 🩶 | Linktree, template portfolio sites |
| [**particle-game**](https://github.com/jason1015-coder/particle-game) | 🎮 | other turn-based browser board games |
| [**Project-metropolis** ](https://github.com/jason1015-coder/project-metropolis) | 🩶 | other boring display pages |
| [the game menu at **my profile** ](https://github.com/jason1015-coder/jason1015-coder) | 🩶 | other boring display pages |


> 🍴 Forked work is not listed above because it is not built from scratch here.

---

<details>
  <summary>📖 Random Dev Joke (Click me!)</summary>
  
```
A programmer’s wife tells him:
“Go to the store and buy a loaf of bread. If they have eggs, buy a dozen.”
He comes home with 12 loaves of bread.
```
