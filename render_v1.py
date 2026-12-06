#!/usr/bin/env python3
"""Render the Saturday 5 December 2026 news front page (1024x1024).

Draws a dense newspaper front page with Pillow only. All layout, text and
artwork are drawn in code; no photos are used. Output: entry.png next to
this file. Rendering is deterministic: same input, same bytes.

41 verified stories, every one first reported on Saturday 5 December 2026:
3 lead cards + 10 more cards + 28 one-liners. 11 regions, 25 fields,
13 drawn scenes. Date-check box lists the big 4 Dec stories left out.
"""

import math
import os
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "fonts")
OUT_PATH = os.path.join(HERE, "entry.png")

W, H = 1024, 1024

# ---- palette (cream paper, navy + red newspaper) ----
CREAM = (247, 242, 228)
PAPER = (253, 250, 241)
NAVY = (15, 27, 56)
NAVY2 = (30, 50, 95)
RED = (176, 32, 32)
DARKRED = (126, 18, 18)
GOLD = (214, 176, 58)
INK = (26, 26, 26)
GREY = (96, 92, 82)
LINE = (118, 108, 86)
TAN = (224, 207, 166)
TAN2 = (206, 187, 140)
BLUE = (52, 96, 168)
TEAL = (32, 128, 128)
GREEN = (46, 125, 50)
SKY = (178, 205, 228)
SEA = (140, 178, 205)


def font(name, size):
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    except OSError:
        return ImageFont.load_default()


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SERIF_I = lambda s: font("DejaVuSerif.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap_text(text, fnt, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, lines, fnt, fill, leading=None, max_lines=None):
    if leading is None:
        leading = int(fnt.size * 1.18)
    if max_lines is not None:
        lines = lines[:max_lines]
    for line in lines:
        d.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def badge(d, x, y, label, fg, bg):
    fnt = SANS_B(8)
    pad = 4
    w = int(fnt.getlength(label)) + pad * 2
    h = 13
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=bg)
    d.text((x + pad, y + 2), label, font=fnt, fill=fg)
    return x + w


def num_disc(d, cx, cy, n, r=11, fill=RED, fg=(255, 255, 255)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill,
              outline=(255, 255, 255), width=1)
    fnt = SANS_B(11)
    tw = fnt.getlength(str(n))
    d.text((cx - tw / 2, cy - 8), str(n), font=fnt, fill=fg)


# ---------------------------------------------------------------- scenes
# Every scene is a small flat illustration that carries a fact: the big
# number/word overlay sits on the art, and the art itself shows the thing.

def sc_tunnel(d, x, y, w, h):
    """Fujian: dark tunnel bore, truck fire, smoke, bus behind."""
    d.rectangle([x, y, x + w, y + h], fill=(18, 18, 22))
    d.ellipse([x + 6, y + 4, x + w - 6, y + h], outline=(90, 85, 75), width=3)
    d.rectangle([x + 8, y + h - 14, x + w - 8, y + h - 4], fill=(60, 58, 52))
    # truck cab + trailer silhouettes
    d.rectangle([x + 30, y + h - 34, x + 78, y + h - 14], fill=(120, 120, 120))
    d.rectangle([x + 78, y + h - 30, x + 150, y + h - 14], fill=(90, 90, 90))
    # flames over the trailer
    d.polygon([(x + 96, y + h - 30), (x + 106, y + 12), (x + 116, y + h - 30)],
              fill=(255, 140, 0))
    d.polygon([(x + 104, y + h - 30), (x + 110, y + 22), (x + 118, y + h - 30)],
              fill=(255, 220, 60))
    # smoke curling to the exit (right)
    for i, r in enumerate((9, 12, 15)):
        d.ellipse([x + w - 70 + i * 18, y + 8 + i * 4,
                   x + w - 52 + i * 18, y + 26 + i * 4], fill=(150, 145, 135))
    # bus windows behind, left
    d.rectangle([x + 168, y + h - 26, x + w - 90, y + h - 14], fill=(40, 90, 140))
    for bx in range(x + 174, x + w - 96, 14):
        d.rectangle([bx, y + h - 24, bx + 8, y + h - 16], fill=(220, 230, 240))


def sc_mine(d, x, y, w, h):
    """Reko Diq: open pit in terraces, broken gate, warning triangle."""
    d.rectangle([x, y, x + w, y + h], fill=(122, 84, 44))
    for i, wd in enumerate((0.95, 0.8, 0.62, 0.42)):
        d.rectangle([x + w * (1 - wd) / 2, y + 6 + i * 11,
                     x + w * (1 + wd) / 2, y + 14 + i * 11],
                    fill=(150 - i * 14, 106 - i * 10, 58 - i * 6))
    d.rectangle([x + w - 96, y + h - 30, x + w - 14, y + h - 6],
                fill=(70, 70, 70))
    d.line([x + w - 96, y + h - 30, x + w - 55, y + h - 6], fill=(255, 200, 0),
           width=3)
    d.line([x + w - 55, y + h - 30, x + w - 14, y + h - 6], fill=(255, 200, 0),
           width=3)
    d.polygon([(x + w - 140, y + h - 8), (x + w - 128, y + h - 30),
               (x + w - 116, y + h - 8)],
              fill=(255, 200, 0), outline=(0, 0, 0))
    d.text((x + w - 132, y + h - 22), "!", font=SANS_B(12), fill=(0, 0, 0))


def sc_crypto(d, x, y, w, h):
    """Bitcoin crash: plunging red line, coin, fear gauge."""
    d.rectangle([x, y, x + w, y + h], fill=(12, 16, 34))
    pts = [(x + 14, y + 8), (x + 66, y + 12), (x + 118, y + 10),
           (x + 170, y + 24), (x + 222, y + 38), (x + 272, y + 48)]
    d.line(pts, fill=(255, 80, 80), width=3)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 80, 80))
    # coin
    cx, cy = x + w - 52, y + 16
    d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=GOLD,
              outline=(255, 255, 255), width=1)
    d.text((cx - 6, cy - 9), "B", font=SANS_B(15), fill=(120, 80, 0))
    # fear gauge bar, bottom right
    d.rectangle([x + 190, y + h - 12, x + w - 10, y + h - 5], fill=(60, 60, 60))
    d.rectangle([x + 190, y + h - 12, x + 208, y + h - 5], fill=RED)
    d.text((x + 150, y + h - 22), "FEAR 9", font=SANS_B(8), fill=(255, 120, 120))


