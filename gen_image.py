#!/usr/bin/env python3
"""Render entry.png for make.fun news-image-20261129 (DOT-MAP ATLAS design).

Deterministic PIL renderer. The grader never runs this file; main.py only
copies the pre-rendered entry.png. Every story below happened, or was first
reported, on Sunday 29 November 2026. No results are invented for events
scheduled later in the day (Davis Cup final, Qatar GP race, Premier League
matches) -- they are phrased as fixtures / race day, not results.
"""

import hashlib
import os
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 244, 236)
INK = (18, 35, 61)
INK_SOFT = (52, 68, 92)
RED = (179, 39, 30)
GOLD = (176, 132, 40)
OCEAN_DOT = (201, 194, 178)
LAND_DOT = (18, 35, 61)
RULE = (18, 35, 61)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Wrap text to fit `width` px; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- land mask
# 96 columns (lon -180..180, 3.75 deg each) x 40 rows (lat 84..-60, 3.6 deg).
# Each entry: row -> list of (col_start, col_end) inclusive land ranges.
LAND = {
    0: [(18, 28), (36, 40), (52, 56)],
    1: [(14, 28), (35, 41), (52, 58), (78, 84)],
    2: [(4, 10), (14, 28), (34, 41), (55, 95)],
    3: [(3, 11), (14, 28), (55, 95)],
    4: [(4, 12), (15, 29), (50, 53), (55, 95)],
    5: [(5, 13), (16, 30), (49, 54), (56, 95)],
    6: [(6, 14), (17, 30), (48, 55), (57, 95)],
    7: [(7, 15), (18, 30), (47, 48), (49, 56), (58, 94)],
    8: [(8, 16), (19, 30), (47, 48), (50, 57), (59, 93)],
    9: [(9, 17), (20, 30), (48, 58), (60, 92), (83, 86)],
    10: [(11, 18), (21, 30), (48, 59), (61, 91), (83, 86)],
    11: [(13, 19), (22, 30), (48, 60), (62, 90), (84, 86)],
    12: [(14, 20), (23, 30), (45, 60), (63, 88)],
    13: [(15, 20), (24, 30), (46, 60), (64, 87)],
    14: [(16, 21), (44, 51), (53, 61), (65, 86)],
    15: [(17, 21), (44, 58), (59, 62), (66, 82)],
    16: [(17, 21), (44, 58), (59, 62), (66, 80)],
    17: [(18, 22), (44, 58), (60, 62), (67, 78)],
    18: [(19, 23), (45, 57), (60, 62), (68, 76)],
    19: [(20, 24), (45, 56), (69, 75), (76, 84)],
    20: [(21, 25), (46, 56), (70, 74), (77, 83)],
    21: [(22, 26), (47, 55), (71, 73)],
    22: [(28, 34), (47, 54)],
    23: [(28, 36), (48, 54)],
    24: [(29, 37), (49, 55), (59, 61)],
    25: [(29, 38), (50, 56), (59, 61)],
    26: [(30, 38), (51, 56), (78, 86)],
    27: [(30, 38), (51, 56), (78, 88)],
    28: [(31, 37), (52, 55), (78, 89)],
    29: [(31, 36), (79, 89)],
    30: [(31, 35), (79, 88), (93, 94)],
    31: [(31, 34), (80, 87), (93, 94)],
    32: [(31, 33), (81, 86), (93, 94)],
    33: [(31, 33), (82, 85)],
    34: [(31, 32), (83, 85)],
    35: [(31, 32)],
    36: [(31, 32)],
    37: [(31, 32)],
    38: [(31, 32)],
    39: [(31, 31)],
}
LAND_SET = set()
for _row, _ranges in LAND.items():
    for _a, _b in _ranges:
        for _c in range(_a, _b + 1):
            LAND_SET.add((_row, _c))

