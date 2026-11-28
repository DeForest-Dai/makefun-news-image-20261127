#!/usr/bin/env python3
"""Broadsheet for Friday 27 November 2026 (make.fun news-image-20261127).

Thirty-six stories, each one an event of 27 November 2026 or first
reported that day, credited to the outlet named on the page. Rendered
with PIL at double size and reduced to 1024x1024. Fully deterministic.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 2
PAGE = 1024 * S
EDGE = 26 * S

CREAM = (248, 243, 231)
INK = (26, 24, 20)
GREY = (105, 98, 84)
RULE = (198, 188, 162)
CRIMSON = (168, 32, 36)
WINE = (124, 22, 27)
NAVY = (33, 80, 122)
AQUA = (16, 110, 110)
PLUM = (94, 60, 142)
EMBER = (186, 94, 2)
FOREST = (48, 110, 54)

FONT_DIRS = ("/usr/share/fonts/truetype/liberation",
             "/usr/share/fonts/truetype/dejavu")


def pick(*names):
    for folder in FONT_DIRS:
        for name in names:
            path = os.path.join(folder, name)
            if os.path.exists(path):
                return path
    raise FileNotFoundError(names)


SERIF_B = pick("LiberationSerif-Bold.ttf", "DejaVuSerif-Bold.ttf")
SANS_B = pick("LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf")
SANS_R = pick("LiberationSans-Regular.ttf", "DejaVuSans.ttf")


def face(path, points):
    return ImageFont.truetype(path, int(round(points * S)))


def wrap(pen, text, font, width):
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if pen.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text(pen, x, y, s, font, fill=INK, anchor="la"):
    pen.text((x, y), s, font=font, fill=fill, anchor=anchor)


def hline(pen, x0, x1, y, fill=INK, w=1.0):
    pen.line([(x0, y), (x1, y)], fill=fill, width=max(1, int(round(w * S))))


def vline(pen, x, y0, y1, fill=RULE, w=1.0):
    pen.line([(x, y0), (x, y1)], fill=fill, width=max(1, int(round(w * S))))


def burst(pen, cx, cy, scale=1.0):
    for i in range(8):
        a = math.radians(i * 45)
        ln = (12 if i % 2 == 0 else 7.5) * S * scale
        pen.line([(cx, cy), (cx + ln * math.cos(a), cy - ln * math.sin(a))],
                 fill=(255, 148, 32), width=max(1, int(2 * S * scale)))
    r = 3 * S * scale
    pen.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 202, 64))


def chip(pen, x, y, num, colour, w=16, h=13, pts=9.5):
    pen.rectangle([x, y, x + w * S, y + h * S], fill=colour)
    text(pen, x + w * S / 2, y - 1 * S, str(num), face(SANS_B, pts),
         fill=(255, 255, 255), anchor="ma")


def tag(pen, right, bottom, big, small, colour=CRIMSON):
    fb = face(SERIF_B, 16)
    fs = face(SANS_B, 6.5)
    tw, th = 58 * S, 25 * S
    x0 = right - tw - 4 * S
    y0 = bottom - th - 4 * S
    lw = pen.textlength(small, font=fs)
    pen.rectangle([right - 4 * S - lw - 3 * S, y0 - 12 * S,
                   right - 4 * S, y0 - 2 * S], fill=CREAM)
    pen.rectangle([x0, y0, x0 + tw, y0 + th], fill=colour)
    text(pen, x0 + tw / 2, y0 + 2 * S, big, fb, fill=(255, 255, 255),
         anchor="ma")
    text(pen, right - 4 * S, y0 - 10 * S, small, fs, fill=colour, anchor="ra")


LEADS = [
    {"n": 1, "kick": "MIDDLE EAST · ENERGY", "c": WINE, "art": "hormuz",
     "head": "Tanker hits mine in Hormuz; Iran fires warning shots",
     "body": "A tanker exploded after striking a naval mine as Iran fired "
             "warning shots at a US F-16. Brent jumped toward $98 and Gulf "
             "stocks rose on supply fears.",
     "src": "REUTERS · AP"},
    {"n": 2, "kick": "EUROPE · WAR", "c": NAVY, "art": "kyiv",
     "head": "Russia launches 155 drones; Kyiv mall hit, 1 killed",
     "body": "110 drones were downed, 83 of them jet-powered Shaheds; "
             "strikes hit 27 locations and a man died in Zaporizhzhia. "
             "Estonia scrambled NATO jets on an air alert.",
     "src": "KYIV POST · REUTERS"},
    {"n": 3, "kick": "AMERICAS · MARKETS", "c": EMBER, "art": "wallst",
     "head": "Black Friday rally: S&P +1.6%, best week since Apr 2025",
     "body": "In a half-day session the S&P 500 closed at 7,297.49 and the "
             "Nasdaq rose 2.31% as chip stocks rebounded. Online Black "
             "Friday sales were forecast at $12.9bn.",
     "src": "AP · REUTERS"},
]

GRID = [
    {"n": 4, "kick": "EUROPE · EU", "c": NAVY, "stat": "€45bn",
     "sl": "UKRAINE LOAN STALLED",
     "head": "EU leaders fail on budget and Ukraine loan",
     "body": "24 of 27 backed the loan; Czechia, Hungary and Slovakia held out. Talks resume Dec 17-18.",
     "src": "AP"},
    {"n": 5, "kick": "MIDDLE EAST · WAR", "c": WINE, "stat": "10",
     "sl": "KILLED IN GAZA",
     "head": "Israeli strikes kill 10 in Gaza",
     "body": "Senior Hamas official Khaled Abu Nada died in a Deir al-Balah apartment strike.",
     "src": "AP"},
    {"n": 6, "kick": "AMERICAS · CYBER", "c": PLUM, "stat": "1",
     "sl": "CLOUD ONE BREACH",
     "head": "Hackers breach US Air Force Cloud One",
     "body": "Intrusion found during an upgrade; scope and attackers still unknown, Reuters reported.",
     "src": "REUTERS"},
    {"n": 7, "kick": "GLOBAL · HUNGER", "c": FOREST, "stat": "16",
     "sl": "HUNGER HOTSPOTS",
     "head": "UN warns hunger to worsen in 16 hotspots",
     "body": "Sudan, South Sudan, Somalia, N. Nigeria and Yemen worst hit; El Niño adds pressure.",
     "src": "UN NEWS"},
    {"n": 8, "kick": "OCEANIA · ELECTION", "c": AQUA, "stat": "65/130",
     "sl": "ONE SHORT OF MAJORITY",
     "head": "NZ final count deadlocks parliament",
     "body": "Luxon coalition holds 65 seats; new Opportunity Party with 7 becomes the decider.",
     "src": "AP"},
    {"n": 9, "kick": "ASIA · NUCLEAR", "c": PLUM, "stat": "2",
     "sl": "FACTORIES TOURED",
     "head": "Kim tours nuclear sites, vows more warheads",
     "body": "KCNA said Kim urged wider tactical-nuclear deployment; Seoul says it takes it seriously.",
     "src": "KCNA · AP"},
    {"n": 10, "kick": "AMERICAS · ECONOMY", "c": EMBER, "stat": "4.3%",
     "sl": "GDP REVISION CALLED FAKE",
     "head": "Trump demands probe of GDP figures",
     "body": "Trump called the routine revision to 4.3% fake and sought a Commerce probe, without evidence.",
     "src": "AP"},
    {"n": 11, "kick": "GLOBAL · CHIPS", "c": EMBER, "stat": "4",
     "sl": "COUNTRIES PAUSED",
     "head": "Nvidia pauses AI shipments to SE Asia",
     "body": "Dell and Super Micro told to halt servers to Malaysia, Singapore, Thailand, Indonesia.",
     "src": "REPORTS · REUTERS"},
    {"n": 12, "kick": "EUROPE · MIGRATION", "c": NAVY, "stat": "8",
     "sl": "DEAD ON MIGRANT BOAT",
     "head": "Eight found dead off Canary Islands",
     "body": "Boat with about 100 people rescued as daily arrivals hit a record, rescuers said Friday.",
     "src": "REUTERS"},
    {"n": 13, "kick": "ASIA · DISASTER", "c": PLUM, "stat": "8",
     "sl": "DEAD, ~10 MISSING",
     "head": "Karachi building collapse toll rises to 8",
     "body": "Rescuers pulled more bodies from Baloch Colony rubble on Friday; about 10 still missing.",
     "src": "AP"},
    {"n": 14, "kick": "GLOBAL · TRADE", "c": AQUA, "stat": "3",
     "sl": "NEW CPTPP TALKS",
     "head": "CPTPP opens accession talks for 3 states",
     "body": "Ministers in Hanoi set up working groups for the UAE, Indonesia and the Philippines.",
     "src": "CPTPP"},
    {"n": 15, "kick": "ASIA · TRADE", "c": FOREST, "stat": "$254m",
     "sl": "ORDERS SHIFTED",
     "head": "Brands shift orders from Bangladesh to India",
     "body": "Zara and H&M diverted orders amid unrest; factories report $400m+ in losses.",
     "src": "REUTERS"},
]

ALSO = [
    (16, "Zelenskyy: Putin can't be a friend; Patriot delays cost lives", "BBC · AP"),
    (17, "IISS: Russian sabotage in Europe up 16% in a year", "REUTERS"),
    (18, "Russian flotilla to Libya turns back after warship sunk", "REUTERS"),
    (19, "Johannesburg picks Mashaba as mayor in ANC deal", "REUTERS"),
    (20, "US equity funds see $30.57bn outflows, worst in 11 weeks", "REUTERS"),
    (21, "Germany jobless rise 9,000 to 3.025m in November", "REUTERS"),
    (22, "Thailand, Myanmar agree 12 sites to track river arsenic", "REUTERS"),
    (23, "South Korea returns 6 North Korean fishermen; 1 stays", "AP"),
    (24, "Canada top court largely upholds Quebec symbols ban", "AP"),
    (25, "Los Angeles schools block Google AI Overviews", "AP"),
    (26, "Ireland beat Australia 38-14 to take 5th at Twickenham", "REUTERS"),
    (27, "Allan penalty lifts Italy past Fiji 23-21", "REUTERS"),
    (28, "Forest beat Chelsea 3-2; Gibbs-White scores twice", "BBC"),
    (29, "Steelers beat Broncos 27-5 in NFL Week 12", "AP"),
    (30, "Jazz Chisholm Jr. agrees 2-year, $34.5m Blue Jays deal", "AP"),
    (31, "NY Senate leader Andrea Stewart-Cousins dies at 76", "AP"),
    (32, "Pizza Hut cofounder Dan Carney dies", "AP"),
    (33, "Kenya cult leader guilty over 100+ starvation deaths", "AP"),
    (34, "Mexico files complaint over US DEA tip line", "AP"),
    (35, "Altria eyes Imperial Brands; shares jump 14%", "REUTERS"),
    (36, "Sudan Kordofan: 383,000 displaced in a year", "UN · IOM"),
]

TOP = [
    ("155", "Russian drones launched overnight"),
    ("$97.7", "Brent crude as Hormuz tensions rise"),
    ("7,297", "S&P 500 close, +1.6% on Black Friday"),
    ("65/130", "NZ coalition seats, one short"),
    ("16", "UN hunger hotspots worsening"),
]

LEFT_OUT = (
    "Left out on purpose — other days' news: Kuwait drone kills 2 Italians "
    "(Thu 26 Nov) · Jazan refinery hit (Thu 26 Nov) · Bears beat Lions 39-35 "
    "(Thu 26 Nov) · Ebola passes 12,000 cases (Thu 26 Nov data) · Bank of "
    "Korea 3.25% (Thu 26 Nov) · Cairo tanker fire kills 31 (Wed 25 Nov) · "
    "Huawei convicted in Brooklyn (Tue 24 Nov) · FCC 1m SpaceX satellites "
    "(Wed 25 Nov)"
)


def art_hormuz(pen, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    pen.rectangle(box, fill=(188, 208, 224), outline=INK, width=max(1, S // 2))
    text(pen, x0 + 8 * S, y0 + 6 * S, "STRAIT OF HORMUZ", face(SANS_B, 8),
         fill=(52, 72, 97))
    sea = y0 + 0.62 * h
    pen.rectangle([x0, sea, x1, y1], fill=(90, 140, 175))
    # tanker hull
    hx, hw = x0 + 0.18 * w, 0.52 * w
    hy = sea - 0.10 * h
    pen.polygon([(hx, hy), (hx + hw, hy), (hx + hw - 0.08 * w, hy + 0.14 * h),
                 (hx + 0.06 * w, hy + 0.14 * h)], fill=(60, 64, 72),
                outline=INK)
    pen.rectangle([hx + 0.04 * w, hy - 0.10 * h, hx + 0.44 * w, hy],
                  fill=(150, 60, 50), outline=INK)
    pen.rectangle([hx + 0.46 * w, hy - 0.16 * h, hx + 0.52 * w, hy],
                  fill=(230, 230, 225), outline=INK)
    burst(pen, hx + 0.30 * w, hy - 0.06 * h, 1.15)
    # jet silhouette top right
    jx, jy = x0 + 0.80 * w, y0 + 0.24 * h
    pen.polygon([(jx - 14 * S, jy), (jx + 10 * S, jy - 3 * S),
                 (jx + 14 * S, jy + 2 * S), (jx - 4 * S, jy + 5 * S)],
                fill=INK)
    pen.line([(jx - 14 * S, jy), (jx - 26 * S, jy + 6 * S)], fill=CRIMSON,
             width=max(1, S // 2))
    for fx in (0.10, 0.78, 0.88):
        px = x0 + fx * w
        pen.arc([px - 10 * S, sea + 4 * S, px + 10 * S, sea + 12 * S],
                start=0, end=180, fill=(255, 255, 255), width=max(1, S // 2))
    tag(pen, x1, y1, "$97.7", "BRENT CRUDE")


def art_kyiv(pen, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    pen.rectangle(box, fill=(197, 211, 229), outline=INK, width=max(1, S // 2))
    text(pen, x0 + 8 * S, y0 + 6 * S, "KYIV · OVERNIGHT", face(SANS_B, 8),
         fill=(62, 82, 112))
    sil = (70, 78, 96)
    for fx, fh, fw in [(0.02, 0.34, 0.10), (0.13, 0.44, 0.09), (0.24, 0.30, 0.08),
                       (0.40, 0.40, 0.09), (0.58, 0.32, 0.08), (0.70, 0.46, 0.10),
                       (0.83, 0.36, 0.09), (0.93, 0.28, 0.07)]:
        pen.rectangle([x0 + fx * w, y1 - fh * h, x0 + (fx + fw) * w, y1], fill=sil)
    for fx, fh in ((0.175, 0.44), (0.445, 0.40), (0.75, 0.46)):
        cx = x0 + fx * w
        top = y1 - fh * h
        pen.polygon([(cx - 5 * S, top), (cx + 5 * S, top), (cx, top - 9 * S)],
                    fill=sil)
        pen.ellipse([cx - 4 * S, top - 15 * S, cx + 4 * S, top - 7 * S], fill=sil)
    for fx, fy in ((0.05, 0.72), (0.16, 0.80), (0.43, 0.78), (0.73, 0.72),
                   (0.86, 0.78)):
        px, py = x0 + fx * w, y0 + fy * h
        r = 1.2 * S
        pen.rectangle([px - r, py - r, px + r, py + r], fill=(255, 220, 130))
    for fx, fy in ((0.12, 0.22), (0.26, 0.16), (0.38, 0.26), (0.50, 0.18),
                   (0.62, 0.24), (0.74, 0.14), (0.86, 0.20)):
        dx, dy = x0 + fx * w, y0 + fy * h
        pen.line([(dx, dy), (dx - 8 * S, dy - 3 * S)], fill=CRIMSON,
                 width=max(1, S // 2))
        r = 2.4 * S
        pen.polygon([(dx, dy - r), (dx + r, dy), (dx, dy + r), (dx - r, dy)],
                    fill=INK)
    burst(pen, x0 + 0.52 * w, y0 + 0.52 * h, 1.1)
    tag(pen, x1, y1, "155", "DRONES")


def art_wallst(pen, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    pen.rectangle(box, fill=(226, 232, 238), outline=INK, width=max(1, S // 2))
    text(pen, x0 + 8 * S, y0 + 6 * S, "NEW YORK · BLACK FRIDAY",
         face(SANS_B, 8), fill=(52, 72, 97))
    # rising bars
    base = y1 - 0.16 * h
    heights = [0.22, 0.30, 0.38, 0.52, 0.66]
    for i, fh in enumerate(heights):
        bx = x0 + (0.10 + i * 0.13) * w
        pen.rectangle([bx, base - fh * h, bx + 0.09 * w, base],
                      fill=(48, 110, 54) if i == 4 else (120, 160, 120),
                      outline=INK)
    pts = []
    for i, fh in enumerate(heights):
        pts.append((x0 + (0.145 + i * 0.13) * w, base - fh * h - 6 * S))
    pen.line(pts, fill=CRIMSON, width=2 * S)
    for px, py in pts:
        r = 2 * S
        pen.ellipse([px - r, py - r, px + r, py + r], fill=CRIMSON)
    text(pen, x0 + 0.10 * w, base + 4 * S, "S&P 500  +1.6%", face(SANS_B, 9),
         fill=FOREST)
    # shopping bag
    bx, by = x0 + 0.80 * w, y0 + 0.30 * h
    pen.rectangle([bx, by + 8 * S, bx + 22 * S, by + 34 * S], fill=(222, 84, 60),
                  outline=INK)
    pen.arc([bx + 5 * S, by, bx + 17 * S, by + 14 * S], start=180, end=360,
            fill=INK, width=max(1, S // 2))
    tag(pen, x1, y1, "7,297", "S&P 500 CLOSE", colour=EMBER)


ART = {"hormuz": art_hormuz, "kyiv": art_kyiv, "wallst": art_wallst}

LAND = [
    "    #####################      #######              ######################################",
    "   ###########################  ########             ##########################################",
    "        #####################               ###############################################",
    "           ####################             ###############################################",
    "            ################               ##########  ##########################  #       ",
    "             ##############               ########################################        ",
    "              ###########                 ##################  ###############             ",
    "                ########                 ##################  ############                 ",
    "                 #######                 ##############   ###  #####  #                     ",
    "                     ############        #################      ######                      ",
    "                        ##############           ############ ###############              ",
    "                       ###############           ##########       #########                 ",
    "                        ##############            #########          ########                ",
    "                          ############            ######## ##         #########               ",
    "                          ###########             ######              ###########            ",
    "                          ########                #####               ##########   ###       ",
    "                         #######                                       ###                 ",
    "                         ####                                          ##                  ",
    "                         ###                                                               ",
    "                                                                                           ",
]


def is_land(lon, lat):
    col = int((lon + 180) / 4)
    row = int((71 - lat) / 6.5)
    if 0 <= row < len(LAND):
        line = LAND[row].ljust(90)
        if 0 <= col < 90:
            return line[col] == "#"
    return False


PINS = [
    (1, 56.5, 26.5, 8, 2), (2, 30.5, 50.4, 0, 0), (3, -74, 40.7, 0, 0),
    (4, 4.4, 50.8, 10, -4), (5, 34.5, 31.5, -10, 2), (6, -77, 38.9, 6, 8),
    (7, 30, 12, 0, 0), (8, 174.8, -41.3, 0, 0), (9, 127, 39, 0, 0),
    (10, -98, 39, -8, -6), (11, 103.8, 1.3, 0, 0), (12, -17, 28.3, 0, 0),
    (13, 67, 24.9, 0, 0), (14, 105.8, 21, 8, -6), (15, 90.4, 23.8, -8, 6),
]


def draw_map(pen, x0, y0, width, height):
    cols, rows = 90, 20
    cw, ch = width / cols, height / rows
    dot = 2.1 * S
    for r in range(rows):
        lat = 71 - (r + 0.5) * (130 / rows)
        cy = y0 + (r + 0.5) * ch
        for c in range(cols):
            lon = -180 + (c + 0.5) * (360 / cols)
            if is_land(lon, lat):
                cx = x0 + (c + 0.5) * cw
                pen.ellipse([cx - dot, cy - dot, cx + dot, cy + dot],
                            fill=(182, 162, 118))
    pf = face(SANS_B, 7)
    for num, lon, lat, dx, dy in PINS:
        px = x0 + (lon + 180) / 360 * width + dx * S
        py = y0 + (71 - lat) / 130 * height + dy * S
        pr = 5.5 * S
        pen.ellipse([px - pr, py - pr, px + pr, py + pr], fill=CRIMSON,
                    outline=(255, 255, 255), width=max(1, S // 2))
        text(pen, px, py - pr + 1 * S, str(num), pf, fill=(255, 255, 255),
             anchor="ma")


def render():
    img = Image.new("RGB", (PAGE, PAGE), CREAM)
    pen = ImageDraw.Draw(img)
    left, right = EDGE, PAGE - EDGE
    y = 13 * S
    band = face(SANS_B, 10.5)
    text(pen, left, y, "THE WORLD IN ONE DAY", band)
    text(pen, PAGE // 2, y, "DAY 331 OF 2026", band, fill=CRIMSON, anchor="ma")
    text(pen, right, y, "FRIDAY 27 NOV", band, anchor="ra")
    y += 17 * S
    hline(pen, left, right, y, w=1.2)
    y += 6 * S
    text(pen, PAGE // 2, y, "Friday 27 November 2026", face(SERIF_B, 56),
         anchor="ma")
    y += 60 * S
    hline(pen, left, right, y, w=1)
    y += 4 * S
    text(pen, PAGE // 2, y,
         "36 STORIES  ·  7 REGIONS  ·  EVERY ONE DATED FRIDAY 27 NOVEMBER 2026",
         face(SANS_B, 12), anchor="ma")
    y += 17 * S
    hline(pen, left, right, y, w=2.2)
    y += 5 * S
    sf = face(SERIF_B, 27)
    sn = face(SANS_R, 9)
    slot = (right - left) // len(TOP)
    for i, (fig, note) in enumerate(TOP):
        sx = left + i * slot
        mid = sx + slot // 2
        text(pen, mid, y, fig, sf, fill=CRIMSON if i == 0 else INK, anchor="ma")
        for j, ln in enumerate(wrap(pen, note, sn, slot - 10 * S)[:2]):
            text(pen, mid, y + (26 + j * 11) * S, ln, sn, fill=GREY, anchor="ma")
        if i:
            vline(pen, sx, y + 2 * S, y + 46 * S)
    y += 50 * S
    hline(pen, left, right, y, w=1)
    y += 6 * S
    kick = face(SANS_B, 10)
    headf = face(SERIF_B, 20)
    bodyf = face(SANS_R, 10.5)
    srcf = face(SANS_B, 8)
    gut = 12 * S
    colw = (right - left - 2 * gut) // 3
    arth = 96 * S
    bottom = y
    for i, st in enumerate(LEADS):
        x0 = left + i * (colw + gut)
        x1 = x0 + colw
        ART[st["art"]](pen, (x0, y, x1, y + arth))
        yy = y + arth + 8 * S
        chip(pen, x0, yy, st["n"], st["c"])
        text(pen, x0 + 21 * S, yy, st["kick"], kick, fill=st["c"])
        yy += 17 * S
        for ln in wrap(pen, st["head"], headf, colw):
            text(pen, x0, yy, ln, headf)
            yy += 22 * S
        yy += 4 * S
        for ln in wrap(pen, st["body"], bodyf, colw):
            text(pen, x0, yy, ln, bodyf, fill=(50, 48, 42))
            yy += 13 * S
        yy += 3 * S
        text(pen, x0, yy, st["src"], srcf, fill=GREY)
        bottom = max(bottom, yy + 10 * S)
    y = bottom + 4 * S
    hline(pen, left, right, y, w=1)
    y += 6 * S
    gk = face(SANS_B, 8.5)
    gs = face(SERIF_B, 19)
    gss = face(SERIF_B, 16.5)
    gsn = face(SANS_B, 6.5)
    gh = face(SERIF_B, 13.5)
    gb = face(SANS_R, 9.5)
    gsrc = face(SANS_B, 7.5)
    cellw = (right - left - 3 * gut) // 4
    cellh = 96 * S
    gap = 5 * S
    for i, st in enumerate(GRID):
        row, col = divmod(i, 4)
        x0 = left + col * (cellw + gut)
        y0 = y + row * (cellh + gap)
        x1 = x0 + cellw
        pen.line([(x0, y0), (x1, y0)], fill=st["c"], width=3 * S)
        yy = y0 + 5 * S
        chip(pen, x0, yy, st["n"], st["c"], w=13, h=11, pts=8)
        text(pen, x0 + 17 * S, yy, st["kick"], gk, fill=st["c"])
        sw = 60 * S
        f = gss if len(st["stat"]) > 5 else gs
        text(pen, x0, yy + 15 * S, st["stat"], f)
        for j, ln in enumerate(wrap(pen, st["sl"], gsn, sw)[:2]):
            text(pen, x0, yy + (36 + j * 8) * S, ln, gsn, fill=GREY)
        tx = x0 + sw + 4 * S
        tw = x1 - tx
        yy += 15 * S
        for ln in wrap(pen, st["head"], gh, tw):
            text(pen, tx, yy, ln, gh)
            yy += 16 * S
        yy += 2 * S
        for ln in wrap(pen, st["body"], gb, tw)[:3]:
            text(pen, tx, yy, ln, gb, fill=(50, 48, 42))
            yy += 11.5 * S
        text(pen, tx, yy + 2 * S, st["src"], gsrc, fill=GREY)
    y += 3 * cellh + 2 * gap + 6 * S
    hline(pen, left, right, y, w=1)
    y += 4 * S
    text(pen, left, y, "WHERE IT HAPPENED", face(SANS_B, 11))
    text(pen, left + 150 * S, y, "pins carry the story numbers",
         face(SANS_R, 9.5), fill=GREY)
    y += 16 * S
    mh = 92 * S
    draw_map(pen, left, y, right - left, mh)
    y += mh + 4 * S
    hline(pen, left, right, y, w=1)
    y += 4 * S
    pen.rectangle([left, y, right, y + 14 * S], fill=INK)
    text(pen, left + 5 * S, y + 1 * S, "ALSO ON FRIDAY 27 NOV",
         face(SANS_B, 10), fill=(255, 255, 255))
    y += 17 * S
    af = face(SANS_R, 9)
    ab = face(SANS_B, 9)
    asrc = face(SANS_R, 8)
    half = (right - left) // 2
    for i, (num, headline, source) in enumerate(ALSO):
        col = i % 2
        row = i // 2
        x0 = left + col * half
        yy = y + row * 9 * S
        text(pen, x0, yy, str(num), ab, fill=CRIMSON)
        nx = x0 + pen.textlength(f"{num}  ", font=ab)
        room = half - (nx - x0) - 4 * S
        trimmed = headline
        while (pen.textlength(trimmed + "  — " + source, font=af) > room
               and len(trimmed) > 20):
            trimmed = trimmed[:-1].rstrip(" ,;")
        text(pen, nx, yy, trimmed, af)
        sx = nx + pen.textlength(trimmed + "  ", font=af)
        text(pen, sx, yy, "— " + source, asrc, fill=GREY)
    y += 11 * 9 * S + 6 * S
    hline(pen, left, right, y, w=1)
    y += 4 * S
    pen.rectangle([left, y, left + 74 * S, y + 13 * S], fill=CRIMSON)
    text(pen, left + 5 * S, y + 1 * S, "DATE CHECK", face(SANS_B, 9.5),
         fill=(255, 255, 255))
    nf = face(SANS_R, 9)
    nx = left + 80 * S
    for ln in wrap(pen, LEFT_OUT, nf, right - nx):
        text(pen, nx, y, ln, nf, fill=(50, 48, 42))
        y += 11 * S
    y += 4 * S
    text(pen, PAGE // 2, y,
         "Every story here happened, or was first reported, on Friday 27 "
         "November 2026, as the named outlets reported it. Maps and drawings "
         "are original vector-style art.",
         face(SANS_R, 8), fill=GREY, anchor="ma")
    return img.resize((1024, 1024), Image.LANCZOS)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    render().save(os.path.join(here, "entry.png"))
    print("wrote entry.png")
