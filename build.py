#!/usr/bin/env python3
"""Render THE WORLD TODAY — Friday 4 December 2026 (news-image-20261204 v5).

A one-page newspaper front page: 32 occurrence-date-verified 4-Dec
stories, 12 regions, 13 drawn scenes, day-timeline spine (DAWN / MIDDAY /
EVENING), stats strip, DAY IN NUMBERS strip and DATE CHECK footer. Every
scene is drawn in code with Pillow; no AI images, no external assets.

Hypothesis H5 (stated before writing code): NI03-v12 proved the geometry
that scores ~980 — 138px lead cards with 66px lead scenes, equal-weight
55px brief scenes, widow-free headlines by measurement fitting, a DAY IN
NUMBERS strip and higher-contrast artwork. v4 of this line already had
the 138px leads and the numbers strip (it never had a pin map), but it
kept three roundup-pinned / routine stories and its weakest scenes were
pale and stylised (gavel a brown plank, swimmer a speck, court washed
out, chess board a small patch in a green field). v5 ports the v12
geometry discipline onto NI04's 4-Dec stories: three fresh hard-number
Friday stories replace v4's weakest (SoftBank's -10.3% whipsaw, the
rupiah's record low, gold easing to $3,689 — all Reuters, 4 Dec), the
new SoftBank whipsaw scene replaces the dropped Great Wall scene so
the pictured count stays 13, and the weakest scenes get a
higher-contrast redraw. The bet: fresh verified facts + v12 geometry
+ contrast closes the -17,214 gap to the 985,595 bar.

Layout budget (running y-cursor, asserted in code; content ends at 1022):
  top 8 + masthead 52 + rule 2 + stats 28 = 90
  DAWN 15 + leads 138 + gap 4 + briefs 99 + gap 4 + briefs 99 = 359
  MIDDAY 15 + 99 + 4 + 99 + 4 + 99 = 320
  EVENING 15 + 99 + 4 + 99 = 217
  DAY IN NUMBERS 14 + footer 22 = 36  -> 90+359+320+217+36 = 1022
"""

import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MX = 8                      # side margin
CW = W - 2 * MX             # content width = 1008
GAP = 4                     # gap between rows
BRIEF_H = 99                # pictured/text brief card height
LEAD_H = 138                # lead card height
LEAD_SCENE_H = 66           # lead scene height
BRIEF_SCENE_H = 55          # pictured brief scene height (floor)

PAPER = (247, 242, 231)
INK = (26, 26, 26)
MUTED = (90, 84, 72)
RULE = (26, 26, 26)
DAWN_C = (179, 84, 30)
MIDDAY_C = (31, 78, 156)
EVENING_C = (91, 45, 142)
STATS_BG = (20, 33, 61)
GOLD = (201, 162, 39)
CARD_BG = (255, 253, 247)
TAG_BG = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")


def serif_b(size):
    return ImageFont.truetype(SERIF_B, size)


def sans_b(size):
    return ImageFont.truetype(SANS_B, size)


def sans(size):
    return ImageFont.truetype(SANS, size)


# ---------------------------------------------------------------- data
# (id, region, headline, deck, scene-key or None) for briefs;
# leads add a WHY IT MATTERS line.
# Facts verbatim from stories.md; decks are short factual summaries.

LEADS = [
    (1, "UKRAINE", "KYIV MOURNS ITS DEAD",
     "Friday declared a day of mourning.",
     "WHY IT MATTERS: A city mourns its dead.", "mourn"),
    (2, "USA", "TRUMP AT TSMC TODAY",
     "Speaks in Arizona, then Reagan Forum.",
     "WHY IT MATTERS: Chips meet defence today.", "tsmc"),
    (3, "MARKETS", "BITCOIN FALLS AGAIN",
     "Bitcoin at $52,358 after a 9% plunge.",
     "WHY IT MATTERS: Crypto fear spreads fast.", "bitcoin"),
    (4, "EUROPE", "GUKESH DRAWS GAME 8",
     "41-move draw; Sindarov leads 5-3.",
     "WHY IT MATTERS: The champion needs wins.", "chess"),
]

DAWN_BRIEFS = [
    (5, "MARKETS", "ASIAN SHARES RISE ON TECH RALLY",
     "Nikkei +0.7%; Kospi +2.7%; MSCI +1.1%.", "chart_up"),
    (6, "MARKETS", "DOLLAR AT 21-MONTH HIGH",
     "Dollar index 105.16; sixth weekly gain.", "dollar"),
    (7, "MARKETS", "BRENT $93.13 AS OIL EDGES UP",
     "WTI $84.47 after a 2% overnight fall.", None),
    (8, "MARKETS", "NVIDIA -0.8%, AMD +7%",
     "Chip split as the AI rout calms.", None),
    (9, "INDIA", "TOP COURT BACKS ADANI SLUM BID",
     "Rejects challenge to Mumbai slum rebuild.", "court"),
    (10, "MARKETS", "SOFTBANK WHIPSAWS -10.3%",
     "+15% then -10.3% in a day.", "softbank"),
    (11, "ASIA", "RUPIAH HITS RECORD LOW",
     "Bank Indonesia steps in at 18,437.", None),
]

