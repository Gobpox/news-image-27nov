#!/usr/bin/env python3
"""news-image entry — map-column layout (Friday 27 November 2026).

Zones: masthead + UTC timeline · top zone split: LEFT three stacked
hero panels, RIGHT tall dot-map panel (numbered pins + tally bar) ·
numbers strip, four separate cells · eight cards in a four-by-two
grid with big medallions · bottom zone: ALSO in two big-type columns
+ DATE CHECK box + HOW SURE legend + sources footer.
Type floors: hero headlines largest, card headlines large, decks
mid-size, ALSO main and sub big, kickers and scene labels clear.
Every figure comes from figures.json (check_numbers.py gate)."""
import json
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
FDIR = HERE / "fonts"
REG = {f["key"]: f["display"] for f in
       json.loads((HERE / "figures.json").read_text(encoding="utf-8"))["figures"]}


def fig(key):
    return REG[key]


def F(name, size):
    return ImageFont.truetype(str(FDIR / name), size)


SERIF = "PlayfairDisplay-Bold.ttf"
SANSF = "Archivo.ttf"
SERIF46 = F(SERIF, 46)
SERIF40 = F(SERIF, 40)
SERIF30 = F(SERIF, 30)
SERIF28 = F(SERIF, 28)
SERIF36 = F(SERIF, 36)
SANSB15 = F(SANSF, 15)
SANSB14 = F(SANSF, 14)
SANSB13 = F(SANSF, 13)
SANSB12 = F(SANSF, 12)
SANS13 = F(SANSF, 13)
SANS12 = F(SANSF, 12)
SANS11 = F(SANSF, 11)
SANS16 = F(SANSF, 16)
SANSB18 = F(SANSF, 18)
SANS14 = F(SANSF, 14)

PAPER = (247, 243, 234)
CREAM = (238, 232, 218)
INK = (30, 28, 26)
GREY = (110, 106, 100)
RED = (176, 32, 40)
NAVY = (24, 42, 84)
GOLD = (196, 150, 44)

img = Image.new("RGB", (1024, 1024), PAPER)
d = ImageDraw.Draw(img)

TEXTS, LINES, GFX, FAILS = [], [], [], []


def text(x, y, s, font, fill=INK, tag=""):
    d.text((x, y), s, font=font, fill=fill)
    TEXTS.append((x, y, x + d.textlength(s, font=font),
                  y + font.getbbox("Ag")[3], s, tag))


def text_r(x, y, s, font, fill=INK, tag=""):
    text(x - d.textlength(s, font=font), y, s, font, fill, tag)


def text_c(x, y, s, font, fill=INK, tag=""):
    text(x - d.textlength(s, font=font) / 2, y, s, font, fill, tag)


def line(x0, y0, x1, y1, fill=INK, w=1, tag=""):
    d.line([(x0, y0), (x1, y1)], fill=fill, width=w)
    LINES.append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), tag))


def obstacle(x0, y0, x1, y1, tag=""):
    GFX.append((x0, y0, x1, y1, tag))


def wrap(s, font, width):
    words, lines_, cur = s.split(), [], ""
    for w_ in words:
        t = f"{cur} {w_}".strip()
        if d.textlength(t, font=font) <= width:
            cur = t
        else:
            lines_.append(cur)
            cur = w_
    if cur:
        lines_.append(cur)
    return lines_


def hcheck(x, y, s, font, limit, what):
    w_ = d.textlength(s, font=font)
    if w_ > limit:
        FAILS.append(f"H-FAIL {what}: '{s}' width {w_:.0f} > {limit:.0f}")


def chip(x_right, y, sure, tag):
    lab = "CONFIRMED" if sure == "C" else "REPORTED"
    w_ = d.textlength(lab, font=SANSB12) + 12
    col = NAVY if sure == "C" else RED
    d.rectangle([x_right - w_, y, x_right, y + 17], outline=col, width=1)
    text(x_right - w_ + 6, y + 2, lab, SANSB12, col, tag)
    return w_


