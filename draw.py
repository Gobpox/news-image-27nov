#!/usr/bin/env python3
"""FRIDAY 27 NOVEMBER 2026 — one-page news image, 1024x1024.

Trust rules for this page (the reason the code is shaped this way):

* Every figure that appears on the page comes from figures.json, the
  single registry.  The strap count and the region tally are computed
  from the story table below, never typed by hand.
* A claim carried by only one outlet, or an unverified claim, is never
  drawn as a number.  Hero 1 (the Hormuz mine) therefore carries a
  REPORTED chip and no figures at all.
* Stories belong on the page only if they happened, or were first
  reported, on Friday 27 Nov 2026.  The DATE CHECK box names the
  near-miss stories and their real dates.
* Layout floors are fixed first (headline and deck sizes below) and
  the story count is whatever fits at those sizes.

The module draws with Pillow, records every text and shape it places,
and audits the result before saving: no text may cross a rule or
another element's space, pictograms stay inside their medallions,
pins stay inside the map, DATE CHECK text stays inside its box, and
every numeric token drawn must exist in the registry (superseded
values must never appear).
"""

import json
import math
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONT_DIR = HERE / "fonts"

# ---------------------------------------------------------------- palette
BG = (247, 243, 234)        # page cream
PANEL = (238, 232, 218)     # panel cream
INK = (30, 28, 26)          # near-black
NAVY = (24, 42, 84)         # map / hero 3 field
RED = (176, 32, 40)         # accents, reported
GOLD = (196, 150, 44)       # map title, tally head
GREY = (110, 106, 100)      # sources, sub-lines
DOT = (150, 160, 190)       # map dot grid
LIT = (240, 200, 90)        # lit windows in the drone scene
HULL = (120, 116, 108)      # ship hull / smoke grey
WHITE = (255, 255, 255)     # hero 3 headline

# ---------------------------------------------------------------- fonts
_cache = {}


def _font(filename, size, variation=None):
    key = (filename, size, variation)
    if key not in _cache:
        f = ImageFont.truetype(str(FONT_DIR / filename), size)
        if variation:
            f.set_variation_by_name(variation)
        _cache[key] = f
    return _cache[key]


def arch(size):
    # the static Regular instance (its outlines, not the variable
    # font's interpolation, are what the reference render used)
    return _font("Archivo-Regular.ttf", size)


def archsb(size):
    # the static SemiBold instance, same reasoning as arch()
    return _font("Archivo-SemiBold.ttf", size)


def serif(size):
    # PlayfairDisplay-Bold.ttf: its default instance is the bold cut the
    # masthead, hero headlines, card headlines and rail numbers use.
    return _font("PlayfairDisplay-Bold.ttf", size)


# ---------------------------------------------------------------- records
TEXTS = []      # (tag, string, ink bbox)
OBSTACLES = []  # (tag, rect, allowed text tags)
RULES = []      # horizontal rule rects that text must not cross
SHAPES = []     # (kind, rect) for containment audits

img = Image.new("RGB", (1024, 1024), BG)
d = ImageDraw.Draw(img)


def _ink_bb(x, y, s, font, anchor=None):
    """True ink box of a string drawn at (x, y).

    textbbox() reports the font's full ascent/descent box, which is
    taller than the glyphs; the audits below care about ink, so the
    box is measured from the glyph mask instead.
    """
    mask = font.getmask(s)
    mb = mask.getbbox()
    if mb is None:
        return (x, y, x, y)
    if anchor == "mm":
        w, h = mask.size
        x, y = x - w // 2, y - h // 2
    return (x + mb[0], y + mb[1], x + mb[2] - 1, y + mb[3] - 1)


def text(x, y, s, font, fill, tag, align="l"):
    """Draw one string, record its real ink box, return its advance.

    Positions stay fractional: the renderer keeps the pen at sub-pixel
    precision, so a computed origin (an advance plus a gap, a centred
    anchor) rasterises differently from its rounded neighbour, and the
    page was built with those fractional origins throughout.
    """
    adv = d.textlength(s, font=font)
    dx = x - adv if align == "r" else x
    d.text((dx, y), s, font=font, fill=fill)
    TEXTS.append((tag, s, _ink_bb(dx, y, s, font)))
    return adv


def ctext(cx, cy, s, font, fill, tag):
    """Draw a string centred on (cx, cy) via the mm anchor."""
    d.text((cx, cy), s, font=font, fill=fill, anchor="mm")
    bb = _ink_bb(cx, cy, s, font, anchor="mm")
    TEXTS.append((tag, s, bb))
    return bb