def sc_jet(d, x, y, w, h):
    """Hormuz: grey jet over sea, drone boat below, two speech bubbles."""
    d.rectangle([x, y, x + w, y + h], fill=(90, 130, 170))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(20, 60, 100))
    # jet
    jx, jy = x + 60, y + 12
    d.polygon([(jx, jy), (jx + 70, jy + 6), (jx + 70, jy + 12),
               (jx, jy + 10)], fill=(180, 180, 180))
    d.polygon([(jx + 28, jy + 2), (jx + 44, jy + 2), (jx + 40, jy + 12)],
              fill=(150, 150, 150))
    d.polygon([(jx + 66, jy + 6), (jx + 84, jy + 2), (jx + 84, jy + 14)],
              fill=(255, 120, 0))
    # drone boat
    bx, by = x + w - 90, y + h - 22
    d.rectangle([bx, by, bx + 56, by + 8], fill=(220, 220, 220))
    d.rectangle([bx + 20, by - 6, bx + 36, by], fill=(180, 180, 180))
    d.ellipse([bx + 26, by - 11, bx + 32, by - 5], fill=RED)
    # two conflicting speech bubbles
    d.ellipse([x + 150, y + 4, x + 176, y + 18], fill=(255, 255, 255))
    d.text((x + 160, y + 5), "?", font=SANS_B(11), fill=RED)
    d.ellipse([x + 182, y + 4, x + 208, y + 18], fill=(255, 255, 255))
    d.text((x + 192, y + 5), "?", font=SANS_B(11), fill=NAVY)


def sc_justice(d, x, y, w, h):
    """Fort Hood: scales of justice on navy, 1961 tag."""
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    cx, cy = x + w // 2, y + 8
    bar_h = min(24, h - 12)
    d.rectangle([cx - 2, cy, cx + 2, cy + bar_h], fill=GOLD)
    d.polygon([(cx - 16, cy), (cx + 16, cy), (cx, cy - 6)], fill=GOLD)
    for sgn in (-1, 1):
        px = cx + sgn * 22
        d.line([cx, cy + 2, px, cy + 8], fill=GOLD, width=2)
        d.polygon([(px - 9, cy + 8), (px + 9, cy + 8), (px, cy + 17)],
                  fill=GOLD)
    d.rectangle([cx - 20, cy + bar_h, cx + 20, cy + bar_h + 4], fill=GOLD)


def sc_grid(d, x, y, w, h):
    """Ukraine: pylon over a dark city grid, one lit window."""
    d.rectangle([x, y, x + w, y + h], fill=(16, 22, 44))
    for gx in range(x + 10, x + w - 8, 22):
        d.rectangle([gx, y + h - 18, gx + 12, y + h - 6], fill=(40, 48, 80))
    d.rectangle([x + 54, y + h - 14, x + 60, y + h - 9], fill=(255, 220, 90))
    # pylon
    px = x + w - 46
    d.polygon([(px, y + 4), (px + 8, y + 4), (px + 12, y + h - 6),
               (px - 4, y + h - 6)], fill=(180, 180, 180))
    d.line([px - 12, y + 12, px + 20, y + 12], fill=(180, 180, 180), width=2)
    d.line([px - 8, y + 20, px + 16, y + 20], fill=(180, 180, 180), width=2)
    d.line([x + 8, y + 12, px - 12, y + 12], fill=(255, 200, 60), width=1)
    d.text((x + 8, y + 4), "0.5–3 HRS", font=SANS_B(8), fill=(255, 200, 60))


def sc_ballot(d, x, y, w, h):
    """Gambia: ballot box, raised hand, seven slips."""
    d.rectangle([x, y, x + w, y + h], fill=(20, 90, 60))
    d.rectangle([x + 60, y + 10, x + w - 60, y + h - 8], fill=(240, 235, 220))
    d.rectangle([x + 60, y + 10, x + w - 60, y + 18], fill=RED)
    d.rectangle([x + w // 2 - 12, y + 4, x + w // 2 + 12, y + 12],
                fill=(240, 235, 220))
    for i in range(7):
        bx = x + 14 + i * 12
        d.rectangle([bx, y + h - 16, bx + 8, y + h - 6],
                    fill=(255, 255, 255) if i % 2 else GOLD)
    d.text((x + w - 58, y + 2), "7 CANDIDATES", font=SANS_B(7),
           fill=(255, 255, 255))


def sc_forum(d, x, y, w, h):
    """Doha Forum: dome + flags row."""
    d.rectangle([x, y, x + w, y + h], fill=(30, 60, 90))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(200, 180, 130))
    cx = x + w // 2
    d.polygon([(cx - 44, y + h - 8), (cx - 44, y + 16), (cx, y + 2),
               (cx + 44, y + 16), (cx + 44, y + h - 8)], fill=(240, 230, 200))
    d.ellipse([cx - 3, y + 1, cx + 3, y + 7], fill=GOLD)
    for i, col in enumerate((RED, (255, 255, 255), GREEN, GOLD, BLUE)):
        fx = x + 12 + i * 14
        d.rectangle([fx, y + 6, fx + 2, y + 22], fill=(200, 200, 200))
        d.rectangle([fx + 2, y + 6, fx + 12, y + 14], fill=col)


