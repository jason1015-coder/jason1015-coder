"""SVG graphics for the seven game tables.

Each table page embeds one SVG board. The engine redraws it after every move.
All graphics use only standard SVG elements and no scripts or external files.
"""

import os
import re
from html import escape

from . import INFO

ACCENT = {
    "go": "#e0b422",
    "xiangqi": "#d64545",
    "chess": "#58a6ff",
    "shogi": "#e07a5f",
    "checkers": "#c9a227",
    "four-player-chess": "#3a9b5c",
    "mahjong": "#2f9e78",
}
ICON = {
    "go": "●",
    "xiangqi": "帥",
    "chess": "♞",
    "shogi": "歩",
    "checkers": "◉",
    "four-player-chess": "♛",
    "mahjong": "中",
}
DISPLAY_WIDTH = {
    "go": 672,
    "xiangqi": 620,
    "chess": 640,
    "shogi": 660,
    "checkers": 640,
    "four-player-chess": 640,
    "mahjong": 980,
}

FONT = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
SYMBOL_FONT = "'Segoe UI Symbol', 'Noto Sans Symbols 2', 'DejaVu Sans', serif"
CJK_FONT = "'Noto Serif CJK SC', 'Songti SC', 'SimSun', 'Yu Mincho', serif"
SANS_CJK = "'Noto Sans CJK SC', 'Microsoft YaHei', 'PingFang SC', Arial, sans-serif"


def _t(s):
    return escape(str(s), quote=True)


def _doc(w, h, title, desc, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="ttl dsc">\n'
        f'  <title id="ttl">{_t(title)}</title>\n'
        f'  <desc id="dsc">{_t(desc)}</desc>\n'
        + "\n".join("  " + line for line in body) +
        "\n</svg>\n"
    )


def _empty(game):
    name = INFO[game][0]
    accent = ACCENT[game]
    w, h = 640, 190
    body = [
        f'<rect width="{w}" height="{h}" rx="14" fill="#0d1117"/>',
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="13" fill="none" stroke="#30363d"/>',
        f'<rect x="0" y="0" width="10" height="{h}" rx="5" fill="{accent}"/>',
        f'<text x="70" y="100" font-family="{CJK_FONT}" font-size="64" fill="{accent}" '
        f'text-anchor="middle" dominant-baseline="central">{_t(ICON[game])}</text>',
        f'<text x="130" y="76" font-family="{FONT}" font-size="26" font-weight="700" '
        f'fill="#f0f6fc">{_t(name)}</text>',
        f'<text x="130" y="112" font-family="{FONT}" font-size="15" fill="#8b949e">'
        f'NO ACTIVE TABLE</text>',
        f'<text x="130" y="140" font-family="{FONT}" font-size="14" fill="#c9d1d9">'
        f'There is one table per game. It resets after 5 days with no move.</text>',
    ]
    return _doc(w, h, f"{name}: no active table",
                f"{name} has no active table. There is one table per game.", body)


# --------------------------------------------------------------------------- chess

CHESS_GLYPH = {
    "K": "♔", "Q": "♕", "R": "♖", "B": "♗", "N": "♘", "P": "♙",
    "k": "♚", "q": "♛", "r": "♜", "b": "♝", "n": "♞", "p": "♟",
}


def chess(state):
    w = h = 640
    cell = 68
    ox = oy = 48
    bw = cell * 8
    body = [
        f'<rect width="{w}" height="{h}" fill="#0d1117"/>',
        f'<rect x="{ox - 8}" y="{oy - 8}" width="{bw + 16}" height="{bw + 16}" rx="6" fill="#4a3423"/>',
    ]
    last = state.get("last_move") or ""
    m = re.match(r"^([a-h][1-8])([a-h][1-8])[qrbn]?$", last)
    marks = set()
    if m:
        for sq in m.groups():
            marks.add((ord(sq[0]) - 97, 8 - int(sq[1])))

    for y in range(8):
        for x in range(8):
            light = (x + y) % 2 == 0
            body.append(
                f'<rect x="{ox + x * cell}" y="{oy + y * cell}" width="{cell}" height="{cell}" '
                f'fill="{"#f0d9b5" if light else "#b58863"}"/>'
            )
            if (x, y) in marks:
                body.append(
                    f'<rect x="{ox + x * cell + 2}" y="{oy + y * cell + 2}" '
                    f'width="{cell - 4}" height="{cell - 4}" fill="none" stroke="#f2c14e" stroke-width="4"/>'
                )

    for x in range(8):
        cx = ox + x * cell + cell / 2
        body.append(f'<text x="{cx}" y="{oy + bw + 22}" font-family="{FONT}" font-size="14" '
                    f'fill="#c9d1d9" text-anchor="middle">{chr(97 + x)}</text>')
    for y in range(8):
        cy = oy + y * cell + cell / 2 + 5
        body.append(f'<text x="{ox - 22}" y="{cy}" font-family="{FONT}" font-size="14" '
                    f'fill="#c9d1d9" text-anchor="middle">{8 - y}</text>')

    for y, row in enumerate(state["board"]):
        for x, p in enumerate(row):
            if p == ".":
                continue
            cx = ox + x * cell + cell / 2
            cy = oy + y * cell + cell / 2
            white = p.isupper()
            fill = "#fbfbf5" if white else "#1b1b1b"
            stroke = "#111111" if white else "#000000"
            body.append(
                f'<text x="{cx}" y="{cy + 2}" font-family="{SYMBOL_FONT}" font-size="54" '
                f'fill="{fill}" stroke="{stroke}" stroke-width="1.4" paint-order="stroke" '
                f'text-anchor="middle" dominant-baseline="central">{CHESS_GLYPH[p]}</text>'
            )
    turn = "White" if state.get("turn") == "w" else "Black"
    return _doc(w, h, f"Chess board, {turn} to move",
                f"Chess board with {turn} to move" + (f", last move {last}" if last else "") + ".", body)


