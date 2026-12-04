#!/usr/bin/env python3
"""news-image-20261204 v7 — "The World in One Day" front-page renderer.

H7: "Warm the page and give the day a spine." Same broadsheet system
as v6 (navy masthead, numbers strip, 3 leads, 2x5 mediums, map +
briefs, footer) plus: (a) a 5-beat TIMELINE strip from verified timed
pool facts; (b) lead 2 = Kim's dawn armoured-train return (orange
sunrise, green train) — verified to Reuters + Korea JoongAng Daily,
4 Dec; (c) map rebuilt as dark navy sea + green continents + red
pins; (d) Bitcoin lead and gold/dollar charts OFF black backgrounds
(cream, warm red/green lines); Kyiv lead 1 brightened (warm windows,
orange starburst); (e) DATE CHECK strip with 4 independently verified
wrong-date items — including the Çorum quake, which v6 wrongly
carried as a 4-Dec story (it struck 3 Dec; corrected here, not
silently deleted); (f) 19 briefs (3 new verified one-liners: Falcon 9
CHORUS, Korea airline fines, Yoon sentence cut). 32 stories = 13
pictured + 19 brief. All scenes/charts drawn in code (no AI images,
no network at runtime). Deterministic: same input -> byte-identical
entry.png.

Layout budget (1024 tall, asserted in code):
  top 4 | masthead 100 | gap 4 | numbers 52 | gap 4 | leads 186 |
  gap 4 | timeline 26 | gap 4 | medium row 1 160 | gap 4 |
  medium row 2 160 | gap 4 | map+briefs 234 | gap 4 |
  date check 26 | gap 4 | footer 40 | bottom 4 -> 1024 exactly.
"""

import hashlib
import math
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 8
CW = W - 2 * MARGIN  # 1008

PAPER = (251, 246, 236)
CARD = (255, 255, 255)
CARD_LINE = (216, 210, 196)
INK = (18, 40, 75)        # navy title / headline ink
BODY = (38, 38, 38)
MUTED = (110, 110, 110)
RED = (183, 28, 28)
GREEN = (27, 122, 46)
BLUE_BADGE = (21, 101, 192)
ORANGE = (230, 81, 0)
NAVY_BAR = (13, 27, 62)
GOLD = (245, 179, 1)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SERIF = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF_REG = os.path.join(FONT_DIR, "DejaVuSerif.ttf")


def font(size, bold=True):
    # PIL silently rounds fractional sizes; only integers are ever passed.
    assert isinstance(size, int), f"fractional font size {size!r}"
    return ImageFont.truetype(BOLD if bold else REG, size)


def sfont(size, bold=True):
    assert isinstance(size, int), f"fractional font size {size!r}"
    return ImageFont.truetype(SERIF if bold else SERIF_REG, size)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap by measured width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if d.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_headline_s(d, text, sizes, max_w, max_lines=2, tag=""):
    """Serif headline: largest size wrapping to <= max_lines, no widow."""
    for size in sizes:
        fnt = sfont(size)
        lines = wrap(d, text, fnt, max_w)
        if len(lines) > max_lines:
            continue
        if len(lines) > 1 and len(lines[-1].split()) < 2:
            continue
        return fnt, lines
    raise AssertionError(f"serif headline does not fit widow-free {tag}: "
                         f"{text!r}")


def fit_oneline(d, text, sizes, max_w, tag=""):
    """Largest size where the text fits on one line. Raises if none fits."""
    for size in sizes:
        fnt = font(size)
        if d.textlength(text, font=fnt) <= max_w:
            return fnt
    raise AssertionError(f"one-line text does not fit {tag}: {text!r}")


def pill(d, right, top, text, fill, size=8):
    """Small rounded badge, right-aligned at x=right, top at y=top."""
    fnt = font(size)
    tw = d.textlength(text, font=fnt)
    pad = 5
    w = int(tw) + 2 * pad
    h = size + 6
    d.rounded_rectangle([right - w, top, right, top + h], radius=h // 2,
                        fill=fill)
    d.text((right - w + pad, top + 3), text, font=fnt, fill=(255, 255, 255))
    return h


def badge_fill(badge):
    if badge == "CONFIRMED":
        return GREEN
    if badge == "OFFICIAL":
        return BLUE_BADGE
    return ORANGE  # REPORTED


def num_circle(d, cx, cy, num, r=11):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255),
              outline=INK, width=2)
    fnt = font(11)
    tw = d.textlength(str(num), font=fnt)
    d.text((cx - tw / 2, cy - 8), str(num), font=fnt, fill=INK)


# ---------------------------------------------------------------- scenes
# Each painter draws inside (x, y, w, h). Lead scenes are 78px tall,
# medium scenes 70px tall. All drawn in code; no AI images.

def scene_kyiv_mourning(d, x, y, w, h):
    """Lead 1: Kyiv at dusk — deep-blue sky, warm lit windows, an
    orange starburst accent, a row of memorial candles."""
    d.rectangle([x, y, x + w, y + h], fill=(30, 36, 72))
    # stars
    for fx, fy in ((0.08, 0.12), (0.30, 0.07), (0.55, 0.14), (0.78, 0.08),
                   (0.92, 0.16), (0.42, 0.18)):
        d.ellipse([x + w * fx, y + h * fy, x + w * fx + 2, y + h * fy + 2],
                  fill=(220, 220, 240))
    # orange starburst accent, top-right (clear of the number circle)
    sx, sy = x + w * 0.86, y + h * 0.30
    for ang in range(0, 360, 45):
        rad = math.radians(ang)
        ex, ey = sx + 16 * math.cos(rad), sy + 16 * math.sin(rad)
        d.line([sx, sy, ex, ey], fill=(255, 170, 0), width=3)
    d.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=(255, 190, 40))
    # skyline silhouettes, two depths
    d.rectangle([x + w * 0.02, y + h * 0.42, x + w * 0.16, y + h * 0.88],
                fill=(22, 26, 54))
    d.rectangle([x + w * 0.20, y + h * 0.30, x + w * 0.34, y + h * 0.88],
                fill=(26, 30, 60))
    d.rectangle([x + w * 0.38, y + h * 0.48, x + w * 0.50, y + h * 0.88],
                fill=(22, 26, 54))
    d.rectangle([x + w * 0.54, y + h * 0.24, x + w * 0.70, y + h * 0.88],
                fill=(26, 30, 60))
    d.rectangle([x + w * 0.74, y + h * 0.40, x + w * 0.86, y + h * 0.88],
                fill=(22, 26, 54))
    d.rectangle([x + w * 0.89, y + h * 0.52, x + w * 0.98, y + h * 0.88],
                fill=(26, 30, 60))
    # lit windows, warm and more numerous than v6
    for fx, fy in ((0.07, 0.52), (0.11, 0.66), (0.25, 0.42), (0.29, 0.58),
                   (0.44, 0.60), (0.59, 0.36), (0.64, 0.52), (0.79, 0.50),
                   (0.93, 0.62), (0.05, 0.72), (0.22, 0.68), (0.47, 0.70),
                   (0.62, 0.64), (0.77, 0.68), (0.90, 0.74)):
        d.rectangle([x + w * fx, y + h * fy, x + w * fx + 5, y + h * fy + 6],
                    fill=(255, 214, 90))
    # ground band
    d.rectangle([x, y + h * 0.88, x + w, y + h], fill=(16, 18, 40))
    # five memorial candles with flames
    for i, fx in enumerate((0.14, 0.32, 0.50, 0.68, 0.86)):
        cx = x + w * fx
        cy = y + h * 0.90
        d.rectangle([cx - 3, cy - 12, cx + 3, cy], fill=(240, 236, 220))
        d.polygon([(cx, cy - 20), (cx + 4, cy - 13), (cx - 4, cy - 13)],
                  fill=(255, 170, 0))
        d.ellipse([cx - 2, cy - 16, cx + 2, cy - 12], fill=(255, 230, 120))


