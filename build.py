#!/usr/bin/env python3
"""news-image-20261204 v10 — "The World in One Day" front-page renderer.

H10: "Bold-flat redraw in #1's visual language + zero-market
numbers strip, same facts, same stories." v9 proved the mix was the
gap (980,986, best in the NI04 line) but its scenes are still busy
illustrated postcards — gradients, small fiddly elements, slower to
read — while #1 (cinder-vale, 990,690) is flat-bold: 2–3 flat colour
blocks, one big silhouette per scene, readable in under a second.
v10 transplants #1's visual system onto v9's settled content: all
13 scenes redrawn flat-bold (no gradients), lead headlines ~15%
larger, masthead title full-width, one graphic device per lead
(sunburst on Kyiv, DAWN TRAIN arrow banner on Kim, spiky mine
marker on Hormuz), and the numbers strip's last market number
replaced (Bitcoin $52,358 -> 13:30 UTC US Nov jobs report due,
already verified in stories.md). No story, headline, deck, brief,
DATE CHECK item or timeline beat changes. All scenes drawn in code
(no AI images, no network at runtime). Deterministic: same input ->
byte-identical entry.png.

Layout budget (1024 tall, asserted in code):
  top 4 | masthead 100 | gap 4 | numbers 52 | gap 4 | leads 186 |
  gap 4 | timeline 26 | gap 4 | medium row 1 160 | gap 4 |
  medium row 2 160 | gap 4 | map+briefs 222 | gap 4 |
  date check 38 | gap 4 | footer 40 | bottom 4 -> 1024 exactly.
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
DARK_GOLD = (160, 110, 0)  # CLAIM badge: gold dark enough for white text

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SERIF = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF_REG = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SERIF_DISPLAY = ("/usr/share/fonts/truetype/noto/"
                 "NotoSerifDisplay-Black.ttf")


def font(size, bold=True):
    # PIL silently rounds fractional sizes; only integers are ever passed.
    assert isinstance(size, int), f"fractional font size {size!r}"
    return ImageFont.truetype(BOLD if bold else REG, size)


def sfont(size, bold=True):
    assert isinstance(size, int), f"fractional font size {size!r}"
    return ImageFont.truetype(SERIF if bold else SERIF_REG, size)


def dfont(size):
    """Newspaper masthead face: Noto Serif Display Black."""
    assert isinstance(size, int), f"fractional font size {size!r}"
    return ImageFont.truetype(SERIF_DISPLAY, size)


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
    """Serif headline: largest size wrapping to <= max_lines, no widow.

    v10: when the greedy wrap strands a one-word last line, try every
    two-line split and take the most balanced widow-free one — the
    words are unchanged, only the break point moves (this is what
    lets the enlarged lead headlines fit: "Kyiv falls silent to /
    mourn its dead" instead of a stranded "dead")."""
    for size in sizes:
        fnt = sfont(size)
        lines = wrap(d, text, fnt, max_w)
        if len(lines) > max_lines:
            continue
        if len(lines) > 1 and len(lines[-1].split()) < 2:
            if max_lines == 2:
                words = text.split()
                best = None
                for k in range(1, len(words) - 1):
                    l1 = " ".join(words[:k])
                    l2 = " ".join(words[k:])
                    w1 = d.textlength(l1, font=fnt)
                    w2 = d.textlength(l2, font=fnt)
                    if w1 <= max_w and w2 <= max_w:
                        score = max(w1, w2)
                        if best is None or score < best[0]:
                            best = (score, [l1, l2])
                if best is not None:
                    return fnt, best[1]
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
    if badge == "CLAIM":
        return DARK_GOLD
    return ORANGE  # REPORTED


def num_circle(d, cx, cy, num, r=11):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255),
              outline=INK, width=2)
    fnt = font(11)
    tw = d.textlength(str(num), font=fnt)
    d.text((cx - tw / 2, cy - 8), str(num), font=fnt, fill=INK)


# ---------------------------------------------------------------- scenes
# Each painter draws inside (x, y, w, h). Lead scenes are 78px tall,
# medium scenes 62px tall. All drawn in code; no AI images.

def scene_kyiv_mourning(d, x, y, w, h):
    """Lead 1: Kyiv at dawn — flat amber sky, one big flat navy
    skyline silhouette, a big sunburst (the lead-1 graphic device),
    five white memorial candles on a flat cream pavement band."""
    # flat amber dawn sky, single block
    d.rectangle([x, y, x + w, y + h], fill=(250, 190, 90))
    # sunburst device: big gold disc + 12 triangular rays, left of
    # centre (clear of the number circle and the pill)
    sx, sy = x + w * 0.30, y + h * 0.30
    for i in range(12):
        a0 = math.radians(i * 30)
        a1 = math.radians(i * 30 + 12)
        d.polygon([(sx, sy),
                   (sx + 26 * math.cos(a0), sy + 26 * math.sin(a0)),
                   (sx + 26 * math.cos(a1), sy + 26 * math.sin(a1))],
                  fill=(255, 196, 60))
    d.ellipse([sx - 13, sy - 13, sx + 13, sy + 13], fill=(255, 214, 90),
              outline=(230, 140, 20), width=2)
    # one flat navy skyline silhouette, two heights, one colour
    d.rectangle([x + w * 0.02, y + h * 0.48, x + w * 0.20, y + h * 0.84],
                fill=(38, 52, 96))
    d.rectangle([x + w * 0.24, y + h * 0.36, x + w * 0.42, y + h * 0.84],
                fill=(38, 52, 96))
    d.rectangle([x + w * 0.46, y + h * 0.52, x + w * 0.60, y + h * 0.84],
                fill=(38, 52, 96))
    d.rectangle([x + w * 0.64, y + h * 0.40, x + w * 0.82, y + h * 0.84],
                fill=(38, 52, 96))
    d.rectangle([x + w * 0.86, y + h * 0.56, x + w * 0.98, y + h * 0.84],
                fill=(38, 52, 96))
    # four lit windows, one colour, big enough to read
    for fx, fy in ((0.08, 0.58), (0.30, 0.48), (0.52, 0.62),
                   (0.70, 0.52)):
        d.rectangle([x + w * fx, y + h * fy, x + w * fx + 7,
                     y + h * fy + 8], fill=(255, 214, 90))
    # flat cream pavement band
    d.rectangle([x, y + h * 0.84, x + w, y + h], fill=(232, 214, 180))
    # five memorial candles with flames
    for fx in (0.14, 0.32, 0.50, 0.68, 0.86):
        cx = x + w * fx
        cy = y + h * 0.93
        d.rectangle([cx - 3, cy - 11, cx + 3, cy], fill=(250, 246, 235),
                    outline=(200, 190, 170))
        d.polygon([(cx, cy - 19), (cx + 4, cy - 12), (cx - 4, cy - 12)],
                  fill=(255, 170, 0))


