"""Chess: standard legal moves, castling, en passant, promotion, checkmate."""

import re

START = [
    "rnbqkbnr",
    "pppppppp",
    "........",
    "........",
    "........",
    "........",
    "PPPPPPPP",
    "RNBQKBNR",
]
MOVE_RE = re.compile(r"^([a-h][1-8])([a-h][1-8])([qrbn])?$")
KNIGHT = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]
KING = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
BISHOP = [(1, 1), (1, -1), (-1, -1), (-1, 1)]
ROOK = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def new():
    return {
        "status": "active",
        "turn": "w",
        "board": [list(row) for row in START],
        "castling": "KQkq",
        "ep": None,
        "halfmove": 0,
        "fullmove": 1,
        "winner": None,
    }


def _color(p):
    return "w" if p.isupper() else "b"


def _sq(name):
    return ord(name[0]) - 97, 8 - int(name[1])


def _name(x, y):
    return "abcdefgh"[x] + str(8 - y)


def _inside(x, y):
    return 0 <= x < 8 and 0 <= y < 8


def _attacked(board, x, y, by):
    py = y - 1 if by == "b" else y + 1
    for px in (x - 1, x + 1):
        if _inside(px, py) and board[py][px] == ("p" if by == "b" else "P"):
            return True
    for dx, dy in KNIGHT:
        nx, ny = x + dx, y + dy
        if _inside(nx, ny) and board[ny][nx] == ("n" if by == "b" else "N"):
            return True
    for dx, dy in KING:
        nx, ny = x + dx, y + dy
        if _inside(nx, ny) and board[ny][nx] == ("k" if by == "b" else "K"):
            return True
    for dirs, pieces in ((BISHOP, "bq"), (ROOK, "rq")):
        for dx, dy in dirs:
            nx, ny = x + dx, y + dy
            while _inside(nx, ny):
                p = board[ny][nx]
                if p != ".":
                    if _color(p) == by and p.lower() in pieces:
                        return True
                    break
                nx += dx
                ny += dy
    return False


def _find_king(board, color):
    king = "K" if color == "w" else "k"
    for y in range(8):
        for x in range(8):
            if board[y][x] == king:
                return x, y
    return None


def _in_check(board, color):
    k = _find_king(board, color)
    if not k:
        return False
    return _attacked(board, k[0], k[1], "b" if color == "w" else "w")


def _pseudo(board, color, castling, ep):
    moves = []
    for y in range(8):
        for x in range(8):
            p = board[y][x]
            if p == "." or _color(p) != color:
                continue
            pt = p.lower()
            if pt == "p":
                d = -1 if color == "w" else 1
                ny = y + d
                if _inside(x, ny) and board[ny][x] == ".":
                    moves.append((x, y, x, ny, ny in (0, 7)))
                    sy = y + 2 * d
                    if y == (6 if color == "w" else 1) and board[sy][x] == ".":
                        moves.append((x, y, x, sy, False))
                for dx in (-1, 1):
                    nx = x + dx
                    if not _inside(nx, ny):
                        continue
                    t = board[ny][nx]
                    if t != "." and _color(t) != color:
                        moves.append((x, y, nx, ny, ny in (0, 7)))
                    elif ep == [nx, ny] and t == ".":
                        moves.append((x, y, nx, ny, False))
            elif pt == "n":
                for dx, dy in KNIGHT:
                    nx, ny = x + dx, y + dy
                    if _inside(nx, ny):
                        t = board[ny][nx]
                        if t == "." or _color(t) != color:
                            moves.append((x, y, nx, ny, False))
            elif pt == "k":
                for dx, dy in KING:
                    nx, ny = x + dx, y + dy
                    if _inside(nx, ny):
                        t = board[ny][nx]
                        if t == "." or _color(t) != color:
                            moves.append((x, y, nx, ny, False))
                row = 7 if color == "w" else 0
                opp = "b" if color == "w" else "w"
                rights = ("K" if color == "w" else "k"), ("Q" if color == "w" else "q")
                if x == 4 and y == row:
                    if (
                        rights[0] in castling
                        and board[row][5] == "."
                        and board[row][6] == "."
                        and board[row][7] == ("R" if color == "w" else "r")
                        and not _attacked(board, 4, row, opp)
                        and not _attacked(board, 5, row, opp)
                        and not _attacked(board, 6, row, opp)
                    ):
                        moves.append((4, row, 6, row, False))
                    if (
                        rights[1] in castling
                        and board[row][3] == "."
                        and board[row][2] == "."
                        and board[row][1] == "."
                        and board[row][0] == ("R" if color == "w" else "r")
                        and not _attacked(board, 4, row, opp)
                        and not _attacked(board, 3, row, opp)
                        and not _attacked(board, 2, row, opp)
                    ):
                        moves.append((4, row, 2, row, False))
            else:
                dirs = {"b": BISHOP, "r": ROOK, "q": BISHOP + ROOK}[pt]
                for dx, dy in dirs:
                    nx, ny = x + dx, y + dy
                    while _inside(nx, ny):
                        t = board[ny][nx]
                        if t == ".":
                            moves.append((x, y, nx, ny, False))
                        else:
                            if _color(t) != color:
                                moves.append((x, y, nx, ny, False))
                            break
                        nx += dx
                        ny += dy
    return moves