# (place, region, field, headline, deck, source, sure)
HEROES = [
    ("Strait of Hormuz", "MEA", "Conflict", "Tanker hits a mine",
     "IRGC claim; no proof yet", "Reuters", "R"),
    ("Ukraine", "EUR", "Conflict", "155 drones fired",
     "110 downed; 27 sites hit", "Kyiv Post", "C"),
    ("Gaza City", "MEA", "Conflict", "Son survives strike",
     "5 killed in Gaza on Friday", "Reuters", "C"),
]
# (place, region, field, headline, deck, source, sure) — stories 4-11
CARDS = [
    ("Wellington", "OCE", "Politics", "65 of 130", "1 short of 66; 7 decide", "Reuters", "C"),
    ("Shanghai", "ASI", "Economy", "STAR 50 +15%", "Shanghai +3.7%", "Reuters", "C"),
    ("New York", "AME", "Economy", "Dow +592", "S&P +1.6%; week +5.6%", "AP", "C"),
    ("Washington", "AME", "Technology", "Cloud One hacked", "USAF won't confirm", "Reuters", "C"),
    ("Karachi", "ASI", "Disaster", "8 dead, 10 missing", "Alive after 54 hours", "AP", "C"),
    ("Rome", "GLO", "Humanitarian", "16 hotspots", "Up from 13 in June", "Reuters", "C"),
    ("Kyiv", "EUR", "Politics", "Putin 'no friend'", "Zelensky hits back", "AP", "C"),
    ("Mombasa", "AFR", "Justice", "Cult chief guilty", "123 dead; 200 years", "Reuters", "C"),
]
# (place, region, field, main, sub, sure) — drawn in two columns, col-major
ALSO = [
    ("Islamabad", "ASI", "Politics", "Pact backs Saudis", "AP", "C"),
    ("Beirut", "MEA", "Politics", "UN force may stay", "AP", "R"),
    ("Kyiv", "EUR", "Humanitarian", "Children return", "9 · h.ua", "R"),
    ("Sanam", "AFR", "Conflict", "13 soldiers die", "Reuters", "C"),
    ("Plateau", "AFR", "Conflict", "17 villagers die", "Reuters", "C"),
    ("Dhaka", "ASI", "Economy", "Orders shift $254m", "Reuters", "C"),
    ("Ottawa", "AME", "Justice", "Quebec ban stands", "BBC", "C"),
    ("East Coast", "AME", "Disaster", "Cleanup", "BBC", "C"),
    ("Belgrade", "EUR", "Politics", "Professor picked", "AP", "R"),
    ("Mexico", "AME", "Politics", "DEA complaint", "AP", "R"),
    ("Los Angeles", "AME", "Technology", "Schools block AI", "AP", "R"),
    ("Cairo", "AFR", "Disaster", "Tanker crash: 5 die", "AP", "R"),
    ("Wichita", "AME", "Society", "Carney dies", "AP", "R"),
    ("London", "EUR", "Society", "Taylor dies, 65", "AP", "R"),
    ("Tula", "EUR", "Conflict", "Plant hit, Kyiv says", "Reuters", "R"),
    ("Seoul", "ASI", "Politics", "6 return north", "Reports", "R"),
    ("Tokyo", "ASI", "Economy", "JERA eyes AI hubs", "Nikkei", "R"),
    ("Europe", "EUR", "Conflict", "Hybrid attacks +16%", "IISS", "R"),
    ("New York", "AME", "Economy", "Black Friday", "$9.7bn +12.8%", "C"),
    ("Baghdad", "MEA", "Politics", "Trump backs al-Zaidi", "Reuters", "R"),
]
STORIES_ALL = HEROES + CARDS + ALSO
TOTAL = len(STORIES_ALL)
TALLY = Counter(s[1] for s in STORIES_ALL)
REGIONS_N = sum(1 for r in TALLY if TALLY[r])
FIELDS_N = len({s[2] for s in STORIES_ALL})
STRAP = f"{TOTAL} STORIES · {REGIONS_N} REGIONS · {FIELDS_N} FIELDS"
DATE_STR = "Friday 27 November 2026"

# ---------------- masthead ----------------
text(12, 4, "THE WORLD IN ONE PICTURE — ORIGINAL DRAWINGS", SANSB12, RED, "mast")
text(12, 22, DATE_STR, SERIF46, INK, "mast")
text_r(1012, 32, STRAP, SANSB13, INK, "mast")
text_r(1012, 52, "All times UTC · One day only", SANS11, GREY, "mast")
line(12, 80, 1012, 80, RED, 3, "mast")

# ---------------- UTC timeline ----------------
TL = [("04:25", "CHINA STOCKS"), ("05:04", "NZ FINAL COUNT"),
      ("06:00", "DRONES DOWN"), ("11:26", "IRGC MINE CLAIM"),
      ("13:33", "KARACHI TOLL 8"), ("18:00", "WALL ST CLOSE"),
      ("23:26", "KENYA VERDICT")]