# -------------------------------------------------------------------------- xiangqi

XIANGQI_GLYPH = {
    "K": "帥", "A": "仕", "B": "相", "N": "馬", "R": "車", "C": "炮", "P": "兵",
    "k": "將", "a": "士", "b": "象", "n": "馬", "r": "車", "c": "砲", "p": "卒",
}


def xiangqi(state):
    w, h = 620, 668
    cell = 60
    ox = (w - cell * 8) // 2
    oy = 64
    bw, bh = cell * 8, cell * 9
    body = [
        f'<rect width="{w}" height="{h}" fill="#0d1117"/>',
        f'<rect x="{ox - 30}" y="{oy - 30}" width="{bw + 60}" height="{bh + 60}" rx="10" '
        f'fill="#e9c98a" stroke="#5a3d1f" stroke-width="4"/>',
    ]
    line = "#4a3218"
    for d in range(10):
        y = oy + d * cell
        body.append(f'<line x1="{ox}" y1="{y}" x2="{ox + bw}" y2="{y}" stroke="{line}" stroke-width="1.8"/>')
    # Outer verticals, then inner verticals split at the river.
    for x in range(9):
        cx = ox + x * cell
        if x in (0, 8):
            body.append(f'<line x1="{cx}" y1="{oy}" x2="{cx}" y2="{oy + bh}" stroke="{line}" stroke-width="1.8"/>')
        else:
            body.append(f'<line x1="{cx}" y1="{oy}" x2="{cx}" y2="{oy + 4 * cell}" stroke="{line}" stroke-width="1.8"/>')
            body.append(f'<line x1="{cx}" y1="{oy + 5 * cell}" x2="{cx}" y2="{oy + bh}" stroke="{line}" stroke-width="1.8"/>')
    body.append(f'<rect x="{ox - 5}" y="{oy - 5}" width="{bw + 10}" height="{bh + 10}" fill="none" '
                f'stroke="{line}" stroke-width="3"/>')
    # Palaces.
    for y0 in (0, 7):
        body.append(f'<line x1="{ox + 3 * cell}" y1="{oy + y0 * cell}" x2="{ox + 5 * cell}" '
                    f'y2="{oy + (y0 + 2) * cell}" stroke="{line}" stroke-width="1.6"/>')
        body.append(f'<line x1="{ox + 5 * cell}" y1="{oy + y0 * cell}" x2="{ox + 3 * cell}" '
                    f'y2="{oy + (y0 + 2) * cell}" stroke="{line}" stroke-width="1.6"/>')
    # River text.
    river_y = oy + 4.5 * cell + 7
    body.append(f'<text x="{ox + 2 * cell}" y="{river_y}" font-family="{CJK_FONT}" font-size="26" '
                f'fill="#6b4a24" text-anchor="middle" opacity="0.75">楚 河</text>')
    body.append(f'<text x="{ox + 6 * cell}" y="{river_y}" font-family="{CJK_FONT}" font-size="26" '
                f'fill="#6b4a24" text-anchor="middle" opacity="0.75">漢 界</text>')
    # Coordinates.
    for x in range(9):
        body.append(f'<text x="{ox + x * cell}" y="{oy + bh + 42}" font-family="{FONT}" font-size="13" '
                    f'fill="#c9d1d9" text-anchor="middle">{chr(97 + x)}</text>')
    for d in range(10):
        body.append(f'<text x="{ox - 44}" y="{oy + d * cell + 5}" font-family="{FONT}" font-size="13" '
                    f'fill="#c9d1d9" text-anchor="middle">{9 - d}</text>')

    last = (state.get("last_move") or "").lower()
    m = re.match(r"^[a-i][0-9]([a-i])([0-9])$", last)
    mark = (ord(m.group(1)) - 97, int(m.group(2))) if m else None
    for rank, row in enumerate(state["board"]):
        for x, p in enumerate(row):
            if p == ".":
                continue
            cx = ox + x * cell
            cy = oy + (9 - rank) * cell
            red = p.isupper()
            color = "#b22222" if red else "#1b1b1b"
            if mark == (x, rank):
                body.append(f'<circle cx="{cx}" cy="{cy}" r="29" fill="none" stroke="#f2c14e" stroke-width="4"/>')
            body.append(f'<circle cx="{cx}" cy="{cy}" r="26" fill="#fbf0d9" stroke="{color}" stroke-width="2.6"/>')
            body.append(f'<circle cx="{cx}" cy="{cy}" r="21" fill="none" stroke="{color}" stroke-width="1.2"/>')
            body.append(f'<text x="{cx}" y="{cy + 1}" font-family="{CJK_FONT}" font-size="30" font-weight="700" '
                        f'fill="{color}" text-anchor="middle" dominant-baseline="central">{XIANGQI_GLYPH[p]}</text>')
    turn = "Red" if state.get("turn") == "r" else "Black"
    return _doc(w, h, f"Xiangqi board, {turn} to move",
                f"Xiangqi board with {turn} to move" + (f", last move {last}" if last else "") + ".", body)


# ------------------------------------------------------------------------------ go

GO_COLS = "ABCDEFGHJKLMNOPQRST"