def scene_kim_train(d, x, y, w, h):
    """Lead 2: Kim's dawn return — flat orange sky, one big flat
    green train silhouette, flat dark-green hill band, arrow-banner
    device reading DAWN TRAIN with a red arrow."""
    # flat orange sunrise sky, single block
    d.rectangle([x, y, x + w, y + h], fill=(255, 140, 40))
    # big flat pale sun, low left — clear of the banner, the pill
    # and the number circle (first render put it under the banner
    # and the banner sliced it into a half-disc)
    sx, sy = x + w * 0.16, y + h * 0.40
    d.ellipse([sx - 13, sy - 13, sx + 13, sy + 13], fill=(255, 240, 180))
    # arrow-banner device: white strip + red text + red arrow,
    # below the pill band, clear of the number circle; text inset
    # 12px so the D is not clipped by the strip's left edge
    bx0, by0 = x + w * 0.28, y + h * 0.05
    bx1, by1 = x + w * 0.64, y + h * 0.23
    d.rectangle([bx0, by0, bx1, by1], fill=(255, 255, 255),
                outline=(183, 28, 28), width=2)
    d.polygon([(bx1, by0), (bx1 + 10, (by0 + by1) / 2), (bx1, by1)],
              fill=(183, 28, 28))
    d.text((bx0 + 12, by0 + 2), "DAWN TRAIN", font=font(9),
           fill=(183, 28, 28))
    # flat dark-green hill band
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(38, 84, 44))
    # one big flat green train silhouette: body + roof stripe +
    # yellow windows, nose right
    ty0, ty1 = y + h * 0.58, y + h * 0.88
    d.rectangle([x + w * 0.04, ty0, x + w * 0.96, ty1], fill=(16, 70, 36))
    d.rectangle([x + w * 0.04, ty0, x + w * 0.96, ty0 + 5],
                fill=(255, 220, 120))
    for i in range(6):
        wx = x + w * (0.09 + i * 0.14)
        d.rectangle([wx, ty0 + 10, wx + w * 0.08, ty0 + 22],
                    fill=(255, 220, 120))
    # headlamp + rails
    d.ellipse([x + w * 0.93, ty0 + 24, x + w * 0.93 + 7, ty0 + 31],
              fill=(255, 240, 150))
    d.line([x, y + h * 0.92, x + w, y + h * 0.92], fill=(40, 40, 40),
           width=3)


def scene_hormuz(d, x, y, w, h):
    """Lead 3: Hormuz — flat orange sky, flat dark-navy sea, one
    giant black tanker silhouette, small fire amidships, spiky mine
    marker device floating in the sea."""
    # two flat blocks: orange sky, navy sea
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(232, 110, 30))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(24, 48, 84))
    # flat pale sun, left of centre
    sx, sy = x + w * 0.28, y + h * 0.30
    d.ellipse([sx - 14, sy - 14, sx + 14, sy + 14], fill=(255, 236, 170))
    # giant black tanker silhouette: hull + deck block + funnel
    hx0, hx1 = x + w * 0.05, x + w * 0.95
    hy0, hy1 = y + h * 0.42, y + h * 0.68
    d.polygon([(hx0, hy0), (hx1 - 18, hy0), (hx1, hy0 + 8),
               (hx1, hy1), (hx0, hy1)], fill=(18, 22, 30))
    d.rectangle([hx0 + 6, hy0 - 12, hx0 + 46, hy0], fill=(18, 22, 30))
    for i, col in enumerate(((150, 60, 50), (180, 130, 40),
                             (40, 110, 110))):
        cx0 = x + w * (0.26 + i * 0.16)
        d.rectangle([cx0, hy0 - 12, cx0 + w * 0.12, hy0], fill=col)
    d.rectangle([x + w * 0.82, hy0 - 20, x + w * 0.88, hy0],
                fill=(30, 34, 44))
    d.rectangle([x + w * 0.82, hy0 - 20, x + w * 0.88, hy0 - 14],
                fill=(183, 28, 28))
    # small flat fire amidships (the claim) + two smoke dots
    fx = x + w * 0.58
    d.polygon([(fx, hy0 - 18), (fx + 7, hy0 - 7), (fx - 7, hy0 - 7)],
              fill=(255, 170, 0))
    d.ellipse([fx + 4, hy0 - 24, fx + 12, hy0 - 16], fill=(60, 60, 66))
    d.ellipse([fx + 10, hy0 - 30, fx + 18, hy0 - 22], fill=(60, 60, 66))
    # mine-marker device: spiky black mine in the sea, red ring
    mx, my = x + w * 0.88, y + h * 0.82
    for i in range(8):
        ang = math.radians(i * 45)
        d.line([mx + 7 * math.cos(ang), my + 7 * math.sin(ang),
                mx + 12 * math.cos(ang), my + 12 * math.sin(ang)],
               fill=(18, 22, 30), width=2)
    d.ellipse([mx - 8, my - 8, mx + 8, my + 8], fill=(18, 22, 30),
              outline=(183, 28, 28), width=2)
    d.ellipse([mx - 2, my - 2, mx + 2, my + 2], fill=(255, 255, 255))