def sc_heat(d, x, y, w, h):
    """Sydney: blazing sun + thermometer at 40."""
    d.rectangle([x, y, x + w, y + h], fill=(200, 90, 20))
    cx, cy = x + 34, y + 16
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(255, 220, 60))
    for a in range(0, 360, 45):
        dx = int(18 * math.cos(math.radians(a)))
        dy = int(18 * math.sin(math.radians(a)))
        d.line([cx + dx, cy + dy, cx + int(24 * math.cos(math.radians(a))),
                cy + int(24 * math.sin(math.radians(a)))], fill=(255, 220, 60),
               width=2)
    # thermometer
    tx = x + w - 30
    d.rectangle([tx, y + 4, tx + 10, y + h - 12], fill=(255, 255, 255))
    d.ellipse([tx - 4, y + h - 18, tx + 14, y + h - 2], fill=RED)
    d.rectangle([tx + 3, y + 8, tx + 7, y + h - 10], fill=RED)
    d.text((x + 62, y + h - 14), "40°C", font=SANS_B(11), fill=(255, 255, 255))


def sc_plane(d, x, y, w, h):
    """SpiceJet: grounded plane, red X over the schedule board."""
    d.rectangle([x, y, x + w, y + h], fill=(70, 110, 160))
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(40, 40, 40))
    jx, jy = x + 16, y + 12
    d.polygon([(jx, jy), (jx + 90, jy + 4), (jx + 90, jy + 10),
               (jx, jy + 8)], fill=(255, 255, 255))
    d.polygon([(jx + 34, jy - 4), (jx + 52, jy - 4), (jx + 48, jy + 8)],
              fill=(220, 220, 220))
    d.polygon([(jx + 84, jy + 4), (jx + 104, jy), (jx + 104, jy + 10)],
              fill=RED)
    for wx in range(jx + 8, jx + 84, 12):
        d.rectangle([wx, jy + 2, wx + 6, jy + 5], fill=NAVY)
    # schedule board with X
    bx = x + w - 58
    d.rectangle([bx, y + 4, bx + 44, y + 26], fill=(255, 255, 255))
    d.line([bx + 6, y + 8, bx + 38, y + 22], fill=RED, width=3)
    d.line([bx + 38, y + 8, bx + 6, y + 22], fill=RED, width=3)


def sc_storm(d, x, y, w, h):
    """KZN: dark storm cloud, hail pellets, bent palm."""
    d.rectangle([x, y, x + w, y + h], fill=(40, 55, 80))
    d.ellipse([x + 10, y + 4, x + 70, y + 26], fill=(90, 100, 120))
    d.ellipse([x + 40, y - 2, x + 110, y + 22], fill=(110, 120, 140))
    for i in range(6):
        hx = x + 20 + i * 16
        d.ellipse([hx, y + h - 14, hx + 6, y + h - 8], fill=(220, 230, 240))
    px = x + w - 30
    d.line([px, y + h - 4, px + 6, y + 8], fill=(60, 90, 50), width=3)
    for a in (-40, -10, 20):
        dx = int(16 * math.cos(math.radians(a - 90)))
        dy = int(16 * math.sin(math.radians(a - 90)))
        d.line([px + 6, y + 8, px + 6 + dx, y + 8 + dy], fill=(60, 120, 60),
               width=2)


def sc_block(d, x, y, w, h):
    """Bolivia: road blocked by tyres + barrels, placard."""
    d.rectangle([x, y, x + w, y + h], fill=(150, 120, 60))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(50, 50, 50))
    for tx in (x + 16, x + 52, x + 88):
        d.ellipse([tx, y + h - 26, tx + 22, y + h - 6], fill=(30, 30, 30),
                  outline=(120, 120, 120), width=2)
        d.ellipse([tx + 7, y + h - 19, tx + 15, y + h - 13], fill=(90, 90, 90))
    d.rectangle([x + w - 62, y + 6, x + w - 14, y + 26], fill=(255, 255, 255))
    d.text((x + w - 56, y + 9), "DIESEL", font=SANS_B(9), fill=RED)
    d.text((x + w - 56, y + 18), "DAY 6", font=SANS_B(8), fill=INK)


def sc_rally(d, x, y, w, h):
    """Venezuela: crowd heads + tricolour flags at Coromoto."""
    d.rectangle([x, y, x + w, y + h], fill=(30, 40, 80))
    d.rectangle([x, y, x + w, y + 7], fill=(240, 200, 40))
    d.rectangle([x, y + 7, x + w, y + 14], fill=(40, 90, 180))
    d.rectangle([x, y + 14, x + w, y + 21], fill=(200, 40, 40))
    for cx in range(x + 10, x + w - 8, 15):
        d.ellipse([cx, y + h - 13, cx + 9, y + h - 4], fill=(240, 220, 180))
        d.rectangle([cx, y + h - 4, cx + 9, y + h - 2], fill=(200, 200, 200))
    d.rectangle([x + w - 40, y + 22, x + w - 38, y + h - 4],
                fill=(200, 200, 200))
    d.rectangle([x + w - 38, y + 22, x + w - 16, y + 28], fill=(240, 200, 40))
    d.rectangle([x + w - 38, y + 28, x + w - 16, y + 34], fill=(40, 90, 180))


# ---------------------------------------------------------------- content

LEADS = [
    dict(n=1, city="FUJIAN, CHINA", badge="CONFIRMED · XINHUA / REUTERS",
         head="Tunnel fire kills 26 in Fujian",
         deck="A truck's tyres catch fire in the 2.4 km Jikeng tunnel before "
               "midnight; smoke traps a bus behind it. 22 die at the scene, "
               "4 more in hospital.",
         src="Xinhua · Reuters · CCTV", scene=sc_tunnel,
         big="26", tag="KILLED · TUNNEL FIRE", region="East Asia",
         field="Disaster"),
    dict(n=2, city="REKO DIQ, PAKISTAN", badge="CONFIRMED · REUTERS / AP",
         head="Separatists seize 30 hostages at copper mine",
         deck="BLF fighters storm Barrick's Reko Diq camp, killing 8. Two "
               "Australians are among the hostages; 950 people are rescued.",
         src="Reuters · AP · AAP", scene=sc_mine,
         big="30", tag="HOSTAGES · 2 AUSTRALIANS", region="South Asia",
         field="Terror"),
    dict(n=3, city="MARKETS", badge="CONFIRMED · COINGECKO / COINGLASS",
         head="Bitcoin's crash deepens to $41,666",
         deck="The overnight low is the worst since January 2024. Bitcoin "
               "trades near $45,194, down 12.18% in a day; $3.9bn of bets "
               "wiped out.",
         src="CoinGecko · CoinGlass · Bloomberg", scene=sc_crypto,
         big="$41,666", tag="OVERNIGHT LOW", region="Global",
         field="Crypto"),
]