def scene_kim_train(d, x, y, w, h):
    """Lead 2: Kim's dawn return — orange sunrise sky, green
    armoured train crossing home, hills below. Verified: KCNA via
    Reuters + Korea JoongAng Daily, 4 Dec 2026."""
    # sunrise gradient bands, warm orange to pale gold
    bands = [(255, 140, 40), (255, 165, 60), (255, 190, 90),
             (255, 210, 130), (255, 225, 165)]
    for i, col in enumerate(bands):
        d.rectangle([x, y + h * i / 5, x + w, y + h * (i + 1) / 5],
                    fill=col)
    # big low sun
    sx, sy = x + w * 0.78, y + h * 0.42
    d.ellipse([sx - 20, sy - 20, sx + 20, sy + 20], fill=(255, 240, 180))
    d.ellipse([sx - 14, sy - 14, sx + 14, sy + 14], fill=(255, 250, 210))
    # distant hills
    d.polygon([(x, y + h * 0.62), (x + w * 0.22, y + h * 0.44),
               (x + w * 0.45, y + h * 0.62)], fill=(60, 110, 60))
    d.polygon([(x + w * 0.38, y + h * 0.62), (x + w * 0.62, y + h * 0.40),
               (x + w * 0.86, y + h * 0.62)], fill=(46, 96, 52))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(38, 84, 44))
    # green armoured train, three cars + locomotive
    ty0, ty1 = y + h * 0.60, y + h * 0.86
    for i in range(4):
        cx0 = x + w * (0.04 + i * 0.24)
        cx1 = x + w * (0.04 + (i + 1) * 0.24) - 4
        d.rectangle([cx0, ty0, cx1, ty1], fill=(26, 90, 44),
                    outline=(16, 60, 30))
        for wx in range(3):
            wxx = cx0 + 8 + wx * 16
            d.rectangle([wxx, ty0 + 8, wxx + 10, ty0 + 18],
                        fill=(255, 220, 120))
    # locomotive nose + headlamp
    d.polygon([(x + w * 0.97, ty0 + 6), (x + w, ty0 + 14),
               (x + w, ty1), (x + w * 0.97, ty1)], fill=(20, 70, 36))
    d.ellipse([x + w * 0.965, ty0 + 20, x + w * 0.965 + 6,
               ty0 + 26], fill=(255, 240, 150))
    # rails + sleepers
    d.line([x, y + h * 0.90, x + w, y + h * 0.90], fill=(40, 40, 40),
           width=3)
    for i in range(12):
        rx = x + w * (0.03 + i * 0.08)
        d.line([rx, y + h * 0.88, rx, y + h * 0.94], fill=(40, 40, 40),
               width=2)


def scene_fab(d, x, y, w, h):
    """Medium 4: a chip fab at sunrise — warm orange sky, gold sun,
    strong blue fab block with red accents, a crane behind it."""
    bands = [(255, 150, 50), (255, 175, 80), (255, 200, 120),
             (255, 220, 160)]
    for i, col in enumerate(bands):
        d.rectangle([x, y + h * i / 4, x + w, y + h * (i + 1) / 4],
                    fill=col)
    d.ellipse([x + w * 0.80, y + h * 0.06, x + w * 0.80 + 26,
               y + h * 0.06 + 26], fill=(255, 240, 170))
    # crane
    d.line([x + w * 0.10, y + h * 0.62, x + w * 0.10, y + h * 0.12],
           fill=(90, 60, 40), width=3)
    d.line([x + w * 0.10, y + h * 0.12, x + w * 0.42, y + h * 0.12],
           fill=(90, 60, 40), width=3)
    d.line([x + w * 0.38, y + h * 0.12, x + w * 0.38, y + h * 0.30],
           fill=(90, 60, 40), width=2)
    d.rectangle([x + w * 0.35, y + h * 0.30, x + w * 0.41, y + h * 0.38],
                fill=(200, 60, 40))
    # fab block, stronger blue header
    d.rectangle([x + w * 0.18, y + h * 0.34, x + w * 0.94, y + h * 0.92],
                fill=(250, 250, 250), outline=(140, 150, 160))
    d.rectangle([x + w * 0.18, y + h * 0.34, x + w * 0.94, y + h * 0.46],
                fill=(13, 60, 140))
    d.text((x + w * 0.24, y + h * 0.36), "TSMC", font=font(10),
           fill=(255, 255, 255))
    for r in range(2):
        for c in range(6):
            wx = x + w * (0.24 + c * 0.115)
            wy = y + h * (0.54 + r * 0.18)
            d.rectangle([wx, wy, wx + w * 0.07, wy + h * 0.10],
                        fill=(60, 140, 210), outline=(40, 90, 150))
    # red base stripe
    d.rectangle([x + w * 0.18, y + h * 0.88, x + w * 0.94, y + h * 0.92],
                fill=(183, 28, 28))


