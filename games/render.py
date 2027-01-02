"""Markdown rendering for the seven game tables."""

import os
from urllib.parse import quote

from . import INFO, svg
from .rules import GAMES

FP_COLORS = {"r": "Red", "b": "Blue", "y": "Yellow", "g": "Green"}
DEFAULT_REPO = "jason1015-coder/jason1015-coder"
DEFAULT_BRANCH = "main"


def repo():
    return os.environ.get("GITHUB_REPOSITORY") or DEFAULT_REPO


def branch():
    return os.environ.get("GAME_TABLE_BRANCH") or DEFAULT_BRANCH


def new_issue_url(title):
    """Absolute GitHub URL that opens a new issue with the title filled in."""
    return f"https://github.com/{repo()}/issues/new?title={quote(title)}"


def blob_url(path):
    return f"https://github.com/{repo()}/blob/{branch()}/{path}"


def boards_url(stem):
    return f"https://raw.githubusercontent.com/{repo()}/{branch()}/games/boards/{stem}.svg"


def _mahjong_body(state, author_line):
    seats = ["East", "South", "West", "North"]
    lines = []
    lines.append(f"- Wall tiles left: **{len(state['wall'])}**")
    lines.append(f"- Round **{state['round']}** · players in this round: " + (", ".join("@" + u for u in state["round_users"]) or "nobody yet"))
    if state["last_discard"]:
        lines.append(f"- Last discard: `{state['last_discard']['tile']}` by {seats[state['last_discard']['by']]}")
    lines.append(f"- Phase: **{state['phase']}** (turn: {seats[state['turn']]})")
    flowers = state.get("flowers") or [[], [], [], []]
    if any(flowers):
        lines.append("- Flowers taken — " + " · ".join(
            f"{seats[i]}: " + (" ".join(f"`{t}`" for t in flowers[i]) or "—")
            for i in range(4)
        ))
    discards = state.get("discards") or [[], [], [], []]
    lines.append("- Discards — " + " · ".join(
        f"{seats[i]}: " + (" ".join(f"`{t}`" for t in discards[i]) or "—")
        for i in range(4)
    ))
    lines.append("- All hands are hidden. The board shows the wall and all discards.")
    owners = state.get("seat_users") or [[], [], [], []]
    lines.append("- Seats — " + " · ".join(
        f"{seats[i]}: " + (", ".join("@" + u for u in owners[i]) or "open")
        for i in range(4)
    ))
    lines.append("- An account is bound to the seat it first looked at until this game ends. "
                 "It can only play that seat. One seat can hold many accounts.")
    return "\n".join(lines)


def _status_line(game, state):
    mod = GAMES[game]
    turn = mod.turn_name(state)
    bits = []
    if state["status"] == "active":
        bits.append("🟢 **active**")
        bits.append(f"Turn: **{turn}**")
    else:
        bits.append("🏁 **finished**")
        if state.get("winner"):
            bits.append(f"Winner: **{state['winner']}**")
        else:
            bits.append("Result: **draw**")
        bits.append(f"Next turn would be: {turn}")
    if state.get("last_move"):
        by = state.get("last_move_by")
        bits.append(f"Last move: `{state['last_move']}`" + (f" by @{by}" if by else ""))
    if state.get("last_activity"):
        bits.append(f"Last activity: {state['last_activity'].replace('T', ' ').replace('+00:00', ' UTC')}")
    return " · ".join(bits)


HOW = {
    "go": (
        "Play with the issue title `go|move|<point>`, for example `go|move|D4` "
        "(columns A-T, no I; rows 1-19). Pass with `go|move|pass`. Two passes end the game and score it "
        "(Chinese area score, komi 7.5). Black moves first and colours alternate."
    ),
    "xiangqi": (
        "Play with the issue title `xiangqi|move|<from><to>`, for example `xiangqi|move|h2e2` "
        "(files a-i, ranks 0-9, Red starts at rank 0). Red moves first. The flying-general rule applies."
    ),
    "chess": (
        "Play with the issue title `chess|move|<from><to>`, for example `chess|move|e2e4`. "
        "Promotion: `chess|move|e7e8q`. White moves first. Castling and en passant work."
    ),
    "shogi": (
        "Play with the issue title `shogi|move|<from><to>`, for example `shogi|move|7g7f`. "
        "Add `+` to promote: `shogi|move|7g7f+`. Drops: `shogi|move|P*5e`. Sente moves first. "
        "Same-file pawns (nifu) are blocked."
    ),
    "checkers": (
        "Play with the issue title `checkers|move|<from><to>`, for example `checkers|move|c3d4`. "
        "Multi-jumps: `checkers|move|c3e5g7`. Captures are forced. White moves first."
    ),
    "four-player-chess": (
        "Play with the issue title `four-player-chess|move|<from><to>`, for example "
        "`four-player-chess|move|d2d4` (files a-n, ranks 1-14). Turn order: Red, Blue, Yellow, Green. "
        "Red starts. No castling or en passant. A player with no legal move is out. The last player left wins."
    ),
    "mahjong": (
        "Play with the issue title `mahjong|move|<action>`. Actions: `draw`, `discard|<tile>`, `win`, "
        "`ron`, `pung|<tile>|<discard>`, `chow|<tile>|<discard>`. Tiles: `1m`-`9m` (萬), `1p`-`9p` (筒), "
        "`1s`-`9s` (索), winds `E S W N`, dragons `R F B`. Flower tiles `F1`-`F4` (seasons 春夏秋冬) "
        "and `F5`-`F8` (flowers 梅蘭菊竹) are in the wall: when you draw one it is set aside "
        "in your flowers area and you draw a replacement tile. Turn order: East, South, West, North. "
        "**One turn per player per round:** a GitHub user who already played in the current round "
        "(one full cycle of the four seats) cannot play again until the next round. "
        "**Fan rule:** a win needs at least 3 fan. Fan comes from self-draw (1), each flower (1), "
        "all chows (1), all simples (1), each dragon pung (1), seat wind pung (1), prevailing wind "
        "pung East (1), each terminal pung (1), half flush (3), all pungs (3), seven pairs (4), "
        "full flush (7), all honors (10), thirteen orphans (13)."
    ),
}