for i, (tm, cap) in enumerate(TL):
    tx = 12 + i * 142
    text(tx + 2, 88, tm, SANSB13, RED, "tl")
    text(tx + 42, 90, cap, SANS11, INK, "tl")
    hcheck(tx + 42, 90, cap, SANS11, 96, f"tl cap {i}")
    if i:
        line(tx - 6, 90, tx - 6, 103, GREY, 1, "tl")
line(12, 106, 1012, 106, INK, 1, "tl")

# ---------------- hero scenes (148x80) ----------------
def scene_hormuz(x, y):
    d.rectangle([x, y + 52, x + 148, y + 80], fill=(16, 34, 58))
    for wx in (x + 8, x + 52, x + 96, x + 128):
        d.line([(wx, y + 58), (wx + 14, y + 58)], fill=(150, 160, 190), width=2)
        d.line([(wx + 4, y + 66), (wx + 18, y + 66)], fill=(150, 160, 190), width=2)
    d.rectangle([x + 10, y + 34, x + 92, y + 52], fill=(120, 116, 108), outline=INK, width=2)
    for cx0 in (x + 18, x + 36, x + 54, x + 72):
        d.rectangle([cx0, y + 26, cx0 + 12, y + 34], fill=(176, 32, 40), outline=INK, width=1)
    d.rectangle([x + 84, y + 22, x + 92, y + 34], fill=(88, 84, 78), outline=INK, width=1)
    d.ellipse([x + 112, y + 44, x + 132, y + 64], fill=INK)
    for sx, sy in ((x + 122, y + 42), (x + 112, y + 54), (x + 132, y + 54), (x + 122, y + 66), (x + 114, y + 46), (x + 130, y + 46)):
        d.line([(sx - 4, sy), (sx + 4, sy)], fill=INK, width=2)
        d.line([(sx, sy - 4), (sx, sy + 4)], fill=INK, width=2)
    for fx, fh, col in ((x + 116, 22, RED), (x + 126, 28, GOLD), (x + 106, 16, RED)):
        d.polygon([(fx, y + 44), (fx + 6, y + 44 - fh), (fx + 12, y + 44)], fill=col)
    d.ellipse([x + 118, y + 8, x + 134, y + 20], fill=(200, 200, 200))
    obstacle(x + 8, y + 6, x + 148, y + 72, "hero1")


def scene_drones(x, y):
    d.rectangle([x, y, x + 148, y + 80], fill=(16, 20, 34))
    for dx0, dy0 in ((x + 20, y + 12), (x + 64, y + 8), (x + 108, y + 16), (x + 40, y + 28), (x + 92, y + 30)):
        d.line([(dx0 - 7, dy0), (dx0 + 7, dy0)], fill=(200, 200, 200), width=2)
        d.line([(dx0, dy0 - 7), (dx0, dy0 + 7)], fill=(200, 200, 200), width=2)
        d.ellipse([dx0 - 2, dy0 - 2, dx0 + 2, dy0 + 2], fill=RED)
    for tx0 in (x + 24, x + 68, x + 112):
        for k in range(3):
            d.line([(tx0 - k * 4, y + 34 + k * 3), (tx0 - k * 4 - 8, y + 40 + k * 3)], fill=(120, 116, 108), width=1)
    d.rectangle([x + 12, y + 52, x + 62, y + 80], fill=(88, 84, 78), outline=INK, width=2)
    for wy in (y + 58, y + 68):
        for wx in (x + 18, x + 32, x + 46):
            d.rectangle([wx, wy, wx + 8, wy + 7], fill=(240, 200, 90))
    for fx, fh, col in ((x + 92, 20, RED), (x + 104, 26, GOLD), (x + 116, 18, RED)):
        d.polygon([(fx, y + 80), (fx + 6, y + 80 - fh), (fx + 12, y + 80)], fill=col)
    d.polygon([(x + 130, y + 52), (x + 148, y + 40), (x + 148, y + 52)], fill=(150, 160, 190))
    obstacle(x + 12, y + 6, x + 148, y + 80, "hero2")