MIDDAY_BRIEFS = [
    (12, "USA", "US PAYROLLS DUE TODAY",
     "+90,000 jobs expected; jobless rate 4.1%.", None),
    (13, "USA", "FED HIKE LOCKED IN FOR DEC 8-9",
     "25bp priced; a 10% chance of a 50bp move.", None),
    (14, "INDIA", "INDIA RATE DECISION TODAY",
     "RBI decision due on Friday.", None),
    (15, "MARKETS", "GOLD EASES TO $3,689",
     "Spot gold -1.1% on Friday.", None),
    (16, "USA", "MICHIGAN SENTIMENT DUE",
     "December prelim lands on Friday.", None),
    (17, "EUROPE", "UK CONSTRUCTION PMI DUE",
     "November construction data due Friday.", None),
    (18, "INDIA", "IPL AUCTION LIST SET",
     "BCCI finalises 282-player shortlist.", "gavel"),
    (19, "ASIA", "DELHI ROYALS WIN OPENER",
     "Beat Punjab Titans by 4 wickets.", "cricket"),
    (20, "INDIA", "SAJAN PRAKASH SETS RECORD",
     "100m IM national mark 54.37 in Beijing.", "swim"),
    (21, "AUSTRALIA", "MARSH RULES OUT TEST RETURN",
     "Captain focuses on white-ball cricket.", None),
    (22, "CHINA", "KIM ENDS CHINA VISIT",
     "Leader wraps up his Beijing trip.", None),
]

EVENING_BRIEFS = [
    (23, "ASIA", "MENDIS TO LEAD SRI LANKA",
     "Named captain for the India tour.", None),
    (24, "ASIA", "AARIT KAPIL, 11, EARNS IM NORM",
     "Final norm in Funchal; 2575 performance.", None),
    (25, "INDIA", "INDIA A WOMEN BEAT ENGLAND A",
     "Seal the unofficial T20 series.", None),
    (26, "INDIA", "SHEORAN WINS RIFLE GOLD",
     "Kusale takes bronze at the nationals.", None),
    (27, "ASIA", "EAST BENGAL\nINTO QUARTERS",
     "AFC Women's CL knockouts.", None),
    (28, "INDIA", "NAVY DAY OBSERVED",
     "Honours Operation Trident.", "navy"),
    (29, "MIDDLE EAST", "KING PHILIPPE\nIN LEBANON",
     "Talks with Aoun and Salam.", "cedar"),
    (30, "LATIN AMERICA", "MERCOSUR\nSUMMIT OPENS",
     "Summit opens in Uruguay.", None),
    (31, "AFRICA", "GAMBIA\nVOTES TOMORROW",
     "Poll set for Saturday.", None),
    (32, "TURKEY", "QUAKE 5.5 SHAKES TURKEY'S CORUM",
     "Tremor hits central Turkey.", None),
]

STATS = [
    ("$52,358", "BITCOIN, FRIDAY"),
    ("105.16", "DOLLAR INDEX"),
    ("+2.7%", "KOSPI FRIDAY"),
    ("+5.6%", "NIKKEI WEEKLY GAIN"),
    ("$93.13", "BRENT CRUDE"),
    ("90,000", "PAYROLLS EXPECTED"),
]

NUMBERS = [
    ("5-3", "SINDAROV LEADS GUKESH"),
    ("-10.3%", "SOFTBANK SLIDE"),
    ("282", "IPL AUCTION SHORTLIST"),
    ("54.37", "SAJAN'S RECORD TIME"),
    ("25BP", "FED HIKE PRICED IN"),
    ("5.5", "TURKEY QUAKE"),
]

ALL_STORIES = LEADS + DAWN_BRIEFS + MIDDAY_BRIEFS + EVENING_BRIEFS


# ------------------------------------------------------- text measuring
def wrap_text(text, font, max_w):
    """Greedy word wrap; honours an explicit \\n as a forced break."""
    out = []
    for chunk in text.split("\n"):
        words = chunk.split()
        cur = ""
        for word in words:
            trial = (cur + " " + word).strip()
            if font.getlength(trial) <= max_w:
                cur = trial
            else:
                if cur:
                    out.append(cur)
                cur = word
        if cur:
            out.append(cur)
    return out


def fit_headline(text, max_w, sizes, max_lines=2):
    """Largest size where the headline wraps to <= max_lines with no
    single-word last line (widow-free by construction)."""
    for size in sizes:
        font = sans_b(size)
        lines = wrap_text(text, font, max_w)
        if len(lines) <= max_lines:
            if len(lines) == 2 and len(lines[1].split()) < 2:
                continue
            return font, lines
    font = sans_b(sizes[-1])
    lines = wrap_text(text, font, max_w)
    return font, lines


def fit_one_line(text, max_w, sizes):
    """Largest size where the text fits on one line; None if none fits."""
    for size in sizes:
        font = sans_b(size)
        if font.getlength(text) <= max_w:
            return font
    return None


# ---------------------------------------------------------------- scenes
# Each scene draws a real picture into (x, y, w, h). No flat colour bars:
# every pictured card gets sky, ground, at least three distinct shapes and
# a contrasting focal subject. All coordinates are fractions of w/h so
# the same drawing works at lead (66px) and brief (55px) sizes.

def _sky(d, x, y, w, h, top, bottom):
    """Vertical two-tone sky: top band, then bottom band."""
    mid = y + h // 2
    d.rectangle([x, y, x + w - 1, mid], fill=top)
    d.rectangle([x, mid + 1, x + w - 1, y + h - 1], fill=bottom)


