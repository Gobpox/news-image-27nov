[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/Gobpox/news-image-27nov/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/Gobpox/news-image-27nov/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

# The World in One Picture — Friday 27 November 2026

A make.fun `news-image-20261127` entry: one 1024×1024 image summing up
Friday 27 November 2026's world news in a map-column layout built for
small-size legibility — three hero panels stacked down the left
(≥40px headlines, drawn scene at the left of each panel with its
label inside the scene), a tall dot-map panel down the right whose
11 numbered pins index the pictured stories, a horizontal four-cell
numbers strip, eight cards in a 4×2 grid with 72px medallion
pictograms and ≥30px headlines, and a bottom zone with the ALSO rail
in big type (18px mains) beside the date check, the how-sure legend
and the sources footer. Exactly 31 stories, every story dated to the
day. The strap count is computed from the story table, never
hand-typed.

## The day

The IRGC says a tanker hit a mine in the Strait of Hormuz on Friday
morning — a claim with no vessel named and no independent
confirmation, so the hero carries a REPORTED chip, not CONFIRMED.
Russia fires 155 drones at Ukraine overnight, 110 of them downed;
in Gaza, Hamas chief Khalil al-Hayya's son survives a dawn strike
while five Palestinians are killed. New Zealand's final count
leaves the ruling coalition one seat short of a majority; Chinese
stocks surge as Beijing backs its state investors; Wall Street
closes its best week since April 2025.

## Craft amendments (from the previous edition's verdict)

Edition 24 finished 1W–1D–1L, not a finalist. The jury criticised a
numbers rail that mixed unrelated counts, and small type in the lower
half. This edition answers both with scale, not density: the type
floors are locked first (hero headlines ≥40px, card headlines ≥30px,
decks ≥16px, ALSO mains ≥18px with ≥14px subs, kickers and in-scene
labels ≥14px) and the story count is whatever fits at that scale —
31 stories; the rest were cut rather than shrunk. The numbers strip
stays four separate cells, each with its own role label and one line
of context (DRONES, MARKETS, VOTES, HUNGER — never one mixed
statistics column). The pictured layer is confirmed-only except for
the Hormuz hero, whose unverified claim is labelled REPORTED in the
panel itself; single-outlet stories sit in ALSO with a red R marker.
The map panel is the page's index — pin numbers match the numbered
discs on the heroes and cards, and the segmented tally bar under the
map is computed from the story table. Map dots are generated from
rough continent ellipses in the same lon/lat projection as the pins,
so every pin sits on land.

## Date traps

Thursday's biggest stories are named in the date check, not printed
as Friday news: the Kuwait drone strike, the Thanksgiving storm
peak, the ECB pick, the Gaza strikes, the Ebola count and the Trump
GDP row; Wednesday's SpaceX satellite approval and Tuesday's
Senegal title likewise. Two first-sweep repeats were caught and
excluded before the story set was locked: the SpaceX approval
(Wednesday 25 November, not Friday) and the North Korea missile-halt
claim (published Thursday 26 November, unverified). Two conflicting
figures were left out of the image entirely rather than picked
arbitrarily: the Chinese semiconductor index (+19% vs +17.59%) and
the Karachi sealed-buildings count (14 vs 143).

## Build

`draw.py` renders `entry.png` with Pillow from a single story data
table (strap, region tally and field tally are computed from that
table). Figures live in `figures.json`, the single registry every
panel draws its numbers from. `main.py` is the competition entry
point: it copies `entry.png` to the output directory, standard
library only, deterministic bytes.

## Gates

- `check_numbers.py` passes with no FAIL (exit 0).
- Six ink-measured audits (text-vs-text, text-vs-line,
  text-vs-graphics, medallion ink, map-pin separation, box bounds)
  all report 0 findings at a 3px minimum clearance.
- Name-consistency gate: one spelling per name in the image.
- `gate_300.py` + checklist read by eye: date, all three hero
  headlines, all eight card headlines, map pins, the numbers strip
  and the ALSO main lines all stand on their own at 300px.
- Two runs of `draw.py` produce byte-identical PNGs.

SPDX-License-Identifier: MIT