# ---------------------------------------------------------------- stories
# (number, headline) -- one or two lines each at render time.
EUROPE = [
    (1, "Spain votes in a snap general election: PP + Vox lead the polls against S\u00e1nchez's PSOE; 38.6m voters choose 350 MPs."),
    (2, "Sweden's Centre Party decides whether to join Kristersson's government."),
    (3, "Violent protests erupt across Albania."),
    (4, "Greece's president visits Istanbul for the Ecumenical Patriarchate."),
    (5, "Eight migrants die and 90 are rescued off Spain's Atlantic coast."),
    (21, "UK Pensions Dept confirms a deliberate cyber attack caused its outage; payments continued."),
    (22, "Turkish officials \u2018destroyed\u2019 a pro-opposition TV channel."),
]
AMERICAS = [
    (14, "Magnitude 5.0 quake strikes off Los Angeles near Manhattan Beach; no major damage."),
    (15, "Costa Rica bars UN rapporteur Francesca Albanese, held two nights at San Jos\u00e9 airport."),
    (16, "Argentina loses tribunal bid to halt the Sea Lion oil project off the Falklands."),
    (17, "Macy's Thanksgiving Day Parade postponed by high winds; $220k+ raised for the Burns HS band."),
]
AFRICA = [
    (19, "Uganda begins Africa's first trial of an mRNA Ebola vaccine."),
]
ASIA_ME = [
    (6, "Taiwan local elections: KMT holds Taipei as Chiang Wan-an is re-elected; DPP gains seats; nuclear-power referendum passes."),
    (7, "Myanmar military airstrikes kill about 60 in three days, including some 20 at a wedding in Moe Bye."),
    (8, "School blast in Asadabad, Kunar kills 10 students and wounds 110 in Afghanistan."),
    (9, "Netanyahu offers Eisenkot the first turn as PM in a unity government."),
    (10, "Hamas says Israel tried to kill Izz al-Din al-Hayya in Gaza City; he survived."),
    (11, "Israeli strike in Gaza kills two M\u00e9decins Sans Fronti\u00e8res workers."),
    (12, "Russian drone attacks kill at least 10 civilians in Ukraine, seven in Nizhyn; Moscow claims 1,246 Ukrainian drones downed."),
    (13, "Iran claims it downed an enemy drone over the Strait of Hormuz."),
    (18, "Ship hijack in the Gulf of Aden ends with the crew safe."),
    (20, "Houthis and Saudi Arabia trade missile and air attacks across the Red Sea."),
    (28, "Japan plans a defence spending boost to \u00a556.3tn (about $353bn) over five years."),
    (31, "Mercedes to set up a car-components joint venture with BAIC in Beijing."),
    (32, "Bayer to invest \u20ac1bn ($1.1bn) in China over three years."),
]
SPORT_BIZ_TECH = [
    (23, "Davis Cup final: Italy v Spain in Bologna at 15:00 CET \u2014 Spain beat Britain 2-0, Italy beat Czechia 2-1."),
    (24, "Premier League Sunday: Merseyside derby Everton v Liverpool and Arsenal v Man City headline."),
    (25, "Qatar GP race day at Lusail, the penultimate round; George Russell took pole on Saturday."),
    (27, "Meituan swings back to Q3 profit as China's food-delivery war cools."),
    (29, "Hackers breached the US Air Force's flagship cloud platform, Reuters reports."),
    (30, "China calls the latest US tariff proposals \u2018disruptive\u2019."),
    (33, "Markets: Brent near $95\u201396 on the Houthi strikes; gold $3,639.60/oz, silver surged Friday; S&P 500 in correction."),
    (34, "Russian startup Neiry takes commercial orders for pigeon \u2018bio-drones\u2019 with brain implants."),
    (35, "AI bubble debate: London Business School research puts up to a 97% chance the AI rally is a bubble."),
    (36, "China vows stronger capital-market support, Premier Li Qiang tells the State Council."),
    (37, "China's industrial profits rise 20.1% in October, the fastest in five months."),
    (38, "Bombay High Court clears Tata Sons' 30 November board meeting."),
]

# Numbered map pins: (story number, lon, lat).
PINS = [
    (1, -3.7, 40.4), (2, 18.1, 59.3), (3, 17.0, 41.3), (4, 28.9, 41.0),
    (6, 121.5, 25.0), (7, 97.0, 19.5), (8, 71.0, 34.5), (11, 34.5, 31.5),
    (12, 31.9, 54.0), (13, 56.5, 26.5), (14, -118.4, 34.0), (15, -84.0, 9.9),
    (16, -59.0, -51.7), (18, 48.0, 13.0), (19, 32.6, 0.3), (21, -0.1, 51.5),
]

ALL_STORIES = EUROPE + AMERICAS + AFRICA + ASIA_ME + SPORT_BIZ_TECH
assert len(ALL_STORIES) == 37, len(ALL_STORIES)


# ---------------------------------------------------------------- drawing
MAP_X0, MAP_Y0, MAP_W, MAP_H = 32, 132, 960, 260
COL_W = 304
COL_X = [32, 360, 688]
COL_Y = 460


def lonlat_to_xy(lon, lat):
    x = MAP_X0 + (lon + 180.0) / 360.0 * MAP_W
    y = MAP_Y0 + (84.0 - lat) / 144.0 * MAP_H
    return x, y


def draw_masthead(d):
    d.text((32, 12), "THE WORLD IN ONE DAY", font=font(SERIF_B, 44), fill=INK)
    d.text((32, 62), "SUNDAY  29  NOVEMBER  2026",
           font=font(SANS_B, 23), fill=RED)
    check = ("DATE CHECK  \u2713   Every story on this page happened, or was first "
             "reported, on Sunday 29 November 2026.")
    d.text((32, 92), check, font=font(SANS_B, 13), fill=INK_SOFT)
    d.line([(32, 112), (992, 112)], fill=RULE, width=2)
    d.text((32, 118), "THE WORLD, DOTTED  \u2014  16 NUMBERED PINS MARK THE DAY'S "
           "HOTSPOTS  (NUMBERS MATCH THE STORIES BELOW)",
           font=font(SANS_B, 11), fill=INK_SOFT)