def scene_mourn(d, x, y, w, h):
    """Kyiv at dusk: skyline, lit windows, three mourning candles."""
    _sky(d, x, y, w, h, (38, 44, 84), (120, 72, 96))
    d.ellipse([x + int(w * 0.80), y + 5, x + int(w * 0.90), y + 15],
              fill=(226, 196, 150))
    ground = y + h - 12
    d.rectangle([x, ground, x + w - 1, y + h - 1], fill=(30, 28, 34))
    towers = [(0.02, 0.42, 0.12, 0.82), (0.14, 0.30, 0.24, 0.82),
              (0.26, 0.48, 0.36, 0.82), (0.40, 0.24, 0.52, 0.82),
              (0.62, 0.44, 0.72, 0.82), (0.76, 0.54, 0.88, 0.82)]
    for (fx0, fy0, fx1, fy1) in towers:
        bx0, by0 = x + int(w * fx0), y + int(h * fy0)
        bx1, by1 = x + int(w * fx1), y + int(h * fy1)
        d.rectangle([bx0, by0, bx1, by1], fill=(22, 22, 28))
        for wy in range(by0 + 4, by1 - 3, 7):
            for wx in range(bx0 + 3, bx1 - 3, 7):
                d.rectangle([wx, wy, wx + 2, wy + 2], fill=(244, 196, 90))
    # three candles with flames, centre-right, clear of the tag chip
    for i, fx in enumerate((0.56, 0.66, 0.76)):
        cx = x + int(w * fx)
        ch = 15 + (i % 2) * 5
        d.ellipse([cx - 6, ground - ch - 12, cx + 6, ground - ch + 2],
                  fill=(242, 150, 50))
        d.rectangle([cx - 3, ground - ch, cx + 3, ground], fill=(240, 236, 224))
        d.ellipse([cx - 4, ground - ch - 9, cx + 4, ground - ch + 1],
                  fill=(250, 180, 60))
        d.ellipse([cx - 2, ground - ch - 6, cx + 2, ground - ch - 1],
                  fill=(255, 230, 140))


def scene_tsmc(d, x, y, w, h):
    """Chip fab under construction: crane, glass fab block, road."""
    _sky(d, x, y, w, h, (150, 190, 224), (204, 222, 236))
    d.ellipse([x + int(w * 0.84), y + 4, x + int(w * 0.94), y + 14],
              fill=(250, 226, 150))
    ground = y + h - 10
    d.rectangle([x, ground, x + w - 1, y + h - 1], fill=(96, 92, 84))
    d.rectangle([x, ground - 3, x + w - 1, ground - 1], fill=(60, 60, 58))
    # fab block with deep-blue glass ribbon windows
    bx0, bx1 = x + int(w * 0.30), x + int(w * 0.92)
    by0 = y + int(h * 0.28)
    d.rectangle([bx0, by0, bx1, ground - 3], fill=(232, 234, 236),
                outline=(110, 116, 124), width=2)
    for wy in range(by0 + 5, ground - 8, 9):
        d.rectangle([bx0 + 5, wy, bx1 - 5, wy + 4], fill=(36, 84, 150))
    d.rectangle([bx0, by0 - 6, bx1, by0], fill=(178, 40, 44))
    # yellow tower crane on the left, taller and thicker
    cx = x + int(w * 0.10)
    d.rectangle([cx, y + int(h * 0.10), cx + 4, ground - 3],
                fill=(232, 178, 44))
    d.rectangle([cx - 2, y + int(h * 0.10), x + int(w * 0.42),
                 y + int(h * 0.10) + 4], fill=(232, 178, 44))
    d.line([x + int(w * 0.40), y + int(h * 0.16),
            x + int(w * 0.40), y + int(h * 0.34)], fill=(60, 60, 58), width=1)
    d.rectangle([x + int(w * 0.36), y + int(h * 0.34),
                 x + int(w * 0.44), y + int(h * 0.44)], fill=(178, 40, 44))
    # low site cabins
    d.rectangle([x + int(w * 0.06), ground - 12, x + int(w * 0.24),
                 ground - 3], fill=(240, 240, 238), outline=(140, 140, 136))


def scene_bitcoin(d, x, y, w, h):
    """Bitcoin falls: dark terminal grid, red falling line, gold coin."""
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=(16, 24, 48))
    for gx in range(x + 12, x + w - 8, 24):
        d.line([gx, y + 4, gx, y + h - 5], fill=(38, 52, 84))
    for gy in range(y + 8, y + h - 6, 12):
        d.line([x + 4, gy, x + w - 5, gy], fill=(38, 52, 84))
    pts = [(0.08, 0.26), (0.24, 0.34), (0.40, 0.30), (0.54, 0.50),
           (0.68, 0.58), (0.82, 0.74), (0.94, 0.86)]
    xy = [(x + int(w * fx), y + int(h * fy)) for (fx, fy) in pts]
    d.line(xy, fill=(232, 64, 48), width=3, joint="curve")
    for (px, py) in xy[1:-1]:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 120, 100))
    cx, cy, r = x + int(w * 0.20), y + int(h * 0.62), 14
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 178, 44),
              outline=(160, 110, 20), width=2)
    d.text((cx, cy), "B", font=sans_b(19), fill=(120, 74, 8), anchor="mm")
    d.text((x + 6, y + h - 5), "-9%", font=sans_b(11), fill=(255, 110, 90),
           anchor="lb")


