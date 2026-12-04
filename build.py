#!/usr/bin/env python3
"""Build the 4 December 2026 front page: a deterministic 1024x1024 PNG.

Renders entry.png (a newspaper front page: masthead, stats strip, a
day-timeline of 32 verified stories in DAWN / MIDDAY / EVENING zones,
13 drawn scenes, a world pin map and a DATE CHECK footer) with Pillow.

Deterministic: no clock, no randomness, no network, no environment
reads. Run: python3 build.py  ->  entry.png beside this file.
"""

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W = H = 1024
MARGIN = 12
CW = W - 2 * MARGIN  # 1000 content width

# ---- palette ---------------------------------------------------------
PAPER = (247, 242, 231)
PAPER2 = (255, 253, 247)
INK = (22, 22, 22)
MUTED = (96, 90, 80)
RULE = (60, 55, 48)
RED = (163, 22, 33)
DAWN_C = (179, 84, 30)      # burnt orange
MID_C = (31, 95, 168)       # midday blue
EVE_C = (91, 45, 142)       # evening purple
SKY_DAWN = (232, 196, 150)
SKY_MID = (176, 208, 232)
SKY_EVE = (196, 178, 220)
CARD_LINE = (178, 168, 150)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(size, bold=False, serif=False):
    name = "DejaVuSerif-Bold.ttf" if serif else (
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def tw(text, f):
    return f.getlength(text)


def fit_font(text, max_w, start, minimum, bold=True, serif=False):
    """Largest font size in [minimum, start] whose text fits max_w."""
    size = start
    while size > minimum and tw(text, font(size, bold, serif)) > max_w:
        size -= 1
    assert tw(text, font(size, bold, serif)) <= max_w, (
        "headline too wide even at min size: %r" % text)
    return font(size, bold, serif)


def wrap(text, f, max_w, max_lines=2):
    """Greedy word wrap; asserts the text fits in max_lines lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if tw(trial, f) <= max_w:
            cur = trial
        else:
            assert cur, "single word too wide: %r" % word
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    assert len(lines) <= max_lines, (
        "deck needs %d lines (max %d): %r" % (len(lines), max_lines, text))
    return lines


def centre(draw, cx, y, text, f, fill=INK):
    draw.text((cx - tw(text, f) / 2, y), text, font=f, fill=fill)


def zone_color(zone):
    return {"DAWN": DAWN_C, "MIDDAY": MID_C, "EVENING": EVE_C}[zone]


def zone_sky(zone):
    return {"DAWN": SKY_DAWN, "MIDDAY": SKY_MID, "EVENING": SKY_EVE}[zone]

# ---- drawn scenes (13) ----------------------------------------------
# Each scene draws inside the box (x, y, w, h) with flat, bold shapes
# that stay legible at 36-62 px tall.

def scene_skyline(d, x, y, w, h):
    """Kyiv skyline under smoke: grey towers, orange blast glow."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 214, 196))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(120, 110, 96))
    towers = [(0.04, 0.55, 0.20, 1.0), (0.22, 0.38, 0.36, 1.0),
              (0.38, 0.50, 0.52, 1.0), (0.54, 0.30, 0.68, 1.0),
              (0.70, 0.46, 0.84, 1.0), (0.86, 0.58, 0.97, 1.0)]
    for fx0, fy0, fx1, fy1 in towers:
        d.rectangle([x + w * fx0, y + h * fy0, x + w * fx1, y + h * fy1],
                    fill=(74, 70, 66))
        for wy in (0.45, 0.62, 0.79):
            d.rectangle([x + w * (fx0 + 0.03), y + h * (fy0 + wy * (1 - fy0)),
                         x + w * (fx1 - 0.03), y + h * (fy0 + wy * (1 - fy0)) + 2],
                        fill=(240, 220, 140))
    d.ellipse([x + w * 0.60, y + h * 0.02, x + w * 0.86, y + h * 0.42],
              fill=(214, 96, 40))
    d.ellipse([x + w * 0.68, y + h * 0.10, x + w * 0.94, y + h * 0.50],
              fill=(150, 150, 148))
    d.ellipse([x + w * 0.76, y + h * 0.18, x + w * 0.98, y + h * 0.52],
              fill=(120, 118, 116))


def scene_capitol(d, x, y, w, h):
    """US Capitol dome: white dome, columns, flag, blue sky."""
    d.rectangle([x, y, x + w, y + h], fill=(168, 198, 226))
    cx = x + w / 2
    d.rectangle([x + w * 0.06, y + h * 0.78, x + w * 0.94, y + h], fill=(96, 92, 84))
    for i in range(7):
        bx = x + w * (0.10 + i * 0.12)
        d.rectangle([bx, y + h * 0.62, bx + w * 0.07, y + h * 0.78],
                    fill=(244, 240, 230))
    d.rectangle([x + w * 0.06, y + h * 0.56, x + w * 0.94, y + h * 0.62],
                fill=(232, 226, 214))
    d.rectangle([cx - h * 0.45, y + h * 0.50, cx + h * 0.45, y + h * 0.58],
                fill=(244, 240, 230))
    d.pieslice([cx - h * 0.45, y + h * 0.02, cx + h * 0.45, y + h * 0.92],
               180, 360, fill=(250, 246, 236))
    d.rectangle([cx - 2, y, cx + 2, y + h * 0.06], fill=(60, 58, 54))
    d.polygon([(cx + 2, y + h * 0.01), (cx + w * 0.12, y + h * 0.05),
               (cx + 2, y + h * 0.09)], fill=(163, 22, 33))


def scene_ocean(d, x, y, w, h):
    """Record El Nino: blazing sun over a hot ocean, thermometer."""
    d.rectangle([x, y, x + w, y + h], fill=(250, 214, 140))
    cx, cy, r = x + w * 0.30, y + h * 0.34, h * 0.26
    for k in range(8):
        import math
        a = k * math.pi / 4
        d.line([cx + (r + 2) * math.cos(a), cy + (r + 2) * math.sin(a),
                cx + (r + 8) * math.cos(a), cy + (r + 8) * math.sin(a)],
               fill=(214, 110, 20), width=3)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(232, 84, 24))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(24, 96, 150))
    for k, yy in enumerate((0.68, 0.80, 0.92)):
        d.arc([x - 8, y + h * yy, x + w * 0.5, y + h * (yy + 0.22)],
              200, 340, fill=(255, 255, 255), width=3)
        d.arc([x + w * 0.5, y + h * yy, x + w + 8, y + h * (yy + 0.22)],
              200, 340, fill=(255, 255, 255), width=3)
    tx = x + w * 0.82
    d.rounded_rectangle([tx - 5, y + h * 0.10, tx + 5, y + h * 0.78],
                        radius=5, fill=(255, 255, 255), outline=(163, 22, 33))
    d.ellipse([tx - 9, y + h * 0.70, tx + 9, y + h * 0.92], fill=(163, 22, 33))
    d.rectangle([tx - 2, y + h * 0.16, tx + 2, y + h * 0.74], fill=(163, 22, 33))


