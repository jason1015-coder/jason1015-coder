"""Verification tests for the seven game engines, the issue handler and the 5-day sweep."""

import os
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET

from games import engine
from games.rules import GAMES, apply

NOW = "2027-01-01T12:00:00+00:00"
LATER = "2027-01-07T12:00:01+00:00"


def play(game, state, move, author="tester"):
    ok, msg, new = apply(game, state, move, author)
    return ok, msg, new


class ChessTest(unittest.TestCase):
    def test_opening_and_turn_order(self):
        s = GAMES["chess"].new()
        ok, msg, s = play("chess", s, "e2e4")
        self.assertTrue(ok, msg)
        self.assertEqual(s["turn"], "b")
        self.assertEqual(s["last_move"], "e2e4")
        ok, msg, s = play("chess", s, "e7e5")
        self.assertTrue(ok, msg)
        ok, msg, s = play("chess", s, "e2e4")
        self.assertFalse(ok)
        self.assertIn("Illegal", msg)

    def test_castling_en_passant_promotion(self):
        s = GAMES["chess"].new()
        for mv in ["e2e3", "e7e6", "g1f3", "b8c6", "f1e2", "g8f6", "e1g1"]:
            ok, msg, s = play("chess", s, mv)
            self.assertTrue(ok, msg)
        self.assertEqual(s["board"][7][6], "K")
        # en passant: white d2d4, black e7e5? build directly
        s = GAMES["chess"].new()
        for mv in ["e2e4", "a7a6", "e4e5", "d7d5"]:
            ok, msg, s = play("chess", s, mv)
            self.assertTrue(ok, msg)
        ok, msg, s = play("chess", s, "e5d6")
        self.assertTrue(ok, msg)
        self.assertEqual(s["board"][2][3], "P")
        # promotion
        s = GAMES["chess"].new()
        s["board"] = [list(r) for r in ["........", "P.......", "........", "........", "........", "........", "........", "k......K"]]
        s["turn"] = "w"
        s["castling"] = ""
        ok, msg, s = play("chess", s, "a7a8q")
        self.assertTrue(ok, msg)
        self.assertEqual(s["board"][0][0], "Q")

    def test_checkmate(self):
        s = GAMES["chess"].new()
        for mv in ["f2f3", "e7e5", "g2g4"]:
            ok, msg, s = play("chess", s, mv)
            self.assertTrue(ok, msg)
        ok, msg, s = play("chess", s, "d8h4")
        self.assertTrue(ok, msg)
        self.assertEqual(s["status"], "finished")
        self.assertEqual(s["winner"], "Black")
        self.assertIn("Checkmate", msg)


class XiangqiTest(unittest.TestCase):
    def test_moves(self):
        s = GAMES["xiangqi"].new()
        ok, msg, s = play("xiangqi", s, "h2e2")
        self.assertTrue(ok, msg)
        ok, msg, s = play("xiangqi", s, "h7e7")
        self.assertTrue(ok, msg)
        ok, msg, s = play("xiangqi", s, "b0c2")
        self.assertTrue(ok, msg)
        self.assertEqual(s["board"][2][2], "N")
        ok, msg, s = play("xiangqi", s, "b9b7")
        self.assertFalse(ok)
        ok, msg, s = play("xiangqi", s, "a9a8")
        self.assertTrue(ok, msg)
        ok, msg, s = play("xiangqi", s, "a0a1")
        self.assertTrue(ok, msg)

    def test_flying_general(self):
        s = GAMES["xiangqi"].new()
        s["board"] = [list(r) for r in [
            "....K....",
            ".........",
            ".........",
            ".........",
            ".........",
            ".........",
            ".........",
            ".........",
            ".........",
            "....k....",
        ]]
        s["turn"] = "r"
        ok, msg, s = play("xiangqi", s, "e0d0")
        self.assertTrue(ok, msg)
        ok, msg, s = play("xiangqi", s, "e9e8")
        self.assertTrue(ok, msg)