def go(state):
    w = h = 672
    cell = 32
    ox = oy = 48
    size = 18 * cell
    body = [
        f'<rect width="{w}" height="{h}" fill="#0d1117"/>',
        f'<rect x="{ox - 20}" y="{oy - 20}" width="{size + 40}" height="{size + 40}" rx="6" '
        f'fill="#dcb35c" stroke="#6b4a22" stroke-width="3"/>',
    ]
    for i in range(19):
        pos = i * cell
        body.append(f'<line x1="{ox + pos}" y1="{oy}" x2="{ox + pos}" y2="{oy + size}" '
                    f'stroke="#3f2d16" stroke-width="1.4"/>')
        body.append(f'<line x1="{ox}" y1="{oy + pos}" x2="{ox + size}" y2="{oy + pos}" '
                    f'stroke="#3f2d16" stroke-width="1.4"/>')
    for sy in (3, 9, 15):
        for sx in (3, 9, 15):
            body.append(f'<circle cx="{ox + sx * cell}" cy="{oy + (18 - sy) * cell}" r="4.5" fill="#3f2d16"/>')
    for i in range(19):
        body.append(f'<text x="{ox + i * cell}" y="{oy - 28}" font-family="{FONT}" font-size="11" '
                    f'fill="#c9d1d9" text-anchor="middle">{GO_COLS[i]}</text>')
        body.append(f'<text x="{ox + i * cell}" y="{oy + size + 22}" font-family="{FONT}" font-size="11" '
                    f'fill="#c9d1d9" text-anchor="middle">{GO_COLS[i]}</text>')
    for i in range(19):
        label = 19 - i
        cy = oy + i * cell + 4
        body.append(f'<text x="{ox - 30}" y="{cy}" font-family="{FONT}" font-size="11" '
                    f'fill="#c9d1d9" text-anchor="middle">{label}</text>')
        body.append(f'<text x="{ox + size + 30}" y="{cy}" font-family="{FONT}" font-size="11" '
                    f'fill="#c9d1d9" text-anchor="middle">{label}</text>')

    mark = None
    last = (state.get("last_move") or "").upper()
    m = re.match(r"^([A-HJ-T])(1[0-9]|[1-9])$", last)
    if m:
        mark = (GO_COLS.index(m.group(1)), int(m.group(2)) - 1)
    for y, row in enumerate(state["board"]):
        for x, p in enumerate(row):
            if p not in ("B", "W"):
                continue
            cx = ox + x * cell
            cy = oy + (18 - y) * cell
            body.append(f'<ellipse cx="{cx}" cy="{cy + 3}" rx="14" ry="12" fill="#000000" opacity="0.22"/>')
            if p == "B":
                body.append(f'<circle cx="{cx}" cy="{cy}" r="14" fill="#151515" stroke="#000000" stroke-width="1"/>')
                body.append(f'<circle cx="{cx - 4}" cy="{cy - 4}" r="3.5" fill="#6b6b6b" opacity="0.65"/>')
            else:
                body.append(f'<circle cx="{cx}" cy="{cy}" r="14" fill="#fafafa" stroke="#3a3a3a" stroke-width="1.2"/>')
                body.append(f'<circle cx="{cx - 4}" cy="{cy - 4}" r="4" fill="#ffffff" opacity="0.9"/>')
            if mark == (x, y):
                body.append(f'<circle cx="{cx}" cy="{cy}" r="17" fill="none" stroke="#e6b422" stroke-width="2.6"/>')
    turn = "Black" if state.get("turn") == "B" else "White"
    caps = state.get("captures", {})
    desc = (f"Go board with {turn} to move. Captures: Black {caps.get('B', 0)}, "
            f"White {caps.get('W', 0)}. Komi 7.5.")
    return _doc(w, h, f"Go board, {turn} to move", desc, body)


# --------------------------------------------------------------------------- shogi

SHOGI_KANJI = {
    "P": "歩", "L": "香", "N": "桂", "S": "銀", "G": "金",
    "B": "角", "R": "飛", "K": "玉",
}
SHOGI_PROMOTED = {
    "P": "と", "L": "杏", "N": "圭", "S": "全", "B": "馬", "R": "龍",
}
SHOGI_HAND = {
    "P": "歩", "L": "香", "N": "桂", "S": "銀", "G": "金", "B": "角", "R": "飛",
}


def _shogi_piece(cx, cy, p, cell):
    black = p.isupper()
    promoted = p.startswith("+")
    base = p.lstrip("+").upper()
    glyph = SHOGI_PROMOTED[base] if promoted else SHOGI_KANJI[base]
    hw, top, shoulder, base_y = 25, 28, 18, 26
    if black:
        pts = [(cx, cy - top), (cx + hw, cy - shoulder), (cx + hw, cy + base_y),
               (cx - hw, cy + base_y), (cx - hw, cy - shoulder)]
    else:
        pts = [(cx, cy + top), (cx + hw, cy + shoulder), (cx + hw, cy - base_y),
               (cx - hw, cy - base_y), (cx - hw, cy + shoulder)]
    fill = "#e8c48d" if promoted else "#f7e4b8"
    color = "#8a1c1c" if (promoted and black) else ("#b22222" if promoted else "#1b1b1b")
    out = [
        f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}" '
        f'stroke="#3d2a12" stroke-width="1.6"/>',
    ]
    if black:
        out.append(f'<text x="{cx}" y="{cy + 2}" font-family="{CJK_FONT}" font-size="27" font-weight="700" '
                   f'fill="{color}" text-anchor="middle" dominant-baseline="central">{glyph}</text>')
    else:
        out.append(f'<g transform="rotate(180 {cx} {cy})">'
                   f'<text x="{cx}" y="{cy + 2}" font-family="{CJK_FONT}" font-size="27" font-weight="700" '
                   f'fill="{color}" text-anchor="middle" dominant-baseline="central">{glyph}</text></g>')
    return out