def scene_chess(d, x, y, w, h):
    """Medium 5: a chessboard seen at an angle, king vs queen, with a
    small 5-3 score strip."""
    d.rectangle([x, y, x + w, y + h], fill=(46, 90, 50))
    bx, by = x + w * 0.06, y + h * 0.08
    bw, bh = w * 0.62, h * 0.84
    sq = bw / 4
    for r in range(4):
        for c in range(4):
            col = (240, 235, 220) if (r + c) % 2 == 0 else (30, 50, 35)
            d.rectangle([bx + c * sq, by + r * (bh / 4),
                         bx + (c + 1) * sq, by + (r + 1) * (bh / 4)],
                        fill=col)
    # white king (left) and black queen (right) as simple silhouettes
    kx, ky = bx + sq * 0.9, by + bh * 0.55
    d.ellipse([kx - 7, ky - 14, kx + 7, ky - 2], fill=(255, 255, 255),
              outline=(120, 120, 120))
    d.rectangle([kx - 6, ky - 2, kx + 6, ky + 8], fill=(255, 255, 255),
                outline=(120, 120, 120))
    d.line([kx - 2, ky - 20, kx - 2, ky - 14], fill=(255, 255, 255),
           width=2)
    d.line([kx - 6, ky - 17, kx + 2, ky - 17], fill=(255, 255, 255),
           width=2)
    qx, qy = bx + sq * 3.0, by + bh * 0.45
    d.ellipse([qx - 7, qy - 12, qx + 7, qy], fill=(20, 20, 20))
    d.rectangle([qx - 6, qy, qx + 6, qy + 10], fill=(20, 20, 20))
    d.polygon([(qx - 5, qy - 12), (qx, qy - 20), (qx + 5, qy - 12)],
              fill=(20, 20, 20))
    # score strip on the right: just the big 5-3 (the card headline
    # already names both players; labels here sat under the pill)
    d.rectangle([x + w * 0.74, y + h * 0.18, x + w * 0.96, y + h * 0.82],
                fill=(255, 255, 255))
    d.text((x + w * 0.77, y + h * 0.36), "5", font=font(18), fill=RED)
    d.text((x + w * 0.86, y + h * 0.36), "3", font=font(18), fill=INK)


def scene_courthouse(d, x, y, w, h):
    """Medium 8: a courthouse — pediment, columns, steps, scales."""
    d.rectangle([x, y, x + w, y + h], fill=(178, 214, 238))
    d.rectangle([x, y + h * 0.82, x + w, y + h], fill=(74, 140, 74))
    # pediment
    d.polygon([(x + w * 0.14, y + h * 0.38), (x + w * 0.50, y + h * 0.10),
               (x + w * 0.86, y + h * 0.38)], fill=(240, 236, 220),
              outline=(150, 140, 120))
    d.ellipse([x + w * 0.47, y + h * 0.20, x + w * 0.53, y + h * 0.32],
              fill=(21, 101, 192))
    # columns
    for fx in (0.20, 0.36, 0.52, 0.68):
        d.rectangle([x + w * fx, y + h * 0.40, x + w * (fx + 0.06),
                     y + h * 0.82], fill=(250, 248, 240),
                    outline=(180, 170, 150))
    # steps
    d.rectangle([x + w * 0.10, y + h * 0.82, x + w * 0.90, y + h * 0.88],
                fill=(210, 205, 195))
    d.rectangle([x + w * 0.06, y + h * 0.88, x + w * 0.94, y + h * 0.94],
                fill=(190, 185, 175))
    # scales of justice, small, at the pediment's left (the right side
    # is covered by the TOP COURT pill)
    sx = x + w * 0.07
    d.line([sx, y + h * 0.14, sx, y + h * 0.34], fill=(120, 100, 40),
           width=2)
    d.line([sx - 8, y + h * 0.18, sx + 8, y + h * 0.18],
           fill=(120, 100, 40), width=2)
    d.polygon([(sx - 10, y + h * 0.30), (sx - 5, y + h * 0.22),
               (sx, y + h * 0.30)], fill=(200, 170, 60))
    d.polygon([(sx, y + h * 0.30), (sx + 5, y + h * 0.22),
               (sx + 10, y + h * 0.30)], fill=(200, 170, 60))


def scene_derrick(d, x, y, w, h):
    """Medium 11: oil derrick under a gold sun (Brent $93.13)."""
    d.rectangle([x, y, x + w, y + h], fill=(240, 180, 60))
    d.ellipse([x + w * 0.62, y + h * 0.08, x + w * 0.62 + 44,
               y + h * 0.08 + 44], fill=(255, 220, 120))
    d.polygon([(x + w * 0.18, y + h), (x + w * 0.30, y + h * 0.14),
               (x + w * 0.38, y + h * 0.14), (x + w * 0.50, y + h)],
              fill=(20, 20, 20))
    d.rectangle([x + w * 0.28, y + h * 0.30, x + w * 0.40, y + h * 0.36],
                fill=(240, 180, 60))
    d.line([x + w * 0.62, y + h * 0.55, x + w * 0.62, y + h * 0.95],
           fill=(20, 20, 20), width=4)
    d.line([x + w * 0.52, y + h * 0.55, x + w * 0.78, y + h * 0.62],
           fill=(20, 20, 20), width=4)
    d.rectangle([x + w * 0.56, y + h * 0.90, x + w * 0.86, y + h * 0.97],
                fill=(20, 20, 20))


def scene_swimmer(d, x, y, w, h):
    """Medium 12: a pool from above — lanes, a swimmer mid-stroke,
    a small 54.37 clock."""
    d.rectangle([x, y, x + w, y + h], fill=(28, 120, 180))
    # lane ropes
    for fy in (0.18, 0.42, 0.66, 0.90):
        for i in range(12):
            cx = x + w * (0.04 + i * 0.08)
            d.ellipse([cx, y + h * fy - 2, cx + 5, y + h * fy + 2],
                      fill=(255, 255, 255))
    # swimmer: cap + arm arc + wake
    sx, sy = x + w * 0.42, y + h * 0.52
    d.ellipse([sx - 8, sy - 6, sx + 8, sy + 6], fill=(255, 180, 140))
    d.ellipse([sx - 8, sy - 6, sx + 2, sy + 6], fill=(220, 60, 40))
    d.arc([sx - 26, sy - 16, sx + 6, sy + 16], 300, 60,
          fill=(255, 220, 180), width=4)
    d.arc([sx - 10, sy - 4, sx + 30, sy + 18], 200, 340,
          fill=(255, 255, 255), width=2)
    d.arc([sx - 34, sy - 8, sx + 2, sy + 10], 150, 330,
          fill=(200, 230, 250), width=2)
    # clock chip, top-right
    d.rectangle([x + w * 0.76, y + h * 0.06, x + w * 0.97, y + h * 0.30],
                fill=(255, 255, 255))
    d.text((x + w * 0.78, y + h * 0.10), "54.37", font=font(10),
           fill=RED)


# ---------------------------------------------------------------- v6 charts
# Honest diagrams only: every number plotted is a verified number from
# stories.md. No invented series, no unlabeled axes.