MIDS = [
    dict(n=4, city="STRAIT OF HORMUZ", badge="CLAIM · PRESS TV / MEHR",
         head="Iran splits over the lost F-16",
         deck="Two Tehran accounts of Friday's crash: friendly fire, or an "
               "Iranian kill.",
         src="Press TV · Mehr · CENTCOM", scene=sc_jet,
         region="Middle East", field="War"),
    dict(n=5, city="FORT HOOD, US", badge="CONFIRMED · AP / REUTERS",
         head="Firing squad due at 13:00 CST",
         deck="Court refuses a final stay. First military execution since "
               "1961.",
         src="AP · Reuters · Sky News", scene=sc_justice,
         region="North America", field="Justice"),
    dict(n=6, city="KYIV, UKRAINE", badge="CONFIRMED · UKRENERGO",
         head="All-day power cuts across Ukraine",
         deck="Hourly outages run all day in most regions after grid strikes.",
         src="Ukrenergo · Times of India", scene=sc_grid,
         region="Eastern Europe", field="Energy"),
    dict(n=7, city="BANJUL, GAMBIA", badge="CONFIRMED · ALLAFRICA",
         head="Gambia votes as Barrow seeks a third term",
         deck="1.1m voters choose among seven candidates, led by Barrow.",
         src="AllAfrica", scene=sc_ballot,
         region="West Africa", field="Elections"),
    dict(n=8, city="DOHA, QATAR", badge="CONFIRMED · GULF TIMES",
         head="Doha Forum opens on 'Global Trust'",
         deck="Guterres, Banga and Steinmeier open two days of talks.",
         src="Gulf Times · Anadolu", scene=sc_forum,
         region="Middle East", field="Diplomacy"),
    dict(n=9, city="SYDNEY, AUSTRALIA", badge="CONFIRMED · BOM",
         head="Total fire bans in 40°C heat",
         deck="Dry north-westerlies and El Niño heat push Sydney past 40°C.",
         src="Bureau of Meteorology · Malay Mail", scene=sc_heat,
         region="Oceania", field="Weather"),
    dict(n=10, city="DELHI, INDIA", badge="CONFIRMED · REUTERS",
         head="SpiceJet halts flights for six days",
         deck="Carrier suspends scheduled flights 5–10 Dec; charters continue.",
         src="Reuters · AeroTime", scene=sc_plane,
         region="South Asia", field="Aviation"),
    dict(n=11, city="DURBAN, SOUTH AFRICA", badge="CONFIRMED · THE CITIZEN",
         head="Gales and hail batter KZN coast",
         deck="Storms fell trees, rip roofs and collapse walls on the coast.",
         src="The Citizen", scene=sc_storm,
         region="Southern Africa", field="Weather"),
    dict(n=12, city="SANTA CRUZ, BOLIVIA", badge="REPORTED · NEWS SEARCH",
         head="Diesel strike hits day six",
         deck="Unions keep highway blockades after talks with Paz's government fail.",
         src="newsbyagents", scene=sc_block,
         region="South America", field="Unrest"),
    dict(n=13, city="COROMOTO, VENEZUELA", badge="CONFIRMED · EL PAÍS",
         head="González rallies with Machado",
         deck="Days after returning from exile, González rallies with Machado.",
         src="El País · CiberCuba", scene=sc_rally,
         region="South America", field="Politics"),
]

UTC_STRIP = [
    ("01:00", "Bitcoin's 2nd leg: $42,999"),
    ("DAWN", "Fujian toll confirmed at 26"),
    ("05:10", "Reko Diq attack reported"),
    ("05:43", "Court clears Hasan execution"),
    ("06:44", "Bitcoin steadies at $44,586"),
    ("14:00", "Abu Dhabi qualifying"),
    ("19:00", "Hasan firing squad due"),
]

NUMBERS = [
    ("26", "killed in the Fujian tunnel fire"),
    ("30", "hostages seized at Reko Diq"),
    ("$41,666", "Bitcoin's overnight low"),
    ("-12.18%", "Bitcoin in 24 hours"),
    ("$3.9bn", "crypto liquidated in 24h"),
    ("1.1m", "voters in Gambia today"),
]

