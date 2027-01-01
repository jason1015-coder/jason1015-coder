"""Hong Kong Mahjong (simplified table version).

Seats: East (dealer), South, West, North. Turn order E -> S -> W -> N.

One action per turn. A round is one full cycle of the four seats. A player
(GitHub user) can play only once per round: the same user cannot take a
second turn in the same round.

Actions (issue title `mahjong|move|<action>`):
  draw           take a tile from the wall (start of turn)
  discard|<t>    throw a tile from your hand
  win            win on your own hand (self-draw)
  pung|<t>|<d>   claim the last discard `<t>` with two copies from hand, then discard `<d>`
  chow|<t>|<d>   claim the last discard `<t>` with a run from hand, then discard `<d>`
  ron            win on the last discard (before drawing)

Simplified rules: no kongs, no fan minimum. The 8 flower tiles are in the
wall (4 seasons, 4 flowers). A drawn flower is set aside and the player draws
a replacement tile. Winning hands are 4 sets + 1 pair, seven pairs, or
thirteen orphans. Only the next player in turn order can claim a discard.
"""

import random

SEATS = ["East", "South", "West", "North"]
WINDS = ["E", "S", "W", "N"]
DRAGONS = ["R", "F", "B"]
FLOWERS = ["F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8"]
SUITS = "mps"


def _is_flower(t):
    return t in FLOWERS


def _tile_order(t):
    if len(t) == 2 and t[1] in SUITS:
        return SUITS.index(t[1]) * 9 + int(t[0])
    if t in WINDS:
        return 27 + WINDS.index(t)
    if t in DRAGONS:
        return 31 + DRAGONS.index(t)
    return 34 + FLOWERS.index(t)


def _sort(tiles):
    return sorted(tiles, key=_tile_order)


def _wall(seed=None):
    base = []
    for s in SUITS:
        for n in range(1, 10):
            base.append(f"{n}{s}")
    base += WINDS + DRAGONS
    tiles = base * 4 + FLOWERS
    rnd = random.Random(seed if seed is not None else 0)
    rnd.shuffle(tiles)
    return tiles


def _valid_tile(t):
    if len(t) == 2 and t[1] in SUITS and t[0] in "123456789":
        return True
    return t in WINDS or t in DRAGONS


def _take_hand(wall, count, flowers):
    """Take `count` non-flower tiles from the wall. Flowers go aside, then replace."""
    hand = []
    while len(hand) < count and wall:
        t = wall.pop()
        if _is_flower(t):
            flowers.append(t)
        else:
            hand.append(t)
    return _sort(hand)


def new(seed=None):
    wall = _wall(seed)
    hands = []
    flowers = []
    for seat in range(4):
        count = 14 if seat == 0 else 13
        seat_flowers = []
        hands.append(_take_hand(wall, count, seat_flowers))
        flowers.append(_sort(seat_flowers))
    return {
        "status": "active",
        "turn": 0,
        "round": 1,
        "round_users": [],
        "turn_user": None,
        "phase": "discard",  # East is dealer and holds 14 tiles
        "hands": hands,
        "melds": [[], [], [], []],
        "discards": [[], [], [], []],
        "flowers": flowers,
        "wall": wall,
        "last_discard": None,
        "winner": None,
    }


def _counts(tiles):
    c = {}
    for t in tiles:
        c[t] = c.get(t, 0) + 1
    return c


def _can_form(counts, need, pair_used):
    """Can the tiles form `need` sets (pung or chow) plus one pair?"""
    keys = [t for t, v in counts.items() if v > 0]
    if not keys:
        return need == 0 and pair_used
    first = min(keys, key=_tile_order)
    v = counts[first]
    if not pair_used and v >= 2:
        counts[first] -= 2
        if _can_form(counts, need, True):
            counts[first] += 2
            return True
        counts[first] += 2
    if need > 0 and v >= 3:
        counts[first] -= 3
        if _can_form(counts, need - 1, pair_used):
            counts[first] += 3
            return True
        counts[first] += 3
    if need > 0 and len(first) == 2 and first[1] in SUITS:
        suit = first[1]
        n = int(first[0])
        if n <= 7:
            t2, t3 = f"{n + 1}{suit}", f"{n + 2}{suit}"
            if counts.get(t2, 0) > 0 and counts.get(t3, 0) > 0:
                counts[first] -= 1
                counts[t2] -= 1
                counts[t3] -= 1
                ok = _can_form(counts, need - 1, pair_used)
                counts[first] += 1
                counts[t2] += 1
                counts[t3] += 1
                if ok:
                    return True
    return False