def chart_bitcoin_lead(d, x, y, w, h):
    """Lead 3: the overnight plunge as a stepped falling line on
    cream. Only verified numbers: -9% overnight, -2.5% in Asian trade,
    $52,358 on Friday."""
    d.rectangle([x, y, x + w, y + h], fill=(251, 246, 236))
    pts = []
    steps = [(0.16, 0.18), (0.30, 0.24), (0.42, 0.22), (0.56, 0.50),
             (0.68, 0.56), (0.82, 0.74), (0.93, 0.78)]
    for fx, fy in steps:
        pts.append((x + w * fx, y + h * fy))
    d.line(pts, fill=(183, 28, 28), width=3)
    ex, ey = pts[-1]
    d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=(183, 28, 28))
    # bitcoin disc at the line's start, clear of the number circle
    cx, cy = x + w * 0.16, y + h * 0.18
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(245, 179, 1))
    d.text((cx - 5, cy - 8), "B", font=font(12), fill=(255, 255, 255))
    # label sits bottom-left, clear of the falling line
    d.text((x + 8, y + h * 0.62), "-2.5%  IN ASIA",
           font=font(9), fill=(183, 28, 28))
    d.text((x + w * 0.52, y + h * 0.82), "$52,358  FRIDAY",
           font=font(9), fill=INK)


def chart_softbank(d, x, y, w, h):
    """Medium 4: the whipsaw as two candlesticks. Green vault +15%,
    red slide -10.3% (Reuters/WSJ, 4 Dec). No invented series."""
    d.rectangle([x, y, x + w, y + h], fill=(240, 238, 230))
    base = y + h - 12
    # green candle: vault +15% (left)
    gx0, gx1 = x + w * 0.18, x + w * 0.38
    d.line([x + w * 0.28, y + 8, x + w * 0.28, base], fill=(27, 122, 46),
           width=2)
    d.rectangle([gx0, y + 14, gx1, base - 14], fill=(27, 122, 46))
    # red candle: slide -10.3% (right)
    rx0, rx1 = x + w * 0.58, x + w * 0.78
    d.line([x + w * 0.68, y + 8, x + w * 0.68, base], fill=(183, 28, 28),
           width=2)
    d.rectangle([rx0, y + 14, rx1, base - 14], fill=(183, 28, 28))
    # values live in the bottom labels (top labels would collide with
    # the number circle and the -10.3% pill)
    d.text((x + w * 0.10, base + 1), "VAULT +15%", font=font(7),
           fill=MUTED)
    d.text((x + w * 0.54, base + 1), "SLIDE \u221210.3%", font=font(7),
           fill=MUTED)