def scene_fab(d, x, y, w, h):
    """Medium 13: chip fab — flat orange sky, one small flat pale
    sun, one big flat blue-and-white fab block with a red base
    stripe."""
    d.rectangle([x, y, x + w, y + h], fill=(255, 150, 50))
    # small flat pale sun, clear of the pill and the number circle
    sx, sy = x + w * 0.45, y + h * 0.20
    d.ellipse([sx - 9, sy - 9, sx + 9, sy + 9], fill=(255, 240, 170))
    # one big flat fab block: white walls, blue header, blue windows
    d.rectangle([x + w * 0.18, y + h * 0.34, x + w * 0.94, y + h * 0.92],
                fill=(250, 250, 250), outline=(140, 150, 160))
    d.rectangle([x + w * 0.18, y + h * 0.34, x + w * 0.94, y + h * 0.46],
                fill=(13, 60, 140))
    for r in range(2):
        for c in range(5):
            wx = x + w * (0.24 + c * 0.14)
            wy = y + h * (0.54 + r * 0.18)
            d.rectangle([wx, wy, wx + w * 0.09, wy + h * 0.10],
                        fill=(60, 140, 210), outline=(40, 90, 150))
    # flat red base stripe
    d.rectangle([x + w * 0.18, y + h * 0.88, x + w * 0.94, y + h * 0.92],
                fill=(183, 28, 28))


def scene_chess(d, x, y, w, h):
    """Medium 11: chess — flat green felt, one big flat 4x4 board,
    one white king silhouette vs one black queen silhouette, big
    flat white 5–3 score strip."""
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
    # white king silhouette (left) and black queen silhouette (right)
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
    # big flat white score strip: 5 over 3, one colour each
    d.rectangle([x + w * 0.74, y + h * 0.18, x + w * 0.96, y + h * 0.82],
                fill=(255, 255, 255))
    d.text((x + w * 0.77, y + h * 0.36), "5", font=font(18), fill=RED)
    d.text((x + w * 0.86, y + h * 0.36), "3", font=font(18), fill=INK)


def scene_courthouse(d, x, y, w, h):
    """Medium 12: courthouse — flat blue sky, one big flat white
    courthouse silhouette (pediment + four columns), flat green
    ground band."""
    d.rectangle([x, y, x + w, y + h], fill=(178, 214, 238))
    # flat green ground band
    d.rectangle([x, y + h * 0.82, x + w, y + h], fill=(74, 140, 74))
    # one flat white courthouse silhouette
    d.polygon([(x + w * 0.14, y + h * 0.38), (x + w * 0.50, y + h * 0.10),
               (x + w * 0.86, y + h * 0.38)], fill=(240, 236, 220),
              outline=(150, 140, 120))
    d.ellipse([x + w * 0.47, y + h * 0.20, x + w * 0.53, y + h * 0.32],
              fill=(21, 101, 192))
    for fx in (0.20, 0.36, 0.52, 0.68):
        d.rectangle([x + w * fx, y + h * 0.40, x + w * (fx + 0.06),
                     y + h * 0.82], fill=(250, 248, 240),
                    outline=(180, 170, 150))
    # two flat step bars
    d.rectangle([x + w * 0.10, y + h * 0.82, x + w * 0.90, y + h * 0.88],
                fill=(210, 205, 195))
    d.rectangle([x + w * 0.06, y + h * 0.88, x + w * 0.94, y + h * 0.94],
                fill=(190, 185, 175))