class GoTest(unittest.TestCase):
    def test_capture_and_pass(self):
        s = GAMES["go"].new()
        for mv in ["Q16", "D4", "C4", "R16", "E4", "R4", "D5", "R17"]:
            ok, msg, s = play("go", s, mv)
            self.assertTrue(ok, msg)
        ok, msg, s = play("go", s, "D3")  # black surrounds and captures the white stone at D4
        self.assertTrue(ok, msg)
        self.assertIn("Captured 1", msg)
        self.assertEqual(s["captures"]["B"], 1)

    def test_suicide_and_pass(self):
        s = GAMES["go"].new()
        b = [list(r) for r in s["board"]]
        # black stones around D5 (x=3, y=4): C5, E5, D6, D4
        b[4][2] = "B"
        b[4][4] = "B"
        b[5][3] = "B"
        b[3][3] = "B"
        s["board"] = ["".join(r) for r in b]
        s["turn"] = "W"
        ok, msg, s = play("go", s, "D5")
        self.assertFalse(ok, "suicide is illegal")
        ok, msg, s = play("go", s, "Q16")
        self.assertTrue(ok, msg)
        ok, msg, s = play("go", s, "Q4")
        self.assertTrue(ok, msg)
        # pass ends game
        s = GAMES["go"].new()
        ok, msg, s = play("go", s, "pass")
        self.assertTrue(ok, msg)
        ok, msg, s = play("go", s, "pass")
        self.assertTrue(ok, msg)
        self.assertEqual(s["status"], "finished")


class ShogiTest(unittest.TestCase):
    def test_moves_and_drops(self):
        s = GAMES["shogi"].new()
        ok, msg, s = play("shogi", s, "7g7f")
        self.assertTrue(ok, msg)
        ok, msg, s = play("shogi", s, "3c3d")
        self.assertTrue(ok, msg)
        self.assertEqual(s["turn"], "b")
        ok, msg, s = play("shogi", s, "7f7e")
        self.assertTrue(ok, msg)
        ok, msg, s = play("shogi", s, "8c8d")
        self.assertTrue(ok, msg)
        self.assertEqual(s["board"][4][2], "P")
        # move the 5g pawn away so a pawn drop on file 5 is possible
        s["board"][6][4] = "."
        s["hands"]["b"]["P"] = 1
        ok, msg, s = play("shogi", s, "P*5e")
        self.assertTrue(ok, msg)
        self.assertEqual(s["board"][4][4], "P")
        # nifu: another pawn on file 5 (x=4) is not allowed
        ok, msg, s = play("shogi", s, "1c1d")
        self.assertTrue(ok, msg)
        s["hands"]["b"]["P"] = 1
        ok, msg, s = play("shogi", s, "P*5d")
        self.assertFalse(ok)
        self.assertIn("Two pawns", msg)
        # forcing promotion: pawn on rank b? test auto promotion on last rank
        s = GAMES["shogi"].new()
        s["board"] = [["." for _ in range(9)] for _ in range(9)]
        s["board"][1][0] = "P"
        s["board"][8][8] = "k"
        s["board"][8][0] = "K"
        s["turn"] = "b"
        ok, msg, s = play("shogi", s, "9b9a")
        self.assertTrue(ok, msg)
        self.assertEqual(s["board"][0][0], "+P")

    def test_check_rule(self):
        s = GAMES["shogi"].new()
        s["board"] = [["." for _ in range(9)] for _ in range(9)]
        s["board"][0][4] = "k"  # white king at 5a
        s["board"][4][4] = "R"  # black rook at 5e
        s["board"][8][8] = "K"  # black king at 1i
        s["turn"] = "w"
        ok, msg, s = play("shogi", s, "5a5b")
        self.assertFalse(ok, "king cannot stay on the rook file")
        ok, msg, s = play("shogi", s, "5a4a")
        self.assertTrue(ok, msg)