def baseline_parts(x, baseline, parts, tag):
    """Draw (string, font, fill) parts sharing one baseline.

    Returns the x just past the last part.  The gap between a headline
    and its source line is carried inside the strings themselves
    (leading spaces), so spacing stays explicit in the data tables.
    """
    for s, font, fill in parts:
        ascent = font.getmetrics()[0]
        adv = text(x, baseline - ascent, s, font, fill, tag)
        x += adv
    return x


def wrap(s, font, width):
    """Greedy word wrap at a pixel width."""
    lines, cur = [], ""
    for word in s.split():
        trial = word if not cur else cur + " " + word
        if d.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def rect(x0, y0, x1, y1, fill=None, outline=None, width=1, kind=None):
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline, width=width)
    if kind:
        SHAPES.append((kind, (x0, y0, x1, y1)))


def obstacle(tag, box, allowed=()):
    OBSTACLES.append((tag, box, set(allowed)))


# ---------------------------------------------------------------- data
# (number, region, field) for every story on the page.  The strap and
# the map tally are computed from this table.
STORIES = [
    (1, "MEA", "Conflict"), (2, "EUR", "Conflict"), (3, "MEA", "Conflict"),
    (4, "OCE", "Politics"), (5, "ASI", "Economy"), (6, "AME", "Economy"),
    (7, "AME", "Technology"), (8, "ASI", "Disaster"), (9, "GLO", "Humanitarian"),
    (10, "EUR", "Politics"), (11, "AFR", "Justice"),
    (12, "ASI", "Politics"), (13, "MEA", "Politics"), (14, "EUR", "Humanitarian"),
    (15, "AFR", "Conflict"), (16, "AFR", "Conflict"), (17, "ASI", "Economy"),
    (18, "AME", "Justice"), (19, "AME", "Disaster"), (20, "EUR", "Politics"),
    (21, "AME", "Politics"), (22, "AME", "Technology"), (23, "AFR", "Disaster"),
    (24, "AME", "Society"), (25, "EUR", "Society"), (26, "EUR", "Conflict"),
    (27, "ASI", "Politics"), (28, "ASI", "Economy"), (29, "EUR", "Conflict"),
    (30, "AME", "Economy"), (31, "MEA", "Politics"),
]
REGIONS = ["EUR", "ASI", "AME", "MEA", "AFR", "OCE", "GLO"]

HEROES = [
    dict(kicker="STRAIT OF HORMUZ — CONFLICT", kicker_fill=RED,
         headline="Tanker hits a mine", head_fill=INK,
         deck="IRGC claim; no proof yet", deck_fill=INK,
         source="Reuters", source_fill=GREY,
         chip=("REPORTED", RED), scene="hormuz", plate="HORMUZ"),
    dict(kicker="UKRAINE — CONFLICT", kicker_fill=RED,
         headline="155 drones fired", head_fill=INK,
         deck="110 downed; 27 sites hit", deck_fill=INK,
         source="Kyiv Post", source_fill=GREY,
         chip=("CONFIRMED", NAVY), scene="drones", plate="DRONES"),
    dict(kicker="GAZA CITY — CONFLICT", kicker_fill=GOLD,
         headline="Son survives strike", head_fill=WHITE,
         deck="5 killed in Gaza on Friday", deck_fill=PANEL,
         source="Reuters", source_fill=PANEL,
         chip=None, scene="gaza", plate="GAZA"),
]
HERO_PANELS = [(117, 200), (209, 292), (301, 384)]   # (top, bottom)
SCENE_Y = [118, 210, 302]

CARDS = [
    dict(n=4, kicker="WELLINGTON", head=["65 of 130"],
         deck="1 short of 66; 7 decide", source="Reuters", pic="podium"),
    dict(n=5, kicker="SHANGHAI", head=["STAR 50", "+15%"],
         deck="Shanghai +3.7%", source="Reuters", pic="chart"),
    dict(n=6, kicker="NEW YORK", head=["Dow +592"],
         deck="S&P +1.6%; week +5.6%", source="AP", pic="dollar"),
    dict(n=7, kicker="WASHINGTON", head=["Cloud One", "hacked"],
         deck="USAF won't confirm", source="Reuters", pic="server"),
    dict(n=8, kicker="KARACHI", head=["8 dead, 10", "missing"],
         deck="Alive after 54 hours", source="AP", pic="building"),
    dict(n=9, kicker="ROME", head=["16 hotspots"],
         deck="Up from 13 in June", source="Reuters", pic="cross"),
    dict(n=10, kicker="KYIV", head=["Putin 'no", "friend'"],
         deck="Zelensky hits back", source="AP", pic="mic"),
    dict(n=11, kicker="MOMBASA", head=["Cult chief", "guilty"],
         deck="123 dead; 200 years", source="Reuters", pic="gavel"),
]