def scene_italy_strike(d, x, y, w, h):
    """Medium 4: Italy strike — flat pale sky, one big flat red bus
    silhouette in front, flat dark halted-train bar behind it."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 226, 238))
    # flat dark halted-train bar with yellow windows
    d.rectangle([x + w * 0.06, y + h * 0.28, x + w * 0.94, y + h * 0.46],
                fill=(58, 72, 88))
    for i in range(5):
        wx = x + w * (0.10 + i * 0.17)
        d.rectangle([wx, y + h * 0.32, wx + w * 0.10, y + h * 0.42],
                    fill=(255, 220, 120))
    # one big flat red bus silhouette
    bx0, by0 = x + w * 0.08, y + h * 0.52
    bx1, by1 = x + w * 0.92, y + h * 0.88
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=6, fill=(183, 28, 28))
    d.rectangle([bx0 + 6, by0 + 5, bx1 - 6, by0 + 15],
                fill=(240, 240, 240))
    for i in range(3):
        wx = bx0 + 12 + i * 44
        d.rectangle([wx, by0 + 6, wx + 30, by0 + 14],
                    fill=(178, 214, 238))
    for wx in (bx0 + 24, bx1 - 24):
        d.ellipse([wx - 8, by1 - 4, wx + 8, by1 + 6], fill=(30, 30, 30))
    # flat grey road band
    d.rectangle([x, y + h * 0.90, x + w, y + h], fill=(120, 118, 112))


def scene_sydney_heat(d, x, y, w, h):
    """Medium 5: Sydney heat — flat orange sky, one big flat pale
    sun, one flat grey skyline silhouette, flat red thermometer."""
    d.rectangle([x, y, x + w, y + h], fill=(255, 150, 50))
    # big flat pale sun, top-left
    sx, sy = x + w * 0.20, y + h * 0.28
    d.ellipse([sx - 15, sy - 15, sx + 15, sy + 15], fill=(255, 240, 170))
    # one flat grey skyline silhouette, one colour
    d.rectangle([x + w * 0.04, y + h * 0.58, x + w * 0.16, y + h * 0.94],
                fill=(120, 112, 96))
    d.rectangle([x + w * 0.18, y + h * 0.46, x + w * 0.30, y + h * 0.94],
                fill=(120, 112, 96))
    d.rectangle([x + w * 0.32, y + h * 0.62, x + w * 0.44, y + h * 0.94],
                fill=(120, 112, 96))
    d.rectangle([x + w * 0.46, y + h * 0.54, x + w * 0.58, y + h * 0.94],
                fill=(120, 112, 96))
    # flat red thermometer, right side (clear of the pill)
    tx = x + w * 0.88
    d.rectangle([tx - 3, y + h * 0.30, tx + 3, y + h * 0.78],
                fill=(255, 255, 255), outline=(150, 150, 150))
    d.rectangle([tx - 2, y + h * 0.52, tx + 2, y + h * 0.78],
                fill=(183, 28, 28))
    d.ellipse([tx - 7, y + h * 0.76, tx + 7, y + h * 0.90],
              fill=(183, 28, 28), outline=(150, 150, 150))
    # flat dry-ochre ground band
    d.rectangle([x, y + h * 0.94, x + w, y + h], fill=(200, 160, 90))


def scene_woolworths(d, x, y, w, h):
    """Medium 6: Woolworths ruling — flat green storefront fascia,
    flat cream wall with two glass doors, one big flat yellow sale
    tag slashed by a red cross."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 240))
    # flat green fascia with white wordmark
    d.rectangle([x + w * 0.06, y + h * 0.16, x + w * 0.94, y + h * 0.34],
                fill=(27, 122, 46))
    d.text((x + w * 0.16, y + h * 0.20), "SUPERMARKET", font=font(9),
           fill=(255, 255, 255))
    # flat cream wall + two glass doors
    d.rectangle([x + w * 0.06, y + h * 0.34, x + w * 0.94, y + h * 0.88],
                fill=(250, 248, 240), outline=(180, 170, 150))
    for i in range(2):
        wx = x + w * (0.12 + i * 0.26)
        d.rectangle([wx, y + h * 0.42, wx + w * 0.18, y + h * 0.80],
                    fill=(178, 214, 238), outline=(120, 140, 160))
    # big flat yellow sale tag, red cross first, SALE on top
    tx0, ty0 = x + w * 0.68, y + h * 0.48
    tx1, ty1 = x + w * 0.96, y + h * 0.82
    d.rectangle([tx0, ty0, tx1, ty1], fill=(245, 179, 1),
                outline=(180, 130, 0))
    d.line([tx0 + 2, ty0 + 2, tx1 - 2, ty1 - 2], fill=(183, 28, 28),
           width=3)
    d.line([tx1 - 2, ty0 + 2, tx0 + 2, ty1 - 2], fill=(183, 28, 28),
           width=3)
    # white backing behind SALE so the red cross does not strike
    # through the word itself
    d.rectangle([tx0 + 5, ty0 + 4, tx0 + 47, ty0 + 18],
                fill=(255, 255, 255))
    d.text((tx0 + 9, ty0 + 5), "SALE", font=font(10), fill=(120, 80, 0))
    # flat grey pavement band
    d.rectangle([x, y + h * 0.88, x + w, y + h], fill=(190, 185, 175))


def scene_flu_hospital(d, x, y, w, h):
    """Medium 7: England flu — flat cold-blue sky, one big flat
    white hospital block with blue roof band, one big flat red
    cross, flat blue bed bars along the bottom."""
    d.rectangle([x, y, x + w, y + h], fill=(178, 214, 238))
    # one big flat white hospital block + blue roof band
    d.rectangle([x + w * 0.10, y + h * 0.20, x + w * 0.90, y + h * 0.88],
                fill=(250, 250, 250), outline=(140, 150, 160))
    d.rectangle([x + w * 0.10, y + h * 0.20, x + w * 0.90, y + h * 0.34],
                fill=(21, 101, 192))
    d.text((x + w * 0.20, y + h * 0.23), "HOSPITAL", font=font(9),
           fill=(255, 255, 255))
    # six flat gold ward windows, one colour
    for r in range(2):
        for c in range(3):
            wx = x + w * (0.15 + c * 0.22)
            wy = y + h * (0.42 + r * 0.18)
            d.rectangle([wx, wy, wx + w * 0.12, wy + h * 0.11],
                        fill=(255, 214, 90), outline=(120, 120, 120))
    # one big flat red cross on the wall, below the pill
    cx, cy = x + w * 0.80, y + h * 0.44
    d.rectangle([cx - 3, cy - 9, cx + 3, cy + 9], fill=(183, 28, 28))
    d.rectangle([cx - 9, cy - 3, cx + 9, cy + 3], fill=(183, 28, 28))
    # three flat blue bed bars along the bottom
    for i in range(3):
        bx = x + w * (0.14 + i * 0.26)
        by = y + h * 0.76
        d.rectangle([bx, by, bx + w * 0.18, by + 6], fill=(21, 101, 192))
        d.rectangle([bx, by - 7, bx + w * 0.06, by], fill=(255, 255, 255),
                    outline=(120, 120, 120))
    # flat green ground band
    d.rectangle([x, y + h * 0.88, x + w, y + h], fill=(74, 140, 74))


