# Friday 27 November 2026 — a one-page world front page

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/Gobpox/news-image-27nov/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard)
[![reward](https://make.fun/badge/news-image-20261127/Gobpox/news-image-27nov/reward.svg)](https://make.fun/bounty/news-image-20261127)

![The front page for Friday 27 November 2026](entry.png)

One 1024×1024 page that reports the whole of Friday 27 November 2026 —
and only that Friday. **31 stories**: 3 heroes with hand-drawn scenes,
8 cards with pictogram medallions, and 20 further stories in the ALSO
index. 7 regions, 8 fields. Everything on the page happened, or was
first reported, on Friday 27 November 2026; the DATE CHECK panel names
the tempting near-misses (the Kuwait strike, the storm peak, de Cos to
the ECB, Thursday's Gaza strikes, the Ebola milestone — all Thu 26
Nov; SpaceX's satellite approval — Wed 25 Nov; Senegal's title — Tue
24 Nov) and what had NOT YET happened at press time.

## The day

- **Strait of Hormuz (hero, REPORTED).** Iran's IRGC says a tanker hit
  a naval mine north of Ghanam Island on Friday morning and a second
  tanker turned back. No vessel is named and no independent
  confirmation exists, so the page draws no figures for it at all —
  the claim itself is the news, and the hero is chipped REPORTED.
- **Ukraine (hero, CONFIRMED).** Russia fired 155 drones overnight,
  83 of them jet-powered; Ukraine says 110 were downed, with hits at
  27 locations. Estonia scrambled NATO jets.
- **Gaza (hero, CONFIRMED).** Hamas chief Khalil al-Hayya's son
  Izzeldeen survived a dawn airstrike (Hamas says); two separate
  strikes killed 5 Palestinians on Friday — 3 in Rafah, 2 MSF guards
  in Gaza City.
- **Cards:** New Zealand's final count leaves the coalition on 65 of
  130 seats, 1 short of 66, with the newcomer Opportunity Party (7)
  holding the balance · China's STAR 50 jumps +15% as Beijing backs
  the state "national team" · the Dow gains +592 in a Black Friday
  short session, the S&P 500 +5.6% on the week · hackers breach the
  US Air Force's Cloud One platform (the Air Force won't confirm) ·
  Karachi's collapse toll reaches 8 dead, 10 missing, one man pulled
  alive after 54 hours · FAO/WFP count 16 hunger hotspots, up from
  13 in June · Zelensky rejects Trump's "friend" remark about Putin ·
  Kenya's cult leader Paul Mackenzie is convicted over 123 deaths.
- **The day in numbers:** 155 drones (110 downed; 27 sites) · STAR 50
  +15% · NZ 65 of 130 · 16 hunger hotspots.
- **Timeline (UTC):** 04:25 Beijing's market readout · 05:04 NZ final
  count · 06:00 Ukraine's drone tally · 11:26 the IRGC claim is
  carried · 13:33 Karachi's toll rises · 18:00 Wall Street's early
  close · 23:26 Kenya's verdict reported.

## Trust devices (kept from the editions the jury praised)

- A named date, and a **DATE CHECK** panel that names the excluded
  stories with their real dates, plus a NOT YET line.
- A **CONFIRMED / REPORTED** chip on every pictured story and a HOW
  SURE legend: CONFIRMED = 2+ outlets agree; REPORTED = one outlet or
  a claim. The Hormuz hero is REPORTED and figure-free; single-outlet
  stories live only in the ALSO index, each with its **R** marker.
- Disputed claims stay attributed inside the headline or deck.
- Every figure on the page comes from one registry, `figures.json`
  (display, role, keywords, superseded values); the program checks
  its own strings against the registry before drawing, and superseded
  numbers (113 and 87, the count Ukraine revised) can never render.
- The map's region tally is **counted from the story table by the
  program**, never typed; the strap count likewise.
- Sources are named on the page.

## Layout

ATLAS structure: heroes stacked at the left of a dotted world map
with numbered pins (1–11 = the pictured stories), a four-cell numbers
strip with one idea per labelled cell, square pictogram medallions on
the cards, and a protected two-column ALSO zone beside the DATE CHECK
box. Type floors are locked before story count: hero headlines 40px+,
card headlines 30px+, decks 16px, ALSO mains 18px+.

## Run it

```
python3 main.py
```

renders `entry.png` deterministically (byte-identical on re-runs) and
prints the audit report: figure self-check, text/ink clearance,
line-width, graphic-bounds, medallion and pin checks — all zero
findings. Python 3 + Pillow; the two typefaces (Archivo,
Playfair Display) are bundled under `fonts/`.
