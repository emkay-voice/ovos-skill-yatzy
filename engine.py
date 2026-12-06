"""Yatzy (the Scandinavian rules): the scoring, Emkay's play and the game by
voice. Plain Python, no OVOS.

You and Emkay take turns: up to three rolls of five dice, keeping some
between rolls, and then the roll is put on one of the 15 lines of your
sheet. With real dice you roll yourself and tell Emkay what you got; Emkay
rolls its own dice on the screen."""
import random
from collections import Counter

CATS = ["ones", "twos", "threes", "fours", "fives", "sixes", "pair", "two_pairs", "three_kind", "four_kind",
        "small", "large", "house", "chance", "yatzy"]
UPPER = CATS[:6]
BONUS_AT, BONUS = 63, 50
# what a line is worth on an ordinary turn - a score below it is a waste
BASE = {"ones": 2, "twos": 5, "threes": 8, "fours": 11, "fives": 14, "sixes": 17, "pair": 8, "two_pairs": 14,
        "three_kind": 11, "four_kind": 8, "small": 5, "large": 5, "house": 11, "chance": 21, "yatzy": 8}


def score(cat, dice):
    c = Counter(dice)
    if cat in UPPER:
        v = UPPER.index(cat) + 1
        return v * c[v]
    pairs = sorted((v for v, n in c.items() if n >= 2), reverse=True)
    if cat == "pair":
        return 2 * pairs[0] if pairs else 0
    if cat == "two_pairs":
        return 2 * (pairs[0] + pairs[1]) if len(pairs) >= 2 else 0
    if cat == "three_kind":
        v = max((v for v, n in c.items() if n >= 3), default=0)
        return 3 * v
    if cat == "four_kind":
        v = max((v for v, n in c.items() if n >= 4), default=0)
        return 4 * v
    if cat == "small":
        return 15 if sorted(dice) == [1, 2, 3, 4, 5] else 0
    if cat == "large":
        return 20 if sorted(dice) == [2, 3, 4, 5, 6] else 0
    if cat == "house":
        return sum(dice) if sorted(c.values()) == [2, 3] else 0
    if cat == "chance":
        return sum(dice)
    if cat == "yatzy":
        return 50 if 5 in c.values() else 0
    raise ValueError(cat)


def upper_sum(sheet):
    return sum(sheet[c] for c in UPPER if c in sheet)


def total(sheet):
    up = upper_sum(sheet)
    return sum(sheet.values()) + (BONUS if up >= BONUS_AT else 0)


def worth(cat, dice, sheet):
    """How good it is to put these dice on this line now."""
    s = score(cat, dice)
    w = s - BASE[cat]
    if cat in UPPER:
        v = UPPER.index(cat) + 1
        w += 8 if s >= 3 * v else -(3 * v - s) / 2  # on course for the bonus or not
        if upper_sum(sheet) < BONUS_AT <= upper_sum(sheet) + s:
            w += 30
    if cat == "yatzy" and s:
        w += 40
    return w


def best_line(dice, sheet):
    open_ = [c for c in CATS if c not in sheet]
    return max(open_, key=lambda c: (worth(c, dice, sheet), -CATS.index(c)))


def _keeps(dice):
    """Sensible sets of dice to keep."""
    c = Counter(dice)
    out = {tuple(sorted(dice)), ()}
    for v in c:
        out.add(tuple([v] * c[v]))
    pairs = [v for v, n in c.items() if n >= 2]
    if len(pairs) >= 2:
        out.add(tuple(sorted([pairs[0]] * 2 + [pairs[1]] * 2)))
    for lo, hi in ((1, 5), (2, 6)):
        run = sorted({d for d in dice if lo <= d <= hi})
        if len(run) >= 3:
            out.add(tuple(run))
    for v, n in c.items():
        if n >= 3 and len(c) >= 2:
            other = max(u for u in c if u != v)
            out.add(tuple(sorted([v] * 3 + [other] * min(2, c[other]))))
    return list(out)


def choose_keep(dice, rolls_left, sheet, rng, samples=120):
    """The dice Emkay keeps before rolling again."""
    best, best_value = tuple(sorted(dice)), -1e9
    for keep in _keeps(dice):
        value = 0.0
        for _ in range(samples):
            roll = list(keep) + [rng.randint(1, 6) for _ in range(5 - len(keep))]
            if rolls_left > 1 and len(keep) < 5:  # a second chance: keep the most common and roll once more
                c = Counter(roll)
                v, n = c.most_common(1)[0]
                if n < 4:
                    roll = [v] * n + [rng.randint(1, 6) for _ in range(5 - n)]
            value += max(worth(cat, roll, sheet) for cat in CATS if cat not in sheet)
        value /= samples
        if value > best_value:
            best, best_value = keep, value
    return list(best)