def _move_link(game, move):
    return f"[`{move}`]({new_issue_url(f'{game}|move|{move}')})"


def _example(game):
    return {
        "go": "go|move|D4",
        "xiangqi": "xiangqi|move|h2e2",
        "chess": "chess|move|e2e4",
        "shogi": "shogi|move|7g7f",
        "checkers": "checkers|move|c3d4",
        "four-player-chess": "four-player-chess|move|d2d4",
        "mahjong": "mahjong|move|discard|5m",
    }[game]


def render(game, state, repo=None):
    """Render a full table markdown page for one game."""
    name, stem, emoji = INFO[game]
    lines = [f"# {emoji} {name} — game table", ""]
    lines.append("<!-- game-table")
    if state is not None:
        import json

        lines.append(json.dumps(state, separators=(",", ":")))
    lines.append("-->")
    lines.append("")

    legal = GAMES[game].legal_moves(state) if state["status"] == "active" else []
    example = legal[0] if legal else _example(game).split("|move|", 1)[1]
    ex_url = new_issue_url(f"{game}|move|{example}")
    menu_url = blob_url("README.md#-game-menu")

    if state is None:
        lines.append("## 🪑 No active table")
        lines.append("")
        lines.append("This table is empty. No game has started yet.")
        lines.append("")
        lines.append(f"<p align=\"center\">\n  <img src=\"{boards_url(stem)}\" alt=\"{name} table graphic\" width=\"{svg.DISPLAY_WIDTH[game]}\">\n</p>")
        lines.append("")
        lines.append(f"See also: [all tables]({menu_url})")
        lines.append("")
        return "\n".join(lines)

    lines.append(_status_line(game, state))
    lines.append("")
    lines.append(f"<p align=\"center\">\n  <img src=\"{boards_url(stem)}\" alt=\"{name} table graphic\" width=\"{svg.DISPLAY_WIDTH[game]}\">\n</p>")
    lines.append("")

    if game == "mahjong":
        lines.append(_mahjong_body(state, None))
        lines.append("")
    elif game == "shogi":
        hand = state["hands"]
        lines.append("Hands — Sente: " + (" ".join(f"{k}×{v}" for k, v in hand["b"].items()) or "empty")
                     + " · Gote: " + (" ".join(f"{k}×{v}" for k, v in hand["w"].items()) or "empty"))
        lines.append("")
    elif game == "go":
        lines.append(f"Captures — Black: {state['captures']['B']} · White: {state['captures']['W']} · Komi: 7.5")
        lines.append("")
    elif game == "four-player-chess":
        lines.append("Alive: " + ", ".join(FP_COLORS[c] for c in state["alive"]) + ".")
        lines.append("")

    if state["status"] != "active":
        result = f"**Winner: {state['winner']}**" if state.get("winner") else "**Draw**"
        lines.append(f"## 🏁 Game over — {result}")
        lines.append("")
        lines.append("The table resets to a fresh game after 5 days with no move.")
        lines.append("")

    lines.append("## How to play")
    lines.append("")
    lines.append(HOW[game])
    lines.append("")
    lines.append(f"- Play a move (opens a pre-filled issue): [`{game}|move|{example}`]({ex_url})")
    lines.append("- Any GitHub user can move. The issue title carries the move. A bot checks the move and updates this table.")
    lines.append("")
    if legal:
        lines.append(f"## Legal moves ({len(legal)})")
        lines.append("")
        lines.append("<details>")
        lines.append(f"<summary>Show all {len(legal)} legal moves — click a move to open an issue</summary>")
        lines.append("")
        links = [_move_link(game, mv) for mv in legal]
        for i in range(0, len(links), 8):
            lines.append(" · ".join(links[i:i + 8]))
            lines.append("")
        lines.append("</details>")
        lines.append("")

    lines.append("## Table rules")
    lines.append("")
    lines.append("- **One table per game:** each game has one table file. A finished table resets to a fresh game after 5 days with no move.")
    lines.append("- **5-day rule:** a table with no move for 5 days is reset to a fresh game.")
    lines.append("- **One move per turn:** the table shows whose turn it is. Colours or seats alternate.")
    if game == "mahjong":
        lines.append("- **One turn per player per round:** the same GitHub user cannot play twice in the same round.")
    lines.append("")

    history = state.get("history") or []
    if history:
        lines.append("## Recent moves")
        lines.append("")
        lines.append("| Move | By | When |")
        lines.append("| --- | --- | --- |")
        for h in reversed(history[-10:]):
            lines.append(f"| `{h['move']}` | @{h['by']} | {h['at'].replace('T', ' ').replace('+00:00', ' UTC')} |")
        lines.append("")
    lines.append(f"[Back to the game menu]({menu_url})")
    lines.append("")
    return "\n".join(lines)
