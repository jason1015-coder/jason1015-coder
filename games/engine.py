#!/usr/bin/env python3
"""Issue-driven game tables: parse an issue title, play the move, update the markdown table."""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
GAMES_DIR = os.path.join(ROOT, "games")

from games import INFO  # noqa: E402
from games import render as render_mod  # noqa: E402
from games import svg as svg_mod  # noqa: E402
from games.rules import GAMES, apply, new_state  # noqa: E402
from games.rules import mahjong as mahjong_rules  # noqa: E402

STALE_DAYS = 5
MAX_HISTORY = 20


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def parse_time(text):
    if not text:
        return None
    t = text.strip()
    if t.endswith("Z"):
        t = t[:-1] + "+00:00"
    return datetime.fromisoformat(t)


def table_path(game):
    return os.path.join(GAMES_DIR, INFO[game][1] + ".md")


def load_state(game):
    """Read the JSON state from the game table markdown. Return None when empty."""
    path = table_path(game)
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    start = text.find("<!-- game-table")
    if start < 0:
        return None
    end = text.find("-->", start)
    if end < 0:
        return None
    body = text[start + len("<!-- game-table"):end].strip()
    if not body:
        return None
    try:
        state = json.loads(body)
    except json.JSONDecodeError:
        return None
    if game == "mahjong":
        mahjong_rules.resolve_claim(state)
    return state


def write_menu():
    """Rewrite game-menu.svg from the current state of every table."""
    root = os.path.dirname(os.path.abspath(GAMES_DIR))
    if not os.path.exists(os.path.join(root, "README.md")):
        return
    states = {game: load_state(game) for game in GAMES}
    text = svg_mod.menu(states)
    path = os.path.join(root, "game-menu.svg")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text if text.endswith("\n") else text + "\n")


def write_table(game, state):
    path = table_path(game)
    svg_mod.write_svg(game, state, os.path.join(GAMES_DIR, "boards"))
    text = render_mod.render(game, state)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text if text.endswith("\n") else text + "\n")
    write_menu()


def fresh_state(game, now, seed=None):
    state = new_state(game, seed=seed)
    state["last_activity"] = now
    state["history"] = []
    return state


def init_tables(now=None, seed=None):
    now = now or now_iso()
    for game in GAMES:
        s = seed if game == "mahjong" else None
        write_table(game, fresh_state(game, now, seed=s))


def _rel(game):
    return render_mod.blob_url("games/" + INFO[game][1] + ".md")


def _title_help(game=None):
    if game and game in GAMES:
        return {
            "go": "`go|move|<point>` (like `go|move|D4`, or `go|move|pass`)",
            "xiangqi": "`xiangqi|move|<from><to>` (like `xiangqi|move|h2e2`)",
            "chess": "`chess|move|<from><to>` (like `chess|move|e2e4`)",
            "shogi": "`shogi|move|<from><to>` (like `shogi|move|7g7f`)",
            "checkers": "`checkers|move|<from><to>` (like `checkers|move|c3d4`)",
            "four-player-chess": "`four-player-chess|move|<from><to>` (like `four-player-chess|move|d2d4`)",
            "mahjong": "`mahjong|move|<action>` (like `mahjong|move|draw`, `mahjong|move|discard|5m`)",
        }[game]
    return "`<game>|move|<move>`"