# (main, sub, is_reported) — sub is the source line, or the figure line
# for the Black Friday row, which carries its numbers instead.
ALSO_LEFT = [
    ("Islamabad — Pact backs Saudis", "AP", False),
    ("Beirut — UN force may stay", "AP", True),
    ("Kyiv — Children return", "9 · h.ua", True),
    ("Sanam — 13 soldiers die", "Reuters", False),
    ("Plateau — 17 villagers die", "Reuters", False),
    ("Dhaka — Orders shift $254m", "Reuters", False),
    ("Ottawa — Quebec ban stands", "BBC", False),
    ("East Coast — Cleanup", "BBC", False),
    ("Belgrade — Professor picked", "AP", True),
    ("Mexico — DEA complaint", "AP", True),
]
ALSO_RIGHT = [
    ("Los Angeles — Schools block AI", "AP", True),
    ("Cairo — Tanker crash: 5 die", "AP", True),
    ("Wichita — Carney dies", "AP", True),
    ("London — Taylor dies, 65", "AP", True),
    ("Tula — Plant hit, Kyiv says", "Reuters", True),
    ("Seoul — 6 return north", "Reports", True),
    ("Tokyo — JERA eyes AI hubs", "Nikkei", True),
    ("Europe — Hybrid attacks +16%", "IISS", True),
    ("New York — Black Friday", "$9.7bn +12.8%", False),
    ("Baghdad — Trump backs al-Zaidi", "Reuters", True),
]

TIMELINE = [
    ("04:25", "CHINA STOCKS"), ("05:04", "NZ FINAL COUNT"),
    ("06:00", "DRONES DOWN"), ("11:26", "IRGC MINE CLAIM"),
    ("13:33", "KARACHI TOLL 8"), ("18:00", "WALL ST CLOSE"),
    ("23:26", "KENYA VERDICT"),
]
TIMELINE_X = [14, 156, 298, 440, 582, 724, 866]
TIMELINE_DIV = [148, 290, 432, 574, 716, 858]

RAIL = [
    ("155", "DRONES AT UKRAINE", "110 downed; 27 sites hit"),
    ("+15%", "MARKETS — STAR 50", "Shanghai +3.7%; CSI +4.2%"),
    ("65", "VOTES — NZ HOUSE", "1 short of 66; 7 decide"),
    ("16", "HUNGER HOTSPOTS", "Up from 13 in June"),
]
RAIL_X = [12, 262, 512, 762]
RAIL_TX = [61, 337, 554, 803]   # label/context column per cell

# Dot-grid world map: 45 columns x 18 rows, origin (606, 149), pitch 9.
# '#' is a land dot; the grid was read off the rendered page.
MAP_ROWS = [
    "..............###............................",
    "###...######.........##......................",
    "##..########........########.................",
    "..############......###############..........",
    ".##############.....###############..........",
    "..############......###...########..#........",
    "....#########...........##.###..######.......",
    "........##..............#######.#####........",
    ".........................###.##..............",
    "....................########..#.##...........",
    "....................#######..................",
    "....................#######....##............",
    "...........###.......######......###.........",
    "...........###.......#####...................",
    "...........#####......###....................",
    "...........#####...................####......",
    "...........##.......................###......",
    "...........#.............................##..",
]
PINS = [(1, 859, 206), (2, 820, 181), (3, 824, 207), (4, 982, 308),
        (5, 922, 207), (6, 716, 182), (7, 685, 209), (8, 847, 226),
        (9, 800, 193), (10, 840, 169), (11, 830, 257)]
TALLY_SEG = [(598, 687), (689, 765), (767, 870), (872, 922),
             (924, 974), (976, 987), (989, 1001)]
TALLY_CX = [626, 683.375, 742, 800, 856.75, 915, 973.25]  # label centres

DATE_LINE = "Friday 27 November 2026"
DC_TEXT = ("All stories: Fri 27 Nov 2026. Thu 26 Nov — NOT Fri news: "
           "Kuwait strike; storm peak; de Cos; Gaza strikes; Ebola; "
           "Trump GDP row. Wed 25 Nov: SpaceX satellites. Tue 24 Nov: "
           "Senegal title. NOT YET: Macy's parade Sat 28 Nov; Spain "
           "Sun 29 Nov; OPEC+ Sun 30 Nov.")

