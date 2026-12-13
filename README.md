# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-yatzy/main/icon.png' card_color='#9F1239' width='50' height='50' style='vertical-align:bottom'/> Yatzy

**Yatzy with Emkay, by voice – the Scandinavian rules, fifteen lines.** Say *roll*, keep the dice you
like – *"keep the fives"*, *"keep 6 6 4"* – and say where it goes: *"on sixes"*, *"full house"*. Or
roll your own dice at the table and tell Emkay what you got: *"3 3 5 6 1"*. Emkay rolls its own
dice on the screen, says how it plays them, and keeps both score sheets. Made for
[Emkay](https://emkay.ai), works on any OpenVoiceOS.

<img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-yatzy/main/screenshot.png' alt='Yatzy on a lying screen' height='300'/> <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-yatzy/main/screenshot-portrait.png' alt='Yatzy on a standing screen' height='300'/>

## Examples

```
"play yatzy"                    "play yatzy with real dice"     "play yatzy, you start"
"roll"    "keep the fives"    "keep 6 6 4"    "roll again"
"on sixes"    "two pairs"    "full house"    "chance"
"what is left?"                 "score"                         "what did you get?"
"give me a hint"                "show the rules"                "stop playing"

"spil yatzy", "slå", "behold femmerne", "behold 6 6 4", "på seksere", "fuldt hus",
"hvad er tilbage", "spil yatzy med rigtige terninger", "vis reglerne"            (Danish)
```

With real dice there is no *keep*: you roll, and tell Emkay all five dice each time – *"3 3 5 6 1"*,
then *"3 3 5 5 5"* – and then where it goes. You can choose real dice for every game in the settings,
or say *with real dice* when you start.

While you play, everything you say goes to the game first – before any other skill – until you
say *stop* or *stop playing* (the game is saved), or a few minutes pass in silence.

## The rules

*"Show the rules"* puts them on the screen as a page of their own, and Emkay reads them. They are on
the skill's page in the control panel too.

- Five dice, three rolls a turn. After a roll, keep the dice you like and roll the rest again – or
  stop. Then the turn goes on one of your 15 lines, each line once; if the dice do not fit, a line
  gets 0.
- **Ones to sixes:** the sum of those dice. 63 or more in the top six gives a **bonus of 50**.
- **One pair, two pairs, three and four of a kind:** the sum of those dice.
- **Small straight** 1-2-3-4-5: 15. **Large straight** 2-3-4-5-6: 20. **Full house** (three and
  two): the sum. **Chance:** all five. **Yatzy** (five the same): 50.
- When both sheets are full, the most points wins.

## Emkay's play

Emkay weighs every sensible set of dice to keep by rolling the rest in its head many times, and puts
its turn where it is worth most – minding the bonus, and not wasting good lines on poor dice. On
*easy* it simply keeps the dice it has most of. *"Give me a hint"* tells you what Emkay would keep,
or where it would put your dice.

## "Play ..." and OCP

OpenVoiceOS lets its media player (OCP) answer every *play ...*. So Yatzy is a common play skill
too: when OCP searches for "yatzy", the skill answers with the game (`MediaType.GAME`), and OCP hands
it over. When the game ends, OCP is told, so *pause*, *next* and *play* are the music's again.

## Saved as you go

After every turn the game is saved – on the device, and with My Emkay for your other devices too.
*Stop playing*, and *play yatzy* goes on where you were. *Start yatzy over* starts again.

## Pictures

The five dice of the turn with the kept ones ringed in gold, how many rolls are left, and the score
sheet with both columns, the bonus and the totals – the line just written is marked. One plain SVG,
so it shows on every screen, the Mark II's too. On a standing screen – Emkay on a phone – the sheet
goes under the dice. No background music.

## Settings

In the control panel (*Yatzy*, under Everyday): the game on now or the saved one, start it on the
device, start over, stop – and **Your dice** (on the screen, or real dice you tell Emkay about),
**Show pictures** and **Layout** (`auto`, `portrait`, `landscape`).

**Time to think** (`answer_seconds`, 60 seconds): your move is heard without the wake word,
however long you think – the listener's hybrid mode, through [ovos-patient-listening](https://github.com/emkay-voice/ovos-patient-listening). After a quiet while it says "take your time", then "are you
still there?", and then the game waits, saved, for the wake word.

## For developers

The scoring and Emkay's play (`engine.py`) are plain Python with no OVOS in it:
`Game(new_game(), words).handle("roll")`, `score("house", [2, 2, 5, 5, 5])`. The game is a small dict
that is saved as JSON. The words of each language are in `locale/<lang>/yatzy.json`; spoken numbers
are in `spoken_numbers.py`. `boardgame.py` is what every board game of emkay-voice does the same way.

## Languages

Catalan, Danish, Dutch, English, French, Galician, German, Italian, Norwegian (bokmål), Portuguese
(Brazil and Portugal), Spanish, Swedish and Basque. Everything except English and Danish is machine
translated and only loosely read through by a native Dane – corrections are very welcome.

## Category

**Entertainment**

## Tags

#game #dice #yatzy #emkay

## Questions and ideas

Ask, share an idea or show what you made in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-yatzy/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
