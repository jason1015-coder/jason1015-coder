"""Four-player chess on a 14x14 board (corners cut, 160 squares).

Red starts at the bottom, Blue on the left, Yellow on top, Green on the right.
Turn order: Red -> Blue -> Yellow -> Green.
No castling, no en passant. Pawns promote on the 8th line from their side
(Red rank 8, Blue file h, Yellow rank 7, Green file g).
A player with no legal move is eliminated (checkmate or stalemate). The last
player left wins.
"""

import re

FILES = "abcdefghijklmn"
SIZE = 14
COLORS = {"r": "Red", "b": "Blue", "y": "Yellow", "g": "Green"}
ORDER = ["r", "b", "y", "g"]
MOVE_RE = re.compile(r"^([a-n](?:1[0-4]|[1-9]))([a-n](?:1[0-4]|[1-9]))([qrbn])?$")
KNIGHT = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]
KING = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
DIAG = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
ORTH = [(1, 0), (-1, 0), (0, 1), (0, -1)]

# forward unit vector per colour in (dx, dy) with y = 0 at rank 14
FORWARD = {"r": (0, -1), "b": (1, 0), "y": (0, 1), "g": (-1, 0)}
LATERAL = {"r": (1, 0), "b": (0, 1), "y": (1, 0), "g": (0, 1)}
START_LINES = {"r": 12, "b": 1, "y": 1, "g": 12}  # y for red/yellow start, x for blue/green start
PROMO_LINE = {"r": 6, "b": 7, "y": 7, "g": 6}  # y for red/yellow, x for blue/green


def _valid(x, y):
    if not (0 <= x < SIZE and 0 <= y < SIZE):
        return False
    if x <= 2 and (y <= 2 or y >= 11):
        return False
    if x >= 11 and (y <= 2 or y >= 11):
        return False
    return True


def _sq(name):
    x = FILES.index(name[0])
    y = SIZE - int(name[1:])
    return x, y


def _name(x, y):
    return FILES[x] + str(SIZE - y)


def new():
    board = [["." for _ in range(SIZE)] for _ in range(SIZE)]

    def put(x, y, code):
        board[y][x] = code

    # Red bottom (rank 1) and pawns rank 2
    back = ["R", "N", "B", "Q", "K", "B", "N", "R"]
    for i, t in enumerate(back):
        put(3 + i, 13, "r" + t)
        put(3 + i, 12, "rP")
        put(3 + i, 1, "yP")
    # Yellow top (rank 14)
    yback = ["R", "N", "B", "K", "Q", "B", "N", "R"]
    for i, t in enumerate(yback):
        put(3 + i, 0, "y" + t)
    # Blue left (file a) and pawns file b, ranks 4..11 (y = 10..3)
    for i, t in enumerate(back):
        put(0, 10 - i, "b" + t)
        put(1, 10 - i, "bP")
    # Green right (file n) and pawns file m
    gback = ["R", "N", "B", "Q", "K", "B", "N", "R"]
    for i, t in enumerate(gback):
        put(13, 10 - i, "g" + t)
        put(12, 10 - i, "gP")
    return {
        "status": "active",
        "turn": "r",
        "board": board,
        "alive": list(ORDER),
        "winner": None,
    }


def _pawn_dirs(color):
    fx, fy = FORWARD[color]
    lx, ly = LATERAL[color]
    return (fx, fy), (fx + lx, fy + ly), (fx - lx, fy - ly)


def _pseudo_targets(board, x, y, color, alive, include_king=False):
    """Return list of (target_x, target_y) that the piece at (x, y) can move to (or attack)."""
    code = board[y][x]
    if code == "." or code[0] != color:
        return []
    ptype = code[1]
    out = []

    def slide(dx, dy):
        nx, ny = x + dx, y + dy
        while 0 <= nx < SIZE and 0 <= ny < SIZE and _valid(nx, ny):
            t = board[ny][nx]
            if t == ".":
                out.append((nx, ny))
            else:
                if t[0] != color and t[0] in alive and (include_king or t[1] != "K"):
                    out.append((nx, ny))
                break
            nx += dx
            ny += dy

    if ptype == "P":
        (fx, fy), (c1x, c1y), (c2x, c2y) = _pawn_dirs(color)
        nx, ny = x + fx, y + fy
        if 0 <= nx < SIZE and 0 <= ny < SIZE and _valid(nx, ny) and board[ny][nx] == ".":
            out.append((nx, ny))
            start = START_LINES[color]
            if (y == start if color in "ry" else x == start):
                nx2, ny2 = x + 2 * fx, y + 2 * fy
                if _valid(nx2, ny2) and board[ny2][nx2] == ".":
                    out.append((nx2, ny2))
        for dx, dy in ((c1x, c1y), (c2x, c2y)):
            nx, ny = x + dx, y + dy
            if _valid(nx, ny):
                t = board[ny][nx]
                if t != "." and t[0] != color and t[0] in alive and (include_king or t[1] != "K"):
                    out.append((nx, ny))
    elif ptype == "N":
        for dx, dy in KNIGHT:
            nx, ny = x + dx, y + dy
            if _valid(nx, ny):
                t = board[ny][nx]
                if t == "." or (t[0] != color and t[0] in alive and (include_king or t[1] != "K")):
                    out.append((nx, ny))
    elif ptype == "K":
        for dx, dy in KING:
            nx, ny = x + dx, y + dy
            if _valid(nx, ny):
                t = board[ny][nx]
                if t == "." or (t[0] != color and t[0] in alive and (include_king or t[1] != "K")):
                    out.append((nx, ny))
    elif ptype == "B":
        for dx, dy in DIAG:
            slide(dx, dy)
    elif ptype == "R":
        for dx, dy in ORTH:
            slide(dx, dy)
    elif ptype == "Q":
        for dx, dy in DIAG + ORTH:
            slide(dx, dy)
    return out