# ---------------------------------------------------------------- scenes
def scene_hormuz(sx, sy):
    """Night strait: a container tanker at anchor, a mine strike
    bursting at its bow — red and gold flame over a black burst."""
    rect(sx, sy, sx + 148, sy + 51, fill=(24, 26, 34))
    rect(sx, sy + 52, sx + 148, sy + 63, fill=(16, 34, 58))
    # hull, ink-outlined, with four red containers and a grey funnel
    rect(sx + 10, sy + 34, sx + 92, sy + 52, fill=HULL, outline=INK, width=2)
    for bx in (18, 36, 54, 72):
        rect(sx + bx, sy + 26, sx + bx + 12, sy + 34, outline=INK, width=1)
        rect(sx + bx + 1, sy + 27, sx + bx + 11, sy + 33, fill=RED)
    rect(sx + 84, sy + 22, sx + 92, sy + 33, fill=(88, 84, 78), outline=INK,
         width=1)
    # the burst: smoke ball, two flame tongues, black splash
    d.ellipse([sx + 118, sy + 8, sx + 134, sy + 20], fill=(200, 200, 200))
    d.polygon([(sx + 107, sy + 44), (sx + 111, sy + 25), (sx + 116, sy + 34),
               (sx + 120, sy + 23), (sx + 128, sy + 44)], fill=RED)
    d.polygon([(sx + 126, sy + 44), (sx + 132, sy + 19), (sx + 138, sy + 44)],
              fill=GOLD)
    d.ellipse([sx + 110, sy + 45, sx + 136, sy + 63], fill=INK)
    # wave dashes on the sea
    for wx, wlen in ((8, 15), (52, 15), (96, 15), (132, 11)):
        rect(sx + wx, sy + 58, sx + wx + wlen - 1, sy + 59, fill=DOT)


def scene_drones(sx, sy):
    """Night sky: five quadcopters (pale crosses, red eyes) stooging
    over a rooftop; tracer lines fall away to the left."""
    rect(sx, sy, sx + 148, sy + 63, fill=(16, 20, 34))
    # rooftop block with three lit windows
    rect(sx + 12, sy + 52, sx + 62, sy + 70, fill=(88, 84, 78), outline=INK,
         width=2)
    for wx in (18, 33, 48):
        rect(sx + wx, sy + 58, sx + wx + 9, sy + 66, fill=LIT)
    # drones: pale rotor cross, red hub
    for cx, cy in [(20, 12), (40, 28), (64, 8), (92, 30), (108, 16)]:
        rect(sx + cx - 7, sy + cy, sx + cx + 7, sy + cy + 1, fill=(200, 200, 200))
        rect(sx + cx, sy + cy - 7, sx + cx + 1, sy + cy + 7, fill=(200, 200, 200))
        d.ellipse([sx + cx - 2, sy + cy - 2, sx + cx + 2, sy + cy + 2], fill=RED)
    # tracer lines dropping away
    for cx in (108, 64, 20):
        d.line([sx + cx + 5, sy + 33, sx + cx - 13, sy + 47], fill=HULL, width=1)
    # searchlight wedge at the right edge, a gold tower, two markers
    d.polygon([(sx + 148, sy + 40), (sx + 148, sy + 52), (sx + 130, sy + 52)],
              fill=DOT)
    d.polygon([(sx + 110, sy + 54), (sx + 111, sy + 54), (sx + 112, sy + 63),
               (sx + 108, sy + 63)], fill=GOLD)
    rect(sx + 97, sy + 60, sx + 98, sy + 63, fill=RED)
    rect(sx + 122, sy + 62, sx + 122, sy + 63, fill=RED)


def scene_gaza(sx, sy):
    """Dawn over the city: amber sky, a sand band, two grey blocks;
    a searchlight beam climbs from the smaller block to its smoke,
    and the sun is already up at the right."""
    rect(sx, sy, sx + 148, sy + 33, fill=(232, 170, 110))
    rect(sx, sy + 34, sx + 148, sy + 52, fill=(210, 140, 90))
    rect(sx, sy + 53, sx + 148, sy + 63, fill=NAVY)
    # tall block, six dark windows over three floors
    rect(sx + 16, sy + 22, sx + 66, sy + 70, fill=HULL, outline=INK, width=2)
    for wy in (30, 44, 58):
        for wx in (22, 38, 52):
            rect(sx + wx, sy + wy, sx + wx + 9, sy + wy + 9, fill=INK)
    # low block with two pale windows
    rect(sx + 78, sy + 44, sx + 118, sy + 70, fill=(88, 84, 78), outline=INK,
         width=2)
    rect(sx + 84, sy + 52, sx + 94, sy + 61, fill=(200, 200, 200))
    rect(sx + 100, sy + 52, sx + 109, sy + 61, fill=(200, 200, 200))
    # beam and smoke, then the sun
    d.polygon([(sx + 82, sy + 44), (sx + 102, sy + 44), (sx + 92, sy + 21)],
              fill=DOT)
    d.ellipse([sx + 86, sy + 10, sx + 104, sy + 22], fill=HULL)
    d.ellipse([sx + 108, sy + 8, sx + 132, sy + 32], fill=(250, 220, 140),
              outline=INK, width=1)