class CheckersTest(unittest.TestCase):
    def test_moves_and_forced_capture(self):
        s = GAMES["checkers"].new()
        ok, msg, s = play("checkers", s, "c3b4")
        self.assertTrue(ok, msg)
        self.assertEqual(s["turn"], "b")
        ok, msg, s = play("checkers", s, "b6a5")
        self.assertTrue(ok, msg)
        ok, msg, s = play("checkers", s, "b4c5")
        self.assertTrue(ok, msg)
        # black must capture: d6 jumps over c5 to b4
        ok, msg, s = play("checkers", s, "a5b4")
        self.assertFalse(ok)
        ok, msg, s = play("checkers", s, "d6b4")
        self.assertTrue(ok, msg)
        self.assertEqual(s["board"][4][1], "b")

    def test_capture_and_king(self):
        s = GAMES["checkers"].new()
        s["board"] = [["." for _ in range(8)] for _ in range(8)]
        # rank8 y=0 .. rank1 y=7; dark squares have (file + rank) odd
        s["board"][5][2] = "w"   # c3
        s["board"][4][3] = "b"   # d4
        s["board"][2][5] = "b"   # f6 -> chain jump to g7
        s["turn"] = "w"
        caps = GAMES["checkers"].legal_moves(s)
        self.assertIn("c3e5", caps)
        self.assertIn("c3e5g7", caps)
        ok, msg, s = play("checkers", s, "c3d4")
        self.assertFalse(ok, "capture is forced")
        ok, msg, s = play("checkers", s, "c3e5g7")
        self.assertTrue(ok, msg)
        self.assertEqual(s["board"][1][6], "w")

    def test_king_promotion(self):
        s = GAMES["checkers"].new()
        s["board"] = [["." for _ in range(8)] for _ in range(8)]
        s["board"][1][0] = "w"  # a7
        s["board"][0][7] = "b"
        s["turn"] = "w"
        ok, msg, s = play("checkers", s, "a7b8")
        self.assertTrue(ok, msg)
        self.assertEqual(s["board"][0][1], "W")


FP = "four-player-chess"


class FourPlayerChessTest(unittest.TestCase):
    def test_turn_order(self):
        s = GAMES[FP].new()
        self.assertEqual(s["turn"], "r")
        ok, msg, s = play("four-player-chess", s, "d2d4")
        self.assertTrue(ok, msg)
        self.assertEqual(s["turn"], "b")
        ok, msg, s = play("four-player-chess", s, "b11b10")
        self.assertFalse(ok, "blue must move forward (+file), b11 is rank 11")
        ok, msg, s = play("four-player-chess", s, "b10c10")
        self.assertTrue(ok, msg)
        self.assertEqual(s["turn"], "y")
        ok, msg, s = play("four-player-chess", s, "e13e12")
        self.assertTrue(ok, msg)
        self.assertEqual(s["turn"], "g")
        ok, msg, s = play("four-player-chess", s, "m10l10")
        self.assertTrue(ok, msg)
        self.assertEqual(s["turn"], "r")
        ok, msg, s = play("four-player-chess", s, "d4d5")
        self.assertTrue(ok, msg)

    def test_check_and_illegal_self_check(self):
        s = GAMES[FP].new()
        s["board"] = [["." for _ in range(14)] for _ in range(14)]
        s["board"][13][7] = "rK"  # h1
        s["board"][0][7] = "bR"   # h14 blue rook
        s["board"][7][7] = "rR"   # h7 red rook blocks
        s["alive"] = ["r", "b"]
        s["turn"] = "r"
        # moving the blocking rook sideways would expose the red king
        ok, msg, s = play("four-player-chess", s, "h7g7")
        self.assertFalse(ok)
        # moving along the file keeps the block
        ok, msg, s = play("four-player-chess", s, "h7h8")
        self.assertTrue(ok, msg)

    def test_elimination_and_win(self):
        s = GAMES[FP].new()
        s["board"] = [["." for _ in range(14)] for _ in range(14)]
        s["board"][10][0] = "rK"   # a4 red king
        s["board"][1][7] = "rQ"    # h13 red queen
        s["board"][1][8] = "rR"    # i13 red rook
        s["board"][0][7] = "bK"    # h14 blue king: in check, all escapes covered
        s["alive"] = ["r", "b"]
        s["turn"] = "r"
        ok, msg, s = play(FP, s, "h13h14")
        self.assertFalse(ok, "the king cannot be captured")
        # a quiet red king move keeps the mate
        ok, msg, s = play(FP, s, "a4b4")
        self.assertTrue(ok, msg)
        self.assertEqual(s["status"], "finished")
        self.assertEqual(s["winner"], "Red")