def scene_gaza(x, y):
    d.rectangle([x, y, x + 148, y + 34], fill=(232, 170, 110))
    d.rectangle([x, y + 34, x + 148, y + 52], fill=(210, 140, 90))
    d.ellipse([x + 108, y + 8, x + 132, y + 32], fill=(250, 220, 140), outline=INK, width=1)
    d.rectangle([x + 16, y + 22, x + 66, y + 80], fill=(120, 116, 108), outline=INK, width=2)
    for wy in (y + 30, y + 44, y + 58):
        for wx in (x + 22, x + 38, x + 52):
            d.rectangle([wx, wy, wx + 9, wy + 9], fill=(240, 200, 90) if (wx + wy) % 2 else (30, 28, 26))
    d.rectangle([x + 78, y + 44, x + 118, y + 80], fill=(88, 84, 78), outline=INK, width=2)
    for wy in (y + 52, y + 66):
        for wx in (x + 84, x + 100):
            d.rectangle([wx, wy, wx + 9, wy + 9], fill=(200, 200, 200))
    d.polygon([(x + 82, y + 44), (x + 92, y + 20), (x + 102, y + 44)], fill=(150, 160, 190))
    d.ellipse([x + 86, y + 10, x + 104, y + 22], fill=(120, 116, 108))
    obstacle(x + 14, y + 6, x + 148, y + 80, "hero3")


SCENES = [scene_hormuz, scene_drones, scene_gaza]
PLATES = ["HORMUZ", "DRONES", "GAZA"]

# ---------------- top zone: heroes left ----------------
TOP = 112
HH = 92
for i, (place, reg, field, head, deck, src, sure) in enumerate(HEROES):
    hy = TOP + i * HH
    if i:
        line(12, hy, 575, hy, GREY, 1, f"hero{i + 1}")
    bg = NAVY if i == 2 else CREAM
    d.rectangle([12, hy + 5, 575, hy + HH - 4], fill=bg)
    sx, sy = 20, hy + 6
    d.rectangle([sx, sy, sx + 148, sy + 80], fill=(24, 26, 34) if i != 2 else NAVY)
    SCENES[i](sx, sy)
    d.rectangle([sx, sy + 64, sx + 148, sy + 80], fill=INK)
    text_c(sx + 74, sy + 65, PLATES[i], SANSB14, (255, 255, 255), f"hero{i + 1}")
    tx = 180
    kick = f"{place.upper()} — {field.upper()}"
    text(tx, hy + 6, kick, SANSB14, RED if i != 2 else GOLD, f"hero{i + 1}")
    hcheck(tx, hy + 6, kick, SANSB14, 250, f"hero{i + 1} kicker")
    chip(567, hy + 5, sure, f"hero{i + 1}")
    text_r(567, hy + 26, src, SANS11, GREY if i != 2 else CREAM, f"hero{i + 1}")
    text(tx, hy + 24, head, SERIF40, INK if i != 2 else (255, 255, 255), f"hero{i + 1}")
    hcheck(tx, hy + 24, head, SERIF40, 387, f"hero{i + 1} headline")
    text(tx, hy + 68, deck, SANS16, INK if i != 2 else CREAM, f"hero{i + 1}")
    hcheck(tx, hy + 68, deck, SANS16, 387, f"hero{i + 1} deck")

# ---------------- top zone: map panel right ----------------
MX0, MY0, MX1, MY1 = 587, 112, 1012, 390
d.rectangle([MX0, MY0, MX1, MY1], fill=NAVY)
text(MX0 + 10, MY0 + 6, "WHERE IT HAPPENED", SANSB14, GOLD, "map")
MAPX, MAPY, MAPW, MAPH = 597, 140, 405, 188
CONTINENTS = [(-100, 48, 55, 16), (-85, 38, 25, 9), (-95, 62, 30, 8), (-155, 64, 14, 5),
              (-40, 74, 12, 5), (-62, -12, 14, 14), (-70, -25, 8, 12), (-48, -20, 9, 8),
              (15, 50, 22, 7), (28, 55, 14, 6), (10, 62, 16, 6), (5, 44, 10, 4),
              (20, 8, 24, 14), (22, -12, 16, 10), (47, 5, 8, 5),
              (45, 27, 12, 6), (36, 33, 10, 6), (43, 20, 9, 7),
              (60, 50, 35, 10), (95, 48, 25, 9), (78, 22, 10, 8), (108, 32, 16, 9),
              (100, 14, 7, 6), (135, 35, 8, 4), (127, 39, 6, 4),
              (113, -2, 16, 3), (95, 3, 8, 3), (134, -25, 14, 7), (122, -24, 8, 5),
              (172, -42, 5, 4)]