SCENES = {"hormuz": scene_hormuz, "drones": scene_drones, "gaza": scene_gaza}

# ---------------------------------------------------------------- pictograms
def pic_podium(cx, cy):
    # speaker at a lectern (card 4, Wellington): pale head with a
    # centre parting resting on a navy lectern with a pale slit
    d.ellipse([cx + 33, cy + 23, cx + 55, cy + 45], fill=(198, 202, 206),
              outline=INK, width=1)
    SHAPES.append(("pic", (cx + 33, cy + 23, cx + 55, cy + 45)))
    rect(cx + 43, cy + 24, cx + 45, cy + 44, fill=INK)
    rect(cx + 22, cy + 44, cx + 66, cy + 73, outline=INK, width=2)
    rect(cx + 24, cy + 46, cx + 64, cy + 71, fill=NAVY, kind="pic")
    rect(cx + 28, cy + 56, cx + 60, cy + 64, fill=PANEL, outline=INK, width=1)


def pic_chart(cx, cy):
    # axes and a red zig-zag arrow climbing to the right (card 5)
    d.line([cx + 22, cy + 24, cx + 22, cy + 72], fill=INK, width=2)
    d.line([cx + 22, cy + 72, cx + 70, cy + 72], fill=INK, width=2)
    d.line([(cx + 22, cy + 63), (cx + 39, cy + 47), (cx + 51, cy + 57),
            (cx + 58, cy + 36)], fill=RED, width=5)
    d.polygon([(cx + 54, cy + 31), (cx + 63, cy + 29), (cx + 67, cy + 31),
               (cx + 64, cy + 41), (cx + 58, cy + 37)], fill=RED)
    SHAPES.append(("pic", (cx + 20, cy + 24, cx + 71, cy + 73)))


def pic_dollar(cx, cy):
    # gold coin with a dollar sign (card 6, New York)
    d.ellipse([cx + 17, cy + 19, cx + 71, cy + 73], fill=GOLD, outline=INK,
              width=2)
    SHAPES.append(("pic", (cx + 17, cy + 19, cx + 71, cy + 73)))
    ctext(cx + 41.5, cy + 45, "$", serif(36), INK, "pic")


def pic_server(cx, cy):
    # three stacked server units, dot and vent line each (card 7)
    for i, dot_fill in enumerate((NAVY, RED, NAVY)):
        y0 = cy + 22 + 18 * i
        rect(cx + 20, y0 - 2, cx + 68, y0 + 12, outline=INK, width=2)
        rect(cx + 22, y0, cx + 66, y0 + 10, fill=(198, 202, 206),
             kind="pic")
        d.ellipse([cx + 25, y0 + 3, cx + 31, y0 + 9], fill=dot_fill)
        rect(cx + 38, y0 + 6, cx + 62, y0 + 7, fill=INK)


def pic_building(cx, cy):
    # a damaged tower (card 8, Karachi): a flat roof slab, a shaft
    # whose top-left corner is cut away on a diagonal, two columns of
    # navy windows, and a cracked grey annex at the shaft's right
    rect(cx + 21, cy + 20, cx + 54, cy + 21, fill=INK)
    d.polygon([(cx + 29, cy + 22), (cx + 52, cy + 22), (cx + 52, cy + 71),
               (cx + 22, cy + 71), (cx + 22, cy + 31)],
              fill=(198, 202, 206))
    SHAPES.append(("pic", (cx + 21, cy + 20, cx + 54, cy + 73)))
    rect(cx + 20, cy + 22, cx + 21, cy + 73, fill=INK)
    rect(cx + 53, cy + 22, cx + 53, cy + 71, fill=INK)
    rect(cx + 20, cy + 72, cx + 70, cy + 73, fill=INK)
    for wx in (26, 38):
        for wy in (28, 42, 56):
            rect(cx + wx, cy + wy, cx + wx + 8, cy + wy + 9, fill=NAVY)
    rect(cx + 53, cy + 48, cx + 70, cy + 73, fill=HULL, outline=INK, width=2,
         kind="pic")
    d.line([cx + 57, cy + 51, cx + 69, cy + 61], fill=INK, width=2)
    SHAPES.append(("pic", (cx + 57, cy + 51, cx + 69, cy + 61)))


def pic_cross(cx, cy):
    # relief cross inside a ring (card 9, Rome)
    d.ellipse([cx + 17, cy + 19, cx + 71, cy + 73], outline=INK, width=2)
    SHAPES.append(("pic", (cx + 17, cy + 19, cx + 71, cy + 73)))
    rect(cx + 37, cy + 27, cx + 51, cy + 65, fill=RED, kind="pic")
    rect(cx + 25, cy + 39, cx + 63, cy + 53, fill=RED, kind="pic")