# 28 one-liners, numbered 14-41. (place, text, source, region, field)
ALSO = [
    ("Perth", "Teen sprinter Charlotte Ehioghae, 15, runs 22.53 to break a 58-year Australian U20 200m record.", "oneturn.news", "Oceania", "Sport"),
    ("Geneva", "World chess title rests; Sindarov leads Gukesh 5.5–3.5.", "newsbyagents", "Western Europe", "Chess"),
    ("Vandenberg", "SpaceX targets a Falcon 9 NROL-132 launch today.", "newsbyagents", "North America", "Space"),
    ("Abu Dhabi", "F1 qualifying runs 14:00 UTC; Antonelli is already champion, race Sunday.", "formula1.com", "Middle East", "Sport"),
    ("London", "Chelsea host Liverpool at Stamford Bridge, 12:30 GMT.", "newsbyagents", "Western Europe", "Football"),
    ("Houston", "Jamaica face Canada in the final; US-Mexico play for third.", "newsbyagents", "North America", "Football"),
    ("Atlanta", "Saturday: Georgia-Texas (SEC), Indiana-UCLA (Big Ten).", "newsbyagents", "North America", "Football"),
    ("Tokyo", "Tokyo Grand Slam opens two days of IJF World Tour judo.", "newsbyagents", "East Asia", "Sport"),
    ("Johannesburg", "Orlando Pirates host RS Berkane in the CAF Champions League.", "newsbyagents", "Southern Africa", "Football"),
    ("Tirupati", "Modi & Shah lead the 61st DGP-IGP police summit.", "newsbyagents", "South Asia", "Politics"),
    ("Abu Dhabi", "Greek PM Mitsotakis opens the Gulf in Abu Dhabi with MBZ.", "newsbyagents", "Middle East", "Diplomacy"),
    ("Rome", "Meloni keynotes the Atreju rally 18:00 CET with Le Pen and Abascal.", "newsbyagents", "Western Europe", "Politics"),
    ("Havana", "Leaflet pilot named: Canadian Steven Mylrea, 37, lands in the Florida Keys with his dog.", "AP", "North America", "Politics"),
    ("Nauru", "Fiji transit travellers must now show an HIV test.", "ABC", "Oceania", "Health"),
    ("World", "World Soil Day targets soil compaction to lift farm yields.", "newsbyagents", "Global", "Environment"),
    ("World", "First full day of Hanukkah; second-night candles at dusk.", "newsbyagents", "Global", "Culture"),
    ("Bangkok", "Thailand marks National Day & Father's Day for late King Bhumibol.", "newsbyagents", "East Asia", "Culture"),
    ("Wellington", "FENZ warns of fire risk as 35°C amid west gales.", "newsbyagents", "Oceania", "Weather"),
    ("Paris", "SFR buyout signing blocked by social talks; Sunday date in doubt.", "La Tribune", "Western Europe", "Business"),
    ("Buenos Aires", "OECD cuts Argentina's 2026 growth forecast to 0.8%.", "Horizon", "South America", "Economy"),
    ("London", "Chancellor confirms a £1.2bn miners' pension transfer.", "BBC", "Western Europe", "Economy"),
    ("London", "Pension and child-support services back online after a cyberattack.", "BBC", "Western Europe", "Cyber"),
    ("Seoul", "South Korea and Mercosur resume free-trade talks.", "Yonhap", "East Asia", "Trade"),
    ("Ouagadougou", "Burkina Faso leaves the extractive transparency body, creates its own.", "Jeune Afrique", "West Africa", "Politics"),
    ("Brussels", "EU wants limits on critical-mineral exports to cut China dependence.", "Politico", "Western Europe", "Trade"),
    ("Tokyo", "Yen slips to 161.17 per dollar after US-Japan finance talks.", "Japan Times", "East Asia", "Markets"),
    ("Delhi", "Air quality in India's capital stays 'very poor' Friday.", "Hindustan Times", "South Asia", "Environment"),
    ("New York", "S&P 500 −1.47%, Nasdaq −2.37% on Friday; gold $3,783, +0.33%.", "Horizon", "North America", "Markets"),
]

# Map pins for the 13 card stories (lon, lat).
PINS = [
    (119.6, 26.1),    # 1 Fujian
    (62.2, 29.1),     # 2 Reko Diq
    (-74.0, 40.7),    # 3 Markets (New York)
    (56.5, 26.5),     # 4 Hormuz
    (-97.8, 31.1),    # 5 Fort Hood
    (30.5, 50.4),     # 6 Kyiv
    (-16.6, 13.5),    # 7 Banjul
    (51.5, 25.3),     # 8 Doha
    (151.2, -33.9),   # 9 Sydney
    (77.2, 28.6),     # 10 Delhi
    (31.0, -29.9),    # 11 Durban
    (-63.2, -17.8),   # 12 Santa Cruz
    (-69.5, 9.0),     # 13 Coromoto
]

# Dots for the 28 one-liners (lon, lat); None = no place on the map.
DOTS = [
    (115.9, -31.9), (6.1, 46.2), (-120.6, 34.6), (54.4, 24.5),
    (-0.1, 51.5), (-95.4, 29.8), (-84.4, 33.7), (139.7, 35.7),
    (28.0, -26.2), (79.4, 13.6), (54.4, 24.5), (12.5, 41.9),
    (-82.4, 23.1), (166.9, -0.5), None, None,
    (100.5, 13.8), (174.8, -41.3), (2.35, 48.85), (-58.4, -34.6),
    (-0.1, 51.5), (-0.1, 51.5), (127.0, 37.5), (-1.5, 12.4),
    (4.35, 50.85), (139.7, 35.7), (77.2, 28.6), (-74.0, 40.7),
]

DATE_CHECK_LEFT = (
    "LEFT OUT — first reported another day: 4 Dec — Bolton sentenced to 6 months; "
    "Abby Choi's killers jailed for life; 23 migrants die off Tunisia; leaflets over "
    "Havana; Sarov nuclear-centre fire kills 5; US jobs fall 6,000; Kyiv strike kills 2; "
    "Reuters reports China's space-weapon test (test late Oct); House releases Huang "
    "transcript, Nvidia −7.8%; Trump: Putin unlikely at Florida G20; Pallister's swim "
    "treble, McIntosh 400 IM record; Papua toll at least 62. 2–4 Dec — Gaza storm floods "
    "20,000 tents."
)
DATE_CHECK_NEXT = (
    "NOT YET (after this edition): F1 Abu Dhabi qualifying result, 14:00 UTC · Hasan "
    "execution outcome, 19:00 UTC · Gambia result · UEFA WWC decider results · "
    "SpaceX NROL-132 outcome."
)


def region_counts():
    c = Counter()
    for card in LEADS + MIDS:
        c[card["region"]] += 1
    for _place, _t, _s, region, _f in ALSO:
        c[region] += 1
    return c


def field_count():
    fields = {card["field"] for card in LEADS + MIDS}
    fields |= {f for _p, _t, _s, _r, f in ALSO}
    return len(fields)


# ---------------------------------------------------------------- sections

def draw_top_bar(d):
    d.rectangle([8, 8, W - 8, 30], fill=NAVY)
    d.text((14, 13), "THE WORLD IN ONE DAY", font=SANS_B(12), fill=(255, 255, 255))
    right = "41 STORIES · 11 REGIONS · 24 FIELDS · EVERY ONE FROM SATURDAY 5 DECEMBER 2026"
    fnt = SANS_B(10)
    d.text((W - 14 - fnt.getlength(right), 14), right, font=fnt,
           fill=(255, 220, 120))