def scene_bolton_papers(d, x, y, w, h):
    """Medium 8: Bolton sentencing — flat warm-brown courtroom,
    one flat white stack of diary papers stamped CLASSIFIED, one
    flat dark gavel silhouette."""
    d.rectangle([x, y, x + w, y + h], fill=(110, 80, 56))
    # flat dark desk band
    d.rectangle([x, y + h * 0.74, x + w, y + h], fill=(70, 50, 34))
    # one flat white stack: two offset papers with grey rules
    for i, (ox, oy) in enumerate(((0.10, 0.30), (0.16, 0.38))):
        px0 = x + w * ox
        py0 = y + h * oy
        d.rectangle([px0, py0, px0 + w * 0.38, py0 + h * 0.32],
                    fill=(250, 248, 240), outline=(160, 150, 130))
        for li in range(3):
            ly = py0 + 7 + li * 8
            d.line([px0 + 6, ly, px0 + w * 0.38 - 6, ly],
                   fill=(150, 150, 150), width=1)
    # flat red CLASSIFIED stamp across the top paper
    sx, sy = x + w * 0.32, y + h * 0.46
    d.rectangle([sx - 28, sy - 8, sx + 28, sy + 8], outline=(183, 28, 28),
                width=2)
    d.text((sx - 24, sy - 6), "CLASSIFIED", font=font(7),
           fill=(183, 28, 28))
    # one flat dark gavel silhouette: head + handle + block
    gx, gy = x + w * 0.74, y + h * 0.42
    d.rectangle([gx - 16, gy - 8, gx + 16, gy + 8], fill=(60, 40, 20))
    d.rectangle([gx - 16, gy - 8, gx - 10, gy + 8], fill=(40, 26, 14))
    d.rectangle([gx + 10, gy - 8, gx + 16, gy + 8], fill=(40, 26, 14))
    d.line([gx, gy + 8, gx + 6, gy + 30], fill=(60, 40, 20), width=5)
    d.ellipse([gx - 12, gy + 30, gx + 18, gy + 38], fill=(48, 32, 18))


def scene_gonzalez_arrival(d, x, y, w, h):
    """Medium 9: González returns — flat violet dusk sky, flat gold
    horizon band, one big flat white plane silhouette touching
    down, one flat dark terminal block."""
    # two flat blocks: violet dusk sky, gold horizon band
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(150, 140, 190))
    d.rectangle([x, y + h * 0.55, x + w, y + h * 0.66],
                fill=(250, 200, 130))
    d.rectangle([x, y + h * 0.66, x + w, y + h], fill=(60, 60, 70))
    # flat pale low sun, centre — clear of the number circle (first
    # render had it half-hidden behind the circle) and of the plane
    sx, sy = x + w * 0.50, y + h * 0.20
    d.ellipse([sx - 11, sy - 11, sx + 11, sy + 11], fill=(255, 240, 170))
    # one flat dark terminal block with three gold windows
    d.rectangle([x + w * 0.64, y + h * 0.44, x + w * 0.96, y + h * 0.86],
                fill=(40, 48, 72))
    for i in range(3):
        wx = x + w * (0.68 + i * 0.09)
        d.rectangle([wx, y + h * 0.54, wx + w * 0.05, y + h * 0.66],
                    fill=(255, 220, 120))
    # one big flat white plane silhouette, nose right, touching down
    px, py = x + w * 0.32, y + h * 0.58
    d.ellipse([px - 36, py - 6, px + 36, py + 6], fill=(250, 250, 250),
              outline=(120, 120, 120))
    d.polygon([(px + 32, py - 6), (px + 52, py + 2), (px + 32, py + 6)],
              fill=(200, 200, 200))
    d.polygon([(px - 12, py - 8), (px - 2, py - 20), (px + 8, py - 8)],
              fill=(200, 60, 60))
    for i in range(3):
        wx = px - 26 + i * 13
        d.rectangle([wx, py - 3, wx + 7, py + 1], fill=(178, 214, 238))
    # landing gear + flat runway band
    d.line([px - 16, py + 8, px - 16, py + 15], fill=(40, 40, 40), width=2)
    d.line([px + 16, py + 8, px + 16, py + 15], fill=(40, 40, 40), width=2)
    d.rectangle([x, y + h * 0.86, x + w, y + h * 0.90],
                fill=(30, 30, 36))


def scene_climate_bill(d, x, y, w, h):
    """Medium 10: Europe's €112bn weather bill — flat amber sky,
    one big flat pale sun, one flat cracked-earth band, one big
    flat gold euro disc half-buried in the dust."""
    d.rectangle([x, y, x + w, y + h], fill=(255, 200, 110))
    # big flat pale sun, top-left
    sx, sy = x + w * 0.22, y + h * 0.26
    d.ellipse([sx - 14, sy - 14, sx + 14, sy + 14], fill=(255, 240, 170))
    # one flat parched-earth band with three crack lines
    d.rectangle([x, y + h * 0.52, x + w, y + h], fill=(190, 150, 95))
    for (x0, y0, x1, y1) in ((0.10, 0.60, 0.24, 0.74),
                             (0.44, 0.58, 0.56, 0.72),
                             (0.72, 0.62, 0.84, 0.78)):
        d.line([x + w * x0, y + h * y0, x + w * x1, y + h * y1],
               fill=(120, 85, 50), width=2)
    # one wilted stalk, single line + drooping head
    wx = x + w * 0.32
    d.line([wx, y + h * 0.92, wx + 4, y + h * 0.66], fill=(110, 90, 40),
           width=3)
    d.ellipse([wx - 2, y + h * 0.60, wx + 10, y + h * 0.68],
              fill=(200, 170, 60))
    # one big flat gold euro disc, half-buried bottom-right
    cx, cy = x + w * 0.80, y + h * 0.84
    d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=(245, 179, 1),
              outline=(180, 130, 0))
    d.text((cx - 6, cy - 9), "\u20ac", font=font(13), fill=(120, 80, 0))



V10_SCENES = {
    1: scene_kyiv_mourning, 2: scene_kim_train, 3: scene_hormuz,
    4: scene_italy_strike, 5: scene_sydney_heat, 6: scene_woolworths,
    7: scene_flu_hospital, 8: scene_bolton_papers,
    9: scene_gonzalez_arrival, 10: scene_climate_bill,
    11: scene_chess, 12: scene_courthouse, 13: scene_fab,
}