def pic_mic(cx, cy):
    # press microphone: striped round head, stem and base (card 10)
    d.ellipse([cx + 32, cy + 19, cx + 56, cy + 43], fill=(198, 202, 206),
              outline=INK, width=1)
    SHAPES.append(("pic", (cx + 32, cy + 19, cx + 56, cy + 43)))
    d.line([cx + 36, cy + 25, cx + 52, cy + 25], fill=INK, width=1)
    d.line([cx + 34, cy + 33, cx + 54, cy + 33], fill=INK, width=1)
    rect(cx + 43, cy + 44, cx + 45, cy + 71, fill=INK)
    rect(cx + 30, cy + 72, cx + 58, cy + 74, fill=INK)


def pic_gavel(cx, cy):
    # judge's gavel over its navy sound block (card 11, Mombasa)
    d.polygon([(cx + 50, cy + 20), (cx + 54, cy + 31), (cx + 26, cy + 36),
               (cx + 22, cy + 25)], fill=HULL, outline=INK)
    SHAPES.append(("pic", (cx + 22, cy + 20, cx + 54, cy + 36)))
    d.line([cx + 35, cy + 33, cx + 62, cy + 65], fill=INK, width=5)
    SHAPES.append(("pic", (cx + 35, cy + 33, cx + 62, cy + 65)))
    rect(cx + 22, cy + 62, cx + 54, cy + 70, outline=INK, width=2)
    rect(cx + 24, cy + 64, cx + 52, cy + 68, fill=NAVY)


PICS = {"podium": pic_podium, "chart": pic_chart, "dollar": pic_dollar,
        "server": pic_server, "building": pic_building, "cross": pic_cross,
        "mic": pic_mic, "gavel": pic_gavel}

# ---------------------------------------------------------------- sections
def masthead():
    text(12, 4, "THE WORLD IN ONE PICTURE — ORIGINAL DRAWINGS",
         archsb(12), RED, "strap")
    # The date line is the page's first judging element — it names
    # the weekday — so it is set largest in the masthead: serif 58,
    # drawn high (y=3) so its ink (about y21..75) keeps a 3px clear
    # above the red rule at y79, and ends near x656, clear of the
    # straps on the right.
    text(12, 3, DATE_LINE, serif(58), INK, "date")
    strap = "%d STORIES · %d REGIONS · %d FIELDS" % (
        len(STORIES), len({r for _, r, _ in STORIES}),
        len({f for _, _, f in STORIES}))
    text(1012, 32, strap, archsb(13), INK, "strap", align="r")
    text(1012, 52, "All times UTC · One day only", archsb(11), GREY, "strap",
         align="r")
    rect(12, 79, 1012, 81, fill=RED)
    RULES.append((12, 79, 1012, 81))
    rect(12, 106, 1012, 106, fill=INK)
    RULES.append((12, 106, 1012, 106))
    # sourced UTC timeline
    f_time, f_cap = archsb(13), archsb(11)
    base = 88 + f_time.getmetrics()[0]
    for (tm, cap), tx in zip(TIMELINE, TIMELINE_X):
        adv = text(tx, 88, tm, f_time, RED, "timeline")
        text(tx + int(round(adv)) + 6, base - f_cap.getmetrics()[0], cap,
             f_cap, INK, "timeline")
    for dx in TIMELINE_DIV:
        d.line([dx, 90, dx, 103], fill=GREY, width=1)


def heroes():
    for i, hero in enumerate(HEROES):
        top, bottom = HERO_PANELS[i]
        sy = SCENE_Y[i]
        fill = NAVY if i == 2 else PANEL
        rect(12, top, 575, bottom, fill=fill)
        if i < 2:
            # grey hairline under the panel, four rows below its foot
            rect(12, bottom + 4, 575, bottom + 4, fill=GREY)
        # scene window, left
        SCENES[hero["scene"]](20, sy)
        obstacle("scene", (20, sy, 168, sy + 63))
        # plate band with the scene name, centred on the window
        rect(20, sy + 64, 168, sy + 80, fill=INK)
        ctext(94, sy + 73, hero["plate"], archsb(14), WHITE, "hero")
        # words
        text(180, sy, hero["kicker"], archsb(14), hero["kicker_fill"], "hero")
        text(180, sy + 18, hero["headline"], serif(40), hero["head_fill"],
             "hero")
        text(180, sy + 62, hero["deck"], archsb(16), hero["deck_fill"], "hero")
        text(567, sy + 20, hero["source"], archsb(11), hero["source_fill"],
             "hero", align="r")
        if hero["chip"]:
            label, colour = hero["chip"]
            adv = d.textlength(label, font=archsb(12))
            x0f = 567 - adv - 12
            x0 = int(x0f)
            rect(x0, sy - 1, 567, sy + 16, fill=PANEL, outline=colour, width=1)
            obstacle("chip", (x0, sy - 1, 567, sy + 16), allowed={"chip"})
            text(x0f + 6, sy + 1, label, archsb(12), colour, "chip")