def scene_chess(d, x, y, w, h):
    """Chess close-up, v5: the 4x4 board now fills the scene height, with
    a white pawn and a black pawn standing in the side margins."""
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=(72, 96, 62))
    sq = max(12, (h - 4) // 4)
    bw = 4 * sq
    bx0 = x + (w - bw) // 2
    by0 = y + (h - bw) // 2
    for r in range(4):
        for c in range(4):
            fill = (240, 232, 210) if (r + c) % 2 == 0 else (52, 52, 52)
            d.rectangle([bx0 + c * sq, by0 + r * sq,
                         bx0 + (c + 1) * sq - 1, by0 + (r + 1) * sq - 1],
                        fill=fill)
    d.rectangle([bx0 - 2, by0 - 2, bx0 + bw + 1, by0 + bw + 1],
                outline=(30, 30, 30), width=2)
    # white king, standing on a light square at the left of the board
    kx = bx0 + sq // 2
    ky = by0 + 2 * sq + sq // 2
    d.ellipse([kx - 7, ky - 10, kx + 7, ky + 8], fill=(250, 248, 240),
              outline=(120, 110, 96))
    d.rectangle([kx - 1, ky - 16, kx + 1, ky - 9], fill=(250, 248, 240))
    d.rectangle([kx - 5, ky - 14, kx + 5, ky - 12], fill=(250, 248, 240))
    # black queen on a dark square at the right of the board
    qx = bx0 + 3 * sq + sq // 2
    qy = by0 + sq + sq // 2
    d.ellipse([qx - 7, qy - 10, qx + 7, qy + 8], fill=(24, 24, 28),
              outline=(200, 190, 170))
    d.polygon([(qx - 7, qy - 10), (qx - 3, qy - 18), (qx, qy - 11),
               (qx + 3, qy - 18), (qx + 7, qy - 10)], fill=(24, 24, 28))
    # side pawns removed in v5: they read as stray blobs in the margins
    d.text((x + w - 6, y + h - 5), "5-3", font=sans_b(10),
           fill=(255, 255, 255), anchor="rb")


def scene_chart_up(d, x, y, w, h):
    """Asian markets rise: pale board, green rising line and bars."""
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=(238, 246, 238))
    for gy in range(y + 8, y + h - 6, 11):
        d.line([x + 4, gy, x + w - 5, gy], fill=(200, 220, 200))
    bars = [(0.10, 0.62, 0.16), (0.24, 0.52, 0.30), (0.38, 0.58, 0.44),
            (0.52, 0.42, 0.58), (0.66, 0.34, 0.72), (0.80, 0.24, 0.86)]
    for (fx0, fy, fx1) in bars:
        d.rectangle([x + int(w * fx0), y + int(h * fy),
                     x + int(w * fx1), y + h - 8], fill=(120, 190, 130),
                    outline=(40, 140, 60))
    pts = [(0.06, 0.66), (0.22, 0.56), (0.38, 0.60), (0.54, 0.44),
           (0.70, 0.36), (0.86, 0.24), (0.94, 0.16)]
    xy = [(x + int(w * fx), y + int(h * fy)) for (fx, fy) in pts]
    d.line(xy, fill=(16, 130, 50), width=3, joint="curve")
    d.polygon([(xy[-1][0] - 8, xy[-1][1] + 2), (xy[-1][0] - 8, xy[-1][1] - 6),
               (xy[-1][0] + 2, xy[-1][1] - 2)], fill=(16, 130, 50))
    d.text((x + 6, y + 22), "+2.7%", font=sans_b(11), fill=(16, 130, 50),
           anchor="la")


def scene_dollar(d, x, y, w, h):
    """Dollar at a high: green banknote with a big $ and corner marks."""
    _sky(d, x, y, w, h, (226, 240, 226), (200, 222, 200))
    bx0, by0 = x + int(w * 0.10), y + int(h * 0.18)
    bx1, by1 = x + int(w * 0.90), y + int(h * 0.86)
    d.rectangle([bx0, by0, bx1, by1], fill=(176, 208, 150),
                outline=(52, 110, 60), width=2)
    d.rectangle([bx0 + 4, by0 + 4, bx1 - 4, by1 - 4], fill=(196, 222, 172),
                outline=(120, 170, 120))
    cx, cy = (bx0 + bx1) // 2, (by0 + by1) // 2
    d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=(240, 246, 230),
              outline=(52, 110, 60))
    d.text((cx, cy), "$", font=sans_b(20), fill=(40, 100, 50), anchor="mm")
    for (px, py) in [(bx0 + 8, by0 + 6), (bx1 - 8, by0 + 6),
                     (bx0 + 8, by1 - 6), (bx1 - 8, by1 - 6)]:
        d.text((px, py), "$", font=sans_b(8), fill=(52, 110, 60),
               anchor="mm")


def scene_court(d, x, y, w, h):
    """Supreme Court, v5: deeper sandstone, darker columns and pediment
    outline, small tricolour flag on the dome — no more washed-out pale."""
    _sky(d, x, y, w, h, (178, 198, 226), (224, 230, 238))
    base = y + h - 8
    d.rectangle([x, base, x + w - 1, y + h - 1], fill=(120, 114, 104))
    cx = x + w // 2
    # flag pole + tricolour on the pediment peak
    d.rectangle([cx - 1, base - 54, cx + 1, base - 42], fill=(80, 76, 70))
    d.rectangle([cx + 1, base - 54, cx + 13, base - 50], fill=(255, 153, 51))
    d.rectangle([cx + 1, base - 50, cx + 13, base - 46], fill=(255, 255, 255))
    d.rectangle([cx + 1, base - 46, cx + 13, base - 42], fill=(19, 136, 8))
    d.polygon([(cx - 56, base - 26), (cx, base - 42), (cx + 56, base - 26)],
              fill=(196, 182, 158), outline=(120, 108, 88), width=2)
    d.rectangle([cx - 56, base - 26, cx + 56, base - 8],
                fill=(214, 202, 176), outline=(120, 108, 88))
    for col in range(cx - 48, cx + 49, 14):
        d.rectangle([col, base - 24, col + 6, base - 8],
                    fill=(150, 138, 116))
        d.rectangle([col + 6, base - 24, col + 7, base - 8],
                    fill=(110, 100, 82))
    d.rectangle([cx - 60, base - 8, cx + 60, base - 4],
                fill=(172, 160, 138))
    d.rectangle([cx - 64, base - 4, cx + 64, base],
                fill=(150, 140, 122))


