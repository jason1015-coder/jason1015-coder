"""Xiangqi (Chinese chess): full piece rules, flying general, check, checkmate."""

import re

START = [
    "RNBAKABNR",  # rank 0 (red back rank)
    ".........",
    ".C.....C.",  # rank 2
    "P.P.P.P.P",  # rank 3
    ".........",
    ".........",
    "p.p.p.p.p",  # rank 6
    ".c.....c.",  # rank 7
    ".........",
    "rnbakabnr",  # rank 9 (black back rank)
]
MOVE_RE = re.compile(r"^([a-i])([0-9])([a-i])([0-9])$")
ORTH = [(1, 0), (-1, 0), (0, 1), (0, -1)]
DIAG = [(1, 1), (1, -1), (-1, 1), (-1, -1)]


def new():
    return {
        "status": "active",
        "turn": "r",
        "board": [list(row) for row in START],  # board[y][x], y=0 is rank 0, y=9 is rank 9
        "winner": None,
    }


def _color(p):
    return "r" if p.isupper() else "b"


def _inside(x, y):
    return 0 <= x < 9 and 0 <= y < 10


def _in_palace(x, y, color):
    if not 3 <= x <= 5:
        return False
    return 0 <= y <= 2 if color == "r" else 7 <= y <= 9


def _attacked(board, tx, ty, by):
    """True when a piece of colour `by` attacks square (tx, ty)."""
    for y in range(10):
        for x in range(9):
            p = board[y][x]
            if p == "." or _color(p) != by:
                continue
            pt = p.lower()
            dx, dy = tx - x, ty - y
            if pt == "r":
                if (dx == 0) != (dy == 0):
                    sx = (dx > 0) - (dx < 0)
                    sy = (dy > 0) - (dy < 0)
                    nx, ny = x + sx, y + sy
                    clear = True
                    while (nx, ny) != (tx, ty):
                        if board[ny][nx] != ".":
                            clear = False
                            break
                        nx += sx
                        ny += sy
                    if clear:
                        return True
            elif pt == "c":
                if (dx == 0) != (dy == 0):
                    sx = (dx > 0) - (dx < 0)
                    sy = (dy > 0) - (dy < 0)
                    nx, ny = x + sx, y + sy
                    screen = 0
                    while (nx, ny) != (tx, ty):
                        if board[ny][nx] != ".":
                            screen += 1
                        nx += sx
                        ny += sy
                    if screen == 1:
                        return True
            elif pt == "n":
                if (abs(dx), abs(dy)) in ((1, 2), (2, 1)):
                    leg_x = x + ((dx > 0) - (dx < 0)) * (1 if abs(dx) == 2 else 0)
                    leg_y = y + ((dy > 0) - (dy < 0)) * (1 if abs(dy) == 2 else 0)
                    if board[leg_y][leg_x] == ".":
                        return True
            elif pt == "b":
                if abs(dx) == 2 and abs(dy) == 2:
                    ex, ey = x + dx // 2, y + dy // 2
                    if board[ey][ex] == ".":
                        if by == "r" and ty <= 4:
                            return True
                        if by == "b" and ty >= 5:
                            return True
            elif pt == "a":
                if abs(dx) == 1 and abs(dy) == 1 and _in_palace(tx, ty, by):
                    return True
            elif pt == "k":
                if abs(dx) + abs(dy) == 1 and _in_palace(tx, ty, by):
                    return True
                if dx == 0 and abs(dy) > 1:
                    # flying general
                    ty2 = y + (1 if dy > 0 else -1)
                    while ty2 != ty:
                        if board[ty2][x] != ".":
                            break
                        ty2 += 1 if dy > 0 else -1
                    else:
                        if board[ty][x] == ("k" if by == "b" else "K"):
                            return True
            elif pt == "p":
                if by == "r":
                    if dy == 1 and dx == 0:
                        return True
                    if x >= 5 and dx == -1 and dy == 0:
                        return True
                else:
                    if dy == -1 and dx == 0:
                        return True
                    if x <= 4 and dx == 1 and dy == 0:
                        return True
    return False


def _find_king(board, color):
    king = "K" if color == "r" else "k"
    for y in range(10):
        for x in range(9):
            if board[y][x] == king:
                return x, y
    return None


def _in_check(board, color):
    k = _find_king(board, color)
    if not k:
        return False
    return _attacked(board, k[0], k[1], "b" if color == "r" else "r")