def shogi(state):
    w, h = 660, 760
    cell = 64
    ox, oy = 42, 42
    size = cell * 9
    body = [
        f'<rect width="{w}" height="{h}" fill="#0d1117"/>',
        f'<rect x="{ox - 12}" y="{oy - 12}" width="{size + 24}" height="{size + 24}" rx="6" '
        f'fill="#8a612f" stroke="#4a3218" stroke-width="2"/>',
        f'<rect x="{ox}" y="{oy}" width="{size}" height="{size}" fill="#e8c47a"/>',
    ]
    for i in range(10):
        pos = i * cell
        body.append(f'<line x1="{ox + pos}" y1="{oy}" x2="{ox + pos}" y2="{oy + size}" '
                    f'stroke="#5b3d1c" stroke-width="1.6"/>')
        body.append(f'<line x1="{ox}" y1="{oy + pos}" x2="{ox + size}" y2="{oy + pos}" '
                    f'stroke="#5b3d1c" stroke-width="1.6"/>')
    for sy in (3, 6):
        for sx in (3, 6):
            body.append(f'<circle cx="{ox + sx * cell}" cy="{oy + sy * cell}" r="4" fill="#5b3d1c"/>')

    for x in range(9):
        cx = ox + x * cell + cell / 2
        label = 9 - x
        body.append(f'<text x="{cx}" y="{oy - 22}" font-family="{FONT}" font-size="13" '
                    f'fill="#c9d1d9" text-anchor="middle">{label}</text>')
        body.append(f'<text x="{cx}" y="{oy + size + 24}" font-family="{FONT}" font-size="13" '
                    f'fill="#c9d1d9" text-anchor="middle">{label}</text>')
    for y in range(9):
        cy = oy + y * cell + cell / 2 + 5
        body.append(f'<text x="{ox - 24}" y="{cy}" font-family="{FONT}" font-size="13" '
                    f'fill="#c9d1d9" text-anchor="middle">{"abcdefghi"[y]}</text>')

    marks = set()
    last = (state.get("last_move") or "").lower()
    m = re.match(r"^([1-9])([a-i])([1-9])([a-i])", last)
    if m:
        for f, r in ((m.group(1), m.group(2)), (m.group(3), m.group(4))):
            marks.add((9 - int(f), "abcdefghi".index(r)))
    dm = re.match(r"^[plnsgbr]\*([1-9])([a-i])$", last)
    if dm:
        marks.add((9 - int(dm.group(1)), "abcdefghi".index(dm.group(2))))

    for y, row in enumerate(state["board"]):
        for x, p in enumerate(row):
            if p == ".":
                continue
            cx = ox + x * cell + cell / 2
            cy = oy + y * cell + cell / 2
            if (x, y) in marks:
                body.append(f'<rect x="{ox + x * cell + 4}" y="{oy + y * cell + 4}" '
                            f'width="{cell - 8}" height="{cell - 8}" rx="4" fill="none" '
                            f'stroke="#f2c14e" stroke-width="3"/>')
            body.extend(_shogi_piece(cx, cy, p, cell))

    # Hands strip.
    body.append(f'<rect x="30" y="640" width="600" height="92" rx="10" fill="#161b22" stroke="#30363d"/>')
    for idx, (key, title) in enumerate((("b", "Sente"), ("w", "Gote"))):
        hand = state.get("hands", {}).get(key, {})
        if hand:
            text = "  ".join(f"{SHOGI_HAND.get(k, k)}×{v}" for k, v in sorted(hand.items()))
        else:
            text = "empty"
        y = 674 + idx * 32
        body.append(f'<text x="48" y="{y}" font-family="{FONT}" font-size="14" fill="#8b949e">{title}</text>')
        body.append(f'<text x="180" y="{y}" font-family="{CJK_FONT}" font-size="17" fill="#e6edf3">{_t(text)}</text>')

    turn = "Sente" if state.get("turn") == "b" else "Gote"
    return _doc(w, h, f"Shogi board, {turn} to move",
                f"Shogi board with {turn} to move" + (f", last move {last}" if last else "") + ".", body)


# ------------------------------------------------------------------------ checkers


def checkers(state):
    w = h = 640
    cell = 68
    ox = oy = 48
    bw = cell * 8
    body = [
        f'<rect width="{w}" height="{h}" fill="#0d1117"/>',
        f'<rect x="{ox - 8}" y="{oy - 8}" width="{bw + 16}" height="{bw + 16}" rx="6" fill="#3a2a1c"/>',
    ]
    marks = set()
    last = (state.get("last_move") or "").lower().replace(" ", "")
    for sq in last.split("->"):
        if re.match(r"^[a-h][1-8]$", sq):
            marks.add((ord(sq[0]) - 97, 8 - int(sq[1])))
    for y in range(8):
        for x in range(8):
            dark = (x + y) % 2 == 1
            body.append(f'<rect x="{ox + x * cell}" y="{oy + y * cell}" width="{cell}" height="{cell}" '
                        f'fill="{"#8c5b3f" if dark else "#f0d9b5"}"/>')
            if (x, y) in marks:
                body.append(f'<rect x="{ox + x * cell + 2}" y="{oy + y * cell + 2}" width="{cell - 4}" '
                            f'height="{cell - 4}" fill="none" stroke="#f2c14e" stroke-width="4"/>')
    for x in range(8):
        body.append(f'<text x="{ox + x * cell + cell / 2}" y="{oy + bw + 22}" font-family="{FONT}" font-size="14" '
                    f'fill="#c9d1d9" text-anchor="middle">{chr(97 + x)}</text>')
    for y in range(8):
        body.append(f'<text x="{ox - 22}" y="{oy + y * cell + cell / 2 + 5}" font-family="{FONT}" font-size="14" '
                    f'fill="#c9d1d9" text-anchor="middle">{8 - y}</text>')
    for y, row in enumerate(state["board"]):
        for x, p in enumerate(row):
            if p == ".":
                continue
            cx = ox + x * cell + cell / 2
            cy = oy + y * cell + cell / 2
            king = p in "WB"
            white = p in "wW"
            body.append(f'<ellipse cx="{cx}" cy="{cy + 4}" rx="25" ry="23" fill="#000000" opacity="0.22"/>')
            if white:
                body.append(f'<circle cx="{cx}" cy="{cy}" r="24" fill="#f5f0e1" stroke="#2b2b2b" stroke-width="2.4"/>')
                body.append(f'<circle cx="{cx}" cy="{cy}" r="16" fill="none" stroke="#b9ad92" stroke-width="2"/>')
            else:
                body.append(f'<circle cx="{cx}" cy="{cy}" r="24" fill="#262626" stroke="#0a0a0a" stroke-width="2.4"/>')
                body.append(f'<circle cx="{cx}" cy="{cy}" r="16" fill="none" stroke="#5a5a5a" stroke-width="2"/>')
            if king:
                crown = [(-11, 6), (-13, -6), (-5, -1), (0, -10), (5, -1), (13, -6), (11, 6)]
                pts = " ".join(f"{cx + dx},{cy + dy}" for dx, dy in crown)
                body.append(f'<polygon points="{pts}" fill="#e6b422" stroke="#5b4500" stroke-width="1.2"/>')
    turn = "White" if state.get("turn") == "w" else "Black"
    return _doc(w, h, f"Checkers board, {turn} to move",
                f"Checkers board with {turn} to move" + (f", last move {last}" if last else "") + ".", body)