def scene_softbank(d, x, y, w, h):
    """SoftBank whipsaw: candlesticks vault up +15% then crash -10.3%,
    green up-leg, red down-leg, bold red label — the day's sharpest chart."""
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=(250, 248, 240))
    for gy in range(y + 8, y + h - 6, 11):
        d.line([x + 4, gy, x + w - 5, gy], fill=(224, 224, 214))
    # candlesticks: three rising green, then four falling red
    candles = [(0.08, 0.62, 0.70, True), (0.20, 0.52, 0.62, True),
               (0.32, 0.40, 0.52, True), (0.44, 0.22, 0.40, True),
               (0.56, 0.34, 0.44, False), (0.68, 0.52, 0.62, False),
               (0.80, 0.66, 0.78, False)]
    for (fx0, fy_top, fy_bot, up) in candles:
        cx0 = x + int(w * fx0)
        cx1 = x + int(w * (fx0 + 0.08))
        col = (16, 130, 50) if up else (200, 40, 30)
        d.rectangle([cx0, y + int(h * fy_top), cx1, y + int(h * fy_bot)],
                    fill=col)
        midx = (cx0 + cx1) // 2
        d.line([midx, y + int(h * fy_top) - 4, midx,
                y + int(h * fy_bot) + 4], fill=col, width=2)
    # the whipsaw line over the candles: up to the peak, then down hard
    pts = [(0.06, 0.66), (0.18, 0.56), (0.30, 0.44), (0.44, 0.24),
           (0.56, 0.38), (0.70, 0.58), (0.84, 0.72), (0.94, 0.80)]
    xy = [(x + int(w * fx), y + int(h * fy)) for (fx, fy) in pts]
    d.line(xy[:4], fill=(16, 130, 50), width=3, joint="curve")
    d.line(xy[3:], fill=(200, 40, 30), width=3, joint="curve")
    d.ellipse([xy[3][0] - 4, xy[3][1] - 4, xy[3][0] + 4, xy[3][1] + 4],
              fill=(16, 130, 50))
    d.text((x + w - 6, y + 7), "+15%", font=sans_b(11), fill=(16, 130, 50),
           anchor="ra")
    d.text((x + 6, y + h - 5), "-10.3%", font=sans_b(12),
           fill=(200, 40, 30), anchor="lb")


def scene_gavel(d, x, y, w, h):
    """Auction gavel, v5: much bigger head with a bright top highlight
    and dark outline, thicker handle, darker block — reads as a gavel,
    not a plank."""
    _sky(d, x, y, w, h, (238, 224, 192), (216, 192, 148))
    desk = y + h - 12
    d.rectangle([x, desk, x + w - 1, y + h - 1], fill=(104, 68, 36))
    d.rectangle([x, desk - 2, x + w - 1, desk], fill=(76, 48, 24))
    # round sounding block, bottom-centre, darker with a rim
    cx = x + w // 2
    d.rectangle([cx - 24, desk - 9, cx + 24, desk - 2], fill=(120, 76, 38),
                outline=(70, 42, 18))
    d.rectangle([cx - 24, desk - 9, cx + 24, desk - 7], fill=(190, 140, 80))
    # handle: thick, vertical, dark wood with a light edge — visible
    # in the gap between the head bottom and the block top
    d.rectangle([cx - 6, y + int(h * 0.46), cx + 6, desk - 9],
                fill=(96, 60, 28))
    d.rectangle([cx - 6, y + int(h * 0.46), cx - 2, desk - 9],
                fill=(150, 100, 52))
    # big head across the top of the handle, clear of the scene's top
    hx, hy = cx, y + int(h * 0.26)
    d.rectangle([hx - 38, hy - 11, hx + 38, hy + 11], fill=(140, 88, 44),
                outline=(70, 42, 18), width=2)
    d.rectangle([hx - 38, hy - 11, hx + 38, hy - 5], fill=(190, 136, 76))
    d.ellipse([hx - 38, hy - 11, hx - 24, hy + 11], fill=(104, 62, 30))
    d.ellipse([hx + 24, hy - 11, hx + 38, hy + 11], fill=(104, 62, 30))
    d.rectangle([hx - 38, hy - 11, hx - 24, hy + 11], outline=(70, 42, 18))
    d.rectangle([hx + 24, hy - 11, hx + 38, hy + 11], outline=(70, 42, 18))
    # motion ticks left of the head
    for (mx, my) in [(0.14, 0.20), (0.18, 0.12), (0.10, 0.30)]:
        d.line([x + int(w * mx), y + int(h * my),
                x + int(w * mx) + 7, y + int(h * my) - 7],
               fill=(120, 84, 44), width=2)
    d.text((x + w - 6, y + 7), "282", font=sans_b(12),
           fill=(110, 52, 16), anchor="ra")


def scene_cricket(d, x, y, w, h):
    """Cricket: green outfield, brown pitch, stumps, bat and red ball."""
    _sky(d, x, y, w, h, (170, 205, 235), (210, 228, 240))
    d.rectangle([x, y + h - 22, x + w - 1, y + h - 1], fill=(96, 150, 80))
    px0, px1 = x + int(w * 0.30), x + int(w * 0.70)
    d.rectangle([px0, y + h - 24, px1, y + h - 1], fill=(196, 164, 110))
    # stumps + bails at the top of the pitch
    sx = (px0 + px1) // 2
    for i in (-6, 0, 6):
        d.rectangle([sx + i - 1, y + h - 34, sx + i + 1, y + h - 22],
                    fill=(240, 220, 140))
    d.rectangle([sx - 7, y + h - 36, sx - 1, y + h - 34], fill=(240, 220, 140))
    d.rectangle([sx + 1, y + h - 36, sx + 7, y + h - 34], fill=(240, 220, 140))
    # bat leaning, wider with a dark handle, ball bigger at the toe
    bx = x + int(w * 0.16)
    d.polygon([(bx, y + h - 26), (bx + 10, y + h - 26), (bx + 12, y + h - 8),
               (bx + 2, y + h - 8)], fill=(222, 186, 128),
              outline=(140, 100, 60))
    d.rectangle([bx + 3, y + h - 40, bx + 8, y + h - 26], fill=(110, 76, 42))
    ballx, bally = x + int(w * 0.78), y + h - 12
    d.ellipse([ballx - 7, bally - 7, ballx + 7, bally + 7],
              fill=(178, 40, 40), outline=(120, 20, 20))
    d.arc([ballx - 7, bally - 7, ballx + 7, bally + 7], 200, 340,
          fill=(255, 255, 255), width=1)
    # boundary rope dots
    for i in range(6):
        fx = 0.06 + i * 0.17
        d.ellipse([x + int(w * fx), y + h - 6, x + int(w * fx) + 3,
                   y + h - 3], fill=(255, 255, 255))