def is_winning(hand, meld_count):
    """True when `hand` plus `meld_count` sets forms a winning hand."""
    if len(hand) + 3 * meld_count != 14:
        return False
    if meld_count == 0 and len(hand) == 14:
        c = _counts(hand)
        if len(c) == 7 and all(v == 2 for v in c.values()):
            return True
        orphans = {"1m", "9m", "1p", "9p", "1s", "9s", "E", "S", "W", "N", "R", "F", "B"}
        if set(c) == orphans and all(v >= 1 for v in c.values()) and max(c.values()) == 2:
            return True
    return _can_form(_counts(hand), 4 - meld_count, False)


def _draw(state):
    """Draw one non-flower tile. Drawn flowers are set aside and replaced."""
    seat = state["turn"]
    flowers = state.setdefault("flowers", [[], [], [], []])
    while state["wall"]:
        t = state["wall"].pop()
        if _is_flower(t):
            flowers[seat].append(t)
            flowers[seat] = _sort(flowers[seat])
            continue
        state["hands"][seat].append(t)
        state["hands"][seat] = _sort(state["hands"][seat])
        return t
    return None


def _end_turn(state, discarded_tile):
    seat = state["turn"]
    state["discards"][seat].append(discarded_tile)
    state["last_discard"] = {"tile": discarded_tile, "by": seat}
    state["turn_user"] = None
    nxt = (seat + 1) % 4
    if nxt == 0:
        state["round"] += 1
        state["round_users"] = []
    state["turn"] = nxt
    state["phase"] = "claim"


def _begin_turn(state, author):
    """Register the user for this turn. Enforce one turn per user per round."""
    name = author or "anonymous"
    current = state["turn_user"]
    if current is not None:
        if current != name:
            return None, f"@{current} must finish their turn first (discard or win)."
        return name, None
    if name in state["round_users"]:
        return None, f"@{name} already played in round {state['round']}. Wait for the next round. This table does not let a player play twice in the same round."
    state["round_users"].append(name)
    state["turn_user"] = name
    return name, None


def apply(state, move, author=None):
    if state["status"] != "active":
        return False, "This mahjong table is not active. Start a new table with the issue title `mahjong|new`."
    raw = move.strip()
    parts = [p.strip() for p in raw.split("|")]
    action = parts[0].lower()
    seat = state["turn"]
    seat_name = SEATS[seat]
    phase = state["phase"]
    hand = state["hands"][seat]
    meld_count = len(state["melds"][seat])

    if action == "win":
        if phase != "discard":
            return False, "You can only declare `win` on your own turn, after `draw` (or at the start for East)."
        _, err = _begin_turn(state, author)
        if err:
            return False, err
        if not is_winning(hand, meld_count):
            return False, f"Illegal win: {seat_name}'s hand is not a winning hand."
        state["status"] = "finished"
        state["winner"] = seat_name
        state["last_move"] = f"win by {author or 'anonymous'}"
        return True, f"{seat_name} wins by self-draw! Start a new table with `mahjong|new`."

    if phase == "claim":
        last = state["last_discard"]["tile"] if state["last_discard"] else None
        if action in ("pung", "chow"):
            if len(parts) != 3 or not _valid_tile(parts[1]) or not _valid_tile(parts[2]):
                return False, f"Bad {action} format. Use `{action}|<claimed tile>|<tile to discard>`, like `{action}|{last}|5m`."
            claim_tile, out_tile = parts[1], parts[2]
            if last is None:
                return False, "There is no discard to claim."
            if claim_tile != last:
                return False, f"The last discard is `{last}`, not `{claim_tile}`."
            js = _begin_turn(state, author)
            if js[1]:
                return False, js[1]
            h = list(hand)
            if out_tile not in h:
                return False, f"You do not hold `{out_tile}` to discard."
            if action == "pung":
                if h.count(claim_tile) < 2:
                    return False, f"You need two `{claim_tile}` in hand to pung."
                h.remove(claim_tile)
                h.remove(claim_tile)
                h.remove(out_tile)
                meld = [claim_tile, claim_tile, claim_tile]
            else:
                if len(claim_tile) != 2 or claim_tile[1] not in SUITS:
                    return False, "Chow is only for suited tiles (m, p, s)."
                suit = claim_tile[1]
                n = int(claim_tile[0])
                options = []
                if n >= 3 and f"{n - 2}{suit}" in h and f"{n - 1}{suit}" in h:
                    options.append((f"{n - 2}{suit}", f"{n - 1}{suit}"))
                if n >= 2 and n <= 8 and f"{n - 1}{suit}" in h and f"{n + 1}{suit}" in h:
                    options.append((f"{n - 1}{suit}", f"{n + 1}{suit}"))
                if n <= 7 and f"{n + 1}{suit}" in h and f"{n + 2}{suit}" in h:
                    options.append((f"{n + 1}{suit}", f"{n + 2}{suit}"))
                chosen = None
                for a, b in options:
                    h2 = list(h)
                    h2.remove(a)
                    h2.remove(b)
                    if out_tile in h2:
                        chosen = (a, b, h2)
                        break
                if chosen is None:
                    if options:
                        return False, f"The run for `{claim_tile}` uses your `{out_tile}`. Pick another tile to discard."
                    return False, f"No run in hand can chow `{claim_tile}`."
                a, b, h2 = chosen
                h = h2
                h.remove(out_tile)
                meld = _sort([claim_tile, a, b])
            state["hands"][seat] = _sort(h)
            state["melds"][seat].append(meld)
            state["discards"][state["last_discard"]["by"]].pop()
            state["last_move"] = f"{action} {claim_tile}, discard {out_tile}"
            _end_turn(state, out_tile)
            return True, f"{seat_name} {action}s `{claim_tile}` and discards `{out_tile}`. Next: {SEATS[state['turn']]} (round {state['round']})."

        if action == "ron":
            if last is None:
                return False, "There is no discard to win on."
            js = _begin_turn(state, author)
            if js[1]:
                return False, js[1]
            if not is_winning(hand + [last], meld_count):
                return False, f"Illegal ron: {seat_name}'s hand plus `{last}` is not a winning hand."
            state["status"] = "finished"
            state["winner"] = seat_name
            state["last_move"] = f"ron on {last} by {author or 'anonymous'}"
            return True, f"{seat_name} wins on `{last}`! Start a new table with `mahjong|new`."

        if action == "draw":
            js = _begin_turn(state, author)
            if js[1]:
                return False, js[1]
            before = len(state.get("flowers", [[], [], [], []])[seat])
            t = _draw(state)
            got_flowers = len(state.get("flowers", [[], [], [], []])[seat]) - before
            if t is None:
                state["status"] = "finished"
                state["winner"] = None
                state["last_move"] = "draw (wall empty)"
                return True, "The wall is empty. The hand is a draw. Start a new table with `mahjong|new`."
            state["phase"] = "discard"
            state["last_move"] = "draw"
            note = f" {seat_name} also takes {got_flowers} flower tile(s) and draws a replacement." if got_flowers else ""
            return True, f"{seat_name} draws a tile.{note} Now `discard|<tile>` or `win`."

        return False, f"Unknown action `{action}`. In the claim phase you can `draw`, `pung|<t>|<d>`, `chow|<t>|<d>`, or `ron`."

    if action == "discard":
        if len(parts) != 2 or not _valid_tile(parts[1]):
            return False, "Bad discard format. Use `discard|<tile>`, like `discard|5m`."
        tile = parts[1]
        js = _begin_turn(state, author)
        if js[1]:
            return False, js[1]
        if tile not in hand:
            return False, f"{seat_name} does not hold `{tile}`."
        h = list(hand)
        h.remove(tile)
        state["hands"][seat] = _sort(h)
        state["last_move"] = f"discard {tile}"
        _end_turn(state, tile)
        return True, f"{seat_name} discards `{tile}`. Next: {SEATS[state['turn']]} (round {state['round']})."

    return False, f"Unknown action `{action}`. Now you can `discard|<tile>` or `win`."