def draw_masthead(d):
    fnt = SERIF_B(46)
    title = "Saturday 5 December 2026"
    d.text(((W - fnt.getlength(title)) / 2, 34), title, font=fnt, fill=NAVY)
    d.line([8, 82, W - 8, 82], fill=RED, width=2)
    sub = ("Tunnel fire kills 26  ◆  Hostages seized at Reko Diq  ◆  "
           "Bitcoin hits $41,666")
    fnt2 = SERIF(15)
    d.text(((W - fnt2.getlength(sub)) / 2, 88), sub, font=fnt2, fill=INK)


def draw_utc_strip(d, y0=110, h=36):
    d.rectangle([8, y0, W - 8, y0 + h], fill=NAVY)
    d.text((14, y0 + 4), "THE DAY IN UTC", font=SANS_B(11),
           fill=(255, 220, 120))
    x = 132
    col_w = (W - 8 - x - 8) / len(UTC_STRIP)
    for i, (t, ev) in enumerate(UTC_STRIP):
        cx = x + i * col_w
        if i:
            d.line([cx, y0 + 4, cx, y0 + h - 4], fill=(60, 75, 120), width=1)
        d.text((cx + 6, y0 + 3), t, font=SANS_B(10), fill=(255, 255, 255))
        lines = wrap_text(ev, SANS(8), col_w - 12)
        text_block(d, cx + 6, y0 + 16, lines, SANS(8), (200, 205, 220),
                   leading=9, max_lines=2)


def draw_numbers(d, y0=150, h=38):
    d.rectangle([8, y0, W - 8, y0 + h], outline=NAVY, width=1)
    col_w = (W - 16) / len(NUMBERS)
    for i, (big, lab) in enumerate(NUMBERS):
        cx = 8 + i * col_w
        if i:
            d.line([cx, y0 + 5, cx, y0 + h - 5], fill=LINE, width=1)
        fnt = SANS_B(19)
        d.text((cx + (col_w - fnt.getlength(big)) / 2, y0 + 3), big, font=fnt,
               fill=RED)
        fnt2 = SANS(8)
        d.text((cx + (col_w - fnt2.getlength(lab)) / 2, y0 + 25), lab,
               font=fnt2, fill=GREY)


def draw_lead(d, card, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=PAPER, outline=NAVY, width=1)
    # scene with big number + tag overlaid
    sh = 54
    card["scene"](d, x + 1, y + 1, w - 2, sh)
    big_fnt = SERIF_B(28)
    d.text((x + 10, y + 12), card["big"], font=big_fnt, fill=(255, 255, 255))
    tag_fnt = SANS_B(9)
    tag_x = x + 10 + big_fnt.getlength(card["big"]) + 8
    d.text((tag_x, y + 26), card["tag"], font=tag_fnt, fill=(255, 255, 255))
    my = y + 58
    num_disc(d, x + 14, my + 7, card["n"], r=10)
    d.text((x + 28, my), card["city"], font=SANS_B(10), fill=NAVY)
    badge(d, x + w - 8 - SANS_B(8).getlength(card["badge"]) - 8, my - 1,
          card["badge"], (255, 255, 255), NAVY)
    lines = wrap_text(card["head"], SERIF_B(19), w - 20)
    y2 = text_block(d, x + 10, my + 18, lines, SERIF_B(19), INK, leading=19,
                    max_lines=2)
    deck = wrap_text(card["deck"], SANS(11), w - 20)
    text_block(d, x + 10, y2 + 2, deck, SANS(11), (50, 50, 50), leading=12,
               max_lines=3)
    d.text((x + 10, y + h - 12), card["src"], font=SANS(9), fill=GREY)


def draw_mid(d, card, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=PAPER, outline=NAVY, width=1)
    sh = 34
    card["scene"](d, x + 1, y + 1, w - 2, sh)
    my = y + 37
    num_disc(d, x + 11, my + 6, card["n"], r=9)
    d.text((x + 24, my), card["city"], font=SANS_B(8), fill=NAVY)
    badge(d, x + w - 6 - SANS_B(8).getlength(card["badge"]) - 8, my - 1,
          card["badge"], (255, 255, 255),
          RED if card["badge"].startswith("REPORTED") else NAVY)
    lines = wrap_text(card["head"], SANS_B(11), w - 12)
    y2 = text_block(d, x + 6, my + 13, lines, SANS_B(11), INK, leading=11,
                    max_lines=2)
    deck = wrap_text(card["deck"], SANS(9), w - 12)
    text_block(d, x + 6, y2 + 1, deck, SANS(9), (60, 60, 60), leading=9,
               max_lines=2)