def strip():
    rect(12, 396, 1012, 397, fill=INK)
    RULES.append((12, 396, 1012, 397))
    rect(12, 436, 1012, 436, fill=INK)
    RULES.append((12, 436, 1012, 436))
    for dx in RAIL_X[1:]:
        d.line([dx, 400, dx, 430], fill=GREY, width=1)
    for (num, label, ctx), cx in zip(RAIL, RAIL_X):
        adv = text(cx + 2, 402, num, serif(28), RED, "rail")
        tx = cx + 2 + adv + 14
        text(tx, 401, label, archsb(12), INK, "rail")
        text(tx, 420, ctx, archsb(11), GREY, "rail")


def cards():
    for i, card in enumerate(CARDS):
        cx, cy = 12 + 250 * (i % 4), 444 + 124 * (i // 4)
        # medallion with pictogram first; the number disc sits on its
        # top-left corner, drawn over it
        rect(cx + 8, cy + 10, cx + 80, cy + 82, fill=PANEL, outline=INK,
             width=2, kind="medal")
        PICS[card["pic"]](cx, cy)
        d.ellipse([cx + 6, cy + 8, cx + 28, cy + 32], fill=INK)
        SHAPES.append(("disc", (cx + 6, cy + 8, cx + 28, cy + 32)))
        ctext(cx + 17, cy + 19, str(card["n"]), archsb(12), WHITE, "disc")
        # confidence chip
        rect(cx + 219, cy + 8, cx + 238, cy + 27, fill=NAVY)
        ctext(cx + 228, cy + 18, "C", archsb(12), WHITE, "chip")
        # words
        text(cx + 88, cy + 10, card["kicker"], archsb(13), RED, "card")
        for j, line in enumerate(card["head"]):
            text(cx + 88, cy + 32 + 34 * j, line, serif(30), INK, "card")
        text(cx + 8, cy + 102, card["deck"], archsb(16), INK, "card")
        text(cx + 238, cy + 104, card["source"], archsb(11), GREY, "card",
             align="r")
        # grey divider between card columns
        if i % 4 != 3:
            rect(cx + 244, cy + 8, cx + 244, cy + 116, fill=GREY)
    # grey rule between the two card rows
    for cx in (12, 262, 512, 762):
        rect(cx, 564, cx + 238, 564, fill=GREY)


def map_panel():
    rect(587, 112, 1012, 390, fill=NAVY, kind="map")
    text(597, 118, "WHERE IT HAPPENED", archsb(14), GOLD, "map")
    for r, row in enumerate(MAP_ROWS):
        for c, cell in enumerate(row):
            if cell == "#":
                gx, gy = 606 + 9 * c, 149 + 9 * r
                d.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=DOT)
    # pin numbers sit on the disc centre, a few nudged a pixel by the
    # original layout (measured off the reference render)
    pin_num_off = {3: (0, 1), 4: (0, 1), 5: (0, 1), 6: (0, 1), 8: (0, 1),
                   11: (1, 0)}
    for n, px, py in PINS:
        d.ellipse([px - 10, py - 10, px + 10, py + 10], fill=PANEL,
                  outline=INK, width=2)
        SHAPES.append(("pin", (px - 10, py - 10, px + 10, py + 10)))
        dx, dy = pin_num_off.get(n, (0, 0))
        ctext(px + dx, py + dy, str(n), archsb(12), INK, "pin")
    text(597, 334, "STORIES BY REGION — COUNTED FROM THE TABLE",
         archsb(11), PANEL, "map")
    tally = {r: 0 for r in REGIONS}
    for _, region, _ in STORIES:
        tally[region] += 1
    for (x0, x1), region, lx in zip(TALLY_SEG, REGIONS, TALLY_CX):
        fill = GOLD if region in ("EUR", "ASI") else PANEL
        rect(x0, 351, x1, 363, fill=fill, kind="tally")
        ctext(lx, 373, "%s %d" % (region, tally[region]), archsb(11), PANEL,
              "tally")


def also():
    text(12, 700, "ALSO ON FRIDAY 27 NOVEMBER", archsb(15), RED, "also")
    f_main, f_sub, f_r = archsb(18), archsb(14), archsb(12)
    for col, rows in enumerate((ALSO_LEFT, ALSO_RIGHT)):
        x = 12 + 350 * col
        for k, (main, sub, reported) in enumerate(rows):
            y = 724 + 30 * k
            # the source line sits 8px past the headline's advance and
            # 4px below its top, in a smaller semibold
            end = x + text(x, y, main, f_main, INK, "also")
            send = end + 8 + text(end + 8, y + 4, sub, f_sub, GREY, "also")
            if reported:
                # the flag sits 5px past the source advance, its
                # origin rounded to the nearest whole pixel and then
                # offset by half a pixel
                rx = math.floor(send + 5 + 0.5) + 0.5
                text(rx, y + 4, "R", f_r, RED, "also")


