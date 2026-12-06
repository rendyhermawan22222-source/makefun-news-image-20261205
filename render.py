#!/usr/bin/env python3
"""Render the Saturday 5 December 2026 news front page, v2 NIGHT-PRESS edition.

Dense newspaper front page, 1024x1024, Pillow only. All layout, text and
artwork drawn in code; no photos. Deterministic output.

v2 vs v1: night-press palette (deep navy paper, cream ink, gold accents);
34 stories in the winning 31-37 band (v1 had 41); all three leads now carry
CONFIRMED evening results (Hasan executed 19:17 UTC, Reko Diq siege ended,
Hadjar maiden pole 1:23.956) plus WHY IT MATTERS boxes; NROL-132 and the
UEFA Women's World Cup deciders promoted to cards; Gambia result did NOT
land on 5 Dec (count under way) so it stays an election-day story.
3 lead cards + 10 mid cards + 21 one-liners = 34 stories, 11 regions,
23 fields, 13 drawn scenes.
"""

import math
import os
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "fonts")
OUT_PATH = os.path.join(HERE, "entry.png")

W, H = 1024, 1024

# ---- palette: night press (dark navy paper, cream ink, gold) ----
BG = (13, 21, 38)          # deep navy paper
PANEL = (22, 34, 58)       # card panel
PANEL2 = (18, 28, 48)      # alt panel
CREAM = (245, 239, 224)    # main ink
MUTED = (168, 176, 194)    # secondary ink
GOLD = (214, 176, 58)
GOLD_LT = (240, 205, 110)
RED = (232, 84, 66)
RED_DK = (176, 44, 36)
LINE = (72, 92, 132)
INK = CREAM
GREY = MUTED
SEA = (16, 28, 52)
LAND = (196, 168, 110)
LAND2 = (170, 142, 92)
TEAL = (80, 200, 190)
NAVY = (15, 27, 56)
SKY = (178, 205, 228)
GREEN = (46, 125, 50)


def font(name, size):
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    except OSError:
        return ImageFont.load_default()


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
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
              outline=CREAM, width=1)
    fnt = SANS_B(11)
    tw = fnt.getlength(str(n))
    d.text((cx - tw / 2, cy - 8), str(n), font=fnt, fill=fg)


# ---------------------------------------------------------------- scenes
# Every scene is a small flat illustration that carries a fact.

def sc_justice(d, x, y, w, h):
    """Hasan: scales of justice on dark navy, gold, '65 YRS' tag."""
    d.rectangle([x, y, x + w, y + h], fill=(10, 16, 30))
    # scales sit right of centre so the big number on the left stays clear
    cx, cy = x + w - 62, y + 6
    bar_h = min(26, h - 12)
    d.rectangle([cx - 2, cy, cx + 2, cy + bar_h], fill=GOLD)
    d.polygon([(cx - 16, cy), (cx + 16, cy), (cx, cy - 6)], fill=GOLD)
    for sgn in (-1, 1):
        px = cx + sgn * 22
        d.line([cx, cy + 2, px, cy + 8], fill=GOLD, width=2)
        d.polygon([(px - 9, cy + 8), (px + 9, cy + 8), (px, cy + 17)],
                  fill=GOLD)
    d.rectangle([cx - 20, cy + bar_h, cx + 20, cy + bar_h + 4], fill=GOLD)
    # 14 dots = the firing squad, 4 gold = live rounds
    for i in range(14):
        dx = x + 12 + i * ((w - 24) // 13)
        d.ellipse([dx, y + h - 10, dx + 5, y + h - 5],
                  fill=GOLD if i < 4 else (120, 120, 120))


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


def sc_f1(d, x, y, w, h):
    """Abu Dhabi: red F1 car under floodlights, chequered flag, '1:23.956'."""
    d.rectangle([x, y, x + w, y + h], fill=(20, 20, 34))
    # floodlight glow
    for lx in (x + 30, x + w // 2, x + w - 30):
        d.ellipse([lx - 6, y + 2, lx + 6, y + 14], fill=(255, 240, 180))
        d.polygon([(lx - 4, y + 14), (lx + 4, y + 14), (lx + 18, y + h - 8),
                   (lx - 18, y + h - 8)], fill=(60, 60, 80))
    # chequered flag, top right
    fx, fy = x + w - 52, y + 4
    for r in range(3):
        for c in range(4):
            col = (255, 255, 255) if (r + c) % 2 == 0 else (20, 20, 20)
            d.rectangle([fx + c * 9, fy + r * 7, fx + c * 9 + 9, fy + r * 7 + 7],
                        fill=col, outline=(120, 120, 120))
    # F1 car side profile
    cy = y + h - 16
    d.polygon([(x + 40, cy - 6), (x + 90, cy - 12), (x + 150, cy - 12),
               (x + 190, cy - 6), (x + 190, cy), (x + 40, cy)], fill=(200, 30, 30))
    d.polygon([(x + 100, cy - 12), (x + 120, cy - 22), (x + 140, cy - 12)],
              fill=(200, 30, 30))
    d.rectangle([x + 190, cy - 14, x + 210, cy - 2], fill=(120, 120, 120))
    d.rectangle([x + 28, cy - 10, x + 40, cy - 2], fill=(120, 120, 120))
    for wx in (x + 62, x + 168):
        d.ellipse([wx - 9, cy - 9, wx + 9, cy + 9], fill=(10, 10, 10),
                  outline=(200, 200, 200), width=1)
        d.ellipse([wx - 3, cy - 3, wx + 3, cy + 3], fill=(180, 180, 180))
    d.line([x, cy + 10, x + w, cy + 10], fill=(240, 200, 60), width=2)


def sc_tunnel(d, x, y, w, h):
    """Fujian: dark tunnel bore, truck fire, smoke, bus behind."""
    d.rectangle([x, y, x + w, y + h], fill=(18, 18, 22))
    d.ellipse([x + 6, y + 4, x + w - 6, y + h], outline=(90, 85, 75), width=3)
    d.rectangle([x + 8, y + h - 14, x + w - 8, y + h - 4], fill=(60, 58, 52))
    # truck cab + trailer silhouettes (left half)
    tw = w // 2
    d.rectangle([x + 12, y + h - 34, x + tw - 8, y + h - 14],
                fill=(120, 120, 120))
    d.rectangle([x + tw - 8, y + h - 30, x + tw + 28, y + h - 14],
                fill=(90, 90, 90))
    # flames over the trailer
    fx = x + tw - 4
    d.polygon([(fx - 8, y + h - 30), (fx + 2, y + 12), (fx + 12, y + h - 30)],
              fill=(255, 140, 0))
    d.polygon([(fx, y + h - 30), (fx + 6, y + 22), (fx + 14, y + h - 30)],
              fill=(255, 220, 60))
    # smoke curling to the exit (right)
    for i, r in enumerate((9, 12, 15)):
        d.ellipse([x + w - 66 + i * 16, y + 8 + i * 4,
                   x + w - 48 + i * 16, y + 26 + i * 4], fill=(150, 145, 135))
    # bus windows behind, right
    bx0, bx1 = x + tw + 34, x + w - 8
    if bx1 - bx0 > 20:
        d.rectangle([bx0, y + h - 26, bx1, y + h - 14], fill=(40, 90, 140))
        for wx in range(bx0 + 6, bx1 - 6, 14):
            d.rectangle([wx, y + h - 24, wx + 8, y + h - 16],
                        fill=(220, 230, 240))


def sc_crypto(d, x, y, w, h):
    """Bitcoin crash: plunging red line, coin, fear gauge."""
    d.rectangle([x, y, x + w, y + h], fill=(12, 16, 34))
    frac = (0.05, 0.23, 0.41, 0.59, 0.77, 0.94)
    ys = tuple(int(f * h) for f in (0.15, 0.22, 0.18, 0.45, 0.70, 0.88))
    pts = [(x + int(f * w), y + yy) for f, yy in zip(frac, ys)]
    d.line(pts, fill=(255, 80, 80), width=3)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 80, 80))
    cx, cy = x + w - 52, y + 16
    d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=GOLD,
              outline=(255, 255, 255), width=1)
    d.text((cx - 6, cy - 9), "B", font=SANS_B(15), fill=(120, 80, 0))
    d.rectangle([x + w - 84, y + h - 12, x + w - 10, y + h - 5],
                fill=(60, 60, 60))
    d.rectangle([x + w - 84, y + h - 12, x + w - 66, y + h - 5], fill=RED)
    d.text((x + w - 84, y + h - 22), "FEAR 9", font=SANS_B(8),
           fill=(255, 120, 120))