# ----------------------------------------------------------------- four-player chess

FP_FILES = "abcdefghijklmn"
FP_COLORS = {"r": "#d64545", "b": "#3b7dd8", "y": "#e6b422", "g": "#3a9b5c"}
FP_TEXT = {"r": "#ffffff", "b": "#ffffff", "y": "#3a2b00", "g": "#ffffff"}
FP_TINT = {
    "r": ("#f7d6d3", "#e9b7b2"),
    "b": ("#d7e6f9", "#b9d2f0"),
    "y": ("#fbf0c8", "#f0e19f"),
    "g": ("#d5f0da", "#b7e0c0"),
}


def _fp_valid(x, y):
    if not (0 <= x < 14 and 0 <= y < 14):
        return False
    if x <= 2 and (y <= 2 or y >= 11):
        return False
    if x >= 11 and (y <= 2 or y >= 11):
        return False
    return True


def _fp_side(x, y):
    dists = [(13 - y, "r"), (y, "y"), (x, "b"), (13 - x, "g")]
    return min(dists, key=lambda d: (d[0], "rybg".index(d[1])))[1]


def four_player(state):
    w, h = 640, 660
    cell = 38
    ox, oy = 54, 54
    size = cell * 14
    corner = cell * 3
    pts = [
        (ox + corner, oy), (ox + size - corner, oy),
        (ox + size, oy + corner), (ox + size, oy + size - corner),
        (ox + size - corner, oy + size), (ox + corner, oy + size),
        (ox, oy + size - corner), (ox, oy + corner),
    ]
    body = [
        f'<rect width="{w}" height="{h}" fill="#0d1117"/>',
        f'<polygon points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="#131922" stroke="#3a4658" stroke-width="2"/>',
    ]
    marks = set()
    last = state.get("last_move") or ""
    m = re.search(r"([a-n](?:1[0-4]|[1-9]))-?([a-n](?:1[0-4]|[1-9]))", last.lower())
    if m:
        for sq in m.groups():
            marks.add((FP_FILES.index(sq[0]), 14 - int(sq[1:])))
    for y in range(14):
        for x in range(14):
            if not _fp_valid(x, y):
                continue
            side = _fp_side(x, y)
            fill = FP_TINT[side][(x + y) % 2]
            body.append(f'<rect x="{ox + x * cell}" y="{oy + y * cell}" width="{cell}" height="{cell}" '
                        f'fill="{fill}" stroke="#000000" stroke-opacity="0.12" stroke-width="0.6"/>')
            if (x, y) in marks:
                body.append(f'<rect x="{ox + x * cell + 2}" y="{oy + y * cell + 2}" width="{cell - 4}" '
                            f'height="{cell - 4}" fill="none" stroke="#f2c14e" stroke-width="3"/>')
    for x in range(14):
        body.append(f'<text x="{ox + x * cell + cell / 2}" y="{oy + size + 20}" font-family="{FONT}" '
                    f'font-size="10" fill="#c9d1d9" text-anchor="middle">{FP_FILES[x]}</text>')
        body.append(f'<text x="{ox + x * cell + cell / 2}" y="{oy - 8}" font-family="{FONT}" '
                    f'font-size="10" fill="#c9d1d9" text-anchor="middle">{FP_FILES[x]}</text>')
    for y in range(14):
        label = 14 - y
        cy = oy + y * cell + cell / 2 + 4
        body.append(f'<text x="{ox - 24}" y="{cy}" font-family="{FONT}" font-size="10" '
                    f'fill="#c9d1d9" text-anchor="middle">{label}</text>')
        body.append(f'<text x="{ox + size + 24}" y="{cy}" font-family="{FONT}" font-size="10" '
                    f'fill="#c9d1d9" text-anchor="middle">{label}</text>')
    for y, row in enumerate(state["board"]):
        for x, code in enumerate(row):
            if code == "." or not _fp_valid(x, y):
                continue
            color, piece = code[0], code[1]
            cx = ox + x * cell + cell / 2
            cy = oy + y * cell + cell / 2
            body.append(f'<ellipse cx="{cx}" cy="{cy + 3}" rx="15" ry="13" fill="#000000" opacity="0.2"/>')
            body.append(f'<circle cx="{cx}" cy="{cy}" r="15" fill="{FP_COLORS[color]}" '
                        f'stroke="#1b1b1b" stroke-width="1.4"/>')
            body.append(f'<text x="{cx}" y="{cy + 1}" font-family="{FONT}" font-size="16" font-weight="700" '
                        f'fill="{FP_TEXT[color]}" text-anchor="middle" dominant-baseline="central">{piece}</text>')
    alive = state.get("alive", [])
    names = {"r": "Red", "b": "Blue", "y": "Yellow", "g": "Green"}
    turn = names.get(state.get("turn"), "?")
    desc = (f"Four-player chess board with {turn} to move. Alive: "
            + ", ".join(names[c] for c in alive) + ".")
    return _doc(w, h, f"Four-player chess board, {turn} to move", desc, body)