def legal_moves(state):
    """Return legal action strings for the current turn (for move links)."""
    if state["status"] != "active":
        return []
    seat = state["turn"]
    hand = state["hands"][seat]
    meld_count = len(state["melds"][seat])
    moves = []
    if state["phase"] == "discard":
        for tile in _sort(set(hand)):
            moves.append(f"discard|{tile}")
        if is_winning(hand, meld_count):
            moves.append("win")
        return moves
    last = state["last_discard"]["tile"] if state.get("last_discard") else None
    moves.append("draw")
    if last:
        if is_winning(hand + [last], meld_count):
            moves.append("ron")
        if hand.count(last) >= 2:
            rest = list(hand)
            rest.remove(last)
            rest.remove(last)
            for out in _sort(set(rest)):
                moves.append(f"pung|{last}|{out}")
        if len(last) == 2 and last[1] in SUITS:
            suit = last[1]
            n = int(last[0])
            pairs = []
            if n >= 3 and f"{n - 2}{suit}" in hand and f"{n - 1}{suit}" in hand:
                pairs.append((f"{n - 2}{suit}", f"{n - 1}{suit}"))
            if n >= 2 and n <= 8 and f"{n - 1}{suit}" in hand and f"{n + 1}{suit}" in hand:
                pairs.append((f"{n - 1}{suit}", f"{n + 1}{suit}"))
            if n <= 7 and f"{n + 1}{suit}" in hand and f"{n + 2}{suit}" in hand:
                pairs.append((f"{n + 1}{suit}", f"{n + 2}{suit}"))
            seen = set()
            for a, b in pairs:
                rest = list(hand)
                rest.remove(a)
                rest.remove(b)
                for out in _sort(set(rest)):
                    key = (a, b, out)
                    if key in seen:
                        continue
                    seen.add(key)
                    moves.append(f"chow|{last}|{out}")
    return moves


def turn_name(state):
    return f"{SEATS[state['turn']]} (round {state['round']})"
