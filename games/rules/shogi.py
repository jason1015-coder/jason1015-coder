"""Shogi 9x9: board moves, promotion, drops, check, checkmate."""

import re

START = [
    "lnsgkgsnl",  # rank a (white back rank)
    ".r.....b.",  # rank b: white rook 8b, bishop 2b
    "ppppppppp",  # rank c
    ".........",
    ".........",
    ".........",
    "PPPPPPPPP",  # rank g
    ".B.....R.",  # rank h: black bishop 8h, rook 2h
    "LNSGKGSNL",  # rank i (black back rank)
]
FILES = "123456789"
RANKS = "abcdefghi"

MOVE_RE = re.compile(r"^([1-9])([a-i])([1-9])([a-i])(\+)?$")
DROP_RE = re.compile(r"^([PLNSGBRplnsgbr])\*([1-9])([a-i])$")

GOLD = [(0, -1), (1, -1), (-1, -1), (1, 0), (-1, 0), (0, 1)]
SILVER = [(0, -1), (1, -1), (-1, -1), (1, 1), (-1, 1)]
KNIGHT = [(1, -2), (-1, -2)]
LANCE = [(0, -1)]
PAWN = [(0, -1)]
BISHOP = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
ROOK = [(1, 0), (-1, 0), (0, 1), (0, -1)]
KING = GOLD + [(1, 1), (-1, 1)]
PROMOTABLE = "PLNSBR"


def _is_black(p):
    return p.isupper()


def _promoted(p):
    return p.startswith("+")


def _base(p):
    return p.lstrip("+").upper()


def new():
    return {
        "status": "active",
        "turn": "b",  # black (sente) first
        "board": [list(row) for row in START],  # board[y][x], y=0 is rank a (top)
        "hands": {"b": {}, "w": {}},
        "winner": None,
    }


def _sq(file_ch, rank_ch):
    return 9 - int(file_ch), RANKS.index(rank_ch)


def _name(x, y):
    return str(9 - x) + RANKS[y]


def _inside(x, y):
    return 0 <= x < 9 and 0 <= y < 9


def _piece_moves(p, x, y):
    """Pseudo moves for a piece sitting at (x, y). Returns (targets, sliding)."""
    black = _is_black(p)
    sym = 1 if black else -1
    base = _base(p)
    prom = _promoted(p)
    if base == "K":
        offs, slide = KING, False
    elif base == "G" or (prom and base in "PLNS"):
        offs, slide = GOLD, False
    elif base == "S":
        offs, slide = SILVER, False
    elif base == "N":
        offs, slide = KNIGHT, False
    elif base == "L":
        offs, slide = LANCE, True
    elif base == "P":
        offs, slide = PAWN, False
    elif base == "B":
        offs, slide = (BISHOP + KING) if prom else BISHOP, bool(prom) is False or True
        offs, slide = ((BISHOP + KING), False) if prom else (BISHOP, True)
    elif base == "R":
        offs, slide = ((ROOK + BISHOP), False) if prom else (ROOK, True)
    else:
        return [], False
    return [(x + dx, y + dy * sym) for dx, dy in offs], slide


def _zones(color, y):
    return y <= 2 if color == "b" else y >= 6


def _promoted_piece(p):
    if _promoted(p):
        return p
    return "+" + p


def _unpromoted(p):
    return p.lstrip("+")


def _pseudo_board(state, color):
    """All pseudo board moves: list of (x1, y1, x2, y2, promote_choices)."""
    board = state["board"]
    out = []
    for y in range(9):
        for x in range(9):
            p = board[y][x]
            if p == "." or _is_black(p) != (color == "b"):
                continue
            targets, slide = _piece_moves(p, x, y)
            base = _base(p)
            can_prom = base in PROMOTABLE and not _promoted(p)
            for tx, ty in targets:
                nx, ny = tx, ty
                while _inside(nx, ny):
                    t = board[ny][nx]
                    if t != "." and _is_black(t) == (color == "b"):
                        break
                    choices = [False]
                    if can_prom and (_zones(color, y) or _zones(color, ny)):
                        choices = [False, True]
                    out.append((x, y, nx, ny, choices))
                    if t != "." or not slide:
                        break
                    nx += (tx - x)
                    ny += (ty - y)
    return out