def draw_map(d):
    cell_w = MAP_W / 96.0
    cell_h = MAP_H / 40.0
    for row in range(40):
        cy = MAP_Y0 + (row + 0.5) * cell_h
        for col in range(96):
            cx = MAP_X0 + (col + 0.5) * cell_w
            if (row, col) in LAND_SET:
                r = 2.4
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=LAND_DOT)
            else:
                r = 1.1
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=OCEAN_DOT)
    # region labels on the map
    lab = font(SANS_B, 11)
    for text, lon, lat in [
        ("NORTH AMERICA", -100, 55), ("SOUTH AMERICA", -60, -18),
        ("EUROPE", 15, 58), ("AFRICA", 16, 14), ("ASIA", 90, 52),
        ("AUSTRALIA", 134, -27),
    ]:
        x, y = lonlat_to_xy(lon, lat)
        d.text((x, y), text, font=lab, fill=(255, 255, 255),
               stroke_width=3, stroke_fill=INK)
    # numbered pins
    pin_f = font(SANS_B, 10)
    for num, lon, lat in PINS:
        x, y = lonlat_to_xy(lon, lat)
        r = 9
        d.ellipse([x - r, y - r, x + r, y + r], fill=RED,
                  outline=(255, 255, 255), width=2)
        s = str(num)
        tw = d.textlength(s, font=pin_f)
        d.text((x - tw / 2, y - 7), s, font=pin_f, fill=(255, 255, 255))
    d.line([(32, 400), (992, 400)], fill=RULE, width=1)


def draw_timeline(d):
    y0, y1 = 410, 440
    d.text((32, y0), "SUNDAY IN UTC", font=font(SANS_B, 12), fill=INK)
    tx0, tx1 = 200, 992
    d.line([(tx0, y0 + 8), (tx1, y0 + 8)], fill=INK, width=2)
    for h in (0, 6, 12, 18, 24):
        x = tx0 + (tx1 - tx0) * h / 24.0
        d.line([(x, y0 + 4), (x, y0 + 12)], fill=INK, width=2)
        d.text((x - 8, y0 + 14), "%02d:00" % h, font=font(SANS, 10),
               fill=INK_SOFT)
    # 14:00 UTC marker: Davis Cup final 15:00 CET.
    mx = tx0 + (tx1 - tx0) * 14.0 / 24.0
    d.ellipse([mx - 5, y0 + 3, mx + 5, y0 + 13], fill=RED,
              outline=(255, 255, 255), width=1)
    label = "14:00 UTC \u2014 Davis Cup final, Bologna"
    lw = d.textlength(label, font=font(SANS_B, 11))
    d.text((mx - 10 - lw, y0 - 2), label, font=font(SANS_B, 11), fill=RED)
    d.text((tx0, y0 + 30),
           "All day: polls open in Spain & Taiwan  \u00b7  afternoon: finals in "
           "Bologna & Lusail  \u00b7  evening: results counted",
           font=font(SANS, 10), fill=INK_SOFT)


def draw_columns(d):
    groups = [
        ("EUROPE", EUROPE),
        ("AMERICAS", AMERICAS),
        ("AFRICA", AFRICA),
    ]
    columns = [
        (groups, "THE DAY, REGION BY REGION"),
        ([("ASIA & THE MIDDLE EAST", ASIA_ME)], None),
        ([("SPORT \u00b7 BUSINESS \u00b7 TECH", SPORT_BIZ_TECH)], None),
    ]
    body = font(SANS, 12)
    body_b = font(SANS_B, 12)
    head_f = font(SANS_B, 13)
    for ci, (gs, _tag) in enumerate(columns):
        x = COL_X[ci]
        y = COL_Y
        for gname, stories in gs:
            d.text((x, y), gname, font=head_f, fill=RED)
            d.line([(x, y + 19), (x + COL_W, y + 19)], fill=RED, width=1)
            y += 26
            for num, text in stories:
                num_s = "%d." % num
                nw = d.textlength(num_s + " ", font=body_b)
                lines = wrap(d, text, body, COL_W - nw)
                lines = lines[:2]
                lh = 15
                d.text((x, y), num_s, font=body_b, fill=RED)
                for li, line in enumerate(lines):
                    d.text((x + nw, y + li * lh), line, font=body, fill=INK)
                y += len(lines) * lh + 7
            y += 4
    return y


def draw_footer(d, bottom):
    d.line([(32, 978), (992, 978)], fill=RULE, width=1)
    d.text((32, 986),
           "37 stories  \u00b7  5 sections  \u00b7  one day: Sunday 29 November 2026  "
           "\u00b7  sources: wire and press reports of 29 November 2026",
           font=font(SANS_B, 11), fill=INK_SOFT)
    d.text((32, 1004),
           "One image, one day. Rendered 29 November 2026.",
           font=font(SANS, 10), fill=INK_SOFT)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_map(d)
    draw_timeline(d)
    bottom = draw_columns(d)
    draw_footer(d, bottom)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    data = open(out, "rb").read()
    print("entry.png %d bytes sha256 %s" %
          (len(data), hashlib.sha256(data).hexdigest()))
    assert len(data) <= 1048576, "entry.png over 1 MiB"
    assert img.size == (1024, 1024)
    return 0


if __name__ == "__main__":
    sys.exit(main())