# ------------------------------------------------------------------------- mahjong

TILE_SUIT = {"m": "萬", "p": "筒", "s": "索"}
TILE_WIND = {"E": "東", "S": "南", "W": "西", "N": "北"}
TILE_DRAGON = {"R": "中", "F": "發", "B": "白"}
TILE_FLOWER = {
    "F1": "春", "F2": "夏", "F3": "秋", "F4": "冬",
    "F5": "梅", "F6": "蘭", "F7": "菊", "F8": "竹",
}
TILE_COLOR = {
    "m": "#b3261e", "p": "#1f5fa8", "s": "#1e7a3c",
    "wind": "#2b2b2b", "dragon": "#b3261e",
}


def _tile_parts(tile):
    if tile in TILE_FLOWER:
        color = "#b3261e" if tile in ("F1", "F2", "F3", "F4") else "#1e7a3c"
        return None, TILE_FLOWER[tile], color
    if len(tile) == 2 and tile[1] in TILE_SUIT:
        return tile[0], TILE_SUIT[tile[1]], TILE_COLOR[tile[1]]
    if tile in TILE_WIND:
        return None, TILE_WIND[tile], TILE_COLOR["wind"]
    if tile in TILE_DRAGON:
        color = "#1e7a3c" if tile == "F" else ("#1f5fa8" if tile == "B" else "#b3261e")
        return None, TILE_DRAGON[tile], color
    return None, tile, "#2b2b2b"


def _mahjong_tile(x, y, w, h, tile, small=False):
    num, ch, color = _tile_parts(tile)
    out = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="#fbf6e8" stroke="#b9ad94" stroke-width="1"/>',
        f'<rect x="{x + 2}" y="{y + 2}" width="{w - 4}" height="{h - 4}" rx="2" fill="none" '
        f'stroke="#e2d7bf" stroke-width="0.8"/>',
    ]
    cx = x + w / 2
    if num is None:
        size = h * (0.48 if small else 0.5)
        out.append(f'<text x="{cx}" y="{y + h * 0.52}" font-family="{CJK_FONT}" font-size="{size:.1f}" '
                   f'font-weight="700" fill="{color}" text-anchor="middle" dominant-baseline="central">{ch}</text>')
    else:
        n_size = h * (0.36 if small else 0.37)
        s_size = h * (0.28 if small else 0.29)
        out.append(f'<text x="{cx}" y="{y + h * 0.34}" font-family="{FONT}" font-size="{n_size:.1f}" '
                   f'font-weight="700" fill="{color}" text-anchor="middle" dominant-baseline="central">{num}</text>')
        out.append(f'<text x="{cx}" y="{y + h * 0.70}" font-family="{CJK_FONT}" font-size="{s_size:.1f}" '
                   f'font-weight="700" fill="{color}" text-anchor="middle" dominant-baseline="central">{ch}</text>')
    return out


def _mahjong_row(x, y, tiles, w, h, gap=2, max_tiles=None, small=False):
    out = []
    shown = tiles
    hidden = 0
    if max_tiles is not None and len(shown) > max_tiles:
        hidden = len(shown) - max_tiles
        shown = shown[-max_tiles:]
    cur = x
    for tile in shown:
        out.extend(_mahjong_tile(cur, y, w, h, tile, small=small))
        cur += w + gap
    if hidden:
        out.append(f'<text x="{cur + 2}" y="{y + h / 2 + 4}" font-family="{FONT}" font-size="10" '
                   f'fill="#9ed4c0">+{hidden}</text>')
    return out


def _tile_back(x, y, w, h):
    """A face-down tile."""
    return [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="#2e7d5b" '
        f'stroke="#1b5a41" stroke-width="1"/>',
        f'<rect x="{x + w * 0.22:.1f}" y="{y + h * 0.22:.1f}" width="{w * 0.56:.1f}" '
        f'height="{h * 0.56:.1f}" rx="2" fill="none" stroke="#5fb391" stroke-width="1"/>',
    ]


def _mahjong_wrap(x, y, tiles, w, h, gap, per_row, row_gap):
    """Draw tiles in rows, wrapping after `per_row` tiles."""
    out = []
    for i, tile in enumerate(tiles):
        row, col = divmod(i, per_row)
        tx = x + col * (w + gap)
        ty = y + row * (h + row_gap)
        out.extend(_mahjong_tile(tx, ty, w, h, tile, small=True))
    return out