def scene_coin(d, x, y, w, h):
    """Bitcoin crash: gold coin and a red falling chart."""
    d.rectangle([x, y, x + w, y + h], fill=(20, 28, 40))
    cx, cy, r = x + w * 0.26, y + h * 0.50, h * 0.34
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 178, 40))
    d.ellipse([cx - r * 0.72, cy - r * 0.72, cx + r * 0.72, cy + r * 0.72],
              outline=(160, 110, 10), width=2)
    bf = font(max(10, int(h * 0.42)), bold=True)
    d.text((cx - tw("B", bf) / 2, cy - h * 0.24), "B", font=bf, fill=(120, 78, 8))
    d.line([(x + w * 0.48, y + h * 0.24), (x + w * 0.62, y + h * 0.42),
            (x + w * 0.74, y + h * 0.36), (x + w * 0.92, y + h * 0.78)],
           fill=(226, 48, 48), width=4)
    d.polygon([(x + w * 0.92, y + h * 0.78), (x + w * 0.84, y + h * 0.70),
               (x + w * 0.84, y + h * 0.86)], fill=(226, 48, 48))


def scene_parliament(d, x, y, w, h):
    """Indian Parliament: sandstone colonnade, dome, tricolour flag."""
    d.rectangle([x, y, x + w, y + h], fill=(168, 196, 220))
    cx = x + w / 2
    d.rectangle([x + w * 0.04, y + h * 0.72, x + w * 0.96, y + h],
                fill=(140, 120, 88))
    for i in range(8):
        bx = x + w * (0.07 + i * 0.115)
        d.rectangle([bx, y + h * 0.52, bx + w * 0.06, y + h * 0.72],
                    fill=(232, 214, 178))
    d.rectangle([x + w * 0.04, y + h * 0.46, x + w * 0.96, y + h * 0.52],
                fill=(214, 192, 150))
    d.pieslice([cx - w * 0.16, y + h * 0.08, cx + w * 0.16, y + h * 0.62],
               180, 360, fill=(198, 164, 110))
    d.rectangle([cx - 2, y + h * 0.02, cx + 2, y + h * 0.10], fill=(90, 78, 60))
    fx = x + w * 0.86
    d.rectangle([fx, y + h * 0.06, fx + 2, y + h * 0.46], fill=(90, 78, 60))
    d.rectangle([fx + 2, y + h * 0.06, fx + w * 0.11, y + h * 0.14],
                fill=(255, 153, 51))
    d.rectangle([fx + 2, y + h * 0.14, fx + w * 0.11, y + h * 0.22],
                fill=(255, 255, 255))
    d.rectangle([fx + 2, y + h * 0.22, fx + w * 0.11, y + h * 0.30],
                fill=(19, 136, 8))