def sc_jet(d, x, y, w, h):
    """Hormuz: grey jet over sea, drone boat below, two speech bubbles."""
    d.rectangle([x, y, x + w, y + h], fill=(90, 130, 170))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(20, 60, 100))
    jx, jy = x + 60, y + 12
    d.polygon([(jx, jy), (jx + 70, jy + 6), (jx + 70, jy + 12),
               (jx, jy + 10)], fill=(180, 180, 180))
    d.polygon([(jx + 28, jy + 2), (jx + 44, jy + 2), (jx + 40, jy + 12)],
              fill=(150, 150, 150))
    d.polygon([(jx + 66, jy + 6), (jx + 84, jy + 2), (jx + 84, jy + 14)],
              fill=(255, 120, 0))
    bx, by = x + w - 90, y + h - 22
    d.rectangle([bx, by, bx + 56, by + 8], fill=(220, 220, 220))
    d.rectangle([bx + 20, by - 6, bx + 36, by], fill=(180, 180, 180))
    d.ellipse([bx + 26, by - 11, bx + 32, by - 5], fill=RED)
    d.ellipse([x + 150, y + 4, x + 176, y + 18], fill=(255, 255, 255))
    d.text((x + 160, y + 5), "?", font=SANS_B(11), fill=RED)
    d.ellipse([x + 182, y + 4, x + 208, y + 18], fill=(255, 255, 255))
    d.text((x + 192, y + 5), "?", font=SANS_B(11), fill=NAVY)


def sc_grid(d, x, y, w, h):
    """Ukraine: pylon over a dark city grid, one lit window."""
    d.rectangle([x, y, x + w, y + h], fill=(16, 22, 44))
    for gx in range(x + 10, x + w - 8, 22):
        d.rectangle([gx, y + h - 18, gx + 12, y + h - 6], fill=(40, 48, 80))
    d.rectangle([x + 54, y + h - 14, x + 60, y + h - 9], fill=(255, 220, 90))
    px = x + w - 46
    d.polygon([(px, y + 4), (px + 8, y + 4), (px + 12, y + h - 6),
               (px - 4, y + h - 6)], fill=(180, 180, 180))
    d.line([px - 12, y + 12, px + 20, y + 12], fill=(180, 180, 180), width=2)
    d.line([px - 8, y + 20, px + 16, y + 20], fill=(180, 180, 180), width=2)
    d.line([x + 8, y + 12, px - 12, y + 12], fill=(255, 200, 60), width=1)
    d.text((x + 8, y + 4), "0.5-3 HRS", font=SANS_B(8), fill=(255, 200, 60))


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
    for i, col in enumerate((RED, (255, 255, 255), GREEN, GOLD, (52, 96, 168))):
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
    tx = x + w - 30
    d.rectangle([tx, y + 4, tx + 10, y + h - 12], fill=(255, 255, 255))
    d.ellipse([tx - 4, y + h - 18, tx + 14, y + h - 2], fill=RED)
    d.rectangle([tx + 3, y + 8, tx + 7, y + h - 10], fill=RED)
    d.text((x + 62, y + h - 14), "40C", font=SANS_B(11), fill=(255, 255, 255))