def mahjong(state):
    w, h = 980, 824
    seats = ["East", "South", "West", "North"]
    wall = state.get("wall", [])
    turn = state.get("turn", 0)
    round_no = state.get("round", 1)
    phase = state.get("phase", "discard")
    last = state.get("last_discard")
    flower_sets = state.get("flowers") or [[], [], [], []]
    seat_users = state.get("seat_users") or [[], [], [], []]
    body = [
        f'<rect width="{w}" height="{h}" fill="#0d1117"/>',
        f'<rect x="12" y="12" width="{w - 24}" height="{h - 24}" rx="18" fill="#17624a" stroke="#2f8a6c" stroke-width="2"/>',
        f'<text x="32" y="38" font-family="{FONT}" font-size="20" font-weight="700" fill="#f0f6fc" '
        f'letter-spacing="1.2">HONG KONG MAHJONG</text>',
    ]
    info = f"ROUND {round_no}  ·  WALL {len(wall)}  ·  TURN: {seats[turn].upper()}  ·  PHASE: {phase.upper()}"
    if last:
        info += f"  ·  LAST DISCARD: {last['tile']} ({seats[last['by']]})"
    if state.get("status") != "active":
        info += "  ·  FINISHED"
    body.append(f'<text x="948" y="37" font-family="{FONT}" font-size="12" fill="#bfe8d8" '
                f'text-anchor="end">{_t(info)}</text>')

    # Wall panel: face-down tiles left in the wall.
    wy = 54
    body.append(f'<rect x="26" y="{wy}" width="928" height="112" rx="10" fill="#14523e" '
                f'stroke="#1e6b52" stroke-width="1.5"/>')
    body.append(f'<text x="42" y="{wy + 26}" font-family="{FONT}" font-size="11" fill="#9ed4c0" '
                f'letter-spacing="1">WALL</text>')
    body.append(f'<text x="42" y="{wy + 54}" font-family="{FONT}" font-size="20" font-weight="700" '
                f'fill="#f0f6fc">{len(wall)}</text>')
    body.append(f'<text x="42" y="{wy + 74}" font-family="{FONT}" font-size="10" fill="#9ed4c0">tiles left</text>')
    per_row = 50
    for i in range(len(wall)):
        row, col = divmod(i, per_row)
        body.extend(_tile_back(160 + col * 16, wy + 14 + row * 24, 14, 20))

    # Seat panels. Only the seat that must move shows its hand face up.
    for i, name in enumerate(seats):
        py = 178 + i * 154
        is_turn = i == turn
        body.append(
            f'<rect x="26" y="{py}" width="928" height="144" rx="10" '
            f'fill="{"#1f7357" if is_turn else "#14523e"}" '
            f'stroke="{"#f2c14e" if is_turn else "#1e6b52"}" stroke-width="{2.5 if is_turn else 1.5}"/>'
        )
        name_label = ("▶ " if is_turn else "") + name.upper()
        body.append(f'<text x="42" y="{py + 24}" font-family="{FONT}" font-size="17" font-weight="700" '
                    f'fill="{"#f2c14e" if is_turn else "#f0f6fc"}">{name_label}</text>')
        owners = seat_users[i] if i < len(seat_users) else []
        if owners:
            who = "@" + owners[0] + (f" +{len(owners) - 1}" if len(owners) > 1 else "")
        else:
            who = "open seat"
        tag = ("DEALER · " if name == "East" else "") + who
        body.append(f'<text x="42" y="{py + 42}" font-family="{FONT}" font-size="9" fill="#bfe8d8">{_t(tag)}</text>')
        # Hand: every seat's hand stays face down.
        hand = state["hands"][i]
        hand_label = "HAND (" + str(len(hand)) + ") — HIDDEN"
        body.append(f'<text x="140" y="{py + 15}" font-family="{FONT}" font-size="9" fill="#9ed4c0" '
                    f'letter-spacing="1">{hand_label}</text>')
        for j in range(len(hand)):
            body.extend(_tile_back(140 + j * 28, py + 22, 26, 38))
        # Melds (public).
        body.append(f'<text x="545" y="{py + 15}" font-family="{FONT}" font-size="9" fill="#9ed4c0" '
                    f'letter-spacing="1">MELDS</text>')
        meld_tiles = []
        for meld in state["melds"][i]:
            meld_tiles.extend(meld)
        if meld_tiles:
            body.extend(_mahjong_wrap(545, py + 22, meld_tiles, 18, 26, 1, 9, 3))
        else:
            body.append(f'<text x="545" y="{py + 38}" font-family="{FONT}" font-size="11" fill="#7fb9a6">—</text>')
        # Flowers (public).
        body.append(f'<text x="722" y="{py + 15}" font-family="{FONT}" font-size="9" fill="#9ed4c0" '
                    f'letter-spacing="1">FLOWERS</text>')
        flowers = flower_sets[i]
        if flowers:
            body.extend(_mahjong_wrap(722, py + 22, flowers, 16, 24, 1, 8, 3))
        else:
            body.append(f'<text x="722" y="{py + 38}" font-family="{FONT}" font-size="11" fill="#7fb9a6">—</text>')
        # Discards (public): show every discarded tile.
        discards = state["discards"][i]
        body.append(f'<text x="42" y="{py + 96}" font-family="{FONT}" font-size="9" fill="#9ed4c0" '
                    f'letter-spacing="1">DISCARDS ({len(discards)})</text>')
        if discards:
            body.extend(_mahjong_wrap(140, py + 78, discards, 18, 26, 1, 42, 3))
        else:
            body.append(f'<text x="140" y="{py + 96}" font-family="{FONT}" font-size="11" fill="#7fb9a6">—</text>')

    footer = "All hands are hidden · wall and discards are public"
    if state.get("status") != "active":
        winner = state.get("winner") or "Draw"
        footer = f"Game over · Winner: {winner}"
    body.append(f'<text x="490" y="{h - 24}" font-family="{FONT}" font-size="11" fill="#9ed4c0" '
                f'text-anchor="middle">{_t(footer)}</text>')
    desc = (f"Mahjong table, round {round_no}, wall {len(wall)} tiles, {seats[turn]} to move, "
            f"phase {phase}. All hands are face down; wall and discards are public.")
    return _doc(w, h, f"Hong Kong Mahjong table, {seats[turn]} to move", desc, body)


RENDERERS = {
    "go": go,
    "xiangqi": xiangqi,
    "chess": chess,
    "shogi": shogi,
    "checkers": checkers,
    "four-player-chess": four_player,
    "mahjong": mahjong,
}


def board_svg(game, state):
    """Return the SVG text for one game and state."""
    if state is None:
        return _empty(game)
    return RENDERERS[game](state)


# ------------------------------------------------------------------------- menu

SLIDE_SECONDS = 2.0


