#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Render the v4 poster: Friday 27 November 2026 in one image.

Winner-grammar layout: the DATE is the masthead, 13 pictured stories
(3 heroes + 10 cards) with one bold subject per scene, a tall
DAY IN NUMBERS panel, 23 terse ALSO briefs, a pinned world map,
a date-check strip and a how-sure footer.

Rendered with Pillow at 2x (2048x2048) and downscaled to 1024x1024
with LANCZOS. Deterministic: no randomness, no network, no clock.
All facts come from news-notes.md.
"""
from PIL import Image, ImageDraw, ImageFont

S = 2  # supersampling factor
W = 1024 * S

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

CREAM = (247, 242, 231)
PAPER = (253, 250, 243)
NAVY = (16, 38, 63)
NAVY2 = (24, 52, 84)
RED = (168, 32, 28)
GOLD = (198, 148, 42)
INK = (26, 26, 26)
GREY = (92, 92, 92)
LINE = (178, 168, 148)
SKY = (214, 226, 236)
SKY2 = (188, 205, 222)

_fonts = {}


def F(path, size):
    key = (path, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, int(size * S))
    return _fonts[key]


img = Image.new("RGB", (W, W), CREAM)
d = ImageDraw.Draw(img)


def rect(x, y, w, h, fill=None, outline=None, width=1):
    d.rectangle([x * S, y * S, (x + w) * S - 1, (y + h) * S - 1],
                fill=fill, outline=outline, width=int(width * S))


def line(x1, y1, x2, y2, fill=INK, width=1):
    d.line([x1 * S, y1 * S, x2 * S, y2 * S], fill=fill, width=int(width * S))


def text(x, y, s, font, fill=INK, anchor="la"):
    d.text((x * S, y * S), s, font=font, fill=fill, anchor=anchor)


def tw(s, font):
    return d.textlength(s, font=font) / S


def fit_font(path, s, max_w, start):
    size = start
    while size > 10 and tw(s, F(path, size)) > max_w:
        size -= 2
    return F(path, size)


def wrap(s, font, max_w, max_lines=None):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if tw(t, font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and tw(last + "…", font) > max_w:
            last = last[:-1]
        lines[-1] = last + "…"
    return lines


def para(x, y, s, font, max_w, leading, fill=INK, max_lines=None):
    for ln in wrap(s, font, max_w, max_lines):
        text(x, y, ln, font, fill)
        y += leading
    return y


def chip(x, y, label, fill):
    f = F(SANS_B, 8.5)
    w = tw(label, f) + 10
    rect(x, y, w, 13, fill=fill)
    text(x + w / 2, y + 2.2, label, f, fill=(255, 255, 255), anchor="ma")
    return w


CHIP_FILL = {"REPORTED": (44, 110, 60), "CLAIM": (198, 148, 42),
             "ONGOING": (36, 92, 160)}


def num_badge(x, y, n):
    d.ellipse([x * S, y * S, (x + 17) * S, (y + 17) * S], fill=NAVY)
    text(x + 8.5, y + 2.5, str(n), F(SANS_B, 10), fill=(255, 255, 255),
         anchor="ma")


# ---------------------------------------------------------------- scenes
# Each scene draws ONE bold subject inside the box (x, y, w, h).

def sc_drone(x, y, w, h):
    rect(x, y, w, h, fill=(118, 130, 148))
    # one big delta-wing drone silhouette
    cx, cy = x + w * 0.44, y + h * 0.52
    body = [(cx - w * 0.34, cy + h * 0.16), (cx, cy - h * 0.34),
            (cx + w * 0.34, cy + h * 0.16), (cx + w * 0.10, cy + h * 0.10),
            (cx + w * 0.05, cy + h * 0.30), (cx - w * 0.05, cy + h * 0.30),
            (cx - w * 0.10, cy + h * 0.10)]
    d.polygon([(px * S, py * S) for px, py in body], fill=(12, 14, 18))
    d.ellipse([(cx - 7) * S, (cy - 4) * S, (cx + 7) * S, (cy + 10) * S],
              fill=RED)
    rect(x + w - 62, y + h - 30, 54, 22, fill=RED)
    text(x + w - 35, y + h - 27, "155", F(SANS_B, 15),
         fill=(255, 255, 255), anchor="ma")


def sc_tanker(x, y, w, h):
    rect(x, y, w, h, fill=SKY2)
    rect(x, y + h * 0.62, w, h * 0.38, fill=(52, 84, 118))
    # one big tanker: hull + deck + bridge
    hx, hy = x + w * 0.10, y + h * 0.52
    hw, hh = w * 0.80, h * 0.16
    d.polygon([((hx) * S, hy * S), ((hx + hw) * S, hy * S),
               ((hx + hw * 0.94) * S, (hy + hh) * S),
               ((hx + hw * 0.06) * S, (hy + hh) * S)], fill=(30, 30, 34))
    rect(hx + hw * 0.08, hy - h * 0.10, hw * 0.70, h * 0.10, fill=(96, 40, 36))
    rect(hx + hw * 0.80, hy - h * 0.24, hw * 0.09, h * 0.24, fill=(30, 30, 34))
    rect(x + 8, y + 8, 76, 22, fill=NAVY)
    text(x + 46, y + 11, "$96.57", F(SANS_B, 14), fill=(255, 255, 255),
         anchor="ma")


def sc_seats(x, y, w, h):
    rect(x, y, w, h, fill=PAPER)
    # semicircular seat chart: 130 seats, 65 government (navy), 65 other
    import math
    cx, cy = x + w / 2, y + h * 0.92
    rows = [(34, 22), (48, 30), (62, 38)]
    idx = 0
    for r, count in rows:
        for i in range(count):
            a = math.pi * (i + 0.5) / count
            px, py = cx + r * math.cos(a) * 1.55, cy - r * math.sin(a)
            col = NAVY if idx < 65 else (168, 60, 52)
            if idx >= 125:
                col = GOLD
            d.ellipse([(px - 3.4) * S, (py - 3.4) * S, (px + 3.4) * S,
                       (py + 3.4) * S], fill=col)
            idx += 1
    rect(x + w - 74, y + 6, 66, 18, fill=RED)
    text(x + w - 41, y + 8.5, "66 NEEDED", F(SANS_B, 9.5),
         fill=(255, 255, 255), anchor="ma")


def sc_storm(x, y, w, h):
    rect(x, y, w, h, fill=(70, 84, 102))
    cx, cy = x + w * 0.42, y + h * 0.42
    for dx, dy, r in [(0, 0, 30), (-30, 6, 22), (30, 4, 24), (-8, -14, 20),
                      (16, -12, 18)]:
        d.ellipse([(cx + dx - r) * S, (cy + dy - r * 0.62) * S,
                   (cx + dx + r) * S, (cy + dy + r * 0.62) * S],
                  fill=(226, 232, 238))
    for i in range(9):  # snow
        px = x + 12 + i * (w - 24) / 8
        py = y + h * 0.78 + (i % 3) * 4
        d.ellipse([(px - 2) * S, (py - 2) * S, (px + 2) * S, (py + 2) * S],
                  fill=(255, 255, 255))
    rect(x + w - 92, y + h - 26, 84, 19, fill=NAVY)
    text(x + w - 50, y + h - 23.5, "961,000 OUT", F(SANS_B, 9.5),
         fill=(255, 255, 255), anchor="ma")


def sc_radar(x, y, w, h):
    rect(x, y, w, h, fill=(196, 178, 140))
    cx, by = x + w * 0.40, y + h * 0.92
    line(cx, by, cx, by - h * 0.52, fill=(40, 40, 40), width=3)
    d.polygon([(cx * S, (by - h * 0.52) * S), ((cx - w * 0.26) * S,
               (by - h * 0.86) * S), ((cx + w * 0.26) * S,
               (by - h * 0.86) * S)], fill=(40, 40, 40))
    d.ellipse([(cx - 4) * S, (by - h * 0.60) * S, (cx + 4) * S,
               (by - h * 0.52) * S], fill=RED)
    rect(x + w - 66, y + 6, 58, 18, fill=RED)
    text(x + w - 37, y + 8.5, "2 KILLED", F(SANS_B, 9.5),
         fill=(255, 255, 255), anchor="ma")


def sc_missile(x, y, w, h):
    rect(x, y, w, h, fill=(52, 58, 70))
    cx = x + w * 0.46
    d.polygon([((cx - 11) * S, (y + h * 0.92) * S), ((cx - 11) * S,
               (y + h * 0.34) * S), (cx * S, (y + h * 0.10) * S),
               ((cx + 11) * S, (y + h * 0.34) * S),
               ((cx + 11) * S, (y + h * 0.92) * S)], fill=(18, 20, 24))
    d.polygon([((cx - 11) * S, (y + h * 0.92) * S), ((cx - 22) * S,
               (y + h * 0.98) * S), ((cx - 11) * S, (y + h * 0.80) * S)],
              fill=(18, 20, 24))
    d.polygon([((cx + 11) * S, (y + h * 0.92) * S), ((cx + 22) * S,
               (y + h * 0.98) * S), ((cx + 11) * S, (y + h * 0.80) * S)],
              fill=(18, 20, 24))
    d.ellipse([(cx - 4) * S, (y + h * 0.40) * S, (cx + 4) * S,
               (y + h * 0.48) * S], fill=RED)


def _chart_scene(x, y, w, h, bg, pts, badge, badge_fill):
    rect(x, y, w, h, fill=bg)
    X0, Y0 = x + w * 0.10, y + h * 0.84
    X1, Y1 = x + w * 0.88, y + h * 0.16
    coords = [(X0 + (X1 - X0) * px, Y0 - (Y0 - Y1) * py) for px, py in pts]
    for i in range(len(coords) - 1):
        line(coords[i][0], coords[i][1], coords[i + 1][0], coords[i + 1][1],
             fill=(46, 140, 74), width=3)
    for px, py in coords:
        d.ellipse([(px - 2.6) * S, (py - 2.6) * S, (px + 2.6) * S,
                   (py + 2.6) * S], fill=(46, 140, 74))
    bw = tw(badge, F(SANS_B, 11)) + 12
    rect(x + w - bw - 6, y + 6, bw, 19, fill=badge_fill)
    text(x + w - bw / 2 - 6, y + 8.5, badge, F(SANS_B, 11),
         fill=(255, 255, 255), anchor="ma")


def sc_wallst(x, y, w, h):
    _chart_scene(x, y, w, h, (233, 238, 226),
                 [(0, 0.25), (0.25, 0.38), (0.5, 0.34), (0.75, 0.62),
                  (1, 0.85)], "+1.60%", (44, 110, 60))


def sc_beijing(x, y, w, h):
    rect(x, y, w, h, fill=(240, 230, 216))
    base = y + h * 0.86
    for i, bh in enumerate([0.30, 0.45, 0.40, 0.62, 0.80]):
        bx = x + w * 0.10 + i * w * 0.16
        rect(bx, base - h * bh, w * 0.10, h * bh, fill=(178, 44, 40))
    bw = tw("+4.2%", F(SANS_B, 11)) + 12
    rect(x + w - bw - 6, y + 6, bw, 19, fill=(178, 44, 40))
    text(x + w - bw / 2 - 6, y + 8.5, "+4.2%", F(SANS_B, 11),
         fill=(255, 255, 255), anchor="ma")


def sc_eu(x, y, w, h):
    import math
    rect(x, y, w, h, fill=(30, 52, 110))
    cx, cy, r = x + w * 0.36, y + h * 0.52, h * 0.32
    for i in range(12):
        a = 2 * math.pi * i / 12 - math.pi / 2
        px, py = cx + r * math.cos(a), cy + r * math.sin(a)
        d.polygon([((px) * S, (py - 4.5) * S), ((px - 4) * S, (py + 3) * S),
                   ((px + 4) * S, (py + 3) * S)], fill=GOLD)
    rect(x + w * 0.60, y + h * 0.36, w * 0.36, 20, fill=RED)
    text(x + w * 0.78, y + h * 0.36 + 2.5, "NO DEAL", F(SANS_B, 11),
         fill=(255, 255, 255), anchor="ma")


def sc_parade(x, y, w, h):
    rect(x, y, w, h, fill=(206, 220, 234))
    cx, cy = x + w * 0.42, y + h * 0.46
    d.ellipse([(cx - 30) * S, (cy - 20) * S, (cx + 30) * S, (cy + 20) * S],
              fill=(198, 84, 60))
    d.polygon([((cx - 6) * S, (cy + 18) * S), ((cx + 6) * S, (cy + 18) * S),
               (cx * S, (cy + 34) * S)], fill=(150, 60, 44))
    line(cx - 14, cy + 32, cx - 20, y + h * 0.96, fill=GREY, width=1.5)
    line(cx + 14, cy + 32, cx + 20, y + h * 0.96, fill=GREY, width=1.5)
    rect(x + w - 76, y + 6, 68, 18, fill=NAVY)
    text(x + w - 42, y + 8.5, "POSTPONED", F(SANS_B, 9), (255, 255, 255),
         anchor="ma")


def sc_cpi(x, y, w, h):
    _chart_scene(x, y, w, h, (238, 233, 222),
                 [(0, 0.30), (0.33, 0.42), (0.66, 0.55), (1, 0.82)],
                 "+2.9%", NAVY)


def sc_gaza(x, y, w, h):
    rect(x, y, w, h, fill=(238, 214, 178))
    d.ellipse([(x + w * 0.62) * S, (y + h * 0.10) * S, (x + w * 0.86) * S,
               (y + h * 0.52) * S], fill=(226, 158, 60))
    base = y + h
    for bx, bw_, bh in [(0.04, 0.16, 0.44), (0.22, 0.12, 0.30),
                        (0.36, 0.18, 0.52), (0.56, 0.12, 0.34),
                        (0.70, 0.16, 0.42), (0.88, 0.10, 0.28)]:
        rect(x + w * bx, base - h * bh, w * bw_, h * bh, fill=(74, 62, 54))


def sc_plateau(x, y, w, h):
    rect(x, y, w, h, fill=(226, 222, 206))
    cx, cy = x + w * 0.42, y + h * 0.50
    d.polygon([((cx - 20) * S, (cy - 18) * S), ((cx + 20) * S, (cy - 18) * S),
               ((cx + 20) * S, (cy + 6) * S), (cx * S, (cy + 24) * S),
               ((cx - 20) * S, (cy + 6) * S)], fill=(90, 104, 74))
    rect(cx - 2.5, cy - 11, 5, 20, fill=(255, 255, 255))
    rect(cx - 8, cy - 6, 16, 5, fill=(255, 255, 255))
    rect(x + w - 62, y + 6, 54, 18, fill=RED)
    text(x + w - 35, y + 8.5, "17 DEAD", F(SANS_B, 9.5), (255, 255, 255),
         anchor="ma")


# ---------------------------------------------------------------- cards

def card(x, y, w, h, n, kicker, headline, summary, source, chip_label,
         scene, hero=False):
    rect(x, y, w, h, fill=PAPER, outline=LINE, width=1)
    sh = 104 if hero else 46
    scene(x + 3, y + 3, w - 6, sh)
    num_badge(x + 7, y + 7, n)
    ky = y + sh + 9
    text(x + 8, ky, kicker, F(SANS_B, 9.5 if hero else 8.5), fill=RED)
    hy = ky + (15 if hero else 13)
    hf = F(SERIF_B, 19 if hero else 13.5)
    hy = para(x + 8, hy, headline, hf, w - 16, 23 if hero else 16.5,
              max_lines=3 if hero else 2)
    sf = F(SANS, 10.5 if hero else 9)
    para(x + 8, hy + 1, summary, sf, w - 16, 13.5 if hero else 11.5,
         fill=(52, 52, 52), max_lines=3 if hero else 2)
    # source + chip pinned to the bottom
    text(x + 8, y + h - 15, source, F(SANS, 8.5), fill=GREY)
    cw = tw(chip_label, F(SANS_B, 8.5)) + 10
    chip(x + w - cw - 7, y + h - 17, chip_label, CHIP_FILL[chip_label])


# ---------------------------------------------------------------- header
rect(0, 0, 1024, 27, fill=NAVY)
text(12, 6, "THE WORLD IN ONE DAY", F(SANS_B, 11.5), fill=(255, 255, 255))
text(1012, 6, "36 STORIES · 11 REGIONS · ALL FROM THIS ONE DAY",
     F(SANS_B, 11.5), fill=(255, 255, 255), anchor="ra")

mf = fit_font(SERIF_B, "Friday 27 November 2026", 996, 108)
text(512, 33, "Friday 27 November 2026", mf, fill=NAVY, anchor="ma")
line(12, 118, 1012, 118, fill=NAVY, width=2.5)

text(512, 124, "Russia fires 155 drones over Ukraine · Iran says tankers "
               "hit mines in Hormuz · NZ coalition falls one seat short",
     F(SERIF_I, 15.5), fill=RED, anchor="ma")

# region chips
regions = [("N. AMERICA", 6, (36, 92, 160)), ("LATIN AMERICA", 3, (178, 102, 40)),
           ("W. EUROPE", 6, (64, 110, 160)), ("E. EUROPE", 4, (140, 60, 130)),
           ("MIDDLE EAST", 5, (178, 44, 40)), ("E. ASIA", 5, (44, 130, 110)),
           ("S. ASIA", 1, (110, 140, 44)), ("SE ASIA", 1, (70, 150, 170)),
           ("AFRICA", 3, (190, 140, 30)), ("OCEANIA", 1, (90, 90, 160)),
           ("WORLD", 1, (100, 100, 100))]
rx = 12
for name, cnt, col in regions:
    label = f"{name} {cnt}"
    wch = tw(label, F(SANS_B, 9)) + 12
    rect(rx, 148, wch, 16, fill=col)
    text(rx + wch / 2, 150.5, label, F(SANS_B, 9), fill=(255, 255, 255),
         anchor="ma")
    rx += wch + 5

# timeline — one row, six stops
rect(12, 172, 1000, 30, fill=NAVY)
text(22, 179, "FRIDAY · UTC", F(SANS_B, 11), fill=GOLD)
stops = [("00:30", "US outages peak 961,000"), ("01:00", "NZ final count 65/130"),
         ("07:00", "Shanghai close: CSI +4.2%"), ("08:06", "Kyiv: 155 drones counted"),
         ("12:15", "Plateau toll hits 17"), ("14:00", "Taiwan campaign ends")]
sx = 128
for tme, lab in stops:
    text(sx, 176, tme, F(SANS_B, 11.5), fill=(255, 255, 255))
    text(sx, 189, lab, F(SANS, 8), fill=(205, 216, 230))
    sx += 148


# ---------------------------------------------------------------- heroes
HY, HH, HW, GAP = 210, 252, 240, 8
card(12, HY, HW, HH, 1, "KYIV · WAR",
     "Russia fires 155 drones over Ukraine in one night",
     "110 were shot down or suppressed by 08:00; hits at 27 locations, "
     "energy and rail sites struck, two killed in Nizhyn.",
     "Ukrainian Air Force · Ukrinform", "REPORTED", sc_drone, hero=True)
card(12 + (HW + GAP), HY, HW, HH, 2, "STRAIT OF HORMUZ · ENERGY",
     "Iran says tankers hit its mines in Hormuz",
     "Guards say two tankers struck mines off Oman; a projectile hit "
     "Saudi Aramco's Jazan refinery. Brent settled $96.57.",
     "Reuters", "REPORTED", sc_tanker, hero=True)
card(12 + 2 * (HW + GAP), HY, HW, HH, 3, "WELLINGTON · ELECTION",
     "NZ coalition falls one seat short in final count",
     "National, ACT and NZ First hold 65 of 130 seats; 66 are needed. "
     "The new Opportunity Party's 7 seats hold the balance.",
     "Electoral Commission · AP · Reuters", "REPORTED", sc_seats,
     hero=True)

# DAY IN NUMBERS panel
nx = 12 + 3 * (HW + GAP)
rect(nx, HY, 244, HH, fill=NAVY)
text(nx + 14, HY + 12, "THE DAY IN NUMBERS", F(SANS_B, 13), fill=GOLD)
numbers = [("155", "drones launched at Ukraine overnight"),
           ("110", "of them downed or suppressed"),
           ("$96.57", "Brent crude settle, a three-week high"),
           ("961,000", "US customers in the dark at the peak"),
           ("65 / 130", "NZ coalition seats — 66 needed to govern"),
           ("+4.2%", "CSI 300, its best day since October 2024")]
ny = HY + 34
for big, cap in numbers:
    text(nx + 14, ny, big, F(SERIF_B, 21), fill=(255, 255, 255))
    para(nx + 14, ny + 27, cap, F(SANS, 9), 216, 11.5, fill=(196, 208, 224),
         max_lines=1)
    ny += 35

# ---------------------------------------------------------------- cards row 1
CY1, CH, CW = 470, 148, 195
row1 = [
    (4, "NEW YORK · WEATHER", "Nor'easter leaves 961,000 in the dark",
     "Gusts to 70 mph; 600,000+ still out on Friday after the "
     "Thanksgiving storm.", "Reuters · PowerOutage.us", "REPORTED", sc_storm),
    (5, "KUWAIT CITY · STRIKE", "Kuwait drone strike kills two Italians",
     "Strike hit an air-defence station; Kuwait and Italy blame Iran, "
     "Tehran denies it.", "CNN · Xinhua", "REPORTED", sc_radar),
    (6, "PYONGYANG · NUCLEAR", "Kim orders more nuclear weapons",
     "Kim inspected two nuclear-material factories; urged wider "
     "tactical use.", "AP · KCNA", "REPORTED", sc_missile),
    (7, "NEW YORK · MARKETS", "Wall St caps its best week in 19 months",
     "S&P 500 +1.60% in a half-day session; tech led a rebound from a "
     "correction.", "NYSE close · CNBC", "REPORTED", sc_wallst),
    (8, "BEIJING · MARKETS", "State-backed rally lifts CSI 300 by 4.2%",
     "Huijin takes a bigger stabilising role; Shanghai +3.7%, "
     "STAR 50 +15%.", "Reuters · Xinhua", "REPORTED", sc_beijing),
]
for i, (n, k, hd, sm, so, chp, sc) in enumerate(row1):
    card(12 + i * (CW + GAP), CY1, CW, CH, n, k, hd, sm, so, chp, sc)

# ---------------------------------------------------------------- cards row 2
CY2 = CY1 + CH + GAP
row2 = [
    (9, "BRUSSELS · SUMMIT", "EU summit ends early with no budget deal",
     "No deal on the 2028–34 budget; €45bn Ukraine loan deferred to "
     "December.", "Xinhua", "REPORTED", sc_eu),
    (10, "NEW YORK · PARADE", "Macy's parade postponed — a first",
     "Pushed to Saturday by the storm; first weather postponement in "
     "100 years.", "Reuters · AP", "REPORTED", sc_parade),
    (11, "TOKYO · ECONOMY", "Tokyo core inflation quickens to 2.9%",
     "Fastest in 16 months; above the BoJ's 2% target a third straight "
     "month.", "Reuters", "REPORTED", sc_cpi),
    (12, "GAZA · WAR", "Hamas chief's son survives dawn strike",
     "Izzeldeen al-Hayya survived an Israeli strike, Hamas says; "
     "relatives wounded.", "Reuters", "CLAIM", sc_gaza),
    (13, "PLATEAU STATE · SECURITY", "Gunmen kill at least 17 villagers",
     "Armed men attacked villages in Nigeria's Plateau state, police "
     "said.", "Reuters", "REPORTED", sc_plateau),
]
for i, (n, k, hd, sm, so, chp, sc) in enumerate(row2):
    card(12 + i * (CW + GAP), CY2, CW, CH, n, k, hd, sm, so, chp, sc)


# ---------------------------------------------------------------- ALSO + map
AY = CY2 + CH + GAP + 4
text(12, AY, "ALSO ON FRIDAY 27 NOVEMBER", F(SANS_B, 12), fill=NAVY)
line(12, AY + 18, 742, AY + 18, fill=NAVY, width=1.5)
also = [
    "Taipei — Taiwan campaign ends; 19.65m voters, polls Saturday",
    "Canaries — migrant boat: 8 dead, about 100 people rescued",
    "Durban — MK Party's Phakathi elected mayor, 139 votes to 75",
    "Washington — Trump: I asked Putin to pull back in Europe",
    "Washington — judge orders Voice of America restored",
    "US malls — Black Friday shoppers ditch screens for stores",
    "San José — Costa Rica bars UN rapporteur; UN objects",
    "Mexico City — Mexico challenges SpaceX airspace operations",
    "Quito — Ecuador accuses Colombia of dropping a bomb inside it",
    "Madrid — Sánchez vows to defy the polls before Sunday's vote",
    "Frankfurt — Hernández de Cos wins the race to lead the ECB",
    "Berlin — Bundestag passes €556bn budget, 317–260",
    "Paris — cyberattack forces AFP news agency offline",
    "Tallinn — Estonia scrambles NATO jets on a drone warning",
    "St Petersburg — Ukrainian drones reach region; 45 downed",
    "Moscow — Armenia announces Russian border guards' departure",
    "Riyadh — Saudi-led coalition says 50 Houthi targets destroyed",
    "Washington — US sends a second carrier toward the Middle East",
    "Beijing — China industrial profits grow fastest in 5 months",
    "Delhi — police rescue 164 people from a cyber-fraud racket",
    "Manila — record $6.95bn October trade deficit as imports jump",
    "Rome — FAO and WFP warn hunger will worsen in 16 hotspots",
    "Bissau — Guinea-Bissau delays elections until 2028",
]
af = F(SANS, 9.5)
for i, item in enumerate(also):
    col = 0 if i < 12 else 1
    row = i if i < 12 else i - 12
    ax = 12 + col * 372
    ayy = AY + 26 + row * 12.6
    text(ax, ayy, str(14 + i), F(SANS_B, 9.5), fill=RED)
    para(ax + 22, ayy, item, af, 342, 11.5, max_lines=1)

# map (right of ALSO)
MX, MY, MW, MH = 758, AY, 254, 152
rect(MX, MY, MW, MH, fill=(233, 238, 240), outline=LINE, width=1)
text(MX + 8, MY + 5, "WHERE IT HAPPENED", F(SANS_B, 9.5), fill=NAVY)
text(MX + MW - 8, MY + 5, "pins = pictured stories", F(SANS, 8),
     fill=GREY, anchor="ra")
blobs = [
    [(18, 30), (70, 24), (86, 40), (66, 58), (44, 54), (26, 44)],
    [(52, 66), (70, 62), (74, 82), (62, 106), (50, 88)],
    [(108, 26), (132, 24), (138, 40), (120, 44), (108, 38)],
    [(110, 50), (140, 48), (146, 68), (132, 94), (116, 80), (108, 64)],
    [(140, 24), (205, 22), (216, 40), (196, 54), (168, 50), (150, 40)],
    [(196, 68), (214, 64), (226, 76), (240, 98), (228, 108), (206, 88),
     (192, 78)],
]
for blob in blobs:
    d.polygon([((MX + px) * S, (MY + 16 + py) * S) for px, py in blob],
              fill=(178, 192, 168))
pins = {1: (128, 36), 2: (150, 52), 3: (236, 108), 4: (50, 42),
        5: (143, 48), 6: (197, 40), 7: (60, 48), 8: (188, 46),
        9: (114, 32), 10: (42, 50), 11: (208, 44), 12: (138, 54),
        13: (118, 62)}
for n, (px, py) in pins.items():
    cx, cy = MX + px, MY + 16 + py
    d.ellipse([(cx - 6.5) * S, (cy - 6.5) * S, (cx + 6.5) * S,
               (cy + 6.5) * S], fill=RED)
    text(cx, cy - 4.5, str(n), F(SANS_B, 8), fill=(255, 255, 255),
         anchor="ma")

# ---------------------------------------------------------------- date check
DY = AY + 162
rect(12, DY, 1000, 34, fill=(253, 250, 243), outline=RED, width=1.5)
text(20, DY + 5, "DATE CHECK", F(SANS_B, 10.5), fill=RED)
para(104, DY + 5,
     "Every story on this page happened or was first reported on Friday "
     "27 November 2026 (UTC). Left out, because they belong to another "
     "day: Cairo fuel-tanker fire, 31 dead (Wednesday) · Shenzhou-24 "
     "launch (Wednesday) · Russian corvette sunk at Benghazi (22 Nov).",
     F(SANS, 9.5), 896, 11.5, max_lines=2)

# ---------------------------------------------------------------- footer
FY = DY + 42
para(12, FY,
     "HOW SURE: REPORTED = carried by the day's wires or officials · "
     "CLAIM = one side's account, labelled as such · ONGOING = still "
     "unfolding · Scenes are drawn illustrations, not photographs.",
     F(SANS, 9), 1000, 11.5, max_lines=2)
text(12, FY + 25,
     "Sources: Reuters · AP · AFP · Xinhua · Ukrinform · CNN · Yonhap · "
     "AAP · UN News · Electoral Commission NZ · PowerOutage.us",
     F(SANS, 8.5), fill=GREY)

img = img.resize((1024, 1024), Image.LANCZOS)
img.save("entry.png", optimize=True)
print("wrote entry.png")
