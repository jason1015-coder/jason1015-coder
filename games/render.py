"""Markdown rendering for the seven game tables."""

from urllib.parse import quote

from . import INFO, svg
from .rules import GAMES

CHESS_GLYPH = {
    "K": "♔", "Q": "♕", "R": "♖", "B": "♗", "N": "♘", "P": "♙",
    "k": "♚", "q": "♛", "r": "♜", "b": "♝", "n": "♞", "p": "♟",
}
XIANGQI_GLYPH = {
    "K": "帥", "A": "仕", "B": "相", "N": "馬", "R": "車", "C": "炮", "P": "兵",
    "k": "將", "a": "士", "b": "象", "n": "馬", "r": "車", "c": "砲", "p": "卒",
}
GO_COLS = "ABCDEFGHJKLMNOPQRST"
FP_COLORS = {"r": "Red", "b": "Blue", "y": "Yellow", "g": "Green"}


def _table(header, rows):
    out = ["| | " + " | ".join(header) + " |", "| --- | " + " | ".join(["---"] * len(header)) + " |"]
    for label, cells in rows:
        out.append(f"| **{label}** | " + " | ".join(cells) + " |")
    return "\n".join(out)


def _chess_board(state):
    b = state["board"]
    rows = []
    for y in range(8):
        rows.append((str(8 - y), [CHESS_GLYPH.get(b[y][x], "·") for x in range(8)]))
    return _table(list("abcdefgh"), rows)


def _xiangqi_board(state):
    b = state["board"]
    rows = []
    for rank in range(9, -1, -1):
        rows.append((str(rank), [XIANGQI_GLYPH.get(b[rank][x], "·") for x in range(9)]))
    return _table(list("abcdefghi"), rows)


def _shogi_board(state):
    b = state["board"]

    def cell(p):
        if p == ".":
            return "·"
        if p.startswith("+"):
            return "†" + p[1]
        return p

    rows = []
    for y in range(9):
        rows.append(("abcdefghi"[y], [cell(b[y][x]) for x in range(9)]))
    return _table([str(9 - x) for x in range(9)], rows)


def _checkers_board(state):
    b = state["board"]
    glyph = {"w": "○", "W": "◎", "b": "●", "B": "◉"}
    rows = []
    for y in range(8):
        rows.append((str(8 - y), [glyph.get(b[y][x], "·") for x in range(8)]))
    return _table(list("abcdefgh"), rows)


def _go_board(state):
    b = state["board"]
    glyph = {"B": "●", "W": "○"}
    rows = []
    for y in range(18, -1, -1):
        rows.append((str(y + 1), [glyph.get(b[y][x], "·") for x in range(19)]))
    return _table(list(GO_COLS), rows)


def _fourplayer_board(state):
    b = state["board"]
    rows = []
    for y in range(14):
        cells = []
        for x in range(14):
            code = b[y][x]
            cells.append("·" if code == "." else code)
        rows.append((str(14 - y), cells))
    return _table(list("abcdefghijklmn"), rows)


def _mahjong_body(state, author_line):
    seats = ["East", "South", "West", "North"]
    lines = []
    w = "E" if state["turn"] == 0 else ""
    lines.append("| Seat | Hand | Melds | Discards |")
    lines.append("| --- | --- | --- | --- |")
    for i, name in enumerate(seats):
        mark = " ▶" if i == state["turn"] else ""
        hand = " ".join(f"`{t}`" for t in state["hands"][i]) or "—"
        melds = " ".join("[" + " ".join(m) + "]" for m in state["melds"][i]) or "—"
        disc = " ".join(f"`{t}`" for t in state["discards"][i]) or "—"
        lines.append(f"| **{name}{mark}** | {hand} | {melds} | {disc} |")
    lines.append("")
    lines.append(f"- Wall tiles left: **{len(state['wall'])}**")
    lines.append(f"- Round **{state['round']}** · players in this round: " + (", ".join("@" + u for u in state["round_users"]) or "nobody yet"))
    if state["last_discard"]:
        lines.append(f"- Last discard: `{state['last_discard']['tile']}` by {seats[state['last_discard']['by']]}")
    lines.append(f"- Phase: **{state['phase']}** (turn: {seats[state['turn']]})")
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
        "Add `+` to promote: `shogi|move|7g7f+`. Drops: `shogi|move|P*5e`. Black (sente) moves first. "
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
        "`1s`-`9s` (索), winds `E S W N`, dragons `R F B`. Turn order: East, South, West, North. "
        "**One turn per player per round:** a GitHub user who already played in the current round "
        "(one full cycle of the four seats) cannot play again until the next round."
    ),
}


