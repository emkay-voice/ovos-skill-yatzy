"""Yatzy: the scoring, Emkay's play and the game by voice in every language."""
import xml.etree.ElementTree as ET

import pytest

from conftest import LANGS, words_for
from ovos_skill_yatzy import engine as E
from ovos_skill_yatzy.picture import compose


@pytest.mark.parametrize("cat,dice,want", [
    ("ones", [1, 1, 2, 3, 1], 3), ("sixes", [6, 6, 6, 2, 1], 18), ("fives", [1, 2, 3, 4, 6], 0),
    ("pair", [3, 3, 5, 5, 1], 10), ("pair", [1, 2, 3, 4, 6], 0),
    ("two_pairs", [3, 3, 5, 5, 1], 16), ("two_pairs", [3, 3, 3, 3, 1], 0),
    ("three_kind", [4, 4, 4, 2, 1], 12), ("four_kind", [2, 2, 2, 2, 6], 8), ("four_kind", [2, 2, 2, 6, 6], 0),
    ("small", [5, 3, 1, 2, 4], 15), ("small", [2, 3, 4, 5, 6], 0), ("large", [6, 5, 4, 3, 2], 20),
    ("house", [2, 2, 5, 5, 5], 19), ("house", [5, 5, 5, 5, 5], 0), ("chance", [1, 2, 3, 4, 6], 16),
    ("yatzy", [4, 4, 4, 4, 4], 50), ("yatzy", [4, 4, 4, 4, 3], 0),
])
def test_scores(cat, dice, want):
    assert E.score(cat, dice) == want


def test_bonus():
    sheet = {"ones": 3, "twos": 6, "threes": 9, "fours": 12, "fives": 15, "sixes": 18}
    assert E.upper_sum(sheet) == 63 and E.total(sheet) == 63 + 50
    sheet["sixes"] = 12
    assert E.total(sheet) == 57


def test_emkay_chooses_well():
    assert E.best_line([6, 6, 6, 6, 6], {}) == "yatzy"
    assert E.best_line([2, 3, 4, 5, 6], {}) == "large"
    assert E.best_line([6, 6, 6, 2, 1], {}) == "sixes"


def test_emkay_keeps_well():
    import random
    rng = random.Random(1)
    assert sorted(E.choose_keep([6, 6, 6, 2, 1], 2, {}, rng)) == [6, 6, 6]
    keep = E.choose_keep([2, 3, 4, 5, 1], 2, {}, rng)
    assert len(keep) == 5  # a small straight is kept


def game(lang="en-US", real=False, first="you"):
    g = E.new_game("normal", real, first, seed=3)
    return g, E.Game(g, words_for(lang))


def test_roll_keep_and_score():
    g, play = game()
    assert "Roll first" in play.handle("sixes")
    said = play.handle("roll")
    assert said.startswith("You rolled") and len(g["dice"]) == 5 and g["rolls"] == 1
    first = sorted(g["dice"])
    v = first[0]
    play.handle(f"keep {v}")
    assert g["rolls"] == 2 and v in g["dice"]
    play.handle("roll")
    assert g["rolls"] == 3 and "No more rolls" in play.handle("roll")
    mine = sum(g["dice"])
    said = play.handle("chance")
    assert said.startswith(f"{mine} on Chance.") and "I put" in said and g["sheet"]["you"]["chance"] == mine
    assert "chance" in g["sheet"]["you"] and len(g["sheet"]["emkay"]) == 1 and g["turn"] == "you"


def test_keep_by_name():
    g, play = game()
    play.handle("roll")
    g["dice"] = [5, 5, 2, 3, 5]
    play.handle("keep the fives")
    assert g["dice"].count(5) >= 3 and sorted(g["held"]) == [5, 5, 5]


def test_used_line():
    g, play = game()
    g["sheet"]["you"]["chance"] = 20
    play.handle("roll")
    assert "used" in play.handle("chance")


def test_real_dice():
    g, play = game(real=True)
    assert "five dice" in play.handle("roll").lower() or "five" in play.handle("roll")
    said = play.handle("3 3 5 6 1")
    assert said.startswith("You rolled 1, 3, 3, 5 and 6.") and g["rolls"] == 1
    assert "all five" in play.handle("6 6")
    play.handle("two pairs")
    assert g["sheet"]["you"]["two_pairs"] == 0 and g["turn"] == "you"


def test_whole_game_ends():
    g, play = game()
    for c in E.CATS:
        play.handle("roll")
        play.handle(c.replace("_", " ") if c not in ("three_kind", "four_kind", "small", "large", "house") else
                    {"three_kind": "three of a kind", "four_kind": "four of a kind", "small": "small straight",
                     "large": "large straight", "house": "full house"}[c])
    assert g["over"] in ("won", "lost", "draw")
    assert len(g["sheet"]["you"]) == 15 and len(g["sheet"]["emkay"]) == 15


def test_hint_and_open():
    g, play = game()
    play.handle("roll")
    assert play.handle("hint").startswith("I would")
    assert "Yatzy" in play.handle("what is left")


def test_emkay_can_begin():
    g, play = game(first="emkay")
    said = play.describe()
    assert "I begin." in said and len(g["sheet"]["emkay"]) == 1 and g["turn"] == "you"


def test_pictures_draw():
    g, play = game()
    play.handle("roll")
    play.handle("keep 6")
    for portrait in (False, True):
        ET.fromstring(compose(g, words_for("en-US"), "Yatzy", portrait=portrait))


@pytest.mark.parametrize("lang", LANGS)
def test_every_language(lang):
    w = words_for(lang)
    ex = w["store"]["examples"]
    g, play = game(lang)
    play.handle(ex[1])
    assert g["rolls"] == 1, (lang, ex[1])
    g["dice"] = [5, 5, 2, 3, 5]
    play.handle(ex[2])
    assert sorted(g["held"]) == [5, 5, 5], (lang, ex[2])
    g["dice"] = [6, 6, 4, 1, 2]
    play.handle(ex[3])
    assert sorted(g["held"]) == [4, 6, 6], (lang, ex[3])
    play.handle(ex[4])
    assert "sixes" in g["sheet"]["you"], (lang, ex[4])
    g, play = game(lang)
    play.handle(ex[1])
    play.handle(ex[5])
    assert "house" in g["sheet"]["you"], (lang, ex[5])
    g, play = game(lang, real=True)
    play.handle("3 3 5 6 1")
    assert g["dice"] == [3, 3, 5, 6, 1], lang
    values = dict(items="a", last="b", dice="1, 2", n=2, score=3, cat="X", you=1, me=2, cats="x")
    for text in w["say"].values():
        text.format(**values)