def proj(lon, lat):
    return (MAPX + (lon + 168) / 360 * MAPW,
            MAPY + (80 - lat) / 135 * MAPH)


for gy in range(0, MAPH, 9):
    for gx in range(0, MAPW, 9):
        lon = -168 + gx / MAPW * 360
        lat = 80 - gy / MAPH * 135
        for clon, clat, rx, ry in CONTINENTS:
            if ((lon - clon) / rx) ** 2 + ((lat - clat) / ry) ** 2 <= 1:
                d.ellipse([MAPX + gx - 1, MAPY + gy - 1, MAPX + gx + 1, MAPY + gy + 1],
                          fill=(150, 160, 190))
                break

PIN_POS = {  # story no: (lon, lat, dx, dy)
    1: (56.0, 26.5, 10, -8), 2: (30.52, 50.45, 0, 0), 3: (34.45, 31.5, 0, 0),
    4: (174.78, -41.29, 0, 0), 5: (121.47, 31.23, 0, 0), 6: (-74.0, 40.7, 14, -12),
    7: (-77.0, 38.9, -14, 12), 8: (67.0, 24.86, -14, 10), 9: (12.5, 41.9, 0, 0),
    10: (30.52, 50.45, 20, -12), 11: (39.66, -4.05, 0, 0),
}
PINS = {}
for n, (lon, lat, dx, dy) in PIN_POS.items():
    px, py = proj(lon, lat)
    px, py = px + dx, py + dy
    PINS[n] = (px, py)
    d.ellipse([px - 10, py - 10, px + 10, py + 10], fill=CREAM, outline=INK, width=2)
    text_c(px, py - 7, str(n), SANSB12, INK, f"pin{n}")
    obstacle(px - 10, py - 10, px + 10, py + 10, f"pin{n}")

# tally bar inside the map panel
TB_Y = 350
text(MX0 + 10, TB_Y - 16, "STORIES BY REGION — COUNTED FROM THE TABLE", SANS11, CREAM, "map")
tx = MAPX
for reg in ("EUR", "ASI", "AME", "MEA", "AFR", "OCE", "GLO"):
    if not TALLY[reg]:
        continue
    segw = TALLY[reg] / TOTAL * MAPW
    d.rectangle([tx, TB_Y, tx + segw, TB_Y + 14], fill=GOLD if reg in ("EUR", "ASI") else CREAM,
                outline=NAVY, width=1)
    tx += segw
regs_drawn = [r for r in ("EUR", "ASI", "AME", "MEA", "AFR", "OCE", "GLO") if TALLY[r]]
for idx, reg in enumerate(regs_drawn):
    text_c(MAPX + (idx + 0.5) * MAPW / len(regs_drawn), TB_Y + 17,
           f"{reg} {TALLY[reg]}", SANS11, CREAM, "map")

# ---------------- numbers strip ----------------
SY = 396
NUMS = [(fig("drones_launched"), "DRONES AT UKRAINE", "110 downed; 27 sites hit"),
        (fig("star50"), "MARKETS — STAR 50", "Shanghai +3.7%; CSI +4.2%"),
        (fig("nz_coalition"), "VOTES — NZ HOUSE", "1 short of 66; 7 decide"),
        (fig("hunger_hotspots"), "HUNGER HOTSPOTS", "Up from 13 in June")]
line(12, SY, 1012, SY, INK, 2, "strip")
for i, (num, role, ctx) in enumerate(NUMS):
    cx = 12 + i * 250
    if i:
        line(cx, SY + 4, cx, SY + 34, GREY, 1, "strip")
    text(cx + 2, SY + 6, num, SERIF28, RED, "strip")
    nw = d.textlength(num, font=SERIF28)
    rx = cx + nw + 16
    text(rx, SY + 5, role, SANSB12, INK, "strip")
    hcheck(rx, SY + 5, role, SANSB12, cx + 244 - rx, f"strip role {i}")
    text(rx, SY + 24, ctx, SANS11, GREY, "strip")
    hcheck(rx, SY + 24, ctx, SANS11, cx + 244 - rx, f"strip ctx {i}")
line(12, SY + 40, 1012, SY + 40, INK, 1, "strip")

# ---------------- card pictograms (72px medallions) ----------------
def pic_podium(cx, cy):
    d.rectangle([cx - 22, cy - 2, cx + 22, cy + 27], fill=NAVY, outline=INK, width=2)
    d.ellipse([cx - 12, cy - 24, cx + 12, cy + 0], fill=(198, 202, 206), outline=INK, width=2)
    d.line([(cx, cy - 24), (cx, cy - 2)], fill=INK, width=3)
    d.rectangle([cx - 16, cy + 10, cx + 16, cy + 18], fill=CREAM, outline=INK, width=1)