def _move_link(game, move):
    title = quote(f"{game}|move|{move}")
    return f"[`{move}`](../../issues/new?title={title})"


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

    new_title = quote(f"{game}|new")
    ex_title = quote(_example(game))

    if state is None:
        lines.append("## 🪑 No active table")
        lines.append("")
        lines.append("This table is empty. No game has started yet.")
        lines.append("")
        lines.append(f"<p align=\"center\">\n  <img src=\"{svg.rel_path(game)}\" alt=\"{name} table graphic\" width=\"{svg.DISPLAY_WIDTH[game]}\">\n</p>")
        lines.append("")
        lines.append(f"- Start a new table: [`{game}|new`](../../issues/new?title={new_title})")
        lines.append("")
        lines.append(f"See also: [all tables](../../README.md#-game-menu)")
        lines.append("")
        return "\n".join(lines)

    lines.append(_status_line(game, state))
    lines.append("")
    lines.append(f"<p align=\"center\">\n  <img src=\"{svg.rel_path(game)}\" alt=\"{name} table graphic\" width=\"{svg.DISPLAY_WIDTH[game]}\">\n</p>")
    lines.append("")

    if game == "mahjong":
        lines.append(_mahjong_body(state, None))
    elif game == "chess":
        lines.append(_chess_board(state))
    elif game == "xiangqi":
        lines.append(_xiangqi_board(state))
    elif game == "shogi":
        lines.append(_shogi_board(state))
        hand = state["hands"]
        lines.append("")
        lines.append("Hands — Black (sente): " + (" ".join(f"{k}×{v}" for k, v in hand["b"].items()) or "empty")
                     + " · White (gote): " + (" ".join(f"{k}×{v}" for k, v in hand["w"].items()) or "empty"))
    elif game == "checkers":
        lines.append(_checkers_board(state))
        lines.append("")
        lines.append("White: ○ (king ◎) · Black: ● (king ◉)")
    elif game == "go":
        lines.append(_go_board(state))
        lines.append("")
        lines.append(f"Captures — Black: {state['captures']['B']} · White: {state['captures']['W']} · Komi: 7.5")
    elif game == "four-player-chess":
        lines.append(_fourplayer_board(state))
        lines.append("")
        lines.append("Cells are two letters: colour (r/b/y/g) + piece (K Q R B N P). "
                     "Alive: " + ", ".join(FP_COLORS[c] for c in state["alive"]) + ".")
    lines.append("")

    if state["status"] != "active":
        result = f"**Winner: {state['winner']}**" if state.get("winner") else "**Draw**"
        lines.append(f"## 🏁 Game over — {result}")
        lines.append("")
        lines.append(f"Start a new table: [`{game}|new`](../../issues/new?title={new_title})")
        lines.append("")

    lines.append("## How to play")
    lines.append("")
    lines.append(HOW[game])
    lines.append("")
    lines.append(f"- Play a move (opens a pre-filled issue): [`{_example(game)}`](../../issues/new?title={ex_title})")
    lines.append("- Any GitHub user can move. The issue title carries the move. A bot checks the move and updates this table.")
    if state["status"] != "active":
        lines.append(f"- Start a new table: [`{game}|new`](../../issues/new?title={new_title})")
    lines.append("")
    legal = GAMES[game].legal_moves(state) if state["status"] == "active" else []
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
    lines.append("- **One table per game:** each game has one table file. A new table can start only after the current one ends or is reset.")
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
    lines.append("[Back to the game menu](../../README.md#-game-menu)")
    lines.append("")
    return "\n".join(lines)