class MahjongTest(unittest.TestCase):
    def test_deal_and_round_rule(self):
        s = GAMES["mahjong"].new(seed=3)
        self.assertEqual(len(s["hands"][0]), 14)
        self.assertEqual(len(s["hands"][1]), 13)
        self.assertEqual(len(s["hands"][2]), 13)
        self.assertEqual(len(s["hands"][3]), 13)
        flowers = sum(len(f) for f in s["flowers"])
        self.assertEqual(len(s["wall"]) + flowers, 144 - 53)
        self.assertEqual(len(s["hands"][0]) + len(s["hands"][1]) + len(s["hands"][2]) + len(s["hands"][3]), 53)
        t = s["hands"][0][0]
        ok, msg, s = play("mahjong", s, f"discard|{t}", author="alice")
        self.assertTrue(ok, msg)
        self.assertEqual(s["turn"], 1)
        ok, msg, s = play("mahjong", s, "draw", author="alice")
        self.assertFalse(ok, "alice is bound to East")
        self.assertIn("only play East", msg)
        if s["phase"] == "claim":
            ok, msg, s = play("mahjong", s, "draw", author="bob")
            self.assertTrue(ok, msg)
        else:
            self.assertEqual(s["phase"], "discard")
            self.assertEqual(len(s["hands"][1]), 14, "South auto draws when it has no claim")
        t2 = s["hands"][1][0]
        ok, msg, s = play("mahjong", s, f"discard|{t2}", author="bob")
        self.assertTrue(ok, msg)
        self.assertEqual(s["turn"], 2)
        # alice stays bound to East and cannot act on West's turn
        ok, msg, s = play("mahjong", s, "draw", author="alice")
        self.assertFalse(ok)
        self.assertIn("only play East", msg)
        if s["phase"] == "claim":
            ok, msg, s = play("mahjong", s, "draw", author="carol")
            self.assertTrue(ok, msg)
        t3 = s["hands"][2][0]
        ok, msg, s = play("mahjong", s, f"discard|{t3}", author="carol")
        self.assertTrue(ok, msg)
        if s["phase"] == "claim":
            ok, msg, s = play("mahjong", s, "draw", author="dave")
            self.assertTrue(ok, msg)
        t4 = s["hands"][3][0]
        ok, msg, s = play("mahjong", s, f"discard|{t4}", author="dave")
        self.assertTrue(ok, msg)
        self.assertEqual(s["turn"], 0)
        self.assertEqual(s["round"], 2)
        # new round: alice can play again
        if s["phase"] == "claim":
            ok, msg, s = play("mahjong", s, "draw", author="alice")
            self.assertTrue(ok, msg)
        t5 = s["hands"][0][0]
        ok, msg, s = play("mahjong", s, f"discard|{t5}", author="alice")
        self.assertTrue(ok, msg)

    def test_auto_draw_when_no_claim(self):
        s = GAMES["mahjong"].new(seed=1)
        # East discards 1m; South holds no pair or run that can claim it.
        s["hands"][0] = ["1m", "4p", "5p", "6p", "7s", "8s", "9s", "2m", "3m", "4m", "E", "E", "R", "R"]
        s["hands"][1] = ["1p", "2p", "3p", "4p", "5p", "6p", "7s", "8s", "9s", "W", "W", "N", "B"]
        s["turn"] = 0
        s["phase"] = "discard"
        wall_before = len(s["wall"])
        ok, msg, s = play("mahjong", s, "discard|1m", author="alice")
        self.assertTrue(ok, msg)
        self.assertEqual(s["turn"], 1)
        self.assertEqual(s["phase"], "discard", "no claim means an auto draw")
        self.assertEqual(len(s["hands"][1]), 14)
        self.assertLess(len(s["wall"]), wall_before)
        self.assertIn("auto draw", s["last_move"])
        self.assertIn("auto draws", msg)
        self.assertNotIn("draw", GAMES["mahjong"].legal_moves(s))

    def test_claim_phase_kept_when_claim_exists(self):
        s = GAMES["mahjong"].new(seed=1)
        s["hands"][0] = ["3m", "1m", "2m", "4p", "5p", "6p", "7s", "8s", "9s", "E", "E", "E", "R", "R"]
        s["hands"][1] = ["3m", "3m", "1s", "2s", "4s", "5s", "6s", "7p", "8p", "9p", "W", "W", "N"]
        s["turn"] = 0
        s["phase"] = "discard"
        ok, msg, s = play("mahjong", s, "discard|3m", author="alice")
        self.assertTrue(ok, msg)
        self.assertEqual(s["phase"], "claim")
        self.assertEqual(len(s["hands"][1]), 13)
        self.assertIn("draw", GAMES["mahjong"].legal_moves(s))

    def test_pung_chow_and_win(self):
        s = GAMES["mahjong"].new(seed=1)
        s["hands"] = [
            ["1m", "2m", "3m", "4p", "5p", "6p", "7s", "8s", "9s", "E", "E", "E", "R", "R"],
            ["3m", "3m", "1s", "2s", "4s", "5s", "6s", "7p", "8p", "9p", "W", "W", "N"],
            ["1m", "1m", "1m", "2m", "2m", "2m", "3m", "3m", "3m", "4m", "4m", "4m", "5m"],
            ["1p", "1p", "1p", "2p", "2p", "2p", "3p", "3p", "3p", "4p", "4p", "4p", "5p"],
        ]
        s["turn"] = 0
        s["phase"] = "discard"
        ok, msg, s = play("mahjong", s, "discard|3m", author="alice")
        self.assertTrue(ok, msg)
        self.assertEqual(s["phase"], "claim")
        ok, msg, s = play("mahjong", s, "pung|3m|1s", author="bob")
        self.assertTrue(ok, msg)
        self.assertEqual(s["melds"][1], [["3m", "3m", "3m"]])
        self.assertIn("1s", s["discards"][1])
        self.assertEqual(s["turn"], 2)
        # chow test on a fresh crafted state
        s = GAMES["mahjong"].new(seed=1)
        s["hands"][0] = ["5p", "5p", "1m", "2m", "3m", "4p", "5p", "6p", "7s", "8s", "9s", "E", "E", "R"]
        s["hands"][1] = ["4p", "6p", "1s", "2s", "3s", "5s", "6s", "7s", "7p", "9p", "W", "W", "N"]
        s["turn"] = 0
        s["phase"] = "discard"
        ok, msg, s = play("mahjong", s, "discard|5p", author="alice")
        self.assertTrue(ok, msg)
        ok, msg, s = play("mahjong", s, "chow|5p|1s", author="bob")
        self.assertTrue(ok, msg)
        self.assertEqual(s["melds"][1], [["4p", "5p", "6p"]])
        # winning hand checks
        m = GAMES["mahjong"]
        self.assertTrue(m.is_winning(["1m", "2m", "3m", "4p", "5p", "6p", "7s", "8s", "9s", "E", "E", "E", "R", "R"], 0))
        self.assertTrue(m.is_winning(["1m", "1m", "2m", "2m", "3p", "3p", "4p", "4p", "5s", "5s", "E", "E", "R", "R"], 0))
        self.assertTrue(m.is_winning(["1m", "9m", "1p", "9p", "1s", "9s", "E", "S", "W", "N", "R", "F", "B", "E"], 0))
        self.assertFalse(m.is_winning(["1m", "2m", "3m", "4p", "5p", "6p", "7s", "8s", "9s", "E", "E", "E", "R", "F"], 0))
        self.assertTrue(m.is_winning(["1m", "2m", "3m", "4p", "5p", "6p", "E", "E"], 2))

    def test_flowers_are_set_aside_and_replaced(self):
        s = GAMES["mahjong"].new(seed=1)
        self.assertNotIn("F1", s["hands"][0] + s["hands"][1] + s["hands"][2] + s["hands"][3])
        self.assertEqual([t for f in s["flowers"] for t in f if t not in [f"F{i}" for i in range(1, 9)]], [])
        s["hands"][0] = ["1p"] * 13
        s["flowers"] = [[], [], [], []]
        s["turn"] = 0
        s["phase"] = "claim"
        s["turn_user"] = None
        s["round_users"] = []
        s["wall"] = ["3p", "F1"]  # pop order: F1 (flower), then 3p (replacement)
        ok, msg, s = play("mahjong", s, "draw", author="alice")
        self.assertTrue(ok, msg)
        self.assertEqual(s["flowers"][0], ["F1"])
        self.assertIn("3p", s["hands"][0])
        self.assertEqual(len(s["hands"][0]), 14)
        self.assertEqual(s["wall"], [])
        self.assertEqual(s["phase"], "discard")

    def test_board_hides_all_hands_and_shows_wall_and_discards(self):
        from games import svg
        s = GAMES["mahjong"].new(seed=3)
        s["discards"][0] = ["1m", "2m", "3m", "4m", "5m", "6m"]
        s["discards"][2] = ["E", "S"]
        s["melds"][1] = [["1p", "1p", "1p"]]
        s["turn"] = 1
        out = svg.board_svg("mahjong", s)
        self.assertNotIn("YOUR TILES", out)
        self.assertEqual(out.count("— HIDDEN"), 4)
        # face-up tiles = melds + flowers + discards
        faces = 3 + sum(len(f) for f in s["flowers"]) + 8
        self.assertEqual(out.count('fill="#fbf6e8"'), faces)
        # face-down tiles = wall + all four hands
        backs = len(s["wall"]) + sum(len(h) for h in s["hands"])
        self.assertEqual(out.count('fill="#2e7d5b"'), backs)
        self.assertIn(f"WALL", out)
        self.assertIn(f">{len(s['wall'])}<", out)
        self.assertIn("DISCARDS (6)", out)
        self.assertIn("DISCARDS (2)", out)
        self.assertIn("萬", out)

    def test_seat_binding_first_look(self):
        m = GAMES["mahjong"]
        s = m.new(seed=3)
        # first look with an invalid move binds the account to the seat to move
        ok, msg = m.apply(s, "discard|9z", "alice")
        self.assertFalse(ok)
        self.assertEqual(s["seat_users"][0], ["alice"])
        # one seat can hold many accounts
        ok, msg = m.apply(s, "discard|9z", "bob")
        self.assertFalse(ok)
        self.assertEqual(s["seat_users"][0], ["alice", "bob"])
        # alice (East) cannot play South's turn
        tile = s["hands"][0][0]
        ok, msg = m.apply(s, f"discard|{tile}", "bob")
        self.assertTrue(ok, msg)
        self.assertEqual(s["turn"], 1)
        ok, msg = m.apply(s, "draw", "alice")
        self.assertFalse(ok)
        self.assertIn("playing as East", msg)
        self.assertIn("only play East", msg)
        # a new account first looking at South binds South
        move = "draw" if s["phase"] == "claim" else f"discard|{s['hands'][1][0]}"
        ok, msg = m.apply(s, move, "carol")
        self.assertTrue(ok, msg)
        self.assertEqual(s["seat_users"][1], ["carol"])

    def test_ron_and_self_draw(self):
        s = GAMES["mahjong"].new(seed=1)
        s["hands"][0] = ["1m", "2m", "3m", "4p", "5p", "6p", "7s", "8s", "9s", "E", "E", "E", "R", "R"]
        s["hands"][1] = ["1p", "2p", "3p", "4p", "5p", "6p", "7s", "8s", "9s", "W", "W", "W", "R"]
        s["turn"] = 0
        s["phase"] = "discard"
        ok, msg, s = play("mahjong", s, "win", author="alice")
        self.assertTrue(ok, msg)
        self.assertEqual(s["status"], "finished")
        self.assertEqual(s["winner"], "East")
        s = GAMES["mahjong"].new(seed=1)
        s["hands"][0] = ["1m", "2m", "3m", "4p", "5p", "6p", "7s", "8s", "9s", "E", "E", "E", "R", "F"]
        s["hands"][1] = ["1p", "2p", "3p", "4p", "5p", "6p", "7s", "8s", "9s", "R", "R", "R", "F"]
        s["turn"] = 0
        s["phase"] = "discard"
        ok, msg, s = play("mahjong", s, "discard|F", author="alice")
        self.assertTrue(ok, msg)
        ok, msg, s = play("mahjong", s, "ron", author="bob")
        self.assertTrue(ok, msg)
        self.assertEqual(s["winner"], "South")
        self.assertGreaterEqual(s["fan"], 3)
        # min 3 fan: a valid hand with too few fan is rejected
        s = GAMES["mahjong"].new(seed=1)
        s["flowers"] = [[], [], [], []]
        # low fan hand: 4 chows + pair of 5m = 1 fan on discard, 2 fan on self-draw
        s["hands"][0] = ["1m", "2m", "3m", "4p", "5p", "6p", "7s", "8s", "9s", "2s", "3s", "4s", "5m", "5m"]
        s["turn"] = 0
        s["phase"] = "discard"
        fan, items = GAMES["mahjong"].fan_breakdown(s["hands"][0], [], [], 0, self_draw=False)
        self.assertLess(fan, 3)
        ok, msg, s = play("mahjong", s, "win", author="alice")
        self.assertFalse(ok)
        self.assertIn("at least 3 fan", msg)
        # same hand with self-draw adds 1 fan but stays under 3 without flowers
        fan, items = GAMES["mahjong"].fan_breakdown(s["hands"][0], [], [], 0, self_draw=True)
        self.assertEqual(fan, 2)
        # a flush hand scores 7 fan
        flush_hand = ["1m", "2m", "3m", "4m", "5m", "6m", "7m", "8m", "9m", "1m", "2m", "3m", "5m", "5m"]
        fan, items = GAMES["mahjong"].fan_breakdown(flush_hand, [], [], 0, self_draw=False)
        self.assertEqual(fan, 8)  # full flush 7 + all chows 1
        self.assertIn("Full flush", [name for name, _ in items])
        # flower tiles give 1 fan each
        fan, items = GAMES["mahjong"].fan_breakdown(flush_hand, [], ["F1", "F2"], 0, self_draw=False)
        self.assertEqual(fan, 10)


class EngineTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self._old = engine.GAMES_DIR
        engine.GAMES_DIR = self.tmp
        engine.init_tables(now=NOW, seed=5)

    def tearDown(self):
        engine.GAMES_DIR = self._old
        shutil.rmtree(self.tmp)

    def test_issue_flow_and_markdown(self):
        ok, reply, changed = engine.handle_issue("chess|move|e2e4", "alice", now=NOW)
        self.assertTrue(ok, reply)
        self.assertTrue(changed)
        self.assertIn("Move accepted", reply)
        with open(os.path.join(self.tmp, "chess.md"), encoding="utf-8") as f:
            md = f.read()
        with open(os.path.join(self.tmp, "boards", "chess.svg"), encoding="utf-8") as f:
            board = f.read()
        self.assertIn("♟", board)
        self.assertNotIn("| **8** |", md)
        self.assertIn("Last move: `e2e4`", md)
        self.assertIn("@alice", md)
        self.assertEqual(engine.load_state("chess")["turn"], "b")
        # rejected move does not change the state
        ok, reply, changed = engine.handle_issue("chess|move|e2e4", "bob", now=NOW)
        self.assertFalse(ok)
        self.assertFalse(changed)
        self.assertIn("Illegal", reply)
        self.assertEqual(engine.load_state("chess")["last_move"], "e2e4")
        # every game table renders and has a valid state block
        for game in GAMES:
            path = os.path.join(self.tmp, engine.INFO[game][1] + ".md")
            self.assertTrue(os.path.exists(path), game)
            with open(path, encoding="utf-8") as f:
                text = f.read()
            self.assertIn("<!-- game-table", text, game)
            self.assertIn("games/" + engine.INFO[game][1], engine._rel(game))
            self.assertIsNotNone(engine.load_state(game), game)
            # every table has an SVG graphic and a link to it
            stem = engine.INFO[game][1]
            self.assertIn(f'src="https://raw.githubusercontent.com/jason1015-coder/jason1015-coder/main/games/boards/{stem}.svg"', text, game)
            self.assertIn("https://github.com/jason1015-coder/jason1015-coder/issues/new?title=", text, game)
            svg_path = os.path.join(self.tmp, "boards", stem + ".svg")
            self.assertTrue(os.path.exists(svg_path), game)
            ET.parse(svg_path)
            self.assertIn("Legal moves", text, game)

    def test_bad_titles(self):
        ok, reply, changed = engine.handle_issue("hello world", "bob", now=NOW)
        self.assertFalse(ok)
        self.assertIn("could not read", reply)
        ok, reply, changed = engine.handle_issue("chess|move", "bob", now=NOW)
        self.assertFalse(ok)
        ok, reply, changed = engine.handle_issue("chess|fly|e2e4", "bob", now=NOW)
        self.assertFalse(ok)
        ok, reply, changed = engine.handle_issue("chess|new", "bob", now=NOW)
        self.assertFalse(ok, "the new-table command is removed")
        self.assertIn("could not read", reply)

    def test_mahjong_issue(self):
        state = engine.load_state("mahjong")
        tile = state["hands"][0][0]
        ok, reply, changed = engine.handle_issue(f"mahjong|move|discard|{tile}", "alice", now=NOW)
        self.assertTrue(ok, reply)
        ok, reply, changed = engine.handle_issue("mahjong|move|draw", "alice", now=NOW)
        self.assertFalse(ok)
        self.assertIn("only play East", reply)
        state = engine.load_state("mahjong")
        if state["phase"] == "claim":
            ok, reply, changed = engine.handle_issue("mahjong|move|draw", "bob", now=NOW)
        else:
            tile = state["hands"][1][0]
            ok, reply, changed = engine.handle_issue(f"mahjong|move|discard|{tile}", "bob", now=NOW)
        self.assertTrue(ok, reply)

    def test_sweep_resets_after_five_days(self):
        ok, _, _ = engine.handle_issue("go|move|D4", "alice", now=NOW)
        self.assertTrue(ok)
        self.assertEqual(engine.load_state("go")["board"][3][3], "B")
        reset = engine.sweep("2027-01-05T12:00:00+00:00")  # 4 days later
        self.assertEqual(reset, [])
        self.assertEqual(engine.load_state("go")["board"][3][3], "B")
        reset = engine.sweep(LATER)  # more than 5 days later
        games = [g for g, _ in reset]
        self.assertIn("go", games)
        state = engine.load_state("go")
        self.assertIsNotNone(state)
        self.assertEqual(state["status"], "active")
        self.assertEqual(state["turn"], "B")
        self.assertEqual(state["board"][3][3], ".")
        self.assertEqual(state["last_activity"], LATER)
        # the reset table takes a move again
        ok, reply, changed = engine.handle_issue("go|move|Q16", "bob", now=LATER)
        self.assertTrue(ok, reply)
        # sweep does not touch fresh tables
        reset = engine.sweep(LATER)
        self.assertEqual(reset, [])

    def test_mahjong_seat_binding(self):
        state = engine.load_state("mahjong")
        tile = state["hands"][0][0]
        # invalid first look still binds alice to East, and the binding is saved
        ok, reply, changed = engine.handle_issue("mahjong|move|discard|9z", "alice", now=NOW)
        self.assertFalse(ok)
        self.assertTrue(changed)
        self.assertEqual(engine.load_state("mahjong")["seat_users"][0], ["alice"])
        # a second account can also bind to the same seat
        ok, reply, changed = engine.handle_issue("mahjong|move|discard|9z", "bob", now=NOW)
        self.assertFalse(ok)
        self.assertEqual(engine.load_state("mahjong")["seat_users"][0], ["alice", "bob"])
        # bob plays East, then it is South's turn
        ok, reply, changed = engine.handle_issue(f"mahjong|move|discard|{tile}", "bob", now=NOW)
        self.assertTrue(ok, reply)
        # alice is bound to East and cannot play South
        ok, reply, changed = engine.handle_issue("mahjong|move|draw", "alice", now=NOW)
        self.assertFalse(ok)
        self.assertIn("playing as East", reply)
        # carol first looks at South, binds South, and plays it
        state = engine.load_state("mahjong")
        if state["phase"] == "claim":
            ok, reply, changed = engine.handle_issue("mahjong|move|draw", "carol", now=NOW)
        else:
            tile = state["hands"][1][0]
            ok, reply, changed = engine.handle_issue(f"mahjong|move|discard|{tile}", "carol", now=NOW)
        self.assertTrue(ok, reply)
        self.assertEqual(engine.load_state("mahjong")["seat_users"][1], ["carol"])

    def test_legal_move_links_for_every_game(self):
        for game in GAMES:
            state = engine.load_state(game)
            moves = GAMES[game].legal_moves(state)
            self.assertTrue(moves, game)
            with open(os.path.join(self.tmp, engine.INFO[game][1] + ".md"), encoding="utf-8") as f:
                md = f.read()
            self.assertIn("title=" + game + "%7Cmove%7C", md, game)

    def test_no_new_command_links(self):
        for game in GAMES:
            with open(os.path.join(self.tmp, engine.INFO[game][1] + ".md"), encoding="utf-8") as f:
                md = f.read()
            self.assertNotIn("title=" + game + "%7Cnew", md, game)
        state = engine.load_state("chess")
        state["status"] = "finished"
        state["winner"] = "White"
        engine.write_table("chess", state)
        ok, reply, changed = engine.handle_issue("chess|new", "bob", now=NOW)
        self.assertFalse(ok)
        self.assertEqual(engine.load_state("chess")["status"], "finished")
        # a finished table resets after 5 days with no move
        reset = engine.sweep(LATER)
        self.assertIn("chess", [g for g, _ in reset])
        self.assertEqual(engine.load_state("chess")["status"], "active")


if __name__ == "__main__":
    unittest.main(verbosity=2)