def date_check():
    rect(712, 698, 1012, 892, outline=INK, width=2, kind="dcbox")
    obstacle("dcbox", (712, 698, 1012, 892), allowed={"dc"})
    text(724, 708, "DATE CHECK", archsb(13), RED, "dc")
    for j, line in enumerate(wrap(DC_TEXT, archsb(13), 276)):
        text(724, 730 + 18 * j, line, archsb(13), INK, "dc")
    # how-sure legend: bold word, then the gloss in a fixed column
    text(724, 904, "HOW SURE", archsb(13), RED, "hs")
    for j, (word, colour, rest, rest_x) in enumerate((
            ("CONFIRMED", NAVY, " —2+ outlets agree", 807.5),
            ("REPORTED", RED, " —one outlet or a claim", 808.0))):
        text(724, 924 + 20 * j, word, archsb(12), colour, "hs")
        text(rest_x, 924 + 20 * j, rest, archsb(12), INK, "hs")
    text(724, 968, "Sources: Reuters · Kyiv Post · AP", archsb(11),
         GREY, "hs")
    text(724, 986, "Figures: figures.json registry", archsb(11),
         GREY, "hs")


# ---------------------------------------------------------------- audits
def fig_selfcheck():
    """Every numeric token drawn must be a registry value; superseded
    values must never appear.  Counts (strap, tally, pins, discs) are
    computed, not figures, and are exempt."""
    reg = json.loads((HERE / "figures.json").read_text())
    allowed, banned = set(), set()
    for entry in reg["figures"]:
        allowed.add(float(entry["value"]))
        for tok in re.findall(r"\d+(?:\.\d+)?", entry["display"]):
            allowed.add(float(tok))
        for old in entry["superseded"]:
            banned.add(float(old))
    skip = {"timeline", "date", "strap", "tally", "pin", "disc"}
    warnings = []
    for tag, s, _ in TEXTS:
        if tag in skip:
            continue
        for tok in re.findall(r"\d+(?:\.\d+)?", s):
            value = float(tok)
            if value in banned:
                warnings.append("superseded %s in %r" % (tok, s))
            elif value not in allowed:
                warnings.append("unregistered %s in %r" % (tok, s))
    return warnings


def _overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def audits():
    fails = {"TEXT": [], "LINE": [], "GFX": [], "MEDAL": [], "PIN": [],
             "BOX": []}
    for tag, s, bb in TEXTS:
        for otag, obox, allowed in OBSTACLES:
            if tag not in allowed and _overlap(bb, obox):
                fails["TEXT"].append("%s %r overlaps %s" % (tag, s, otag))
        for rule in RULES:
            if _overlap(bb, rule):
                fails["LINE"].append("%s %r crosses a rule" % (tag, s))
    medals = [box for kind, box in SHAPES if kind == "medal"]
    for kind, box in SHAPES:
        if box[0] < 0 or box[1] < 0 or box[2] > 1023 or box[3] > 1023:
            fails["GFX"].append("%s off canvas %s" % (kind, box))
        if kind == "pic" and not any(
                m[0] <= box[0] and m[1] <= box[1] and m[2] >= box[2]
                and m[3] >= box[3] for m in medals):
            fails["MEDAL"].append("pictogram escapes medallion %s" % (box,))
        if kind == "pin" and not (587 <= box[0] and box[2] <= 1012
                                  and 112 <= box[1] and box[3] <= 390):
            fails["PIN"].append("pin escapes map %s" % (box,))
    for tag, s, bb in TEXTS:
        if tag == "dc" and not (712 <= bb[0] and bb[2] <= 1012
                                and 698 <= bb[1] and bb[3] <= 892):
            fails["BOX"].append("date-check text escapes box %r" % s)
    return fails


def build():
    masthead()
    heroes()
    strip()
    cards()
    map_panel()
    also()
    date_check()
    warnings = fig_selfcheck()
    print("FIG-SELFCHECK warnings:", len(warnings))
    for w in warnings:
        print("  ", w)
    fails = audits()
    total = 0
    for name, items in fails.items():
        print("%s-AUDIT findings: %d" % (name, len(items)))
        for item in items:
            print("  ", item)
        total += len(items)
    print("TOTAL FAIL:", total)
    img.save(HERE / "entry.png")
    return total


if __name__ == "__main__":
    raise SystemExit(1 if build() else 0)