# ---------------------------------------------------------------- v9 content
# Own words throughout; facts from stories.md only. No #1/#50 line
# copied verbatim.

LEADS = {
    1: dict(cat="UKRAINE", place="WAR", badge="CONFIRMED",
            pill="DAY OF MOURNING",
            headline="Kyiv falls silent to mourn its dead",
            deck="A day of mourning for the 13 killed in strikes on "
                 "2\u20133 December; flags at half-mast.",
            why="A city mourns in public, a week of strikes behind it.",
            source="BBC \u00b7 Malay Mail"),
    2: dict(cat="EAST ASIA", place="DIPLOMACY", badge="OFFICIAL",
            pill="DAWN TRAIN",
            headline="Kim comes home by dawn train after China visit",
            deck="KCNA says Kim crossed the border at dawn after talks "
                 "with Xi Jinping in Beijing and a tour of Tianjin port.",
            why="A first state visit puts Beijing back at Pyongyang's side.",
            source="KCNA \u00b7 Reuters"),
    3: dict(cat="IRAN", place="STRAIT OF HORMUZ", badge="CLAIM",
            pill="HORMUZ LIVE",
            headline="Iran claims three tankers hit mines in Hormuz",
            deck="Three tankers hit mines since Thursday night, the "
                 "Guards claim; two more turned back.",
            why="A fifth of the world's seaborne oil passes through "
                 "the strait.",
            source="Al Jazeera \u00b7 Reuters"),
}

MEDIUM = {
    4: dict(cat="ITALY", place="LABOUR", badge="OFFICIAL",
            pill="24-HR STRIKE",
            headline="General strike halts rail, transit & schools",
            deck="Unions halt trains, flights and classes for 24 hours.",
            source="Sky TG24 \u00b7 Il Fatto"),
    5: dict(cat="AUSTRALIA", place="WEATHER", badge="OFFICIAL",
            pill="40\u201341\u00b0C",
            headline="Extreme heatwave bakes western Sydney past 40\u00b0C",
            deck="BoM warns of extreme heat; fire bans across Sydney.",
            source="Reuters \u00b7 Malay Mail"),
    6: dict(cat="AUSTRALIA", place="COURTS", badge="OFFICIAL",
            pill="COURT RULES",
            headline="Court rules Woolworths ran illusory discounts",
            deck="12 \u201cPrices Dropped\u201d tickets misled shoppers, "
                 "the court finds.",
            source="Reuters \u00b7 CHOICE"),
    7: dict(cat="UNITED KINGDOM", place="HEALTH", badge="OFFICIAL",
            pill="3,834 IN BEDS",
            headline="England flu hits record early-Dec admissions",
            deck="Average of 3,834 flu patients in beds a day last week.",
            source="NHS England \u00b7 The Times"),
    8: dict(cat="UNITED STATES", place="JUSTICE", badge="OFFICIAL",
            pill="SENTENCING",
            headline="Ex-NSA chief John Bolton faces sentencing today",
            deck="Prosecutors seek five years over classified diary notes.",
            source="Reuters \u00b7 CNN"),
    9: dict(cat="VENEZUELA", place="AMERICAS", badge="CONFIRMED",
            pill="EXILE ENDS",
            headline="Opposition leader Gonz\u00e1lez returns from exile",
            deck="2024 vote winner lands outside Caracas after 27 months away.",
            source="AP \u00b7 AFP"),
    10: dict(cat="EUROPE", place="CLIMATE", badge="OFFICIAL",
             pill="\u20ac112BN HIT",
             headline="Extreme weather to cost Europe \u20ac112bn in 2026",
            deck="Summer\u2019s bill at \u20ac112bn, rising to \u20ac304bn by "
                 "2030, study says.",
             source="Le Monde \u00b7 WSJ"),
    11: dict(cat="CHESS", place="GENEVA", badge="CONFIRMED", pill="5\u20133",
            headline="Gukesh draws Game 8 as Sindarov keeps lead",
            deck="41-move draw in Geneva; Sindarov leads 5\u20133 with six "
                 "games left.",
            source="myKhel \u00b7 Chess.com"),
    12: dict(cat="INDIA", place="COURTS", badge="CONFIRMED",
             pill="TOP COURT",
             headline="Top court backs Adani's Mumbai slum rebuild bid",
             deck="Judges reject a challenge to Adani's bid to redevelop "
                  "a Mumbai slum.",
             source="Reuters"),
    13: dict(cat="USA", place="CHIPS", badge="OFFICIAL",
             pill="TSMC \u00b7 ARIZONA",
             headline="Trump's chips tour: TSMC, then Reagan Forum",
             deck="TSMC groundbreaking, then the Reagan Forum.",
             source="Reuters diary"),
}