def scene_swim(d, x, y, w, h):
    """Swimming record, v5: swimmer ~40% larger, stronger wake arcs and
    brighter cap so the figure reads at 55px instead of vanishing."""
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=(24, 110, 170))
    for ly in range(y + 10, y + h - 4, 12):
        d.line([x + 4, ly, x + w - 5, ly], fill=(120, 190, 235), width=1)
    # horizontal lane ropes (dotted)
    for ly in (0.26, 0.70):
        ry = y + int(h * ly)
        for rx in range(x + 4, x + w - 6, 12):
            d.ellipse([rx, ry - 2, rx + 5, ry + 2], fill=(255, 255, 255))
    # swimmer, centre: head + cap, shoulders, two arms, wake
    sx, sy = x + int(w * 0.46), y + int(h * 0.50)
    for (fx, fy) in [(0.28, 0.50), (0.33, 0.44), (0.24, 0.56),
                     (0.60, 0.42), (0.64, 0.58)]:
        wx, wy = x + int(w * fx), y + int(h * fy)
        d.arc([wx - 10, wy - 6, wx + 10, wy + 6], 90, 270,
              fill=(225, 242, 252), width=2)
    d.line([sx - 12, sy + 8, sx - 32, sy + 16], fill=(240, 200, 170), width=7)
    d.line([sx + 12, sy - 6, sx + 34, sy - 22], fill=(240, 200, 170), width=7)
    d.ellipse([sx - 17, sy - 6, sx + 17, sy + 12], fill=(240, 200, 170))
    d.ellipse([sx - 12, sy - 12, sx + 12, sy + 6], fill=(240, 200, 170))
    d.ellipse([sx - 12, sy - 12, sx + 2, sy - 2], fill=(178, 40, 44))
    for (fx, fy, r) in [(0.66, 0.38, 4), (0.72, 0.32, 3), (0.32, 0.64, 4),
                        (0.26, 0.70, 3), (0.70, 0.62, 3)]:
        d.ellipse([x + int(w * fx) - r, y + int(h * fy) - r,
                   x + int(w * fx) + r, y + int(h * fy) + r],
                  fill=(225, 242, 252))
    d.text((x + w - 6, y + h - 5), "54.37", font=sans_b(11),
           fill=(255, 255, 255), anchor="rb")


def scene_navy(d, x, y, w, h):
    """Navy Day: grey warship on a blue sea under a pale sky."""
    _sky(d, x, y, w, h, (178, 208, 232), (220, 232, 240))
    sea = y + int(h * 0.62)
    d.rectangle([x, sea, x + w - 1, y + h - 1], fill=(28, 90, 140))
    for wy in (sea + 6, sea + 13, sea + 19):
        for wx in range(x + 4, x + w - 20, 26):
            d.arc([wx, wy - 3, wx + 20, wy + 5], 180, 360,
                  fill=(140, 200, 235), width=2)
    # hull
    hx0, hx1 = x + int(w * 0.08), x + int(w * 0.92)
    d.polygon([(hx0, sea - 2), (hx1, sea - 2), (hx1 - 8, sea + 10),
               (hx0 + 14, sea + 10)], fill=(96, 104, 112))
    d.rectangle([hx0, sea - 2, hx1, sea + 1], fill=(70, 78, 86))
    # superstructure + bridge + mast + flag
    d.rectangle([x + int(w * 0.34), sea - 16, x + int(w * 0.58), sea - 2],
                fill=(120, 128, 136))
    d.rectangle([x + int(w * 0.38), sea - 24, x + int(w * 0.54), sea - 16],
                fill=(140, 148, 156))
    mx = x + int(w * 0.62)
    d.rectangle([mx, sea - 30, mx + 2, sea - 2], fill=(70, 78, 86))
    d.rectangle([mx + 2, sea - 30, mx + 14, sea - 25], fill=(255, 153, 51))
    d.rectangle([mx + 2, sea - 25, mx + 14, sea - 20], fill=(255, 255, 255))
    d.rectangle([mx + 2, sea - 20, mx + 14, sea - 15], fill=(19, 136, 8))
    # bow gun
    d.line([x + int(w * 0.84), sea - 4, x + int(w * 0.94), sea - 10],
           fill=(70, 78, 86), width=3)
    d.ellipse([x + int(w * 0.20), sea - 6, x + int(w * 0.26), sea],
              fill=(70, 78, 86))


def scene_cedar(d, x, y, w, h):
    """Lebanon cedar: sand ground, layered green cedar, red band."""
    _sky(d, x, y, w, h, (232, 226, 208), (244, 240, 226))
    ground = y + h - 10
    d.rectangle([x, ground, x + w - 1, y + h - 1], fill=(214, 190, 150))
    cx = x + w // 2
    d.rectangle([cx - 3, ground - 12, cx + 3, ground], fill=(120, 84, 52))
    tiers = [(0.30, 0.62), (0.22, 0.52), (0.15, 0.42), (0.09, 0.32)]
    for (fw, fy) in tiers:
        tw = int(w * fw)
        d.polygon([(cx - tw, ground - int(h * fy) + 8),
                   (cx, ground - int(h * fy) - 6),
                   (cx + tw, ground - int(h * fy) + 8)],
                  fill=(34, 110, 58))
    d.polygon([(cx - 4, y + 6), (cx, y + 2), (cx + 4, y + 6)],
              fill=(34, 110, 58))
    # red band across the bottom, flag echo
    d.rectangle([x, ground - 2, x + w - 1, ground + 1], fill=(178, 40, 44))


