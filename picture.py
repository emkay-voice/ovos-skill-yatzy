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

"""The dice on the table and the score sheet: the five dice of the turn
(the kept ones ringed in gold), how many rolls are left, and both columns
of the sheet - with the sum of the top, the bonus and the total. One plain
SVG - 800 x 500 lying, 480 x 960 standing."""
from xml.sax.saxutils import escape

from .engine import BONUS, BONUS_AT, CATS, UPPER, total, upper_sum

BG = "#12161c"
FONT = "font-family=\"DejaVu Sans, Arial, sans-serif\""
GOLD = "#ffd23f"
PIPS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
        5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}


def die(x, y, size, value, held=False):
    r = size * 0.1
    out = [f'<rect x="{x:.1f}" y="{y + size * 0.06:.1f}" width="{size:.1f}" height="{size:.1f}" rx="{size * 0.18:.1f}" fill="#000" fill-opacity="0.35"/>',
           f'<rect x="{x:.1f}" y="{y:.1f}" width="{size:.1f}" height="{size:.1f}" rx="{size * 0.18:.1f}" fill="#fbfaf6" '
           f'stroke="{GOLD if held else "#c9c3b4"}" stroke-width="{5 if held else 2}"/>']
    for dx, dy in PIPS[value]:
        out.append(f'<circle cx="{x + size / 2 + dx * size * 0.27:.1f}" cy="{y + size / 2 + dy * size * 0.27:.1f}" '
                   f'r="{r:.1f}" fill="#1b1b1f"/>')
    return "".join(out)


def dice_row(g, x, y, size, gap):
    dice = g.get("dice") or []
    if not dice:
        return "".join(f'<rect x="{x + k * (size + gap):.1f}" y="{y}" width="{size}" height="{size}" rx="{size * 0.18:.1f}" '
                       f'fill="none" stroke="#3a4250" stroke-width="2" stroke-dasharray="6 5"/>' for k in range(5))
    held = list(g.get("held") or [])
    out = []
    for k, v in enumerate(sorted(dice)):
        is_held = v in held
        if is_held:
            held.remove(v)
        out.append(die(x + k * (size + gap), y, size, v, is_held))
    return "".join(out)


def sheet(g, words, x, y, w, row):
    cats = words.get("cats", {})
    p = words.get("panel", {})
    you, me = g["sheet"]["you"], g["sheet"]["emkay"]
    last = g.get("last") or {}
    cw = 62
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{row * 19 + 8}" rx="10" fill="#1a2030"/>']
    label = f'font-size="{row * 0.58:.0f}" fill="#d8deea" {FONT}'
    head = f'font-size="{row * 0.58:.0f}" font-weight="bold" fill="{GOLD}" text-anchor="middle" {FONT}'
    yy = y + row * 0.85
    out.append(f'<text x="{x + w - cw * 1.5:.0f}" y="{yy:.0f}" {head}>{escape(p.get("you", "You"))}</text>')
    out.append(f'<text x="{x + w - cw * 0.5:.0f}" y="{yy:.0f}" {head}>{escape(p.get("emkay", "Emkay"))}</text>')

    def line(k, name, a, b, bold=False, mark=None):
        top = y + row * (k + 1) + 4
        if k % 2 == 0:
            out.append(f'<rect x="{x + 4}" y="{top:.0f}" width="{w - 8}" height="{row}" fill="#ffffff" fill-opacity="0.04"/>')
        weight = ' font-weight="bold"' if bold else ""
        out.append(f'<text x="{x + 12}" y="{top + row * 0.72:.0f}" {label}{weight}>{escape(name)}</text>')
        for col, val in ((1.5, a), (0.5, b)):
            cx = x + w - cw * col
            if mark == col:
                out.append(f'<rect x="{cx - cw / 2 + 4:.0f}" y="{top + 2:.0f}" width="{cw - 8}" height="{row - 4}" rx="5" fill="{GOLD}" fill-opacity="0.3"/>')
            text = "" if val is None else str(val)
            out.append(f'<text x="{cx:.0f}" y="{top + row * 0.72:.0f}" text-anchor="middle" {label}{weight}>{text}</text>')

    k = 0
    for c in CATS:
        mark = 1.5 if last.get("who") == "you" and last.get("cat") == c else 0.5 if last.get("who") == "emkay" and last.get("cat") == c else None
        line(k, cats.get(c, c), you.get(c), me.get(c), mark=mark)
        k += 1
        if c == UPPER[-1]:
            line(k, p.get("bonus", "Bonus"), BONUS if upper_sum(you) >= BONUS_AT else f"{upper_sum(you)}/{BONUS_AT}",
                 BONUS if upper_sum(me) >= BONUS_AT else f"{upper_sum(me)}/{BONUS_AT}")
            k += 1
    line(k, p.get("total", "Total"), total(you), total(me), bold=True)
    return "".join(out)


def _caption(g, words, x, y, w):
    p = words.get("panel", {})
    if g.get("over"):
        text, colour = p.get(g["over"], ""), GOLD if g["over"] == "won" else "#e9edf5"
    elif g["turn"] == "you":
        left = 3 - g.get("rolls", 0)
        text, colour = (p.get("your_turn", "") + (f" · {p.get('rolls_left', '{n}').format(n=left)}" if g.get("dice") else "")), "#a9b7d0"
    else:
        text, colour = p.get("emkay", "Emkay"), "#a9b7d0"
    return (f'<text x="{x + w / 2}" y="{y}" text-anchor="middle" font-size="24" font-weight="bold" fill="{colour}" '
            f'{FONT}>{escape(text)}</text>')


def compose(g, words, title="YATZY", portrait=False):
    head = (f'<text x="{{x}}" y="{{y}}" text-anchor="middle" font-size="36" font-weight="bold" letter-spacing="5" '
            f'fill="{GOLD}" {FONT}>{escape(title.upper())}</text>')
    if portrait:
        W, H = 480, 960
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
                 f'<rect width="{W}" height="{H}" fill="{BG}"/>', head.format(x=W / 2, y=60),
                 dice_row(g, 30, 110, 74, 14), _caption(g, words, 0, 232, W),
                 sheet(g, words, 20, 262, W - 40, 32), "</svg>"]
    else:
        W, H = 800, 500
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
                 f'<rect width="{W}" height="{H}" fill="{BG}"/>', head.format(x=200, y=80),
                 dice_row(g, 22, 190, 64, 10), _caption(g, words, 0, 320, 400),
                 sheet(g, words, 410, 14, 376, 24.6), "</svg>"]
    return "".join(parts)