def _pseudo(board, color):
    moves = []
    for y in range(10):
        for x in range(9):
            p = board[y][x]
            if p == "." or _color(p) != color:
                continue
            pt = p.lower()

            def add(nx, ny):
                if _inside(nx, ny):
                    t = board[ny][nx]
                    if t == "." or _color(t) != color:
                        moves.append((x, y, nx, ny))

            if pt == "r" or pt == "c":
                for dx, dy in ORTH:
                    nx, ny = x + dx, y + dy
                    jumped = False
                    while _inside(nx, ny):
                        t = board[ny][nx]
                        if pt == "r":
                            if t == ".":
                                moves.append((x, y, nx, ny))
                            else:
                                if _color(t) != color:
                                    moves.append((x, y, nx, ny))
                                break
                        else:
                            if not jumped:
                                if t == ".":
                                    moves.append((x, y, nx, ny))
                                else:
                                    jumped = True
                            else:
                                if t != ".":
                                    if _color(t) != color:
                                        moves.append((x, y, nx, ny))
                                    break
                        nx += dx
                        ny += dy
            elif pt == "n":
                for dx, dy in ((1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)):
                    nx, ny = x + dx, y + dy
                    if not _inside(nx, ny):
                        continue
                    leg_x = x + ((dx > 0) - (dx < 0)) * (1 if abs(dx) == 2 else 0)
                    leg_y = y + ((dy > 0) - (dy < 0)) * (1 if abs(dy) == 2 else 0)
                    if board[leg_y][leg_x] == ".":
                        add(nx, ny)
            elif pt == "b":
                for dx, dy in DIAG:
                    ex, ey = x + dx, y + dy
                    nx, ny = x + 2 * dx, y + 2 * dy
                    if not _inside(nx, ny):
                        continue
                    if color == "r" and ny > 4:
                        continue
                    if color == "b" and ny < 5:
                        continue
                    if board[ey][ex] == ".":
                        add(nx, ny)
            elif pt == "a":
                for dx, dy in DIAG:
                    nx, ny = x + dx, y + dy
                    if _in_palace(nx, ny, color):
                        add(nx, ny)
            elif pt == "k":
                for dx, dy in ORTH:
                    nx, ny = x + dx, y + dy
                    if _in_palace(nx, ny, color):
                        add(nx, ny)
            elif pt == "p":
                fwd = 1 if color == "r" else -1
                add(x, y + fwd)
                crossed = (y >= 5) if color == "r" else (y <= 4)
                if crossed:
                    add(x - 1, y)
                    add(x + 1, y)
    return moves


def _legal(state, color):
    out = []
    for mv in _pseudo(state["board"], color):
        b = [row[:] for row in state["board"]]
        b[mv[3]][mv[2]] = b[mv[1]][mv[0]]
        b[mv[1]][mv[0]] = "."
        if not _in_check(b, color):
            out.append(mv)
    return out


def _name(x, y):
    return "abcdefghi"[x] + str(y)


def legal_moves(state):
    if state["status"] != "active":
        return []
    return [_name(m[0], m[1]) + _name(m[2], m[3]) for m in _legal(state, state["turn"])]


def apply(state, move, author=None):
    if state["status"] != "active":
        return False, "This xiangqi table is not active. Start a new table with the issue title `xiangqi|new`."
    color = state["turn"]
    raw = move.strip().lower()
    m = MOVE_RE.match(raw)
    if not m:
        return False, "Bad move format. Use from-to squares, like `h2e2` (files a-i, ranks 0-9)."
    x1, y1 = ord(m.group(1)) - 97, int(m.group(2))
    x2, y2 = ord(m.group(3)) - 97, int(m.group(4))
    legal = _legal(state, color)
    hit = [mv for mv in legal if mv == (x1, y1, x2, y2)]
    if not hit:
        return False, f"Illegal move `{raw}`."
    b = [row[:] for row in state["board"]]
    b[y2][x2] = b[y1][x1]
    b[y1][x1] = "."
    state["board"] = b
    state["turn"] = "b" if color == "r" else "r"
    state["last_move"] = raw
    state["last_move_by"] = author
    nxt = state["turn"]
    moves = _legal(state, nxt)
    check = _in_check(state["board"], nxt)
    label = "Red" if nxt == "r" else "Black"
    if not moves:
        state["status"] = "finished"
        state["winner"] = "Red" if color == "r" else "Black"
        kind = "Checkmate" if check else "Stalemate (no legal moves)"
        return True, f"{kind}! {state['winner']} wins. Start a new table with `xiangqi|new`."
    return True, f"Move `{raw}` played. {label} to move" + (" — check!" if check else ".")


def turn_name(state):
    return "Red" if state["turn"] == "r" else "Black"