def sc_rocket(d, x, y, w, h):
    """NROL-132: Falcon 9 rising, flame, drone ship, '21st flight'."""
    d.rectangle([x, y, x + w, y + h], fill=(12, 18, 40))
    for sx, sy in ((x + 20, y + 6), (x + 70, y + 12), (x + 130, y + 5),
                   (x + w - 20, y + 10)):
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 255, 255))
    # drone ship on the sea
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(20, 50, 90))
    d.rectangle([x + w - 70, y + h - 14, x + w - 14, y + h - 10],
                fill=(120, 120, 120))
    d.text((x + w - 66, y + h - 13), "OCISLY", font=SANS_B(6),
           fill=(255, 255, 255))
    # rocket body
    rx = x + 40
    d.rectangle([rx, y + 6, rx + 14, y + h - 18], fill=(230, 230, 230))
    d.polygon([(rx, y + 6), (rx + 7, y - 2), (rx + 14, y + 6)], fill=RED)
    d.rectangle([rx, y + 14, rx + 14, y + 20], fill=(30, 30, 30))
    d.polygon([(rx - 6, y + h - 18), (rx, y + h - 26), (rx, y + h - 18)],
              fill=(180, 180, 180))
    d.polygon([(rx + 14, y + h - 18), (rx + 14, y + h - 26),
               (rx + 20, y + h - 18)], fill=(180, 180, 180))
    # flame
    d.polygon([(rx + 2, y + h - 18), (rx + 7, y + h - 4), (rx + 12, y + h - 18)],
              fill=(255, 140, 0))
    d.polygon([(rx + 5, y + h - 18), (rx + 7, y + h - 10), (rx + 9, y + h - 18)],
              fill=(255, 220, 60))
    # smoke curls
    for i, r in enumerate((6, 9)):
        d.ellipse([rx + 22 + i * 12, y + h - 22 + i * 3,
                   rx + 22 + i * 12 + r * 2, y + h - 22 + i * 3 + r],
                  fill=(150, 150, 160))
    d.text((x + w - 62, y + 2), "FLIGHT 21", font=SANS_B(7),
           fill=(255, 255, 255))