def _make(board, mv, castling, ep, color, promo="q"):
    """Play a pseudo move on a copy of the board. Return new board/castling/ep."""
    b = [row[:] for row in board]
    x1, y1, x2, y2, is_promo = mv
    p = b[y1][x1]
    pt = p.lower()
    b[y1][x1] = "."
    # en passant capture
    if pt == "p" and x1 != x2 and b[y2][x2] == ".":
        b[y1][x2] = "."
    b[y2][x2] = (promo.upper() if color == "w" else promo) if is_promo else p
    # castling rook move
    if pt == "k" and abs(x2 - x1) == 2:
        row = y1
        if x2 == 6:
            b[row][5] = b[row][7]
            b[row][7] = "."
        else:
            b[row][3] = b[row][0]
            b[row][0] = "."
    # castling rights
    c = castling
    if pt == "k":
        c = c.replace("K" if color == "w" else "k", "")
        c = c.replace("Q" if color == "w" else "q", "")
    for sq, right in (("h1", "K"), ("a1", "Q"), ("h8", "k"), ("a8", "q")):
        if (x1, y1) == _sq(sq) or (x2, y2) == _sq(sq):
            c = c.replace(right, "")
    new_ep = None
    if pt == "p" and abs(y2 - y1) == 2:
        new_ep = [x1, (y1 + y2) // 2]
    return b, c, new_ep


def _legal(state, color):
    b0 = state["board"]
    out = []
    for mv in _pseudo(b0, color, state["castling"], state["ep"]):
        promo = "q" if mv[4] else None
        b, c, ep = _make(b0, mv, state["castling"], state["ep"], color, promo)
        if not _in_check(b, color):
            out.append(mv)
    return out


def legal_moves(state):
    if state["status"] != "active":
        return []
    return [_name(m[0], m[1]) + _name(m[2], m[3]) for m in _legal(state, state["turn"])]


def apply(state, move, author=None):
    if state["status"] != "active":
        return False, "This chess table is not active. Start a new table with the issue title `chess|new`."
    color = state["turn"]
    raw = move.strip().lower()
    m = MOVE_RE.match(raw)
    if not m:
        return False, "Bad move format. Use from-to squares, like `e2e4`. Promotion: `e7e8q`."
    x1, y1 = _sq(m.group(1))
    x2, y2 = _sq(m.group(2))
    legal = _legal(state, color)
    hit = [mv for mv in legal if (mv[0], mv[1], mv[2], mv[3]) == (x1, y1, x2, y2)]
    if not hit:
        return False, f"Illegal move `{raw}`."
    mv = hit[0]
    if mv[4]:
        promo = m.group(3) or "q"
    else:
        if m.group(3):
            return False, "This move is not a promotion. Remove the extra letter."
        promo = None
    b, c, ep = _make(state["board"], mv, state["castling"], state["ep"], color, promo or "q")
    state["board"] = b
    state["castling"] = c
    state["ep"] = ep
    state["halfmove"] = 0 if (state["board"][y2][x2].lower() == "p" or state["board"][y2][x2] != "." and raw[0] != raw[2]) else state["halfmove"] + 1
    if color == "b":
        state["fullmove"] += 1
    state["turn"] = "b" if color == "w" else "w"
    state["last_move"] = raw
    state["last_move_by"] = author
    nxt = state["turn"]
    moves = _legal(state, nxt)
    check = _in_check(state["board"], nxt)
    label = "White" if nxt == "w" else "Black"
    if not moves:
        state["status"] = "finished"
        if check:
            state["winner"] = "White" if color == "w" else "Black"
            return True, f"Checkmate! {state['winner']} wins. Start a new table with `chess|new`."
        state["winner"] = None
        return True, "Stalemate. The game is a draw. Start a new table with `chess|new`."
    return True, f"Move `{raw}` played. {label} to move" + (" — check!" if check else ".")


def turn_name(state):
    return "White" if state["turn"] == "w" else "Black"