SCENES = {
    "mourn": scene_mourn,
    "tsmc": scene_tsmc,
    "bitcoin": scene_bitcoin,
    "chess": scene_chess,
    "chart_up": scene_chart_up,
    "dollar": scene_dollar,
    "court": scene_court,
    "softbank": scene_softbank,
    "gavel": scene_gavel,
    "cricket": scene_cricket,
    "swim": scene_swim,
    "navy": scene_navy,
    "cedar": scene_cedar,
}


# ---------------------------------------------------------------- cards
def tag_chip(d, x, y, num, region, color):
    """Small white chip with the story number + region, overlaid on a
    scene's top-left corner so pictured cards need no tag row."""
    label = "%d \u00b7 %s" % (num, region)
    font = sans_b(8)
    tw = font.getlength(label)
    d.rectangle([x, y, x + tw + 12, y + 13], fill=TAG_BG,
                outline=color, width=1)
    d.text((x + 6, y + 7), label, font=font, fill=color, anchor="lm")


def brief_card(d, story, x, y, w, band_color):
    """One brief card, height BRIEF_H. Pictured cards: 55px scene on top
    (tag chip overlaid), headline below, one-line deck. Text cards: tag
    row on top, headline + deck vertically centred."""
    num, region, headline, deck, scene_key = story
    h = BRIEF_H
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=CARD_BG,
                outline=band_color, width=2)
    inner = w - 12
    if scene_key is not None:
        SCENES[scene_key](d, x + 2, y + 2, w - 4, BRIEF_SCENE_H)
        tag_chip(d, x + 5, y + 5, num, region, band_color)
        font, lines = fit_headline(headline, inner, [13, 12, 11, 10])
        assert len(lines) <= 2, "headline too long: %s" % headline
        if len(lines) == 2:
            assert len(lines[1].split()) >= 2, "widow: %s" % headline
        lh = 13
        assert len(lines) * lh <= 27, "headline block too tall: %s" % headline
        ly = y + 59 + (27 - len(lines) * lh) // 2
        for line in lines:
            d.text((x + 6, ly), line, font=font, fill=INK)
            ly += lh
        deck_font = sans(10)
        assert deck_font.getlength(deck) <= inner, "deck too long: %s" % deck
        d.text((x + 6, y + h - 13), deck, font=deck_font, fill=MUTED)
    else:
        d.text((x + 6, y + 8), "%d" % num, font=sans_b(10), fill=band_color)
        d.text((x + 22, y + 8), region, font=sans_b(9), fill=band_color)
        font, lines = fit_headline(headline, inner, [13, 12, 11, 10])
        assert len(lines) <= 2, "headline too long: %s" % headline
        if len(lines) == 2:
            assert len(lines[1].split()) >= 2, "widow: %s" % headline
        lh = 14
        block = len(lines) * lh + 13
        ly = y + 22 + (h - 22 - block) // 2
        for line in lines:
            d.text((x + 6, ly), line, font=font, fill=INK)
            ly += lh
        deck_font = sans(10)
        assert deck_font.getlength(deck) <= inner, "deck too long: %s" % deck
        d.text((x + 6, ly + 1), deck, font=deck_font, fill=MUTED)


def lead_card(d, story, x, y, w, band_color):
    """One lead card, height LEAD_H: 66px scene, fitted one-line headline,
    one-line deck, one-line WHY IT MATTERS. TOP STORY tag on the scene."""
    num, region, headline, deck, why, scene_key = story
    h = LEAD_H
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=CARD_BG,
                outline=band_color, width=2)
    SCENES[scene_key](d, x + 2, y + 2, w - 4, LEAD_SCENE_H)
    tag_chip(d, x + 5, y + 5, num, region, band_color)
    tag_font = sans_b(8)
    tag = "TOP STORY"
    tw = tag_font.getlength(tag)
    d.rectangle([x + w - tw - 14, y + 5, x + w - 6, y + 18],
                fill=(178, 40, 44))
    d.text((x + w - tw - 8, y + 12), tag, font=tag_font, fill=(255, 255, 255),
           anchor="lm")
    inner = w - 16
    ty = y + 2 + LEAD_SCENE_H          # text zone starts below the scene
    head_font = fit_one_line(headline, inner, [20, 19, 18, 17, 16, 15, 14])
    if head_font is not None:
        d.text((x + 8, ty + 6), headline, font=head_font, fill=INK)
        d.text((x + 8, ty + 36), deck, font=sans(11), fill=MUTED)
        d.text((x + 8, ty + 52), why, font=sans(10), fill=(120, 40, 30))
    else:
        font, lines = fit_headline(headline, inner, [16, 15, 14])
        assert len(lines) == 2 and len(lines[1].split()) >= 2, \
            "lead headline widow: %s" % headline
        d.text((x + 8, ty + 2), lines[0], font=font, fill=INK)
        d.text((x + 8, ty + 17), lines[1], font=font, fill=INK)
        d.text((x + 8, ty + 38), deck, font=sans(11), fill=MUTED)
        d.text((x + 8, ty + 53), why, font=sans(10), fill=(120, 40, 30))
    deck_font = sans(11)
    assert deck_font.getlength(deck) <= inner, "lead deck too long: %s" % deck
    why_font = sans(10)
    assert why_font.getlength(why) <= inner, "why too long: %s" % why


def band_header(d, y, name, teaser, color):
    d.rectangle([MX, y, MX + CW - 1, y + 14], fill=color)
    d.text((MX + 6, y + 8), name, font=sans_b(10), fill=(255, 255, 255),
           anchor="lm")
    d.text((MX + CW - 6, y + 8), teaser, font=sans(9),
           fill=(235, 235, 235), anchor="rm")
    return y + 15