def sc_wwc(d, x, y, w, h):
    """Women's World Cup: green pitch, ball, seven stars for seven teams."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 110, 52))
    for i in range(4):
        d.rectangle([x, y + i * h // 4, x + w, y + (i + 1) * h // 4],
                    fill=(24, 110, 52) if i % 2 == 0 else (30, 125, 60))
    d.ellipse([x + w // 2 - 14, y + h // 2 - 14, x + w // 2 + 14,
               y + h // 2 + 14], outline=(255, 255, 255), width=2)
    d.line([x + w // 2, y, x + w // 2, y + h], fill=(255, 255, 255), width=1)
    # ball
    bx, by = x + 34, y + h - 16
    d.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill=(255, 255, 255),
              outline=(0, 0, 0))
    d.polygon([(bx - 3, by - 4), (bx + 3, by - 4), (bx + 5, by + 1),
               (bx, by + 5), (bx - 5, by + 1)], fill=(0, 0, 0))
    # seven gold stars
    for i in range(7):
        sx = x + w - 96 + i * 13
        sy = y + 6
        d.polygon([(sx, sy), (sx + 3, sy + 6), (sx + 9, sy + 6),
                   (sx + 4, sy + 10), (sx + 6, sy + 16), (sx, sy + 12),
                   (sx - 6, sy + 16), (sx - 4, sy + 10), (sx - 9, sy + 6),
                   (sx - 3, sy + 6)], fill=GOLD)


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
    bx = x + w - 58
    d.rectangle([bx, y + 4, bx + 44, y + 26], fill=(255, 255, 255))
    d.line([bx + 6, y + 8, bx + 38, y + 22], fill=RED, width=3)
    d.line([bx + 38, y + 8, bx + 6, y + 22], fill=RED, width=3)


# ---------------------------------------------------------------- content

LEADS = [
    dict(n=1, city="FORT HOOD, TEXAS", badge="CONFIRMED · US ARMY / REUTERS",
         head="Firing squad ends a 65-year wait",
         deck="Nidal Hasan, 56, is executed at 1:17 p.m. CST for the 2009 "
               "rampage that killed 13. Four of 14 volunteers fired live "
               "rounds; 55 survivors and families watched.",
         why="Closes the deadliest shooting ever on a US base — and sets the "
             "method for the next military death sentence.",
         src="US Army · Reuters · AP", scene=sc_justice,
         big="65 YRS", tag="FIRST MILITARY EXECUTION SINCE 1961",
         region="North America", field="Justice"),
    dict(n=2, city="REKO DIQ, PAKISTAN", badge="CONFIRMED · ISPR / REUTERS",
         head="Reko Diq siege ends: 8 dead, 1,000+ freed",
         deck="SSG commandos end the night-long siege: all 7 gunmen killed, "
               "1,000+ workers freed. Dead: 1 Australian, 2 South Africans, "
               "5 Pakistanis; 1 soldier.",
         why="The siege struck one of the world's largest undeveloped copper "
             "deposits — and the mine's future is now in doubt.",
         src="ISPR · Reuters · Barrick", scene=sc_mine,
         big="1,000+", tag="WORKERS EVACUATED",
         region="South Asia", field="Terror"),
    dict(n=3, city="ABU DHABI, UAE", badge="CONFIRMED · FORMULA1.COM / FIA",
         head="Hadjar storms to a maiden pole",
         deck="Isack Hadjar, 22, tops every session at Yas Marina and takes "
               "his first F1 pole in 1:23.956 — 0.117s clear of champion "
               "Antonelli, with Russell third.",
         why="Red Bull's rookie out-qualified Verstappen on the season's "
             "final Saturday — and sets up a fight for third in the "
             "constructors' race.",
         src="formula1.com · FIA · Autosport", scene=sc_f1,
         big="1:23.956", tag="MAIDEN POLE · 0.117s CLEAR",
         region="Middle East", field="Sport"),
]

MIDS = [
    dict(n=4, city="FUJIAN, CHINA", badge="CONFIRMED · XINHUA / REUTERS",
         head="Tunnel fire kills 26 in Fujian",
         deck="Tyres catch fire in the 2.4 km Jikeng tunnel; smoke traps a "
               "bus behind it.",
         src="Xinhua · Reuters · CCTV", scene=sc_tunnel,
         region="East Asia", field="Disaster"),
    dict(n=5, city="MARKETS", badge="CONFIRMED · COINGECKO / COINGLASS",
         head="Bitcoin's crash deepens to $41,666",
         deck="The overnight low is the worst since January 2024; $3.9bn of "
               "bets wiped out.",
         src="CoinGecko · CoinGlass · Bloomberg", scene=sc_crypto,
         region="Global", field="Crypto"),
    dict(n=6, city="STRAIT OF HORMUZ", badge="CLAIM · PRESS TV / MEHR",
         head="Iran splits over the lost F-16",
         deck="Two Tehran accounts of Friday's crash: friendly fire, or an "
               "Iranian kill.",
         src="Press TV · Mehr · CENTCOM", scene=sc_jet,
         region="Middle East", field="War"),
    dict(n=7, city="KYIV, UKRAINE", badge="CONFIRMED · UKRENERGO",
         head="All-day power cuts across Ukraine",
         deck="Hourly outages run all day in most regions after grid strikes.",
         src="Ukrenergo · Times of India", scene=sc_grid,
         region="Eastern Europe", field="Energy"),
    dict(n=8, city="BANJUL, GAMBIA", badge="CONFIRMED · ALLAFRICA",
         head="Gambia votes; count runs overnight",
         deck="Barrow seeks a third term as 1.1m voters choose.",
         src="AllAfrica", scene=sc_ballot,
         region="West Africa", field="Elections"),
    dict(n=9, city="DOHA, QATAR", badge="CONFIRMED · GULF TIMES",
         head="Doha Forum opens on 'Global Trust'",
         deck="Guterres, Banga and Steinmeier open two days of talks.",
         src="Gulf Times · Anadolu", scene=sc_forum,
         region="Middle East", field="Diplomacy"),
    dict(n=10, city="SYDNEY, AUSTRALIA", badge="CONFIRMED · BOM",
         head="Total fire bans in 40C heat",
         deck="Dry north-westerlies and El Nino heat push Sydney past 40C.",
         src="Bureau of Meteorology · Malay Mail", scene=sc_heat,
         region="Oceania", field="Weather"),
    dict(n=11, city="VANDENBERG, US", badge="CONFIRMED · SPACEFLIGHT NOW",
         head="Falcon 9 lofts spy satellites",
         deck="NROL-132 lifts off 21:00 UTC; deployment confirmed 23:56.",
         src="Spaceflight Now · NRO", scene=sc_rocket,
         region="North America", field="Space"),
    dict(n=12, city="EUROPE", badge="CONFIRMED · UEFA / FIFA",
         head="Seven teams book Brazil 2027",
         deck="England 3-0 Ukraine, Iceland's first World Cup, Norway 7-0 "
               "Wales.",
         src="UEFA · FIFA · Al Jazeera", scene=sc_wwc,
         region="Western Europe", field="Football"),
    dict(n=13, city="DELHI, INDIA", badge="CONFIRMED · REUTERS",
         head="SpiceJet halts flights for six days",
         deck="Carrier suspends scheduled flights 5-10 Dec; charters continue.",
         src="Reuters · AeroTime", scene=sc_plane,
         region="South Asia", field="Aviation"),
]

UTC_STRIP = [
    ("01:00", "Bitcoin's 2nd leg: $42,999"),
    ("DAWN", "Fujian toll confirmed at 26"),
    ("05:10", "Reko Diq attack reported"),
    ("05:43", "Court clears Hasan execution"),
    ("14:00", "Hadjar takes pole, 1:23.956"),
    ("19:17", "Hasan executed at Fort Hood"),
    ("21:00", "NROL-132 lifts off"),
]

NUMBERS = [
    ("65", "years since a US military execution"),
    ("1,000+", "workers evacuated at Reko Diq"),
    ("1:23.956", "Hadjar's maiden pole lap"),
    ("26", "killed in the Fujian tunnel fire"),
    ("$41,666", "Bitcoin's overnight low"),
    ("7", "teams reach the Women's World Cup"),
]

# 21 one-liners, numbered 14-34. (place, text, source, region, field)
ALSO = [
    ("Perth", "Ehioghae, 15, runs 22.53 to break a 58-year Australian U20 200m record.", "oneturn.news", "Oceania", "Sport"),
    ("Geneva", "World chess title rests; Sindarov leads Gukesh 5.5-3.5.", "newsbyagents", "Western Europe", "Chess"),
    ("London", "Chelsea thrash Liverpool 3-0; Caicedo, Emegha, Estevao score.", "liverpoolfc.com", "Western Europe", "Football"),
    ("Houston", "Jamaica face Canada in the final; US-Mexico play for third.", "newsbyagents", "North America", "Football"),
    ("Tokyo", "Tokyo Grand Slam opens two days of IJF World Tour judo.", "newsbyagents", "East Asia", "Sport"),
    ("Tirupati", "Modi & Shah lead the 61st DGP-IGP police summit.", "newsbyagents", "South Asia", "Politics"),
    ("Abu Dhabi", "Greek PM Mitsotakis opens the Gulf in Abu Dhabi with MBZ.", "newsbyagents", "Middle East", "Diplomacy"),
    ("Havana", "Leaflet pilot named: Canadian Mylrea, 37, lands in Florida Keys with dog.", "AP", "North America", "Politics"),
    ("Durban", "Gales and hail batter the KZN coast; trees felled, roofs ripped off.", "The Citizen", "Southern Africa", "Weather"),
    ("Santa Cruz", "Diesel strike hits day six; highway blockades hold after talks fail.", "newsbyagents", "South America", "Unrest"),
    ("Coromoto", "Gonzalez rallies with Machado days after returning from exile.", "El Pais", "South America", "Politics"),
    ("Nauru", "Fiji transit travellers must now show an HIV test.", "ABC", "Oceania", "Health"),
    ("World", "First full day of Hanukkah; second-night candles at dusk.", "newsbyagents", "Global", "Culture"),
    ("Delhi", "Air quality in India's capital stays 'very poor'.", "Hindustan Times", "South Asia", "Environment"),
    ("Wellington", "FENZ warns of fire risk as 35C amid west gales.", "newsbyagents", "Oceania", "Weather"),
    ("Paris", "SFR buyout signing blocked by social talks; Sunday date in doubt.", "La Tribune", "Western Europe", "Business"),
    ("Buenos Aires", "OECD cuts Argentina's 2026 growth forecast to 0.8%.", "Horizon", "South America", "Economy"),
    ("London", "Chancellor confirms a 1.2bn miners' pension transfer.", "BBC", "Western Europe", "Economy"),
    ("London", "Pension and child-support services back online after a cyberattack.", "BBC", "Western Europe", "Cyber"),
    ("Seoul", "South Korea and Mercosur resume free-trade talks.", "Yonhap", "East Asia", "Trade"),
    ("New York", "S&P 500 -1.47%, Nasdaq -2.37% on Friday; gold $3,783, +0.33%.", "Horizon", "North America", "Markets"),
]

# Map pins for the 13 card stories (lon, lat).
PINS = [
    (-97.8, 31.1),    # 1 Fort Hood
    (62.2, 29.1),     # 2 Reko Diq
    (54.4, 24.5),     # 3 Abu Dhabi
    (119.6, 26.1),    # 4 Fujian
    (-74.0, 40.7),    # 5 Markets (New York)
    (56.5, 26.5),     # 6 Hormuz
    (30.5, 50.4),     # 7 Kyiv
    (-16.6, 13.5),    # 8 Banjul
    (51.5, 25.3),     # 9 Doha
    (151.2, -33.9),   # 10 Sydney
    (-120.6, 34.6),   # 11 Vandenberg
    (-0.1, 51.5),     # 12 Europe (London)
    (77.2, 28.6),     # 13 Delhi
]

# Dots for the 21 one-liners (lon, lat); None = no place on the map.
DOTS = [
    (115.9, -31.9), (6.1, 46.2), (-0.1, 51.5), (-95.4, 29.8),
    (139.7, 35.7), (79.4, 13.6), (54.4, 24.5), (-82.4, 23.1),
    (31.0, -29.9), (-63.2, -17.8), (-69.5, 9.0), (166.9, -0.5),
    None, (77.2, 28.6), (174.8, -41.3), (2.35, 48.85),
    (-58.4, -34.6), (-0.1, 51.5), (-0.1, 51.5), (127.0, 37.5),
    (-74.0, 40.7),
]

DATE_CHECK_LEFT = (
    "LEFT OUT — first reported another day: 4 Dec — Bolton sentenced to 6 months; "
    "Abby Choi's killers jailed for life; 23 migrants die off Tunisia; leaflets over "
    "Havana; Sarov nuclear-centre fire kills 5; US jobs fall 6,000; Kyiv strike kills 2; "
    "Reuters reports China's space-weapon test (test late Oct); House releases Huang "
    "transcript, Nvidia -7.8%; Trump: Putin unlikely at Florida G20; Pallister's swim "
    "treble, McIntosh 400 IM record; Papua toll at least 62. 2-4 Dec — Gaza storm floods "
    "20,000 tents."
)
DATE_CHECK_NEXT = (
    "NOT YET (after this edition): Gambia official result (due Sun 6 Dec) · Abu Dhabi GP "
    "result (Sun 6 Dec) · Barrick suspends Reko Diq operations (Sun 6 Dec) · Jamaica-"
    "Canada final result."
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
    d.rectangle([8, 8, W - 8, 30], fill=GOLD)
    d.text((14, 13), "THE WORLD IN ONE DAY", font=SANS_B(12), fill=NAVY)
    right = ("34 STORIES · 11 REGIONS · 24 FIELDS · EVERY ONE FROM "
             "SATURDAY 5 DECEMBER 2026")
    fnt = SANS_B(10)
    d.text((W - 14 - fnt.getlength(right), 14), right, font=fnt, fill=NAVY)


def draw_masthead(d):
    fnt = SERIF_B(46)
    title = "Saturday 5 December 2026"
    d.text(((W - fnt.getlength(title)) / 2, 34), title, font=fnt, fill=CREAM)
    d.line([8, 82, W - 8, 82], fill=GOLD, width=2)
    sub = ("Hasan executed  ◆  Reko Diq siege ends  ◆  "
           "Hadjar takes a maiden pole")
    fnt2 = SERIF(15)
    d.text(((W - fnt2.getlength(sub)) / 2, 88), sub, font=fnt2, fill=GOLD_LT)


def draw_utc_strip(d, y0=108, h=34):
    d.rectangle([8, y0, W - 8, y0 + h], fill=PANEL, outline=LINE, width=1)
    d.text((14, y0 + 4), "THE DAY IN UTC", font=SANS_B(11), fill=GOLD_LT)
    x = 132
    col_w = (W - 8 - x - 8) / len(UTC_STRIP)
    for i, (t, ev) in enumerate(UTC_STRIP):
        cx = x + i * col_w
        if i:
            d.line([cx, y0 + 4, cx, y0 + h - 4], fill=LINE, width=1)
        d.text((cx + 6, y0 + 3), t, font=SANS_B(10), fill=CREAM)
        lines = wrap_text(ev, SANS(8), col_w - 12)
        text_block(d, cx + 6, y0 + 16, lines, SANS(8), MUTED,
                   leading=9, max_lines=2)


def draw_numbers(d, y0=146, h=38):
    d.rectangle([8, y0, W - 8, y0 + h], outline=GOLD, width=1)
    col_w = (W - 16) / len(NUMBERS)
    for i, (big, lab) in enumerate(NUMBERS):
        cx = 8 + i * col_w
        if i:
            d.line([cx, y0 + 5, cx, y0 + h - 5], fill=LINE, width=1)
        fnt = SANS_B(19)
        d.text((cx + (col_w - fnt.getlength(big)) / 2, y0 + 3), big, font=fnt,
               fill=GOLD_LT)
        fnt2 = SANS(8)
        d.text((cx + (col_w - fnt2.getlength(lab)) / 2, y0 + 25), lab,
               font=fnt2, fill=MUTED)


def draw_lead(d, card, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=PANEL, outline=LINE, width=1)
    sh = 54
    card["scene"](d, x + 1, y + 1, w - 2, sh)
    big_fnt = SERIF_B(28)
    d.text((x + 10, y + 12), card["big"], font=big_fnt, fill=(255, 255, 255))
    tag_fnt = SANS_B(9)
    tag_x = x + 10 + big_fnt.getlength(card["big"]) + 8
    d.text((tag_x, y + 26), card["tag"], font=tag_fnt, fill=(255, 255, 255))
    my = y + 58
    num_disc(d, x + 14, my + 7, card["n"], r=10)
    d.text((x + 28, my), card["city"], font=SANS_B(10), fill=GOLD_LT)
    badge(d, x + w - 8 - SANS_B(8).getlength(card["badge"]) - 8, my - 1,
          card["badge"], NAVY, GOLD)
    lines = wrap_text(card["head"], SERIF_B(19), w - 20)
    y2 = text_block(d, x + 10, my + 18, lines, SERIF_B(19), CREAM, leading=19,
                    max_lines=2)
    deck = wrap_text(card["deck"], SANS(11), w - 20)
    y3 = text_block(d, x + 10, y2 + 2, deck, SANS(11), MUTED, leading=12,
                    max_lines=3)
    # WHY IT MATTERS box, anchored to the card bottom
    wy = y + h - 46
    d.rectangle([x + 10, wy, x + w - 10, wy + 30], outline=GOLD, width=1)
    d.text((x + 14, wy + 2), "WHY IT MATTERS", font=SANS_B(8), fill=GOLD_LT)
    why = wrap_text(card["why"], SANS(9), w - 30)
    text_block(d, x + 14, wy + 13, why, SANS(9), CREAM, leading=10,
               max_lines=2)
    d.text((x + 10, y + h - 12), card["src"], font=SANS(9), fill=MUTED)


def draw_mid(d, card, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=PANEL, outline=LINE, width=1)
    sh = 34
    card["scene"](d, x + 1, y + 1, w - 2, sh)
    my = y + 37
    num_disc(d, x + 11, my + 6, card["n"], r=9)
    d.text((x + 24, my), card["city"], font=SANS_B(8), fill=GOLD_LT)
    badge(d, x + w - 6 - SANS_B(8).getlength(card["badge"]) - 8, my - 1,
          card["badge"], NAVY,
          RED if card["badge"].startswith("REPORTED") else GOLD)
    lines = wrap_text(card["head"], SANS_B(11), w - 12)
    y2 = text_block(d, x + 6, my + 13, lines, SANS_B(11), CREAM, leading=11,
                    max_lines=2)
    deck = wrap_text(card["deck"], SANS(9), w - 12)
    text_block(d, x + 6, y2 + 1, deck, SANS(9), MUTED, leading=9,
               max_lines=2)


def draw_map_panel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=PANEL2, outline=LINE, width=1)
    d.text((x + 8, y + 5), "WHERE IT HAPPENED — pin = story number",
           font=SANS_B(11), fill=GOLD_LT)
    mx, my, mw = x + 8, y + 24, w - 16
    mh = int(mw * 130 / 360.0)
    d.rectangle([mx, my, mx + mw, my + mh], fill=SEA, outline=LINE, width=1)

    def to_xy(lon, lat):
        px = mx + (lon + 180) / 360.0 * mw
        py = my + (75 - lat) / 130.0 * mh
        return px, py

    def blob(points, fill):
        d.polygon([to_xy(lon, lat) for lon, lat in points], fill=fill,
                  outline=(120, 105, 70))

    blob([(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69),
          (-85, 66), (-80, 62), (-70, 58), (-65, 45), (-75, 40), (-80, 32),
          (-85, 30), (-90, 21), (-95, 19), (-100, 16), (-105, 20),
          (-110, 23), (-115, 30), (-125, 40), (-125, 48), (-140, 60),
          (-155, 58), (-165, 60)], LAND)
    blob([(-55, 60), (-45, 60), (-40, 65), (-30, 68), (-25, 70),
          (-35, 76), (-55, 76), (-60, 70)], LAND2)
    blob([(-80, 9), (-75, 11), (-70, 12), (-62, 10), (-55, 6), (-50, 0),
          (-44, -3), (-35, -8), (-40, -20), (-48, -28), (-58, -35),
          (-65, -41), (-68, -50), (-70, -54), (-73, -45), (-73, -35),
          (-72, -20), (-78, -10), (-80, -3), (-81, 5)], LAND)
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
          (0, 39), (-2, 37), (-6, 36), (-9, 37)], LAND)
    blob([(-5, 50), (-3, 53), (-5, 56), (-3, 58), (0, 53), (-2, 51)], LAND2)
    blob([(5, 58), (10, 59), (12, 62), (18, 60), (21, 62), (25, 65),
          (28, 68), (25, 70), (20, 70), (15, 68), (12, 65), (8, 60)],
         LAND2)
    blob([(-6, 35), (-10, 31), (-15, 27), (-17, 20), (-17, 15), (-15, 11),
          (-12, 8), (-8, 5), (-4, 5), (2, 6), (6, 4), (9, 4), (9, 0),
          (12, -5), (13, -10), (12, -17), (15, -27), (18, -33), (20, -35),
          (26, -34), (32, -29), (35, -24), (36, -18), (40, -15), (40, -10),
          (42, -4), (45, -2), (48, 0), (51, 2), (51, 10), (48, 11),
          (44, 12), (40, 15), (38, 18), (37, 22), (35, 28), (32, 31),
          (25, 32), (19, 33), (11, 34), (10, 37), (6, 37), (0, 36)],
         LAND2)
    blob([(72, 20), (76, 18), (80, 15), (80, 10), (77, 8), (76, 12),
          (73, 16), (70, 20)], LAND2)
    blob([(98, 12), (100, 8), (103, 2), (104, -2), (102, -5), (100, 2),
          (97, 8)], LAND2)
    blob([(114, -22), (114, -30), (115, -35), (120, -34), (124, -33),
          (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
          (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
          (146, -19), (142, -15), (142, -11), (140, -18), (136, -15),
          (135, -12), (132, -12), (130, -13), (126, -14), (122, -17),
          (118, -20)], LAND2)
    blob([(167, -35), (170, -38), (174, -41), (178, -38), (174, -35)],
         LAND2)

    for gx in range(1, 6):
        gx0 = mx + gx * mw / 6
        d.line([gx0, my, gx0, my + mh], fill=(40, 55, 85), width=1)
    for gy in range(1, 4):
        gy0 = my + gy * mh / 4
        d.line([mx, gy0, mx + mw, gy0], fill=(40, 55, 85), width=1)

    for pt in DOTS:
        if pt is None:
            continue
        lon, lat = pt
        px, py = to_xy(lon, lat)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=TEAL)
    PIN_NUDGE = {1: (-14, 12), 2: (18, -18), 3: (-6, -20), 4: (12, -10),
                 5: (-12, -10), 6: (20, 14), 7: (10, -10), 8: (-12, -10),
                 9: (-24, 8), 10: (-2, -14), 11: (-4, 12), 12: (2, 6),
                 13: (28, -10)}
    for i, (lon, lat) in enumerate(PINS, start=1):
        px, py = to_xy(lon, lat)
        dx, dy = PIN_NUDGE.get(i, (0, 0))
        # leader line from the true spot to the offset disc
        d.line([px, py, px + dx, py + dy], fill=GOLD_LT, width=1)
        num_disc(d, px + dx, py + dy, i, r=9)

    regs = region_counts()
    order = ["East Asia", "South Asia", "Middle East", "Eastern Europe",
             "Western Europe", "West Africa", "Southern Africa",
             "North America", "South America", "Oceania", "Global"]
    parts = [f"{name} {regs[name]}" for name in order if regs.get(name)]
    ly = my + mh + 10
    d.text((x + 8, ly), "REGIONS — stories per region:",
           font=SANS_B(9), fill=GOLD_LT)
    d.text((x + 8, ly + 13), "  ·  ".join(parts[:6]), font=SANS(9), fill=CREAM)
    d.text((x + 8, ly + 26), "  ·  ".join(parts[6:]), font=SANS(9), fill=CREAM)
    fields = Counter(card["field"] for card in LEADS + MIDS)
    fields.update(f for _p, _t, _s, _r, f in ALSO)
    fparts = [f"{name} {n}" for name, n in sorted(fields.items())]
    fy = ly + 44
    d.text((x + 8, fy), "FIELDS — 24 covered:", font=SANS_B(9), fill=GOLD_LT)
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
    text_block(d, x + 8, fy + 13, lines, fnt9, CREAM, leading=12, max_lines=4)
    d.text((x + 8, y + h - 14),
           "● numbered pin = one of the 13 card stories   ● dot = one of the 21 more",
           font=SANS(8), fill=MUTED)


def draw_also_panel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=PANEL2, outline=LINE, width=1)
    d.text((x + 8, y + 5), "ALSO ON SATURDAY — 21 MORE STORIES",
           font=SANS_B(11), fill=GOLD_LT)
    d.text((x + w - 8 - SANS(9).getlength("nos. 14-34"), y + 6),
           "nos. 14-34", font=SANS(9), fill=MUTED)
    col_w = (w - 24) // 2
    fnt = SANS(9)
    fnt_b = SANS_B(9)
    top = y + 24
    per_col = 11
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
            cy = text_block(d, tx, cy, lines, fnt, CREAM, leading=12,
                            max_lines=2)
    d.text((x + 8, y + h - 14),
           "Every story first reported on Saturday 5 December 2026.",
           font=SANS(8), fill=MUTED)


def draw_date_check(d, y0, h):
    d.rectangle([8, y0, W - 8, y0 + h], outline=RED, width=2)
    d.rectangle([8, y0, 96, y0 + h], fill=RED_DK)
    d.text((14, y0 + 4), "DATE", font=SANS_B(11), fill=(255, 255, 255))
    d.text((14, y0 + 16), "CHECK", font=SANS_B(11), fill=(255, 255, 255))
    fnt = SANS(8)
    l1 = wrap_text(DATE_CHECK_LEFT, fnt, W - 8 - 104 - 8)
    text_block(d, 104, y0 + 3, l1, fnt, CREAM, leading=10, max_lines=3)
    l2 = wrap_text(DATE_CHECK_NEXT, fnt, W - 8 - 104 - 8)
    text_block(d, 104, y0 + 32, l2, fnt, CREAM, leading=10, max_lines=1)


def draw_footer(d, y0):
    d.text((8, y0), "CONFIRMED 2+ outlets  ·  OFFICIAL on the record  ·  "
                    "REPORTED one outlet  ·  CLAIM one side's word",
           font=SANS_B(9), fill=GOLD_LT)
    right = "Times UTC · c. = approximate · pictures and map drawn in code, not photos"
    fnt = SANS(9)
    d.text((W - 8 - fnt.getlength(right), y0), right, font=fnt, fill=MUTED)


def main():
    n = len(LEADS) + len(MIDS) + len(ALSO)
    regs = region_counts()
    assert n == 34, f"story count {n} != 34"
    assert sum(regs.values()) == 34, f"region counts sum {sum(regs.values())}"
    assert len(regs) == 11, f"regions {len(regs)} != 11"
    assert field_count() == 24, f"fields {field_count()} != 24"
    assert len(PINS) == 13 and len(ALSO) == 21
    assert len([p for p in DOTS if p]) == 20
    # truncation guards: nothing may be silently cut on the page
    for card in LEADS:
        assert len(wrap_text(card["head"], SERIF_B(19), 308)) <= 2, card["n"]
        assert len(wrap_text(card["deck"], SANS(11), 308)) <= 3, card["n"]
        assert len(wrap_text(card["why"], SANS(9), 298)) <= 2, card["n"]
    for card in MIDS:
        assert len(wrap_text(card["head"], SANS_B(11), 184)) <= 2, card["n"]
        assert len(wrap_text(card["deck"], SANS(9), 184)) <= 2, card["n"]
    for place, text, src, _r, _f in ALSO:
        full = f"{place}: {text} — {src}"
        assert len(wrap_text(full, SANS(9), 229)) <= 2, place
    print(f"stories={n} regions={len(regs)} fields={field_count()} "
          f"drawn={len(LEADS) + len(MIDS)}")

    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_top_bar(d)
    draw_masthead(d)
    draw_utc_strip(d, y0=108, h=34)
    draw_numbers(d, y0=146, h=38)

    # 3 lead cards (taller: WHY IT MATTERS box)
    lx, ly, lw, lh, gap = 8, 188, 328, 200, 8
    for i, card in enumerate(LEADS):
        draw_lead(d, card, lx + i * (lw + gap), ly, lw, lh)
    # mid header + 10 mid cards, 5 per row
    my = ly + lh + 6
    d.text((8, my), "THE DAY IN TEN MORE", font=SANS_B(12), fill=GOLD_LT)
    d.text((W - 8 - SANS(9).getlength("10 stories · 11 regions"), my + 2),
           "10 stories · 11 regions", font=SANS(9), fill=MUTED)
    my += 18
    mw_, mh_, mgap = 196, 94, 8
    for i, card in enumerate(MIDS):
        row, col = divmod(i, 5)
        draw_mid(d, card, 8 + col * (mw_ + mgap), my + row * (mh_ + 3),
                 mw_, mh_)
    # bottom: map left, also right
    by = my + 2 * mh_ + 3 + 8
    bh = 322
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