def roll(rng, keep=()):
    return list(keep) + [rng.randint(1, 6) for _ in range(5 - len(keep))]


def new_game(level="normal", real=False, first="you", seed=None):
    return {"sheet": {"you": {}, "emkay": {}}, "turn": first, "dice": [], "held": [], "rolls": 0, "real": real,
            "round": 1, "over": None, "last": None, "level": level,
            "seed": random.randrange(10 ** 6) if seed is None else seed, "moves": 0}


class Game:
    """A game and the words of the language it is played in."""

    def __init__(self, g, words):
        self.g = g
        self.words = words

    def say(self, key, capital=True, **values):
        text = self.words["say"][key]
        if isinstance(text, list):
            text = random.Random(self.g["moves"]).choice(text)
        text = text.format(**values)
        return text[:1].upper() + text[1:] if capital else text

    def _norm(self, utterance):
        from .spoken_numbers import _normalize
        return f" {_normalize(utterance)} "

    def _said(self, utterance, key):
        from .spoken_numbers import _normalize
        said = self._norm(utterance)
        return any(f" {_normalize(w)} " in said for w in self.words.get(key, []))

    def listing(self, items):
        items = [str(i) for i in items]
        if not items:
            return self.say("none", capital=False)
        if len(items) == 1:
            return items[0]
        return self.say("list", capital=False, items=", ".join(items[:-1]), last=items[-1])

    def rng(self):
        return random.Random(self.g["seed"] * 1000 + self.g["moves"])

    def numbers(self, utterance):
        from .spoken_numbers import numbers_in
        return [n for n in numbers_in(utterance, self.words.get("lang", "en"), top=6) if 1 <= n <= 6]

    def faces(self, utterance):
        """Dice values named by word: "the fives", "femmerne"."""
        from .spoken_numbers import _normalize
        said = self._norm(utterance)
        return [int(v) for v, ws in self.words["faces"].items() if any(f" {_normalize(w)} " in said for w in ws)]

    def category(self, utterance):
        from .spoken_numbers import _normalize
        said = self._norm(utterance)
        found = [(len(_normalize(w)), c) for c, ws in self.words["cat_words"].items() for w in ws
                 if f" {_normalize(w)} " in said]
        return max(found)[1] if found else None

    def cat(self, c):
        return self.words["cats"][c]

    def dice_text(self, dice):
        return self.listing(sorted(dice))

    # -- the turn ----------------------------------------------------------------
    def _score(self, who, c):
        g = self.g
        s = score(c, g["dice"])
        before = upper_sum(g["sheet"][who])
        g["sheet"][who][c] = s
        g["last"] = {"who": who, "cat": c, "score": s, "dice": list(g["dice"])}
        g["moves"] += 1
        text = self.say("you_scored" if who == "you" else "i_scored", score=s, cat=self.cat(c))
        if c in UPPER and before < BONUS_AT <= upper_sum(g["sheet"][who]):
            text += " " + self.say("bonus_you" if who == "you" else "bonus_me")
        return text

    def _next(self):
        """Hand the turn on; the game ends when both have filled their sheets."""
        g = self.g
        g["dice"], g["held"], g["rolls"] = [], [], 0
        if len(g["sheet"]["you"]) == len(CATS) and len(g["sheet"]["emkay"]) == len(CATS):
            you, me = total(g["sheet"]["you"]), total(g["sheet"]["emkay"])
            g["over"] = "won" if you > me else "lost" if me > you else "draw"
            return self.say({"won": "you_win", "lost": "i_win", "draw": "draw"}[g["over"]], you=you, me=me)
        g["turn"] = "emkay" if g["turn"] == "you" else "you"
        return None

    def emkay_turn(self):
        g = self.g
        rng = self.rng()
        sheet = g["sheet"]["emkay"]
        parts = []
        dice = roll(rng)
        parts.append(self.say("i_rolled", dice=self.dice_text(dice)))
        rolls = 1
        level = g["level"]
        while rolls < 3:
            if level == "easy":
                c = Counter(dice).most_common(1)[0][0]
                keep = [d for d in dice if d == c]
            else:
                keep = choose_keep(dice, 3 - rolls, sheet, rng, samples=60 if level == "normal" else 160)
            if len(keep) == 5:
                break
            parts.append(self.say("i_keep_roll", dice=self.dice_text(keep)) if keep else self.say("i_roll_all"))
            dice = roll(rng, keep)
            parts.append(self.say("i_rolled", dice=self.dice_text(dice)))
            rolls += 1
        g["dice"], g["held"], g["rolls"] = dice, [], rolls
        c = best_line(dice, sheet)
        parts.append(self._score("emkay", c))
        end = self._next()
        if end:
            parts.append(end)
        return " ".join(parts)

    def prompt(self):
        g = self.g
        if g["real"]:
            return self.say("your_turn_real")
        return self.say("your_turn")

    def after_roll(self):
        g = self.g
        text = self.say("you_rolled", dice=self.dice_text(g["dice"]))
        if g["rolls"] >= 3:
            return text + " " + self.say("last_roll")
        return text + " " + self.say("roll_again", n=3 - g["rolls"])

    def status(self):
        g = self.g
        return self.say("status", you=total(g["sheet"]["you"]), me=total(g["sheet"]["emkay"]))

    def describe(self):
        g = self.g
        if g["over"]:
            return self.status()
        if g["moves"] == 0 and not g["dice"]:
            intro = self.say("intro_real" if g["real"] else "intro_rules")
            if g["turn"] == "emkay":
                return intro + " " + self.say("i_start") + " " + self.emkay_turn() + " " + self.prompt()
            return intro + " " + self.prompt()
        if g["turn"] == "emkay":
            text = self.emkay_turn()
            return text if g["over"] else text + " " + self.prompt()
        if g["dice"]:
            return self.after_roll()
        return self.status() + " " + self.prompt()

    def _score_and_go(self, c):
        g = self.g
        text = self._score("you", c)
        end = self._next()
        if end:
            return text + " " + end
        text += " " + self.emkay_turn()
        return text if g["over"] else text + " " + self.prompt()

    def handle(self, utterance):
        g = self.g
        if self._said(utterance, "help"):
            return self.say("help_real" if g["real"] else "help")
        if self._said(utterance, "status_q"):
            return self.status()
        if self._said(utterance, "open_q"):
            return self.say("open", cats=self.listing(self.cat(c) for c in CATS if c not in g["sheet"]["you"]))
        if self._said(utterance, "repeat"):
            last = g["last"]
            if g["dice"]:
                return self.after_roll()
            if last and last["who"] == "emkay":
                return self.say("i_scored", score=last["score"], cat=self.cat(last["cat"])) + " " + self.prompt()
            return self.prompt()
        if self._said(utterance, "hint"):
            if not g["dice"]:
                return self.say("roll_first_real" if g["real"] else "roll_first")
            sheet = g["sheet"]["you"]
            if g["rolls"] < 3:
                keep = choose_keep(g["dice"], 3 - g["rolls"], sheet, self.rng(), samples=80)
                c = best_line(g["dice"], sheet)
                if len(keep) == 5:
                    return self.say("hint_score", cat=self.cat(c), score=score(c, g["dice"]))
                return self.say("hint_keep", dice=self.dice_text(keep) if keep else self.say("nothing", capital=False))
            c = best_line(g["dice"], sheet)
            return self.say("hint_score", cat=self.cat(c), score=score(c, g["dice"]))
        numbers = self.numbers(utterance)
        if g["real"] and len(numbers) == 5:  # five dice said: the roll, even if a word of it names a line too
            if g["rolls"] >= 3:
                return self.say("no_rolls")
            g["dice"], g["rolls"] = numbers, g["rolls"] + 1
            g["moves"] += 1
            return self.after_roll()
        c = self.category(utterance)
        keep_said = self._said(utterance, "keep")
        if c and not keep_said:
            if not g["dice"]:
                return self.say("roll_first_real" if g["real"] else "roll_first")
            if c in g["sheet"]["you"]:
                return self.say("used", cat=self.cat(c))
            return self._score_and_go(c)
        if g["real"]:
            if numbers:
                return self.say("five_dice", n=len(numbers))
            return self.say("real_say")
        if self._said(utterance, "roll") or keep_said:
            if g["rolls"] >= 3:
                return self.say("no_rolls")
            keep = []
            if g["dice"]:
                if keep_said and self._said(utterance, "all"):
                    return self.say("kept_all")
                wanted = numbers + [v for v in self.faces(utterance) for _ in range(g["dice"].count(v))]
                pool = list(g["dice"])
                for v in wanted:
                    if v in pool:
                        pool.remove(v)
                        keep.append(v)
                if keep_said and not keep:
                    return self.say("keep_what", dice=self.dice_text(g["dice"]))
            g["dice"] = roll(self.rng(), keep)
            g["held"] = keep
            g["rolls"] += 1
            g["moves"] += 1
            return self.after_roll()
        return self.say("say_what")