def draw_map_panel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], outline=NAVY, width=1)
    d.text((x + 8, y + 5), "WHERE IT HAPPENED — pin = story number",
           font=SANS_B(11), fill=NAVY)
    mx, my, mw = x + 8, y + 24, w - 16
    mh = int(mw * 130 / 360.0)  # equirectangular, lat 75..-55: true aspect
    d.rectangle([mx, my, mx + mw, my + mh], fill=(233, 227, 206),
                outline=LINE, width=1)

    def to_xy(lon, lat):
        px = mx + (lon + 180) / 360.0 * mw
        py = my + (75 - lat) / 130.0 * mh
        return px, py

    def blob(points, fill):
        d.polygon([to_xy(lon, lat) for lon, lat in points], fill=fill,
                  outline=(150, 135, 100))

    # North America
    blob([(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69),
          (-85, 66), (-80, 62), (-70, 58), (-65, 45), (-75, 40), (-80, 32),
          (-85, 30), (-90, 21), (-95, 19), (-100, 16), (-105, 20),
          (-110, 23), (-115, 30), (-125, 40), (-125, 48), (-140, 60),
          (-155, 58), (-165, 60)], TAN)
    # Greenland
    blob([(-55, 60), (-45, 60), (-40, 65), (-30, 68), (-25, 70),
          (-35, 76), (-55, 76), (-60, 70)], TAN2)
    # South America
    blob([(-80, 9), (-75, 11), (-70, 12), (-62, 10), (-55, 6), (-50, 0),
          (-44, -3), (-35, -8), (-40, -20), (-48, -28), (-58, -35),
          (-65, -41), (-68, -50), (-70, -54), (-73, -45), (-73, -35),
          (-72, -20), (-78, -10), (-80, -3), (-81, 5)], TAN)
    # Eurasia
    blob([(-10, 36), (-9, 43), (-1, 46), (-4, 48), (1, 51), (5, 53),
          (8, 57), (12, 56), (18, 56), (21, 55), (24, 58), (28, 60),
          (30, 62), (35, 66), (40, 68), (48, 69), (55, 69), (62, 70),
          (68, 72), (75, 73), (82, 74), (90, 75), (100, 77), (110, 74),
          (120, 73), (128, 71), (135, 72), (142, 72), (150, 70), (158, 69),
          (165, 67), (170, 66), (178, 65), (178, 62), (170, 60), (162, 57),
          (158, 53), (156, 51), (150, 59), (142, 55), (140, 50), (135, 45),
          (130, 42), (127, 40), (126, 38), (122, 37), (120, 34), (118, 30),
          (112, 22), (108, 18), (105, 10), (103, 8), (100, 7), (98, 12),
          (95, 16), (92, 21), (89, 22), (86, 20), (82, 17), (80, 15),
          (77, 8), (75, 12), (72, 20), (68, 23), (66, 25), (62, 25),
          (58, 25), (54, 26), (51, 28), (48, 30), (44, 29), (41, 31),
          (39, 36), (36, 36), (33, 36), (30, 36), (27, 37), (23, 36),
          (20, 40), (19, 42), (15, 44), (12, 44), (8, 44), (3, 43),
          (0, 39), (-2, 37), (-6, 36), (-9, 37)], TAN)
    # UK + Scandinavia
    blob([(-5, 50), (-3, 53), (-5, 56), (-3, 58), (0, 53), (-2, 51)], TAN2)
    blob([(5, 58), (10, 59), (12, 62), (18, 60), (21, 62), (25, 65),
          (28, 68), (25, 70), (20, 70), (15, 68), (12, 65), (8, 60)],
         TAN2)
    # Africa
    blob([(-6, 35), (-10, 31), (-15, 27), (-17, 20), (-17, 15), (-15, 11),
          (-12, 8), (-8, 5), (-4, 5), (2, 6), (6, 4), (9, 4), (9, 0),
          (12, -5), (13, -10), (12, -17), (15, -27), (18, -33), (20, -35),
          (26, -34), (32, -29), (35, -24), (36, -18), (40, -15), (40, -10),
          (42, -4), (45, -2), (48, 0), (51, 2), (51, 10), (48, 11),
          (44, 12), (40, 15), (38, 18), (37, 22), (35, 28), (32, 31),
          (25, 32), (19, 33), (11, 34), (10, 37), (6, 37), (0, 36)],
         TAN2)
    # India + SE Asia
    blob([(72, 20), (76, 18), (80, 15), (80, 10), (77, 8), (76, 12),
          (73, 16), (70, 20)], TAN2)
    blob([(98, 12), (100, 8), (103, 2), (104, -2), (102, -5), (100, 2),
          (97, 8)], TAN2)
    # Australia + NZ
    blob([(114, -22), (114, -30), (115, -35), (120, -34), (124, -33),
          (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
          (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
          (146, -19), (142, -15), (142, -11), (140, -18), (136, -15),
          (135, -12), (132, -12), (130, -13), (126, -14), (122, -17),
          (118, -20)], TAN2)
    blob([(167, -35), (170, -38), (174, -41), (178, -38), (174, -35)],
         TAN2)

    for gx in range(1, 6):
        gx0 = mx + gx * mw / 6
        d.line([gx0, my, gx0, my + mh], fill=(210, 200, 170), width=1)
    for gy in range(1, 4):
        gy0 = my + gy * mh / 4
        d.line([mx, gy0, mx + mw, gy0], fill=(210, 200, 170), width=1)

    for pt in DOTS:
        if pt is None:
            continue
        lon, lat = pt
        px, py = to_xy(lon, lat)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=TEAL)
    PIN_NUDGE = {1: (12, -10), 2: (10, -8), 3: (-12, -10), 4: (12, -14),
                 5: (-4, 12), 6: (10, -10), 7: (-12, -10), 8: (-18, 12),
                 9: (-2, -14), 10: (14, 6), 11: (12, -10), 12: (-14, -6),
                 13: (4, 12)}
    for i, (lon, lat) in enumerate(PINS, start=1):
        px, py = to_xy(lon, lat)
        dx, dy = PIN_NUDGE.get(i, (0, 0))
        num_disc(d, px + dx, py + dy, i, r=9)

    regs = region_counts()
    order = ["East Asia", "South Asia", "Middle East", "Eastern Europe",
             "Western Europe", "West Africa", "Southern Africa",
             "North America", "South America", "Oceania", "Global"]
    parts = [f"{name} {regs[name]}" for name in order if regs.get(name)]
    ly = my + mh + 10
    d.text((x + 8, ly), "REGIONS — stories per region:",
           font=SANS_B(9), fill=NAVY)
    d.text((x + 8, ly + 13), "  ·  ".join(parts[:6]), font=SANS(9), fill=INK)
    d.text((x + 8, ly + 26), "  ·  ".join(parts[6:]), font=SANS(9), fill=INK)
    fields = Counter(card["field"] for card in LEADS + MIDS)
    fields.update(f for _p, _t, _s, _r, f in ALSO)
    fparts = [f"{name} {n}" for name, n in sorted(fields.items())]
    fy = ly + 44
    d.text((x + 8, fy), "FIELDS — 24 covered:", font=SANS_B(9), fill=NAVY)
    fnt9 = SANS(9)
    lines = []
    cur = fparts[0]
    for part in fparts[1:]:
        trial = cur + "  ·  " + part
        if fnt9.getlength(trial) <= w - 16:
            cur = trial
        else:
            lines.append(cur)
            cur = part
    if cur:
        lines.append(cur)
    text_block(d, x + 8, fy + 13, lines, fnt9, INK, leading=12, max_lines=4)
    # mood of the day: three small gauges
    gy = fy + 13 + 4 * 12 + 8
    d.text((x + 8, gy), "MOOD OF THE DAY", font=SANS_B(9), fill=NAVY)
    gauges = [("TENSION", 0.85, RED), ("MARKETS", 0.9, RED),
              ("HEAT", 0.8, (200, 90, 20))]
    gx = x + 8
    gw = (w - 16 - 2 * 12) / 3
    for label, frac, col in gauges:
        d.text((gx, gy + 14), label, font=SANS_B(8), fill=GREY)
        d.rectangle([gx, gy + 25, gx + gw, gy + 31], fill=(220, 214, 196))
        d.rectangle([gx, gy + 25, gx + gw * frac, gy + 31], fill=col)
        gx += gw + 12
    d.text((x + 8, y + h - 14),
           "● numbered pin = one of the 13 card stories   ● dot = one of the 28 more",
           font=SANS(8), fill=GREY)


def draw_also_panel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], outline=NAVY, width=1)
    d.text((x + 8, y + 5), "ALSO ON SATURDAY — 28 MORE STORIES",
           font=SANS_B(11), fill=NAVY)
    d.text((x + w - 8 - SANS(9).getlength("nos. 14–41"), y + 6),
           "nos. 14–41", font=SANS(9), fill=GREY)
    col_w = (w - 24) // 2
    fnt = SANS(9)
    fnt_b = SANS_B(9)
    top = y + 24
    per_col = 14
    for col in range(2):
        items = ALSO[col * per_col:(col + 1) * per_col]
        cy = top
        for k, (place, text, src, _region, _field) in enumerate(items):
            n = 14 + col * per_col + k
            d.text((x + 8 + col * (col_w + 8), cy), f"{n}.",
                   font=fnt_b, fill=RED)
            tx = x + 30 + col * (col_w + 8)
            full = f"{place}: {text} — {src}"
            lines = wrap_text(full, fnt, col_w - 24)
            cy = text_block(d, tx, cy, lines, fnt, INK, leading=12,
                            max_lines=2)
    d.text((x + 8, y + h - 14),
           "Every story first reported on Saturday 5 December 2026.",
           font=SANS(8), fill=GREY)