def _board_lines(game, state):
    """Inner SVG lines of one board, without the outer <svg>, title and desc."""
    out = []
    for raw in board_svg(game, state).splitlines():
        s = raw.strip()
        if s.startswith("<svg") or s.startswith("</svg>") or s.startswith("<title") or s.startswith("<desc"):
            continue
        if s:
            out.append(s)
    return out


def _keyframes(name, frames):
    parts = []
    for pct, val in frames:
        parts.append(f"{pct:g}% {{ {val} }}")
    return f"    @keyframes {name} {{\n      " + "\n      ".join(parts) + "\n    }\n"


def menu(states):
    """Slideshow SVG that slides through the board SVG of every table."""
    w, h = 720, 420
    games = list(INFO)
    n = len(games)
    total = n * SLIDE_SECONDS
    tpct = 0.35 / total * 100
    area_x, area_y, area_w, area_h = 36, 76, 648, 268

    css = [
        "  <style>",
        "    .lbl { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }",
    ]
    for i in range(n):
        start = i * 100 / n
        end = (i + 1) * 100 / n
        if i == 0:
            frames = [(0, "transform: translateX(0);"),
                      (end - tpct, "transform: translateX(0);"),
                      (end, "transform: translateX(-720px);"),
                      (end + 0.01, "transform: translateX(720px);"),
                      (100, "transform: translateX(720px);")]
        else:
            frames = [(0, "transform: translateX(720px);"),
                      (start - tpct, "transform: translateX(720px);"),
                      (start, "transform: translateX(0);"),
                      (end - tpct, "transform: translateX(0);"),
                      (end, "transform: translateX(-720px);"),
                      (min(end + 0.01, 100), "transform: translateX(720px);"),
                      (100, "transform: translateX(720px);")]
        if end >= 100:
            frames = [f for f in frames if f[0] < 100] + [(100, "transform: translateX(-720px);")]
        css.append(f"    .s{i} {{ animation: {total:g}s ease-in-out infinite; animation-name: screen{i}; }}")
        css.append(_keyframes(f"screen{i}", frames))
        dot = []
        if i == 0:
            dot = [(0, "fill: #58a6ff;"), (end - 0.01, "fill: #58a6ff;"),
                   (end, "fill: #30363d;"), (100, "fill: #30363d;")]
        elif end >= 100:
            dot = [(0, "fill: #30363d;"), (start, "fill: #30363d;"),
                   (start + 0.01, "fill: #58a6ff;"), (100, "fill: #58a6ff;")]
        else:
            dot = [(0, "fill: #30363d;"), (start - 0.01, "fill: #30363d;"),
                   (start, "fill: #58a6ff;"), (end - 0.01, "fill: #58a6ff;"),
                   (end, "fill: #30363d;"), (100, "fill: #30363d;")]
        css.append(f"    .d{i} {{ animation: {total:g}s steps(1) infinite; animation-name: dot{i}; }}")
        css.append(_keyframes(f"dot{i}", dot))
    css.append("  </style>")

    body = [
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="24" fill="#0d1117" stroke="#30363d" stroke-width="2"/>',
        '  <defs>',
        '    <clipPath id="view">',
        '      <rect x="2" y="66" width="716" height="290" rx="0"/>',
        '    </clipPath>',
        '  </defs>',
        f'<text class="lbl" x="48" y="48" fill="#8b949e" font-size="14" letter-spacing="3">GAME MENU</text>',
        f'<text class="lbl" x="672" y="48" fill="#3fb950" font-size="12" text-anchor="end">{n} TABLES LIVE</text>',
        f'<line x1="48" y1="64" x2="672" y2="64" stroke="#21262d" stroke-width="1"/>',
        '  <g clip-path="url(#view)">',
    ]
    for i, game in enumerate(games):
        text = board_svg(game, states.get(game))
        m = re.match(r'<svg[^>]*\bwidth="(\d+)"\s+height="(\d+)"', text)
        bw, bh = (int(m.group(1)), int(m.group(2))) if m else (640, 640)
        scale = min(area_w / bw, area_h / bh)
        tx = area_x + (area_w - bw * scale) / 2
        ty = area_y + (area_h - bh * scale) / 2
        body.append(f'  <g class="s{i}">')
        body.append(f'    <g transform="translate({tx:.1f} {ty:.1f}) scale({scale:.4f})">')
        body.extend("      " + line for line in _board_lines(game, states.get(game)))
        body.append('    </g>')
        body.append('  </g>')
    body.append('  </g>')

    body.append(f'<line x1="48" y1="360" x2="672" y2="360" stroke="#21262d" stroke-width="1"/>')
    dots_total = n * 16
    dot_start = (w - dots_total) / 2 + 8
    for i in range(n):
        body.append(f'<circle class="d{i}" cx="{dot_start + i * 16:g}" cy="384" r="5" fill="#30363d"/>')
    body.append('<text class="lbl" x="48" y="388" fill="#8b949e" font-size="13">▸ Play via issues · resets after 5 days idle</text>')
    body.append(f'<text class="lbl" x="672" y="388" fill="#6e7681" font-size="12" text-anchor="end">{n} GAMES</text>')

    names = ", ".join(INFO[g][0] for g in games)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-labelledby="ttl dsc">\n'
        f'  <title id="ttl">Game Menu: {n} live tables</title>\n'
        f'  <desc id="dsc">A slideshow of the {n} live table boards: {names}. '
        f'It moves to the next table every {SLIDE_SECONDS:g} seconds.</desc>\n'
        + "\n".join(css) + "\n" + "\n".join("  " + line if not line.startswith("  ") else line for line in body) +
        "\n</svg>\n"
    )


def rel_path(game):
    return "boards/" + INFO[game][1] + ".svg"


def write_svg(game, state, directory):
    """Write games/boards/<game>.svg and return its path relative to the table file."""
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, INFO[game][1] + ".svg")
    text = board_svg(game, state)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text if text.endswith("\n") else text + "\n")
    return rel_path(game)