def _attacked(board, tx, ty, by, alive):
    """True when a live piece of colour `by` attacks square (tx, ty)."""
    if by not in alive:
        return False
    for y in range(SIZE):
        for x in range(SIZE):
            code = board[y][x]
            if code == "." or code[0] != by or (x, y) == (tx, ty):
                continue
            if code[1] == "P":
                _, (c1x, c1y), (c2x, c2y) = _pawn_dirs(by)
                if (tx, ty) in ((x + c1x, y + c1y), (x + c2x, y + c2y)):
                    return True
                continue
            if (tx, ty) in _pseudo_targets(board, x, y, by, alive, include_king=True):
                return True
    return False


def _king(board, color):
    for y in range(SIZE):
        for x in range(SIZE):
            if board[y][x] == color + "K":
                return x, y
    return None


def _in_check(board, color, alive):
    k = _king(board, color)
    if not k:
        return False
    for other in alive:
        if other != color and _attacked(board, k[0], k[1], other, alive):
            return True
    return False


def _apply_move(state, x1, y1, x2, y2, promo):
    board = [row[:] for row in state["board"]]
    code = board[y1][x1]
    color, ptype = code[0], code[1]
    board[y1][x1] = "."
    if ptype == "P":
        if color in "ry" and y2 == PROMO_LINE[color]:
            code = color + (promo or "Q")
        elif color in "bg" and x2 == PROMO_LINE[color]:
            code = color + (promo or "Q")
    board[y2][x2] = code
    return board


def _legal_moves(state, color):
    board = state["board"]
    alive = state["alive"]
    out = []
    for y in range(SIZE):
        for x in range(SIZE):
            code = board[y][x]
            if code == "." or code[0] != color:
                continue
            for nx, ny in _pseudo_targets(board, x, y, color, alive):
                promo = None
                if code[1] == "P":
                    if color in "ry" and ny == PROMO_LINE[color]:
                        promo = "Q"
                    elif color in "bg" and nx == PROMO_LINE[color]:
                        promo = "Q"
                b2 = _apply_move(state, x, y, nx, ny, promo)
                if not _in_check(b2, color, alive):
                    out.append((x, y, nx, ny, promo, code))
    return out


def legal_moves(state):
    if state["status"] != "active":
        return []
    out = []
    for x1, y1, x2, y2, promo, code in _legal_moves(state, state["turn"]):
        s = _name(x1, y1) + _name(x2, y2)
        if code[1] == "P" and promo:
            s += "q"
        out.append(s)
    return out


def _next_alive(order, color, alive):
    i = ORDER.index(color)
    for step in range(1, 5):
        c = ORDER[(i + step) % 4]
        if c in alive:
            return c
    return None


def apply(state, move, author=None):
    if state["status"] != "active":
        return False, "This four-player chess table is not active. Start a new table with the issue title `four-player-chess|new`."
    color = state["turn"]
    raw = move.strip().lower()
    m = MOVE_RE.match(raw)
    if not m:
        return False, "Bad move format. Use from-to squares like `d2d4` (files a-n, ranks 1-14), promotion like `d13d8q`."
    x1, y1 = _sq(m.group(1))
    x2, y2 = _sq(m.group(2))
    if not (_valid(x1, y1) and _valid(x2, y2)):
        return False, f"Illegal move `{raw}`: that square is off the board."
    promo = m.group(3)
    legal = _legal_moves(state, color)
    hit = [mv for mv in legal if (mv[0], mv[1], mv[2], mv[3]) == (x1, y1, x2, y2)]
    if not hit:
        return False, f"Illegal move `{raw}`."
    mv = hit[0]
    code = mv[5]
    p = None
    if code[1] == "P" and mv[4]:
        p = (promo or "q").upper()
    elif promo:
        return False, "This move is not a promotion. Remove the extra letter."
    board = _apply_move(state, x1, y1, x2, y2, p)
    state["board"] = board
    moved = f"{COLORS[color]}: {_name(x1, y1)}-{_name(x2, y2)}"
    state["last_move"] = _name(x1, y1) + _name(x2, y2)
    state["last_move_by"] = author
    alive = state["alive"]
    nxt = _next_alive(ORDER, color, alive)
    notes = []
    while nxt is not None:
        if _legal_moves(state, nxt):
            break
        # eliminate nxt
        k = _king(state["board"], nxt)
        if k:
            state["board"][k[1]][k[0]] = "."
        state["alive"] = alive = [c for c in alive if c != nxt]
        reason = "checkmate" if _in_check(state["board"], nxt, alive) else "no legal moves"
        notes.append(f"{COLORS[nxt]} is eliminated ({reason}).")
        nxt = _next_alive(ORDER, nxt, alive)
    alive = state["alive"]
    if len(alive) == 1:
        state["status"] = "finished"
        state["winner"] = COLORS[alive[0]]
        return True, f"Move `{moved}` played. " + " ".join(notes) + f" {state['winner']} wins! Start a new table with `four-player-chess|new`."
    state["turn"] = nxt
    state["last_move"] = moved
    check = _in_check(state["board"], nxt, alive)
    msg = f"Move `{moved}` played. " + (" ".join(notes) + " " if notes else "")
    msg += f"{COLORS[nxt]} to move" + (" — check!" if check else ".")
    return True, msg


def turn_name(state):
    return COLORS.get(state["turn"], "?")