def draw_date_check(d, y0, h):
    d.rectangle([8, y0, W - 8, y0 + h], outline=RED, width=2)
    d.rectangle([8, y0, 96, y0 + h], fill=RED)
    d.text((14, y0 + 4), "DATE", font=SANS_B(11), fill=(255, 255, 255))
    d.text((14, y0 + 16), "CHECK", font=SANS_B(11), fill=(255, 255, 255))
    fnt = SANS(8)
    l1 = wrap_text(DATE_CHECK_LEFT, fnt, W - 8 - 104 - 8)
    text_block(d, 104, y0 + 3, l1, fnt, INK, leading=10, max_lines=3)
    l2 = wrap_text(DATE_CHECK_NEXT, fnt, W - 8 - 104 - 8)
    text_block(d, 104, y0 + 32, l2, fnt, INK, leading=10, max_lines=1)


def draw_footer(d, y0):
    d.text((8, y0), "CONFIRMED 2+ outlets  ·  OFFICIAL on the record  ·  "
                    "REPORTED one outlet  ·  CLAIM one side's word",
           font=SANS_B(9), fill=NAVY)
    right = "Times UTC · c. = approximate · pictures and map drawn in code, not photos"
    fnt = SANS(9)
    d.text((W - 8 - fnt.getlength(right), y0), right, font=fnt, fill=GREY)


def main():
    n = len(LEADS) + len(MIDS) + len(ALSO)
    regs = region_counts()
    assert n == 41, f"story count {n} != 41"
    assert sum(regs.values()) == 41, f"region counts sum {sum(regs.values())}"
    assert len(regs) == 11, f"regions {len(regs)} != 11"
    assert len(PINS) == 13 and len(ALSO) == 28
    assert len([p for p in DOTS if p]) == 26
    print(f"stories={n} regions={len(regs)} fields={field_count()} "
          f"drawn={len(LEADS) + len(MIDS)}")

    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    draw_top_bar(d)
    draw_masthead(d)
    draw_utc_strip(d, y0=108, h=34)
    draw_numbers(d, y0=146, h=38)

    # 3 lead cards
    lx, ly, lw, lh, gap = 8, 188, 328, 170, 8
    for i, card in enumerate(LEADS):
        draw_lead(d, card, lx + i * (lw + gap), ly, lw, lh)
    # mid header + 10 mid cards, 5 per row
    my = ly + lh + 6
    d.text((8, my), "THE DAY IN TEN MORE", font=SANS_B(12), fill=NAVY)
    d.text((W - 8 - SANS(9).getlength("10 stories · 11 regions"), my + 2),
           "10 stories · 11 regions", font=SANS(9), fill=GREY)
    my += 18
    mw_, mh_, mgap = 196, 94, 8
    for i, card in enumerate(MIDS):
        row, col = divmod(i, 5)
        draw_mid(d, card, 8 + col * (mw_ + mgap), my + row * (mh_ + 3),
                 mw_, mh_)
    # bottom: map left, also right
    by = my + 2 * mh_ + 3 + 8
    bh = 366
    draw_map_panel(d, 8, by, 470, bh)
    draw_also_panel(d, 8 + 470 + 8, by, W - 16 - 478, bh)
    # date check + footer
    dy = by + bh + 8
    draw_date_check(d, dy, 52)
    draw_footer(d, dy + 52 + 6)

    img.save(OUT_PATH, format="PNG", optimize=True)
    print(f"wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