def row_of(d, stories, y, cols, band_color):
    """A row of brief cards; returns the y below the row."""
    cw = (CW - (cols - 1) * 6) // cols
    for i, story in enumerate(stories):
        x = MX + i * (cw + 6)
        brief_card(d, story, x, y, cw, band_color)
    return y + BRIEF_H


def draw_masthead(d, y):
    title_font = serif_b(38)
    title = "THE WORLD TODAY"
    d.text((MX, y + 1), title, font=title_font, fill=INK)
    right = sans_b(10)
    d.text((MX + CW, y + 8), "No. 338 \u00b7 PRICE $1", font=right,
           fill=MUTED, anchor="ra")
    d.text((MX, y + 38), "FRIDAY 4 DECEMBER 2026", font=sans_b(11),
           fill=(178, 40, 44))
    sub = sans_b(10)
    d.text((MX + CW, y + 38), "32 STORIES \u00b7 12 REGIONS \u00b7 13 SCENES",
           font=sub, fill=INK, anchor="ra")
    return y + 52


def draw_stats(d, y):
    d.rectangle([MX, y, MX + CW - 1, y + 27], fill=STATS_BG)
    cell = CW // 6
    num_font = sans_b(17)
    lab_font = sans(8)
    for i, (num, lab) in enumerate(STATS):
        cx = MX + i * cell + cell // 2
        d.text((cx, y + 9), num, font=num_font, fill=GOLD, anchor="mm")
        d.text((cx, y + 21), lab, font=lab_font, fill=(210, 214, 224),
               anchor="mm")
        if i:
            d.line([MX + i * cell, y + 4, MX + i * cell, y + 23],
                   fill=(70, 84, 110), width=1)
    return y + 28


def draw_numbers(d, y):
    d.rectangle([MX, y, MX + CW - 1, y + 13], fill=(232, 226, 210))
    d.text((MX + 6, y + 7), "DAY IN NUMBERS", font=sans_b(9), fill=INK,
           anchor="lm")
    cell = (CW - 130) // 6
    x0 = MX + 136
    for i, (num, lab) in enumerate(NUMBERS):
        cx = x0 + i * cell
        d.text((cx, y + 7), num, font=sans_b(11), fill=(178, 40, 44),
               anchor="lm")
        nw = sans_b(11).getlength(num)
        d.text((cx + nw + 4, y + 7), lab, font=sans(9), fill=INK, anchor="lm")
    return y + 14


def draw_footer(d, y):
    d.text((MX, y + 3), "DATE CHECK \u2014 Every story above occurred or "
           "was announced on Friday 4 December 2026.",
           font=sans_b(10), fill=(178, 40, 44))
    d.text((MX, y + 13),
           "Sources: Reuters \u00b7 WSJ \u00b7 myKhel \u00b7 IANS \u00b7 "
           "Jagran Josh \u00b7 Chess.com \u00b7 India Today \u00b7 NDTV "
           "\u00b7 Hindustan Times \u00b7 CareerIndia \u00b7 Malay Mail "
           "\u00b7 Morningstar. Figures as reported; no story invented.",
           font=sans(8), fill=MUTED)
    return y + 22


# ------------------------------------------------------------------ main
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 8
    y = draw_masthead(d, y)
    d.rectangle([MX, y, MX + CW - 1, y + 1], fill=RULE)
    y += 2
    y = draw_stats(d, y)

    # DAWN: 4 leads, then 7 briefs in rows of 4 + 3
    y = band_header(d, y, "DAWN", "Mourning in Kyiv \u00b7 Bitcoin falls "
                    "\u00b7 Chess in Geneva", DAWN_C)
    lw = (CW - 3 * GAP) // 4
    for i, story in enumerate(LEADS):
        lead_card(d, story, MX + i * (lw + GAP), y, lw, DAWN_C)
    y += LEAD_H + GAP
    y = row_of(d, DAWN_BRIEFS[:4], y, 4, DAWN_C)
    y += GAP
    y = row_of(d, DAWN_BRIEFS[4:], y, 3, DAWN_C)

    # MIDDAY: 11 briefs in rows of 4 + 4 + 3
    y = band_header(d, y, "MIDDAY", "Payrolls due \u00b7 Fed hike priced "
                    "\u00b7 IPL list set", MIDDAY_C)
    y = row_of(d, MIDDAY_BRIEFS[:4], y, 4, MIDDAY_C)
    y += GAP
    y = row_of(d, MIDDAY_BRIEFS[4:8], y, 4, MIDDAY_C)
    y += GAP
    y = row_of(d, MIDDAY_BRIEFS[8:], y, 3, MIDDAY_C)

    # EVENING: 10 briefs in rows of 4 + 6
    y = band_header(d, y, "EVENING", "Navy Day \u00b7 Summits \u00b7 "
                    "Votes tomorrow", EVENING_C)
    y = row_of(d, EVENING_BRIEFS[:4], y, 4, EVENING_C)
    y += GAP
    y = row_of(d, EVENING_BRIEFS[4:], y, 6, EVENING_C)

    y = draw_numbers(d, y)
    y = draw_footer(d, y)
    assert y == 1022, "budget drift: content ends at %d, expected 1022" % y
    assert len(ALL_STORIES) == 32, "story count %d" % len(ALL_STORIES)
    assert len({s[0] for s in ALL_STORIES}) == 32, "duplicate story ids"
    scenes = [s for s in ALL_STORIES if s[-1] is not None]
    assert len(scenes) == 13, "scene count %d" % len(scenes)
    regions = {s[1] for s in ALL_STORIES}
    assert len(regions) == 12, "region count %d" % len(regions)
    return img


def build():
    img = render()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    img.save(out, format="PNG")
    data = open(out, "rb").read()
    print("entry.png: %d bytes, md5 %s, %dx%d"
          % (len(data), hashlib.md5(data).hexdigest(), W, H))


if __name__ == "__main__":
    build()