def _drop_targets(hand):
    return [pt for pt in hand if hand[pt] > 0]


def _king_pos(board, color):
    king = "K" if color == "b" else "k"
    for y in range(9):
        for x in range(9):
            if board[y][x] == king:
                return x, y
    return None


def _attacked(board, tx, ty, by):
    """True when `by` attacks (tx, ty) with any board piece."""
    for y in range(9):
        for x in range(9):
            p = board[y][x]
            if p == "." or _is_black(p) != (by == "b"):
                continue
            targets, slide = _piece_moves(p, x, y)
            for ax, ay in targets:
                nx, ny = ax, ay
                while _inside(nx, ny):
                    if (nx, ny) == (tx, ty):
                        return True
                    if board[ny][nx] != ".":
                        break
                    if not slide:
                        break
                    nx += (ax - x)
                    ny += (ay - y)
    return False


def _in_check(board, color):
    k = _king_pos(board, color)
    if not k:
        return True
    return _attacked(board, k[0], k[1], "w" if color == "b" else "b")


def _do_board_move(state, x1, y1, x2, y2, promote):
    b = [row[:] for row in state["board"]]
    p = b[y1][x1]
    captured = b[y2][x2]
    b[y1][x1] = "."
    np = _promoted_piece(p) if promote else p
    b[y2][x2] = np
    hands = {k: dict(v) for k, v in state["hands"].items()}
    if captured != ".":
        base = _base(captured)
        side = "b" if _is_black(p) else "w"
        hands[side][base] = hands[side].get(base, 0) + 1
    return b, hands, captured


def _do_drop(state, side, kind, x, y):
    b = [row[:] for row in state["board"]]
    b[y][x] = kind if side == "b" else kind.lower()
    hands = {k: dict(v) for k, v in state["hands"].items()}
    hands[side][kind] -= 1
    if hands[side][kind] == 0:
        del hands[side][kind]
    return b, hands


def _all_legal(state, color):
    """Return list of moves as tuples ('move', x1,y1,x2,y2, promo) or ('drop', kind, x, y)."""
    board = state["board"]
    legal = []
    for x1, y1, x2, y2, choices in _pseudo_board(state, color):
        p = board[y1][x1]
        base = _base(p)
        forced = False
        if base in ("P", "L") and (y2 == 0 if color == "b" else y2 == 8):
            forced = True
        if base == "N" and (y2 <= 1 if color == "b" else y2 >= 7):
            forced = True
        if forced and not (_base(p) in PROMOTABLE and not _promoted(p)):
            continue  # dead piece cannot move (should not happen)
        for promote in choices:
            if forced and not promote:
                continue
            b, _, _ = _do_board_move(state, x1, y1, x2, y2, promote)
            if not _in_check(b, color):
                legal.append(("move", x1, y1, x2, y2, promote))
    hand = state["hands"][color]
    for kind, count in hand.items():
        if count <= 0:
            continue
        for y in range(9):
            for x in range(9):
                if board[y][x] != ".":
                    continue
                if kind in ("P", "L") and (y == 0 if color == "b" else y == 8):
                    continue
                if kind == "N" and (y <= 1 if color == "b" else y >= 7):
                    continue
                if kind == "P":
                    pawn = "P" if color == "b" else "p"
                    if any(board[yy][x] == pawn for yy in range(9)):
                        continue  # nifu
                b, _ = _do_drop(state, color, kind, x, y)
                if not _in_check(b, color):
                    legal.append(("drop", kind, x, y))
    return legal


