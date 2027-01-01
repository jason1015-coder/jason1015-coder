"""Go 19x19: capture, suicide, simple ko, pass, area score."""

import re

SIZE = 19
COLS = "ABCDEFGHJKLMNOPQRST"
MOVE_RE = re.compile(r"^([A-HJ-Ta-hj-t])(1[0-9]|[1-9])$")


def new():
    return {
        "status": "active",
        "turn": "B",
        "board": ["." * SIZE for _ in range(SIZE)],  # board[y][x], y=0 is row 1 (bottom)
        "ko": None,
        "passes": 0,
        "captures": {"B": 0, "W": 0},
        "winner": None,
    }


def _group(board, x, y):
    """Return (stones, liberties) for the group at (x, y)."""
    color = board[y][x]
    seen = {(x, y)}
    stack = [(x, y)]
    libs = set()
    while stack:
        cx, cy = stack.pop()
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if 0 <= nx < SIZE and 0 <= ny < SIZE:
                v = board[ny][nx]
                if v == ".":
                    libs.add((nx, ny))
                elif v == color and (nx, ny) not in seen:
                    seen.add((nx, ny))
                    stack.append((nx, ny))
    return seen, libs


def _play(board, x, y, color):
    """Place a stone. Return (new_board, captured_count) or None when illegal."""
    if board[y][x] != ".":
        return None
    b = [list(r) for r in board]
    b[y][x] = color
    opp = "W" if color == "B" else "B"
    captured = 0
    for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
        if 0 <= nx < SIZE and 0 <= ny < SIZE and b[ny][nx] == opp:
            stones, libs = _group(b, nx, ny)
            if not libs:
                for sx, sy in stones:
                    b[sy][sx] = "."
                captured += len(stones)
    stones, libs = _group(b, x, y)
    if not libs:
        return None  # suicide
    return ["".join(r) for r in b], captured


def _score(board):
    """Chinese area score: stones plus surrounded empty points."""
    black = sum(r.count("B") for r in board)
    white = sum(r.count("W") for r in board)
    seen = set()
    for y in range(SIZE):
        for x in range(SIZE):
            if board[y][x] != "." or (x, y) in seen:
                continue
            stones, libs = _group(board, x, y)
            region = stones
            borders = {board[ly][lx] for lx, ly in libs}
            seen |= region
            if borders == {"B"}:
                black += len(region)
            elif borders == {"W"}:
                white += len(region)
    return black, white


def legal_moves(state):
    if state["status"] != "active":
        return []
    out = ["pass"]
    for y in range(SIZE):
        for x in range(SIZE):
            res = _play(state["board"], x, y, state["turn"])
            if res is None:
                continue
            if state["ko"] is not None and res[0] == state["ko"]:
                continue
            out.append(COLS[x] + str(y + 1))
    return out


def apply(state, move, author=None):
    if state["status"] != "active":
        return False, "This go table is not active. Start a new table with the issue title `go|new`."
    raw = move.strip()
    if raw.lower() == "pass":
        state["passes"] += 1
        state["ko"] = None
        state["turn"] = "W" if state["turn"] == "B" else "B"
        state["last_move"] = "pass"
        state["last_move_by"] = author
        if state["passes"] >= 2:
            black, white = _score(state["board"])
            state["status"] = "finished"
            state["score"] = {"black": black, "white": white}
            if black > white + 7.5:
                state["winner"] = "Black"
            elif white + 7.5 > black:
                state["winner"] = "White"
            else:
                state["winner"] = None
            return True, (
                f"Two passes. Game over. Black {black}, White {white + 7.5:g} (komi 7.5). "
                f"Winner: {state['winner']}. Start a new table with `go|new`."
            )
        nxt = "White" if state["turn"] == "W" else "Black"
        return True, f"Pass. {nxt} to move. A second pass ends the game."
    m = MOVE_RE.match(raw.upper())
    if not m:
        return False, "Bad move format. Use a column letter (A-T, no I) and a row 1-19, like `D4`, or `pass`."
    x = COLS.index(m.group(1))
    y = int(m.group(2)) - 1
    res = _play(state["board"], x, y, state["turn"])
    if res is None:
        return False, f"Illegal move `{raw}`: there is a stone there, or the move would be suicide."
    new_board, captured = res
    if state["ko"] is not None and new_board == state["ko"]:
        return False, f"Illegal move `{raw}`: ko. Play somewhere else first."
    state["ko"] = state["board"]
    state["board"] = new_board
    state["passes"] = 0
    state["captures"][state["turn"]] += captured
    stone = "Black" if state["turn"] == "B" else "White"
    state["last_move"] = raw.upper()
    state["last_move_by"] = author
    state["turn"] = "W" if state["turn"] == "B" else "B"
    nxt = "White" if state["turn"] == "W" else "Black"
    extra = f" Captured {captured} stone(s)." if captured else ""
    return True, f"{stone} played `{raw.upper()}`.{extra} {nxt} to move."


def turn_name(state):
    return "Black" if state["turn"] == "B" else "White"