def pic_chart_up(cx, cy):
    d.line([(cx - 27, cy + 27), (cx + 27, cy + 27)], fill=INK, width=2)
    d.line([(cx - 27, cy - 27), (cx - 27, cy + 27)], fill=INK, width=2)
    d.line([(cx - 21, cy + 16), (cx - 6, cy + 2), (cx + 6, cy + 10), (cx + 21, cy - 16)],
           fill=RED, width=5)
    d.polygon([(cx + 21, cy - 16), (cx + 10, cy - 15), (cx + 20, cy - 5)], fill=RED)


def pic_dollar(cx, cy):
    d.ellipse([cx - 27, cy - 27, cx + 27, cy + 27], fill=GOLD, outline=INK, width=2)
    d.text((cx - 11, cy - 25), "$", font=SERIF36, fill=INK)


def pic_server(cx, cy):
    for i, yy in enumerate((cy - 26, cy - 8, cy + 10)):
        d.rectangle([cx - 24, yy, cx + 24, yy + 14], fill=(198, 202, 206), outline=INK, width=2)
        d.ellipse([cx - 19, yy + 5, cx - 13, yy + 11], fill=RED if i == 1 else NAVY)
        d.line([(cx - 6, yy + 8), (cx + 18, yy + 8)], fill=INK, width=2)


def pic_building(cx, cy):
    d.rectangle([cx - 24, cy - 26, cx + 10, cy + 27], fill=(198, 202, 206), outline=INK, width=2)
    for wy in (cy - 18, cy - 4, cy + 10):
        for wx in (cx - 18, cx - 6):
            d.rectangle([wx, wy, wx + 8, wy + 9], fill=NAVY)
    d.rectangle([cx + 10, cy + 2, cx + 26, cy + 27], fill=(120, 116, 108), outline=INK, width=2)
    d.line([(cx + 10, cy + 2), (cx + 26, cy + 16)], fill=INK, width=2)


def pic_cross(cx, cy):
    d.ellipse([cx - 27, cy - 27, cx + 27, cy + 27], fill=CREAM, outline=INK, width=2)
    d.rectangle([cx - 7, cy - 19, cx + 7, cy + 19], fill=RED)
    d.rectangle([cx - 19, cy - 7, cx + 19, cy + 7], fill=RED)


def pic_mic(cx, cy):
    d.ellipse([cx - 12, cy - 27, cx + 12, cy - 3], fill=(198, 202, 206), outline=INK, width=2)
    for my in (cy - 21, cy - 13, cy - 5):
        d.line([(cx - 11, my), (cx + 11, my)], fill=INK, width=1)
    d.line([(cx, cy - 3), (cx, cy + 18)], fill=INK, width=4)
    d.line([(cx - 14, cy + 27), (cx + 14, cy + 27)], fill=INK, width=3)
    d.line([(cx, cy + 18), (cx, cy + 27)], fill=INK, width=3)


def pic_gavel(cx, cy):
    d.polygon([(cx - 24, cy - 22), (cx + 6, cy - 26), (cx + 10, cy - 14), (cx - 20, cy - 10)],
              fill=(120, 116, 108), outline=INK, width=2)
    d.line([(cx - 8, cy - 12), (cx + 20, cy + 22)], fill=INK, width=5)
    d.rectangle([cx - 22, cy + 16, cx + 10, cy + 24], fill=NAVY, outline=INK, width=2)


PICS = [pic_podium, pic_chart_up, pic_dollar, pic_server,
        pic_building, pic_cross, pic_mic, pic_gavel]

