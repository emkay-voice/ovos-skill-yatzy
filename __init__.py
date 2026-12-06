# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Yatzy with Emkay, by voice - the Scandinavian rules, 15 lines.

"Play yatzy" - say roll, keep some dice ("keep the fives", "keep 6 6 4")
and roll again, and say where it goes ("on sixes", "full house"). Or roll
your own dice and tell Emkay what you got ("3 3 5 6 1"). Emkay rolls its
own dice on the screen and says how it plays them. Emkay keeps both score
sheets. The game is saved as you go - also for your other devices with My
Emkay. Made for Emkay, works on any OpenVoiceOS."""
from .boardgame import BoardGameSkill, normalize
from .engine import Game, new_game, total
from .picture import compose


class YatzySkill(BoardGameSkill):
    WORDS = "yatzy.json"
    VOC = "yatzy_skill"
    BUS = "yatzy"
    URI = "yatzy:game"
    ICON = "https://raw.githubusercontent.com/emkay-voice/ovos-skill-yatzy/main/icon.png"
    BACKGROUND = "#12161c"
    DEFAULTS = {"pictures": True, "layout": "auto", "dice": "screen"}

    def _said(self, utterance, key):
        said = f" {normalize(utterance)} "
        return any(f" {normalize(w)} " in said for w in self._words().get(key, []))

    def _choice(self, utterance, key):
        said = f" {normalize(utterance)} "
        for name, spoken in self._words().get(key, {}).items():
            if any(f" {normalize(w)} " in said for w in spoken):
                return name
        return None

    def wants_new(self, utterance):
        return bool(utterance) and bool(self._choice(utterance, "levels") or self._said(utterance, "emkay_first")
                                         or self._said(utterance, "real_dice") or self._said(utterance, "screen_dice"))

    def new_game(self, utterance=""):
        real = self.setting("dice") == "real"
        if utterance and self._said(utterance, "real_dice"):
            real = True
        if utterance and self._said(utterance, "screen_dice"):
            real = False
        first = "emkay" if utterance and self._said(utterance, "emkay_first") else "you"
        return new_game(self._choice(utterance, "levels") or "normal", real, first)

    def make_game(self, g):
        return Game(g, self._words())

    def picture(self, game, portrait):
        return compose(game.g, game.words, game.words["title"], portrait=portrait)

    def panel_status(self, g):
        words = self._words()
        return {"points": f'{total(g["sheet"]["you"])} – {total(g["sheet"]["emkay"])}',
                "dice_kind": words.get("cp_dice", {}).get("real" if g.get("real") else "screen", "")}