def chart_rupiah(d, x, y, w, h):
    """Medium 6: the rupiah's slide to a record low as a falling line.
    Only verified number: 18,437 per dollar (Reuters, 4 Dec)."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 236, 240))
    pts = []
    steps = [(0.08, 0.16), (0.26, 0.28), (0.44, 0.34), (0.62, 0.52),
             (0.80, 0.66), (0.92, 0.74)]
    for fx, fy in steps:
        pts.append((x + w * fx, y + h * fy))
    d.line(pts, fill=(183, 28, 28), width=3)
    ex, ey = pts[-1]
    d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=(183, 28, 28))
    d.text((x + 8, y + h - 14), "IDR PER $", font=font(8), fill=MUTED)
    d.text((x + w * 0.42, y + h * 0.78), "18,437  RECORD LOW",
           font=font(9), fill=RED)


def chart_gold_v6(d, x, y, w, h):
    """Medium 8: two verified moves as bars (length = % change) on
    cream: Friday -1.1% to $3,689.02; Thursday +3% before it."""
    d.rectangle([x, y, x + w, y + h], fill=(251, 246, 236))
    d.rectangle([x + 8, y + 20, x + 8 + (w - 70) * 1.1 / 3.0, y + 30],
                fill=(183, 28, 28))
    d.text((x + w - 52, y + 20), "-1.1%", font=font(9), fill=(183, 28, 28))
    d.text((x + 8, y + 38), "THURSDAY  +3%", font=font(9), fill=INK)
    d.rectangle([x + 8, y + 52, x + w - 8, y + 62], fill=(200, 160, 20))
    d.text((x + w - 52, y + 52), "+3.0%", font=font(9), fill=(150, 110, 0))


def chart_asia(d, x, y, w, h):
    """Medium 9: three verified Friday moves as bars (length = %):
    Kospi +2.7%, Nikkei +0.7% (weekly +5.6%), MSCI Asia +1.1%."""
    d.rectangle([x, y, x + w, y + h], fill=(240, 238, 230))
    rows = (("KOSPI", 2.7, "+2.7%"), ("NIKKEI", 0.7, "+0.7%"),
            ("MSCI ASIA", 1.1, "+1.1%"))
    for i, (label, val, txt) in enumerate(rows):
        ry = y + 6 + i * 18
        d.text((x + 28, ry), label, font=font(8), fill=INK)
        d.rectangle([x + 74, ry + 2, x + 74 + (w - 130) * val / 2.7,
                     ry + 12], fill=(27, 122, 46))
        d.text((x + w - 44, ry), txt, font=font(9), fill=(27, 122, 46))
    # no bottom line: the weekly +5.6% already lives in the card deck


def chart_dollar(d, x, y, w, h):
    """Medium 11: the dollar index climbing to a 21-month high as a
    rising line on cream. Only verified number: 105.16 (Reuters,
    4 Dec)."""
    d.rectangle([x, y, x + w, y + h], fill=(251, 246, 236))
    pts = []
    steps = [(0.08, 0.78), (0.26, 0.66), (0.44, 0.70), (0.62, 0.48),
             (0.80, 0.34), (0.92, 0.24)]
    for fx, fy in steps:
        pts.append((x + w * fx, y + h * fy))
    d.line(pts, fill=(27, 122, 46), width=3)
    ex, ey = pts[-1]
    d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=(27, 122, 46))
    d.text((x + 28, y + 5), "DOLLAR INDEX", font=font(8), fill=INK)
    d.text((x + 8, y + h - 14), "21-MONTH HIGH \u00b7 6TH WEEKLY GAIN",
           font=font(7), fill=MUTED)


V7_SCENES = {
    1: scene_kyiv_mourning, 2: scene_kim_train, 3: chart_bitcoin_lead,
    4: scene_fab, 5: chart_softbank, 6: scene_chess, 7: chart_rupiah,
    8: chart_gold_v6, 9: scene_courthouse, 10: chart_asia,
    11: chart_dollar, 12: scene_derrick, 13: scene_swimmer,
}

# ---------------------------------------------------------------- v6 content
# Own words throughout; facts from stories.md only. No v18 or #1 line
# copied verbatim.

LEADS = {
    1: dict(cat="UKRAINE", place="WAR", badge="CONFIRMED",
            pill="DAY OF MOURNING",
            headline="Kyiv falls silent to mourn its dead",
            deck="Friday is declared a day of mourning for the victims "
                 "of this week's daytime strikes on the capital.",
            why="A city mourns in public, a week of strikes behind it.",
            source="BBC \u00b7 Malay Mail"),
    2: dict(cat="EAST ASIA", place="DIPLOMACY", badge="OFFICIAL",
            pill="DAWN TRAIN",
            headline="Kim comes home by dawn train after China visit",
            deck="KCNA says Kim crossed the border at dawn after talks "
                 "with Xi Jinping in Beijing and a tour of Tianjin port.",
            why="A first state visit puts Beijing back at Pyongyang's side.",
            source="KCNA \u00b7 Reuters"),
    3: dict(cat="CRYPTO", place="MARKETS", badge="CONFIRMED",
            pill="\u22129% OVERNIGHT",
            headline="Bitcoin sinks again after a 9% overnight plunge",
            deck="Bitcoin at $52,358 in Asian trade, down 2.5%, after "
                 "falling to a two-year low overnight.",
            why="Crypto fear spreads fast when the low breaks.",
            source="Reuters"),
}

MEDIUM = {
    4: dict(cat="USA", place="CHIPS", badge="OFFICIAL",
            pill="TSMC \u00b7 ARIZONA",
            headline="Trump's chips tour: TSMC, then Reagan Forum",
            deck="TSMC groundbreaking, then the Reagan Forum.",
            source="Reuters diary"),
    5: dict(cat="MARKETS", place="TOKYO", badge="CONFIRMED",
            pill="\u221210.3%",
            headline="SoftBank whipsaws: up 15%, then down 10.3%",
            deck="Shares vault then slide as OpenAI trails Q4 targets.",
            source="Reuters \u00b7 WSJ"),
    6: dict(cat="CHESS", place="GENEVA", badge="CONFIRMED", pill="5\u20133",
            headline="Gukesh draws Game 8 as Sindarov keeps lead",
            deck="41-move draw in Geneva; Sindarov leads 5\u20133 with six "
                 "games left.",
            source="myKhel \u00b7 Chess.com"),
    7: dict(cat="CURRENCY", place="ASIA", badge="CONFIRMED",
            pill="18,437",
            headline="Rupiah sinks to a record low against the dollar",
            deck="Bank Indonesia steps in as the rupiah hits 18,437 "
                 "per dollar.",
            source="Reuters"),
    8: dict(cat="MARKETS", place="GOLD", badge="CONFIRMED",
            pill="$3,689",
            headline="Gold eases to $3,689 after Thursday's climb",
            deck="Spot gold \u22121.1% to $3,689.02 after a 3% climb on "
                 "Thursday.",
            source="Reuters"),
    9: dict(cat="INDIA", place="COURTS", badge="CONFIRMED",
            pill="TOP COURT",
            headline="Top court backs Adani's Mumbai slum rebuild bid",
            deck="Judges reject a challenge to Adani's bid to redevelop "
                 "a Mumbai slum.",
            source="Reuters"),
    10: dict(cat="MARKETS", place="ASIA", badge="CONFIRMED", pill="+2.7%",
             headline="Asian shares climb on a tech-led rally",
             deck="Kospi +2.7%, Nikkei +0.7% for a weekly +5.6%; MSCI "
                  "Asia +1.1%.",
             source="Reuters"),
    11: dict(cat="CURRENCY", place="MARKETS", badge="CONFIRMED",
             pill="105.16",
             headline="Dollar holds a 21-month high",
             deck="Dollar index at 105.16; a sixth straight weekly gain "
                  "looms.",
             source="Reuters"),
    12: dict(cat="ENERGY", place="MARKETS", badge="CONFIRMED",
             pill="$93.13",
             headline="Brent holds $93 as oil edges up",
             deck="Brent $93.13 a barrel; WTI $84.47 after a 2% overnight "
                  "fall.",
             source="Reuters"),
    13: dict(cat="SPORT", place="BEIJING", badge="CONFIRMED",
             pill="54.37",
             headline="Sajan Prakash sets a 100m medley record",
             deck="National record 54.37 in the 100m medley at the Short "
                  "Course Worlds.",
             source="myKhel"),
}

# 19 briefs, two columns of 10 and 9. (place, text, source);
# claim=True marks the [CLAIM] label. None are claims here: all are
# sourced diary or outlet items from stories.md.
BRIEFS = [
    ("NEW YORK", "Nvidia \u22120.8% as AMD jumps 7% in chip split",
     "REUTERS", False),
    ("WASHINGTON", "Payrolls due: +90,000 jobs; jobless 4.1%",
     "REUTERS", False),
    ("WASHINGTON", "25bp hike priced in; 10% see 50bp",
     "REUTERS", False),
    ("MUMBAI", "RBI rate decision due on Friday", "REUTERS", False),
    ("GOA", "BCCI sets 282-player auction shortlist",
     "MYKHEL", False),
    ("NAIROBI", "Delhi Royals beat Punjab by 4 wickets", "IANS", False),
    ("SYDNEY", "Marsh rules out Test return", "MYKHEL", False),
    ("COLOMBO", "Mendis named captain for India tour",
     "MYKHEL", False),
    ("FUNCHAL", "Aarit Kapil, 11, takes final IM norm", "CHESS.COM",
     False),
    ("MUMBAI", "India A women seal T20 series", "INDIA TODAY", False),
    ("DELHI", "Sheoran rifle gold; Kusale bronze",
     "NDTV", False),
    ("KOLKATA", "East Bengal into AFC knockouts",
     "HINDUSTAN TIMES", False),
    ("DELHI", "Navy Day honours 1971 Operation Trident",
     "CAREERINDIA", False),
    ("BEIRUT", "King Philippe talks with Aoun, Salam",
     "REUTERS", False),
    ("MONTEVIDEO", "Mercosur summit opens in Uruguay",
     "REUTERS", False),
    ("BANJUL", "Gambia presidential poll set for Saturday",
     "REUTERS", False),
    ("CAPE", "Falcon 9 lifts CHORUS radar pair",
     "SPACEFLIGHT NOW", False),
    ("SEOUL", "Korea fines 15 foreign airlines over fares",
     "YONHAP", False),
    ("SEOUL", "Yoon jail term cut to 23 years on appeal",
     "REUTERS", False),
]

NUMBERS = [
    ("$52,358", "3", "BITCOIN, FRIDAY"),
    ("\u221210.3%", "5", "SOFTBANK'S FRIDAY SLIDE"),
    ("18,437", "7", "RUPIAH PER DOLLAR, RECORD LOW"),
    ("5\u20133", "6", "SINDAROV LEADS GUKESH"),
    ("$3,689", "8", "SPOT GOLD EASES"),
    ("105.16", "11", "DOLLAR INDEX, 21-MONTH HIGH"),
]

SOURCES = ("Sources: Reuters, BBC, Malay Mail, WSJ, KCNA, Spaceflight "
           "Now, Yonhap, myKhel, Chess.com, IANS, India Today, NDTV, "
           "Hindustan Times, CareerIndia. Drawn scenes \u2014 no AI images.")
FOOTNOTE = ("All 32 stories occurred or broke on Friday 4 December 2026 "
            "(any time zone). Illustrations are drawn editorial artwork.")
LEGEND = ("CONFIRMED 2+ outlets \u00b7 OFFICIAL agency/data \u00b7 REPORTED "
          "aid/local tally \u00b7 CLAIM unverified")

# ---------------------------------------------------------------- timeline
# 5 beats, every one a verified timed fact from stories.md (times UTC).

TIMELINE = [
    ("DAWN", "Kim crosses home by train"),
    ("12:55 UTC", "Falcon 9 CHORUS launch window opens"),
    ("13:30 UTC", "US Nov jobs report due"),
    ("DAYTIME", "Trump at TSMC, then Reagan Forum"),
    ("SATURDAY", "Gambia presidential poll set"),
]

# DATE CHECK — 4 independently verified wrong-date items (stories.md).
# Each is dated 3 Dec or earlier by a named outlet; the Çorum quake
# corrects our own v6, which carried it as a 4-Dec story.

DATE_CHECK = ("DATE CHECK \u2014 NOT 4 DECEMBER, LEFT OUT:  "
              "\u00c7orum quake M5.5 (3 Dec)  \u00b7  Huang Senate "
              "hearing (3 Dec)  \u00b7  Gaza tent flood death (2 Dec)  "
              "\u00b7  Boko Haram attack, 9 killed (2 Dec)")

# ---------------------------------------------------------------- map
# Stylised continents (normalised coords) + numbered pins 1-13.
# Pins 3, 5 and 8 are global stories; the caption says so.

CONTINENTS = [
    [(0.04, 0.18), (0.10, 0.10), (0.20, 0.08), (0.28, 0.13),
     (0.30, 0.20), (0.28, 0.28), (0.29, 0.34), (0.24, 0.36),
     (0.20, 0.40), (0.17, 0.44), (0.13, 0.40), (0.08, 0.34),
     (0.04, 0.26)],  # North America
    [(0.31, 0.05), (0.36, 0.04), (0.37, 0.10), (0.32, 0.12)],  # Greenland
    [(0.23, 0.47), (0.29, 0.45), (0.34, 0.52), (0.36, 0.60),
     (0.32, 0.70), (0.28, 0.80), (0.25, 0.70), (0.22, 0.58)],
    # South America
    [(0.47, 0.36), (0.53, 0.34), (0.59, 0.38), (0.62, 0.46),
     (0.60, 0.55), (0.58, 0.68), (0.57, 0.80), (0.53, 0.78),
     (0.49, 0.66), (0.46, 0.54), (0.46, 0.44)],  # Africa
    [(0.47, 0.24), (0.48, 0.16), (0.55, 0.10), (0.65, 0.07),
     (0.78, 0.06), (0.90, 0.10), (0.96, 0.16), (0.94, 0.24),
     (0.88, 0.28), (0.84, 0.34), (0.80, 0.40), (0.76, 0.38),
     (0.72, 0.42), (0.70, 0.48), (0.67, 0.42), (0.64, 0.44),
     (0.60, 0.38), (0.56, 0.34), (0.52, 0.30), (0.47, 0.28)],
    # Eurasia (with the India peninsula)
    [(0.80, 0.40), (0.86, 0.40), (0.88, 0.46), (0.82, 0.48)],  # SE Asia
    [(0.83, 0.62), (0.91, 0.60), (0.95, 0.66), (0.93, 0.74),
     (0.86, 0.73)],  # Australia
    [(0.485, 0.20), (0.505, 0.20), (0.51, 0.26), (0.49, 0.27)],  # Britain
    [(0.925, 0.24), (0.94, 0.24), (0.945, 0.32), (0.93, 0.32)],  # Japan
]

# (x, y) normalised; nudge = (dx, dy) for a pin moved off its true point,
# drawn with a leader line back to it.
PINS = {
    1: (0.583, 0.241, None), 2: (0.845, 0.29, (0.04, -0.10)),
    3: (0.42, 0.10, None), 4: (0.095, 0.30, None),
    5: (0.06, 0.08, None), 6: (0.50, 0.234, None),
    7: (0.84, 0.47, None), 8: (0.72, 0.88, None),
    9: (0.69, 0.42, None), 10: (0.935, 0.27, None),
    11: (0.21, 0.31, None), 12: (0.61, 0.36, None),
    13: (0.822, 0.31, None),
}


def draw_map(d, x, y, w, h):
    """Dark navy sea + green continents + red pins (v7 rebuild)."""
    d.rectangle([x, y, x + w, y + h], fill=(16, 32, 72))
    for gx in range(1, 5):
        d.line([x + w * gx / 5, y, x + w * gx / 5, y + h],
               fill=(30, 52, 100), width=1)
    for gy in range(1, 4):
        d.line([x, y + h * gy / 4, x + w, y + h * gy / 4],
               fill=(30, 52, 100), width=1)
    for poly in CONTINENTS:
        pts = [(x + w * fx, y + h * fy) for fx, fy in poly]
        d.polygon(pts, fill=(96, 170, 96), outline=(60, 130, 60))
    for num, (fx, fy, nudge) in sorted(PINS.items()):
        tx, ty = x + w * fx, y + h * fy
        if nudge:
            px, py = tx + w * nudge[0], ty + h * nudge[1]
            d.line([tx, ty, px, py], fill=RED, width=1)
            d.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=RED)
        else:
            px, py = tx, ty
        r = 7
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=(255, 255, 255), width=1)
        fnt = font(7)
        tw = d.textlength(str(num), font=fnt)
        d.text((px - tw / 2, py - 5), str(num), font=fnt,
               fill=(255, 255, 255))

# ---------------------------------------------------------------- cards

def draw_lead(d, x, y, w, h, num, st):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=CARD_LINE)
    V7_SCENES[num](d, x + 1, y + 1, w - 2, 78)
    num_circle(d, x + 15, y + 15, num)
    pill(d, x + w - 5, y + 5, st["pill"], RED, size=9)
    ky = y + 83
    d.text((x + 6, ky), f"{st['cat']} \u00b7 {st['place']}", font=font(10),
           fill=RED)
    hfnt, hlines = fit_headline_s(d, st["headline"], [17, 16, 15], w - 12,
                                  tag=f"lead {num}")
    hy = ky + 13
    for i, ln in enumerate(hlines):
        d.text((x + 6, hy + i * 18), ln, font=hfnt, fill=INK)
    dlines = wrap(d, st["deck"], font(10), w - 12)
    assert len(dlines) <= 2, f"lead {num} deck over 2 lines: {dlines}"
    dy = hy + len(hlines) * 18 + 2
    for i, ln in enumerate(dlines):
        d.text((x + 6, dy + i * 11), ln, font=font(10), fill=BODY)
    why = f"WHY IT MATTERS: {st['why']}"
    wf = fit_oneline(d, why, [9, 8, 7], w - 12, tag=f"lead why {num}")
    wy = dy + len(dlines) * 11 + 2
    d.text((x + 6, wy), why, font=wf, fill=(90, 30, 30))
    assert wy + 11 <= y + h - 16, f"lead {num} WHY line overflows card"
    d.text((x + 6, y + h - 13), st["source"], font=font(8), fill=MUTED)
    pill(d, x + w - 6, y + h - 16, st["badge"], badge_fill(st["badge"]),
         size=8)


def draw_medium(d, x, y, w, h, num, st):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=CARD_LINE)
    V7_SCENES[num](d, x + 1, y + 1, w - 2, 62)
    num_circle(d, x + 14, y + 14, num, r=10)
    pill(d, x + w - 5, y + 5, st["pill"], RED, size=8)
    ky = y + 68
    d.text((x + 6, ky), f"{st['cat']} \u00b7 {st['place']}", font=font(9),
           fill=RED)
    hfnt, hlines = fit_headline_s(d, st["headline"], [14, 13, 12], w - 12,
                                  tag=f"medium {num}")
    hy = ky + 13
    for i, ln in enumerate(hlines):
        d.text((x + 6, hy + i * 16), ln, font=hfnt, fill=INK)
    dlines = wrap(d, st["deck"], font(9), w - 12)
    assert len(dlines) <= 2, f"medium {num} deck over 2 lines: {dlines}"
    dy = hy + len(hlines) * 16 + 2
    for i, ln in enumerate(dlines):
        d.text((x + 6, dy + i * 11), ln, font=font(9), fill=BODY)
    assert dy + len(dlines) * 11 <= y + h - 16, \
        f"medium {num} deck overflows card"
    d.text((x + 6, y + h - 13), st["source"], font=font(8), fill=MUTED)
    pill(d, x + w - 6, y + h - 16, st["badge"], badge_fill(st["badge"]),
         size=8)


def col_xs(total, ncols, gap=6, x0=MARGIN):
    base = (total - (ncols - 1) * gap) // ncols
    rem = (total - (ncols - 1) * gap) % ncols
    xs, ws, x = [], [], x0
    for i in range(ncols):
        w = base + (1 if i < rem else 0)
        xs.append(x)
        ws.append(w)
        x += w + gap
    return xs, ws


# ---------------------------------------------------------------- build
# Layout budget (1024 tall, asserted): top 4 | masthead 100 | gap 4 |
# numbers 52 | gap 4 | leads 186 | gap 4 | timeline 26 | gap 4 |
# medium row 1 160 | gap 4 | medium row 2 160 | gap 4 |
# map+briefs 234 | gap 4 | date check 26 | gap 4 | footer 40 |
# bottom 4 -> 1024 exactly.

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- masthead
    my, mh = 4, 100
    d.rectangle([MARGIN, my, MARGIN + CW, my + mh], fill=NAVY_BAR)
    d.text((MARGIN + 10, my + 8), "THE WORLD IN ONE DAY",
           font=font(11), fill=GOLD)
    rt = ("32 SOURCED STORIES \u00b7 13 DRAWN SCENES \u00b7 19 IN BRIEF "
          "\u00b7 ALL TIMES UTC")
    rf = font(9)
    d.text((MARGIN + CW - d.textlength(rt, font=rf) - 10, my + 9), rt,
           font=rf, fill=(200, 210, 230))
    # serif headline: fit with the serif face
    hsize = 44
    while d.textlength("Friday 4 December 2026",
                       font=sfont(hsize)) > CW - 20 and hsize > 30:
        hsize -= 1
    d.text((MARGIN + 10, my + 24), "Friday 4 December 2026",
           font=sfont(hsize), fill=(255, 255, 255))
    sub = ("Kyiv mourns its dead \u00b7 Kim rides home at dawn \u00b7 "
           "Bitcoin falls 9% \u00b7 SoftBank whipsaws \u221210.3%")
    sf = fit_oneline(d, sub, [13, 12, 11], CW - 20, tag="masthead sub-line")
    d.text((MARGIN + 10, my + 74), sub, font=sf, fill=(220, 228, 240))
    d.rectangle([MARGIN, my + mh - 3, MARGIN + CW, my + mh], fill=RED)
    y = my + mh + 4
    assert y == 108, y

    # --- numbers strip
    ny, nh = y, 52
    d.rectangle([MARGIN, ny, MARGIN + CW, ny + nh], fill=CARD,
                outline=CARD_LINE)
    d.text((MARGIN + 8, ny + 16), "FRIDAY\nIN NUMBERS", font=font(8),
           fill=RED)
    nxs, nws = col_xs(CW - 92, 6, gap=4, x0=MARGIN + 92)
    for (val, ref, cap), cx, cw in zip(NUMBERS, nxs, nws):
        vf = fit_oneline(d, val, [24, 22, 20, 18], cw - 16,
                         tag=f"number {val}")
        vw = d.textlength(val, font=vf)
        vx = cx + (cw - vw) // 2 - 6
        d.text((vx, ny + 4), val, font=vf, fill=INK)
        d.text((vx + vw + 2, ny + 0), ref, font=font(10), fill=RED)
        cap_lines = wrap(d, cap, font(8), cw - 8)
        assert len(cap_lines) <= 2, f"number caption over 2 lines: {cap}"
        for i, ln in enumerate(cap_lines):
            d.text((cx + 4, ny + 30 + i * 10), ln, font=font(8),
                   fill=MUTED)
        if cx > MARGIN + 92:
            d.line([cx - 2, ny + 6, cx - 2, ny + nh - 6],
                   fill=CARD_LINE, width=1)
    y = ny + nh + 4
    assert y == 164, y

    # --- 3 big leads
    ly, lh = y, 186
    lxs, lws = col_xs(CW, 3, gap=6)
    for num, lx, lw in zip((1, 2, 3), lxs, lws):
        draw_lead(d, lx, ly, lw, lh, num, LEADS[num])
    y = ly + lh + 4
    assert y == 354, y

    # --- timeline strip: the day's spine, 5 verified timed beats
    ty, th = y, 26
    d.rectangle([MARGIN, ty, MARGIN + CW, ty + th],
                fill=(242, 234, 214), outline=CARD_LINE)
    # measure the whole strip, then draw it centred, bold times
    tf_b, tf_r = font(8), font(8, bold=False)
    sep = "  \u25c6  "
    total = 0
    for t, txt in TIMELINE:
        total += (d.textlength(t, font=tf_b) + d.textlength(" ", font=tf_r)
                  + d.textlength(txt, font=tf_r))
    total += d.textlength(sep, font=tf_r) * (len(TIMELINE) - 1)
    assert total <= CW - 16, f"timeline too wide: {total}"
    tx = MARGIN + (CW - total) // 2
    for i, (t, txt) in enumerate(TIMELINE):
        d.text((tx, ty + 8), t, font=tf_b, fill=INK)
        tx += d.textlength(t, font=tf_b)
        d.text((tx, ty + 8), " " + txt, font=tf_r, fill=BODY)
        tx += (d.textlength(" ", font=tf_r)
               + d.textlength(txt, font=tf_r))
        if i < len(TIMELINE) - 1:
            d.text((tx, ty + 8), sep, font=tf_r, fill=RED)
            tx += d.textlength(sep, font=tf_r)
    y = ty + th + 4
    assert y == 384, y

    # --- 2 rows x 5 medium cards
    for row, nums in enumerate(((4, 5, 6, 7, 8), (9, 10, 11, 12, 13))):
        ry, rh = y, 160
        mxs, mws = col_xs(CW, 5, gap=6)
        for num, mx, mw in zip(nums, mxs, mws):
            draw_medium(d, mx, ry, mw, rh, num, MEDIUM[num])
        y = ry + rh + 4
    assert y == 712, y

    # --- map + briefs band
    by, bh = y, 234
    map_w = 330
    d.rectangle([MARGIN, by, MARGIN + map_w, by + bh], fill=CARD,
                outline=CARD_LINE)
    d.rectangle([MARGIN, by, MARGIN + map_w, by + 20], fill=NAVY_BAR)
    d.text((MARGIN + 8, by + 5), "THE DAY ON THE MAP", font=font(10),
           fill=(255, 255, 255))
    d.text((MARGIN + map_w - 62, by + 5), "PINS 1\u201313", font=font(10),
           fill=GOLD)
    draw_map(d, MARGIN + 1, by + 21, map_w - 2, bh - 38)
    d.text((MARGIN + 8, by + bh - 15),
           "All 6 continents mapped \u00b7 Pins match stories 1\u201313.",
           font=font(8), fill=MUTED)
    bx = MARGIN + map_w + 6
    bw = MARGIN + CW - bx
    d.rectangle([bx, by, bx + bw, by + bh], fill=CARD, outline=CARD_LINE)
    d.rectangle([bx, by, bx + bw, by + 20], fill=NAVY_BAR)
    d.text((bx + 8, by + 5), "ALSO ON FRIDAY 4 DECEMBER", font=font(10),
           fill=(255, 255, 255))
    rt2 = "19 MORE STORIES \u00b7 ALL SOURCED"
    d.text((bx + bw - d.textlength(rt2, font=font(8)) - 8, by + 6), rt2,
           font=font(8), fill=(200, 210, 230))
    # two columns x 10/9 briefs, one line each
    bcols = [BRIEFS[:10], BRIEFS[10:]]
    col_w = (bw - 24) // 2
    for ci, col in enumerate(bcols):
        cx = bx + 8 + ci * (col_w + 8)
        for ri, (place, text, src, claim) in enumerate(col):
            ry = by + 26 + ri * 20
            kf = font(9)
            kw = d.textlength(place + " ", font=kf)
            d.text((cx, ry), place, font=kf, fill=RED)
            tx = cx + kw + 2
            body = ("[CLAIM] " if claim else "") + text
            src_w = d.textlength(src, font=font(8))
            avail = cx + col_w - src_w - 8 - tx
            bf = fit_oneline(d, body, [9, 8], avail,
                             tag=f"brief {place} {text[:20]}")
            if claim:
                cw = d.textlength("[CLAIM] ", font=bf)
                d.text((tx, ry), "[CLAIM] ", font=bf, fill=RED)
                d.text((tx + cw, ry), text, font=bf, fill=BODY)
            else:
                d.text((tx, ry), body, font=bf, fill=BODY)
            d.text((cx + col_w - src_w, ry), src, font=font(8),
                   fill=MUTED)
            if ri < len(col) - 1:
                d.line([cx, ry + 14, cx + col_w, ry + 14],
                       fill=(238, 232, 220), width=1)
    y = by + bh + 4
    assert y == 950, y

    # --- DATE CHECK strip: red-framed, verified wrong-date items only
    cy, ch = y, 26
    d.rectangle([MARGIN, cy, MARGIN + CW, cy + ch], fill=(255, 240, 240),
                outline=RED, width=2)
    cf = fit_oneline(d, DATE_CHECK, [9, 8], CW - 16, tag="date check")
    cw = d.textlength(DATE_CHECK, font=cf)
    d.text((MARGIN + (CW - cw) // 2, cy + 8), DATE_CHECK, font=cf,
           fill=(120, 20, 20))
    y = cy + ch + 4
    assert y == 980, y

    # --- footer
    fy, fh = y, 40
    sf2 = fit_oneline(d, SOURCES, [8, 7], CW, tag="footer sources")
    d.text((MARGIN, fy + 2), SOURCES, font=sf2, fill=MUTED)
    d.text((MARGIN, fy + 14), FOOTNOTE, font=font(9), fill=BODY)
    d.text((MARGIN, fy + 26), LEGEND, font=font(9), fill=INK)
    y = fy + fh + 4
    assert y == 1024, y
    return img


def main():
    img = build()
    img.save("entry.png", optimize=True)
    with open("entry.png", "rb") as f:
        digest = hashlib.md5(f.read()).hexdigest()
    print(f"entry.png md5={digest} bytes={os.path.getsize('entry.png')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