# 19 briefs, two columns of 10 and 9. (place, text, source);
# v9 swap: the 7 demoted market stories move in from pictured cards
# (Bitcoin, SoftBank, rupiah, gold, dollar, Brent, Asian shares)
# plus the Darfur UN condemnation; 8 weakest briefs leave the page
# (RBI, Delhi Royals, Mendis, Aarit Kapil, India A women, Sheoran,
# East Bengal, Navy Day).
BRIEFS = [
    ("NEW YORK", "Bitcoin sinks 9% overnight to $52,358",
     "REUTERS", False),
    ("TOKYO", "SoftBank whipsaws: up 15%, then down 10.3%",
     "REUTERS", False),
    ("JAKARTA", "Rupiah hits record 18,437 per dollar",
     "REUTERS", False),
    ("LONDON", "Gold eases to $3,689 after Thursday's climb",
     "REUTERS", False),
    ("NEW YORK", "Dollar holds 21-month high at 105.16",
     "REUTERS", False),
    ("LONDON", "Brent holds $93.13 as oil edges up",
     "REUTERS", False),
    ("TOKYO", "Asian shares climb on tech-led rally",
     "REUTERS", False),
    ("NEW YORK", "Nvidia \u22120.8% as AMD jumps 7% in chip split",
     "REUTERS", False),
    ("WASHINGTON", "Payrolls due: +90,000 jobs; jobless 4.1%",
     "REUTERS", False),
    ("WASHINGTON", "25bp hike priced in; 10% see 50bp",
     "REUTERS", False),
    ("GOA", "BCCI sets 282-player auction shortlist",
     "MYKHEL", False),
    ("BEIJING", "Sajan Prakash sets 100m medley record 54.37",
     "MYKHEL", False),
    ("NYALA", "UN condemns drone hit on aid house; staff unhurt",
     "UN", False),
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

# Numbers strip, v10: NO superscript numerals (the v7 red superscripts
# read as footnote markers with no footnotes). Six verified numbers,
# ZERO market numbers (cell 6 is the 13:30 UTC jobs report due).
NUMBERS = [
    ("13+", "DEAD IN KYIV, MOURNING DAY"),
    ("40\u201341\u00b0C", "WESTERN SYDNEY HEAT PEAK"),
    ("3,834", "FLU PATIENTS IN BEDS, ENGLAND"),
    ("\u20ac112bn", "EUROPE 2026 WEATHER COST"),
    ("5\u20133", "SINDAROV LEADS GUKESH"),
    ("13:30 UTC", "US NOV JOBS REPORT DUE"),
]

SOURCES = ("Sources: Reuters, BBC, Al Jazeera, AP, AFP, CNN, KCNA, "
           "NHS England, The Times, Le Monde, Nature, Sky TG24, CHOICE, "
           "ABC, UN News, Malay Mail, WSJ, Spaceflight Now, Launch "
           "Library 2, Yonhap, myKhel, Chess.com. Drawn scenes "
           "\u2014 no AI images.")
FOOTNOTE = ("All 32 stories occurred or broke on Friday 4 December 2026 "
            "(any time zone). Illustrations are drawn editorial artwork.")
LEGEND = ("CONFIRMED 2+ outlets \u00b7 OFFICIAL agency/data \u00b7 REPORTED "
          "aid/local tally \u00b7 CLAIM unverified")

# ---------------------------------------------------------------- timeline
# 6 beats: a labelled day arc (DAWN / MORNING / AFTERNOON / TONIGHT)
# plus a UTC clock where one exists. (arc, clock, text); the arc
# labels ARE the time for the dawn/morning/tonight beats, as on the
# #1 page. All verified pool facts (stories.md).
TIMELINE = [
    ("DAWN", "", "Kim crosses home by train"),
    ("MORNING", "", "Italy strike halts trains"),
    ("", "13:30", "US jobs report due"),
    ("AFTERNOON", "14:30", "Bolton sentencing"),
    ("", "19:10", "Trump at TSMC"),
    ("TONIGHT", "20:02", "Falcon 9 NROL-132 lifts off"),
]

# DATE CHECK — 9 independently verified wrong-date items (stories.md),
# two lines: the v7 4 plus 5 new. Spain vote (29 Nov) verified but
# held in reserve (oldest, least confusable with a 4-Dec story).

DATE_CHECK_LINES = [
    ("DATE CHECK \u2014 NOT 4 DECEMBER, LEFT OUT:  "
     "\u00c7orum quake M5.5 (3 Dec)  \u00b7  Huang Senate "
     "hearing (3 Dec)  \u00b7  Gaza tent flood death (2 Dec)  "
     "\u00b7  Boko Haram attack, 9 killed (2 Dec)"),
    ("India quota vote (3 Dec)  \u00b7  Europa Clipper flyby (3 Dec)  "
     "\u00b7  Nepal 3,915 declared dead (3 Dec)  \u00b7  EU Meta "
     "scam-ads finding (3 Dec)  \u00b7  Carney drops Canada 2030 "
     "target (3 Dec)"),
]

# ---------------------------------------------------------------- map
# Stylised continents (normalised coords) + numbered pins 1-13 (v9
# numbering: 4 Italy, 5 Sydney, 6 Woolworths, 7 England, 8 Maryland,
# 9 Caracas, 10 Europe, 11 Geneva, 13 Arizona).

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
    1: (0.583, 0.241, None), 2: (0.845, 0.29, (0.02, -0.12)),
    3: (0.66, 0.42, None), 4: (0.52, 0.27, None),
    5: (0.93, 0.67, None), 6: (0.88, 0.71, None),
    7: (0.495, 0.235, (-0.035, -0.09)),
    8: (0.22, 0.28, None), 9: (0.27, 0.48, None),
    10: (0.56, 0.20, (0.05, -0.07)),
    11: (0.505, 0.225, (0.045, -0.02)),
    12: (0.74, 0.46, None), 13: (0.095, 0.30, None),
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
    V10_SCENES[num](d, x + 1, y + 1, w - 2, 72)
    num_circle(d, x + 15, y + 15, num)
    pill(d, x + w - 5, y + 5, st["pill"], RED, size=9)
    ky = y + 77
    d.text((x + 6, ky), f"{st['cat']} \u00b7 {st['place']}", font=font(10),
           fill=RED)
    hfnt, hlines = fit_headline_s(d, st["headline"], [20, 19, 18], w - 12,
                                  tag=f"lead {num}")
    hy = ky + 13
    for i, ln in enumerate(hlines):
        d.text((x + 6, hy + i * 21), ln, font=hfnt, fill=INK)
    dlines = wrap(d, st["deck"], font(10), w - 12)
    assert len(dlines) <= 2, f"lead {num} deck over 2 lines: {dlines}"
    dy = hy + len(hlines) * 21 + 2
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
    V10_SCENES[num](d, x + 1, y + 1, w - 2, 62)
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
# map+briefs 222 | gap 4 | date check 38 | gap 4 | footer 40 |
# bottom 4 -> 1024 exactly.

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- masthead (v8: title in Noto Serif Display Black)
    my, mh = 4, 100
    d.rectangle([MARGIN, my, MARGIN + CW, my + mh], fill=NAVY_BAR)
    d.text((MARGIN + 10, my + 8), "THE WORLD IN ONE DAY",
           font=font(11), fill=GOLD)
    rt = ("32 SOURCED STORIES \u00b7 13 DRAWN SCENES \u00b7 19 IN BRIEF "
          "\u00b7 ALL TIMES UTC")
    rf = font(9)
    d.text((MARGIN + CW - d.textlength(rt, font=rf) - 10, my + 9), rt,
           font=rf, fill=(200, 210, 230))
    # serif display headline: fit with the display face
    hsize = 58
    while d.textlength("Friday 4 December 2026",
                       font=dfont(hsize)) > CW - 16 and hsize > 30:
        hsize -= 1
    # v10: 58pt title drawn at my+10 so its ink (measured +18..+61
    # from the draw point) spans my+28..my+71 — clear of the top
    # gold line above and the sub-line at my+74 below. (58pt is the
    # largest size that fits the 100px masthead with the ticker
    # inside it; a truly full-width title would need a taller
    # masthead and a re-budgeted page.)
    d.text((MARGIN + 8, my + 10), "Friday 4 December 2026",
           font=dfont(hsize), fill=(255, 255, 255))
    sub = ("Kyiv mourns its dead \u00b7 Kim rides home at dawn \u00b7 "
           "Iran claims Hormuz mine hits \u00b7 Italy strike halts "
           "trains")
    sf = fit_oneline(d, sub, [13, 12, 11], CW - 20, tag="masthead sub-line")
    d.text((MARGIN + 10, my + 74), sub, font=sf, fill=(220, 228, 240))
    d.rectangle([MARGIN, my + mh - 3, MARGIN + CW, my + mh], fill=RED)
    y = my + mh + 4
    assert y == 108, y

    # --- numbers strip (v8: no superscript numerals)
    ny, nh = y, 52
    d.rectangle([MARGIN, ny, MARGIN + CW, ny + nh], fill=CARD,
                outline=CARD_LINE)
    d.text((MARGIN + 8, ny + 16), "FRIDAY\nIN NUMBERS", font=font(8),
           fill=RED)
    nxs, nws = col_xs(CW - 92, 6, gap=4, x0=MARGIN + 92)
    for (val, cap), cx, cw in zip(NUMBERS, nxs, nws):
        vf = fit_oneline(d, val, [24, 22, 20, 18], cw - 16,
                         tag=f"number {val}")
        vw = d.textlength(val, font=vf)
        vx = cx + (cw - vw) // 2
        d.text((vx, ny + 4), val, font=vf, fill=INK)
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

    # --- timeline strip: the day's spine, a labelled day arc
    # (DAWN / MORNING / AFTERNOON / TONIGHT + UTC clocks)
    ty, th = y, 26
    d.rectangle([MARGIN, ty, MARGIN + CW, ty + th],
                fill=(242, 234, 214), outline=CARD_LINE)
    # measure the whole strip, then draw it centred: arc labels
    # in red bold, UTC clocks in ink bold, beat text regular
    tf_b, tf_r = font(8), font(8, bold=False)
    sep = "  \u25c6  "
    label = "THE DAY IN UTC"
    total = d.textlength(label, font=tf_b) + d.textlength(sep, font=tf_r)
    for arc, clock, txt in TIMELINE:
        if arc:
            total += d.textlength(arc, font=tf_b) + d.textlength(" ", font=tf_r)
        if clock:
            total += d.textlength(clock, font=tf_b) + d.textlength(" ", font=tf_r)
        total += d.textlength(txt, font=tf_r)
    total += d.textlength(sep, font=tf_r) * (len(TIMELINE) - 1)
    assert total <= CW - 16, f"timeline too wide: {total}"
    tx = MARGIN + (CW - total) // 2
    d.text((tx, ty + 8), label, font=tf_b, fill=RED)
    tx += d.textlength(label, font=tf_b)
    d.text((tx, ty + 8), sep, font=tf_r, fill=RED)
    tx += d.textlength(sep, font=tf_r)
    for i, (arc, clock, txt) in enumerate(TIMELINE):
        if arc:
            d.text((tx, ty + 8), arc, font=tf_b, fill=RED)
            tx += d.textlength(arc, font=tf_b)
            d.text((tx, ty + 8), " ", font=tf_r, fill=BODY)
            tx += d.textlength(" ", font=tf_r)
        if clock:
            d.text((tx, ty + 8), clock, font=tf_b, fill=INK)
            tx += d.textlength(clock, font=tf_b)
            d.text((tx, ty + 8), " ", font=tf_r, fill=BODY)
            tx += d.textlength(" ", font=tf_r)
        d.text((tx, ty + 8), txt, font=tf_r, fill=BODY)
        tx += d.textlength(txt, font=tf_r)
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
    by, bh = y, 222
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
    assert y == 938, y

    # --- DATE CHECK strip: red-framed, 9 verified wrong-date items,
    # two lines (v8 grows 4 -> 9)
    cy, ch = y, 38
    d.rectangle([MARGIN, cy, MARGIN + CW, cy + ch], fill=(255, 240, 240),
                outline=RED, width=2)
    for li, line in enumerate(DATE_CHECK_LINES):
        cf = fit_oneline(d, line, [9, 8], CW - 16, tag=f"date check {li}")
        cw = d.textlength(line, font=cf)
        d.text((MARGIN + (CW - cw) // 2, cy + 6 + li * 15), line, font=cf,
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