def scene_chess(d, x, y, w, h):
    """Chessboard endgame: a wide 8x2 board strip with king and bishop."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 226, 200))
    cell = h / 2.1
    bw = cell * 8
    ox, oy = x + (w - bw) / 2, y + (h - cell * 2) / 2
    for r in range(2):
        for c in range(8):
            if (r + c) % 2 == 0:
                d.rectangle([ox + c * cell, oy + r * cell,
                             ox + (c + 1) * cell, oy + (r + 1) * cell],
                            fill=(96, 64, 32))
    kx, ky = ox + 1.5 * cell, oy + 0.5 * cell
    d.ellipse([kx - cell * 0.30, ky - cell * 0.28, kx + cell * 0.30,
               ky + cell * 0.28], fill=(255, 255, 255), outline=(40, 40, 40))
    d.rectangle([kx - 1.5, ky - cell * 0.44, kx + 1.5, ky - cell * 0.18],
                fill=(40, 40, 40))
    d.rectangle([kx - cell * 0.16, ky - cell * 0.34, kx + cell * 0.16,
                 ky - cell * 0.26], fill=(40, 40, 40))
    bx, by = ox + 6.5 * cell, oy + 1.5 * cell
    d.polygon([(bx, by - cell * 0.34), (bx - cell * 0.26, by + cell * 0.28),
               (bx + cell * 0.26, by + cell * 0.28)], fill=(24, 24, 24))
    d.ellipse([bx - cell * 0.15, by - cell * 0.48, bx + cell * 0.15,
               by - cell * 0.20], fill=(24, 24, 24))


def scene_cricket(d, x, y, w, h):
    """Cricket: bat, red ball, stumps on a green outfield."""
    d.rectangle([x, y, x + w, y + h], fill=(120, 190, 110))
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(76, 140, 66))
    d.rectangle([x + w * 0.10, y + h * 0.30, x + w * 0.16, y + h * 0.72],
                fill=(240, 220, 170), outline=(120, 90, 40))
    d.rectangle([x + w * 0.19, y + h * 0.30, x + w * 0.25, y + h * 0.72],
                fill=(240, 220, 170), outline=(120, 90, 40))
    d.rectangle([x + w * 0.28, y + h * 0.30, x + w * 0.34, y + h * 0.72],
                fill=(240, 220, 170), outline=(120, 90, 40))
    d.rectangle([x + w * 0.10, y + h * 0.24, x + w * 0.34, y + h * 0.30],
                fill=(214, 178, 90))
    bx, by = x + w * 0.62, y + h * 0.42
    d.polygon([(bx - w * 0.03, by - h * 0.30), (bx + w * 0.10, by + h * 0.26),
               (bx + w * 0.02, by + h * 0.30), (bx - w * 0.11, by - h * 0.22)],
              fill=(222, 190, 130), outline=(120, 90, 40))
    cx, cy, r = x + w * 0.84, y + h * 0.30, h * 0.13
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(178, 32, 32))
    d.arc([cx - r, cy - r, cx + r, cy + r], 200, 340, fill=(255, 255, 255))


def scene_chip(d, x, y, w, h):
    """Microchip fab: dark die, gold pins, circuit traces."""
    d.rectangle([x, y, x + w, y + h], fill=(18, 34, 56))
    cx, cy = x + w / 2, y + h / 2
    cw, chh = w * 0.44, h * 0.52
    d.rectangle([cx - cw / 2, cy - chh / 2, cx + cw / 2, cy + chh / 2],
                fill=(30, 90, 130), outline=(120, 190, 220), width=2)
    for k in range(4):
        px = cx - cw / 2 + k * cw / 3
        d.line([px, cy - chh / 2, px, y + 3], fill=(220, 180, 60), width=2)
        d.line([px, cy + chh / 2, px, y + h - 3], fill=(220, 180, 60), width=2)
        py = cy - chh / 2 + k * chh / 3
        d.line([cx - cw / 2, py, x + 3, py], fill=(220, 180, 60), width=2)
        d.line([cx + cw / 2, py, x + w - 3, py], fill=(220, 180, 60), width=2)
    tf = font(max(9, int(h * 0.26)), bold=True)
    d.text((cx - tw("AI", tf) / 2, cy - h * 0.16), "AI", font=tf,
           fill=(220, 235, 245))


def scene_medal(d, x, y, w, h):
    """Nobel medal: gold disc, star, red-and-blue ribbon."""
    d.rectangle([x, y, x + w, y + h], fill=(240, 232, 214))
    cx = x + w / 2
    d.polygon([(cx - w * 0.16, y), (cx - w * 0.02, y + h * 0.42),
               (cx + w * 0.02, y + h * 0.42), (cx + w * 0.16, y)],
              fill=(163, 22, 33))
    d.polygon([(cx + w * 0.02, y), (cx + w * 0.16, y + h * 0.42),
               (cx + w * 0.30, y + h * 0.42), (cx + w * 0.16, y)],
              fill=(31, 95, 168))
    cy, r = y + h * 0.62, h * 0.26
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(232, 178, 44),
              outline=(160, 110, 10), width=2)
    d.regular_polygon((cx, cy, r * 0.55), 5, fill=(255, 244, 200))


def scene_tanker(d, x, y, w, h):
    """Shadow-fleet tanker: dark hull, containers, grey sea."""
    d.rectangle([x, y, x + w, y + h], fill=(196, 206, 214))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(52, 96, 128))
    for k, yy in enumerate((0.72, 0.86)):
        d.arc([x - 6, y + h * yy, x + w * 0.5, y + h * (yy + 0.2)],
              200, 340, fill=(255, 255, 255), width=3)
        d.arc([x + w * 0.5, y + h * yy, x + w + 6, y + h * (yy + 0.2)],
              200, 340, fill=(255, 255, 255), width=3)
    d.polygon([(x + w * 0.06, y + h * 0.56), (x + w * 0.94, y + h * 0.56),
               (x + w * 0.86, y + h * 0.74), (x + w * 0.14, y + h * 0.74)],
              fill=(40, 44, 48))
    for i, col in enumerate(((178, 52, 32), (46, 110, 70), (178, 52, 32),
                             (200, 160, 40))):
        bx = x + w * (0.14 + i * 0.17)
        d.rectangle([bx, y + h * 0.34, bx + w * 0.14, y + h * 0.56], fill=col)
    d.rectangle([x + w * 0.80, y + h * 0.26, x + w * 0.90, y + h * 0.56],
                fill=(230, 228, 220))
    d.rectangle([x + w * 0.83, y + h * 0.18, x + w * 0.87, y + h * 0.26],
                fill=(120, 116, 108))


def scene_camera(d, x, y, w, h):
    """Film camera: dark body on light tan, big lens, reel on top."""
    d.rectangle([x, y, x + w, y + h], fill=(206, 200, 188))
    d.rectangle([x + w * 0.30, y + h * 0.14, x + w * 0.44, y + h * 0.30],
                fill=(40, 40, 46))
    d.rectangle([x + w * 0.06, y + h * 0.28, x + w * 0.94, y + h * 0.86],
                fill=(36, 36, 42), outline=(220, 214, 196), width=2)
    cx, cy, r = x + w * 0.50, y + h * 0.57, h * 0.30
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(210, 210, 215),
              outline=(120, 120, 125), width=2)
    d.ellipse([cx - r * 0.62, cy - r * 0.62, cx + r * 0.62, cy + r * 0.62],
              fill=(24, 60, 110))
    d.ellipse([cx - r * 0.30, cy - r * 0.30, cx + r * 0.30, cy + r * 0.30],
              fill=(140, 200, 240))
    d.ellipse([cx - r * 0.55, cy - r * 0.55, cx - r * 0.25, cy - r * 0.25],
              fill=(230, 244, 252))
    rx, ry, rr = x + w * 0.84, y + h * 0.20, h * 0.16
    d.ellipse([rx - rr, ry - rr, rx + rr, ry + rr], fill=(240, 236, 220),
              outline=(120, 110, 90), width=2)
    for k in range(4):
        import math
        a = k * math.pi / 2 + 0.4
        d.line([rx, ry, rx + rr * 0.8 * math.cos(a), ry + rr * 0.8 * math.sin(a)],
               fill=(120, 110, 90), width=2)
    d.ellipse([rx - 3, ry - 3, rx + 3, ry + 3], fill=(120, 110, 90))


def scene_storm(d, x, y, w, h):
    """California storm: dark cloud, rain, lightning bolt."""
    d.rectangle([x, y, x + w, y + h], fill=(120, 140, 164))
    cx, cy = x + w * 0.42, y + h * 0.34
    for ox, oy, r in ((-0.22, 0.02, 0.20), (0.0, -0.10, 0.26),
                      (0.22, 0.04, 0.18)):
        d.ellipse([cx + w * ox - r * w, cy + h * oy - r * h,
                   cx + w * ox + r * w, cy + h * oy + r * h],
                  fill=(52, 58, 70))
    d.rectangle([x + w * 0.16, y + h * 0.42, x + w * 0.68, y + h * 0.48],
                fill=(52, 58, 70))
    for k in range(5):
        rx = x + w * (0.12 + k * 0.16)
        d.line([rx, y + h * 0.56, rx - 3, y + h * 0.92], fill=(200, 220, 240),
               width=2)
    bx = x + w * 0.78
    d.polygon([(bx, y + h * 0.44), (bx + w * 0.10, y + h * 0.44),
               (bx + w * 0.02, y + h * 0.68), (bx + w * 0.12, y + h * 0.68),
               (bx - w * 0.02, y + h * 0.98), (bx + w * 0.02, y + h * 0.72),
               (bx - w * 0.06, y + h * 0.72)], fill=(250, 220, 60))


def scene_football(d, x, y, w, h):
    """Football: ball with pentagon patches over a green pitch."""
    d.rectangle([x, y, x + w, y + h], fill=(150, 205, 130))
    d.rectangle([x, y + h * 0.74, x + w, y + h], fill=(70, 140, 60))
    d.line([x, y + h * 0.74, x + w, y + h * 0.74], fill=(255, 255, 255),
           width=2)
    cx, cy, r = x + w * 0.5, y + h * 0.42, h * 0.30
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255),
              outline=(40, 40, 40), width=2)
    d.regular_polygon((cx, cy, r * 0.42), 5, fill=(30, 30, 30))
    for k in range(5):
        import math
        a = -math.pi / 2 + k * 2 * math.pi / 5
        px, py = cx + r * 0.78 * math.cos(a), cy + r * 0.78 * math.sin(a)
        d.regular_polygon((px, py, r * 0.18), 5, fill=(30, 30, 30))


SCENES = {
    "skyline": scene_skyline, "capitol": scene_capitol, "ocean": scene_ocean,
    "coin": scene_coin, "parliament": scene_parliament, "chess": scene_chess,
    "cricket": scene_cricket, "chip": scene_chip, "medal": scene_medal,
    "tanker": scene_tanker, "camera": scene_camera, "storm": scene_storm,
    "football": scene_football,
}

# ---- story data ------------------------------------------------------
# (number, zone, region, headline, deck, scene key or None, source)
STORIES = [
    (1, "DAWN", "UKRAINE", "KYIV MALL HIT IN DAY THREE OF STRIKES",
     "Four killed at the Oasis centre; 33 dead in three days of raids.",
     "skyline", "AP / CNN"),
    (2, "DAWN", "USA", "HUANG GRILLED ON CHINA CHIP TIES",
     "Nvidia chief faces the Senate over an affair and chip diversions.",
     "capitol", "Reuters"),
    (3, "DAWN", "CLIMATE", "EL NIÑO STRONGEST ON RECORD",
     "WMO: seas 3.6°C above normal; peak due in Dec–Jan.",
     "ocean", "WMO / BBC"),
    (4, "DAWN", "MARKETS", "BITCOIN TUMBLES 14% IN A DAY",
     "Crypto market value sinks below $2 trillion.",
     "coin", "Reuters"),
    (5, "DAWN", "INDIA", "INDIA PASSES WOMEN'S SEAT BILLS",
     "Parliament clears the reservation bills.",
     "parliament", "Jagran Josh"),
    (6, "DAWN", "AFRICA", "UAE QUITS SUDAN PEACE QUAD",
     "Emirates quits, citing splits over peace.",
     None, "Jagran Josh"),
    (7, "DAWN", "AFRICA", "UN SEEKS $2.8BN TO FIGHT HUNGER",
     "Appeal as famine risk grows in Horn of Africa.",
     None, "Jagran Josh"),
    (8, "DAWN", "TURKEY", "QUAKE 5.5 SHAKES TURKEY'S ÇORUM",
     "Tremor hits the central region, disaster agency says.",
     None, "Jagran Josh"),
    (9, "DAWN", "EUROPE", "GUKESH DRAWS, TRAILS SINDAROV 3–5",
     "Game 8 drawn in 41 moves; six games left in Geneva.",
     "chess", "Chess.com"),
    (10, "DAWN", "INDIA", "ABHISHEK'S 140 POWERS PUNJAB 326/7",
     "Century in 38 balls in the Syed Mushtaq Ali Trophy.",
     "cricket", "myKhel"),
    (11, "MIDDAY", "USA", "TRUMP AT TSMC GROUNDBREAKING TODAY",
     "Speaks in Arizona, then at the Reagan forum.",
     "chip", "Reuters"),
    (12, "MIDDAY", "USA", "SENATE PASSES EPSTEIN FILES BILL",
     "Unanimous vote; Trump's signature uncertain.",
     None, "Reuters"),
    (13, "MIDDAY", "USA", "COURT SPLIT ON ASSAULT-RIFLE BANS",
     "Justices signal doubt over semiautomatic bans.",
     None, "Reuters / BBC"),
    (14, "MIDDAY", "USA", "MUSK: 2 SPACEX SHARES PER US CHILD",
     "$18bn giveaway in an AI charm offensive.",
     None, "Reuters"),
    (15, "MIDDAY", "MARKETS", "GOLD +1.9%, SILVER +3.5%",
     "Metals climb as a Fed rate hike looms next week.",
     None, "Reuters"),
    (16, "MIDDAY", "USA", "JOBLESS CLAIMS AT 57½-YEAR LOW",
     "US labour market resilient, claims data show.",
     None, "Reuters"),
    (17, "MIDDAY", "EUROPE", "NORWAY OUSTS NOBEL PRIZE CHAIR",
     "Ruling party removes the prize committee chief.",
     "medal", "BBC"),
    (18, "MIDDAY", "UK", "SMART GLASSES BANNED IN PARLIAMENT",
     "Britain bars the devices over security fears.",
     None, "BBC"),
    (19, "MIDDAY", "MIDDLE EAST", "EU BOARDS 'SHADOW FLEET' TANKER",
     "Suspect ship stopped in the Arabian Sea.",
     "tanker", "BBC Verify"),
    (20, "MIDDAY", "LATIN AMERICA", "ARGENTINA LOSES FALKLANDS OIL BID",
     "Court rejects the bid to halt drilling.",
     None, "BBC"),
    (21, "MIDDAY", "ASIA", "HUAWEI GUILTY OF TRADE-SECRET THEFT",
     "US jury convicts; firm cleared of racketeering.",
     None, "BBC"),
    (22, "MIDDAY", "AFRICA", "HUNDREDS FEARED DEAD OFF SENEGAL",
     "Migrant boat tragedy off Mauritania probed.",
     None, "BBC"),
    (23, "EVENING", "UK", "MICHAEL CAINE DIES AT 93",
     "Two-time Oscar winner; tributes led by Nolan.",
     "camera", "CNN / AP"),
    (24, "EVENING", "USA", "CALIFORNIA STORM FLOODS, RESCUES",
     "'Gnarly' storm batters the south; rescues mount.",
     "storm", "BBC"),
    (25, "EVENING", "MIDDLE EAST", "GAZA FLOODS: BOY DROWNS, 1,000S FLEE",
     "Heavy rain swamps camps; thousands displaced.",
     None, "BBC"),
    (26, "EVENING", "LATIN AMERICA", "MERCOSUR SUMMIT OPENS IN MONTEVIDEO",
     "Regional leaders gather in Uruguay.",
     None, "Reuters"),
    (27, "EVENING", "MIDDLE EAST", "KING PHILIPPE IN LEBANON",
     "Meets Aoun, Salam and Berri.",
     None, "Reuters"),
    (28, "EVENING", "AFRICA", "GAMBIA VOTES TOMORROW",
     "Presidential poll on Saturday.",
     None, "Reuters"),
    (29, "EVENING", "EUROPE", "SPOTIFY WRAPPED IS OUT",
     "The year's streaming review lands.",
     None, "BBC"),
    (30, "EVENING", "EUROPE", "YAMAL OUT FOR A MONTH",
     "Hamstring injury; out a month.",
     "football", "BBC"),
    (31, "EVENING", "UK", "POCHETTINO'S WORST START",
     "Worst Man Utd start in 105 years.",
     None, "BBC"),
    (32, "EVENING", "EUROPE", "AUDI WEIGHS $4BN US PLANT",
     "Board debates Georgia plant.",
     None, "Reuters"),
]

REGIONS = ["UKRAINE", "USA", "CLIMATE", "MARKETS", "INDIA", "AFRICA",
           "TURKEY", "EUROPE", "UK", "MIDDLE EAST", "LATIN AMERICA", "ASIA"]

# Pin positions on the schematic map (lon, lat) per region, nudged so
# crowded European pins do not overlap.
PINS = {"UKRAINE": (28, 58), "USA": (-100, 40), "CLIMATE": (155, -8),
        "MARKETS": (-74, 41), "INDIA": (79, 21), "AFRICA": (18, 8),
        "TURKEY": (40, 44), "EUROPE": (6, 58), "UK": (-14, 58),
        "MIDDLE EAST": (55, 28), "LATIN AMERICA": (-60, -15),
        "ASIA": (105, 35)}

STATS = [
    ("–14%", "BITCOIN IN A DAY"),
    ("$2tn", "CRYPTO MARKET VALUE"),
    ("3.6°C", "EL NIÑO SEA ANOMALY"),
    ("2.05°C", "NOVEMBER HEAT RECORD"),
    ("33", "KILLED IN KYIV, 3 DAYS"),
    ("5–3", "SINDAROV LEADS GUKESH"),
]


def by_num(n):
    return next(s for s in STORIES if s[0] == n)


# ---- cards -----------------------------------------------------------

def draw_header(d, x, y, w, story, zone_c):
    """Number chip + region tag; returns the y below the header."""
    n, _zone, region, _h, _deck, _sc, _src = story
    chip = 14
    d.rectangle([x, y, x + chip, y + chip], fill=zone_c)
    nf = font(9, bold=True)
    num = str(n)
    d.text((x + (chip - tw(num, nf)) / 2, y + 2), num, font=nf,
           fill=(255, 255, 255))
    rf = font(9, bold=True)
    assert tw(region, rf) <= w - chip - 5, "region tag too wide: %s" % region
    d.text((x + chip + 5, y + 2), region, font=rf, fill=zone_c)
    return y + chip + 3


def draw_card(d, x, y, w, h, story, lead=False):
    n, zone, region, headline, deck, scene, src = story
    zc = zone_color(zone)
    d.rectangle([x, y, x + w, y + h], fill=PAPER2, outline=CARD_LINE)
    d.rectangle([x, y, x + w, y + 3], fill=zc)
    pad = 7
    tx, twd = x + pad, w - 2 * pad
    cy = y + 6
    cy = draw_header(d, tx, cy, twd, story, zc)
    if scene:
        sh = 54 if lead else 30
        SCENES[scene](d, tx, cy, twd, sh)
        cy += sh + 3
    hf = fit_font(headline, twd, 13 if lead else 10, 9 if lead else 8)
    d.text((tx, cy), headline, font=hf, fill=INK)
    cy += hf.size + 2
    df = font(9 if lead else 8)
    adv = 11 if lead else 10
    maxl = 2 if lead or not scene else 1
    for line in wrap(deck, df, twd, max_lines=maxl):
        d.text((tx, cy), line, font=df, fill=MUTED)
        cy += adv
    if lead:
        sf = font(8)
        assert tw("SOURCE: " + src, sf) <= twd, "source too wide: %s" % src
        d.text((tx, y + h - 13), "SOURCE: " + src, font=sf, fill=MUTED)
    bottom = cy - adv  # undo trailing advance: bottom of last deck line
    assert bottom <= y + h - (13 if lead else 2), (
        "card %d overflows: text ends %d, card ends %d" % (n, bottom, y + h))


def draw_row(d, y, h, nums, widths, lead=False):
    x = MARGIN
    for n, w in zip(nums, widths):
        draw_card(d, x, y, w, h, by_num(n), lead=lead)
        x += w + 8
    assert x - 8 == MARGIN + CW, "row width mismatch: %d" % x
    return y + h

# ---- page furniture --------------------------------------------------

def draw_masthead(d, y, h):
    mf = font(40, serif=True)
    title = "THE WORLD TODAY"
    assert tw(title, mf) <= CW * 0.62, "masthead too wide"
    d.text((MARGIN, y), title, font=mf, fill=INK)
    rf = font(11, bold=True)
    right = "No. 338  ·  PRICE $1"
    d.text((MARGIN + CW - tw(right, rf), y + 14), right, font=rf, fill=INK)
    d.line([MARGIN, y + h - 8, MARGIN + CW, y + h - 8], fill=RULE, width=3)
    d.line([MARGIN, y + h - 3, MARGIN + CW, y + h - 3], fill=RULE, width=1)
    return y + h


def draw_dateline(d, y, h):
    df = font(11, bold=True)
    left = "FRIDAY 4 DECEMBER 2026"
    right = "32 STORIES  ·  12 REGIONS  ·  13 SCENES"
    assert tw(left, df) + tw(right, df) + 40 <= CW, "dateline too wide"
    d.text((MARGIN, y + 1), left, font=df, fill=RED)
    d.text((MARGIN + CW - tw(right, df), y + 1), right, font=df, fill=INK)
    return y + h


def draw_stats(d, y, h):
    cell = CW // len(STATS)
    d.rectangle([MARGIN, y, MARGIN + CW, y + h], fill=(24, 28, 36))
    for i, (num, label) in enumerate(STATS):
        cx = MARGIN + cell * i + cell // 2
        nf = fit_font(num, cell - 12, 17, 12)
        centre(d, cx, y + 2, num, nf, fill=(255, 214, 90))
        lf = font(8, bold=True)
        assert tw(label, lf) <= cell - 8, "stats label too wide: %s" % label
        centre(d, cx, y + h - 10, label, lf, fill=(220, 222, 228))
        if i:
            d.line([MARGIN + cell * i, y + 4, MARGIN + cell * i, y + h - 4],
                   fill=(70, 76, 88), width=1)
    return y + h


def draw_zone_header(d, y, h, zone, note):
    zc = zone_color(zone)
    d.rectangle([MARGIN, y, MARGIN + CW, y + h], fill=zc)
    hf = font(11, bold=True)
    d.text((MARGIN + 8, y + 1), zone, font=hf, fill=(255, 255, 255))
    nf = font(10)
    assert tw(note, nf) <= CW - 120, "zone note too wide"
    d.text((MARGIN + CW - tw(note, nf) - 8, y + 2), note, font=nf,
           fill=(235, 232, 226))
    return y + h


def draw_map(d, y, h):
    """Schematic world pin map: graticule + 12 numbered region pins."""
    d.rectangle([MARGIN, y, MARGIN + CW, y + h], fill=(214, 228, 238),
                outline=CARD_LINE)
    title = "WHERE THE DAY HAPPENED — 12 REGIONS"
    tf = font(10, bold=True)
    d.text((MARGIN + 8, y + 4), title, font=tf, fill=(31, 95, 168))
    map_y, map_h = y + 20, h - 36
    map_x, map_w = MARGIN + 8, CW - 16
    for k in range(1, 7):
        gx = map_x + map_w * k / 7
        d.line([gx, map_y, gx, map_y + map_h], fill=(190, 205, 218), width=1)
    d.line([map_x, map_y + map_h / 2, map_x + map_w, map_y + map_h / 2],
           fill=(190, 205, 218), width=1)
    # rough continent blobs (schematic only)
    for (fx0, fy0, fx1, fy1) in [(0.05, 0.15, 0.22, 0.55),   # N America
                                 (0.26, 0.60, 0.34, 0.88),   # S America
                                 (0.45, 0.12, 0.53, 0.30),   # Europe
                                 (0.46, 0.34, 0.55, 0.72),   # Africa
                                 (0.58, 0.10, 0.85, 0.45),   # Asia
                                 (0.82, 0.60, 0.94, 0.78)]:  # Oceania
        d.ellipse([map_x + map_w * fx0, map_y + map_h * fy0,
                   map_x + map_w * fx1, map_y + map_h * fy1],
                  fill=(168, 190, 160))
    for i, region in enumerate(REGIONS, start=1):
        lon, lat = PINS[region]
        px = map_x + (lon + 180) / 360 * map_w
        py = map_y + (90 - lat) / 180 * map_h
        r = 7
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=(255, 255, 255), width=2)
        nf = font(8, bold=True)
        num = str(i)
        d.text((px - tw(num, nf) / 2, py - 5), num, font=nf,
               fill=(255, 255, 255))
    key = "  ·  ".join("%d %s" % (i, r) for i, r in enumerate(REGIONS, 1))
    kf = fit_font(key, CW - 16, 9, 8)
    d.text((MARGIN + 8, y + h - 13), key, font=kf, fill=INK)
    return y + h


def draw_footer(d, y, h):
    d.line([MARGIN, y, MARGIN + CW, y], fill=RULE, width=2)
    ff = font(9, bold=True)
    check = ("DATE CHECK — Every story above was reported on Friday "
             "4 December 2026.")
    assert tw(check, ff) <= CW, "footer line 1 too wide"
    d.text((MARGIN, y + 3), check, font=ff, fill=RED)
    sf = font(8)
    srcs = ("Sources: AP · Reuters · BBC · CNN · WMO · Chess.com · Le Monde · "
            "USA Today · Jagran Josh · myKhel. Figures as reported; no story invented.")
    assert tw(srcs, sf) <= CW, "footer line 2 too wide"
    d.text((MARGIN, y + 14), srcs, font=sf, fill=MUTED)
    return y + h


# ---- build -----------------------------------------------------------

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = MARGIN
    y = draw_masthead(d, y, 48)
    y = draw_dateline(d, y, 14)
    y += 3
    y = draw_stats(d, y, 34)
    y += 4
    y = draw_zone_header(d, y, 14, "DAWN",
                         "Kyiv burns  ·  Huang grilled  ·  El Niño peaks")
    y = draw_row(d, y, 136, [1, 2, 3], [328, 328, 328], lead=True)
    y += 3
    y = draw_row(d, y, 82, [4, 5, 6, 7], [244, 244, 244, 244])
    y += 3
    y = draw_row(d, y, 82, [8, 9, 10], [328, 328, 328])
    y += 4
    y = draw_zone_header(d, y, 14, "MIDDAY",
                         "Trump in Arizona  ·  Senate votes  ·  Metals climb")
    y = draw_row(d, y, 82, [11, 12, 13, 14], [244, 244, 244, 244])
    y += 3
    y = draw_row(d, y, 82, [15, 16, 17, 18], [244, 244, 244, 244])
    y += 3
    y = draw_row(d, y, 82, [19, 20, 21, 22], [244, 244, 244, 244])
    y += 4
    y = draw_zone_header(d, y, 14, "EVENING",
                         "Caine remembered  ·  Storms  ·  Summits and votes")
    y = draw_row(d, y, 82, [23, 24, 25, 26], [244, 244, 244, 244])
    y += 3
    y = draw_row(d, y, 82, [27, 28, 29, 30, 31, 32],
                 [160, 160, 160, 160, 160, 160])
    y += 4
    y = draw_map(d, y, 96)
    y += 4
    y = draw_footer(d, y, 22)
    assert y <= H - 6, "page overflows: ends at %d" % y
    # content checks: every story exactly once, 13 scenes, 12 regions
    assert sorted(s[0] for s in STORIES) == list(range(1, 33))
    assert sum(1 for s in STORIES if s[5]) == 13
    assert len({s[2] for s in STORIES}) == 12
    return img


def main():
    img = build()
    out = HERE / "entry.png"
    img.save(out, format="PNG")
    print("wrote %s %dx%d" % (out, W, H))


if __name__ == "__main__":
    main()