# ---------------- cards 4x2 ----------------
CY0 = 444
CH = 124
MEDALS = []
for i, (place, reg, field, head, deck, src, sure) in enumerate(CARDS):
    n = i + 4
    cx = 12 + (i % 4) * 250
    cy = CY0 + (i // 4) * CH
    if i % 4:
        line(cx - 6, cy + 8, cx - 6, cy + CH - 8, GREY, 1, f"card{n}")
    if i // 4:
        line(cx, cy - 4, cx + 238, cy - 4, GREY, 1, f"card{n}")
    mx, my = cx + 8, cy + 10
    d.rectangle([mx, my, mx + 72, my + 72], fill=CREAM, outline=INK, width=2)
    PICS[i](mx + 36, my + 36)
    MEDALS.append((mx, my, mx + 72, my + 72, n))
    obstacle(mx, my, mx + 72, my + 72, f"card{n}")
    d.ellipse([mx - 2, my - 2, mx + 20, my + 20], fill=INK)
    text_c(mx + 9, my + 2, str(n), SANSB12, (255, 255, 255), f"card{n}")
    text(cx + 88, cy + 10, place.upper(), SANSB13, RED, f"card{n}")
    sq_col = NAVY if sure == "C" else RED
    d.rectangle([cx + 219, cy + 8, cx + 238, cy + 27], fill=sq_col)
    text_c(cx + 228, cy + 11, sure, SANSB12, (255, 255, 255), f"card{n}")
    hl = wrap(head, SERIF30, 150)
    if len(hl) > 2:
        FAILS.append(f"WRAP-FAIL card{n} headline: '{head}' needs {len(hl)} lines > 2")
    for j, ln in enumerate(hl[:2]):
        text(cx + 88, cy + 32 + j * 34, ln, SERIF30, INK, f"card{n}h")
    text(cx + 8, cy + 102, deck, SANS16, INK, f"card{n}")
    hcheck(cx + 8, cy + 102, deck, SANS16, 190, f"card{n} deck")
    text_r(cx + 238, cy + 104, src, SANS11, GREY, f"card{n}")

# ---------------- bottom zone ----------------
BY = 700
text(12, BY, "ALSO ON FRIDAY 27 NOVEMBER", SANSB15, RED, "also-head")
ALSO_COLS = [(12, ALSO[:10]), (362, ALSO[10:])]
for colx, items in ALSO_COLS:
    for j, (place, reg, field, main, sub, sure) in enumerate(items):
        yy = BY + 24 + j * 30
        main_s = f"{place} — {main}"
        text(colx, yy, main_s, SANSB18, INK, "also")
        mw = d.textlength(main_s, font=SANSB18)
        text(colx + mw + 8, yy + 4, sub, SANS14, GREY, "also")
        tot = mw + 8 + d.textlength(sub, font=SANS14)
        if sure == "R":
            tot += 14
            text(colx + mw + 8 + d.textlength(sub, font=SANS14) + 6, yy + 4,
                 "R", SANSB12, RED, "also")
        if tot > 348:
            FAILS.append(f"H-FAIL also row {place}: combined width {tot:.0f} over limit")

DC_TEXT = ("All stories: Fri 27 Nov 2026. "
           "Thu 26 Nov — NOT Fri news: Kuwait strike; storm peak; "
           "de Cos; Gaza strikes; Ebola; Trump GDP row. "
           "Wed 25 Nov: SpaceX satellites. "
           "Tue 24 Nov: Senegal title. "
           "NOT YET: Macy's parade Sat 28 Nov; Spain Sun 29 Nov; "
           "OPEC+ Sun 30 Nov.")
DX, DY = 712, 698
d.rectangle([DX, DY, 1012, 892], outline=INK, width=2)
text(DX + 12, DY + 10, "DATE CHECK", SANSB13, RED, "dc")
dl = wrap(DC_TEXT, SANS13, 276)
if len(dl) > 9:
    FAILS.append(f"WRAP-FAIL date check: needs {len(dl)} lines > 9")
for j, ln in enumerate(dl[:9]):
    text(DX + 12, DY + 32 + j * 18, ln, SANS13, INK, "dc")
text(DX + 12, 904, "HOW SURE", SANSB13, RED, "how")
text(DX + 12, 924, "CONFIRMED", SANSB12, NAVY, "how")
text(DX + 96, 924, "— 2+ outlets agree", SANS12, INK, "how")
text(DX + 12, 944, "REPORTED", SANSB12, RED, "how")
text(DX + 96, 944, "— one outlet or a claim", SANS12, INK, "how")
srcs = []
for s in HEROES + CARDS:
    if s[5] and s[5] not in srcs:
        srcs.append(s[5])
FOOT = (f"Sources: {' · '.join(srcs[:5])} + {len(srcs) - 5} more"
        if len(srcs) > 5 else f"Sources: {' · '.join(srcs)}")
text(DX + 12, 968, FOOT, SANS11, GREY, "foot")
text(DX + 12, 986, "Figures: figures.json registry", SANS11, GREY, "foot")

# ---------------- audits ----------------
def overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def gap(a, b):
    dx = max(b[0] - a[2], a[0] - b[2], 0)
    dy = max(b[1] - a[3], a[1] - b[3], 0)
    return max(dx, dy) if (dx or dy) else -1


findings = []
for i, a in enumerate(TEXTS):
    for b in TEXTS[i + 1:]:
        if a[5].rstrip("h") == b[5].rstrip("h") and a[5].endswith("h"):
            continue
        if a[5] == b[5] and a[5].startswith(("hero", "pin", "card")):
            continue
        if overlap(a, b):
            findings.append(f"TEXT overlap: '{a[4]}' <> '{b[4]}'")
        elif 0 <= gap(a, b) < 3:
            findings.append(f"TEXT gap<3: '{a[4]}' <> '{b[4]}' ({gap(a, b):.1f}px)")
print(f"TEXT-AUDIT: {len(findings)} finding(s)")
for f_ in findings:
    print("  ", f_)

findings = []
for t in TEXTS:
    for ln in LINES:
        if ln[4] == t[5]:
            continue
        box = (ln[0], ln[1], ln[2], ln[3])
        if overlap(t, box):
            findings.append(f"LINE overlap: '{t[4]}' x {ln[4]}")
        elif 0 <= gap(t, box) < 3:
            findings.append(f"LINE gap<3: '{t[4]}' x {ln[4]} ({gap(t, box):.1f}px)")
print(f"LINE-AUDIT: {len(findings)} finding(s)")
for f_ in findings:
    print("  ", f_)

findings = []
for t in TEXTS:
    for g in GFX:
        if g[4] == t[5] or (t[5].startswith("pin") and g[4] == t[5]):
            continue
        if t[5].startswith("pin") and g[4].startswith("pin"):
            continue
        box = (g[0], g[1], g[2], g[3])
        if overlap(t, box):
            findings.append(f"GFX overlap: '{t[4]}' x obstacle {g[4]}")
        elif 0 <= gap(t, box) < 3:
            findings.append(f"GFX gap<3: '{t[4]}' x obstacle {g[4]} ({gap(t, box):.1f}px)")
print(f"GFX-AUDIT: {len(findings)} finding(s)")
for f_ in findings:
    print("  ", f_)

findings = []
for (x0, y0, x1, y1, n) in MEDALS:
    px = img.load()
    ink = 0
    for yy in range(y0 + 4, y1 - 4):
        for xx in range(x0 + 4, x1 - 4):
            r, g, b = px[xx, yy]
            if r < 90 and g < 90 and b < 90:
                ink += 1
    if ink < 60:
        findings.append(f"MEDAL {n}: only {ink} dark px inside frame")
print(f"MEDAL-AUDIT: {len(findings)} finding(s)")
for f_ in findings:
    print("  ", f_)

findings = []
pns = list(PINS.items())
for i, (n1, (x1, y1)) in enumerate(pns):
    for n2, (x2, y2) in pns[i + 1:]:
        dist = ((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5
        if dist < 23:
            findings.append(f"PIN {n1}<>PIN {n2}: centre distance {dist:.1f} < 23")
    if not (MAPX <= x1 <= MAPX + MAPW and MAPY <= y1 <= MAPY + MAPH):
        findings.append(f"PIN {n1}: outside map area")
print(f"PIN-AUDIT: {len(findings)} finding(s)")
for f_ in findings:
    print("  ", f_)

findings = []
for t in TEXTS:
    if t[5] in ("mast", "tl") and (t[0] < 12 or t[2] > 1012):
        findings.append(f"MASTHEAD: '{t[4]}' escapes page")
for t in TEXTS:
    if t[5] == "dc" and not (DX <= t[0] and t[2] <= 1012 and DY <= t[1] and t[3] <= 892):
        findings.append(f"DC: '{t[4]}' escapes box")
print(f"BOX-AUDIT: {len(findings)} finding(s)")
for f_ in findings:
    print("  ", f_)

warn = []
img_texts = " ".join(t[4] for t in TEXTS)
for k, disp in REG.items():
    if disp not in img_texts:
        warn.append(f"FIG not drawn: {k} display '{disp}'")
print(f"FIG-SELFCHECK (WARN only): {len(warn)} finding(s)")
for f_ in warn:
    print("  ", f_)

total = 0
print(f"TOTAL FAIL: {len(FAILS)}")
for f_ in FAILS:
    print("  ", f_)

img.save(HERE / "entry.png")
print("saved", HERE / "entry.png", img.size)