def handle_issue(title, author, now=None, seed=None):
    """Handle one issue title. Return (ok, reply_text, changed)."""
    now = now or now_iso()
    author = author or "anonymous"
    parts = [p.strip() for p in (title or "").strip().split("|")]
    game = parts[0].lower() if parts else ""
    cmd = parts[1].lower() if len(parts) > 1 else ""
    if game not in GAMES:
        names = ", ".join(GAMES)
        return False, (
            f"❌ @{author} — I could not read this issue title.\n\n"
            f"Use `<game>|move|<move>`.\n\nGames: {names}.\n\n"
            f"Example: `chess|move|e2e4`."
        ), False

    meta = INFO[game]
    state = load_state(game)

    if cmd != "move":
        return False, (
            f"❌ @{author} — I could not read this issue title.\n\n"
            f"For {meta[0]}, use {_title_help(game)}.\n\n"
            f"Table: [{_rel(game)}]({_rel(game)})."
        ), False

    move = "|".join(parts[2:]).strip()
    if not move:
        return False, (
            f"❌ @{author} — No move found in the title.\n\n"
            f"Use {_title_help(game)}."
        ), False

    if state is None:
        return False, (
            f"❌ @{author} — This {meta[0]} table is empty.\n\n"
            f"Use {_title_help(game)} after the table is ready."
        ), False

    bound = False
    if game == "mahjong" and state.get("status") == "active":
        # Bind the account to its seat on the first look, even if the move is rejected.
        ok_seat, seat_msg, bound = mahjong_rules.ensure_seat(state, author)
        if not ok_seat:
            return False, (
                f"❌ @{author} — {seat_msg}\n\n"
                f"Table: [{_rel(game)}]({_rel(game)}).\n\n"
                f"Each account stays in the seat it first looked at until the game ends."
            ), bound
        if bound:
            write_table(game, state)

    ok, msg, new = apply(game, state, move, author)
    if not ok:
        return False, (
            f"❌ @{author} — {msg}\n\n"
            f"Table: [{_rel(game)}]({_rel(game)}).\n\n"
            f"Title format: {_title_help(game)}."
        ), bound

    new["last_activity"] = now
    new.setdefault("history", []).append({"move": move, "by": author, "at": now})
    new["history"] = new["history"][-MAX_HISTORY:]
    write_table(game, new)
    return True, (
        f"✅ @{author} — Move accepted.\n\n{msg}\n\n"
        f"See the table: [{_rel(game)}]({_rel(game)})."
    ), True


def sweep(now=None):
    """Reset tables with no activity for 5 days. Return list of reset (game, last_activity)."""
    now_dt = parse_time(now) if now else datetime.now(timezone.utc)
    now_text = now or now_iso()
    reset = []
    for game in GAMES:
        state = load_state(game)
        if state is None:
            continue
        last = parse_time(state.get("last_activity"))
        if last is None:
            continue
        if now_dt - last > timedelta(days=STALE_DAYS):
            old = state.get("last_activity")
            write_table(game, fresh_state(game, now_text))
            reset.append((game, old))
    return reset


def sweep_reply(reset):
    if not reset:
        return "No inactive tables. Nothing was reset.\n"
    lines = ["## 🧹 Tables reset after 5 days with no move", ""]
    for game, last in reset:
        lines.append(f"- **{INFO[game][0]}** ([{_rel(game)}]({_rel(game)})): no move since {last}. "
                     f"The table is reset to a fresh game.")
    lines.append("")
    return "\n".join(lines)


def main(argv=None):
    p = argparse.ArgumentParser(description="Game tables engine")
    sub = p.add_subparsers(dest="cmd", required=True)

    pi = sub.add_parser("issue")
    pi.add_argument("--title", required=True)
    pi.add_argument("--author", default="anonymous")
    pi.add_argument("--now")
    pi.add_argument("--seed", type=int)
    pi.add_argument("--result")

    ps = sub.add_parser("sweep")
    ps.add_argument("--now")
    ps.add_argument("--result")

    pn = sub.add_parser("init")
    pn.add_argument("--now")
    pn.add_argument("--seed", type=int)

    pr = sub.add_parser("render")
    pr.add_argument("--game", required=True)

    args = p.parse_args(argv)

    if args.cmd == "issue":
        ok, reply, _ = handle_issue(args.title, args.author, now=args.now, seed=args.seed)
        if args.result:
            with open(args.result, "w", encoding="utf-8") as f:
                f.write(reply + "\n")
        print(reply)
        return 0

    if args.cmd == "sweep":
        removed = sweep(args.now)
        text = sweep_reply(removed)
        if args.result and removed:
            with open(args.result, "w", encoding="utf-8") as f:
                f.write(text + "\n")
        print(text)
        return 0

    if args.cmd == "init":
        init_tables(args.now, args.seed)
        print("Tables written.")
        return 0

    if args.cmd == "render":
        if args.game not in GAMES:
            print("Unknown game", file=sys.stderr)
            return 1
        write_table(args.game, load_state(args.game))
        print("Rendered", _rel(args.game))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