def legal_moves(state):
    if state["status"] != "active":
        return []
    out = []
    for mv in _all_legal(state, state["turn"]):
        if mv[0] == "move":
            _, x1, y1, x2, y2, promote = mv
            out.append(_name(x1, y1) + _name(x2, y2) + ("+" if promote else ""))
        else:
            _, kind, x, y = mv
            out.append(kind + "*" + _name(x, y))
    return out


def apply(state, move, author=None):
    if state["status"] != "active":
        return False, "This shogi table is not active. Start a new table with the issue title `shogi|new`."
    color = state["turn"]
    raw = move.strip()
    legal = _all_legal(state, color)
    low = raw.lower()
    auto_promo = False
    if DROP_RE.match(low) or DROP_RE.match(raw):
        m = DROP_RE.match(raw)
        if not m:
            return False, "Bad drop format. Use `P*5e` (piece letter, star, file 1-9, rank a-i)."
        x, y = _sq(m.group(2), m.group(3))
        kind = m.group(1).upper()
        hit = [mv for mv in legal if mv == ("drop", kind, x, y)]
        if not hit:
            why = ""
            if state["hands"][color].get(kind, 0) <= 0:
                why = f" You have no {kind} in hand."
            elif state["board"][y][x] != ".":
                why = " That square is not empty."
            elif kind == "P" and any(
                state["board"][yy][x] == ("P" if color == "b" else "p") for yy in range(9)
            ):
                why = " Two pawns on one file are not allowed (nifu)."
            elif kind in ("P", "L", "N") and (
                (y == 0 if color == "b" else y == 8)
                or (kind == "N" and (y <= 1 if color == "b" else y >= 7))
            ):
                why = " That piece cannot be dropped on the last rank(s)."
            elif _in_check(_do_drop(state, color, kind, x, y)[0], color):
                why = " You would leave your king in check."
            return False, f"Illegal drop `{raw}`.{why}"
        b, hands = _do_drop(state, color, kind, x, y)
        state["board"] = b
        state["hands"] = hands
        state["last_move"] = kind + "*" + _name(x, y)
    else:
        m = MOVE_RE.match(low)
        if not m:
            return False, "Bad move format. Use from-to squares like `7g7f`, with `+` to promote (`7g7f+`), or a drop like `P*5e`."
        x1, y1 = _sq(m.group(1), m.group(2))
        x2, y2 = _sq(m.group(3), m.group(4))
        promote = bool(m.group(5))
        hit = [mv for mv in legal if mv == ("move", x1, y1, x2, y2, promote)]
        if not hit:
            # try auto-promotion when promotion is forced or when the user omitted it
            if not promote:
                hit = [mv for mv in legal if mv == ("move", x1, y1, x2, y2, True)]
                auto_promo = bool(hit)
            if not hit:
                return False, f"Illegal move `{raw}`."
        mv = hit[0]
        promote = mv[5]
        b, hands, captured = _do_board_move(state, x1, y1, x2, y2, promote)
        state["board"] = b
        state["hands"] = hands
        state["last_move"] = _name(x1, y1) + _name(x2, y2) + ("+" if promote else "")
    state["last_move_by"] = author
    state["turn"] = "w" if color == "b" else "b"
    nxt = state["turn"]
    label = "Black (sente)" if nxt == "b" else "White (gote)"
    check = _in_check(state["board"], nxt)
    if not _all_legal(state, nxt):
        state["status"] = "finished"
        state["winner"] = "Black" if color == "b" else "White"
        kind = "Checkmate" if check else "No legal moves"
        return True, f"{kind}! {state['winner']} wins. Start a new table with `shogi|new`."
    note = " (auto-promoted)" if auto_promo else ""
    return True, f"Move `{state['last_move']}` played{note}. {label} to move" + (" — check!" if check else ".")


def turn_name(state):
    return "Black (sente)" if state["turn"] == "b" else "White (gote)"
