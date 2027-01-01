"""Registry of the seven issue-driven game tables."""

from . import chess, xiangqi, go, shogi, checkers, fourplayer, mahjong

GAMES = {
    "go": go,
    "xiangqi": xiangqi,
    "chess": chess,
    "shogi": shogi,
    "checkers": checkers,
    "four-player-chess": fourplayer,
    "mahjong": mahjong,
}

# Display name, file stem and emoji for each table.
INFO = {
    "go": ("Go", "go", "⚫"),
    "xiangqi": ("Xiangqi", "xiangqi", "🀄"),
    "chess": ("Chess", "chess", "♟️"),
    "shogi": ("Shogi", "shogi", "🎌"),
    "checkers": ("Checkers", "checkers", "⚪"),
    "four-player-chess": ("Four-player chess", "four-player-chess", "🔴"),
    "mahjong": ("Hong Kong Mahjong", "mahjong", "🀄"),
}


def new_state(game, seed=None):
    """Return a fresh active state for one game."""
    mod = GAMES[game]
    if game == "mahjong":
        return mod.new(seed=seed)
    return mod.new()


def apply(game, state, move, author=None):
    """Apply a move on a copy of the state. Return (ok, message, state)."""
    import copy

    trial = copy.deepcopy(state)
    ok, msg = GAMES[game].apply(trial, move, author)
    if ok:
        return True, msg, trial
    return False, msg, state
