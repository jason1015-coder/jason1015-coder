"""English draughts / checkers 8x8: forced captures, multi-jumps, kings."""

import re

MOVE_RE = re.compile(r"^[a-h][1-8](?:[a-h][1-8])+$")
DIAG = [(1, 1), (1, -1), (-1, 1), (-1, -1)]


def new():
    board = [["." for _ in range(8)] for _ in range(8)]  # board[y][x], y=0 is rank 8 (top)
    for y in range(8):
        for x in range(8):
            if (x + (8 - y)) % 2 == 1:  # dark square
                if y <= 2:
                    board[y][x] = "b"
                elif y >= 5:
                    board[y][x] = "w"
    return {
        "status": "active",
        "turn": "w",
        "board": board,
        "winner": None,
    }


def _color(p):
    return "w" if p in "wW" else "b"


def _inside(x, y):
    return 0 <= x < 8 and 0 <= y < 8


def _sq(name):
    return ord(name[0]) - 97, 8 - int(name[1])


def _name(x, y):
    return "abcdefgh"[x] + str(8 - y)


def _captures_from(board, x, y, p):
    """All full capture sequences starting at (x, y) for piece p."""
    color = _color(p)
    king = p in "WK"
    fwd = [-1, -1] if color == "w" else [1, 1]
    dirs = DIAG if king else [(-1, fwd[0]), (1, fwd[1])]
    seqs = []

    def walk(b, cx, cy, piece, path, captured, promoted_at_end):
        moved = False
        for dx, dy in dirs:
            mx, my = cx + dx, cy + dy
            tx, ty = cx + 2 * dx, cy + 2 * dy
            if not _inside(tx, ty):
                continue
            mid = b[my][mx]
            if mid == "." or _color(mid) == color or (mx, my) in captured:
                continue
            if b[ty][tx] != ".":
                continue
            b2 = [row[:] for row in b]
            b2[my][mx] = "."
            b2[cy][cx] = "."
            b2[ty][tx] = piece
            new_piece = piece
            became_king = False
            if not king and ty in (0, 7):
                new_piece = piece.upper()
                became_king = True
            moved = True
            if became_king:
                seqs.append((path + [(tx, ty)], captured | {(mx, my)}))
                b2[ty][tx] = "."
            else:
                sub = walk(b2, tx, ty, new_piece, path + [(tx, ty)], captured | {(mx, my)}, False)
                if not sub:
                    seqs.append((path + [(tx, ty)], captured | {(mx, my)}))
                else:
                    seqs.extend(sub)
            b2[ty][tx] = "."
        if not moved and len(path) > 0 and not promoted_at_end:
            pass

    if not _inside(x, y) or board[y][x] == ".":
        return []
    walk(board, x, y, p, [], set(), False)
    return seqs


def _simple_from(board, x, y, p):
    color = _color(p)
    king = p in "WK"
    dy = -1 if color == "w" else 1
    dirs = DIAG if king else [(-1, dy), (1, dy)]
    out = []
    for dx, ddy in dirs:
        nx, ny = x + dx, y + ddy
        if _inside(nx, ny) and board[ny][nx] == ".":
            out.append([(nx, ny)])
    return out


def _all_moves(board, color):
    """Return list of (path, is_capture) for a colour. Captures are forced."""
    caps = []
    simples = []
    for y in range(8):
        for x in range(8):
            p = board[y][x]
            if p == "." or _color(p) != color:
                continue
            for path, _ in _captures_from(board, x, y, p):
                caps.append(([(x, y)] + path, True))
            for path in _simple_from(board, x, y, p):
                simples.append(([(x, y)] + path, False))
    return caps if caps else simples


def legal_moves(state):
    if state["status"] != "active":
        return []
    return ["".join(_name(x, y) for x, y in path) for path, _ in _all_moves(state["board"], state["turn"])]


def apply(state, move, author=None):
    if state["status"] != "active":
        return False, "This checkers table is not active. Start a new table with the issue title `checkers|new`."
    color = state["turn"]
    raw = move.strip().lower().replace(" ", "")
    if not MOVE_RE.match(raw):
        return False, "Bad move format. Use square to square, like `c3d4`. Multi-jump: `c3e5g7`."
    pts = [_sq(raw[i:i + 2]) for i in range(0, len(raw), 2)]
    path = [pts[0]] + pts[1:]
    for x, y in path:
        if not _inside(x, y) or (x + (8 - y)) % 2 != 1:
            return False, f"Illegal move `{raw}`: square `{_name(x, y)}` is not a playable dark square."
    allm = _all_moves(state["board"], color)
    hit = [m for m in allm if m[0] == path]
    if not hit:
        caps = [m for m in allm if m[1]]
        if caps:
            return False, f"Illegal move `{raw}`. A capture is available, and captures are forced: {', '.join('`' + '->'.join(_name(x, y) for x, y in m[0]) + '`' for m in caps)}."
        return False, f"Illegal move `{raw}`."
    b = [row[:] for row in state["board"]]
    p = b[path[0][1]][path[0][0]]
    b[path[0][1]][path[0][0]] = "."
    for i in range(1, len(path)):
        cx, cy = path[i]
        px, py = path[i - 1]
        if abs(cx - px) == 2:
            b[(cy + py) // 2][(cx + px) // 2] = "."
        b[cy][cx] = p
        if p == "w" and cy == 0:
            p = "W"
            b[cy][cx] = p
        elif p == "b" and cy == 7:
            p = "B"
            b[cy][cx] = p
    state["board"] = b
    state["turn"] = "b" if color == "w" else "w"
    state["last_move"] = "->".join(_name(x, y) for x, y in path)
    state["last_move_by"] = author
    nxt = state["turn"]
    label = "White" if nxt == "w" else "Black"
    if not _all_moves(b, nxt):
        state["status"] = "finished"
        state["winner"] = "White" if color == "w" else "Black"
        return True, f"{state['winner']} wins! Start a new table with `checkers|new`."
    return True, f"Move `{state['last_move']}` played. {label} to move."


def turn_name(state):
    return "White" if state["turn"] == "w" else "Black"
